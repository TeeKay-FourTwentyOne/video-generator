# Reorg

**Format:** 16:9, 32 seconds, 24 fps, calypso score at 95 BPM; mastered natively at 3840 by 2160.
**Status:** published 2026-12-04.
**Published:** https://youtu.be/Wh2_bOdDSSY

An org chart is the protagonist. It is reorganized three times and nobody
leaves: each reorg adds reporting lines and inflates every title, until the
chart is a tangle inside a far larger organization. Then every arrow lets go of
its boss and curls home into its own box, and the lights go out one by one. The
last box lit is the Analyst. It ends as a timber plaque in a garden, titled
Gardener, reporting to itself by a flowering vine. No names, no companies, no
voice.

Every frame is authored as native DrawingML in PPTX slides, imported by Keynote,
exported to PDF and rasterized. No raster content, no blip fills; text is real
text runs. The point is to push DrawingML past its stock look: an engraved,
banknote line language carried on a moving perspective camera.

## Beats, on the bar grid (one bar is 2.53 s)

1. **Stock, bars 1-2.** Page 4 of 212. Fifteen blue boxes, elbow connectors,
   lines running off every edge. Reorg 1: extra arrows, some dotted; Analyst
   becomes Senior Analyst II.
2. **Timber, bars 3-4.** The camera tilts; the chart is engraved timber slabs on
   ruled paper with walnut struts, arrowheads and travelling beads. Reorg 2:
   second bosses; Lead Principal Senior Analyst II.
3. **Night, bars 5-8.** Pull back: our fifteen lanterns among several hundred
   colleagues. Reorg 3 at bar 7: three heads report in a circle, the General
   Manager reports to a lead, a lead reports to the Analyst, one arrow points at
   an empty outline marked TBH. Global Lead Principal Senior Analyst II
   (Interim).
4. **Release, bars 9-10.** The band enters. Every arrow detaches, retracts and
   loops into its own box; each light flickers out as its loop closes, in a wave
   running inward to the Analyst while the camera pushes in.
5. **Garden, bars 11-12 and tail.** The last light swells into paper. Engraved
   certificate: timber plaque, Gardener, a vine for the self-reporting line,
   flowers opening on the final chord. Hold, cut to black.

## Method

One scene model (boxes, the wider organization, reporting arrows over time,
keyframed camera, bar-grid timeline) drives the style emitters, which
cross-blend during a continuous camera move. 3D is computed in code and emitted
as custom-geometry polygons; engraving strokes are seeded once in object space
and only projected per frame. The first design is kept in `tools/reorg/v1/`.
See [`tools/reorg/README.md`](../../tools/reorg/README.md) and the
[capability report](capability.md).
