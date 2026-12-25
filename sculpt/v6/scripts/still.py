"""The still life: things kept on a window ledge. All designs are our own. Coloured parts are separate little meshes (M.acc) so each can be switched on its own."""
from clay3 import *

# region: (mask id, target colour in linear light, target roughness)
REGION = {'berry': (1, (.70, .20, .085), .55), 'crown': (2, (.085, .175, .070), .60), 'seed': (3, (.30, .030, .040), .60), 'leaf': (4, (.115, .20, .085), .60), 'blossom': (5, (.82, .76, .64), .65), 'shard_berry': (6, (.70, .20, .085), .55), 'shard_seed': (7, (.30, .030, .040), .60),
          'cord': (8, (.055, .085, .235), .85), 'lens': (9, (.070, .030, .012), .18), 'wire': (10, (.045, .036, .028), .38), 'pixel': (11, (.065, .235, .215), .62), 'pixel_eye': (12, (.012, .020, .022), .35), 'pixel_bib': (13, (.80, .72, .56), .62)}
GLASS = ((.66, .665, .70), .22)
COL = {**{k: q[1] for k, q in REGION.items()}, 'glass': GLASS[0]}; ROUGH = {**{k: q[2] for k, q in REGION.items()}, 'glass': GLASS[1]}


def acc(M, k):
    if not hasattr(M, 'acc'): M.acc = {}
    return M.acc.setdefault(k, Soup())


def surf(P, d):
    """Move a grid of points along its own normals."""
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; return P + N * np.asarray(d)[..., None]


# ------------------------------------------------------------------ glasses
H_ = 4.7
RAD = lambda y: .93 + .17 * (y / H_) + .13 * np.clip(y / H_, 0, 1) ** 5                       # straight, then the lip opens a little


