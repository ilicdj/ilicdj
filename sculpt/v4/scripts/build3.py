"""-- <scene> <outdir> [light]: one motif, high and low, plus a neutral look at it."""
import sys, os, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from clay3 import *
from scenes3 import SCENES3
from play3 import *
SCENES3 = {**SCENES3, 'guitar': (guitar, 16.8, 6.6, 46000, dict(voxel=.0165, paddle=0, skirt=.05, ground=guitar_ground, fuzz=wood, soften=.8)), 'tennis': (tennis, 9.4, 8.2, 52000, dict(voxel=.0165, paddle=0, skirt=.06, ground=tennis_ground, fuzz=felt))}
a = sys.argv[sys.argv.index('--') + 1:]; name, out = a[:2]; bpy.ops.wm.read_factory_settings(use_empty=True); t0 = time.time()
fn, w, h, tris, kw = SCENES3[name]; dr = 'draft' in a; kw = {**kw, **(dict(voxel=.024 if name in ('guitar', 'tennis') else .031, draft=True) if dr else {})}; M = Clay(); fn(M); print('TILE sculpted %.0fs' % (time.time() - t0), flush=True)
hi, lo = finish3(name, M, tris, w, h, **kw); print('TILE', name, 'high', len(hi.data.polygons), 'low', 0 if dr else len(lo.data.polygons), '%.0fs' % (time.time() - t0), flush=True)
ex = set()
from still import COL, ROUGH
CAP = {'glass': 16000, 'leaf': 4200, 'crown': 1800, 'berry': 2400, 'seed': 2600, 'blossom': 2600, 'shard_berry': 500, 'shard_seed': 300, 'cord': 10000, 'wire': 5200, 'lens': 1600, 'pixel': 9600, 'pixel_eye': 600, 'pixel_bib': 2000}
for k, s in getattr(M, 'acc', {}).items():
    o = bpy.data.objects.new(name + '__' + k, to_mesh(k, np.vstack(s.v), np.vstack(s.f))); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('w', 'WELD'); m.merge_threshold = 2e-4; m = o.modifiers.new('t', 'TRIANGULATE'); me = evaluated(o); o.modifiers.clear(); o.data = me
    if len(me.polygons) > CAP[k]: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = CAP[k] / len(me.polygons); m.use_collapse_triangulate = True; me = evaluated(o); o.modifiers.clear(); o.data = me
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(38)); mt = bpy.data.materials.new('accent_' + k); mt.use_nodes = True; b = mt.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*COL[k], 1); b.inputs['Roughness'].default_value = ROUGH.get(k, .62); me.materials.append(mt); ex.add(o); print('TILE accent', k, len(me.polygons))
if dr: lo = hi
else: bpy.data.libraries.write(os.path.join(out, 'v_' + name + '.blend'), {hi, lo} | ex, compress=True)
bpy.ops.mesh.primitive_plane_add(size=1); bg = bpy.context.object; bg.scale = (w + 1, h + 1, 1); hi.hide_render = not dr; studio([lo, bg], os.path.join(out, ('d_' if dr else 'v_') + name + '.png'), scale=max(w, h * 1.3) + .3, rx=1600 if dr else 2000, ry=1200 if dr else 1500); print('DONE', name, '%.0fs' % (time.time() - t0))
