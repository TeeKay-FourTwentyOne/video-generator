#!/usr/bin/env python3
"""Reorg scene model: org tree over time, keyframed camera, timeline and 3D helpers.

One model drives every visual style. World units equal logical pixels in the
frontal opening view; y is up, the chart lies in the z=0 plane.
"""
import math

W, H, FPS, DUR = 1280, 720, 24, 30.0
FRAMES = int(FPS * DUR)
BW, BH, BD = 150.0, 56.0, 34.0          # slab width, height, depth
LEVEL_Y = [240.0, 80.0, -80.0, -240.0]
LEVEL_Z = [-120.0, 0.0, 120.0, 240.0]   # the chart turns out to be terraced in depth
WALL_Z = -300.0
REORG = [5.0, 13.0, 23.0]
BLACK_AT = 29.5
LOOP = (25.6, 27.4)

NODES = [  # id, title, level
    ('ceo', 'Chief Executive', 0),
    ('ops', 'Head of Operations', 1), ('prod', 'Head of Product', 1), ('fin', 'Head of Finance', 1), ('ppl', 'Head of People', 1),
    ('log', 'Logistics Lead', 2), ('eng', 'Engineering Lead', 2), ('des', 'Design Lead', 2), ('ctl', 'Controller', 2), ('tal', 'Talent Lead', 2),
    ('ana', 'Analyst', 3), ('en1', 'Engineer', 3), ('en2', 'Engineer', 3), ('dsg', 'Designer', 3), ('rec', 'Recruiter', 3),
]
TITLE = {n: t for n, t, _ in NODES}
LEVEL = {n: l for n, _, l in NODES}
XA = dict(ceo=0, ops=-480, prod=-80, fin=230, ppl=480, log=-480, eng=-215, des=50, ctl=230, tal=480,
          ana=-480, en1=-300, en2=-130, dsg=50, rec=480)
XB = dict(ceo=0, ops=-400, prod=20, fin=280, ppl=480, log=-500, eng=20, tal=-300,
          ana=-500, rec=-300, en1=-150, en2=20, dsg=190)
REMOVED_1 = ('des', 'ctl')
LAYER_2 = ('log', 'tal', 'eng')
LIGHTS_OUT = dict(dsg=14.8, ana=15.7, en1=16.6, rec=17.5, en2=18.4, fin=19.3, prod=20.2, ops=21.1, ceo=22.0)
SURVIVOR = 'ppl'

# child, parent, on, off, kind
EDGES = [(c, 'ceo', None, 23.0, 'elbow') for c in ('ops', 'prod', 'fin', 'ppl')] + [
    ('log', 'ops', None, 13.0, 'elbow'), ('eng', 'prod', None, 13.0, 'elbow'), ('ana', 'log', None, 13.0, 'elbow'),
    ('en1', 'eng', None, 13.0, 'elbow'), ('en2', 'eng', None, 13.0, 'elbow'), ('rec', 'tal', None, 13.0, 'elbow'),
    ('des', 'prod', None, 5.0, 'elbow'), ('ctl', 'fin', None, 5.0, 'elbow'), ('tal', 'ppl', None, 5.0, 'elbow'), ('dsg', 'des', None, 5.0, 'elbow'),
    ('tal', 'ops', 5.3, 13.0, 'elbow'), ('dsg', 'eng', 5.3, 13.0, 'elbow'),
    ('ana', 'ops', 13.5, 23.0, 'bypass'), ('rec', 'ops', 13.6, 23.0, 'bypass'), ('en1', 'prod', 13.7, 23.0, 'bypass'),
    ('en2', 'prod', 13.8, 23.0, 'bypass'), ('dsg', 'prod', 13.9, 23.0, 'bypass'),
]


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ease(t, a, b):
    """Smoothstep from 0 at a to 1 at b."""
    if b <= a:
        return 1.0 if t >= a else 0.0
    u = clamp((t - a) / (b - a))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def style(t):
    """Blend weights. Each reorg is a rebrand: a short jump inside a continuous camera move."""
    return dict(space=ease(t, 5.0, 5.7), light=ease(t, 13.0, 13.8), dens=ease(t, 23.0, 23.35),
                depth=ease(t, 5.0, 6.8), thick=ease(t, 5.0, 5.8), black=1.0 if t >= BLACK_AT else 0.0)


def appear_time(node):
    return 0.25 + 0.25 * LEVEL[node]   # stock "Appear" build, by level


