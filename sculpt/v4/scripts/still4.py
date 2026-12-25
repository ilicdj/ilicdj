"""The still life, second version: two clear tumblers, one broken, a straw hat with a broad cloth band, and the plant that frames them. All designs are our own."""
import still
from still import *

# the ids of parts that no longer exist are given to new ones
for k in ('cord', 'lens', 'wire'): still.REGION.pop(k, None)
still.REGION.update({'straw': (8, (.62, .40, .165), .85), 'rear': (9, (.50, .56, .49), .55), 'band': (10, (.058, .118, .050), .80)})
still.GLASS = ((.70, .735, .735), .16); still.COL.clear(); still.COL.update({**{k: q[1] for k, q in still.REGION.items()}, 'glass': still.GLASS[0]}); still.ROUGH.clear(); still.ROUGH.update({**{k: q[2] for k, q in still.REGION.items()}, 'glass': still.GLASS[1]})

# ------------------------------------------------------------------ tumblers
HT, RT = 3.78, 1.03                                                                      # 1.84 times as tall as wide
TILT = 14
cutfoot = lambda y, a: -.050 * np.abs(np.cos(5 * a)) ** 1.6 * sstep(1.20, .55, y) * sstep(.0, .14, y)     # ten shallow facets, cut into the heavy foot
rad = lambda y: RT * (.965 + .035 * np.clip(y / HT, 0, 1))
BITE = ([.30, .42, .55, .70, .84, .97, 1.10, 1.24, 1.38, 1.52, 1.66, 1.78], [0, .34, .28, .86, .74, 1.42, 1.58, 1.18, 1.26, .52, .44, 0])


def garland(s, on, top, back):
    """A thin blossom garland round the upper part; two small wild strawberries hang from it. Nothing below it."""
    K = lambda u, y: np.minimum(y, top(u) - .012); y0 = 2.92; wave = lambda u: y0 + .055 * np.sin(4 * u + .6)
    def put(key, u, y, l): acc(s, key).grid(on(u, K(u, y), l))
    def blob(key, u0, v0, R, rot=0., lift=.006, dome=.010, m=44): a = np.linspace(0, 2 * pi, m)[None]; q = np.linspace(0, 1, 8)[:, None]; r = R(a) * q; X, Y = r * np.cos(a), r * np.sin(a); c, t = math.cos(rot), math.sin(rot); put(key, u0 + (X * c - Y * t) / RT, v0 + X * t + Y * c, lift + dome * (1 - q ** 2) * np.ones_like(a))
    def line(key, u, v, w): T = np.stack([np.gradient(u) * RT, np.gradient(v)], -1); T /= np.linalg.norm(T, axis=1, keepdims=True); q = np.linspace(-1, 1, 5)[None]; put(key, u[:, None] - T[:, 1:] * w * q / RT, v[:, None] + T[:, :1] * w * q, .005 + .006 * (1 - q ** 2) * np.ones((len(u), 1)))
    def blade(u0, v0, an, L, w): t = np.linspace(0, 1, 20)[:, None]; v = np.linspace(-1, 1, 7)[None]; W = w * np.sin(pi * t ** .75) ** .9; X, Y = L * t * np.ones_like(v), W * v; c, q = math.cos(an), math.sin(an); put('leaf', u0 + (X * c - Y * q) / RT, v0 + X * q + Y * c, .008 + .009 * (1 - v ** 2))
    u = np.linspace(-1.50, 1.50, 220); line('leaf', u, wave(u), .017)
    for i, a in enumerate(np.arange(-1.38, 1.45, .23)): blade(a, float(wave(a)), (1.05 if i % 2 else -1.05) + .1 * math.sin(i * 3), .20, .050)
    for a, k in ((-1.12, .155), (-.20, .185), (.78, .165)):
        for o in range(5): t = o * 1.2566 + .3 + a; blob('blossom', a + k * .56 * math.cos(t) / RT, float(wave(a)) + k * .56 * math.sin(t), lambda q: k * .47 * (1 - .10 * np.cos(2 * q)), 0, .012, .012, 26)
        blob('seed', a, float(wave(a)), lambda q: k * .17 + 0 * q, 0, .028, .008, 14)
    berry = lambda k: (lambda a: k * (1 - .30 * np.clip(np.sin(a), 0, 1) + .24 * np.clip(-np.sin(a), 0, 1) ** 2.4))
    for a, d, k, rot in ((-.62, .40, .135, .12), (.30, .50, .155, -.10)):
        q = np.linspace(0, 1, 40); line('leaf', a + .05 * np.sin(q * pi), float(wave(a)) - d * q + .03, .011); v0 = float(wave(a)) - d - k * .7; blob('berry', a, v0, berry(k), rot)
        for o in (-.95, -.30, .35, 1.0): t = np.linspace(0, 1, 12)[:, None]; v = np.linspace(-1, 1, 5)[None]; an = -pi / 2 + o; W = k * .17 * np.sin(pi * t ** .7); put('crown', a + ((k * .72 * t) * math.cos(an) - W * v * math.sin(an)) / RT, v0 + k * .70 + (k * .72 * t) * math.sin(an) + W * v * math.cos(an), .020 + .006 * (1 - v ** 2))
        for i in range(9): an, r_ = i * 2.4, k * .74 * math.sqrt((i + .6) / 9); blob('seed', a + r_ * math.cos(an) / RT, v0 + r_ * math.sin(an) - .02, lambda q: .010 * (1 + .5 * np.abs(np.sin(q))), 0, .018, .003, 10)
    # the far side of the garland, seen through the glass: paler and a little higher
    if back: u = np.linspace(-1.36, 1.36, 160); line('rear', u, wave(-u) + 2 * RT * np.cos(u) * math.tan(math.radians(TILT)) * .92, .013); [blob('rear', a, float(wave(-a)) + 2 * RT * math.cos(a) * math.tan(math.radians(TILT)) * .92, lambda q: .085 * (1 - .22 * np.cos(5 * q)), .3, .006, .005, 40) for a in (-.95, -.35, .42, 1.02)]


