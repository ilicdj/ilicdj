"""-- <supplied glb> <v2 master> <out dir>: the supplied V2 sculpture of the two birds and the 707 plaque, brought back into author space. The dense original from the V2 master serves as its high-resolution twin."""
import sys, os
import bpy, numpy as np
from mathutils.kdtree import KDTree
src, master, out = sys.argv[sys.argv.index('--') + 1:][:3]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); lo = next(o for o in bpy.data.objects if o.type == 'MESH'); lo.data.transform(lo.matrix_world); lo.matrix_world.identity()
def back(me): v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], -1); me.vertices.foreach_set('co', v.ravel()); me.update(); return v
a = back(lo.data); me = lo.data; [me.uv_layers.remove(q) for q in list(me.uv_layers)]; me.materials.clear(); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free(); me.shade_smooth()
with bpy.data.libraries.load(master) as (f, d): d.objects = [q for q in f.objects if q == 'door_high']
hi = d.objects[0]; hi.data.materials.clear(); b = back(hi.data); K = KDTree(len(b[::3])); [K.insert(q, i) for i, q in enumerate(b[::3].tolist())]; K.balance(); dist = np.array([K.find(q)[2] for q in a[::50].tolist()]); print('CHK door low', len(me.polygons), 'high', len(hi.data.polygons), 'box', a.min(0).round(2), a.max(0).round(2), b.min(0).round(2), b.max(0).round(2), 'distance median %.4f max %.4f' % (np.median(dist), dist.max()))
lo.name = 'door'; hi.name = 'door_high'; hi.location = (0, 0, 0); hi.rotation_euler = (0, 0, 0); hi.scale = (1, 1, 1); hi.data.shade_smooth(); bpy.data.libraries.write(os.path.join(out, 'v_door.blend'), {lo, hi}, compress=True); print('DONE door')
