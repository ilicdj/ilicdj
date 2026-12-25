from wall_lib import *


def berry(M, c, s=.5, ang=-90, seed=0, xf=None, sq=.75, stalk=True):
    """Strawberry: broad shoulders, pointed tip, pitted seeds, leafy cap."""
    t = np.linspace(0, 1, 80)[:, None]
    a = np.linspace(0, 2 * pi, 120, endpoint=False)[None]
    rad = .92 * np.sin(pi * np.clip(t, 0, 1) ** .62) ** .72 * (1 - .30 * t) + 1e-4
    y = 1.0 - 2.35 * t + .16 * np.exp(-(t / .07) ** 2) * -1
    row = np.round(t * 8)
    k = a * 6 / pi + .5 * (row % 2)
    d = ((k - np.round(k)) / .25) ** 2 + ((t * 8 - row) / .30) ** 2
    pit = (-.13 * np.exp(-d) + .10 * np.exp(-d * 9)) * sstep(.05, .16, t) * sstep(.97, .85, t)
    rad = np.maximum(rad + pit, 1e-4)
    P = np.stack([rad * np.sin(a), y * np.ones_like(a), rad * np.cos(a)], -1)
    x = chain(trs(rz=ang + 90, s=s), trs(c[0], c[1], c[2], zs=sq))
    if xf is not None:
        x = chain(x, xf)
    M.grid(P, x, wrap_v=True)
    for i, an in enumerate((-90, -40, -140, 5, 175)):
        leaf(M, (0, 1.0, .40), an, .88, .20, bend=.5 * np.sign(an + 90), lift=.30, puff=.15, seed=i + seed, xf=x, thick=.12)
    if stalk:
        M.tube(spline([(0, .9, .2), (.06, 1.35, .3), (.02, 1.9, .25)], 18), .085, x, 10)


def hang(M, C, k, s, dx=0, seed=0):
    """Hang a berry from stem C."""
    p = C[int(k * (len(C) - 1))]
    berry(M, (p[0] + dx, p[1] - 1.85 * s, .46), s, -90 + dx * 25, seed)


def chili(M, p, ang, L=1.9, r=.27, bend=.8, seed=0):
    """Chili pepper with shoulder, wrinkles, hooked tip, cap and stalk."""
    n = 60
    t = np.linspace(0, 1, n)
    a = math.radians(ang) + bend * t ** 1.5
    C = np.stack([p[0] + np.r_[0, np.cumsum(np.cos(a[:-1]))] * L / n, p[1] + np.r_[0, np.cumsum(np.sin(a[:-1]))] * L / n,
                  p[2] + .10 * np.sin(pi * t)], 1)
    R = r * (np.clip(1 - t, 0, 1) ** .62) * (.72 + .5 * np.exp(-((t - .14) / .16) ** 2)) + .02
    M.tube(C, R, seg=26, disp=lambda t, a: R[:, None] * (.07 * np.sin(3 * a + 5 * t + seed) + .05 * np.sin(t * 40 + 2 * a) * (1 - t)))
    d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0])
    M.tube(np.array([C[0] - d * .12, C[0] + d * .02, C[0] + d * .16]), np.array([.10, r * .92, r * .80]), seg=18,
           disp=lambda t, a: .03 * np.sin(5 * a) * t)
    q = np.array([-d[1], d[0], 0])
    M.tube(spline([C[0], C[0] - d * .35 + q * .06, C[0] - d * .65 + q * .22], 20), np.linspace(.085, .06, 20), seg=10)


