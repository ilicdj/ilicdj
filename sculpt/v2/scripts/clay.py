"""Second sculpting kit: twisting wood, folded leaves, opening petals, clay planes, contact that comes and goes."""
from flora import *
from mathutils.kdtree import KDTree
import os

GR = lambda a: np.angle(np.exp(1j * a))


class Clay(Soup):
    """A soup that remembers how each part wants to be finished: how paddled it is, how willingly it melts into the wall."""

    def __init__(self):
        super().__init__(); self.kind = []; self.facet, self.melt = 1.0, 1.0; self.crisp = Soup()          # crisp: layered detail too fine for the clay body, thinned on its own

    def add(self, v, f, xf=None):
        n0 = len(self.v); super().add(v, f, xf)
        for q in self.v[n0:]:
            self.kind.append(np.tile([self.facet, self.melt], (len(q), 1)))

    def as_(self, facet=1.0, melt=1.0):
        self.facet, self.melt = facet, melt; return self


# ------------------------------------------------------------------ wood
def limb2(M, P, r0, r1, seed=0, twist=.35, rough=.5, knots=2, flat=.84, tip='point', root='sink', collar=0.0, power=1.0):
    """One limb. Strands swell, split and die along it; the section is never round for long."""
    rng = np.random.default_rng(abs(int(seed)))
    P = np.asarray(P, float); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    n = max(30, int(L / .032)); C = resample(P, n); s = np.linspace(0, L, n); t = s / L
    r = r1 + (r0 - r1) * (1 - t) ** power
    r = r * (1 + .10 * noise2(s * .75, s * 0 + seed * 1.7, 1) + .05 * noise2(s * 2.1, s * 0 + seed * .7, 1))
    if collar: r = r + collar * r0 * np.exp(-(s / (1.5 * r0 + .04)) ** 1.6)
    if root == 'sink': C[:, 2] -= 2.2 * r0 * np.exp(-(s / (2.0 * r0)) ** 2)
    if root == 'flare': r = r + .55 * r0 * np.exp(-(s / (1.6 * r0)) ** 1.5)
    kn = [(rng.uniform(.12, .9) * L, rng.uniform(.25, .75) * pi, rng.uniform(.55, 1.0)) for _ in range(knots)]
    for k, _, h in kn: r = r * (1 + .16 * h * np.exp(-((s - k) / (.9 * r0 + .05)) ** 2))
    if tip == 'point': r = r * np.clip((L - s) / (4 * r1 + .10), .06, 1) ** .62
    big = r0 > .17
    m = 11 if r0 > .4 else 8 if big else 4
    st = [dict(a=rng.uniform(0, 2 * pi), w=rng.uniform(.13, .38), h=rng.uniform(.09, .26), s0=rng.uniform(-.3, .8) * L, l=rng.uniform(.30, .9) * L, k=rng.uniform(0, 99), tw=twist * rng.uniform(.5, 1.4)) for _ in range(m)]
    gr = [dict(a=rng.uniform(.1, .95) * pi, w=rng.uniform(.05, .12), h=rng.uniform(.10, .22), s0=rng.uniform(-.1, .85) * L, l=rng.uniform(.14, .45) * L, k=rng.uniform(0, 99), tw=twist * rng.uniform(.6, 1.2)) for _ in range(m + 7 if big else 3)]
    T = np.gradient(C[:, :2], axis=0); hd = np.unwrap(np.arctan2(T[:, 1], T[:, 0])); kap = np.gradient(hd, s)
    k0 = np.ones(41) / 41; kap = np.convolve(np.pad(kap, 20, 'edge'), k0, 'valid')

    def disp(q, a):
        q, a = (np.array(v) for v in np.broadcast_arrays(q, a)); S = q * L; R = np.interp(S, s, r); d = np.zeros_like(S)
        ph = .8 * twist * S / max(r0, .2) + 1.3 * noise2(S * .5, 0 * S + seed, 1)
        d += .13 * np.cos(2 * (a - ph)) + .055 * np.cos(3 * (a + .6 * ph) + seed)                     # flattened, turning section
        for x in st:                                                                                 # raised strands
            e = np.clip(1 - ((S - x['s0'] - x['l'] / 2) / (x['l'] / 2)) ** 2, 0, 1) ** .8
            c = x['a'] + x['tw'] * S / max(r0, .22) * .55 + .55 * noise2(S * .8, 0 * S + x['k'], 1)
            w = x['w'] * (.75 + .5 * e + .35 * noise2(S * 1.1, 0 * S + x['k'] + 5, 1)); g = GR(a - c)
            d += x['h'] * e * np.exp(-np.abs(g / w) ** 1.7)
        for x in gr:                                                                                 # knife-drawn creases with one lifted lip
            e = np.clip(1 - ((S - x['s0'] - x['l'] / 2) / (x['l'] / 2)) ** 2, 0, 1) ** .6
            c = x['a'] + x['tw'] * S / max(r0, .22) * .55 + .40 * noise2(S * 1.0, 0 * S + x['k'], 1); g = GR(a - c)
            w = max(x['w'], .030 / r0)
            d += x['h'] * e * (-np.exp(-(g / w) ** 2) + .55 * np.exp(-((g - 1.9 * w) / (1.3 * w)) ** 2))
        ins = np.interp(S, s, np.clip(np.abs(kap) * r0 * 1.6, 0, 1)) * np.clip(-np.cos(a) * np.interp(S, s, np.sign(kap)), 0, 1)
        d += .045 * ins * np.sin(S / max(.16 * r0, .045) + 2.5 * noise2(S * 2, a, 1))                # skin gathers inside a bend
        if big:
            pm = sstep(.12, .55, noise2(S * .55 / r0 ** .5, a * .9 + seed, 1)) * rough               # rough patches between calm ones
            d += pm * (.050 * noise2(S * 5.5, a * R * 6 + seed, 1) + .050 * np.clip(noise2(S * 9, a * R * 10 + seed, 1), 0, 1))
            wv = a * max(r0, .2) * 7 + seed + 1.1 * noise2(S * .8, a * 1.2, 1) + twist * S * .8
            d += (.055 + .055 * sstep(-.3, .4, noise2(S * .45, a * .8 + seed + 40, 1))) * (.55 - 2.2 * np.abs(noise2(S * .55, wv, 1)))   # combed grain: ridges that run, fork and close
            d += .030 * noise2(S * 1.6, 2.1 * wv, 1)
        out = d * R
        for k, b, h in kn:                                                                           # healed knots: swelling, rim, eye
            x, y = (S - k) / (.62 * r0 + .04), GR(a - b) * R / (.50 * r0 + .04); e = np.hypot(x, y) + .12 * noise2(S * 4, a * 3, 1)
            out += r0 * h * (.20 * np.exp(-(e / 1.1) ** 2) + .09 * np.exp(-((e - .62) / .20) ** 2) - .20 * np.exp(-(e / .33) ** 2))
        return out
    seg = int(np.clip(2 * pi * r0 / .036, 14, 150))
    M.tube(C, r, seg=seg, disp=disp, flat=flat)
    if tip == 'cut':                                                                                 # broken end: a slanted, slightly hollow face
        e = C[-1]; M.ball(e, (r[-1] * .96, r[-1] * .96, r[-1] * .80), n=18)
    return C, r


