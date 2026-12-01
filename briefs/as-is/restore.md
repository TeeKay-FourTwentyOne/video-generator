# As Is — retention and restoration

The released master is `v4-4k`: 2160 × 3840, 1031 frames at 30 fps. Its exact
identity is recorded in [production.json](production.json). The archive keeps
that master, its delivery package and published description, all original and
prepared audio stems, reference images, recipes, edit decisions and QA evidence.
Earlier full edits, assembly segments, disposable review clips and complete
soundtrack mixes are superseded; their metadata and hashes remain historical.

Original motion, unused derivatives and the seven prepared 4K counterparts are
in the verified private clip backup. The public catalog retains their identities
and uses; local offload and retention receipts remain private. Recovery rehearsals
and dependency audits were skipped under the standing closeout policy. A tested
or byte-identical rebuild is not claimed.

For a revision, first verify the archive and copy retained project material into
a new workspace. Preserve the sealed archive. Restore only the clips needed for
the intended change:

```sh
node tools/production/archive.mjs verify as-is-v1
npm run clips -- cloud fetch CLIP_ID
npm run clips -- cloud restore CLIP_ID data/workspace/NEW_COPY/ORIGINAL_RELATIVE_PATH
```

The `as-is` catalog use records under `finish/v4-4k` identify the seven prepared
counterparts; `finish/v4-4k-underlying` identifies the six original motion clips.
The retained delivery record and `edit/finish-v4-4k.json` map counterparts to
shots and paths. Native source-frame maps preserve the 24-to-30 fps sampling.

The retained private recipes cover the paper-free edit, closing graphic animation,
legal subtitles, C audio cleanup and local Lanczos upscale. Restore the relevant
inputs before running those recipes. Rebuild a removed native delivery or complete
mix when a recipe needs it; do not treat an absent intermediate as a missing
original. Start a new output version, preserve the retained soundtrack when the
change is picture-only, and verify timing, audio and joins again. Do not rerun
generation or initialization scripts as a restoration shortcut.

The published description and actual credits are preserved in
[description.md](description.md).