def runner(s, on, top, n=30):
    """The artwork: a wild strawberry runner that climbs the glass from the left foot to the right shoulder. on(u, y, lift) -> points; top(u): where the glass ends."""
    K = lambda u, y: np.minimum(y, top(u) - .012); put = lambda key, u, y, l: acc(s, key).grid(on(u, K(u, y), l))

    def blob(key, u0, y0, R, rot=0.0, lift=.012, dome=.012, m=56):                             # filled outline, R(angle)
        a = np.linspace(0, 2 * pi, m)[None]; q = np.linspace(0, 1, 9)[:, None]; r = R(a) * q; X, Y = r * np.cos(a), r * np.sin(a); c, t = math.cos(rot), math.sin(rot); put(key, u0 + (X * c - Y * t) / 1.1, y0 + X * t + Y * c, lift + dome * (1 - q ** 2) * np.ones_like(a))

    def blade(key, u0, y0, an, L, w, lift=.014, teeth=0.0):
        t = np.linspace(0, 1, 26)[:, None]; v = np.linspace(-1, 1, 9)[None]; W = w * np.sin(pi * t ** .72) ** .9 * (1 + teeth * np.abs(np.sin(t * 17))); X, Y = L * t * np.ones_like(v), W * v; c, q = math.cos(an), math.sin(an); put(key, u0 + (X * c - Y * q) / 1.1, y0 + X * q + Y * c, lift + .012 * (1 - v ** 2))

    def line(key, P, w):
        C = spline(np.asarray(P, float), 90); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); v = np.linspace(-1, 1, 5)[None]; put(key, C[:, :1] - T[:, 1:] * w * v / 1.1, C[:, 1:] + T[:, :1] * w * v, .010 + .008 * (1 - v ** 2) * np.ones((90, 1)))
    berry = lambda k: (lambda a: k * (1 - .30 * np.sin(a) * (np.sin(a) > 0) - .02 * np.cos(2 * a) + .16 * np.clip(-np.sin(a), 0, 1) ** 2.6 * 1.6 + .06 * np.abs(np.cos(a))))
    line('leaf', [(-.95, .95), (-.72, 1.35), (-.35, 1.62), (-.10, 2.05), (.05, 2.6), (.42, 2.98), (.62, 3.45), (.98, 3.72)], .030)
    for u, y, k, rot, a in ((-.62, 2.28, .27, .10, (-.35, 1.62)), (.50, 1.92, .31, -.12, (-.06, 2.15)), (-.18, 3.42, .25, .16, (.10, 2.68)), (1.02, 2.72, .24, -.15, (.60, 3.38))):
        line('leaf', [a, ((a[0] + u) / 2, max(a[1], y) + .30), (u, y + k * .95)], .017); blob('berry', u, y, berry(k), rot)
        for o in (-1.15, -.45, .25, .95): blade('crown', u, y + k * .74, -pi / 2 + o, k * .80, k * .17, .030)
        rng = np.random.default_rng(int(abs(u) * 100))
        for r_, m in ((.36, 4), (.70, 7)):
            for i in range(m): an = 2 * pi * (i + .5 * (r_ > .5)) / m + rng.normal(0, .12); R = berry(k)(an) * r_; blob('seed', u + R * math.cos(an) / 1.1, y - .04 * k + R * math.sin(an) * .95, lambda q: .017 * (1 + .55 * np.abs(np.sin(q))), 0, .030, .004, 12) if math.sin(an) * r_ < .55 else None
    for u, y, k, a0 in ((-.98, 1.62, .50, 2.5), (.14, 1.28, .44, -.9), (.92, 3.98, .46, 1.1), (.72, 3.18, .36, -.2)):                                # leaves in threes
        for o, q in ((0, 1.0), (.95, .82), (-.95, .82)): blade('leaf', u, y, a0 + o, k * q, k * .31, .016, .06)
    for P in ([(-.66, 1.42), (-.84, 1.50), (-.98, 1.62)], [(-.22, 1.80), (.04, 1.62), (.14, 1.28)], [(.80, 3.62), (.90, 3.80), (.92, 3.98)], [(.52, 3.20), (.64, 3.24), (.72, 3.18)], [(-.72, 1.35), (-.56, 1.34), (-.46, 1.18)], [(.46, 3.05), (.34, 3.30), (.36, 3.62)]): line('leaf', P, .015)
    for u, y, k in ((-.46, 1.18, .20), (.36, 3.62, .22)):                                                                                             # two blossoms
        for o in range(5): blob('blossom', u + k * .56 * math.cos(o * 1.2566 + .3 + u) / 1.1, y + k * .56 * math.sin(o * 1.2566 + .3 + u), lambda q: k * .47 * (1 - .10 * np.cos(2 * q)), 0, .018, .014, 30)
        blob('blossom', u, y, lambda q: k * .20 + 0 * q, 0, .040, .012, 16)


CH = ([.55, .70, .86, .95, 1.12, 1.21, 1.36, 1.50, 1.63, 1.80, 1.93, 2.12, 2.30], [0, .52, .44, 1.22, 1.05, 1.95, 2.32, 1.78, 1.64, .80, .92, .30, 0])                    # the bite, by angle


def tumbler(M, xf, broken=False, art=True):
    nA = 300; A = np.linspace(0, 2 * pi, nA, endpoint=False)
    if broken: A = np.unique(np.r_[A, CH[0], np.linspace(.55, 2.3, 90)])
    ch = np.interp(A, *CH) + .02 * noise2(A * 16, 0 * A, 1) * ((A > .6) & (A < 2.25)) if broken else 0 * A; T = H_ - ch
    ring = lambda r, y: np.stack([r * np.cos(A), y * np.ones_like(A), r * np.sin(A)], -1); L = [ring(0, .0), ring(.62, .0), ring(.80, .015), ring(.88, .06), ring(.925, .15)]
    for t in np.linspace(0, 1, 60)[1:]: y = .15 + t * (T - .15); L.append(ring(RAD(y), y))
    for q in ((.02, .022), (.05, .030), (.078, .018)): L.append(ring(RAD(T) - q[0], T + q[1] * (ch < .02)))
    for t in np.linspace(1, 0, 44)[1:]: y = .98 + t * (T - .98); L.append(ring(RAD(y) - .095, y))
    for r, y in ((.80, .86), (.62, .78), (.35, .74), (0, .73)): L.append(ring(r, y))
    G = acc(M, 'glass'); G.grid(np.array(L)[::-1], xf, wrap_v=True)
    # lens-like swelling at the heavy foot, inside the wall
    on = lambda u, y, l=0.0: np.stack([(RAD(y) + l) * np.sin(u), y * np.ones_like(u), (RAD(y) + l) * np.cos(u)], -1); top = lambda u: H_ - (np.interp(np.mod(pi / 2 - u, 2 * pi), *CH) if broken else 0 * u)
    if art:
        tmp = type('T', (), {})(); runner(tmp, on, top)
        for k, s in tmp.acc.items():
            v, f = np.vstack(s.v), np.vstack(s.f); acc(M, k).add(v, f, xf)
    if broken:                                                                                        # hairlines that run on from the bite
        for P in ([(.21, 2.30), (.27, 1.95), (.14, 1.62), (.22, 1.25), (.12, .98)], [(.27, 1.95), (.52, 1.70), (.60, 1.38), (.86, 1.18)], [(.62, 3.42), (.86, 3.10), (.80, 2.72), (1.02, 2.42)], [(-.23, 3.72), (-.45, 3.38), (-.40, 3.02), (-.66, 2.74)]):
            C = resample(np.asarray(P, float), 60); G.tube(on(C[:, 0], C[:, 1], .004), np.linspace(.013, .005, 60), xf, 6)