def gesture(p, ang, L, turn=0.0, curl=0.0, kink=.25, seed=0, z0=.3, z1=.3, dip=0.0, n=60):
    """A drawn line: one sweep, one answer to it, and a few changes of mind."""
    rng = np.random.default_rng(abs(int(seed))); u = np.linspace(0, 1, n)
    a = math.radians(ang) + turn * sstep(0, .45, u) + curl * sstep(.42, 1, u)
    for _ in range(3): a = a + rng.normal(0, kink) * sstep(0, .10, u - rng.uniform(.15, .85))
    a = a + .10 * noise2(u * 5, 0 * u + seed, 1)
    ds = L / (n - 1)
    x, y = p[0] + np.r_[0, np.cumsum(np.cos(a[:-1]))] * ds, p[1] + np.r_[0, np.cumsum(np.sin(a[:-1]))] * ds
    z = z0 + (z1 - z0) * u ** .9 - dip * np.sin(pi * u) ** 2
    return np.stack([x, y, z], 1)


class Bough:
    """Limbs that fork out of one another. Children leave along the parent's own direction and only then turn away."""

    def __init__(self, M, seed, keep=(), bounds=(8, 6)):
        self.M, self.rng, self.keep, self.b, self.pts, self.k = M, np.random.default_rng(abs(int(seed))), keep, bounds, [], seed * 97

    def main(self, pts, r0, r1, **k):
        self.k += 1
        C, r = limb2(self.M, spline(np.asarray(pts, float), 220), r0, r1, self.k, **k)
        self.pts.append(np.c_[C[::4, :2], r[::4]]); return C, r

    def clear(self, C, r, gap=.13):
        for cx, cy, a, b in self.keep:
            if ((((C[:, 0] - cx) / a) ** 4 + ((C[:, 1] - cy) / b) ** 4) < 1).any(): return False
        if (np.abs(C[:, 0]) > self.b[0]).any() or (np.abs(C[:, 1]) > self.b[1]).any(): return False
        P = np.vstack(self.pts); q = C[int(len(C) * .5):]
        return not (np.sqrt(((q[:, None, :2] - P[None, :, :2]) ** 2).sum(-1)) - P[None, :, 2] - r < gap).any()

    def fork(self, C, r, t, side, L, rel=.62, turn=.8, curl=-.7, z1=.3, leaves=3, sub=1, tip='point', size=1.0, dip=0.0, flower=None, press=None):
        """One child at t; tries gentler and shorter versions until it has room."""
        k = int(t * (len(C) - 1)); T = C[min(k + 3, len(C) - 1)] - C[max(k - 3, 0)]; base = math.degrees(math.atan2(T[1], T[0]))
        rr = max(.050, rel * r[k])
        for a in range(16):
            j = self.rng.uniform(.8, 1.2); Q = gesture(C[k], base + side * (8 + 2 * a), L * (1 - .045 * a), side * turn * j + side * .04 * a, side * curl * self.rng.uniform(.6, 1.3), .16, int(self.rng.integers(1e6)), max(C[k, 2], .12), z1, dip)
            if self.clear(Q, .05): break
        else: return None
        self.k += 1
        C2, r2 = limb2(self.M, Q, rr, max(.028, rr * (.62 if tip == 'cut' else .20)), self.k, root='', collar=.35, knots=int(rr > .16), tip=tip, power=.85, rough=.4)
        self.pts.append(np.c_[C2[::3, :2], r2[::3]])
        for i in range(sub):
            self.fork(C2, r2, self.rng.uniform(.34, .50) + .26 * i, (-1) ** i * side * self.rng.choice([-1, 1]), L * self.rng.uniform(.42, .58), .66, self.rng.uniform(.5, 1.0), self.rng.uniform(-1.1, -.2), self.rng.choice([.03, .16, .34]), max(1, leaves - 1), max(0, sub - 1), size=size)
        e = math.degrees(math.atan2(*(C2[-1] - C2[-6])[[1, 0]]))
        if tip == 'point' and leaves: tuft(self.M, C2[-2], e, leaves, size, self.k, press if press is not None else z1 < .08)
        return C2, r2


