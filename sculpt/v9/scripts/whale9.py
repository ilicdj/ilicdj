"""The whale with its nine containers, after the picture the user supplied: 440 x 311 pixels, y down. Outline, eye, smile and boxes are measured in it.
Its shape is a height above the wall for every place inside the outline. That becomes a closed body, so edges are round and not cut."""
import math
import numpy as np
from frogs7 import Body, curve, step

MID, FOOT, WIDE = (231., 155.), 304., 417.5                                             # middle of the picture; lowest point and width of the animal in it
JOINTS = [  # the outline, piece by piece; corners stay where two pieces meet
    [(314, 148), (37, 148)],
    [(37, 148), (28, 151.5), (23.2, 159), (22.6, 172), (24.5, 192), (29, 216), (36.5, 240), (46, 259), (57, 272), (73, 284.5), (93, 294), (119, 300.5), (150, 304), (185, 304), (215, 301), (246, 293.5), (275, 282), (300, 267), (322, 248), (342, 224), (358, 198), (368, 178), (375, 163)],
    [(375, 163), (388, 162.6), (401, 160), (414, 154), (425, 145), (433, 134), (439, 122)],
    [(439, 122), (430, 117), (418, 113), (403, 111), (392, 111.6), (384, 113.4)],
    [(384, 113.4), (382, 104), (377, 93), (369, 81), (359, 71.5), (348, 64)],
    [(348, 64), (341, 75), (335, 90), (332, 105), (332.4, 118), (335.5, 130), (341, 141)],
    [(341, 141), (334, 144.4), (325, 146.8), (314, 148)]]
COLUMNS, ROWS = (51., 104.6, 156.2, 207.4, 258.8, 313.), (148., 101., 54., 6.8)          # borders between the boxes
STACK = [(c, 0) for c in range(5)] + [(c, 1) for c in (1, 2, 3)] + [(3, 2)]              # nine: five, three centred above them, one on the right of those


def seg(X, Y, P):
    """Distance to a line of points, and how far along it."""
    d = np.full(X.shape, 1e9, np.float32); P = np.asarray(P, float)
    for a, b in zip(P[:-1], P[1:]): v = b - a; t = np.clip(((X - a[0]) * v[0] + (Y - a[1]) * v[1]) / (v @ v + 1e-12), 0, 1); d = np.minimum(d, np.hypot(X - a[0] - t * v[0], Y - a[1] - t * v[1]))
    return d


def inside(X, Y, P):
    on = np.zeros(X.shape, bool)
    for (ax, ay), (bx, by) in zip(P, np.roll(P, -1, 0)): on ^= ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / (by - ay + 1e-12) + ax)
    return on


dome = lambda t: np.sqrt(np.clip(1 - (1 - np.clip(t, 0, 1)) ** 2, 0, 1))                  # rises steeply at an edge and runs out level


