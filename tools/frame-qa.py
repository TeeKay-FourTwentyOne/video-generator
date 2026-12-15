#!/usr/bin/env python3
"""Compare a generated frame with labeled reference images.

Prepare evidence offline. Exit 4 means in-session inspection is still required.
See docs/craft/clip-acceptance-gate.md for review and recording instructions.
"""
import argparse
import os

import session_qa


PROMPT_TEMPLATE = """You are evaluating a generated reference image against the canonical source images it was supposed to be built from. The first image below is the GENERATED frame. The remaining images are REFERENCE images (each labeled with its role — e.g. "character", "plate", "prior").

The purpose of this check is to catch problems in the generated frame BEFORE it gets used as an anchor for video generation. Small issues here compound into visible glitches downstream.

## Intent

**Must be preserved from the refs** (should be consistent across the generated frame and the referenced images):
{preserve}

**Should be different in the generated frame** (the intended change vs the refs):
{change}

## What to check

Evaluate the generated frame against each preserve item and each change item. Specifically look for the following common failure modes:

1. **Wardrobe drift** — the character's clothing changed (e.g. suspenders became overalls, shirt became t-shirt, accessories appeared/disappeared) when it was supposed to stay locked.
2. **Environment drift** — scene elements that were supposed to stay locked are missing, moved, or invented (e.g. the curtain dropped out, hanging tools appeared on a previously bare wall, a door moved).
3. **Prop position drift** — an object present in both the frame and a ref has moved to a meaningfully different position, when only the character or only some other element was supposed to change. Flag this even if the object is still in frame. Example: "the bucket was at his feet in the ref; in the generated frame it is behind his heels — a ~2ft lateral shift that wasn't part of the intended change."
4. **Cluster / count ambiguity** — multiple instances of an object are clustered so tightly that the count is ambiguous, or clearly differs from what was intended.
5. **Intended change not present or weak** — the change described in the intent did not happen, or happened too subtly to be useful as an animation endpoint.
6. **Pose / framing inconsistency** — if the intent was "same framing, same pose, different detail" but the pose or framing shifted, flag it. If the intent was "new pose," flag whether the new pose actually landed.
7. **Anything else in the generated frame that would surprise someone who read only the preserve/change intent.**

## Severity rubric

- **high** — the frame is not usable as-is. The failure will produce visible glitches, miscounts, or character drift downstream. Regenerate.
- **medium** — the frame has a real issue but might be acceptable if the downstream use is tolerant. Mention it and let a human decide.
- **low** — minor cosmetic / texture variance that will not affect downstream use. For completeness only.

When in doubt, **prefer flagging over silence**. A false flag costs a cheap re-roll; a missed issue costs a Veo generation + a retry loop. If the frame looks clean against the intent, return an empty issues list.

## Output

Return ONLY a JSON object, no commentary, no prose, no markdown fences.

{{
  "summary": "<one sentence overall read on the generated frame vs intent>",
  "preservation_findings": [
    {{"aspect": "<which preserve item, quoted from intent>", "status": "pass|fail|partial", "note": "<what you see>"}}
  ],
  "change_findings": [
    {{"aspect": "<which change item, quoted from intent>", "status": "pass|fail|partial|weak", "note": "<what you see>"}}
  ],
  "issues": [
    {{"category": "wardrobe|environment|prop_position|cluster|weak_change|pose|other", "severity": "low|medium|high", "description": "<specific observation, citing what is where>"}}
  ],
  "verdict": "accept|accept_with_caveat|reroll"
}}"""


def parse_ref(s: str) -> dict:
    if ":" in s:
        path, label = s.rsplit(":", 1)
    else:
        path, label = s, None
    return {"path": path, "label": label}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("frame", help="Path to the generated frame to evaluate (PNG/JPEG).")
    p.add_argument("--ref", action="append", default=[], required=True,
                   help="Reference image path, optionally suffixed with :label (e.g. path/to/plate.png:plate). Repeat for multiple.")
    p.add_argument("--preserve", required=True,
                   help="What must be consistent between the frame and the refs (wardrobe, environment, prop positions, lighting, etc).")
    p.add_argument("--change", required=True,
                   help="What is supposed to be different in the frame vs refs (the intended change).")
    session_qa.add_options(p)
    args = p.parse_args()

    if not os.path.exists(args.frame):
        raise SystemExit(f"frame not found: {args.frame}")

    refs = [parse_ref(r) for r in args.ref]
    for i, r in enumerate(refs):
        if not os.path.exists(r["path"]):
            raise SystemExit(f"ref not found: {r['path']}")
        if not r["label"]:
            r["label"] = f"ref{i+1}"

    prompt = PROMPT_TEMPLATE.format(preserve=args.preserve.strip(), change=args.change.strip())
    images = [(args.frame, "generated")] + [(r["path"], r["label"]) for r in refs]
    session_qa.prepare(session_qa.review_dir(args, "frame-qa", args.frame),
                       "frame-qa", args, images, prompt)


if __name__ == "__main__":
    main()
