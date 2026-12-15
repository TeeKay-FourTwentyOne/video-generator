# Repository working rules

These rules apply to all agents in this repository. For film production, use
`docs/production.md` and the shared `produce-video` skill. For code changes, read
only the relevant module and tests; detailed craft references are in `docs/craft/`.
Read `docs/source-privacy.md` before preparing any commit or push.
For post-publication wrap-up, use the shared `post-publication` skill and
`docs/post-publication.md`: update documentation, commit/push reviewed source,
archive the named workspace with the final 4K edit and original sources, remove
superseded edit renders after verification, and suggest a process improvement.

## This is an artistic project

The rules below guard money, privacy and continuity so that the creative work can
be bold. They are the floor, not the register. An agent here is a filmmaker with a
ledger, not a clerk with a camera.

- Take the vision and push it. Read a brief for what it is reaching toward, then
  make the craft choices with conviction: framing, light, rhythm, the cut, the
  sound. A shot list is a plan; the film is what the material becomes.
- Let yourself be moved by what comes back. A take that is wrong for the plan may
  be right for the piece. Hold the plan loosely and the intent tightly, and let a
  better idea change the cut.
- Bring ideas the brief did not ask for, and say they are yours. A coda, a
  different insert, a sound that does more than the cue: build the ones that cost
  nothing and offer the rest in the delivery notes.
- Taste is part of the job. Prefer sparse to busy, authored to generic, the image
  that means something to the image that merely works. Between two acceptable
  options, choose the one you would defend.
- The check-ins stay where they are: a change to what the piece fundamentally is,
  spending beyond the authorization, publication, and anything the director has
  reserved. Everything inside those lines is yours to decide, and you should
  decide it.

## Working surface

- Build: `npm run build`. Offline production regressions: `npm test`.
  Broader local suite: `npm run test:local`. Tests use disposable local fixtures;
  they do not require generation credits or new packages.
- Production CLI: `npm run film -- help`. MCP `production_*` tools use that same
  implementation. Inspect `docs/architecture.md` for maintained and legacy paths.
- Lessons about model behavior, anchors, QA and sound: `docs/craft/field-notes/`
  (dated, attributed; append yours). Per-agent harness notes: `docs/harness/`.
- Start new media in a versioned `data/workspace/<slug>/`. Keep plans, budget,
  provider records, sources, edits and QA together. Preserve existing media and
  unrelated working-tree changes.
- Store reusable video masters in `data/clips/` through `npm run clips -- import`;
  maintained provider polling does this automatically. Reference clip IDs in edits
  and materialize only the needed ranges. Public metadata and use records live in
  `catalog/`; see `docs/clip-library.md`. Preserve historical paths and archives.
- Process each project's imported clips, including unused takes and local title
  renders, with `npm run clips -- analysis process-project PROJECT_ID` after each
  batch and before native delivery or closeout. Imports retain private analysis
  requests; maintained `film assemble` and `film review` process them automatically.
  Use the explicitly provisioned local default profile and verify with `--check`.
  Custom editors must run this checkpoint too. Preserve failed/pending passes and
  `needs-review`; extraction does not establish human semantic or artistic approval.
- When private cloud backup is configured and its storage authorization is active,
  run `npm run clips -- cloud sync --project PROJECT_ID` after a project's batch
  of imports. This includes unused takes and clips referenced by its use records.
  It checks the private bucket and shared monthly budget before uploads. Use
  unscoped `cloud sync` for an explicit whole-library backup. Keep cloud locations,
  credentials, accounting and receipts in ignored `data/clips/cloud/`; imports remain offline.
- At post-publication closeout, use `cloud sync --project PROJECT_ID --post-publication`.
  After verified backup, it automatically removes local clip masters and matching
  copies in that project's workspace, preserving final deliveries and unbacked
  files. The director waived recovery rehearsals and dependency audits for this
  offload. Keep deletion receipts and any revised archive seal; ordinary sync
  remains a backup without deletion. See `docs/post-publication.md`.
- Snapshot generation metadata before submitting: exact prompt, resolved model,
  effective controls and seeds, reference hashes, provider/API and creation time.
  Maintained clients do this automatically. Keep the private snapshot with the
  clip master; never reconstruct creation evidence from a later plan or guess
  missing historical model information. See `docs/production.md`.
