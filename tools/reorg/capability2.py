#!/usr/bin/env python3
"""Capability round two: outerShdw as a general blur (the caster sits off-canvas)."""
import math, sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from dml import Slide, package, solid, lin, rad, ln, effects, NOFILL
from capability import stage, label

OFF = 3000  # caster offset, px


def ghost(s, pts, color, alpha, blur, line=None):
    """Draw only the blurred shadow of a polygon: the caster is OFF px above the slide."""
    moved = [(x, y - OFF) for x, y in pts]
    s.path(moved, solid(color) if not line else NOFILL, line, effects(shadow=(blur, OFF, 90, color, alpha)), closed=True)


def build():
    out = []
    s = stage('10 shadow-only blur: caster off-canvas, shadow dist 3000px.  blur 0 / 3 / 8 / 20 / 50 px;  row 2 at 40%;  row 3 stroke caster')
    for half, col in ((0, '4472C4'), (640, 'FFD27A')):
        for i, b in enumerate((0, 3, 8, 20, 50)):
            x = half + 70 + i * 125
            ghost(s, [(x - 40, 100), (x + 40, 115), (x + 30, 200), (x - 45, 180)], col, 1, b)
            ghost(s, [(x - 40, 250), (x + 40, 265), (x + 30, 350), (x - 45, 330)], col, .4, b)
            ghost(s, [(x - 40, 400), (x + 40, 415), (x + 30, 500), (x - 45, 480)], col, 1, b, ln(col, 2))
            label(s, f'blur {b}', x, 560)
    out.append(s)

    s = stage('11 bloom stack: sharp core + shadows 6/20/60/140 px;  fog: 200px-blur ghosts at 15%;  shadow of gradient-alpha caster;  text ghost')
    for half, col, hot in ((0, '4472C4', '9DB8F0'), (640, 'FFB347', 'FFF1C9')):
        x, y = half + 150, 200
        q = [(x - 60, y - 30), (x + 60, y - 30), (x + 60, y + 30), (x - 60, y + 30)]
        for b, al in ((140, .5), (60, .6), (20, .8), (6, 1)):
            ghost(s, q, col, al, b)
        s.path(q, solid(hot))
        for k in range(4):
            ghost(s, [(half + 300 + k * 60, 120 + k * 20), (half + 520 + k * 20, 100), (half + 600, 260), (half + 340, 300 - k * 10)], col, .15, 200)
        # gradient-alpha caster: does the shadow inherit the gradient's alpha?
        s.rect(half + 60, 380 - OFF, 200, 120, lin([(0, col, 1), (1, col, 0)], 0), fx=effects(shadow=(10, OFF, 90, col, 1)))
        s.text('Head of People', half + 320, 400 - OFF, 300, 40, 28, col, bold=True, fx=effects(shadow=(6, OFF, 90, col, 1)))
        s.text('Head of People', half + 320, 470 - OFF, 300, 40, 28, col, bold=True, fx=effects(shadow=(1.5, OFF, 90, col, 1)))
    out.append(s)

    s = stage('12 depth of field ladder: one slab drawn at blur 0, 1, 2, 4, 8, 16 (ghost faces);  hairline ghosts blur 0.5 / 1 / 2')
    for half, top, side, front in ((0, '6F93D8', '2F4F8F', '4472C4'), (640, 'FFE2A6', '8A5A1E', 'D99A3A')):
        for i, b in enumerate((0, 1, 2, 4, 8, 16)):
            x, y = half + 60 + i * 104, 200
            faces = [([(x - 40, y), (x + 20, y - 20), (x + 60, y), (x, y + 20)], top),
                     ([(x - 40, y), (x, y + 20), (x, y + 50), (x - 40, y + 30)], front),
                     ([(x, y + 20), (x + 60, y), (x + 60, y + 30), (x, y + 50)], side)]
            for pts, c in faces:
                if b == 0:
                    s.path(pts, solid(c))
                else:
                    ghost(s, pts, c, 1, b)
            label(s, f'{b}', x, 270)
        for i, b in enumerate((0.5, 1, 2)):
            for k in range(30):
                x = half + 60 + i * 200 + k * 5
                s.path([(x, 360 - OFF), (x + 30, 480 - OFF)], NOFILL, ln(front, .5), effects(shadow=(b, OFF, 90, front, 1)), closed=False)
    out.append(s)
    return [x.xml() for x in out]


if __name__ == '__main__':
    out, template = Path(sys.argv[1]), Path(sys.argv[2])
    print(json.dumps(package(build(), out / 'cap-features2.pptx', template, 'Reorg capability 2', True)))
