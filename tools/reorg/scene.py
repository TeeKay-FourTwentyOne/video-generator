#!/usr/bin/env python3
"""Reorg scene model, second design: nobody leaves; the org tangles, then lets go.

One model drives every style: our fifteen boxes inside a much larger
organization, a graph that gains confused reporting lines at each reorg, titles
that inflate, a release where every arrow curls home and each light goes out,
and one survivor. Times sit on the music's bar grid (95 BPM, 4/4).
World units equal logical pixels in the frontal opening view; y is up.
"""
import math
import random

W, H, FPS = 1280, 720, 24
BAR = 240 / 95.0
T1, T2, T2B, T3, T4, TF = 2 * BAR, 4 * BAR, 6 * BAR, 8 * BAR, 10 * BAR, 12 * BAR
BLACK_AT, DUR = 31.4, 32.0
FRAMES = int(FPS * DUR)
REORG = [T1, T2, T2B]
BW, BH, BD = 150.0, 56.0, 34.0
WALL_K = 300.0


def level_y(l): return 240.0 - 160.0 * l
def level_z(l): return 120.0 * (l - 1)


NODES = [  # id, level, titles by era: stock, first rebrand, second rebrand
    ('ceo', 0, ('General Manager', 'Managing Director,\nGeneral Management', 'Executive Managing Director,\nGeneral Management')),
    ('ops', 1, ('Head of Operations', 'VP, Operational\nExcellence', 'SVP, Global Operational\nExcellence')),
    ('prod', 1, ('Head of Product', 'VP, Product\nStrategy', 'SVP, Product Strategy\n& Vision')),
    ('fin', 1, ('Head of Finance', 'VP, Financial\nPlanning', 'SVP, Strategic Financial\nPlanning')),
    ('ppl', 1, ('Head of People', 'VP, People\n& Culture', 'SVP, People, Culture\n& Belonging')),
    ('log', 2, ('Logistics Lead', 'Senior Logistics\nLead', 'Principal Senior\nLogistics Lead')),
    ('eng', 2, ('Engineering Lead', 'Senior Engineering\nLead', 'Principal Senior\nEngineering Lead')),
    ('des', 2, ('Design Lead', 'Senior Design\nLead', 'Principal Senior\nDesign Lead')),
    ('ctl', 2, ('Controller', 'Senior Controller', 'Principal Senior\nController')),
    ('tal', 2, ('Talent Lead', 'Senior Talent\nLead', 'Principal Senior\nTalent Lead')),
    ('ana', 3, ('Analyst', 'Senior Analyst II', 'Lead Principal\nSenior Analyst II')),
    ('en1', 3, ('Engineer', 'Senior Engineer II', 'Staff Senior\nEngineer II')),
    ('en2', 3, ('Engineer', 'Senior Engineer I', 'Staff Senior\nEngineer I')),
    ('dsg', 3, ('Designer', 'Senior Designer II', 'Staff Senior\nDesigner II')),
    ('rec', 3, ('Recruiter', 'Senior Recruiter II', 'Staff Senior\nRecruiter II')),
]
ANA_FINAL_INFLATION = 'Global Lead Principal\nSenior Analyst II (Interim)'
LEVEL = {n: l for n, l, _ in NODES}
TITLES = {n: t for n, _, t in NODES}
XA = dict(ceo=0, ops=-480, prod=-80, fin=230, ppl=480, log=-480, eng=-215, des=50, ctl=230, tal=480,
          ana=-480, en1=-300, en2=-130, dsg=50, rec=480)
SURVIVOR = 'ana'
TREE = [('ops', 'ceo'), ('prod', 'ceo'), ('fin', 'ceo'), ('ppl', 'ceo'), ('log', 'ops'), ('eng', 'prod'), ('des', 'prod'),
        ('ctl', 'fin'), ('tal', 'ppl'), ('ana', 'log'), ('en1', 'eng'), ('en2', 'eng'), ('dsg', 'des'), ('rec', 'tal')]
