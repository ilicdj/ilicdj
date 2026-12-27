"""Iteration 3. Every motif exists once. Each piece has its own canvas; the wall between them is bare."""
from trees import *
import heroes
from scenes_tech import icon


class Clay:
    """Lets the crisp-stroke icon helper write into the fused body instead."""
    def __init__(self, M):
        self.fine = M


def seg_dist(X, Y, a, b):
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / (d @ d), 0, 1)
    return np.hypot(X - a[0] - t * d[0], Y - a[1] - t * d[1])


def vue(M):
    x = trs(0, .1, .16, rx=-6, ry=7, rz=5, s=3.1)
    M.plate([[(-1, .87), (-.605, .87), (0, -.175), (.605, .87), (1, .87), (0, -.87)]], .15, .05, x)
    M.plate([[(-.66, .85), (-.30, .85), (0, .32), (.30, .85), (.66, .85), (0, -.33)]], .07, .02, x)
    M.plate([[(-.565, .87), (-.235, .87), (0, .465), (.235, .87), (.565, .87), (0, -.115)]], .25, .05, x)


def ts(M):
    x = trs(0, 0, .10, rx=5, ry=-7, rz=-8)
    M.plate([rrect(3.5, 3.5, .20, 8)], .42, .11, x)
    M.fine.text('TS', 2.1, .17, chain(trs(.40, -.72, .40), x), 'segoeuib.ttf', .04)


def vscode(M):
    x = trs(0, 0, .12, rx=3, ry=-9, rz=-3, s=.049)
    f = lambda P: [(a - 50, 50 - b) for a, b in P]
    up = lambda h: chain(lambda P: np.asarray(P, float) * [1, 1, 1 / .049], x) if h else x
    M.plate([f([(71, 1), (75, 4), (75, 27.5), (12.4, 75.2), (8.2, 75.4), (1.4, 69.2), (1.2, 64.2)])], .30, .07, up(1))
    M.plate([f([(1.2, 35.8), (1.4, 30.8), (8.2, 24.6), (12.4, 24.8), (75, 72.5), (75, 96), (71, 99)])], .40, .07, up(1))
    M.plate([f([(70.5, .8), (75.5, 1.1), (96, 11), (99.5, 17), (99.5, 83), (96, 89), (75.5, 98.9), (70.5, 99.2), (75, 94), (75, 6)])], .62, .10, up(1))


def git(M):
    """The mark rests in the fork of a real branch."""
    T = Tree(M, 11, [(0, -.1, 2.8, 2.8)], (7.6, 5.6))
    C, r = T.main([(7.4, -4.9), (5.4, -4.1), (3.3, -3.55), (1.0, -3.05), (-1.4, -3.15), (-3.3, -2.2), (-4.6, -.7), (-5.5, 1.3), (-5.2, 3.2)], .52, .13, knots=5)
    T.grow(C, r, (.10, .20, .32, .46, .56, .66, .76, .86, .93), 0, 1.05)
    D = trs(0, -.22, 0, rx=-4, ry=5, rz=3)
    n1, n2, n3 = (-.02, 1.02), (-.02, -1.18), (1.0, .02)

    def slab(X, Y):
        u, v = (X + Y) / math.sqrt(2), (Y - X) / math.sqrt(2)
        q = np.maximum(np.abs(u), np.abs(v)) - 1.75
        c = np.hypot(np.maximum(np.abs(u) - 1.45, 0), np.maximum(np.abs(v) - 1.45, 0)) - .30
        d = -np.where((np.abs(u) > 1.45) & (np.abs(v) > 1.45), c, q)
        z = .62 - .16 * (1 - np.sqrt(np.clip(1 - np.clip(1 - d / .18, 0, 1) ** 2, 0, 1)))
        g = np.minimum.reduce([np.hypot(X - a, Y - b) - .33 for a, b in (n1, n2, n3)]
                              + [seg_dist(X, Y, (-1.0, 2.0), n1) - .135, seg_dist(X, Y, n1, n2) - .135, seg_dist(X, Y, n1, n3) - .135])
        return np.where(d > 0, z - .25 * sstep(.03, -.05, g), -.3)
    M.patch(-2.75, 2.75, -2.75, 2.75, slab, .017, -.1, D)


