"""blender -b --factory-startup -P check11.py -- <version 10 master.blend> <version 11 master.blend>     every object, and every part of `dash` and `still` except seal and squirrel, must be the same to the last digit"""
import bpy, sys, os, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import parts11
a, b = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:2])


def take(f):
    with bpy.data.libraries.load(f) as (s, d): names = [n for n in s.objects if not n.startswith(('Wall', 'Key'))]; d.objects = list(names)
    out = {}
    for o, n in zip(d.objects, names):
        scene = n.replace('_high', ''); v = parts11.points(o.data); t = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', t); seal = parts11.find(o.data, scene) if scene in parts11.SCENES else None
        if seal is not None: keep = ~seal; new = np.cumsum(keep) - 1; t = t.reshape(-1, 3); t = new[t[keep[t].all(1)]].ravel(); box = (v[seal].min(0).round(2).tolist(), v[seal].max(0).round(2).tolist()); v = v[keep]
        out[n] = (v, t, [m.name.split('.')[0] for m in o.data.materials], tuple(o.location), box if seal is not None else None)
    return out


A, B = take(a), take(b); same = lambda n: A[n][0].shape == B[n][0].shape and np.array_equal(A[n][0], B[n][0]) and np.array_equal(A[n][1], B[n][1]) and A[n][2:4] == B[n][2:4]
print('CHK same names', sorted(A) == sorted(B), '| identical without the two animals: %d of %d' % (sum(map(same, A)), len(A)), '| different:', [n for n in A if not same(n)] or 'none')
for n in ('dash', 'dash_high', 'still', 'still_high'): print('CHK', n, 'animal before', A[n][4], 'after', B[n][4])
