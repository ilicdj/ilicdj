"""What both stills share: the plaster of the wall, the little bird, light and camera. Wall = XY, out of the wall = +Z, in wall units.

The marks in the plaster are those of the website (fresco_trowel, fresco_grain), so a still looks like a piece cut out of the wall.
The bird is the wren that sits beside the whale (sculpt/v6/scripts/birds5.py), in another pose."""
import sys, os, math, inspect
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'v6', 'scripts'), os.path.join(ROOT, 'v13', 'scripts')]
import bpy, numpy as np
from mathutils import Vector
from clay3 import *
import birds5

PLASTER = (.686, .638, .571)                             # '#d8d1c7' of wall.config.ts, linear
TEXTURES = os.path.join(ROOT, 'fresco', 'build', 'tex')  # made by sculpt/fresco/scripts/craft.py


# ---------------------------------------------------------------- the bird
def bird(M, p, s, d, z, pitch, yaw, roll=0., tilt=-4., tail=(122, 1.12, 20, 5, .100), head=(.64, 1.66), loose=1.5, seed=23, legs=(-.10, .18)):
    """The wren. `roll` lays its head on one side, in degrees: birds5 has no word for that, so the line that says where the head points gets one more."""
    code = inspect.getsource(birds5.bird5); mark = 'H = np.array([*head, .52]); at_ ='; assert code.count(mark) == 1
    code = code.replace(mark, 'H = np.array([*head, .52]); ro_ = RAD(%r); sd, upv = sd * math.cos(ro_) + upv * math.sin(ro_), upv * math.cos(ro_) - sd * math.sin(ro_); at_ =' % float(roll))
    # Its eye is an object of its own, dark like that of the seal, so that one sees where it looks. A soft lid takes the place of the brow: the bird is calm, only curious
    mark = "M.fine.ball(F(*(E + sd * sg * .012)), s * .044 * hr, n=18)"; assert code.count(mark) == 1; code = code.replace(mark, "M.eyes = getattr(M, 'eyes', []) + [(F(*(E + sd * sg * .014)), s * .046 * hr)]")
    mark = "M.tube(F(*B.T), s * .015 * (1 - .7 * t_[:, 0] ** 2), seg=8)"; assert code.count(mark) == 1; code = code.replace(mark, "M.ball(F(*(E + hr * (.050 * upv - .010 * D) - sd * sg * .006)), (.088 * s * hr, .034 * s * hr, .046 * s * hr), n=20)")
    room = dict(vars(birds5)); exec(code, room)
    return room['bird5'](M, p, s, d, tilt, z, seed, [(-.80, 1.02, .08), (-.66, .98, .22), (-.40, .92, .40), (-.02, .96, .52), (.28, 1.12, .50), (.46, 1.32, .42), (.54, 1.46, .36)],
                         (.24, 1.00, .47), head, 1.10, pitch, yaw, (.33, .72, -9), 'open', 0, tail, dict(at=(.20, 1.32), turn=16, k=.70), legs, .40, .9, loose)


def solid(name, M, voxel=.014, smooth=8):
    """One clay body from many masses, with the crisp parts (feathers, bill, eye) laid on it untouched."""
    ob = bpy.data.objects.new(name, to_mesh(name, np.vstack(M.v), np.vstack(M.f))); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; me = evaluated(ob); bpy.data.objects.remove(ob); v, e, n = read_mesh(me); deg = np.bincount(e.ravel(), minlength=len(v)).astype(float)
    for _ in range(smooth): L = laplace(v, e, deg); v += L * (.10 + .45 * np.clip((L * n).sum(1) / voxel * 5, 0, 1))[:, None]
    out = Soup(); out.add(v, faces(me)); bpy.data.meshes.remove(me)
    for q in (getattr(M, 'crisp', None), M._fine):
        if q is not None and q.n: out.add(np.vstack(q.v), np.vstack(q.f))
    ob = bpy.data.objects.new(name, to_mesh(name, np.vstack(out.v), np.vstack(out.f))); bpy.context.scene.collection.objects.link(ob); ob.data.shade_smooth()
    for p, r in getattr(M, 'eyes', []): q = Soup(); q.ball(np.ravel(p), r, n=24); o = bpy.data.objects.new(name + ' eye', to_mesh('eye', np.vstack(q.v), np.vstack(q.f))); bpy.context.scene.collection.objects.link(o); o.data.shade_smooth(); o.data.materials.append(clay('eye', (.075, .060, .048), .38))
    return ob


# ---------------------------------------------------------------- the plaster
def picture(name):
    im = bpy.data.images.load(os.path.join(TEXTURES, name + '.png')); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1, :, :3]


def sample(a, x, y, wrap):
    """a[row, column] at pixel positions, bilinear."""
    h, w = a.shape[:2]; f = (lambda i, n: i % n) if wrap else (lambda i, n: np.clip(i, 0, n - 1)); i, j = np.floor(y).astype(int), np.floor(x).astype(int); u, v = (y - i)[..., None], (x - j)[..., None]
    return (a[f(i, h), f(j, w)] * (1 - v) + a[f(i, h), f(j + 1, w)] * v) * (1 - u) + (a[f(i + 1, h), f(j, w)] * (1 - v) + a[f(i + 1, h), f(j + 1, w)] * v) * u


