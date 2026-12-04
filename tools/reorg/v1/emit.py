#!/usr/bin/env python3
"""Style emitters: one scene, four looks, cross-blended by the timeline's weights.

Stock (flat Office chart), Space (shaded slabs and struts in front of a wall),
Light (lit volumes, bloom, fog, depth of field) and Density (banknote engraving)
all read the same node states and camera, and write native DrawingML shapes.
"""
import math

import engrave
from dml import Slide, solid, lin, rad, ln, effects, NOFILL, W, H
from scene import (Camera, style, node_state, edge_paths, box_faces, visible, hull, offset_convex, ease, clamp,
                   NODES, TITLE, SURVIVOR, WALL_Z, BW, BH, BD, norm, LEVEL)

LIGHT_DIR = norm((0.42, -0.55, -1.0))
FOG = (26, 33, 50)
AMBER = (255, 184, 82)
APERTURE = 7600.0


def hx(c):
    return '%02X%02X%02X' % tuple(int(clamp(round(v), 0, 255)) for v in c)


def mix(a, b, u):
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))


def sc(c, k):
    return tuple(min(255.0, v * k) for v in c)


BLUE = (68, 114, 196)
BONE = (244, 241, 234)
ORANGE = (232, 83, 31)
SPACE_SHADE = dict(front=(1.0, 0.955), top=(1.03, 1.0), left=(0.90, 0.85), right=(0.78, 0.70), bottom=(0.62, 0.58), back=(0.7, 0.7))
LIT = dict(front=((255, 243, 208), (255, 198, 98)), top=((255, 226, 156), (255, 206, 122)), left=((240, 164, 62), (206, 124, 38)),
           right=((232, 152, 52), (190, 110, 30)), bottom=((176, 100, 30), (150, 82, 22)), back=((150, 82, 22), (150, 82, 22)))
DARK = dict(front=((24, 29, 41), (17, 21, 31)), top=((32, 38, 53), (26, 31, 44)), left=((15, 18, 27), (12, 15, 22)),
            right=((13, 16, 24), (10, 12, 18)), bottom=((8, 10, 15), (8, 10, 15)), back=((8, 10, 15), (8, 10, 15)))
PAPER = (241, 234, 215)
DENS = dict(front=((248, 243, 230), (243, 237, 221)), ch_t=((253, 250, 241), (251, 247, 236)), ch_l=((245, 239, 224), (241, 234, 217)),
            ch_r=((228, 219, 197), (222, 213, 190)), ch_b=((219, 209, 184), (213, 203, 177)), top=((240, 233, 216), (236, 228, 210)),
            left=((232, 225, 206), (228, 220, 200)), right=((214, 205, 180), (208, 198, 172)), bottom=((205, 196, 170), (200, 190, 163)),
            back=((205, 196, 170), (205, 196, 170)))


def face_colors(name, st, litv, depth):
    base = 'front' if name.startswith('ch_') else name
    c0 = c1 = BLUE
    k0, k1 = SPACE_SHADE[base]
    c0, c1 = mix(c0, sc(BONE, k0), st['space']), mix(c1, sc(BONE, k1), st['space'])
    if st['light'] > 0:
        l0, l1 = (mix(DARK[base][i], LIT[base][i], litv) for i in (0, 1))
        fog = (1 - math.exp(-max(0.0, depth - 350) / 2400.0)) * 0.85
        l0, l1 = mix(l0, FOG, fog * (1 - 0.6 * litv)), mix(l1, FOG, fog * (1 - 0.6 * litv))
        c0, c1 = mix(c0, l0, st['light']), mix(c1, l1, st['light'])
    if st['dens'] > 0:
        c0, c1 = mix(c0, DENS[name][0], st['dens']), mix(c1, DENS[name][1], st['dens'])
    return c0, c1


