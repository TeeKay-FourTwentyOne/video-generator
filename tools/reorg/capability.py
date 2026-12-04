#!/usr/bin/env python3
"""Capability test decks: which DrawingML effects survive the Keynote import."""
import argparse
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from dml import Slide, package, solid, lin, rad, ln, effects, NOFILL, W, H


def stage(title):
    """Half white, half near-black, so alpha and light effects read on both grounds."""
    s = Slide('FFFFFF')
    s.rect(640, 0, 640, 720, solid('0B0D12'))
    for i in range(16):  # checker strip to reveal transparency
        for j in range(2):
            if (i + j) % 2 == 0:
                s.rect(i * 80, 600 + j * 40, 80, 40, solid('888888'))
    s.text(title, 20, 8, 900, 30, 18, '808080', align='l', bold=True)
    return s


def label(s, t, x, y):
    s.text(t, x - 80, y, 160, 18, 11, '808080')


def features():
    out = []
    s = stage('01 softEdge  rad 0 / 4 / 12 / 30 px')
    for half, col in ((0, '4472C4'), (640, 'FFD27A')):
        for i, r in enumerate((0, 4, 12, 30)):
            x = half + 90 + i * 150
            s.rect(x - 50, 120, 100, 100, solid(col), fx=effects(soft=r))
            s.ellipse(x, 330, 50, 50, solid(col), fx=effects(soft=r))
            s.rect(x - 50, 440, 100, 100, lin([(0, col, 1), (1, col, 0)], 90), fx=effects(soft=r))
            label(s, f'soft {r}', x, 560)
    out.append(s)

    s = stage('02 glow  rad 6 / 18 / 40 / 80 px   (row 2: glow at 40% alpha; row 3: stroke-only)')
    for half, col in ((0, '4472C4'), (640, 'FFD27A')):
        for i, r in enumerate((6, 18, 40, 80)):
            x = half + 90 + i * 150
            s.rect(x - 35, 110, 70, 70, solid(col), fx=effects(glow=(r, col, 1)))
            s.ellipse(x, 320, 35, 35, solid(col), fx=effects(glow=(r, col, .4)))
            s.path([(x - 35, 470), (x, 430), (x + 35, 470), (x, 510)], NOFILL, ln(col, 2), effects(glow=(r, col, .8)), closed=True)
            label(s, f'glow {r}', x, 560)
    out.append(s)

    s = stage('03 outerShdw  blur 0 / 8 / 24 / 60 px   (row 2: dist 0, coloured, used as bloom)')
    for half, col, sh in ((0, '4472C4', '000000'), (640, 'FFD27A', 'FFB040')):
        for i, r in enumerate((0, 8, 24, 60)):
            x = half + 90 + i * 150
            s.rect(x - 40, 110, 80, 80, solid(col), fx=effects(shadow=(r, 14, 45, '000000', .6)))
            s.rect(x - 40, 300, 80, 80, solid(col), fx=effects(shadow=(r, 0, 0, sh, .9)))
            s.path([(x - 40, 520), (x, 440), (x + 40, 520)], solid(col), fx=effects(shadow=(r, 0, 0, sh, .9)))
            label(s, f'blur {r}', x, 560)
    out.append(s)

    s = stage('04 linear gradFill with per-stop alpha;  angles 0 / 45 / 90;  3-stop;  gradient stroke')
    for half, col in ((0, '4472C4'), (640, 'FFD27A')):
        for i, ang in enumerate((0, 45, 90)):
            s.rect(half + 30 + i * 150, 80, 130, 130, lin([(0, col, 1), (1, col, 0)], ang))
        s.rect(half + 480, 80, 130, 130, lin([(0, col, 0), (.5, col, 1), (1, col, 0)], 0))
        s.rect(half + 30, 250, 580, 60, lin([(0, 'FF0000', 1), (.33, '00FF00', .2), (.66, '0000FF', 1), (1, 'FFFFFF', 0)], 0))
        s.path([(half + 30, 400), (half + 200, 340), (half + 330, 420), (half + 610, 350), (half + 610, 500), (half + 30, 500)],
               lin([(0, col, .9), (1, col, 0)], 90))
        s.path([(half + 30, 540), (half + 610, 580)], NOFILL,
               ln(w=10, fill=lin([(0, col, 1), (1, col, 0)], 0)), closed=False)
    out.append(s)

    s = stage('05 radial/path gradFill with alpha;  centred, off-centre, on ellipse, on polygon')
    for half, col in ((0, '4472C4'), (640, 'FFD27A')):
        st = [(0, col, 1), (1, col, 0)]
        s.rect(half + 30, 80, 180, 180, rad(st))
        s.rect(half + 230, 80, 180, 180, rad(st, .25, .25))
        s.ellipse(half + 520, 170, 90, 90, rad(st))
        s.ellipse(half + 160, 420, 150, 80, rad([(0, 'FFFFFF', 1), (.3, col, .6), (1, col, 0)]))
        s.path([(half + 380, 340), (half + 600, 380), (half + 560, 540), (half + 400, 500)], rad(st))
        s.rect(half + 30, 280, 100, 60, rad([(0, col, 0), (1, col, 1)]))
    out.append(s)

    s = stage('06 hairlines  0.1 / 0.25 / 0.5 / 0.75 / 1 / 2 pt;  right block: same at 40% alpha;  bottom: 0.25pt at 2px pitch')
    for half, col in ((0, '101828'), (640, 'F4E6C0')):
        for i, w in enumerate((0.1, 0.25, 0.5, 0.75, 1, 2)):
            y = 80 + i * 36
            s.path([(half + 30, y), (half + 300, y + 14)], NOFILL, ln(col, w), closed=False)
            s.path([(half + 340, y), (half + 610, y + 14)], NOFILL, ln(col, w, .4), closed=False)
            s.text(f'{w}', half + 2, y - 6, 26, 14, 9, '808080')
        for k in range(140):
            x = half + 30 + k * 2
            s.path([(x, 320), (x + 40, 420)], NOFILL, ln(col, .25), closed=False)
        for k in range(100):
            y = 450 + k * 1.25
            s.path([(half + 30, y), (half + 610, y)], NOFILL, ln(col, .25, .6), closed=False)
    out.append(s)

    s = stage('07 custGeom: 720-pt guilloche stroke, 2000-pt rosette, 400-pt filled polygon with alpha, cubic beziers, compound path with hole')
    for half, col in ((0, '1E4D3A'), (640, 'E8D9A8')):
        cx, cy = half + 170, 220
        for ph in range(6):
            pts = [(cx + (90 + 40 * math.sin(9 * t + ph)) * math.cos(t), cy + (90 + 40 * math.sin(9 * t + ph)) * math.sin(t))
                   for t in (i * math.tau / 720 for i in range(721))]
            s.path(pts, NOFILL, ln(col, .35), closed=False)
        cx, cy = half + 470, 220
        pts = [(cx + 130 * math.cos(t) * math.cos(1.0 * 23 / 7 * t) , cy + 130 * math.sin(t) * math.cos(23 / 7 * t))
               for t in (i * 7 * math.tau / 2000 for i in range(2001))]
        s.path(pts, NOFILL, ln(col, .3), closed=False)
        rnd = random.Random(3)
        pts = [(half + 170 + (70 + 50 * rnd.random()) * math.cos(i * math.tau / 400), 480 + (50 + 40 * rnd.random()) * math.sin(i * math.tau / 400)) for i in range(400)]
        s.path(pts, solid(col, .5), ln(col, .5))
        s.path([(half + 340, 520), ((half + 380, 380), (half + 440, 620), (half + 480, 460)), ((half + 520, 300), (half + 580, 560), (half + 620, 440))],
               NOFILL, ln(col, 3), closed=False)
        s.path([[(half + 350, 400), (half + 450, 400), (half + 450, 480), (half + 350, 480)],
                [(half + 375, 420), (half + 375, 460), (half + 425, 460), (half + 425, 420)]], solid(col, .8))
    out.append(s)

    s = stage('08 stacked alpha: 40 concentric discs at 3%;  60 offset rects at 2%;  fog bands;  geometric blur (24 scaled copies)')
    for half, col in ((0, '4472C4'), (640, 'FFD27A')):
        for k in range(40):
            r = 20 + k * 3.2
            s.ellipse(half + 160, 220, r, r, solid(col, .03))
        for k in range(60):
            s.rect(half + 330 + k * 3, 100 + k * 2, 110, 110, solid(col, .02))
        for k in range(12):
            s.rect(half, 400 + k * 14, 640, 60, lin([(0, col, 0), (.5, col, .06), (1, col, 0)], 90))
        n = 24
        for k in range(n):  # box blur faked as scaled copies
            g = 1 + (k / (n - 1) - .5) * .5
            s.rect(half + 500 - 45 * g, 470 - 30 * g, 90 * g, 60 * g, solid(col, 1.6 / n))
    out.append(s)

    s = stage('09 a:blur on shape;  alpha text;  glow + shadow on text;  rotated gradient rect;  soft-edged gradient ellipse (fog puff)')
    for half, col in ((0, '4472C4'), (640, 'FFD27A')):
        for i, r in enumerate((4, 12, 30)):
            s.rect(half + 40 + i * 140, 90, 90, 90, solid(col), fx=effects(blur=r))
        s.text('Head of People', half + 30, 220, 300, 40, 28, col, alpha=.35, bold=True, align='l')
        s.text('Head of People', half + 30, 270, 300, 40, 28, col, bold=True, align='l', fx=effects(glow=(10, col, .7)))
        s.text('Head of People', half + 30, 320, 300, 40, 28, col, bold=True, align='l', fx=effects(shadow=(8, 4, 45, '808080', .9)))
        s.prst(half + 420, 240, 160, 90, lin([(0, col, 1), (1, col, 0)], 0), kind='rect', rot=30)
        s.ellipse(half + 320, 470, 260, 90, rad([(0, col, .5), (1, col, 0)]), fx=effects(soft=40))
    out.append(s)
    return [x.xml() for x in out]


