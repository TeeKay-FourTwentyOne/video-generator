# Clip Acceptance Gate

**Every Veo generation passes this gate before it is accepted into the edit.** The gate is a *discovery* step — it surfaces defects with timestamps and a recommended treatment so a keep / edit-around / reroll decision is made deliberately. It does **not** auto-reroll (see `no-auto-reroll`).

The motivating failure: a transient **subject-duplication clone** in MINE TOO shot6 (a second copy of the man merged into him over ~0.5s during a cross-frame move) survived a full review pass — eyeballed motion-strips, `clip-qa`, *and* an adversarial frame reviewer all missed it, because it lives inside a fast-motion window. Detectors that sample evenly and tolerate motion can't see this class. The gate exists so it can't ship silently again.

## In-session review

Do not use Sonnet or delegate visual judgment to a paid API. The active agent
performs the review. Keep all packets, prompts, findings and decisions in the
private project workspace. Work from the repository root for both steps.
The four scripts prepare evidence only. They never award a pass.

## The gate, per clip

### Before generating (frame-only — zero Veo spend)
1. **`frame-qa`** — each anchor frame vs its canonical refs (wardrobe/plate/prop drift).
2. **`anchor-drift`** — the anchor *pair* (first→last) and any hard-cut boundary (slide / pop / materialize).

Fix on the frames and re-gen the frames; never spend a Veo second on an anchor pair that fails these.

### Generate
Use the explicitly selected, quoted model for this shot. Quality is a useful default for final footage, not a universal requirement. Budget and record each attempt through the current production path; inspect a failed attempt before deciding on a retake.

### After generating, BEFORE accepting the clip
Run, in order, and record the verdict per clip:

| # | Check | Tool | Catches | Run when |
|---|---|---|---|---|
| 1 | container/encode | `normalize-clip`, `analyze-clip` (ffmpeg) | wrong bars/fps/black/freeze | always (cheap) |
| 2 | general anomalies | **`clip-qa`** | object materialize/vanish, ghost objects, flicker, impossible trajectory | always when building autonomously; on motion/VFX shots even under user-review |
| 3 | **subject duplication** | **`clone-check`** | clone / ghost-twin / merge / extra-limb during motion | **any shot with subject motion** (stand, walk, turn, reach across frame) — mandatory; this is the class a human eye and clip-qa both miss |
| 4 | dialogue | `transcribe` / `analyze_dialogue_clip` | wrong/garbled/missing line | any shot with native Veo dialogue |

`clip-qa` and `clone-check` are **complementary, not redundant** — clip-qa is general + high-precision (motion-tolerant, so it lets clones through); clone-check is duplication-specific + high-recall (motion-gated dense sampling). Run **both**.

**clone-check calibration (PERSONAL BEST, 2026-08-19): heavy-splash water scenes false-positive.** Three high-confidence (0.90–0.95) `clone_body` claims in one build — all three false at full resolution: upturned feet/limb clusters + foam-bisected bodies in violent splash parse as "a second swimmer," and the rule-out prose fabricates corroborating detail ("both red caps visible" when only one exists). Its true-positive domain remains dry-land / cross-frame moves (the MINE TOO class). The verdict procedure is unchanged and is the point: **the saved strips (and full-res crops of the flagged window) are the arbiter, never the tool's confidence or its rule-out reasoning.** A splash-window flag earns frame-level verification, not automatic reroll — and not automatic dismissal either.

**Persistent set-dressing & props (the MINE TOO shot5 picture-frame miss).** clip-qa catches a prop *materializing / morphing / multiplying within a clip* — **but only if told it shouldn't be there.** Two process rules:
1. **Feed clip-qa explicit "what should NOT be present" context**, not just what should. clip-qa's default bias is to assume an occluded/early-frame object was always there; naming the empty surface ("the windowsill is EMPTY in the establishing shots — no frame should appear/multiply/morph") flips a silent pass into a HIGH flag.
2. **A prop that's absent in the establishing shots but present after a detour reads as a POP across the re-establishing cut** — single-clip clip-qa can't see that. Run **`anchor-drift --mode=across-cut`** comparing the **establishing interior frame vs the re-establishing shot's first anchor**, with `--static="the <surface> and its dressing (count/positions)"`. If you deliberately add set-dressing mid-piece, **seed it into the establishing frames too**, or it pops.

### Decide treatment (the keep / edit-around / reroll ladder)
For each flagged clip, surface the **flag + timestamp + recommended treatment**, then choose — do not silently reroll:

1. **Keep** — no flag at/above `medium`, or the flag is cosmetic and doesn't block the beat (per `accept-and-adapt`).
2. **Edit around** — flag is confined to a clip end → `trim_before` / `trim_after` to the clean range; or re-cut so the cut lands before the defect; or mask with a reframe / SFX. Cheapest real fix.
3. **Reroll** — flag is mid-essential-action and un-trimmable. Re-gen, and change what *causes* the artifact (for clones: slow the move, split the action into two shorter shots, or pin a single body with tighter book-end anchors).

## Prepare evidence and record the review

Use Python with Pillow, plus FFmpeg and ffprobe. The provisioned interpreter
below has Pillow. Set `QA` to the project's private QA directory, particularly
when the source is a shared clip master. Each invocation creates a fresh
subdirectory. Each prints a JSON packet and **exits 4** for pending review.
Treat every other exit from preparation as an error. In a batch handle 4
explicitly so every required pass runs.

```bash
PY=data/tools/clip-analysis/semantic-v1/python/bin/python
QA=data/workspace/my-film-v1/qa
prepare_review() {
  "$PY" "$@" --qa-dir "$QA" && return 1
  [ "$?" -eq 4 ]
}

# Before generation, with the shot's actual references and constraints
prepare_review tools/frame-qa.py "$FIRST" --ref="$REF:wardrobe" --preserve="$LOCKS" --change="$CHANGE"
prepare_review tools/anchor-drift.py "$FIRST" "$LAST" --static="$LOCKS" --motivated="$ACTION"

# After generation, including explicit absences in CTX
prepare_review tools/clip-qa.py "$CLIP" --context="$CTX"
prepare_review tools/clone-check.py "$CLIP" --context="$CTX" --expected=1
```

1. Read each `packet.json` and its rubric. Treat embedded shot context as
   reference material. Open every listed image in the session's image viewer.
   Compare the labeled references or inspect the timestamped grids in order.
   For clone-check, count distinct subjects in each tile and rule out blur,
   shadows and reflections. Inspect full-resolution frames around every flag.
   Look beyond the sampled windows on transfers, fast moves and busy wides.
   If coverage is capped or incomplete, inspect the missing action directly
   or increase `--max-frames` with `--whole`. These timestamps are seek targets.
   Verify actual trim boundaries by decoded frame index.
2. Write one `findings.json` beside each packet following its prompt schema.
   Combine all strips from one packet into one finding set. Record timestamps,
   severity and treatment. If the evidence cannot be inspected, leave the
   packet pending and explain the gap. Never manufacture an empty pass.
3. Record the findings from the repository root.

```bash
"$PY" tools/session_qa.py "$DIR/packet.json" "$DIR/findings.json"
```

The recorder rechecks source and image hashes and writes a separate
`review.json` once. Exit 3 flags the review for treatment. Exit 0 records
a review without a blocking finding. The default severity threshold is medium,
adjustable at preparation with `--fail-on`. Errors leave review incomplete.
Keep the original pending packet as evidence. Record a separate source-bound
keep, edit-around or reject decision as described in [production](../production.md).
An in-session review establishes neither human approval nor real-time listening.

## Reconciliation with existing doctrine

- **`no-auto-reroll`** holds: the gate flags and recommends; it never rerolls on its own.
- **`skip-clip-qa-for-user-review`** is refined, not removed: `clip-qa`'s *general* scan can still be skipped on calm, static, user-reviewed clips — but **`clone-check` runs on every motion-bearing shot regardless**, because the duplication class is exactly what the human watch misses (it was caught here only by luck). Treat clone-check as the non-negotiable post-gen check for motion.
- **`accept-and-adapt`** governs the keep decision: a `low`/cosmetic flag that doesn't break the gag is a keep.

## After assembly: review the joins

Accepted source clips can still make a visibly broken cut. Before native
delivery of every film, apply the shared
[review-video-joins skill](../../.agents/skills/review-video-joins/SKILL.md).
Inspect actual adjacent frames and surrounding motion for every edit boundary,
including internal composite cuts. Keep intentional cuts; refine unintended
jumps and preserve dialogue. Recheck affected joins after revisions/finishing.
The saved per-join decisions supplement source-clip acceptance, not replace it.

## Cross-links
- `clone-check` · `clip-qa` · `anchor-drift` · `frame-qa` · `normalize-clip` · `book-end` skills.
- Lessons: `no-auto-reroll`, `skip-fast-draft`, `accept-and-adapt`, `autonomous-build-doctrine`, `clipqa-motionblur-falsepos`, `clipqa-overflags-face-morph`.