def lit(node, t):
    """1 = lit volume, 0 = dark. Lights fail with a short flicker and an ember tail."""
    t0 = LIGHTS_OUT.get(node)
    if t0 is None or t < t0:
        return 1.0
    d = t - t0
    flick = [0.25, 0.9, 0.1, 0.55, 0.05]
    i = int(d * FPS / 2)
    if i < len(flick):
        return flick[i]
    return 0.06 * math.exp(-(d - 0.4) * 4.0)


def node_state(node, t):
    """Position, half-sizes, rotation and presence of one box at time t; None when absent."""
    lvl = LEVEL[node]
    st = style(t)
    if t < appear_time(node):
        return None
    scale = 1.0
    if node in REMOVED_1:
        if t >= 5.35:
            return None
        scale = 1 - ease(t, 5.0, 5.35)
    xa = XA[node]
    x = lerp(xa, XB.get(node, xa), ease(t, 5.05 + 0.04 * lvl, 6.2 + 0.04 * lvl))
    y = LEVEL_Y[lvl]
    z = LEVEL_Z[lvl] * st['depth']
    rot = 0.0
    if node in LAYER_2 and t >= 13.0:
        d = t - 13.0 - 0.12 * LAYER_2.index(node)
        if d > 0:
            y -= 0.5 * 2600 * d * d
            rot = (0.9 + 0.5 * LAYER_2.index(node)) * d * (1 if LAYER_2.index(node) % 2 else -1)
        if y < -1500:
            return None
    if t >= 23.0 and node != SURVIVOR:
        return None
    return dict(id=node, pos=(x, y, z), half=(BW / 2 * scale, BH / 2 * scale, max(0.01, BD / 2 * st['thick'] * scale)),
                rot=rot, lit=lit(node, t), level=lvl)


def edge_paths(t):
    """Connector polylines in world space with growth 0..1, measured from the parent end."""
    out = []
    st = style(t)
    for child, parent, on, off, kind in EDGES:
        on = max(appear_time(child), on if on is not None else 0.0)
        if t < on or t >= off + 0.35:
            continue
        a, b = node_state(parent, t), node_state(child, t)
        if a is None or b is None:
            continue
        grow = ease(t, on + (0.25 if on > 1 else 0), on + (1.0 if on > 1 else 0.0)) * (1 - ease(t, off, off + 0.35))
        if off == 23.0:
            grow = 1.0 if t < 23.0 else 0.0
        if kind == 'elbow' and off == 13.0 and t >= 13.0:
            continue  # struts into the dropped layer let go at the hit
        if grow <= 0:
            continue
        (px, py, pz), (cx, cy, cz) = a['pos'], b['pos']
        p0 = (px, py - a['half'][1], pz)
        p3 = (cx, cy + b['half'][1], cz)
        if kind == 'elbow':
            yb = (p0[1] + p3[1]) / 2
            pts = [p0, (px, yb, pz), (cx, yb, pz), (cx, yb, cz), p3]
        else:  # reroute around the vacated layer, out in front of it
            zo = cz + 90 * st['depth']
            y1, y2 = py - 80, LEVEL_Y[2] - 70
            pts = [p0, (px, y1, pz), (cx, y1, pz), (cx, y1, zo), (cx, y2, zo), (cx, y2, cz), p3]
        out.append(dict(pts=pts, grow=grow, child=child, parent=parent, kind=kind,
                        lit=(a['lit'] + b['lit']) / 2))
    return out


# ---------------------------------------------------------------- camera

def _orbit(yaw, pitch, dist, tgt=(0, 0, 0)):
    y, p = math.radians(yaw), math.radians(pitch)
    return (tgt[0] + math.sin(y) * math.cos(p) * dist, tgt[1] + math.sin(p) * dist, tgt[2] + math.cos(y) * math.cos(p) * dist)


PPL = (480.0, 80.0, 0.0)
CAM_KEYS = [  # time, position, target, vertical fov
    (0.0, (0, 0, 3425), (0, 0, 0), 12.0),
    (5.0, (0, 0, 3425), (0, 0, 0), 12.0),
    (8.0, _orbit(-27, 13, 1520, (-30, -85, 70)), (-30, -85, 70), 30.0),
    (13.0, _orbit(-37, 9, 1400, (0, -85, 70)), (0, -85, 70), 32.0),
    (17.0, (-520, 120, 760), (260, -20, 60), 38.0),
    (20.5, (-60, 125, 560), (420, 60, 0), 40.0),
    (23.0, (250, 115, 430), PPL, 38.0),
    (25.5, (480, 80, 850), PPL, 14.0),
    (30.0, (480, 80, 850), PPL, 14.0),
]


