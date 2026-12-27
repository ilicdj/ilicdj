"""blender -b --factory-startup -P compose11.py -- <version 10 master.blend> <version 11 master.blend>
Opens the master of version 10, takes the squirrel out of `still` and the seal out of `dash`, puts the new ones in and saves under a new name. The master of version 10 is only read.
Both are closed bodies of their own, so every other point of those meshes stays where it is to the last digit, see compose10.py."""
import sys, os, time
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, bmesh, numpy as np
import parts11
src, out = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:2]); t0 = time.time(); assert src != out; MOST, NEUTRAL = {'dash': 20000, 'still': 20000}, 5 / 2048
NEW = {n: parts11.make(n) for n in parts11.SCENES}; [print('CHK new in', n, len(v), 'points', v.min(0).round(2), v.max(0).round(2), '%.0fs' % (time.time() - t0), flush=True) for n, (v, q) in NEW.items()]; bpy.ops.wm.open_mainfile(filepath=src)
for scene, n, few in [(k, k + e, not e) for k in NEW for e in ('_high', '')]:
    v, q = NEW[scene]; o = bpy.data.objects[n]; me = o.data; gone = np.flatnonzero(parts11.find(me, scene)); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in gone.tolist()], context='VERTS'); bm.to_mesh(me); bm.free(); bm = bmesh.new(); bm.from_mesh(me)               # begin again: otherwise new points fill the gaps of old ones, and the animal is no longer one run
    s = bpy.data.meshes.new('s'); s.from_pydata(np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1).tolist(), [], q.tolist()); k = bpy.data.objects.new('s', s); bpy.context.scene.collection.objects.link(k); k.modifiers.new('t', 'TRIANGULATE')
    if few: m = k.modifiers.new('d', 'DECIMATE'); m.ratio = MOST[scene] / (2 * len(q)); m.use_collapse_triangulate = True
    got = bpy.data.meshes.new_from_object(k.evaluated_get(bpy.context.evaluated_depsgraph_get())); bm.from_mesh(got); bm.to_mesh(me); bm.free(); bpy.data.objects.remove(k); me.shade_smooth()
    if few: me.uv_layers['atlas'].data.foreach_set('uv', np.full(len(me.loops) * 2, NEUTRAL, np.float32))
    print('CHK', n, len(gone), 'points out,', len(got.vertices), 'in,', len(me.polygons), 'faces, places', tuple(round(c, 2) for c in o.location), [m.name for m in me.materials], flush=True)
bpy.ops.outliner.orphans_purge(do_recursive=True); os.makedirs(os.path.dirname(out), exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print('CHK saved %.0f MB %.0fs' % (os.path.getsize(out) / 1e6, time.time() - t0))
