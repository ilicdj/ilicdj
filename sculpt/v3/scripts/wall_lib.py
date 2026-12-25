"""Sculpting toolkit for the creative wall. Author space: wall = XY, relief = +Z."""
import bpy, math, os, re
import numpy as np

W, H = 13.2, 10.0
VOXEL = 0.021
pi = math.pi
FONT_DIR = 'C:/Windows/Fonts/'


# ---------------------------------------------------------------- maths
def sstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def euler(rx=0, ry=0, rz=0):
    a, b, c = np.radians([rx, ry, rz])
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


def trs(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1, zs=1):
    """Rotate, scale, squash depth by zs, then move."""
    R = euler(rx, ry, rz) * s
    S = np.diag([1, 1, zs])
    A = S @ R
    t = np.array([x, y, z], float)
    return lambda v: np.asarray(v) @ A.T + t


def chain(*fs):
    def f(v):
        for g in fs:
            v = g(v)
        return v
    return f


def spline(pts, n=80, closed=False):
    """Centripetal-ish Catmull-Rom, resampled evenly by arc length."""
    P = np.asarray(pts, float)
    if len(P) == 2 and not closed:
        return P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]
    if closed:
        Q = np.vstack([P[-1], P, P[0], P[1]])
        segs = len(P)
    else:
        Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
        segs = len(P) - 1
    out = []
    m = max(8, int(4 * n / segs))
    for i in range(segs):
        p0, p1, p2, p3 = Q[i:i + 4]
        t = np.linspace(0, 1, m, endpoint=False)[:, None]
        out.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                         + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out = np.vstack(out + [[P[0] if closed else P[-1]]])
    return resample(out, n + 1 if closed else n)[:n]


def resample(C, n):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    s = np.linspace(0, d[-1], n)
    return np.stack([np.interp(s, d, C[:, k]) for k in range(C.shape[1])], 1)


_lat = np.random.default_rng(7).random((64, 64, 64)).astype(np.float32) * 2 - 1


def noise(p, f=1.0):
    """Smooth 3D value noise in -1..1."""
    p = np.asarray(p, float) * f
    i = np.floor(p).astype(int)
    t = p - i
    t = t * t * (3 - 2 * t)
    r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = ((t[..., 0] if dx else 1 - t[..., 0]) * (t[..., 1] if dy else 1 - t[..., 1])
                     * (t[..., 2] if dz else 1 - t[..., 2]))
                r = r + w * _lat[(i[..., 0] + dx) & 63, (i[..., 1] + dy) & 63, (i[..., 2] + dz) & 63]
    return r


def noise2(x, y, f=1.0, z=0.0):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    return noise(np.stack([x, y, np.full_like(x, z)], -1), f)


def poly_dist(px, py, poly, closed=True):
    """Distance from points to a polyline."""
    A = np.asarray(poly, float)[:, :2]
    B = np.roll(A, -1, 0) if closed else A[1:]
    if not closed:
        A = A[:-1]
    best = np.full(px.shape, 1e9)
    for a, b in zip(A, B):
        d = b - a
        L = max(d @ d, 1e-12)
        t = np.clip(((px - a[0]) * d[0] + (py - a[1]) * d[1]) / L, 0, 1)
        best = np.minimum(best, (px - a[0] - t * d[0]) ** 2 + (py - a[1] - t * d[1]) ** 2)
    return np.sqrt(best)


def inside(px, py, poly):
    A = np.asarray(poly, float)
    B = np.roll(A, -1, 0)
    r = np.zeros(px.shape, bool)
    for a, b in zip(A, B):
        c = (a[1] > py) != (b[1] > py)
        with np.errstate(divide='ignore', invalid='ignore'):
            r ^= c & (px < (b[0] - a[0]) * (py - a[1]) / (b[1] - a[1] + 1e-15) + a[0])
    return r


