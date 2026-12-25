from flora import *


def chisel(P, seed=0, amp=.02):
    return amp * (noise(P, 2.2) + .6 * noise(P + seed, 5.5))


# ------------------------------------------------------------------ Vue + TypeScript
def vue(M):
    """Two carved keystones standing in a burst of fern. Silhouette: a fan."""
    for i, (an, L, b, w) in enumerate([(160, 5.2, -.55, 1.25), (137, 5.9, -.42, 1.3), (114, 6.3, -.22, 1.3), (91, 6.5, .05, 1.3), (67, 6.4, .25, 1.3), (44, 6.2, .42, 1.3), (22, 5.7, .55, 1.25)]):
        frond(M, (.1 + .25 * math.cos(math.radians(an)), -2.2), an, L, b, w, 15, .10, .26, 60, .20, i, t0=.36)
    # Vue: nested chevrons cut like a gem, each with a raised inner field
    x = trs(-1.35, .25, .34, rx=-5, ry=8, rz=4, s=2.95)
    outer = [(-1, .87), (-.605, .87), (0, -.175), (.605, .87), (1, .87), (0, -.87)]
    inner = [(-.565, .87), (-.235, .87), (0, .465), (.235, .87), (.565, .87), (0, -.115)]
    M.plate([outer], .20, .055, x)
    M.plate([[(-.70, .85), (-.30, .85), (0, .32), (.30, .85), (.70, .85), (0, -.38)]], .10, .03, x)
    M.plate([inner], .30, .055, x)
    M.plate([[(-.90, .815), (-.635, .815), (0, -.285), (.635, .815), (.90, .815), (0, -.755)]], .025, .01, chain(trs(z=.195), x))
    M.plate([[(-.475, .82), (-.265, .82), (0, .365), (.265, .82), (.475, .82), (0, -.01)]], .025, .01, chain(trs(z=.295), x))
    # TypeScript block leaning on it
    x = trs(2.75, -.75, .42, rx=5, ry=-10, rz=-9)
    M.plate([rrect(3.5, 3.5, .22, 8)], .50, .12, x)
    M.plate([rrect(3.5, 3.5, .22, 8), rrect(3.22, 3.22, .14, 8)[::-1]], .06, .025, chain(trs(z=.47), x))
    M.fine.text('TS', 2.15, .20, chain(trs(.36, -.62, .47), x), 'segoeuib.ttf', .035)
    # rubble and undergrowth
    rng = np.random.default_rng(2)
    for i in range(17):
        px = -4.3 + 8.4 * i / 16 + rng.uniform(-.2, .2)
        r = rng.uniform(.20, .52) * (1.15 - abs(px) / 9)
        sd = rng.uniform(0, 50)
        M.ball((px, -3.15 - .25 * math.cos(px * .5) + rng.uniform(-.25, .1), .14), (r * 1.25, r * .8, r * .8), None, lambda D, sd=sd: .22 * noise(D + sd, 1.6) + .05 * noise(D + sd, 5), 34)
    for i, (px, an, L, b) in enumerate([(-3.6, 168, 2.1, -.7), (-2.7, 205, 1.7, .6), (3.9, 14, 2.1, .7), (3.1, -22, 1.8, -.6), (-.6, 236, 1.5, .5), (1.3, -58, 1.5, -.5)]):
        frond(M, (px, -3.0), an, L, b, .55, 13, .22, .42, 60, .24, i + 20, r=.05)
    wild_rose(M, (-3.45, -2.75, .55), .92, (16, -12), 3)
    wild_rose(M, (-2.35, -3.45, .50), .62, (20, 4), 4)
    dahlia(M, (.75, -3.05, .55), .98, (22, 6), 5)
    for q, an in (((-4.45, -2.2), 128), ((1.75, -3.7), -35), ((-1.2, -3.75), 215)):
        leaf2(M, (*q, .2), an, 1.25, .38, .4, .35, 9, seed=int(an))


