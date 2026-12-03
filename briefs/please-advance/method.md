# DrawingML film method

The source is an Office Open XML presentation package authored directly as XML.
PresentationML supplies the slide container. DrawingML supplies every visible
shape, path, color and glyph. Each distinct animation image is its own slide;
an integer-frame map specifies the holds and sequence. This allows precise film
timing without depending on presentation animation playback.

Geometry uses `a:prstGeom`, `a:custGeom`, `a:path`, `a:moveTo` and `a:lnTo`;
fills and strokes use `a:solidFill` and `a:ln`; positions use `a:xfrm`;
editable text uses DrawingML runs within PresentationML text bodies.
All artwork is original, including the emergency-exit-inspired silhouette.
The figure is an artistic pictogram, not a certified safety sign.

The package is imported by the installed Keynote renderer, exported to PDF and
rasterized at the native review resolution. Video encoding only sequences those
images; it does not draw additional visual content. Retain the source package,
renderer version, source and render hashes, XML inventory and timeline privately.
Package parsing and a renderer import are interoperability checks, not a claim
of complete OOXML schema certification.

Source references:

- [ECMA-376, Office Open XML file formats](https://ecma-international.org/publications-and-standards/standards/ecma-376/), especially Part 1, DrawingML, and Part 2, packaging.
- [Microsoft's DrawingML custom geometry reference](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.drawing.customgeometry?view=openxml-3.0.1).

No film artwork is embedded as SVG, PNG, JPEG or other raster/vector image files.
The diagrams are composed of native DrawingML shapes; their values are fictional.

The first review uses 201 distinct DrawingML images across 1,248 frames at
24 fps. The source package opens in Keynote; its PDF export is rasterized at
1920 by 1080. Native-render hashes and the frame-to-slide map are retained with
the package. An earlier minimal package and a local XML renderer remain as
development alternatives.

Speech uses ElevenLabs Multilingual v2, with Roger as the presenter and Sarah
as the attendee. The music, ventilation, clicks and shoe squeaks are composed
locally. The final door is a real recording: [Door Closing by adammusic18 on
Freesound](https://freesound.org/people/adammusic18/sounds/208869/), released under
CC0. The downloaded source, license evidence and hash are retained privately.
The music ends at five seconds; the Questions? hold contains only ventilation
from 34.75 to 41.15 seconds. Frame inspection, transcript checks and audio
measurements do not establish real-time listening or director approval.
