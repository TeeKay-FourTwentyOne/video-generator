#!/usr/bin/env python3
"""gate-runner — clip acceptance gate for vertical-series episodes.

Per generated clip (status "generated"), in order:
  1. normalize check   tools/normalize-clip.cjs --detect-only (rewrite only if bars > 2px)
  2. probe             ffprobe duration/fps vs shot seconds
  3. clip-qa           tools/clip-qa.py  --context=<shot.qa_context> --fail-on=medium
  4. clone-check       tools/clone-check.py (only shots with motion:true) --expected=N
  5. dialogue          marked "pending-mcp" — transcribe via MCP at build (no local whisper)

Writes pending packet paths into the manifest and gate-report.md.
Inspect every image and record the review in-session before accepting the clip.

Flags: --shot ID (one clip) · --no-api (skip 3+4: plumbing test) · --fail-on=LEVEL
"""
import argparse
import json
import os
import subprocess
import sys

QA_LADDER = """Recommended ladder: keep (cosmetic/low, doesn't block the beat) ->
edit-around (flag confined to a clip end: trim to clean range / cut early / mask) ->
reroll (mid-essential-action, untrimmable; change what CAUSES the artifact)."""


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    p = sh(["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format",
            "-show_streams", path])
    try:
        j = json.loads(p.stdout)
        dur = float(j["format"]["duration"])
        v = next(s for s in j["streams"] if s["codec_type"] == "video")
        return {"duration": round(dur, 2), "w": v["width"], "h": v["height"],
                "r_frame_rate": v.get("r_frame_rate"),
                "has_audio": any(s["codec_type"] == "audio" for s in j["streams"])}
    except Exception as e:
        return {"error": str(e)}


def gate_shot(s, ws, args, report):
    clip = os.path.join(ws, s["clip"])
    v = s.setdefault("verdicts", {})
    report.append(f"\n## {s['id']} — `{s['clip']}`")

    # 1. normalize (detect; rewrite only if real bars)
    n = sh(["node", "tools/normalize-clip.cjs", clip, "--detect-only"])
    try:
        det = json.loads(n.stdout)
    except Exception:
        det = {"raw": n.stdout[-400:], "stderr": n.stderr[-400:]}
    v["normalize"] = det
    bars = det.get("bars") or det.get("barPx") or {}
    max_bar = max(bars.values()) if isinstance(bars, dict) and bars else 0
    if max_bar > 2:
        fixed = clip.replace("_RAW", "_NORM")
        sh(["node", "tools/normalize-clip.cjs", clip, fixed])
        s["clip"] = os.path.relpath(fixed, ws)
        report.append(f"- normalize: bars {bars} -> rewrote `{s['clip']}`")
    else:
        report.append("- normalize: clean")

    # 2. probe
    pr = probe(os.path.join(ws, s["clip"]))
    v["probe"] = pr
    report.append(f"- probe: {pr}")
    if "duration" in pr and abs(pr["duration"] - s["seconds"]) > 1.0:
        report.append(f"  - !! duration {pr['duration']} vs requested {s['seconds']}")

    if args.no_api:
        s["status"] = "gated-noapi"
        report.append("- clip-qa / clone-check: SKIPPED (--no-api)")
        return

    # 3–4. Extraction only. Never infer acceptance from an exit code.
    checks = [("clip-qa", [])]
    if s.get("motion"):
        checks.append(("clone-check", [f"--expected={s.get('expected_subjects', 1)}"]))
    s["status"] = "needs-review"
    for tool, extra in checks:
        result = sh([sys.executable, f"tools/{tool}.py", os.path.join(ws, s["clip"]),
                     f"--context={s.get('qa_context', '')}", f"--fail-on={args.fail_on}",
                     "--qa-dir", os.path.join(ws, "qa"), *extra])
        record = {"exit": result.returncode}
        if result.returncode == 4:
            record["packet"] = json.loads(result.stdout)["packet"]
            report.append(f"- {tool} needs review in `{record['packet']}`")
        else:
            s["status"] = "qa-error"
            record["error"] = result.stderr[-2000:]
            report.append(f"- {tool} failed (exit {result.returncode})")
        v[tool.replace("-", "_")] = record

    # 5. dialogue
    if s.get("dialogue"):
        v["dialogue_check"] = "pending-mcp"
        dlg = s["dialogue"]
        dtext = dlg["text"] if isinstance(dlg, dict) else dlg
        report.append(f"- dialogue: transcribe via MCP against: \"{dtext}\"")

    report.append(f"- **status: {s['status']}**")


def save_merged(path, gated):
    """Re-read the manifest at save time and merge back only what this tool owns
    (per-shot verdicts/status). Guards the lost-update race when gate-runner runs
    in the background while the manifest is being edited elsewhere."""
    with open(path) as f:
        fresh = json.load(f)
    by_id = {s["id"]: s for s in fresh["shots"]}
    for sid, (verdicts, status) in gated.items():
        if sid in by_id:
            by_id[sid].setdefault("verdicts", {}).update(verdicts)
            by_id[sid]["status"] = status
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(fresh, f, indent=2)
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--shot")
    ap.add_argument("--no-api", action="store_true")
    ap.add_argument("--fail-on", default="medium")
    args = ap.parse_args()

    with open(args.manifest) as f:
        manifest = json.load(f)
    ws = os.path.dirname(os.path.abspath(args.manifest))

    report = [f"# Gate report — {manifest['slug']}", QA_LADDER]
    todo = [s for s in manifest["shots"]
            if s.get("clip") and s.get("status") in ("generated", "flagged", "gated-noapi", "qa-error")
            and (not args.shot or s["id"] == args.shot)]
    if not todo:
        remaining = [s for s in manifest["shots"] if s.get("status") == "needs-review"
                     and (not args.shot or s["id"] == args.shot)]
        if remaining:
            print("Pending in-session review:", ", ".join(s["id"] for s in remaining))
            return 4
        print("no generated clips to gate")
        return
    for s in todo:
        print(f"gating {s['id']} ...")
        gate_shot(s, ws, args, report)

    save_merged(args.manifest,
                {s["id"]: (s.get("verdicts", {}), s["status"]) for s in todo})
    rp = os.path.join(ws, "gate-report.md")
    with open(rp, "w") as f:
        f.write("\n".join(report) + "\n")
    print(f"wrote {rp}")
    if any(s["status"] == "qa-error" for s in todo):
        return 1
    if any(s["status"] == "needs-review" for s in todo):
        return 4


if __name__ == "__main__":
    sys.exit(main())
