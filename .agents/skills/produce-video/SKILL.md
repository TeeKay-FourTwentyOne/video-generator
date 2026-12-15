---
name: produce-video
description: Produce or revise a film in this repository, from shot planning through budgeted generation and a native review export.
---

# Produce a film

Use `docs/production.md` for the executable workflow and manifest examples.
The same implementation is exposed by `npm run film -- ...` and MCP
`production_*` tools. Work from the repository root. No harness-specific agent
or provider SDK is required.

This is an artistic project. Treat the brief as a vision to push, not a
specification to satisfy: make the craft choices with a point of view, let the
material that comes back change the plan where it is better than the plan, and
bring ideas the brief did not ask for, marked as yours. The ledger, the gates and
the check-ins exist so that boldness is affordable, not to replace it.

Make the film's intent and continuity concrete before buying motion: stable shot
IDs, what changes in each shot, what must stay fixed, and the sound that makes the
change legible. Choose shot scale, duration and local/generated technique for the
beat. A generated clip is raw material; the edit is the film.

Use the user's active authorization for scope, aspect, duration, budget and
providers. Initialize one all-in budget per authorization. Include images,
audio and storage in that pot. Never reinterpret leftover money from another film
as permission. An existing authorization is not a reason to ask again.

Use `docs/production-records.md` for `briefs/<project-id>/`: one canonical brief,
an allowlisted public record and generated current views. Keep prices, budget
amounts and itemized charges in ignored local accounting. Preserve unknowns;
delivery checks do not establish listening, artistic approval or publication.

Create the project's status page at planning time with the shared
`production-status` skill (`briefs/<project-id>/status.json`, built by
`tools/production/status-page.py`, published for the director's comments) and
keep it current after every batch and every round of comments.

Check `docs/craft/field-notes/` for known behavior of the models you are about to
pay for. Inspect anchors before generating. Submit one planned attempt per shot, preserve
the request ID, and poll the existing operation. An uncertain submission retains
its reservation; recover from its record before considering another attempt.
Choose retakes deliberately based on reviewed defects and remaining budget.

Preserve creation-time metadata for every generated source. Maintained clients
freeze the exact prompt, requested/resolved model, effective settings and seed,
reference hashes and API identity before submission; polling retains the private
snapshot with the clip master and adds a privacy-filtered catalog entry. Verify
that receipt when reviewing a take. For any outside generation route, capture
the same evidence at creation and import it with `clips import --snapshot=...`
(see `docs/clip-library.md`). Never infer a hidden model or label a later film
plan as the submitted request. Local renders have no model prompt unless one was
actually used; preserve their recipe and source hashes instead.

After each import/generation batch, run `npm run clips -- analysis process-project
PROJECT_ID`, including unused takes and local renders in the project collection.
Maintained assembly/review processes analysis automatically; custom editors must
run the checkpoint explicitly. Before delivery, repeat with `--check` and resolve
missing/failed required passes. Use the provisioned local default profile; see
`docs/clip-analysis.md`. Extraction and model `needs-review` states do not establish
human acceptance, silence or artistic approval.

For acceptance, use `docs/craft/clip-acceptance-gate.md`: technical decode,
contextual visual review, dense inspection of motion/transfer windows, then a
keep/edit-around/reject decision tied to the source hash and clean frame range.
Do not use Sonnet. Review visuals yourself in this session without any paid
review API. Run frame-qa and anchor-drift before motion, clip-qa for general
anomalies and clone-check on every shot with subject motion. These local tools
return exit 4 with a pending packet. Open every image, inspect suspect frames
at full resolution and record findings with `tools/session_qa.py` as described
in the gate. Leave missing or uninspected evidence pending. No automatic rerolls.

Build an integer-frame edit with explicit source/audio hashes into a new version.
Before every film's first native delivery, apply the shared
[`review-video-joins`](../review-video-joins/SKILL.md) skill to the assembled edit,
including boundaries inside composites. Inspect exact adjacent frames and motion
context, refine unintended jumps with trims first, and preserve deliberate cuts.
Recheck affected joins after editorial changes and at the finishing resolution.
Keep the per-join decisions and preservation evidence in the private workspace;
individual clip acceptance does not establish continuity of the assembled edit.
When the director authorizes a finishing master (the 4K), prepare and review the
higher-resolution counterparts, then cut the master with
`npm run film -- finish WORKSPACE BASE NEW --sources=MAP.json` (same frame
ranges, base soundtrack copied unchanged, uses recorded). Deliver the publication
text with it, before publication: `briefs/<project-id>/description.md` in the
project's convention, linked from the record and synced to the master's copy
(`npm run records -- sync-description`). See `docs/production.md`.
Deliver the native review film, local review player, remaining defects, budget
estimate/reserves, and verification evidence. Distinguish frame inspection and
computational audio checks from full playback/listening. Preserve sources and
alternates. Publication, source commits, and requested finishing are separate
actions governed by the user's authorization and `AGENTS.md`.

When the user requests the post-publication wrap-up, use the shared
`post-publication` skill and `docs/post-publication.md` to update documentation,
commit/push reviewed source, archive the final 4K and original sources, remove
verified superseded edit renders under the standard retention policy, and record
a process improvement. Preserve every version during active production.
