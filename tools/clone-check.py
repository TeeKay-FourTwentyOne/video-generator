#!/usr/bin/env python3
"""Inspect densely sampled motion windows for transient subject duplication.

Prepare evidence offline. Exit 4 means in-session inspection is still required.
See docs/craft/clip-acceptance-gate.md for review and recording instructions.
"""
import argparse
import math
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageStat

import session_qa


CONTEXT_PREFIX = """INTENT CONTEXT — what this clip is supposed to show:
{context}

Use it to fix the EXPECTED subject count and to recognize any intended second character (which is NOT a clone).

"""

DUP_PROMPT = """{context_block}You are inspecting frames from ONE continuous video clip, in chronological order, each labeled with its timestamp (e.g. "t=2.04s"). They are sampled DENSELY (every {step:.2f}s) and concentrated on a high-motion window — on purpose, to catch a brief artifact.

## The artifact you are hunting: SUBJECT DUPLICATION
During fast motion (a subject standing up, crossing the frame, turning), AI video generators sometimes render a SECOND COPY of the SAME subject: a duplicate body or ghost twin that splits off and then MERGES back into the original, or a doubled / extra limb that appears mid-motion. It typically lasts only a few frames. In sparse sampling it is easily mistaken for normal motion — here you have dense frames specifically so you can count bodies frame by frame.

EXPECTED count of the primary subject in frame: {expected}.

## Your job
1. For the densest motion frames, count the DISTINCT instances of the primary subject in each frame.
2. Report the MAXIMUM number of distinct instances seen in any single frame (`max_count_observed`).
3. Flag every span where a second copy / ghost twin appears, splits, or merges, or where an extra duplicated limb appears.

## DISAMBIGUATE — do NOT call these duplication (rule each out explicitly):
- **Motion blur**: ONE body smeared along its direction of travel — a single head with a directional smear. A REAL clone has its OWN separate head AND separately-posed limbs in a DIFFERENT position, not a smear.
- **Reflection**: a mirrored copy on glass / mirror / water with consistent reflective geometry.
- **Cast shadow** on a wall or floor.
- **An intended second character** named in the intent context.
For each flagged span, say which of these you ruled out and what proves it is a real second BODY (separate head, separately-articulated limbs, distinct pose).

## Severity
- **high** — a clearly doubled body a normal viewer would see on playback.
- **medium** — a brief ghost / extra limb / partial twin noticeable on a careful watch.
- **low** — faint, would likely go unnoticed.

## Recommendation
- `use_as_is` — no real duplication.
- `trim_before:<t>` — duplication sits early; everything from <t> on is clean (give the cut point).
- `trim_after:<t>` — duplication sits late; everything up to <t> is clean.
- `regenerate` — duplication is in the middle of essential action and cannot be trimmed around.

Return ONLY a JSON object, no prose, no markdown fences:
{{
  "subject": "<the primary subject, one phrase>",
  "expected_count": {expected},
  "max_count_observed": <int>,
  "doublings": [
    {{"timestamp_range": [<start_t>, <end_t>], "peak_count": <int>, "kind": "clone_body|ghost_twin|merge|extra_limb", "severity": "low|medium|high", "confidence": <0..1>, "ruled_out": "<what you eliminated and why it is a real second body>", "description": "<what is seen>"}}
  ],
  "clean_ranges": [{{"start": <t>, "end": <t>}}],
  "recommendation": "use_as_is|trim_before:<t>|trim_after:<t>|regenerate"
}}"""


# ---------- ffmpeg ----------

def probe_duration(path: str) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", path]
    )
    return float(out.decode().strip())


def extract_at(video: str, t: float, out: str, width: int):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video,
         "-frames:v", "1", "-vf", f"scale={width}:-1", out, "-y"],
        check=True,
    )


# ---------- motion profile ----------

def motion_curve(video: str, dur: float, coarse_step: float, tmpdir: str):
    """Return list of (t, energy) where energy = mean abs pixel diff vs previous coarse frame."""
    ts = []
    t = coarse_step / 2.0
    while t < dur:
        ts.append(round(t, 3))
        t += coarse_step
    prev = None
    curve = []
    for i, t in enumerate(ts):
        fp = os.path.join(tmpdir, f"c_{i:03d}.png")
        extract_at(video, t, fp, 160)
        img = Image.open(fp).convert("L")
        if prev is not None:
            diff = ImageChops.difference(prev, img)
            energy = ImageStat.Stat(diff).mean[0]
            curve.append((t, energy))
        prev = img
    return curve


