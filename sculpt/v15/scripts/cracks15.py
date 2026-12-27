"""The strawberry glass, unrolled: s runs round its wall in the glass's own units (0 = the middle of the print, 1.03 = one radian), y from the foot to the rim at 3.78.
Curve of the wall, rim, thickness and print are those of the tumbler of version 6, see sculpt/v6/scripts/still4.py and still6.py.

As in sculpt/v14. New here: the crack at the left of the main piece runs on under the lip, so that much more of the old rim is left on it.

One set of cracks runs over this one printed surface. A piece is a loop of cracks, so two neighbours share every point of the edge between them, on the
outside and on the inside, and a berry that a crack crosses is split between two pieces that fit."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'v6', 'scripts'))
import math
import numpy as np
import still4, still6
from still4 import HT, RT, rad, cutfoot
from still6 import FRUIT, strawberry
WALL = .062                                                                             # thickness of the wall, as in tumbler4()

# Glass does not tear like card: a crack runs in long quiet curves, and corners appear only where two of them meet. Ends are shared by name of place.
CRACKS = {
    'left':  [(-1.93, HT), (-1.83, 3.625), (-1.52, 3.530), (-1.25, 3.485), (-1.11, 3.40), (-1.050, 3.27), (-1.020, 3.12), (-1.035, 3.00)],                                                          # through a small berry
    'bite':  [(-1.035, 3.00), (-.965, 2.955), (-.885, 2.935), (-.820, 2.875), (-.800, 2.79), (-.835, 2.70)],                        # out of the lower edge of the large one
    'left_low': [(-.835, 2.70), (-.822, 2.57), (-.795, 2.435)],
    'foot':  [(-.795, 2.435), (-.66, 2.425), (-.50, 2.375), (-.335, 2.335)],                                                         # the edge the main piece stands on
    'right_low': [(-.335, 2.335), (-.352, 2.51), (-.345, 2.70)],
    'right': [(-.345, 2.70), (-.300, 2.88), (-.262, 3.06), (-.18, 3.30), (-.09, 3.54), (.02, HT)],
    'split': [(-.345, 2.70), (-.18, 2.79), (-.02, 2.93), (.105, 3.08), (.20, 3.23), (.30, 3.37), (.408, 3.50)],                     # straight through the second berry
    'b1':    [(.408, 3.50), (.47, 3.64), (.56, HT)],
    'b2':    [(.38, 2.31), (.47, 2.50), (.555, 2.74)], 'b4': [(.555, 2.74), (.47, 2.98), (.412, 3.24), (.408, 3.50)],
    'b3':    [(-.345, 2.70), (-.235, 2.55)], 'b5': [(-.235, 2.55), (.07, 2.46), (.38, 2.31)],
    # plain glass from the far side
    'd1':    [(2.00, 2.20), (2.32, 2.09), (2.66, 2.02)], 'd2': [(2.66, 2.02), (2.86, 2.34), (2.97, 2.70)], 'd3': [(2.97, 2.70), (2.70, 2.80), (2.38, 3.00)], 'd4': [(2.38, 3.00), (2.24, 2.62), (2.00, 2.20)],
    'e1':    [(1.95, .98), (2.12, 1.30), (2.20, 1.66), (2.21, 1.98)], 'e2': [(2.21, 1.98), (2.05, 1.72), (1.93, 1.36), (1.95, .98)],
    # what was bitten out of the berry
    'c1':    [(-.985, 2.915), (-.955, 2.79), (-.855, 2.735)],
}
BITE = [(-.985, 2.915), (-.895, 2.900), (-.848, 2.850), (-.832, 2.79), (-.855, 2.735)]
CRACKS['c2'] = BITE[::-1]                                                               # a hair inside the bite: a little of it went to dust
# pieces: cracks in order, against the clock seen from outside. '-' = the crack is run backwards, 'rim' = along the lip
PIECES = {'main': ['left', 'bite', 'left_low', 'foot', 'right_low', 'right', 'rim'], 'upper': ['split', 'b1', 'rim', '-right'], 'lower': ['b3', 'b5', 'b2', 'b4', '-split'],
          'plain': ['d1', 'd2', 'd3', 'd4'], 'splinter': ['e1', 'e2'], 'bitten': ['c1', 'c2']}
CHIPS = {'t1': (2.6, 1.5, .120, 3, 1), 't2': (3.0, 1.2, .085, 3, 2), 't3': (2.9, 1.7, .140, 4, 3), 't4': (2.5, 1.1, .062, 3, 5), 't5': (-2.6, 1.9, .088, 3, 7)}     # s, y, size, corners, seed


def broken_line(t, seed, step, a=-12., b=12.):
    """Straight for a while, then it turns."""
    g = np.random.default_rng(seed); k = np.cumsum(step * g.uniform(.35, 1.75, int((b - a) / step * 1.3))) + a; return np.interp(t, k, g.uniform(-1, 1, len(k)))


def through(P, n=60):
    """A curve through all points that never swings out (centripetal Catmull-Rom)."""
    P = np.asarray(P, float)
    if len(P) == 2: return P[0] + np.linspace(0, 1, n)[:, None] * (P[1] - P[0])
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for a, b, c, d in zip(Q[:-3], Q[1:-2], Q[2:-1], Q[3:]):
        k = [0, *np.cumsum([max(np.linalg.norm(q - p), 1e-6) ** .5 for p, q in ((a, b), (b, c), (c, d))])]; t = np.linspace(k[1], k[2], n, endpoint=False)[:, None]; L = lambda p, q, i, j: (p * (k[j] - t) + q * (t - k[i])) / (k[j] - k[i])
        A, B, C = L(a, b, 0, 1), L(b, c, 1, 2), L(c, d, 2, 3); D = (A * (k[2] - t) + B * (t - k[0])) / (k[2] - k[0]); E = (B * (k[3] - t) + C * (t - k[1])) / (k[3] - k[1]); out.append((D * (k[2] - t) + E * (t - k[1])) / (k[2] - k[1]))
    return np.vstack([*out, P[-1:]])


def even(P, step):
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, int(round(l[-1] / step))); t = np.linspace(0, l[-1], n + 1); return np.stack([np.interp(t, l, P[:, i]) for i in range(P.shape[1])], -1)


def crack(name, step, rough=.0085):
    """Always the same line; `step` only says how closely it is followed."""
    C = even(through(CRACKS[name]), .004); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); l = np.arange(len(C)) * .004; L = l[-1]; seed = sum(map(ord, name)); env = np.clip(np.minimum(l, L - l) / .06, 0, 1)
    d = rough * env * (broken_line(l, seed, .13) + .45 * broken_line(l, seed + 50, .045)); return even(C + np.stack([-T[:, 1], T[:, 0]], -1) * d[:, None], step)


def loop(piece, step):
    """Outline of a piece without its last point again, and for every point whether the edge that begins there is rim."""
    if piece in CHIPS:
        s, y, r, n, seed = CHIPS[piece]; g = np.random.default_rng(seed); a = np.sort((np.arange(n) + g.uniform(-.28, .28, n)) * 2 * np.pi / n + g.uniform(0, 6)); c = np.stack([s + r * g.uniform(.75, 1.25, n) * np.cos(a), y + r * g.uniform(.75, 1.25, n) * np.sin(a)], -1); P = np.vstack([even(np.stack([p, q]), step * 1.6)[:-1] for p, q in zip(c, np.roll(c, -1, 0))]); return P, np.zeros(len(P), bool)
    parts, rim, last = [], [], None
    for i, k in enumerate(PIECES[piece]):
        if k == 'rim':
            nxt = PIECES[piece][(i + 1) % len(PIECES[piece])]; q = crack(nxt.lstrip('-'), step); q = q[-1] if nxt[0] == '-' else q[0]; P = even(np.stack([last, q]), step * 1.5)
        else: P = crack(k.lstrip('-'), step); P = P[::-1] if k[0] == '-' else P
        parts.append(P[:-1]); rim.append(np.full(len(P) - 1, k == 'rim')); last = P[-1]
    P = np.vstack(parts); r = np.concatenate(rim); area = .5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    if area < 0: P = P[::-1]; r = np.roll(r[::-1], -1)
    return P, r


def berry_at(i):
    """Place and turn of berry i, and the way from its own X, Y to s, y."""
    u0, v0, k, rot = FRUIT[i]; c, t = math.cos(rot), math.sin(rot); return k, (lambda X, Y: np.stack([u0 * RT + X * c - Y * t, v0 + X * t + Y * c], -1)), (lambda s, y: ((s - u0 * RT) * c + (y - v0) * t, -(s - u0 * RT) * t + (y - v0) * c))


def dome(i, s, y):
    """How far the print of berry i stands off the glass there, 0 outside it."""
    k, _, back = berry_at(i); X, Y = back(s, y); q = np.hypot(X, Y) / (k * strawberry(np.arctan2(Y, X))); return np.where(q <= 1.0001, .006 + .034 * k / .25 * (1 - np.clip(q, 0, 1) ** 2.2), 0.)


def prints(fine=True):
    """Every berry, crown leaf and seed of the tumbler: kind, berry, outline in (s, y), and how high it stands. Shapes and places as in berries() of still6.py."""
    out = []
    for i, (u0, v0, k, rot) in enumerate(FRUIT):
        _, to, _ = berry_at(i); a = np.linspace(0, 2 * np.pi, 64 if fine else 40, endpoint=False); r = strawberry(a) * k; out.append(('berry', i, to(r * np.cos(a), r * np.sin(a)), None))
        for j in range(5):
            an = np.pi / 2 + (j - 2) * .62 + .1 * math.sin(i * 3 + j); L = k * (.46 if j % 2 else .56); w = k * .125; g = np.linspace(0, 1, 14 if fine else 9); W = w * np.sin(np.pi * np.clip(g, .02, 1) ** .72) ** .9 + .003; b = an + (.9 if j < 2 else -.9 if j > 2 else 0) * g; x0, y0 = L * g * np.cos(b), k * .80 + L * g * np.sin(b) * (.34 if j != 2 else .62) - .10 * k * g
            e = lambda v: (x0 - W * v * np.sin(b), y0 + W * v * np.cos(b)); P = np.vstack([to(*e(-1.)), to(*e(1.))[::-1]]); mid = to(x0, y0); P = P if .5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]) > 0 else P[::-1]; out.append(('crown', i, P, mid))
        n = int(8 + 40 * k)
        for j in range(n):
            an, rr = j * 2.39996, .80 * math.sqrt((j + .7) / n); q = rr * k * strawberry(np.array(an)); x0, y0 = q * math.cos(an), q * math.sin(an) - .04 * k
            if y0 > .62 * k: continue
            g = np.linspace(0, 2 * np.pi, 10 if fine else 7, endpoint=False); out.append(('seed', i, to(x0 + .0085 * np.cos(g), y0 + .0145 * np.sin(g)), to(np.array([x0]), np.array([y0]))))
    return out


def inside(P, Q):
    """Which points Q lie in the polygon P."""
    x, y = Q[:, 0][:, None], Q[:, 1][:, None]; a, b = P, np.roll(P, -1, 0); up = (a[:, 1][None] > y) != (b[:, 1][None] > y); return ((up & (x < (b[:, 0] - a[:, 0])[None] * (y - a[:, 1][None]) / (b[:, 1] - a[:, 1] + 1e-15)[None] + a[:, 0][None])).sum(1) % 2).astype(bool)


if __name__ == '__main__':                                                              # a map of the unrolled glass: blender -b -P cracks15.py -- out.svg
    k = 420; x0, x1, y0, y1 = -2.0, 3.1, .9, 3.9; X = lambda P: ' '.join('%.1f,%.1f' % ((a - x0) * k, (y1 - b) * k) for a, b in P); o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="100%%" height="100%%" fill="#e8e0d2"/>' % ((x1 - x0) * k, (y1 - y0) * k)]
    col = {'main': '#fff', 'upper': '#d9e6ea', 'lower': '#c6d8c9', 'plain': '#ddd', 'splinter': '#ccc', 'bitten': '#f4c9a0'}; [o.append('<polygon points="%s" fill="%s" stroke="#345" stroke-width="2"/>' % (X(loop(p, .022)[0]), col.get(p, '#bbb'))) for p in [*PIECES, *CHIPS] if p not in CHIPS or CHIPS[p][0] > 0]
    ink = {'berry': '#c03030', 'crown': '#3d7a34', 'seed': '#f0c060'}; [o.append('<polygon points="%s" fill="%s" fill-opacity=".75"/>' % (X(P), ink[t])) for t, i, P, _ in prints()]; o.append('<line x1="0" x2="9999" y1="%.1f" y2="%.1f" stroke="#000"/></svg>' % ((y1 - HT) * k, (y1 - HT) * k)); open(sys.argv[-1], 'w').write('\n'.join(o)); print('CHK map', {p: len(loop(p, .022)[0]) for p in PIECES})
