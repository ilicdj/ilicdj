"""blender -b --factory-startup -P check_scope7.py -- <version 7 master.blend> <version 8 master.blend>     what changed between the two, and where"""
import bpy, sys, os, numpy as np
from mathutils.kdtree import KDTree
a, b = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:2])


def take(f):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(f) as (s, d): names = [n for n in s.objects if not n.startswith(('Wall', 'Key'))]; d.objects = list(names)
    out = {}
    for o, n in zip(d.objects, names): v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float) + np.array(o.location); out[n] = (np.stack([v[:, 0], v[:, 2], -v[:, 1]], -1), [m.name for m in o.data.materials], {k: str(o[k]) for k in o.keys()})
    return out


A, B = take(a), take(b); print('CHK same object names', sorted(A) == sorted(B), '| same materials and properties', all(A[n][1:] == B[n][1:] for n in A)); same = [n for n in A if A[n][0].shape == B[n][0].shape and np.array_equal(A[n][0], B[n][0])]; print('CHK identical: %d of %d. Changed: %s' % (len(same), len(A), [n for n in A if n not in same]))
AREAS = {'kunai and headband': (5.4, 9.2, -104.2, -96.4), 'leaves beside the kunai': (7.2, 12.8, -101.8, -96.4), 'frogs': (-4.4, 1.2, -110.6, -105.0), 'squirrel and the bird it replaces': (-1.6, 3.6, -101.2, -96.0)}
p, q = A['still_high'][0], B['still_high'][0]; q0 = q[::6]; t = KDTree(len(q0)); [t.insert(x, i) for i, x in enumerate(q0.tolist())]; t.balance(); s = p[::60]; d = np.array([t.find(x)[2] for x in s.tolist()]); out = np.ones(len(s), bool)
for n, (x0, x1, y0, y1) in AREAS.items(): m = (s[:, 0] > x0) & (s[:, 0] < x1) & (s[:, 1] > y0) & (s[:, 1] < y1); out &= ~m; print('CHK %-34s largest change %.2f units' % (n, d[m].max()))
print('CHK everything else in the scene: %d points, median %.4f, 99%% %.4f, largest %.4f units' % (out.sum(), np.median(d[out]), np.percentile(d[out], 99), d[out].max())); w = s[out][d[out] > .08]; len(w) and print('CHK beyond 0.08 at', w[:6].round(2).tolist(), len(w))
