"""-- plan <dir> | -- bake <dir> <item>
Every motif is a relief seen from the front, so its texture is its own front view. High and light builds are photographed by the same orthographic camera; the difference between
their normals is the normal map. plan: packs the views in atlases. bake: normal, occlusion, cavity, height, roughness, plus three neutral light studies kept outside the GLB."""
import sys, os, json, math, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from wall_lib import *
from layout3 import *
a_ = sys.argv[sys.argv.index('--') + 1:]; mode, D = a_[:2]; A = 2048; PAD = 6; t0 = time.time()
def verts(me): v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); return v.reshape(-1, 3)
def bring(f, names):
    with bpy.data.libraries.load(os.path.join(D, f)) as (a, d): d.objects = list(names)
    return d.objects
def pack(sz, bins, order=None):
    """Shelves; sz {name: (w, h)} in pixels. Returns placement or None."""
    out, sh = {}, [[] for _ in range(bins)]
    for n in order or sorted(sz, key=lambda n: -sz[n][1]):
        w, h = sz[n]; best = None
        for b in range(bins):
            y = 12
            for s in sh[b]:
                if h <= s[1] and s[2] + w <= A - 2 and (best is None or s[1] - h < best[0]): best = (s[1] - h, b, s)
                y += s[1]
            if best is None and y + h <= A - 2 and w <= A - 4: s = [y, h, 2]; sh[b].append(s); best = (0, b, s)
        if best is None: return None
        _, b, s = best; out[n] = (b, s[2], s[0]); s[2] += w
    return out
def search(sz, bins, tries=700):
    """Tallest first is a good start; when that fails, shuffled orders often still fit."""
    P = pack(sz, bins); rng = np.random.default_rng(7)
    for _ in range(0 if P else tries):
        P = pack(sz, bins, sorted(sz, key=lambda n: -sz[n][1] * rng.uniform(.55, 1.45)))
        if P: break
    return P