def falloff(color, a):
    """Radial stops with a gaussian-like tail that reaches zero inside the shape's edge."""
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
        o = alpha * u * u * (3 - 2 * u)
        if k == n:
            o = alpha
        a = 1 - (1 - o) / (1 - prev) if prev < 0.999 else 1.0
        prev = o
        q = offset_convex(pts, d)
        if q and a > 0.004:
            s.path(q, grad(c0, c1, clamp(a)))


class Frame:
    def __init__(self, t, quality='low', strokes=None):
        self.t, self.q = t, quality
        self.st = style(t)
        self.cam = Camera(t)
        self.strokes = strokes
        self.draw = []   # (depth, callable)

    # ---------------------------------------------------------------- layers
    def background(self, s):
        st = self.st
        top, bot = (255, 255, 255), (255, 255, 255)
        top, bot = mix(top, (239, 236, 230), st['space']), mix(bot, (209, 205, 197), st['space'])
        top, bot = mix(top, (6, 8, 12), st['light']), mix(bot, (11, 14, 22), st['light'])
        top, bot = mix(top, PAPER, st['dens']), mix(bot, PAPER, st['dens'])
        s.bg = hx(mix(top, bot, 0.5))
        s.rect(-2, -2, W + 4, H + 4, grad(top, bot), name='Ground')
        if st['dens'] > 0.99:
            s.ellipse(W / 2, H / 2, W * 0.78, H * 0.78, rad([(0, 'FFFFFF', 0.0), (0.62, 'FFFFFF', 0.0), (1, '8A7A50', 0.34)]), name='Paper vignette')

    def wall(self, s, nodes, edges):
        st, cam = self.st, self.cam
        sw = st['space'] * (1 - st['light']) * st['depth']
        lw = st['light'] * (1 - st['dens'])
        if lw > 0.01:
            for n in nodes:
                if n['lit'] < 0.03:
                    continue
                p = cam.project((n['pos'][0], n['pos'][1], WALL_Z))
                if p:
                    r = 340 * cam.f / p[2]
                    a = 0.20 * n['lit'] * lw
                    s.ellipse(p[0], p[1], r * 1.2, r, falloff(hx(AMBER), a * 1.3), name='Wall glow')

    @staticmethod
    def _to_wall(p):
        k = (WALL_Z - p[2]) / LIGHT_DIR[2]
        return (p[0] + LIGHT_DIR[0] * k, p[1] + LIGHT_DIR[1] * k, WALL_Z + 0.5)

    def blur_at(self, depth):
        lw = self.st['light'] * (1 - self.st['dens'])
        if lw <= 0:
            return 0.0
        return clamp(abs(1 / depth - 1 / self.cam.focus) * APERTURE - 0.6, 0, 22) * lw

    # ---------------------------------------------------------------- boxes
    def add_box(self, n):
        st, cam, t = self.st, self.cam, self.t
        chamfer = engrave.CHAMFER * ease(t, 23.15, 24.0) if n['id'] == SURVIVOR else 0.0
        faces = [(nm, pts, nrm) for nm, pts, nrm in box_faces(n['pos'], n['half'], n['rot'], chamfer) if visible(pts, nrm, cam)]
        lw = st['light'] * (1 - st['dens'])
        allpts, maxd, fdepth = [], 0.0, None
        ctr = cam.project(n['pos'])
        if ctr is None:
            return
        R = self.blur_at(ctr[2]) if self.q == 'high' else 0.0
        for nm, pts, nrm in faces:
            q, d = cam.poly(pts)
            if not q:
                continue
            allpts += q
            maxd = max(maxd, d)
            if nm == 'front':
                fdepth = d
            c0, c1 = face_colors(nm, st, n['lit'], d)

            def fn(s, q=q, c0=c0, c1=c1, nm=nm):
                if R > 0.8:
                    blur_poly(s, q, c0, c1, R)
                else:
                    edge = None
                    if st['dens'] > 0.5:
                        edge = None
                    s.path(q, grad(c0, c1), edge, name=f'{TITLE[n["id"]]} / {nm}')
            self.draw.append((d, fn))
        if not allpts:
            return
        # cast shadow toward the wall: a native blurred shadow whose caster hides under the faces
        sw = st['space'] * (1 - st['light']) * st['depth']
        if sw > 0.02:
            hl0 = hull(allpts)
            k = (n['pos'][2] - WALL_Z) * cam.f / ctr[2]
            c_hide = face_colors('front', st, n['lit'], ctr[2])[0]
            if len(hl0) >= 3:
                self.draw.append((maxd + 0.4, lambda s, hl0=hl0, k=k: s.path(
                    hl0, solid(hx(c_hide)), fx=effects(shadow=(k * 0.07, min(64, k * 0.17), 52, '2A2420', 0.34 * sw)), name='Slab shadow caster')))
        # glow in fog and bloom: the casters are hidden under the box's own faces
        if lw > 0.01 and n['lit'] > 0.03:
            hl = hull(allpts)
            sc_ = cam.f / ctr[2]
            lit_a = n['lit'] * lw

            def glow(s, hl=hl, sc_=sc_, lit_a=lit_a, ctr=ctr):
                r = 210 * sc_ + 4 * R
                s.ellipse(ctr[0], ctr[1], r * 1.5, r * 1.2, falloff(hx(AMBER), 0.42 * lit_a), name='Fog glow')
                if len(hl) >= 3:
                    for b, al in ((70, 0.55), (22, 0.8), (7, 1.0)) if self.q == 'high' else ((30, 0.8),):
                        s.path(hl, solid(hx((255, 170, 60)), clamp(al * lit_a)), fx=effects(shadow=(b * sc_ + R, 0, 0, hx((255, 176, 70)), 1.0)), name='Bloom')
            self.draw.append((maxd + 0.6, glow))
        # label
        front = next((f for f in faces if f[0] == 'front'), None)
        if front and R < 9:
            p0, p1, p2 = (cam.project(p) for p in front[1][:3])
            if p0 and p1 and p2:
                sc_ = cam.f / ctr[2]
                ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
                fore = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / max(1e-6, 2 * n['half'][0] * sc_)
                size = 15.0 * sc_ * clamp(fore * 1.08, 0.5, 1.0) * (n['half'][0] / (BW / 2))
                mx, my = (p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2
                col = mix((255, 255, 255), (38, 38, 40), st['space'])
                col = mix(col, mix((52, 62, 84), (74, 38, 0), n['lit']), st['light'])
                a_plain = 1 - ease(t, 23.2, 23.9) if n['id'] == SURVIVOR else 1.0
                a_title = ease(t, 24.6, 25.3) if n['id'] == SURVIVOR else 0.0
                font = 'Arial' if st['space'] < 0.5 else 'Futura'

                def label(s, mx=mx, my=my, ang=ang, size=size, col=col, sc_=sc_):
                    bw, bh = BW * sc_ * 1.3, BH * sc_
                    if size >= 2.4 and a_plain > 0.02:
                        soft = effects(shadow=(R * 0.9, 0, 0, hx(col), 1.0)) if R > 1.2 else ''
                        s.text(TITLE[n['id']], mx - bw / 2, my - bh / 2, bw, bh, size, hx(col), a_plain * (clamp(1.6 / R, 0.25, 1) if R > 1.2 else 1),
                               font=font, fx=soft, rot=ang if abs(ang) > 0.15 else 0, name=f'{TITLE[n["id"]]} label')
                    if a_title > 0.02:
                        s.text('HEAD OF PEOPLE', mx - bw / 2, my - bh / 2, bw, bh, 9.4 * sc_, engrave.INK, a_title, bold=True,
                               font='Copperplate', spacing=1.2 * sc_ / 3.45, rot=ang if abs(ang) > 0.15 else 0, name='Engraved title')
                self.draw.append(((fdepth or ctr[2]) - 0.5, label))

    # ---------------------------------------------------------------- connectors
    def add_edge(self, e):
        st, cam = self.st, self.cam
        pts = _truncate(e['pts'], e['grow'])
        if len(pts) < 2:
            return
        lw = st['light'] * (1 - st['dens'])
        if st['space'] < 0.999:
            q = cam.line(pts)
            d = cam.to_cam(pts[len(pts) // 2])[2]
            if len(q) > 1:
                self.draw.append((d + 2, lambda s, q=q: s.path(q, NOFILL, ln('7F7F7F', 1.5, 1 - st['space'], join='miter'), closed=False, name='Connector')))
        if st['space'] <= 0.02:
            return
        hw = 3.6 * st['space']
        for a, b in zip(pts, pts[1:]):
            d = [abs(b[i] - a[i]) for i in range(3)]
            L = max(d)
            if L < 0.5:
                continue
            ax = d.index(L)
            half = [hw, hw, hw]
            half[ax] = L / 2 + hw
            ctr = tuple((a[i] + b[i]) / 2 for i in range(3))
            dark = mix((30, 35, 47), (176, 98, 34), clamp(e['lit']) * 0.55)
            sw = st['space'] * (1 - st['light']) * st['depth']
            if sw > 0.02:
                allq = [p for p in (cam.project(v) for _, fp, _ in box_faces(ctr, tuple(half)) for v in fp) if p]
                if len(allq) >= 3:
                    k = (ctr[2] - WALL_Z) * cam.f / (sum(p[2] for p in allq) / len(allq))
                    hl0 = hull([(p[0], p[1]) for p in allq])
                    dmax = max(p[2] for p in allq)
                    if len(hl0) >= 3:
                        self.draw.append((dmax + 0.4, lambda s, hl0=hl0, k=k: s.path(
                            hl0, solid(hx(sc(ORANGE, 0.9))), fx=effects(shadow=(k * 0.07, min(64, k * 0.17), 52, '2A2420', 0.17 * sw)), name='Strut shadow caster')))
            for nm, fp, nrm in box_faces(ctr, tuple(half)):
                if not visible(fp, nrm, cam):
                    continue
                q, dep = cam.poly(fp)
                if not q:
                    continue
                k0, k1 = SPACE_SHADE[nm]
                c = sc(ORANGE, min(k0 * 1.06, 1.12))
                if st['light'] > 0:
                    fog = (1 - math.exp(-max(0.0, dep - 350) / 2400.0)) * 0.85
                    c = mix(c, mix(sc(dark, 0.55 + 0.6 * k0), FOG, fog), st['light'])
                R = self.blur_at(dep) if self.q == 'high' else 0.0

                def fn(s, q=q, c=c, R=R):
                    if R > 1.0:
                        blur_poly(s, q, c, c, R, max_layers=4)
                    else:
                        s.path(q, solid(hx(c)), name='Strut')
                self.draw.append((dep, fn))

    def fog(self):
        lw = self.st['light'] * (1 - self.st['dens'])
        if lw <= 0.01:
            return
        for depth in ((480, 820, 1250, 1800, 2600) if self.q == 'high' else (820, 1800)):
            def fn(s):
                s.rect(-2, -2, W + 4, H + 4, lin([(0, '3A4866', 0.035 * lw), (0.55, '3A4866', 0.07 * lw), (1, '4A5878', 0.15 * lw)], 90), name='Fog sheet')
            self.draw.append((depth, fn))

    # ---------------------------------------------------------------- engraving
    def engraving(self, s, layers):
        if not self.strokes or self.st['dens'] <= 0:
            return
        cam, t = self.cam, self.t
        node = node_state(SURVIVOR, t)
        ox, oy, oz = node['pos']
        groups = {}
        for k in self.strokes:
            if k['layer'] not in layers or t <= k['on']:
                continue
            frac = clamp((t - k['on']) / k['dur'])
            pts = k['pts'][:max(2, math.ceil(frac * len(k['pts'])))]
            q = cam.line([(ox + u, oy + v, oz + z) for u, v, z in pts])
            if len(q) > 1:
                groups.setdefault((k['layer'], k['w'], k['col'], k['alpha']), []).append(q)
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
        a = ease(t, 24.3, 25.0)
        if a <= 0.02 or self.st['dens'] <= 0:
            return
        node = node_state(SURVIVOR, t)
        ox, oy, oz = node['pos']
        sc_ = cam.scale_at(node['pos'])
        for sx in (-1, 1):
            for sy in (-1, 1):
                p = cam.project((ox + sx * (engrave.FU - 34), oy + sy * (engrave.FV - 34), oz))
                if p:
                    s.text('1', p[0] - 20, p[1] - 14, 40, 28, 5.6 * sc_, engrave.INK, a, bold=True, font='Copperplate', name='Headcount')
        micro = 'HEAD OF PEOPLE  ·  ' * 14
        for sy in (-1, 1):
            p = cam.project((ox, oy + sy * (engrave.FV - 23.5), oz))
            if p and self.q == 'high':
                s.text(micro, p[0] - 560, p[1] - 5, 1120, 10, 0.95 * sc_, engrave.INK, a * 0.8, font='Copperplate', spacing=0.2, name='Microprint')

    def furniture(self, s):
        a = 1 - ease(self.t, 5.0, 5.3)
        if a <= 0.01:
            return
        s.text('Organizational Structure', 48, 18, 700, 44, 28, '262626', a, align='l', font='Arial', name='Title')
        s.text('Confidential', 48, 688, 300, 18, 11, '7F7F7F', a, align='l', font='Arial', name='Footer')
        s.text('4', 1180, 688, 52, 18, 11, '7F7F7F', a, align='r', font='Arial', name='Slide number')

    def swell(self, s):
        """The last light blooms out into paper just ahead of the third reorg."""
        t = self.t
        if not (22.75 <= t < 23.35):
            return
        n = node_state(SURVIVOR, t)
        p = self.cam.project(n['pos'])
        if not p:
            return
        u = ease(t, 22.75, 23.2)
        r = 120 + 2600 * u * u
        a = 0.85 * u * (1 - ease(t, 23.1, 23.35))
        s.ellipse(p[0], p[1], r, r, rad([(0, 'FFF2CC', a), (0.5, 'FFE2A0', a * 0.7), (0.7, 'FFD27A', 0), (1, 'FFD27A', 0)]), name='Swell')

    # ---------------------------------------------------------------- compose
    def slide(self):
        t, st = self.t, self.st
        if st['black']:
            return Slide('000000')
        s = Slide()
        nodes = [n for n in (node_state(i, t) for i, _, _ in NODES) if n]
        edges = edge_paths(t) if st['dens'] < 0.5 else []
        self.background(s)
        self.wall(s, nodes, edges)
        self.engraving(s, (0, 1, 2, 3, 4))
        for n in nodes:
            self.add_box(n)
        for e in edges:
            self.add_edge(e)
        self.fog()
        for _, fn in sorted(self.draw, key=lambda d: -d[0]):
            fn(s)
        self.engraving(s, (5, 6))
        self.certificate_text(s)
        self.swell(s)
        self.furniture(s)
        return s


def _truncate(pts, grow):
    if grow >= 0.999:
        return pts
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    target = sum(seg) * grow
    out = [pts[0]]
    for (a, b), l in zip(zip(pts, pts[1:]), seg):
        if target >= l:
            out.append(b)
            target -= l
        else:
            if l > 0 and target > 0:
                u = target / l
                out.append(tuple(a[i] + (b[i] - a[i]) * u for i in range(3)))
            break
    return out
