"""-- <in.glb> <out.glb> <ratio>: a lighter copy of the wall for phones. Same names, uvs, masks and extras; borders stay where they are so that no gaps open."""
import bpy, sys, time
src, out, ratio = sys.argv[sys.argv.index('--') + 1:]; ratio = float(ratio); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); a = b = 0
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    n = len(o.data.polygons); a += n; bpy.context.view_layer.objects.active = o; r = ratio if not o.name.endswith(('_accents', '_glass')) and not o.name.startswith(('guitar', 'wall_')) else max(ratio, .62)
    g = o.vertex_groups.new(name='free'); e = {}
    for p in o.data.polygons:
        for k in p.edge_keys: e[k] = e.get(k, 0) + 1
    rim = {v for k, c in e.items() if c == 1 for v in k}; x = [v.co.x for v in o.data.vertices]; y = [v.co.y for v in o.data.vertices]
    g.add([v.index for v in o.data.vertices if v.index not in rim], 1.0, 'REPLACE'); g.add(list(rim), .0, 'REPLACE')
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = r; m.use_collapse_triangulate = True; m.vertex_group = 'free'; m.vertex_group_factor = 1.0; bpy.ops.object.modifier_apply(modifier='d'); o.vertex_groups.clear(); b += len(o.data.polygons)
STEP = 30.0 / (2 ** 15 - 1)
for o in bpy.data.objects:                                                         # the panels keep to the lattice of the full model, see layout3.py
    if o.type == 'MESH' and o.name.startswith('wall_'):
        for v in o.data.vertices: x, y, z = (round(q / STEP) * STEP for q in v.co); v.co = (min(15.0, max(-15.0, x)), y, z)       # the outer edges stay at exactly 15: they set the step of the lattice
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_extras=True, export_yup=True, export_apply=False, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=15, export_draco_normal_quantization=10, export_draco_texcoord_quantization=12, export_vertex_color='ACTIVE', export_all_vertex_colors=True)
import os; print('CHK lite %d -> %d tris, %.2f MB, %.0fs' % (a, b, os.path.getsize(out) / 1e6, time.time() - t0))