# ---------------------------------------------------------------- guitar
def guitar(M):
    x = trs(-3.05, -1.75, .30, rx=3, ry=-4, rz=-57, s=1.18)
    body = spline([(-.30, 1.28), (-.50, 1.12), (-.68, 1.28), (-.86, 1.72), (-1.08, 1.98), (-1.33, 1.86), (-1.44, 1.35), (-1.27, .7), (-1.17, .12),
                   (-1.36, -.55), (-1.60, -1.15), (-1.50, -1.75), (-1.0, -2.14), (-.1, -2.26), (.85, -2.12), (1.45, -1.62), (1.52, -1.0),
                   (1.24, -.35), (1.06, .18), (1.16, .7), (1.35, 1.1), (1.30, 1.45), (1.05, 1.54), (.78, 1.28), (.55, .98), (.34, .96), (.30, 1.25)], 200, True)
    M.plate([body], .52, .17, x)
    guard = spline([(-.36, 1.05), (-.62, .98), (-.86, 1.2), (-1.02, 1.42), (-1.12, 1.1), (-.98, .5), (-.88, .05), (-.80, -.42), (-.2, -.75),
                    (.45, -1.0), (.95, -1.55), (1.22, -1.45), (1.12, -.8), (.86, -.2), (.80, .3), (.92, .8), (1.02, 1.12), (.72, .95), (.45, .72), (.0, .8)], 160, True)
    M.fine.plate([guard], .11, .035, chain(trs(z=.475), x))
    for y, rz in ((.42, 0), (-.18, 0), (-.80, 13)):
        M.fine.plate([rrect(.96, .29, .14)], .13, .05, chain(trs(.0, y, .57, rz=rz), x))
        for k in range(6):
            M.fine.ball(((k - 2.5) * .135, 0, .125), .036, chain(trs(.0, y, .57, rz=rz), x), n=8)
    M.fine.plate([rrect(.92, .44, .07)], .15, .04, chain(trs(0, -1.32, .5), x))
    for k in range(6):
        M.fine.plate([rrect(.10, .24, .03)], .07, .02, chain(trs((k - 2.5) * .125, -1.28, .66), x))
    for a, b in ((.62, -.62), (.84, -1.0), (1.0, -1.38)):
        M.fine.lathe([(0, 0), (.16, 0), (.155, .06), (.11, .10), (.10, .20), (0, .21)], chain(trs(rx=90), trs(a, b, .57), x), 36,
                lambda P, a, s: P * (1 + .03 * np.sin(12 * a) * (s > .3))[..., None])
    M.tube(spline([(.36, -1.25, .62), (.44, -1.55, .92), (.40, -2.1, .94)], 26), np.r_[np.full(20, .032), np.linspace(.05, .062, 6)], x, 10)
    M.fine.tube(np.array([[.66, -.42, .56], [.74, -.36, .74]]), .038, x, 8)
    # neck
    n0, n1 = .85, 5.35
    M.plate([[(-.29, n0), (.29, n0), (.215, n1), (-.215, n1)]], .28, .07, chain(trs(z=.40), x))
    for i in range(1, 21):
        y = -1.3 + 6.65 * 2 ** (-i / 12)
        if y > n0:
            hw = np.interp(y, [n0, n1], [.27, .2])
            M.fine.tube(np.array([[-hw, y, .692], [hw, y, .692]]), .026, x, 6)
        if i in (3, 5, 7, 9, 15, 17):
            y2 = (y + (-1.3 + 6.65 * 2 ** (-(i - 1) / 12))) / 2
            if y2 > n0:
                M.fine.ball((0, y2, .675), (.05, .05, .025), x, n=8)
    # own headstock: a soft wave with a leaf-shaped crest, six in line
    head = spline([(-.21, 5.3), (-.30, 5.55), (-.36, 5.95), (-.38, 6.5), (-.36, 7.0), (-.18, 7.30), (.12, 7.38), (.40, 7.18), (.44, 6.9), (.27, 6.66),
                   (.22, 6.3), (.24, 5.9), (.30, 5.62), (.21, 5.3)], 90, True)
    M.plate([head], .20, .06, chain(trs(z=.36), x))
    for k in range(6):
        y = 5.62 + k * .255
        M.ball((-.22 + .012 * k, y, .57), (.055, .055, .08), x, n=12)
        M.tube(np.array([[-.36, y, .46], [-.55, y, .46]]), .035, x, 8)
        M.ball((-.64, y, .46), (.115, .075, .055), x, n=14)
        a, b = (k - 2.5) * .125, (k - 2.5) * .072
        M.fine.tube(np.array([[a, -1.25, .745], [a, -.2, .735], [b, 5.33, .71], [-.20 + .012 * k, y, .60]]), .016 + .002 * (5 - k), x, 6)
    # sound becoming leaves and water
    v = vine(M, [(-6.2, .9, .05), (-5.3, 1.9, .2), (-4.0, 2.2, .28), (-2.6, 1.7, .3), (-1.3, 2.1, .28), (-.3, 3.3, .24), (1.2, 3.75, .18), (2.9, 4.5, .08)], .25, .07, 150, 2, twine=True)
    w = vine(M, [(-.6, -4.85, .05), (.5, -3.7, .2), (1.9, -3.1, .28), (3.4, -3.3, .28), (4.7, -2.5, .24), (5.4, -1.1, .18), (6.2, -.4, .06)], .25, .07, 130, 3, twine=True)
    foliage(M, v, 10, 1.25, .32, .08, .97, 1)
    foliage(M, w, 9, 1.25, .32, .08, .97, 2)
    flower(M, (-4.9, 2.6, .45), 1.2, (14, -12), seed=1)
    flower(M, (-1.45, 2.95, .4), .85, (-12, 10), seed=2)
    flower(M, (2.75, -3.05, .48), 1.3, (12, 14), ((8, 1, .22), (7, .72, .45), (5, .45, .8)), seed=3)
    flower(M, (5.1, -3.8, .35), .85, (-8, 16), seed=4)
    ginkgo(M, (1.35, 3.8), 100, 1.0, seed=5, stem=0)
    ginkgo(M, (6.1, -.4), 72, 1.0, seed=6, stem=0)
    ginkgo(M, (1.0, -4.0, .15), -20, .9, seed=7, stem=.3)
    for k in range(5):
        r = .55 * k
        current(M, [(2.2 + .3 * k, -1.9 - .12 * r), (3.2 + .2 * k, -1.2 + .1 * k), (3.9 + .24 * k, -.1 + .16 * k), (4.0 + .36 * k, 1.0 + .1 * k)], 1, r=.05, seed=k)
    current(M, [(-1.8, 4.3), (-3.2, 4.65), (-4.6, 4.3), (-6.0, 4.6)], 3, seed=9)


# ---------------------------------------------------------------- tennis
def tennis(M):
    x = trs(.55, .95, .42, rx=-5, ry=7, rz=-38)
    a = np.linspace(0, 2 * pi, 150, endpoint=False)
    A, B = 2.45, 3.05
    hoop = np.c_[A * np.cos(a), B * np.sin(a) * (1 + .04 * np.sin(a)), np.zeros(150)]
    M.tube(hoop, .21, x, 18, disp=lambda t, q: .035 * np.cos(4 * q), closed=True, flat=1.15)
    F = M.fine
    for i in range(-6, 7):
        c = i * .355
        h = B * math.sqrt(max(0, 1 - (c / A) ** 2)) - .08
        t = np.linspace(-h, h, 70)
        F.tube(np.c_[np.full(70, c), t, .032 * np.cos(t / .355 * pi) * (-1) ** i], .027, x, 7)
    for j in range(-8, 9):
        c = j * .355
        h = A * math.sqrt(max(0, 1 - (c / (B * .99)) ** 2)) - .08
        t = np.linspace(-h, h, 60)
        F.tube(np.c_[t, np.full(60, c), -.032 * np.cos(t / .355 * pi) * (-1) ** j], .027, x, 7)
    M.text('24', 3.1, .30, chain(trs(0, -.05, .03, rz=30), x), 'palab.ttf', .07)
    for s in (-1, 1):
        M.tube(spline([(s * 1.42, -2.42, 0), (s * 1.02, -3.0, 0), (s * .52, -3.75, 0), (s * .16, -4.35, 0), (s * .12, -4.7, 0)], 50), np.linspace(.15, .18, 50), x, 16)
    M.tube(spline([(-1.0, -2.98, 0), (-.4, -3.12, 0), (.4, -3.12, 0), (1.0, -2.98, 0)], 30), .13, x, 14)
    n = 150
    y = np.linspace(-4.3, -7.1, n)
    g = .245 + .05 * sstep(.92, 1, np.linspace(0, 1, n))
    M.tube(np.c_[np.zeros(n), y, np.zeros(n)], g, x, 28, disp=lambda t, q: .060 * np.abs(np.sin(t * 24 + q / 2)) ** .5 + .012 * np.cos(8 * q), flat=.85)
    # ball with its seam
    s = np.linspace(0, 2 * pi, 260)
    seam = np.c_[.76 * np.cos(s) + .24 * np.cos(3 * s), .76 * np.sin(s) - .24 * np.sin(3 * s), 2 * math.sqrt(.76 * .24) * np.sin(2 * s)] @ euler(28, 34, 15).T
    def felt(D):
        d = np.full(D.shape[:-1], 9.0)
        for q in seam[::2]:
            d = np.minimum(d, ((D - q) ** 2).sum(-1))
        return -.075 * np.exp(-d / .0042) + .016 * noise(D, 13)
    M.ball((3.95, -2.35, .5), (1.12, 1.12, .78), None, felt, 90)
    for k in range(4):
        current(M, [(4.95 + .12 * k, -2.9 - .42 * k), (5.6, -3.4 - .3 * k), (6.3, -4.3 - .1 * k)], 1, r=.05, seed=k)
    # laurel, one leaf for every title
    C1 = vine(M, [(2.6, -4.75, .05), (.9, -4.35, .2), (-.6, -3.2, .24)], .16, .06, 70, 1, sink=False)
    L = vine(M, [(-1.0, -4.85, .05), (-3.4, -4.4, .2), (-5.0, -2.9, .26), (-5.65, -.8, .26), (-5.2, 1.4, .22), (-4.0, 3.1, .16), (-2.7, 4.1, .08)], .2, .06, 150, 2)
    R = vine(M, [(6.0, -.9, .06), (6.0, .9, .24), (5.4, 2.6, .24), (4.3, 3.85, .18), (3.0, 4.6, .08)], .17, .06, 110, 3)
    for C, n, sd in ((L, 14, 1), (R, 10, 2)):
        for i, k in enumerate(np.linspace(.08, .99, n)):
            sprout(M, C, k, (38 if i % 2 else -38), 1.35 - .35 * k, .27, seed=i + sd * 30, bend=-.35 if i % 2 else .35, lift=.4)
        for k in (.27, .52, .76):
            p = C[int(k * len(C))]
            M.ball((p[0] + .3, p[1] + .1, .34), .17, n=18)
    foliage(M, C1, 4, 1.0, .25, .15, .9, 7)
    ginkgo(M, (-3.4, -1.7, .12), 205, 1.0, seed=3, stem=.9)
    current(M, [(-3.7, 4.6), (-5.0, 4.4), (-6.2, 4.65)], 3, seed=5)


