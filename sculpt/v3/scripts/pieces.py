"""Iteration 3. Every motif exists once. Each piece has its own canvas; the wall between them is bare."""
from nature import *
from clay import slab as block, water, leaf3, inlay
import heroes
from scenes_interests import strawberry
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
    T = Tree(M, 11, [(0, -.1, 2.8, 2.8), (4.2, -2.2, 1.7, 2.0)], (7.6, 5.6))
    C, r = T.main([(7.4, -4.9), (5.4, -4.1), (3.3, -3.55), (1.0, -3.05), (-1.4, -3.15), (-3.3, -2.2), (-4.6, -.7), (-5.5, 1.3), (-5.2, 3.2)], .52, .13, knots=5)
    T.grow(C, r, (.10, .20, .32, .46, .56, .66, .76, .86, .93), 0, 1.05)
    q = C[int(.30 * (len(C) - 1))]
    bird(M, (q[0], q[1] + .36), .88, -1, 0, 5, .10)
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
    """Two characters of our own on an old bough: the terminal, and a round friend with an arm round its shoulder."""
    T = Tree(M, 5, [(-1.4, 1.5, 4.0, 2.7)], (8.0, 6.0))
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
    # the friend: a plump seed of a creature with a tuft of three petals
    fx = trs(-3.15, .30, .50, rx=-4, ry=-6, rz=-7)
    t = np.linspace(0, 1, 120)[:, None]
    b = np.linspace(0, 2 * pi, 160, endpoint=False)[None]
    y = 1.22 * np.cos(pi * t)
    R = 1.16 * np.sin(pi * t) ** .74 * (1 + .13 * np.sin(pi * (t - .5)))
    M.grid(np.stack([R * np.sin(b), y * np.ones_like(b), R * np.cos(b) * .62 + .10], -1), fx, wrap_v=True)
    front = lambda px, py: .10 + .62 * math.sqrt(max(0, (1.16 * math.sin(math.acos(py / 1.22)) ** .74) ** 2 - px ** 2))
    for s_ in (-1, 1):
        M.ball((s_ * .36, .30, front(.36, .30)), (.105, .150, .07), fx, n=22)
        M.ball((s_ * .66, .02, front(.66, .02) - .01), (.15, .09, .05), fx, n=18)
        M.tube(spline([(s_ * .42, -1.0, .30), (s_ * .48, -1.42, .62), (s_ * .50, -1.68, .86)], 24), np.linspace(.22, .18, 24), fx, 16)
        M.ball((s_ * .54, -1.80, .94), (.30, .19, .26), fx, n=24)
    k = np.linspace(pi * 1.12, pi * 1.88, 24)
    M.tube(np.array([[.24 * math.cos(q), .14 + .20 * math.sin(q), front(.24 * math.cos(q), .14 + .20 * math.sin(q)) + .01] for q in k]), .045, fx, 10)
    for o, L in ((-34, .72), (0, .92), (34, .72)):
        leaf2(M, (0, 1.14, .16), 90 + o, L, .20, -.4 * np.sign(o), .16, veins=0, fold=.45, vein=0, xf=fx, res=(30, 15), thick=.08)
    M.tube(spline([(-1.02, -.05, .30), (-1.38, -.50, .50), (-1.05, -.86, .66)], 24), np.linspace(.17, .13, 24), fx, 16)
    # its arm goes round behind the screen; the hand comes over the far shoulder
    M.tube(spline([(-2.35, .55, .62), (-1.75, 1.05, .50), (-.6, 1.55, .34), (.55, 1.78, .50), (1.02, 1.80, .92)], 60), np.linspace(.22, .17, 60), seg=18)
    M.ball((1.02, 1.66, 1.12), (.25, .22, .17), n=24)
    for o in (-.17, 0, .17):
        M.tube(spline([(.98 + o, 1.68, 1.16), (.92 + o * 1.25, 1.46, 1.27), (.88 + o * 1.35, 1.24, 1.24)], 14), np.linspace(.082, .068, 14), seg=12)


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
    puff = (.17 + .07 * noise2(a * 2.2, y * 1.1, 1)) * np.clip(quilt - .05 * (1 + noise2(a * 3, y * 2, 1)), 0, 1) ** .55 * np.sin(pi * t) ** .4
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
    block(M, rrect(8.6, 6.2, .38, 10), .31, (.05, .26), .0, 3, x, .45)
    F, z = M.fine, .29
    at = lambda px, py, h=z: chain(trs(px, py, h), x)
    F.text('Orders', .74, .10, at(-3.75, 2.32), 'segoeuib.ttf', .02, 'LEFT')
    F.plate([rrect(1.75, .62, .30, 9)], .12, .05, at(3.02, 2.32))
    F.text('New', .40, .05, at(3.02, 2.32, z + .11), 'segoeuib.ttf', .01, 'CENTER')
    for i, (n, s, v) in enumerate((('Fenton', 'Paid', '$240'), ('Big Rhonda', 'Open', '$1,180'), ('Pastor Dave', 'Paid', '$96'), ('Mitch Miller', 'Late', '$412'))):
        y = 1.05 - 1.08 * i
        q_ = np.linspace(-3.8, 3.8, 60); F.tube(np.c_[q_, y + .54 + .015 * np.sin(q_ * 2 + i), z + .045 + .02 * np.sin(q_ + i)], .030 + .010 * np.sin(q_ * 1.3 + 2 * i), x, 8, flat=1.4)
        F.ball((-3.42, y, z), (.27, .27, .12), x, n=22)
        F.text(n, .46, .07, at(-2.90, y), 'segoeui.ttf', .014, 'LEFT')
        F.plate([rrect(1.35, .56, .27, 9)], .09 if s != 'Paid' else .13, .04, at(.95, y))
        F.text(s, .34, .05, at(.95, y, z + (.08 if s != 'Paid' else .12)), 'segoeuib.ttf', .01, 'CENTER')
        F.text(v, .46, .07, at(3.75, y), 'segoeuib.ttf', .014, 'RIGHT')


