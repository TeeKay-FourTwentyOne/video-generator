#!/usr/bin/env python3
"""Garden certificate line work for the survivor: timber plaque, vine, flowers, guilloche.

Every stroke is defined once, seeded, in the box's own object space (units from
the box centre, z from its plane) and only projected per frame, so the engraving
cannot boil. Each stroke carries its own draw-on time on the music's grid.
"""
import math
import random

from scene import BW, BH, BD, T4, TF

INK, TINT, OCHRE, PAPER = '12352B', '8FAE9B', 'B9A066', 'F1EAD7'
SEPIA, LEAF, CORAL = '4A2E14', '2F5A3A', 'B9472F'
FU, FV = 185.0, 104.0      # half extent of the certificate at the final camera
CHAMFER = 6.5
ZF = BD / 2
VINE = (T4 + 1.6, TF - 0.5)
BLOOM = TF - 0.3
CART = (47.0, 12.5)        # title reserve on the plaque


def _stroke(layer, pts, w, col, alpha, on, dur, fill=None):
    return dict(layer=layer, pts=pts, w=w, col=col, alpha=alpha, on=on, dur=dur, fill=fill)


def _rounded_rect(hw, hh, r, n):
    out = []
    per = 4 * (hw - r) + 4 * (hh - r) + math.tau * r
    parts = [('l', 2 * (hw - r)), ('a', math.pi / 2 * r), ('l', 2 * (hh - r)), ('a', math.pi / 2 * r)] * 2
    for k in range(n + 1):
        s = (k / n) * per
        i = 0
        while s > parts[i][1] and i < 7:
            s -= parts[i][1]; i += 1
        side = i // 2
        ang0 = [math.pi / 2, 0, -math.pi / 2, math.pi][side]
        half = (hw - r) if side % 2 == 0 else (hh - r)
        ext = hh if side % 2 == 0 else hw
        if parts[i][0] == 'l':
            nx, ny = math.cos(ang0), math.sin(ang0)
            tx, ty = ny, -nx
            x, y = nx * ext + tx * (-half + s), ny * ext + ty * (-half + s)
        else:
            a = ang0 - s / r
            nx, ny = math.cos(a), math.sin(a)
            tx, ty = math.cos(ang0 - math.pi / 2), math.sin(ang0 - math.pi / 2)
            x = math.cos(ang0) * (ext - r) + tx * half + nx * r
            y = math.sin(ang0) * (ext - r) + ty * half + ny * r
        out.append((x, y, nx, ny))
    return out


def _loop_path():
    """The connector that reports to its own box: out of the foot, round the side, into the head."""
    r, x1, y0, y1, d = 12.0, 112.0, -BH / 2, BH / 2, 24.0
    pts = []

    def line(a, b, k):
        for i in range(k):
            pts.append((a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k))

    def arc(c, a0, a1, k):
        for i in range(k):
            a = a0 + (a1 - a0) * i / k
            pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    line((0, y0 + 2), (0, y0 - d + r), 10)
    arc((r, y0 - d + r), math.pi, 1.5 * math.pi, 14)
    line((r, y0 - d), (x1 - r, y0 - d), 60)
    arc((x1 - r, y0 - d + r), -0.5 * math.pi, 0, 14)
    line((x1, y0 - d + r), (x1, y1 + d - r), 56)
    arc((x1 - r, y1 + d - r), 0, 0.5 * math.pi, 14)
    line((x1 - r, y1 + d), (r, y1 + d), 60)
    arc((r, y1 + d - r), 0.5 * math.pi, math.pi, 14)
    line((0, y1 + d - r), (0, y1 - 2), 10)
    pts.append((0, y1 - 2))
    return pts


def _normals(pts):
    out = []
    for i in range(len(pts)):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy) or 1
        out.append((-dy / l, dx / l))
    return out


