"""blender --background --factory-startup --python build.py -- <scene> <outdir> [voxel]: one motif, high and low, plus a neutral look at it."""
import sys, os, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from clay import *
from scenes import SCENES
a = sys.argv[sys.argv.index('--') + 1:]; name, out = a[:2]; vox = float(a[2]) if len(a) > 2 else .021
bpy.ops.wm.read_factory_settings(use_empty=True); t0 = time.time()
fn, w, h, tris, *kw = SCENES[name]; M = Clay(); fn(M)
hi, lo = finish2(name, M, tris, w, h, **{'voxel': vox, **(kw[0] if kw else {})})
print('TILE', name, 'high', len(hi.data.polygons), 'low', len(lo.data.polygons), '%.0fs' % (time.time() - t0), flush=True)
bpy.data.libraries.write(os.path.join(out, 'v_' + name + '.blend'), {hi, lo}, compress=True)
bpy.ops.mesh.primitive_plane_add(size=1); bg = bpy.context.object; bg.scale = (w + 1, h + 1, 1); hi.hide_render = True
k = max(w, h * 1.3) + .3; studio([lo, bg], os.path.join(out, 'v_' + name + '.png'), scale=k, rx=1400, ry=1076)
print('DONE', name, '%.0fs' % (time.time() - t0))
