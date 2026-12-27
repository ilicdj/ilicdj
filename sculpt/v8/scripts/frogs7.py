"""The stack of two frogs and one citrus fruit, as a body in the round. Built from distances: every mass is an egg or a limb, and k says how softly it flows into the ones before.

x forward (towards the snout), y to the frogs' left, z up, the ground at 0. The lower frog is 2 units long from nose to rump.
Proportions were measured in the two grey reference renders, which show it from 50 degrees on either side; look_frogs7.py shows the same two views."""
import math
import numpy as np

H = .0125                                                                               # one cell
LO, HI = np.array([-1.18, -1.42, -.10]), np.array([1.16, 1.42, 2.10])


class Body:
    def __init__(s, h=H, lo=LO, hi=HI): s.h, s.lo, s.hi = h, np.asarray(lo, float), np.asarray(hi, float); s.n = np.ceil((s.hi - s.lo) / h).astype(int); s.ax = [(s.lo[i] + h * np.arange(s.n[i])).astype(np.float32) for i in range(3)]; s.d = np.full(s.n, 9., np.float32)

    def box(s, lo, hi): a = np.clip(((np.asarray(lo) - s.lo) / s.h).astype(int), 0, s.n); b = np.clip(((np.asarray(hi) - s.lo) / s.h).astype(int) + 2, 0, s.n); w = tuple(slice(i, j) for i, j in zip(a, b)); return w, s.ax[0][w[0]][:, None, None], s.ax[1][w[1]][None, :, None], s.ax[2][w[2]][None, None, :]

    def join(s, w, e, k):
        a = s.d[w]
        if k <= 0: s.d[w] = np.minimum(a, e); return
        h = np.clip(.5 + .5 * (a - e) / k, 0, 1); s.d[w] = a * (1 - h) + e * h - k * h * (1 - h)

    def egg(s, c, r, k=.08, pitch=0., yaw=0., p=2., only=None):
        """An egg with half axes r. pitch lifts its front, yaw turns it to the left. p > 2 makes it blunter."""
        c, r = np.asarray(c, float), np.asarray(r, float); R = float(r.max()) + 2 * k + .06; w, x, y, z = s.box(c - R, c + R); x, y, z = x - c[0], y - c[1], z - c[2]; a, b = math.radians(yaw), math.radians(pitch); x, y = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a); x, z = x * math.cos(b) + z * math.sin(b), -x * math.sin(b) + z * math.cos(b)
        q = [np.abs(v / o) for v, o in zip((x, y, z), r)]; k0 = (q[0] ** p + q[1] ** p + q[2] ** p) ** (1 / p) + 1e-6; g = np.sqrt((q[0] / r[0]) ** 2 + (q[1] / r[1]) ** 2 + (q[2] / r[2]) ** 2) / np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2 + 1e-9); e = ((k0 - 1) / np.maximum(g, 1e-3)).astype(np.float32); s.join(w, e, k); return w, e

    def limb(s, P, r, k=.05):
        """Through the points P with radii r."""
        P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), len(P)); R = r.max() + 2 * k + .05; w, x, y, z = s.box(P.min(0) - R, P.max(0) + R); e = np.full(np.broadcast_shapes(x.shape, y.shape, z.shape), 9., np.float32)
        for a, b, ra, rb in zip(P[:-1], P[1:], r[:-1], r[1:]): v = b - a; t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1] + (z - a[2]) * v[2]) / (v @ v), 0, 1); e = np.minimum(e, np.sqrt((x - a[0] - t * v[0]) ** 2 + (y - a[1] - t * v[1]) ** 2 + (z - a[2] - t * v[2]) ** 2) - (ra + (rb - ra) * t))
        s.join(w, e.astype(np.float32), k)

    def cut(s, c, r): w, x, y, z = s.box(np.asarray(c) - r - .05, np.asarray(c) + r + .05); s.d[w] = np.maximum(s.d[w], r - np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2))

    def press(s, lo, hi, f): w, x, y, z = s.box(lo, hi); s.d[w] = s.d[w] + f(x, y, z).astype(np.float32)

    def mesh(s):
        import openvdb
        g = openvdb.FloatGrid(1.); g.copyFromArray(np.clip(s.d, -4 * s.h, 4 * s.h).astype(np.float64), tolerance=0.); v, q = g.convertToQuads(isovalue=0.); v, q = np.asarray(v, float) * s.h + s.lo, np.asarray(q, int); a, b, c, d = (v[q[:, i]] for i in range(4)); return v, q if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() + np.einsum('ij,ij->i', a, np.cross(c, d)).sum() > 0 else q[:, ::-1]