def _pchip(xs, ys, x):
    n = len(xs)
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    i = max(j for j in range(n - 1) if xs[j] <= x)
    u = (x - xs[i]) / h[i]
    h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]


def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    l = math.sqrt(dot(a, a)) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


class Camera:
    NEAR = 40.0

    def __init__(self, t):
        ts = [k[0] for k in CAM_KEYS]
        self.pos = tuple(_pchip(ts, [k[1][i] for k in CAM_KEYS], t) for i in range(3))
        self.tgt = tuple(_pchip(ts, [k[2][i] for k in CAM_KEYS], t) for i in range(3))
        self.fov = _pchip(ts, [k[3] for k in CAM_KEYS], t)
        self.f = (H / 2) / math.tan(math.radians(self.fov) / 2)
        self.fwd = norm(sub(self.tgt, self.pos))
        self.right = norm(cross(self.fwd, (0, 1, 0)))
        self.up = cross(self.right, self.fwd)
        self.focus = math.sqrt(dot(sub(self.tgt, self.pos), sub(self.tgt, self.pos)))

    def to_cam(self, p):
        d = sub(p, self.pos)
        return (dot(d, self.right), dot(d, self.up), dot(d, self.fwd))

    def screen(self, c):
        return (W / 2 + self.f * c[0] / c[2], H / 2 - self.f * c[1] / c[2])

    def project(self, p):
        """World point to (x, y, depth); None behind the near plane."""
        c = self.to_cam(p)
        if c[2] < self.NEAR:
            return None
        x, y = self.screen(c)
        return (x, y, c[2])

    def poly(self, pts):
        """Project a world polygon with near-plane clipping. Returns (screen points, mean depth)."""
        cs = [self.to_cam(p) for p in pts]
        out = []
        n = len(cs)
        for i in range(n):
            a, b = cs[i], cs[(i + 1) % n]
            ia, ib = a[2] >= self.NEAR, b[2] >= self.NEAR
            if ia:
                out.append(a)
            if ia != ib:
                u = (self.NEAR - a[2]) / (b[2] - a[2])
                out.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, self.NEAR))
        if len(out) < 3:
            return None, None
        return [self.screen(c) for c in out], sum(c[2] for c in out) / len(out)

    def line(self, pts):
        """Project an open polyline, dropping what falls behind the near plane."""
        out = []
        for p in pts:
            q = self.project(p)
            if q:
                out.append((q[0], q[1]))
        return out

    def scale_at(self, p):
        c = self.to_cam(p)
        return self.f / max(c[2], self.NEAR)


def box_faces(center, half, rot=0.0, chamfer=0.0):
    """Faces of an (optionally chamfered, z-rotated) box: (name, world points, outward normal)."""
    hx, hy, hz = half
    c = min(chamfer, hx * 0.4, hy * 0.4, hz * 1.6)
    cr, sr = math.cos(rot), math.sin(rot)

    def w(x, y, z):
        return (center[0] + x * cr - y * sr, center[1] + x * sr + y * cr, center[2] + z)

    def nrm(x, y, z):
        return norm((x * cr - y * sr, x * sr + y * cr, z))
    zf, zs = hz, hz - c
    fx, fy = hx - c, hy - c
    faces = [('front', [w(-fx, -fy, zf), w(fx, -fy, zf), w(fx, fy, zf), w(-fx, fy, zf)], nrm(0, 0, 1))]
    if c > 1e-6:
        faces += [
            ('ch_t', [w(-fx, fy, zf), w(fx, fy, zf), w(hx, hy, zs), w(-hx, hy, zs)], nrm(0, 1, 1)),
            ('ch_b', [w(-hx, -hy, zs), w(hx, -hy, zs), w(fx, -fy, zf), w(-fx, -fy, zf)], nrm(0, -1, 1)),
            ('ch_l', [w(-hx, -hy, zs), w(-fx, -fy, zf), w(-fx, fy, zf), w(-hx, hy, zs)], nrm(-1, 0, 1)),
            ('ch_r', [w(fx, -fy, zf), w(hx, -hy, zs), w(hx, hy, zs), w(fx, fy, zf)], nrm(1, 0, 1)),
        ]
    faces += [
        ('back', [w(hx, -hy, -hz), w(-hx, -hy, -hz), w(-hx, hy, -hz), w(hx, hy, -hz)], nrm(0, 0, -1)),
        ('left', [w(-hx, -hy, -hz), w(-hx, -hy, zs), w(-hx, hy, zs), w(-hx, hy, -hz)], nrm(-1, 0, 0)),
        ('right', [w(hx, -hy, zs), w(hx, -hy, -hz), w(hx, hy, -hz), w(hx, hy, zs)], nrm(1, 0, 0)),
        ('top', [w(-hx, hy, zs), w(hx, hy, zs), w(hx, hy, -hz), w(-hx, hy, -hz)], nrm(0, 1, 0)),
        ('bottom', [w(-hx, -hy, -hz), w(hx, -hy, -hz), w(hx, -hy, zs), w(-hx, -hy, zs)], nrm(0, -1, 0)),
    ]
    return faces