# ------------------------------------------------------------------ leaves
def leaf3(M, p, ang, L=1.4, w=.36, kind='open', bend=.2, seed=0, press=False, z=None, res=(64, 35)):
    """kind: open | fold (one half stands up) | turn (seen half from the side) | curl (tip rolls back) | bud (nearly closed)"""
    rng = np.random.default_rng(abs(int(seed)))
    u, v = np.linspace(0, 1, res[0]), np.linspace(-1, 1, res[1]); U, V = np.meshgrid(u, v, indexing='ij'); A = np.abs(V)
    a = math.radians(ang) + bend * u + .5 * rng.normal(0, .25) * u ** 3; ds = L / (res[0] - 1)
    cx, cy = p[0] + np.r_[0, np.cumsum(np.cos(a[:-1]))] * ds, p[1] + np.r_[0, np.cumsum(np.sin(a[:-1]))] * ds
    pk = rng.uniform(.72, 1.05, 2); hw = rng.uniform(.82, 1.12, 2)
    if kind == 'fold': hw[int(rng.integers(2))] *= .52
    if kind == 'turn': hw[int(rng.integers(2))] *= .22
    if kind == 'bud': hw *= .62
    prof = lambda i: w * hw[i] * (np.sin(pi * u ** pk[i]) ** 1.05 * (1 - .18 * u) + .06 * (1 - u) ** 6)[:, None]
    wid = np.where(V < 0, prof(0), prof(1))
    rip = 1 + (.055 * np.sin(U * rng.uniform(9, 15) + rng.uniform(0, 6) + 1.7 * np.sign(V)) + .05 * noise2(U * 4, np.sign(V) + seed, 1)) * A ** 3
    side = wid * V * rip
    nv = rng.uniform(4.2, 6.2); ph = U * nv - A * rng.uniform(.9, 1.5) + .35 * noise2(U * 3, V + seed, 1)
    fade = sstep(.02, .2, U) * sstep(1, .72, U) * (.55 + .45 * noise2(U * 2.3, V * 1.1 + seed + 3, 1))
    puck = np.abs(np.sin(pi * ph)) ** .7 * np.sin(pi * np.clip(A, 0, 1) ** .8) ** .8 * fade                        # flesh swells between veins
    mid = np.exp(-(V / (.075 + .05 * (1 - U))) ** 2) * sstep(1, .8, U)
    fd = {'open': .30, 'fold': .75, 'turn': 1.05, 'curl': .34, 'bud': -.75}[kind]
    zz = w * (fd * A ** 1.15 * np.where(V < 0, 1.15, .8) * np.sin(pi * np.clip(U * .92 + .08, 0, 1)) ** .5 + .30 * puck - .36 * mid + .10 * noise2(U * 2, V * 1.3 + seed, 1))
    arch = {'open': .16, 'fold': .20, 'turn': .20, 'curl': .34, 'bud': .22}[kind] * L
    zz = zz + arch * np.sin(pi * U ** .9 * .92) - (.30 * L * sstep(.62, 1, U) ** 2 if kind == 'curl' else 0) + .10 * w * np.exp(-((A - .93) / .09) ** 2) * noise2(U * 5, V + seed, 1)
    if press: zz = .20 * zz - .055
    z = (.0 if press else .16) if z is None else z
    S = np.stack([cx[:, None] - np.sin(a)[:, None] * side, cy[:, None] + np.cos(a)[:, None] * side, z + zz], -1)
    th = (.13 if press else .100 + .05 * (1 - U)) * (1 - .55 * A ** 2)
    f0 = M.facet, M.melt; M.facet, M.melt = .30, (1.3 if press else .55); M.shell(S, th); M.facet, M.melt = f0


def tuft(M, p, ang, n=3, size=1.0, seed=0, press=False):
    """What grows at a twig's end: never the same number, angle or age of leaves."""
    rng = np.random.default_rng(abs(int(seed)))
    offs = [rng.uniform(-16, 16)] + [s * rng.uniform(34, 78) for s in rng.permutation([1, -1, 1, -1])]
    for i in range(n):
        kind = rng.choice(['open', 'open', 'fold', 'turn', 'curl', 'bud']); L = size * (rng.uniform(1.15, 1.55) if i == 0 else rng.uniform(.62, 1.25)); a = ang + offs[i % 5] + (25 if i > 4 else 0)
        b = .10 * i * size; q = (p[0] - b * math.cos(math.radians(ang)), p[1] - b * math.sin(math.radians(ang)))
        leaf3(M, q, a, L, L * rng.uniform(.21, .31), kind, -.5 * np.sign(offs[i % 5]) * rng.uniform(.2, 1.1), seed * 7 + i, press or rng.random() < .22, None if press else p[2] * .75 + .05 * (n - i))


def ghost(M, p, ang, L, seed=0, leaves=4):
    """A twig that is only a memory in the plaster."""
    C = gesture(p, ang, L, .35, -.7, .15, seed, .0, -.02); f0 = M.melt; M.melt = 1.8
    M.tube(C, np.linspace(.055, .015, len(C)), seg=12, flat=.7)
    rng = np.random.default_rng(abs(int(seed)))
    for i in range(leaves):
        k = int((.35 + .62 * i / max(1, leaves - 1)) * (len(C) - 1)); T = C[min(k + 2, len(C) - 1)] - C[k - 2]; b = math.degrees(math.atan2(T[1], T[0]))
        leaf3(M, C[k], b + (-1) ** i * rng.uniform(28, 60) * (i < leaves - 1), rng.uniform(.7, 1.15), rng.uniform(.18, .27), 'open', rng.uniform(-.4, .4), seed + i, True)
    M.melt = f0