# ------------------------------------------------------------------ Pinia + TanStack
def pineapple(M, c, a, b, xf_, sq):
    """Every eye is modelled: swollen hexagonal scale, sunken heart, papery thorn."""
    x = chain(xf_, trs(*c, zs=sq))
    prof = lambda t: a * (np.sin(np.clip(t, 0, 1) * pi) ** .46) * (1.02 - .10 * t)
    t = np.linspace(0, 1, 90)[:, None]
    q = np.linspace(0, 2 * pi, 120, endpoint=False)[None]
    M.grid(np.stack([prof(t) * np.sin(q) * .95, b * (2 * t - 1) * np.ones_like(q), prof(t) * np.cos(q) * .95], -1), x, wrap_v=True)
    rows, cnt = 12, 13
    for j in range(rows):
        t = .055 + .89 * (j + .5) / rows
        r = float(prof(t))
        dt = 1e-3
        slope = math.atan2(float(prof(t + dt) - prof(t - dt)), 2 * dt * 2 * b)
        ew = pi * r / cnt * 1.04
        eh = b * .89 / rows * 1.50
        for i in range(cnt):
            th = 2 * pi * (i + .5 * (j % 2)) / cnt
            th = (th + pi) % (2 * pi) - pi
            if abs(th) > 1.75:
                continue
            f = chain(trs(rx=math.degrees(slope)), trs(z=r * .95), trs(ry=math.degrees(th)), trs(y=b * (2 * t - 1)), x)
            u, k = np.linspace(0, 1, 13)[:, None], np.linspace(0, 2 * pi, 30, endpoint=False)[None]
            hexr = np.cos(pi / 6) / np.cos((k + pi / 6) % (pi / 3) - pi / 6)
            hexr = .35 + .65 * hexr
            dome = .20 * ew * 2.2 * (1 - u ** 3.2) - .16 * ew * np.exp(-(u / .26) ** 2)
            M.grid(np.stack([u * ew * hexr * np.sin(k), u * eh * hexr * np.cos(k), (dome - .08 * u ** 8) * np.ones_like(k)], -1), f, wrap_v=True)
            M.ball((0, 0, -.06), (ew * .86, eh * .86, .14), f, n=14)
            leaf2(M, (0, -eh * .15, .30 * ew), 90 + 10 * math.sin(i * 7 + j), eh * 1.10, ew * .26, .12, .15 * ew, fold=-.3, veins=2, res=(14, 7), thick=.05, xf=f)
    # crown: stiff swords in five tiers
    for k in range(5):
        n = 11 - k
        for i in range(n):
            u = (i / (n - 1) - .5) * 2
            an = 90 - u * (86 - 15 * k)
            L = a * (1.10 + .34 * k) * (1 - .22 * abs(u)) * 1.02
            leaf2(M, (.30 * a * u * (1 - .15 * k), b * .93 + .10 * k, .30 * a - .02 * k + .12 * (1 - abs(u))), an, L, .165 * a * (1 - .06 * k), -u * (.85 - .1 * k), .34 * (1 - .15 * k), teeth=0, fold=.55, veins=1, vein=0, wave=.02, shape=.52, res=(34, 11), thick=.07, xf=x, seed=i)


