# The Usual · Edit and restoration notes

The published cut is 648 frames at 24 fps. The first image comes from frame 569 of the original 4K *House Special*. On the next frame Dom moves again. The opening composite uses the stage continuation’s first 80 frames after the borrowed image. Only the first 67 frames of that composite appear in the cut.

| Shot | Timeline start | Source start | Frames | Performance |
| --- | ---: | ---: | ---: | --- |
| S01 | 0 | 0 | 67 | Stage continuation |
| R02 | 67 | 0 | 103 | Menu B |
| R03 | 170 | 4 | 125 | Pie presentation |
| R04 | 295 | 0 | 134 | Tasting |
| R05 | 429 | 0 | 49 | Upright tin B |
| R06 | 478 | 0 | 98 | The next booth |
| R07 | 576 | 0 | 72 | Seated bow C |

Frame numbers start at zero. Cut from the dip to the taste while the cream is still visible on the fingertip. A small shift in hand position survives the angle change. The waiter already has the tin upright after the nod. At frame 443 the pie touches Dom’s nose and the room erupts. The cutaway conceals the removal of the tin. One dip of the head and a turn of the palm end the film.

The score takes C, A-flat and F from the music box in *House Special*. Its last answer begins at frame 607. The sound edit combines the restaurant performances with the original pie effect. The 4K finish reuses the approved AAC stream. The packet and decoded sample comparisons both matched.

## Restore for a revision

Work in a new copy of the verified archive. Use the catalog’s recorded shot ranges and clip IDs to fetch the required private sources. The source and finishing reports identify the seven selected takes, the stage composite and the corresponding 4K clips. Preserve the original reports and keep the catalog’s alternate takes available.

For a fresh assembly, use the retained sound recipe and four stems, the integer edit and the finishing map. Recreate intermediate shots before finishing. The opening also needs the retained *House Special* master. Verify the rebuilt timings, handoff frames, laughter onset and soundtrack before making changes. The full picture has not been reconstructed from backup.

## Sound recipe

Run `python3 tools/the-usual/mix.py INPUT_WAV_DIR NEW_OUTPUT_DIR` with NumPy, SciPy and FFmpeg. The input is the private set of ten WAV sources named in the cue list in [mix.py](../../tools/the-usual/mix.py). The [trio arrangement](../../tools/the-usual/trio.py) uses a fixed random seed. The output directory must be new. It receives the 48 kHz stereo mix, cue sheet and four stems. A local comparison before archival reproduced the mix and all four WAV stems byte for byte, and the cue sheet matched.

## Production lesson

A change of title touched the workspace, clip collections, usage keys, analysis reports and backup scope. A project rename command could preview all of these together. It should refuse a destination collision, derive fresh usage keys, preserve the original generation receipts and verify that the clip hashes and edit ranges are unchanged before enabling offload.