def form(M):
    x = trs(0, 0, .22, rx=-1.2, ry=-3, rz=-6)
    block(M, rrect(5.0, 6.4, .42, 10), .35, (.05, .28), .0, 7, x, .45)
    F, z = M.fine, .33
    at = lambda px, py, h=z: chain(trs(px, py, h), x)
    F.text('New order', .62, .10, at(-1.98, 2.36), 'segoeuib.ttf', .02, 'LEFT')
    for lab, val, y in (('Customer', 'Michael Scott', 1.02), ('Amount', '$240', -.48)):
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


def hat(M):
    """A walker's straw hat with a pinched crown, hung on a broken stub by its own cord."""
    T = Tree(M, 23, [(-.5, -1.6, 4.3, 3.2), (4.0, 5.0, 1.9, 1.6)], (8.2, 6.4))
    C, r = T.main([(-8.2, 1.4), (-6.6, 2.5), (-4.6, 2.75), (-2.3, 3.3), (.2, 3.0), (2.4, 3.55), (4.5, 3.2), (6.3, 4.3), (7.3, 5.5)], .60, .13, knots=6)
    T.grow(C, r, (.14, .24, .36, .52, .62, .72, .82, .92), 0, 1.05)
    q = C[int(.80 * (len(C) - 1))]
    bird(M, (q[0], q[1] + .30), .90, -1, 0, 7, .10)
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
        k = k + sstep(3.45, 3.7, r_) * (.012 * np.sin(17 * a + 2 * np.sin(3 * a)) + .010 * np.sin(5 * a + 1)) + np.where(front, .095 * br * sstep(1.62, 1.50, r_) * sstep(.80, 1.12, r_), 0) / (r_ + .1)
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


def ts_bough(M):
    """TypeScript set down on a flowering bough, a bird beside it."""
    T = Tree(M, 41, [(1.35, 1.45, 2.35, 2.45), (-3.6, .9, 1.7, 2.2)], (8.3, 5.4))
    C, r = T.main([(-8.2, -2.7), (-6.6, -1.7), (-4.7, -1.55), (-2.6, -.85), (-.4, -1.05), (1.8, -.75), (3.9, -.95), (5.5, .1), (6.9, .5)], .50, .11, knots=6)
    T.grow(C, r, (.10, .20, .33, .46, .60, .72, .84, .93), 0, 1.0, leafy=.75)
    x = trs(1.35, 1.38, .16, rx=3, ry=-5, rz=5)
    M.plate([rrect(3.4, 3.4, .20, 8)], .42, .11, x)
    M.plate([rrect(3.4, 3.4, .20, 8), rrect(3.12, 3.12, .12, 8)[::-1]], .05, .02, chain(trs(z=.40), x))
    M.fine.text('TS', 2.1, .17, chain(trs(.38, -.68, .40), x), 'segoeuib.ttf', .04)
    q = C[int(.29 * (len(C) - 1))]
    bird(M, (q[0] - .1, q[1] + .42), .92, 1, 0, 1, .12)
    for t, o, R, k in ((.15, .30, .72, 1), (.52, -.45, .80, 2), (.90, .25, .70, 3)):
        q = C[int(t * (len(C) - 1))]
        wild_rose(M, (q[0], q[1] + o, q[2] + .26), R, (14 * o, 10), k)


