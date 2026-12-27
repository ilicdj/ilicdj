"""blender -b --factory-startup -P check17.py -- <old.glb> <new.glb>     Every mesh but `still` must be the very same as before: points, faces, masks, place, surface. In `still` every face but those of the frogs must be there again,
in its place, and nothing of a frog."""
import bpy, sys, os, numpy as np
from mathutils.kdtree import KDTree
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import parts17
def take(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(f)); out = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); t = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', t); u = [np.empty(len(me.loops) * 2, np.float32) for _ in me.uv_layers]; [l.data.foreach_get('uv', a) for l, a in zip(me.uv_layers, u)]; out[o.name] = (v, t, u, tuple(o.location), [m.name for m in me.materials])
    return out
def split(m):
    """The corners of every face of `still`: those of the frogs, and the rest, sorted so that their order in the file does not matter."""
    v = m[0].reshape(-1, 3); v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], -1); key = np.round(v * 4000).astype(np.int64); _, same = np.unique(key, axis=0, return_inverse=True); same = same.ravel(); t = same[m[1].reshape(-1, 3)]; n = same.max() + 1; p = np.arange(n)
    while True:                                                                              # which points hang together
        q = p.copy(); low = p[t].min(1); [np.minimum.at(q, t[:, i], low) for i in range(3)]; q = q[q]
        if np.array_equal(p, q): break
        p = q
    at = np.zeros((n, 3)); at[same] = v; x0, x1, y0, y1 = parts17.BOX; ids, part = np.unique(p, return_inverse=True); size = np.bincount(part.ravel()); lo, hi = np.full((len(ids), 3), 9e9), np.full((len(ids), 3), -9e9); np.minimum.at(lo, part, at); np.maximum.at(hi, part, at)
    ok = np.flatnonzero((size > 900) & (lo[:, 0] > x0) & (hi[:, 0] < x1) & (lo[:, 1] > y0) & (hi[:, 1] < y1)); mine = np.isin(part[t[:, 0]], ok); return v[m[1].reshape(-1, 3)].mean(1)[~mine], len(ok), int(mine.sum())
A, B = (take(f) for f in sys.argv[sys.argv.index('--') + 1:][:2]); same = lambda a, b: a[0].shape == b[0].shape and np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]) and len(a[2]) == len(b[2]) and all(map(np.array_equal, a[2], b[2])) and a[3:] == b[3:]
print('CHK identical: %d of %d' % (sum(n in B and same(A[n], B[n]) for n in A), len(A)), '| different:', [n for n in A if n not in B or not same(A[n], B[n])] or 'none', '| new:', [n for n in B if n not in A] or 'none')
def far(a, b): k = KDTree(len(b)); [k.insert(q, i) for i, q in enumerate(b.tolist())]; k.balance(); return np.array([k.find(q)[2] for q in a.tolist()])
a, b = split(A['still']), split(B['still']); gone, new = far(a[0], b[0]), far(b[0], a[0]); lost = a[0][gone > .002]; x0, x1, y0, y1 = parts17.BOX; inside = (lost[:, 0] > x0) & (lost[:, 0] < x1) & (lost[:, 1] > y0) & (lost[:, 1] < y1)
print('CHK still: %d faces now, all of them were there before, largest step %.5f wall units; new ones: %d' % (len(b[0]), new[new <= .002].max(), (new > .002).sum()), '| place and surface the same:', A['still'][3:] == B['still'][3:])
print('CHK frogs: %d body with %d faces and %d loose faces before, %d now. Gone elsewhere: %d' % (a[1], a[2], inside.sum(), b[1], (~inside).sum())); assert b[1] == 0 and inside.all() and (new <= .002).all()