def calm(H, on, r):
    """Evens out a surface inside its outline, without letting the outside in."""
    r = max(1, int(round(r / 1.8))); a, w = np.where(on, H, 0).astype(np.float64), on.astype(np.float64)
    def run(q, ax): q = np.cumsum(np.concatenate([np.zeros_like(np.take(q, range(r + 1), ax)), q, np.zeros_like(np.take(q, range(r), ax))], ax), ax); n = q.shape[ax] - 2 * r - 1; return np.take(q, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(q, range(n), ax)
    for _ in range(3): a, w = run(run(a, 0), 1), run(run(w, 0), 1)
    m = a / np.maximum(w, 1e-9); return np.where(on, m, H)


def whale(width=6.7, h=.0125):
    """Units of the scene, middle of the picture at 0."""
    k = width / WIDE; to = lambda P: (np.asarray(P, float) - MID) * [k, -k]; S = [to(curve(p, 10) if len(p) > 2 else p) for p in JOINTS]; whole = np.vstack([s[:-1] for s in S])
    B = Body(h, (to((14, 0))[0], to((0, 312))[1], -.06), (to((447, 0))[0], to((0, -2))[1], 1.12)); X, Y = np.meshgrid(B.ax[0], B.ax[1], indexing='ij')
    d = seg(X, Y, np.vstack([whole, whole[:1]])); on = inside(X, Y, whole); d2 = np.where(on, -d, d)
    # ---------------------------------------------------------- the animal: broad and round below, a level deck above
    side = seg(X, Y, np.vstack(S[1:6])); deck = seg(X, Y, np.vstack([S[6], S[0]])); H = .15 + .80 * dome(side / 1.75) ** .9 * (.62 + .38 * dome(deck / .34))
    H = calm(H, on, .15 / h)                                                                # no ridge where the round of the belly meets the deck
    U, V = X / k + MID[0], MID[1] - Y / k                         # back to pixels of the picture
    tail = step(318, 352, U) * step(196, 160, V); H = H + tail * (.10 + .10 * step(150, 96, V) + .09 * step(385, 430, U))                                               # the tail turns up, and its flukes come forward
    H = H - .085 * np.exp(-(seg(U, V, [(384, 113), (373, 128), (362, 141)]) / 3.4) ** 2) * on                                                                             # what parts the flukes
    for a, b in (((364, 142), (349, 76)), ((372, 146), (427, 124))): H = H - .030 * np.exp(-(seg(U, V, [a, b]) / 5.0) ** 2) * on                                       # each is a little hollow along its middle
    # the pale chin of the picture lies lower than the cheek, and the smile is cut in above it
    lip = curve([(55, 263), (70, 264.6), (88, 263), (110, 257.5), (131, 249.5)], 12); chin = np.vstack([lip, curve([(131, 249.5), (143, 266), (162, 283), (189, 298)], 12), [(189, 312), (30, 312), (40, 262)]]); m = inside(U, V, chin); e = seg(U, V, np.vstack([chin, chin[:1]])); H = H - .095 * step(0, 5.5, e) * m
    H = H - .125 * np.exp(-(seg(U, V, lip) / 3.7) ** 2) + .026 * np.exp(-((seg(U, V, lip) - 8.5) / 4.) ** 2) * ~m * on * step(130, 104, U)
    # a small eye set into the cheek: a sharp rim, a ball, a deep pupil and one light in it
    q = np.hypot(U - 156.5, V - 224.8); level = float(H[np.unravel_index(q.argmin(), q.shape)]); ball = level - .070 + .075 * np.sqrt(np.clip(1 - (q / 15.) ** 2, 0, 1)); H = np.where(q < 14, np.minimum(ball, H), H) - .055 * np.exp(-((q - 14.) / 1.8) ** 2) + .022 * np.exp(-((q - 18.5) / 3.) ** 2)
    H = H - .260 * step(10.2, 7.6, q); g = np.hypot(U - 161., V - 219.4); H = np.where(g < 4.4, np.maximum(H, level - .050 + .040 * np.sqrt(np.clip(1 - (g / 4.4) ** 2, 0, 1))), H)
    H = np.where(on, H, 0)
    # ---------------------------------------------------------- the cargo
    rng = np.random.default_rng(90); cargo = np.zeros_like(H); out = d2.copy(); r = 5.2; gap = 1.55
    for c, l in STACK:
        x0, x1, y1, y0 = COLUMNS[c] + gap, COLUMNS[c + 1] - gap, ROWS[l] - (gap if l else -1.6), ROWS[l + 1] + gap; cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2; a = math.radians(rng.uniform(-.9, .9)); u, v = (U - cx) * math.cos(a) + (V - cy) * math.sin(a), -(U - cx) * math.sin(a) + (V - cy) * math.cos(a)
        rect = lambda hx, hy, r: np.hypot(np.maximum(np.abs(u) - hx + r, 0), np.maximum(np.abs(v) - hy + r, 0)) + np.minimum(np.maximum(np.abs(u) - hx + r, np.abs(v) - hy + r), 0) - r
        e = rect(hx, hy, r); top = .72 - .035 * l + rng.uniform(-.022, .022) + .0008 * u * rng.uniform(-1, 1); z = top - .070 * (1 - dome(-e / 4.2)); z = z - .046 * step(0, 2.2, -rect(hx - 5.0, hy - 5.0, 3.2))                    # soft corners, a raised rim, a shallow panel
        for o in (-11.8, 0, 11.8): b = np.hypot(np.maximum(np.abs(u - o) - .7, 0), np.maximum(np.abs(v) - 9.4, 0)); z = z - .115 * step(2.5, 1.0, b)                         # three upright ribs, cut in
        cargo = np.where(e < 0, np.maximum(cargo, z), cargo); out = np.minimum(out, e * k)
    H = np.where((cargo > 0) & (V < 149.6), np.maximum(cargo, H), H)
    back = np.zeros(on.shape, bool)
    for x0, x1, y0, y1 in ((55, 309, 105, 149.4), (108.6, 254.8, 58, 110), (211.4, 254.8, 11, 60)): back |= (U > x0) & (U < x1) & (V > y0) & (V < y1)
    back &= cargo == 0; H = np.where(back, np.maximum(H, .30), H); out = np.where(back, np.minimum(out, -.03), out)      # the seams have a floor, so that no wall shows between the boxes
    gx, gy = np.gradient(H, h); l = np.sqrt(1 + np.minimum(gx ** 2 + gy ** 2, 16)); z = B.ax[2][None, None]; B.d = np.maximum(out[..., None], (z - H[..., None]) / l[..., None]).astype(np.float32); B.d = np.maximum(B.d, -.045 - z)
    for a in range(3): B.d = (np.roll(B.d, 1, a) + 2.4 * B.d + np.roll(B.d, -1, a)) / 4.4                                                                                 # takes the sharpness of the drawing away
    return B


def relief(M, x, y, width=6.7, turn=-2.5, h=.0125, most=21000):
    """(x, y): middle of the picture in the scene. turn: nose slightly up, towards the one who looks down at it."""
    from wall_lib import noise
    v, q = whale(width, h).mesh(); tri = v[q]; f = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n = np.zeros_like(v); [np.add.at(n, q[:, i], f) for i in range(4)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    box = step(.0, .10, v[:, 1] - .10)[:, None]; v = v + n * ((.0085 * noise(v * 1.7, 1.) + .0050 * noise(v * 4.6 + 4, 1.) + .0014 * noise(v * [5., 14., 9.] + 7, 1.))[:, None] * (1 - .45 * box))                                   # the same hand as on the other animals, a little calmer on the boxes
    q = q[(v[q][..., 2] > -.02).any(1)]; use = np.unique(q); new = np.full(len(v), -1); new[use] = np.arange(len(use)); v, q = v[use], new[q]; a = math.radians(turn); c, s = math.cos(a), math.sin(a)
    M.apart = getattr(M, 'apart', []) + [(np.stack([x + v[:, 0] * c - v[:, 1] * s, y + v[:, 0] * s + v[:, 1] * c, v[:, 2]], -1), q, most)]
