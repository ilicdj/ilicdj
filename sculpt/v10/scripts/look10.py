"""blender -b --factory-startup -P look10.py -- <version 9 master.blend> <out dir> [coarseness]     the new seal in the finished high-resolution scene, in the light of the page"""
import sys, os, math, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from seal10 import mesh, limb
import parts10
a_ = sys.argv[sys.argv.index('--') + 1:]; f, out, fine = os.path.abspath(a_[0]), os.path.abspath(a_[1]), float(a_[2]) if len(a_) > 2 else 1.2; os.makedirs(out, exist_ok=True); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
with bpy.data.libraries.load(f) as (a, d): d.objects = ['dash_high']
o = d.objects[0]; me = o.data; v = parts10.points(me); gone = parts10.find(me); print('CHK old seal', int(gone.sum()), 'points', v[gone].min(0).round(2), v[gone].max(0).round(2), '%.0fs' % (time.time() - t0))
t = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', t); t = t.reshape(-1, 3); near = (v[:, 0] > -7.5) & (v[:, 0] < 1.5) & (v[:, 1] > -.2) & ~gone; t = t[near[t].all(1)]; use = np.unique(t); new = np.full(len(v), -1); new[use] = np.arange(len(use))
m = bpy.data.materials.new('p'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.62, .595, .545, 1); b.inputs['Roughness'].default_value = .95
def add(n, v, f): me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], np.asarray(f).tolist()); q = bpy.data.objects.new(n, me); sc.collection.objects.link(q); me.materials.append(m); me.shade_smooth()
add('rest', v[use], new[t]); s, q = mesh(*limb(), h=.0125 * fine); add('seal', s, q); print('CHK new seal', len(s), 'points', s.min(0).round(2), s.max(0).round(2), '%.0fs' % (time.time() - t0)); bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(m)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.type = 'ORTHO'; c.clip_end = 100; az, el = math.radians(120), math.radians(31); l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(l); l.rotation_euler = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))).to_track_quat('Z', 'Y').to_euler(); l.data.energy = 4.0; l.data.angle = .08
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.38, .38, .40, 1); sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'
for n, x, y, z, rw, rh in (('seal10', -3.4, 2.9, 5.2, 1150, 860), ('face10', -2.33, 3.62, 1.9, 900, 900)): c.ortho_scale = z; co.location = (x, y, 30); sc.render.resolution_x, sc.render.resolution_y = rw, rh; sc.render.filepath = os.path.join(out, n + '.png'); bpy.ops.render.render(write_still=True)
print('CHK done %.0fs' % (time.time() - t0))