# ---------------------------------------------------------------- mesh soup
class Soup:
    def __init__(self):
        self.v, self.f, self.n = [], [], 0
        self._fine = None

    @property
    def fine(self):
        """Crisp small geometry (lettering, strings) joined after the clay is fused."""
        if self._fine is None:
            self._fine = Soup()
        return self._fine

    def add(self, v, f, xf=None):
        v = np.asarray(v, float).reshape(-1, 3)
        if xf is not None:
            v = xf(v)
        f = np.asarray(f, int)
        if f.shape[1] == 3:
            f = np.c_[f, np.full(len(f), -1)]
        self.v.append(v)
        self.f.append(np.where(f >= 0, f + self.n, -1))
        self.n += len(v)

    # closed solids -------------------------------------------------
    def grid(self, P, xf=None, wrap_u=False, wrap_v=False):
        nu, nv = P.shape[:2]
        i = np.arange(nu * nv).reshape(nu, nv)
        if wrap_u:
            i = np.vstack([i, i[:1]])
        if wrap_v:
            i = np.hstack([i, i[:, :1]])
        self.add(P, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), xf)

    def shell(self, S, t, xf=None):
        """Thick sheet around a surface S[nu,nv,3]."""
        N = np.cross(np.gradient(S, axis=0), np.gradient(S, axis=1))
        N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
        t = np.broadcast_to(np.asarray(t, float), S.shape[:2])[..., None] / 2
        nu, nv = S.shape[:2]
        A, B = S + N * t, S - N * t
        i = np.arange(nu * nv).reshape(nu, nv)
        j = i + nu * nv
        q = lambda a, b, c, d: np.stack([a, b, c, d], -1).reshape(-1, 4)
        F = [q(i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]), q(j[:-1, :-1], j[:-1, 1:], j[1:, 1:], j[1:, :-1])]
        for a, b in ((i[0], j[0]), (j[-1], i[-1])):
            F.append(q(a[:-1], a[1:], b[1:], b[:-1]))
        for a, b in ((j[:, 0], i[:, 0]), (i[:, -1], j[:, -1])):
            F.append(q(a[:-1], a[1:], b[1:], b[:-1]))
        self.add(np.vstack([A.reshape(-1, 3), B.reshape(-1, 3)]), np.vstack(F), xf)

    def tube(self, C, r, xf=None, seg=14, disp=None, flat=1.0, closed=False):
        """Sweep a circle along C. disp(t, angle) adds to the radius, flat squashes z."""
        C = np.asarray(C, float)
        n = len(C)
        r = np.broadcast_to(np.asarray(r, float), (n,)).copy()
        T = (np.roll(C, -1, 0) - np.roll(C, 1, 0)) if closed else np.gradient(C, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        up = np.array([0, 0, 1.0])
        A = np.cross(T, up)
        bad = np.linalg.norm(A, axis=1) < .15
        A[bad] = np.cross(T[bad], [0, 1.0, 0])
        A /= np.linalg.norm(A, axis=1, keepdims=True)
        B = np.cross(A, T)
        a = np.linspace(0, 2 * pi, seg, endpoint=False)
        R = r[:, None] * np.ones(seg)
        if disp is not None:
            R = R + disp(np.linspace(0, 1, n)[:, None], a[None])
        P = C[:, None] + R[..., None] * (np.cos(a)[None, :, None] * A[:, None]
                                         + flat * np.sin(a)[None, :, None] * B[:, None])
        if closed:
            self.grid(P, xf, wrap_u=True, wrap_v=True)
            return
        cap = lambda c, t, s: np.repeat((c + t * s)[None, None], seg, 1)
        P = np.concatenate([cap(C[0], T[0], -r[0] * .6), P, cap(C[-1], T[-1], r[-1] * .6)], 0)
        self.grid(P, xf, wrap_v=True)

    def ball(self, c, r, xf=None, disp=None, n=40):
        """Ellipsoid. disp(unit_dirs) returns a radial factor offset."""
        t = np.linspace(0, pi, n)[:, None]
        a = np.linspace(0, 2 * pi, 2 * n, endpoint=False)[None]
        D = np.stack([np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), np.cos(t) * np.ones_like(a)], -1)
        k = 1 if disp is None else 1 + disp(D)[..., None]
        self.grid(D * k * np.broadcast_to(np.asarray(r, float), (3,)) + np.asarray(c, float), xf, wrap_v=True)

    def lathe(self, prof, xf=None, seg=160, fn=None):
        """Revolve a closed (r, y) profile around Y. fn(P, a, s) may deform it."""
        prof = np.asarray(prof, float)
        a = np.linspace(0, 2 * pi, seg, endpoint=False)
        P = np.stack([prof[:, 0, None] * np.cos(a), prof[:, 1, None] * np.ones(seg), prof[:, 0, None] * np.sin(a)], -1)
        if fn is not None:
            P = fn(P, a[None], np.linspace(0, 1, len(prof))[:, None])
        self.grid(P, xf, wrap_u=True, wrap_v=True)

    def patch(self, x0, x1, y0, y1, fn, res=.035, floor=-.2, xf=None):
        """Height field solid. Anything under 0 disappears into the wall."""
        x = np.arange(x0, x1 + res, res)
        y = np.arange(y0, y1 + res, res)
        X, Y = np.meshgrid(x, y, indexing='ij')
        Z = np.maximum(fn(X, Y), floor + .05)
        nu, nv = X.shape
        i = np.arange(nu * nv).reshape(nu, nv)
        j = i + nu * nv
        q = lambda a, b, c, d: np.stack([a, b, c, d], -1).reshape(-1, 4)
        # only cells that rise above the floor, closed with walls along their outline
        up = Z > floor + .06
        c = up[:-1, :-1] | up[1:, :-1] | up[1:, 1:] | up[:-1, 1:]
        A = q(i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:])[c.ravel()]
        F = [A, A[:, ::-1] + nu * nv]
        E = np.vstack([A[:, [0, 1]], A[:, [1, 2]], A[:, [2, 3]], A[:, [3, 0]]])
        key = np.sort(E, 1)
        key = key[:, 0].astype(np.int64) * (nu * nv) + key[:, 1]
        _, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
        B = E[cnt[inv] == 1]
        F.append(np.c_[B[:, 1], B[:, 0], B[:, 0] + nu * nv, B[:, 1] + nu * nv])
        self.add(np.vstack([np.stack([X, Y, Z], -1).reshape(-1, 3),
                            np.stack([X, Y, np.full_like(X, floor)], -1).reshape(-1, 3)]), np.vstack(F), xf)

    def _from_object(self, ob, xf):
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
        me.calc_loop_triangles()
        v = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get('co', v)
        f = np.empty(len(me.loop_triangles) * 3, int)
        me.loop_triangles.foreach_get('vertices', f)
        self.add(v.reshape(-1, 3), f.reshape(-1, 3), xf)
        data = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.curves.remove(data)
        bpy.data.meshes.remove(me)

    def plate(self, polys, h, bevel=.05, xf=None):
        """Extruded, bevelled outline(s) from z=0 to z=h. Inner outlines become holes."""
        cu = bpy.data.curves.new('p', 'CURVE')
        cu.dimensions = '2D'
        cu.fill_mode = 'BOTH'
        cu.extrude = max(h / 2 - bevel, .001)
        cu.bevel_depth = bevel
        cu.bevel_resolution = 3
        cu.offset = -bevel
        for p in polys:
            p = np.asarray(p, float)[:, :2]
            s = cu.splines.new('POLY')
            s.points.add(len(p) - 1)
            s.points.foreach_set('co', np.c_[p, np.zeros(len(p)), np.ones(len(p))].ravel())
            s.use_cyclic_u = True
        ob = bpy.data.objects.new('p', cu)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update()
        up = trs(z=h / 2)
        self._from_object(ob, up if xf is None else chain(up, xf))

    def text(self, s, size, h, xf=None, font='palab.ttf', bevel=.02, align='CENTER', spacing=1.0):
        cu = bpy.data.curves.new('t', 'FONT')
        path = FONT_DIR + font
        if os.path.exists(path):
            cu.font = bpy.data.fonts.load(path, check_existing=True)
        cu.body = s
        cu.size = size
        cu.align_x = align
        cu.align_y = 'CENTER'
        cu.space_character = spacing
        cu.extrude = max(h / 2 - bevel, .001)
        cu.bevel_depth = bevel
        small = size < .33
        cu.resolution_u = 1 if small else 3 if size < .9 else 12
        cu.bevel_resolution = 0 if size < .9 else 2
        ob = bpy.data.objects.new('t', cu)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update()
        up = trs(z=h / 2)
        self._from_object(ob, up if xf is None else chain(up, xf))