def shard(M, P, xf, fruit=None):
    """A piece of the same wall, with its curve. P: outline (u, y); fruit: centre and size of a berry print that broke with it."""
    P = np.asarray(P, float); c = P.mean(0); B = []
    for a, b in zip(P, np.roll(P, -1, 0)): B += [a + (b - a) * t for t in np.linspace(0, 1, 7)[:-1]]
    B = np.array(B); q = np.linspace(0, 1, 10)[:, None, None]; g = c + (B - c)[None] * q; r0 = 1.12; f = lambda g, l: np.stack([(r0 + l) * np.sin((g[..., 0] - c[0]) / r0), g[..., 1] - c[1], (r0 + l) * np.cos((g[..., 0] - c[0]) / r0) - r0], -1)
    S_ = np.concatenate([f(g, 0.), f(g[::-1], -.095)], 0); acc(M, 'glass').grid(S_[:, ::-1], xf, wrap_v=True)
    if fruit:
        u, y, k = fruit; a = np.linspace(0, 2 * pi, 90); D = np.stack([np.cos(a), np.sin(a)], -1); e0, e1 = P, np.roll(P, -1, 0); far = np.full(90, 9.)
        for p, w in zip(e0, e1):                                                                      # the print stops where the glass broke
            d = w - p; det = D[:, 0] * -d[1] + D[:, 1] * d[0]; b = p - np.array([u, y]); t = (b[0] * -d[1] + b[1] * d[0]) / (det + 1e-12); s = (D[:, 0] * b[1] - D[:, 1] * b[0]) / (det + 1e-12); far = np.where((t > 0) & (s >= -1e-6) & (s <= 1 + 1e-6), np.minimum(far, t), far)
        R = np.minimum(k * (1 - .30 * np.clip(np.sin(a), 0, 1) + .26 * np.clip(-np.sin(a), 0, 1) ** 2.6), far - .012); q = np.linspace(0, 1, 8)[:, None, None]; acc(M, 'shard_berry').grid(f(np.array([u, y]) + (D * R[:, None])[None] * q, .012 + .010 * (1 - q[..., 0] ** 2)), xf)
        for i in range(9):
            an, r = i * 2.4, k * .78 * math.sqrt((i + .5) / 9); j = int(an % (2 * pi) / (2 * pi) * 90) % 90
            if r < R[j] - .03: th = np.linspace(0, 2 * pi, 12); acc(M, 'shard_seed').grid(f(np.array([u + r * math.cos(an), y + r * math.sin(an)]) + np.stack([.016 * np.cos(th), .024 * np.sin(th)], -1)[None] * np.linspace(0, 1, 4)[:, None, None], .032), xf)


# ------------------------------------------------------------------ hat
BR, CR, CH_ = 3.45, 1.62, 1.72


