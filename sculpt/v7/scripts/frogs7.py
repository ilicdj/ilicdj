"""The stack of two frogs and one citrus fruit, as a body in the round. Built from distances: every mass is an egg or a limb, and k says how softly it flows into the ones before.

x forward (towards the snout), y to the frogs' left, z up, the ground at 0. The lower frog is 2 units long from nose to rump.
Proportions were measured in the two grey reference renders, which show it from 50 degrees on either side; look_frogs7.py shows the same two views."""
import math
import numpy as np

H = .0125                                                                               # one cell
LO, HI = np.array([-1.18, -1.42, -.10]), np.array([1.16, 1.42, 2.10])


class Body:
    def __init__(s, h=H): s.h = h; s.n = np.ceil((HI - LO) / h).astype(int); s.ax = [(LO[i] + h * np.arange(s.n[i])).astype(np.float32) for i in range(3)]; s.d = np.full(s.n, 9., np.float32)

    def box(s, lo, hi): a = np.clip(((np.asarray(lo) - LO) / s.h).astype(int), 0, s.n); b = np.clip(((np.asarray(hi) - LO) / s.h).astype(int) + 2, 0, s.n); w = tuple(slice(i, j) for i, j in zip(a, b)); return w, s.ax[0][w[0]][:, None, None], s.ax[1][w[1]][None, :, None], s.ax[2][w[2]][None, None, :]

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
        g = openvdb.FloatGrid(1.); g.copyFromArray(np.clip(s.d, -4 * s.h, 4 * s.h).astype(np.float64), tolerance=0.); v, q = g.convertToQuads(isovalue=0.); v, q = np.asarray(v, float) * s.h + LO, np.asarray(q, int); a, b, c, d = (v[q[:, i]] for i in range(4)); return v, q if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() + np.einsum('ij,ij->i', a, np.cross(c, d)).sum() > 0 else q[:, ::-1]


step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def curve(P, n=16):
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(len(P) - 1): a, b, c, d = Q[i:i + 4]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(o + [P[-1:]])


def foot(B, at, tips, r, web=.55, k=.03):
    """Toes from one palm, each with a round pad at its tip."""
    at = np.asarray(at, float)
    for t in np.asarray(tips, float): m = (at + t) / 2 + [0, 0, r * .35]; B.limb(curve([at, m, t], 6), np.linspace(r * 1.15, r * .62, 13), k); B.egg(t, (r * 1.12, r * 1.12, r * .98), .018)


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
        # front leg: a strong upper arm out of the shoulder, a bent elbow, the forearm planted well forward
        B.egg((-.03, s * .645, .475), (.19, .15, .20), .08); B.limb([(-.03, s * .695, .470), (.04, s * .780, .385), (.11, s * .840, .285)], (.150, .152, .132), .035); B.limb([(.12, s * .840, .270), (.34, s * .800, .165), (.56, s * .705, .082)], (.124, .106, .082), .022)
        foot(B, (.56, s * .705, .068), ((.735, s * .520, .060), (.840, s * .608, .058), (.848, s * .732, .058), (.745, s * .840, .058)), .068)
        # hind leg folded tight against the flank: thigh, shank, and a foot whose toes break the outline
        B.egg((-.47, s * .615, .310), (.280, .205, .220), .035, 20, s * -16); B.egg((-.385, s * .740, .210), (.250, .160, .145), .016, -12, s * 14); B.limb([(-.54, s * .805, .125), (-.38, s * .850, .078)], (.10, .085), .035)
        foot(B, (-.38, s * .855, .066), ((-.120, s * .765, .060), (-.090, s * .920, .058), (-.190, s * 1.055, .058), (-.355, s * 1.135, .058)), .066)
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
        t = [(.185, s * .350), (.205, s * .420), (.175, s * .490)]; foot(B, (*w, zw), [(*q, max(back(*q) + .016, zw - .06)) for q in t], .033, k=.014)
        # folded hind legs grip the sides of the big back
        B.egg((-.53, s * .215, 1.075), (.175, .120, .150), .03, 24, s * -10); B.egg((-.455, s * .300, .985), (.145, .100, .105), .014, -8, s * 14); w = (-.40, s * .405); zw = back(*w) + .035; B.limb([(-.50, s * .345, .94), (*w, zw)], (.060, .046), .02)
        t = [(-.205, s * .420), (-.205, s * .505), (-.285, s * .570)]; foot(B, (*w, zw), [(*q, back(*q) + .020) for q in t], .036, k=.014)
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
    FEET = [((.72, .69), lambda q: step(.05, .35, q[..., 0]) * step(.1, .4, q[..., 1])), ((.72, -.69), lambda q: step(.05, .35, q[..., 0]) * step(.1, .4, -q[..., 1])), ((-.24, .95), lambda q: step(.05, -.18, q[..., 0]) * step(.35, .62, q[..., 1]))]
    def to(p):
        p = np.asarray(p, float); t = T(p); X = x + S * (-p[..., 0] * math.sin(a) + p[..., 1] * math.cos(a)); Y = y + S * (p[..., 2] * math.cos(e) - (t - near) * math.sin(e)); D = zf + deep * S * ((t - near) * math.cos(e) + p[..., 2] * math.sin(e))
        for f, of in FEET: tf = T(np.array(f)); up = slope(y - S * (tf - near) * math.sin(e)) + .05 - (zf + deep * S * (tf - near) * math.cos(e)); D = D + max(up, 0) * of(p) * np.exp(-(np.clip(p[..., 2] - .10, 0, 9) / .26) ** 2)                 # every foot stands on the bench as a whole, and its leg comes forward with it
        return np.stack([X, Y, D], -1)
    from wall_lib import noise
    v, q = frogs(h).mesh(); a_, b_, c_ = (v[q[:, i]] for i in range(3)); f = np.cross(b_ - a_, c_ - a_); n = np.zeros_like(v); [np.add.at(n, q[:, i], f) for i in range(4)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    v = v + n * (.0075 * noise(v * 3.1, 1.) + .0042 * noise(v * 8.5 + 4, 1.) + .0022 * noise(v * [9., 9., 26.] + 7, 1.))[:, None]; M.apart = getattr(M, 'apart', []) + [(to(v), q, 26000)]; return to        # the same hand as on birds and rabbit: lumps, facets, a few pulls of the tool
