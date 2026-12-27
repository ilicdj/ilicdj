"""blender -b --factory-startup -P look7.py -- <squirrel | frogs> <out dir>     a body in plain grey: from the front, from both sides, from above"""
import sys, os, math, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector, Matrix
what, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
if what == 'squirrel': import squirrel7; v, q = squirrel7.squirrel(.0105).mesh(); v = np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1); T, size, V = (-.2, 0, 1.05), 2.9, ((-90, 4), (-52, 14), (-128, 14), (-20, 8))
else: import frogs7; v, q = frogs7.frogs(.0100).mesh(); T, size, V = (0, 0, .95), 2.75, ((48, 12), (75, 10), (100, 8), (20, 30))
me = bpy.data.meshes.new('f'); me.from_pydata(v.tolist(), [], q.tolist()); me.update(); me.shade_smooth(); o = bpy.data.objects.new('f', me); sc.collection.objects.link(o)
m = bpy.data.materials.new('g'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.42, .43, .42, 1); b.inputs['Roughness'].default_value = .6; me.materials.append(m)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.type = 'ORTHO'; c.ortho_scale = size; T = Vector(T); l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); sc.collection.objects.link(l); l.data.energy = 3.2; l.data.angle = .3
if what == 'frogs': bpy.ops.mesh.primitive_plane_add(size=9); bpy.context.object.data.materials.append(m)
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.30, .31, .32, 1); sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = 760
for i, (az, el) in enumerate(V):
    a, e = math.radians(az), math.radians(el); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); co.location = T + 9 * d; co.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); a += math.radians(42); s = Vector((math.cos(a) * .75, math.sin(a) * .75, .66)); l.rotation_euler = s.to_track_quat('Z', 'Y').to_euler(); sc.render.filepath = os.path.join(out, '%s_%d.png' % (what, i)); bpy.ops.render.render(write_still=True)
print('CHK', what, len(q), 'faces %.0fs' % (time.time() - t0))
