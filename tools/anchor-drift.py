#!/usr/bin/env python3
"""Compare anchors, adjacent cut frames or a return after explicit intervening action.

Prepare evidence offline. Exit 4 means in-session inspection is still required.
See docs/craft/clip-acceptance-gate.md for review and recording instructions.
"""
import argparse


MODE_INTRO = {
    "within-clip": (
        "These two images are the FIRST anchor frame (Image 1) and the LAST anchor frame "
        "(Image 2) of a SINGLE Veo book-end clip. Veo will interpolate between them. Any "
        "static object that differs in position, scale, count, or orientation will be SLID, "
        "MORPHED, or MATERIALIZED across the clip — with no real cause."
    ),
    "across-cut": (
        "Image 1 is the LAST frame of one shot; Image 2 is the FIRST frame of the NEXT shot, "
        "joined by a HARD CUT. For continuity, everything static should match across the cut. "
        "Any static object whose count or position differs will POP into/out of existence or "
        "JUMP position at the cut."
    ),
}
MODE_ARTIFACTS = {
    "within-clip": "slide (moved), resize-morph (resized), morph (reoriented), or materialize (appeared) — all without a real cause",
    "across-cut": "pop (appeared/disappeared), jump (moved), or a mover-payload jump (an object teleporting into a gripper/hand, or the mover snapping to a new shape) at the cut — a continuity break",
}
PAYLOAD_RULE = {
    "within-clip": (
        "PAYLOAD RULE (within a clip the mover moves SMOOTHLY): a new object that is HELD BY / GRIPPED BY / "
        "in contact with an allowed mover is OK — the mover carries it in smoothly; do NOT flag it. Only flag a "
        "new object that appears UNATTACHED on a static surface with nothing touching it. For a PLACEMENT to be "
        "motivated, the mover must be in contact with the object in BOTH frames (holding it in the first, still "
        "touching it mid-release in the last). If the last frame shows the object resting while the mover is "
        "already detached/empty, the placement is NOT motivated in the endpoints — flag it (Veo will pop/slide it)."
    ),
    "across-cut": (
        "PAYLOAD / MOVER RULE (a hard cut is INSTANTANEOUS — it carries NOTHING smoothly): flag NOT ONLY a "
        "static-surface count change, but ALSO any change in the MOVER itself across the cut. If the mover is "
        "empty-handed in one frame and holding an object in the other, the object TELEPORTS into its grip — a "
        "jarring jump. If the mover's shape/form or position changes substantially, it SNAPS — also a jump. The "
        "'a held object is OK' relaxation does NOT apply across a cut; everything must match. EXCEPTION: if the "
        "two frames are clearly at DIFFERENT camera framings (a reframe — different shot scale, distance, or "
        "angle), the cut is deliberately masking discontinuities; tag those items 'masked by reframe' and set "
        "their severity to low."
    ),
}
DEFAULT_LABELS = {
    "within-clip": ("FIRST anchor frame", "LAST anchor frame"),
    "across-cut": ("LAST frame of shot N", "FIRST frame of shot N+1"),
}

PROMPT_TEMPLATE = """You are a pre-generation QA check for AI video (Veo) "book-end" generation.

{mode_intro}

You are given two images:
- IMAGE 1 = {label_a}
- IMAGE 2 = {label_b}

WHAT SHOULD BE STATIC — must NOT change position, scale, count, or orientation between the two frames:
{static}

WHAT IS ALLOWED TO MOVE, and its mover — changes to these are MOTIVATED and must NOT be flagged:
{motivated}

Compare the two images carefully and literally. Identify EVERY object or element whose position, scale, count, or orientation differs between Image 1 and Image 2. For each difference decide:
- VIOLATION: it is a should-be-static object that changed, OR a new object that appears UNATTACHED — resting on a static surface (table, floor, shelf) or floating — with NO mover holding it. Veo will artifact it.
- OK: the change is clearly caused by a visible mover listed above.

{payload_rule}

Be precise about object COUNT, counting only the objects of the static class RESTING ON THE STATIC SURFACE (do NOT count objects currently held in a mover's grip). A change in the resting-on-surface count with no mover placing the extra one is the classic artifact; a change only in what the mover is holding is NOT.

For each VIOLATION, predict the Veo artifact: {artifacts}.

Return ONLY a JSON object, no prose:
{{
  "verdict": "pass" | "flag",
  "summary": "one or two sentences describing what (if anything) will artifact",
  "counts": {{"image1": <int objects of the static class>, "image2": <int>}},
  "violations": [
    {{
      "subject": "which object",
      "change": "appeared|disappeared|moved|resized|reoriented|count_changed",
      "from": "state in Image 1",
      "to": "state in Image 2",
      "motivated_by": "name of the visible mover, or null",
      "predicted_artifact": "slide|resize-morph|morph|materialize|pop|jump|vanish",
      "severity": "low|medium|high",
      "fix": "the concrete frame fix (e.g. pin this object to its Image-1 position; only ADD new objects at empty spots; make the cut frames agree on count)"
    }}
  ],
  "ok_changes": ["short notes on motivated/allowed differences you deliberately did NOT flag"]
}}
Set verdict to "flag" if any violation has severity medium or high; otherwise "pass"."""


