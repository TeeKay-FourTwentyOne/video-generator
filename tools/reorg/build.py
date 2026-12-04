#!/usr/bin/env python3
"""Author Reorg decks: hero stills, the animatic or the full picture, plus the marker file."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import engrave
from dml import package, digest
from emit import Frame
from scene import FPS, FRAMES, markers


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out', type=Path, help='new source directory, e.g. data/workspace/reorg-v1/sources/animatic-v1')
    ap.add_argument('--template', type=Path, required=True)
    ap.add_argument('--quality', choices=('low', 'high'), default='low')
    ap.add_argument('--times', help='comma-separated seconds for stills; omit for a frame sequence')
    ap.add_argument('--step', type=int, default=2, help='frame step for a sequence (2 = on twos)')
    ap.add_argument('--range', help='first:last frame (exclusive) for a partial sequence')
    ap.add_argument('--chunk', type=int, default=60, help='slides per deck')
    ap.add_argument('--overwrite', action='store_true')
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    strokes = engrave.build(a.quality)
    if a.times:
        frames = [round(float(x) * FPS) for x in a.times.split(',')]
    else:
        lo, hi = (int(x) for x in a.range.split(':')) if a.range else (0, FRAMES)
        frames = list(range(lo, hi, a.step))
    slides, index, seen, shapes = [], [], {}, []
    for f in frames:
        s = Frame(f / FPS, a.quality, strokes).slide()
        xml = s.xml()
        h = digest(xml)
        if h not in seen:
            seen[h] = len(slides) + 1
            slides.append(xml)
            shapes.append(len(s))
        index.append({'frame': f, 'time': round(f / FPS, 4), 'slide': seen[h], 'shapes': shapes[seen[h] - 1]})
    decks = []
    for i in range(0, len(slides), a.chunk):
        name = f'deck-{i // a.chunk + 1:03}.pptx'
        rec = package(slides[i:i + a.chunk], a.out / name, a.template, 'Reorg', a.overwrite)
        rec.update(firstSlide=i + 1, path=name)
        decks.append(rec)
    (a.out / 'timeline.json').write_text(json.dumps({
        'schemaVersion': 1, 'fps': FPS, 'frames': FRAMES, 'step': a.step if not a.times else None, 'quality': a.quality,
        'width': 1920, 'height': 1080, 'logicalWidth': 1280, 'logicalHeight': 720, 'chunk': a.chunk,
        'engraving': engrave.stats(strokes), 'decks': decks, 'images': index}, indent=1) + '\n')
    (a.out / 'markers.json').write_text(json.dumps(markers(), indent=2) + '\n')
    print(json.dumps({'slides': len(slides), 'decks': len(decks), 'maxShapes': max(shapes), 'meanShapes': round(sum(shapes) / len(shapes)),
                      'engraving': engrave.stats(strokes)}))


if __name__ == '__main__':
    main()
