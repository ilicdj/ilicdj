"""Plants, cloth and rope for the wall."""
from wall_lib import *


def leaf2(M, p, ang, L=1.6, w=.5, bend=.3, lift=.3, teeth=0, veins=7, fold=.18, wave=.10, shape=.78, xf=None, seed=0, thick=.07, res=(56, 29), notch=0, vein=.09, relief=1.0):
    """Leaf with pressed veins, puffed cells, optional saw-tooth or split margin."""
    nu, nv = res
    u, v = np.linspace(0, 1, nu), np.linspace(-1, 1, nv)
    a = math.radians(ang) + bend * u
    ds = L / (nu - 1)
    cx = p[0] + np.r_[0, np.cumsum(np.cos(a[:-1]))] * ds
    cy = p[1] + np.r_[0, np.cumsum(np.sin(a[:-1]))] * ds
    U, V = np.meshgrid(u, v, indexing='ij')
    A = np.abs(V)
    wid = w * np.maximum(np.sin(pi * u ** shape) ** .88, .045)[:, None]
    m = np.ones_like(U)
    if teeth:
        m = 1 + .20 * ((U * teeth) % 1.0 - .55) * A ** 2 * sstep(0, .1, U) * sstep(1, .93, U)
    if notch:
        k = np.abs(((U * notch) % 1.0) - .5) * 2
        m = m * (1 - .62 * sstep(.62, .95, k) * sstep(.10, .22, U) * sstep(.97, .86, U))
    side = wid * V * m
    ph = U * veins - A * 1.5
    cell = np.abs(np.sin(pi * ph))
    win = np.sin(pi * np.clip(A, 0, 1)) ** .6 * np.sin(pi * U) ** .5
    z = (lift * np.sin(pi * U * .80) + w * relief * (fold * A - .26 * np.exp(-(V / .085) ** 2) * np.sin(pi * U ** .6)
         + vein * 1.3 * cell ** .55 * win + wave * np.sin(U * 9 + seed + 2.2 * np.sign(V)) * A ** 2))
    S = np.stack([cx[:, None] - np.sin(a)[:, None] * side, cy[:, None] + np.cos(a)[:, None] * side, p[2] + z], -1)
    M.shell(S, thick * (1 - .4 * A), xf)


def stem(M, pts, r0=.09, r1=.05, n=80, xf=None):
    """Thin smooth stalk, both ends sinking into the plaster if they start low."""
    C = spline([q if len(q) == 3 else (*q, .08) for q in pts], n)
    M.tube(C, np.linspace(r0, r1, n), xf, 14)
    return C


def frond(M, p, ang, L=4, bend=.6, w=.9, n=17, z=.10, lift=.35, lean=62, slim=.17, seed=0, droop=.5, r=.065, teeth=0, t0=.10):
    """Fern (lean ~62) or palm frond (lean ~38, longer w)."""
    k = 70
    u = np.linspace(0, 1, k)
    a = math.radians(ang) + bend * u ** 1.3
    C = np.stack([p[0] + np.r_[0, np.cumsum(np.cos(a[:-1]))] * L / k, p[1] + np.r_[0, np.cumsum(np.sin(a[:-1]))] * L / k, z + lift * np.sin(pi * u * .85)], 1)
    M.tube(C, r * (1.05 - .75 * u), seg=10)
    rng = np.random.default_rng(seed)
    for i in range(n):
        t = t0 + (.98 - t0) * i / (n - 1)
        q = C[int(t * (k - 1))]
        ln = w * np.sin(pi * min(1, t ** .75 * .93 + .05)) ** .8 * rng.uniform(.93, 1.05) + .10
        for s in (-1, 1):
            gap = .40 * L * (1 - t0) / n * math.sin(math.radians(lean - 14 * t))  # leaflets never touch their neighbour
            leaf2(M, q, math.degrees(a[int(t * (k - 1))]) + s * (lean - 14 * t), ln, max(min(ln * slim, gap), .038), bend=-s * droop, lift=.10 * ln, veins=4, fold=-.35, wave=.05, res=(20, 9), seed=i, thick=.055, vein=.05)
    leaf2(M, C[-6], math.degrees(a[-1]), .30 * w + .15, .055, lift=.03, res=(16, 7), thick=.055)


