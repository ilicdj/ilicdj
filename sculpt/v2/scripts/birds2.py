"""Songbirds built from masses first, feathers second."""
from clay import *


def songbird(M, p, s=1.0, d=1, tilt=0, seed=0, z=.0, look=0.0):
    """p: where the feet grip. d: 1 looks right, -1 left. look bends the neck."""
    rng = np.random.default_rng(abs(int(seed)) + 50); ct, st = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))

    def at(u, v, w=0.0):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); u, v = u * ct - v * st, u * st + v * ct
        return np.stack(np.broadcast_arrays(p[0] + s * d * u, p[1] + s * v, z + s * np.asarray(w, float)), -1).astype(float)
    f0, m0 = M.facet, M.melt; M.facet, M.melt = .55, .30
    K = np.array([(-1.10, .70, .10), (-.90, .78, .21), (-.55, .92, .36), (-.10, 1.06, .485), (.28, 1.22, .515), (.56, 1.46, .43), (.76, 1.74, .335), (.93, 1.98 + look, .335), (1.12, 2.07 + look, .27), (1.25, 2.07 + look, .15), (1.32, 2.06 + look, .07)])
    C = spline(np.c_[K[:, :2], K[:, 2]], 170); r = C[:, 2] * s

    def plume(t, a):
        """Body feathers lie in soft overlapping tongues; larger and looser on the breast, tight on the head."""
        t, a = (np.array(q) for q in np.broadcast_arrays(t, a)); sz = np.interp(t, [0, .35, .7, 1], [15, 13, 19, 26]); row = t * sz + .35 * noise2(t * 6, a * 1.5 + seed, 1)
        k = a * 8 / pi + .5 * (np.floor(row) % 2) + .3 * noise2(t * 9, a * 2, 1); f = 1 - row % 1.0
        ton = f * (1 - np.abs(2 * (k % 1) - 1) ** 2.2) ; soft = sstep(-.35, .35, noise2(t * 5, a * 1.6 + seed, 1))
        belly = .035 * np.exp(-((t - .50) / .16) ** 2) * np.clip(-np.cos(a) * d, 0, 1)
        return s * (.050 * ton * (.35 + .65 * soft) * sstep(.05, .2, t) * sstep(.93, .80, t) + .010 * noise2(t * 40, a * 7, 1) + belly)
    M.tube(at(C[:, 0], C[:, 1], .44), r, seg=84, disp=plume, flat=.86)
    M.ball(at(.98, 1.94 + look, .60)[0] if at(.98, 1.94).ndim > 1 else at(.98, 1.94 + look, .60), (.17 * s, .13 * s, .12 * s), n=22)                         # cheek
    hx, hy = 1.27, 2.04 + look
    for dy, w, L in ((.030, .068, .37), (-.030, .050, .32)):                                                                                              # bill, slightly parted
        t = np.linspace(0, 1, 20); M.tube(at(hx - .05 + L * t, hy + dy - .05 * t ** 2, .46), s * (w * (1 - t) ** .75 + .008), seg=14)
    ex, ey = 1.06, 2.11 + look
    M.fine.ball(at(ex, ey, .67), s * .052, n=16); q = np.linspace(.1, 2 * pi - .1, 26); M.tube(at(ex + .092 * np.cos(q), ey + .070 * np.sin(q), .665), s * .020, seg=8)
    M.tube(at(np.linspace(.90, 1.24, 14), ey + .10 - .5 * (np.linspace(.90, 1.24, 14) - 1.04) ** 2, .64), s * .026, seg=8)

    # every feather is its own thin blade, laid over the next, so the light finds each edge
    def feather(root, a0, L, w, w0, w1, bend=0.0, tip=.22, k=0, cup=.05, nu=30, nv=9, over=.035):
        u, v = np.linspace(0, 1, nu), np.linspace(-1, 1, nv)[None]; an = math.radians(a0) + bend * u; ds = L / (nu - 1)
        x, y = root[0] + np.r_[0, np.cumsum(np.cos(an[:-1]))] * ds, root[1] + np.r_[0, np.cumsum(np.sin(an[:-1]))] * ds
        hw = w * np.clip((1 - u) / tip, 0, 1) ** .55 * (.72 + .28 * np.clip(u / .35, 0, 1)) * (1 + .05 * np.sin(7 * u + k)) + .004
        barb = .006 * np.sin(u[:, None] * L * 60 + 7 * np.abs(v) + k) * sstep(.1, .3, np.abs(v)); quill = .020 * np.exp(-(v / .16) ** 2) * (1 - .6 * u[:, None])
        W_ = (w0 + (w1 - w0) * u ** 1.2)[:, None] + cup * (1 - v ** 2) + over * v + quill + barb
        M.crisp.shell(at(x[:, None] - np.sin(an)[:, None] * hw[:, None] * v, y[:, None] + np.cos(an)[:, None] * hw[:, None] * v, W_), .045 * s)
    J = lambda q: rng.uniform(1 - q, 1 + q)
    # tail: seven, the outer ones under the middle
    for k in (0, 6, 1, 5, 2, 4, 3):
        f = (k - 3) / 3; feather((-.62, .76 + .055 * f), 191 - 6.5 * f, 1.86 * (1 - .10 * abs(f) ** 1.5) * J(.02), .115, .40 + .05 * (1 - abs(f)), .27 + .05 * (1 - abs(f)), -.05 * f, .10, k)
    # the wing as a mass, kept in clay
    t = np.linspace(0, 1, 60); q = spline(np.vstack([at(.52, 1.36, .62), at(.10, 1.24, .74), at(-.45, 1.00, .66), at(-.98, .78, .50)]), 60); M.facet = .3
    M.tube(q, s * .34 * np.sin(np.linspace(.35, 2.95, 60)) ** .6, seg=36, flat=.72)
    # primaries, secondaries, two rows of coverts, then small scales up to the shoulder
    for k in range(7):
        f = k / 6; feather((-.20 - .10 * f, .86 + .27 * f), 203 - 5 * f + rng.normal(0, .6), (1.62 - .10 * abs(f - .6)) * J(.02), .085, .84 + .02 * f, .56 + .05 * f, .06, .13, k)
    for k in range(8):
        f = k / 7; feather((.12 - .12 * f, .80 + .42 * f), 206 - 7 * f + rng.normal(0, 1), (.98 - .22 * f) * J(.05), .095, .90 + .06 * math.sin(pi * f), .80 + .05 * f, .05, .22, k + 9)
    for k in range(7):
        f = k / 6; feather((.34 - .06 * f, .84 + .46 * f), 207 - 9 * f + rng.normal(0, 2), (.60 - .08 * f) * J(.07), .098, .95 + .06 * math.sin(pi * f), .97, .05, .34, k + 20, nu=20)
    for row, (x0, L, n) in enumerate(((.44, .40, 7), (.56, .32, 6), (.66, .26, 5))):
        for k in range(n):
            f = (k + .5 * (row % 2)) / (n - .5); feather((x0 - .05 * f + rng.normal(0, .01), .98 + .05 * row + (.42 - .08 * row) * f), 208 - 14 * f + rng.normal(0, 4), L * J(.1), .080, .93 - .05 * row + .09 * math.sin(pi * f), 1.02 - .03 * row + .05 * math.sin(pi * f), .05, .45, k + 30 + row * 9, nu=14)
    M.facet = .45
    # thighs, shanks, toes that close round the perch
    for u, w in ((-.10, .40), (.17, .52)):
        M.tube(np.vstack([at(u - .06, .86, w), at(u - .05, .62, w + .02), at(u - .02, .40, w + .03)]), s * np.array([.17, .13, .055]), seg=16)
        M.tube(np.vstack([at(u - .02, .42, w + .03), at(u + .01, .22, w + .04), at(u + .02, .05, w + .02)]), s * np.array([.050, .040, .046]), seg=12)
        for o, L in ((.16, .24), (.05, .28), (-.07, .25)):
            C2 = spline(np.vstack([at(u + .02, .06, w + .03), at(u + .02 + o * .6, .085, w + .10), at(u + .02 + o * 1.3, -.02, w + .11), at(u + .02 + o * 1.5, -L * .62, w + .02)]), 18); M.tube(C2, s * np.linspace(.044, .020, 18), seg=9)
    M.facet, M.melt = f0, m0
