# Production workflow for agents

The maintained path is a small, local-first production CLI and its MCP wrappers.
It was exercised by **Borrowed Light**, a 32.5-second portrait film. Film craft is
in [craft/](craft/core-workflow.md); executable behavior lives in
`tools/production/` and `mcp/video-generator/src/production/`.

## Start and plan

Use installed dependencies. `npm run build` compiles the MCP service; `npm test`
builds and runs offline production regressions. `npm run film -- doctor` checks
local tools and configured credential presence without sending a provider request.
No command installs packages. Node 22+, FFmpeg and ffprobe are required. Existing
Python QA tools additionally need their existing Pillow/NumPy environment.
The default MCP profile exposes nine `production_*` commands and read-only
`get_config`. Set `VIDEO_MCP_PROFILE=legacy` in the server environment and restart
the connection to expose the historical specialist tools. This is an intentional
compatibility change; film recipes and media remain in place.

```sh
npm run film -- init data/workspace/my-film-v1 "$AUTHORIZED_BUDGET_USD" "User-approved total allocation and scope" --project-id=my-film
npm run film -- plan data/workspace/my-film-v1
```

Choose the stable project ID before initialization and reuse it for later
workspaces, such as `my-film-v2`, and `briefs/my-film/`. Use at most 100 lowercase
letters or digits separated by single hyphens. MCP `production_init` accepts the
same optional `projectId` field. Initialization saves
`workspace.json` as `{ "schemaVersion": 1, "projectId": "my-film" }`, separate from
`budget.json`. It refuses to replace an identity or reset an existing ledger.

Assembly and provider polling resolve identity from `workspace.json`, then a
public production record whose workspace path matches, then the workspace folder
name. Explicit identity allows assembly before the public record exists. Any
disagreement between explicit identity and matching public records, or between
matching records, fails before catalog writes; malformed explicit IDs fail before
initialization writes anything. Existing workspaces and old init calls without
`--project-id` keep the public-record/folder fallback without creating metadata.
For those workspaces, create the canonical production record before first assembly.
This adds no migration: existing collection labels, use IDs, creation snapshots,
archives and financial ledgers are not renamed or rewritten.
Edit version names are project-wide: use distinct versions such as `v1` and `v2`
across workspaces. The project ID, edit version, segment index and evidence type
continue to identify each use; changing the workspace folder does not create a
new use identity.

Skim `docs/craft/field-notes/` for known provider behavior before writing anchors
and prompts. Then plan with conviction: the brief is a vision to push, and the
ledger is what makes pushing it affordable (see the creative stance in `AGENTS.md`). Write `film.json` in that workspace. Paths inside the plan are workspace-relative;
provider operation records and media stay ignored. The minimal shape is:

```json
{
  "schemaVersion": 1,
  "title": "A small film",
  "width": 1080,
  "height": 1920,
  "fps": 24,
  "shots": [{
    "id": "S01",
    "beat": "The character notices an empty socket",
    "frames": 168,
    "requestId": "S01-v1",
    "request": {
      "promptFile": "prompts/S01.txt",
      "firstFramePath": "refs/S01.png",
      "model": "veo-3.1-prod",
      "durationSeconds": 8,
      "aspectRatio": "9:16",
      "generateAudio": false,
      "resolution": "1080p"
    }
  }]
}
```

`frames` is the intended edit length, not the generated take duration. Local
animation can be another shot without a `request`; the edit references its source
file in the same way. The plan command is a dry run and does not reserve money.

Create source documentation under `briefs/<stable-project-id>/` following
[production records](production-records.md). Keep current status in the public
record and generate its README/index; keep original treatments labelled as
intent. Prices and monetary figures stay in the ignored workspace and
`data/accounting/<project-id>/`. Use workspace-relative paths for new recipes.

Before the first paid request, create the project's collaboration status page with
the shared `production-status` skill: write `briefs/<project-id>/status.json` (the
film in a paragraph, every scene with its beats as bullets, authored statuses, the
decisions waiting on the director, a dated log), build it with
`python3 tools/production/status-page.py <project-id>` and publish the generated
page where the director can comment. Update and republish it after each batch
and after each round of comments; statuses are authored, never inferred from files,
and no prices appear on it.

## Spend and recovery

```sh
npm run film -- submit data/workspace/my-film-v1 S01
npm run film -- poll data/workspace/my-film-v1 S01 --wait   # keeps polling the same operation, never submits
npm run film -- status data/workspace/my-film-v1
```