def _blossom(S, layer, cx, cy, R, petals, on, col=CORAL, hi=True, z=0.0, rot=0.0):
    """A flower from the same polar curves that draw a guilloche rosette."""
    m = 241 if hi else 61
    for k, (scale, wd) in enumerate(((1.0, 0.45), (0.72, 0.3)) if hi else ((1.0, 0.45),)):
        pts = []
        for j in range(m):
            a = math.tau * j / (m - 1)
            r = R * scale * (0.30 + 0.70 * abs(math.cos(petals / 2 * a + rot + k * math.pi / petals)) ** 0.75)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
        S.append(_stroke(layer, pts, wd, col, 1, on + 0.08 * k, 0.45, fill=(col, 0.2) if k == 0 else None))
    if hi:   # petal shading: short strokes from the heart
        for p in range(petals):
            a0 = (math.tau * p / petals) - rot * 2 / petals
            for q in (-0.22, -0.08, 0.08, 0.22):
                a = a0 + q * math.tau / petals
                S.append(_stroke(layer, [(cx + R * 0.24 * math.cos(a), cy + R * 0.24 * math.sin(a), z), (cx + R * (0.62 - abs(q)) * math.cos(a), cy + R * (0.62 - abs(q)) * math.sin(a), z)],
                                 0.25, col, 0.8, on + 0.2, 0.25))
    S.append(_stroke(layer, [(cx + R * 0.16 * math.cos(a), cy + R * 0.16 * math.sin(a), z) for a in (math.tau * j / 16 for j in range(17))], 0.4, OCHRE, 1, on, 0.3))


def _leaf(S, layer, x, y, ang, L, on, hi=True):
    ca, sa = math.cos(ang), math.sin(ang)
    edge = {}
    for side in (1, -1):
        pts = []
        for j in range(9):
            u = j / 8
            wv = side * L * 0.26 * math.sin(math.pi * u) ** 0.8
            pts.append((x + ca * L * u - sa * wv, y + sa * L * u + ca * wv, 0))
        edge[side] = pts
    S.append(_stroke(layer, edge[1] + edge[-1][::-1], 0.4, LEAF, 1, on, 0.3, fill=(LEAF, 0.28)))
    S.append(_stroke(layer, [(x, y, 0), (x + ca * L * 0.92, y + sa * L * 0.92, 0)], 0.3, LEAF, 1, on + 0.05, 0.2))
    if hi:
        for u in (0.25, 0.42, 0.59, 0.76):
            wv = L * 0.2 * math.sin(math.pi * u)
            bx, by = x + ca * L * u, y + sa * L * u
            S.append(_stroke(layer, [(bx, by, 0), (bx + ca * L * 0.1 - sa * wv, by + sa * L * 0.1 + ca * wv, 0)], 0.22, LEAF, 0.85, on + 0.1, 0.15))


