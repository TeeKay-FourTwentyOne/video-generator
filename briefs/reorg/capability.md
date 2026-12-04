# Keynote import capability report

Keynote 13.1, PPTX authored directly as XML, opened with `open -a Keynote`,
exported to PDF by script, rasterized at 1920 by 1080. Test decks:
`tools/reorg/capability.py`, `capability2.py`. Renders are in the workspace
under `final/capability/`.

| Effect | Result | Render |
| --- | --- | --- |
| `a:softEdge` | Dropped entirely | feat-1 |
| `a:glow` (shape, stroke, text) | Dropped entirely | feat-2, feat-9 |
| `a:blur` | Dropped entirely | feat-9 |
| `a:outerShdw` with blur | Works: true gaussian, coloured, on shapes, custom paths and text | feat-3, feat-9 |
| Shadow offset | Clamped near 67 logical px (50 pt); shadow opacity follows the caster's fill alpha; fully off-canvas casters are not drawn | probe-1, feat2-1..3 |
| Linear gradient, per-stop alpha, any angle, multi-stop | Works | feat-4 |
| Gradient on a stroke | Flattened to one colour | feat-4 |
| Radial (path=circle) gradient with alpha | Works, but always centred (focus ignored) and it reaches the box corners, so the last stop must hit zero by about 0.7 | feat-5 |
| Hairlines 0.1 to 2 pt, with alpha | Work; sub-pixel pitches alias, so the raster is supersampled | feat-6 |
| custGeom: 2,000-point paths, cubic beziers, compound paths with holes | Work | feat-7 |
| Stacked low-alpha shapes | Composite correctly | feat-8 |
| Rotated shapes and text, alpha text | Work | feat-9 |

## Shape-count stress (one slide)

| Shapes | Open | PDF export |
| --- | --- | --- |
| 1,000 | 1.0 s | 0.8 s |
| 5,000 | 3.3 s | 1.3 s |
| 20,000 | 31.8 s | 4.9 s |

Open time grows faster than linearly; several thousand shapes per slide is
comfortable, and many strokes can share one shape as subpaths (the engraving
puts about 79,000 points into roughly 60 shapes).

## What the film does about it

- **Bloom and soft shadows:** native `outerShdw`. The caster is a silhouette
  hidden under the object's own faces, so only the blurred shadow shows.
- **Glow and fog:** radial alpha ellipses with a multi-stop gaussian-like
  falloff, and full-frame low-alpha gradient sheets inserted in depth order.
- **Depth of field:** nested convex offset copies of each face whose alphas sum
  to a smooth edge; defocused text is a low-alpha run with its own blurred shadow.
- **Raster:** Quartz (`pdfraster.swift`) instead of poppler, about 25 times
  faster on shadow-heavy pages, supersampled 2 to 3 times.

## Deviations from the earlier DrawingML film

- Same 1280 by 720 logical canvas, 1920 by 1080 raster, 24 fps, frame-to-slide map.
- The animatic is on twos (12 drawings a second in a 24 fps file).
- Calibri is not installed on this machine; the stock beat uses Arial.
- Export is scripted (open by `open -a`, export by AppleScript) rather than by hand.
- Decks are chunked at 60 slides.