def tumbler4(M, xf, broken=False):
    A = np.unique(np.r_[np.linspace(0, 2 * pi, 300, endpoint=False), *( [BITE[0], np.linspace(.30, 1.78, 100)] if broken else [])]); ch = np.interp(A, *BITE) + .018 * noise2(A * 17, 0 * A, 1) * ((A > .36) & (A < 1.72)) if broken else 0 * A; T = HT - ch
    ring = lambda r, y: np.stack([r * np.cos(A), y * np.ones_like(A), r * np.sin(A)], -1); R_ = lambda y: rad(y) + cutfoot(y, A); L, m = [], []
    def add(r, y, flag): L.append(ring(r, y)); m.append(np.stack([np.broadcast_to(np.asarray(y, float) / HT, A.shape), np.full(A.shape, float(flag))], -1))
    for r, y in ((0, 0.), (.70, 0.), (.86, .012), (.94, .05)): add(r * RT, y, 0)
    for t in np.linspace(0, 1, 70): y = .12 + t * (T - .12); add(R_(y), y, 0)
    for a, b in ((.012, .020), (.032, .026), (.052, .014)): add(rad(T) - a, T + b * (ch < .02), .5)
    for t in np.linspace(1, 0, 46)[1:]: y = .66 + t * (T - .66); add(rad(y) - .062, y, 1)
    for r, y in ((.86, .56), (.66, .50), (.35, .475), (0, .47)): add(r * RT, y, 1)
    G = acc(M, 'glass'); G.grid(np.array(L)[::-1], xf, wrap_v=True); M.glass_uv = getattr(M, 'glass_uv', []) + [np.array(m)[::-1].reshape(-1, 2)]
    on = lambda u, y, l=0.: np.stack([(rad(y) + l) * np.sin(u), y * np.ones_like(u), (rad(y) + l) * np.cos(u)], -1); top = lambda u: HT - (np.interp(np.mod(pi / 2 - u, 2 * pi), *BITE) if broken else 0 * u)
    tmp = type('T', (), {})(); garland(tmp, on, top, True)
    for k, s in tmp.acc.items(): acc(M, k).add(np.vstack(s.v), np.vstack(s.f), xf)