def marks(w, h, ppu, at, trowel=.88, grain=.34, coarse=.30):
    """Slopes (x, y) and hollows of a piece of plaster of w x h units. `at`: its upper left corner on the website's wall, y downwards."""
    T, G = picture('fresco_trowel'), picture('fresco_grain'); X, Y = np.meshgrid((np.arange(int(w * ppu)) + .5) / ppu, (np.arange(int(h * ppu)) + .5) / ppu); un = lambda q: (lambda s: s * np.abs(s))(q * 2 - 1); tp, gp = T.shape[1] / 30, G.shape[1] / 8
    t = sample(T, (X + at[0] + 15) * tp - .5, (Y + at[1]) * tp - .5, False); g = sample(G, (X + at[0]) * gp - .5, (Y + at[1]) * gp - .5, True); c = sample(G, (X * .37 + 3.1) * gp - .5, (Y * .37 + 5.3) * gp - .5, True)
    n = un(t[..., :2]) * trowel + un(g[..., :2]) * grain + un(c[..., :2]) * coarse; return n.astype(np.float32), ((t[..., 2] - .5) * .5 + (g[..., 2] - .5) * .5).astype(np.float32)


def image(name, a):
    h, w = a.shape[:2]; q = np.ones((h, w, 4), np.float32); q[..., :3] = a; m = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True, is_data=True); m.colorspace_settings.name = 'Non-Color'; m.pixels.foreach_set(q[::-1].ravel()); m.pack(); return m


def clay(name, colour=PLASTER, rough=.92, normal=None, attribute=None, strength=1.):
    """Matt plaster. normal: a packed picture of slopes on uv map 'wall'. attribute: a colour of each point instead of one for all."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*colour, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .2
    if attribute: a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = attribute; t.links.new(a.outputs['Color'], b.inputs['Base Color'])
    if normal is not None: i = t.nodes.new('ShaderNodeTexImage'); i.image = normal; u = t.nodes.new('ShaderNodeUVMap'); u.uv_map = 'wall'; t.links.new(u.outputs[0], i.inputs[0]); n = t.nodes.new('ShaderNodeNormalMap'); n.uv_map = 'wall'; n.inputs['Strength'].default_value = strength; t.links.new(i.outputs[0], n.inputs['Color']); t.links.new(n.outputs[0], b.inputs['Normal'])
    return m


def speckle(m, size=38., deep=.012):
    """Fine sand on a sculpted body, as the website lays it over every form."""
    t = m.node_tree; b = t.nodes['Principled BSDF']; g = t.nodes.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value = size; g.inputs['Detail'].default_value = 3; c = t.nodes.new('ShaderNodeNewGeometry'); t.links.new(c.outputs['Position'], g.inputs['Vector']); u = t.nodes.new('ShaderNodeBump'); u.inputs['Distance'].default_value = deep; u.inputs['Strength'].default_value = .8; t.links.new(g.outputs['Fac' if 'Fac' in g.outputs else 0], u.inputs['Height']); t.links.new(u.outputs[0], b.inputs['Normal']); return m


def field(name, Z, w, h, colour=None):
    """A height field Z[row, column], rows downwards, w x h units around the origin, with uv map 'wall'."""
    r, c = Z.shape; x, y = np.linspace(-w / 2, w / 2, c), np.linspace(h / 2, -h / 2, r); X, Y = np.meshgrid(x, y); i = np.arange(r * c).reshape(r, c); f = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4); me = bpy.data.meshes.new(name)
    me.vertices.add(r * c); me.vertices.foreach_set('co', np.stack([X, Y, Z], -1).astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
    uv = np.stack([(X + w / 2) / w, (Y + h / 2) / h], -1).reshape(-1, 2)[f.ravel()]; me.uv_layers.new(name='wall').data.foreach_set('uv', uv.astype(np.float32).ravel())
    if colour is not None: q = np.ones((r * c, 4), np.float32); q[:, :3] = colour.reshape(-1, 3); me.color_attributes.new('tone', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', q.ravel())
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob


# ---------------------------------------------------------------- light and camera
# sun: azimuth, elevation, colour, strength, apparent size in radians. sky: colour, strength
LIGHT = {'corner': ((150, 33, (1., .945, .865), 3.35, .10), ((.80, .885, 1.), .50)),      # early, from the upper left, like the first view of the wall
         'lamp': ((57, 31, (1., .945, .875), 2.45, .16), ((.775, .875, 1.), .66))}        # late, from the right where the sun stands beside the guitar, but behind thin cloud


def studio(sun, sky, w, h, ppu, samples=96, distance=41.4, aim=(0, 0)):
    """The camera stands as far away as on the website and looks straight at the wall."""
    sc = bpy.context.scene; az, el = math.radians(sun[0]), math.radians(sun[1]); way = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))); l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(l); l.rotation_euler = way.to_track_quat('Z', 'Y').to_euler(); l.data.color = sun[2]; l.data.energy = sun[3]; l.data.angle = sun[4]; l.visible_glossy = False
    q = bpy.data.worlds.new('sky'); sc.world = q; q.use_nodes = True; b = q.node_tree.nodes['Background']; b.inputs[0].default_value = (*sky[0], 1); b.inputs[1].default_value = sky[1]
    c = bpy.data.cameras.new('eye'); e = bpy.data.objects.new('eye', c); sc.collection.objects.link(e); sc.camera = e; e.location = (*aim, distance); c.sensor_fit = 'HORIZONTAL'; c.angle = 2 * math.atan(w / 2 / distance); c.clip_end = 200
    sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for g in pr.devices: g.use = g.type == 'OPTIX'
    sc.cycles.device = 'GPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = round(w * ppu), round(h * ppu); return way


def shoot(path): sc = bpy.context.scene; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '16'; sc.render.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True)


def look(x, y, w):
    """A close look at one place, to judge a face."""
    sc = bpy.context.scene; e = sc.camera; e.location.x, e.location.y = x, y; e.data.angle = 2 * math.atan(w / 2 / e.location.z); sc.render.resolution_x = sc.render.resolution_y = 700