The shared Veo client requires `budgetFile` and `requestId`, including when invoked
through `submit_veo_generation` or `create_job`. It reserves integer microdollars
under an exclusive filesystem lock before network access. Same ID + same request
recovers the existing operation; changed input refuses. Different attempts need
different IDs. A concurrent writer can receive a lock error; inspect status and
retry the local command after the writer finishes. Never remove a live lock.

Unknown transport outcomes retain the full reservation. A crash after provider
acceptance but before the operation is saved is inherently ambiguous: inspect the
private provider logs, recover the operation if possible, and do not automatically
POST again. Polling is separate and can continue across process restarts.
Finished filtered/empty outputs are terminal failures. Seeds record intent but do
not guarantee identical regenerated pixels.

### Creation-time metadata

Every maintained Veo, MiniMax, Runway and Google Omni submission writes an immutable private
`operations/<request-id>.request.json` after reservation and **before authentication,
uploads or generation**. Failure to save it prevents the generation call. The
snapshot preserves the exact prompt (including whitespace), requested model alias
and resolved model ID, effective settings/defaults, seed when known, reference
roles/hashes/sizes and available dimensions/durations, provider/API endpoint and
version, request fingerprint and UTC capture time. A provider-selected seed or
hidden model version stays unknown. These records do not promise deterministic
regeneration.

Polling uses that saved request, even if prompts, reference files or `film.json`
controls subsequently change. Keep the shot's request ID to retrieve that attempt;
use a new ID to generate a different take. Recovery preserves the original
snapshot and creation time. The operation journal retains the provider operation
ID; the asset receipt connects the snapshot hash to the clip ID and output hash.
Legacy operations without snapshots retain their existing evidence labels and
unknowns; polling does not invent a creation-time snapshot for them.

The full snapshot is also retained with the master under
`data/clips/<clip-id>/generations/<snapshot-sha256>.json`. A privacy-filtered
projection in `catalog/clips/` includes prompt/model/settings and reference hashes;
credentials, operation IDs, local paths and accounting do not enter that public
record. Private prompts that cannot be published remain intact in the ignored
snapshot. See [clip metadata and verification](clip-library.md).

The maintained Google image route records the same creation evidence for anchors,
plus a hash-linked asset receipt and any provider-reported model version in the
usage record. A new provider adapter must capture equivalent evidence before its
first generation request. For external generation, preserve the original
creation record and import it with `clips import --snapshot=...`. Local renders
instead need their recipe/tool version, settings and source hashes; do not invent
a model or prompt for deterministic work.

The current adapter qualifies GA Veo 3.1 Quality/Fast, 9:16 or 16:9, 720p/1080p,
and exact 4/6/8-second durations. Old bare aliases resolve to GA. Unsupported
variants fail locally; changing capabilities needs current official documentation
and an explicit qualification test, not just a new model string.

MiniMax H3 and H3 Max use the same plan, submit, poll and ledger commands. Set
`provider: "minimax"` explicitly on each MiniMax request; the default remains Veo.
`doctor` reports MiniMax credential presence only. See [MiniMax setup and API
contract](minimax.md) for the request shape, input charges and task recovery.
The adapter has offline coverage and a successful read-only authentication check;
real outputs and actual billing still need a separately authorized generation audition.

Runway Gen-4.5 text/image-to-video and Gen-4 Turbo image-to-video also use this
workflow with `provider: "runway"`. Their native MP4 output is silent. Use
`runway-account` for a read-only credit check and `reconcile-runway WORKSPACE SHOT_ID`
to reconcile a matching terminal task's reported credit cost. See
[Runway setup, supported controls and recovery](runway.md).

Google Omni 1.2 Flash uses `provider: "google-omni"` for native 720p generation,
visual references and uploaded-video or conversational editing. It reuses Google
authentication and reserves bounded input/output token costs before submission.
Use `recover-omni` for an uncertain interaction and `reconcile-omni` for consistent
saved usage. Offline validation does not establish live account access or output
quality. See [Omni setup and supported modes](google-omni.md).

`image WORKSPACE request.json [more.json ...] [--reconcile] [--spacing=N]` exercises
the existing Google image provider with up to three references, bounded output
tokens, and the adapter's conservative local reservation per request. The JSON has `id`,
`aspectRatio`, `output`, `promptFile`, and `refs` (relative paths). It saves usage
metadata and never retries or replaces an image automatically. Several request
files run in order, spaced ten seconds apart by default, because the endpoint
answers HTTP 429 to rapid batches; the batch stops at the first failure and names
what completed. `--reconcile` reduces each reservation to the list-price estimate
from the usage record it just saved (`tools/production/image-rates.mjs`, rates
dated in the file); `reconcile-image WORKSPACE IMAGE_ID` does the same later for one
request. A rejected request with no usage record is reconciled by hand with the
response as evidence.