def table_bough(M):
    """The orders sheet hung on two cords from an old limb, like a sign outside a workshop."""
    T = Tree(M, 77, [(0, .1, 5.6, 4.4)], (8.6, 7.2))
    C, r = T.main([(-8.8, 3.3), (-7.4, 4.5), (-5.4, 4.6), (-3.1, 5.35), (-.6, 5.0), (1.9, 5.5), (4.1, 5.0), (5.9, 5.7), (7.2, 5.5)], .60, .12, knots=7)
    T.grow(C, r, (.05, .14, .26, .40, .55, .70, .82, .93), 0, 1.0, leafy=.85)
    table(M)
    x = trs(0, 0, .22, rx=1.2, ry=1.8, rz=3)
    for sx in (-3.7, 3.55):
        e = x(np.array([[sx, 3.0, .30]]))[0]
        q = C[np.argmin(np.abs(C[:, 0] - e[0]))]
        M.ball((e[0], e[1] - .10, e[2] + .02), .13, n=18)
        M.tube(spline([(e[0], e[1] - .10, e[2] + .06), (e[0] + .02, (e[1] + q[1]) / 2, .60), (q[0], q[1] - .1, q[2] + .56), (q[0], q[1] + .46, q[2] + .10)], 60), .060, seg=10, disp=lambda t, a: .014 * np.sin(t * 130 + 2 * a))
    q = C[np.argmin(np.abs(C[:, 0] - 1.2))]
    bird(M, (q[0], q[1] + .36), .86, -1, 2, 9, .12)


def door(M):
    """707, read na-na, hung from a bough on two cords. Two birds keep each other company above it."""
    T = Tree(M, 63, [(-.6, -2.35, 3.5, 2.3), (-1.0, 2.9, 2.6, 1.9)], (8.4, 6.6))
    C, r = T.main([(8.4, 3.0), (6.8, 1.9), (5.0, 1.7), (2.9, .95), (.6, 1.05), (-1.8, .70), (-3.9, 1.0), (-5.6, .2), (-7.0, .3)], .56, .12, knots=6)
    T.grow(C, r, (.08, .18, .30, .42, .78, .88, .95), 0, 1.05)
    x = trs(-.6, -2.35, .26, rx=-3, ry=3, rz=-3)
    M.plate([rrect(5.2, 3.5, .42, 10)], .26, .10, x)
    M.plate([rrect(4.84, 3.14, .30, 10), rrect(4.66, 2.96, .22, 10)[::-1]], .07, .025, chain(trs(z=.23), x))
    M.fine.text('707', 2.15, .24, chain(trs(0, .42, .24), x), 'palab.ttf', .05, spacing=1.05)
    M.fine.text('ナナ', .92, .15, chain(trs(0, -.98, .24), x), 'YuGothB.ttc', .02, spacing=1.25)
    for sx in (-1, 1):
        e = x(np.array([[sx * 2.15, 1.45, .28]]))[0]
        M.lathe([(0, 0), (.15, 0), (.14, .05), (.09, .09), (0, .10)], chain(trs(rx=90), trs(sx * 2.15, 1.38, .24), x), 28)
        q = C[np.argmin(np.abs(C[:, 0] - e[0]))]
        M.tube(spline([(e[0], e[1] - .08, .52), (e[0] + .03 * sx, (e[1] + q[1]) / 2, .58), (q[0], q[1] - .1, q[2] + .46), (q[0], q[1] + .38, q[2] + .10)], 60), .062, seg=10, disp=lambda t, a: .014 * np.sin(t * 150 + 2 * a))
    for u, d, k in ((-2.15, 1, 2), (.35, -1, 3)):
        q = C[np.argmin(np.abs(C[:, 0] - u))]
        bird(M, (q[0], q[1] + .36), .92 if d > 0 else .84, d, 4 * d, k, .12)


