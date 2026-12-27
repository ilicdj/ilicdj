"""blender -b --factory-startup -P build9.py -- <vscode | dash> <build dir>
One changed scene, high and low, made as sculpt/v8/scripts/build7.py makes them. Writes v_<scene>.blend."""
import sys, os, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from scenes9 import *
name, out = sys.argv[sys.argv.index('--') + 1:][:2]; out = os.path.abspath(out); os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); t0 = time.time(); say = lambda *q: print('CHK', name, *q, '%.0fs' % (time.time() - t0), flush=True)
fn, w, h, tris, kw = SCENES9[name]; M = Clay(); fn(M); say('sculpted'); hi, lo = finish3(name, M, tris, w, h, **kw); say('high', len(hi.data.polygons), 'low', len(lo.data.polygons))
for v, f, most in getattr(M, 'apart', []):                                           # bodies made on their own: as they are for the photographs, thinned out for the website
    for o, few in ((hi, False), (lo, True)):
        q = bpy.data.objects.new('q', to_mesh('q', v, f)); bpy.context.scene.collection.objects.link(q); m = q.modifiers.new('t', 'TRIANGULATE')
        if few: m = q.modifiers.new('d', 'DECIMATE'); m.ratio = most / (2 * len(f)); m.use_collapse_triangulate = True
        me = evaluated(q); bm = bmesh.new(); bm.from_mesh(o.data); bm.from_mesh(me); bm.to_mesh(o.data); bm.free(); bpy.data.objects.remove(q); o.data.shade_smooth()
say('with bodies: high', len(hi.data.polygons), 'low', len(lo.data.polygons)); bpy.data.libraries.write(os.path.join(out, 'v_' + name + '.blend'), {hi, lo}, compress=False); say('DONE')
