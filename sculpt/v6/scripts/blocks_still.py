"""-- <A|B|C> out.png : three ways these things could have been left on the ledge"""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from still import *
w, out = sys.argv[sys.argv.index('--') + 1:][:2]; bpy.ops.wm.read_factory_settings(use_empty=True); M = Clay()
def glass(x, y, z, rz, s, br): tumbler(M, trs(x, y, z, rx=15, rz=rz, s=s, zs=.5), br)
def ledge(y0, a, b, dr=0): M.patch(-10, 10, y0 - 2.4, y0 + .1, lambda X, Y: np.where(Y > y0 - 1.4, (y0 - Y) / 1.4, np.sqrt(np.clip(1 - ((y0 - 1.4 - Y) / .75) ** 2, 0, 1))) * sstep(a - 2.6, a, X) * sstep(b + 2.6, b, X) - .02, .04)
if w == 'A':
    ledge(-2.4, -6.5, 6.0); hat3(M, trs(2.5, -.35, .55, rx=57, rz=-16, s=1.12, zs=.5)); specs(M, trs(3.75, -1.75, 1.85, rx=-20, rz=13)); glass(-5.9, -3.2, .55, 3, 1.05, False); glass(-3.5, -3.6, .85, -7, 1.05, True); sash(M, [(8.4, 1.4, .1), (7.2, -.6, .3), (6.6, -2.6, .55), (6.3, -3.9, 1.15), (6.5, -5.3, .3)], (.35, .6, .75, .7, .5)); clasp(M, trs(6.35, -3.75, 1.15, rz=80)); tag(M, trs(-7.9, 2.9, .15, rz=5, s=1.1)); shard(M, [(-.42, -.30), (-.10, -.52), (.40, -.22), (.30, .22), (-.02, .55), (-.30, .28)], trs(-1.4, -3.6, 1.0, rx=-40, ry=20, rz=20), (.05, .02, .30))
if w == 'B':
    ledge(-2.4, -6.0, 6.5); hat3(M, trs(-3.1, .1, .55, rx=52, rz=15, s=1.12, zs=.5)); specs(M, trs(-4.3, -1.2, 1.8, rx=-20, rz=-12)); glass(3.6, -3.15, .55, 5, 1.05, False); glass(6.0, -3.5, .85, -5, 1.05, True); sash(M, [(-8.6, -1.2, .1), (-7.0, -2.6, .5), (-4.6, -3.4, .9), (-2.2, -3.5, 1.0), (-.6, -4.3, 1.1), (-.2, -5.6, .2)], (.35, .6, .75, .7, .6, .5)); clasp(M, trs(-2.3, -3.5, 1.2, rz=-4)); tag(M, trs(3.0, 3.6, .15, rz=-5, s=1.1)); shard(M, [(-.42, -.30), (-.10, -.52), (.40, -.22), (.30, .22), (-.02, .55), (-.30, .28)], trs(7.8, -3.6, 1.0, rx=-40, ry=20, rz=20), (.05, .02, .30))
if w == 'C':
    ledge(-3.0, -7.0, 3.5); hat3(M, trs(3.3, 1.35, .35, rx=60, rz=-24, s=1.14, zs=.5)); specs(M, trs(4.55, .15, 1.75, rx=-18, rz=22)); glass(-3.6, -3.65, .50, 4, 1.05, False); glass(-1.35, -4.05, .80, -9, 1.05, True); sash(M, [(6.6, 3.4, .0), (6.9, .8, .2), (5.2, -2.0, .3), (3.4, -3.6, .7), (3.2, -4.9, .9), (3.9, -6.1, .1)], (.3, .55, .7, .75, .65, .45)); clasp(M, trs(3.35, -4.0, 1.1, rz=62)); tag(M, trs(-6.6, 1.3, .15, rz=6, s=1.1)); shard(M, [(-.42, -.30), (-.10, -.52), (.40, -.22), (.30, .22), (-.02, .55), (-.30, .28)], trs(.75, -4.15, 1.0, rx=-40, ry=20, rz=20), (.05, .02, .30))
b = np.array([[x, y, z] for x in (-10.4, 10.4) for y in (-7, 7) for z in (-.25, 0)]); Soup.add(M, b, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
ob = bpy.data.objects.new('b', to_mesh('b', np.vstack(M.v), np.vstack(M.f))); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .034; me = evaluated(ob); ob.modifiers.clear(); ob.data = me; me.shade_smooth()
if M._fine is not None: join_fine(ob, M._fine)
for k, s in M.acc.items():
    o = bpy.data.objects.new(k, to_mesh(k, np.vstack(s.v), np.vstack(s.f))); bpy.context.scene.collection.objects.link(o); o.data.shade_smooth(); mt = bpy.data.materials.new(k); mt.use_nodes = True; q = mt.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (*COL[k], 1); q.inputs['Roughness'].default_value = ROUGH.get(k, .6); o.data.materials.append(mt)
studio([ob], out, scale=21, rx=1100, ry=740); print('CHK still', w)
