"""Songbirds, lotus, lily pads and water."""
from trees import *


def bird(M, p, s=1.0, d=1, tilt=0, seed=0, z=.0):
    """A perched songbird. p is where the feet grip; d=1 looks right, d=-1 left."""
    ct, st = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))

    def at(u, v, w=0.0):
        u, v = u * ct - v * st, u * st + v * ct
        return np.stack(np.broadcast_arrays(p[0] + s * d * u, p[1] + s * v, z + s * w), -1).astype(float)
    ang = lambda a: (a + tilt) if d > 0 else 180 - (a + tilt)
    K = np.array([(-1.18, .62, .16), (-.92, .74, .25), (-.45, .98, .44), (.05, 1.15, .535), (.42, 1.36, .50), (.70, 1.66, .375), (.92, 1.93, .335), (1.12, 2.02, .245), (1.27, 2.02, .12), (1.34, 2.01, .06)])
    C = spline(np.c_[K[:, :2], K[:, 2]], 150)
    r = C[:, 2] * s
    q = np.linspace(0, 1, 150)

    def plumage(t, a):
        t, a = np.broadcast_arrays(t, a)
        row = t * 21
        k = a * 7 / pi + .5 * (np.floor(row) % 2)
        scal = (row % 1.0) - .45 * np.abs(np.sin(pi * k))
        return s * (.022 * scal * sstep(.08, .2, t) * sstep(.86, .70, t) + .010 * np.sin(a * 23 + t * 9))
    M.tube(at(C[:, 0], C[:, 1], .50), r, seg=60, disp=plumage, flat=.80)
    # bill, eye, brow
    for dy, w, L in ((.035, .060, .42), (-.035, .045, .36)):
        t = np.linspace(0, 1, 16)
        M.tube(at(1.25 + L * t, 2.02 + dy - .05 * t ** 2, .50), s * (w * 1.35 * (1 - t) ** .8 + .010), seg=12)
    M.ball(at(1.03, 2.08, .74), s * .062, n=20)
    M.tube(at(1.03 + .098 * np.cos(np.linspace(.2, 5.6, 22)), 2.08 + .088 * np.sin(np.linspace(.2, 5.6, 22)), .735), s * .020, seg=8)
    # tail: one blade, five feathers laid like roof tiles, tips stepping back
    def blade(root, a0, L, wid, zf, relief, nu=90, nv=61, th=.06):
        u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='ij')
        a0 = math.radians(a0)
        ln = L(v)
        du, dv = u * ln, wid(u) * v
        M.shell(at(root[0] + du * math.cos(a0) - dv * math.sin(a0), root[1] + du * math.sin(a0) + dv * math.cos(a0), zf(u, v) + relief(u, v)), th * s)
    tile = lambda q: (q % 1.0) - .5
    blade((-.72, .70), 190, lambda v: 1.72 - .10 * np.abs(tile(v * 2.5 + .5)) * 2 - .10 * v ** 2, lambda u: .17 + .05 * u - .03 * np.sin(pi * u),
          lambda u, v: .50 - .16 * u + .05 * (1 - v ** 2), lambda u, v: .045 * tile(v * 2.5 + .5) * sstep(0, .15, u))
    # folded wing: shoulder scales in front, long flight feathers behind, all on one teardrop

    def feathers(u, v):
        row = u * 9.5
        sc = (row % 1.0) - .55 * np.abs(np.sin(pi * (v * 2.6 + .5 * (np.floor(row) % 2)))) - .25
        cov = sstep(.50, .42, u)
        q = v * 3.4 + 1.1 * u
        fl = tile(q) + .35 * np.exp(-(tile(q) / .10) ** 2)
        return .050 * cov * sc + .062 * (1 - cov) * fl
    blade((.50, 1.42), 203, lambda v: 2.05 - .42 * sstep(-.1, 1, -v) - .10 * np.abs(tile(v * 3.4 + 1.1)), lambda u: .40 * np.sin(pi * np.clip(.10 + .90 * u, 0, 1) ** .62) ** .75 * (1 - .25 * u) + .03,
          lambda u, v: .87 + .13 * np.sin(pi * (.15 + .7 * u)) - .30 * u ** 1.6 + .12 * (1 - v ** 2) - .06, feathers, 120, 71, .10)
    # legs and toes round the perch
    for u in (-.10, .20):
        M.tube(np.vstack([at(u - .05, .72, .46), at(u - .02, .36, .52), at(u + .03, .03, .48)]), s * np.array([.085, .046, .042]), seg=10)
        for o in (-.17, .0, .17):
            M.tube(spline(np.vstack([at(u + .03, .05, .48), at(u + .03 + o * .8, .06, .56), at(u + .05 + o * 1.25, -.10, .50)]), 12), s * .036, seg=8)