def rrect(w, h, r=.15, n=6, cx=0, cy=0):
    out = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        a = np.radians(a0 + np.linspace(0, 90, n))
        out.append(np.c_[cx + sx * (w / 2 - r) + r * np.cos(a), cy + sy * (h / 2 - r) + r * np.sin(a)])
    return np.vstack(out)


def circle(r, n=40, cx=0, cy=0, ry=None):
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    return np.c_[cx + r * np.cos(a), cy + (ry or r) * np.sin(a)]


# ---------------------------------------------------------------- botany
def vine(M, pts, r0=.13, r1=.05, n=90, seed=0, bark=.10, twine=False, sink=True):
    """Living stem: tapering, knotted, grooved bark, root end melting into the wall."""
    C = spline([p if len(p) == 3 else (*p, .1) for p in pts], n)
    t = np.linspace(0, 1, n)
    big = sstep(.12, .3, r0)
    rng = np.random.default_rng(seed + 50)
    C[:, :2] += (np.stack([noise2(t * 9, t * 0 + seed, 1), noise2(t * 9, t * 0 + seed + 9, 1)], 1) * (.05 + .09 * big)) * np.sin(pi * t)[:, None]
    r = r0 + (r1 - r0) * t ** .75
    knots = sum(np.exp(-((t - k) / (.012 + .012 * big)) ** 2) for k in rng.uniform(.06, .92, int(3 + 5 * big)))
    r = r * (1 + .12 * noise2(t * 14, t * 0 + seed, 1) + (.18 + .16 * big) * np.minimum(knots, 1))
    if sink and r0 >= .15:
        C[:, 2] -= (r0 + .1) * (1 - sstep(0, .10, t))
        r = r * (.55 + .45 * sstep(0, .10, t))
    def skin(tt, a):
        q = a + 2.2 * tt * (1 + big) + seed
        g = np.sin(5 * q) + .7 * np.sin(8 * q + 7 * tt) + .9 * noise(np.stack(np.broadcast_arrays(np.cos(a) * 1.7, np.sin(a) * 1.7, tt * n * .22), -1) + seed, 1)
        return bark * (1 + .5 * big) * r[:, None] * g * .6
    M.tube(C, r, seg=22, disp=skin)
    if twine:
        k = np.linspace(.08, .8, 160)
        c = np.stack([np.interp(k, t, C[:, i]) for i in range(3)], 1)
        T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        A = np.cross(T, [0, 0, 1.0]); A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(A, T)
        rr = np.interp(k, t, r) + .025; w = k * 2 * pi * 4.2 + seed
        M.tube(c + rr[:, None] * (np.cos(w)[:, None] * A + np.sin(w)[:, None] * B), .05 * np.sin(pi * np.linspace(.04, .96, 160)) ** .4, seg=8)
    return C


