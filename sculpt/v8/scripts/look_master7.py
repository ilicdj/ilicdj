"""blender -b --factory-startup -P look_master7.py -- <version 8 master.blend> <out dir>     the finished high-resolution sculpture from the side, to check what the page camera cannot show"""
import sys, os, math, time
import bpy, numpy as np
from mathutils import Vector, Matrix
f, out = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:2]); os.makedirs(out, exist_ok=True); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
with bpy.data.libraries.load(f) as (a, d): d.objects = ['still_high', 'still_glass', 'still_accents', 'door_high', 'wall_6', 'wall_7']
m = bpy.data.materials.new('p'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.66, .60, .50, 1); b.inputs['Roughness'].default_value = .9
for o in d.objects: sc.collection.objects.link(o); o.hide_render = o.hide_viewport = False; o.data.materials.clear(); o.data.materials.append(m)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.type = 'ORTHO'; c.clip_end = 200; W = lambda x, y, z: Vector((x, -z, y))                       # right, up, out of the wall
l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(l); a, e = math.radians(38), math.radians(22); l.rotation_euler = W(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)).to_track_quat('Z', 'Y').to_euler(); l.data.energy = 5.2; l.data.angle = .07; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.44, .43, .45, 1)
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for q in pr.devices: q.use = q.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = 1000
for n, (x, y, z), s, az, el in (('kunai_side', (7.3, -99.1, .6), 3.6, -66, 6), ('kunai_right', (7.3, -98.9, .6), 3.6, 56, 12), ('frogs_left', (-1.3, -108.6, .8), 5.0, -48, 14), ('frogs_right', (-1.0, -109.0, .8), 4.4, 40, 24), ('squirrel_side', (1.9, -98.4, .6), 4.0, 48, 6)):
    a, e = math.radians(az), math.radians(el); d = W(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)); X = Vector((0, 0, 1)).cross(d).normalized(); c.ortho_scale = s; co.matrix_world = Matrix.Translation(W(x, y, z) + 25 * d) @ Matrix((X, d.cross(X), d)).transposed().to_4x4(); sc.render.filepath = os.path.join(out, n + '.png'); bpy.ops.render.render(write_still=True)
print('CHK master seen from the side %.0fs' % (time.time() - t0))
