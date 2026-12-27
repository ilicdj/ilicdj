"""blender -b --factory-startup -P gbuffer.py -- <master.blend> <build dir> [first] [last]
Photographs the whole wall straight from the front, band by band, from the high-resolution sculptures.
Every pixel keeps what a moving light needs to know and nothing that belongs to one particular light:

    n    wall-space normal          x right, y up, z out of the wall
    z    height above the wall
    sky  light received from an even sky, 1 = a bare flat wall. Occlusion with its bounces, no sun.
    fz, fsky   the same two with the coloured parts in front (only bands that contain them)

With CLEAR=1 the strawberry glass and its print are left out, see sculpt/v15.
The master is opened read-only. Nothing is written outside <build dir>."""
import sys, os, math, time
import bpy, numpy as np
from mathutils import Matrix, Vector
import OpenImageIO as oiio

a_ = sys.argv[sys.argv.index('--') + 1:]
master, OUT = (os.path.abspath(q) for q in a_[:2])
os.makedirs(OUT, exist_ok=True)
PPU, WIDTH, HEIGHT, BAND = int(os.environ.get('PPU', 64)), 30.0, 133.8, 12.0          # pixels per wall unit; wall size; height of one band
NIGHT = os.environ.get('NIGHT') == '1'                   # one sharper photograph of the painted night instead of the bands
COUNT = math.ceil(HEIGHT / BAND)
first, last = (int(a_[2]), int(a_[3])) if len(a_) > 3 else (0, COUNT - 1)
SPP = int(os.environ.get('SPP', 64)); ALB, SKY, REACH = .8, 1.0, 3.0
t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=master)
sc = bpy.context.scene
C = {c.name[:2]: c for c in bpy.data.collections}
C['05'].hide_render = C['05'].hide_viewport = False
for o in C['06'].objects: o.hide_render = True
CLEAR = os.environ.get('CLEAR') == '1'                   # the strawberry glass is clear: light reaches the plaster under it. So it is not in the photograph at all, nor is its print
if CLEAR:
    import bmesh
    for o in [o for o in C['02'].objects if o.name.startswith('still_glass')]: C['02'].objects.unlink(o)
    me = bpy.data.objects['still_accents'].data; li, u, r = np.empty(len(me.loops), np.int32), np.empty(len(me.loops) * 2, np.float32), np.zeros(len(me.vertices), int); me.loops.foreach_get('vertex_index', li); me.uv_layers['mask'].data.foreach_get('uv', u); r[li] = np.round(u[::2] * 16).astype(int); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.flatnonzero(np.isin(r, (2, 6, 7))).tolist()], context='VERTS'); bm.to_mesh(me); bm.free(); print('CHK glass and print are out of the picture')
accents = list(C['02'].objects); wall = list(C['04'].objects); high = list(C['05'].objects)
for o in list(C['01'].objects) + list(C['03'].objects): o.hide_render = True     # the light versions stay out

w = bpy.data.materials.new('white'); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
df = nt.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = (ALB, ALB, ALB, 1)
ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(df.outputs[0], ou.inputs[0])
vl = sc.view_layers[0]; vl.material_override = w
wd = bpy.data.worlds.new('sky'); wd.use_nodes = True; sc.world = wd
bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = SKY
c = bpy.data.cameras.new('front'); co = bpy.data.objects.new('front', c); sc.collection.objects.link(co)
c.type = 'ORTHO'; c.clip_end = 100; sc.camera = co; UP = Matrix.Rotation(math.radians(90), 4, 'X')
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences
try:
    pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for q in pr.devices: q.use = q.type == 'OPTIX'
    sc.cycles.device = 'GPU'
except Exception as e: print('CHK no gpu', e)
sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
sc.cycles.max_bounces = sc.cycles.diffuse_bounces = 3; sc.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; sc.cycles.filter_width = 1.3
sc.view_settings.view_transform = 'Raw' if 'Raw' in [q.identifier for q in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
for q in ('normal', 'position'): setattr(vl, 'use_pass_' + q, True)
im = sc.render.image_settings
try: im.media_type = 'MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'
bpy.context.view_layer.update()


def span(o): q = np.array([o.matrix_world @ Vector(k) for k in o.bound_box]); return q[:, 2].min(), q[:, 2].max()


SPAN = {o.name: span(o) for o in accents + wall + high}


def shot(tag):
    f = os.path.join(OUT, 'tmp_%s_%d.exr' % (tag, os.getpid())); sc.render.filepath = f; bpy.ops.render.render(write_still=True)
    I = oiio.ImageInput.open(f); P = {}; k = 0
    while I.seek_subimage(k, 0):
        sp = I.spec(); px = np.asarray(I.read_image(k, 0, 0, sp.nchannels, oiio.FLOAT)).reshape(sp.height, sp.width, -1)
        for j, n in enumerate(sp.channelnames): P[n] = px[..., j]
        k += 1
    I.close(); os.remove(f)
    g = lambda key, ch: next(v for n, v in P.items() if key in n and n.endswith('.' + ch))
    n = np.stack([g('Normal', 'X'), g('Normal', 'Z'), -g('Normal', 'Y')], -1)
    sky = next(v for n_, v in P.items() if 'Combined' in n_ and n_.endswith('.R')) / (ALB * SKY)
    return n, -g('Position', 'Y'), sky


for k in ([99] if NIGHT else range(first, last + 1)):
    t1 = time.time(); top = -126.0 if NIGHT else -k * BAND; low = -133.8 if NIGHT else max(-HEIGHT, top - BAND); W_, H_ = int(WIDTH * PPU), int(round((top - low) * PPU))
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W_, H_, 100
    c.ortho_scale = max(W_, H_) / PPU; co.matrix_world = Matrix.Translation((0, -40, (top + low) / 2)) @ UP
    near = lambda o: SPAN[o.name][1] > low - REACH and SPAN[o.name][0] < top + REACH
    for o in accents + wall + high: o.hide_render = not near(o)
    has = [o for o in accents if SPAN[o.name][1] > low and SPAN[o.name][0] < top]
    for o in accents: o.visible_camera = False
    n, z, sky = shot('p'); d = dict(n=n.astype(np.float16), z=z.astype(np.float16), sky=sky.astype(np.float16))
    if has:
        for o in accents: o.visible_camera = True
        _, fz, fs = shot('f'); d.update(fz=fz.astype(np.float16), fsky=fs.astype(np.float16))
    np.savez(os.path.join(OUT, 'band_%02d.npz' % k), **d)
    print('CHK band %d  y %.1f..%.1f  %dx%d  sky %.2f %.2f %.2f  z max %.2f  tilt %.3f  accents %d  %.0fs' % (k, top, low, W_, H_, *np.percentile(sky, (1, 50, 99)), z.max(), np.hypot(n[..., 0], n[..., 1]).mean(), len(has), time.time() - t1), flush=True)
print('CHK done %.0fs' % (time.time() - t0))
