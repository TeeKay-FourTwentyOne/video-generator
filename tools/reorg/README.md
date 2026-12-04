# Reorg: DrawingML picture tools

`dml.py` extends the Please Advance authoring approach with per-colour alpha,
linear and radial gradient fills, effect lists, multi-subpath custom geometry
and rotated text, and packages slides into the same native Keynote template.

- `scene.py`: org tree over time, reorg schedule, keyframed camera, projection
  with near-plane clipping, box faces, convex offset and hull, marker export.
- `emit.py`: the style emitters over one scene (`Frame(t, quality).slide()`).
- `engrave.py`: seeded, object-space banknote line work with per-stroke draw-on times.
- `build.py`: writes decks, `timeline.json` (frame to slide map) and `markers.json`.
- `capability.py`, `capability2.py`: the Keynote import fidelity test decks.
- `keynote-render.sh`: opens a deck with `open -a Keynote`, scripts the PDF export,
  rasterizes with `pdfraster.swift` (Quartz, supersampled).
- `render-sequence.sh`: renders every deck of a source version and assembles the film.
- `sheet.py`: contact sheets for review.

```sh
T=data/workspace/please-advance-v1/sources/native-template.pptx
swiftc -O tools/reorg/pdfraster.swift -o data/workspace/reorg-v1/render/bin/pdfraster
python3 tools/reorg/build.py data/workspace/reorg-v1/sources/animatic-v2 --template $T --quality low --step 2
tools/reorg/render-sequence.sh data/workspace/reorg-v1/sources/animatic-v2 \
  data/workspace/reorg-v1/render/animatic-v2 data/workspace/reorg-v1/final/animatic-v2/film.mp4
python3 tools/reorg/build.py data/workspace/reorg-v1/sources/hero-v2 --template $T --quality high --times 3,10.5,19.8,28.5
```

Source versions refuse to overwrite. Keynote must be installed; the export
drives the app, so do not use it for other work during a render.

## What the published film used

- **Whole-point type.** Keynote snaps font sizes to whole points on import, so
  labels on a moving camera step in size and appear to flash. `dml.py` authors
  the slide oversize (`REORG_SLIDE_SCALE`, default 6) so one point is under two
  percent of a label. The exported PDFs grow with the square of the scale: build
  with `--chunk 12`; `render-sequence.sh` deletes each PDF after rasterizing
  unless `KEEP_PDF` is set.
- **Native 4K.** The slides are vector, so the 4K master is a raster of the same
  PDFs at 3840 by 2160 (`RW=3840 RH=2160 SS=1`), not a model upscale.
- **Published build.** `build.py OUT --template T --quality high --step 1 --chunk 12`,
  then `RW=3840 RH=2160 SS=1 PDFRASTER=path/to/pdfraster render-sequence.sh OUT RENDER picture.mp4`.
  The workspace is archived; restore a copy before rendering, and set `PDFRASTER`
  to a freshly compiled binary. The first design's code is in `v1/`.
