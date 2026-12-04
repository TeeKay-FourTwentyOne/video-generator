#!/usr/bin/env python3
"""Style emitters, second design: stock chart, engraved timber, lantern night, garden certificate.

All four read the same node states, arrows and camera, cross-blend on the
timeline's weights, and write native DrawingML shapes only.
"""
import math

import engrave
from dml import Slide, solid, lin, rad, ln, effects, NOFILL, W, H
from scene import (Camera, style, node_state, edge_paths, box_faces, visible, hull, offset_convex, ease, clamp, truncate, point_along,
                   local_to_world, title_at, self_loop, is_human, title_changes, CURL, ghost_lit, NODES, SURVIVOR, GHOSTS, CEO_PARENT, WALL_K, BW, BH, BD, T1, T2, T2B, T3, T4, TF,
                   level_y, level_z, XA, cross, sub, norm, dot)

FOG = (22, 30, 50)
HAZE = (232, 224, 203)
AMBER = (255, 184, 82)
APERTURE = 7600.0
BLUE = (68, 114, 196)
PAPER = (241, 234, 215)
WALNUT = (118, 76, 44)
BEAD = (226, 84, 34)
SEPIA = (58, 36, 16)


def hx(c):
    return '%02X%02X%02X' % tuple(int(clamp(round(v), 0, 255)) for v in c)


def mix(a, b, u):
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))


def sc(c, k):
    return tuple(min(255.0, v * k) for v in c)


WOOD = dict(front=((216, 174, 118), (200, 156, 102)), top=((230, 194, 142), (222, 184, 130)), left=((180, 134, 84), (166, 122, 74)),
            right=((160, 116, 70), (148, 106, 62)), bottom=((122, 86, 50), (116, 80, 46)), back=((122, 86, 50), (122, 86, 50)))
LIT = dict(front=((255, 243, 208), (255, 198, 98)), top=((255, 226, 156), (255, 206, 122)), left=((240, 164, 62), (206, 124, 38)),
           right=((232, 152, 52), (190, 110, 30)), bottom=((176, 100, 30), (150, 82, 22)), back=((150, 82, 22), (150, 82, 22)))
DARK = dict(front=((26, 32, 46), (19, 24, 36)), top=((34, 41, 58), (28, 34, 49)), left=((16, 20, 31), (13, 17, 26)),
            right=((14, 18, 28), (11, 14, 22)), bottom=((9, 11, 18), (9, 11, 18)), back=((9, 11, 18), (9, 11, 18)))
DENS = dict(front=((228, 194, 142), (214, 176, 122)), ch_t=((242, 216, 170), (236, 208, 160)), ch_l=((220, 186, 136), (212, 178, 128)),
            ch_r=((178, 138, 92), (170, 130, 84)), ch_b=((162, 122, 78), (154, 114, 72)), top=((230, 194, 142), (222, 184, 130)),
            left=((180, 134, 84), (166, 122, 74)), right=((160, 116, 70), (148, 106, 62)), bottom=((122, 86, 50), (116, 80, 46)),
            back=((122, 86, 50), (122, 86, 50)))
SHADE = dict(front=1.0, top=1.1, left=0.86, right=0.74, bottom=0.6, back=0.6)


def fogf(depth):
    return (1 - math.exp(-max(0.0, depth - 350) / 2400.0)) * 0.88


def hazef(depth):
    return (1 - math.exp(-max(0.0, depth - 1500) / 2600.0)) * 0.9


def face_colors(name, st, litv, depth):
    base = 'front' if name.startswith('ch_') else name
    c0 = c1 = BLUE
    if st['space'] > 0:
        w0, w1 = (mix(c, HAZE, hazef(depth)) for c in WOOD[base])
        c0, c1 = mix(c0, w0, st['space']), mix(c1, w1, st['space'])
    if st['light'] > 0:
        l0, l1 = (mix(DARK[base][i], LIT[base][i], litv) for i in (0, 1))
        f = fogf(depth) * (1 - 0.55 * litv)
        c0, c1 = mix(c0, mix(l0, FOG, f), st['light']), mix(c1, mix(l1, FOG, f), st['light'])
    if st['dens'] > 0:
        c0, c1 = mix(c0, DENS[name][0], st['dens']), mix(c1, DENS[name][1], st['dens'])
    return c0, c1