def goblet(M, x, broken=False):
    """Our own footed glass: a faceted tulip bowl on a beaded stem, a strawberry sprig pressed into its side."""
    H_, nA = 4.75, 380
    A = np.linspace(0, 2 * pi, nA, endpoint=False)
    outer = spline(np.array([(1.12, .10), (.70, .26), (.30, .46), (.24, .78), (.34, .98), (.24, 1.16), (.42, 1.42), (.92, 1.86), (1.22, 2.55), (1.30, 3.35), (1.24, 4.10), (1.33, 4.75)]), 190)
    inner = spline(np.array([(1.19, 4.72), (1.10, 4.08), (1.15, 3.35), (1.06, 2.62), (.78, 2.05), (.0, 1.78)]), 90)
    prof = np.vstack([[(0, 0), (1.10, 0), (1.16, .04)], outer, [(1.31, 4.84), (1.24, 4.86), (1.18, 4.80)], inner])
    prof[-1, 0] = 0
    idx = np.arange(len(prof))[:, None]
    chip = np.zeros(nA)
    if broken:
        chip = np.interp(A, [.50, .70, .84, 1.02, 1.16, 1.34, 1.50, 1.66, 1.86, 2.02, 2.22, 2.40], [0, .52, .38, .95, .80, 1.62, 1.28, 1.40, .72, .82, .30, 0], 0, 0)
    cr = [np.array(c) for c in ([(1.34, 3.3), (1.28, 2.9), (1.42, 2.55), (1.30, 2.2), (1.40, 1.8)], [(1.28, 2.9), (.96, 2.70), (.84, 2.35), (.58, 2.2)], [(1.42, 2.55), (1.78, 2.42), (1.96, 2.10)],
                                  [(1.86, 4.0), (2.02, 3.55), (1.88, 3.2), (2.18, 2.9)], [(.84, 3.9), (.66, 3.5), (.78, 3.15)])] if broken else []

    def fn(P, a, t):
        P = P.copy()
        y0 = P[..., 1].copy()
        aa = np.broadcast_to(a, y0.shape)
        out = (idx > 2) & (idx < 193)
        f = np.abs(np.cos(aa * 6))
        k = out * (-.085 * (1 - f ** .8) * sstep(1.35, 1.8, y0) * sstep(3.05, 2.6, y0) + .030 * np.exp(-((y0 - 3.02) / .04) ** 2) + .030 * np.exp(-((y0 - 4.42) / .035) ** 2))
        k = k + out * .05 * np.cos(aa * 12) * sstep(.42, .2, y0) * sstep(.3, .9, np.hypot(P[..., 0], P[..., 2]))
        for c in cr:
            dd = poly_dist(aa * 1.2, y0, c * [1.2, 1], False)
            k = k - out * .080 * np.exp(-(dd / .026) ** 2)
        P[..., 1] = np.minimum(y0, H_ + .11 - chip[None] * (y0 > 2.0))
        rr = np.hypot(P[..., 0], P[..., 2]) + 1e-9
        for q in (0, 2):
            P[..., q] *= 1 + k / rr
        return P
    M.lathe(prof, x, nA, fn)
    R = lambda y: float(np.interp(y, outer[95:, 1], outer[95:, 0]))

    def on(px, py, lift=0.0):
        return (px, py, math.sqrt(max(.01, R(py) ** 2 - px * px)) + lift)
    if not broken:
        M.lathe([(0, 3.7), (1.10, 3.7), (1.10, 3.9), (0, 3.88)], x, 90)
        S = spline([on(-.95, 3.35, .02), on(-.45, 3.85, .03), on(.15, 3.55, .03), on(.62, 3.95, .03)], 60)
        berries, leaves = ((-.42, 3.42, .24, -8), (.30, 3.10, .27, 6), (.80, 3.52, .20, 14)), ((-.80, 3.66, 130), (-.10, 3.86, 78), (.62, 4.05, 40))
    else:
        S = spline([on(-1.12, 3.0, .02), on(-.85, 3.55, .03), on(-.62, 3.75, .03)], 40)
        berries, leaves = ((-.80, 3.10, .24, -6),), ((-.72, 3.85, 95),)
    M.tube(S, .045, x, 10)
    for px, py, s, rz in berries:
        strawberry(M, (0, 0, 0), s, -90 + rz, 0, chain(trs(ry=math.degrees(math.asin(max(-1, min(1, px / R(py)))))), trs(*on(px, py, .02)), x), .60, False)
    for px, py, an in leaves:
        for o in (0, 58, -58):
            leaf2(M, on(px, py, .02), an + o, .40, .13, 0, .04, 6, 3, .3, .05, xf=x, res=(26, 13), thick=.06, seed=int(an + o))


