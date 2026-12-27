"""The second strawberry glass, after its fall. The tumbler and its print are those of version 6. A pattern of cracks is laid over the unrolled wall of the glass, and wall and print are cut
along the same cracks: a berry that a crack crosses is split between two pieces that fit together."""
from still6 import *
import still4, still6
from still4 import HT, RT, rad, cutfoot

# (angle round the glass, height) in the middle of every piece. Whatever is not listed in LIE is lost
SEEDS = {'a': (-.40, 3.12), 'b': (.50, 3.02), 'c': (.02, 1.95), 'd': (-1.55, 3.42), 'e': (1.45, 2.95), 'f': (2.55, 3.40), 'g': (-1.30, 2.35), 'h': (1.10, 1.80), 'i': (3.30, 2.9), 'j': (3.9, 3.3), 'k': (2.3, 2.3), 'l': (3.6, 1.9), 'm': (-.9, 1.55)}


def broken_line(t, seed, step, a=-9., b=9.):
    """A line that runs straight for a while and then turns: never regular, never round."""
    g = np.random.default_rng(seed); k = np.cumsum(step * g.uniform(.35, 1.75, int((b - a) / step * 1.3))) + a; return np.interp(t, k, g.uniform(-1, 1, len(k)))


def jag(u, y): return u + .105 * broken_line(y + .35 * u, 3, .34) + .022 * broken_line(y - .2 * u, 8, .10), y + .115 * broken_line(u - .30 * y, 5, .36) + .022 * broken_line(u + .3 * y, 9, .10)


def far_from(k, u, y): """Negative inside piece k; one value for every other piece."""; a, b = jag(u, y); d = lambda c: ((a - c[0]) * RT) ** 2 + (b - c[1]) ** 2; me = d(SEEDS[k]); return [me - d(c) for n, c in SEEDS.items() if n != k]


def clip(P, T, k):
    """Cuts triangles T over points P (u, y, height above the glass) along the outline of piece k."""
    for j in range(len(SEEDS) - 1):
        f = far_from(k, P[:, 0], P[:, 1])[j]; s = f[T] <= 0; n = s.sum(1); keep = T[n == 3]; cut = T[(n == 1) | (n == 2)]
        if not len(cut): T = keep; continue
        fc = f[cut]; sc = fc <= 0; lone = np.where((sc.sum(1) == 1)[:, None], sc, ~sc).argmax(1); r = np.arange(len(cut)); A, B, C = (cut[r, (lone + o) % 3] for o in range(3)); key = {}; new = []
        def mid(p, q):
            e = (min(p, q), max(p, q))
            if e not in key: t = f[p] / (f[p] - f[q]); key[e] = len(P) + len(new); new.append(P[p] + (P[q] - P[p]) * t)
            return key[e]
        out = []
        for a, b, c, one in zip(A.tolist(), B.tolist(), C.tolist(), (sc.sum(1) == 1).tolist()): x, y = mid(a, b), mid(a, c); out += [(a, x, y)] if one else [(x, b, c), (x, c, y)]
        P = np.vstack([P, np.array(new)]); T = np.vstack([keep, np.array(out, int)])
    u, i = np.unique(T, return_inverse=True); return P[u], i.reshape(-1, 3)


def bend(P, k):
    """From the unrolled wall back to its curve, turned so that the middle of the piece looks at the viewer."""
    u0, y0 = SEEDS[k]; y = np.clip(P[:, 1], 0, HT); r = rad(y) + P[:, 2]; r0 = rad(y0); return np.stack([r * np.sin(P[:, 0] - u0), P[:, 1] - y0, r * np.cos(P[:, 0] - u0) - r0], -1)


def tris(F): F = np.asarray(F); q = F[F[:, 3] >= 0]; return np.vstack([F[:, :3], q[:, [0, 2, 3]]]) if len(q) else F[:, :3]


