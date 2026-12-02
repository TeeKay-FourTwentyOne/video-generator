# Google Gemini Omni video API

The maintained film workflow supports `gemini-omni-1.2-flash` through Google
Cloud Interactions with `provider: "google-omni"`. Veo remains the default.
The adapter uses existing Google authentication and Node fetch; no additional
SDK or API key is needed. The contract was checked 2026-12-01. Offline validation uses mocked transport
and synthetic media. The authorized UNDER GLASS production then returned three
ten-second landscape clips: one text-to-video request and two first-frame
continuations. All passed native-format and full-decode checks, and their saved
token usage reconciled consistently. These are list-rate estimates, not invoices.
Other modes and broader model quality remain separately qualified.

## Setup and first request

Use the existing `veoServiceAccountPath` in ignored `data/config.json`. Keep
credentials private. `doctor` checks configuration presence, not API access.

```sh
npm run build
npm run film -- doctor
```

After creating an authorized workspace and ledger following
[production.md](production.md), add this shot to `film.json`. Set the film canvas
to the matching aspect ratio and its frame count for the intended edit length.

```json
{
  "id": "S01",
  "beat": "The lamp comes on",
  "frames": 192,
  "requestId": "S01-omni-v1",
  "request": {
    "provider": "google-omni",
    "model": "gemini-omni-1.2-flash",
    "promptFile": "prompts/S01.txt",
    "firstFramePath": "refs/S01.png",
    "durationSeconds": 8,
    "aspectRatio": "9:16",
    "resolution": "720p",
    "generateAudio": true
  }
}
```

```sh
npm run film -- plan data/workspace/my-film-v1
npm run film -- submit data/workspace/my-film-v1 S01
npm run film -- poll data/workspace/my-film-v1 S01 --wait=300
npm run film -- reconcile-omni data/workspace/my-film-v1 S01
```

`plan` is local and does not reserve or submit. MCP `production_plan`,
`production_submit` and `production_poll` use the same CLI. Only `submit` buys a
new generation or edit. Every attempt requires its own stable request ID.

## Supported controls

| Mode | Request fields and limits |
| --- | --- |
| Text to video | Omit media fields; 3–15 whole seconds |
| Image to video | `firstFramePath`; 3–15 seconds |
| First/last frames | `firstFramePath` and `lastFramePath`; 3–10 seconds |
| Visual references | Up to six `referenceImagePaths`; up to three `referenceVideoPaths` for 3–10-second output, or one for 11–15 seconds; each reference video at most three seconds |
| Uploaded-video edit | `sourceVideoPath`; source and output durations must match, 3–15 seconds |
| Conversational edit | `previousRequestId` naming a completed Omni attempt in the same workspace; preserve duration and aspect ratio |

Output is native 720p, 24 FPS, 9:16 or 16:9, with audio. Set these explicitly in
production. Defaults are eight seconds and 9:16. An optional unsigned 32-bit
`seed` is recorded without promising identical regenerated pixels.

Frame anchors cannot be mixed with references. Editing permits up to two
reference images and no reference videos. An uploaded source and a previous
request cannot be combined. `mode` is normally inferred from these fields;
if supplied, it must match `text-to-video`, `image-to-video`,
`reference-to-video` or `edit` as appropriate.

Inputs are local PNG/JPEG/WebP stills or H.264/H.265 MP4 videos, at most 20 MB
each, with dimensions from 256 to 4096. The encoded request is capped at 64 MB.
Anchors and edit sources must match the planned aspect ratio. Reduce or crop
sources explicitly; preparation never changes their bytes. Role instructions,
ordered reference hashes, dimensions, sizes and durations enter the snapshot.

Audio-reference inputs, voice editing, extension, upscaling and silent-generation
controls are not enabled. The separate recurring-voice and local finishing
workflows remain available. Unsupported fields fail before authentication or
generation. See Google's [reference limits](https://aistudio.google.com/docs/omni#limitations),
[first/last-frame contract](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/video/generate-videos-from-first-and-last-frames)
and [editing contract](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/video/edit-videos).

## Conversational editing

After polling S01 to a complete local clip, add a new shot/attempt:

```json
{
  "id": "S01_EDIT",
  "beat": "The same performance in a green room",
  "frames": 192,
  "requestId": "S01-omni-edit-v1",
  "request": {
    "provider": "google-omni",
    "previousRequestId": "S01-omni-v1",
    "prompt": "Change the walls to green. Preserve the performance and camera movement.",
    "durationSeconds": 8,
    "aspectRatio": "9:16",
    "resolution": "720p"
  }
}
```