# ---------------------------------------------------------------- ring
def ring(M):
    rx, ry, rz = 57, 0, 14
    x = trs(-.1, 1.0, .66, rx, ry, rz, zs=.27)
    R, w = 2.55, .74
    a = np.linspace(0, 2 * pi, 420, endpoint=False)
    q = np.linspace(0, 2 * pi, 64, endpoint=False)
    # comfort-fit band; a leaf-and-wave scroll of our own runs around it
    ex, ey = np.sign(np.cos(q)) * np.abs(np.cos(q)) ** .7, np.sign(np.sin(q)) * np.abs(np.sin(q)) ** .55
    P = np.empty((420, 64, 3))
    for j in range(64):
        wave = np.sin(a * 16) * .34
        stem = np.exp(-((ey[j] - wave) / .10) ** 2)
        lobes = np.exp(-(((ey[j] + wave * .9) / .20) ** 2 + (np.cos(a * 16) / .55) ** 2)) * .9
        rim = np.exp(-((np.abs(ey[j]) - .74) / .06) ** 2)
        rr = R + ex[j] * .17 + np.sign(ex[j]) * (.10 if ex[j] > 0 else .05) * np.clip(stem + lobes + rim, 0, 1.2) * (abs(ey[j]) < .9)
        P[:, j] = np.stack([rr * np.cos(a), rr * np.sin(a), np.full_like(a, ey[j] * w)], -1)
    M.grid(P, x, wrap_u=True, wrap_v=True)
    # chain falling from the ring
    path = spline([(.6, 5.0, .2), (.95, 4.1, .25), (.6, 3.4, .5), (.35, 2.85, .85), (-.05, 2.45, 1.0), (-.6, 2.85, .8), (-1.3, 3.4, .42), (-2.2, 3.75, .22), (-3.5, 4.0, .2), (-4.6, 4.75, .15)], 47)
    T = np.gradient(path, axis=0)
    for i, (p, d) in enumerate(zip(path, T)):
        an = math.degrees(math.atan2(d[1], d[0]))
        s = np.linspace(0, 2 * pi, 26, endpoint=False)
        M.fine.tube(np.c_[.185 * np.cos(s), .105 * np.sin(s), 0 * s], .042, chain(trs(rx=0 if i % 2 else 68), trs(rz=an), trs(*p)), 8, closed=True)
    # mountains and a long road
    def ridge(X, Y, z, base, amp, f, sd, h):
        def fold(p, q):
            return 1 - np.abs(noise2(p, q, 1.0, sd))
        zero = X * 0
        top = base + amp * (.75 * fold(X * f, zero) ** 2 + .30 * fold(X * f * 2.4, zero + 5) ** 2 + .07 * noise2(X, zero + sd, f * 9)) * (.55 + .45 * np.cos(X * .23 - .1))
        d = top - Y
        # spurs run down from every peak, one lit side and one in shade
        w = .35 * noise2(X, Y, .9, sd + 3)
        spur = fold(X * f * 1.9 + w + Y * .22, Y * .55 + sd) ** 3 * .30 + fold(X * f * 4.6 + w * 2 - Y * .5, Y * 1.1) ** 3 * .13
        body = h + spur * sstep(0, .5, d) * sstep(3.4, 1.0, d) + .07 * np.exp(-(d / .07) ** 2)
        return z + (body - z) * sstep(-.045, .045, d)
    def land(X, Y):
        z = np.full(X.shape, -.12)
        z = ridge(X, Y, z, -2.55, 1.9, .55, 3.3, .07)
        z = ridge(X, Y, z, -3.35, 1.55, .70, 8.1, .20)
        z = ridge(X, Y, z, -4.35, .95, .62, 14.6, .33)
        c = .55 * np.sin(Y * 2.6 + .6) * (1 + .5 * (Y + 4)) - .35
        z = z - .15 * np.exp(-((X - c) / (.09 + .12 * np.clip(-3.4 - Y, 0, 2))) ** 2) * sstep(-3.2, -3.6, Y)
        e = sstep(-6.55, -4.8, X) * sstep(6.55, 4.8, X) * sstep(-4.98, -3.6, Y)
        return np.where(z > 0, z * e - .03 * (1 - e), z)
    M.patch(-6.55, 6.55, -4.98, .3, land, .033)
    v = vine(M, [(-6.3, -2.2, .05), (-5.7, -.6, .24), (-4.7, .6, .3), (-4.6, 2.0, .3), (-5.5, 3.2, .22), (-5.3, 4.5, .08)], .24, .07, 120, 1, twine=True)
    u = vine(M, [(6.35, -1.9, .05), (5.4, -.7, .24), (4.4, .5, .3), (4.6, 2.0, .3), (3.7, 3.2, .26), (4.1, 4.6, .1)], .24, .07, 120, 2, twine=True)
    u2 = vine(M, [u[62], (5.6, 1.9, .22), (5.9, 3.2, .1)], .12, .05, 60, 3)
    foliage(M, v, 10, 1.15, .29, .1, .97, 1)
    foliage(M, u, 10, 1.15, .29, .1, .97, 2)
    foliage(M, u2, 5, .9, .23, .2, .95, 3)
    ginkgo(M, (-5.2, 4.4), 60, 1.0, seed=1, stem=0)
    ginkgo(M, (5.9, 3.2), 82, 1.05, seed=2, stem=0)
    flower(M, (4.15, 1.3, .45), .85, (-10, -14), seed=5)
    flower(M, (-4.55, 1.2, .45), .9, (-10, 14), seed=6)


