# AAH! HUMBUG! collaboration page

Start from the repository root:

```sh
node tools/ah-humbug/server.mjs data/workspace/ah-humbug-v1 4319
```

Open http://127.0.0.1:4319/ on this computer. The server augments the maintained generated status page at request time; rebuilding that page preserves collaboration fields. It binds only to loopback and exposes named reference assets and uploaded shot clips, not the workspace directory.

The private `collaboration/prompts.json` contains proposed motion prompts. Exact submitted image/motion prompts are saved separately to `collaboration/<asset-id>.json`; superseded saved records remain in `collaboration/history/`. Save conflicts are rejected rather than overwriting another tab. Unknown generation settings remain unknown.

Clip uploads go to `clips/flow-uploads/<shot-id>/` with unique filenames and sidecar receipts. They are unreviewed intake files, not clip-library imports or acceptance records. After the director supplies a batch, reconcile actual generation evidence, import through the maintained clip workflow, run project analysis and applicable private backup, then update scene status from review. The server does not call a generator, spend credits, approve footage or publish content.

The page offers the existing seven reference images, full prompts with copy buttons, per-image and per-shot submitted-prompt editors, clip uploads, original downloads and range-enabled playback. MP4 is preferred for browser playback; MOV support depends on the browser codec. The title is local and the sting normally reuses the mouth take.

Validation:

```sh
node --test tools/ah-humbug/server.test.mjs
```

Tests use a disposable workspace and cover saved prompt round trips, old-version retention, conflicts, unauthorized saves, clip byte preservation and seek ranges.

After closeout, keep the sealed archive read-only. Serve its retained master with `node tools/production/review-server.mjs data/workspace-archive/ah-humbug-v1/final/v4-4k 4319`. The editable collaboration server is for an active or restored working copy only. See `briefs/ah-humbug/restore.md` for source restoration and rebuild order.