def companion(M):
    """Our own terminal sprite, a small screen that grew ears of leaf, resting on an old bough."""
    T = Tree(M, 5, [(-.4, 1.35, 2.35, 2.55)], (8.0, 6.0))
    C, r = T.main([(8.0, 2.9), (6.5, 1.3), (4.9, -.1), (3.0, -1.25), (.8, -1.45), (-1.6, -1.35), (-3.5, -2.1), (-5.1, -3.5), (-6.7, -3.7)], .66, .14, knots=6)
    T.grow(C, r, (.12, .20, .30, .42, .58, .68, .78, .88, .94), 0, 1.15)
    C2, r2 = T.main([(4.7, -.1), (5.0, -1.9), (4.2, -3.6), (2.6, -4.5), (.9, -4.4)], .36, .10, knots=3)
    T.grow(C2, r2, (.35, .55, .75, .92), 0, .95)
    x = trs(-.4, .85, .55, rx=-6, ry=9, rz=5)
    a = np.linspace(0, 2 * pi, 150, endpoint=False)
    f = lambda q, k: np.sign(q) * np.abs(q) ** k
    prof = [(0, 1), (.5, .99), (.80, .93), (.95, .80), (1.0, .60), (1.0, .2), (.96, 0), (0, 0)]
    P = np.stack([np.stack([1.45 * s * f(np.cos(a), .52), 1.12 * s * f(np.sin(a), .52), 0 * a + .72 * h], -1) for s, h in prof])
    M.grid(P, x, wrap_v=True)
    ring = lambda s, z: np.c_[1.45 * s * f(np.cos(a), .48), .10 + 1.0 * s * f(np.sin(a), .48), 0 * a + z]
    M.tube(ring(.76, .72), .075, x, 12, closed=True)
    F = M.fine
    F.tube(np.array([[-.62, .42, .76], [-.22, .13, .78], [-.62, -.16, .76]]), .075, x, 12)
    F.tube(np.array([[.10, -.18, .77], [.62, -.18, .77]]), .075, x, 12)
    for s in (-1, 1):
        M.tube(spline([(s * .62, -1.0, .42), (s * .70, -1.45, .72), (s * .74, -1.78, .95)], 24), np.linspace(.21, .17, 24), x, 16)
        M.ball((s * .78, -1.90, 1.04), (.30, .19, .26), x, n=24)
        M.tube(spline([(s * 1.38, -.10, .40), (s * 1.80, -.42, .62), (s * 1.62, -.95, .72)], 24), np.linspace(.17, .13, 24), x, 16)
        M.tube(spline([(s * .42, 1.0, .40), (s * .50, 1.32, .46), (s * .64, 1.55, .50)], 18), np.linspace(.11, .07, 18), x, 12)
        leaf2(M, (s * .62, 1.52, .46), 90 - s * 32, 1.25, .34, -s * .45, .34, veins=5, fold=.32, xf=x, seed=s + 3, res=(44, 21), vein=.04)


def pinia(M):
    """A plump, sleepy pineapple of our own: quilted skin, closed eyes, five broad leaves."""
    x = trs(0, -.95, .05, rz=-6, zs=.52)
    t = np.linspace(0, 1, 260)[:, None]
    a = np.linspace(0, 2 * pi, 420, endpoint=False)[None]
    y = 2.35 * np.cos(pi * t)
    R = 2.02 * np.sin(pi * t) ** .62 * (1 + .10 * np.cos(pi * (t - .08)) * -1)
    face = np.exp(-((a / .62) ** 4 + ((y - .05) / .78) ** 4)) + np.exp(-(((a - 2 * pi) / .62) ** 4 + ((y - .05) / .78) ** 4))
    p, q = 5 * a / pi * 1.0 + y * .92, 5 * a / pi * 1.0 - y * .92
    quilt = np.minimum(np.abs(np.sin(pi * p / 1.0 * .5)), np.abs(np.sin(pi * q / 1.0 * .5)))
    puff = .15 * np.clip(quilt, 0, 1) ** .55 * np.sin(pi * t) ** .4
    R = R + puff * (1 - np.clip(face, 0, 1)) + .11 * np.clip(face, 0, 1)
    R = np.where((t < 1e-9) | (t > 1 - 1e-9), 0, R)
    M.grid(np.stack([R * np.sin(a), y * np.ones_like(a), R * np.cos(a)], -1), x, wrap_v=True)

    def on(px, py, lift=.02):
        tt = np.arccos(np.clip(np.asarray(py) / 2.35, -1, 1)) / pi
        rr = 2.02 * np.sin(pi * tt) ** .62 * (1 - .10 * np.cos(pi * (tt - .08))) + .11 + lift
        return np.c_[px, py, np.sqrt(np.maximum(rr ** 2 - np.asarray(px) ** 2, 0))]
    k = np.linspace(0, pi, 26)
    for s in (-1, 1):
        M.tube(on(s * .66 + .27 * np.cos(k), .28 - .20 * np.sin(k)), .070, x, 12)
        M.ball(on(np.array([s * .98]), np.array([-.20]), -.02)[0], (.23, .15, .10), x, n=20)
    M.tube(on(.24 * np.cos(k), -.17 - .17 * np.sin(k)), .060, x, 12)
    for i, (an, L, w, b, z) in enumerate(((138, 2.1, .50, -.55, .10), (48, 2.1, .50, .55, .10), (114, 2.7, .56, -.25, .34), (68, 2.6, .56, .28, .30), (92, 3.05, .60, .05, .60))):
        leaf2(M, (.20 + .30 * math.cos(math.radians(an)), 1.05, z), an - 6, L, w, -b, .42, veins=0, fold=.34, wave=.05, shape=.86, seed=i, res=(70, 31), vein=0, thick=.10)


