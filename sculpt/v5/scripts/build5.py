"""-- <scene> <outdir> [draft]: one motif of the fifth wall, high and low, plus a neutral look at it. Only scenes that changed since version 4."""
import sys, os, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from clay3 import *
import scenes, scenes3, scenes4, play3
from birds5 import singer, wren, landing, pair, swallows5
from play3 import tennis, felt
a = sys.argv[sys.argv.index('--') + 1:]; name, out = a[:2]; dr = 'draft' in a; bpy.ops.wm.read_factory_settings(use_empty=True); t0 = time.time()


def ts(M): scenes3.bird4 = lambda M, p, s, d, tilt, seed, z: singer(M, (p[0] - .1, p[1]), s, d, z); scenes3.ts(M)
def dash(M): scenes4.bird4 = lambda M, p, s, d, tilt, seed, z: wren(M, p, s * 1.12, d, z); scenes4.dash(M)
def on(C, r, u): k = int(np.argmin(np.abs(C[:, 0] - u))); return C[k, 0], C[k, 1] + r[k] * .80
def git(M): scenes.perch = lambda M, C, r, u, *q: landing(M, on(C, r, 4.55), 1.0, -1, .16); scenes.git(M)
def door(M):
    todo = []
    def perch(M, C, r, u, *q):
        todo.append(u)
        if len(todo) == 2: pair(M, on(C, r, -1.75), on(C, r, .16), 1.10, .16)
    scenes.perch = perch; scenes.door(M)


S = {'ts': (ts, *scenes3.SCENES3['ts'][1:]), 'dash': (dash, *scenes4.SCENES4['dash'][1:]), 'git': (git, 17.6, 13.4, 76000, {}), 'door': (door, 17.8, 13.8, 80000, {}), 'swallows': (swallows5, 10.4, 7.8, 24000, dict(voxel=.017, crisp=.5, paddle=0)), 'tennis': (tennis, 9.4, 8.2, 52000, dict(voxel=.0165, paddle=0, skirt=.06, ground=None, fuzz=felt))}
if name == 'tennis': play3.number = lambda D: np.full(np.shape(D)[:-1], -9.)           # plain balls: everywhere is 'outside the figure'
if name == 'still': from still5 import STILL5; S.update(STILL5)
fn, w, h, tris, *kw = S[name]; kw = {**(kw[0] if kw else {}), **(dict(voxel=.024 if name in ('tennis', 'swallows') else .031, draft=True) if dr else {})}; M = Clay(); fn(M); print('TILE sculpted %.0fs' % (time.time() - t0), flush=True)
hi, lo = finish3(name, M, tris, w, h, **kw); print('TILE', name, 'high', len(hi.data.polygons), 'low', 0 if dr else len(lo.data.polygons), '%.0fs' % (time.time() - t0), flush=True)
ex = set()
from still import COL, ROUGH
CAP = {'straw': 64000, 'band': 9000, 'rear': 1800, 'glass': 18000, 'crown': 5200, 'berry': 7000, 'seed': 5200, 'poppy': 11000, 'poppy_heart': 3600, 'shard_berry': 500, 'shard_seed': 300}
for k, s in getattr(M, 'acc', {}).items():
    o = bpy.data.objects.new(name + '__' + k, to_mesh(k, np.vstack(s.v), np.vstack(s.f))); bpy.context.scene.collection.objects.link(o)
    if k == 'glass' and hasattr(M, 'glass_uv'): q = np.vstack(M.glass_uv); li = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', li); o.data.uv_layers.new(name='mask').data.foreach_set('uv', q[li].astype(np.float32).ravel())      # height on the glass, and whether it is the inner side
    m = o.modifiers.new('w', 'WELD'); m.merge_threshold = 2e-4; m = o.modifiers.new('t', 'TRIANGULATE'); me = evaluated(o); o.modifiers.clear(); o.data = me
    if len(me.polygons) > CAP[k]: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = CAP[k] / len(me.polygons); m.use_collapse_triangulate = True; me = evaluated(o); o.modifiers.clear(); o.data = me
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(38)); mt = bpy.data.materials.new('accent_' + k); mt.use_nodes = True; b = mt.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*COL[k], 1); b.inputs['Roughness'].default_value = ROUGH.get(k, .62); me.materials.append(mt); ex.add(o); print('TILE accent', k, len(me.polygons))
if dr: lo = hi
else: bpy.data.libraries.write(os.path.join(out, 'v_' + name + '.blend'), {hi, lo} | ex, compress=True)
bpy.ops.mesh.primitive_plane_add(size=1); bg = bpy.context.object; bg.scale = (w + 1, h + 1, 1); hi.hide_render = not dr; studio([lo, bg], os.path.join(out, ('d_' if dr else 'v_') + name + '.png'), scale=max(w, h * 1.3) + .3, rx=1600 if dr else 2000, ry=1200 if dr else 1500); print('DONE', name, '%.0fs' % (time.time() - t0))
