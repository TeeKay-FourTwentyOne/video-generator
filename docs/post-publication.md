# Post-publication workflow

Entry point: [shared post-publication skill](../.agents/skills/post-publication/SKILL.md).
The four required outcomes are updated documentation, reviewed source commit and
push, a verified local archive, and a process improvement. Standard archive
retention keeps the final 4K edit locally and original clips in verified private
cloud storage. Closeout sync automatically offloads local clip copies; the separate
retention transaction removes superseded edit renders and mixes. This does not
upload the film, edit a platform description or buy generations.

## Establish the release

Read the current brief, user-edited description, latest delivery record and
project notes. Identify the exact published version, its SHA-256, format,
integer frame count and duration. If the version is genuinely ambiguous, resolve
that before marking an artifact as published; continue independent documentation
work meanwhile. Retain earlier creative intent under an explicit historical label.

Use a supplied or independently verified publication URL. Record the evidence:
`user-confirmed`, `public-page-verified`, or `supplied-processing`, as appropriate.
The date the user supplied it is a **recording date**, not necessarily the platform
publication date. A failed web fetch does not invalidate a user's confirmation.
Do not claim the local master hash matches the platform transcode.

Use the user's final description as the source of truth. For a YouTube link,
`node tools/production/published-page.mjs PROJECT_ID` reads the public page and
reports its title, publication date, length and whether its description equals
the canonical `description.md` (with or without that file's opening title
paragraph). A general page fetch usually returns only the title, so use this
before asking. `equal` or `equal-after-title` with a matching title and length
supports `public-page-verified` and the platform publication date; on `differs`
it prints the published text, which replaces the file. The request carries only
the public URL. If only a URL was
supplied and the requested changes cannot be recovered locally or from the page,
ask for the missing text; do not silently publish an old draft. Keep credit order,
hashtags, related links and wording. Every publication description ends with:
https://github.com/TeeKay-FourTwentyOne/video-generator

## Prepare documentation and the workspace

1. Update the canonical `briefs/<project-id>/production.json` from approved
   evidence: status, URL, exact released version, description hash and archive
   state. Generate the current README and index using
   [production records](production-records.md); retain original intent in the
   brief. Keep the workspace state `active` while synchronizing description
   copies in the next step; the synchronization helper requires that state.
   Once synchronization and local metadata are complete, use `archive-planned`
   with the active locator until the move succeeds.
   Prices and monetary figures stay in ignored local accounting. Do not copy raw
   runtime JSON into Git; [source privacy](source-privacy.md) defines the boundary.
2. Preserve old local description/delivery records in a dated release folder,
   then synchronize the current description copies and SHA-256 values. Record
   publication as a later event; do not turn earlier technical checks into
   retrospective artistic approval. Keep version history and media unchanged
   until the separate checked retention step below.
   `npm run records -- sync-description PROJECT_ID --dry-run` previews exact
   copy/hash changes; apply without the flag while the workspace is active.
   The helper preserves prior copies. After sealing, use `--check` only.
3. Check ledger entries and operation records for unfinished work. Reconcile
   known costs, retaining unresolved reservations. Do not query a provider or
   resubmit a generation merely to archive. If work is still writing, defer that
   workspace move and record what remains. Account credit is not film spend.
   Keep all contributing ledger paths in ignored
   `data/accounting/<project-id>/sources.json`, including earlier auditions.
   `npm run accounting -- data/accounting/PROJECT_ID/sources.json` produces a
   granular local report without changing the ledgers or making provider calls.