def petal(M, p, ang, L, w, cup=.4, lift=.3, bend=0.0, seed=0, curl=.0, thick=.085):
    """Broad smooth lotus petal. cup > 0 bulges at the viewer, cup < 0 is a hollow seen from inside."""
    u, v = np.linspace(0, 1, 54), np.linspace(-1, 1, 31)
    a = math.radians(ang) + bend * u
    ds = L / 53
    cx, cy = p[0] + np.r_[0, np.cumsum(np.cos(a[:-1]))] * ds, p[1] + np.r_[0, np.cumsum(np.sin(a[:-1]))] * ds
    U, V = np.meshgrid(u, v, indexing='ij')
    wid = w * (.20 * (1 - u) ** 3 + np.sin(pi * u ** 1.12) ** .72 * (1 - .10 * u))[:, None] + .012
    side = wid * V * (1 + .035 * np.sin(5 * U + seed + 2 * np.sign(V)))
    ribs = .018 * np.cos(V * 11 + .4 * seed) * np.sin(pi * U)
    z = lift * np.sin(pi * U * .78) + cup * w * (1 - V ** 2) * np.sin(pi * U ** .8) ** .6 + ribs + curl * U ** 5
    M.shell(np.stack([cx[:, None] - np.sin(a)[:, None] * side, cy[:, None] + np.cos(a)[:, None] * side, p[2] + z], -1), thick * (1 - .35 * np.abs(V) ** 3))


def lotus(M, c, R=1.5, ang=90, z=.25, seed=0, openness=1.0):
    """Lotus from the side: hollow petals standing behind, full ones in front, a few already falling open."""
    rng = np.random.default_rng(seed)
    for offs, L, w, cup, lift, k, curl in (((-40, -14, 14, 40), 1.00, .27, -.30, .10, .00, .10), ((-70, 70), .98, .22, .18, .16, .10, .12), ((-27, 27), .90, .29, .34, .26, .22, .00),
                                           ((-100, 102), .80, .17, .30, .18, .12, .10), ((3,), .80, .33, .52, .34, .36, -.05), ((-58, 56), .60, .20, .42, .24, .34, .05)):
        for o in offs:
            o2 = o * openness + rng.uniform(-6, 6)
            petal(M, (c[0], c[1], z + k * R * .8), ang - o2, L * R * rng.uniform(.90, 1.05), w * R * rng.uniform(.94, 1.06), cup, lift * R, .42 * np.sign(o) * min(1, abs(o) / 70), seed + int(o), curl * R)
    M.ball((c[0], c[1], z + .16 * R), (.20 * R, .16 * R, .18 * R), n=24)


def lotus_bud(M, p, ang, L=1.0, z=.3):
    d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0])
    t = np.linspace(0, 1, 40)
    M.tube(np.array([p[0], p[1], z]) + d * (t * L)[:, None], .33 * L * np.sin(pi * t ** .70) ** .85 * (1 - .15 * t) + .012, seg=26, disp=lambda q, a: .030 * L * np.abs(np.sin(1.5 * a + 1.2 * q)) * np.sin(pi * q))
    for s in (-1, 1):
        leaf2(M, (p[0], p[1], z + .08), ang + s * 20, L * .70, L * .16, -s * .45, .16, veins=0, fold=.5, vein=0, res=(26, 13), thick=.06)


