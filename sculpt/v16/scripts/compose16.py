"""blender -b --factory-startup -P compose16.py -- <version 15 master.blend> <folder with bands 8 and 9 of version 15> <version 16 master.blend>
Opens the master of version 15, sets the beetle arrow into the bare plaster under the plaque and saves under a new name: `arrow` for the website among the motifs, `arrow_high` for the photographs
among the high-resolution sculptures. Nothing else is touched, and the master of version 15 is only read."""
import sys, os, math, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import arrow16
src, bands, out = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:3]); t0 = time.time(); assert src != out; bpy.ops.wm.open_mainfile(filepath=src); MOST = 15000; before = {o.name: (len(o.data.vertices) if o.type == 'MESH' else 0) for o in bpy.data.objects}; assert 'arrow' not in before
low, high = bpy.data.objects['still'], bpy.data.objects['still_high']; v, f = arrow16.mesh(bands); co = np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1)
def add(name, like):
    me = bpy.data.meshes.new(name); me.from_pydata(co.tolist(), [], f.tolist()); o = bpy.data.objects.new(name, me); [c.objects.link(o) for c in like.users_collection]; me.materials.append(like.data.materials[0]); o.location = (arrow16.PLACE[0], 0, arrow16.PLACE[1]); return o
h = add('arrow_high', high); h.data.shade_smooth(); o = add('arrow', low); g = bpy.data.objects.new('t', o.data.copy()); bpy.context.scene.collection.objects.link(g); m = g.modifiers.new('d', 'DECIMATE'); m.ratio = MOST / len(f); m.use_collapse_triangulate = True
bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(g.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(g); old = o.data; o.data = me; bpy.data.meshes.remove(old); me.name = 'arrow'; me.shade_smooth(); me.uv_layers.new(name='atlas').data.foreach_set('uv', np.full(len(me.loops) * 2, 5 / 2048, np.float32))
z = v[:, 2]; fr = bpy.data.objects['still']; print('CHK arrow', len(o.data.polygons), 'faces, high', len(h.data.polygons), 'in', [c.name for c in o.users_collection], [c.name for c in h.users_collection], 'furthest off the wall %.2f' % z.max())
assert all(before[n] == (len(bpy.data.objects[n].data.vertices) if bpy.data.objects[n].type == 'MESH' else 0) for n in before)
bpy.ops.outliner.orphans_purge(do_recursive=True); os.makedirs(os.path.dirname(out), exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print('CHK saved %.0f MB %.0fs' % (os.path.getsize(out) / 1e6, time.time() - t0))