def shard4(M, P, xf, fruit=None):
    n0 = acc(M, 'glass').n; shard(M, P, xf, fruit); M.glass_uv = getattr(M, 'glass_uv', []) + [np.tile([.55, .5], (acc(M, 'glass').n - n0, 1))]


# ------------------------------------------------------------------ hat: seen from a little above, so that dome, band and brim all show
BR4, CR4, CH4 = 3.40, 1.66, 2.62


def hat_point4(s, a):
    """s: 0 at the top of the dome, 1 where dome meets brim, 2 at the brim's edge."""
    s, a = np.broadcast_arrays(np.asarray(s, float), np.asarray(a, float)); t = np.clip(s, 0, 1); b = np.clip(s - 1, 0, 1); q = t * pi / 2
    r = CR4 * np.sin(q) ** .80 * (1 + .030 * np.cos(2 * a + .6)) * (1 + .035 * sstep(.75, 1, t)); y = CH4 * np.cos(q) ** .56 * (1 - .05 * np.cos(a - 2.2) * np.sin(q))
    k = b ** 1.05; edge = 1 + .018 * np.sin(3 * a + 1) + .010 * np.sin(5 * a) + .006 * np.sin(11 * a + 2); r = r + (BR4 * edge - CR4 * 1.035) * k; y = y - .16 * k + b ** 1.6 * (.17 * np.sin(2 * a + .4) + .13 * np.sin(3 * a + 1.2)); return np.stack([r * np.cos(a), y, r * np.sin(a)], -1)


def hat4(M, xf):
    s = np.r_[0, np.linspace(.012, 1, 210), np.linspace(1, 2, 220)[1:]]; a = np.linspace(0, 2 * pi, 1200, endpoint=False); P = hat_point4(s[:, None], a[None]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 300], axis=0), axis=1))][:, None]; A_ = a[None]; r_ = np.hypot(P[..., 0], P[..., 2])
    calm = sstep(-.5, .4, noise(np.stack([P[..., 0] * .6, P[..., 1] * .6 + 7, P[..., 2] * .6], -1).reshape(-1, 3), 1.0).reshape(P.shape[:2])); row = L / .120 + .22 * noise2(np.cos(A_) * 1.6 + 8, np.sin(A_) * 1.6 + 0 * L, 1) + .05 * noise2(A_ * 9, L * 2, 1); n = np.floor(row); f = row - n
    def lay(m): p = A_ * m / (2 * pi) + .09 * noise2(A_ * 3, L * 1.3, 1); return (.5 + .5 * np.sin(pi * p + pi * (n % 2))) * (.75 + .25 * np.sin(n * 2.3 + 5 * A_))
    w1, w2, w3 = lay(26), lay(52), lay(100); u1, u2 = sstep(.62, .82, r_), sstep(1.75, 2.05, r_); over = w1 * (1 - u1) + w2 * u1 * (1 - u2) + w3 * u2
    long = sum(np.exp(-(GR(A_ - o - .05 * np.sin(L * 1.5)) * r_ / .020) ** 2) * sstep(c, c + .3, L) * sstep(e, e - .3, L) for o, c, e in ((-2.35, 3.4, 5.0), (-1.75, 3.9, 5.2), (-1.05, 3.3, 4.7), (-.55, 3.8, 5.1), (-2.75, .6, 1.8), (-1.3, .5, 1.5)))            # a few long straws laid over the weave
    d = .050 * np.sin(pi * f) ** .6 * (.32 + .68 * over) * (.60 + .40 * calm) + .030 * long + .003 * noise2(A_ * 60, n * 1.7 + 0 * A_, 1); edge = np.exp(-((s[:, None] - 1.965) / .030) ** 2); d = d * (1 - edge) * sstep(.0, .10, s[:, None]) + edge * (.078 + .022 * np.sin(A_ * 74 + 16 * s[:, None]) + .012 * noise2(A_ * 14, 0 * L, 1))
    sg = 1 if np.cross(P[104, 0] - P[100, 0], P[100, 8] - P[100, 0])[1] > 0 else -1; up = surf(P, sg * d); lowr = surf(P, 0 * d - sg * .085); up[0], lowr[0] = up[1].mean(0), lowr[1].mean(0); Q = np.concatenate([up, lowr[::-1][::4], lowr[:1]], 0); acc(M, 'straw').grid(Q if sg > 0 else Q[:, ::-1], xf, wrap_v=True)
    for o, l, q in ((-.80, .34, 5), (-1.95, .28, 9), (-2.6, .30, 3)):                                              # ends that worked loose at the rim
        p0 = hat_point4(1.97, o); e = p0 * [1, 0, 1] / np.linalg.norm(p0 * [1, 0, 1]); t = np.linspace(0, 1, 20)[:, None]; acc(M, 'straw').tube(p0 + e * l * t + np.array([-e[2], 0, e[0]]) * .16 * t ** 2 + [0, .05, 0] * (1 - t), np.linspace(.024, .010, 20), xf, 7)
    # a broad band of cloth: it has thickness, a few soft creases, and one tuck where its end is folded under
    v = np.linspace(0, 1, 34)[:, None]; b = np.linspace(0, 2 * pi, 900, endpoint=False)[None]; B = hat_point4(.885 + .108 * v ** .8, b); pr = np.minimum(sstep(0, .10, v), sstep(1, .90, v)); g = GR(b + 1.02 + .20 * (v - .5)); tuck = .055 * sstep(-.30, 0, g) * sstep(.015, 0, g)
    cr = .018 * np.sin(v * 9 + 2.6 * noise2(np.cos(b) * 1.8, np.sin(b) * 1.8 + 0 * v, 1)) * sstep(-.1, .5, noise2(b * 1.4, 0 * v, 1)); out = surf(B, sg * (.040 + pr * (.080 + cr + tuck))); inn = surf(B, 0 * pr - sg * .03); Q = np.concatenate([out, inn[::-1], out[:1]], 0); acc(M, 'band').grid(Q if sg > 0 else Q[:, ::-1], xf, wrap_v=True)


