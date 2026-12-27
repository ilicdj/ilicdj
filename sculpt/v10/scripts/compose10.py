"""blender -b --factory-startup -P compose10.py -- <version 9 master.blend> <version 10 master.blend>
Opens the master of version 9, takes the seal out of `dash` and `dash_high`, puts the new one in and saves under a new name. The master of version 9 is only read.
The seal is a closed body of its own in both meshes, so every other point of them, whale, branch, leaves and bird, stays where it is to the last digit."""
import sys, os, time
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, bmesh, numpy as np
from seal10 import mesh, limb
import parts10
src, out = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:2]); t0 = time.time(); assert src != out; MOST, NEUTRAL = 20000, 5 / 2048
v, q = mesh(*limb()); print('CHK seal', len(v), 'points', v.min(0).round(2), v.max(0).round(2), '%.0fs' % (time.time() - t0), flush=True); bpy.ops.wm.open_mainfile(filepath=src)
for n, few in (('dash_high', False), ('dash', True)):
    o = bpy.data.objects[n]; me = o.data; gone = np.flatnonzero(parts10.find(me)); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in gone.tolist()], context='VERTS')
    s = bpy.data.meshes.new('s'); s.from_pydata(np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1).tolist(), [], q.tolist()); k = bpy.data.objects.new('s', s); bpy.context.scene.collection.objects.link(k); k.modifiers.new('t', 'TRIANGULATE')
    if few: m = k.modifiers.new('d', 'DECIMATE'); m.ratio = MOST / (2 * len(q)); m.use_collapse_triangulate = True
    got = bpy.data.meshes.new_from_object(k.evaluated_get(bpy.context.evaluated_depsgraph_get())); bm.from_mesh(got); bm.to_mesh(me); bm.free(); bpy.data.objects.remove(k); me.shade_smooth()
    if few: me.uv_layers['atlas'].data.foreach_set('uv', np.full(len(me.loops) * 2, NEUTRAL, np.float32))
    print('CHK', n, len(gone), 'points out,', len(got.vertices), 'in,', len(me.polygons), 'faces, places', tuple(round(c, 2) for c in o.location), [m.name for m in me.materials], flush=True)
bpy.ops.outliner.orphans_purge(do_recursive=True); os.makedirs(os.path.dirname(out), exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print('CHK saved %.0f MB %.0fs' % (os.path.getsize(out) / 1e6, time.time() - t0))