def falloff(color, a):
    prof = ((0, 1.0), (0.1, 0.8), (0.2, 0.56), (0.3, 0.35), (0.4, 0.19), (0.5, 0.09), (0.6, 0.03), (0.69, 0.0), (1, 0.0))
    return rad([(p, color, a * v) for p, v in prof])


def grad(c0, c1, alpha=1.0):
    if c0 == c1:
        return solid(hx(c0), alpha)
    return lin([(0, hx(c0), alpha), (1, hx(c1), alpha)], 90)


def blur_poly(s, pts, c0, c1, R, alpha=1.0, max_layers=14):
    """Depth-of-field stand-in: nested offset copies whose alphas sum to a smooth edge."""
    n = int(clamp(math.ceil(R * 1.3), 3, max_layers))
    prev = 0.0
    for k in range(1, n + 1):
        d = R - (k - 0.5) * (2 * R / n)
        u = (k - 0.5) / n
        o = alpha if k == n else alpha * u * u * (3 - 2 * u)
        a = 1 - (1 - o) / (1 - prev) if prev < 0.999 else 1.0
        prev = o
        q = offset_convex(pts, d)
        if q and a > 0.004:
            s.path(q, grad(c0, c1, clamp(a)))


_SKY = None


def sky_lines():
    global _SKY
    if _SKY is None:
        _SKY = [[(x, 14 + i * 15.0 + 3.0 * math.sin(x * 0.012 + i * 0.7) + 1.5 * math.sin(x * 0.043 - i)) for x in range(-10, W + 20, 16)] for i in range(48)]
    return _SKY


