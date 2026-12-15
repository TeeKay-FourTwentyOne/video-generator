#!/usr/bin/env python3
"""Sample a clip at regular intervals for visual anomaly review.

Prepare evidence offline. Exit 4 means in-session inspection is still required.
See docs/craft/clip-acceptance-gate.md for review and recording instructions.
"""
import argparse
import math
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

import session_qa


CONTEXT_PREFIX = """INTENT CONTEXT — what this clip is supposed to show:
{context}

Use the above intent to distinguish DELIBERATE state changes (intended by the prompt) from GENUINE glitches. A mop going from a hand to leaning on a wall is deliberate if the prompt describes placing the mop. A tool materializing in an empty hand mid-reaction is a glitch.

"""


ANOMALY_PROMPT_TEMPLATE = """{context_block}You are looking at a grid of frames extracted from a single continuous video clip. The frames are shown in chronological order, left-to-right, top-to-bottom. Each frame is labeled with its timestamp (e.g., "t=1.50s").

## Sampling context
- Frames are sampled every {interval:.2f} seconds. Significant motion happens BETWEEN samples that you cannot see.
- People can walk, bend, turn, reach, rotate, crouch — or finish an action and start another — in the gap between two consecutive frames. This is NORMAL continuous motion, not a glitch.
- A person facing the wall in one frame and bent over a bucket in the next is fine. A bucket being held in one frame and resting on the floor in the next is fine. A hand in one position shifting to another is fine.
- Focus on OBJECT IDENTITY and CONTINUITY, not pose or position changes.

## Flag ONLY these AI video generation glitches

1. **Objects materializing from nothing** — an item visible in a frame with NO plausible source. It didn't enter from off-screen, wasn't held, wasn't on a nearby surface. It just appears.
2. **Objects vanishing into nothing** — an item present, then simply gone with no exit from frame, no hand-off, no falling.
3. **Partial or ghost objects** — partially rendered, transparent, half-formed, flickering in and out.
4. **Impossible trajectories** — an object traveling without a thrower or destination, or snapping between positions without a continuous path.
5. **Object count inconsistency** — an object that multiplies, splits, or fuses between frames without a narrative reason.
6. **Anatomical anomalies** — extra or missing limbs/fingers, limbs fusing together, body parts clipping through solid objects.
7. **Identity swaps** — a character or object transforming into a visibly different character or object.

## Do NOT flag

- Normal motion (walking, turning, bending, reaching, crouching, standing up).
- Object position changes caused by normal interaction (picking up, setting down, adjusting).
- Lighting / shadow shifts, flickering practical lights.
- Camera motion, if present.
- Minor texture or detail variation between frames (re-encoding artifacts).
- Anatomy fluctuations within normal human variation (a slightly different posture, shoulder tension, head angle).
- **Background props that become visible in later frames due to the character or camera moving**. If the object plausibly could have been there the whole time but was occluded by the character / obscured by shadow / outside the visible focal area — assume it was. Only flag "materialization" when you can clearly confirm the space where the object would have been was empty in earlier frames. If uncertain, DO NOT flag.

## Severity rubric

- **high** — the glitch is obvious on casual viewing and would ruin the shot. Example: a tool materializes in an empty hand.
- **medium** — the glitch is visible if a viewer pays attention and may break immersion. Example: an object briefly flickers, a finger count is off for a fraction of a second.
- **low** — the glitch is technically present but would likely go unnoticed. Example: a subtle fluctuation in a background detail.

When in doubt, **prefer no flag over a false flag**. A false positive costs a regeneration; a missed minor glitch is acceptable. If the clip looks clean, return an empty anomalies list with full confidence.

## Also identify

- **clean_ranges** — continuous timestamp spans with no anomalies, usable for splicing / export.
- **subject_action** — one sentence describing what's happening overall.

## Recommendation mapping

- `use_as_is` — no anomalies, or only low-severity ones that don't affect usability.
- `trim_to_clean` — anomalies are localized to a prefix or suffix; the rest is usable.
- `regenerate` — anomalies span most of the clip, or include high-severity issues that can't be trimmed around.

## Output

Return ONLY a JSON object, no commentary, no prose, no markdown fences.

{{
  "subject_action": "<one sentence>",
  "anomalies": [
    {{"timestamp_range": [<start_t>, <end_t>], "severity": "low|medium|high", "description": "<what's wrong, citing the specific object or anatomy>"}}
  ],
  "clean_ranges": [{{"start": <t>, "end": <t>}}],
  "recommendation": "use_as_is|trim_to_clean|regenerate"
}}"""


# ---------- ffmpeg / frame extraction ----------

def probe_duration(path: str) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", path]
    )
    return float(out.decode().strip())


def extract_frames(video: str, count: int, tmpdir: str):
    dur = probe_duration(video)
    frames = []
    for i in range(count):
        t = round((i + 0.5) * dur / count, 3)
        out = os.path.join(tmpdir, f"f_{i:02d}.png")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-ss", str(t), "-i", video,
             "-frames:v", "1", out, "-y"],
            check=True,
        )
        frames.append({"t": t, "path": out, "index": i})
    return frames, dur


def make_strip(frames, out_path: str, cols: int = 4):
    imgs = [Image.open(f["path"]) for f in frames]
    src_w, src_h = imgs[0].size
    scale = 240 / src_w
    thumb_w = int(src_w * scale)
    thumb_h = int(src_h * scale)
    label_h = 22
    rows = (len(imgs) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * thumb_w, rows * (thumb_h + label_h)), (18, 18, 18))
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 13)
    except Exception:
        font = ImageFont.load_default()
    for i, (img, f) in enumerate(zip(imgs, frames)):
        r, c = divmod(i, cols)
        x = c * thumb_w
        y = r * (thumb_h + label_h)
        canvas.paste(img.resize((thumb_w, thumb_h), Image.LANCZOS), (x, y))
        draw.text((x + 4, y + thumb_h + 3), f"t={f['t']}s", fill=(255, 255, 255), font=font)
    with out_path.open("xb") as stream:
        canvas.save(stream, format="PNG")
    return canvas.size


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("--frames", type=int, default=None)
    p.add_argument("--context", default=None,
                   help="Intent context (often the generation prompt). Helps distinguish deliberate state changes from glitches.")
    p.add_argument("--context-file", default=None,
                   help="Read intent context from a file (useful for long prompts).")
    session_qa.add_options(p, video=True)
    args = p.parse_args()

    context = args.context
    if args.context_file:
        with open(args.context_file) as f:
            context = f.read()

    if not os.path.exists(args.video):
        raise SystemExit(f"video not found: {args.video}")

    source = session_qa.file_info(args.video, "video")
    dur = probe_duration(args.video)
    if not math.isfinite(dur) or dur <= 0:
        p.error("expected a positive duration")
    context_block = CONTEXT_PREFIX.format(context=context.strip()) if context else ""
    if args.frames is not None and args.frames < 1:
        p.error("--frames must be positive")
    count = args.frames or max(8, min(24, int(round(dur / 0.3))))
    interval = dur / count
    directory = session_qa.review_dir(args, "clip-qa", args.video)
    strip = args.save_strip or directory / "overview.png"
    with tempfile.TemporaryDirectory() as tmp:
        frames, _ = extract_frames(args.video, count, tmp)
        make_strip(frames, strip)
    prompt = ANOMALY_PROMPT_TEMPLATE.format(interval=interval, context_block=context_block)
    session_qa.prepare(directory, "clip-qa", args, [(strip, "overview")], prompt,
                       source=source, duration=dur, interval=interval,
                       timestamps=[f["t"] for f in frames])


if __name__ == "__main__":
    main()
