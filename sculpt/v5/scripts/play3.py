"""Two objects from life. The guitar is set out in inches from the string line (x along the neck, bass side up); the tennis balls are true spheres with the true seam curve."""
from clay3 import *

K = .40; U0 = 13.45; SCALE_LEN = 25.5                                                  # units per inch, middle of the instrument, scale length
ZB, ZG, ZF, ZH = .56, .585, .715, .50                                                 # body face, pickguard, fingerboard, headstock
P = lambda a: np.stack([(np.asarray(a, float)[..., 0] - U0) * K, -np.asarray(a, float)[..., 1] * K], -1)   # (inches from the saddle line, inches to the treble side) -> author space
fret = lambda n: SCALE_LEN * 2 ** (-np.asarray(n, float) / 12)                             # distance from the saddle line; from the nut it is L (1 - 2^(-n/12))

BODY = [(12.52, -3.98), (12.28, -4.68), (11.70, -5.14), (10.85, -5.43), (10.01, -5.50), (9.17, -5.42), (8.32, -5.23), (7.48, -5.00), (6.64, -4.74), (5.80, -4.52), (4.95, -4.44), (4.11, -4.55), (3.27, -4.83), (2.42, -5.20), (1.58, -5.57), (.74, -5.91), (-.11, -6.18), (-.95, -6.35), (-1.79, -6.43), (-2.63, -6.35), (-3.48, -6.06),
        (-4.32, -5.40), (-5.16, -4.10), (-5.62, -2.40), (-5.81, -.10), (-5.62, 2.70), (-5.16, 4.37), (-4.32, 5.45), (-3.48, 6.00), (-2.63, 6.25), (-1.79, 6.33), (-.95, 6.28), (-.11, 6.11), (.74, 5.85), (1.58, 5.51), (2.42, 5.10), (3.27, 4.73), (4.11, 4.49), (4.95, 4.50), (5.80, 4.76), (6.64, 5.08), (7.48, 5.31), (8.32, 5.40), (9.17, 5.25), (9.72, 4.93),
        (9.93, 4.45), (9.72, 3.99), (9.17, 3.78), (8.32, 3.50), (7.82, 2.98), (7.60, 2.25), (7.74, 1.45), (8.30, .95), (9.30, .0), (9.90, -.95), (9.48, -1.45), (9.33, -1.92), (9.52, -2.60), (10.01, -3.19), (10.85, -3.58), (11.70, -3.70), (12.28, -3.76)]
GUARD = [(8.27, -1.10), (8.42, -1.42), (8.52, -1.78), (8.46, -2.00), (8.20, -2.08), (7.60, -1.98), (6.80, -1.84), (6.20, -1.80), (5.40, -1.88), (4.60, -2.10), (3.80, -2.38), (3.05, -2.64), (2.30, -2.85), (1.60, -2.93), (.95, -2.84), (.35, -2.62), (-.05, -2.28), (-.20, -1.80), (-.24, -1.2), (-.22, 0), (-.20, 1.2), (-.17, 1.95), (-.22, 2.60), (-.42, 3.10), (-.72, 3.55), (-1.08, 4.00), (-1.42, 4.45), (-1.72, 4.88),
         (-1.84, 5.22), (-1.76, 5.55), (-1.45, 5.78), (-1.02, 5.82), (-.40, 5.70), (.45, 5.38), (1.40, 5.00), (2.35, 4.60), (3.20, 4.27), (4.00, 4.06), (4.65, 4.01), (5.35, 4.12), (6.15, 4.42), (6.95, 4.73), (7.65, 4.92), (8.30, 4.97), (8.90, 4.92), (9.26, 4.76), (9.38, 4.58), (9.18, 4.44), (8.72, 4.32), (8.22, 4.12), (7.75, 3.72), (7.36, 3.20), (7.12, 2.60), (7.03, 2.05), (7.12, 1.62), (7.36, 1.10)]
