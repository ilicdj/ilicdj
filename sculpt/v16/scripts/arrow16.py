"""The beetle arrow as a low relief: heights over the traced lines of outline16.py, and which clay carries which colour. All lengths of the drawing are its pixels, all heights are wall units.
PLACE is the middle of the arrow on the wall, WIDTH how wide the whole of it is there."""
import math, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import outline16 as o
from outline16 import through
PLACE, WIDTH = (-4.39, -107.16), 2.64
LO, HI = o.SILHOUETTE.min(0), o.SILHOUETTE.max(0); K = WIDTH / (HI[0] - LO[0]); MID = (LO + HI) / 2
# how far things stand off the plaster. Nothing reaches as far as the frogs
EDGE, FIELD, RIDGE, SIDE = .058, .092, .118, .030                                        # cutting edge, golden field, the border between steel and gold, foot of the inner sides
sstep = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)


class Sheet:
    """A grid over the drawing."""
    def __init__(s, step): m = 5; s.step = step; s.x, s.y = np.meshgrid(np.arange(LO[0] - m, HI[0] + m, step), np.arange(LO[1] - m, HI[1] + m, step), indexing='ij')

    def _box(s, P, r): a, b = P.min(0) - r, P.max(0) + r; i = np.clip(((a - [s.x[0, 0], s.y[0, 0]]) / s.step).astype(int), 0, None); j = ((b - [s.x[0, 0], s.y[0, 0]]) / s.step).astype(int) + 2; return slice(i[0], j[0]), slice(i[1], j[1])

    def line(s, P, r=0., reach=14.):
        """Distance to a line minus its radius (one number per point), and how far along it one is, 0…1. Far away: 99."""
        P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), len(P)); d, q, w = np.full(s.x.shape, 99.), np.zeros(s.x.shape), np.ones(s.x.shape); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        for i in range(len(P) - 1):                                                     # only the neighbourhood of every piece
            e = P[i + 1] - P[i]; b = s._box(P[i:i + 2], reach + max(r[i], r[i + 1])); x, y, D = s.x[b], s.y[b], d[b]; t = np.clip(((x - P[i, 0]) * e[0] + (y - P[i, 1]) * e[1]) / (e @ e + 1e-12), 0, 1); rr = r[i] + (r[i + 1] - r[i]) * t; k = np.hypot(x - P[i, 0] - t * e[0], y - P[i, 1] - t * e[1]) - rr; m = k < D; D[m] = k[m]; q[b][m] = ((l[i] + t * (l[i + 1] - l[i])) / l[-1])[m]; w[b][m] = rr[m]
        return d, q, w

    def area(s, P, reach=45.):
        """Signed distance to an outline, negative inside."""
        d = s.line(np.vstack([P, P[:1]]), 0., reach)[0]; b = s._box(P, 1); x, y = s.x[b], s.y[b]; on = np.zeros(x.shape, bool)
        for (ax, ay), (bx, by) in zip(P, np.roll(P, -1, 0)): c = (ay > y) != (by > y); on ^= c & (x < (bx - ax) * (y - ay) / (by - ay + 1e-15) + ax)
        i = np.zeros(d.shape, bool); i[b] = on; return np.where(i, -np.abs(d), np.abs(d))


def limb(s, P, r, z, dz=1., n=10):
    """A round form along P with radii r (pixels) whose middle lies at height z. Returns distance and height."""
    C = through(np.c_[np.asarray(P, float), np.broadcast_to(np.asarray(r, float), len(P))], n); d, q, R = s.line(C[:, :2], C[:, 2]); z = np.interp(q, np.linspace(0, 1, len(np.atleast_1d(z))), np.atleast_1d(z)); t = np.clip(1 + d / np.maximum(R, .4), 0, 1); return d, np.where(d < 0, z + dz * R * K * np.sqrt(1 - t * t), -9.), q


def dome(s, P, base, high, round_):
    """A cushion over an outline: rises within round_ pixels from its edge."""
    d = s.area(P, 30); t = np.clip(-d / round_, 0, 1); return d, np.where(d < 0, base + high * np.sqrt(1 - (1 - t) ** 2), -9.)


