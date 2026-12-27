"""blender -b --factory-startup -P check7.py -- <version 6 master.blend> <version 7 master.blend>
Measures what had to stay the same, and that the old 707 group has left nothing below the bench."""
import bpy, sys, os, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layout7 import settle_glass, PLACE7, SIGN, HAT
a, b = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:2])


def take(f):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(f) as (s, d): names = [n for n in s.objects if not n.startswith(('wall_', 'footer', 'Wall', 'Key'))]; d.objects = list(names)
    out = {}
    for o, n in zip(d.objects, names):
        me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float) + np.array(o.location); v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], -1); u = me.uv_layers.get('mask'); m = None
        if u: li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); q = np.empty(len(li) * 2, np.float32); u.data.foreach_get('uv', q); m = np.zeros((len(v), 2), np.float32); m[li] = q.reshape(-1, 2)
        s = me.attributes.get('shard'); w = np.zeros(len(v), np.float32); s and s.data.foreach_get('value', w); out[n] = dict(v=v, m=m, faces=len(me.polygons), mats=[s.name for s in me.materials], props={k: str(o[k]) for k in o.keys()}, shard=w > .5)
    return out


A, B = take(a), take(b); print('CHK objects', len(A), '->', len(B), 'same names' if sorted(A) == sorted(B) else set(A) ^ set(B))
print('CHK materials and properties changed on:', [n for n in A if A[n]['mats'] != B[n]['mats'] or A[n]['props'] != B[n]['props']] or 'none')
print('CHK identical:', [n for n in A if A[n]['v'].shape == B[n]['v'].shape and np.array_equal(A[n]['v'], B[n]['v'])]); print('CHK changed:', [n for n in A if A[n]['v'].shape != B[n]['v'].shape or not np.array_equal(A[n]['v'], B[n]['v'])])
k, at = PLACE7['still'][2], np.array([PLACE7['still'][0], PLACE7['still'][1], 0.]); near = lambda p, q: np.array([np.abs(q - x).sum(1).min() for x in p[::max(1, len(p) // 1500)]])
g = B['still_glass']; whole = g['v'][~g['shard']]; old = settle_glass((A['still_glass']['v'] - at) / k) * k + at; print('CHK whole glass: %d points of version 6, largest deviation after its one transform %.6f; pieces: %d points, highest %.2f units above the lowest' % (len(whole), near(whole, old).max(), g['shard'].sum(), np.ptp(g['v'][g['shard']][:, 1])))
c, d = A['still_accents'], B['still_accents']; ia, ib = (np.round(q['m'][:, 0] * 16).astype(int) for q in (c, d)); print('CHK regions', sorted(set(ia[ia > 0].tolist())), '->', sorted(set(ib[ib > 0].tolist())))
for r in HAT: p, q = c['v'][ia == r], d['v'][ib == r]; print('CHK hat, region %d identical' % r, p.shape == q.shape and bool(np.allclose(p, q, atol=1e-5)))
for r, w in ((1, 'berries'), (2, 'crowns'), (3, 'seeds')): q = d['v'][(ib == r) & ~d['shard']]; print('CHK %s on the whole glass: %d points, deviation %.6f' % (w, len(q), near(q, settle_glass((c['v'][ia == r] - at) / k) * k + at).max()))
def out_of(n): v = B[n]['v']; return 'x %.2f..%.2f  y %.2f..%.2f  out %.2f' % (v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max(), v[:, 2].max())
print('CHK plaque:', out_of('door'), '| faces', A['door']['faces'], '->', B['door']['faces']); print('CHK whole glass stands out %.2f, hat %.2f' % (whole[:, 2].max(), d['v'][np.isin(ib, HAT)][:, 2].max()))
f = B['still_high']['v']; w = lambda x0, x1, y0, y1: f[(f[:, 0] > x0) & (f[:, 0] < x1) & (f[:, 1] > y0) & (f[:, 1] < y1)]; q = w(-2.9, .9, -110, -106); print('CHK frogs stand out %.2f, top at %.2f' % (q[:, 2].max(), w(-2.2, -.2, -107.5, -105.5)[:, 1][w(-2.2, -.2, -107.5, -105.5)[:, 2] > .3].max()))
low = {n: round(float(q['v'][:, 1].min()), 2) for n, q in B.items() if not n.startswith('starry') and q['v'][:, 1].min() < -111}; print('CHK what reaches below the bench:', low, '| the night begins at -126.21')