HEAD = [(25.45, -.84), (25.80, -.88), (26.10, -1.14), (26.35, -1.36), (26.62, -1.42), (27.0, -1.34), (28.4, -.92), (30.2, -.40), (31.9, .06), (32.30, .26), (32.58, .64), (32.70, 1.09), (32.58, 1.50), (32.25, 1.88), (31.77, 2.11), (31.30, 2.08), (30.95, 1.88), (30.72, 1.58), (30.56, 1.33), (30.36, 1.28), (29.66, 1.40), (28.50, 1.61), (27.60, 1.78), (27.36, 1.81), (27.18, 1.66), (26.87, 1.24), (26.50, .98), (26.03, .84), (25.45, .83)]
POST = [(27.11, -.85), (28.01, -.58), (28.92, -.31), (29.82, -.04), (30.72, .22), (31.61, .48)]                                  # low E sits nearest the nut
KEYS = [(27.48, -1.63), (28.37, -1.39), (29.24, -1.13), (30.12, -.86), (30.98, -.62), (31.88, -.30)]
NUTY = np.linspace(-.685, .685, 6); SADY = np.linspace(-1.107, 1.107, 6); SADX = -np.array([.28, .20, .16, .27, .21, .16])       # string spacing at nut and bridge; every saddle set back by its own amount
half = lambda u: np.interp(u, [7.0, 25.5], [1.11, .83])                                                                       # fingerboard half width
JACK = [(-1.74, 2.30), (-1.51, 2.37), (-1.36, 2.58), (-1.33, 2.88), (-1.44, 3.25), (-1.74, 3.67), (-2.13, 4.09), (-2.58, 4.46), (-3.02, 4.75), (-3.42, 4.94), (-3.55, 4.90), (-3.57, 4.67), (-3.51, 4.25), (-3.31, 3.72), (-3.02, 3.25), (-2.67, 2.82), (-2.27, 2.51), (-1.95, 2.34)]
CUP = [(-1.79, 3.53), (-1.87, 3.77), (-2.21, 4.09), (-2.69, 4.40), (-3.11, 4.61), (-3.30, 4.58), (-3.34, 4.35), (-3.21, 3.93), (-2.98, 3.51), (-2.71, 3.19), (-2.53, 3.03), (-2.32, 3.09), (-2.00, 3.30)]
closed = lambda a, n: resample(spline(P(a), 12 * len(a), True), n + 1)[:-1]


def sd(X, Y, poly): return poly_dist(X, Y, poly) * np.where(inside(X, Y, poly), 1, -1)


def screw(F, u, v, z, r=.040, a=0.0):
    """Domed head with a cross cut in it."""
    p = P((u, v)); q = np.linspace(0, 1, 7)[:, None]; t = np.linspace(0, 2 * pi, 20, endpoint=False)[None]; X, Y = q * np.cos(t), q * np.sin(t); c, s = math.cos(a), math.sin(a); X1, Y1 = X * c + Y * s, -X * s + Y * c
    cut = np.maximum((np.abs(X1) < .20) * (np.abs(Y1) < .70), (np.abs(Y1) < .20) * (np.abs(X1) < .70)); Z = r * (.42 * np.sqrt(np.clip(1.02 - q ** 2, 0, 1)) - .34 * cut); G = np.stack([p[0] + r * X, p[1] + r * Y, z + Z], -1); F.grid(np.concatenate([G, G[-1:] * [1, 1, 0] + [0, 0, z - .02]], 0)[::-1], wrap_v=True)


def lathe(F, prof, u, v, z, seg=40, fn=None): p = P((u, v)); F.lathe(np.array(prof, float), chain(trs(rx=90), trs(p[0], p[1], z)), seg, fn)