def build(quality='high', seed=7):
    rnd = random.Random(seed)
    hi = quality == 'high'
    S = []
    hx, hy = BW / 2, BH / 2

    # 0 -- wave field ground
    pitch = 0.82 if hi else 5.0
    n = int(172 / pitch)
    for i in range(n + 1):
        v0 = -86 + i * pitch
        pts = []
        cnt = 177 if hi else 60
        for k in range(cnt):
            u = -170 + k * (340 / (cnt - 1))
            pts.append((u, v0 + 1.0 * math.sin(u * 0.085 + i * 0.37) + 0.7 * math.sin(u * 0.021 - i * 0.13), 0))
        S.append(_stroke(0, pts, 0.3, TINT, 0.9, T4 + 0.25 + 1.0 * i / n, 0.6))

    # 1 -- the great flower behind the plaque: it opens on the final chord
    for ring, (R, petals) in enumerate(((86, 14), (66, 12), (48, 10))):
        m = 721 if hi else 181
        for k in range(2 if hi else 1):
            pts = []
            for j in range(m):
                a = math.tau * j / (m - 1)
                r = R * (0.62 + 0.38 * abs(math.cos(petals / 2 * a + ring * 0.4 + k * math.pi / petals)) ** 0.7) * (1 - 0.06 * k)
                pts.append((r * math.cos(a), r * math.sin(a), 0))
            S.append(_stroke(1, pts, 0.4 if k == 0 else 0.25, CORAL, 0.95, BLOOM + 0.12 * ring + 0.05 * k, 0.55, fill=(CORAL, 0.10) if k == 0 else None))
        cnt = petals * (7 if hi else 2)
        for q in range(cnt):
            a = math.tau * q / cnt
            lobe = abs(math.cos(petals / 2 * a + ring * 0.4)) ** 0.7
            r0, r1 = R * 0.66, R * (0.62 + 0.30 * lobe)
            if r1 - r0 > 1.5:
                S.append(_stroke(1, [(r0 * math.cos(a), r0 * math.sin(a), 0), (r1 * math.cos(a), r1 * math.sin(a), 0)],
                                 0.25, CORAL, 0.6, BLOOM + 0.15 * ring + 0.3 * rnd.random(), 0.3))
    for k in range(120 if hi else 30):   # stamens, faint, present before the bloom
        a = math.tau * k / (120 if hi else 30)
        S.append(_stroke(1, [(30 * math.cos(a), 30 * math.sin(a), 0), ((40 + 4 * (k % 3)) * math.cos(a), (40 + 4 * (k % 3)) * math.sin(a), 0)],
                         0.25, OCHRE, 0.7, T4 + 0.9 + 0.6 * k / 120, 0.3))

    # 2 -- guilloche border band, blossoms in the corners
    m = 1600 if hi else 320
    cl = _rounded_rect(FU - 11, FV - 11, 12, m)
    strands, cycles = (7 if hi else 2), 150
    for k in range(strands):
        ph = math.tau * k / strands
        pts = []
        for j, (x, y, nx, ny) in enumerate(cl):
            s = j / m
            off = 3.4 * math.sin(math.tau * cycles * s + ph) + 1.2 * math.sin(math.tau * (cycles / 5) * s - 2 * ph)
            pts.append((x + nx * off, y + ny * off, 0))
        S.append(_stroke(2, pts, 0.3, INK, 0.85, T4 + 0.25 + 0.08 * k, 1.1))
    for off, wd in ((5.6, 0.6), (-5.6, 0.6), (6.8, 0.25), (-6.8, 0.25)):
        S.append(_stroke(2, [(x + nx * off, y + ny * off, 0) for x, y, nx, ny in cl[::4 if hi else 8] + [cl[-1]]], wd, INK, 1, T4 + 0.25, 1.1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (FU - 34), sy * (FV - 34)
            _blossom(S, 2, cx, cy, 12.5, 5, BLOOM + 0.1, hi=hi, rot=0.6 * sx)
            for da in (0.5, -0.5):
                ang = math.atan2(-sy, -sx) + math.pi + da * 1.6
                _leaf(S, 2, cx + 9 * math.cos(ang), cy + 9 * math.sin(ang), ang, 11, T4 + 1.3, hi)

    # 3 -- cast shadow under the plaque
    sx0, sy0 = 7.0, -7.0
    for pas, (ang, pit, al) in enumerate(((-45, 0.85, 0.9), (20, 1.5, 0.6)) if hi else ((-45, 3.4, 0.9),)):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        k = -int(120 / pit)
        while k * pit < 120:
            o = k * pit
            k += 1
            lo, up = -1e9, 1e9
            ox, oy = -sa * o, ca * o
            for (p0, d, mn, mx) in ((ox, ca, sx0 - hx, sx0 + hx), (oy, sa, sy0 - hy, sy0 + hy)):
                if abs(d) < 1e-9:
                    if not (mn <= p0 <= mx):
                        lo, up = 1, 0
                    continue
                a, b = (mn - p0) / d, (mx - p0) / d
                lo, up = max(lo, min(a, b)), min(up, max(a, b))
            if up - lo < 0.5:
                continue
            lo -= rnd.random() * 2.2
            up += rnd.random() * 2.2
            S.append(_stroke(3, [(ox + ca * lo, oy + sa * lo, 0), (ox + ca * up, oy + sa * up, 0)],
                             0.35 if pas == 0 else 0.25, SEPIA, al, T4 + 1.0 + 0.6 * rnd.random(), 0.2))

    # 4 -- the self-reporting connector, grown as a vine with leaves and flowers
    lp = _loop_path()
    nm = _normals(lp)
    L0, L1 = VINE
    S.append(_stroke(4, [(x, y, 0) for x, y in lp], 4.6, PAPER, 1, L0, L1 - L0))
    for off, wd in ((0.9, 0.5), (-0.9, 0.5)):
        S.append(_stroke(4, [(x + nx * off * (1 + 0.5 * math.sin(i * 0.21)), y + ny * off * (1 + 0.5 * math.sin(i * 0.21)), 0)
                             for i, ((x, y), (nx, ny)) in enumerate(zip(lp, nm))], wd, LEAF, 1, L0, L1 - L0))
    step = 9 if hi else 18
    for j, i in enumerate(range(8, len(lp) - 8, step)):
        (x, y), (nx, ny) = lp[i], nm[i]
        side = 1 if j % 2 else -1
        tang = math.atan2(nx, -ny) if False else math.atan2(lp[i + 1][1] - y, lp[i + 1][0] - x)
        ang = tang + side * 0.95
        _leaf(S, 4, x + nx * side * 0.9, y + ny * side * 0.9, ang, 8.5 + 2.5 * rnd.random(), L0 + (L1 - L0) * i / len(lp), hi)
    for q, frac in enumerate((0.12, 0.3, 0.5, 0.7, 0.88)):
        i = int(frac * (len(lp) - 1))
        (x, y), (nx, ny) = lp[i], nm[i]
        side = -1 if q % 2 else 1
        _blossom(S, 4, x + nx * side * 8.5, y + ny * side * 8.5, 6.5, 5, BLOOM + 0.07 * q, hi=hi, rot=q)
        S.append(_stroke(4, [(x, y, 0), (x + nx * side * 5, y + ny * side * 5, 0)], 0.35, LEAF, 1, BLOOM - 0.2, 0.2))

    # 5 -- the plaque face: long grain that parts round a knot, reserved round the title
    fx, fy = hx - CHAMFER, hy - CHAMFER
    pit = 0.74 if hi else 3.6
    rows = int(2 * fy / pit)
    ku, kv = 59.0, -2.0
    for i in range(1, rows):
        v0 = fy - i * pit
        wd = 0.22 + (0.3 if i % 4 == 0 else 0.0) + 0.12 * rnd.random()
        run = []
        for k in range(139):
            u = -fx + 1.2 + k * (2 * fx - 2.4) / 138
            d = v0 - kv
            bump = math.copysign(1, d) * 5.5 * math.exp(-((u - ku) / 9.0) ** 2) * math.exp(-abs(d) / 7.0)
            v = v0 + bump + 0.3 * math.sin(u * 0.11 + i * 0.5) + 0.12 * math.sin(u * 0.9 + i)
            keep = (u / CART[0]) ** 2 + (v / CART[1]) ** 2 >= 1 and abs(v) < fy - 0.6 and math.hypot(u - ku, v - kv) > 2.2
            if keep:
                run.append((u, v, ZF))
            else:
                if len(run) > 1:
                    S.append(_stroke(5, run, wd, SEPIA, 0.8, T4 + 0.7 + 0.8 * i / rows + 0.1 * rnd.random(), 0.45))
                run = []
        if len(run) > 1:
            S.append(_stroke(5, run, wd, SEPIA, 0.8, T4 + 0.7 + 0.8 * i / rows + 0.1 * rnd.random(), 0.45))
    for rr in ((0.9, 1.6, 2.3) if hi else (1.6,)):   # the knot
        S.append(_stroke(5, [(ku + rr * 1.3 * math.cos(a), kv + rr * math.sin(a), ZF) for a in (math.tau * j / 24 for j in range(25))], 0.35, SEPIA, 0.9, T4 + 1.2, 0.3))
    for ins, wd in ((2.2, 0.6), (3.4, 0.25)):
        a, b = fx - ins, fy - ins
        S.append(_stroke(5, [(-a, -b, ZF), (a, -b, ZF), (a, b, ZF), (-a, b, ZF), (-a, -b, ZF)], wd, SEPIA, 1, T4 + 0.7, 0.7))
    cart = [(CART[0] * math.cos(a), CART[1] * math.sin(a), ZF) for a in (math.tau * j / 120 for j in range(121))]
    S.append(_stroke(5, cart, 0.5, SEPIA, 1, T4 + 1.1, 0.5))
    S.append(_stroke(5, [(u * 1.045, v * 1.15, z) for u, v, z in cart], 0.25, SEPIA, 1, T4 + 1.1, 0.5))

    # 6 -- chamfers: the lit pair lightly ruled, the shaded pair cross-hatched
    zs = ZF - CHAMFER

    def chamfer(inner_a, inner_b, outer_a, outer_b, dense):
        length = math.dist(inner_a, inner_b)
        pit2 = (0.75 if dense else 1.9) * (1 if hi else 4)
        cnt = max(2, int(length / pit2))
        for j in range(cnt + 1):
            u = j / cnt
            ia = tuple(inner_a[q] + (inner_b[q] - inner_a[q]) * u for q in range(2))
            oa = tuple(outer_a[q] + (outer_b[q] - outer_a[q]) * u for q in range(2))
            t0 = 0.0 if dense else 0.25 + 0.3 * rnd.random()
            p = (ia[0] + (oa[0] - ia[0]) * t0, ia[1] + (oa[1] - ia[1]) * t0, ZF + (zs - ZF) * t0)
            S.append(_stroke(6, [p, (oa[0], oa[1], zs)], 0.4 if dense else 0.22, SEPIA, 0.9, T4 + 0.9 + 0.7 * rnd.random(), 0.2))
        if dense:
            for tt in ((0.3, 0.55, 0.8) if hi else (0.5,)):
                a = (inner_a[0] + (outer_a[0] - inner_a[0]) * tt, inner_a[1] + (outer_a[1] - inner_a[1]) * tt, ZF + (zs - ZF) * tt)
                b = (inner_b[0] + (outer_b[0] - inner_b[0]) * tt, inner_b[1] + (outer_b[1] - inner_b[1]) * tt, ZF + (zs - ZF) * tt)
                S.append(_stroke(6, [a, b], 0.3, SEPIA, 0.9, T4 + 1.1, 0.5))
    chamfer((-fx, fy), (fx, fy), (-hx, hy), (hx, hy), False)
    chamfer((-fx, -fy), (-fx, fy), (-hx, -hy), (-hx, hy), False)
    chamfer((-fx, -fy), (fx, -fy), (-hx, -hy), (hx, -hy), True)
    chamfer((fx, -fy), (fx, fy), (hx, -hy), (hx, hy), True)
    S.append(_stroke(6, [(-hx, -hy, zs), (hx, -hy, zs), (hx, hy, zs), (-hx, hy, zs), (-hx, -hy, zs)], 0.6, SEPIA, 1, T4 + 0.7, 0.7))
    return S


_GRAIN = {}


def grain(node_id, half, quality='high'):
    """Engraved timber grain for one slab, in its local coordinates, by face name."""
    key = (node_id, quality, round(half[2], 1))
    if key in _GRAIN:
        return _GRAIN[key]
    rnd = random.Random(sum(ord(c) for c in node_id) * 31 + 5)
    hx, hy, hz = half
    hi = quality == 'high'
    out = {'front': [], 'left': [], 'right': [], 'top': [], 'bottom': []}
    ku, kv = (rnd.random() - 0.5) * 1.3 * hx, (rnd.random() - 0.5) * hy
    rows = 10 if hi else 4
    for i in range(rows):
        v0 = -hy + (i + 0.5) * 2 * hy / rows
        pts = []
        for k in range(21 if hi else 9):
            u = -hx + 2 + k * (2 * hx - 4) / (20 if hi else 8)
            d = v0 - kv
            v = v0 + math.copysign(1, d) * 5 * math.exp(-((u - ku) / 13.0) ** 2) * math.exp(-abs(d) / 9.0) + 0.6 * math.sin(u * 0.07 + i)
            pts.append((u, max(-hy + 0.8, min(hy - 0.8, v)), hz))
        out['front'].append(pts)
    if hi and hz > 4:
        for sx, name in ((-1, 'left'), (1, 'right')):   # shaded ends: ruled hatch
            k = 0
            y = -hy + 2.0
            while y < hy + 2 * hz:
                a = (sx * hx, min(y, hy - 1), -hz + 1 + max(0.0, y - (hy - 1)))
                b = (sx * hx, max(y - 2 * hz + 2, -hy + 1), hz - 1 - max(0.0, (-hy + 1) - (y - 2 * hz + 2)))
                if a[2] < b[2]:
                    out[name].append([a, b])
                y += 4.2
        for q in range(4):
            z = -hz + (q + 0.5) * 2 * hz / 4
            out['top'].append([(-hx + 2, hy, z), (0, hy, z + 1.2), (hx - 2, hy, z)])
        out['bottom'] = [[(x, -hy, -hz + 1), (x + 6, -hy, hz - 1)] for x in [-hx + 3 + 5.0 * i for i in range(int((2 * hx - 12) / 5.0))]]
    _GRAIN[key] = out
    return out


def stats(S):
    return {'strokes': len(S), 'points': sum(len(s['pts']) for s in S)}
