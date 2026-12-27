"""blender -b --factory-startup -P look13.py -- <master.blend> <out dir> [view ...]     the lamp in plain grey, without its light, on the plaster that carries it. To judge the form before any glow
Views: front, quarter, side (a level look along the wall), seat (the edge that meets the plaster), hole"""
import sys, os, math, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lamp13
a_ = sys.argv[sys.argv.index('--') + 1:]; f, out, want = os.path.abspath(a_[0]), os.path.abspath(a_[1]), a_[2:] or ['front', 'quarter', 'side', 'seat', 'hole']; os.makedirs(out, exist_ok=True); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
with bpy.data.libraries.load(f) as (a, d): d.objects = ['wall_5', 'wall_6']
def skin(name, colour, rough): m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*colour, 1); b.inputs['Roughness'].default_value = rough; return m
def dress(o, m): o.data.materials.clear(); o.data.materials.append(m); sc.collection.objects.link(o) if o.name not in sc.collection.objects else None
clay = skin('clay', (.62, .6, .56), .95); [dress(o, clay) for o in d.objects]; grey, dark = skin('grey', (.42, .42, .42), .16), skin('dark', (.25, .25, .25), .5); s, m = lamp13.build(bpy); dress(s, grey); dress(m, dark)
D, (x, y) = lamp13.DIAMETER, lamp13.CENTRE; mid = Vector((x, -.18 * D, y)); c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.clip_end = 200
az, el = math.radians(58), math.radians(25); l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(l); l.rotation_euler = Vector((math.cos(az) * math.cos(el), -math.sin(el), math.sin(az) * math.cos(el))).to_track_quat('Z', 'Y').to_euler(); l.data.energy = 3.4; l.data.angle = .1
p = bpy.data.lights.new('w', 'AREA'); p.shape = 'RECTANGLE'; p.size, p.size_y, p.energy = 9, 13, 900; w = bpy.data.objects.new('w', p); sc.collection.objects.link(w); w.location = mid + Vector((9, -13, 13)); w.rotation_euler = (w.location - mid).to_track_quat('Z', 'Y').to_euler()
q = bpy.data.worlds.new('w'); sc.world = q; q.use_nodes = True; q.node_tree.nodes['Background'].inputs[0].default_value = (.34, .34, .36, 1); sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for g in pr.devices: g.use = g.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = 760
VIEWS = {'front': ((0, -30, 0), mid, 11), 'quarter': ((15, -17, -3), mid, 13), 'side': ((30, -.30 * D, 0), mid + Vector((0, .02, 0)), 11), 'seat': ((14, -4.2, 9), Vector((x + .62 * .5 * D, -.12 * D, y + .62 * .5 * D)), 4.2), 'hole': ((7, -16, 5), mid, 4.6)}
for n in want: a, aim, fov = VIEWS[n]; co.location = mid + Vector(a); co.location.y = a[1]; co.rotation_euler = (co.location - aim).to_track_quat('Z', 'Y').to_euler(); c.angle = math.radians(fov); sc.render.filepath = os.path.join(out, 'form_%s.png' % n); bpy.ops.render.render(write_still=True); print('CHK', n, '%.0fs' % (time.time() - t0), flush=True)