# ---------------------------------------------------------------- night music
def music(M):
    # sound as a landscape: our own waveforms, layered like dunes and bent into a valley
    rng = np.random.default_rng(11)
    N = 15
    par = [(rng.uniform(-2.6, 2.6, 7), rng.uniform(.16, .5, 7), rng.uniform(.1, 1, 7) ** 1.6) for _ in range(N)]
    def line(k, X):
        X = np.asarray(X)
        c, w, h = par[k]
        env = np.exp(-(np.abs(X) / 4.0) ** 4)
        s = sum(hh * np.exp(-((X - cc * 1.35) / (ww * 1.3)) ** 2) for cc, ww, hh in zip(c, w, h))
        return -4.75 + .30 * k + .035 * X ** 2 * (1 - k / N * .4) + env * (.55 * s * (.45 + .55 * k / N) + .045 * noise2(X, X * 0 + k, 2.6))
    def dunes(X, Y):
        z = np.full(X.shape, -.15)
        for k in range(N - 1, -1, -1):
            d = line(k, X) - Y
            h = .43 - .021 * k - .13 * sstep(0, .45, d) + .11 * np.exp(-((d - .05) / .055) ** 2)
            z = z + (h - z) * sstep(-.045, .035, d)
        e = sstep(-6.55, -4.6, X) * sstep(6.55, 4.6, X) * sstep(-4.98, -3.7, Y)
        return np.where(z > 0, z * e - .03 * (1 - e), z)
    M.patch(-6.55, 6.55, -4.98, 1.0, dunes, .033)
    # helmet of a night fox: ears are speaker horns, the visor is an equaliser
    x = trs(0, 1.35, .30, rx=-6, rz=-5, zs=.60)
    def shell(D):
        cheek = .10 * np.exp(-((D[..., 1] + .45) / .3) ** 2) * np.abs(D[..., 0])
        chin = -.16 * sstep(-.45, -1, D[..., 1])
        vis = sstep(.40, .34, np.abs(D[..., 1] - .02 - .12 * D[..., 0] ** 2)) * sstep(.90, .84, np.abs(D[..., 0])) * (D[..., 2] > 0)
        seam = -.025 * np.exp(-(D[..., 0] / .018) ** 2) * (D[..., 1] > .4) * (D[..., 2] > 0)
        return cheek + chin - .085 * vis + seam
    M.ball((0, 0, 0), (2.05, 1.85, 1.75), x, shell, 170)
    for i in range(11):
        c = (i - 5) * .285
        n = [2, 3, 5, 4, 3, 5, 4, 5, 3, 4, 2][i]
        for j in range(n):
            yy = -.42 + j * .20 + .10 * (c / 1.8) ** 2
            zz = 1.75 * math.sqrt(max(.05, 1 - (c / 2.05) ** 2 - (yy / 1.85) ** 2))
            M.fine.plate([rrect(.215, .145, .045)], .13, .035, chain(trs(c, yy + .02, zz - .10, ry=math.degrees(math.asin(np.clip(c / 2.25, -1, 1)))), x))
    for s in (-1, 1):
        e = chain(trs(rx=62, ry=s * 24), trs(rz=-s * 36), trs(s * 1.42, 1.72, .35), x)
        prof = [(0, -.75), (.32, -.75), (.40, -.2), (.62, .35), (1.02, .72), (1.10, .80), (1.02, .84), (.86, .66), (.66, .52), (.55, .57), (.40, .42), (.26, .40), (.2, .52), (0, .56)]
        def fox(P, a, t, s=s):
            k = 1.05 * np.exp(-np.abs(np.angle(np.exp(1j * (a + pi / 2))) / .40) ** 1.5) * sstep(.45, 1.0, np.hypot(P[..., 0], P[..., 2]))
            return P * (1 + k)[..., None] * [1, 1, 1]
        M.lathe(spline(np.array(prof), 70), e, 90, fox)
        # ear cups
        cup = chain(trs(rz=-90 * s), trs(s * 1.98, -.15, .30), x)
        M.lathe(spline(np.array([(0, -.25), (.72, -.25), (.80, -.05), (.70, .16), (.52, .20), (.44, .30), (0, .32)]), 50), cup, 60)
    # chili plant around it
    v = vine(M, [(-6.3, -1.6, .05), (-5.6, -.1, .24), (-4.3, .8, .3), (-3.8, 2.2, .3), (-4.6, 3.5, .24), (-4.0, 4.7, .08)], .24, .07, 120, 1, twine=True)
    u = vine(M, [(6.3, -1.4, .05), (5.5, .2, .24), (4.3, .9, .3), (3.9, 2.3, .3), (4.8, 3.6, .22), (4.4, 4.75, .08)], .24, .07, 120, 2, twine=True)
    foliage(M, v, 9, 1.2, .33, .1, .97, 4)
    foliage(M, u, 9, 1.2, .33, .1, .97, 5)
    for i, (p, an, b, L) in enumerate([((-5.35, .15, .42), -100, .7, 1.9), ((-4.6, 1.1, .5), -62, -.7, 1.9), ((-4.9, 3.0, .42), 205, .8, 1.6), ((-3.5, 3.0, .45), 62, .7, 1.5),
                                       ((5.35, .3, .42), -78, -.7, 1.9), ((4.55, 1.05, .5), -118, .7, 1.9), ((5.1, 3.0, .42), -25, -.8, 1.6), ((3.6, 3.1, .45), 118, -.7, 1.5)]):
        chili(M, p, an, L, .29, b, i)
    flower(M, (-4.0, 2.1, .5), .72, (0, 14), ((6, 1, .2), (5, .55, .5)), 1)
    flower(M, (4.05, 2.2, .5), .72, (0, -14), ((6, 1, .2), (5, .55, .5)), 2)