# reports-to arrows added by each reorg: child, boss, time, dotted
EXTRA = [
    ('dsg', 'eng', T1, True), ('rec', 'ops', T1, True), ('ctl', 'ops', T1, True), ('ana', 'eng', T1, True), ('tal', 'fin', T1, False),
    ('en1', 'des', T2, False), ('log', 'prod', T2, True), ('ppl', 'fin', T2, False), ('en2', 'ctl', T2, True), ('ana', 'tal', T2, True),
    ('ops', 'prod', T2B, False), ('prod', 'fin', T2B, False), ('fin', 'ops', T2B, False),   # three heads report in a circle
    ('ceo', 'tal', T2B, False), ('eng', 'ana', T2B, True), ('des', 'rec', T2B, True), ('en2', 'tbh', T2B, True),
]
TBH = dict(id='tbh', level=3, x=250.0)


HUMAN = dict(ceo='Grandfather', ops='Swimmer', prod='Daydreamer', fin='Birdwatcher', ppl='Neighbor', log='Late Sleeper', eng='Whistler',
             des='Stargazer', ctl='Sister', tal='Dancer', en1='Walker', en2='Reader', dsg='Napper', rec='Friend')
GHOST_HUMAN = ['Brother', 'Singer', 'Cook', 'Runner', 'Aunt', 'Knitter', 'Dog Person', 'Night Owl', 'Hummer of Tunes', 'Mother', 'Cyclist', 'Listener',
               'Early Riser', 'Uncle', 'Kite Flyer', 'Daughter', 'Baker of Bread', 'Regular', 'Son', 'Good Neighbor', 'Skipper of Stones', 'Laugher']


def is_human(node, t):
    return node in HUMAN and t >= CURL[node]


def title_at(node, t):
    if node == 'tbh':
        return 'TBH'
    if is_human(node, t):
        return HUMAN[node]
    if node == SURVIVOR and t >= T2B:
        return ANA_FINAL_INFLATION
    return TITLES[node][0 if t < T1 else 1 if t < T2 else 2]


def title_changes():
    """The survivor's promotions: (time, old title, new title)."""
    one = lambda x: x.replace('\n', ' ')
    tt = TITLES[SURVIVOR]
    return [(T1, one(tt[0]), one(tt[1])), (T2, one(tt[1]), one(tt[2])), (T2B, one(tt[2]), one(ANA_FINAL_INFLATION))]


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ease(t, a, b):
    if b <= a:
        return 1.0 if t >= a else 0.0
    u = clamp((t - a) / (b - a))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def style(t):
    return dict(space=ease(t, T1, T1 + 0.7), light=ease(t, T2, T2 + 0.8), dens=ease(t, T4, T4 + 0.35),
                depth=ease(t, T1, T1 + 1.8), thick=ease(t, T1, T1 + 0.8), black=1.0 if t >= BLACK_AT else 0.0)


def appear_time(node):
    return 0.25 + 0.25 * LEVEL.get(node, 3)


def _pos(node):
    l = LEVEL.get(node, TBH['level'])
    return (XA.get(node, TBH['x']), level_y(l), level_z(l))


ANA_POS = _pos(SURVIVOR)


def _dist(p):
    return math.dist(p, ANA_POS)


# the release: far boxes let go first, the survivor last
_order = sorted([n for n, _, _ in NODES if n != SURVIVOR] + ['tbh'], key=lambda n: -_dist(_pos(n)))
CURL = {n: T3 + 0.45 + i * (3.0 / (len(_order) - 1)) for i, n in enumerate(_order)}   # loop starts
CURL[SURVIVOR] = T4 - 1.35
LOOP_DUR = 0.75
LIGHTS_OUT = {n: CURL[n] + LOOP_DUR for n in _order}


def flicker(d):
    seq = [0.25, 0.9, 0.1, 0.55, 0.05]
    i = int(d * FPS / 2)
    return seq[i] if i < len(seq) else 0.06 * math.exp(-(d - 0.4) * 4.0)


def lit(node, t):
    t0 = LIGHTS_OUT.get(node)
    return 1.0 if t0 is None or t < t0 else flicker(t - t0)


def _h(node, k):
    return sum(ord(c) for c in node) * 7 + k * 13