def hat_point(s, a):
    """s: 0 at the crown's centre, 1 where crown meets brim, 2 at the brim's edge."""
    s, a = np.broadcast_arrays(np.asarray(s, float), np.asarray(a, float)); t = np.clip(s, 0, 1); b = np.clip(s - 1, 0, 1); q = t * pi / 2 * 1.0
    r = CR * np.sin(q) ** .86 * (1 + .05 * np.cos(2 * a + .6) + .025 * np.cos(3 * a)); y = CH_ * np.cos(q) ** .62 * (1 - .10 * np.cos(a - 2.2) * np.sin(q)); y = y - .20 * np.exp(-((r * np.cos(a) + .35) / .62) ** 2 - ((r * np.sin(a) - .1) / .42) ** 2) * (s < 1)                       # one soft dent, where a hand takes it
    k = b ** 1.15; edge = 1 + .022 * np.sin(3 * a + 1) + .014 * np.sin(5 * a) + .010 * np.sin(11 * a + 2); r = r + (BR * edge - CR) * k; y = y - .30 * k + b ** 1.7 * (.34 * np.sin(2 * a + .5) + .20 * np.sin(3 * a + 1.4) + .34 * np.exp(-((GR(a - 2.5)) / .95) ** 2) - .06)      # the brim has its own habits: turned up at one side
    y = y - .10 * np.exp(-((b - .10) / .10) ** 2) * (s > 1); return np.stack([r * np.cos(a), y, r * np.sin(a)], -1)


def hat3(M, xf):
    s = np.r_[0, np.linspace(.012, 1, 210), np.linspace(1, 2, 200)[1:]]; a = np.linspace(0, 2 * pi, 1300, endpoint=False); P = hat_point(s[:, None], a[None]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 300], axis=0), axis=1))][:, None]; A_ = a[None]
    # woven: wefts run round, passing over and under stakes that fan out from the centre; new stakes join as it widens
    calm = sstep(-.55, .35, noise(np.stack([P[..., 0] * .55, P[..., 1] * .55 + 3, P[..., 2] * .55], -1).reshape(-1, 3), 1.0).reshape(P.shape[:2])); r_ = np.hypot(P[..., 0], P[..., 2]); row = L / .150 + .20 * noise2(np.cos(A_) * 1.6 + 3, np.sin(A_) * 1.6 + 0 * L, 1) + .04 * noise2(A_ * 9, L * 2, 1); n = np.floor(row); f = row - n
    def lay(m): p = A_ * m / (2 * pi) + .09 * noise2(A_ * 3, L * 1.3, 1); over = .5 + .5 * np.sin(pi * p + pi * (n % 2)); return over * (.75 + .25 * np.sin(n * 2.3 + 5 * A_))
    w1, w2, w3 = lay(24), lay(44), lay(84); u1, u2 = sstep(.62, .82, r_), sstep(1.70, 2.0, r_); over = w1 * (1 - u1) + w2 * u1 * (1 - u2) + w3 * u2; weft = np.sin(pi * f) ** .6
    d = (.066 * weft * (.30 + .70 * over) + .004 * noise2(A_ * 60, n * 1.7 + 0 * A_, 1)) * (.62 + .38 * calm); edge = np.exp(-((s[:, None] - 1.975) / .022) ** 2); d = d * (1 - edge) * sstep(.0, .10, s[:, None]) + edge * (.075 + .022 * np.sin(A_ * 90 + 14 * s[:, None])); sg = 1 if np.cross(P[104, 0] - P[100, 0], P[100, 8] - P[100, 0])[1] > 0 else -1; up = surf(P, sg * d); lowr = surf(P, 0 * d - sg * .09); lowr[0] = lowr[1].mean(0); up[0] = up[1].mean(0)
    M.as_(0., .25); Q_ = np.concatenate([up, lowr[::-1][::3], lowr[:1]], 0); M.grid(Q_ if sg > 0 else Q_[:, ::-1], xf, wrap_v=True); M.as_()
    # a cord of three strands, tied at the side
    t = np.linspace(0, 2 * pi, 700, endpoint=False); C = acc(M, 'cord')
    for j in range(3):
        q = t * 19 + j * 2 * pi / 3; b = hat_point(.93 + .030 * np.sin(q), t + 0 * q); o = b / (np.linalg.norm(b * [1, 0, 1], axis=1, keepdims=True) + 1e-9) * [1, 0, 1]; C.tube(b + o * (.085 + .055 * np.cos(2 * q))[:, None] + [0, .02, 0], .082, xf, 10, closed=True)
    k = 1.95; b = hat_point(.93, k); o = b * [1, 0, 1] / np.linalg.norm(b * [1, 0, 1]); C.ball(b + o * .16, (.17, .15, .14), xf, n=20)
    for j, (e1, e2, e3) in enumerate((((1.22, k + .10), (1.50, k + .34), (1.78, k + .30)), ((1.20, k - .12), (1.42, k - .22), (1.62, k - .46)))):
        Q = np.array([b + o * .16] + [hat_point(np.array(e[0]), np.array(e[1])) + [0, .11, 0] for e in (e1, e2, e3)]); Q = spline(Q, 50); [C.tube(Q + .036 * np.stack([np.cos(np.linspace(0, 26, 50) + g), 0 * Q[:, 0], np.sin(np.linspace(0, 26, 50) + g)], -1), np.r_[np.full(44, .045), np.linspace(.045, .075, 6)], xf, 8) for g in (0, pi)]