# ---------------------------------------------------------------- room 707
def tumbler(M, x, broken=False, seed=0):
    H_, r0, r1 = 3.5, .92, 1.30
    rng = np.random.default_rng(3)
    A = np.linspace(0, 2 * pi, 240, endpoint=False)
    # chipped rim, mostly on the side facing us
    chip = np.zeros(240)
    if broken:
        for c, d, w in ((1.15, 1.20, .30), (1.55, .75, .16), (.72, .62, .20), (2.05, .32, .14), (1.35, .95, .10)):
            k = np.abs(np.angle(np.exp(1j * (A - c)))) / w
            chip = np.maximum(chip, d * np.clip(1 - k, 0, 1))
        chip += (chip > 0) * .07 * rng.uniform(-1, 1, 240)
    cracks = []
    if broken:
        for pts in ([(1.15, 2.3), (1.32, 1.75), (1.12, 1.3), (1.38, .75), (1.30, .3)], [(1.32, 1.75), (1.68, 1.45), (1.80, 1.0), (2.15, .75)],
                    [(1.12, 1.3), (.80, 1.05), (.72, .6)], [(1.55, 2.75), (1.9, 2.4), (2.25, 2.35)], [(.72, 2.9), (.45, 2.4), (.5, 1.9)]):
            cracks.append(np.array(pts))
    prof = np.vstack([np.c_[np.linspace(0, r0, 10), np.zeros(10)], np.c_[np.linspace(r0, r1, 90), np.linspace(.04, H_, 90)],
                      np.c_[[r1 - .05, r1 - .12], [H_ + .04, H_]], np.c_[np.linspace(r1 - .13, r0 - .10, 50), np.linspace(H_ - .05, .45, 50)], [[0, .4]]])
    ns = len(prof)
    def fn(P, a, t):
        P = P.copy()
        aa = np.broadcast_to(a, P.shape[:2])
        y = P[..., 1]
        P[..., 1] = np.minimum(y, np.maximum(H_ + .04 - chip[None], .5))
        outer = (np.arange(ns)[:, None] >= 10) & (np.arange(ns)[:, None] < 100)
        k = np.where(outer, .045 * (np.abs(np.sin(aa * 6)) - .5) * sstep(1.0, .75, y) * sstep(0, .25, y) + .05 * np.exp(-((y - 1.05) / .05) ** 2) + .045 * np.exp(-((y - 3.12) / .045) ** 2) * (P[..., 1] == y), 0)
        for c in cracks:
            d = poly_dist(aa * 1.1, y, c * [1.1, 1], False)
            k = k - np.where(outer, .10 * np.exp(-(d / .032) ** 2), 0)
        rr = np.hypot(P[..., 0], P[..., 2]) + 1e-9
        P[..., 0] *= 1 + k / rr
        P[..., 2] *= 1 + k / rr
        return P
    M.lathe(prof, x, 240, fn)
    # strawberries in relief on the glass
    spots = [(-.62, 2.0, .36), (.16, 2.3, .40), (.80, 1.85, .33)] if not broken else [(-.64, 2.15, .36), (.74, 1.75, .30)]
    for i, (px, py, s) in enumerate(spots):
        r = np.interp(py, [0, H_], [r0, r1])
        berry(M, (0, 0, 0), s, -90 + 14 * (-1) ** i, i, chain(trs(ry=math.degrees(math.asin(px / r))), trs(px, py, math.sqrt(r * r - px * px) + .05), x), .75, False)


def room(M):
    tumbler(M, chain(trs(0, -1.7, 0), trs(-2.35, -.75, .62, rx=22, rz=7, s=1.12, zs=.36)), False)
    tumbler(M, chain(trs(0, -1.7, 0), trs(1.75, -1.2, .62, rx=22, rz=-13, s=1.12, zs=.36)), True)
    # fallen shards
    rng = np.random.default_rng(5)
    for i, (px, py, s, rz) in enumerate([(3.75, -3.55, .55, 20), (4.55, -2.75, .38, 80), (3.0, -4.25, .34, 140), (4.75, -4.0, .30, 200), (3.95, -1.7, .26, 300), (5.35, -3.3, .22, 30)]):
        q = np.array([(-.5, -.4), (.55, -.55), (.75, .1), (.05, .8)]) + rng.uniform(-.14, .14, (4, 2))
        M.plate([q * s * 1.25], .14, .03, trs(px, py, .10, rx=rng.uniform(-22, 22), ry=rng.uniform(-22, 22), rz=rz))
    # door plate
    x = trs(3.35, 3.05, .20, rx=-5, ry=-7, rz=-5)
    M.plate([rrect(4.3, 1.95, .42)], .26, .09, x)
    M.plate([rrect(3.95, 1.60, .30), rrect(3.75, 1.40, .22)[::-1]], .09, .03, chain(trs(z=.24), x))
    M.text('707', 1.75, .26, chain(trs(0, -.02, .22), x), 'palab.ttf', .05, spacing=1.05)
    for s in (-1, 1):
        M.ball((s * 1.72, 0, .27), (.09, .09, .06), x, n=14)
        M.fine.tube(np.array([[s * 1.72 - .05, -.04, .335], [s * 1.72 + .05, .04, .335]]), .014, x, 5)
    # strawberry plant winding through the scene
    v = vine(M, [(-6.3, -4.6, .05), (-5.5, -3.2, .24), (-5.2, -1.5, .3), (-5.5, .3, .3), (-4.8, 2.0, .3), (-3.3, 3.0, .3), (-1.5, 3.2, .3), (-.2, 4.0, .22), (1.0, 4.65, .08)], .24, .07, 170, 1, twine=True)
    w = vine(M, [(-5.6, -3.4, .2), (-3.8, -4.2, .26), (-1.8, -3.95, .28), (0, -4.4, .24), (1.6, -4.6, .1)], .17, .06, 100, 2, sink=False)
    u = vine(M, [(6.35, -1.2, .06), (5.5, -.3, .22), (4.6, .3, .24), (3.8, 1.2, .14)], .15, .06, 70, 3, sink=False)
    foliage(M, v, 9, 1.1, .32, .1, .97, 1)
    foliage(M, w, 6, 1.0, .29, .1, .97, 2)
    foliage(M, u, 5, .95, .27, .15, .95, 3)
    for i, (C, k, s, dx) in enumerate([(v, .47, .50, -.55), (v, .655, .50, -.1), (v, .80, .46, .15), (v, .93, .42, .1), (v, .22, .50, .55), (w, .52, .30, 0), (u, .30, .52, .1)]):
        hang(M, C, k, s, dx, i)
    for px, py, r, s in ((-5.1, .95, .72, 1), (-.35, 4.05, .66, 2), (-2.9, -4.3, .62, 3), (5.3, .35, .6, 4)):
        flower(M, (px, py, .44), r, (8, 8 * (-1) ** s), ((5, 1, .22), (5, .6, .45)), s, .28)
    current(M, [(-6.2, 4.4), (-5.4, 4.7), (-4.6, 4.45)], 3, seed=2)


