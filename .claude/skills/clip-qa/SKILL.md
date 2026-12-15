---
name: clip-qa
description: Scan a generated video clip for visual anomalies (object materialization, ghost limbs, morphing, impossible trajectories, flicker) in the current session. Use after any Veo generation and before splicing — catches the kind of glitch that ffmpeg's scene/freeze/black-frame detectors miss.
allowed-tools: Read, Bash
---

# Clip QA

Veo and similar generators occasionally produce glitches that look smooth in motion but fall apart when you examine frames — a mop that flies into a hand without a thrower, fingers that merge, objects that flicker in and out. These can't be caught with ffmpeg metrics; they require actually looking at the clip.

Run the sampling tool with the actual shot intent, including anything that must remain absent. Inspect the labeled grid for discontinuities. Check full-resolution frames on either side of a suspect timestamp before recommending a trim.

```bash
python3 tools/clip-qa.py "$CLIP" --qa-dir "$QA" --context="A janitor reacts to an empty wall. No mop visible."
```

Preparation exits 4 with a pending packet. Inspect every listed image in this session and record findings with `tools/session_qa.py` per `docs/craft/clip-acceptance-gate.md`. Use `--qa-dir` for private workspace evidence. No review API or automatic acceptance.

Use `--context-file` for a saved prompt or `--frames` to adjust the sample count. The default is 8–24 frames at roughly 0.3 second intervals.

## Example in-session findings

```json
{
  "subject_action": "one-sentence summary of what happens",
  "anomalies": [
    {
      "timestamp_range": [0.15, 0.75],
      "severity": "high",
      "description": "A mop handle materializes in the janitor's hand at t=0.15s then vanishes by t=0.75s."
    }
  ],
  "clean_ranges": [{"start": 2.86, "end": 5.87}],
  "recommendation": "trim_to_clean"
}
```

Verify the clean range by decoded frame index before splicing.

## What to look for

- **Object materialization / vanishing** without a plausible source or exit (the canonical Veo glitch).
- **Ghost / partial objects** — things flickering, half-rendered, transparent.
- **Impossible trajectories** — objects flying between positions without continuous motion.
- **Object count changes** — items that split, fuse, or multiply unexpectedly.
- **Anatomical anomalies** — extra/missing limbs, merged fingers, limbs clipping through solids.

## Known limitations

- **Background props becoming visible by character motion may be flagged as "materializing."** If the plate has a crate or lamp that's initially behind the character and becomes visible when they move, check whether the prop was occluded. Mitigation: include persistent background details in the context string ("a crate with a reading lamp sits near the back door throughout the shot"), or ignore low-severity anomalies in the output.
- **Severity is somewhat variable** — the same glitch may be rated "high" on one run and "medium" on another. Trust *presence* of anomaly more than the specific label. For automation, `--fail-on=any` is more reliable than `--fail-on=high`.
- **Single-clip only** — doesn't compare across shots. Continuity breaks *between* shots are the splice tool's job.
- **Misses subject duplication during motion.** A clone / ghost-twin / merge — Veo briefly rendering a SECOND copy of the same subject as they stand or cross frame — lives ~0.5s inside a fast-motion window, and this tool's even cadence + motion-tolerant prompt reads it as normal motion and lets it through (validated: it missed the MINE TOO shot6 clone). **That class is `clone-check`'s job** (motion-gated dense sampling + a high-recall duplication prompt). Run `clone-check` alongside this on any motion-bearing shot.
- **Cadence tradeoff** — very brief glitches (<0.1s) between samples may be missed. Increase `--frames` if you suspect sub-100ms artifacts.
- **Semantic fuzziness** — A reviewer may call a mop a "broom" or "cleaning tool." Use the timestamps, not the object names, for downstream automation.

## Integration with other skills

- **`veo-draft`** — scan every Fast draft before committing to Quality. If `--fail-on=high` triggers, iterate the prompt rather than spending on Quality.
- **`splice`** — scan both inputs before splicing. Normalize bars first (`normalize-clip`) so geometry is already consistent when you scan. Use `clean_ranges` to drive `--cut-b` trims.
- **`frame-edit`** — after generating a Veo continuation from an edited handoff frame, scan it. A mis-interpreted reference can produce glitches at the start of the clip.