step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def curve(P, n=16):
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(len(P) - 1): a, b, c, d = Q[i:i + 4]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(o + [P[-1:]])


def foot(B, at, tips, r, k=.022, flat=.55, palm=1.45):
    """A palm and toes of different length. Every toe is slender, arches a little and ends in a small flat pad that lies on the ground."""
    at = np.asarray(at, float); B.egg(at, (r * palm, r * palm, r * .85), k)
    for t in np.asarray(tips, float): d = t - at; m = at + d * .52 + [0, 0, r * .42]; e = t - d * r * .35 / np.linalg.norm(d); B.limb(curve([at + d * .15, m, e], 7), np.linspace(r * .74, r * .47, 15), k * .7); B.egg(t, (r * .86, r * .86, r * flat), .010)


def hooded(B, c, r, s, turn, hood, wide, k):
    """An eye: a ball that lies in its brow, under a thick soft hood that runs out into the cheek on both sides."""
    c = np.asarray(c, float); u, n = np.array([-math.sin(s * turn), math.cos(s * turn), 0]) * s, np.array([math.cos(s * turn), math.sin(s * turn), 0]); t = np.linspace(0, 1, 30); a = math.pi * (1.13 - 1.26 * t); flare = 1 + .30 * np.abs(2 * t - 1) ** 5
    B.limb(c + (wide * flare * np.cos(a))[:, None] * u + (r * 1.24 * np.sin(a))[:, None] * np.array([0, 0, 1.]) + n * r * .20 - (np.abs(2 * t - 1) ** 3 * r * .25)[:, None] * n, hood * (.45 + .55 * np.sin(math.pi * np.clip(t, .04, .96)) ** .7), k); B.cut(c + n * r * .20, r * 1.02); B.egg(c + n * r * .11, (r * .935, r * .935, r * .915), 0)


