"""Version 7: where the changed scenes sit on the wall. x across (-15..15), y down from 0, scale, rotation. Everything else keeps the place it has in sculpt/v6/scripts/layout3.py."""
# The guitar has moved to the left edge. Its neck is cut 7.75 inches from the saddles, which lies at x = -15.9 and is never in view.
PLACE7 = {'guitar': (-13.72, -89.75, 1.20, 33), 'still': (.2, -104.6, 1.24, 0), 'git': (5.6, -61.2, 1.06, 0)}
# The old group `door` is gone from below the bench: bough, birds and leaves are not used any more. Only its plaque is, cut out of the original mesh with everything that is carved on it, and hung from the
# bough above the bench. at: middle of the plaque in the scene `still`. scale: against its old size. holes: where the cords come in, from the middle of the plaque, in its old size.
SIGN = dict(at=(-3.55, 1.02), scale=.78, centre=(-.60, -2.50), turn=-3.0, half=(2.70, 1.86), corners=((-2.10, 1.42), (2.10, 1.42)))
_k, _c, _s = SIGN['scale'] / PLACE7['still'][2], .99863, -.05234
SIGN['holes'] = [(SIGN['at'][0] + _k * (x * _c - y * _s), SIGN['at'][1] + _k * (x * _s + y * _c), .37) for x, y in SIGN['corners']]
HAT = (8, 10)                                                                           # regions of straw and ribbon: they share a mesh with the berries and stay where they are
# The one glass that is still whole is not sculpted again. The mesh of version 6 is scaled about a point of the bench, set against the wall and pressed flatter: it is there, but behind everything else.
GLASS = dict(scale=.58, flat=.60, old=(-5.05, -3.80), new=(-7.36, -3.24))               # that point before and after, in author units of the scene
PLANE = lambda y: .02 + (.90 - .02) / 1.28 * (-3.0 - y)                                 # the sloping top of the bench


def settle_glass(v):
    import numpy as np
    o, n = (np.array([*q, PLANE(q[1])]) for q in (GLASS['old'], GLASS['new'])); return (np.asarray(v) - o) * GLASS['scale'] * np.array([1, 1, GLASS['flat']]) + n


def _points(me): import numpy as np; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); return v.reshape(-1, 3).astype(float)
def _out(v): import numpy as np; return np.stack([v[:, 0], v[:, 2], -v[:, 1]], -1)       # Blender's x, y, z of a finished motif -> right, up, out of the wall
def _in(q): import numpy as np; return np.stack([q[:, 0], -q[:, 2], q[:, 1]], -1)


def drop(me, gone):
    """Takes points away, with their faces."""
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in gone.nonzero()[0].tolist()], context='VERTS'); bm.to_mesh(me); bm.free(); me.update()


def keep_one_glass(me, mask=None):
    """From the mesh of version 6 (full or light): the hat stays as it is, the first glass with its fruit moves to the back of the bench, the second glass and its old pieces go.
    mask: uv layer with the regions, or nothing if the whole mesh is glass."""
    import numpy as np, os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'v6', 'scripts')); from wall_lib import euler
    k = PLACE7['still'][2]; v = _points(me); q = _out(v) / k; parent = list(range(len(v)))
    def root(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    _, same = np.unique(np.round(v * 2000).astype(np.int64), axis=0, return_inverse=True); first = {}
    for i, s in enumerate(same.ravel().tolist()): parent[root(i)] = root(first.setdefault(s, i))
    e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e)
    for a, b in e.reshape(-1, 2).tolist(): parent[root(a)] = root(b)
    piece = np.unique([root(i) for i in range(len(v))], return_inverse=True)[1]; n = piece.max() + 1; mean = lambda f: np.bincount(piece, f, n) / np.bincount(piece, minlength=n)
    if mask is None: lo, hi = np.full(n, 9e9), np.full(n, -9e9); np.minimum.at(lo, piece, q[:, 0]); np.maximum.at(hi, piece, q[:, 0]); mine = ((lo + hi) / 2 < -4.0)[piece]; hat = np.zeros(len(v), bool)
    else:
        li, u = np.empty(len(me.loops), np.int32), np.empty(len(me.loops) * 2, np.float32); me.loops.foreach_get('vertex_index', li); mask.data.foreach_get('uv', u); ids = np.zeros(len(v), int); ids[li] = np.round(u[::2] * 16).astype(int); hat = np.isin(ids, HAT); off = []
        for x, y, z, rz in ((-5.05, -3.80, .62, 1.5), (-2.98, -4.18, 1.10, -4)): p = (q - [x, y, z]) @ np.linalg.inv(np.diag([1, 1, .46]) @ euler(14, 0, rz) * 1.24).T; off.append(mean(np.abs(np.hypot(p[:, 0], p[:, 2]) - 1.03 * (.965 + .035 * np.clip(p[:, 1] / 3.78, 0, 1)))))      # which glass is it printed on
        mine = (off[0] < off[1])[piece] & ~hat & ~np.isin(ids, (6, 7))
    q[mine] = settle_glass(q[mine]); me.vertices.foreach_set('co', (_in(q) * k).astype(np.float32).ravel()); me.update(); drop(me, ~(mine | hat)); return int(hat.sum()), int(mine.sum()), len(v)