def guitar(M):
    F = M.fine; body, guard, head, jack, cup = closed(BODY, 460), closed(GUARD, 300), closed(HEAD, 240), closed(JACK, 90), closed(CUP, 72); M.as_(0, .35)
    A, B_ = P((3.7, -4.75)), P((-5.7, -2.1)); T = (B_ - A) / np.linalg.norm(B_ - A); N = np.array([T[1], -T[0]]); N = N if N @ (P((-1.8, -6.4)) - A) > 0 else -N

    def face(X, Y):
        d = sd(X, Y, body); r = .205; z = ZB - r * (1 - np.sqrt(np.clip(1 - np.clip(1 - d / r, 0, 1) ** 2, 0, 1))); t = (X - A[0]) * N[0] + (Y - A[1]) * N[1]; z = z - .30 * np.clip(t / 1.22, 0, 1) ** 1.35          # edge radius of half an inch; the forearm plane
        c = sd(X, Y, cup); z = z - .42 * sstep(-.05, .0, c); return np.where(d > 0, z, -.3)
    M.patch(body[:, 0].min() - .1, body[:, 0].max() + .1, body[:, 1].min() - .1, body[:, 1].max() + .1, face, .014, -.10)

    def neck(X, Y):
        u = X / K + U0; hw = half(u) * K; end = 7.08 + .10 * (Y / hw) ** 2; d = np.minimum(np.minimum(hw - np.abs(Y), (u - end) * K), (25.62 - u) * K); r = .018; return np.where(d > 0, ZF - .030 * (Y / .44) ** 2 - r * (1 - np.sqrt(np.clip(1 - np.clip(1 - d / r, 0, 1) ** 2, 0, 1))), -.3)
    x0, x1 = P((6.9, 0))[0], P((25.7, 0))[0]; M.patch(x0, x1, -.5, .5, neck, .012, -.10)

    def headz(X, Y):
        u = X / K + U0; d = sd(X, Y, head); r = .045; top = ZH + (.655 - ZH) * sstep(26.55, 25.62, u); return np.where(d > 0, top - r * (1 - np.sqrt(np.clip(1 - np.clip(1 - d / r, 0, 1) ** 2, 0, 1))), -.3)
    M.patch(head[:, 0].min() - .05, head[:, 0].max() + .05, head[:, 1].min() - .05, head[:, 1].max() + .05, headz, .012, -.10)
    for u, v in ((-6.0, 0), (12.72, -4.02)): p = P((u, v)); M.ball((p[0], p[1], .30), (.055, .085, .085) if v == 0 else (.075, .075, .085), n=20)                                                                          # strap buttons
    # pickguard, one sheet, slotted for the selector
    s0, s1 = np.array([2.52, 3.49]), np.array([1.69, 4.19]); d_ = (s1 - s0) / np.linalg.norm(s1 - s0); n_ = np.array([-d_[1], d_[0]]); slot = [P(q) for q in (s0 + n_ * .030, s1 + n_ * .030, s1 - n_ * .030, s0 - n_ * .030)]
    F.plate([guard, np.array(slot)], .034, .011, trs(z=ZG - .034))
    for i, (u, v) in enumerate(((8.22, -1.78), (6.98, 1.40), (8.92, 4.56), (6.56, 4.37), (2.81, 4.07), (.84, 4.98), (-1.37, 5.40), (.07, 1.72), (.09, -1.97), (2.18, -2.66), (4.19, -1.96))): screw(F, u, v, ZG - .004, .036, i * 1.1)
    # three single coils
    for u, v, an, h in ((6.16, -.03, 0, .070), (3.77, -.03, 0, .078), (1.475, .01, -10, .086)):
        p = P((u, v)); e = chain(trs(rz=an), trs(p[0], p[1], ZG - .02)); F.plate([rrect(.300, 1.140, .148, 12)], .02 + .014, .008, e); F.plate([rrect(.272, 1.112, .134, 12)], .02 + h, .026, e)
        for k in range(6): F.lathe(np.array([(0, 0), (.040, 0), (.040, .010), (.034, .016), (0, .016)]), chain(trs(rx=90), trs(0, (2.5 - k) * .166, .018 + h - .002), e), 20)
        for s in (-1, 1): a = math.radians(an); screw(F, u + s * 1.52 * math.sin(a) * -1, v + s * 1.52 * math.cos(a), ZG - .004, .040, .5 + s)
    # volume, tone, tone

    def ridges(Q, a, s): k = 1 + .035 * np.sign(np.sin(30 * a)) * (Q[..., 1] > .075) * (Q[..., 1] < .20); return Q * np.stack([k, np.ones_like(k), k], -1)
    for u, v in ((1.075, 2.33), (.263, 3.77), (-.895, 5.06)):
        lathe(F, [(0, 0), (.200, 0), (.198, .018), (.176, .050), (.152, .072), (.146, .080), (.136, .190), (.126, .204), (.118, .207), (0, .200)], u, v, ZG - .004, 120, ridges)
        for k in range(10): a = 2.2 + k * .50; p = P((u, v)); c = np.array([math.cos(a), math.sin(a)]); F.tube(np.array([[*(p + c * .162), ZG + .063], [*(p + c * .188), ZG + .034]]), .0045, seg=5)
    c = (s0 * .62 + s1 * .38); p0, p1 = P(c), P(c + np.array([.10, -.06])); F.tube(np.array([[*p0, ZG - .03], [*((p0 + p1) / 2), ZG + .06], [*p1, ZG + .13]]), [.013, .013, .013], seg=10); F.tube(np.array([[*p1, ZG + .10], [*p1, ZG + .125], [*(p1 + .006), ZG + .175], [*(p1 + .010), ZG + .195]]), [.026, .040, .044, .030], seg=18)
    screw(F, 2.69, 3.30, ZG - .004, .036, .3); screw(F, 1.50, 4.38, ZG - .004, .036, 1.0)
    # tremolo plate, six saddles
    pl = [(.32, -1.52), (.32, 1.48), (-.33, 1.48), (-.36, 1.86), (-1.20, 1.88), (-1.27, 1.80), (-1.27, -1.48), (-1.20, -1.52)]; F.plate([P(pl)], .030, .010, trs(z=ZG - .006)); F.plate([P([(-1.13, -1.50), (-1.13, 1.52), (-1.27, 1.52), (-1.27, -1.50)])], .075, .012, trs(z=ZG - .006)); zp = ZG + .024
    lathe(F, [(.020, 0), (.052, 0), (.052, .012), (.042, .018), (.020, .004)], -.84, 1.55, zp - .002, 24)
    for k in range(6):
        v = SADY[k]; x = SADX[k]; screw(F, .135, v, zp - .004, .038, .4 * k); q = lambda a, b, r=0: P((a, v + b))
        F.plate([P([(x + .02, v - .195), (x + .02, v + .195), (-1.04, v + .195), (-1.04, v - .195)]), P([(x - .20, v - .055), (x - .20, v + .055), (-.86, v + .055), (-.86, v - .055)])], .062, .010, trs(z=zp)); F.tube(np.array([[*q(x, -.190), zp + .066], [*q(x, .190), zp + .066]]), .034, seg=14)            # bent plate with its slot; the rounded nose the string leaves from
        for s in (-1, 1): F.tube(np.array([[*q(x - .07, s * .125), zp + .05], [*q(x - .07, s * .125), zp + .094]]), .013, seg=10)
        F.tube(np.array([[*q(-.80, 0), zp + .030], [*q(-1.16, 0), zp + .030]]), .013, seg=8); p = q(-1.31, 0); F.ball((p[0], p[1], zp + .020), (.020, .030, .030), n=10)
    # jack plate: thin, sunk, empty
    F.plate([jack, cup], .034, .012, trs(z=ZB - .004)); m = P((-2.38, 3.60)); r = np.linspace(0, 1, 13)[:, None, None]; Q = cup[None] * (1 - r) + m[None, None] * r; f = np.clip((Q @ (P((-3.2, 4.45)) - P((-2.0, 3.3))) - P((-2.0, 3.3)) @ (P((-3.2, 4.45)) - P((-2.0, 3.3)))) / np.sum((P((-3.2, 4.45)) - P((-2.0, 3.3))) ** 2), 0, 1)
    Z = ZB + .022 - (.25 - .17 * f) * (1 - (1 - np.clip(r[..., 0] * 2.6, 0, 1)) ** 2.2); F.grid(np.concatenate([Q, Z[..., None]], -1), wrap_v=True); j = P((-2.30, 3.50)); t = np.linspace(0, 2 * pi, 28, endpoint=False); al = P((-3.2, 4.45)) - P((-2.0, 3.3)); al = al / np.linalg.norm(al); ac = np.array([-al[1], al[0]]); zj = ZB - .165
    ring = lambda rr, dz: np.stack([j[0] + rr * (np.cos(t) * ac[0] + .62 * np.sin(t) * al[0]), j[1] + rr * (np.cos(t) * ac[1] + .62 * np.sin(t) * al[1]), zj + dz - rr * .70 * np.sin(t)], -1)
    F.tube(ring(.082, .03), .018, seg=10, closed=True); F.grid(np.stack([ring(.070, .03), ring(.060, -.05), ring(.045, -.12), ring(.002, -.13)]), wrap_v=True)
    screw(F, -1.665, 2.54, ZB + .024, .038, .7); screw(F, -3.404, 4.79, ZB + .024, .034, .2)
    # fingerboard: 21 frets where the arithmetic puts them, markers between
    arc = lambda u, w: np.stack([np.full(9, P((u, 0))[0]), np.linspace(-w, w, 9), ZF - .030 * (np.linspace(-w, w, 9) / .44) ** 2], -1)
    for n in range(1, 22): u = fret(n); F.tube(arc(u, half(u) * K - .006) + [0, 0, .004], .0165, seg=8)
    for n in (3, 5, 7, 9, 12, 15, 17, 19, 21):
        u = (fret(n) + fret(n - 1)) / 2
        for v in ((-.46, .46) if n == 12 else (0,)): lathe(F, [(0, 0), (.048, 0), (.048, .007), (.043, .011), (0, .012)], u, v, ZF - .030 * (v * K / .44) ** 2 - .003, 30)
    F.plate([P([(25.50, -.845), (25.50, .845), (25.64, .845), (25.64, -.845)])], .115, .012, trs(z=ZF - .045))
    # tuners
    turn = (1, .82, 1, .60, .94, .40)
    for (pu, pv), (ku, kv), w in zip(POST, KEYS, turn):
        lathe(F, [(0, 0), (.082, 0), (.082, .012), (.070, .022), (.050, .024), (.046, .040), (.040, .085), (.044, .125), (.036, .138), (0, .130)], pu, pv, ZH - .002, 28); a, b = P((pu, pv)), P((ku, kv)); d = (b - a) / np.linalg.norm(b - a); F.tube(np.array([[*(a + d * .16), .34], [*(b - d * .06), .34]]), [.026, .022], seg=10); F.tube(np.array([[*(b - d * .135), .34], [*(b - d * .100), .34]]), [.040, .034], seg=14)
        an = math.degrees(math.atan2(d[1], d[0])); F.ball((0, 0, 0), (.098, .132 * (.45 + .55 * w), .034 + .070 * (1 - w)), chain(trs(rz=an), trs(b[0], b[1], .34)), lambda D: -.10 * np.exp(-(D[..., 1] / .35) ** 2) * (D[..., 0] < 0) - .10 * (np.abs(D[..., 2]) > .75), n=13)
    # string trees
    tree = lambda u, v: (F.plate([P([(u - .07, v - .20), (u - .07, v + .20), (u + .07, v + .20), (u + .07, v - .20)])], .016, .006, trs(z=ZH + .098)), lathe(F, [(0, 0), (.030, 0), (.030, .10), (.042, .112), (.036, .128), (0, .130)], u, v, ZH - .002, 20)); tree(27.14, -.075); tree(27.90, .465)
    # six strings, heavy to light
    for k, r in enumerate((.0150, .0138, .0126, .0112, .0100, .0092)):
        x, vs, vn = SADX[k], SADY[k], NUTY[k]; pu, pv = POST[k]; side = pv + .115; zt = zp + .066 + .034 + r * .8; L = [(-.62, vs, zp + .035), (x - .10, vs, zt - .022), (x, vs, zt), (x + .10, vs, zt + .001), (25.50, vn, ZF + .070 + r), (25.64, vn, ZF + .066 + r)]
        if k in (2, 3): L.append((27.14, vn + (side - vn) * (27.14 - 25.64) / (pu - 25.64), ZH + .090 - r))
        if k in (4, 5): L.append((27.90, vn + (side - vn) * (27.90 - 25.64) / (pu - 25.64), ZH + .090 - r))
        L.append((pu, side, ZH + .075)); L = np.array(L); C = np.c_[P(L[:, :2]), L[:, 2]]; F.tube(C, r, seg=8)
        for w in range(3): t = np.linspace(0, 2 * pi, 20, endpoint=False); c = P((pu, pv)); F.tube(np.stack([c[0] + .047 * np.cos(t), c[1] + .047 * np.sin(t), np.full(20, ZH + .058 + .020 * w)], -1), r * .95, seg=6, closed=True)