The adapter resolves the parent's saved interaction ID, creation snapshot and
downloaded source hash. It will not infer a parent from a shot label or mutable
prompt. The parent must be complete before planning the edit. Each edit reserves
a separate attempt and retains its own original output.

Google Cloud retains stored interaction state for seven days. Expired local
parents fail before a new POST. If Google has already removed the state, polling
reports that failure without creating a replacement. An explicit new edit using
the preserved video file is a separate request; it does not recreate the original
conversation. [Cloud state retention](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/capabilities/interactions).

## Budget and usage

`estimatedUsd` in an Omni plan is a conservative reservation, while
`videoOutputEstimateUsd` is only the expected video-output component. The
reservation covers the model's full input context, including parent history,
plus all capped output tokens at the highest applicable modality rate.
`maxOutputTokens` defaults to the expected video tokens plus 8192 tokens of
headroom. A supplied cap must leave at least 1024 tokens above the expected
video and fit the Cloud model limit. It is sent as
`generation_config.max_output_tokens`, which also bounds thinking.

The bounds and rates are dated in `production/omni-spec.ts`. Inputs and outputs
use inline delivery, so this adapter performs no additional GCS uploads or
output-storage writes. Tax is excluded. Normal project backup retains its own
storage accounting. [Token cutoff behavior](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/thinking)
and [official pricing](https://cloud.google.com/model-garden/pricing#gemini-omni).

`reconcile-omni` uses a matching terminal poll receipt and requires complete,
consistent input/video/text/thought token counts. Missing, contradictory or
unknown modality accounting retains the reservation. Reconciliation reports a
dated list-price estimate from provider usage, not an invoice or an automatic
refund. Filtered and incomplete results may still have chargeable usage.

## Persistence, recovery and media checks

The transport uses the fixed Google Cloud `v1beta1` global Interactions endpoint
with `background: true`, `store: true`, `stream: false`, and inline MP4 delivery.
It pins the submitting Google project for later polling. Google credentials go
only to its authenticated endpoint; provider-supplied download URLs are not
followed. Each call has a 120-second timeout and there are no automatic POST
retries. [Cloud request and response contract](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/video/generate-videos-from-text).

Each request retains these private records:

- `operations/<requestId>.request.json`: immutable creation snapshot, written
  after reservation and before authentication or generation.
- `operations/<requestId>.json`: reservation identity, Cloud project, interaction
  ID, token quote and submission/recovery state.
- `operations/<requestId>.poll.json`: normalized status, usage and output hash;
  excludes inline payloads, input echoes and reasoning text.
- `operations/<requestId>.asset.json`: source hash, clip ID, byte count and probe.

A repeated identical submit returns the existing interaction or repairs its
ledger linkage from the journal. Changed inputs fail. An uncertain request with
no saved ID requires provider evidence and explicit recovery:

```sh
npm run film -- recover-omni data/workspace/my-film-v1 S01 INTERACTION_ID "Evidence matching this interaction to the original attempt"
npm run film -- poll data/workspace/my-film-v1 S01
```

Recovery reads the original snapshot, requires the same Google project/model,
rejects duplicate interaction ownership, and performs only a GET. The supplied
evidence must establish prompt/attempt identity; model identity alone cannot.
There is no claim of server-side idempotency. A timeout retains the reservation.

Polling extracts video only from `model_output`, rejects missing/ambiguous
outputs, and stops on terminal failures or unsupported continuation. MP4 bytes
are decoded under a size limit and saved without overwriting existing files.
Before import, the adapter verifies hash, dimensions, duration, frame rate,
audio presence and full decode. Invalid output stays available for inspection.
Successful import uses the shared clip catalog and private analysis intake;
project analysis and backup follow the normal production checkpoints.

## Validation and remaining qualification

`npm test` builds the adapter and exercises synthetic-media validation, budget
guards, authentication ordering, lost responses, concurrent submissions,
recovery, project binding, expired parents, output integrity, catalog ingestion
and usage reconciliation. These checks establish local behavior only.

The first live production, [UNDER GLASS](../briefs/under-glass/brief.md), exercises
text generation and two chained first-frame continuations at ten seconds, 16:9,
1280 by 720 and 24 fps, with native audio. The director found both joins
noticeable after the first local correction. It introduced a two-frame softness
pulse at the first join, and the magnitude-only heuristic missed an abrupt
change from forward motion to a lateral pan at the second. First-frame matching
therefore does not establish motion continuity. A subsequent local revision
smooths signed camera motion and outgoing texture across both boundaries;
normal-speed playback, listening and director approval remain separate checks.

A further authorized audition should test repair/edit mode, a longer dialogue
performance, and multiple visual references. Inspect accepted
frame ranges, identity, lip sync, edit locality and sound at normal speed before
using a take. Google quality claims do not substitute for that review.
