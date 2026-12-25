"""-- <master.blend> <dir> <out dir> <heights> <colour 0/1> <shot> [shot ...]   What the website will show: the light mesh, flattened by the formula, lit only by the packed textures. Nothing else shines."""
import sys, os, json, math
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from wall_lib import *
from layout3 import *
from relief import *
a_ = sys.argv[sys.argv.index('--') + 1:]; master, D, OUT = a_[:3]; HS = [float(q) for q in a_[3].split(',')]; col = a_[4] == '1'; os.makedirs(OUT, exist_ok=True); A = 2048
SHOT = {'ts': (-5.9, -17.4, 19.6, 13.6, 0), 'still': (.2, -105.2, 27., 18.6, 0), 'companion': (5.5, -28.4, 19.4, 13.6, 0), 'ts_side': (-5.9, -17.4, 19.6, 13.6, 34), 'still_side': (.2, -105.2, 25., 17.6, -32)}
bpy.ops.wm.open_mainfile(filepath=master); sc = bpy.context.scene; C = {c.name[:2]: c for c in bpy.data.collections}; low = [o for k in ('01', '02', '03', '04') for o in C[k].objects]; C['05'].hide_render = True; R = np.load(os.path.join(D, 'relief_all.npy'), mmap_mode='r')
piv = bpy.data.objects.new('relief', None); sc.collection.objects.link(piv)
for o in low: o.parent = piv
for o in C['06'].objects: o.hide_render = True
P0 = (.60, .61, .625); NAMES = ['tech_and_interests_a', 'tech_and_interests_b', 'tech_and_interests_c', 'tech_and_interests_d', 'starry_night', 'bare_wall']; ims = []
at = {n: q['atlas'] for n, q in json.load(open(os.path.join(D, 'plan.json'))).items()}
def mat(k, vc=False, base=P0):
    m = bpy.data.materials.new('sim'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = ims[k]; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'atlas'; nt.links.new(u.outputs[0], t.inputs[0]); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; ci = [q for q in x.inputs if q.type == 'RGBA']; nt.links.new(t.outputs[0], ci[0]); ci[1].default_value = (*base, 1)
    if vc: q = nt.nodes.new('ShaderNodeVertexColor'); q.layer_name = 'target_colour'; nt.links.new(q.outputs[0], ci[1])
    e = nt.nodes.new('ShaderNodeEmission'); nt.links.new([q for q in x.outputs if q.type == 'RGBA'][0], e.inputs[0]); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m
keep = {5, 4} if any(q.startswith('wall') for q in a_[5:]) else {5, *(at[q.replace('_side', '')] for q in a_[5:])}
for o in list(low):                                                 # only what these shots can see
    b_ = [o.matrix_world @ Vector(c_) for c_ in o.bound_box]; zz = (min(q.z for q in b_), max(q.z for q in b_))
    if not any(zz[1] > SHOT[s][1] - SHOT[s][3] * .75 and zz[0] < SHOT[s][1] + SHOT[s][3] * .75 for s in a_[5:]): o.hide_render = True
for k in range(6): m = bpy.data.images.new('b%d' % k, A, A, float_buffer=True, alpha=False); m.colorspace_settings.name = 'Non-Color'; ims.append(m)
base = [mat(k) for k in range(6)]
for o in low:
    n = o.name; k = 5 if n.startswith('wall_') else 4 if n.startswith('starry') else at[n.replace('_accents', '').replace('_glass', '')]
    mm = mat(k, True) if col and n.endswith('_accents') else mat(k, False, (.66, .665, .70)) if col and n.endswith('_glass') else base[k]; o.data.materials.clear(); o.data.materials.append(mm)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); c.clip_end = 300; sc.camera = co; sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for q in pr.devices: q.use = q.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.render.use_persistent_data = False; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; wd = bpy.data.worlds.new('w'); sc.world = wd
im = sc.render.image_settings
try: im.media_type = 'IMAGE'
except Exception: pass
im.file_format = 'PNG'; im.color_mode = 'RGB'
for h in HS:
    i = min(int(h * 5), 4); a = h * 5 - i; F = np.asarray(R[..., i], np.float32) * (1 - a) + np.asarray(R[..., i + 1], np.float32) * a; F = (np.sqrt(np.clip(F / LMAX, 0, 1)) * 255).round() / 255; F = F * F * LMAX      # through the 8-bit encoding
    for k in range(6): ims[k].pixels.foreach_set(np.concatenate([np.repeat(F[k][..., None], 3, -1), np.ones((A, A, 1), np.float32)], -1).ravel()); ims[k].update()
    piv.scale = (1, k_of(h), 1)
    for s in a_[5:]:
        x, y, w, hh, az = SHOT[s]; sc.render.resolution_x = 1500; sc.render.resolution_y = int(1500 * hh / w); r = math.radians(az); dist = 46 if az else 60; co.location = (x + dist * math.sin(r), -dist * math.cos(r), y + (3 if az else 0)); co.rotation_euler = (Vector((x, 0, y)) - co.location).to_track_quat('-Z', 'Y').to_euler(); c.type = 'PERSP'; c.sensor_width = 36; c.lens = 36 * dist / w; sc.render.filepath = os.path.join(OUT, 'relief_%s_%03d%s.png' % (s, round(h * 100), '_colour' if col else '')); bpy.ops.render.render(write_still=True)
print('CHK sim done')
