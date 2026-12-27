from flora import *


# ------------------------------------------------------------------ guitar
def guitar(M):
    """Double-cutaway electric on the diagonal, cable looping round it. Silhouette: a slash."""
    F = M.fine
    x = trs(-2.95, -1.75, .34, rx=3, ry=-4, rz=-55, s=1.22)
    body = spline([(-.30, 1.28), (-.50, 1.12), (-.68, 1.28), (-.86, 1.72), (-1.08, 1.98), (-1.33, 1.86), (-1.44, 1.35), (-1.27, .7), (-1.17, .12),
                   (-1.36, -.55), (-1.60, -1.15), (-1.50, -1.75), (-1.0, -2.14), (-.1, -2.26), (.85, -2.12), (1.45, -1.62), (1.52, -1.0),
                   (1.24, -.35), (1.06, .18), (1.16, .7), (1.35, 1.1), (1.30, 1.45), (1.05, 1.54), (.78, 1.28), (.55, .98), (.34, .96), (.30, 1.25)], 260, True)
    # contoured slab: rounded edge, forearm bevel, horn relief
    def slab(X, Y):
        d = poly_dist(X, Y, body) * np.where(inside(X, Y, body), 1, -1)
        z = .54 * np.sqrt(np.clip(1 - np.clip(1 - d / .20, 0, 1) ** 2, 0, 1))
        z = z - .13 * sstep(.35, 1.1, -(X * .80 + Y * .60) - .55) * sstep(.0, .3, d)
        z = z - .08 * sstep(.45, .0, np.hypot(X + 1.16, Y - 1.7) - .1) * sstep(0, .2, d)
        return np.where(d > 0, z, -.3)
    M.patch(-1.75, 1.7, -2.4, 2.15, slab, .016, -.10, x)
    top = .53
    guard = spline([(-.36, 1.05), (-.62, .98), (-.84, 1.18), (-1.00, 1.42), (-1.10, 1.1), (-.98, .5), (-.88, .05), (-.80, -.42), (-.2, -.75),
                    (.45, -1.0), (.95, -1.55), (1.20, -1.45), (1.12, -.8), (.86, -.2), (.80, .3), (.92, .8), (1.02, 1.12), (.72, .95), (.45, .72), (.0, .8)], 160, True)
    F.plate([guard], .075, .03, chain(trs(z=top - .02), x))
    for i in (8, 26, 44, 60, 74, 88, 104, 122, 140):
        p = guard[i] * .955 + guard.mean(0) * .045
        F.ball((p[0], p[1], top + .055), (.034, .034, .018), x, n=8)
    for y, rz in ((.44, 0), (-.16, 0), (-.80, 13)):
        e = chain(trs(.0, y, top + .04, rz=rz), x)
        F.plate([rrect(1.06, .33, .16, 9)], .10, .045, e)
        for k in range(6):
            F.lathe([(0, 0), (.040, 0), (.040, .022), (0, .026)], chain(trs(rx=90), trs((k - 2.5) * .125, 0, .095), e), 12)
        for s in (-1, 1):
            F.ball((s * .475, 0, .10), (.030, .030, .015), e, n=8)
    F.plate([rrect(1.02, .50, .06)], .10, .03, chain(trs(0, -1.36, top - .01), x))
    for k in range(6):
        F.plate([rrect(.112, .30, .03)], .085, .025, chain(trs((k - 2.5) * .125, -1.33, top + .085), x))
        F.ball(((k - 2.5) * .125, -1.55, top + .10), (.032, .032, .02), x, n=8)
    for a, b in ((.62, -.60), (.84, -.98), (1.00, -1.34)):
        def flute(P, q, s):
            k = 1 + .055 * np.sign(np.sin(18 * q)) * (P[..., 1] < .13) * (P[..., 1] > .02)
            return P * np.stack([k, np.ones_like(k), k], -1)
        F.lathe(np.array([(0, 0), (.175, 0), (.170, .05), (.150, .11), (.128, .125), (.120, .21), (.105, .225), (0, .225)]), chain(trs(rx=90), trs(a, b, top + .05), x), 72, flute)
    F.tube(spline([(.40, -1.30, top + .12), (.50, -1.55, top + .36), (.46, -2.12, top + .40)], 30), np.r_[np.full(23, .030), np.linspace(.050, .064, 7)], x, 12)
    F.plate([rrect(.075, .34, .03)], .03, .01, chain(trs(.66, -.30, top + .05, rz=-20), x))
    F.tube(np.array([[.66, -.32, top + .06], [.70, -.27, top + .20]]), .036, x, 10)
    # neck
    n0, n1 = .84, 5.35
    M.plate([[(-.30, n0), (.30, n0), (.22, n1), (-.22, n1)]], .30, .07, chain(trs(z=.40), x))
    F.plate([[(-.285, n0), (.285, n0), (.205, n1), (-.205, n1)]], .06, .015, chain(trs(z=.675), x))
    fy = lambda i: -1.3 + 6.65 * 2 ** (-i / 12)
    for i in range(1, 22):
        if fy(i) > n0:
            hw = np.interp(fy(i), [n0, n1], [.28, .20])
            F.tube(np.array([[-hw, fy(i), .738], [hw, fy(i), .738]]), .016, x, 6)
        m = (fy(i) + fy(i - 1)) / 2
        if i in (3, 5, 7, 9, 12, 15, 17, 19) and m > n0:
            for o in ((-.09, .09) if i == 12 else (0,)):
                F.ball((o, m, .735), (.042, .042, .012), x, n=8)
    head = spline([(-.21, 5.3), (-.30, 5.55), (-.36, 5.95), (-.38, 6.5), (-.36, 7.0), (-.18, 7.30), (.12, 7.38), (.40, 7.18), (.44, 6.9), (.27, 6.66),
                   (.22, 6.3), (.24, 5.9), (.30, 5.62), (.21, 5.3)], 90, True)
    M.plate([head], .20, .055, chain(trs(z=.38), x))
    F.plate([rrect(.43, .06, .02)], .09, .02, chain(trs(0, 5.34, .70), x))
    for k in range(6):
        y = 5.62 + k * .255
        cxk = -.22 + .012 * k
        F.lathe([(0, 0), (.075, 0), (.070, .03), (.040, .04), (.036, .13), (.045, .15), (0, .155)], chain(trs(rx=90), trs(cxk, y, .57), x), 20)
        F.tube(np.array([[-.36, y, .47], [-.53, y, .47]]), .030, x, 8)
        F.plate([spline([(-.10, -.05), (-.02, -.085), (.09, -.07), (.12, 0), (.09, .07), (-.02, .085), (-.10, .05)], 24, True)], .055, .02, chain(trs(-.63, y, .445), x))
        a, b = (k - 2.5) * .125, (k - 2.5) * .070
        F.tube(np.array([[a, -1.30, top + .19], [a, -.3, .775], [b, 5.34, .795], [cxk, y, .66]]), .0095 + .0022 * (5 - k), x, 6)
    # cable leaves the body and draws two loops
    C = spline([(-4.95, -2.95, .42), (-5.55, -3.6, .26), (-4.6, -4.35, .14), (-2.6, -4.25, .13), (-.6, -3.6, .15), (1.6, -3.3, .16), (3.4, -3.75, .15), (4.9, -3.2, .15), (4.75, -1.9, .20),
                (3.45, -1.75, .30), (2.75, -2.75, .34), (3.6, -3.75, .30), (5.0, -4.05, .16), (5.8, -3.1, .13)], 420)
    M.tube(C, .105, seg=16)
    d = math.degrees(math.atan2(*(C[-1] - C[-6])[1::-1]))
    j = chain(trs(rz=d - 90), trs(C[-1][0], C[-1][1], .22))
    F.lathe([(0, 0), (.12, 0), (.15, .10), (.19, .14), (.20, .62), (.17, .68), (.085, .70), (.085, 1.02), (.065, 1.05), (.065, 1.10), (.085, 1.13), (.05, 1.24), (0, 1.26)], j, 40,
            lambda P, a, s: P * np.stack([1 + .04 * np.sign(np.sin(20 * a)) * ((P[..., 1] > .2) & (P[..., 1] < .56))] * 1 + [np.ones(P.shape[:2])] + [1 + .04 * np.sign(np.sin(20 * a)) * ((P[..., 1] > .2) & (P[..., 1] < .56))], -1))
    # picks
    pick = spline([(0, -.42), (.30, .06), (.36, .30), (0, .40), (-.36, .30), (-.30, .06)], 50, True)
    for px, py, rz, s in ((.35, -2.25, 24, 1.0), (1.25, -2.05, -38, .82), (1.75, 3.55, 160, .9)):
        M.plate([pick * s], .13, .05, trs(px, py, .08, rx=8, ry=-10, rz=rz))
    # flowers cut from one garden: a trumpet pair above, two dahlias
    stem(M, [(-5.6, .35, .03), (-5.4, 1.6, .16), (-4.55, 2.35, .22)], .10, .07)
    bell(M, (-4.55, 2.35), 48, 2.0, .85, .42, 1)
    stem(M, [(-5.35, 1.4, .12), (-3.6, 1.55, .16), (-2.45, 2.55, .22), (-1.95, 3.0, .24)], .08, .06)
    bell(M, (-1.95, 3.0), 36, 1.55, .66, .36, 2)
    stem(M, [(-3.2, 1.75, .12), (-3.0, 3.0, .14), (-2.75, 3.75, .16)], .055, .04)
    bud(M, (-2.75, 3.75), 78, .75)
    stem(M, [(3.05, -1.15, .03), (4.0, -.95, .14), (4.85, .1, .2)], .08, .06)
    for q, an, L, b in (((-5.45, 1.0), 205, 1.3, -.5), ((-3.75, 1.5), -28, 1.35, .5), ((-2.5, 2.45), 130, 1.0, .4), ((3.75, -1.0), 118, 1.10, -.5), ((4.35, -.65), -18, 1.10, .5)):
        leaf2(M, (*q, .15), an, L, .30, b, .32, 0, seed=int(L * 9))
    dahlia(M, (5.05, .55, .42), 1.18, (12, 10), 4)