# ------------------------------------------------------------------ spectacles
def specs(M, xf, open_=(62, 78)):
    """Fine wire. Softly six-sided lenses, a high arched bridge, thin arms half folded."""
    a = np.linspace(0, 2 * pi, 120, endpoint=False); p6 = np.mod(a + pi / 6, pi / 3) - pi / 6; hexa = .5 * (math.cos(pi / 6) / np.cos(p6)) + .5; hexa = np.convolve(np.r_[hexa[-5:], hexa, hexa[:5]], np.ones(11) / 11, 'valid'); R = .90 * hexa * (1 + .05 * np.cos(2 * a)); W, G = acc(M, 'wire'), acc(M, 'lens')
    for d in (-1, 1):
        c = np.array([d * 1.02, 0, 0]); O = c + np.stack([d * R * np.cos(a), R * np.sin(a) * .95, .05 * np.cos(a) ** 2], -1); W.tube(O, .042, xf, 10, closed=True); q = np.linspace(0, 1, 14)[:, None, None]
        S1 = c + (O - c)[None] * q * .975; S1[..., 2] += .11 * (1 - q[..., 0] ** 2); S2 = S1 - [0, 0, .05]; G.grid(np.concatenate([S1, S2[::-1]], 0)[:, ::d], xf, wrap_v=True)
        W.tube(spline([(d * .30, -.10, .02), (d * .24, -.24, .10), (d * .27, -.42, .16)], 14), .022, xf, 8); W.ball((d * .275, -.40, .17), (.055, .115, .04), xf, n=12)                                                 # nose rests
        h = np.array([d * 1.84, .22, .02]); W.ball(h, (.075, .060, .060), xf, n=12); f = math.radians(open_[0 if d < 0 else 1]); e = lambda l, y=0., z=0.: h + np.array([-d * l * math.cos(f), y, -l * math.sin(f) + z]); W.tube(spline([h, e(.25), e(1.3, .02), e(2.05, .02), e(2.45, -.16), e(2.68, -.46)], 60), np.r_[np.full(38, .032), np.linspace(.034, .055, 22)], xf, 9)
    W.tube(spline([(-.27, .20, .04), (-.15, .34, .12), (0, .385, .15), (.15, .34, .12), (.27, .20, .04)], 30), .038, xf, 10)