def petal(M, xf, a, r0, L, wd, up, curl=.2, cup=.3, notch=.0, res=(22, 15), thick=.06, seed=0, ruffle=.04, rib=.015):
    """One petal leaving the axis at radius r0, rising by up, rolling back by curl."""
    u, v = np.linspace(0, 1, res[0]), np.linspace(-1, 1, res[1])
    U, V = np.meshgrid(u, v, indexing='ij')
    w = wd * np.maximum(np.sin(pi * (.08 + .80 * U ** .95)) ** .7, .08)
    r = r0 + L * U * (1 - .13 * V ** 2 * U - notch * np.exp(-(V / .16) ** 2) * U ** 6)
    z = up * L * U ** 1.25 - curl * L * U ** 3 + cup * wd * V ** 2 * (1 - .5 * U) + ruffle * L * np.sin(V * 4.5 + seed) * U ** 3 + rib * L * np.sin(V * 11) * U
    ca, sa = math.cos(a), math.sin(a)
    M.shell(np.stack([r * ca - w * V * sa, r * sa + w * V * ca, z], -1), thick, xf)


def bloom_xf(c, tilt, squash):
    return chain(trs(rx=tilt[0], ry=tilt[1]), trs(*c, zs=squash))


def dahlia(M, c, R=1.1, tilt=(0, 0), seed=0, squash=.62, rows=7, dense=1.0):
    """Many-rowed bloom, petals tightening towards the heart."""
    rng = np.random.default_rng(seed)
    xf = bloom_xf(c, tilt, squash)
    for k in range(rows):
        f = k / (rows - 1)
        n = int(round((15 - 9 * f) * dense))
        L = R * (1 - .66 * f)
        for i in range(n):
            a = 2 * pi * (i + .5 * (k % 2)) / n + rng.uniform(-.06, .06)
            petal(M, xf, a, .10 * R * (1 - f), L * rng.uniform(.92, 1.05), 3.5 * L / n, .12 + .80 * f ** 1.3, .20 * (1 - f), .50, .06, (18, 11), .06, i, .02)
    M.ball((0, 0, .22 * R), (.17 * R, .17 * R, .20 * R), xf, lambda D: .08 * np.sin(D[..., 0] * 22) * np.sin(D[..., 1] * 22), 22)


def wild_rose(M, c, R=.9, tilt=(0, 0), seed=0, squash=.7, n=5):
    """Five broad overlapping petals round a crown of stamens."""
    rng = np.random.default_rng(seed)
    xf = bloom_xf(c, tilt, squash)
    for i in range(n):
        a = 2 * pi * i / n + rng.uniform(-.08, .08)
        petal(M, xf, a, .05 * R, R * rng.uniform(.95, 1.05), R * 4.1 / n * .82, .26 + .10 * (i % 2), .18, .30, .13, (30, 25), .06, i * 1.7, .05, .012)
    M.ball((0, 0, .13 * R), (.20 * R, .20 * R, .17 * R), xf, lambda D: .10 * np.sin(D[..., 0] * 19) * np.sin(D[..., 1] * 19), 26)
    for i in range(18):
        a = i * 2.39996
        q = R * (.27 + .11 * (i % 3) / 2)
        T = np.array([[.12 * R * math.cos(a), .12 * R * math.sin(a), .14 * R], [q * math.cos(a), q * math.sin(a), .30 * R]])
        M.fine.tube(T, .016 * R + .006, xf, 6)
        M.fine.ball(T[1], .042 * R, xf, n=7)