For authorized legacy audio or image helpers without ledger support, reserve
the allowance before the request. Reconcile only from saved
usage or billing evidence, and distinguish a token-price estimate from an invoice:

```sh
npm run film -- reserve data/workspace/my-film-v1 audio-budget "$AUDIO_ALLOWANCE_USD" audio "Authorized external audio"
# After the authorized request, with saved billing evidence
npm run film -- reconcile data/workspace/my-film-v1 audio-budget "$EVIDENCED_SPEND_USD" "Saved usage totals and dated provider rates"
```

`tools/veo-budget.py` and its historical pots remain intact for older productions;
they are not the budget authority for this new path. Do not count two ledgers as
two allocations. The unbudgeted `execute_project` bulk executor now refuses before
paid prompt generation; migrate its shot descriptions into an explicit film plan.

## Review and edit

Provider polling returns a stable `clipId` and repository-relative master path in
`data/clips/`. Search existing footage with `npm run clips -- search QUERY` before
buying or copying a source. Use the [shared clip library](clip-library.md) for local
imports, public metadata and usage analytics; full originals stay in that library.

Every import writes a durable private analysis request. After each batch, run:

```sh
npm run clips -- analysis process-project my-film
npm run clips -- analysis process-project my-film --check
```

This includes unused project takes and clips referenced by recorded uses. The
maintained `film assemble` and `film review` commands register reused/local edit
sources, process the project, and require verified extraction before creating a
delivery/review package. Existing matching runs are reused. A missing default
profile or failed required pass stops the command with retained diagnostics;
recover analysis rather than generating another take. Custom editors must run
the same checkpoint explicitly before delivery and closeout.