def tropic(M):
    """Pinia's pineapple in the foreground, TanStack's island on the horizon."""
    # leaves behind the fruit
    for i, (an, L, b) in enumerate([(163, 3.5, -.5), (196, 3.3, .45), (128, 4.0, -.45)]):
        leaf2(M, (-2.2 + .8 * math.cos(math.radians(an)), -1.4 + .8 * math.sin(math.radians(an)), .10), an, L, .92, b, .45, teeth=0, veins=13, seed=i, fold=.16, wave=.12, res=(120, 41), relief=.8, vein=.07)
    frond(M, (-1.3, -2.6), 226, 3.3, .45, 1.25, 12, .12, .4, 46, .13, 3, .7)
    leaf2(M, (-1.0, .1, .08), 50, 4.3, .80, -.38, .40, veins=15, seed=4, fold=.16, wave=.12, res=(120, 41), relief=.8, vein=.07)
    pineapple(M, (-2.05, -1.15, .42), 1.72, 2.35, trs(rz=9), .52)
    # horizon: sun, sea, island
    M.lathe([(0, 0), (1.55, 0), (1.55, .06), (1.44, .10), (0, .10)], chain(trs(rx=90), trs(3.15, -.55, -.01)), 120)
    for r0 in (1.78, 2.06, 2.40):
        q = np.linspace(.12 * pi, .88 * pi, 90)
        M.tube(np.c_[3.15 + r0 * np.cos(q), -.55 + r0 * np.sin(q), np.full(90, .0)], .045 * np.sin(np.linspace(.05, pi - .05, 90)) ** .5, seg=10)
    def sea(X, Y):
        d = -1.30 - Y
        amp = sstep(.0, .5, X) * sstep(6.5, 5.3, X)
        ph = Y * 7.5 + .9 * np.sin(X * 1.25 + Y * 2.3) + .35 * np.sin(X * 3.4 - Y)
        crest = (.5 + .5 * np.sin(ph)) ** 2.2
        z = .05 + .13 * crest * sstep(0, .5, d) + .05 * sstep(0, 2.0, d)
        return np.where(d > 0, z * amp * sstep(-3.95, -3.3, Y) - .02 * (1 - amp), -.1)
    M.patch(-.2, 6.5, -4.0, -1.25, sea, .03)
    M.ball((3.25, -1.95, .10), (2.05, .66, .42), None, lambda D: .07 * noise(D, 2.4) + .04 * noise(D, 7), 60)
    for k in range(4):
        q = np.linspace(.75 + .12 * k, 5.95 - .12 * k, 140)
        e = np.sin(np.linspace(0, pi, 140))
        M.tube(np.c_[q, -2.10 - .28 * k + .07 * np.sin(q * 2.3 + k * 2), (.25 - .035 * k) * e ** .5 - .12 * (1 - e)], .145 * e ** .4 + .02, seg=16, disp=lambda t, a, k=k: .018 * np.sin(t * 26 + 2 * a + k))
    for px, py, r in ((1.75, -1.72, .20), (4.85, -1.70, .24), (4.45, -1.84, .15), (2.15, -1.86, .14)):
        M.ball((px, py, .14), (r * 1.3, r, r), None, lambda D: .18 * noise(D + px, 2), 24)
    def palm(pts, r, R, sd):
        C = spline(pts, 90)
        t = np.linspace(0, 1, 90)
        M.tube(C, r * (1.35 - .55 * t + .5 * np.exp(-(t / .06) ** 2)), seg=20, disp=lambda q, a: .20 * r * (((q * 17) % 1.0) - .4))
        top = C[-1]
        for i, an in enumerate((8, 38, 72, 112, 146, 176, 206, -26)):
            s = -1 if abs(an) < 90 else 1
            frond(M, (top[0], top[1]), an, R * (1 - .12 * (i % 2)), s * 1.35, .36 * R, 9, top[2] - .02 + .05 * (i % 3), .20, 42, .15, sd + i, .7, .035)
        for q in ((-.13, -.10), (.13, -.13), (.0, -.22)):
            M.ball((top[0] + q[0], top[1] + q[1], top[2] + .13), .13, n=16)
    palm([(3.05, -1.50, .35), (2.75, -.55, .40), (2.95, .55, .42), (3.55, 1.55, .42)], .125, 1.95, 1)
    palm([(3.75, -1.55, .33), (4.25, -.95, .36), (4.55, -.30, .38), (5.05, .20, .38)], .095, 1.20, 30)
    for i, (px, py, s) in enumerate(((1.15, 2.9, .42), (1.95, 3.45, .32), (5.25, 2.6, .34))):  # gulls
        for d in (-1, 1):
            t = np.linspace(0, 1, 26)
            M.tube(np.c_[px + d * s * t * 1.25, py + s * (.55 * np.sin(pi * t * .80) - .10 * t), .10 + .10 * np.sin(pi * t)], .075 * s / .4 * (1 - t) ** .6 + .012, seg=10)
        M.ball((px, py - .02, .11), (.07, .16 * s / .4, .06), n=12)
    # foreground
    for q, an, L, b in (((-3.6, -3.35), 200, 1.8, .4), ((-.9, -3.45), -18, 2.0, -.3), ((-2.2, -3.75), 262, 1.3, .3), ((-.5, -3.0), 12, 1.7, .4)):
        leaf2(M, (*q, .28), an, L, .46, b, .45, veins=9, fold=.25, seed=int(L * 9))
    wild_rose(M, (-.75, -3.55, .62), .82, (18, 10), 9)
    wild_rose(M, (-3.75, -3.15, .55), .66, (14, -16), 10)