# ------------------------------------------------------------------ tennis
def laurel(M, R, a0, a1, n, c=(0, 0), ry=.92, sd=0):
    a = np.radians(np.linspace(a0, a1, 90))
    C = np.c_[c[0] + R * np.cos(a), c[1] + R * ry * np.sin(a), .10 + .10 * np.sin(np.linspace(0, pi, 90))]
    M.tube(C, np.linspace(.105, .045, 90), seg=14)
    for i, t in enumerate(np.linspace(.04, .98, n)):
        k = int(t * 89)
        d = math.degrees(math.atan2(*(C[min(k + 1, 89)] - C[max(k - 1, 0)])[1::-1]))
        for s in (-1, 1):
            leaf2(M, C[k], d + s * 34, 1.28 - .30 * t, .235, -s * .45, .30 + .10 * (i % 2), veins=8, fold=.22, seed=i, res=(40, 17), vein=.07)
        if i % 3 == 1:
            for s in (-1, 1):
                q = C[k] + np.array([math.cos(math.radians(d + s * 75)), math.sin(math.radians(d + s * 75)), 0]) * .34
                M.tube(np.array([C[k], q]), .03, seg=8)
                M.ball((q[0], q[1], .26), (.125, .15, .125), n=16)
    leaf2(M, C[-1], d, .95, .20, 0, .25, veins=8, res=(40, 17))


def tennis(M):
    """Racket through a victor's wreath, court net behind. Silhouette: a circle crossed by a diagonal."""
    F = M.fine
    # net, almost dissolved into the wall
    top = lambda q: -1.05 - .35 * np.sin((q + 6.0) / 12.0 * pi)
    qx = np.linspace(-6.0, 6.0, 41)
    for i, q in enumerate(qx):
        e = sstep(6.1, 4.3, abs(q))
        yy = np.linspace(top(q), -3.55, 30)
        M.tube(np.c_[np.full(30, q) + .03 * np.sin(yy * 3 + i), yy, np.full(30, .015)], .034 * (.35 + .65 * e) * (.5 + .5 * sstep(-3.55, -2.7, yy)), seg=8)
    for k in range(1, 9):
        q = np.linspace(-6.0, 6.0, 120)
        M.tube(np.c_[q, top(q) - .29 * k, np.full(120, .018)], .034 * (.35 + .65 * sstep(6.1, 4.3, np.abs(q))) * (1 - .07 * k), seg=8)
    q = np.linspace(-6.05, 6.05, 140)
    S = np.stack([np.repeat(q[:, None], 9, 1), top(q)[:, None] + np.linspace(-.17, .17, 9)[None], np.full((140, 9), .07) + .012 * np.sin(q * 9)[:, None]], -1)
    M.shell(S, .07)
    laurel(M, 4.55, -97, -246, 15, (.05, -.05), .92, 1)
    laurel(M, 4.55, -83, 66, 15, (.05, -.05), .92, 2)
    # ribbon tying the wreath
    K = np.array([.05, -4.22])
    for s in (-1, 1):
        ribbon(M, spline([(K[0], K[1], .35), (K[0] + s * .75, K[1] + .42, .42), (K[0] + s * 1.25, K[1] + .05, .36), (K[0] + s * .70, K[1] - .22, .34), (K[0], K[1], .35)], 80), lambda t: .15 + .10 * np.sin(pi * t), lambda t, s=s: s * .9 * np.sin(2 * pi * t), 3, .07, .02)
        ribbon(M, spline([(K[0], K[1], .34), (K[0] + s * .55, K[1] - .50, .28), (K[0] + s * 1.35, K[1] - .55, .20), (K[0] + s * 2.0, K[1] - .85, .14)], 80), lambda t: .13 + .10 * t, lambda t, s=s: s * .7 * np.sin(5 * t), 4, .07, .02)
    M.ball((K[0], K[1], .42), (.22, .27, .18), None, lambda D: .08 * np.sin(D[..., 0] * 9))
    # racket
    x = trs(.55, 1.0, .50, rx=-4, ry=6, rz=-36)
    a = np.linspace(0, 2 * pi, 220, endpoint=False)
    A, B = 2.42, 3.02
    hoop = np.c_[A * np.cos(a), B * np.sin(a) * (1 + .04 * np.sin(a)), np.zeros(220)]
    M.tube(hoop, .20, x, 24, disp=lambda t, q: .030 * np.cos(4 * q) - .022 * np.exp(-(np.sin(q) / .16) ** 2) * (np.cos(q) > 0), closed=True, flat=1.2)
    gx = np.linspace(-1, 1, 16) * 2.05
    gy = np.linspace(-1, 1, 19) * 2.62
    for i, c in enumerate(gx):
        h = B * math.sqrt(1 - (c / A) ** 2) - .05
        t = np.linspace(-h, h, 96)
        F.tube(np.c_[np.full(96, c), t, .024 * np.cos((t - gy[0]) / (gy[1] - gy[0]) * pi) * (-1) ** i], .0165, x, 6)
    for j, c in enumerate(gy):
        h = A * math.sqrt(max(0, 1 - (c / (B * 1.0)) ** 2)) - .05
        t = np.linspace(-h, h, 80)
        F.tube(np.c_[t, np.full(80, c), -.024 * np.cos((t - gx[0]) / (gx[1] - gx[0]) * pi) * (-1) ** j], .0165, x, 6)
    F.text('24', 3.0, .24, chain(trs(0, -.02, .02, rz=28), x), 'palab.ttf', .06)
    for s in (-1, 1):
        M.tube(spline([(s * 1.42, -2.40, 0), (s * 1.02, -3.0, 0), (s * .52, -3.75, 0), (s * .16, -4.35, 0), (s * .12, -4.7, 0)], 60), np.linspace(.15, .18, 60), x, 18, disp=lambda t, q: .018 * np.cos(4 * q))
    M.tube(spline([(-1.0, -2.98, 0), (-.4, -3.12, 0), (.4, -3.12, 0), (1.0, -2.98, 0)], 30), .13, x, 16)
    n = 260
    t = np.linspace(0, 1, n)
    y = -4.45 - 2.45 * t
    wrap = (t * 13) % 1.0
    M.tube(np.c_[np.zeros(n), y, np.zeros(n)], .235 + .075 * sstep(.93, .985, t) + .045 * np.exp(-((t - .02) / .018) ** 2), x, 32,
           disp=lambda q, k: .050 * (((q * 13 + k / (2 * pi)) % 1.0) ** 2.2) * (q > .04) * (q < .93) + .014 * np.cos(8 * k), flat=.86)
    # balls
    s = np.linspace(0, 2 * pi, 420)
    base = np.c_[.76 * np.cos(s) + .24 * np.cos(3 * s), .76 * np.sin(s) - .24 * np.sin(3 * s), 2 * math.sqrt(.76 * .24) * np.sin(2 * s)]
    def ball(c, r, rot, sq=.68):
        seam = base @ euler(*rot).T
        def felt(D):
            d = np.full(D.shape[:-1], 9.0)
            for q in seam[::3]:
                d = np.minimum(d, ((D - q) ** 2).sum(-1))
            return -.060 * np.exp(-d / .0022) + .022 * np.exp(-(np.sqrt(d) - .085) ** 2 / .0006) + .020 * noise(D, 16) * (d > .006) + .012 * noise(D, 31)
        M.ball(c, (r, r, r * sq), None, felt, 110)
    ball((4.05, -2.55, .56), 1.12, (28, 34, 15))
    ball((5.35, -3.75, .34), .68, (-40, 10, 70))