4. Record source clip IDs and restore instructions alongside the recipes. A
   preserved folder is not automatically a standalone rebuild; source clips will
   be in the private backup after offload. Prefer relative paths for new recipes.
   For historical hardcoded roots, document restoring into a new working copy.
   The director waived recovery rehearsals and dependency audits for this closeout
   offload; do not make either a prerequisite or request additional approval.
   Run `npm run clips -- analysis process-project PROJECT_ID`, followed by
   `npm run clips -- analysis process-project PROJECT_ID --check`, for all project
   clips, including unused takes and local renders. This uses the explicitly
   provisioned local profile and verifies immutable private library evidence;
   film-specific QA alone does not satisfy it. Resolve missing/failed required
   passes before marking closeout complete. Preserve model review states and
   optional pending passes. Stop the project's writers, record publication with
   its exact local master, then run
   `npm run clips -- cloud sync --project PROJECT_ID --post-publication`.
   This verifies the private backup and automatically deletes local clip masters
   and matching copies in the named workspace. Confirm its scoped receipt with
   `npm run clips -- cloud status --project PROJECT_ID`. This mirrors the clip
   library inputs and analysis; the sealed workspace archive is a separate local
   artifact, including the finished film and standalone audio. Source analysis
   happens before offload; a later edit must fetch its required clips first.
   A film rendered entirely locally (authored slides, programmatic frames) may
   have no catalog clips at all. Both commands then report `No catalog clips
   associated with this project`, the analysis one adding advice to import
   sources. For such a film that is the expected result, not a failed
   checkpoint: record that nothing was analyzed or offloaded, note that the
   archive is the only copy of its sources, and continue.
5. Stop only the named project's writers and preview servers. Choose final names
   for documentation snapshots and finish local metadata **before** hashing. A
   running generator, renderer or watcher can invalidate the snapshot.

## Move and verify one project

The helper requires Node 22+ on a POSIX filesystem and an existing
`data/workspace/<slug>/`. It has no network or package dependencies. Run from the
repository root, with one slug, never the entire workspace directory:

```sh
node tools/production/archive.mjs plan my-film-v1
node tools/production/archive.mjs apply my-film-v1
node tools/production/archive.mjs verify my-film-v1
```

`plan` is read-only and summarizes the inventory. `apply` takes a local archive
lock, writes `workspace-archive-manifest.json`, checks the source again, renames
the whole project to `data/workspace-archive/<slug>/`, and verifies the destination.
All remaining hidden files, exports, final masters, recipes, ledgers and QA move
intact. Offloaded clip sources remain in the verified private backup. The manifest
inventories content hashes, byte sizes,
permissions and directories; it excludes only itself. It detects later additions,
deletions, same-size edits and permission changes. It is an integrity record,
not a signature, dependency resolver or remote backup.

Existing destinations, symlinked paths and special files are refused. Resolve
dependencies deliberately; do not delete links just to make the command pass.
There is no cross-device copy/delete fallback. The move itself removes no files. An existing
empty destination is also a collision, not permission to reuse it. For an already
completed archive, run `verify`; do not create a numbered duplicate.

If a move fails, the source and seal remain for inspection; fix the cause and retry
only if verification still passes. If the process was interrupted, inspect both
paths and active processes before removing a stale `data/.workspace-archive.lock`
or an empty reservation. Never discard a nonempty destination. A post-move
verification failure leaves the destination intact for investigation. Report the
failure and locate the changed content; do not regenerate or replace the manifest
just to erase a mismatch.

After archival, verify the master hash, full decode and current delivery links
from the new location. Restart the loopback review server at the archive path if
continued review is useful; it serves `description.txt` along with the known
review artifacts. Inspect the generated links, not just the server's exit code.
Mark the public record's archive locator verified only after these checks pass,
then apply the standard retention step below and record its new inventory hash.
Regenerate current views. Rebuild and publish the status page before sealing; the
status builder refuses to write its default output into a sealed archive (use
`--out` outside the archive for a later page). `npm run records -- validate PROJECT_ID
--local-evidence` checks declared artifact hashes, dimensions, decoded frame
counts, description copies and the archive inventory; explicitly removed
intermediates must be absent and are not counted as newly decoded. It records no
new approval.