def glasses(M):
    """A pair that belongs together; one of them did not survive the evening."""
    goblet(M, chain(trs(0, -2.3, 0), trs(-1.75, .25, .66, rx=19, rz=5, s=1.18, zs=.35)))
    goblet(M, chain(trs(0, -2.3, 0), trs(1.75, .0, .66, rx=19, rz=-10, s=1.18, zs=.35)), True)
    rng = np.random.default_rng(8)
    for px, py, s, rz in ((3.55, -2.1, .52, 20), (4.35, -1.45, .36, 80), (3.05, -2.95, .34, 140), (4.45, -2.6, .30, 200), (3.65, -1.05, .24, 300), (5.05, -2.05, .18, 95), (3.75, -3.35, .16, 60)):
        poly = np.array([(-.55, -.42), (.10, -.62), (.62, -.30), (.42, .28), (.02, .92), (-.30, .30)]) + rng.uniform(-.12, .12, (6, 2))
        M.plate([poly * s], .11, .028, trs(px, py, .13, rx=rng.uniform(-22, 22), ry=rng.uniform(-22, 22), rz=rz))


def pond(M):
    """The water that parts the wall in two: palm island on one side, lotus on the other, a low bough drinking from it."""
    # island
    ox, oy = -6.6, .2
    M.ball((ox - .25, oy - 2.45, .02), (2.75, .46, .42), None, lambda D: .09 * noise(D, 2.2) + .04 * noise(D, 6), 70)
    M.ball((ox - .65, oy - 2.22, .04), (1.55, .66, .48), None, lambda D: .09 * noise(D, 2.6) + .04 * noise(D, 7), 60)
    C = spline([(ox - .80, oy - 2.1, .42), (ox - 1.05, oy - .8, .54), (ox - .65, oy + .75, .62), (ox + .25, oy + 2.1, .62)], 190)
    M.tube(C, np.linspace(.33, .18, 190) + .06 * np.exp(-np.linspace(0, 9, 190)), seg=24, disp=lambda t, a: .045 * ((t * 17 + .06 * np.sin(a)) % 1.0) - .02 + .012 * np.sin(9 * a))
    for i, (an, L, b) in enumerate(((174, 2.8, .95), (142, 2.8, .80), (102, 2.3, .55), (62, 2.6, -.75), (28, 3.0, -.95), (-6, 2.7, -.85), (207, 2.2, .75))):
        frond(M, (ox + .25, oy + 2.1), an, L, b, .98, 13, .55, .22, 58, .072, i, droop=.25, r=.065, t0=.10)
    for q in ((.12, 1.86), (.45, 1.9), (.30, 1.7)):
        M.ball((ox + q[0], oy + q[1], .74), .18, n=18)
    # long water, thickest under the island and the leaves
    rng = np.random.default_rng(4)
    for k, (a, b, y) in enumerate(((-9.6, -4.4, -2.75), (-6.0, -.9, -3.25), (-9.2, -6.9, -3.55), (-3.4, 1.2, -2.55), (-1.0, 2.6, -4.65), (1.4, 5.8, -5.05), (4.6, 9.4, -4.75), (6.9, 11.2, -2.55), (-7.4, -3.2, -5.15), (9.0, 11.6, -3.6), (-2.6, -.2, -5.35))):
        water(M, a, b, y, .15 + .05 * (k % 3), .10 + .03 * (k % 2), k)
    # pads, some floating, some pressed almost into the wall
    for i, (px, py, R, an, z, cu) in enumerate(((1.0, -3.0, 1.35, 40, .16, .10), (3.6, -3.85, 1.55, 200, .20, .12), (6.4, -3.1, 1.25, 330, .16, .12), (-1.6, -4.1, 1.10, 120, .14, .10), (8.9, -4.0, 1.20, 160, .14, .10), (-4.2, -4.5, .95, 20, .10, .06),
                                                 (4.9, -1.9, 1.15, 90, .03, .02), (.0, -1.75, .90, 250, .02, .02), (8.6, -1.7, 1.0, 20, .02, .02), (-9.4, -4.2, .85, 200, .06, .05))):
        pad(M, (px, py), R, an, .52, 0, z, cu, i)
        ripples(M, (px, py - .05), R, 2, .52, i)
    # lotus on their own stalks at three heights
    for px, py, qx, qy, R, an, k in ((2.6, -2.9, 2.2, 1.0, 1.75, 96, 1), (6.9, -2.6, 7.7, 2.6, 1.45, 74, 2), (5.0, -3.4, 5.1, -1.6, 1.35, 92, 3), (9.6, -3.5, 10.2, -.7, 1.05, 66, 4)):
        stem(M, [(px, py, .10), ((px + qx) / 2 + .35, (py + qy) / 2, .26), (qx - .03, qy, .30)], .105, .085)
        lotus(M, (qx, qy), R, an, .30, k * 7, .82 if k == 4 else 1.0)
    for px, py, qx, qy, an, L in ((4.2, -3.1, 4.5, 2.7, 82, 1.15), (.4, -2.9, -.4, .3, 108, .95)):
        stem(M, [(px, py, .08), ((px + qx) / 2 - .3, (py + qy) / 2, .22), (qx, qy, .28)], .080, .060)
        lotus_bud(M, (qx, qy), an, L)
    for px, py, qx, qy, R, an, k in ((1.4, -2.6, .3, 2.7, 1.35, 104, 1), (8.3, -2.8, 9.7, 1.4, 1.20, 70, 3)):
        stem(M, [(px, py, .08), ((px + qx) / 2 + .3, (py + qy) / 2, .22), (qx, qy - .1, .26)], .085, .065)
        cup_leaf(M, (qx, qy), R, an, .28, k)


