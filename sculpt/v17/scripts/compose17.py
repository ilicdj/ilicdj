"""blender -b --factory-startup -P compose17.py -- <version 15 master.blend> <version 17 master.blend>
Opens the master of version 15, takes the frogs out of `still` and `still_high` and saves under a new name. The master of version 15 is only read.
They were a closed body of their own, so every other point of those meshes stays where it is to the last digit: measured before saving."""
import sys, os, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
import parts17
src, out = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:2]); t0 = time.time(); assert src != out; bpy.ops.wm.open_mainfile(filepath=src); count = {o.name: len(o.data.vertices) for o in bpy.data.objects if o.type == 'MESH'}
for n in ('still_high', 'still'):
    me = bpy.data.objects[n].data; gone = parts17.find(me); keep = parts17.points(me)[~gone].copy(); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.flatnonzero(gone).tolist()], context='VERTS'); bm.to_mesh(me); bm.free()
    assert np.array_equal(parts17.points(me), keep); print('CHK', n, int(gone.sum()), 'points out; the other', len(keep), 'to the last digit as before.', len(me.polygons), 'faces', [u.name for u in me.uv_layers], [m.name for m in me.materials], '%.0fs' % (time.time() - t0), flush=True)
moved = [o.name for o in bpy.data.objects if o.type == 'MESH' and o.name not in ('still', 'still_high') and count.get(o.name) != len(o.data.vertices)]; assert not moved, moved
bpy.ops.outliner.orphans_purge(do_recursive=True); os.makedirs(os.path.dirname(out), exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print('CHK saved %.0f MB %.0fs' % (os.path.getsize(out) / 1e6, time.time() - t0))