def _swing(node, t):
    """Boxes have weight: a damped swing after each reorg."""
    r = 0.0
    for k, hit in enumerate(REORG):
        d = t - hit - 0.02 * (_h(node, k) % 9)
        if d > 0:
            r += (0.07 if (_h(node, k) % 2) else -0.07) * math.sin(d * 9.0) * math.exp(-d * 2.6)
    return r


def node_state(node, t):
    st = style(t)
    if node == 'tbh':
        if t < T2B or t >= T4:
            return None
        s = max(0.02, ease(t, T2B, T2B + 0.4))
        return dict(id='tbh', pos=(TBH['x'], level_y(3), level_z(3) * st['depth']), half=(BW / 2 * s, BH / 2 * s, 0.6),
                    rot=0.0, lit=0.0, level=3, outline=True)
    if t < appear_time(node) or (t >= T4 and node != SURVIVOR):
        return None
    x, y, z = _pos(node)
    return dict(id=node, pos=(x, y, z * st['depth']), half=(BW / 2, BH / 2, max(0.01, BD / 2 * st['thick'])),
                rot=_swing(node, t), lit=lit(node, t), level=LEVEL[node], outline=False)


def _route(c, p, k, tree):
    """Elbow from a report to its boss; extra arrows get their own bus offsets so they tangle legibly."""
    (cx, cy, cz), (px, py, pz) = c['pos'], p['pos']
    hy, phy = c['half'][1], p['half'][1]
    off = 0.0 if tree else ((k * 37) % 5 - 2) * 9.0
    dx = 0.0 if tree else ((k * 53) % 5 - 2) * 13.0
    if py > cy + 60:      # boss above
        yb = (cy + hy + py - phy) / 2 + off
        return [(cx - dx, cy + hy, cz), (cx - dx, yb, cz), (px + dx, yb, cz), (px + dx, yb, pz), (px + dx, py - phy, pz)]
    if py < cy - 60:      # boss below: the arrow points down
        yb = (cy - hy + py + phy) / 2 + off
        return [(cx + dx, cy - hy, cz), (cx + dx, yb, cz), (px - dx, yb, cz), (px - dx, yb, pz), (px - dx, py + phy, pz)]
    yt = cy + hy + 36 + abs(off) + 6 * (k % 3)   # same level: over the top
    return [(cx + 20 + dx, cy + hy, cz), (cx + 20 + dx, yt, cz), (px - 20 + dx, yt, cz), (px - 20 + dx, yt, pz), (px - 20 + dx, py + phy, pz)]


def self_loop(n):
    """The arrow that reports to its own box: out of the foot, round the side, back into the head."""
    (x, y, z), (hx, hy, _) = n['pos'], n['half']
    d, r = 22.0, hx + 26.0
    return [(x, y - hy, z), (x, y - hy - d, z), (x + r, y - hy - d, z), (x + r, y + hy + d, z), (x, y + hy + d, z), (x, y + hy, z)]


def edge_paths(t):
    """Reporting arrows at time t: points run from the report to the boss; grow keeps the report's end."""
    out = []
    if t >= T4:
        return out
    specs = [(c, p, None, False, True) for c, p in TREE] + [(c, p, on, dot, False) for c, p, on, dot in EXTRA]
    for k, (child, parent, on, dotted, tree) in enumerate(specs):
        a, b = node_state(child, t), node_state(parent, t)
        if a is None or b is None:
            continue
        if on is None:
            grow = 1.0
        else:
            if t < on:
                continue
            grow = ease(t, on + 0.15 + 0.08 * (k % 4), on + 1.0 + 0.08 * (k % 4))
        rel = CURL[child]
        grow *= 1 - ease(t, rel - 0.55, rel)          # detach at the boss, retract home
        if grow <= 0.001:
            continue
        out.append(dict(pts=_route(a, b, k, tree), grow=grow, child=child, parent=parent, dotted=dotted, tree=tree,
                        lit=(a['lit'] + b['lit']) / 2, arrow=not tree, phase=(k * 0.37) % 1.0, loop=False))
    for node in list(CURL):
        n = node_state(node, t)
        if n is None or t < CURL[node]:
            continue
        g = ease(t, CURL[node], CURL[node] + LOOP_DUR)
        out.append(dict(pts=self_loop(n), grow=g, child=node, parent=node, dotted=False, tree=False, lit=n['lit'],
                        arrow=g < 0.98, phase=0.0, loop=True))
    return out