def cuts(s, lines, w): return np.minimum.reduce([s.line(through(q, 8), 0., 8)[0] for q in lines]) / w


def neck(s):
    """Three flat facets that rise from the edges of the neck to its ridges, 0…1. The upper edge has no slope: there the side falls away at once."""
    r1, q1, _ = s.line(o.RIDGE_LONG, 0., 95.); r2, q2, _ = s.line(o.RIDGE_SHORT, 0., 95.); near = r1 < r2; r = np.where(near, r1, r2); top = np.where(near, np.interp(q1, [0, .45, 1], [1., .74, .30]), np.interp(q2, [0, .9, 1], [1., .72, .60])); e = np.minimum.reduce([s.line(q, 0., 95.)[0] for q in o.NECK_EDGES]); z = .10 + (top - .10) * np.clip(e / (e + r + 1e-6), 0, 1) ** .9
    for ax in (0, 1, 0, 1): n = max(1, round(1.5 / s.step)); z = sum(np.roll(z, k, ax) for k in range(-n, n + 1)) / (2 * n + 1)                            # the finger has gone over the ridges once
    return z


def sculpt(step=.75):
    """Heights over the plaster, the distance to the outside (negative inside), and the clays: name -> distance, later ones lie on earlier ones."""
    s = Sheet(step); sil = s.area(o.SILHOUETTE); face = s.area(o.FACE); steel = np.minimum(*(s.area(q) for q in o.STEEL)); steel = steel - 1.2 * (face > 0); rng = np.random.default_rng(16); clay = {}
    out, line = np.minimum(s.line(through(o.EDGE_UP), 0., 45.)[0], s.line(through(o.EDGE_LOW), 0., 45.)[0]), np.minimum(s.line(through(o.BEVEL_UP), 0., 45.)[0], s.line(through(o.BEVEL_LOW), 0., 45.)[0])
    # steel rises from the cutting edge to the border. Its two halves meet in a crease at the point
    t = out / (out + line + 1e-6); h = np.where(steel < 0, EDGE + (RIDGE - EDGE) * t ** .85, 0.)
    # what one sees of the thickness of the blade: its inner sides
    z = neck(s) * (s.area(o.NECK_AREA) < 0); up, q, _ = s.line(o.NECK_TOP, 0., 20.); rim = FIELD + .100 * np.where(up < 20, np.interp(q, [0, .3, .55, 1], [.45, 1., .85, .72]), 0) * (s.y < 121)
    e = -sil / (-sil + np.maximum(face, 0) + 1e-6); h = np.where((steel >= 0) & (face >= 0), SIDE + (rim - SIDE) * np.clip(e, 0, 1) ** .8, h)
    # the golden field lies a little lower than its border
    gold = (face < 0) & (steel >= 0); h = np.where(gold, FIELD + (RIDGE - FIELD) * np.exp(-(line / 2.6) ** 2) + .100 * z, h)
    clay['side'] = sil; clay['gold'] = np.where(gold, -1., 1.); clay['steel'] = steel
    # the steel has seen use: a few scratches across the bevel, which stays whole
    for P in ([(161, 344), (166, 354)], [(372, 314), (379, 326)], [(426, 277), (435, 280.5)]): h = h - .0035 * np.exp(-(s.line(through(P, 4), 0.)[0] / 1.) ** 2) * (steel < 0)
    # the ornament: shallow channels with round ends
    vine = np.full(s.x.shape, 99.)
    for L, w in ((o.VINE_BIG, 3.1), (o.VINE_FINE, 2.6)):
        for q in L: vine = np.minimum(vine, s.line(through(q, 8) if len(q) < 30 else q, w)[0])
    h = h - np.where(gold, .021 * sstep(.9, -1.5, vine), 0) + np.where(gold, .004 * np.exp(-((vine - 1.8) / 1.2) ** 2), 0); clay['vine'] = np.where(gold, vine, 99.)
    # the beetle. Legs first, body over them
    beetle = np.full(s.x.shape, 99.)
    def lay(f, k=.006, groove=.010):
        nonlocal h, beetle; d, z = f[:2]; h = h - groove * np.exp(-(np.clip(d, 0, None) / 2.) ** 2) * (d > -1) * gold; h = np.where(z > -1, smax(z, h, k), h); beetle = np.minimum(beetle, d)
    for P, r in o.LEGS: lay(limb(s, P, np.maximum(np.asarray(r) * 1.08, 1.9), FIELD + .012, 1.55))
    lay(limb(s, *o.SNOUT, (.150, .118, .098), 1.15))
    lay(dome(s, o.FAR, .118, .060, 11), .004); lay(limb(s, *o.RIM, (.128, .130, .134, .140), .95), .004); d, z = dome(s, o.NEAR, .126, .110, 21); lay((d, z), .003, 0.)
    lay(dome(s, o.HORN, .135, .050, 10), .003, 0.); lay(limb(s, *o.SPINE, (.128, .186, .200, .200, .185, .150), 1.1), .004, 0.); lay(dome(s, o.HEAD, .118, .068, 14), .006)
    body = np.minimum.reduce([s.area(q, 30) for q in (o.FAR, o.NEAR, o.HORN)]); spine = limb(s, *o.SPINE, .1)[0]; seg = np.minimum(np.where(s.area(o.NEAR, 30) < .5, cuts(s, o.NEAR_CUTS, 1.35), 9), np.minimum(np.where(s.area(o.FAR, 30) < .5, cuts(s, o.FAR_CUTS, 1.15), 9), np.where(s.area(o.HORN, 30) < .5, cuts(s, o.HORN_CUTS, 1.15), 9))); h -= .019 * np.exp(-seg ** 2) * (spine > .3) * (body < 0)
    h -= .006 * np.exp(-(s.area(o.NEAR, 30) / 1.3) ** 2) + .008 * np.exp(-(s.area(o.HORN, 30) / 1.1) ** 2) * (spine > 0)                                   # a drawn line round the wing cases
    a = math.radians(-8); gx, gy = s.x - 182.3, s.y - 251.; u, w = gx * math.cos(a) + gy * math.sin(a), -gx * math.sin(a) + gy * math.cos(a); q = np.hypot(u / (12.9 - .10 * w), w / 16.2); g = (q - 1) * 13; z = np.where(q < 1, .150 + .092 * np.sqrt(np.clip(1 - q * q, 0, 1)), -9.); h = h - .016 * np.exp(-(g / 1.5) ** 2) * (g > -1.5); h = np.where(g < -.4, np.maximum(z, h - .03), h); clay['beetle'] = np.minimum(beetle, s.area(o.NEAR, 30) - 3); clay['seam'] = np.where((spine > .3) & (body < 0), seg - .75, 9.); clay['gem'] = g
    # shaft: half round, with the grain of the wood along it. Then the two rings over its end
    (ax, ay), (bx, by) = o.AXIS; L = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L; u, v = (s.x - ax) * ux + (s.y - ay) * uy, -(s.x - ax) * uy + (s.y - ay) * ux; sh = s.area(o.SHAFT, 30); half = 16.2; wood = np.where(sh < 0, .050 + .108 * np.sqrt(np.clip(1 - (v / half) ** 2, .02, 1)), -9.)
    grain = sum(a * np.sin(v * f + 1.7 * np.sin(u * .028 * (1 + i % 3) + i) + i * 2.1) for i, (a, f) in enumerate(((.0028, 1.05), (.0022, 1.9), (.0014, 2.9)))); crack = s.line(through([(484, 88), (502, 82.5), (520, 73)], 8), [1.6] * 16 + [.5])[0]; wood = wood + np.where(sh < 0, grain - .014 * sstep(.8, -.8, crack) - .010 * np.exp(-(np.hypot(s.x - 570, s.y - 45) / 2.) ** 2), 0)
    end = s.area(o.END_GRAIN, 30); wood = np.where(end < 0, wood - .020 * sstep(0, -3, end), wood); h = np.where(wood > -1, np.maximum(wood, h * (sh >= 0)), h); clay['wood'] = sh; clay['end'] = end
    area = s.area(o.COLLAR_AREA, 30); ring = np.where(area < 0, .105 + .030 * np.sqrt(np.clip(-area / 9, 0, 1)), -9.)
    for P, r in o.COLLAR: d, z, _ = limb(s, P, r, .088, 2.35); ring = np.where(area < 0, np.maximum(ring, z), ring)
    crease = s.line(through([(455, 82), (468, 93), (475, 108), (475, 126)], 8), 0.)[0]; ring = ring - .018 * np.exp(-(crease / 1.7) ** 2); h = np.where(area < 0, np.maximum(ring, .06 + .05 * np.clip(-area / 6, 0, 1)), h); clay['collar'] = area
    # a hand made it: nothing is quite level
    q = rng.standard_normal((64, 64)); gx, gy = np.meshgrid(np.linspace(0, 40, h.shape[0]), np.linspace(0, 26, h.shape[1]), indexing='ij'); i, j = gx.astype(int), gy.astype(int); f = lambda t: t * t * (3 - 2 * t); a, b = f(gx - i), f(gy - j); h = h + .0016 * ((q[i, j] * (1 - a) + q[i + 1, j] * a) * (1 - b) + (q[i, j + 1] * (1 - a) + q[i + 1, j + 1] * a) * b)
    edge = np.clip(-sil / 1.6, 0, 1); h = np.where(sil < 0, h - .012 * (1 - edge) ** 2, 0); return s, np.maximum(h, .012), sil, clay                            # outer edges are worn round


