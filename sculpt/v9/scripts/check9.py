"""blender -b --factory-startup -P check9.py -- <version 8 master.blend> <build dir with v_*.blend, or version 9 master.blend> [vscode | dash | all]
Measures how far the finished scenes moved outside the places that were meant to change. With a master: that every other object is the same to the last digit."""
import bpy, sys, os, numpy as np
from mathutils.kdtree import KDTree
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from layout9 import PLACE9
a, b, what = (sys.argv[sys.argv.index('--') + 1:] + ['all'])[:3]; a, b = os.path.abspath(a), os.path.abspath(b)
AREAS = {'vscode': {'the new arm': (-3.0, -.55, -1.75, .25)}, 'dash': {'the four tiles, now the seal': (-7.2, -.7, .6, 6.1), 'chart above the bird': (2.4, 6.6, .55, 4.8), 'below the branch, now the whale': (-6.3, 1.9, -6.0, 1.2), 'filter': (4.1, 6.9, -5.3, -2.9)}}      # in the scene: left, right, foot, top


def take(f, names):
    with bpy.data.libraries.load(f) as (s, d): got = [n for n in s.objects if n in names or (not names and not n.startswith(('Wall', 'Key')))]; d.objects = list(got)
    out = {}
    for o, n in zip(d.objects, got): v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); out[n] = (v.reshape(-1, 3).astype(float), [m.name.split('.')[0] for m in o.data.materials], {k: str(o[k]) for k in o.keys()}, tuple(o.location))
    return out


if b.endswith('.blend') and what == 'all':
    A, B = take(a, ()), take(b, ()); same = [n for n in A if n in B and A[n][0].shape == B[n][0].shape and np.array_equal(A[n][0], B[n][0]) and A[n][1:] == B[n][1:]]; print('CHK same names', sorted(A) == sorted(B), '| same materials, properties, places', all(A[n][1:] == B[n][1:] for n in A)); print('CHK identical: %d of %d. Changed: %s' % (len(same), len(A), [n for n in A if n not in same])); print('CHK icons identical:', 'icons' in same and 'icons_high' in same)
for n in PLACE9:
    if what not in ('all', n): continue
    s = PLACE9[n][2]; v = take(a, (n + '_high',))[n + '_high'][0]; p = np.stack([v[:, 0], v[:, 2], -v[:, 1]], -1) / s
    v = take(b, (n + '_high',))[n + '_high'][0] if b.endswith('.blend') else take(os.path.join(b, 'v_%s.blend' % n), (n + '_high',))[n + '_high'][0]; q = np.stack([v[:, 0], v[:, 2], -v[:, 1]], -1) / s if b.endswith('.blend') else v
    p, q0 = p[p[:, 2] > .03], q[q[:, 2] > -.05]; t = KDTree(len(q0[::3])); [t.insert(x, i) for i, x in enumerate(q0[::3].tolist())]; t.balance(); w = p[::max(1, len(p) // 40000)]; d = np.array([t.find(x)[2] for x in w.tolist()]); out = np.ones(len(w), bool)
    for k, (x0, x1, y0, y1) in AREAS[n].items(): out &= ~((w[:, 0] > x0) & (w[:, 0] < x1) & (w[:, 1] > y0) & (w[:, 1] < y1))
    print('CHK %s outside the changed places: %d points, median %.4f, 99%% %.4f, largest %.4f units' % (n, out.sum(), np.median(d[out]), np.percentile(d[out], 99), d[out].max())); far = w[out][d[out] > .06]; len(far) and print('CHK   beyond .06 at', far[:8].round(2).tolist(), len(far))