# ------------------------------------------------------------------ ring
def ring(M):
    """A heavy, plain, softly rounded gold band on its chain above cold peaks. Silhouette: a pendulum."""
    # moon and clouds
    M.lathe([(0, 0), (3.35, 0), (3.35, .02), (3.26, .055), (0, .055)], chain(trs(rx=90), trs(.1, 1.05, -.005)), 160)
    for px, py, L, k in ((-4.75, 2.35, 1.5, 0), (-4.25, 2.05, 1.7, 1), (-4.95, 1.75, 1.1, 2), (4.75, 1.65, 1.5, 3), (4.35, 1.35, 1.8, 4), (5.0, 1.05, 1.1, 5), (-3.9, -.35, 1.0, 6), (4.2, -.45, 1.0, 7)):
        q = np.linspace(-1, 1, 100)
        M.tube(np.c_[px + L * q, py + .05 * np.sin(q * 4 + k), np.full(100, -.015)], .085 * np.cos(q * pi / 2) ** .7 + .004, seg=12)
    # band: classic court profile, twice as wide as thick
    x = trs(.1, 1.05, .72, 50, 0, 17, s=1.10, zs=.34)
    R, w, h = 2.22, .50, .27
    a = np.linspace(0, 2 * pi, 460, endpoint=False)
    q = np.linspace(0, 2 * pi, 80, endpoint=False)
    cq, sq = np.cos(q), np.sin(q)
    ex = np.sign(cq) * np.abs(cq) ** .95
    ey = np.sign(sq) * np.abs(sq) ** .80
    rr = R + np.where(ex > 0, ex * h, ex * h * .45)
    P = np.stack([rr[None] * np.cos(a)[:, None], rr[None] * np.sin(a)[:, None], np.repeat((ey * w)[None], 460, 0)], -1)
    M.grid(P, x, wrap_u=True, wrap_v=True)
    # a single fine engraved vine with ginkgo fans, raised as hairlines
    def on(aa, v):
        r = R + h * (1 - (np.abs(v) / w) ** 2.4) ** .5 + .006
        return np.stack([r * np.cos(aa), r * np.sin(aa), v], -1)
    aa = np.linspace(0, 2 * pi, 700)
    M.fine.tube(on(aa, .13 * np.sin(aa * 14))[:-1], .015, x, 6, closed=True)
    for i in range(28):
        c = (i + .5) * 2 * pi / 28
        s = 1 if i % 2 == 0 else -1
        for f in (-.55, -.2, .2, .55):
            t = np.linspace(0, 1, 8)
            M.fine.tube(on(c + .075 * f * t * 1.6, s * (.125 - .30 * t * math.cos(f) * .95)), np.linspace(.008, .016, 8), x, 6)
    # chain, each link modelled
    path = spline([(-4.4, 4.95, .12), (-3.2, 4.05, .16), (-1.75, 3.35, .28), (-.85, 3.00, .62), (-.42, 2.55, 1.06), (.16, 2.62, 1.08), (.85, 3.20, .62), (2.0, 3.85, .28), (3.3, 4.35, .16), (4.2, 5.05, .12)], 73)
    T = np.gradient(path, axis=0)
    s = np.linspace(0, 2 * pi, 28, endpoint=False)
    for i, (p, d) in enumerate(zip(path, T)):
        M.fine.tube(np.c_[.150 * np.cos(s) + .035 * np.sign(np.cos(s)), .088 * np.sin(s), 0 * s], .034, chain(trs(rx=12 if i % 2 else 74), trs(rz=math.degrees(math.atan2(d[1], d[0]))), trs(*p)), 8, closed=True)
    # peaks: every summit has a crooked ridge line, a lit face and a shadow face
    rng = np.random.default_rng(6)
    def range_(peaks, base, z0, relief, sd):
        def f(X, Y, z):
            for cx, topy, wl, wr in peaks:
                t = np.clip((topy - Y) / (topy - base), 0, 1.6)
                spine = cx + .30 * (noise2(Y * 1.0, Y * 0 + cx, 1.5, sd) - noise2(np.float64(topy), np.float64(cx), 1.5, sd)) + .10 * noise2(Y, Y * 0 + cx, 5, sd) * sstep(0, .2, t)
                dx = X - spine
                rough = .11 * noise2(X * 1.6, Y * 1.6, 1.3, sd) + .045 * noise2(X, Y, 5.5, sd)
                W_ = np.where(dx < 0, wl, wr) * (t ** .92) * (1 + rough)
                u = np.abs(dx) / np.maximum(W_, 1e-3)
                ins = sstep(1.03, .96, u) * (Y < topy)
                # gullies run down and away from the spine
                g = 1 - np.abs(np.sin(((topy - Y) * 1.25 - np.abs(dx) * 1.05 + .45 * noise2(X, Y, 1.3, sd + cx)) * 3.1 + (dx > 0) * 1.3))
                face = z0 + relief * np.clip(1 - u, 0, 1) ** .85 * (.55 + .6 * t) + .20 * g ** 1.3 * sstep(.05, .5, t) * sstep(1.0, .75, u) * sstep(0, .22, u) + .025 * noise2(X, Y, 9, sd)
                z = z + (np.maximum(face, z) - z) * ins
            return z
        return f
    far = range_([(-4.6, -.95, 1.5, 1.4), (-2.5, -1.15, 1.3, 1.5), (2.9, -.95, 1.6, 1.4), (4.9, -1.35, 1.3, 1.3)], -3.0, .06, .22, 1)
    mid = range_([(-3.55, -1.85, 1.8, 1.7), (.25, -1.35, 2.3, 2.5), (3.75, -1.95, 1.9, 1.8)], -3.7, .16, .50, 4)
    near = range_([(-5.0, -3.0, 1.3, 1.5), (-1.95, -2.95, 1.8, 1.7), (1.95, -2.85, 1.8, 1.9), (4.95, -3.10, 1.4, 1.3)], -4.3, .28, .46, 9)
    def land(X, Y):
        z = near(X, Y, mid(X, Y, far(X, Y, np.full(X.shape, -.12))))
        mist = np.maximum(.10 + .10 * noise2(X * .6, Y * 2.2, 1.3) + .07 * np.sin(Y * 9 + 2 * np.sin(X * .9)), 0)
        k = sstep(-3.15, -4.35, Y + .18 * np.sin(X * 1.3) + .1 * np.sin(X * 3.1))
        z = z * (1 - k) + mist * k
        e = sstep(-6.5, -4.9, X) * sstep(6.5, 4.9, X) * sstep(-4.95, -4.2, Y)
        return np.where(z > -.02, z * e - .02 * (1 - e), z)
    M.patch(-6.5, 6.5, -4.95, -.7, land, .024)