def foliage(M, C, n=8, L=1.3, w=.30, lo=.1, hi=.97, seed=0, ang=52):
    """Alternate leaves up a stem, larger near the root, turning towards the light."""
    rng = np.random.default_rng(seed)
    for i, k in enumerate(np.linspace(lo, hi, n)):
        s = rng.uniform(.9, 1.25) * (1 - .22 * k)
        sprout(M, C, k + rng.uniform(-.02, .02), (1 if i % 2 else -1) * (ang + rng.uniform(-14, 14)), L * s, w * s, seed=i + seed, lift=rng.uniform(.22, .42))


def leaf(M, p, ang, L=1.2, w=.36, bend=.4, lift=.28, puff=.22, z=None, seed=0, xf=None, thick=.075):
    """Two puffed lobes, a pressed midrib, side veins, lifted tip."""
    p = np.array([p[0], p[1], p[2] if len(p) > 2 else .12], float)
    if z is not None:
        p[2] = z
    u = np.linspace(0, 1, 44)
    v = np.linspace(-1, 1, 25)
    a = math.radians(ang) + bend * (u - .1)
    cx = p[0] + np.r_[0, np.cumsum(np.cos(a[:-1]))] * L / 43
    cy = p[1] + np.r_[0, np.cumsum(np.sin(a[:-1]))] * L / 43
    wid = w * np.maximum(np.sin(pi * u ** .72) ** .85 * (1 - .15 * u), .05)
    U, V = np.meshgrid(u, v, indexing='ij')
    A = np.abs(V)
    side = wid[:, None] * V * (1 + .05 * np.sin(U * 21 + seed))
    z = p[2] + lift * np.sin(pi * U * .82) + w * (puff * (1 - (2 * A - 1) ** 2) * np.sin(pi * U ** .8)
        - .30 * np.exp(-(V / .10) ** 2) * np.sin(pi * U ** .6)
        + .10 * np.sin((U * 7 - A * 1.8) * 2 * pi) * A * (1 - A) * 3 * np.sin(pi * U)
        + .12 * V * np.sin(U * 5 + seed))
    S = np.stack([cx[:, None] - np.sin(a)[:, None] * side, cy[:, None] + np.cos(a)[:, None] * side, z], -1)
    M.shell(S, thick * (1 - .35 * A), xf)


