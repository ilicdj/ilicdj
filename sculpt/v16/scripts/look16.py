"""blender -b --factory-startup -P look16.py -- <folder with bands 8 and 9 without the arrow> <out dir> [view ...]     the arrow alone in plain clay on a flat ground, in the light of its hour, to judge the form
Views: front, side, colour"""
import os, sys, math, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
import arrow16
bands, out, *want = sys.argv[sys.argv.index('--') + 1:]; want = want or ['front']; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; v, f = arrow16.mesh(bands); print('CHK arrow', len(v), 'points', len(f), 'faces', v.min(0).round(3), v.max(0).round(3), '%.0fs' % (time.time() - t0), flush=True)
me = bpy.data.meshes.new('a'); me.from_pydata(np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1).tolist(), [], f.tolist()); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(50)); a = bpy.data.objects.new('a', me); sc.collection.objects.link(a); m = bpy.data.materials.new('clay'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.66, .61, .54, 1); b.inputs['Roughness'].default_value = .95; me.materials.append(m)
bpy.ops.mesh.primitive_plane_add(size=12, location=(0, -.05, 0), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(m); c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co
if 'colour' in want: q, r = arrow16.picture(); print('CHK picture', q.shape, r); h_, w_ = q.shape[:2]; i_ = bpy.data.images.new('p', w_, h_, alpha=True); i_.colorspace_settings.name = 'Non-Color'; i_.alpha_mode = 'CHANNEL_PACKED'; i_.pixels.foreach_set(q[::-1].astype(np.float32).ravel()); i_.filepath_raw = os.path.join(os.path.abspath(out), 'arrow_colour.png'); i_.file_format = 'PNG'; i_.save()
az, el = math.radians(38), math.radians(21); l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(l); l.rotation_euler = Vector((math.cos(az) * math.cos(el), -math.sin(el), math.sin(az) * math.cos(el))).to_track_quat('Z', 'Y').to_euler(); l.data.energy = 5.; l.data.angle = .07; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.36, .36, .38, 1)
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for g in pr.devices: g.use = g.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 1500, 1000
for n, (d, wide) in {'front': ((0, -1, 0), 2.9), 'side': ((.75, -.6, -.25), 2.6)}.items():
    if n in want: d = Vector(d).normalized(); c.type = 'ORTHO'; c.ortho_scale = wide; co.location = d * 9; co.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sc.render.filepath = os.path.join(os.path.abspath(out), 'arrow_%s.png' % n); bpy.ops.render.render(write_still=True); print('CHK', n, '%.0fs' % (time.time() - t0), flush=True)
