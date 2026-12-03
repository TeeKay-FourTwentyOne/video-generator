# Please Advance to the Next Slide

This film uses directly authored DrawingML for every visible image. The source
is a PPTX package containing native paths, shapes and editable text. The video
sequences native Keynote renders using an integer-frame map; FFmpeg adds no
visual artwork.

`drawingml.py` writes versioned packages, XML sidecars, a deduplicated slide
inventory and the 52-second frame map. A blank native PPTX template supplies the
package skeleton. `render.swift` is an alternate local DrawingML consumer used
for the early proof; the delivered picture comes from Keynote's PDF export.
`render.applescript` preserves the initial conversion attempt. The working
native export was performed through Keynote's user interface.

`voices.mjs` records and submits eight bounded ElevenLabs requests, reserving
costs and saving generation snapshots before each submission. It requires
active user authorization and an initialized project ledger. A submission with
no saved response must be recovered before another attempt. Running it is a
paid action, not a preview command.

`audio.py` assembles the saved speech, locally composed music and foley, and a
CC0 recorded door. It writes separate stems and a complete mix to a new version.
Its numerical dependencies are NumPy and SciPy. The voice and mix recipes retain
the exact cue timings; the final review uses `mix-v2` with a 7 dB gain relative
to the first mix.

The project plan, source packages, native PDF, frame images, speech receipts,
ledger, mix versions and QA remain in `data/workspace/please-advance-v1/`.
`deliver.mjs` calls the maintained assembly and review implementations with the
saved edit manifest. It completes project analysis while explicitly deferring
the library-wide search rebuild. `check-delivery.py` compares decoded boundary
frames with the native renders and creates a diagnostic contact sheet.
Existing source and delivery versions are preserved.

## Running the picture tools

The author requires Python 3 and its standard library. The optional local
renderer requires macOS, Swift and AppKit; the delivery checker requires
FFmpeg, NumPy and Pillow. Assembly uses the repository's existing Node tools.

For the native Keynote route, first export a new blank Basic White presentation
to a private PPTX template. The tested Keynote 13.1 template has no embedded
media and uses `ppt/slideLayouts/slideLayout15.xml` for its blank layout. The
author currently expects that layout; it is not a general template converter.
The template and resulting packages remain under ignored `data/` paths.

```sh
python3 tools/please-advance/drawingml.py data/workspace/drawingml-example-v1 \
  --audition --version v1 \
  --template data/workspace/please-advance-v1/sources/native-template.pptx
```

Omit `--audition` to write all 201 distinct images and the full frame map.
Import the resulting PPTX into Keynote, export all slides to PDF and rasterize
the PDF at 1920 by 1080. Preserve slide order; `timeline.json` maps each film
frame to a slide. The packages refuse to overwrite an existing source version.

The smaller alternate renderer consumes the XML sidecars directly:

```sh
mkdir -p data/workspace/drawingml-example-v1/render
swiftc tools/please-advance/render.swift \
  -o data/workspace/drawingml-example-v1/render/drawingml-render
data/workspace/drawingml-example-v1/render/drawingml-render \
  data/workspace/drawingml-example-v1/sources/audition-v1/xml \
  data/workspace/drawingml-example-v1/render/audition 1920 1080
```

This renderer implements the film's explicit geometry and text subset. Its
typography can differ from Keynote, so its images are development previews.
`check-delivery.py` currently targets the first cut's `picture-v2` frame plan
and native render paths; revise those references alongside a new picture plan.

See [the brief](../../briefs/please-advance/brief.md),
[script](../../briefs/please-advance/script.md) and
[method](../../briefs/please-advance/method.md) for the creative contract and
source references.
