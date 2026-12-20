# Just One More · Cut and restoration notes

The [published short](https://youtube.com/shorts/a-R14v3mwvU) closes the loop between [The Usual](../the-usual/brief.md) and [House Special](../house-special/brief.md). Its first and last images come directly from those films’ 4K frames. The full local master is `final/v4-4k/film.mp4`. Its hash in the [production record](production.json) identifies the upload source. YouTube encodes its own copies.

## The cut

The photographic draft established the room, the five views of the pie and the motor. The first motion draft replaced the temporary voices with the waiter and Dom in one take. Dom walks toward the camera after “home.” Keep the refrigerator out of the apartment entrance and the couch shot. His first look reveals it in the kitchen.

The second motion draft tightened the wipe, the wake and the pan. A second view of the closed refrigerator replaces the return to the sock. The room hum rises by 6 dB under the falling glass and stays up from the sock onward. The last shelf shot uses a new performance of the dying light. The sound holds until black.

For the release the director removed S11b. The six-frame flash cuts directly to Dom asleep. The motor bridges the cut for 30 milliseconds. The 4K finish preserves the native cut’s frame ranges, fades and encoded soundtrack.

| Frame at 24 fps | Picture |
| --- | --- |
| 0 | The Usual, frame 647 |
| 501, 630, 703, 792 | Visits to the shelf for 48, 24, 12 and 6 frames |
| 715 | Closed refrigerator for 36 frames |
| 798 | Sleeping Dom |
| 868 | Eyes open |
| 884 | Door closes |
| 934 | Pan from the empty couch |
| 1032 | Dissolve to the closest pie |
| 1100 | Bulb and motor out together |
| 1145 | Footsteps in the alley |
| 1212 | House Special, frame zero |

## Restore into a new working copy

1. Verify the sealed archive named in the record. Leave it read-only. Copy the retained recipes, references, stems, receipts and edit decisions into a fresh private workspace. Keep the project ID and use fresh edit version names.
2. Resolve the base IDs from `edit/v4.json` or the project’s `edit/v4` catalog uses. The private `final/v4-4k/delivery.json` maps base IDs to finishing IDs. The same finishing IDs appear under `finish/v4-4k` in the catalog. Use `npm run clips -- cloud fetch CLIP_ID` for each required original or counterpart. Verify the SHA-256 of each file before relinking a recipe. Unused takes are in the project collection.
3. To revisit the timing, follow `motion/cut.py`, `revise3/edit.py` and `finish4/cut.py` in order. Use the retained versioned timelines to avoid replaying old writes. Recreate any missing complete mixes with the corresponding mix recipes and stems. The restaurant beds came from The Usual. Check relative paths before running historical scripts. For the unchanged soundtrack, the retained master has the same AAC packets as v4.
4. For a new finish, use the retained counterpart mapping or prepare the sources with `finish4/up.py`. Check the first and last frame against the canonical images. Run project analysis and review any revised joins. No byte-identical rebuild has been tested.