# ------------------------------------------------------------------ room 707
def strawberry(M, c, s=.55, ang=-90, seed=0, xf=None, sq=.72, stalk=True):
    """Tapered fruit; every seed sits in its own pit."""
    t = np.linspace(0, 1, 90)[:, None]
    a = np.linspace(0, 2 * pi, 140, endpoint=False)[None]
    prof = lambda t: .93 * np.sin(pi * np.clip(t, 0, 1) ** .60) ** .74 * (1 - .24 * t)
    hy = lambda t: .98 - 2.45 * t - .20 * np.exp(-(t / .08) ** 2)
    x = chain(trs(rz=ang + 90, s=s), trs(c[0], c[1], c[2], zs=sq))
    if xf is not None:
        x = chain(x, xf)
    rows = 9
    row = np.clip(np.round(t * rows), 1, rows - 1)
    cnt = 11
    k = a * cnt / (2 * pi) + .5 * (row % 2)
    d = ((k - np.round(k)) / .30) ** 2 + ((t * rows - row) / .34) ** 2
    r = prof(t) * (1 + .03 * np.cos(5 * a) * (1 - t)) - .085 * np.exp(-d) * sstep(.05, .15, t) * sstep(.99, .88, t)
    M.grid(np.stack([np.maximum(r, 0) * np.sin(a), hy(t) * np.ones_like(a), np.maximum(r, 0) * np.cos(a)], -1), x, wrap_v=True)
    for j in range(1, rows):
        tt = j / rows
        for i in range(cnt):
            th = 2 * pi * (i - .5 * (j % 2)) / cnt
            if math.cos(th) < .05:
                continue
            rr = float(prof(tt)) - .045
            M.fine.ball((rr * math.sin(th), float(hy(tt)), rr * math.cos(th)), (.036, .068, .036), x, n=6)
    for i, an in enumerate((-90, -48, -132, -12, 192, 30, 150)):
        leaf2(M, (0, .93, .34 - .02 * i), an, .84, .17, .5 * np.sign(an + 90) if an != -90 else .1, .34, veins=2, fold=.3, seed=i, xf=x, thick=.10, res=(24, 11), vein=.03)
    if stalk:
        M.tube(spline([(0, .85, .25), (.07, 1.35, .36), (.02, 2.05, .25)], 24), .075, x, 12)


def trifoliate(M, p, ang, s=1.0, z=.2, seed=0):
    """Real strawberry leaf: three saw-edged leaflets on one stalk."""
    d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
    q = (p[0] + d[0] * .42 * s, p[1] + d[1] * .42 * s)
    M.tube(spline([(p[0], p[1], .08), (p[0] + d[0] * .2 * s - d[1] * .05, p[1] + d[1] * .2 * s + d[0] * .05, z), (*q, z + .04)], 20), .048, seg=10)
    for o, L in ((0, 1.10), (68, .96), (-68, .96)):
        leaf2(M, (*q, z + (.05 if o == 0 else 0)), ang + o, L * s, .43 * s, -.25 * np.sign(o), .26 * s, 9, 7, .20, .09, .62, seed=seed + o, res=(72, 31), vein=.10)


def tumbler(M, x, broken=False):
    """Thick pressed glass: fluted foot, rolled lip, strawberries standing proud of the wall."""
    H_, r0, r1 = 3.7, .96, 1.32
    nA = 360
    A = np.linspace(0, 2 * pi, nA, endpoint=False)
    rng = np.random.default_rng(3)
    chip = np.zeros(nA)
    if broken:
        kx = np.array([.18, .42, .60, .78, .95, 1.10, 1.24, 1.40, 1.58, 1.74, 1.92, 2.10, 2.30, 2.46])
        ky = np.array([0, .30, .22, .72, .58, 1.18, 1.52, 1.22, .86, .98, .48, .55, .16, 0])
        chip = np.interp(A, kx, ky, 0, 0)
    cracks = [np.array(c) for c in ([(1.24, 2.25), (1.30, 1.85), (1.18, 1.50), (1.36, 1.12), (1.27, .72), (1.40, .30), (1.36, .06)], [(1.30, 1.85), (1.62, 1.66), (1.78, 1.30), (2.08, 1.12), (2.22, .78)],
              [(1.18, 1.50), (.92, 1.34), (.80, .98), (.52, .80), (.44, .52)], [(1.62, 1.66), (1.86, 1.92), (2.20, 1.95), (2.48, 2.20)], [(.80, .98), (.98, .66), (.90, .34)],
              [(1.10, 2.52), (.86, 2.12), (.56, 2.02), (.36, 1.66)], [(1.36, 1.12), (1.62, .92), (1.66, .56), (1.86, .32)], [(1.78, 1.30), (1.72, 1.02), (1.62, .92)])] if broken else []
    n1, n2 = 120, 60
    prof = np.vstack([np.c_[np.linspace(0, r0 - .08, 10), np.zeros(10)], [[r0 - .03, .02]], np.c_[np.linspace(r0, r1, n1), np.linspace(.07, H_, n1)],
                      [[r1 + .035, H_ + .03], [r1 + .03, H_ + .09], [r1 - .05, H_ + .13], [r1 - .13, H_ + .09], [r1 - .15, H_]],
                      np.c_[np.linspace(r1 - .16, r0 - .12, n2), np.linspace(H_ - .05, .55, n2)], [[0, .50]]])
    lo, hi = 11, 11 + n1
    idx = np.arange(len(prof))[:, None]
    def fn(P, a, t):
        P = P.copy()
        y0 = P[..., 1].copy()
        aa = np.broadcast_to(a, y0.shape)
        outer = (idx >= lo) & (idx < hi)
        k = np.zeros_like(y0)
        fl = np.abs(np.sin(aa * 9)) ** .7
        k += outer * .075 * (fl - .55) * sstep(1.12, 1.02, y0 - .16 * fl) * sstep(.02, .16, y0)
        for h_, w_, g_ in ((1.34, .035, .035), (1.44, .022, .022), (3.32, .030, .032)):
            k += outer * g_ * np.exp(-((y0 - h_) / w_) ** 2)
        for c in cracks:
            d = poly_dist(aa * 1.15, y0, c * [1.15, 1], False)
            k -= outer * .085 * np.exp(-(d / .024) ** 2)
            side = noise2(aa * 1.5, y0 * 1.2, 1.0, 2.2)
            k += outer * .018 * side * np.exp(-(d / .30) ** 2)
        P[..., 1] = np.minimum(y0, np.maximum(H_ + .13 - chip[None], .7))
        rr = np.hypot(P[..., 0], P[..., 2]) + 1e-9
        for q in (0, 2):
            P[..., q] *= 1 + k / rr
        return P
    M.lathe(prof, x, nA, fn)
    # what is left of the drink
    lv = 3.22 if not broken else 1.15
    rl = np.interp(lv, [0, H_], [r0, r1]) - .12
    M.lathe([(0, lv - .2), (rl, lv - .2), (rl, lv), (rl * .9, lv - .03), (0, lv - .03)], x, 90)
    if not broken:
        for px, pz, ry, rx in ((-.35, .20, 20, 25), (.42, -.10, 50, -15)):
            M.plate([rrect(.72, .72, .12)], .62, .10, chain(trs(z=-.31), trs(rx=rx, ry=ry), trs(px, lv + .10, pz), x))
    spots = [(-.52, 2.62, .33, 12), (.40, 2.42, .40, -10), (.98, 2.72, .27, 8), (-.98, 2.20, .27, -8), (-.12, 1.88, .26, 0)] if not broken else [(-.60, 2.55, .33, 12), (-.98, 1.95, .26, -6), (1.02, 2.10, .27, 10)]
    for i, (px, py, s, rz) in enumerate(spots):
        r = np.interp(py, [0, H_], [r0, r1])
        strawberry(M, (0, 0, 0), s, -90 + rz, i, chain(trs(ry=math.degrees(math.asin(px / r))), trs(px, py, math.sqrt(r * r - px * px) + .03), x), .62, False)