def cut_sign(me):
    """The plaque alone, out of the old group, around its own middle and in its new size. Returns where it hangs on the wall."""
    import numpy as np, math
    q = _out(_points(me)); c, s = math.cos(math.radians(-SIGN['turn'])), math.sin(math.radians(-SIGN['turn'])); x, y = q[:, 0] - SIGN['centre'][0], q[:, 1] - SIGN['centre'][1]; u, w = x * c - y * s, x * s + y * c; out = (np.abs(u) > SIGN['half'][0]) | (np.abs(w) > SIGN['half'][1])
    q = np.stack([x, y, q[:, 2]], -1) * SIGN['scale']; me.vertices.foreach_set('co', _in(q).astype(np.float32).ravel()); me.update(); drop(me, out); X, Y, k, _ = PLACE7['still']; return (X + k * SIGN['at'][0], 0, Y + k * SIGN['at'][1])


# Long strokes of the trowel ran round the body of the guitar and round the old 707 group. Both are gone, so the wall must not remember their outlines: left, right, foot, top in wall units.
FORGOTTEN = ((-14.6, 4.6, -96.4, -81.9), (-12.8, 7.0, -124.6, -112.7))


def forget(walls):
    """Evens out the bare wall in those places. walls: all its panels. What a point becomes depends on its place alone, so panels still meet exactly."""
    import numpy as np
    V = [np.array([tuple(v.co + o.location) for v in o.data.vertices]) for o in walls]; P = np.vstack(V); h = .10; nx, ny = 301, 1263; ix, iy = np.clip(np.round((P[:, 0] + 15) / h).astype(int), 0, nx - 1), np.clip(np.round(-P[:, 2] / h).astype(int), 0, ny - 1); H, W = np.zeros((nx, ny)), np.zeros((nx, ny)); np.add.at(H, (ix, iy), -P[:, 1]); np.add.at(W, (ix, iy), 1.)
    def soft(a, r):
        for ax in (0, 1):
            for _ in range(3): q = np.cumsum(np.concatenate([np.repeat(np.take(a, [0], ax), r + 1, ax), a, np.repeat(np.take(a, [-1], ax), r, ax)], ax), ax); n = a.shape[ax]; a = (np.take(q, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(q, range(n), ax)) / (2 * r + 1)
        return a
    F = soft(H, 9) / np.maximum(soft(W, 9), 1e-6); step = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t / 1.1, 0, 1)); moved = 0
    for o, v in zip(walls, V):
        x, z = v[:, 0], v[:, 2]; m = np.zeros(len(v))
        for a, b, c, d in FORGOTTEN: m = np.maximum(m, step(x - a if a > -14.7 else 9 + 0 * x) * step(b - x) * step(z - c) * step(d - z))
        i, j = np.clip((x + 15) / h, 0, nx - 1.001), np.clip(-z / h, 0, ny - 1.001); a, b = i.astype(int), j.astype(int); p, q = i - a, j - b; f = F[a, b] * (1 - p) * (1 - q) + F[a + 1, b] * p * (1 - q) + F[a, b + 1] * (1 - p) * q + F[a + 1, b + 1] * p * q; y = -(-v[:, 1] * (1 - m) + f * m) - o.location.y; moved += int((m > .5).sum()); c = np.empty(len(v) * 3, np.float32); o.data.vertices.foreach_get('co', c); c[1::3] = np.where(m > 0, y, c[1::3]); o.data.vertices.foreach_set('co', c); o.data.update()
    return moved