# ---------------------------------------------------------------- hat and headband
def travel(M):
    # hand-plaited sun hat, seen from above and in front
    x = trs(-1.9, 1.95, .74, rx=52, rz=11, zs=.33)
    crown = [(0, 1.62), (.55, 1.60), (1.05, 1.44), (1.38, 1.08), (1.52, .58), (1.60, .12)]
    brim = [(1.85, -.02), (2.5, .02), (3.1, .10), (3.55, .02)]
    top = spline(np.array(crown + brim), 190)
    tn = np.gradient(top, axis=0)
    tn /= np.linalg.norm(tn, axis=1, keepdims=True)
    bot = (top + np.c_[tn[:, 1], -tn[:, 0]] * .17)[::-1]
    bot[-1, 0] = 0
    prof = np.vstack([top, bot])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(top, axis=0), axis=1))]
    D = np.r_[d, d[::-1]]
    def weave(P, a, t):
        P = P.copy()
        r = np.hypot(P[..., 0], P[..., 2])
        s = D[:, None] / .17
        ringi = np.floor(s)
        f = s - ringi
        cnt = np.maximum(np.round(r / .16), 5)
        br = np.sqrt(np.clip(np.sin(pi * f), 0, 1)) * (.55 + .45 * np.sin(a * cnt * 2 + (ringi % 2) * pi + f * 3.2 * (1 - 2 * (ringi % 2))))
        up = np.where(np.arange(len(P))[:, None] < 190, 1, 0)
        out = sstep(2.0, 3.55, r)
        P[..., 1] += .10 * br * up + out * (.17 * np.sin(2 * a + .8) + .10 * np.sin(5 * a) + .04 * np.sin(11 * a))
        k = 1 + (.05 * br * up * (r < 1.7) + out * .035 * np.sin(23 * a) * np.sin(9 * a)) / (r + .3)
        P[..., 0] *= k
        P[..., 2] *= k
        return P
    M.lathe(prof, x, 420, weave)
    # plain cord band, tied with a ginkgo leaf
    a = np.linspace(0, 2 * pi, 200, endpoint=False)
    for j, y in enumerate((.18, .32, .46)):
        rr = 1.68 - .05 * j
        M.tube(np.c_[rr * np.cos(a), np.full(200, y), rr * np.sin(a)], .10, x, 12, disp=lambda t, q: .022 * np.sin(t * 2 * pi * 38 + q), closed=True)
    ginkgo(M, (-.95, 1.72, 1.28), -52, .78, seed=4, stem=.4, lift=.10)
    for i in range(16):
        an = -2.9 + i * .37 + .1 * math.sin(i * 5)
        p = x(np.array([[3.45 * math.cos(an), .02, -3.45 * math.sin(an)], [3.75 * math.cos(an + .03), .04, -3.75 * math.sin(an + .03)], [3.95 * math.cos(an + .09), .0, -3.95 * math.sin(an + .09)]]))
        p[:, 2] = np.maximum(p[:, 2], .06)
        M.tube(spline(p, 10), np.linspace(.04, .022, 10), seg=6)
    # wind-blown sash, gathered through an oval clasp that carries our ginkgo
    C = spline([(-6.5, -.7, -.12), (-5.6, -1.75, .22), (-4.3, -2.4, .36), (-2.4, -2.75, .55), (0, -2.75, .66), (2.4, -2.2, .56), (3.9, -1.35, .42), (4.8, -.5, .36)], 170)
    def cloth(C, w, seed, taper=None, amp=.07, thick=.12, tw=0):
        n = len(C)
        t = np.linspace(0, 1, n)
        T = np.gradient(C, axis=0)[:, :2]
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        Nn = np.c_[-T[:, 1], T[:, 0]]
        v = np.linspace(-1, 1, 31)
        ww = w * (np.ones(n) if taper is None else taper(t))
        V, U = np.meshgrid(v, t)
        fold = amp * (np.sin(V * 5 + 6 * noise2(t * 2.2, t * 0 + seed, 1)[:, None] + seed) + .6 * np.sin(V * 9 - U * 7 + seed))
        z = C[:, 2, None] + fold + tw * V * np.sin(U * 7 + seed)
        S = np.stack([C[:, 0, None] + Nn[:, 0, None] * V * ww[:, None], C[:, 1, None] + Nn[:, 1, None] * V * ww[:, None], z], -1)
        M.shell(S, thick)
    cloth(C, .74, 1, lambda t: 1 - .30 * np.exp(-((t - .52) / .10) ** 2), .10)
    i0 = 90
    mid = C[i0]
    d = C[i0 + 2] - C[i0 - 2]
    E = chain(trs(rz=math.degrees(math.atan2(d[1], d[0]))), trs(mid[0], mid[1], mid[2] + .10))
    M.plate([circle(1.62, 90, ry=1.02)], .26, .11, E)
    s = np.linspace(0, 2 * pi, 200, endpoint=False)
    M.tube(np.c_[1.50 * np.cos(s), .90 * np.sin(s), np.full(200, .27)], .085, E, 14, disp=lambda t, q: .026 * np.sin(t * 2 * pi * 34 + q), closed=True)
    ginkgo(M, (-.10, -.52, .27), 84, 1.12, 62, .10, 3, .0, xf=E)
    M.tube(spline([(-.10, -.50, .32), (.02, -.66, .31), (.34, -.70, .29)], 20), np.linspace(.06, .04, 20), E, 10)
    for q in (-1, 1):
        leaf(M, (q * .52, -.52, .27), 90 - q * 38, .85, .15, bend=q * .5, lift=.06, puff=.3, xf=E)
    # knot and tails in the wind
    M.ball((4.85, -.45, .48), (.48, .58, .36), None, lambda D: .09 * np.sin(D[..., 1] * 7 + D[..., 0] * 4))
    tl = lambda t: .55 + .55 * t
    cloth(spline([(4.9, -.3, .42), (5.3, .8, .55), (4.6, 1.9, .5), (5.1, 3.1, .42), (4.5, 4.3, .30)], 110), .42, 3, tl, .06, .10, .16)
    cloth(spline([(5.0, -.5, .40), (5.9, -.2, .40), (6.1, .9, .34), (5.95, 2.0, .3), (6.25, 3.1, .22)], 90), .34, 5, tl, .05, .10, .14)
    # sea below, crests curling over
    for k in range(5):
        o = .20 * k
        t = np.linspace(0, 1, 140)
        L = spline([(6.6, -3.35 - o, -.06), (4.8, -3.42 - o, .08), (2.8, -3.78 - o * .9, .13), (.6, -3.98 - o * .85, .13), (-1.8, -3.92 - o * .9, .13), (-4.0, -3.55 - o, .12), (-5.6, -3.62 - o, .04), (-6.6, -3.9 - o, -.08)], 140)
        M.tube(L, .125 * (1 + .28 * np.sin(t * 13 + k * 1.3)) * (.75 + .25 * np.sin(pi * t)), seg=14)
    for (cx, cy, R, sg) in ((5.05, -2.72, .74, -1), (3.75, -3.22, .50, -1), (-5.35, -3.08, .56, 1)):
        q = np.linspace(0, 1, 120)
        an = np.radians(-100) + q * 2 * pi * 1.5
        rr = R * (1 - q) ** .75
        M.tube(np.c_[cx + sg * rr * np.cos(an), cy + rr * np.sin(an), .12 + .24 * q], .13 * (1 - .5 * q), seg=14)
        for h in range(3):
            M.ball((cx - sg * (R + .10 + .16 * h), cy + .28 + .20 * h, .10), .07 - .013 * h, n=10)
    leafs = [(-5.6, 4.1, 130, 1.0, 1), (2.35, 3.6, 60, 1.05, 2), (3.0, .9, -15, .85, 3), (-5.75, .2, 190, .85, 5)]
    for lx, ly, an, R, sd in leafs:
        ginkgo(M, (lx, ly, .12), an, R, seed=sd, stem=1.0, stem_bend=(-1) ** sd * .7)
    current(M, [(1.2, 4.6), (2.6, 4.75), (3.6, 4.45)], 2, seed=2)
    current(M, [(-6.2, 3.0), (-5.5, 2.75), (-4.9, 3.0)], 3, seed=3)


