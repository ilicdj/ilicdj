"""-- <master.blend> <out dir> <heights, e.g. 0,.2,.4,.6,.8,1> <item> [item ...]
Relief lighting states. The whole wall is flattened towards its own plane by one factor, exactly as a vertex shader would do it, and photographed from the front under one fixed soft light.
Every texture on the wall is a front view, so the picture taken through the item's own UV frame IS its lighting texture. White diffuse only: no colour, no gloss, nothing that depends on the viewer.
The value stored is light received / light received by a bare flat wall, so 1.0 means 'calm wall' in every state."""
import sys, os, json, math, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector
from wall_lib import *
from layout3 import *
from relief import *
a_ = sys.argv[sys.argv.index('--') + 1:]; master, D = a_[:2]; HS = [float(q) for q in a_[2].split(',')]; items = a_[3:]; A = 2048; t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=master); sc = bpy.context.scene; plan = json.load(open(os.path.join(D, 'plan.json'))); UP = Matrix.Rotation(math.radians(90), 4, 'X')
C = {c.name[:2]: c for c in bpy.data.collections}; low = [o for k in ('01', '02', '03', '04') for o in C[k].objects]; high = list(C['05'].objects); C['05'].hide_render = False; C['05'].hide_viewport = False
for o in C['06'].objects: o.hide_render = True
piv = bpy.data.objects.new('relief', None); sc.collection.objects.link(piv)
for o in low + high: assert abs(o.location.y) < 1e-6 and max(abs(q) for q in o.rotation_euler) < 1e-6 and max(abs(q - 1) for q in o.scale) < 1e-6, o.name; o.parent = piv
w = bpy.data.materials.new('white'); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); df = nt.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = (ALB, ALB, ALB, 1); ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(df.outputs[0], ou.inputs[0]); vl = sc.view_layers[0]; vl.material_override = w
L = bpy.data.lights.new('key', 'SUN'); lt = bpy.data.objects.new('key', L); sc.collection.objects.link(lt); d = Vector(KEY_DIR).normalized(); L.energy = KEY; L.angle = KEY_ANGLE; lt.rotation_euler = (UP.to_3x3() @ d).to_track_quat('-Z', 'Y').to_euler()
wd = bpy.data.worlds.new('sky'); wd.use_nodes = True; sc.world = wd; wd.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = SKY; FLAT = ALB * (KEY * -d.z / math.pi + SKY)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); c.type = 'ORTHO'; c.clip_end = 100; sc.camera = co
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for q in pr.devices: q.use = q.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = int(os.environ.get('SPP', 48)); sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 3; sc.render.use_persistent_data = True; sc.view_settings.view_transform = 'Raw' if 'Raw' in [q.identifier for q in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
im = sc.render.image_settings
try: im.media_type = 'IMAGE'
except Exception: pass
im.file_format = 'OPEN_EXR'; im.color_depth = '32'; im.color_mode = 'RGB'; import OpenImageIO as oiio
def frame(n):
    """Camera that looks through the item's UV frame, padding included. Returns size in pixels."""
    if n.startswith('wall_'):
        kw, cells = wall_cells(); k = int(n[5:]) - 1; x0, y0, ylo, W_, H_ = cells[k]; P = 2; s, rot = 1., 0.; pp = kw; cx, cy = -WALL_W / 2 + W_ / kw / 2, ylo + H_ / kw / 2
    else:
        p = plan[n]; b, ppu = p['box'], p['ppu']; W_, H_ = int((b[2] - b[0]) * ppu), int((b[3] - b[1]) * ppu); P = 6
        x, y, s, rot = PLACE[n] if n in PLACE else ((int(n[-1]) - 1) * 13.2 * FOOTER_S, FOOTER_Y, FOOTER_S, 0); u, v = (b[0] + W_ / ppu / 2) * s, (b[1] + H_ / ppu / 2) * s; r = math.radians(rot); cx, cy = x + u * math.cos(r) - v * math.sin(r), y + u * math.sin(r) + v * math.cos(r); pp = ppu / s
    W_, H_ = W_ + 2 * P, H_ + 2 * P; sc.render.resolution_x, sc.render.resolution_y = W_, H_; sc.render.resolution_percentage = 100; c.ortho_scale = max(W_, H_) / pp; co.matrix_world = Matrix.Translation((cx, -40, cy)) @ UP @ Matrix.Rotation(math.radians(rot), 4, 'Z'); return W_, H_
def span(o): q = np.array([o.matrix_world @ Vector(c_) for c_ in o.bound_box]); return q[:, 0].min(), q[:, 0].max(), q[:, 2].min(), q[:, 2].max()
bpy.context.view_layer.update(); SPAN = {o.name: span(o) for o in low + high}; REACH = 4.5                     # the tallest form throws a shadow of about two units; anything further away cannot matter
FT = {'footer_0': 'starry_night_left', 'footer_1': 'starry_night_centre', 'footer_2': 'starry_night_right'}
for n in items:
    t1 = time.time(); parts = n.endswith('_parts'); job, n = n, n.replace('_parts', ''); W_, H_ = frame(n); lo_n = FT.get(n, n)
    for o in low: o.visible_camera = parts or not (o.name.endswith(('_accents', '_glass')) or (o.name == 'tennis' and n.startswith('wall_')))      # coloured things cast their shadow here, but are not seen
    own = SPAN[n if n.startswith('wall_') else n + '_high']; close = lambda o: (lambda q: q[1] > own[0] - REACH and q[0] < own[1] + REACH and q[3] > own[2] - REACH and q[2] < own[3] + REACH)(SPAN[o.name])
    for o in low: o.hide_render = o.name == lo_n and not n.startswith('wall_') or not close(o)
    for o in high: o.hide_render = o.name != n + '_high'
    assert n.startswith('wall_') or sum(not o.hide_render for o in high) == 1, n
    out = {}
    for h in HS:
        piv.scale = (1, k_of(h), 1); f = os.path.join(D, 'l_%s.exr' % n); sc.render.filepath = f; bpy.ops.render.render(write_still=True)
        I = oiio.ImageInput.open(f); sp = I.spec(); px = np.asarray(I.read_image(0, 0, 0, sp.nchannels, oiio.FLOAT)).reshape(sp.height, sp.width, -1)[::-1, :, 0]; I.close(); os.remove(f); out['%03d' % round(h * 100)] = (px / FLAT).astype(np.float32)
    n = job; six = {k: v for k, v in out.items() if k in ('000', '020', '040', '060', '080', '100')}; ext = {k: v for k, v in out.items() if k not in six}
    if six: np.savez(os.path.join(D, 'l_%s.npz' % n), **six)
    if ext: np.savez(os.path.join(D, 'lx_%s.npz' % n), **ext)
    print('CHK light %s %dx%d %.0fs ' % (n, W_, H_, time.time() - t1) + ' '.join('%s: %.2f %.2f %.2f' % (k, *np.percentile(v, (1, 50, 99.8))) for k, v in out.items()), flush=True)
print('CHK done %.0fs' % (time.time() - t0))