Keep any new Git/privacy logs or release receipts outside the sealed tree, for
example under ignored `data/release-receipts/<slug>/`. Do not run a QA script that
rewrites archived evidence. Future edits start from a verified copy in a new
workspace, restoring required clips from GCP. Outside the checked retention and
post-publication offload transactions, preserve the archive as it was closed out.
Original source takes, including rejected takes, remain in the private backup.

## Automatic clip offload during closeout

`cloud sync --project PROJECT_ID --post-publication` requires a published record,
one identified published master and its matching local file. Ordinary sync keeps
all local media. The closeout mode verifies the private bucket and every selected
remote object's SHA-256 metadata, MD5, length and generation, seals the complete
backup set, then removes the backed-up local clip bytes. It does not download a
recovery sample or inspect edit dependencies.

Deletion covers canonical masters in the project's collection/use set, including
unused takes, and byte-identical video copies inside its recorded workspace.
Final/finish delivery packages and declared artifacts stay local, as do unbacked
files, standalone audio, references, analysis and production evidence. Copies in
other workspaces are untouched. Shared canonical masters can be offloaded; later
work restores them with `npm run clips -- cloud fetch CLIP_ID`. For a path-based
recipe, use `cloud restore CLIP_ID data/workspace/NEW_COPY/ORIGINAL_RELATIVE_PATH`
to restore the copy into a new workspace before rendering.

The private transaction under `data/clips/cloud/projects/PROJECT_ID/offload/`
records every removed path, hash, size, mode and remote generation. It retains
before/after archive seals and the previous public record. If the workspace is
already archived, the command verifies the current seal, removes only matching
clip copies, verifies retained content and writes the revised seal and public
inventory hash. Run `npm run records -- build` afterward. Never manually reseal
an unexplained mismatch.

An interrupted command leaves a pending receipt and any staged files. After the
previous process has stopped, rerun the same closeout sync to reverify the remote
backup and resume the recorded rename/purge transaction. Do not discard receipts
or blindly clear a live writer's lock. A failed upload or mismatched backup never
triggers deletion. Repeated completed closeout syncs handle already absent media
through the verified backup set and report zero new removals.

## Standard retention: final 4K plus sources and records

The director's standing policy is to delete intermediate edits at archival and
keep the final 4K version. Apply this to the named project without asking again.
Respect a narrower retention instruction. If the exact final 4K is missing or
ambiguous, preserve the media and resolve that issue before deletion. Do not use
a filename alone to decide which master to retain, and do not clean older or
unrelated archives as part of another film's closeout.

Keep the final 4K file byte-for-byte and its delivery/description/review package
locally. Keep original generated shots and rejected source takes in the verified
private backup after offload. Retain original music and effects stems, reference
images, recipes, edit decisions, provenance, ledgers and QA locally.
Remove superseded full edits (including native review exports), debug copies,
assembly segments, unused finishing candidates and derived complete soundtrack
mixes. Keep reusable title/shot assets and original or processed source stems.
The cleanup command accepts video derivatives under `final/` and `finish/`, and
`soundtrack*.wav|flac|mp3|m4a` under `edit/`; it never recursively deletes a version
folder. Custom editor derivatives require an exact reviewed path, its SHA-256,
and a `derivativeClass` on that removal item. Supported classes are `render-cache`
for videos under `renders/`, `frame-cache` for PNG frames directly under
`render/<version>/frames/` or `renders/<version>/frames/` of a locally rendered
film whose authored sources are retained, `qa-render` for videos under `qa/`, and `complete-mix`
for `master*`, `mix-master*`, `soundtrack*` or `mono-test-*` audio files directly
under `audio/`. This includes the mixer's `mix-master-v1.premaster.wav`; it still
requires an explicit derivative class and the reviewed file hash.
The same `complete-mix` class accepts versioned `edit/mix-vN`,
`edit/mix-master-vN` and corresponding files directly under `audio/`, including
suffixes such as `-fixed`, with those audio
extensions and an exact reviewed hash. Names containing a `stem` component remain
protected. It also accepts the exact `audio/mix-vN/complete` filename with those
audio extensions, an explicit `complete-mix` class and a reviewed hash; neighboring
voice, music, effects and ambience files remain protected. Inspect the mixer
recipe before classifying a file as a complete mix.
A temporary full mix saved as `qa/temp-library-mix.wav` also requires the
`complete-mix` class and its reviewed SHA-256. Compare the hash with the
original mix receipt. This path rule excludes neighboring QA audio and stems.

