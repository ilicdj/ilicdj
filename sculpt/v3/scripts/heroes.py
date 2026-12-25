"""Hero objects kept from iteration 2, without their garnish."""
from flora import *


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
            F.tube(np.array([[-hw, fy(i), .738], [hw, fy(i), .738]]), .009, x, 6)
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
        F.tube(np.array([[a, -1.30, top + .19], [a, -.3, .775], [b, 5.34, .795], [cxk, y, .66]]), .0065 + .0012 * (5 - k), x, 6)
    # cable leaves the body and draws two loops
    C = spline([(-4.95, -2.95, .42), (-5.55, -3.6, .24), (-4.7, -4.45, .06), (-2.9, -4.30, -.09), (-1.1, -3.55, .03), (1.3, -3.25, .22), (3.2, -3.85, .20), (4.85, -3.30, .10), (4.80, -1.95, .05),
                (3.35, -1.65, .24), (2.60, -2.70, .40), (3.55, -3.70, .42), (4.95, -4.10, .20), (5.8, -3.1, .13)], 420)
    M.tube(C, .105 * (1 + .10 * noise2(np.linspace(0, 9, 420), np.zeros(420), 1)), seg=18, flat=.9)
    d = math.degrees(math.atan2(*(C[-1] - C[-6])[1::-1]))
    j = chain(trs(rz=d - 90), trs(C[-1][0], C[-1][1], .22))
    F.lathe([(0, 0), (.12, 0), (.15, .10), (.19, .14), (.20, .62), (.17, .68), (.085, .70), (.085, 1.02), (.065, 1.05), (.065, 1.10), (.085, 1.13), (.05, 1.24), (0, 1.26)], j, 40,
            lambda P, a, s: P * np.stack([1 + .04 * np.sign(np.sin(20 * a)) * ((P[..., 1] > .2) & (P[..., 1] < .56))] * 1 + [np.ones(P.shape[:2])] + [1 + .04 * np.sign(np.sin(20 * a)) * ((P[..., 1] > .2) & (P[..., 1] < .56))], -1))


def tennis(M):
    """A racket left lying with two balls. Nothing else."""
    F = M.fine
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
    F.text('24', 2.9, .10, chain(trs(0, -.02, .02, rz=28), x), 'palab.ttf', .03)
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
    ball((3.35, -2.55, .56), 1.0, (28, 34, 15))
    ball((5.1, 1.35, .34), .72, (-40, 10, 70))


def moon(M, xf, s):
    a = np.linspace(-.72 * pi, .72 * pi, 40)
    o = np.c_[-np.cos(a), np.sin(a)]
    b = np.linspace(.72 * pi, -.72 * pi, 40)[1:-1]
    c = np.c_[-.28 - .0 * b - .62 * np.cos(b), .84 * np.sin(b)] + [.62, 0]
    M.plate([np.vstack([o, c])[::-1] * s], .11, .035, xf)


def star(M, xf, s):
    a = np.linspace(0, 2 * pi, 8, endpoint=False) + .39
    r = np.where(np.arange(8) % 2 == 0, 1.0, .36)
    M.plate([np.c_[r * np.cos(a), r * np.sin(a)] * s], .09, .025, xf)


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
    spots = [(-.28, 2.35, .46, -18, moon), (.52, 2.75, .15, 10, star), (.80, 2.12, .11, 30, star), (.30, 1.86, .09, 0, star), (-.95, 2.85, .10, 20, star)] if not broken else [(-.72, 2.62, .16, 12, star), (-.98, 1.95, .11, -6, star), (-.42, 2.02, .09, 40, star)]
    for px, py, s, rz, f in spots:
        r = np.interp(py, [0, H_], [r0, r1])
        f(M, chain(trs(rz=rz), trs(ry=math.degrees(math.asin(px / r))), trs(px, py, math.sqrt(r * r - px * px) - .03), x), s)


def room(M):
    """Our own still life: two friends' glasses, moon and stars, one cracked through, and the key they shared."""
    tumbler(M, chain(trs(0, -1.85, 0), trs(-2.05, -1.15, .64, rx=21, rz=5, s=1.10, zs=.35)), False)
    tumbler(M, chain(trs(0, -1.85, 0), trs(1.75, -1.35, .64, rx=21, rz=-11, s=1.10, zs=.35)), True)
    # shards: curved, wedge-edged, some standing
    rng = np.random.default_rng(8)
    for px, py, s, rz in ((3.75, -3.15, .62, 20), (4.55, -2.55, .40, 80), (3.15, -3.75, .40, 140), (4.75, -3.55, .34, 200), (3.75, -2.30, .28, 300), (2.55, -3.62, .24, 30), (5.3, -3.05, .22, 95), (4.2, -4.05, .20, 10), (3.45, -4.25, .15, 60)):
        poly = np.array([(-.55, -.42), (.10, -.62), (.62, -.30), (.42, .28), (.02, .92), (-.30, .30)]) + rng.uniform(-.12, .12, (6, 2))
        M.plate([poly * s], .11, .028, trs(px, py, .19, rx=rng.uniform(-24, 24), ry=rng.uniform(-24, 24), rz=rz))
    # one key for two people, hung from a nail by a loose cord
    x = trs(-.05, 3.35, .26, rz=-9, rx=-4)
    a = np.linspace(0, 2 * pi, 90, endpoint=False)
    for s in (-1, 0, 1):
        c = (.40 * s, .36 if s == 0 else 0)
        M.tube(np.c_[c[0] + .34 * np.cos(a), c[1] + .34 * np.sin(a), 0 * a], .095, x, 14, closed=True)
    M.tube(np.array([[0, -.22, 0], [0, -1.0, 0], [0, -2.35, 0]]), .115, x, 18)
    for y in (-.50, -.64):
        M.lathe([(0, -.04), (.21, -.04), (.21, .04), (0, .04)], chain(trs(0, y, 0), x), 30)
    M.plate([[(.05, -2.28), (.66, -2.28), (.66, -2.02), (.46, -2.02), (.46, -1.90), (.62, -1.90), (.62, -1.66), (.05, -1.66)]], .15, .03, chain(trs(0, 0, -.07), x))
    q = x(np.array([[0, .62, .05]]))[0]
    M.ball((-.75, 5.55, .26), (.15, .15, .15), n=20)
    M.tube(np.array([[-.75, 5.55, -.1], [-.75, 5.55, .24]]), .07, seg=12)
    for s in (-1, 1):
        M.tube(spline([(-.75 + .10 * s, 5.58, .20), (-.78 + .36 * s, 5.05, .16), (-.25 + .20 * s, 4.40, .18), (q[0] + .05 * s, q[1], .30)], 60), .050, seg=10, disp=lambda t, k: .012 * np.sin(t * 170 + 2 * k))