def room(M):
    """Two glasses on a lace cloth, one of them broken, under the number on the door. Silhouette: a wreath with a door in it."""
    # lace runner on the ledge
    def lace(X, Y):
        bow = .20 * (1 - (X / 5.4) ** 2)
        v = Y - bow
        cell = .56
        u = (X / cell + .5) % 1.0 - .5
        n_ = np.floor(X / cell + .5)
        scallop = np.hypot(u * cell, np.minimum(v + 3.92, 0)) - .292          # rounded hem
        body = np.maximum(np.maximum(-3.92 - v, v + 2.95), np.abs(X) - 5.04)
        d = np.minimum(body, np.maximum(scallop, np.abs(X) - 5.04 - .29))
        z = .17 * sstep(.02, -.05, d) + .035 * np.exp(-((d + .055) / .028) ** 2)
        hole = np.full(X.shape, 9.0)
        for k in range(5):                                                      # eyelets follow every scallop
            b = pi + (k + .5) * pi / 5
            hole = np.minimum(hole, np.hypot(u * cell - .185 * math.cos(b), v + 3.92 - .185 * math.sin(b)) - .030)
        hole = np.minimum(hole, np.hypot(u * cell, v + 3.90) - .060)
        for k in range(6):                                                      # six-petal flower in every other cell
            b = k * pi / 3 + pi / 6
            px, py = u * cell - .150 * math.cos(b), v + 3.47 - .150 * math.sin(b)
            al, ac = px * math.cos(b) + py * math.sin(b), -px * math.sin(b) + py * math.cos(b)
            hole = np.where(n_ % 2 == 0, np.minimum(hole, (np.hypot(al / .085, ac / .046) - 1) * .046), hole)
        hole = np.where(n_ % 2 == 1, np.minimum(hole, (np.abs(u * cell) / .10 + np.abs(v + 3.47) / .20 - 1) * .08), hole)
        z = z * sstep(-.012, .022, hole) + .028 * np.exp(-((hole - .035) / .022) ** 2) * (d < -.03)
        z = z + .030 * np.exp(-((v + 3.13) / .030) ** 2) * (d < -.03) * (.7 + .3 * np.sin(X * 46))
        z = z + .022 * np.sin(X * 1.7 + .6 * np.sin(v * 3)) * (d < 0)
        return np.where(z > .012, z, -.1)
    M.patch(-5.45, 5.45, -4.45, -2.6, lace, .0155)
    tumbler(M, chain(trs(0, -1.85, 0), trs(-2.05, -1.15, .64, rx=21, rz=5, s=1.10, zs=.35)), False)
    tumbler(M, chain(trs(0, -1.85, 0), trs(1.75, -1.35, .64, rx=21, rz=-11, s=1.10, zs=.35)), True)
    # shards: curved, wedge-edged, some standing
    rng = np.random.default_rng(8)
    for px, py, s, rz in ((3.75, -3.15, .62, 20), (4.55, -2.55, .40, 80), (3.15, -3.75, .40, 140), (4.75, -3.55, .34, 200), (3.75, -2.30, .28, 300), (2.55, -3.62, .24, 30), (5.3, -3.05, .22, 95), (4.2, -4.05, .20, 10), (3.45, -4.25, .15, 60)):
        poly = np.array([(-.55, -.42), (.10, -.62), (.62, -.30), (.42, .28), (.02, .92), (-.30, .30)]) + rng.uniform(-.12, .12, (6, 2))
        M.plate([poly * s], .11, .028, trs(px, py, .19, rx=rng.uniform(-24, 24), ry=rng.uniform(-24, 24), rz=rz))
    # number plate, screwed on
    x = trs(.10, 3.25, .20, rx=-5, ry=2, rz=-2)
    F = M.fine
    M.plate([rrect(4.5, 2.05, .46, 10)], .24, .10, x)
    F.plate([rrect(4.16, 1.71, .34, 10), rrect(4.02, 1.57, .27, 10)[::-1]], .055, .02, chain(trs(z=.215), x))
    F.text('707', 1.72, .23, chain(trs(0, -.02, .20), x), 'palab.ttf', .05, spacing=1.06)
    for sx in (-1, 1):
        F.lathe([(0, 0), (.125, 0), (.12, .035), (.08, .058), (0, .062)], chain(trs(rx=90), trs(sx * 1.80, 0, .225), x), 28)
        F.tube(np.array([[sx * 1.80 - .07, -.045, .288], [sx * 1.80 + .07, .045, .288]]), .013, x, 6)
        for sy in (-1, 1):
            leaf2(M, (sx * 1.66, sy * .60, .22), -90 * sy + sx * sy * 90 + (0 if sx > 0 else 0), .01 + .42, .09, 0, .03, veins=3, xf=x, res=(18, 9))
    # strawberry runners: slender, few, and they frame
    L = stem(M, [(-3.2, -4.55, .03), (-4.8, -3.9, .14), (-5.65, -2.3, .20), (-5.55, -.4, .20), (-5.0, 1.4, .20), (-4.1, 2.75, .18), (-3.1, 3.55, .14)], .095, .05, 150)
    R = stem(M, [(5.95, -1.7, .03), (5.75, -.2, .16), (5.35, 1.4, .20), (4.5, 2.7, .18), (3.5, 3.45, .14)], .085, .05, 130)
    for C, items in ((L, ((.17, 198, .98), (.36, 168, 1.0), (.58, 150, .95), (.80, 128, .90), (.99, 62, .82))), (R, ((.22, 12, .92), (.50, 24, .95), (.75, 50, .90), (.99, 118, .80)))):
        for i, (t, an, s) in enumerate(items):
            trifoliate(M, C[int(t * (len(C) - 1))], an, s, .20, i)
    for C, t, s, dx in ((L, .28, .50, .55), (L, .52, .56, .55), (L, .76, .50, .30), (R, .36, .52, -.45), (R, .66, .48, -.30)):
        p = C[int(t * (len(C) - 1))]
        q = (p[0] + dx, p[1] - .62 * s)
        M.tube(spline([p, (p[0] + dx * .7, p[1] + .22, .30), (q[0], q[1] - .1, .42)], 30), .042, seg=10)
        strawberry(M, (q[0], q[1] - 1.05 * s, .44), s, -90 + dx * 14, int(t * 50), stalk=False)
    for C, t, r, off in ((L, .06, .56, (.0, .25)), (L, .44, .60, (-.55, -.1)), (L, .90, .52, (-.35, .45)), (R, .12, .52, (-.35, .1)), (R, .86, .56, (.45, .35))):
        p = C[int(t * (len(C) - 1))]
        wild_rose(M, (p[0] + off[0], p[1] + off[1], .40), r, (10, 10 * off[0]), int(t * 99))
    for C, t, an in ((L, .67, 172), (R, .60, -18), (L, .12, 262)):
        bud(M, C[int(t * (len(C) - 1))], an, .42)


