"""blender -b --factory-startup -P keep14.py -- <version 13 master.blend> <out .blend>
Puts the intact tumbler of version 13 aside before it leaves the wall: glass and print, exactly as they stood. A reference for curve, rim, foot and
fruit, never part of an export. Also prints what is in the two meshes that are about to change."""
import sys, os
sys.dont_write_bytecode = True
import bpy, bmesh, numpy as np
src, out = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:2]); bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(src) as (a, d): d.objects = ['still_glass', 'still_accents', 'still_high']; print('CHK objects', [o for o in a.objects if o.startswith('still')])
for o in d.objects:
    me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); print('CHK', o.name, len(v), 'points', len(me.polygons), 'faces at', tuple(round(q, 3) for q in o.location), 'uv', [u.name for u in me.uv_layers], 'attributes', [x.name for x in me.attributes if not x.name.startswith('.')], 'materials', [m.name for m in me.materials], v.min(0).round(2), v.max(0).round(2), {k: o[k] for k in o.keys()})
    if o.name == 'still_high': continue
    s = np.empty(len(v), np.float32); me.attributes['shard'].data.foreach_get('value', s); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); u = np.empty(len(li) * 2, np.float32); me.uv_layers['mask'].data.foreach_get('uv', u); ids = np.zeros(len(v), int); ids[li] = np.round(u[::2] * 16).astype(int)
    if o.name == 'still_accents':
        for i in np.unique(ids): q = v[ids == i] + np.array(o.location); print('CHK   region', i, 'whole glass' if s[ids == i].max() < .5 else 'pieces' if s[ids == i].min() > .5 else 'both', (ids == i).sum(), 'points, on the wall', q.min(0).round(2), q.max(0).round(2))
    else: print('CHK   whole glass', int((s < .5).sum()), 'pieces', int((s > .5).sum()), 'mask from', u.reshape(-1, 2).min(0), 'to', u.reshape(-1, 2).max(0))
    gone = (s > .5) | (np.isin(ids, (8, 10)) if o.name == 'still_accents' else False); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.flatnonzero(gone).tolist()], context='VERTS'); bm.to_mesh(me); bm.free(); bpy.context.scene.collection.objects.link(o); o.name = 'tumbler_' + o.name.split('_')[1]; print('CHK   kept', o.name, len(me.vertices))
bpy.data.objects.remove(bpy.data.objects['still_high']); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print('CHK saved', os.path.getsize(out) // 1024, 'kB')