_GP = {}


def guitar_ground(x, y):
    """The plaster climbs to the lower bout and to the back of the head, and leaves the rest free."""
    b = _GP.setdefault('b', closed(BODY, 160)); h = _GP.setdefault('h', closed(HEAD, 90)); g = np.zeros(len(x)); near = (x < 1.2); d = np.full(len(x), 9.); d[near] = np.where(inside(x[near], y[near], b), 0, poly_dist(x[near], y[near], b)); a = np.arctan2(y - 0, x + 5.0)
    w = np.exp(-(GR(a - math.radians(200)) / .75) ** 2) + .55 * np.exp(-(GR(a - math.radians(75)) / .45) ** 2); g += .30 * w * np.exp(-(d / .42) ** 1.5); q = x > 4; d = np.full(len(x), 9.); d[q] = np.where(inside(x[q], y[q], h), 0, poly_dist(x[q], y[q], h)); g += .20 * np.exp(-(d / .34) ** 1.5) * sstep(6.4, 7.4, x)
    return g + _GP.setdefault('d', drags(([(-1.9, -2.75), (.6, -2.1), (3.2, -1.55), (6.0, -1.75)], .46, .045), ([(.4, 1.9), (2.6, 1.35), (5.0, 1.30)], .40, .040)))(x, y)