def to_wall(x, y): return (np.asarray(x) - MID[0]) * K, -(np.asarray(y) - MID[1]) * K    # around PLACE


# muted: the site takes some more colour and light away again, see `aged` in wall.config.ts
INK = {'side': 'a27a34', 'gold': 'cfa14a', 'steel': 'c9ccc8', 'vine': '5f7430', 'beetle': 'b67a2e', 'seam': '7d4f1d', 'gem': '94202a', 'wood': '9a6a44', 'end': 'c4a274', 'collar': 'c0933c'}


def ground(bands):
    """The plaster under the arrow, evened out. bands: folder with band_08.npz and band_09.npz."""
    z = np.concatenate([np.load(os.path.join(bands, 'band_%02d.npz' % b))['z'] for b in (8, 9)]).astype(float); P = 64; n = 14; X0, Y0 = PLACE[0] - 2.2, -PLACE[1] - 1.6; c, r = int((X0 + 15) * P), int((Y0 - 96) * P); q = z[r:r + int(3.2 * P), c:c + int(4.4 * P)]
    for ax in (0, 1):
        for _ in range(3): a = np.cumsum(np.concatenate([np.repeat(np.take(q, [0], ax), n + 1, ax), q, np.repeat(np.take(q, [-1], ax), n, ax)], ax), ax); m = q.shape[ax]; q = (np.take(a, range(2 * n + 1, 2 * n + 1 + m), ax) - np.take(a, range(m), ax)) / (2 * n + 1)
    def at(x, y): i, j = np.clip((-(y + PLACE[1]) - Y0) * P, 0, q.shape[0] - 1.01), np.clip((x + PLACE[0] - X0) * P, 0, q.shape[1] - 1.01); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b; return (q[a, b] * (1 - v) + q[a, b + 1] * v) * (1 - u) + (q[a + 1, b] * (1 - v) + q[a + 1, b + 1] * v) * u
    return at