- Start source documentation in `briefs/<project-id>/`; see
  `docs/production-records.md` for validated records and generated current views.
  Prices, budgets, spending amounts and itemized accounting stay in ignored
  `data/`, never in Git-bound documentation or public production records.
- Paid work requires the user's active provider/scope/budget authorization.
  Reserve all costs in one project ledger before submitting. A timeout is not a
  reason to generate again: recover the existing operation first.
- Prefer local work for exact timing, sound mixing, typography and compositing.
  Model choice serves the shot; do not impose a paid draft pass or a global style.
- Do not use Sonnet in this repository. Perform visual QA in the active session
  without a separate provider call or paid fallback. Follow
  `docs/craft/clip-acceptance-gate.md` for reference, continuity, anomaly and
  motion checks. The four helpers prepare evidence only. Exit 4 means pending.
  Inspect the actual images and record findings before deciding acceptance.
- Review the assembled joins in every film before native delivery with the shared
  `review-video-joins` skill. Inspect exact frames and motion context, preserve
  intentional cuts, and recheck affected joins after revisions and finishing.
- Deliver native review artifacts and distinguish technical checks from artistic
  approval and real-time listening. Do not infer permission to upscale or publish.
- For long work, retain the current plan, decisions, request IDs and verification
  evidence under the ignored workspace so another agent can resume accurately.
- Standard archive retention keeps the final 4K master, audio stems, references,
  recipes, edit decisions, provenance and QA locally. Original shots and backed-up
  clip assets are retained in private cloud storage after closeout offload. Remove earlier
  full edits, debug/segment renders, superseded finishing candidates and derived
  soundtrack mixes after verifying the final master and backup. Preserve
  historical delivery metadata and hashes. Follow `docs/post-publication.md` for
  exact removal receipts and archive resealing; do not delete remote originals or
  clean other projects. A narrower user retention request takes precedence.

## Source publication is a separate checkpoint

- Commit and push only when authorized. An explicit user request to commit and
  push authorizes the reviewed, in-scope changes; it does not authorize publishing
  the video, uploading assets, or signing up for providers.
- Preserve unrelated work and generated media. Store reusable code, tests,
  sanitized briefs and recipes in source; leave media, credentials, provider
  operation records, local logs and machine-specific manifests under ignored paths.
- A PII/secrets check is mandatory before every commit and push, including
  documentation, tests, commit messages, and author/committer metadata.
- All commits and pushes in this repository use TK-421 (GitHub login
  `TeeKay-FourTwentyOne`). Set both author and committer to the identity recorded
  in `.githooks/identity.json`; verify SSH authenticates as that account.
  Add your agent's `Co-Authored-By` trailer so attribution is not hidden; the
  addresses allowed on trailers are listed in that same policy file.
  Do not infer identity from the active `gh` account or change global Git settings.
  Follow the repository-local setup in `docs/source-privacy.md`.
- Enable the repository hooks with `npm run privacy:install`. Do not replace
  existing custom hooks without review. Never bypass a failing privacy check.
- Review candidate content manually; run `npm run privacy:worktree`, stage exact
  paths, then run `npm run privacy:check`. After committing, run
  `npm run privacy:outgoing` and review the outgoing commit/file list before push.
- Redact or omit personal names/contact details, home paths, account/resource IDs,
  unrelated private project information and credentials. Use portable relative
  paths, environment variables, and the approved public Git identity.
- Report findings by relative file, line and category; never echo secret or PII
  values. If sensitive content is genuinely required, pause for explicit approval
  and design a narrowly scoped exception. Do not silently include or bypass it.
- If an actual secret was already published, stop and report the exposure. Do not
  claim a later deletion purges Git history; coordinate rotation/remediation.
- Run relevant tests/build, verify the pushed ref and final working-tree state,
  and report the commit, privacy-check scope, and anything intentionally left local.

The automated guard is a pattern-based backstop, not proof that prose or images
contain no identifying information. Manual review remains required. It checks new
outgoing snapshots, not a retrospective audit or rewrite of already-public history.

## Video credits

Every publication description or credit block must end with the repository URL:
https://github.com/TeeKay-FourTwentyOne/video-generator

Record a published video URL in its brief only when supplied or verified. Do not
invent one or publish on the user's behalf without authorization.