# ------------------------------------------------------------------ flowers
def petal2(M, c, ang, L, w, rise=.35, hollow=.35, roll=.15, notch=.0, seed=0, z=.2, xf=None, thick=.085):
    """Thin flesh: hollow inside, lip rolled unevenly, a pinch at the base."""
    rng = np.random.default_rng(abs(int(seed))); u, v = np.linspace(0, 1, 46), np.linspace(-1, 1, 41); U, V = np.meshgrid(u, v, indexing='ij'); A = np.abs(V)
    sk = rng.uniform(-.16, .16)
    wid = w * (.16 + .84 * np.sin(pi * np.clip(u, 0, 1) ** 1.25 * .80) ** .85)[:, None] * (1 + sk * np.sign(V) * U)
    ln = L * (1 - .20 * A ** 2.6 - notch * np.exp(-(V / .22) ** 2) * U ** 6 + .05 * np.sin(5 * V + seed) * U ** 3 + .035 * noise2(V * 3.5, U * 0 + seed, 1))
    y, x = U * ln, wid * V
    a = math.radians(ang) + rng.normal(0, .12) * U
    h = rise * L * U ** .8 * (1 - .35 * U) + hollow * w * A ** 2 * np.sin(pi * U * .85) + roll * w * sstep(.80, 1, np.maximum(U, A * sstep(.2, .6, U))) * (.4 + noise2(V * 2, U * 2 + seed, 1) * 1.2)
    h = h - .07 * w * np.exp(-(V / .10) ** 2) * (1 - U) + .035 * w * np.sin(V * 13 + 2 * noise2(U * 2, V * 2 + seed, 1)) * sstep(.05, .4, U) * sstep(1, .7, U)
    M.shell(np.stack([c[0] + y * np.cos(a) - x * np.sin(a), c[1] + y * np.sin(a) + x * np.cos(a), z + h], -1), thick * (1.4 - .7 * U), xf)


def bloom(M, c, R=.8, seed=0, face=(0, 0), n=5, age=.6):
    """An open blossom caught at its own moment: petals overlap, one is folded, one has nearly let go."""
    rng = np.random.default_rng(abs(int(seed))); x = chain(trs(rx=face[0], ry=face[1]), trs(*c)); a0 = rng.uniform(0, 360); f0 = M.facet; M.facet = .35
    order = rng.permutation(n)
    for i in range(n):
        o = a0 + 360 / n * i + rng.normal(0, 9); late = i == order[0]
        petal2(M, (.05 * math.cos(math.radians(o)), .05 * math.sin(math.radians(o))), o, R * rng.uniform(.82, 1.10) * (.80 if late else 1), R * rng.uniform(.40, .54), (.62 if late else rng.uniform(.10, .34)) * (1.2 - age * .5), rng.uniform(.22, .48), rng.uniform(.10, .30), rng.uniform(0, .16), seed * 11 + i, .05 + .035 * order[i], x)
    M.ball((0, 0, .16 * R + .06), (.17 * R, .16 * R, .13 * R), x, lambda D: .12 * noise(D, 5), 26)
    for i in range(15):
        o = rng.uniform(0, 2 * pi); q = R * rng.uniform(.24, .44); h = R * rng.uniform(.26, .42)
        M.fine.tube(spline([(.1 * R * math.cos(o), .1 * R * math.sin(o), .2 * R), (.7 * q * math.cos(o), .7 * q * math.sin(o), h * 1.05), (q * math.cos(o), q * math.sin(o), h)], 8), .014 * R + .004, x, 6)
        M.fine.ball((q * math.cos(o), q * math.sin(o), h), (.042 * R + .006,) * 3, x, n=7)
    M.facet = f0


