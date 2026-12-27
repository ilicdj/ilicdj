"""Version 7, a quieter composition. Only what changed since version 6; everything else is still made by the scripts of sculpt/v6.

    guitar7   the same Stratocaster, but only its neck and head. It enters from the left edge of the wall.
    still7    the same ledge, hat, plants and glasses. The glasses are smaller and stand further left. New: two frogs with a
              citrus fruit, and a forehead protector on the branch, held by a kunai.
    git7      the same bough and logo. A rabbit rests where a bird was landing.

Lengths are author units of each scene, see PLACE7 in layout7.py for how they lie on the wall."""
import os, sys
sys.dont_write_bytecode = True
V6 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'v6', 'scripts')); sys.path.insert(0, V6)
import play3, scenes, still, still6
from still6 import *
from scenes3 import leaves3, fruit

RAD = math.radians


# ------------------------------------------------------------------ a relief laid down form by form
def smax(a, b, k):
    """The higher of two surfaces, with clay pressed into the seam between them."""
    h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)


def mark(M, key, P):
    """Remembers an outline that once carried colour, for the job `pigment` of craft.py. Later outlines lie on earlier ones."""
    M.marks = getattr(M, 'marks', []) + [(key, np.asarray(P, float)[:, :2].round(3).tolist())]


def band_of(P, r, n=40):
    """Outline of a strip along P with half widths r."""
    C = spline(np.c_[np.asarray(P, float)[:, :2], np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r)], n); T = np.gradient(C[:, :2], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.c_[-T[:, 1], T[:, 0]]; return np.vstack([C[:, :2] + N * C[:, 2:], (C[:, :2] - N * C[:, 2:])[::-1]])


class Relief:
    """Heights over a plane. Every form is an egg or a limb and is laid over what is already there."""

    def __init__(s, x, y): s.x, s.y, s.h, s.out = x, y, np.full(np.broadcast(x, y).shape, -400.), np.full(np.broadcast(x, y).shape, 1e9)

    def lay(s, f, k=10., groove=0., width=5.):
        """k: how softly the form grows out of its neighbours. groove: a line drawn around it with the tool."""
        d, z = f; s.out = np.minimum(s.out, d)                                          # the outline is where the last form ends, not where its flank meets the wall
        if groove: s.h = s.h - groove * np.exp(-(np.clip(d, 0, None) / width) ** 2) * (d > -width) * (s.h > -100)
        s.h = smax(z, s.h, k); return s

    def done(s, soft=3.): """Heights, rounded towards the outline, and what belongs to the figure at all."""; return s.h, s.out < soft

    def egg(s, cx, cy, a, b, z, dz, turn=0., p=2.):
        c, t = math.cos(RAD(turn)), math.sin(RAD(turn)); u, v = (s.x - cx) * c + (s.y - cy) * t, -(s.x - cx) * t + (s.y - cy) * c; q = (np.abs(u / a) ** p + np.abs(v / b) ** p) ** (1 / p); d = (q - 1) * min(a, b)
        return d, z + np.where(q < 1, dz * np.sqrt(np.clip(1 - q * q, 0, 1)), -5. * d)

    def limb(s, P, r, z, dz=1.):
        """Through the points P with radii r and heights z of its middle."""
        P = spline(np.c_[np.asarray(P, float), np.asarray(r, float), np.asarray(z, float)], 46); best = np.full(s.h.shape, 1e9); rr, zz = np.zeros(s.h.shape), np.zeros(s.h.shape)
        for a, b in zip(P[:-1], P[1:]):
            e = b[:2] - a[:2]; t = np.clip(((s.x - a[0]) * e[0] + (s.y - a[1]) * e[1]) / (e @ e + 1e-9), 0, 1); R = a[2] + (b[2] - a[2]) * t; d = np.hypot(s.x - a[0] - t * e[0], s.y - a[1] - t * e[1]) - R; m = d < best; best = np.where(m, d, best); rr = np.where(m, R, rr); zz = np.where(m, a[3] + (b[3] - a[3]) * t, zz)
        q = np.clip(1 + best / rr, 0, 1); return best, zz + np.where(best < 0, dz * rr * np.sqrt(1 - q * q), -5. * best)

    def at(s, x, y): i = np.argmin((s.x - x) ** 2 + (s.y - y) ** 2); return float(s.h.ravel()[i])

    def line(s, P, w, deep, n=60):
        """A line drawn into the clay. It begins and ends softly."""
        P = spline(np.asarray(P, float), n); d = np.full(s.h.shape, 1e9); q = np.zeros(s.h.shape)
        for i, (a, b) in enumerate(zip(P[:-1], P[1:])): e = b - a; t = np.clip(((s.x - a[0]) * e[0] + (s.y - a[1]) * e[1]) / (e @ e + 1e-9), 0, 1); k = np.hypot(s.x - a[0] - t * e[0], s.y - a[1] - t * e[1]); m = k < d; d = np.where(m, k, d); q = np.where(m, (i + t) / (len(P) - 1), q)
        s.h = s.h - deep * np.exp(-(d / w) ** 2) * (.35 + .65 * np.clip(np.sin(pi * q) * 2.2, 0, 1)); return s

    def dot(s, x, y, a, b, deep): s.h = s.h - deep * np.exp(-(((s.x - x) / a) ** 2 + ((s.y - y) / b) ** 2) ** 1.4); return s


# ------------------------------------------------------------------ the forehead protector
def ribbon7(M, P, w, pleat, n=120, m=41, thick=.055, seed=0, ends=(0, 0), nf=2.4):
    """A strip of cloth along P (x, y, z) with half width w. pleat: how much it is gathered. ends: how ragged."""
    C = spline(np.asarray(P, float), n); t = np.linspace(0, 1, n); f = lambda a: np.interp(t, np.linspace(0, 1, len(a)), a); W, G = f(w), f(pleat); T = np.gradient(C[:, :2], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.c_[-T[:, 1], T[:, 0]]; v = np.linspace(-1, 1, m)[None]; tt = t[:, None]
    fold = G[:, None] * (np.sin(nf * pi * v + 1.2 * np.sin(3 * tt + seed) + seed) * .75 + .45 * np.sin(nf * 2.1 * pi * v + 2.6 * tt + 2 * seed)); sag = .025 * noise2(tt * 5 + seed, v * 1.3, 1); hem = .020 * np.exp(-((np.abs(v) - .90) / .07) ** 2)
    k = 1 + .05 * noise2(tt * 6, np.sign(v) * 2 + seed, 1); S = np.stack([C[:, :1] + N[:, :1] * W[:, None] * v * k, C[:, 1:2] + N[:, 1:] * W[:, None] * v * k, C[:, 2:] + fold + sag + hem - .05 * v ** 2], -1)
    for i, r in ((0, ends[0]), (-1, ends[1])):
        if r: e = r * (.6 * np.sin(v[0] * 2.4 + seed) + .22 * np.sin(v[0] * 9 + 1)); S[i, :, :2] += T[i][None] * e[:, None] * (1 if i else -1)
    M.shell(S, thick); mark(M, 'cloth', np.vstack([S[::6, 0], S[-1:, 0], S[-1:, -1], S[::-6, -1]])); return C


def leaf_mark(k=1.):
    """The Hidden Leaf: a spiral that opens into a pointed leaf, and the small triangle at its foot. Lines in units of the spiral's radius."""
    a = np.linspace(0, 3.55 * pi, 150); r = .10 + .90 * (a / a[-1]) ** .92; o = RAD(28) - a[-1]; sp = np.stack([r * np.cos(a + o), r * np.sin(a + o)], -1)                        # turns outwards against the clock and arrives at the upper right
    tip = np.array([1.62, .98]); back = spline(np.array([tip, (1.36, .28), (1.02, -.36), (.52, -.86), (-.08, -1.06), (-.62, -.92)]), 60); out = spline(np.array([sp[-1] * [.72, 1.55], (1.18, .93), tip]), 20)
    top = spline(np.array([(-1.00, .06), (-.78, .62), (-.25, .98), (.34, 1.02), (.92, .94), tip]), 60)
    tri = np.array([(-.86, -.52), (-1.50, -1.02), (-.56, -.96)]); return [sp * k, back * k, top * k, np.vstack([tri, tri[:1]]) * k]


def protector(M, C, r, x=5.42):
    """One corner of the cloth, gathered to a point, and one blade through it into the lower edge of the bough. Nothing else touches the wood: without the kunai the whole thing would fall."""
    k = int(np.argmin(np.abs(C[:, 0] - x) + 9 * (C[:, 1] < 3))); f0 = M.facet, M.melt; M.as_(.05, .10); pin = np.array([C[k, 0], C[k, 1] - .60 * r[k], C[k, 2] + .80 * r[k]]); px, py, an = pin[0] - .10, pin[1] - 1.78, -9.; X = trs(px, py, .40, rx=-6, ry=5, rz=an); c, s = math.cos(RAD(an)), math.sin(RAD(an)); loc = lambda u, v: np.array([px + u * c - v * s, py + u * s + v * c])
    # the drape: taut at the pin, folds run out from there and are pulled down by the plate
    n, m = 150, 91; t = np.linspace(0, 1, n)[:, None]; v = np.linspace(-1, 1, m)[None]; W = np.interp(t, [0, .07, .16, .30, .46, .62, .76, .90, 1], [.050, .060, .115, .235, .420, .620, .765, .815, .800]); W = W * (1 + .035 * np.sign(v) * np.sin(3.1 * t + .6)); foot = loc(0, -.46); mid = np.stack([pin[0] + (foot[0] - pin[0]) * t ** 1.3, pin[1] + .075 + (foot[1] - pin[1] - .075) * t], -1)
    lean = np.interp(t, [0, .45, .8, 1], [0, .35, 1, 1]) * RAD(an); x_, y_ = W * v * np.cos(lean), W * v * np.sin(lean) - .060 * np.sin(pi * t) * v ** 2 + .035 * t ** 6 * np.sin(4 * v + 1); q = v + .10 * np.sin(2.4 * t + 1.1) * (1 - v ** 2); flat = np.interp(t, [0, .10, .45, .68, .80, .93, 1], [.6, 1, 1, .55, .12, .25, .8])
    fold = flat * (.055 * np.cos(q * 8.6 + .5) + .032 * np.cos(q * 15.2 + 2.0) * sstep(.12, .5, t)) * np.interp(t, [0, .10, .30, 1], [.35, .55, 1, 1]); z = np.interp(t, [0, .06, .14, .30, .70, 1], [pin[2] - .01, pin[2] + .02, pin[2] - .06, .46, .37, .36]) + fold - .05 * v ** 2 * t
    G = np.stack([mid[..., 0] + x_, mid[..., 1] + y_, z], -1); M.shell(G, .050); mark(M, 'cloth', np.vstack([G[::6, 0], G[-1:, 0], G[-1, ::9], G[::-6, -1]]))
    # the two ends that were once tied at the back of a head
    e0, e1 = loc(-.76, -.02), loc(.76, -.06); ribbon7(M, [(*e0, .34), (e0[0] - .16, e0[1] - .20, .37), (e0[0] - .20, e0[1] - .62, .33), (e0[0] - .10, e0[1] - 1.12, .28)], (.13, .15, .16, .17), (.008, .018, .022, .014), 90, 25, seed=2, ends=(0, .07), nf=1.4); ribbon7(M, [(*e1, .34), (e1[0] + .13, e1[1] - .16, .38), (e1[0] + .15, e1[1] - .46, .34), (e1[0] + .08, e1[1] - .78, .29)], (.13, .15, .15, .16), (.008, .018, .020, .012), 80, 25, seed=5, ends=(0, .06), nf=1.4)
    # the plate: one gently bent sheet, rounded ends, three rivets on either side, the mark cut deep
    w, h, R_ = .74, .305, .11; emblem = [np.asarray(q) * .186 for q in leaf_mark()]
    def plate(U, V):
        qx, qy = np.abs(U) - (w - R_), np.abs(V) - (h - R_); d = -(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - R_); z = .115 - .10 * (U / w) ** 2 + .010 * noise2(U * 3, V * 3, 1); b = .035; z = z - b * (1 - np.sqrt(np.clip(1 - np.clip(1 - d / b, 0, 1) ** 2, 0, 1))); z = z - .012 * np.exp(-((d - .060) / .012) ** 2) * (np.abs(U) < .60); g = np.full(U.shape, 9.)
        for q in emblem: g = np.minimum(g, poly_dist(U.ravel(), V.ravel(), q, closed=False).reshape(U.shape))
        z = z - .062 * np.exp(-(g / .0205) ** 2.4) + .008 * np.exp(-((g - .042) / .015) ** 2)
        for sx in (-1, 1):
            for v in (-.18, 0, .18): e = np.hypot(U - sx * .625, V - v); z = np.maximum(z - .016 * np.exp(-((e - .052) / .012) ** 2), np.where(e < .044, z + .040 * np.sqrt(np.clip(1 - (e / .046) ** 2, 0, 1)), -9))
        return np.where(d > 0, z, -.3)
    a, b = np.arange(-w - .02, w + .02, .0095), np.arange(-h - .02, h + .02, .0095); U, V = np.meshgrid(a, b, indexing='ij'); Z = plate(U, V); on_ = Z > -.2
    M.crisp.patch(a[0], a[-1] - .004, b[0], b[-1] - .004, lambda q, o: np.where(on_[:q.shape[0], :q.shape[1]], Z[:q.shape[0], :q.shape[1]], -.05), .0095, -.06, X); mark(M, 'bare', [loc(i * w, j * h) for i, j in ((-1, -.72), (-.9, -1), (.9, -1), (1, -.72), (1, .72), (.9, 1), (-.9, 1), (-1, .72))])
    kunai(M, pin + [0, .0, .075], 122, 3); M.facet, M.melt = f0


def kunai(M, p, an, lift, k=1.):
    """p: where the blade goes in. an: direction from there to the ring, in the plane of the wall. lift: how far the handle stands off the wall."""
    a, b = RAD(an), RAD(lift); D = np.array([math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)]); S = np.array([-math.sin(a), math.cos(a), 0.]); N = np.cross(D, S); N = N if N[2] > 0 else -N; P = lambda t, s, n: p + k * (np.multiply.outer(t, D) + np.multiply.outer(s, S) + np.multiply.outer(n, N))
    # four faces that meet in a ridge; the point is inside the branch
    t = np.linspace(-.30, .66, 40); w = np.interp(t, [-.30, -.12, .34, .50, .60, .66], [.012, .060, .182, .150, .056, .034]); q = np.array([(1, 0), (.5, .5), (0, 1), (-.5, .5), (-1, 0), (-.5, -.5), (0, -1), (.5, -.5)], float); G = np.stack([P(t, w * u, (.036 + .30 * w) * v) for u, v in q], 1); M.grid(np.concatenate([G[:1].mean(1, keepdims=True).repeat(8, 1), G, G[-1:].mean(1, keepdims=True).repeat(8, 1)], 0), wrap_v=True)
    mark(M, 'bare', band_of([P(-.0, 0., 0.), P(.34, 0., 0.), P(.60, 0., 0.), P(1.12, 0., 0.)], (.06, .18, .06, .05)))
    def rest(C, r, ring=False):
        """The clay it lies on, straight down to the wall: leaning so that it stays hidden behind blade and handle where the page usually stands."""
        T = (np.roll(C, -1, 0) - np.roll(C, 1, 0)) if ring else np.gradient(C, axis=0); n = np.stack([-T[:, 1], T[:, 0], 0 * T[:, 0]], -1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; r = np.broadcast_to(r, len(C))[:, None]; lo = C * [1, 1, 0] + C[:, 2:] * C[:, :1] * [1 / 55, 0, 0] + C[:, 2:] * C[:, 1:2] * [0, 1 / 55, 0] - [0, 0, .10]; G = np.stack([C - n * r, C + n * r, lo + n * r, lo - n * r], 1)
        if not ring: G = np.concatenate([G[:1].mean(1, keepdims=True).repeat(4, 1), G, G[-1:].mean(1, keepdims=True).repeat(4, 1)], 0)
        M.grid(G, wrap_u=ring, wrap_v=True)
    # a handle wound with cord, and the ring
    t = np.linspace(.62, 1.10, 90); M.tube(P(t, 0 * t, 0 * t), k * (.036 + .010 * np.abs(np.sin((t - .62) * 2 * pi / .105)) ** .7), seg=18); M.tube(P(np.array([.60, .66]), np.zeros(2), np.zeros(2)), k * .058, seg=16)
    o = np.linspace(0, 2 * pi, 40, endpoint=False); ring = P(1.265 + .150 * np.cos(o), .150 * np.sin(o), 0 * o); M.tube(ring, k * .033, seg=12, closed=True); rest(ring, .024, True); c0 = ring.mean(0); q = np.linspace(0, 2 * pi, 28, endpoint=False); lid = lambda r, z: np.stack([c0[0] + k * r * np.cos(q), c0[1] + k * r * np.sin(q), np.full(28, z)], -1); M.grid(np.stack([lid(.001, -.1), lid(.150, -.1), lid(.150, c0[2] - .13), lid(.001, c0[2] - .13)]), wrap_v=True); t = np.linspace(.02, 1.12, 60); rest(P(t, 0 * t, 0 * t), np.interp(t, [.02, .34, .50, .60, .66, 1.12], [.10, .155, .125, .044, .026, .026]))


# ------------------------------------------------------------------ the bench under the bough
import frogs7, glass7
from birds5 import Frame, bird5, fan
from layout7 import GLASS, PLANE, SIGN
EDGE = lambda x: (sstep(-9.6, -7.1, x) * sstep(9.6, 4.4, x)) ** 1.15                   # how far the bench has come out of the wall, along its length


def bough(M):
    """One piece of wood: it grows out of the wall at the lower right, arches over the hat, and runs on to the left above the whole bench. Kunai, sign and birds are all on this one line."""
    W = Wood(M, 7); C, r = W.limb([(9.25, -6.35, -.30), (8.95, -5.2, .18), (9.15, -3.5, .28), (8.92, -1.5, .32), (9.10, .5, .34), (8.72, 2.4, .36), (7.65, 3.95, .34), (6.05, 4.72, .28), (4.25, 4.82, .28), (2.45, 4.28, .32), (.85, 3.48, .36), (-.95, 3.05, .40), (-2.95, 2.98, .38), (-4.75, 2.92, .34), (-6.25, 2.38, .30), (-7.55, 1.82, .24), (-8.75, 1.62, .18), (-9.75, 1.86, .10)], [.50, .45, .41, .38, .36, .34, .325, .31, .295, .28, .265, .25, .235, .215, .185, .15, .105, .045], 1, twist=.45, planes=.85, knots=((.16, 60, .9), (.31, 150, .8), (.46, 95, 1.0), (.60, 60, .8), (.72, 110, .9)))
    f = lambda x: float(np.argmin(np.abs(C[:, 0] - x) + 9 * (C[:, 1] < 1.2)) / (len(C) - 1)); g = lambda y: float(np.argmin(np.abs(C[:, 1] - y) + 9 * (C[:, 0] < 8)) / (len(C) - 1))
    ends = []
    for t, sd, L, turn, curl, z, rel, sd_, n, k, sk in ((g(-1.3), 1, 1.15, .5, -.5, .22, .34, 3, 1, 1.05, 0), (g(1.4), -1, 1.10, .6, -.4, .30, .36, 4, 1, 1.05, 0), (f(7.15), -1, 1.30, .35, .25, .26, .60, 5, 1, 1.0, 0), (f(3.3), 1, 1.05, .7, -.6, .30, .46, 6, 1, .85, 0), (f(-.35), 1, .95, .7, -.5, .26, .36, 7, 1, .80, 0), (f(-5.35), 1, 1.65, .6, -.7, .24, .52, 8, 2, .90, 0), (f(-7.2), -1, .75, .5, .3, .14, .50, 9, 1, .70, 1)):
        c_, r_ = W.twig(C, r, t, sd, L, turn, curl, z, rel, sd_); ends.append((c_, r_, n, k, sk))
    W.limb([(-4.55, 2.88, .34), (-5.35, 3.06, .34), (-6.15, 2.98, .30), (-6.80, 2.96, .22), (-7.25, 2.80, .12)], [.17, .145, .11, .075, .035], 12, True); W.limb([(4.35, 4.80, .28), (3.75, 5.12, .28), (3.30, 5.55, .26), (3.12, 5.95, .20)], [.20, .15, .105, .05], 13, True); W.done(1.7); M.as_(0, .8)
    leaves3(M, (3.12, 5.92), 108, .62, 95, .20); leaves3(M, (-7.22, 2.81), 190, .46, 96, .14)
    for i, (c_, r_, n, k, sk) in enumerate(ends):
        p, h, _ = at(c_, r_, 1.); leaves3(M, p[:2], h, k, 40 + i * 7, max(p[2], .16), bool(sk))
        if n > 1: p, h, q = at(c_, r_, .52); e = RAD(h + (58 if i % 2 else -58)); p1 = (p[0] + .42 * math.cos(e), p[1] + .42 * math.sin(e), p[2] + .04); M.tube(np.array([p, [(p[0] + p1[0]) / 2, (p[1] + p1[1]) / 2, p[2] + .05], p1]), np.linspace(.042, .030, 3), seg=10); leaves3(M, p1[:2], math.degrees(e), k * .72, 60 + i, p1[2])
    p, h, _ = at(C, r, f(-9.70)); leaves3(M, p[:2], h - 8, .62, 91, .16)
    # what already grew on the right: two berries and an open flower
    for x, k, sd, dx in ((7.55, .38, 3, -.42), (8.25, .30, 6, -.30)): p, h, q = at(C, r, f(x)); e = (p[0] + dx, p[1] - q - .62, .34); M.tube(spline(np.array([(p[0], p[1] - .5 * q, p[2]), (p[0] + .6 * dx, p[1] - q - .12, .40), e]), 24), np.linspace(.038, .030, 24), seg=10); fruit(M, e, k, sd)
    p, h, q = at(C, r, g(2.05)); bloom(M, (p[0] - .30, p[1] + .05, p[2] + .24), .46, 4, (10, -14)); M.as_(); return C, r


def cord(M, C, r, e, R=.046):
    """From a corner of the sign up to the bough and once round it."""
    k = int(np.argmin(np.abs(C[:, 0] - e[0]) + 9 * (C[:, 1] < 1.2))); q, a = C[k], r[k]; P = spline(np.array([e, (e[0] + .01, (e[1] + q[1] - a) / 2, .5 * (e[2] + q[2] + a) + .02), (q[0], q[1] - a * .98, q[2] + a * .50), (q[0] + .03, q[1] + .1 * a, q[2] + a * 1.02), (q[0] + .06, q[1] + a * .95, q[2] + a * .20), (q[0] + .06, q[1] + a * .80, q[2] - a * .3)]), 110); M.as_(0, .2); M.tube(P, R, seg=12, disp=lambda t, u: .28 * R * np.sin(t * 170 + 2 * u))
    P = P + [.085, 0, 0]; M.tube(P[52:], R, seg=12, disp=lambda t, u: .28 * R * np.sin(t * 90 + 2 * u)); M.ball((e[0], e[1] - .02, e[2] + .01), (.092, .105, .075), None, lambda D: .1 * noise(D, 4), 18); M.as_()


def birds(M, C, r):
    """Two that have nothing to do with each other: one looks out over the wall, the other has just let go of the wood."""
    top = lambda x: (lambda k: (C[k, 0], C[k, 1] + r[k] * .80))(int(np.argmin(np.abs(C[:, 0] - x) + 9 * (C[:, 1] < 1.2))))
    bird5(M, top(-8.55), .60, -1, 4, .10, 61, [(-1.05, .40, .07), (-.86, .54, .17), (-.56, .76, .32), (-.16, 1.04, .45), (.16, 1.34, .47), (.34, 1.62, .39), (.42, 1.86, .33)], (.22, 1.24, .44), (.60, 2.02), 1.02, 12, 12, (.38, .85, 0), 'open', 0, (212, 1.50, 13, 6, .115), dict(at=(.20, 1.50), turn=16, k=.86), (-.18, .10), .42, .7, .8)
    p, s = (1.30, 4.22), .50; F = Frame(p, s, 1, 30, .16)
    fan(M, F, [(.30, 1.50, .12), (.66, 2.02, .08), (.88, 2.42, .04), (.96, 2.76, .0)], (150, 62), (.92, 1.38), 14, .125, .06, 14, slot=.12, outer=-1)                                        # far wing: high and forward
    bird5(M, p, s, 1, 30, .16, 63, [(-1.02, .40, .07), (-.84, .54, .17), (-.54, .76, .31), (-.16, 1.02, .44), (.18, 1.30, .46), (.44, 1.56, .38), (.60, 1.78, .32)], (.22, 1.20, .43), (.82, 1.96), .98, -10, 6, (.40, .9, 6), 'open', 0, (206, 1.45, 34, 7, .125), None, (-.30, -.08), .30, .8, .7)
    fan(M, F, [(.10, 1.46, .42), (-.38, 1.80, .52), (-1.02, 1.86, .48), (-1.48, 1.74, .42)], (262, 168), (.95, 1.95), 16, .130, .34, 19, slot=.14, bow=-.02, outer=1)                                 # near wing: sweeping back


def still7(M):
    y0 = -3.0
    # the ledge of version 6. Its left end stays as deep as its middle a little longer
    pr = spline(np.array([(0, -.10), (0, .02), (-.35, .26), (-.90, .66), (-1.28, .90), (-1.40, .925), (-1.49, .87), (-1.51, .76), (-1.53, .66), (-1.60, .60), (-1.85, .585), (-2.02, .56), (-2.08, .46), (-2.09, .20), (-2.09, -.15)]), 90); X = np.linspace(-9.7, 9.7, 420); e = EDGE(X); wv = .045 * noise2(X * .55, 0 * X, 1); chip = .06 * np.clip(noise2(X * 1.9, 0 * X + 8, 1) - .25, 0, 1)
    P = np.stack([X[:, None] * np.ones(92), y0 + wv[:, None] + np.r_[pr[:, 0], pr[-1, 0], 0][None] * (1 + .02 * noise2(X * .9, 0 * X + 5, 1))[:, None], np.r_[pr[:, 1], -.2, -.2][None] * np.where(np.r_[pr[:, 1], -.2, -.2][None] > 0, (e - chip * e)[:, None], 1) - .02 * (1 - e)[:, None] - .012 * np.clip(noise2(X[:, None] * 1.3, np.arange(92)[None] * .05, 1), 0, 1)], -1)
    M.as_(.10, .9); cp = lambda q: np.repeat(q.mean(0)[None, None], 92, 1); M.grid(np.concatenate([cp(P[0]), P, cp(P[-1])], 0), wrap_v=True); M.as_()
    # one glass is whole. Only for a look at the scene: compose7.py takes it from the master of version 6
    from layout7 import settle_glass; f = trs(x=-5.05, y=-3.80, z=.62, rx=TILT, rz=1.5, s=1.24, zs=.46); tumbler4(M, lambda v: settle_glass(f(v)))
    broken(M); hat4(M, trs(4.05, -2.62, .98, rx=30, rz=-5, s=1.18, zs=.26)); C, r = bough(M); protector(M, C, r); birds(M, C, r)
    for q in SIGN['holes']: cord(M, C, r, q)
    # the plant at the left. Glass and pieces have ended up between its leaves
    M.as_(.0, .8)
    def stem(P, a, b, n=120): C = spline(np.array(P, float), n); r = np.linspace(a, b, n); M.tube(C, r * (1 + .10 * noise2(np.linspace(0, 9, n), np.zeros(n) + a * 50, 1)), seg=14, flat=.85); return C, r
    def leafy(C, r, t, sd, L, k, z, seed, sink=False): p, h, _ = at(C, r, t); e = RAD(h + sd * 62); q = (p[0] + L * math.cos(e), p[1] + L * math.sin(e) + .12, z); stem([p, (p[0] + .45 * L * math.cos(RAD(h + sd * 30)), p[1] + .45 * L * math.sin(RAD(h + sd * 30)), (p[2] + z) / 2 + .04), q], .050, .034, 30); leaves3(M, q[:2], math.degrees(e) + sd * 8, k, seed, z, sink)
    C, r = stem([(-9.6, -6.0, -.06), (-9.0, -4.7, .12), (-9.35, -3.0, .18), (-8.75, -1.55, .18), (-9.0, -.55, .12), (-8.75, .15, .02)], .09, .035, 140); [leafy(C, r, t, sd, L, k, z, int(t * 70) + 5, bool(sk)) for t, sd, L, k, z, sk in ((.30, -1, .85, 1.05, .30, 0), (.56, 1, .55, .80, .06, 1), (.80, -1, .62, .85, .22, 0), (.97, 1, .28, .62, .08, 1))]
    # a sprig that has grown in front of the glass: it hides the lower third, and one leaf breaks the outline on the right
    S, q = stem([(-8.95, -4.35, .20), (-8.35, -4.30, .62), (-7.65, -3.92, .74), (-7.05, -3.30, .72), (-6.62, -2.55, .62), (-6.42, -1.98, .54)], .052, .030, 90)
    for t, a, L, w, z, sd in ((.26, 78, .86, .29, .72, 21), (.42, 128, .80, .27, .80, 22), (.50, 18, .84, .28, .80, 23), (.66, 122, .92, .31, .78, 24), (.74, -8, .74, .25, .72, 25), (.98, 84, .92, .31, .58, 26), (.90, 150, .60, .20, .62, 27)): p, _, _ = at(S, q, t); leaf4(M, p[:2], a, L, w, .36, -.22 * np.sign(math.cos(RAD(a))), .1, .14, z, z * .92, sd, 1.3, blunt=True, melt=.3)
    M.as_()
    frogs7.relief(M, -1.10, -4.24, 1.32, lambda y: PLANE(y))                              # plain plaster like birds and rabbit: nothing on them carries colour


def broken(M):
    """The other glass. Its foot still stands, the wall lies round it in pieces. All of it stays low and close to the plant."""
    k = 1.24 * GLASS['scale']; put = lambda x, y, dz, rx=0, ry=0, rz=0, zs=.62: trs(x=x, y=y, z=PLANE(y) * EDGE(x) + dz, rx=rx, ry=ry, rz=rz, s=k, zs=zs)
    glass7.stump(M, put(-5.45, -3.52, .10, rx=20, rz=-3, zs=.40))
    glass7.piece(M, 'a', put(-4.52, -3.50, .42, rx=-20, ry=-6, rz=-11)); glass7.piece(M, 'b', put(-3.62, -3.80, .26, rx=-36, ry=6, rz=17))                            # these two share a berry
    glass7.piece(M, 'c', put(-5.02, -4.16, .18, rx=-60, ry=-6, rz=64)); glass7.piece(M, 'd', put(-6.20, -4.04, .22, rx=-40, ry=8, rz=-24))
    for P, x, y, rx, rz in (([(-.10, -.10), (.15, -.05), (.0, .20)], -3.30, -4.28, -40, 200), ([(-.20, -.10), (.12, -.15), (.17, .07), (-.03, .18)], -5.62, -4.22, -44, 30), ([(-.16, -.05), (.10, -.11), (.13, .10)], -6.95, -4.10, -46, -35), ([(-.08, -.07), (.12, -.02), (-.02, .13)], -2.98, -4.02, -44, 95), ([(-.07, -.06), (.08, -.05), (.03, .09)], -4.02, -4.40, -40, -50)): glass7.chip(M, P, put(x, y, .10, rx=rx, rz=rz, zs=.7))


def still_ground7(x, y): g = lambda a, b, c, d, h: h * np.exp(-((x - a) / c) ** 2 - ((y - b) / d) ** 2); return SF4(x, y)


# ------------------------------------------------------------------ the guitar, from the nut both ways to the edge
CUT = 7.75                                                                              # inches from the saddle line. Lies beyond the edge of the wall, see layout7.py


def guitar7(M):
    """The guitar of version 3 as a whole, then everything that does not belong to neck and head is taken away again."""
    play3.guitar(M); cut = play3.P((CUT, 0))[0]; keep = []
    for i, v in enumerate(M.v): body = i == 0 or np.ptp(v[:, 0]) < .3; keep.append(not body)                                                                    # the first piece is the body, the small ones are strap buttons
    def sift(S, ok, kind=None):
        V, F, K, n = [], [], [], 0; o = 0
        for i, (v, f) in enumerate(zip(S.v, S.f)):
            if ok(i, v):
                v = v.copy(); out = v[:, 0] < cut
                if out.any():                                                           # neck and strings end in one plane, each string on its own line
                    a, b = v[out].mean(0), v[~out].mean(0); v[out] += ((cut - v[out, 0]) / (b[0] - a[0]))[:, None] * (b - a) if np.ptp(v[:, 1]) < .9 and np.ptp(v[:, 0]) > 6 and len(v) < 400 else np.stack([cut - v[out, 0], 0 * v[out, 0], 0 * v[out, 0]], -1)
                V.append(v); F.append(np.where(f >= 0, f - o + n, -1)); K.append(kind[i] if kind else None); n += len(v)
            o += len(S.v[i])
        S.v, S.f, S.n = V, F, n
        if kind: S.kind = K
    sift(M, lambda i, v: keep[i], M.kind); long = lambda v: np.ptp(v[:, 0]) > 6; sift(M._fine, lambda i, v: (v[:, 0].min() > cut and (np.abs(v[:, 1]).max() < .5 or v[:, 0].max() > play3.P((25.4, 0))[0])) or (long(v) and v[:, 0].max() > play3.P((25.6, 0))[0]))


def guitar_ground7(x, y):
    """The plaster still climbs to the back of the head. Nothing remembers the body."""
    h = play3._GP.setdefault('h', play3.closed(play3.HEAD, 90)); g = np.zeros(len(x)); q = x > 4; d = np.full(len(x), 9.); d[q] = np.where(inside(x[q], y[q], h), 0, poly_dist(x[q], y[q], h)); return .20 * np.exp(-(d / .34) ** 1.5) * sstep(6.4, 7.4, x)


# ------------------------------------------------------------------ the rabbit
def rabbit(M, p, turn, s=1.):
    """At rest along the wood, turned a little towards the viewer. Hundredths of its own length, y upwards; p: the wood under its breast."""
    q = s / 100.; c, t = math.cos(RAD(turn)), math.sin(RAD(turn)); res = .0115; A, B = np.meshgrid(np.arange(-46, 312, res / q), np.arange(-30, 236, res / q), indexing='ij'); R = Relief(A, B); L, E, C = R.lay, R.egg, R.limb
    # far ear first, a little further back on the neck; it lies along the shoulders
    L(C([(74, 128), (104, 150), (138, 158), (168, 152)], (11, 18, 18, 7), (44, 48, 46, 38), .55), 3);
    # back, belly and breast are one round loaf; the haunch lies on it like a second one
    L(E(138, 62, 100, 64, 18, 58, -2), 10); L(E(86, 54, 56, 52, 26, 52, 10), 20); L(E(180, 60, 68, 62, 24, 58, -6), 20)
    L(E(186, 52, 56, 53, 44, 48, -14), 7, 6, 9); L(C([(134, 10), (168, 6), (202, 11)], (10, 12, 10), (62, 66, 60)), 6, 5, 5)                                         # thigh, long hind foot
    L(E(250, 46, 20, 19, 28, 24, 20), 5, 5, 6)                                          # the tail
    # breast, and paws folded under it
    L(E(62, 46, 40, 40, 44, 34, 20), 14); L(E(36, 58, 26, 28, 40, 30, 0), 14); L(C([(70, 18), (52, 9), (38, 9)], (15, 12, 10), (60, 62, 60)), 6, 4, 5); L(C([(100, 14), (84, 6), (68, 5)], (14, 12, 10.5), (66, 70, 68)), 5, 6, 5)
    # head: skull, long soft cheek, short muzzle, a chin resting on the breast
    L(E(57, 101, 43, 36, 48, 42, 14), 9, 5, 6); L(E(29, 88, 28, 23, 54, 34, 12), 13); L(E(55, 83, 29, 24, 64, 30, 8), 13); L(E(15, 81, 15, 13, 58, 24, 0), 8)
    # near ear, upright and leaning back, hollow inside
    L(C([(74, 122), (84, 150), (96, 182), (104, 208)], (12, 19, 18, 6), (74, 70, 62, 52), .60), 5, 5, 5); R.line([(78, 132), (87, 156), (97, 184), (102, 200)], 7.5, 11); R.line([(90, 142), (112, 153), (138, 156), (160, 152)], 7, 7)
    # the eye is closed: one soft curve under the lid. Nose, mouth, a line where the cheek ends
    L(E(40, 105, 12, 9.5, 84, 9, 10), 5); R.line([(27, 104), (33, 98.5), (42, 97), (50, 99.5), (55, 105)], 2.7, 9); R.line([(3, 88), (8, 82), (7, 76), (16, 70), (28, 70)], 2.4, 7); R.dot(3, 88, 4.5, 3.4, 5); R.line([(44, 66), (64, 66), (80, 80), (84, 98)], 5, 4)
    R.line([(134, 30), (131, 58), (150, 88), (182, 101)], 6, 4)
    # it leans back into the plaster, so that head and ears stay close to the wall
    # fur: short pulls of the tool from the head towards the tail, none on the face
    far = sstep(60, 110, np.hypot(R.x - 34, R.y - 90)); d = 1.1 * far * noise2(R.x / 24, (R.y + .12 * R.x) / 7, 1) + 1.3 * noise2(R.x / 30, R.y / 30, 1); tl = np.exp(-(((R.x - 250) / 20) ** 2 + ((R.y - 46) / 19) ** 2)); R.h += d + 4 * tl * noise2(R.x / 5.5, R.y / 5.5, 1)
    z = .27 + R.h * q * .60 - .52 * np.clip(R.y / 200, 0, 1); on = R.done(2.5)[1]; f0 = M.facet, M.melt; M.as_(.06, .45); x = lambda v: np.stack([p[0] + v[:, 0] * c - v[:, 1] * t, p[1] + v[:, 0] * t + v[:, 1] * c, p[2] + v[:, 2]], -1)
    M.patch(A[0, 0] * q, A[-1, 0] * q - res * .5, B[0, 0] * q, B[0, -1] * q - res * .5, lambda a, b: np.where(on[:a.shape[0], :a.shape[1]], z[:a.shape[0], :a.shape[1]], -.3), res, -.10, x); M.facet, M.melt = f0


RABBIT = dict(x=3.46, turn=-9., s=1.25)


def git7(M):
    """The bough decides where the rabbit sits: along its upper edge, belly pressed to the wood."""
    def perch(M, C, r, *q): k = int(np.argmin(np.abs(C[:, 0] - RABBIT['x']))); rabbit(M, (C[k, 0], C[k, 1] + r[k] * .62, C[k, 2] - .08), RABBIT['turn'], RABBIT['s'])
    scenes.perch = perch; scenes.git(M)


SCENES7 = {'still': (still7, 20.4, 13.0, 92000, dict(ground=still_ground7, paddle=.06, crisp=.13, lost=((-9.4, -5.6, 1.1, .6), (9.0, -5.9, 1.0, .6)))),
           'guitar': (guitar7, 16.8, 6.6, 26000, dict(voxel=.0165, paddle=0, skirt=.05, ground=guitar_ground7, fuzz=play3.wood, soften=.8)),
           'git': (git7, 17.6, 13.4, 80000, {})}