# ---------------------------------------------------------------- the rest of the organization

GHOST_TITLES = ['Associate', 'Coordinator', 'Specialist', 'Manager', 'Partner', 'Lead', 'Analyst', 'Engineer', 'Planner', 'Director']


def _build_ghosts(seed=11):
    rnd = random.Random(seed)
    rows = {}
    for l in range(-3, 8):
        xs = []
        if 0 <= l <= 3:
            for side in (-1, 1):
                x = 740.0
                while x < 3300:
                    xs.append(side * x)
                    x += 190 + rnd.random() * 60
        else:
            x = -3300.0 + rnd.random() * 80
            while x < 3300:
                xs.append(x)
                x += 185 + rnd.random() * 70
        rows[l] = xs
    ghosts = []
    for l, xs in rows.items():
        for x in xs:
            ghosts.append(dict(id=f'g{len(ghosts)}', level=l, pos0=(x, level_y(l), level_z(l)), title=rnd.choice(GHOST_TITLES), human=rnd.choice(GHOST_HUMAN)))
    ours = {l: [(XA[n], n) for n, lv, _ in NODES if lv == l] for l in range(4)}
    by_level = {}
    for g in ghosts:
        by_level.setdefault(g['level'], []).append(g)
    for g in ghosts:
        l, x = g['level'], g['pos0'][0]
        cands = [(abs(h['pos0'][0] - x), h['pos0']) for h in by_level.get(l - 1, [])] + \
                [(abs(ox - x), (float(ox), level_y(l - 1), level_z(l - 1))) for ox, _ in ours.get(l - 1, [])]
        if l == 1 and abs(x) < 960:
            cands = [(0, (0.0, level_y(0), level_z(0)))]   # our manager has more reports than fit on the slide
        g['parent'] = min(cands)[1] if cands else None
        d = _dist(g['pos0'])
        g['out'] = T3 + 0.3 + 2.5 * (1 - clamp(d / 2400.0)) ** 1.3
    top = min(by_level[-1], key=lambda h: abs(h['pos0'][0]))
    return ghosts, top['pos0']


GHOSTS, CEO_PARENT = _build_ghosts()


def ghost_lit(g, t):
    return 1.0 if t < g['out'] else flicker(t - g['out'])


# ---------------------------------------------------------------- camera

def _orbit(yaw, pitch, dist, tgt=(0, 0, 0)):
    y, p = math.radians(yaw), math.radians(pitch)
    return (tgt[0] + math.sin(y) * math.cos(p) * dist, tgt[1] + math.sin(p) * dist, tgt[2] + math.cos(y) * math.cos(p) * dist)


