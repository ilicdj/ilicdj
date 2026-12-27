"""blender -b --factory-startup -P look9.py -- <out dir> <vscode | dash> [coarseness]     a scene before it is fused, from the front, in the light it has on the page"""
import sys, os, math, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from scenes9 import *
from mathutils import Vector
a_ = sys.argv[sys.argv.index('--') + 1:]; out, name, fine = os.path.abspath(a_[0]), a_[1], float(a_[2]) if len(a_) > 2 else 1.6; os.makedirs(out, exist_ok=True); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); M = Clay()
dash9(M, fine) if name == 'dash' else vscode9(M); print('CHK built %.0fs' % (time.time() - t0)); sc = bpy.context.scene; m = bpy.data.materials.new('p'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.70, .67, .61, 1); b.inputs['Roughness'].default_value = .95
def add(n, v, f, flat=.8): o = bpy.data.objects.new(n, to_mesh(n, v, f)); sc.collection.objects.link(o); o.data.materials.append(m); o.data.shade_smooth()
add('clay', np.vstack(M.v), np.vstack(M.f)); M.crisp.n and add('crisp', np.vstack(M.crisp.v), np.vstack(M.crisp.f)); M._fine is not None and M._fine.n and add('fine', np.vstack(M._fine.v), np.vstack(M._fine.f)); [add('apart', v, np.asarray(f)) for v, f, _ in getattr(M, 'apart', [])]
for v, f, _ in getattr(M, 'apart', []): print('CHK body', len(f), v.min(0).round(2), v.max(0).round(2))
bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(m); c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.type = 'ORTHO'; c.clip_end = 100
az, el = (120, 31) if name == 'dash' else (152, 24); a, e = math.radians(az), math.radians(el); l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(l); l.rotation_euler = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler(); l.data.energy = 3.6; l.data.angle = .1
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .5, .52, 1); sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'
ONLY = os.environ.get('ONLY', '').split(','); VIEWS = ((('patch', -2.6, -.8, 12.5, 1250, 1150), ('seal', -3.3, 2.7, 5.4, 1100, 900), ('whale', -1.8, -3.0, 7.4, 1250, 950)) if name == 'dash' else (('logo', 0, -.4, 8.2, 1100, 1000),))
for n, x, y, s, rw, rh in [q for q in VIEWS if ONLY == [''] or q[0] in ONLY]: c.ortho_scale = s; co.location = (x, y, 30); sc.render.resolution_x, sc.render.resolution_y = rw, rh; sc.render.filepath = os.path.join(out, 'look_%s.png' % n); bpy.ops.render.render(write_still=True)
print('CHK done %.0fs' % (time.time() - t0))
