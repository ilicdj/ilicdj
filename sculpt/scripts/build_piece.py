"""blender --background --factory-startup --python build_piece.py -- <piece> <outdir>
Builds one free-standing motif. The flat wall around it is removed, so it can sit anywhere on the bare wall."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from wall_lib import *
from pieces import PIECES
name, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
t0 = time.time()
fn, w, h, tris = PIECES[name]
M = Soup(); fn(M)
ob = finish(name, M, tris=tris, width=w, height=h)
bm = bmesh.new(); bm.from_mesh(ob.data)
for v in bm.verts:
    if v.co.z < .006: v.co.z = 0
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.co.z == 0 for v in f.verts)], context='FACES')
bm.to_mesh(ob.data); bm.free(); ob.data.update()
z = np.array([v.co.z for v in ob.data.vertices])
print('TILE', name, 'tris', len(ob.data.polygons), 'depth max %.2f' % z.max(), '%.0fs' % (time.time() - t0), flush=True)
bpy.data.libraries.write(os.path.join(out, 'p_' + name + '.blend'), {ob})
bpy.ops.mesh.primitive_plane_add(size=1); bg = bpy.context.object; bg.scale = (w + 1, h + 1, 1)
k = max(w, h * 1.25) + .6
studio([ob, bg], os.path.join(out, 'p_' + name + '.png'), scale=k, rx=1100, ry=880)
print('DONE', name)
