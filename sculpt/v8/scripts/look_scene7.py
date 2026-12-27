"""blender -b --factory-startup -P look_scene7.py -- <out dir> [front | oblique]     the bench before it is fused: through the page camera, or from the sides to check contact"""
import sys, os, math, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scenes7 import *
from mathutils import Vector
out, mode = (sys.argv[sys.argv.index('--') + 1:] + ['front'])[:2]; os.makedirs(out, exist_ok=True); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); M = Clay(); still7(M); sc = bpy.context.scene
def mat(n, c): w = bpy.data.materials.new(n); w.use_nodes = True; b = w.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .9; return w
clay = mat('p', (.68, .62, .52))
def add(n, v, f, m=clay): o = bpy.data.objects.new(n, to_mesh(n, v, f)); sc.collection.objects.link(o); o.data.materials.append(m); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=.7)
add('clay', np.vstack(M.v), np.vstack(M.f)); add('crisp', np.vstack(M.crisp.v), np.vstack(M.crisp.f)); [add('apart', v, np.asarray(f)) for v, f, _ in M.apart]
for k, s in M.acc.items(): add(k, np.vstack(s.v), np.vstack(s.f), mat(k, {'straw': (.62, .5, .32), 'band': (.4, .10, .09)}.get(k, (.60, .55, .47))))
bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(clay); c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.clip_end = 200
l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(l); a, e = RAD(38), RAD(19.5); l.rotation_euler = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler(); l.data.energy = 5.5; l.data.angle = .07; wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.42, .42, .46, 1)
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'
def shoot(n, w, h): sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = os.path.join(out, n + '.png'); bpy.ops.render.render(write_still=True)
if mode == 'front':
    d = 33.4; c.lens_unit = 'FOV'; c.sensor_fit = 'VERTICAL'; co.location = (-.16, 0, d); H = 12.97
    for n, x, y, s in (('page', -.16, 0, H), ('headband', 5.7, 3.45, 5.3), ('frogs', -1.0, -2.8, 3.7), ('squirrel', 1.25, 4.95, 3.6)): c.angle = 2 * math.atan(s / 2 / d); r = 1440 / 810 if n == 'page' else 1.; c.shift_x, c.shift_y = (x + .16) / s, y / s; shoot(n, int(800 * r), 800) if r == 1 else shoot(n, 1440, 810)
else:
    c.type = 'ORTHO'
    for n, T, s, az, el in (('kunai_side', (5.8, 4.4, .4), 3.0, -66, 6), ('kunai_right', (5.8, 4.6, .4), 3.0, 58, 12), ('frogs_left', (-1.1, -3.0, .6), 4.2, -48, 12), ('frogs_right', (-1.1, -3.0, .6), 4.2, 42, 18), ('squirrel_side', (1.4, 5.0, .4), 3.4, 48, 5)): a, e = RAD(az), RAD(el); d = Vector((math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))); c.ortho_scale = s; co.location = Vector(T) + 20 * d; z = d; x = Vector((0, 1, 0)).cross(z).normalized(); y = z.cross(x); from mathutils import Matrix; co.matrix_world = Matrix.Translation(co.location) @ Matrix((x, y, z)).transposed().to_4x4(); shoot(n, 760, 760)
print('CHK', mode, '%.0fs' % (time.time() - t0))