def wood(v, n):
    """Long grain on the fingerboard, nothing at all on the lacquer."""
    u = v[:, 0] / K + U0; on = (v[:, 2] > ZF - .05) * (u > 7.2) * (u < 25.45) * (np.abs(v[:, 1]) < half(u) * K - .02) * (n[:, 2] > .8); return on * (.0042 * noise2(v[:, 0] * .9, v[:, 1] * 24, 1) - .006 * sstep(.45, .8, noise2(v[:, 0] * 2.2 + 9, v[:, 1] * 34, 1)))


# ------------------------------------------------------------------ tennis balls
R, SQ = 1.60, .66                                                                    # one size for all three; depth is pressed as relief demands


def frame(front, look, roll=0.0):
    """Rotation that turns the ball's own direction `look` to the world direction `front`."""
    def basis(z, up): z = np.asarray(z, float) / np.linalg.norm(z); x = np.cross(up, z); x /= np.linalg.norm(x); return np.stack([x, np.cross(z, x), z], 1)
    a, b = basis(front, (0, 1, .1)), basis(look, (.2, .3, 1)); c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll)); return a @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ b.T


BALLS = [dict(c=(-1.15, -.75), z=.32, m=frame((-.06, .02, 1), (1, -1, .34), 24)), dict(c=(1.42, .16), z=-.14, m=frame((.18, .05, 1), (.10, .15, 1), -52)), dict(c=(-.02, 1.92), z=-.88, m=frame((0, .12, 1), (1, .10, .42), 63))]
_t = np.linspace(0, 2 * pi, 900, endpoint=False); SEAM = np.stack([.75 * np.cos(_t) + .25 * np.cos(3 * _t), .75 * np.sin(_t) - .25 * np.sin(3 * _t), 2 * math.sqrt(.75 * .25) * np.sin(2 * _t)], -1)
W_S = .047                                                                         # half width of the seam, as an angle