# ------------------------------------------------------------------ straw hat
def hat(M):
    """A plaited sun hat carried by a breaking sea. Silhouette: an S."""
    x = trs(-.35, 1.05, .82, rx=50, rz=10, s=1.18, zs=.30)
    crown = [(0, 1.66), (.55, 1.63), (1.05, 1.46), (1.38, 1.10), (1.52, .60), (1.60, .12)]
    brim = [(1.85, -.02), (2.5, .02), (3.1, .10), (3.55, .02)]
    n = 420
    top = spline(np.array(crown + brim), n)
    tn = np.gradient(top, axis=0)
    tn /= np.linalg.norm(tn, axis=1, keepdims=True)
    bot = (top + np.c_[tn[:, 1], -tn[:, 0]] * .15)[::-1]
    bot[-1, 0] = 0
    prof = np.vstack([top, bot])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(top, axis=0), axis=1))]
    D = np.r_[d, d[::-1]]
    front = np.arange(2 * n)[:, None] < n
    def weave(P, a, t):
        P = P.copy()
        r = np.hypot(P[..., 0], P[..., 2])
        s = D[:, None] / .30          # one coil of plait
        ri = np.floor(s)
        f = s - ri
        cnt = np.maximum(np.round((ri * .30 + .1) / .20), 6)
        ph = a * cnt
        # three-strand braid: slanted overlapping straws, alternating across the coil's midline
        half = np.where(f < .5, 1.0, -1.0)
        str_ = np.abs(np.sin(.5 * ph + half * f * 4.2 + (f > .5) * pi / 2)) ** .55
        br = np.sin(pi * f) ** .45 * (.45 + .55 * str_) + .10 * np.sin(ph * 4 + half * f * 9) * np.sin(pi * f)
        out = sstep(2.0, 3.55, r)
        wob = out * (.20 * np.sin(2 * a + .8) + .10 * np.sin(5 * a + 1) + .03 * np.sin(11 * a))
        steep = sstep(1.75, 1.45, r) * sstep(.9, 1.45, r)
        P[..., 1] += np.where(front, .125 * br * (1 - .7 * steep), 0) + wob
        k = 1 + (np.where(front, .085 * br * steep, 0) + out * .035 * np.sin(23 * a) * np.sin(9 * a)) / (r + .3)
        P[..., 0] *= k
        P[..., 2] *= k
        return P
    M.lathe(prof, x, 640, weave)
    a = np.linspace(0, 2 * pi, 360, endpoint=False)
    rope(M, np.vstack([np.c_[1.76 * np.cos(a), np.full(360, .24), 1.76 * np.sin(a)]] * 1 + [[1.76, .24, 0]]), .19, 9.0, 3, x)
    wild_rose(M, tuple(x(np.array([[1.15, .42, 1.50]]))[0] + [0, 0, .06]), .60, (14, 8), 3)
    leaf2(M, tuple(x(np.array([[1.35, .30, 1.45]]))[0] + [.1, -.1, .0]), -22, 1.0, .27, .3, .2, 8)
    # breaking sea: three broad swells, each rolling over in front of the last
    # (base height, wall depth, ((crest x, height, back slope, face slope), ...))
    swells = ((-2.55, .08, ((-4.3, 1.35, 1.7, .60), (.6, .70, 1.9, .8), (4.5, 1.15, 1.8, .60))),
              (-3.35, .24, ((-5.4, .55, 1.0, .6), (-1.7, .95, 1.9, .65), (3.0, .85, 1.7, .65))),
              (-4.15, .40, ((-3.5, .70, 1.7, .7), (1.3, .60, 1.8, .7), (5.0, .55, 1.4, .6))))
    def swell(X, k):
        y0, _, cr = swells[k]
        y = np.full(X.shape, y0) + .07 * np.sin(X * 1.1 + k * 2)
        for c, h, back, face in cr:
            dx = X - c
            y = y + h * np.exp(-(np.abs(dx) / np.where(dx < 0, back, face)) ** 1.7)
        return y
    def sea(X, Y):
        z = np.full(X.shape, -.12)
        e = sstep(-6.55, -5.0, X) * sstep(6.55, 5.0, X) * sstep(-4.98, -4.2, Y)
        for k in range(3):
            y0, zb, _ = swells[k]
            lean = X - .42 * np.clip(Y - y0, 0, 2) ** 1.4
            d = swell(lean, k) - Y
            # long water lines that spread apart as they fall from the crest
            line = np.sin(15 * np.maximum(d, 0) ** .72 + .5 * np.sin(X * .9 + k)) * np.exp(-np.maximum(d, 0) / 1.1)
            h = zb + .20 * np.exp(-np.maximum(d, 0) / .30) + .07 * line * sstep(.04, .22, d) + .025 * noise2(X * .7, Y * 1.6, 2, k)
            z = z + (h - z) * sstep(-.022, .035, d)
        return np.where(z > 0, z * e - .02 * (1 - e), z)
    M.patch(-6.5, 6.5, -4.97, -.4, sea, .022)
    for k, (y0, zb, cr) in enumerate(swells):  # each crest curls over and throws a little foam
        for c, h, back, face in cr:
            if h < .8:
                continue
            R = .46 * h ** .7
            cx, cy = c + .42 * h ** 1.4 + R * .55, y0 + h - R * .72
            for n in range(3):
                q = np.linspace(0, 1, 120)
                an = math.pi * .80 - q * 2 * pi * (1.12 - .10 * n)
                rr = (R - .13 * R * n * 1.6) * (1 - .88 * q ** 1.2)
                M.tube(np.c_[cx + rr * np.cos(an), cy + rr * np.sin(an), zb + .16 + .10 * q], (.085 - .012 * n) * (1 - .55 * q), seg=12)
            for i in range(7):
                b = math.radians(100 - i * 21)
                M.ball((cx + (R + .16 + .05 * math.sin(i * 2.6)) * math.cos(b), cy + (R + .14 + .06 * math.sin(i * 1.7)) * math.sin(b), zb * .5 + .05), .055 + .030 * math.sin(i * 2.1) ** 2, n=12)
    # gulls
    for px, py, s, rz in ((4.55, 3.55, 1.0, 14), (-4.95, 3.55, .72, -10), (5.35, 2.35, .55, 20)):
        g = trs(px, py, .14, rz=rz, s=s)
        for d in (-1, 1):
            t = np.linspace(0, 1, 40)
            W = np.linspace(-1, 1, 11)
            cx, cy = d * 1.15 * t, .50 * np.sin(pi * t * .82) - .22 * t ** 2
            wd = .20 * (1 - t) ** .55 * (1 + .12 * np.sin(t * 34)) + .012
            M.shell(np.stack([cx[:, None] + 0 * W, cy[:, None] + W * wd[:, None] - .06, .10 + .16 * np.sin(pi * t)[:, None] + 0 * W], -1), .06, g)
        M.ball((0, .0, .13), (.11, .33, .11), g, n=20)
        M.ball((0, .32, .17), (.085, .10, .085), g, n=16)
        M.tube(np.array([[0, .38, .17], [0, .52, .15]]), np.array([.035, .008]), g, 8)