# ------------------------------------------------------------------ table and form
def ui(M):
    """A stack of working screens with a turned corner. Neutral product data only."""
    F = M.fine
    rg, sb, bd = 'segoeui.ttf', 'seguisb.ttf', 'segoeuib.ttf'
    back = trs(-1.25, 1.05, .10, rz=5.5)
    M.plate([rrect(8.6, 5.9, .3, 9)], .14, .05, back)
    x = trs(-1.75, .55, .24, rx=-2, ry=4, rz=1.5)
    M.plate([rrect(8.5, 6.3, .32, 9)], .24, .08, x)
    on = lambda a, b, z=.23, **k: chain(trs(a, b, z, **k), x)
    T = lambda s, a, b, sz=.36, f=rg, z=.23, al='LEFT', h=.055: F.text(s, sz, h, on(a, b, z), f, .008, al)
    def box(a, b, w, h, r=.1, t=.07, z=.21, hole=0, fr=None):
        P = [rrect(w, h, r, 6)] + ([rrect(w - hole, h - hole, max(r - hole / 2, .02), 6)[::-1]] if hole else [])
        F.plate(P, t, min(.022, t / 3), fr or on(a, b, z))
    T('Orders', -3.95, 2.67, .56, bd)
    box(.25, 2.67, 2.55, .50, .24, hole=.09)
    icon(M, 'search', on(-.75, 2.67, .28), .30, .021)
    T('Search', -.50, 2.67, .30)
    box(2.95, 2.67, 1.75, .54, .25, .15, .22)
    T('+  New', 2.95, 2.68, .33, sb, .365, 'CENTER')
    # header
    M.plate([rrect(8.05, .60, .12)], .10, .035, on(0, 1.93, .21))
    cx = (-3.80, -3.40, -2.30, .28, 2.62)
    box(cx[0], 1.93, .26, .26, .06, .05, .30, .07)
    for s, c, al in (('No.', cx[1], 'LEFT'), ('Customer', cx[2], 'LEFT'), ('Status', cx[3], 'LEFT'), ('Total', cx[4], 'RIGHT')):
        T(s, c, 1.93, .34, sb, .30, al)
    F.plate([[(-.09, -.05), (.09, -.05), (0, .07)]], .05, .012, on(-.60, 1.94, .30))
    data = (('1042', 'J. Carter', 'Paid', '$240', 1), ('1041', 'M. Rossi', 'Open', '$1,180', 0), ('1040', 'L. Weber', 'Paid', '$96', 1), ('1039', 'K. Tanaka', 'Late', '$412', 0), ('1038', 'E. Dubois', 'Paid', '$75', 0), ('1037', 'P. Silva', 'Open', '$630', 0))
    for i, (n, who, st, tot, ck) in enumerate(data):
        y = 1.28 - i * .625
        if ck:
            M.plate([rrect(8.05, .57, .10)], .055, .02, on(0, y, .22))
        z = .27 if ck else .23
        F.tube(np.array([[-4.0, y - .312, .235], [4.0, y - .312, .235]]), .013, x, 5)
        if ck:
            box(cx[0], y, .28, .28, .07, .08, z)
            F.tube(resample(np.array([(cx[0] - .08, y, z + .09), (cx[0] - .02, y - .07, z + .09), (cx[0] + .09, y + .07, z + .09)]), 12), .020, x, 8)
        else:
            box(cx[0], y, .26, .26, .06, .05, z, .07)
        T(n, cx[1], y, .32, rg, z)
        F.lathe([(0, 0), (.20, 0), (.20, .05), (.17, .075), (0, .075)], chain(trs(rx=90), on(cx[2] + .20, y, z)), 30)
        F.ball((cx[2] + .20, y + .055, z + .085), (.068, .068, .05), x, n=10)
        F.ball((cx[2] + .20, y - .09, z + .075), (.115, .065, .05), x, n=10)
        T(who, cx[2] + .55, y, .33, rg, z)
        box(cx[3] + .48, y, 1.02, .38, .18, .09, z)
        T(st, cx[3] + .48, y + .005, .28, sb, z + .085, 'CENTER')
        T(tot, cx[4], y, .33, sb, z, 'RIGHT')
    T('1-6 of 128', -3.95, -2.72, .28)
    for k, s in enumerate(('1', '2', '3')):
        if k == 0:
            box(.35, -2.72, .42, .42, .10, .10)
        T(s, .35 + .55 * k, -2.71, .30, sb, .30 if k == 0 else .23, 'CENTER')
    for cc, s in ((-.25, 1), (2.0, -1)):
        F.tube(resample(np.array([(cc + .05 * s, -2.60, .26), (cc - .06 * s, -2.72, .26), (cc + .05 * s, -2.84, .26)]), 12), .020, x, 8)
    # form
    y0 = trs(3.95, -1.05, .66, rx=3, ry=-7, rz=-5)
    M.plate([rrect(4.55, 6.7, .34, 9)], .27, .09, y0)
    M.plate([rrect(3.6, 5.6, .3)], .62, .1, chain(trs(0, 0, -.58), y0))
    o2 = lambda a, b, z=.26: chain(trs(a, b, z), y0)
    T2 = lambda s, a, b, sz=.32, f=rg, z=.26, al='LEFT', h=.055: F.text(s, sz, h, o2(a, b, z), f, .008, al)
    B2 = lambda a, b, w, h, r=.1, t=.07, z=.245, hole=0: box(a, b, w, h, r, t, z, hole, o2(a, b, z))
    T2('New order', -1.92, 2.78, .50, bd)
    for s in (-1, 1):
        F.tube(np.array([[1.72 - .11 * s, 2.68, .29], [1.72 + .11 * s, 2.90, .29]]), .022, y0, 8)
    F.tube(np.array([[-2.1, 2.38, .27], [2.1, 2.38, .27]]), .014, y0, 6)
    def field(a, b, w, lab, val, t=.06, thick=.075):
        T2(lab, a - w / 2 + .02, b + .44, .27, sb)
        B2(a, b, w, .52, .12, t, hole=thick)
        T2(val, a - w / 2 + .18, b, .31)
    field(0, 1.55, 3.95, 'Customer', 'J. Carter')
    field(0, .55, 3.95, 'Email', 'name@mail.com', .11, .11)
    F.tube(np.array([[.42, .40, .30], [.42, .70, .30]]), .015, y0, 6)
    field(-1.05, -.45, 1.85, 'Quantity', '12')
    for s in (-1, 1):
        F.tube(resample(np.array([(-.52, -.45 + s * .07, .29), (-.44, -.45 + s * .15, .29), (-.36, -.45 + s * .07, .29)]), 10), .018, y0, 7)
    field(1.05, -.45, 1.85, 'Delivery', 'Express')
    F.tube(resample(np.array([(1.58, -.41, .29), (1.68, -.51, .29), (1.78, -.41, .29)]), 10), .020, y0, 7)
    for k, (s, act) in enumerate((('Card', 1), ('Invoice', 0))):
        q = np.linspace(0, 2 * pi, 28, endpoint=False)
        c0 = -1.80 + 1.75 * k
        F.tube(np.c_[c0 + .135 * np.cos(q), -1.20 + .135 * np.sin(q), np.full(28, .28)], .026, y0, 8, closed=True)
        if act:
            F.ball((c0, -1.20, .28), (.07, .07, .05), y0, n=12)
        T2(s, c0 + .28, -1.20, .31)
    B2(-1.60, -1.80, .66, .36, .175, .09)
    F.ball((-1.46, -1.80, .345), (.135, .135, .07), y0, n=16)
    T2('Send a copy', -1.10, -1.80, .31)
    B2(-1.05, -2.65, 1.85, .62, .14, .07, hole=.08)
    T2('Cancel', -1.05, -2.645, .34, sb, .27, 'CENTER')
    M.plate([rrect(1.85, .62, .14)], .16, .05, o2(1.05, -2.65, .23))
    T2('Save', 1.05, -2.645, .36, bd, .385, 'CENTER')
    # pointer resting on Save
    pt = np.array([(0, 0), (0, -1.0), (.235, -.79), (.40, -1.15), (.555, -1.08), (.40, -.725), (.70, -.70)])
    F.plate([pt * .82], .13, .04, chain(trs(1.42, -2.72, .56, rx=0, ry=-6, rz=6), y0))
    # loose leaves blown across
    for c, an, R, sd in (((-5.35, 3.75, .35), 118, 1.0, 1), ((5.05, 3.55, .25), 62, 1.15, 2), ((-3.2, -3.75, .22), 236, .95, 3), ((.55, -3.95, .16), -52, .72, 5)):
        ginkgo(M, c, an, R, 70, .42, sd, .9, (-1) ** sd * .8)