def lilies(M):
    """A quieter corner of water for the lower wall."""
    for i, (px, py, R, an, z, cu) in enumerate(((-2.4, -1.4, 1.35, 60, .16, .12), (.5, -2.0, 1.15, 210, .15, .10), (2.9, -1.3, .95, 330, .10, .08), (-.4, -.75, .85, 140, .02, .02), (-4.2, -2.1, .8, 20, .04, .03))):
        pad(M, (px, py), R, an, .52, 0, z, cu, i + 4)
        ripples(M, (px, py - .05), R, 2, .52, i + 9)
    stem(M, [(-1.5, -1.3, .10), (-1.0, .1, .24), (-1.35, 1.0, .30)], .10, .08)
    lotus(M, (-1.35, 1.0), 1.55, 98, .30, 5)
    stem(M, [(1.4, -1.6, .10), (1.9, -.4, .22), (1.7, .5, .28)], .085, .065)
    lotus_bud(M, (1.7, .5), 78, 1.1)


PIECES = {
    'table_bough': (table_bough, 18.4, 17.6, 100000),
    'ts_bough': (ts_bough, 17.4, 11.6, 110000), 'door': (door, 17.6, 14, 125000), 'pond': (pond, 24.4, 13, 190000), 'lilies': (lilies, 11, 7, 55000),
    'vue': (vue, 8, 7.4, 16000), 'ts': (ts, 5.4, 5.4, 12000), 'vscode': (vscode, 7, 7, 16000), 'git': (git, 16, 12, 90000), 'companion': (companion, 17, 13, 105000),
    'pinia': (pinia, 7.4, 9, 60000), 'table': (table, 10.4, 7.8, 18000), 'form': (form, 7, 8, 16000), 'icons': (icons, 13, 17, 50000), 'guitar': (guitar, 14.4, 10.4, 60000),
    'tennis': (tennis, 14, 11, 60000), 'glasses': (glasses, 13.4, 13.0, 90000), 'hat': (hat, 17.4, 13.6, 110000), 'island': (island, 9.4, 9.6, 60000), 'swallows': (swallows, 8, 5, 16000)}