# ------------------------------------------------------------------ slabs with a life of their own
def slab(M, out, h=.4, bev=(.06, .24), bow=.05, seed=0, xf=None, rough=1.0):
    """A worked block: closed outline (n,2), an edge that is sharp here and worn there, a face that is not quite flat."""
    out = np.asarray(out, float); n = 360; C = resample(np.vstack([out, out[:1]]), n + 1)[:-1]
    c0 = C.mean(0)
    if (C[:, 0] * np.roll(C[:, 1], -1) - np.roll(C[:, 0], -1) * C[:, 1]).sum() > 0: C = C[::-1]
    T = np.roll(C, -1, 0) - np.roll(C, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.c_[-T[:, 1], T[:, 0]]
    if ((C - c0) * N).sum() > 0: N = -N
    q = np.linspace(0, 2 * pi, n, endpoint=False); b = bev[0] + (bev[1] - bev[0]) * np.clip(.5 + .9 * noise2(np.cos(q) * 1.4 + seed, np.sin(q) * 1.4, 1), 0, 1)
    face = lambda P: h + bow * (1 - ((P - c0) ** 2).sum(1) / ((C - c0) ** 2).sum(1).max()) + rough * .045 * noise2(P[:, 0] * .8 + seed, P[:, 1] * .8, 1) + rough * .018 * noise2(P[:, 0] * 2.6, P[:, 1] * 2.6 + seed, 1)
    rings = [np.c_[np.tile(c0, (n, 1)), 0 * q - .15], np.c_[C, 0 * q - .15]]
    for k in np.linspace(0, 1, 9):
        P = C + N * (b * (1 - math.cos(k * pi / 2)))[:, None]; rings.append(np.c_[P, face(P) - b * (1 - math.sin(k * pi / 2))])
    P0 = C + N * b[:, None]
    for k in np.linspace(.0, 1, 40)[1:]:
        P = P0 + (c0 - P0) * k; rings.append(np.c_[P, face(P)])
    M.grid(np.array(rings), xf, wrap_v=True)


def inlay(M, poly, h=.3, bev=(.04, .22), xf=None, seed=0, rough=1.0, cut=None, res=.022):
    """A mark carved as a plane of its own: h may be a function of place, the edge wanders between crisp and worn, cut() digs channels."""
    P = np.asarray(poly, float); lo, hi = P.min(0) - .1, P.max(0) + .1

    def fn(X, Y):
        d = poly_dist(X, Y, P) * np.where(inside(X, Y, P), 1, -1); H = h(X, Y) if callable(h) else h + 0 * X
        b = bev[0] + (bev[1] - bev[0]) * np.clip(.42 + 1.1 * noise2(X * .55 + seed, Y * .55, 1), 0, 1)
        H = H + rough * (.050 * noise2(X * .7 + seed, Y * .7, 1) + .016 * noise2(X * 2.4, Y * 2.4 + seed, 1))
        z = H - b * (1 - np.sqrt(np.clip(1 - np.clip(1 - d / b, 0, 1) ** 2, 0, 1)))
        if cut is not None: z = z - cut(X, Y)
        return np.where(d > 0, z, np.maximum(H - b + d * 9, -.3))                                    # a little draft, as if lifted from a mould
    M.patch(lo[0], hi[0], lo[1], hi[1], fn, res, -.10, xf)


# ------------------------------------------------------------------ finishing
def edt(occ, h):
    """Distance to the nearest filled cell."""
    n, m = occ.shape; big = 1e6
    g = np.where(occ, 0, big)
    for j in range(1, m): g[:, j] = np.minimum(g[:, j], g[:, j - 1] + 1)
    for j in range(m - 2, -1, -1): g[:, j] = np.minimum(g[:, j], g[:, j + 1] + 1)
    g = g ** 2; i = np.arange(n); D = (i[:, None] - i[None]) ** 2; out = np.empty_like(g, float)
    for j in range(m): out[:, j] = (D + g[None, :, j]).min(1)
    return np.sqrt(out) * h


def near_kind(M, v):
    src, kd = np.vstack(M.v), np.vstack(M.kind); step = max(1, len(src) // 260000); src, kd = src[::step], kd[::step]
    T = KDTree(len(src))
    for i, q in enumerate(src.tolist()): T.insert(q, i)
    T.balance(); sub = max(1, len(v) // 220000)                       # sample, then spread with a coarse hash
    S = v[::sub]; k = np.array([T.find(q)[1] for q in S.tolist()]); return kd, k, sub, src


def settle(lo, hv, hn):
    """The light build borrows the full sculpture's normals, and lies down flat where it meets the wall."""
    me = lo.data; v, _, n0 = read_mesh(me); b = np.empty(len(v), np.int32); me.attributes['body'].data.foreach_get('value', b)
    st = max(1, len(hv) // 500000); hv, hn = hv[::st], hn[::st]; T = KDTree(len(hv)); [T.insert(q, i) for i, q in enumerate(hv.tolist())]; T.balance()
    N = n0.copy(); ids = np.where(b == 1)[0]; near = np.array([[c[1] for c in T.find_n(q, 3)] for q in v[ids].tolist()]); q = hn[near]
    ok = (q * n0[ids][:, None]).sum(-1, keepdims=True) > .3; q = (q * ok).sum(1); l = np.linalg.norm(q, axis=1); N[ids] = np.where((l > .5)[:, None], q / (l[:, None] + 1e-9), n0[ids])
    k = sstep(.0, .06, v[:, 2])[:, None]; N = np.where((b == 1)[:, None], N * k + np.array([0, 0, 1.]) * (1 - k), N); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); cn = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3)
    cn = np.where((b[li] == 1)[:, None], N[li], cn); me.normals_split_custom_set(cn.tolist())


def finish2(name, M, tris, width, height, voxel=.021, paddle=.42, site=.20, skirt=.12, seed=0, out=None, crisp=.16):
    """One clay body. Returns (high, low)."""
    hw, hh = width / 2 + .3, height / 2 + .3
    b = np.array([[x, y, z] for x in (-hw, hw) for y in (-hh, hh) for z in (-.22, 0)])
    Soup.add(M, b, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]); M.kind.append(np.tile([0., 1.], (8, 1)))
    ob = bpy.data.objects.new(name, to_mesh(name, np.vstack(M.v), np.vstack(M.f))); bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; me = evaluated(ob); ob.modifiers.clear(); ob.data = me
    v, e, n = read_mesh(me); deg = np.bincount(e.ravel(), minlength=len(v)).astype(float)
    put = lambda: (me.vertices.foreach_set('co', v.astype(np.float32).ravel()), me.update())
    # what each vertex is made of
    T = KDTree(0); src, kd = np.vstack(M.v)[:-8], np.vstack(M.kind)[:-8]; st = max(1, len(src) // 200000); src, kd = src[::st], kd[::st]
    T = KDTree(len(src)); [T.insert(q, i) for i, q in enumerate(src.tolist())]; T.balance()
    up = v[:, 2] > .012; ids = np.where(up)[0]; kv = np.zeros((len(v), 2)); kv[ids] = kd[[T.find(q)[1] for q in v[ids].tolist()]]
    # creases: some are filled by the thumb, some stay pinched
    soft = np.clip(.5 + 1.1 * noise2(v[:, 0], v[:, 1], .55, 9.0 + seed), .06, 1)
    soft = soft * np.where(up, .42, 1)
    for k in range(6):
        Lp = laplace(v, e, deg); s = (Lp * n).sum(1) / voxel
        v += Lp * (.62 * soft * np.clip(s * 5, 0, 1) + (.30 if k < 1 else .02))[:, None]
        if k % 2 == 1: put(); _, _, n = read_mesh(me)
    # contact: plaster climbs to meet the form in places, and leaves it standing clear in others
    g = .05; gx, gy = int(width / g) + 1, int(height / g) + 1; I = lambda v: (np.clip(((v[:, 0] + width / 2) / g).astype(int), 0, gx - 1), np.clip(((v[:, 1] + height / 2) / g).astype(int), 0, gy - 1))
    ix, iy = I(v); occ = np.zeros((gx, gy), bool); q = v[:, 2] > .13; occ[ix[q], iy[q]] = True
    ml = np.zeros((gx, gy)); np.maximum.at(ml, (ix[q], iy[q]), kv[q, 1]); d = edt(occ, g); w_ = blur(occ.astype(float), 9) + 1e-6; ml = blur(ml, 9) / w_
    X, Y = np.meshgrid(np.arange(gx) * g - width / 2, np.arange(gy) * g - height / 2, indexing='ij')
    ns = noise2(X.ravel(), Y.ravel(), .34, 2.0 + seed).reshape(X.shape); lam = .22 + .5 * np.clip(.5 + noise2(X.ravel(), Y.ravel(), .5, 7.0 + seed).reshape(X.shape), 0, 1)
    H = skirt * np.clip(ml, 0, 1.6) * sstep(-.10, .42, ns) * np.exp(-(d / lam) ** 1.35) * sstep(0, .7, np.minimum(width / 2 - np.abs(X), height / 2 - np.abs(Y))) * np.clip(blur(occ.astype(float), 14) * 5, 0, 1)
    H = blur(H, 4); H = np.maximum(H - .010, 0) ** 1.35 * 1.9; d = blur(d, 3)
    fx, fy = np.clip((v[:, 0] + width / 2) / g, 0, gx - 1.001), np.clip((v[:, 1] + height / 2) / g, 0, gy - 1.001); i0, j0 = fx.astype(int), fy.astype(int); a, c = fx - i0, fy - j0
    lerp = lambda F: F[i0, j0] * (1 - a) * (1 - c) + F[i0 + 1, j0] * a * (1 - c) + F[i0, j0 + 1] * (1 - a) * c + F[i0 + 1, j0 + 1] * a * c
    hs, ds = lerp(H), lerp(d); fr = v[:, 2] > -.1; k = .05
    x = np.clip(.5 + .5 * (hs - v[:, 2]) / k, 0, 1); nz = v[:, 2] * (1 - x) + hs * x + k * x * (1 - x) * sstep(0, .03, hs)
    v[:, 2] = np.where(fr & (n[:, 2] > -.2), np.maximum(nz, v[:, 2]), v[:, 2])
    # a few long spatula drags beside the form, dying out into calm wall
    lowm = fr & (v[:, 2] < .30) & (n[:, 2] > .3); wob = noise2(v[:, 0], v[:, 1], .5, 1.0)
    drag = noise(np.stack([ds * 5 + 3.2 * wob, v[:, 0] * .45, v[:, 1] * .45 + seed], -1), 1.0); gate = sstep(.12, .5, noise2(v[:, 0], v[:, 1], .30, 21.0 + seed)) * np.exp(-(ds / .75) ** 2)
    v[:, 2] += lowm * gate * .035 * np.clip(drag + .1, 0, 1) * sstep(0, .5, np.minimum(width / 2 - np.abs(v[:, 0]), height / 2 - np.abs(v[:, 1])))
    put(); _, _, n = read_mesh(me)
    # clay planes: the surface is pressed flat round scattered touches of the paddle
    rng = np.random.default_rng(abs(int(seed)) + 5); body = np.where((v[:, 2] > .10) & (kv[:, 0] > .05))[0]
    if len(body) and paddle:
        area = len(body) * voxel ** 2; ns_ = int(area / site ** 2 * 1.5); si = rng.choice(body, min(ns_, len(body) // 4), replace=False)
        T = KDTree(len(si)); [T.insert(q, i) for i, q in enumerate(v[si].tolist())]; T.balance()
        f = [T.find_n(q, 5) for q in v[body].tolist()]; ii = np.array([[c_[1] for c_ in q] for q in f]); dd = np.array([[c_[2] for c_ in q] for q in f])
        # smoothed normals of the touches
        ln = n.copy()
        for _ in range(10): ln = ln + laplace(ln, e, deg) * .8
        ln /= np.linalg.norm(ln, axis=1, keepdims=True) + 1e-9; sp, sn = v[si], ln[si]
        dd = np.where((ln[body][:, None] * sn[ii]).sum(-1) > .45, dd, 9.); o_ = np.argsort(dd, 1); ii, dd = np.take_along_axis(ii, o_, 1), np.take_along_axis(dd, o_, 1); i1, i2, d1, d2 = ii[:, 0], ii[:, 1], dd[:, 0], dd[:, 1]; i2 = np.where(d2 > 8, i1, i2)   # never the far side of a petal
        bl = .5 + .5 * sstep(0, .035, d2 - d1)
        off = lambda i: ((sp[i] - v[body]) * sn[i]).sum(1)
        o = np.clip(off(i1) * bl + off(i2) * (1 - bl), -.05, .05); lim = sstep(.45, .8, (ln[body] * sn[i1]).sum(1)) * (d1 < 1)
        v[body] += (ln[body] * (o * lim * paddle * np.clip(kv[body, 0], 0, 1.3))[:, None])
    gr = (.0045 * noise(v, 7.0) + .0030 * noise(v, 17.0)) * np.where(v[:, 2] > .05, 1, .55); v += n * (gr * fr)[:, None]
    put(); strip_back(me)
    hi = ob; hi.name = name + '_high'; hi.data.shade_smooth()
    lo = bpy.data.objects.new(name, hi.data.copy()); bpy.context.scene.collection.objects.link(lo); decimate(lo, tris)
    hv, _, hn = read_mesh(hi.data); at_ = lo.data.attributes.new('body', 'INT', 'POINT'); at_.data.foreach_set('value', np.ones(len(lo.data.vertices), np.int32))
    for o_ in (hi, lo):
        trim(o_.data, width / 2, height / 2)
        if M.crisp.n:
            q_ = bpy.data.objects.new('crisp', to_mesh('crisp', np.vstack(M.crisp.v), np.vstack(M.crisp.f))); bpy.context.scene.collection.objects.link(q_)
            if o_ is lo:
                w_ = q_.modifiers.new('w', 'WELD'); w_.merge_threshold = 1e-5; d_ = q_.modifiers.new('d', 'DECIMATE'); d_.ratio = crisp; d_.use_collapse_triangulate = True
            me_ = evaluated(q_); bm = __import__('bmesh').new(); bm.from_mesh(o_.data); bm.from_mesh(me_); __import__('bmesh').ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(o_.data); bm.free(); bpy.data.objects.remove(q_); o_.data.shade_smooth()
        if M._fine is not None: join_fine(o_, M._fine)
        else: o_.data.shade_smooth()
        bm = __import__('bmesh').new(); bm.from_mesh(o_.data)
        for q in bm.verts:
            if q.co.z < .006: q.co.z = 0
        __import__('bmesh').ops.delete(bm, geom=[f for f in bm.faces if all(q.co.z == 0 for q in f.verts)], context='FACES'); bm.to_mesh(o_.data); bm.free(); o_.data.update()
    settle(lo, hv, hn)
    return hi, lo


# ------------------------------------------------------------------ water plants
def folds(rng, n, lo=-1.5, hi=1.5):
    """Radial folds that sit unevenly and differ in width and depth."""
    p = np.sort(rng.uniform(lo, hi, n)) * .55 + np.linspace(lo, hi, n) * .45
    return [(q, rng.uniform(.07, .20), rng.uniform(.4, 1.0), rng.uniform(.10, .45), rng.uniform(-.25, .25)) for q in p]


def pad2(M, c, R, ang=0, squash=.52, seed=0, lift=.30, z=.05):
    """A pad on the water: one side curls up, another is already under. The folds widen, narrow and give out."""
    rng = np.random.default_rng(abs(int(seed))); r = np.linspace(.03, 1, 46)[:, None]; gap = rng.uniform(.10, .26); a = np.linspace(gap, 2 * pi - gap, 220)[None]
    ex = rng.uniform(.86, 1.14, 3); rim = 1 + .07 * np.sin(2 * a + seed) + .045 * np.sin(3 * a + 2.1 * seed) + .06 * noise2(np.cos(a) * 1.8 + seed, np.sin(a) * 1.8, 1)
    rim = rim - .16 * np.exp(-((a - gap) / .16) ** 2) * ex[0] - .10 * np.exp(-((2 * pi - gap - a) / .2) ** 2)
    x, y = R * r * rim * np.cos(a), R * r * rim * np.sin(a)
    up = np.clip(noise2(np.cos(a) * .9 + 3.1 * seed, np.sin(a) * .9, 1) * 1.6 + .25, -.35, 1)
    h = lift * R * r ** 3.2 * up + .10 * R * np.sin(pi * r) * .3
    for q, w, k, r0, tw in folds(rng, 9, .3, 2 * pi - .3):
        g = GR(a - q - tw * r); e = sstep(r0 * .4, r0 + .2, r) * (1 - .55 * sstep(.75, 1, r))
        h = h + R * .060 * k * e * (-np.exp(-(g / (w * (.6 + .7 * r))) ** 2) + .55 * np.exp(-((g - 2.0 * w) / (1.5 * w)) ** 2))
    h = h + .035 * R * noise2(x * 1.6 / R + seed, y * 1.6 / R, 1) + .05 * R * np.exp(-((r - .965) / .035) ** 2) * np.clip(up, 0, 1)
    t = math.radians(ang); X, Y = x * math.cos(t) - y * math.sin(t), (x * math.sin(t) + y * math.cos(t)) * squash
    f0 = M.facet, M.melt; M.facet, M.melt = .5, .5
    M.shell(np.stack([c[0] + X, c[1] + Y + .55 * np.clip(h, 0, 9), z + h], -1), .10); M.facet, M.melt = f0


def cup2(M, p, R=1.4, ang=90, z=.30, seed=0, depth=.75):
    """A lotus leaf standing out of the water, seen across its rim: pleated back wall, heavy front lip rolling towards us."""
    rng = np.random.default_rng(abs(int(seed))); a = np.linspace(-1.62, 1.62, 170)[None]; r = np.linspace(.03, 1, 56)[:, None]; fs = folds(rng, 8, -1.35, 1.35)
    pl = np.zeros((56, 170))
    for q, w, k, r0, tw in fs: pl += k * sstep(r0 * .5, r0 + .3, r) * np.exp(-((a - q - tw * r) / (w * (.55 + .8 * r))) ** 2)
    fr = 1 + .10 * noise2(a * 1.6 + seed, 0 * a, 1) - .10 * pl * r ** 3 + .03 * np.sin(9 * a + seed) * r ** 4
    t = math.radians(ang - 90); rot = lambda X, Y: (p[0] + X * math.cos(t) - Y * math.sin(t), p[1] + X * math.sin(t) + Y * math.cos(t))
    X, Y = R * 1.08 * r * fr * np.sin(a), R * depth * r * fr * np.cos(a)
    Z = z + .16 * R * r - .13 * R * pl * (.35 + .65 * r) + .10 * R * sstep(.86, 1, r) * (.4 + noise2(a * 2.2, 0 * a + seed, 1)) + .05 * R * noise2(X * 1.3, Y * 1.3 + seed, 1)
    f0 = M.facet, M.melt; M.facet, M.melt = 1.0, .6
    M.shell(np.stack([*rot(X, Y), Z], -1), .11)
    u = np.linspace(-1, 1, 150)[:, None]; v = np.linspace(-1, 1, 40)[None]; k = seed * 1.3                      # the near side: a sagging, lumpy roll
    w = R * (.40 + .10 * noise2(u * 1.7 + k, 0 * u, 1)) * (1 - np.abs(u) ** 2.4) ** .7 + .03
    top = .05 * R * noise2(u * 2.4, 0 * u + k, 1) * (1 - u ** 2) + .10 * R * u ** 2
    X, Y = R * 1.06 * u * np.ones_like(v), top - w * (v + 1) * .52
    lump = sum(kk * np.exp(-((u - q / 1.5 - .12 * v) / (ww * 1.1)) ** 2) for q, ww, kk, _, _ in fs)
    Z = z + .02 * R + R * .40 * np.cos((v + .10) * 1.42) * (1 - np.abs(u) ** 2.2) ** .6 - .075 * R * lump * (.5 + .5 * v) - .05 * R * lump * (1 - v ** 2)
    M.shell(np.stack([*rot(X, Y), Z], -1), .12); M.facet, M.melt = f0


def petal3(M, p, ang, L, w, belly=.35, lean=.25, bend=0.0, seed=0, z=.2, point=.16):
    """A lotus petal: boat shaped, ribbed along its length, the tip pinched to a point that wanders off axis."""
    rng = np.random.default_rng(abs(int(seed))); u, v = np.linspace(0, 1, 60), np.linspace(-1, 1, 37); U, V = np.meshgrid(u, v, indexing='ij'); A = np.abs(V)
    a = math.radians(ang) + bend * u + rng.normal(0, .10) * u ** 2; ds = L / 59
    cx, cy = p[0] + np.r_[0, np.cumsum(np.cos(a[:-1]))] * ds, p[1] + np.r_[0, np.cumsum(np.sin(a[:-1]))] * ds
    wd = w * (np.sin(pi * np.clip(u * .90 + .07, 0, 1) ** 1.15) ** .80 * (1 - sstep(.80, 1, u) * (1 - point)))[:, None] * np.where(V < 0, rng.uniform(.86, 1.1), rng.uniform(.86, 1.1))
    s = wd * V * (1 + .03 * noise2(U * 5, np.sign(V) + seed, 1))
    Z = lean * L * np.sin(pi * U * .80) + belly * w * (1 - A ** 2.2) * np.sin(pi * U ** .75) ** .6 - .05 * w * np.exp(-(V / .07) ** 2) * sstep(.1, .5, U) + .050 * w * np.sin(V * 10 + 1.5 * noise2(U * 2, V + seed, 1)) * np.sin(pi * U) + .16 * w * np.exp(-((A - .95) / .08) ** 2) * noise2(U * 3 + seed, np.sign(V), 1) + .22 * w * sstep(.86, 1, U)
    M.shell(np.stack([cx[:, None] - np.sin(a)[:, None] * s, cy[:, None] + np.cos(a)[:, None] * s, z + Z], -1), .11 * (1.15 - .4 * A ** 2))


def lotus2(M, c, R=1.5, ang=90, z=.25, seed=0, open_=.6):
    """open_ 0 is a tight flower, 1 is nearly spent. Petals are placed by hand-like unevenness, not by a compass."""
    rng = np.random.default_rng(abs(int(seed))); f0 = M.facet, M.melt; M.facet, M.melt = .45, .35; o_ = .55 + .75 * open_
    plan = [(-34, 1.00, .25, -.22, .04, .00), (6, 1.06, .26, -.25, .02, .00), (37, .97, .24, -.20, .05, .00), (-62, .95, .21, .16, .13, .08), (58, .90, .22, .20, .12, .08),
            (-17, .95, .27, .30, .18, .17), (24, .90, .26, .32, .20, .19), (-92, .80, .17, .34, .15, .14), (88, .84, .16, .30, .16, .13), (2, .78, .30, .52, .28, .33), (-47, .64, .20, .46, .24, .30), (118, .52, .13, .34, .10, .12)]
    if rng.random() < .5: plan = [(-q[0],) + q[1:] for q in plan]
    for i, (o, L, w, b, l, k) in enumerate(plan):
        if rng.random() < .10 and i not in (1, 9): continue
        o = o * o_ + rng.uniform(-7, 7); petal3(M, (c[0] - .10 * R * math.sin(math.radians(o)) * math.sin(math.radians(ang)) * -1, c[1], z), ang - o, L * R * rng.uniform(.90, 1.06), w * R * rng.uniform(.9, 1.1), b, l, -.50 * np.sign(-o) * min(1, abs(o) / 80) * o_, seed * 13 + i, z + k * R * .75)
    M.ball((c[0], c[1] - .02 * R, z + .12 * R), (.17 * R, .13 * R, .17 * R), None, lambda D: .1 * noise(D, 3), 24); M.facet, M.melt = f0


def stalk(M, pts, r0=.10, r1=.075, seed=0):
    C = spline([q if len(q) == 3 else (*q, .2) for q in pts], 110); s = np.linspace(0, 1, 110)
    M.tube(C, np.interp(s, [0, 1], [r0, r1]) * (1 + .14 * noise2(s * 6, 0 * s + seed, 1)) + .05 * np.exp(-((1 - s) / .035) ** 2) * r1 * 6, seg=20, disp=lambda t, a: r0 * (.10 * np.cos(2 * a + 5 * t + seed) + .07 * noise2(t * 14, a * 2 + seed, 1)), flat=.9)


def bud2(M, p, ang, L=1.0, z=.25, seed=0):
    f0 = M.facet; M.facet = .4
    for o, w, b, k in ((-10, .23, .2, 0), (12, .24, .25, .05), (0, .27, .62, .12), (-24, .12, .3, .16), (22, .11, .3, .15)): petal3(M, (p[0], p[1], z), ang + o, L * (1 if w > .2 else .55), w * L, b, .10, -.030 * o, seed + int(o), z + k * L, .10)
    M.facet = f0


def water(M, x0, x1, y, w=.16, h=.10, seed=0, bow=.10):
    """One stroke of water: starts from nothing, leans on its upper lip, dies away."""
    q = np.linspace(-1, 1, 160); X = (x0 + x1) / 2 + (x1 - x0) / 2 * q; Y = y + bow * np.sin(q * 2.1 + seed) + .07 * noise2(X * .9, 0 * X + seed, 1); e = np.clip(1 - q ** 2, 0, 1) ** .75 * (.65 + .5 * noise2(X * .7, 0 * X + seed + 9, 1))
    v = np.linspace(-1, 1, 15)[None]; pr = (1 - v ** 2) * (.45 + .55 * sstep(-.6, .75, v)) * sstep(1, .8, v) ** .5
    f0 = M.facet, M.melt; M.facet, M.melt = .3, .8
    Z = h * np.clip(e, 0, 1.2)[:, None] * pr * 1.6; S1 = np.stack([X[:, None] * np.ones_like(v), Y[:, None] + w * np.clip(e, .05, 2)[:, None] * v, Z - .03], -1)
    M.shell(S1, .09); M.facet, M.melt = f0