DENSITY = {'pond': 66.0, 'dash': 60.0}                               # the widest scenes give up a little, so that the guitar's strings keep their sharpness
if mode == 'plan':
    box = {}
    for n in PLACE: v = verts(bring('v_%s.blend' % n, [n])[0].data); lo, hi = v.min(0) - .06, v.max(0) + .06; box[n] = [float(q) for q in (lo[0], lo[1], hi[0], hi[1])]
    lo, hi = 30., 200.
    old = json.load(open(os.path.join(D, 'plan.json'))) if os.path.exists(os.path.join(D, 'plan.json')) else {}; base = 65.0; own = ('tennis',)                     # settled motifs keep their density; the free quarter of the night atlas takes the tennis balls
    keep = {n: old[n]['ppu'] if n in old and n != 'guitar' and np.allclose(old[n]['box'], box[n], atol=1e-4) else DENSITY.get(n, base * PLACE[n][2]) for n in box}; size = lambda n, d: (int((box[n][2] - box[n][0]) * d) + 2 * PAD, int((box[n][3] - box[n][1]) * d) + 2 * PAD)
    for _ in range(18):
        k = (lo + hi) / 2; P = search({n: size(n, k * PLACE[n][2] if n == 'guitar' else keep[n]) for n in box if n not in own}, 4)
        if P: lo, best = k, P
        else: hi = k
    plan = {n: dict(box=box[n], ppu=lo * PLACE[n][2] if n == 'guitar' else keep[n], atlas=best[n][0], x=best[n][1] + PAD, y=best[n][2] + PAD) for n in best}; b = box['tennis']; d = min(1000 / (b[2] - b[0]), 1210 / (b[3] - b[1])); plan['tennis'] = dict(box=b, ppu=d, atlas=4, x=1036, y=812)
    print('CHK rebake', [n for n in plan if n not in old or old[n]['ppu'] != plan[n]['ppu'] or old[n]['box'] != plan[n]['box']])
    f = 1010 / 13.2
    for k in range(3): plan['footer_%d' % k] = dict(box=[-6.6, -5., 6.6, 5.], ppu=f, atlas=4, x=8 + (k % 2) * 1022, y=20 + (k // 2) * 790)
    y = 14                                                               # coloured parts keep a light picture of their own: the plaster behind them must not wear their light
    for n in ACCENTS: q = plan[n]; plan[n + '_parts'] = dict(box=q['box'], ppu=q['ppu'], atlas=6, x=8, y=y); y += int((q['box'][3] - q['box'][1]) * q['ppu']) + 14
    assert y < A, y
    json.dump(plan, open(os.path.join(D, 'plan.json'), 'w'), indent=1); print('CHK plan guitar %.1f px per wall unit, footer %.1f' % (lo, f / FOOTER_S)); sys.exit()
n = a_[2]; p = json.load(open(os.path.join(D, 'plan.json')))[n]; b, ppu = p['box'], p['ppu']; W_, H_ = int((b[2] - b[0]) * ppu), int((b[3] - b[1]) * ppu)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
if n.startswith('footer'): hi, lo = bring('footer.blend', [n + '_high', n])
else: hi, lo = bring('v_%s.blend' % n, [n + '_high', n])
for o in (hi, lo): sc.collection.objects.link(o); o.location = (0, 0, 0)
ex = []
if n in ACCENTS:                                                  # coloured parts throw their shade on the plaster
    with bpy.data.libraries.load(os.path.join(D, 'v_%s.blend' % n)) as (a, d): d.objects = [q for q in a.objects if q.startswith(n + '__')]
    ex = list(d.objects)
    for o in ex: sc.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=90); pl = bpy.context.object
m = bpy.data.materials.new('m'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (.8, .8, .8, 1); bs.inputs['Roughness'].default_value = 1
for o in (hi, lo, pl, *ex): o.data.materials.clear(); o.data.materials.append(m)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); c.type = 'ORTHO'; c.ortho_scale = max(W_, H_) / ppu; c.clip_end = 100; co.location = (b[0] + W_ / ppu / 2, b[1] + H_ / ppu / 2, 40); sc.camera = co
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for q in pr.devices: q.use = q.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.render.resolution_x, sc.render.resolution_y = W_, H_; sc.cycles.max_bounces = 2; sc.cycles.use_adaptive_sampling = False
wd = bpy.data.worlds.new('w'); wd.use_nodes = True; sc.world = wd; wd.light_settings.distance = 1.1; bg = wd.node_tree.nodes['Background']; vl = sc.view_layers[0]
for q in ('normal', 'position', 'ambient_occlusion'): setattr(vl, 'use_pass_' + q, True)
im = sc.render.image_settings
try: im.media_type = 'MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; import OpenImageIO as oiio
def shot(tag, spp, dn=False):
    f = os.path.join(D, 'b_%s_%s.exr' % (n, tag)); sc.cycles.samples = spp; sc.cycles.use_denoising = dn; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
    I = oiio.ImageInput.open(f); nm, pp, k = [], [], 0
    while I.seek_subimage(k, 0):                                     # one part per pass
        sp = I.spec(); pp.append(np.asarray(I.read_image(k, 0, 0, sp.nchannels, oiio.FLOAT)).reshape(sp.height, sp.width, -1)[::-1]); nm += list(sp.channelnames); k += 1
    I.close(); os.remove(f); px = np.concatenate(pp, -1)
    if tag == 'hi': print('CHN', nm)
    def g(key, ch): return np.stack([px[..., next(i for i, q in enumerate(nm) if key in q and q.endswith('.' + c_))] for c_ in ch], -1)
    return g
bg.inputs[1].default_value = 0
hi.hide_render = False; lo.hide_render = True; g = shot('hi', 72); Nh, Ph = g('Normal', 'XYZ'), g('Position', 'XYZ'); key = 'Ambient Occlusion' if True else ''
try: ao = g('Ambient Occlusion', 'R')[..., 0]
except StopIteration: ao = g('AO', 'R')[..., 0]
L = bpy.data.lights.new('k', 'SUN'); lt = bpy.data.objects.new('k', L); sc.collection.objects.link(lt); L.energy = 2.6; L.angle = .12; from mathutils import Vector; lit = []; bg.inputs[1].default_value = .35; bg.inputs[0].default_value = (1, 1, 1, 1)
for d in ((1, -.7, -1.0), (-1, -.7, -1.0), (.05, -1.2, -1.0)): lt.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); lit.append(shot('lit', 20, True)('Combined', 'R')[..., 0])
for o in ex: o.hide_render = True
hi.hide_render = True; lo.hide_render = False; lt.hide_render = True; bg.inputs[1].default_value = 0; g = shot('lo', 12); Nl, Pl = g('Normal', 'XYZ'), g('Position', 'XYZ')
un = lambda q: q / (np.linalg.norm(q, axis=-1, keepdims=True) + 1e-9); Nh, Nl = un(Nh), un(Nl); zh, zl = Ph[..., 2], Pl[..., 2]
T = np.array([1., 0, 0]) - Nl * Nl[..., :1]; T = un(T); B = np.cross(Nl, T); t = np.stack([(Nh * T).sum(-1), (Nh * B).sum(-1), (Nh * Nl).sum(-1)], -1); body = (zl > .004) & (zh > .002)
ok = body & (np.abs(zh - zl) < .05) & (Nl[..., 2] > .12) & (t[..., 2] > .15); w = blur(ok.astype(float), 1)[..., None] ** 2 * ok[..., None]; t = un(t * w + np.array([0, 0, 1.]) * (1 - w))
cur = np.gradient(blur(Nh[..., 0], 1), axis=1) + np.gradient(blur(Nh[..., 1], 1), axis=0); cav = np.clip(.5 + (.7 * cur + .9 * blur(cur, 2)) * body, 0, 1); ao = np.clip(blur(ao, 1), 0, 1)
yy, xx = np.mgrid[0:H_, 0:W_] / ppu; ro = np.clip(.715 - .16 * (cav - .5) + .035 * noise2(xx * .7, yy * .7, 1.0) + .05 * (1 - ao), .65, .80)
def grow(F, mk, k=5):                                              # carry edge values outwards so mip levels never pick up empty wall
    F = F.copy(); mk = mk.copy()
    for _ in range(k):
        s, c_ = np.zeros_like(F), np.zeros(mk.shape)
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): r = np.roll(mk, sh, ax); s += np.roll(F, sh, ax) * (r[..., None] if F.ndim == 3 else r); c_ += r
        new = ~mk & (c_ > 0); F[new] = s[new] / (c_[new][:, None] if F.ndim == 3 else c_[new]); mk |= new
    return F
ao, ro = grow(ao, body), grow(ro, body)
ms = {}
if n == 'tennis': from play3 import masks; q = masks(Ph.reshape(-1, 3)); ms = dict(msk=np.stack([q[0], q[1], 0 * q[0]], -1).reshape(H_, W_, 3).astype(np.float32))
np.savez(os.path.join(D, 'b_%s.npz' % n), **ms, t=t.astype(np.float32), ao=ao.astype(np.float32), ro=ro.astype(np.float32), cav=cav.astype(np.float32), h=zh.astype(np.float32), zl=zl.astype(np.float32), lit=np.stack(lit, -1).astype(np.float32))
print('CHK bake %s %dx%d  matched %.1f%%  mean tilt %.3f  %.0fs' % (n, W_, H_, 100 * ok.sum() / body.sum(), np.hypot(t[..., 0], t[..., 1])[ok].mean(), time.time() - t0), flush=True)