def stress(n, seed=1):
    """n shapes on one slide: a mix of hairline custGeom strokes and alpha quads."""
    rnd = random.Random(seed)
    s = Slide('0B0D12')
    for i in range(n):
        x, y = rnd.random() * W, rnd.random() * H
        a = rnd.random() * math.tau
        if i % 4 == 0:
            d = 6 + rnd.random() * 20
            s.path([(x, y), (x + d, y + d * .2), (x + d * .9, y + d), (x - d * .1, y + d * .8)],
                   solid(rnd.choice(('4472C4', 'FFD27A', 'E06C75')), .25))
        else:
            d = 8 + rnd.random() * 30
            s.path([(x, y), (x + d * math.cos(a), y + d * math.sin(a))], NOFILL, ln('E8D9A8', .25, .8), closed=False)
    s.text(f'{n} shapes', 20, 8, 400, 30, 18, 'FFFFFF', align='l', bold=True)
    return [s.xml()]


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out', type=Path)
    ap.add_argument('--template', type=Path, required=True)
    a = ap.parse_args()
    rec = [package(features(), a.out / 'cap-features.pptx', a.template, 'Reorg capability', True)]
    for n in (1000, 5000, 20000):
        rec.append(package(stress(n), a.out / f'cap-stress-{n}.pptx', a.template, f'Reorg stress {n}', True))
    (a.out / 'capability-sources.json').write_text(json.dumps(rec, indent=2) + '\n')
    print(json.dumps(rec, indent=2))