# ------------------------------------------------------------------ lucide (ISC licence)
ICONS = {
 'user': ['M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2', (12, 7, 4)],
 'home': ['M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8', 'M3 10a2 2 0 0 1 .709-1.528l7-6a2 2 0 0 1 2.582 0l7 6A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z'],
 'search': ['M21 21L16.66 16.66', (11, 11, 8)],
 'link': ['M15 3h6v6', 'M10 14L21 3', 'M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6'],
 'copy': ['M10 8h10a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H10a2 2 0 0 1-2-2V10a2 2 0 0 1 2-2z', 'M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2'],
 'pencil': ['M21.174 6.812a1 1 0 0 0-3.986-3.987L3.842 16.174a2 2 0 0 0-.5.83l-1.321 4.352a.5.5 0 0 0 .623.622l4.353-1.32a2 2 0 0 0 .83-.497z', 'M15 5l4 4'],
 'trash': ['M3 6h18', 'M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6', 'M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2', 'M10 11v6', 'M14 11v6'],
 'settings': ['M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z', (12, 12, 3)],
}


def icon(M, name, xf, size=1.0, r=.062, seg=12):
    """Exact lucide strokes: constant width, round caps, crisp (never fused into the clay)."""
    k = size / 24
    for p in ICONS[name]:
        subs = [circle(p[2], 56, p[0], p[1])] if isinstance(p, tuple) else svg_path(p, .30)
        for q in subs:
            closed = isinstance(p, tuple) or (len(q) > 3 and np.linalg.norm(q[0] - q[-1]) < 1e-6)
            P = np.c_[(q[:, 0] - 12) * k, (12 - q[:, 1]) * k, np.zeros(len(q))]
            P = P[np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6]]
            if isinstance(p, tuple):
                pass
            elif closed:
                n = 150 if name == 'settings' else 96
                P = resample(np.vstack([P, P[:1]]), n + 1)[:-1]
            else:
                P = resample(P, max(4, int(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() / max(r * .9, .03))))
                for e in (P[0], P[-1]):
                    M.fine.ball(e, r * .995, xf, n=8)
            M.fine.tube(P, r, xf, seg, closed=closed)