def frogs(h=H):
    B = Body(h); both = (1, -1)
    # ---------------------------------------------------------- the lower one: low, broad, heavy. The head flows straight into the body
    B.egg((-.10, 0, .560), (.80, .655, .395), .1); B.egg((.37, 0, .700), (.66, .665, .30), .16, 6, p=2.3); B.egg((.525, 0, .500), (.500, .60, .310), .13, 3, p=2.3)          # body, upper head, jaw
    B.egg((-.50, 0, .470), (.445, .565, .325), .16, 14); B.egg((.14, 0, .425), (.62, .64, .275), .14)                                                                       # rump, belly just above the bench
    B.egg((.735, 0, .728), (.325, .47, .165), .12, -4, p=2.5)                              # wide, blunt snout; it reaches further than the chin
    for s in both: B.egg((.325, s * .350, .965), (.265, .205, .200), .13, 0, s * 24)                                                                                         # brow mounds
    seam = lambda x, y: .622 + .085 * step(.30, 1., x)
    on = lambda x, y: step(.33, .46, x + .10 * np.abs(y))
    B.press((.1, -.9, .30), (1.15, .9, .95), lambda x, y, z: on(x, y) * (.048 * np.exp(-((z - seam(x, y)) / .0115) ** 2) - .015 * np.exp(-((z - seam(x, y) + .055) / .036) ** 2) + .017 * np.exp(-((z - seam(x, y) + .135) / .042) ** 2) - .010 * np.exp(-((z - seam(x, y) - .050) / .040) ** 2)))
    for s in both:
        hooded(B, (.392, s * .428, .968), .156, s, 1.02, .040, .205, .040)
        # front leg: the upper arm comes out of the shoulder and goes outwards, the elbow bends, the forearm runs forward and down to a thin wrist
        B.egg((.01, s * .625, .500), (.17, .13, .17), .07); B.limb([(.01, s * .665, .500), (-.02, s * .800, .440), (-.045, s * .925, .355)], (.128, .124, .108), .035); B.egg((-.045, s * .935, .350), (.112, .108, .108), .02)
        B.limb([(-.040, s * .940, .345), (.16, s * .945, .245), (.40, s * .905, .118)], (.106, .094, .062), .016); B.limb([(.40, s * .905, .118), (.50, s * .885, .066)], (.062, .070), .02)
        foot(B, (.52, s * .880, .052), ((.690, s * .690, .034), (.830, s * .775, .034), (.850, s * .905, .034), (.720, s * 1.030, .034)), .062)
        # hind leg: a round thigh against the flank, the shank folded back along it to a clear heel, and a long foot beside the body
        B.egg((-.56, s * .560, .375), (.285, .190, .250), .035, 26, s * -10); B.egg((-.33, s * .715, .300), (.130, .115, .130), .03)
        B.limb([(-.31, s * .770, .275), (-.52, s * .830, .185), (-.735, s * .825, .105)], (.108, .098, .062), .014); B.egg((-.750, s * .825, .080), (.074, .068, .070), .02)
        B.limb([(-.745, s * .835, .066), (-.56, s * .900, .060), (-.40, s * .955, .052)], (.058, .056, .062), .016)
        foot(B, (-.385, s * .965, .046), ((-.150, s * .915, .032), (-.050, s * 1.020, .032), (-.085, s * 1.150, .032), (-.235, s * 1.205, .032), (-.400, s * 1.180, .032)), .056, palm=1.25)
    lower = B.d.copy(); B.d[:] = 9.
    def back(x, y): i, j = (int(round((q - LO[a]) / h)) for a, q in ((0, x), (1, y))); k = np.where(lower[i, j] < 0)[0]; return LO[2] + h * k.max()                        # height of the lower frog there: hands and feet lie on it
    # ---------------------------------------------------------- the small one: slimmer and longer, head lifted, belly in the hollow behind the big eyes
    P = 15; B.egg((-.22, 0, 1.235), (.50, .305, .258), .05, P + 5); B.egg((.14, 0, 1.385), (.42, .300, .190), .12, P - 2, p=2.25); B.egg((.36, 0, 1.420), (.250, .240, .135), .10, P - 5, p=2.3); B.egg((-.50, 0, 1.090), (.24, .240, .195), .10, 34); B.egg((.09, 0, 1.235), (.40, .255, .185), .10, P - 3)
    for s in both: B.egg((.200, s * .190, 1.530), (.150, .115, .096), .08, P - 4, s * 24)
    sm = lambda x, y: 1.318 + .150 * (x - .11); so = lambda x, y: step(.02, .12, x + .12 * np.abs(y))
    B.press((-.2, -.45, 1.05), (.78, .45, 1.62), lambda x, y, z: so(x, y) * (.030 * np.exp(-((z - sm(x, y)) / .0105) ** 2) - .008 * np.exp(-((z - sm(x, y) + .036) / .024) ** 2) + .006 * np.exp(-((z - sm(x, y) + .088) / .030) ** 2)))
    for s in both:
        hooded(B, (.236, s * .232, 1.530), .090, s, 1.02, .021, .114, .022)
        # arms reach forward over the crown, fingers just behind the brow
        B.egg((-.19, s * .255, 1.21), (.115, .085, .115), .05); B.limb([(-.20, s * .285, 1.21), (-.195, s * .345, 1.135), (-.17, s * .390, 1.080)], (.082, .078, .068), .02); w = (.085, s * .430); zw = back(*w) + .030; B.limb([(-.17, s * .390, 1.075), (-.04, s * .420, (1.07 + zw) / 2 - .004), (*w, zw)], (.062, .052, .040), .012)
        t = [(.180, s * .338), (.222, s * .405), (.212, s * .482), (.140, s * .540)]; foot(B, (*w, zw), [(*q, max(back(*q) + .014, zw - .075)) for q in t], .036, k=.012, flat=.60, palm=1.2)
        # folded hind legs grip the sides of the big back
        B.egg((-.53, s * .215, 1.075), (.175, .120, .150), .03, 24, s * -10); B.egg((-.455, s * .300, .985), (.145, .100, .105), .014, -8, s * 14); w = (-.40, s * .405); zw = back(*w) + .035; B.limb([(-.50, s * .345, .94), (*w, zw)], (.060, .046), .02)
        t = [(-.215, s * .400), (-.170, s * .478), (-.215, s * .560), (-.330, s * .590)]; foot(B, (*w, zw), [(*q, back(*q) + .014) for q in t], .038, k=.012, flat=.60, palm=1.2)
    upper = B.d.copy(); B.d[:] = 9.
    # ---------------------------------------------------------- one slightly flattened citrus fruit on its head, a short stem, one thin leaf
    c = np.array([-.135, -.045, 1.790]); B.egg(c, (.300, .300, .236), 0); B.press(c - .4, c + .4, lambda x, y, z: .030 * np.exp(-((x - c[0]) ** 2 + (y - c[1]) ** 2) / .055 ** 2) * (z > c[2])); B.limb([c + [0, 0, .20], c + [.005, 0, .262], c + [.004, .004, .310]], (.030, .021, .013), .022)
    L = curve([c + [0, .01, .272], c + [-.03, .14, .290], c + [-.07, .29, .262], c + [-.10, .41, .195]]); w, x, y, z = B.box(L.min(0) - .12, L.max(0) + .12); e = np.full(np.broadcast_shapes(x.shape, y.shape, z.shape), 9., np.float32); T = np.array([-.10, .41, 0]); T /= np.linalg.norm(T); N = np.array([-T[1], T[0], 0])
    for i, p in enumerate(L):
        t = i / (len(L) - 1); hw = .074 * math.sin(math.pi * min(1, t * .93 + .04) ** .85) ** .8 + .004; a = (x - p[0]) * T[0] + (y - p[1]) * T[1]; b = (x - p[0]) * N[0] + (y - p[1]) * N[1]; e = np.minimum(e, np.sqrt(a ** 2 + np.maximum(np.abs(b) - hw, 0) ** 2 + (z - p[2] - .22 * b ** 2 / max(hw, .02)) ** 2) - .0125)
    B.join(w, e, .008)
    B.d = np.minimum(np.minimum(lower, upper), B.d); return B