# ------------------------------------------------------------------ the scene
from scenes3 import leaves3, fruit, SILL_FLIP


def still4(M):
    y0 = -3.0
    pr = spline(np.array([(0, -.10), (0, .02), (-.35, .26), (-.90, .66), (-1.28, .90), (-1.40, .925), (-1.49, .87), (-1.51, .76), (-1.53, .66), (-1.60, .60), (-1.85, .585), (-2.02, .56), (-2.08, .46), (-2.09, .20), (-2.09, -.15)]), 90); X = np.linspace(-9.7, 9.7, 420); e = (sstep(-9.6, -5.0, X) * sstep(9.6, 4.4, X)) ** 1.15; wv = .045 * noise2(X * .55, 0 * X, 1); chip = .06 * np.clip(noise2(X * 1.9, 0 * X + 8, 1) - .25, 0, 1)
    P = np.stack([X[:, None] * np.ones(92), y0 + wv[:, None] + np.r_[pr[:, 0], pr[-1, 0], 0][None] * (1 + .02 * noise2(X * .9, 0 * X + 5, 1))[:, None], np.r_[pr[:, 1], -.2, -.2][None] * np.where(np.r_[pr[:, 1], -.2, -.2][None] > 0, (e - chip * e)[:, None], 1) - .02 * (1 - e)[:, None] - .012 * np.clip(noise2(X[:, None] * 1.3, np.arange(92)[None] * .05, 1), 0, 1)], -1)
    M.as_(.10, .9); cp = lambda q: np.repeat(q.mean(0)[None, None], 92, 1); Q = np.concatenate([cp(P[0]), P, cp(P[-1])], 0); M.grid(Q[:, ::-1] if SILL_FLIP else Q, wrap_v=True); M.as_()
    G = 1.24; tumbler4(M, trs(-5.05, -3.80, .62, rx=TILT, rz=1.5, s=G, zs=.46)); tumbler4(M, trs(-2.98, -4.18, 1.10, rx=TILT, rz=-4, s=G, zs=.46), True)
    shard4(M, [(-.36, -.26), (-.08, -.44), (.36, -.18), (.26, .20), (-.02, .46), (-.28, .22)], trs(-.72, -4.10, 1.02, rx=-34, ry=12, rz=28, s=1.05), (.10, .04, .20)); shard4(M, [(-.22, -.18), (.26, -.10), (.02, .36)], trs(-.05, -3.72, .84, rx=-28, ry=-18, rz=80)); shard4(M, [(-.10, -.10), (.15, -.05), (.0, .20)], trs(-1.22, -4.36, 1.04, rx=-20, rz=200))
    hat4(M, trs(4.05, -2.62, .98, rx=30, rz=-5, s=1.18, zs=.26))
    M.as_(.0, .8)
    def stem(P, a, b, n=120): C = spline(np.array(P, float), n); r = np.linspace(a, b, n); M.tube(C, r * (1 + .10 * noise2(np.linspace(0, 9, n), np.zeros(n) + a * 50, 1)), seg=14, flat=.85); return C, r
    def leafy(C, r, t, sd, L, k, z, seed, sink=False): p, h, _ = at(C, r, t); e = math.radians(h + sd * 62); q = (p[0] + L * math.cos(e), p[1] + L * math.sin(e) + .12, z); stem([p, (p[0] + .45 * L * math.cos(math.radians(h + sd * 30)), p[1] + .45 * L * math.sin(math.radians(h + sd * 30)), (p[2] + z) / 2 + .04), q], .050, .034, 30); leaves3(M, q[:2], math.degrees(e) + sd * 8, k, seed, z, sink)
    C, r = stem([(8.9, -6.2, -.06), (8.75, -4.6, .12), (9.25, -2.6, .16), (8.85, -.3, .20), (9.2, 1.7, .20), (8.3, 3.4, .20), (6.5, 4.5, .16), (4.4, 4.75, .10), (2.7, 4.3, -.02)], .105, .045, 220)
    for t, sd, L, k, z, sk in ((.36, 1, .90, 1.10, .26, 0), (.50, -1, .85, .95, .08, 1), (.62, 1, .75, 1.10, .28, 0), (.78, -1, .80, 1.0, .22, 0), (.93, 1, .55, .75, .04, 1)): leafy(C, r, t, sd, L, k, z, int(t * 90), bool(sk))
    for t, k, sd, dx in ((.70, .40, 3, -.60), (.75, .30, 6, -.10)): p, h, _ = at(C, r, t); e = (p[0] + dx, p[1] - .50, .30); stem([p, (p[0] + .6 * dx, p[1] + .10, .34), e], .036, .030, 30); fruit(M, e, k, sd)
    p, h, _ = at(C, r, .56); bloom(M, (p[0] - .35, p[1] + .15, .34), .50, 4, (10, -14))
    C, r = stem([(-9.6, -6.0, -.06), (-9.0, -4.7, .12), (-9.35, -3.0, .18), (-8.6, -1.4, .18), (-8.95, .1, .14), (-8.2, 1.4, .02)], .09, .035, 140); [leafy(C, r, t, sd, L, k, z, int(t * 70) + 5, bool(sk)) for t, sd, L, k, z, sk in ((.26, -1, .85, 1.05, .24, 0), (.48, 1, .55, .80, .06, 1), (.70, -1, .70, .95, .20, 0), (.94, 1, .35, .80, .10, 1))]; M.as_()


SF4 = drags(([(-7.4, 3.6), (-5.2, 4.5), (-2.8, 4.4), (-.6, 3.5)], .95, .045), ([(-8.0, -5.4), (-5.0, -5.9), (-2.0, -5.7), (1.4, -6.1)], .80, .045))
def still_ground4(x, y): g = lambda a, b, c, d, h: h * np.exp(-((x - a) / c) ** 2 - ((y - b) / d) ** 2); return g(-3.8, -2.2, 2.6, 2.2, .12) + SF4(x, y)


STILL4 = {'still': (still4, 20.4, 13.0, 56000, dict(ground=still_ground4, paddle=.12, lost=((-9.4, -5.6, 1.1, .6), (9.0, -5.9, 1.0, .6))))}