def medal(M, c, R, name, rx=0, ry=0):
    """Turned stone coin: beaded rim, stepped bevel, polished dish."""
    xf = trs(*c, rx=rx, ry=ry)
    h = .16 * R + .16
    prof = np.array([(0, 0), (R, 0), (R * 1.0, h * .55), (R * .975, h * .82), (R * .93, h), (R * .875, h * 1.02), (R * .845, h * .93), (R * .83, h * .70), (R * .80, h * .62), (R * .60, h * .555), (0, h * .52)])
    M.lathe(np.vstack([resample(prof[i:i + 2], 8)[:-1] for i in range(len(prof) - 1)] + [prof[-1:]]), chain(trs(rx=90), xf), 200)
    n = int(R * 34)
    for i in range(n):
        a = 2 * pi * i / n
        M.fine.ball((R * .905 * math.cos(a), R * .905 * math.sin(a), h * 1.015), .046, xf, n=5)
    icon(M, name, chain(trs(z=h * .53 + .055), xf), R * 1.06, .046 * R + .006, 14)


def icons(M):
    """Eight coins dropped into still water; their ripples meet. Silhouette: an orbit."""
    S_ = [('home', .05, .10, 1.72, 0, 0), ('search', -3.15, 1.75, 1.34, 4, -5), ('user', 3.20, 1.85, 1.38, 4, 5), ('settings', -2.95, -1.85, 1.40, -4, -5),
          ('pencil', 3.00, -1.80, 1.32, -4, 5), ('copy', .10, 3.30, 1.06, 6, 0), ('trash', -.05, -3.20, 1.12, -6, 0), ('link', 5.35, .02, .84, 0, 7)]
    def water(X, Y):
        z = 0 * X
        for i, (_, cx, cy, R, *_a) in enumerate(S_):
            d = np.hypot(X - cx, Y - cy) - R
            z = z + .085 * np.cos(d * 10.5) * np.exp(-np.maximum(d, 0) / .95) * sstep(-.1, .12, d)
        e = np.hypot(X / 6.2, Y / 4.75)
        return (z + .07) * sstep(1.0, .80, e) - .012
    M.patch(-6.4, 6.4, -4.9, 4.9, water, .03)
    for n, cx, cy, R, rx, ry in S_:
        medal(M, (cx, cy, .06 + .06 * R), R, n, rx, ry)
    # lotus closing the orbit on the left
    def lotus(c, R, tilt, sd):
        xf = bloom_xf(c, tilt, .60)
        for k, (n, L, up) in enumerate(((9, 1.0, .22), (8, .84, .62), (6, .60, 1.05))):
            for i in range(n):
                petal(M, xf, 2 * pi * (i + .5 * k) / n, .05 * R, L * R, R * 2.7 / n, up, -.12, .50, -.12, (26, 17), .085, i, .01, .010)
        M.lathe([(0, 0), (.16 * R, 0), (.25 * R, .42 * R), (.23 * R, .46 * R), (0, .45 * R)], chain(trs(rx=90), xf), 40)
        for i in range(9):
            a, q = i * 2.4, .055 * R * math.sqrt(i) * 1.15
            M.fine.ball((q * math.cos(a), q * math.sin(a), .47 * R), .028 * R, xf, n=7)
    def pad(cx, cy, R, rot, sd):
        s, a = np.linspace(.03, 1, 26), np.radians(rot) + np.linspace(.20, 2 * pi - .20, 120)
        S, A = np.meshgrid(s, a, indexing='ij')
        rad = R * S * (1 + .02 * np.sin(5 * A + sd))
        z = .09 + .10 * S ** 5 + .022 * np.abs(np.sin((A - np.radians(rot)) * 7)) ** .5 * np.sin(pi * S) + .02 * np.sin(3 * A + sd) * S ** 3
        M.shell(np.stack([cx + rad * np.cos(A), cy + rad * np.sin(A), z], -1), .06)
    pad(-5.15, -.40, 1.02, 35, 1)
    pad(-4.55, 3.75, .74, -60, 2)
    pad(4.75, 3.95, .80, 215, 3)
    pad(1.75, -3.95, .62, 100, 4)
    pad(-5.0, -3.55, .60, 30, 5)
    lotus((-5.20, .10, .34), 1.02, (24, -10), 1)
    lotus((4.75, -3.75, .24), .74, (20, 10), 2)


TILES = {'tech_vue': (vue, None), 'tech_tropic': (fitted(tropic, .90, .10, -.02), None), 'tech_ui': (ui, None), 'tech_icons': (icons, None)}
