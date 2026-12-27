"""blender -b --factory-startup -P look12.py -- <version 11 master.blend> <out dir> <still | dash> [coarseness]     a new animal in the finished high-resolution scene, in the light its place has on the page"""
import sys, os, math, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
import parts12
a_ = sys.argv[sys.argv.index('--') + 1:]; f, out, scene, fine = os.path.abspath(a_[0]), os.path.abspath(a_[1]), a_[2], float(a_[3]) if len(a_) > 3 else 1.2; os.makedirs(out, exist_ok=True); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
with bpy.data.libraries.load(f) as (a, d): d.objects = [scene + '_high']
me = d.objects[0].data; v = parts12.points(me); gone = parts12.find(me, scene); print('CHK old', int(gone.sum()), 'points', v[gone].min(0).round(2), v[gone].max(0).round(2), '%.0fs' % (time.time() - t0)); X0, X1, Y0, Y1 = (-7.5, 1.5, -.2, 9) if scene == 'dash' else (-3.6, 6.2, 2.4, 9)
t = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', t); t = t.reshape(-1, 3); near = (v[:, 0] > X0) & (v[:, 0] < X1) & (v[:, 1] > Y0) & (v[:, 1] < Y1) & ~gone; t = t[near[t].all(1)]; use = np.unique(t); new = np.full(len(v), -1); new[use] = np.arange(len(use))
m = bpy.data.materials.new('p'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.62, .595, .545, 1); b.inputs['Roughness'].default_value = .95
def add(n, v, f): me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], np.asarray(f).tolist()); q = bpy.data.objects.new(n, me); sc.collection.objects.link(q); me.materials.append(m); me.shade_smooth()
add('rest', v[use], new[t]); s, q = parts12.make(scene, fine); add('animal', s, q); print('CHK new', len(s), 'points', s.min(0).round(2), s.max(0).round(2), '%.0fs' % (time.time() - t0)); bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(m)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.type = 'ORTHO'; c.clip_end = 100; az, el = (math.radians(k) for k in ((120, 31) if scene == 'dash' else (46, 21))); l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(l); l.rotation_euler = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))).to_track_quat('Z', 'Y').to_euler(); l.data.energy = 4.; l.data.angle = .08
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.38, .38, .40, 1); sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; lo, hi = s.min(0), s.max(0); mid = (lo + hi) / 2
for n, x, y, z, rw, rh in ((scene + '12', mid[0], mid[1], (hi[0] - lo[0]) * 1.18, 1150, 900 if scene == 'dash' else 760), (scene + '12_face', *((-2.1, 3.66, 1.9) if scene == 'dash' else (2.15, 5.75, 1.25)), 900, 900)): c.ortho_scale = z; co.location = (x, y, 30); sc.render.resolution_x, sc.render.resolution_y = rw, rh; sc.render.filepath = os.path.join(out, n + '.png'); bpy.ops.render.render(write_still=True)
print('CHK done %.0fs' % (time.time() - t0))