A = ANA_POS
CAM_KEYS = [  # time, position, target, vertical fov. After the first reorg the camera never rests.
    (0.0, (0, 0, 3425), (0, 0, 0), 12.0),
    (T1, (0, 0, 3425), (0, 0, 0), 12.0),
    (T1 + 2.6, _orbit(-27, 13, 1520, (-30, -85, 70)), (-30, -85, 70), 30.0),
    (T2 + 0.6, _orbit(-40, 17, 2500, (60, -40, 60)), (60, -40, 60), 36.0),
    (T2B, _orbit(-8, 7, 1750, (-90, -90, 110)), (-90, -90, 110), 36.0),
    (T3, _orbit(-52, 11, 1650, (-260, -140, 150)), (-260, -140, 150), 36.0),
    (T3 + 2.8, (A[0] - 300, A[1] + 70, A[2] + 700), A, 34.0),
    (T4, (A[0] - 90, A[1] + 18, A[2] + 600), A, 28.0),
    (T4 + 1.7, (A[0], A[1], A[2] + 850), A, 14.0),
    (DUR, (A[0], A[1], A[2] + 850), A, 14.0),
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
        c = self.to_cam(p)
        if c[2] < self.NEAR:
            return None
        x, y = self.screen(c)
        return (x, y, c[2])

    def poly(self, pts):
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
        """Project an open polyline; returns runs, broken where it passes behind the near plane."""
        runs, cur = [], []
        for p in pts:
            q = self.project(p)
            if q:
                cur.append((q[0], q[1]))
            else:
                if len(cur) > 1:
                    runs.append(cur)
                cur = []
        if len(cur) > 1:
            runs.append(cur)
        return runs

    def scale_at(self, p):
        return self.f / max(self.to_cam(p)[2], self.NEAR)

    def on_screen(self, p, margin=160):
        q = self.project(p)
        return q is not None and -margin < q[0] < W + margin and -margin < q[1] < H + margin


def local_to_world(center, rot, p):
    cr, sr = math.cos(rot), math.sin(rot)
    return (center[0] + p[0] * cr - p[1] * sr, center[1] + p[0] * sr + p[1] * cr, center[2] + p[2])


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
    if m < 3:
        return None
    for i in range(m):
        x1, y1, dx1, dy1 = lines[i - 1]
        x2, y2, dx2, dy2 = lines[i]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-9:
            out.append((x2, y2))
            continue
        u = ((x2 - x1) * dy2 - (y2 - y1) * dx2) / den
        out.append((x1 + dx1 * u, y1 + dy1 * u))
    if d < 0:
        a2 = sum(out[i][0] * out[(i + 1) % len(out)][1] - out[(i + 1) % len(out)][0] * out[i][1] for i in range(len(out)))
        if a2 * area <= 0:
            return None
    return out


def truncate(pts, grow):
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


def point_along(pts, frac):
    return truncate(pts, clamp(frac, 0.001, 0.998))[-1]


def markers():
    r = lambda v: round(v, 3)
    return {
        'fps': FPS, 'durationSeconds': DUR, 'frames': FRAMES, 'music': {'bpm': 95.0, 'barSeconds': r(BAR), 'meter': '4/4'},
        'beats': [{'id': 'stock', 'start': 0.0, 'end': r(T1)}, {'id': 'wood', 'start': r(T1), 'end': r(T2)},
                  {'id': 'night', 'start': r(T2), 'end': r(T3)}, {'id': 'release', 'start': r(T3), 'end': r(T4)},
                  {'id': 'garden', 'start': r(T4), 'end': DUR}],
        'reorgHits': [{'id': f'reorg-{i + 1}', 'time': r(t), 'frame': round(t * FPS), 'bar': 2 * (i + 1) + 1} for i, t in enumerate(REORG)],
        'release': {'time': r(T3), 'frame': round(T3 * FPS), 'bar': 9},
        'stockBuild': [{'level': l, 'time': 0.25 + 0.25 * l} for l in range(4)],
        'arrowsAdded': [{'report': c, 'boss': p, 'time': r(on), 'dotted': d} for c, p, on, d in EXTRA],
        'curlHome': [{'node': n, 'loopStart': r(CURL[n]), 'loopClosed': r(CURL[n] + LOOP_DUR)} for n in sorted(CURL, key=CURL.get)],
        'lightsOut': [{'node': n, 'time': r(t), 'frame': round(t * FPS)} for n, t in sorted(LIGHTS_OUT.items(), key=lambda kv: kv[1])],
        'garden': {'start': r(T4), 'vine': [r(T4 + 1.6), r(TF - 0.5)], 'bloom': r(TF - 0.3), 'finalChord': r(TF)},
        'survivorTitleChanges': [{'time': r(a), 'from': b, 'to': c} for a, b, c in title_changes()],
        'cutToBlack': {'time': BLACK_AT, 'frame': round(BLACK_AT * FPS)},
        'cameraKeys': [{'time': r(k[0]), 'position': [round(v, 1) for v in k[1]], 'target': [round(v, 1) for v in k[2]], 'fovDegrees': k[3]} for k in CAM_KEYS],
    }