def find_motion_windows(curve, k: float, margin: float, dur: float):
    """Threshold the motion curve at median + k*MAD; merge contiguous hot samples into windows."""
    if not curve:
        return []
    energies = sorted(e for _, e in curve)
    n = len(energies)
    median = energies[n // 2]
    mad = sorted(abs(e - median) for _, e in curve)[n // 2] or 1e-6
    thresh = median + k * mad
    hot = [t for t, e in curve if e >= thresh]
    if not hot:
        return []
    # merge hot timestamps within 2*coarse spacing into windows
    spacing = (curve[1][0] - curve[0][0]) if len(curve) > 1 else 0.3
    windows = []
    start = prev = hot[0]
    for t in hot[1:]:
        if t - prev <= spacing * 2.5:
            prev = t
        else:
            windows.append((start, prev))
            start = prev = t
    windows.append((start, prev))
    # pad + clamp
    out = []
    for a, b in windows:
        out.append((max(0.0, a - margin), min(dur, b + margin)))
    # merge overlaps after padding
    merged = [out[0]]
    for a, b in out[1:]:
        la, lb = merged[-1]
        if a <= lb:
            merged[-1] = (la, max(lb, b))
        else:
            merged.append((a, b))
    return merged


def dense_timestamps(windows, step: float, dur: float, whole: bool):
    ts = []
    spans = [(0.0, dur)] if whole or not windows else windows
    # keep timestamps clear of the very last frame: ffmpeg -ss within ~1 frame of
    # EOF can exit 0 yet write no image. dur-0.08 is a safe margin at >=12fps.
    last = max(0.0, dur - 0.08)
    for a, b in spans:
        t = a
        while t <= b + 1e-6:
            if t <= last:
                ts.append(round(t, 3))
            t += step
    # dedupe + sort
    return sorted(set(ts))


# ---------- strip ----------

def make_strip(frames, out_path: str, cols: int = 5):
    imgs = [Image.open(f["path"]) for f in frames]
    sw, sh = imgs[0].size
    scale = 260 / sw
    tw, th = int(sw * scale), int(sh * scale)
    lh = 22
    rows = (len(imgs) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * tw, rows * (th + lh)), (18, 18, 18))
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 13)
    except Exception:
        font = ImageFont.load_default()
    for i, (img, f) in enumerate(zip(imgs, frames)):
        r, c = divmod(i, cols)
        x, y = c * tw, r * (th + lh)
        canvas.paste(img.resize((tw, th), Image.LANCZOS), (x, y))
        draw.text((x + 4, y + th + 3), f"t={f['t']}s", fill=(255, 255, 255), font=font)
    with out_path.open("xb") as stream:
        canvas.save(stream, format="PNG")
    return canvas.size


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("--expected", type=int, default=1)
    p.add_argument("--step", type=float, default=0.12)
    p.add_argument("--coarse-step", type=float, default=0.30)
    p.add_argument("--motion-k", type=float, default=1.0)
    p.add_argument("--window-margin", type=float, default=0.4)
    p.add_argument("--whole", action="store_true")
    p.add_argument("--max-frames", type=int, default=48)
    p.add_argument("--context", default=None)
    p.add_argument("--context-file", default=None)
    session_qa.add_options(p, video=True)
    args = p.parse_args()

    if not os.path.exists(args.video):
        raise SystemExit(f"video not found: {args.video}")
    context = args.context
    if args.context_file:
        with open(args.context_file) as f:
            context = f.read()

    source = session_qa.file_info(args.video, "video")
    dur = probe_duration(args.video)
    if not math.isfinite(dur) or dur <= 0:
        p.error("expected a positive duration")
    context_block = CONTEXT_PREFIX.format(context=context.strip()) if context else ""
    if not all(math.isfinite(t) and t > 0 for t in (args.step, args.coarse_step)) or args.max_frames < 1:
        p.error("steps and frame limit must be positive")
    if args.window_margin < 0 or args.expected < 0:
        p.error("window margin and expected count must be non-negative")
    directory = session_qa.review_dir(args, "clone-check", args.video)
    with tempfile.TemporaryDirectory() as tmp:
        # 1) motion profile + windows
        curve = motion_curve(args.video, dur, args.coarse_step, tmp)
        windows = [] if args.whole else find_motion_windows(curve, args.motion_k, args.window_margin, dur)
        peak = max(curve, key=lambda x: x[1]) if curve else (0, 0)
        sys.stderr.write(
            f"[clone-check] {args.video} ({dur:.2f}s): motion peak {peak[1]:.1f} @ t={peak[0]}s; "
            f"{'WHOLE clip' if args.whole or not windows else str(len(windows))+' window(s): '+str([(round(a,2),round(b,2)) for a,b in windows])}\n")

        # 2) dense timestamps (cap)
        ts = dense_timestamps(windows, args.step, dur, args.whole)
        available = len(ts)
        if available > args.max_frames:
            # keep densest coverage of the hottest window: prioritize frames nearest the peak
            ts = sorted(sorted(ts, key=lambda t: abs(t - peak[0]))[:args.max_frames])
        sys.stderr.write(f"[clone-check] dense frames: {len(ts)} @ step {args.step}s\n")

        # 3) extract dense frames
        frames = []
        for i, t in enumerate(ts):
            fp = os.path.join(tmp, f"d_{i:03d}.png")
            extract_at(args.video, t, fp, 360)
            if os.path.exists(fp):  # ffmpeg can exit 0 near EOF yet write nothing
                frames.append({"t": t, "path": fp})
        if not frames:
            raise SystemExit("no frames could be extracted from the dense window")

        images = []
        strip = args.save_strip or directory / "motion.png"
        for i in range(0, len(frames), 15):
            index = i // 15
            path = strip if len(frames) <= 15 else strip.with_name(f"{strip.stem}-{index}.png")
            make_strip(frames[i:i+15], path)
            images.append((path, f"motion-{index}"))

    prompt = DUP_PROMPT.format(context_block=context_block, step=args.step, expected=args.expected)
    session_qa.prepare(directory, "clone-check", args, images, prompt,
                       source=source, duration=dur, expected=args.expected, step=args.step,
                       windows=windows or "whole", motionPeak=peak[0], capped=available > len(ts),
                       timestamps=[f["t"] for f in frames],
                       missingTimestamps=sorted(set(ts) - {f["t"] for f in frames}))


if __name__ == "__main__":
    main()