def relief(M, x, y, S, slope, turn=48., above=12., deep=.46, h=.0095):
    """Turns the stack towards the open part of the bench and presses it into relief. (x, y): middle of the lower frog and the front edge of its feet. slope(y): how far the bench stands out there.
    Returns a function that brings points of the stack to the wall, for whoever wants to know where the fruit is."""
    a, e = math.radians(turn), math.radians(above); zf = slope(y) + .035; near = 1.02; T = lambda q: q[..., 0] * math.cos(a) + q[..., 1] * math.sin(a)                                                          # the nearest hand decides how far everything stands out
    left, right, ahead, behind = (lambda q: step(.1, .4, q[..., 1])), (lambda q: step(.1, .4, -q[..., 1])), (lambda q: step(.06, .24, q[..., 0])), (lambda q: step(.24, .06, q[..., 0]))
    FEET = [((.68, .86), .26, lambda q: ahead(q) * left(q)), ((.68, -.86), .15, lambda q: ahead(q) * right(q)), ((-.24, 1.03), .24, lambda q: left(q) * np.maximum(step(-.12, -.24, q[..., 0]), behind(q) * step(.13, .08, q[..., 2])))]                          # middle of a foot, how far up its leg comes along, and which points belong to it
    def to(p):
        p = np.asarray(p, float); t = T(p); X = x + S * (-p[..., 0] * math.sin(a) + p[..., 1] * math.cos(a)); Y = y + S * (p[..., 2] * math.cos(e) - (t - near) * math.sin(e)); D = zf + deep * S * ((t - near) * math.cos(e) + p[..., 2] * math.sin(e))
        for f, tall, of in FEET: tf = T(np.array(f)); up = slope(y - S * (tf - near) * math.sin(e)) + .05 - (zf + deep * S * (tf - near) * math.cos(e)); D = D + max(up, 0) * of(p) * np.exp(-(np.clip(p[..., 2] - .10, 0, 9) / tall) ** 2)                 # every foot stands on the bench as a whole, and its leg comes forward with it
        return np.stack([X, Y, D], -1)
    from wall_lib import noise
    v, q = frogs(h).mesh(); a_, b_, c_ = (v[q[:, i]] for i in range(3)); f = np.cross(b_ - a_, c_ - a_); n = np.zeros_like(v); [np.add.at(n, q[:, i], f) for i in range(4)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    v = v + n * (.0075 * noise(v * 3.1, 1.) + .0042 * noise(v * 8.5 + 4, 1.) + .0022 * noise(v * [9., 9., 26.] + 7, 1.))[:, None]; M.apart = getattr(M, 'apart', []) + [(to(v), q, 26000)]; return to        # the same hand as on birds and rabbit: lumps, facets, a few pulls of the tool