A mixer can also write `complete-mix.wav` beside its stems under
`audio/stems/<version>/` (for example `v5-4k`, `v4-native` or `balance-r2-02`).
Only that exact filename qualifies in those directories. The same rule covers
`qa/<scene>-NN/mix-pass/` and a timing test with the same scene and version in
`qa/<scene>-NN/timing-test/audio/stems/<scene>-NN/`. Keep every individual stem
and the edited insert. For full-length test exports, verify the encoding recipe
or compare audio packet hashes before selecting `audio/tests/nativeNN` or
`nativerN-NN` (WAV or M4A), or `mix.m4a`, `mix-ms.m4a` and `roundtrip.m4a`
in `qa/revision-NN/assets/`. Each needs its own reviewed SHA-256 and explicit
`complete-mix` class. Retain the test results and diagnostic excerpts.

For Just One More (`dom-the-clown-part-3-v1`) only, seven legacy full mixes
qualify with the `complete-mix` class and a reviewed SHA-256. These are
`draft1/assembly0/mix.wav`, `edit/mix.wav`, `edit/mix-r1.wav`, `edit/motion.wav`
and the `mix/mix.wav` files under `motion`, `revise3` and `finish4`. Check the
edit recipes and sample counts before selection. Keep the individual stems.

Custom editor caches also accept exact hash-reviewed `edit/vN/NN-Sxx.mp4` or `NN-Txx.mp4`, `picture.mp4`, and `edit/vN-4k/counterpart.mp4` with `render-cache`. Reusable `title.mp4` and source files stay protected. `edit/vN/complete.wav` (or the same supported audio extensions) accepts `complete-mix`; adjacent score and stem files stay protected.

Original/source paths, per-shot stems, metadata and other locations remain
protected. These classes are review assertions, not permission to select every
file in a directory: retain reusable shot/title assets and inspect dependencies.

Use retained recipes and offload receipts to document restoration and rebuild
order. A deleted render may be an input to a later recipe: retain the source
inputs in the private backup and the recipes locally. A dependency audit is not
a closeout offload gate under the director's standing instruction.
Do not promise a qualified or byte-identical rebuild without testing one. If a
derivative is the only surviving source for the final edit, retain it and explain
the dependency. Keep historical hashes, delivery records and review events even
when their media is removed; past checks remain historical facts.

For an extended location, a removal item takes this form:
`{ "path": "renders/cache/pass.mp4", "sha256": "<reviewed SHA-256>", "derivativeClass": "render-cache", "reason": "Regenerable intermediate; source and recipe retained" }`.
The helper carries the class and verified hash through planning, quarantine,
resealing and purge. A missing or mismatched reviewed hash stops the operation.

Use the maintained helper with an explicit selection in ignored storage:

```json
{
  "schemaVersion": 1,
  "slug": "my-film-v1",
  "master": { "path": "final/v5-4k/film.mp4", "sha256": "<verified SHA-256>" },
  "dependencyReview": "Original inputs and recipes retained; regenerate native derivatives before finishing in a restored copy.",
  "remove": [
    { "path": "final/v4/film.mp4", "reason": "superseded edit" },
    { "path": "final/v4/segment-01.mp4", "reason": "assembly render" },
    { "path": "edit/soundtrack-v1.wav", "reason": "derived mix" }
  ]
}
```