def table(M):
    """A real sheet with few, large, readable things on it."""
    x = trs(0, 0, .22, rx=1.2, ry=1.8, rz=3)
    M.plate([rrect(8.6, 6.2, .38, 10)], .30, .12, x)
    F, z = M.fine, .29
    at = lambda px, py, h=z: chain(trs(px, py, h), x)
    F.text('Orders', .74, .10, at(-3.75, 2.32), 'segoeuib.ttf', .02, 'LEFT')
    F.plate([rrect(1.75, .62, .30, 9)], .12, .05, at(3.02, 2.32))
    F.text('New', .40, .05, at(3.02, 2.32, z + .11), 'segoeuib.ttf', .01, 'CENTER')
    for i, (n, s, v) in enumerate((('J. Carter', 'Paid', '$240'), ('M. Rossi', 'Open', '$1,180'), ('L. Weber', 'Paid', '$96'), ('K. Tanaka', 'Late', '$412'))):
        y = 1.05 - 1.08 * i
        F.tube(np.array([[-3.8, y + .54, z], [3.8, y + .54, z]]), .022, x, 8)
        F.ball((-3.42, y, z), (.27, .27, .12), x, n=22)
        F.text(n, .46, .07, at(-2.90, y), 'segoeui.ttf', .014, 'LEFT')
        F.plate([rrect(1.35, .56, .27, 9)], .09 if s != 'Paid' else .13, .04, at(.95, y))
        F.text(s, .34, .05, at(.95, y, z + (.08 if s != 'Paid' else .12)), 'segoeuib.ttf', .01, 'CENTER')
        F.text(v, .46, .07, at(3.75, y), 'segoeuib.ttf', .014, 'RIGHT')


def form(M):
    x = trs(0, 0, .22, rx=-1.2, ry=-3, rz=-6)
    M.plate([rrect(5.0, 6.4, .42, 10)], .34, .13, x)
    F, z = M.fine, .33
    at = lambda px, py, h=z: chain(trs(px, py, h), x)
    F.text('New order', .62, .10, at(-1.98, 2.36), 'segoeuib.ttf', .02, 'LEFT')
    for lab, val, y in (('Customer', 'J. Carter', 1.02), ('Amount', '$240', -.48)):
        F.text(lab, .34, .05, at(-1.93, y + .64), 'segoeui.ttf', .01, 'LEFT')
        F.plate([rrect(4.0, .80, .18, 8), rrect(3.82, .62, .11, 8)[::-1]], .10, .035, at(0, y))
        F.text(val, .42, .06, at(-1.70, y), 'segoeui.ttf', .012, 'LEFT')
    F.plate([rrect(.40, .40, .09, 6), rrect(.27, .27, .04, 6)[::-1]], .09, .03, at(-1.76, -1.50))
    F.tube(np.array([[-1.87, -1.49, z + .07], [-1.79, -1.59, z + .08], [-1.62, -1.38, z + .08]]), .034, x, 8)
    F.text('Send receipt', .38, .06, at(-1.38, -1.50), 'segoeui.ttf', .012, 'LEFT')
    F.plate([rrect(4.0, .86, .24, 9)], .19, .08, at(0, -2.42))
    F.text('Save', .46, .06, at(0, -2.42, z + .18), 'segoeuib.ttf', .012, 'CENTER')


def icons(M):
    """The eight strokes as soft rolls of clay, drifting down like seeds. No frames."""
    for n, px, py, s, rz in (('home', -2.6, 5.2, 2.9, 6), ('search', 2.2, 6.3, 2.1, -10), ('user', 3.9, 2.6, 2.6, 5), ('settings', -.4, 1.3, 2.4, 12), ('copy', -4.4, -.6, 2.1, -9),
                             ('pencil', 2.4, -1.9, 2.5, 4), ('link', -1.7, -3.9, 2.0, 7), ('trash', 3.7, -6.0, 2.3, -8)):
        icon(Clay(M), n, trs(px, py, .10, rz=rz, rx=4), s, .045 * s, 16)


