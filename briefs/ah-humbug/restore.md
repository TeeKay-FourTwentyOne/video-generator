# Restore and rebuild

The retained local release is `final/v4-4k/film.mp4`. Original and unused Flow takes are retained in the verified private clip backup. Restore into a new workspace; do not modify the sealed archive.

Use `npm run clips -- cloud fetch CLIP_ID` for a canonical clip, or `npm run clips -- cloud restore CLIP_ID data/workspace/NEW_COPY/ORIGINAL_RELATIVE_PATH` for path-based recipes. Preserve each historical clip ID and source path from the private edit manifests.

Restore the seven initial motion sources, the Tiny Tim take, and the revised S07 take needed by the retained recipes. The earlier S07 remains an alternative. The supplied reference images and exact submitted-prompt fields are retained privately; unknown Flow prompts/settings remain unknown.

Rebuild in historical order: `rough-cut.py`, `lettering-v2.py` and `rough-cut-v2.py`, `score-v3.py` and `rough-cut-v3.py`, then `score-v4.py` and `rough-cut-v4.py`. Later recipes deliberately reuse earlier picture segments. Change the workspace root to the new restored copy. macOS fonts and the system instrument bank are required by these recipes.

Prepare the local Lanczos 2160x3840 counterpart and use the maintained `film finish` path with `--defer-search-refresh`. The archived finishing map, delivery adapter and detailed shot manifest preserve the original inputs and ranges. This is a documented restoration route, not a claim of tested or byte-identical regeneration.

Recovery rehearsals and dependency audits were waived under the standing closeout policy. Final source hashes, original score/stems, references, recipes, edit decisions and QA remain retained.

## Catalog assets

- `clip_1838f0d6a985c2ba1a8218e5cbb7c78403059f17324c493f500178d19620ff01`
- `clip_1dd911a1a17d9206275d6c4eedb908a0d562829b61d4598e2a2bddb0984864c4`
- `clip_4f44e0296d94301175706d6c2c8e16102656a0704fdb8f94ad0a9283c9acd8c7`
- `clip_5c5fede6fe8d7e54209d67e13c6f3e276586b1b84bd77b06e8b659dfed4f18d8`
- `clip_663b609324c7269d8c5287e003347743d8f2dc999a1686a8fec6224d8dda72c0`
- `clip_66c9ffd0e72097b6a7f0bcb66bd10aa7716d5faf1527ec83fe89f19e5b8c423a`
- `clip_6bcccc0fd06525db77a6ef883754901437996f88f1cb2cb9495a0022d9d38393`
- `clip_78c0e82af2588089872fef0c7160d22ce63a9648700f04552aa6ce9b1c713b18`
- `clip_860233725e8ccdd4c4bec01f28af01d1ac22f5eb9bd9fe934b7319d65d2b5fea`
- `clip_95734d0a2821f5802ac25ab391708add6d00e1398663f7cf8c1c0e6b97c16128`
- `clip_a6a477dceb5dd9ad296109ec83e732d4b25f146ff19b71f188c239fff464bcc0`
- `clip_d203481ceea37bc9cf138ca1e2862bd4d19a63e79943d47495aea5bc39240b6e`
- `clip_d3cb44686bac732546231b4a126e612595912b3da758f8911eaa6608b07d3450`
- `clip_dca2c2314edc02eae0048d11a19bc55d3f83b6c329e6e945d6b0480f91385fe0`
- `clip_ddd774219d377a2fe1f8ef84d0a15c4ac35e0687714696f579ae1fd71218e736`
- `clip_dfca484c447f35f89950bd3d68f887b5c6f1a7bbe5c8cc3248f4c53d4cc7eaf9`
- `clip_f3cd4cb11f73d260c298abff132937211c9807d6f8978fcb5bd56d59a58e9460`