Configure the machine's default once, after explicit local model provisioning,
with `clips analysis configure-default PRIVATE_PROFILE.json`; see
[project analysis](clip-analysis.md#automatic-project-checkpoint). Raw analysis
stays private. `needs-review` output is extracted evidence, not human acceptance;
optional unprovisioned passes remain visibly pending. Run any authorized private
cloud sync after analysis with `npm run clips -- cloud sync --project PROJECT_ID`
so the new evidence is included in the project's backup set. Project scope
includes unused takes and clips referenced by use records, with separate
completion receipts; whole-library sync remains available without that option.

For a generated continuation, extract the chosen moving frame by decoded index:

```sh
npm run film -- join-anchor data/workspace/my-film-v1 "$CLIP_ID" 156 refs/S05.png
```

This local command writes the PNG and a hash-bound `.png.json` provenance record.
The preceding edit ends at frame 155 (`endFrameExclusive: 156`); the continuation
normally starts at frame zero. It refuses overwrites and out-of-range frames.
Review the actual generated boundary with `tools/seam-check.py`; an exact anchor
does not guarantee either visual or motion continuity.

When revisiting a location after intervening action, use anchor-drift's
`--mode=return-shot --elapsed-action="Describe what happened between these shots"`.
This checks persistent identity, wardrobe and set details without demanding the
same pose. The elapsed action must be explicit; unexplained changes still count
as violations. Keep `across-cut` for adjacent frames and `within-clip` for anchors
that the generator must interpolate. Neither adjacent mode accepts that allowance.

Use the [clip acceptance guide](craft/clip-acceptance-gate.md) for in-session
visual review. Do not use Sonnet, another external reviewer or an automatic
fallback. The four Python helpers prepare private evidence offline. They need
no review allowance, credentials or usage reconciliation. Exit 4 leaves
review pending. Inspect every image, including dense motion windows, and
record findings with `tools/session_qa.py`. Keep the separate editorial
decision in `qa/` with its source hash and exact frame range.

```json
{
  "sha256": "SOURCE_SHA256",
  "decision": "edit-around",
  "startFrame": 12,
  "endFrameExclusive": 180,
  "notes": "Trim the unmotivated initial gesture; transfer is coherent in this range."
}
```

Write `edit/v1.json` with the final frame ranges:

```json
{
  "schemaVersion": 1,
  "segments": [{
    "shotId": "S01", "clipId": "clip_<full-sha256>",
    "inFrame": 12, "frames": 168,
    "decisionFile": "qa/S01.json"
  }],
  "audio": { "path": "edit/score.wav", "sha256": "AUDIO_SHA256" }
}
```

```sh
npm run film -- assemble data/workspace/my-film-v1 v1
npm run film -- review data/workspace/my-film-v1 v1 --overlay
```

Assembly checks input hashes and accepted frame ranges, refuses an existing
version, preserves source media, encodes local segments, and verifies full decode,
dimensions and actual decoded frame count. When an edit introduces a source the
library has not seen (a local render, a reversed or graded copy of a take, a
finishing counterpart), `assemble`, `review` and `finish` register it, analyse it
and, if that first pass reports the project incomplete, run the checkpoint once
more before deciding (since 2026-11-24; until then the first command refused with
"Project clip analysis is incomplete" and the agent had to run
`npm run clips -- analysis process-project PROJECT_ID` and repeat it, observed on
November and three times on Out of Office). A refusal after the second pass is a
real failed or missing required pass: inspect the named report.
Concatenation durations come from cumulative frame boundaries, not rounded MP4
duration metadata, so fractional-millisecond segment lengths retain exact timing.
It records each segment's clip ID,
source frame range and delivered output hash in `catalog/uses/`. Legacy workspace
`source` plus `sha256` edits are still supported and are imported during assembly.
`final/v1/film.mp4`, `delivery.json`,
and `review.html` form a native review package; `--overlay` adds `film_debug.mp4`,
a frame and timecode burn for review notes in source time. Failed/incomplete versions remain
inspectable; choose a new version after fixing the cause. The review page can be
opened locally or served on loopback with byte-range support for native seeking:

```sh
node tools/production/review-server.mjs data/workspace/my-film-v1/final/v1
```

The server prints its loopback URL and serves only the review package's known
filenames. Stop it with Ctrl+C. A generic server without HTTP byte ranges may play
the opening but leave shot buttons and the scrubber unable to seek.

### Review the joins before delivery

Every film gets an assembled-edit join pass before its first native delivery.
Use the shared [review-video-joins skill](../.agents/skills/review-video-joins/SKILL.md):
enumerate actual frame boundaries (including inside composites), inspect the
adjacent source frames and dense motion context, and review at normal speed.
Intentional hard cuts and cuts to black remain intentional; refine unintended
pose, expression, movement or exposure jumps. Try closer source trims or remove
an unnecessary cut before considering a short local motion blend. Protect speech,
lip-sync, essential action and any locked material. Frame-match scores rank
candidates; they do not establish a natural performance or artistic approval.

Keep per-join decisions, before/after windows for material repairs, exact frame
recipes and preservation checks under `qa/joins-VERSION/`. Recheck affected
boundaries after revisions and at the finishing resolution. Record unavailable
playback/listening honestly. This is part of the production workflow, not a new
automatic continuity claim by `assemble` or `review`.

After publication, the [closeout workflow](post-publication.md) uses
`clips cloud sync --project PROJECT_ID --post-publication` to verify the private
backup and automatically offload local clip copies. Final deliveries and unbacked
files remain local. Recovery rehearsals and dependency audits are waived for this
closeout mode. Keep ordinary production-batch sync nondestructive, and complete
source analysis before offload.

The present editor supports hard cuts, optional per-segment black fades
(`fadeInFrames` / `fadeOutFrames`, frame counts inside the segment, length
preserving) and a single prepared soundtrack. Make composites, typography,
crossfades or elaborate sound mixes as explicit local source assets first, using
existing craft tools. Keep their recipes alongside the
production. This keeps the core edit contract small and makes each transform
reviewable. Final audio needs loudness/peak checks and listening; the CLI does not
claim artistic approval or automatically upscale/publish.

When the director authorizes the finishing master (the 4K), prepare each base
source's higher-resolution counterpart yourself (a native re-render at the target
size, or an upscaled copy you have reviewed), map the counterparts by base clip
ID, and let the maintained editor cut the approved edit again:

```json
{ "schemaVersion": 1, "counterparts": {
  "clip_BASE_SOURCE_SHA256": "clips/S01-4k.mp4",
  "clip_OTHER_BASE_SHA256": "clip_COUNTERPART_SHA256" } }
```

```sh
npm run film -- finish data/workspace/my-film-v1 v2 v2-4k --sources=edit/finish-v2.json
```

Use `--defer-search-refresh` with `finish` to complete project analysis without rebuilding the whole-library search index. Required media checks are unchanged; refresh search separately when needed.

