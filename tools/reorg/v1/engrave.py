#!/usr/bin/env python3
"""Banknote line work for the last box: guilloche, rosette, wave field and hatching.

Every stroke is defined once, seeded, in the box's own object space (units from
the box centre, z from the chart plane) and only projected per frame, so the
engraving cannot boil. Each stroke carries its own draw-on time.
"""
import math
import random

from scene import BW, BH, BD, LOOP

INK, TINT, OCHRE, PAPER = '12352B', '8FAE9B', 'B9A066', 'F1EAD7'
FU, FV = 185.0, 104.0      # half extent of the certificate at the final camera
CHAMFER = 6.5
ZF = BD / 2                # front face plane


def _stroke(layer, pts, w, col, alpha, on, dur):
    return dict(layer=layer, pts=pts, w=w, col=col, alpha=alpha, on=on, dur=dur)


def _rounded_rect(hw, hh, r, n):
    """Closed centre line sampled evenly by arc length; returns points and unit normals."""
    segs = []
    per = 4 * (hw - r) + 4 * (hh - r) + math.tau * r
    for k in range(n + 1):
        s = (k / n) * per
        # walk: top edge (left to right), corner, right edge, ...
        parts = [('l', 2 * (hw - r)), ('a', math.pi / 2 * r), ('l', 2 * (hh - r)), ('a', math.pi / 2 * r)] * 2
        i = 0
        while s > parts[i][1] and i < 7:
            s -= parts[i][1]; i += 1
        side = i // 2
        ang0 = [math.pi / 2, 0, -math.pi / 2, math.pi][side]  # outward normal on the straight
        if parts[i][0] == 'l':
            nx, ny = math.cos(ang0), math.sin(ang0)
            tx, ty = ny, -nx
            half = (hw - r) if side % 2 == 0 else (hh - r)
            ext = hh if side % 2 == 0 else hw
            x = nx * ext + tx * (-half + s)
            y = ny * ext + ty * (-half + s)
        else:
            a = ang0 - s / r
            nx, ny = math.cos(a), math.sin(a)
            tx, ty = math.cos(ang0 - math.pi / 2), math.sin(ang0 - math.pi / 2)
            half = (hw - r) if side % 2 == 0 else (hh - r)
            ext = hh if side % 2 == 0 else hw
            cx = math.cos(ang0) * (ext - r) + tx * half
            cy = math.sin(ang0) * (ext - r) + ty * half
            x, y = cx + nx * r, cy + ny * r
        segs.append((x, y, nx, ny))
    return segs


def _loop_path(n=260):
    """The connector: leaves the bottom of the box, wraps its right side, re-enters the top."""
    r, x1, y0, y1 = 12.0, 112.0, -BH / 2, BH / 2
    d = 24.0
    pts = []

    def line(a, b, k):
        for i in range(k):
            u = i / k
            pts.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))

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