# ------------------------------------------------------------------ forehead guard
def guard(M):
    """Samurai-style forehead guard: five steel plates laced to folded cloth, bamboo behind. Silhouette: a banner in wind."""
    F = M.fine
    # bamboo grove, low relief
    def cane(px, y0, y1, r, lean, z, sd):
        n = 260
        t = np.linspace(0, 1, n)
        y = y0 + (y1 - y0) * t
        seg = (t * (y1 - y0) / 1.45 + sd * .37) % 1.0
        node = np.exp(-(np.minimum(seg, 1 - seg) / .030) ** 2)
        M.tube(np.c_[px + lean * t + .10 * np.sin(t * 3 + sd), y, np.full(n, z)], r * (1 - .20 * t) * (1 + .20 * node - .16 * np.exp(-((seg - .075) / .03) ** 2)) * np.minimum(1, .25 + 6 * np.minimum(t, 1 - t)), seg=22)
    cane(-4.95, -4.3, 4.75, .23, .35, .02, 1)
    cane(-3.75, -3.6, 4.35, .15, -.25, -.02, 2)
    cane(4.35, -4.6, 4.25, .19, -.30, -.01, 3)
    cane(5.35, -4.2, 4.80, .25, .15, .02, 4)
    cane(2.95, -4.1, 3.2, .12, .22, -.03, 5)
    for i, (px, py, an) in enumerate([(-4.75, 3.25, 28), (-4.80, 1.75, 158), (-3.95, 3.65, 150), (-4.95, -2.75, 205), (-3.70, -3.05, -25), (4.15, 3.55, 155), (5.45, 3.55, 25), (5.40, -3.05, -30), (4.30, -3.55, 200), (3.1, 2.75, 150), (-3.95, 2.3, 20)]):
        for k, o in enumerate((-26, 0, 24)):
            leaf2(M, (px, py, .12 + .05 * (i % 2)), an + o, 1.45 - .22 * abs(k - 1), .150, .28 * (1 if an < 90 else -1) * -1, .20, veins=3, fold=.30, seed=i + k, res=(38, 11), vein=.03, thick=.06)
    # cloth
    C = spline([(-5.75, -.65, .10), (-4.6, -.30, .34), (-3.0, -.02, .50), (0, .15, .58), (2.5, -.02, .52), (3.85, -.30, .48), (4.45, -.45, .48)], 240)
    ribbon(M, C, lambda t: 1.04 - .16 * np.exp(-((t - 1) / .10) ** 2) - .30 * np.exp(-(t / .06) ** 2), lambda t: .30 * np.sin(t * 5.0 + .4) * sstep(.27, .37, np.abs(t - .47)), 2, .12, .075, 6.0, 41)
    # knot
    K = np.array([4.55, -.48, .62])
    M.ball(K, (.44, .62, .36), None, lambda D: .10 * np.sin(D[..., 1] * 8 + D[..., 0] * 5) + .05 * np.sin(D[..., 1] * 17), 60)
    ribbon(M, spline([K + [.05, .62, -.05], K + [.34, .10, .22], K + [.05, -.60, -.02]], 50), lambda t: np.full_like(t, .24), lambda t: .2 * np.sin(t * 3), 5, .11, .05, 5, 17)
    # two long tails, caught by the wind
    ribbon(M, spline([K, (5.35, .55, .60), (5.0, 1.75, .74), (3.6, 2.35, .72), (2.2, 2.05, .58), (.9, 2.55, .48), (-.5, 3.55, .42), (-2.0, 3.55, .30), (-2.9, 4.15, .20)], 330), lambda t: .30 + .30 * sstep(0, .25, t) + .06 * t, lambda t: 1.10 * np.sin(t * 8.5 + .3), 7, .10, .055, 5, 31)
    ribbon(M, spline([K, (5.05, -1.35, .56), (4.1, -2.25, .66), (2.6, -2.15, .60), (1.2, -2.75, .50), (-.4, -3.35, .42), (-2.0, -2.95, .32), (-3.0, -3.45, .20)], 300), lambda t: .30 + .24 * sstep(0, .25, t) + .05 * t, lambda t: -1.05 * np.sin(t * 8.0 + .2), 9, .10, .055, 5, 31)
    # five overlapping plates, curved round the brow
    def bent(P):
        P = np.asarray(P, float).copy()
        P[:, 2] += .92 - .045 * P[:, 0] ** 2
        P[:, 1] += .15 - .024 * P[:, 0] ** 2
        P[:, 0] += .05
        return P
    def plate(cx, hw, hh, z, top, sd):
        # top edge rises to a soft point, all edges rolled
        u, v = np.linspace(-1, 1, 90), np.linspace(-1, 1, 110)
        U, V = np.meshgrid(u, v, indexing='ij')
        up = hh + top * (1 - np.abs(U) ** 1.6)
        lo = -hh - .35 * top * (1 - np.abs(U) ** 1.6)
        cr = 1 - .05 * np.abs(V) ** 10
        X, Y = hw * U * cr, lo + (up - lo) * (V + 1) / 2
        e = np.minimum((1 - np.abs(U)) * hw, (1 - np.abs(V)) * hh)
        Z = z + .11 * (1 - U ** 2) + .060 * np.exp(-((e - .065) / .040) ** 2) + .013 * noise2(X + sd, Y, 1.6) + .008 * noise2(X + sd, Y, 5)
        M.shell(np.stack([cx + X, Y, Z], -1), .12, bent)
    plate(-2.42, .62, .70, .00, .06, 3)
    plate(2.42, .62, .70, .00, .06, 5)
    plate(-1.42, .66, .82, .07, .10, 7)
    plate(1.42, .66, .82, .07, .10, 9)
    plate(0, .98, .98, .15, .24, 11)
    # silk lacing between the plates and rivets on the outer ones
    for sx in (-1, 1):
        for xc, zc, hh in ((.93, .30, .66), (1.93, .20, .56)):
            for j in range(5):
                y = -hh + 2 * hh * j / 4
                for q in (-1, 1):
                    M.fine.lathe([(.030, 0), (.056, 0), (.056, .022), (.030, .022)], chain(trs(rx=90), trs(sx * (xc + q * .15), y, zc - .07), bent), 18)
                if j < 4:
                    dy = 2 * hh / 4
                    for q in (-1, 1):
                        a, b = np.array([sx * (xc - .15), y + (dy if q > 0 else 0), zc - .05]), np.array([sx * (xc + .15), y + (0 if q > 0 else dy), zc - .05])
                        m_ = (a + b) / 2 + [0, 0, .06 + .02 * q]
                        F.tube(spline([a, m_, b], 14), .030, bent, 8, disp=lambda t, k: .005 * np.sin(t * 60 + 2 * k))
        for sy in (-1, 1):
            F.lathe([(0, 0), (.095, 0), (.092, .03), (.064, .066), (0, .078)], chain(trs(rx=90), trs(sx * 2.80, sy * .46, .06), bent), 26)
    crest = chain(lambda P: np.asarray(P, float) * [1, 1, 1] + np.c_[0 * P[:, 0], 0 * P[:, 0] + .06, .345 - .115 * P[:, 0] ** 2], bent)
    # crest of our own: three ginkgo fans turning in a ring
    q = np.linspace(0, 2 * pi, 120, endpoint=False)
    F.tube(np.c_[.66 * np.cos(q), .66 * np.sin(q), np.full(120, .02)], .034, crest, 10, closed=True)
    for k in range(3):
        b = math.radians(90 + 120 * k)
        R_ = trs(rz=120 * k)
        o = []
        for an in np.linspace(-46, 46, 25):
            rr = .47 * (1 - .10 * (an / 46) ** 2 - .16 * math.exp(-(an / 4) ** 2) + .02 * math.cos(math.radians(an * 9)))
            o.append((rr * math.sin(math.radians(an)), .09 + rr * math.cos(math.radians(an))))
        F.plate([np.vstack([[(0, .07)], np.array(o)[::-1]])], .055, .016, chain(trs(z=.0), R_, crest))
        for an in np.linspace(-34, 34, 6):
            s, c = math.sin(math.radians(an)), math.cos(math.radians(an))
            F.tube(np.array([[.12 * s, .09 + .12 * c, .055], [.40 * s, .09 + .40 * c, .057]]), .0085, chain(R_, crest), 5)
        F.tube(spline([(0, .08, .03), (.10, -.04, .03), (.24, -.08, .025)], 12), .022, chain(R_, crest), 7)