`finish` reads the verified `final/v2/delivery.json` and refuses a changed base
hash, an existing output version, a missing counterpart, or a counterpart whose
frame count, frame rate or aspect ratio differs from its base source; all
counterparts share one frame size, never smaller than the base. It registers the
counterparts in the project collection (kind `derived`), runs the analysis
checkpoint, cuts the same integer frame ranges and fades from the counterparts,
and copies the base delivery's audio stream unchanged, never re-encoded or
trimmed. It verifies full decode, dimensions, the counted frame total and audio
identity (the coded packet digest and the decoded PCM digest must equal the
base's), writes the normal `delivery.json` beside the video with the base
version and hash, the per-segment counterparts and hashes and a `finishing`
block, carries the base's `description.txt` copy so `sync-description` finds the
new master through the record's artifact entry, records each counterpart use
(`finish/<version>`) and imports the master as a `delivery` clip. It performs no
upscaling and no provider calls: a counterpart is whatever the agent prepared and
reviewed, and `review` builds a package for the finished version like any other.
Add the `finishing-master` artifact to the public record with
`deliveryRecordPath` and `descriptionCopyPath` beside the video
(maintained since 2026-11-03, after RETAKE's private recipe; House Special's
audio-only revision would use the same route with same-size counterparts).

Deliver the publication text with the finishing master, before publication. Write
`briefs/<project-id>/description.md` in the project's convention: a hook in
the film's own voice, one line on what it is and how to watch it, the
fictional-interface or AI-generation disclosure where it applies, the credit
block naming each model and tool actually used, related links, tags, and the
repository URL last. Set `descriptionPath` and each delivered artifact's
`descriptionCopyPath` in the record, run
`npm run records -- sync-description PROJECT_ID`, and include the text in the
delivery notes. The director edits it; the post-publication wrap-up records the
final wording. The description is part of the 4K delivery, not of the wrap-up
(standard since 2026-11-03, RETAKE).

Record delivered artifact hashes, rational fps and frame-derived durations in
the public production record. Add dated technical/review events without inferring
listening or artistic approval. Run `npm run records:check` and, when local media
is available, `npm run records -- validate PROJECT_ID --local-evidence`.

`tools/production/mix.mjs WORKSPACE MIX_JSON NEW_WAV [--report=JSON]` prepares the
single soundtrack from frame-addressed tracks: native Veo audio trimmed to the same
frames as the picture segments and placed at their edit frames, local score and
foley files, per-track gain, fades and high/low-pass, summed without normalization,
then a static gain to a target integrated loudness and a true-peak limiter. The
report records EBU R128 measurements before and after mastering; listening stays a
separate human step. `tools/production/score.mjs CUES_JSON NEW_WAV` renders
deterministic local pad, bell, air, tick and servo cues. `recipes/borrowed-light-score.mjs` is the original
film score; `recipes/borrowed-light-finish.py` makes the optional local title and
fades with existing Pillow/FFmpeg. Both preserve earlier versions. The finishing
recipe accepts an existing font and never downloads one.

## Interfaces and compatibility

For a published film's documentation, source commit/push, workspace archive and
process improvement, follow [post-publication.md](post-publication.md) and the
shared `post-publication` skill. `tools/production/archive.mjs` provides a local
plan/apply/verify procedure that first preserves the entire named workspace.
Then use `archive-retention.mjs` for standard retention: keep the verified final
4K and original sources, remove reviewed intermediate edits and mixes, preserve
their metadata, and verify the updated seal. Follow the dependency and receipt
procedure in the post-publication guide; active production preserves all versions.

MCP: `production_doctor`, `production_init`, `production_plan`, `production_status`,
`production_image`, `production_submit`, `production_poll`, `production_assemble`,
`production_review`, `production_finish` call the same CLI implementation. Author film/cue/edit JSON
through the host's local file tools; use the CLI for allowance reconciliation.
In the legacy profile, `resume_job` resumes a known operation without generating
a new one. The existing creative primitives remain available there. Their schemas
are not a promise that every historical production route is currently qualified.
See [architecture.md](architecture.md) and [repository-review-2026-10.md](repository-review-2026-10.md).

The legacy Claude client rejects Sonnet and has no default. Legacy operations
require separate authorization and a specific Opus or Haiku model ID supplied
by the caller, `VIDEO_CLAUDE_MODEL` or local `claudeModel` configuration. This
client is outside the in-session review workflow. For direction checks, run
`tools/motion-direction.py` locally without `--vlm` and interpret the optical flow
and annotated image in the active session.