def ginkgo(M, p, ang, R=1.1, spread=68, lift=.45, seed=0, stem=.9, stem_bend=.5, xf=None):
    """Fan leaf: radiating ridges, split margin, rippled lip. The wall's signature plant."""
    rng = np.random.default_rng(seed)
    p = np.array([p[0], p[1], p[2] if len(p) > 2 else .12], float)
    p[:2] -= .08 * np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
    M.ball(p, .075, n=10)
    q = np.linspace(-1, 1, 71)
    s = np.linspace(.03, 1, 34)
    T, S_ = np.meshgrid(q, s, indexing='xy')
    th = math.radians(ang) + np.radians(spread) * T
    rim = R * (1 - .22 * np.abs(T) ** 3 - .34 * np.exp(-(T / .055) ** 2)
               + .035 * np.sin(T * 17 + seed) + .03 * np.sin(T * 31 + seed * 3))
    r = S_ * rim
    ph = rng.uniform(0, 6)
    z = (p[2] + lift * (S_ ** 1.25) * (1 - .25 * T ** 2) + R * S_ ** 2 * (.075 * np.sin(T * 9 + ph) + .05 * np.sin(T * 15 + ph * 2))
         + .018 * R * np.sin(T * 62) * sstep(.1, .5, S_) - R * .10 * sstep(.8, 1, S_) * (1 + .6 * np.sin(T * 11 + ph)))
    S = np.stack([p[0] + r * np.cos(th), p[1] + r * np.sin(th), z], -1)
    M.shell(S, .075, xf)
    if stem:
        a = math.radians(ang) + pi
        d = np.array([math.cos(a), math.sin(a)])
        nrm = np.array([-d[1], d[0]])
        C = spline([(p[0] - d[0] * .1, p[1] - d[1] * .1, p[2] + .03),
                    (*(p[:2] + d * stem * .5 + nrm * stem_bend * .18), max(p[2] - .02, .07)),
                    (*(p[:2] + d * stem + nrm * stem_bend * .5), .05)], 40)
        M.tube(C, np.linspace(.075, .045, 40), xf)


def flower(M, c, R=.9, tilt=(0, 0), layers=((7, 1, .25), (6, .68, .55)), seed=0, core=.2, squash=.75, ruffle=.05):
    """Open bloom with overlapping cupped petals and a seeded heart."""
    rng = np.random.default_rng(seed)
    xf = chain(trs(rx=tilt[0], ry=tilt[1]), trs(c[0], c[1], c[2] if len(c) > 2 else .2, zs=squash))
    for k, (n, sc, up) in enumerate(layers):
        for i in range(n):
            a = 2 * pi * (i + .5 * (k % 2)) / n + rng.uniform(-.09, .09)
            r = R * sc * rng.uniform(.93, 1.06)
            u = np.linspace(.04, 1, 26)
            v = np.linspace(-1, 1, 19)
            U, V = np.meshgrid(u, v, indexing='ij')
            wd = r * (2.5 / n) * np.maximum(np.sin(pi * np.clip(U, 0, 1) ** 1.15 * .86 + .1) ** .75, .06)
            rad = r * U * (1 - .16 * V ** 2 * U)
            zz = (up * r * U ** 1.6 + .30 * wd * V ** 2 - .10 * r * sstep(.75, 1, U)
                  + .012 * r * np.sin(V * 13) * U + ruffle * r * np.sin(V * 4 + i * 2) * U ** 3 + .035 * k * R
                  + .05 * r * ((i % 2) - .5))
            ca, sa = math.cos(a), math.sin(a)
            M.shell(np.stack([rad * ca - wd * V * sa, rad * sa + wd * V * ca, zz], -1), .065, xf)
    M.ball((0, 0, .08 * R), (core * R, core * R, core * R * .8), xf, n=20)
    m = 13
    for i in range(m):
        a = i * 2.39996
        q = core * R * 1.45 * math.sqrt((i + .5) / m)
        M.ball((q * math.cos(a), q * math.sin(a), .2 * R + .05 * (1 - q)), .055 * R + .012, xf, n=8)


def sprout(M, C, idx, ang, L, w, seed=0, **k):
    """Attach a leaf to curve C at fraction idx; ang is relative to the stem."""
    i = int(np.clip(idx, 0, .999) * (len(C) - 1))
    d = C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]
    leaf(M, C[i], math.degrees(math.atan2(d[1], d[0])) + ang, L, w, seed=seed, bend=k.pop('bend', -.5 * np.sign(ang)), **k)