def mesh(bands, step=.75, sink=.06):
    """A closed front with sides that go into the plaster: points (right, up, out of the wall) around PLACE, and triangles."""
    s, h, sil, _ = sculpt(step); n, m = h.shape; i = np.arange(n * m).reshape(n, m); a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); f = sil.ravel(); T = np.vstack([np.stack([a, c, b], -1), np.stack([a, d, c], -1)]); X, Y = to_wall(s.x.ravel(), s.y.ravel()); P = np.stack([X, Y, h.ravel()], -1)
    k = (f[T] < 0).sum(1); keep, cut = T[k == 3], T[(k == 1) | (k == 2)]; e = {}; new, out = [], []                                                        # cut exactly along the outside
    def mid(p, q):
        g = (min(p, q), max(p, q))
        if g not in e: t = f[p] / (f[p] - f[q]); e[g] = len(P) + len(new); w = P[p] + (P[q] - P[p]) * t; w[2] = P[p if f[p] < 0 else q][2]; new.append(w)
        return e[g]
    for t in cut.tolist():
        ins = [f[q] < 0 for q in t]; one = sum(ins) == 1; j = ins.index(one); p, q, r = t[j], t[(j + 1) % 3], t[(j + 2) % 3]; u, v = mid(p, q), mid(p, r); out += [(p, u, v)] if one else [(u, q, r), (u, r, v)]
    P = np.vstack([P, np.array(new)]); T = np.vstack([keep, np.array(out)]); u, T = np.unique(T, return_inverse=True); P = P[u]; T = T.reshape(-1, 3); g = ground(bands); P[:, 2] += g(P[:, 0], P[:, 1])
    E = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); key = np.sort(E, 1); _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True); B = E[cnt[inv.ravel()] == 1]; r = np.unique(B); low = P[r].copy(); low[:, 2] = g(low[:, 0], low[:, 1]) - sink; where = np.full(len(P), -1); where[r] = np.arange(len(r)) + len(P)
    S = np.vstack([np.stack([B[:, 1], B[:, 0], where[B[:, 0]]], -1), np.stack([B[:, 1], where[B[:, 0]], where[B[:, 1]]], -1)]); return np.vstack([P, low]), np.vstack([T, S])