# ---------------------------------------------------------------- footer
FW = W * 3


def starry_height(X, Y):
    """Van Gogh, The Starry Night (1889), restaged as a 39.6 x 10 panorama."""
    ex = (-13.2, 13.2)
    swirls = [(-3.2, 1.55, 2.5, 1), (1.6, .55, 1.75, -1), (9.2, 1.9, 1.7, 1), (-10.6, -.1, 1.35, -1)]
    stars = [(-18.2, 3.6, .62), (-13.9, 2.6, .75), (-12.0, 4.05, .5), (-8.2, 3.35, .85), (-6.9, .55, .6), (.6, 3.9, .6), (4.4, 3.5, .8), (6.7, 1.1, .55), (12.0, 3.95, .62), (13.1, 1.35, .7), (18.6, .9, .55)]
    moon = (16.2, 3.1, 1.15)
    # flow field
    U = 1 + .25 * np.sin(Y * .9)
    V = .42 * np.cos(X * .42 + .5) + .18 * np.cos(X * .95 + Y)
    for cx, cy, R, s in swirls:
        dx, dy = X - cx, (Y - cy) * 1.12
        r = np.hypot(dx, dy) + 1e-6
        w = np.exp(-(r / (R * 1.02)) ** 4) * 6
        U = U + w * (-s * dy / r - .22 * dx / r)
        V = V + w * (s * dx / r - .22 * dy / r)
    for cx, cy, R in stars + [moon]:
        dx, dy = X - cx, Y - cy
        r = np.hypot(dx, dy) + 1e-6
        w = np.exp(-(r / (R * 1.55)) ** 4) * 9
        U = U + w * (-dy / r)
        V = V + w * (dx / r)
    hill = -2.15 + .55 * np.sin(X * .21 + .4) + .42 * np.sin(X * .52 + 2.0) + .16 * np.sin(X * 1.3) + 1.1 * sstep(6, 19, X)
    hill2 = -3.0 + .35 * np.sin(X * .35 + 2.6) + .22 * np.sin(X * .9 + .5) + .5 * sstep(8, 19, X)
    front = -4.0 + .25 * np.sin(X * .5 + 1)
    land = Y < hill
    U = np.where(land, 1, U)
    V = np.where(land, .55 * np.cos(X * .6 + Y * 1.3), V)
    cyp = [(-16.4, 4.55, 1.35), (-14.75, .7, .85)]
    cm = np.zeros(X.shape)
    for cx, top, wd in cyp:
        h = np.clip((Y + 5.1) / (top + 5.1), 0, 1.0)
        half = wd * (1 - h) ** .62 * (.62 + .5 * np.sin(np.clip(h * 1.25, 0, 1) * pi)) * (1 + .16 * np.sin(Y * 3.1 + cx) + .08 * np.sin(Y * 7.3))
        c = cx + .16 * np.sin(Y * 1.5 + cx) * (1 - h * .4)
        cm = np.maximum(cm, np.where(Y < top, np.clip(1 - np.abs(X - c) / np.maximum(half, 1e-3), 0, 1), 0))
    U = np.where(cm > 0, .55 * np.sin(Y * 2.0 + X * 2.4), U)
    V = np.where(cm > 0, 1, V)
    m = np.hypot(U, V)
    U, V = U / m, V / m
    # brush strokes: noise dragged along the flow
    res = X[1, 0] - X[0, 0]
    rng = np.random.default_rng(4)
    ns = blur(rng.standard_normal(X.shape), 2)
    ns /= ns.std()
    I, J = np.meshgrid(np.arange(X.shape[0]), np.arange(X.shape[1]), indexing='ij')
    acc = ns.copy()
    for sg in (1, -1):
        px, py = I.astype(float), J.astype(float)
        for _ in range(17):
            ii, jj = np.clip(px.round().astype(int), 0, X.shape[0] - 1), np.clip(py.round().astype(int), 0, X.shape[1] - 1)
            px, py = px + sg * U[ii, jj] * 1.5, py + sg * V[ii, jj] * 1.5
            acc += ns[np.clip(px.round().astype(int), 0, X.shape[0] - 1), np.clip(py.round().astype(int), 0, X.shape[1] - 1)]
    acc = blur(acc, 1)
    acc /= acc.std()
    st = np.tanh(acc * 1.1)
    z = .13 + .085 * st
    # rolling bands and spirals
    band = np.sin((Y - .55 * np.sin(X * .42 + .5)) * 3.4)
    z += .07 * band * (Y > hill)
    for cx, cy, R, s in swirls:
        dx, dy = X - cx, (Y - cy) * 1.12
        r = np.hypot(dx, dy) + 1e-6
        an = np.arctan2(dy, dx)
        g = np.exp(-(r / R) ** 4)
        sp = np.sin(an * 1 - s * np.log(r + .12) * 4.6 + 1)
        z += g * (.26 * sp * sstep(0, .25, r) + .26 * (1 - r / R / 1.6))
    for cx, cy, R in stars:
        r = np.hypot(X - cx, Y - cy)
        z += .46 * np.sqrt(np.clip(1 - (r / (R * .46)) ** 2, 0, 1)) + .13 * np.cos(r / R * 9) * np.exp(-(r / (R * 1.35)) ** 3) + .10 * np.exp(-(r / (R * 1.5)) ** 2)
    cx, cy, R = moon
    r = np.hypot(X - cx, Y - cy)
    rin = np.hypot(X - cx - .36, Y - cy - .16)
    cres = sstep(.04, -.04, r - R * .72) * sstep(-.04, .04, rin - R * .56)
    prof = np.sqrt(np.clip(1 - ((r - R * .40) / (R * .42)) ** 2, .1, 1))
    z += .14 * np.exp(-(r / (R * 1.6)) ** 2) + .12 * np.cos((r / R - .72) * 9) * np.exp(-(r / (R * 1.5)) ** 4) * sstep(R * .72, R * .9, r)
    z = z * (1 - .8 * sstep(.05, -.05, r - R * .78)) + (.24 + .05 * st) * .8 * sstep(.05, -.05, r - R * .78) + .62 * cres * prof - .10 * np.exp(-((r - R * .86) / (R * .10)) ** 2)
    # hills, trees, village
    def layer(z, top, h, soft, k):
        d = top - Y
        b = h + .18 * (1 - np.exp(-np.maximum(d, 0) / soft)) + k * st + .05 * np.exp(-((d - .06) / .07) ** 2)
        return z + (b - z) * sstep(-.04, .05, d)
    z = layer(z, hill, .30, .30, .055)
    z = layer(z, hill2, .45, .30, .06)
    bx = np.sin(X * 2.6) + np.sin(X * 4.3 + 1)
    trng = np.random.default_rng(9)
    for tx in np.sort(trng.uniform(-13, 19.3, 46)):
        rr = trng.uniform(.26, .52)
        ty = np.interp(tx, X[:, 0], hill2[:, 0]) - trng.uniform(.25, 1.0)
        q = np.hypot(X - tx, (Y - ty) * 1.1) / rr
        dome = .46 + .30 * np.sqrt(np.clip(1 - q ** 2, 0, 1)) + .05 * np.sin(np.arctan2(Y - ty, X - tx) * 2 + q * 11)
        z = np.maximum(z, z + (dome - z) * sstep(1.05, .92, q))
    z = layer(z, front, .46, .25, .05)
    houses = [(-9.6, -4.1, .95, .62, .6), (-8.3, -3.85, .8, .55, .5), (-7.1, -4.25, 1.05, .6, .65), (-5.7, -3.9, .75, .6, .5), (-4.4, -4.3, 1.0, .6, .6), (-2.95, -3.95, .85, .6, .55),
              (1.2, -4.05, .95, .6, .6), (2.55, -4.3, .85, .55, .55), (3.8, -3.95, 1.0, .62, .6), (5.3, -4.25, .9, .6, .55), (6.8, -4.0, .8, .55, .5), (8.2, -4.3, 1.0, .6, .6)]
    def house(z, cx, by, w, wall, roof, lift=.72, gable=True):
        aa = lambda q: sstep(-.028, .028, q)
        dx = np.abs(X - cx)
        body = aa(w / 2 - dx) * aa(Y - by) * aa(by + wall - Y)
        z = z + (lift + .02 * st - z) * body
        for q in (-.24, .2):
            z = z - .16 * aa(.085 - np.abs(X - cx - q * w)) * aa(.12 - np.abs(Y - by - wall * .5))
        t = (Y - by - wall) / roof
        slope = 1 - np.clip(t, 0, 1) if gable else 1 - .30 * np.clip(t, 0, 1)
        rf = aa((t + .12) * roof) * aa((1 - t) * roof) * aa((w / 2 + .13) * slope - dx)
        ridge = -.16 * dx / w if gable else -.13 * np.clip(t, 0, 1)
        return z + (lift + .19 + ridge + .016 * np.sin(Y * 38) - z) * rf
    for i, h in enumerate(houses):
        cx, by, w, wall, roof = h
        z = house(z, *h) if i % 3 == 0 else house(z, cx, by, w * 1.15, wall * .9, roof * .72, .70, False)
    z = house(z, -.75, -4.2, 1.5, .95, .75, .80)
    z = house(z, -.15, -4.2, .62, 1.75, 2.35, .92)
    # cypress flames
    fl = np.where(cm > 0, .50 + .62 * np.sqrt(np.clip(cm, 0, 1)) + .13 * st + .07 * np.sin(X * 9 + 3 * np.sin(Y * 1.6)), -1)
    z = np.maximum(z, fl)
    # frame melts to the calm wall at the top edge and the sides
    e = sstep(0, 1.3, 5 - Y) * sstep(0, 1.15, Y + 5) * sstep(0, .9, FW / 2 - np.abs(X))
    keep = np.maximum(e, sstep(0, .25, 5 - Y) * (cm > 0) * sstep(0, 1.15, Y + 5))
    return np.maximum(z, 0) * keep


TILES = {'int_guitar': (guitar, None), 'int_tennis': (tennis, None), 'int_ring': (ring, None),
         'int_music': (music, None), 'int_room707': (room, None), 'int_travel': (travel, None)}