def current(M, pts, n=4, gap=.17, r=.045, z=.0, seed=0, fan=.6):
    """A bundle of wind or water lines that travel together and drift apart."""
    rng = np.random.default_rng(seed)
    C = spline([(*p[:2], 0) for p in pts], 110)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    N = np.c_[-T[:, 1], T[:, 0], np.zeros(len(T))]
    t = np.linspace(0, 1, 110)
    for i in range(n):
        o = (i - (n - 1) / 2) * gap
        a, b = sorted(rng.uniform(0, .16, 1).tolist() + [rng.uniform(.82, 1)])
        k = slice(int(a * 109), int(b * 109))
        D = C + N * (o * (1 - fan * .5 + fan * t))[:, None]
        D[:, 2] = z
        s = np.linspace(0, 1, len(t[k]))
        M.tube(D[k], r * .8 * (.15 + np.sin(pi * s)) * rng.uniform(.8, 1.2), seg=10)


# ---------------------------------------------------------------- svg paths (lucide, ISC licence)
def svg_path(d, step=.35):
    tok = re.findall(r'[a-zA-Z]|-?(?:\d+\.\d+|\.\d+|\d+)', d)
    subs, cur, i, c, p, st = [], [], 0, None, np.zeros(2), np.zeros(2)

    def flags():
        """Arc flags may be glued to the next number."""
        nonlocal i
        s = tok[i]
        if s in ('0', '1'):
            i += 1
            return int(s)
        tok[i] = s[1:]
        return int(s[0])

    def num():
        nonlocal i
        i += 1
        return float(tok[i - 1])

    while i < len(tok):
        if tok[i].isalpha():
            c = tok[i]
            i += 1
            if c in 'zZ':
                cur.append(st.copy())
                p = st.copy()
                continue
        rel = p if c.islower() else np.zeros(2)
        k = c.lower()
        if k == 'm':
            if cur:
                subs.append(np.array(cur))
            p = rel + [num(), num()]
            st = p.copy()
            cur = [p]
            c = 'l' if c == 'm' else 'L'
        elif k == 'l':
            p = rel + [num(), num()]
            cur.append(p)
        elif k == 'h':
            p = np.array([rel[0] + num(), p[1]])
            cur.append(p)
        elif k == 'v':
            p = np.array([p[0], rel[1] + num()])
            cur.append(p)
        elif k == 'c':
            a, b, e = (rel + [num(), num()] for _ in range(3))
            t = np.linspace(0, 1, 9)[1:, None]
            cur += list((1 - t) ** 3 * p + 3 * (1 - t) ** 2 * t * a + 3 * (1 - t) * t * t * b + t ** 3 * e)
            p = e
        elif k == 'a':
            r, _, _ = num(), num(), num()
            large, sweep = flags(), flags()
            e = rel + [num(), num()]
            m, dlt = (p + e) / 2, e - p
            q = np.linalg.norm(dlt)
            if q > 1e-9:
                r = max(r, q / 2)
                h = math.sqrt(max(r * r - q * q / 4, 0))
                nn = np.array([-dlt[1], dlt[0]]) / q
                ctr = m + nn * h * (1 if large != sweep else -1) * (1 if True else 0)
                a0 = math.atan2(*(p - ctr)[::-1])
                a1 = math.atan2(*(e - ctr)[::-1])
                if sweep and a1 < a0:
                    a1 += 2 * pi
                if not sweep and a1 > a0:
                    a1 -= 2 * pi
                aa = np.linspace(a0, a1, max(4, int(abs(a1 - a0) * r / step) + 2))[1:]
                cur += list(ctr + r * np.c_[np.cos(aa), np.sin(aa)])
            p = e
    subs.append(np.array(cur))
    return subs


# ---------------------------------------------------------------- finishing
def to_mesh(name, v, f):
    me = bpy.data.meshes.new(name)
    f = np.asarray(f)
    tri = f[:, 3] < 0 if f.shape[1] == 4 else np.ones(len(f), bool)
    cnt = np.where(tri, 3, 4)
    loops = f[f >= 0] if f.shape[1] == 4 else f.ravel()
    me.vertices.add(len(v))
    me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel())
    me.loops.add(len(loops))
    me.loops.foreach_set('vertex_index', loops.astype(np.int32))
    me.polygons.add(len(f))
    me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(cnt)[:-1]].astype(np.int32))
    me.update(calc_edges=True)
    return me


def read_mesh(me):
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', v)
    e = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get('vertices', e)
    n = np.empty(len(me.vertices) * 3, np.float32)
    me.vertex_normals.foreach_get('vector', n)
    return v.reshape(-1, 3).astype(float), e.reshape(-1, 2), n.reshape(-1, 3).astype(float)