def bell(M, p, ang, L=1.8, R=.75, z=.45, seed=0, squash=.62, face=24):
    """Trumpet flower seen from the side, ribbed, with a flared five-lobed lip."""
    t = np.linspace(0, 1, 46)[:, None]
    a = np.linspace(0, 2 * pi, 111, endpoint=True)[None]
    lobe = .5 + .5 * np.cos(5 * a + seed)
    r = R * (.20 + .30 * t ** .7 + .55 * t ** 5 * (.72 + .4 * lobe)) * (1 + .055 * np.cos(10 * a) * np.sin(pi * t) + .025 * np.sin(5 * a + 4 * t))
    y = L * (t * (.90 + .13 * lobe * t ** 3)) - .16 * L * t ** 9
    S = np.stack([r * np.cos(a), y, r * np.sin(a)], -1)
    xf = chain(trs(rx=face), trs(rz=ang - 90), trs(p[0], p[1], z, zs=squash))
    M.shell(S, .065, xf)
    for i in range(5):
        k = 2 * pi * i / 5
        petal(M, chain(trs(rx=-90), trs(y=-.05 * L), xf), k, .10 * R, .55 * L * .6, .16 * R, 1.6, -.1, .2, 0, (14, 9), .06, i)
    M.ball((0, -.04 * L, 0), (.24 * R, .16 * R + .05, .24 * R), xf, n=18)
    for i in (-1, 0, 1):
        M.tube(np.array([[0, .3 * L, 0], [i * .16 * R, .98 * L, .1 * R]]), .026, xf, 8)


def bud(M, p, ang, L=.6, z=.22):
    d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0])
    t = np.linspace(0, 1, 26)
    M.tube(np.array([p[0], p[1], z]) + d * (t * L)[:, None], .30 * L * np.sin(pi * t ** .62) ** .8 + .012, seg=18, disp=lambda q, a: .022 * np.sin(3 * a + 7 * q))
    for s in (-1, 1):
        leaf2(M, (p[0], p[1], z + .05), ang + s * 22, L * .62, L * .13, bend=-s * .5, lift=.10, res=(16, 9), thick=.05)


def ribbon(M, C, width, phi, seed=0, thick=.09, fold=.05, nf=5.0, nv=25, xf=None):
    """Cloth strip. phi(t) turns it out of the wall plane so it can twist and show its back."""
    n = len(C)
    t = np.linspace(0, 1, n)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    N = np.c_[-T[:, 1], T[:, 0], np.zeros(n)]
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    f = phi(t)
    D = np.cos(f)[:, None] * N + np.sin(f)[:, None] * np.array([0, 0, 1.0])
    B = -np.sin(f)[:, None] * N + np.cos(f)[:, None] * np.array([0, 0, 1.0])
    v = np.linspace(-1, 1, nv)
    V, Q = np.meshgrid(v, t)
    drift = 1.6 * noise2(t * 2.4, t * 0 + seed, 1)[:, None]
    w = fold * (np.sin(V * nf + drift * 2 + seed) + .55 * np.sin(V * nf * 1.9 - Q * 6 + seed) + .5 * noise2(Q * n * .10, V * 1.3 + seed, 1))
    S = C[:, None] + D[:, None] * (V * width(t)[:, None])[..., None] + B[:, None] * w[..., None]
    M.shell(S, thick, xf)
    for s in (0, -1):  # stitched hem
        M.tube(S[:, s], .035, xf, 8)


def rope(M, C, r=.12, twist=5.0, strands=3, xf=None, seg=12):
    C = np.asarray(C, float)
    n = len(C)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    A = np.cross(T, [0, 0, 1.0])
    A /= np.linalg.norm(A, axis=1, keepdims=True) + 1e-9
    B = np.cross(A, T)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    for k in range(strands):
        w = s * twist + 2 * pi * k / strands
        M.tube(C + r * .52 * (np.cos(w)[:, None] * A + np.sin(w)[:, None] * B), r * .60, xf, seg)


def fitted(fn, s=1.0, dx=0.0, dy=0.0):
    """Scale and shift a finished scene so nothing crosses into the neighbouring tile."""
    def run(M):
        fn(M)
        for soup in (M, M._fine):
            if soup is not None:
                soup.v = [np.asarray(v, float) * [s, s, 1] + [dx, dy, 0] for v in soup.v]
    return run