def seam_dist(D, m):
    L = (D.reshape(-1, 3) @ m).astype(np.float32); T = SEAM.astype(np.float32).T; out = np.empty(len(L)); 
    for i in range(0, len(L), 60000): out[i:i + 60000] = np.arccos(np.clip((L[i:i + 60000] @ T).max(1), -1, 1))
    return out.reshape(D.shape[:-1])


_num = {}


def number(D):
    """Signed distance to the figures 24 laid on the front of the first ball, in wall units; positive inside a stroke."""
    if not _num:
        cu = bpy.data.curves.new('n', 'FONT'); cu.font = bpy.data.fonts.load('C:/Windows/Fonts/palab.ttf'); cu.body = '24'; cu.size = 1.78; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.space_character = 1.02; ob = bpy.data.objects.new('n', cu); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True); bpy.ops.object.convert(target='CURVE'); from mathutils.geometry import interpolate_bezier; out = []
        for s in ob.data.splines:
            p = s.bezier_points; q = []
            for a, b in zip(p, list(p[1:]) + [p[0]]): q += [(v.x, v.y) for v in interpolate_bezier(a.co, a.handle_right, b.handle_left, b.co, 10)[:-1]]
            out.append(np.array(q))
        al = np.vstack(out); mid = (al.min(0) + al.max(0)) / 2; _num['p'] = [q - mid for q in out]; bpy.data.objects.remove(ob)
    f = np.array([-.06, .02, 1.]); f /= np.linalg.norm(f); x = np.cross((0, 1, 0), f); x /= np.linalg.norm(x); y = np.cross(f, x); a = math.radians(-9); x, y = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a); g = np.arccos(np.clip(D @ f, -1, 1)); s = g / (np.sin(g) + 1e-6) * R; X, Y = (D @ x) * s, (D @ y) * s
    near = (np.abs(X) < 1.1) & (np.abs(Y) < .8) & (D @ f > 0); out = np.full(D.shape[:-1], -1.); xx, yy = X[near], Y[near]; ins = np.zeros(len(xx), bool); d = np.full(len(xx), 9.)
    for q in _num['p']: ins ^= inside(xx, yy, q); d = np.minimum(d, poly_dist(xx, yy, q))
    out[near] = np.where(ins, d, -d); return out