```sh
node tools/production/archive-retention.mjs plan data/release-receipts/my-film/selection.json > data/release-receipts/my-film/retention-plan.json
node tools/production/archive-retention.mjs apply data/release-receipts/my-film/retention-plan.json data/release-receipts/my-film/retention
node tools/production/archive-retention.mjs purge data/release-receipts/my-film/retention
node tools/production/archive.mjs verify my-film-v1
```

Stop the project's writers/servers before planning. Inspect the exact paths and
hashes in the plan. The helper requires a verified existing seal and a matching
4K master. Apply fully decodes that master, rechecks the plan, moves only listed
files to a private quarantine outside the archive, verifies every retained byte
and permission, and writes a new seal. The original manifest and removal journal
remain in the receipt. Purge rechecks the new archive and quarantined hashes,
then deletes only the listed files; it is resumable. This transaction is an
intentional archive revision, not permission to reseal an unexplained mismatch.

An apply failure rolls back completed moves when possible. If interrupted,
inspect `transaction.json`, both manifests and exact file locations. Never delete
the receipt or blindly retry apply over it. Resolve a partial move by restoring
the listed quarantined files without overwriting conflicts and verifying the old
seal, or complete the verified transaction deliberately. Purge refuses an archive
that has changed. Keep the lock until an interrupted writer is confirmed stopped.
The old `.claude/skills/archive-workspace/prune.py` remains historical and must
not be used; it does not enforce this preservation and receipt contract.

After success, update `production.json` with the new archive inventory hash and
`retention: "removed-intermediate"` on removed video artifacts. Omitted retention
means retained, so a missing file can never silently pass local verification.
Keep their version, path, hash, frame data and review events. Historical preview
pages are evidence of the old versions; only retained deliveries remain playable.
Check the final master and its current links, run record validation, and report
the number of removed files and logical bytes reclaimed. Keep later receipts
outside the newly sealed archive. Source-clip deletion uses the automatic
post-publication sync mode above, with its own exact receipt.

## Commit and push source

Follow [the complete privacy procedure](source-privacy.md); these are checkpoints,
not replacements for that document:

1. Review the in-scope diff, description and metadata manually. Run the build and
   tests appropriate to any tooling changes. Preserve unrelated changes.
2. Enable the existing repository hooks. Run `privacy:worktree`, stage explicit
   reviewed paths, then run `privacy:check`. Review the actual staged diff.
3. Commit as the policy's TK-421 author **and** committer, with the active agent's
   permitted co-author trailer. Check the message as well as file content.
4. Fetch origin, inspect outgoing commits/files, run `privacy:outgoing`, and
   verify the pinned SSH command authenticates as TeeKay-FourTwentyOne.
5. Push the authorized ref, verify the remote SHA and final working tree, and
   record a receipt outside the archive. An accepted source push does not back up
   ignored media. If push fails, retain the archive and local commit, report the
   exact remaining action, and resume without repeating completed steps.

An explicit wrap-up request or an earlier commit/push instruction covers these
in-scope actions. Respect narrower directions. Do not add a redundant approval
gate, stage another project's work, bypass a failed privacy check, or upload media.

## Improve and report

Pick an observed friction point: stale descriptions, confusing version status,
hardcoded recipe roots, unreconciled costs, broken review links or unclear QA
claims. State the impact and a concrete change. For a larger change, leave a
handoff with target files, steps, compatibility/privacy boundaries and acceptance
checks. [Production-record organization](production-records-proposal.md) records
the completed pilot and remaining staged migration. Shared production behavior
belongs in shared docs;
harness-specific findings belong in dated `docs/harness/` notes and must identify
which harness was actually observed.

Report all four outcomes with links, commit/ref verification, archive counts and
hash verification, privacy scope and anything intentionally left local. Never
label the workflow complete while a requested step remains unresolved.