def piece(M, k, xf, thick=.080):
    u0, y0 = SEEDS[k]; h = .022; u, y = np.arange(u0 - 1.15, u0 + 1.15, h / RT), np.append(np.arange(max(.3, y0 - 1.25), HT, h), HT); U, Y = np.meshgrid(u, y, indexing='ij'); i = np.arange(U.size).reshape(U.shape); T = np.vstack([np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)])
    P, T = clip(np.stack([U, Y, 0 * U], -1).reshape(-1, 3), T, k); E = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); s = np.sort(E, 1); _, inv, c = np.unique(s, axis=0, return_inverse=True, return_counts=True); B = E[c[inv.ravel()] == 1]; n = len(P)
    lip = np.where(P[:, 1] > HT - 1e-6, .012, 0); q = P.copy(); q[:, 2] = -thick; q[:, 1] += 0; o = bend(np.vstack([P + np.stack([0 * lip, 0 * lip, -lip], -1), q]), k); F = np.vstack([T, T[:, ::-1] + n]); S = np.stack([B[:, 1], B[:, 0], B[:, 0] + n, B[:, 1] + n], -1)
    G = acc(M, 'shards'); G.add(o, F, xf); G.add(o, S, xf); m = np.stack([np.tile(np.clip(P[:, 1] / HT, 0, 1), 2), np.r_[np.zeros(n), np.ones(n)]], -1); M.shard_uv = getattr(M, 'shard_uv', []) + [m, m]
    for key, s in print_().items():
        p, t = clip(np.vstack(s.v), tris(np.vstack(s.f)), k)
        if len(t): acc(M, {'berry': 'shard_berry', 'seed': 'shard_seed', 'crown': 'shard_crown'}[key]).add(bend(p, k), t, xf)


_P = {}


def print_():
    """The strawberries of the second glass, still unrolled."""
    if not _P: s = type('T', (), {})(); still6.berries(s, lambda u, y, l=0.: np.stack(np.broadcast_arrays(np.asarray(u, float), np.asarray(y, float), np.asarray(l, float)), -1), lambda u: HT - .2 * (np.ndim(u) == 0 and float(u) == .75), None); _P.update(s.acc)
    return _P


def stump(M, xf):
    """What stayed standing: the heavy foot and a ragged edge."""
    A = np.linspace(0, 2 * pi, 260, endpoint=False); T = .80 + .34 * broken_line(np.minimum(A, 2 * pi - .001), 14, .62) + .085 * broken_line(A, 6, .17); T = np.clip(T + .30 * np.exp(-(GR(A - 2.5) / .45) ** 2), .60, 1.35); T[-8:] = np.interp(np.arange(8), [-1, 8], [T[-9], T[0]]); g = lambda y: rad(y) + cutfoot(y, A); ring = lambda r, y: np.stack([r * np.cos(A), y * np.ones_like(A), r * np.sin(A)], -1); L, m = [], []
    def add(r, y, f): L.append(ring(r, y)); m.append(np.stack([np.broadcast_to(np.asarray(y, float) / HT, A.shape), np.full(A.shape, float(f))], -1))
    for r, y in ((0, 0.), (.70, 0.), (.86, .012), (.94, .05)): add(r * RT, y, 0)
    for t in np.linspace(0, 1, 22): y = .12 + t * (T - .12); add(g(y), y, 0)
    add(rad(T) - .085, T - .012, 1)
    for t in np.linspace(1, 0, 10)[1:]: y = .52 + t * np.maximum(T - .56, .02); add(rad(y) - .085, y, 1)
    for r, y in ((.80, .50), (.50, .475), (0, .47)): add(r * RT, y, 1)
    G = acc(M, 'shards'); G.grid(np.array(L)[::-1], xf, wrap_v=True); M.shard_uv = getattr(M, 'shard_uv', []) + [np.array(m)[::-1].reshape(-1, 2)]


def chip(M, P, xf):
    n = acc(M, 'glass').n if 'glass' in getattr(M, 'acc', {}) else 0; t = type('T', (), {})(); still.shard(t, P, xf); s = t.acc['glass']; acc(M, 'shards').add(np.vstack(s.v), np.vstack(s.f)); M.shard_uv = getattr(M, 'shard_uv', []) + [np.tile([.55, .5], (s.n, 1))]