def frame(s, per_unit, margin):
    """Reads a sheet as a picture from the front, `per_unit` pixels to the wall unit with four samples each. Returns the reader, and where the picture lies on the wall: left, top downwards, width, height."""
    x, y = to_wall(s.x[:, 0], s.y[0]); W, H = (math.ceil(q * 32) / 32 for q in (WIDTH + 2 * margin, (HI[1] - LO[1]) * K + 2 * margin)); w, r = int(round(W * per_unit)), int(round(H * per_unit)); px, py = (np.arange(w * 2) + .5) / (2 * per_unit) - W / 2, H / 2 - (np.arange(r * 2) + .5) / (2 * per_unit); i, j = np.round((px - x[0]) / (x[1] - x[0])).astype(int), np.round((py - y[0]) / (y[1] - y[0])).astype(int); oi, oj = (i < 0) | (i >= len(x)), (j < 0) | (j >= len(y)); i, j = np.clip(i, 0, len(x) - 1), np.clip(j, 0, len(y) - 1)
    def read(a, empty=0.): q = a[i][:, j].T.astype(float); q[:, oi] = empty; q[oj] = empty; return q.reshape(r, 2, w, 2).mean((1, 3))
    return read, (PLACE[0] - W / 2, -PLACE[1] - H / 2, w / per_unit, r / per_unit)


def picture(per_unit=96, margin=.10):
    """The colours, rows from the top, RGBA 0…1."""
    step = 1 / (per_unit * 2 * K); s, h, sil, clay = sculpt(step); C = np.zeros((*h.shape, 3)); A = np.clip(.5 - sil / step / 2, 0, 1); soft = lambda d: np.clip(.5 - d / step / 1.6, 0, 1); rgb = lambda k: np.array([int(INK[k][i:i + 2], 16) / 255 for i in (0, 2, 4)]); C[:] = rgb('side')
    for k, d in clay.items():
        if k != 'side': w = soft(d)[..., None]; C = C * (1 - w) + rgb(k) * w
    read, at = frame(s, per_unit, margin); return np.dstack([*(read(C[..., i], rgb('side')[i]) for i in range(3)), read(A)]), at


def slopes(per_unit=160, margin=.10):
    """The same relief as slopes, stored like fresco_form_2 (see pack() in craft.py): R right, G up. The light from the sky comes from there."""
    s, h, sil, _ = sculpt(1 / (per_unit * 2 * K)); u = s.step * K; gx, gy = np.gradient(h, u); gy = -gy; l = np.sqrt(gx * gx + gy * gy + 1); inside = sil < -1.2 * s.step; pack = lambda n: .5 + .5 * np.sign(n) * np.sqrt(np.abs(n)); read, at = frame(s, per_unit, margin); n = [read(np.where(inside, -g / l, 0)) for g in (gx, gy)]; return np.dstack([pack(n[0]), pack(n[1]), np.ones_like(n[0]), np.ones_like(n[0])]), at
