"""blender -b --factory-startup -P check14.py -- <old.glb> <new.glb>     Every mesh but the glass must have the very same points, faces, masks, place and surface as before. The hat shares its mesh with
the fruit, so its box, and with it the last digit of its points, changes in the file: there the largest step is printed. Also looks for loose print: every point of fruit, seed and leaf must lie on the glass."""
import bpy, sys, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
def take(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(f)); out = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); t = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', t); u = [np.empty(len(me.loops) * 2, np.float32) for _ in me.uv_layers]; [l.data.foreach_get('uv', a) for l, a in zip(me.uv_layers, u)]; out[o.name] = (v, t, u, tuple(o.location), [m.name for m in me.materials])
    return out
A, B = (take(f) for f in sys.argv[sys.argv.index('--') + 1:][:2]); same = lambda a, b: a[0].shape == b[0].shape and np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]) and len(a[2]) == len(b[2]) and all(map(np.array_equal, a[2], b[2])) and a[3:] == b[3:]
print('CHK identical: %d of %d' % (sum(n in B and same(A[n], B[n]) for n in A), len(A)), '| different:', [n for n in A if n not in B or not same(A[n], B[n])] or 'none', '| new:', [n for n in B if n not in A] or 'none')
def step(a, b):
    k = KDTree(len(b)); [k.insert(Vector(q), i) for i, q in enumerate(b)]; k.balance(); return max(k.find(Vector(q))[2] for q in a)
def part(m, ids): v, t, u = m[0].reshape(-1, 3), m[1], m[2][0].reshape(-1, 2); r = np.zeros(len(v), int); r[t] = np.round(u[:, 0] * 16).astype(int); return v[np.isin(r, ids)], r, t.reshape(-1, 3)
a, r0, t0 = part(A['still_accents'], (8, 10)); b, r1, t1 = part(B['still_accents'], (8, 10)); print('CHK hat: %d and %d points, %d and %d faces' % (len(a), len(b), np.isin(r0[t0[:, 0]], (8, 10)).sum(), np.isin(r1[t1[:, 0]], (8, 10)).sum()), 'largest step %.5f wall units' % max(step(a, b), step(b, a)), '| regions before', np.unique(r0).tolist(), 'now', np.unique(r1).tolist())
g = B['still_glass']; gv = g[0].reshape(-1, 3); tree = BVHTree.FromPolygons([tuple(q) for q in gv], g[1].reshape(-1, 3).tolist()); pv = B['still_accents'][0].reshape(-1, 3); m = np.isin(r1, (2, 6, 7)); far = np.array([tree.find_nearest(Vector(q))[3] for q in pv[m]]); print('CHK print: %d points, furthest from the glass %.4f wall units, x %.2f..%.2f, height %.2f..%.2f' % (m.sum(), far.max(), pv[m][:, 0].min() + .2, pv[m][:, 0].max() + .2, pv[m][:, 2].min() - 104.6, pv[m][:, 2].max() - 104.6))
print('CHK glass: x %.2f..%.2f, height %.2f..%.2f, %d faces' % (gv[:, 0].min() + .2, gv[:, 0].max() + .2, gv[:, 2].min() - 104.6, gv[:, 2].max() - 104.6, len(g[1]) // 3))