# ------------------------------------------------------------------ cloth, clasp, key
def sash(M, P, W=.62, seed=0, folds=4, z=.10):
    """Cloth laid down once and left: folds start at the pull and open out. P: (x, y, z) line, W: half width along it."""
    C = spline(np.asarray(P, float), 260); T = np.gradient(C[:, :2], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.linspace(0, 1, 260)[:, None]; v = np.linspace(-1, 1, 90)[None]; W_ = np.interp(u[:, 0], np.linspace(0, 1, len(np.atleast_1d(W))), np.atleast_1d(W))[:, None] * (1 + .06 * noise2(u * 5, np.sign(v) + seed, 1))
    ph = v * folds * (1.0 + .6 * np.sin(2.2 * u + seed)) + 3.4 * noise2(u * 2.2, v * .9 + seed, 1) + 1.1 * v * np.abs(v) + .7 * np.sin(3 * u + seed); am = .10 * (.35 + .65 * sstep(-.4, .5, noise2(u * 2.3, v * .9 + seed + 4, 1))) * (.6 / np.maximum(W_, .25)) ** .5; h = am * (np.abs(np.sin(ph)) ** .8 * 1.5 - .5) + .05 * noise2(u * 3, v * 1.2 + seed, 1) - .10 * np.abs(v) ** 5
    M.as_(.05, .45); M.shell(np.stack([C[:, :1] - T[:, 1:] * W_ * v, C[:, 1:2] + T[:, :1] * W_ * v, C[:, 2:] + h], -1), .10); M.as_()


def clasp(M, xf):
    """An oval plate with a raised rim; a swallow over two lines of water, cut with a graver."""
    ax, by = 1.12, .74; E = lambda k: [(ax * k * math.cos(t), by * k * math.sin(t)) for t in np.linspace(0, 2 * pi, 90, endpoint=False)]
    bird = np.array([(-.62, .30), (-.30, .26), (-.06, .13), (.04, .16), (.20, .36), (.52, .50), (.30, .22), (.20, .06), (.36, .00), (.20, -.05), (.06, -.07), (-.10, -.24), (-.34, -.34), (-.20, -.16), (-.30, -.20), (-.14, .00), (-.30, .12)]) * [1.05, .95] + [0, .07]

    def cut(X, Y):
        q = np.hypot(X / ax, Y / by); d = poly_dist(X, Y, bird) * np.where(inside(X, Y, bird), 1, -1); c = .15 * sstep(-.010, .045, d)
        for y0, x0, w in ((-.40, -.02, .50), (-.52, .08, .30)): c = np.maximum(c, .07 * np.exp(-((Y - y0 - .045 * np.sin(X * 9 + y0 * 9)) / .034) ** 2) * sstep(w, w - .16, np.abs(X - x0)))
        return c + .085 * sstep(.90, .82, q)
    M.as_(.03, .5); inlay(M.crisp, E(1), .34, (.05, .09), xf, 3, .15, cut, .014); M.as_()


def key(M, x, y, z, rz):
    """A room key with its tag."""
    X = trs(x, y, z, rz=rz); M.as_(.03, .5); t = np.linspace(0, 2 * pi, 60, endpoint=False); M.tube(np.stack([.34 * np.cos(t), .30 * np.sin(t), 0 * t], -1), .075, X, 14, closed=True); M.tube(np.array([[.32, 0, 0], [.42, 0, 0], [.50, 0, 0], [1.72, 0, 0]]), np.array([.10, .115, .070, .066]), X, 16)
    for u, w, l in ((1.32, .07, .30), (1.50, .06, .22), (1.63, .07, .32)): M.tube(np.array([[u, -.03, 0], [u, -l, 0]]), w, X, 8, flat=.6)
    M.as_()


def tag(M, xf):
    """The number: a leather-shaped tag with an eyelet."""
    o = [(-.62, .98), (-.80, .78), (-.86, -.72), (-.70, -.92), (.70, -.92), (.86, -.72), (.80, .78), (.62, .98), (.30, 1.12), (-.30, 1.12)]; C = spline(np.array(o), 160, True); M.as_(.05, .6); inlay(M.crisp, C, lambda X, Y: .20 + .03 * X + .02 * np.cos(2 * Y), (.04, .08), xf, 7, .3, lambda X, Y: .10 * sstep(.12, .09, np.hypot(X, Y - .80)) - .035 * np.exp(-((np.hypot(X, Y - .80) - .155) / .03) ** 2) + .022 * np.exp(-((poly_dist(X, Y, C) - .10) / .016) ** 2) * inside(X, Y, C), .014); M.as_()
    M.fine.text('707', .92, .10, chain(trs(0, -.18, .19), xf), 'palab.ttf', .025, spacing=1.02)