def tennis(M):
    for i, b in enumerate(BALLS):
        def disp(D, i=i, b=b):
            s = seam_dist(D, b['m']); o = -.020 * (1 - sstep(.50 * W_S, 1.35 * W_S, s)) + .0065 * np.exp(-((s - 1.95 * W_S) / (.75 * W_S)) ** 2)                                                       # a shallow channel, the felt swelling a little on either side
            if i == 0: q = number(D); o = o - .034 * sstep(-.010, .034, q) + .0030 * np.exp(-((q + .040) / .030) ** 2)
            return o
        M.as_(0, (.55, 1.0, 1.5)[i]); s0 = len(M.v); M.ball((*b['c'], b['z'] * SQ), (R, R, R * SQ), None, disp, 300 if i == 0 else 240)
        for q in range(i): w = BALLS[q]; v = M.v[-1]; r = np.hypot(v[:, 0] - w['c'][0], v[:, 1] - w['c'][1]); Rq = math.sqrt(R * R - min(w['z'], 0) ** 2); v[:, 2] -= (.70, .50)[q] * sstep(Rq * 1.015, Rq * .94, r) * (v[:, 2] > 0)                         # what lies behind stops at the outline of what lies in front


def felt(v, n):
    """Nap: short soft fibres that lie this way and that; pressed flat in the seam and in the figures."""
    a = 2.6 * noise2(v[:, 0] * .55, v[:, 1] * .55, 1); c, s = np.cos(a), np.sin(a); x, y = v[:, 0] * c + v[:, 1] * s, -v[:, 0] * s + v[:, 1] * c; f, k = masks(v); w = np.zeros(len(v)); i = np.where(f > .02)[0]; p, x, y = v[i], x[i], y[i]
    q = p - [*BALLS[0]['c'], BALLS[0]['z'] * SQ]; D = q / [R, R, R * SQ]; r = np.linalg.norm(D, axis=1); D = D / r[:, None]; g = np.full(len(i), -1.); m = np.abs(r - .985) < .05; g[m] = number(D[m]); calm = 1 - .85 * sstep(-.12, -.02, g)
    w[i] = f[i] * calm * (.0021 * noise(np.stack([x * 11, y * 17., p[:, 2] * 12], -1), 1.0) + .0019 * noise(np.stack([y * 13. + 5, x * 23., p[:, 2] * 15], -1), 1.0) + .0019 * noise(p * 27. + 3, 1.0)); return w


def masks(v):
    """Felt and seam weights for points on the sculpture (author space). Felt excludes the seam; the engraved figures stay felt."""
    best = np.full(len(v), -9.); felt_, seam_ = np.zeros(len(v)), np.zeros(len(v))
    for i, b in enumerate(BALLS):
        q = (v - [*b['c'], b['z'] * SQ]) / [R, R, R * SQ]; r = np.linalg.norm(q, axis=1); on = np.exp(-(np.clip(np.abs(r - .985) - .035, 0, 9) / .015) ** 2) * sstep(.05, .13, v[:, 2]); k = np.where(on > .02)[0]
        k = k[on[k] > best[k]]; 
        if not len(k): continue
        s = seam_dist(q[k] / r[k][:, None], b['m']); e = 1 - sstep(.80 * W_S, 1.12 * W_S, s); felt_[k] = on[k] * (1 - e); seam_[k] = on[k] * e; best[k] = on[k]
    return felt_, seam_


_TD = drags(([(-2.2, -3.3), (-3.6, -2.0), (-3.75, .2), (-2.7, 2.2), (-1.7, 3.0)], .55, .055), ([(-.6, -3.15), (1.6, -2.75), (3.2, -1.5), (3.8, .3)], .60, .060), ([(1.2, 3.35), (2.9, 2.7), (3.95, 1.5)], .42, .045))


def tennis_ground(x, y):
    g = _TD(x, y)
    for (cx, cy), h, w, a0 in (((-1.15, -.75), .13, .50, 215), ((1.40, .22), .15, .60, 10), ((-.10, 1.86), .15, .62, 110)):
        d = np.hypot(x - cx, y - cy) - R * .97; a = np.arctan2(y - cy, x - cx); g = np.maximum(g, h * np.exp(-(np.clip(d, 0, 9) / w) ** 1.6) * (.25 + .75 * np.exp(-(GR(a - math.radians(a0)) / .9) ** 2)) * (d > -.4))
    return g