def visible(face_pts, normal, cam):
    ctr = tuple(sum(p[i] for p in face_pts) / len(face_pts) for i in range(3))
    return dot(sub(cam.pos, ctr), normal) > 0


def hull(points):
    """Convex hull (monotone chain) of 2D points."""
    pts = sorted(set((round(x, 3), round(y, 3)) for x, y in points))
    if len(pts) < 3:
        return pts

    def half(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h
    lo, up = half(pts), half(reversed(pts))
    return lo[:-1] + up[:-1]


def offset_convex(pts, d):
    """Move every edge of a convex polygon outward by d (inward when negative)."""
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sgn = 1.0 if area > 0 else -1.0
    lines = []
    for i in range(n):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        l = math.hypot(dx, dy)
        if l < 1e-6:
            continue
        nx, ny = dy / l * sgn, -dx / l * sgn
        lines.append((x1 + nx * d, y1 + ny * d, dx, dy))
    out = []
    m = len(lines)
    for i in range(m):
        x1, y1, dx1, dy1 = lines[i - 1]
        x2, y2, dx2, dy2 = lines[i]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-9:
            out.append((x2, y2))
            continue
        u = ((x2 - x1) * dy2 - (y2 - y1) * dx2) / den
        out.append((x1 + dx1 * u, y1 + dy1 * u))
    if d < 0:  # collapsed: orientation flipped
        a2 = sum(out[i][0] * out[(i + 1) % len(out)][1] - out[(i + 1) % len(out)][0] * out[i][1] for i in range(len(out)))
        if a2 * area <= 0:
            return None
    return out


def markers():
    return {
        'fps': FPS, 'durationSeconds': DUR, 'frames': FRAMES,
        'beats': [{'id': 'stock', 'start': 0.0, 'end': 5.0}, {'id': 'space', 'start': 5.0, 'end': 13.0},
                  {'id': 'light', 'start': 13.0, 'end': 23.0}, {'id': 'density', 'start': 23.0, 'end': 30.0}],
        'reorgHits': [{'id': f'reorg-{i + 1}', 'time': t, 'frame': round(t * FPS)} for i, t in enumerate(REORG)],
        'stockBuild': [{'level': l, 'time': 0.25 + 0.25 * l} for l in range(4)],
        'layerDrop': [{'node': n, 'time': 13.0 + 0.12 * i} for i, n in enumerate(LAYER_2)],
        'strutReroute': [{'child': c, 'parent': p, 'start': on + 0.25, 'end': on + 1.0} for c, p, on, off, k in EDGES if k == 'bypass'],
        'lightsOut': [{'node': n, 'title': TITLE[n], 'time': t, 'frame': round(t * FPS)} for n, t in sorted(LIGHTS_OUT.items(), key=lambda kv: kv[1])],
        'engravingDraw': {'start': 23.3, 'end': 25.6},
        'connectorLoop': {'start': LOOP[0], 'end': LOOP[1]},
        'hold': {'start': LOOP[1], 'end': BLACK_AT},
        'cutToBlack': {'time': BLACK_AT, 'frame': round(BLACK_AT * FPS)},
        'cameraKeys': [{'time': k[0], 'position': [round(v, 1) for v in k[1]], 'target': list(k[2]), 'fovDegrees': k[3]} for k in CAM_KEYS],
    }