class Frame:
    def __init__(self, t, quality='low', strokes=None):
        self.t, self.q = t, quality
        self.st = style(t)
        self.cam = Camera(t)
        self.strokes = strokes
        self.draw = []
        self.lw = self.st['light'] * (1 - self.st['dens'])
        self.sw = self.st['space'] * (1 - self.st['light']) * self.st['depth']

    # ---------------------------------------------------------------- ground
    def background(self, s):
        st = self.st
        top, bot = (255, 255, 255), (255, 255, 255)
        top, bot = mix(top, PAPER, st['space']), mix(bot, (224, 214, 190), st['space'])
        top, bot = mix(top, (7, 10, 20), st['light']), mix(bot, (17, 24, 42), st['light'])
        top, bot = mix(top, PAPER, st['dens']), mix(bot, PAPER, st['dens'])
        s.bg = hx(mix(top, bot, 0.5))
        s.rect(-2, -2, W + 4, H + 4, grad(top, bot), name='Ground')
        pw = st['space'] * (1 - st['light']) * (1 - st['dens'])
        if pw > 0.05:
            s.path([list(r) for r in sky_lines()], NOFILL, ln('BFB28C', 0.35, 0.7 * pw), closed=False, name='Paper ruling')
        if self.lw > 0.05:
            s.path([list(r) for r in sky_lines()], NOFILL, ln('2C3E66', 0.35, 0.55 * self.lw), closed=False, name='Night sky ruling')
        if st['dens'] > 0.99:
            s.ellipse(W / 2, H / 2, W * 0.78, H * 0.78, rad([(0, 'FFFFFF', 0.0), (0.62, 'FFFFFF', 0.0), (1, '8A7A50', 0.34)]), name='Paper vignette')

    def blur_at(self, depth):
        if self.lw <= 0 or self.q != 'high':
            return 0.0
        return clamp(abs(1 / depth - 1 / self.cam.focus) * APERTURE - 0.6, 0, 22) * self.lw

    # ---------------------------------------------------------------- the wider organization
    def ghosts(self, s):
        st, cam, t = self.st, self.cam, self.t
        if st['dens'] > 0.5:
            return
        depth = st['depth']
        lines, loops = {}, {}
        era = 0 if t < T1 else 1 if t < T2 else 2
        prefix = ('', 'Senior ', 'Principal Senior ')[era]

        def elbow(c, p):
            yb = (c[1] + BH / 2 + p[1] - BH / 2) / 2
            return [(c[0], c[1] + BH / 2, c[2]), (c[0], yb, c[2]), (p[0], yb, c[2]), (p[0], yb, p[2]), (p[0], p[1] - BH / 2, p[2])]
        conns = []
        if t >= 1.0:
            conns.append(((0.0, level_y(0), level_z(0) * depth), (CEO_PARENT[0], CEO_PARENT[1], CEO_PARENT[2] * depth), 1.0))
        for g in GHOSTS:
            x, y, z = g['pos0']
            pos = (x, y, z * depth)
            gl = ghost_lit(g, t)
            alive = 1 - ease(t, g['out'] - 0.5, g['out'])
            if g['parent'] and t >= 1.0 and alive > 0.02:
                p = g['parent']
                conns.append((pos, (p[0], p[1], p[2] * depth), alive))
            if not cam.on_screen(pos, 120):
                continue
            ctr = cam.project(pos)
            d = ctr[2]
            near = d < 2400 and self.q == 'high'
            half = (BW / 2, BH / 2, max(0.01, BD / 2 * st['thick']))
            for nm, pts, nrm in box_faces(pos, half):
                if (nm != 'front' and not near) or not visible(pts, nrm, cam):
                    continue
                q, fd = cam.poly(pts)
                if not q:
                    continue
                c0, c1 = face_colors(nm, st, gl, fd)
                self.draw.append((fd, lambda s, q=q, c0=c0, c1=c1: s.path(q, grad(c0, c1) if near else solid(hx(mix(c0, c1, 0.5))), name='Colleague')))
                if near and st['space'] > 0.4 and d < 1900 and self.blur_at(d) < 1.2:
                    runs = []
                    for stroke in engrave.grain(g['id'], half, 'low').get(nm, []):
                        runs += cam.line([(pos[0] + u, pos[1] + v, pos[2] + w_) for u, v, w_ in stroke])
                    if runs:
                        gc = mix(SEPIA, mix((70, 84, 112), (122, 70, 16), gl), st['light'])
                        self.draw.append((fd - 0.1, lambda s, runs=runs, gc=gc, d=d: s.path(runs, NOFILL, ln(hx(gc), max(0.25, 0.42 * cam.f / d), 0.5, cap='rnd'), closed=False, name='Grain')))
            if t > g['out'] - 0.5 and d < 3600:   # every colleague's line curls home too
                lp = truncate(self_loop(dict(pos=pos, half=half)), ease(t, g['out'] - 0.5, g['out'] + 0.1))
                for run in cam.line(lp):
                    loops.setdefault(round(clamp(6.0 * cam.f / d, 0.4, 5) * 2) / 2, []).append(run)
            sc_ = cam.f / d
            if self.lw > 0.02 and gl > 0.05 and d < 5200:
                a = 0.30 * gl * self.lw * (1 - 0.6 * fogf(d))
                self.draw.append((d + 30, lambda s, ctr=ctr, sc_=sc_, a=a: s.ellipse(ctr[0], ctr[1], 190 * sc_, 150 * sc_, falloff(hx(AMBER), a), name='Colleague glow')))
            size = 13.5 * sc_
            la = clamp((size - 3.4) / 1.4)
            if la > 0.03:
                human = t >= g['out'] - 0.5
                col = mix((255, 255, 255), SEPIA, st['space'])
                col = mix(col, mix((176, 190, 222) if human else (52, 62, 84), (74, 38, 0), gl), st['light'])
                txt = g['human'] if human else prefix + g['title']
                self.draw.append((d - BD, lambda s, ctr=ctr, sc_=sc_, size=size, col=col, txt=txt, la=la, human=human: s.text(
                    txt, ctr[0] - BW * sc_ * 0.65, ctr[1] - BH * sc_ / 2, BW * sc_ * 1.3, BH * sc_, min(size * (1.15 if human else 1), 250 * sc_ / len(txt)), hx(col), la,
                    italic=human, font='Arial' if st['space'] < 0.5 else 'Baskerville', name='Colleague label')))
        for c, p, alive in conns:
            for run in cam.line(elbow(c, p)):
                d = cam.to_cam(c)[2]
                if d < cam.NEAR:
                    continue
                wpx = 1.5 * (1 - st['space']) + st['space'] * clamp(6.5 * cam.f / d, 0.35, 5)
                col = mix((127, 127, 127), mix(WALNUT, HAZE, hazef(d) * 0.8), st['space'])
                col = mix(col, mix((70, 52, 40), FOG, fogf(d) * 0.8), st['light'])
                key = (round(wpx * 2) / 2, hx(col), round(alive, 1))
                lines.setdefault(key, []).append(run)
        for (wpx, col, alive), runs in sorted(lines.items()):
            for i in range(0, len(runs), 400):
                s.path(runs[i:i + 400], NOFILL, ln(col, wpx, alive, join='miter'), closed=False, name='Reporting lines beyond')
        for wpx, runs in sorted(loops.items()):
            self.draw.append((1e6, lambda s, wpx=wpx, runs=runs: s.path(runs, NOFILL, ln('3A4660', wpx, 0.9 * max(self.lw, 0.3), join='miter'), closed=False, name='Colleague self-report')))

    # ---------------------------------------------------------------- boxes
    def add_box(self, n):
        st, cam, t, lw = self.st, self.cam, self.t, self.lw
        ctr = cam.project(n['pos'])
        if ctr is None:
            return
        sc_ = cam.f / ctr[2]
        if n.get('outline'):
            q, d = cam.poly(box_faces(n['pos'], n['half'])[0][1])
            if q:
                col = mix(SEPIA, (120, 140, 184), st['light'])
                self.draw.append((d, lambda s: s.path(q, solid(hx(mix(PAPER, (14, 19, 32), st['light'])), 0.35), ln(hx(col), max(0.6, 1.6 * sc_), 0.9), name='To be hired')))
                self.draw.append((d - 1, lambda s: s.text('TBH', ctr[0] - 60 * sc_, ctr[1] - 20 * sc_, 120 * sc_, 40 * sc_, 15 * sc_ * n['half'][0] / (BW / 2), hx(col), 0.9, italic=True, font='Baskerville', name='TBH label')))
            return
        surv = n['id'] == SURVIVOR
        chamfer = engrave.CHAMFER * ease(t, T4 + 0.15, T4 + 1.0) if surv else 0.0
        faces = [(nm, pts, nrm) for nm, pts, nrm in box_faces(n['pos'], n['half'], n['rot'], chamfer) if visible(pts, nrm, cam)]
        allpts, maxd, fdepth = [], 0.0, None
        R = self.blur_at(ctr[2])
        show_grain = st['space'] > 0.4 and R <= 1.2 and not (surv and st['dens'] > 0.4)
        gr = engrave.grain(n['id'], n['half'], self.q) if show_grain else {}
        gcol = mix(SEPIA, mix((70, 84, 112), (122, 70, 16), n['lit']), st['light'])
        galpha = (0.72 if self.q == 'high' else 0.5) * ease(t, T1 + 0.3, T1 + 1.2) * (1 - 0.35 * st['light'] * (1 - n['lit']))
        for nm, pts, nrm in faces:
            q, d = cam.poly(pts)
            if not q:
                continue
            allpts += q
            maxd = max(maxd, d)
            if nm == 'front':
                fdepth = d
            c0, c1 = face_colors(nm, st, n['lit'], d)
            runs = []
            for stroke in gr.get(nm, []):
                runs += cam.line([local_to_world(n['pos'], n['rot'], p) for p in stroke])

            def fn(s, q=q, c0=c0, c1=c1, nm=nm, runs=runs):
                if R > 0.8:
                    blur_poly(s, q, c0, c1, R)
                else:
                    s.path(q, grad(c0, c1), name=f'{n["id"]} / {nm}')
                    if runs and galpha > 0.03:
                        s.path(runs, NOFILL, ln(hx(gcol), max(0.25, 0.42 * sc_), galpha, cap='rnd'), closed=False, name='Grain')
            self.draw.append((d, fn))
        if not allpts:
            return
        hl = hull(allpts)
        if self.sw > 0.02 and len(hl) >= 3:
            k = WALL_K * sc_
            c_hide = face_colors('front', st, n['lit'], ctr[2])[0]
            self.draw.append((maxd + 0.4, lambda s: s.path(hl, solid(hx(c_hide)), fx=effects(shadow=(k * 0.07, min(64, k * 0.17), 52, '3A2A18', 0.36 * self.sw)), name='Slab shadow caster')))
        if lw > 0.01 and n['lit'] > 0.03 and len(hl) >= 3:
            lit_a = n['lit'] * lw

            def glow(s):
                r = 210 * sc_ + 4 * R
                s.ellipse(ctr[0], ctr[1], r * 1.5, r * 1.2, falloff(hx(AMBER), 0.42 * lit_a), name='Fog glow')
                if self.q == 'high' and R < 3:   # the glow, hatched: engraved rays
                    r0 = 92 * sc_
                    rays = [[(ctr[0] + r0 * (1.0 + 0.12 * (j % 3)) * math.cos(a) * 1.25, ctr[1] + r0 * (1.0 + 0.12 * (j % 3)) * math.sin(a) * 0.8),
                             (ctr[0] + r0 * (1.75 + 0.3 * (j % 2)) * math.cos(a) * 1.25, ctr[1] + r0 * (1.75 + 0.3 * (j % 2)) * math.sin(a) * 0.8)]
                            for j, a in enumerate(math.tau * j / 44 for j in range(44))]
                    s.path(rays, NOFILL, ln(hx(AMBER), max(0.3, 0.5 * sc_), 0.42 * lit_a, cap='rnd'), closed=False, name='Engraved rays')
                for b, al in ((70, 0.55), (22, 0.8), (7, 1.0)) if self.q == 'high' else ((30, 0.8),):
                    s.path(hl, solid(hx((255, 170, 60)), clamp(al * lit_a)), fx=effects(shadow=(b * sc_ + R, 0, 0, hx((255, 176, 70)), 1.0)), name='Bloom')
            self.draw.append((maxd + 0.6, glow))
        front = next((f for f in faces if f[0] == 'front'), None)
        if front and R < 9:
            p0, p1, p2 = (cam.project(p) for p in front[1][:3])
            if p0 and p1 and p2:
                ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
                fore = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / max(1e-6, 2 * (n['half'][0] - chamfer) * sc_)
                txt = title_at(n['id'], t)
                longest = max(len(l) for l in txt.split('\n'))
                base = min(15.0 if '\n' not in txt else 11.5, 275.0 / longest)
                size = base * sc_ * clamp(fore * 1.08, 0.5, 1.0)
                mx, my = (p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2
                human = is_human(n['id'], t)
                col = mix((255, 255, 255), SEPIA, st['space'])
                col = mix(col, mix((176, 190, 222) if human else (52, 62, 84), (74, 38, 0), n['lit']), st['light'])
                if human:
                    size *= 1.2
                a_plain = 1 - ease(t, T4 + 0.1, T4 + 0.6) if surv else 1.0
                a_title = ease(t, T4 + 1.3, T4 + 1.9) if surv else 0.0
                font = 'Arial' if st['space'] < 0.5 else 'Baskerville'
                rot = ang if abs(ang) > 0.15 else 0

                def label(s):
                    bw, bh = BW * sc_ * 1.4, BH * sc_
                    if size >= 2.4 and a_plain > 0.02:
                        soft = effects(shadow=(R * 0.9, 0, 0, hx(col), 1.0)) if R > 1.2 else ''
                        s.text(txt, mx - bw / 2, my - bh / 2, bw, bh, size, hx(col), a_plain * (clamp(1.6 / R, 0.25, 1) if R > 1.2 else 1),
                               italic=human, font=font, fx=soft, rot=rot, name=f'{n["id"]} label')
                    if a_title > 0.02:
                        s.text('GARDENER', mx - bw / 2, my - bh / 2, bw, bh, 10.2 * sc_, '2E1C0C', a_title, bold=True,
                               font='Copperplate', spacing=1.6 * sc_ / 3.45, rot=rot, name='Engraved title')
                self.draw.append(((fdepth or ctr[2]) - 0.5, label))

    # ---------------------------------------------------------------- arrows
    def _prism(self, ctr, half, color_fn, R_cap=4, shadow=False):
        cam = self.cam
        faces = box_faces(ctr, tuple(half))
        if shadow and self.sw > 0.02:
            allq = [p for p in (cam.project(v) for _, fp, _ in faces for v in fp) if p]
            if len(allq) >= 3:
                dm = sum(p[2] for p in allq) / len(allq)
                hl0 = hull([(p[0], p[1]) for p in allq])
                k = WALL_K * cam.f / dm
                if len(hl0) >= 3:
                    self.draw.append((max(p[2] for p in allq) + 0.4, lambda s: s.path(
                        hl0, solid(hx(sc(WALNUT, 0.9))), fx=effects(shadow=(k * 0.07, min(64, k * 0.17), 52, '3A2A18', 0.17 * self.sw)), name='Strut shadow caster')))
        for nm, fp, nrm in faces:
            if not visible(fp, nrm, cam):
                continue
            q, dep = cam.poly(fp)
            if not q:
                continue
            c = color_fn(nm, dep)
            R = self.blur_at(dep)

            def fn(s, q=q, c=c, R=R):
                if R > 1.0:
                    blur_poly(s, q, c, c, R, max_layers=R_cap)
                else:
                    s.path(q, solid(hx(c)), name='Strut')
            self.draw.append((dep, fn))

    def add_edge(self, e):
        st, cam, t = self.st, self.cam, self.t
        pts = truncate(e['pts'], e['grow'])
        if len(pts) < 2:
            return
        if st['space'] < 0.999:
            for q in cam.line(pts):
                d = cam.to_cam(pts[len(pts) // 2])[2]
                self.draw.append((d + 2, lambda s, q=q: s.path(q, NOFILL, ln('7F7F7F', 1.5, 1 - st['space'], join='miter'), closed=False, name='Connector')))
        if st['space'] <= 0.02:
            return
        hw = (3.4 if e['tree'] else 2.6) * st['space']
        base = WALNUT if e['tree'] else sc(WALNUT, 0.82)
        if e['loop']:
            base = (62, 102, 66)
        dark = mix((34, 40, 56), (184, 104, 36), clamp(e['lit']) * 0.6)

        def colour(nm, dep, base=base):
            c = mix(sc(base, SHADE[nm]), HAZE, hazef(dep) * 0.8)
            if st['light'] > 0:
                c = mix(c, mix(sc(dark, 0.55 + 0.55 * SHADE[nm]), FOG, fogf(dep)), st['light'])
            return c
        for a, b in zip(pts, pts[1:]):
            d = [abs(b[i] - a[i]) for i in range(3)]
            L = max(d)
            if L < 0.5:
                continue
            ax = d.index(L)
            sgn = 1 if b[ax] > a[ax] else -1
            spans = [(0.0, L)]
            if e['dotted']:
                spans, u = [], 0.0
                while u < L:
                    spans.append((u, min(L, u + 13)))
                    u += 22
            for u0, u1 in spans:
                half = [hw, hw, hw]
                half[ax] = (u1 - u0) / 2 + (hw if not e['dotted'] else 0)
                ctr = list(a)
                ctr[ax] = a[ax] + sgn * (u0 + u1) / 2
                self._prism(tuple(ctr), half, colour, shadow=not e['dotted'] and L > 30)
        # arrowhead at the boss end
        if e['arrow'] and len(pts) >= 2:
            a, b = pts[-2], pts[-1]
            d = sub(b, a)
            L = math.sqrt(dot(d, d))
            if L > 6:
                u = norm(d)
                side = (0, 0, 1) if abs(u[2]) < 0.9 else (1, 0, 0)
                v1 = norm(cross(u, side))
                v2 = cross(u, v1)
                bc = tuple(b[i] - u[i] * 15 for i in range(3))
                corners = [tuple(bc[i] + (v1[i] * sx + v2[i] * sy) * 8.5 * st['space'] for i in range(3)) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
                cen = tuple(bc[i] + u[i] * 5 for i in range(3))
                for i in range(4):
                    tri = [corners[i], corners[(i + 1) % 4], b]
                    nrm = norm(cross(sub(tri[1], tri[0]), sub(tri[2], tri[0])))
                    fc = tuple(sum(p[j] for p in tri) / 3 for j in range(3))
                    if dot(nrm, sub(fc, cen)) < 0:
                        nrm = tuple(-x for x in nrm)
                    if dot(sub(cam.pos, fc), nrm) <= 0:
                        continue
                    q, dep = cam.poly(tri)
                    if q:
                        c = colour(('top', 'left', 'bottom', 'right')[i], dep)
                        self.draw.append((dep - 0.2, lambda s, q=q, c=c: s.path(q, solid(hx(sc(c, 1.12))), name='Arrowhead')))
        # a pulse travelling toward the boss; in the tangle they circulate
        if not e['loop'] and e['grow'] > 0.97 and st['space'] > 0.6:
            p = point_along(e['pts'], (t * 0.42 + e['phase']) % 1.0)
            lit_a = self.lw * clamp(e['lit'])

            def bead(nm, dep):
                return mix(sc(BEAD, SHADE[nm]), mix((70, 60, 60), (255, 240, 196), clamp(e['lit'])), st['light'])
            self._prism(p, [5.2, 5.2, 5.2], bead, R_cap=3)
            if lit_a > 0.05:
                q = cam.project(p)
                if q:
                    r = 46 * cam.f / q[2]
                    self.draw.append((q[2] + 8, lambda s, q=q, r=r: s.ellipse(q[0], q[1], r, r, falloff('FFE0A0', 0.5 * lit_a), name='Pulse glow')))

    def fog(self):
        lw = self.lw
        if lw <= 0.01:
            return
        for depth in ((480, 820, 1250, 1800, 2600, 3600, 4800) if self.q == 'high' else (820, 1800, 3600)):
            self.draw.append((depth, lambda s: s.rect(-2, -2, W + 4, H + 4, lin([(0, '34446A', 0.03 * lw), (0.55, '34446A', 0.06 * lw), (1, '46567C', 0.13 * lw)], 90), name='Fog sheet')))

    # ---------------------------------------------------------------- engraving
    def engraving(self, s, layers):
        if not self.strokes or self.st['dens'] <= 0:
            return
        cam, t = self.cam, self.t
        node = node_state(SURVIVOR, t)
        ox, oy, oz = node['pos']
        groups, fills = {}, []
        for k in self.strokes:
            if k['layer'] not in layers or t <= k['on']:
                continue
            frac = clamp((t - k['on']) / k['dur'])
            pts = k['pts'][:max(2, math.ceil(frac * len(k['pts'])))]
            if k.get('fill') and frac >= 1:
                fa = k['fill'][1] * ease(t, k['on'] + k['dur'], k['on'] + k['dur'] + 0.35)
                for q in cam.line([(ox + u, oy + v, oz + z) for u, v, z in pts]):
                    fills.append((k['layer'], q, k['fill'][0], fa, k['w'], k['col']))
                continue
            for q in cam.line([(ox + u, oy + v, oz + z) for u, v, z in pts]):
                groups.setdefault((k['layer'], k['w'], k['col'], k['alpha']), []).append(q)
        for layer, q, fc, fa, w, col in fills:
            s.path(q, solid(fc, fa), ln(col, w, 1, cap='rnd'), closed=True, name=f'Engraving {layer} leaf or petal')
        for (layer, w, col, alpha), subs in sorted(groups.items(), key=lambda kv: (kv[0][0], -kv[0][1])):
            batch, count = [], 0
            for q in subs:
                batch.append(q)
                count += len(q)
                if count > 2400:
                    s.path(batch, NOFILL, ln(col, w, alpha, cap='rnd'), closed=False, name=f'Engraving {layer}')
                    batch, count = [], 0
            if batch:
                s.path(batch, NOFILL, ln(col, w, alpha, cap='rnd'), closed=False, name=f'Engraving {layer}')

    def certificate_text(self, s):
        t, cam = self.t, self.cam
        a = ease(t, T4 + 1.2, T4 + 1.9)
        if a <= 0.02 or self.st['dens'] <= 0 or self.q != 'high':
            return
        node = node_state(SURVIVOR, t)
        ox, oy, oz = node['pos']
        sc_ = cam.scale_at(node['pos'])
        micro = 'ANALYST  ·  SENIOR ANALYST II  ·  LEAD PRINCIPAL SENIOR ANALYST II  ·  GLOBAL LEAD PRINCIPAL SENIOR ANALYST II (INTERIM)  ·  ' * 2
        for sy in (-1, 1):
            p = cam.project((ox, oy + sy * (engrave.FV - 23.5), oz))
            if p:
                s.text(micro, p[0] - 560, p[1] - 5, 1120, 10, 0.95 * sc_, engrave.INK, a * 0.8, font='Copperplate', spacing=0.2, name='Microprint of former titles')

    def highlight(self, s):
        """Someone circled one box on the slide in red pen; the ring stays with it in space."""
        t, cam, st = self.t, self.cam, self.st
        a = ease(t, 1.5, 1.6) * (1 - ease(t, T4 - 2.4, T4 - 1.6))
        n = node_state(SURVIVOR, t)
        if a <= 0.02 or n is None:
            return
        x, y, z = n['pos']
        zf = z + n['half'][2] + 0.5
        m = 97
        cnt = max(2, math.ceil(m * ease(t, 1.5, 2.15)))
        pts = []
        for j in range(cnt):
            u = j / (m - 1)
            ang = -2.2 + u * math.tau * 1.07
            k = 1 + 0.045 * u + 0.02 * math.sin(3 * ang)
            pts.append(local_to_world((x, y, zf), n['rot'], ((BW / 2 + 20) * k * math.cos(ang), (BH / 2 + 15) * k * math.sin(ang), 0)))
        sc_ = cam.scale_at(n['pos'])
        col = mix((214, 48, 36), (255, 122, 74), st['light'])
        for run in cam.line(pts):
            s.path(run, NOFILL, ln(hx(col), clamp(2.4 * sc_, 1.6, 9), 0.92 * a, cap='rnd'), closed=False, name='Red pen ring')

    def callout(self, s):
        """Each promotion of the one we follow is announced on a card pinned to its box."""
        t, cam = self.t, self.cam
        n = node_state(SURVIVOR, t)
        if n is None:
            return
        for hit, old, new in title_changes():
            d = t - hit
            if not (0.12 <= d < 2.75):
                continue
            a = ease(d, 0.12, 0.3) * (1 - ease(d, 2.4, 2.75))
            p = cam.project(n['pos'])
            if not p:
                return
            sc_ = cam.f / p[2]
            w = max(len(new) * 9.6, len(old) * 6.4) + 44
            hgt = 66
            cx = clamp(p[0] + 40, w / 2 + 24, W - w / 2 - 24)
            cy = clamp(p[1] + BH * sc_ / 2 + 26 + hgt / 2 + 14 * (1 - ease(d, 0.12, 0.4)), hgt / 2 + 20, H - hgt / 2 - 20)
            x0, y0 = cx - w / 2, cy - hgt / 2
            tipx = clamp(p[0], x0 + 16, x0 + w - 16)
            s.path([(tipx - 9, y0 + 1), (p[0], p[1] + BH * sc_ / 2 + 3), (tipx + 9, y0 + 1)], solid('FBF6E6', a), ln('3A2410', 0.8, a), name='Promotion pointer')
            s.rect(x0, y0, w, hgt, solid('FBF6E6', a), ln('3A2410', 0.8, a), fx=effects(shadow=(14, 5, 60, '000000', 0.35 * a)), name='Promotion card')
            s.rect(x0 + 4, y0 + 4, w - 8, hgt - 8, NOFILL, ln('3A2410', 0.3, a), name='Promotion card rule')
            s.rect(x0, y0, 5, hgt, solid('D63024', a), name='Promotion card tab')
            s.text(old, x0 + 12, y0 + 9, w - 24, 18, 12.5, '8A7A66', a, font='Baskerville', name='Former title')
            strike = clamp((d - 0.35) / 0.3)
            if strike > 0:
                lw_ = len(old) * 5.9
                s.path([(cx - lw_ / 2, y0 + 18.5), (cx - lw_ / 2 + lw_ * strike, y0 + 18.5)], NOFILL, ln('D63024', 1.3, a, cap='rnd'), closed=False, name='Struck through')
            s.text(new, x0 + 12, y0 + 30, w - 24, 28, 19, '2A1808', a * ease(d, 0.5, 0.75), bold=True, font='Baskerville', name='New title')

    def furniture(self, s):
        a = 1 - ease(self.t, T1, T1 + 0.3)
        if a <= 0.01:
            return
        s.text('Organizational Structure', 48, 18, 700, 44, 28, '262626', a, align='l', font='Arial', name='Title')
        s.text('Confidential', 48, 692, 300, 18, 11, '7F7F7F', a, align='l', font='Arial', name='Footer')
        s.text('4 / 212', 1150, 692, 82, 18, 11, '7F7F7F', a, align='r', font='Arial', name='Slide number')

    def swell(self, s):
        """The survivor's light blooms out into paper."""
        t = self.t
        if not (T4 - 0.3 <= t < T4 + 0.35):
            return
        n = node_state(SURVIVOR, t)
        p = self.cam.project(n['pos'])
        if not p:
            return
        u = ease(t, T4 - 0.3, T4 + 0.2)
        r = 120 + 2600 * u * u
        a = 0.85 * u * (1 - ease(t, T4 + 0.1, T4 + 0.35))
        s.ellipse(p[0], p[1], r, r, rad([(0, 'FFF2CC', a), (0.5, 'FFE2A0', a * 0.7), (0.7, 'FFD27A', 0), (1, 'FFD27A', 0)]), name='Swell')

    # ---------------------------------------------------------------- compose
    def slide(self):
        t, st = self.t, self.st
        if st['black']:
            return Slide('000000')
        s = Slide()
        nodes = [n for n in (node_state(i, t) for i in [x[0] for x in NODES] + ['tbh']) if n]
        self.background(s)
        self.ghosts(s)
        self.engraving(s, (0, 1, 2, 3, 4))
        for n in nodes:
            self.add_box(n)
        for e in edge_paths(t):
            self.add_edge(e)
        self.fog()
        for _, fn in sorted(self.draw, key=lambda d: -d[0]):
            fn(s)
        self.highlight(s)
        self.engraving(s, (5, 6))
        self.certificate_text(s)
        self.callout(s)
        self.swell(s)
        self.furniture(s)
        return s