# ------------------------------------------------------------------ music
def chili(M, p, ang, L=1.9, r=.27, bend=.8, seed=0, z=.4):
    n = 90
    t = np.linspace(0, 1, n)
    a = math.radians(ang) + bend * t ** 1.4
    C = np.stack([p[0] + np.r_[0, np.cumsum(np.cos(a[:-1]))] * L / n, p[1] + np.r_[0, np.cumsum(np.sin(a[:-1]))] * L / n, z + .12 * np.sin(pi * t)], 1)
    R = r * (np.clip(1 - t, 0, 1) ** .58) * (.70 + .42 * np.exp(-((t - .16) / .18) ** 2)) + .016
    M.tube(C, R, seg=30, disp=lambda q, k: R[:, None] * (.075 * np.sin(3 * k + 4 * q + seed) + .05 * np.sin(q * 26 + 2 * k + seed) * (1 - q) + .03 * np.sin(q * 60 + k)))
    d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0])
    q = np.array([-d[1], d[0], 0])
    M.tube(np.array([C[0] - d * .16, C[0] - d * .03, C[0] + d * .10, C[0] + d * .20]), np.array([.085, r * .72, r * .98, r * .93]), seg=30, disp=lambda t, k: .035 * np.cos(6 * k) * t)
    M.tube(spline([C[0] - d * .1, C[0] - d * .42 + q * .06, C[0] - d * .80 + q * .24], 30), np.linspace(.078, .070, 30), seg=12, disp=lambda t, k: .010 * np.cos(5 * k))


def music(M):
    """A record, headphones resting on it, a string of chilies. Silhouette: a disc with a tail."""
    F = M.fine
    # sound leaving the disc
    for i, r0 in enumerate((3.85, 4.30, 4.80)):
        for a0, a1 in ((118, 176), (-62, -6)):
            q = np.radians(np.linspace(a0 + 5 * i, a1 - 5 * i, 90))
            M.tube(np.c_[-.75 + r0 * np.cos(q), .1 + r0 * .97 * np.sin(q), np.full(90, .0)], (.075 - .014 * i) * np.sin(np.linspace(.03, pi - .03, 90)) ** .5, seg=10)
    x = trs(-.75, .10, .12, rx=-4, ry=5, rz=0)
    R = 3.35
    r = np.linspace(0, R, 420)
    band = sstep(1.18, 1.26, r) * sstep(3.24, 3.17, r)
    gaps = 1 - sum(np.exp(-((r - g) / .030) ** 2) for g in (1.72, 2.12, 2.66))
    z = .30 + .034 * band * np.abs(np.sin(r * 25)) * np.clip(gaps, 0, 1) - .03 * band * (1 - np.clip(gaps, 0, 1)) + .045 * np.exp(-((r - R + .06) / .05) ** 2) + .035 * (r < 1.10) - .02 * np.exp(-((r - 1.14) / .03) ** 2)
    prof = np.vstack([[(0, 0), (R - .04, 0), (R, .10)], np.c_[r, z][::-1]])
    a = np.linspace(0, 2 * pi, 360, endpoint=False)
    def warp(P, a, t):
        P = P.copy()
        P[..., 1] += .035 * np.sin(2 * a + .6) * (np.hypot(P[..., 0], P[..., 2]) / R) ** 2
        return P
    M.lathe(prof, chain(trs(rx=90), x), 360, warp)
    # label: own mark, a pulse that turns into a leaf
    F.tube(np.c_[.98 * np.cos(a[::3]), .98 * np.sin(a[::3]), np.full(120, .335)], .018, x, 7, closed=True)
    F.lathe([(.055, 0), (.13, 0), (.13, .05), (.055, .05)], chain(trs(rx=90), trs(0, 0, .325), x), 30)
    q = np.linspace(-.82, .82, 160)
    F.tube(np.c_[q, -.45 + .20 * np.exp(-(q / .24) ** 2) * np.sin(q * 34), np.full(160, .345)], .020, x, 7)
    for an in np.linspace(48, 132, 7):
        k = math.radians(an)
        F.tube(np.array([[.02 * math.cos(k), .20, .34], [.52 * math.cos(k), .20 + .55 * math.sin(k) * (1 - .10 * (an == 90)), .345]]), np.array([.010, .024]), x, 7)
    # headphones across the lower right
    h = trs(1.55, -.95, .62, rx=8, ry=-6, rz=-32)
    q = np.radians(np.linspace(8, 172, 150))
    A = np.c_[1.92 * np.cos(q), .25 + 2.28 * np.sin(q), .16 * np.sin(q)]
    v = np.linspace(-1, 1, 21)
    N = np.c_[np.cos(q) / 1.92, np.sin(q) / 2.28, 0 * q]
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    pad = sstep(.12, .20, np.linspace(0, 1, 150)) * sstep(.88, .80, np.linspace(0, 1, 150))
    M.tube(A, .115 + .13 * pad, h, 26, disp=lambda t, k: .035 * pad[:, None] * np.sin(t * 2 * pi * 34) * 1.0, flat=.95)
    F.tube(A + N * .27 + [0, 0, .06], .020, h, 8)
    for s in (-1, 1):
        c = chain(trs(rz=-90 * s), trs(rz=s * 7), trs(s * 1.95, .0, .02), h)
        yoke = np.radians(np.linspace(-78, 78, 50))
        M.tube(np.c_[s * (1.62 + .62 * np.cos(yoke)), -.35 + .88 * np.sin(yoke) + .0, np.full(50, .10)], .085, h, 14)
        M.tube(np.array([[s * 1.95, .30, .05], [s * 1.98, .62, .08]]), .13, h, 16)
        cup = chain(trs(rz=90 * s * -1), trs(s * 1.45, -.35, .05, s=1), h)
        M.lathe(spline(np.array([(0, .62), (.36, .60), (.58, .52), (.72, .36), (.78, .16), (.76, .02), (.70, -.04), (.80, -.08), (.86, -.24), (.80, -.42), (.60, -.46), (.42, -.40), (0, -.36)]), 90), cup, 120,
                lambda P, a, t: P * np.stack([1 + .028 * np.abs(np.sin(a * 13)) * (P[..., 1] < -.10)] + [np.ones(P.shape[:2])] + [1 + .028 * np.abs(np.sin(a * 13)) * (P[..., 1] < -.10)], -1))
        F.lathe([(.30, .600), (.34, .600), (.34, .635), (.30, .635)], cup, 50)
    # lead runs off and curls
    L = spline([(.55, -2.75, .55), (.2, -3.6, .25), (-1.5, -4.0, .13), (-3.6, -3.85, .13), (-4.85, -2.9, .14), (-4.6, -1.9, .20), (-3.7, -2.25, .30), (-3.95, -3.3, .26), (-5.2, -3.95, .13), (-5.9, -3.5, .08)], 260)
    M.tube(L, .068, seg=12)
    # chilies strung together, upper right
    S = stem(M, [(5.6, 4.7, .05), (4.75, 3.9, .22), (4.35, 2.7, .30), (4.55, 1.3, .28), (4.95, .1, .16)], .085, .05, 100)
    for i, (t, an, b, l) in enumerate(((.14, 205, .7, 1.75), (.20, -40, -.7, 1.55), (.40, 218, .65, 1.95), (.46, -52, -.6, 1.80), (.66, 228, .55, 1.85), (.74, -62, -.5, 1.70), (.98, 268, .30, 1.90))):
        p = S[int(t * 99)]
        d = np.array([math.cos(math.radians(an)), math.sin(math.radians(an))])
        chili(M, (p[0] + d[0] * .62, p[1] + d[1] * .62), an, l, .27, b, i, .38 + .10 * (i % 2))
    for t, an, l in ((.06, 160, 1.15), (.30, 10, 1.2), (.56, 175, 1.1), (.60, 18, 1.15), (.88, 172, 1.0)):
        leaf2(M, S[int(t * 99)], an, l, .30, .3, .42, veins=7, fold=.2, seed=int(t * 90))
    wild_rose(M, (4.25, 3.25, .62), .46, (8, -8), 3, n=6)
    wild_rose(M, (4.85, .75, .55), .42, (0, 10), 4, n=6)


TILES = {'int_guitar': (fitted(guitar, .97, .08, 0), None), 'int_tennis': (fitted(tennis, .95, 0, .15), None),
         'int_ring': (fitted(ring, .96, 0, -.05), None), 'int_room707': (fitted(room, .94, 0, 0), None),
         'int_hat': (hat, None), 'int_guard': (fitted(guard, .95, -.05, 0), None), 'int_music': (fitted(music, .97, 0, -.05), None)}
