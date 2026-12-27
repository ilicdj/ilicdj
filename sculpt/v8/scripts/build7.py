"""blender -b --factory-startup -P build7.py -- <guitar | still | git> <build dir>
One changed scene, high and low, with its coloured parts, as sculpt/v6/scripts/build6.py makes them. Writes v_<scene>.blend."""
import sys, os, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from scenes7 import *
name, out = sys.argv[sys.argv.index('--') + 1:][:2]; out = os.path.abspath(out); os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); t0 = time.time()
fn, w, h, tris, kw = SCENES7[name]; M = Clay(); fn(M); print('CHK', name, 'sculpted %.0fs' % (time.time() - t0), flush=True)
hi, lo = finish3(name, M, tris, w, h, **kw); print('CHK', name, 'high', len(hi.data.polygons), 'low', len(lo.data.polygons), '%.0fs' % (time.time() - t0), flush=True)
for v, f, most in getattr(M, 'apart', []):                                           # bodies made on their own: as they are for the photographs, thinned out for the website
    for o, few in ((hi, False), (lo, True)):
        q = bpy.data.objects.new('q', to_mesh('q', v, f)); bpy.context.scene.collection.objects.link(q); m = q.modifiers.new('t', 'TRIANGULATE')
        if few: m = q.modifiers.new('d', 'DECIMATE'); m.ratio = most / (2 * len(f)); m.use_collapse_triangulate = True
        me = evaluated(q); bm = bmesh.new(); bm.from_mesh(o.data); bm.from_mesh(me); bm.to_mesh(o.data); bm.free(); bpy.data.objects.remove(q); o.data.shade_smooth()
print('CHK', name, 'with bodies: high', len(hi.data.polygons), 'low', len(lo.data.polygons))
from still import COL, ROUGH
CAP = {'shards': 11000, 'shard_berry': 3200, 'shard_seed': 1800, 'shard_crown': 1600}; ex = set()        # hat and whole glass come from the master of version 6, see compose7.py
for k, s in getattr(M, 'acc', {}).items():
    if k not in CAP: continue
    o = bpy.data.objects.new(name + '__' + k, to_mesh(k, np.vstack(s.v), np.vstack(s.f))); bpy.context.scene.collection.objects.link(o)
    if k == 'shards': q = np.vstack(M.shard_uv); li = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', li); o.data.uv_layers.new(name='mask').data.foreach_set('uv', q[li].astype(np.float32).ravel())
    m = o.modifiers.new('w', 'WELD'); m.merge_threshold = 1e-4; m = o.modifiers.new('t', 'TRIANGULATE'); me = evaluated(o); o.modifiers.clear(); o.data = me
    if len(me.polygons) > CAP[k]: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = CAP[k] / len(me.polygons); m.use_collapse_triangulate = True; me = evaluated(o); o.modifiers.clear(); o.data = me
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(38)); ex.add(o); print('CHK accent', k, len(me.polygons))
if getattr(M, 'marks', None):                                                              # outlines of what carries colour, in wall units, y downwards
    import json; from layout7 import PLACE7
    X, Y, S, _ = PLACE7[name]; json.dump([(k, [[round(X + S * a, 3), round(-Y - S * b, 3)] for a, b in p]) for k, p in M.marks], open(os.path.join(out, 'marks_%s.json' % name), 'w'))
bpy.data.libraries.write(os.path.join(out, 'v_' + name + '.blend'), {hi, lo} | ex, compress=False); print('CHK DONE', name, '%.0fs' % (time.time() - t0))