RETURN_PROMPT_TEMPLATE = """You are checking continuity when a film RETURNS to a location.
These images are NOT adjacent frames, NOT book-end anchors for interpolation, and
NOT the endpoints of an instantaneous cut. Other shots and elapsed action intervene.
IMAGE 1: {label_a}
IMAGE 2: {label_b}

PERSISTENT ELEMENTS TO COMPARE (design, identity, count and set positions):
{static}

EXPLICIT INTERVENING ACTION:
{elapsed_action}

ADDITIONAL MOTIVATED CHANGES:
{motivated}

Judge whether the return shot preserves the specified set, character identity,
wardrobe and remaining props. Changed gaze, pose, hands or payload state are OK
ONLY when supported by the stated intervening action or motivated changes. The
mover need not appear moving in either still: the action can occur between shots.
Do not require a pose match or predict an interpolation morph between these images.
Do not invent elapsed actions to excuse unexplained additions, losses or redesigns.
Distinguish objects outside the framing or occluded from objects demonstrably absent.
Report uncertainty in notes instead of inventing an unseen count.

Return ONLY JSON using this schema:
{{"verdict":"pass|flag", "summary":"brief finding", "counts":{{"image1":0,"image2":0}},
"violations":[{{"subject":"element", "change":"appeared|disappeared|moved|resized|reoriented|count_changed",
"from":"earlier state", "to":"return state", "motivated_by":null,
"predicted_artifact":"continuity break", "severity":"low|medium|high", "fix":"concrete treatment"}}],
"ok_changes":["explicitly motivated changes"]}}
Set verdict to flag if any violation has severity medium or high, otherwise pass.
Count only the specified static class; explain ambiguous or uncountable items in summary.
"""


def build_prompt(mode, static, motivated, elapsed_action="", label_a=None, label_b=None):
    if mode == "return-shot":
        if not elapsed_action.strip():
            raise ValueError("return-shot requires --elapsed-action describing what occurred between shots")
        return RETURN_PROMPT_TEMPLATE.format(static=static.strip(), motivated=motivated.strip(),
            elapsed_action=elapsed_action.strip(), label_a=label_a or "EARLIER shot",
            label_b=label_b or "RETURN to the location")
    if mode not in MODE_INTRO:
        raise ValueError("Unknown anchor comparison mode")
    if elapsed_action.strip():
        raise ValueError("--elapsed-action requires --mode=return-shot; adjacent comparisons have no elapsed-action allowance")
    return PROMPT_TEMPLATE.format(mode_intro=MODE_INTRO[mode],
        label_a=label_a or DEFAULT_LABELS[mode][0], label_b=label_b or DEFAULT_LABELS[mode][1],
        static=static.strip(), motivated=motivated.strip(),
        payload_rule=PAYLOAD_RULE[mode], artifacts=MODE_ARTIFACTS[mode])


def main():
    import session_qa

    p = argparse.ArgumentParser(add_help=True)
    p.add_argument("frame_a")
    p.add_argument("frame_b")
    p.add_argument("--mode", choices=["within-clip", "across-cut", "return-shot"], default="within-clip")
    p.add_argument("--elapsed-action", default="")
    p.add_argument("--static", default="all inert objects, placed props, and background figures (their count and positions)")
    p.add_argument("--motivated", default="(none specified — flag any unexplained object motion or appearance)")
    p.add_argument("--labelA")
    p.add_argument("--labelB")
    session_qa.add_options(p)
    a = p.parse_args()

    try:
        prompt = build_prompt(a.mode, a.static, a.motivated, a.elapsed_action, a.labelA, a.labelB)
    except ValueError as error:
        p.error(str(error))

    session_qa.prepare(session_qa.review_dir(a, "anchor-drift", a.frame_a),
                       "anchor-drift", a, [(a.frame_a, "image1"), (a.frame_b, "image2")],
                       prompt, mode=a.mode)


if __name__ == "__main__":
    main()