def laplace(v, e, deg):
    s = np.stack([np.bincount(e[:, 0], v[e[:, 1], k], len(v)) + np.bincount(e[:, 1], v[e[:, 0], k], len(v))
                  for k in range(3)], 1)
    return s / deg[:, None] - v


def evaluated(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    return bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)


def blur(a, r):
    for ax in (0, 1):
        k = np.ones(2 * r + 1) / (2 * r + 1)
        for _ in range(2):
            a = np.apply_along_axis(lambda q: np.convolve(np.pad(q, r, 'edge'), k, 'valid'), ax, a)
    return a


def finish(name, M, tris=88000, post=None, fillet=9, strokes=.040, grain=.006, width=W, height=H, voxel=VOXEL):
    """Fuse to one clay body, fillet contacts, add hand marks, open the back, decimate."""
    sw_, sh_ = width / 2 + .5, height / 2 + .5  # oversize slab, trimmed to an exact edge at the end
    b = np.array([[x, y, z] for x in (-sw_, sw_) for y in (-sh_, sh_) for z in (-.2, 0)])
    M.add(b, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
    me = to_mesh(name, np.vstack(M.v), np.vstack(M.f))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('r', 'REMESH')
    m.mode = 'VOXEL'
    m.voxel_size = voxel
    me2 = evaluated(ob)
    ob.modifiers.clear()
    ob.data = me2
    v, e, n = read_mesh(me2)
    deg = np.bincount(e.ravel(), minlength=len(v)).astype(float)
    # concave creases fill in, convex edges stay crisp
    for k in range(fillet):
        L = laplace(v, e, deg)
        s = (L * n).sum(1) / voxel
        v += L * (.55 * np.clip(s * 5, 0, 1) + (.35 if k < 2 else .02))[:, None]
        if k % 3 == 2:
            me2.vertices.foreach_set('co', v.astype(np.float32).ravel())
            me2.update()
            _, _, n = read_mesh(me2)
    if post is not None:
        v = post(v, n)
    # calm wall, disturbed near the motif
    gx, gy = int(width / .1) + 1, int(height / .1) + 1
    occ = np.zeros((gx, gy))
    ix = np.clip(((v[:, 0] + width / 2) / .1).astype(int), 0, gx - 1)
    iy = np.clip(((v[:, 1] + height / 2) / .1).astype(int), 0, gy - 1)
    occ[ix[v[:, 2] > .1], iy[v[:, 2] > .1]] = 1
    near = np.clip(blur(occ, 6) * 2.2, 0, 1)[ix, iy]
    edge = sstep(0, .8, np.minimum(width / 2 - np.abs(v[:, 0]), height / 2 - np.abs(v[:, 1])))
    front = (n[:, 2] > .3) & (v[:, 2] > -.1)
    low = 1 - sstep(.03, .16, v[:, 2])
    # tool marks run parallel to the silhouettes, like water around a stone
    fld = blur(occ, 9)
    fx, fy = np.clip((v[:, 0] + width / 2) / .1, 0, gx - 1.001), np.clip((v[:, 1] + height / 2) / .1, 0, gy - 1.001)
    i0, j0 = fx.astype(int), fy.astype(int)
    a, b_ = fx - i0, fy - j0
    lerp = lambda F: F[i0, j0] * (1 - a) * (1 - b_) + F[i0 + 1, j0] * a * (1 - b_) + F[i0, j0 + 1] * (1 - a) * b_ + F[i0 + 1, j0 + 1] * a * b_
    dist, near = lerp(fld), np.clip(lerp(blur(occ, 6)) * 2.0, 0, 1)
    wob = noise2(v[:, 0], v[:, 1], .55) * 1.1
    sw = noise(np.stack([dist * 17 + wob, v[:, 0] * .55, v[:, 1] * .55], -1), 1.0)
    sw2 = noise(np.stack([dist * 38 + wob * 2, v[:, 0] * .9, v[:, 1] * .9], -1), 1.0)
    patchy = sstep(-.35, .45, noise2(v[:, 0], v[:, 1], .42, 3.7))
    v[:, 2] += front * low * near * patchy * edge * strokes * (np.maximum(sw, -.3) + .55 * np.maximum(sw2, -.2))
    v += n * ((1 - low) * grain * (noise(v, 4.5) + .6 * noise(v, 10)))[:, None]
    me2.vertices.foreach_set('co', v.astype(np.float32).ravel())
    me2.update()
    strip_back(me2)
    decimate(ob, tris)
    trim(ob.data, width / 2, height / 2)
    if M._fine is not None:
        join_fine(ob, M._fine)
    calm_normals(ob)
    return ob


def calm_normals(ob):
    """Weight normals by face area so big flat triangles shade flat instead of streaking."""
    m = ob.modifiers.new('n', 'WEIGHTED_NORMAL')
    m.mode = 'FACE_AREA'
    m.weight = 60
    m.keep_sharp = True
    me = evaluated(ob)
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)
    me.name = ob.name