def guitar(M):
    heroes.guitar(M)


def tennis(M):
    heroes.tennis(M)


def glasses(M):
    heroes.room(M)


def hat(M):
    """A walker's straw hat with a pinched crown, hung on a broken stub by its own cord."""
    T = Tree(M, 23, [(-.5, -1.6, 4.3, 3.2)], (8.2, 6.4))
    C, r = T.main([(-8.2, 1.4), (-6.6, 2.5), (-4.6, 2.75), (-2.3, 3.3), (.2, 3.0), (2.4, 3.55), (4.5, 3.2), (6.3, 4.3), (7.3, 5.5)], .60, .13, knots=6)
    T.grow(C, r, (.14, .24, .36, .52, .62, .72, .82, .92), 0, 1.05)
    limb(M, [(-.35, 3.0, .35), (-.42, 2.65, .70), (-.55, 2.42, 1.0)], .22, .17, 77, stub=True, knots=1)
    x = trs(-.5, -1.75, .62, rx=58, rz=-9, s=1.10, zs=.32)
    top = spline(np.array([(0, 1.62), (.42, 1.72), (.86, 1.66), (1.16, 1.30), (1.36, .70), (1.52, .10), (1.95, -.04), (2.7, .04), (3.35, .26), (3.70, .30)]), 420)
    tn = np.gradient(top, axis=0)
    tn /= np.linalg.norm(tn, axis=1, keepdims=True)
    bot = (top + np.c_[tn[:, 1], -tn[:, 0]] * .15)[::-1]
    bot[-1, 0] = 0
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(top, axis=0), axis=1))]
    Q = np.r_[d, d[::-1]][:, None]
    front = np.arange(840)[:, None] < 420

    def straw(P, a, t):
        P = P.copy()
        r_ = np.hypot(P[..., 0], P[..., 2])
        h = P[..., 1].copy()
        s = Q / .19
        f = s - np.floor(s)
        m = np.maximum(np.round(np.floor(s) * 7 + 6), 8)
        br = np.sin(pi * f) ** .5 * (.62 + .38 * np.sin(a * m + np.floor(s) * 2.4))
        up = sstep(1.55, 1.1, r_)
        P[..., 1] += np.where(front, .075 * br, 0) + sstep(1.9, 3.7, r_) * (.42 * np.cos(a - .5) ** 2 * np.sign(np.cos(a - .5)) + .10 * np.sin(3 * a))
        P[..., 1] -= .62 * np.exp(-(P[..., 0] / .34) ** 2) * sstep(1.05, .2, r_)                       # crease along the crown
        k = 1 - .20 * sstep(.75, 1.55, h) * up * np.exp(-((np.abs(np.sin(a)) - .85) / .4) ** 2)          # finger pinch
        k = k + sstep(3.45, 3.7, r_) * (.012 * np.sin(17 * a + 2 * np.sin(3 * a)) + .010 * np.sin(5 * a + 1)) + np.where(front, .085 * br * up * sstep(.1, .4, r_), 0) / (r_ + .3)
        P[..., 0] *= k
        return P
    M.lathe(np.vstack([top, bot]), x, 600, straw)
    a = np.linspace(0, 2 * pi, 200, endpoint=False)
    for h in (.24, .40):
        M.tube(np.c_[1.60 * np.cos(a) - .02 * h, 0 * a + h, 1.60 * np.sin(a)], .075, x, 10, closed=True, disp=lambda t, q: .018 * np.sin(t * 400 + 2 * q))
    for s in (-1, 1):                                                                                 # cord up to the stub
        e = x(np.array([[s * 2.1, .02, -1.2]]))[0]
        M.tube(spline([(e[0], e[1], .55), (-.5 + s * 1.15, .9, .66), (-.55 + s * .16, 2.45, .88), (-.55, 2.62, .92)], 80), .062, seg=10, disp=lambda t, q: .014 * np.sin(t * 190 + 2 * q))