def build(quality='high', seed=7):
    rnd = random.Random(seed)
    hi = quality == 'high'
    S = []

    # 0 -- wave field: the anti-copy ground
    pitch = 0.82 if hi else 5.0
    n = int(172 / pitch)
    for i in range(n + 1):
        v0 = -86 + i * pitch
        pts = []
        for k in range(0, 177 if hi else 60):
            u = -170 + k * (340 / (176 if hi else 59))
            v = v0 + 1.0 * math.sin(u * 0.085 + i * 0.37) + 0.7 * math.sin(u * 0.021 - i * 0.13)
            pts.append((u, v, 0))
        S.append(_stroke(0, pts, 0.3, TINT, 0.9, 23.3 + 1.1 * i / n, 0.7))

    # 1 -- rosette behind the box: two woven rings and a ray burst
    for ring, (r0, amp, lobes, phases) in enumerate(((70, 12, 24, 8 if hi else 3), (48, 8, 16, 6 if hi else 2))):
        for k in range(phases):
            ph = math.tau * k / phases
            m = 721 if hi else 181
            pts = [((r0 + amp * math.cos(lobes * a + ph)) * math.cos(a), (r0 + amp * math.cos(lobes * a + ph)) * math.sin(a), 0)
                   for a in (math.tau * j / (m - 1) for j in range(m))]
            S.append(_stroke(1, pts, 0.3, OCHRE, 0.95, 23.8 + 0.12 * k + 0.3 * ring, 1.0))
    rays = 180 if hi else 36
    for k in range(rays):
        a = math.tau * k / rays
        r1 = 84 + (3 if k % 2 else 0)
        S.append(_stroke(1, [(34 * math.cos(a), 34 * math.sin(a), 0), (r1 * math.cos(a), r1 * math.sin(a), 0)],
                         0.25, OCHRE, 0.55, 24.0 + 0.8 * k / rays, 0.3))

    # 2 -- guilloche border band
    m = 1600 if hi else 320
    cl = _rounded_rect(FU - 11, FV - 11, 12, m)
    strands = 7 if hi else 2
    cycles = 150
    for k in range(strands):
        ph = math.tau * k / strands
        pts = []
        for j, (x, y, nx, ny) in enumerate(cl):
            s = j / m
            off = 3.4 * math.sin(math.tau * cycles * s + ph) + 1.2 * math.sin(math.tau * (cycles / 5) * s - 2 * ph)
            pts.append((x + nx * off, y + ny * off, 0))
        S.append(_stroke(2, pts, 0.3, INK, 0.85, 23.3 + 0.1 * k, 1.3))
    for off, wd in ((5.6, 0.6), (-5.6, 0.6), (6.8, 0.25), (-6.8, 0.25)):
        S.append(_stroke(2, [(x + nx * off, y + ny * off, 0) for x, y, nx, ny in cl[::4 if hi else 8] + [cl[-1]]], wd, INK, 1, 23.3, 1.3))
    # corner rosettes carry the headcount
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (FU - 34), sy * (FV - 34)
            for k in range(6 if hi else 2):
                ph = math.tau * k / 6
                mm = 361 if hi else 91
                pts = [(cx + (10 + 3.2 * math.cos(9 * a + ph)) * math.cos(a), cy + (10 + 3.2 * math.cos(9 * a + ph)) * math.sin(a), 0)
                       for a in (math.tau * j / (mm - 1) for j in range(mm))]
                S.append(_stroke(2, pts, 0.3, INK, 0.8, 24.2 + 0.05 * k, 0.6))

    # 3 -- cast shadow under the box: diagonal hatch, ragged ends, one cross pass
    hx, hy = BW / 2, BH / 2
    sx0, sy0 = 7.0, -7.0
    for pas, (ang, pit, al) in enumerate(((-45, 0.85, 0.9), (20, 1.5, 0.6)) if hi else ((-45, 3.4, 0.9),)):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        k = -int(120 / pit)
        while k * pit < 120:
            o = k * pit
            k += 1
            # line: p = o*(−sa, ca) + s*(ca, sa); clip to the shifted rectangle
            lo, hi_ = -1e9, 1e9
            ox, oy = -sa * o, ca * o
            for (p0, d, mn, mx) in ((ox, ca, sx0 - hx, sx0 + hx), (oy, sa, sy0 - hy, sy0 + hy)):
                if abs(d) < 1e-9:
                    if not (mn <= p0 <= mx):
                        lo, hi_ = 1, 0
                    continue
                a, b = (mn - p0) / d, (mx - p0) / d
                lo, hi_ = max(lo, min(a, b)), min(hi_, max(a, b))
            if hi_ - lo < 0.5:
                continue
            lo -= rnd.random() * 2.2
            hi_ += rnd.random() * 2.2
            S.append(_stroke(3, [(ox + ca * lo, oy + sa * lo, 0), (ox + ca * hi_, oy + sa * hi_, 0)],
                             0.35 if pas == 0 else 0.25, INK, al, 24.4 + 0.9 * rnd.random(), 0.25))

    # 4 -- the connector that reports to itself: a two-strand braid over a knocked-out bed
    lp = _loop_path()
    nm = _normals(lp)
    L0, L1 = LOOP
    S.append(_stroke(4, [(x, y, 0) for x, y in lp], 5.2, PAPER, 1, L0, L1 - L0))
    for off, wd in ((2.1, 0.5), (-2.1, 0.5)):
        S.append(_stroke(4, [(x + nx * off, y + ny * off, 0) for (x, y), (nx, ny) in zip(lp, nm)], wd, INK, 1, L0, L1 - L0))
    for ph in ((0, math.pi) if hi else (0,)):
        fine = []
        for j in range((len(lp) - 1) * 4 + 1):
            i, u = divmod(j, 4)
            i2 = min(i + 1, len(lp) - 1)
            x = lp[i][0] + (lp[i2][0] - lp[i][0]) * u / 4
            y = lp[i][1] + (lp[i2][1] - lp[i][1]) * u / 4
            nx, ny = nm[i]
            o = 1.5 * math.sin(j * 0.33 + ph)
            fine.append((x + nx * o, y + ny * o, 0))
        S.append(_stroke(4, fine, 0.35, INK, 1, L0, L1 - L0))

    # 5 -- front face: wavy tone lines that thicken toward the foot, reserved around the title
    fx, fy = hx - CHAMFER, hy - CHAMFER
    pit = 0.72 if hi else 3.8
    rows = int(2 * fy / pit)
    for i in range(1, rows):
        v0 = fy - i * pit
        tone = i / rows
        wd = 0.2 + 0.35 * tone ** 1.5
        run = []
        for k in range(0, 139):
            u = -fx + 1.2 + k * (2 * fx - 2.4) / 138
            v = v0 + 0.22 * math.sin(u * 0.42 + i * 0.9)
            inside = (u / 60.0) ** 2 + (v / 12.5) ** 2 < 1
            if inside:
                if len(run) > 1:
                    S.append(_stroke(5, run, wd, INK, 0.8, 24.0 + 1.2 * tone + 0.2 * rnd.random(), 0.5))
                run = []
            else:
                run.append((u, v, ZF))
        if len(run) > 1:
            S.append(_stroke(5, run, wd, INK, 0.8, 24.0 + 1.2 * tone + 0.2 * rnd.random(), 0.5))
    if hi:  # the foot of the face darkens with short interline ticks
        for i in range(int(rows * 0.5), rows):
            v0 = fy - (i + 0.5) * pit
            u = -fx + 2 + rnd.random() * 3
            while u < fx - 4:
                l = 1.5 + rnd.random() * 4 * (i / rows)
                if (u / 62.0) ** 2 + (v0 / 14.0) ** 2 > 1 and ((u + l) / 62.0) ** 2 + (v0 / 14.0) ** 2 > 1:
                    S.append(_stroke(5, [(u, v0, ZF), (min(u + l, fx - 2), v0, ZF)], 0.22, INK, 0.8, 24.6 + 0.9 * rnd.random(), 0.15))
                u += l + 1.2 + rnd.random() * 5 * (1.3 - i / rows)
    for ins, wd in ((2.2, 0.6), (3.4, 0.25)):
        a, b = fx - ins, fy - ins
        S.append(_stroke(5, [(-a, -b, ZF), (a, -b, ZF), (a, b, ZF), (-a, b, ZF), (-a, -b, ZF)], wd, INK, 1, 24.0, 0.8))
    cart = [(60.0 * math.cos(a), 12.5 * math.sin(a), ZF) for a in (math.tau * j / 120 for j in range(121))]
    S.append(_stroke(5, cart, 0.5, INK, 1, 24.5, 0.6))
    S.append(_stroke(5, [(u * 1.035, v * 1.14, z) for u, v, z in cart], 0.25, INK, 1, 24.5, 0.6))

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
            S.append(_stroke(6, [p, (oa[0], oa[1], zs)], 0.4 if dense else 0.22, INK, 0.9, 24.3 + 1.0 * rnd.random(), 0.2))
        if dense:
            for tt in ((0.3, 0.55, 0.8) if hi else (0.5,)):
                a = (inner_a[0] + (outer_a[0] - inner_a[0]) * tt, inner_a[1] + (outer_a[1] - inner_a[1]) * tt, ZF + (zs - ZF) * tt)
                b = (inner_b[0] + (outer_b[0] - inner_b[0]) * tt, inner_b[1] + (outer_b[1] - inner_b[1]) * tt, ZF + (zs - ZF) * tt)
                S.append(_stroke(6, [a, b], 0.3, INK, 0.9, 24.6, 0.6))
    chamfer((-fx, fy), (fx, fy), (-hx, hy), (hx, hy), False)      # top
    chamfer((-fx, -fy), (-fx, fy), (-hx, -hy), (-hx, hy), False)  # left
    chamfer((-fx, -fy), (fx, -fy), (-hx, -hy), (hx, -hy), True)   # bottom
    chamfer((fx, -fy), (fx, fy), (hx, -hy), (hx, hy), True)       # right
    S.append(_stroke(6, [(-hx, -hy, zs), (hx, -hy, zs), (hx, hy, zs), (-hx, hy, zs), (-hx, -hy, zs)], 0.6, INK, 1, 24.0, 0.8))
    return S


def stats(S):
    return {'strokes': len(S), 'points': sum(len(s['pts']) for s in S)}