def pad(M, c, R, ang=0, squash=.62, tilt=0, z=.10, curl=.12, seed=0, thick=.07):
    """Lily pad lying on water: a notch, veins from the heart, a rim that lifts unevenly."""
    r = np.linspace(.04, 1, 34)[:, None]
    a = np.linspace(.17, 2 * pi - .17, 150)[None]
    rim = 1 + .035 * np.sin(3 * a + seed) + .02 * np.sin(7 * a + 2 * seed)
    notch = 1 - .10 * np.exp(-(np.minimum(a - .17, 2 * pi - .17 - a) / .12) ** 2)
    x, y = R * r * rim * notch * np.cos(a), R * r * rim * notch * np.sin(a)
    vein = np.abs(np.sin(6.5 * a + .3 * np.sin(5 * r))) ** .35
    h = z + curl * R * r ** 4 * (.55 + .45 * np.sin(2.5 * a + seed)) + .045 * (vein - 1) * np.sin(pi * np.clip(r, 0, 1) ** .7) ** .5 + .020 * np.sin(4 * a + seed) * r
    t = math.radians(ang)
    X, Y = x * math.cos(t) - y * math.sin(t), (x * math.sin(t) + y * math.cos(t)) * squash
    t = math.radians(tilt)
    M.shell(np.stack([c[0] + X * math.cos(t) - Y * math.sin(t), c[1] + X * math.sin(t) + Y * math.cos(t), h], -1), thick)


def cup_leaf(M, p, R=1.4, ang=90, z=.3, seed=0):
    """Raised lotus leaf seen from below its rim: a frilled fan with its near edge folded over."""
    a = np.linspace(-1.42, 1.42, 120)[None]
    r = np.linspace(.03, 1, 40)[:, None]
    fr = 1 + .10 * np.sin(6 * a + seed) * r ** 3 + .05 * np.sin(11 * a + 2 * seed) * r ** 3
    X, Y = R * r * fr * np.sin(a), R * .62 * r * fr * np.cos(a)
    Z = z + .26 * R * r * np.cos(a) * .6 + .085 * R * np.abs(np.sin(4 * a + .5 * np.sin(seed))) ** .7 * r + .05 * np.sin(6 * a + seed) * r ** 2
    t = math.radians(ang - 90)
    rot = lambda X, Y: (p[0] + X * math.cos(t) - Y * math.sin(t), p[1] + X * math.sin(t) + Y * math.cos(t))
    M.shell(np.stack([*rot(X, Y), Z], -1), .075)
    v = np.linspace(-1, 1, 25)[None]                        # near lip rolls down in front
    u = np.linspace(-1, 1, 90)[:, None]
    w = .30 * R * (1 - u ** 2) ** .6 + .02
    X, Y = R * .97 * u * np.ones_like(v), -.55 * w * (v + .55) + .07 * R * np.sin(5 * u + seed) * (1 - u ** 2)
    Z = z + .24 * R * np.cos(v * 1.35) * (1 - u ** 2) ** .5 + .035 * R * np.sin(9 * u + seed)
    M.shell(np.stack([*rot(X, Y), Z], -1), .08)


def ripples(M, c, R, n=3, squash=.42, seed=0, z=.015):
    """Broken rings of water round something that touches the surface."""
    rng = np.random.default_rng(seed)
    for k in range(n):
        rr = R * (1 + .24 * (k + 1))
        for j in range(3):
            a0 = rng.uniform(0, 2 * pi)
            a = np.linspace(a0, a0 + rng.uniform(.7, 1.7), 60)
            M.tube(np.c_[c[0] + rr * np.cos(a), c[1] + rr * squash * np.sin(a), 0 * a + z], (.075 - .014 * k) * np.sin(np.linspace(.03, pi - .03, 60)) ** .6 + .003, seg=10)
