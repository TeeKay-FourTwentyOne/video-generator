# Restoring December 2026

[Released film](https://youtube.com/shorts/6JcrBnJeyO8) · [Cut and cues](brief.md) · [Publication record](README.md)

## Start with the master

Verify the sealed copy from the repository root with `node tools/production/archive.mjs verify december-v1`. The local file `data/workspace-archive/december-v1/final/v5-4k/film.mp4` is the released edit. Its SHA-256 is `91ab4f0b35e9106662cfeb0ee372cc7d61113cbfd31871c9019e5f63029059d1`. The same file is the last delivery in the clip table.

For changes, start in a new versioned workspace. Copy the retained recipes, references, edit decisions, audio, notes and delivery metadata there. Keep the archive and its manifest untouched. The archived `public-record.json` captures the state before the move. [production.json](production.json) has the current archive seal and retention status.

The private backup includes all 48 catalog clips, including unused takes. In an authorized checkout, use `npm run clips -- cloud fetch CLIP_ID` for a missing library master. Use `npm run clips -- cloud restore CLIP_ID data/workspace/december-v2/restore/shot.mp4` for a separate file, substituting a fresh destination. Check each restored file against the SHA-256 following `clip_`. The take labels below correspond to `operations/<take>.asset.json`. Plate and finish paths are relative to the original workspace. `notes/publication/source-map.json` ties these names to the shot uses and segment hashes.

## Picture

All ranges are inclusive and zero-based at 24 fps. The 4K column gives the actual frames used from each finished clip. The courtyard pan has already lost its first two frames in the 4K copy.

| Shot | Timeline | Native input | Native frames | 4K input | 4K frames |
| --- | --- | --- | --- | --- | --- |
| T | 0–35 | `plates/T-2026.mp4` | 0–35 | `finish/v4/T.mp4` | 0–35 |
| A1 | 36–93 | `plates/A1.mp4` | 0–57 | `finish/v3/A1.mp4` | 0–57 |
| A2 | 94–129 | `D-A2-02` | 27–62 | `finish/v3-native-colour/A2.mp4` | 27–62 |
| B1 | 130–201 | `plates/B1.mp4` | 0–71 | `finish/v3/B1.mp4` | 0–71 |
| B2 | 202–249 | `plates/B2.mp4` | 0–47 | `finish/v3/B2.mp4` | 0–47 |
| B3 | 250–309 | `D-B3-04` | 2–61 | `finish/v3-native-colour/B3.mp4` | 2–61 |
| B4 | 310–429 | `D-B4-03` | 7–126 | `finish/v3-native-colour/B4.mp4` | 7–126 |
| G1 | 430–507 | `D-G1-01` | 0–77 | `finish/v5/G1.mp4` | 0–77 |
| G2 | 508–579 | `D-G2-01` | 2–73 | `finish/v5/G2.mp4` | 0–71 |
| C1 | 580–639 | `plates/C1.mp4` | 0–59 | `finish/v3/C1.mp4` | 0–59 |
| C2 | 640–747 | `D-C2-01` | 19–126 | `finish/v3-native-colour/C2.mp4` | 19–126 |
| C3 | 748–831 | `D-C3-02` | 6–89 | `finish/v3-native-colour/C3.mp4` | 6–89 |

Use `final/v5-4k/delivery.json`, `edit/timeline-v5-4k.json` and the saved finishing records together. The original assembly copied ten encoded segments from the previous cut and added two new upscales. Those assembly segments are disposable. To cut again, trim the 4K clips above in presentation order. For the ten shots carried over from v4, follow the 4K editor’s frame trims, presentation timestamp reset, square pixels, fades where specified, and H.264 medium preset at CRF 16. Preserve 2160 × 3840 limited-range Rec.709. `recipes/up5.py` documents the two new upscales and `recipes/assemble5.py` the final concat and stereo AAC encode at 256 kb/s.

## Sound

Use the eight stereo float32 stems listed in `audio/stems/v4-native/mix.json` in their saved order, omitting `complete-mix`. Sum them at 48 kHz with unity gain. Insert `audio/stems/v5-4k/insert.wav` immediately before sample 860000. Its 300000 samples include the edge blends. The result has 1664000 samples per channel. This reconstruction matched the original uncompressed WAV hash at closeout.

The private helper `recipes/restore-sound.py` uses NumPy and SciPy to verify the WAV in memory. Run it with `--out` and a new WAV path in a working copy to save the reconstructed audio outside the archive.

For a different mix, `recipes/mix4.py` documents the wool trim and `recipes/insert5.py` the revised ambience and the six receding steps. The stand-alone bread study includes a crust sound that the director removed. Keep the wind, wick and hall air from the released insert. Check the PCM against the audio hash in `edit/v5-4k.json` before encoding.

Historical scripts assume the original working root and some expect prior mixdowns or encoded segments. Adapt paths and recreate those inputs in the working copy. An end-to-end video rebuild has not been tested.

## Clip IDs

### Generated takes

| Take or file | Clip ID |
| --- | --- |
| `D-A1-01` | `clip_f6d78895d0ce178552941b3d6823884061a6224abefe11ef415833ec9cf843c1` |
| `D-A1-02` | `clip_e617b0ac28ab355219df93c5dbd3978bcb1ef6eb9ffc935d2b8703f14368a4b5` |
| `D-A1-03` | `clip_c0786cfb8c32ca492e59dbaf7263b9aff310b5980f71140cfe954fe4b6dd26b1` |
| `D-A2-01` | `clip_39003aef2d9f458b1e2c4785c1b762c9489508643386b332a9500d45d33c8838` |
| `D-A2-02` | `clip_1ed640013208d34092ac907652386fd33a92ab44119629aca13e685121c11cc7` |
| `D-B1-01` | `clip_d826e65b0f50b1b87e61db713018ac8e53b88d49add9af8ff4ced8c13404f68e` |
| `D-B3-01` | `clip_f67a9bfcaa0ca3bc42971af738e1a97454c21a8f9c1880cc5801464a82aeea45` |
| `D-B3-02` | `clip_815ff88a064304c0e35e26e18bade9309599e4d4f81069525ad2775cf3ac1e60` |
| `D-B3-03` | `clip_f97ffeb6494e209d51f678e74e74750c31a8bef51fb22c9c412565d954419a23` |
| `D-B3-04` | `clip_d2e4cf2bbe27be77755c0a6d9ea116ccd2c3b607ac000fab3172721ce03d0103` |
| `D-B4-01` | `clip_f8aad53796fbc5fdc5192ea62acac25e77b4d6b8016f7657c87f695de9a934a9` |
| `D-B4-02` | `clip_0ac9b4091e2c26ca5040c04834dec8375f8046ac09a49164dfa42a80898dd1ba` |
| `D-B4-03` | `clip_90b463c2f083e61be96037d891891cdfa5160b4a06d95ee0eca53fef2e522f6a` |
| `D-C2-01` | `clip_da5cea07a03455ac4212b8c6cf40cd3f334b23629deb416555222beaff97713d` |
| `D-C2-02` | `clip_6d5f934b989e6557409f0b5ac8f6044146cf174aa7422b3cbfef0313e8a44b39` |
| `D-C3-01` | `clip_e860e3532a0a219e1b57962c5e5d6870d25bd78276f6793d08e4b0db2b14b3ce` |
| `D-C3-02` | `clip_088656c4cd84dd796e6c1c0e7481ba97708b0fdd91b70ec9dcbde9306754a0ec` |
| `D-G1-01` | `clip_2c3c8b4b115c94f00e58107a5ecf5791d7bbb83afc06b800a947d8f92f111436` |
| `D-G2-01` | `clip_3f60b90168eb420bc85771eedff8623195834d1a7aeb846a6e12cb4b7442a090` |

### Plates and 4K counterparts

| Take or file | Clip ID |
| --- | --- |
| `plates/A1.mp4` | `clip_510aae9c721381621e4c8bdfe1b1172c5b527ca1896de61e983ef87a93c22db9` |
| `plates/B1.mp4` | `clip_2ec0b51b7c6bdf101a7663ea1c7486c63714b43443989b69986be72b84fc1759` |
| `plates/B2.mp4` | `clip_e38b0de17e5fa70f454efe8c3882e1bf043885878055791371329044c6b125a8` |
| `plates/B4.mp4` | `clip_64e2dda92d40b4e242a5df71e9c229e3a3886d33ecc8f3419c9372d3749c581d` |
| `plates/B4m.mp4` | `clip_41460ecf430ad60088b641530e5ecc4f3c0df879e4a7436872b905eaeb6aabe8` |
| `plates/C1.mp4` | `clip_a6ac83ffb2ffb1ad1eedae81d4bcf2202caefd13003d211d01caeb9ba7a9200c` |
| `plates/T-2026.mp4` | `clip_90d4d9ea3ace4039661f9994efe68db42b713f1a793a47b05117a28451583162` |
| `plates/T.mp4` | `clip_66ce5c8dac24a3d245052da60da10b9e0fa6b6dc25438e5af32665c2c7236e2a` |
| `finish/v3/A1.mp4` | `clip_35f912baf18cddf16cbc31064771039994f573f8b53c1c3a3214b239c9d82cfc` |
| `finish/v3/A2.mp4` | `clip_707d58f410e72930a786797a112387f36654278c4db13eec8717c89ca89053b4` |
| `finish/v3/B1.mp4` | `clip_876651b6f1d0a959dadf15ed7e6116a2729574c53b1961135bcbffa41034d77c` |
| `finish/v3/B2.mp4` | `clip_c7a38770baaf6036ddcf7990bf6e5f9e706491b8f8066a1e03558a2e38d9d265` |
| `finish/v3/B3.mp4` | `clip_09a264ebb7d00f9ce5a9d01f1cb9116ee09933a7f062c0fa62f72d9c47fb7598` |
| `finish/v3/B4.mp4` | `clip_33a2250c018f522b7fb836fd5dbaa4a5a29fa1196433f17dfa99d43d605f5cf2` |
| `finish/v3/C1.mp4` | `clip_c02a784a0c1c0f3058a8a824cd5acb8d55893f7967872bb8ef0e86e11d9e07da` |
| `finish/v3/C2.mp4` | `clip_289d647d7de6ea6821ce383a1a500df6a888b7959e958a251ece6fb107b312a2` |
| `finish/v3/C3.mp4` | `clip_e43e5ea856f3b0e832486fa11e708cca2ae019d61cb8acf573e657085745264a` |
| `finish/v3/T.mp4` | `clip_fe3fe203c8435c1c733ef3fad722232605f917f440c06d88e65532b1cf04ddc4` |
| `finish/v3-native-colour/A2.mp4` | `clip_868276d4bffc3bde77cd6bdc147affb968580ef6e9d691e6f6fe13b7002e0a30` |
| `finish/v3-native-colour/B3.mp4` | `clip_87fbf7dedcb810ca1203e0925fd9d98224eb1e8c62b44aec5be7d20c2ee1a61b` |
| `finish/v3-native-colour/B4.mp4` | `clip_f933810e0bb0c9cea973f8d185661e95261b0ab7ebbeb595258dca16dea1d189` |
| `finish/v3-native-colour/C2.mp4` | `clip_c32cefd65d8f3586345d59ab933787f4a80a7712eef58432949080916d1ada26` |
| `finish/v3-native-colour/C3.mp4` | `clip_fd1cc8b027a760d6b49e98c5d5fb63694a14d2b6c66eb18bc2039b77da607257` |
| `finish/v4/T.mp4` | `clip_760f6cb01f525efc0acae79c6960b85433f7344f3a2a4762a75915998c60d419` |
| `finish/v5/G1.mp4` | `clip_ae6e0fca6447d5a22c1cdf80545f5fb9c21370f9b212360e7d8dceb748e4ef40` |
| `finish/v5/G2.mp4` | `clip_b6a9ed8899a73fbd590487c1acb272d0ee5bd9f3ac1e8466a44822ed045dd6ac` |

### 4K deliveries

| Take or file | Clip ID |
| --- | --- |
| `final/v3-4k/film.mp4` | `clip_070b87eab84f44d0e5a0eb2e0d78119b0f97be21fdc9a72e7917170000f90f16` |
| `final/v4-4k/film.mp4` | `clip_6353ec2ee5bbba4223ea62fe1ff11b896ae9900ff35885bb021421b0ba6f7479` |
| `final/v5-4k/film.mp4` | `clip_91ab4f0b35e9106662cfeb0ee372cc7d61113cbfd31871c9019e5f63029059d1` |