def trim(me, hx, hy):
    """Cut the calm wall on the exact tile edge at depth 0; motifs may still hang over it."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    for co, no in (((hx, 0, 0), (1, 0, 0)), ((-hx, 0, 0), (1, 0, 0)), ((0, hy, 0), (0, 1, 0)), ((0, -hy, 0), (0, 1, 0))):
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=co, plane_no=no, dist=1e-5)
    out = lambda f: abs(f.calc_center_median().x) > hx or abs(f.calc_center_median().y) > hy
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if out(f) and max(v.co.z for v in f.verts) < .045], context='FACES')
    for v in bm.verts:
        on = min(abs(abs(v.co.x) - hx), abs(abs(v.co.y) - hy)) < 2e-4
        if abs(v.co.x) > hx + 1e-4 or abs(v.co.y) > hy + 1e-4:
            if v.is_boundary:
                v.co.z = -.03
        elif on and v.co.z < .05:
            v.co.z = 0
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me)
    bm.free()


def join_fine(ob, F):
    import bmesh
    me = to_mesh('fine', np.vstack(F.v), np.vstack(F.f))
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(ob.data)
    bm.free()
    bpy.data.meshes.remove(me)
    ob.data.validate()
    ob.data.shade_smooth()
    ob.data.set_sharp_from_angle(angle=math.radians(50))


def strip_back(me, z=-.05):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    kill = [f for f in bm.faces if max(q.co.z for q in f.verts) < z]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bm.to_mesh(me)
    bm.free()


def decimate(ob, tris):
    ob.data.calc_loop_triangles()
    d = ob.modifiers.new('d', 'DECIMATE')
    d.ratio = min(1, tris / max(1, len(ob.data.loop_triangles)))
    d.use_collapse_triangulate = True
    me = evaluated(ob)
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)
    me.name = ob.name
    unfold(me)
    me.shade_smooth()


def unfold(me, passes=12):
    """Relax triangles the decimator folded over; they would shade as black specks."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    for _ in range(passes):
        bm.normal_update()
        bad = {v for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].normal.dot(e.link_faces[1].normal) < -.35 for v in e.verts if not v.is_boundary}
        if not bad:
            break
        new = {v: sum((e.other_vert(v).co for e in v.link_edges), v.co * 0) / len(v.link_edges) for v in bad}
        for v, c in new.items():
            v.co = v.co.lerp(c, .8)
    bm.to_mesh(me)
    bm.free()


# ---------------------------------------------------------------- preview
def studio(obs, path, cx=0, cy=0, scale=13.6, rx=1100, ry=880, samples=24, persp=None):
    sc = bpy.context.scene
    mat = bpy.data.materials.new('Plaster')
    mat.use_nodes = True
    p = mat.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (.62, .62, .62, 1)
    p.inputs['Roughness'].default_value = .65
    for o in obs:
        o.data.materials.clear()
        o.data.materials.append(mat)
    w = bpy.data.worlds.new('w')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.25, .27, .3, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = .5
    sc.world = w
    L = bpy.data.lights.new('key', 'SUN')
    L.energy = 3.2
    L.angle = .05
    lo = bpy.data.objects.new('key', L)
    sc.collection.objects.link(lo)
    lo.rotation_euler = (math.radians(-40), math.radians(-35), 0)
    cam = bpy.data.cameras.new('cam')
    co = bpy.data.objects.new('cam', cam)
    sc.collection.objects.link(co)
    cam.type = 'ORTHO'
    cam.ortho_scale = scale
    co.location = (cx, cy, 40)
    sc.camera = co
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences
        pr.compute_device_type = 'OPTIX'
        pr.get_devices()
        for d in pr.devices:
            d.use = d.type == 'OPTIX'
        sc.cycles.device = 'GPU'
    except Exception as ex:
        print('gpu', ex)
    sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