def island(M):
    """One leaning palm on a small island, a low sun, three lines of water."""
    M.lathe([(0, 0), (1.55, 0), (1.55, .05), (1.46, .12), (0, .14)], chain(trs(rx=90), trs(1.5, .15, -.01)), 120)
    M.ball((-.25, -2.62, .02), (2.55, .42, .40), None, lambda D: .09 * noise(D, 2.2) + .04 * noise(D, 6), 70)
    M.ball((-.65, -2.42, .04), (1.45, .62, .46), None, lambda D: .09 * noise(D, 2.6) + .04 * noise(D, 7), 60)
    C = spline([(-.75, -2.3, .42), (-.95, -1.2, .52), (-.65, .1, .60), (.15, 1.35, .62)], 170)
    M.tube(C, np.linspace(.30, .17, 170) + .05 * np.exp(-np.linspace(0, 9, 170)), seg=24, disp=lambda t, a: .045 * ((t * 15 + .06 * np.sin(a)) % 1.0) - .02 + .012 * np.sin(9 * a))
    for i, (an, L, b) in enumerate(((172, 2.6, .95), (140, 2.5, .80), (100, 2.1, .55), (62, 2.3, -.75), (28, 2.7, -.95), (-6, 2.5, -.85), (205, 2.0, .75))):
        frond(M, (.15, 1.35), an, L, b, .92, 12, .55, .22, 58, .072, i, droop=.25, r=.06, t0=.10)
    for q in ((.02, 1.12), (.34, 1.16), (.20, .98)):
        M.ball((*q, .74), .17, n=18)
    for k, (px, L) in enumerate(((.3, 3.4), (-.5, 2.6), (.7, 1.8))):
        q = np.linspace(-1, 1, 120)
        M.tube(np.c_[px + L * q, -3.15 - .42 * k + .08 * np.sin(q * L * 2.2 + k), 0 * q + .04], .10 * np.cos(q * pi / 2) ** .6 + .004, seg=12)


def swallows(M):
    """Three birds, the only thing crossing the empty wall."""
    for px, py, s, rz in ((-1.9, .7, 1.15, 24), (.6, -.5, .85, 38), (2.4, .9, .62, 16)):
        g = trs(px, py, .16, rz=rz, s=s)
        t = np.linspace(0, 1, 50)
        W_ = np.linspace(-1, 1, 13)
        for d in (-1, 1):
            cx, cy = d * (1.55 * t ** .95), .42 * np.sin(pi * t * .75) - .62 * t ** 2.2
            wd = .23 * (1 - t) ** .6 * (1 + .10 * np.abs(np.sin(t * 22))) + .012
            M.shell(np.stack([cx[:, None] + d * .10 * W_ * t[:, None], cy[:, None] + W_ * wd[:, None], .05 + .20 * np.sin(pi * t)[:, None] + .02 * np.cos(W_ * 3)], -1), .05, g)
            M.tube(spline([(d * .03, -.35, .06), (d * .10, -.80, .06), (d * .30, -1.35, .03)], 24), np.linspace(.075, .012, 24), g, 10)
        M.tube(spline([(0, .62, .10), (0, .45, .12), (0, .1, .12), (0, -.45, .08)], 40), .17 * np.sin(np.linspace(.12, 2.9, 40)) ** .7, g, 18)


def blossom(M):
    """A lighter bough in flower, for the quiet stretch of wall."""
    T = Tree(M, 41, [], (8.0, 5.0))
    C, r = T.main([(-8.0, -2.6), (-6.4, -1.5), (-4.7, -1.4), (-2.9, -.2), (-1.0, .1), (.9, 1.3), (3.0, 1.35), (4.8, 2.6)], .44, .10, knots=5)
    T.grow(C, r, (.16, .28, .40, .52, .64, .76, .88), 0, 1.0, leafy=.65)
    for t, o, R, k in ((.34, .35, .78, 1), (.60, -.42, .92, 2), (.83, .30, .66, 3), (.99, .05, .74, 4)):
        q = C[int(t * (len(C) - 1))]
        wild_rose(M, (q[0] + .1, q[1] + o, q[2] + .24), R, (14 * o, 10), k)


PIECES = {
    'blossom': (blossom, 17, 10.8, 90000),  # name: (function, canvas width, canvas height, triangle budget)
    'vue': (vue, 8, 7.4, 16000), 'ts': (ts, 5.4, 5.4, 12000), 'vscode': (vscode, 7, 7, 16000), 'git': (git, 16, 12, 90000), 'companion': (companion, 17, 13, 105000),
    'pinia': (pinia, 7.4, 9, 60000), 'table': (table, 10.4, 7.8, 18000), 'form': (form, 7, 8, 16000), 'icons': (icons, 13, 17, 50000), 'guitar': (guitar, 14.4, 10.4, 60000),
    'tennis': (tennis, 14, 11, 60000), 'glasses': (glasses, 13.4, 13.0, 90000), 'hat': (hat, 17.4, 13.6, 110000), 'island': (island, 9.4, 9.6, 60000), 'swallows': (swallows, 8, 5, 16000)}
