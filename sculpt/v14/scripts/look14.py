"""blender -b --factory-startup -P look14.py -- <out dir> [view ...]     the pieces alone in the plain room, on a level floor, before they are pressed into the relief. To judge form, thickness and contact.
Views: page (as the wall shows them), side, low, close, above"""
import sys, os, math, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
import glass14
a_ = sys.argv[sys.argv.index('--') + 1:]; out, want = os.path.abspath(a_[0]), a_[1:] or ['page', 'low']; os.makedirs(out, exist_ok=True); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; laid, facts = glass14.lay(os.environ.get('LIGHT') == '1'); [print('CHK', k, v) for k, v in facts.items()]
def skin(n, c, r): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
M = {'glass': skin('glass', (.62, .62, .58), .35), 'berry': skin('berry', (.46, .034, .034), .5), 'crown': skin('crown', (.105, .23, .07), .6), 'seed': skin('seed', (.8, .57, .24), .6), 'floor': skin('floor', (.6, .55, .48), .95)}; M['glass'].use_backface_culling = True
for n, (G, deco) in laid.items():
    for k, B in (('glass', G), *deco.items()): me = bpy.data.meshes.new(n); v = B.points(); me.from_pydata(np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1).tolist(), [], B.f); me.materials.append(M[k]); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(24)); o = bpy.data.objects.new(n + k, me); sc.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); bpy.context.object.data.materials.append(M['floor'])
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co
l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(l); l.rotation_euler = Vector((.74, -.04, .67)).to_track_quat('Z', 'Y').to_euler(); l.data.energy = 3.6; l.data.angle = .06; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .42, .46, 1)
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for g in pr.devices: g.use = g.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 14; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 1200, 675
mid = Vector((.75, -.75, .30)); V = {'page': ((0, -math.cos(math.radians(30)), math.sin(math.radians(30))), mid, 5.6), 'low': ((.55, -1., .22), mid, 5.0), 'side': ((-1., -.55, .45), mid, 5.0), 'above': ((0, -.05, 1), mid, 5.4), 'close': ((.25, -1, .5), Vector((.45, -1.1, .6)), 2.6), 'pair': ((.1, -1, .8), Vector((2.4, -1.1, .1)), 2.0)}
for n in want: d, aim, wide = V[n]; c.type = 'ORTHO'; c.ortho_scale = wide; d = Vector(d).normalized(); co.location = aim + d * 14; co.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sc.render.filepath = os.path.join(out, 'room_%s.png' % n); bpy.ops.render.render(write_still=True); print('CHK', n, '%.0fs' % (time.time() - t0), flush=True)
