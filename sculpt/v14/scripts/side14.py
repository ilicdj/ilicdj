"""blender -b --factory-startup -P side14.py -- <version 14 master.blend> <out.png> [colour]     the glass in the finished relief, seen from the side and from below its rim: thickness, and what it stands on"""
import bpy, sys, os, math, time
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
with bpy.data.libraries.load(os.path.abspath(a[0])) as (s, d): d.objects = [n for n in s.objects if n in ('still_high', 'still_glass', 'still_accents') or n.startswith('wall_')]
def skin(n, c, r): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
clay, glass = skin('clay', (.62, .58, .52), .95), skin('glass', (.50, .53, .50), .22); ink = {2: skin('crown', (.105, .23, .07), .6), 6: skin('berry', (.46, .034, .034), .5), 7: skin('seed', (.8, .57, .24), .6), 8: clay, 10: clay}
for o in d.objects:
    sc.collection.objects.link(o); me = o.data
    if o.name == 'still_accents':
        u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['mask'].data.foreach_get('uv', u); r = np.round(u[::2] * 16).astype(int); st = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', st); me.materials.clear(); ids = sorted(ink); [me.materials.append(ink[i] if len(a) > 2 else clay) for i in ids]; me.polygons.foreach_set('material_index', np.array([ids.index(i) for i in r[st]], np.int32))
    else: me.materials.clear(); me.materials.append(glass if o.name == 'still_glass' else clay)
at = ((-6.25, -.55, -108.85), (.78, -.80, -.02), 13) if os.environ.get('AT') is None else eval(os.environ['AT']); aim = Vector(at[0]); d = Vector(at[1]).normalized(); c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.angle = math.radians(at[2]); co.location = aim + d * 15.5; co.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
az, el = math.radians(38), math.radians(24); l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(l); l.rotation_euler = Vector((math.cos(az) * math.cos(el), -math.sin(el), math.sin(az) * math.cos(el))).to_track_quat('Z', 'Y').to_euler(); l.data.energy = 3.2; l.data.color = (1, .86, .66); l.data.angle = .05; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.36, .37, .42, 1)
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for g in pr.devices: g.use = g.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 1600, 900; sc.render.filepath = os.path.abspath(a[1]); bpy.ops.render.render(write_still=True); print('CHK side view %.0fs' % (time.time() - t0))
