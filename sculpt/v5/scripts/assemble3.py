"""-- <built dir> <project dir> : atlases, UVs, one wall, creative-wall-v4-master.blend and creative-wall-v4.glb. Touches nothing from earlier versions."""
import sys, os, json, math, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Matrix
from wall_lib import *
from layout3 import *
from still4 import *
from still import REGION, GLASS
from layout3 import *
D, proj = sys.argv[sys.argv.index('--') + 1:][:2]; OUT = os.path.join(proj, 'sculpt', 'v4'); TEX = os.path.join(OUT, 'textures'); os.makedirs(TEX, exist_ok=True); A = 2048; t0 = time.time()
plan = json.load(open(os.path.join(D, 'plan.json'))); NAMES = ['tech_and_interests_a', 'tech_and_interests_b', 'tech_and_interests_c', 'tech_and_interests_d', 'starry_night', 'bare_wall']
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; UP = Matrix.Rotation(math.radians(90), 4, 'X')
def coll(n): c = bpy.data.collections.new(n); sc.collection.children.link(c); return c
cm, ca, cf, cw, ch = coll('01 Motifs (exported)'), coll('02 Coloured parts (exported)'), coll('03 Starry Night (exported)'), coll('04 Bare wall (exported)'), coll('05 High-resolution sculptures')
def bring(f, names):
    with bpy.data.libraries.load(os.path.join(D, f)) as (a, d): d.objects = list(names)
    return d.objects
def arr(me, what, attr, n, t=np.float32): v = np.empty(len(what) * n, t); what.foreach_get(attr, v); return v.reshape(-1, n) if n > 1 else v
# ---------------------------------------------------------------- atlases
N = np.zeros((6, A, A, 3), np.float32); N[..., 2] = 1; O = np.zeros((6, A, A, 3), np.float32); O[..., 0], O[..., 1] = 1, .72; Lm = np.full((6, A, A, 3), .6, np.float32); Dm = np.zeros((6, A, A, 3), np.float32); Dm[..., 1] = .5
O[:, :10, :10, 0] = .80; zl = {}
for n, p in plan.items():
    if n.endswith('_parts'): continue
    b = np.load(os.path.join(D, 'b_%s.npz' % n)); h, w = b['ao'].shape; s = (p['atlas'], slice(p['y'], p['y'] + h), slice(p['x'], p['x'] + w)); N[s] = b['t']; O[s] = np.stack([np.clip(.30 + .70 * b['ao'], 0, 1), b['ro'], 0 * b['ao']], -1); Lm[s] = b['lit']; Dm[s] = np.stack([np.clip(b['h'] / 2.5, 0, 1), b['cav'], b['ao']], -1); zl[n] = b['zl']
def clean(me):
    bm = bmesh.new(); bm.from_mesh(me)
    for _ in range(4):
        bad = {f for e in bm.edges if len(e.link_faces) > 2 for f in sorted(e.link_faces, key=lambda f: f.calc_area())[:len(e.link_faces) - 2]} | {f for f in bm.faces if f.calc_area() < 1e-9}
        if not bad: break
        bmesh.ops.delete(bm, geom=list(bad), context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free()
def unwrap(me, p, z):
    """Front view as UV; faces the camera cannot see share one neutral texel."""
    v = arr(me, me.vertices, 'co', 3); li = arr(me, me.loops, 'vertex_index', 1, np.int32); q = v[li]; b = p['box']; px, py = (q[:, 0] - b[0]) * p['ppu'], (q[:, 1] - b[1]) * p['ppu']; uv = np.stack([(p['x'] + px) / A, (p['y'] + py) / A], -1)
    t = li.reshape(-1, 3); e = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); nz = e[:, 2] / (np.linalg.norm(e, axis=1) + 1e-12); H_, W_ = z.shape; m = v[t].mean(1); i, j = np.clip(((m[:, 1] - b[1]) * p['ppu']).astype(int), 0, H_ - 1), np.clip(((m[:, 0] - b[0]) * p['ppu']).astype(int), 0, W_ - 1)
    hid = (nz < .10) | (z[i, j] - m[:, 2] > .10); uv = uv.reshape(-1, 3, 2); uv[hid] = 5 / A; me.uv_layers.new(name='atlas').data.foreach_set('uv', uv.astype(np.float32).ravel()); return hid.mean()
mats = []
def place(n, f, c, x, y, s, rot, low, high, at):
    hi, lo = bring(f, [high, low]); clean(lo.data); me = lo.data
    for a_ in [q.name for q in me.attributes if q.name in ('body',)]: me.attributes.remove(me.attributes[a_])
    hid = unwrap(me, plan[n], zl[n]); M_ = UP @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(s, 4)
    for o, cc in ((lo, c), (hi, ch)): o.data.materials.clear(); o.data.transform(M_); o.data.update(); cc.objects.link(o); o.location = (x, 0, y); o['atlas'] = at
    return lo, hid
exp = []
for n, (x, y, s, r) in PLACE.items(): o, hid = place(n, 'v_%s.blend' % n, cm, x, y, s, r, n, n + '_high', plan[n]['atlas']); exp.append(o); print('  %s off-camera faces %.0f%%' % (n, hid * 100))
def attr(me, name, c): me.color_attributes.new(name, 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.tile(np.array([*c, 1.], np.float32), len(me.loops)))
acc_objs, glass_objs = [], []
for n in ACCENTS:
    x, y, s, rot = PLACE[n]; M_ = UP @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(s, 4)
    with bpy.data.libraries.load(os.path.join(D, 'v_%s.blend' % n)) as (a, d): d.objects = [q for q in a.objects if q.startswith(n + '__')]
    parts = []
    for o in d.objects:
        k = o.name.split('__')[1].split('.')[0]; me = o.data; me.materials.clear(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(q.co.z for q in f.verts) < -.02], context='FACES'); up = sum(f.normal.z * f.calc_area() for f in bm.faces); area = sum(f.calc_area() for f in bm.faces); flip = up < 0 if abs(up) > .15 * area else bm.calc_volume(signed=True) < 0; bm.to_mesh(me); bm.free(); flip and (me.flip_normals(), print('CHK turned outwards', o.name)); ca.objects.link(o); p_ = plan[n + '_parts']; q_ = arr(me, me.vertices, 'co', 3)[arr(me, me.loops, 'vertex_index', 1, np.int32)]; me.transform(M_); me.update(); o.location = (x, 0, y); L_ = len(me.loops)
        keep_ = arr(me, me.uv_layers['mask'].data, 'uv', 2) if k == 'glass' and 'mask' in me.uv_layers else None
        for u in [q.name for q in me.uv_layers]: me.uv_layers.remove(me.uv_layers[u])
        me.uv_layers.new(name='atlas').data.foreach_set('uv', np.stack([(p_['x'] + (q_[:, 0] - p_['box'][0]) * p_['ppu']) / A, (p_['y'] + (q_[:, 1] - p_['box'][1]) * p_['ppu']) / A], -1).astype(np.float32).ravel())   # same front view as the plaster around it: for the lighting states
        if k == 'glass':
            if keep_ is not None: me.uv_layers.new(name='mask').data.foreach_set('uv', keep_.ravel())
            o.name = me.name = n + '_glass'; glass_objs.append(o); continue
        i, c, ro = REGION[k]; me.uv_layers.new(name='mask').data.foreach_set('uv', np.tile(np.array([i / 16, 1 - ro], np.float32), L_)); attr(me, 'target_colour', c); parts.append(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in parts]; bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = n + '_accents'; acc_objs.append(o)
for k in range(3): o, hid = place('footer_%d' % k, 'footer.blend', cf, (k - 1) * 13.2 * FOOTER_S, FOOTER_Y, FOOTER_S, 0, 'footer_%d' % k, 'footer_%d_high' % k, 4); o.name = o.data.name = ('starry_night_left', 'starry_night_centre', 'starry_night_right')[k]; exp.append(o)
for o in exp[-3:]:                                                                     # the night reaches a hair under the foot of the wall, so that no gap can open there
    v = arr(o.data, o.data.vertices, 'co', 3); e = v[:, 2] > v[:, 2].max() - 2e-3; v[e, 2] = TOP - FOOTER_Y + .006; v[e, 1] += .002; o.data.vertices.foreach_set('co', v.ravel()); o.data.update(); print('CHK night edge', o.name, int(e.sum()))
# ---------------------------------------------------------------- bare wall
d = np.load(os.path.join(D, 'wall.npz')); h, xs, ys = d['h'].astype(float), d['xs'], d['ys']; nx, ny = h.shape; hs = blur(h, 5)
def sample(F, x, y):
    fx, fy = np.clip((x - xs[0]) / (xs[1] - xs[0]), 0, nx - 1.001), np.clip((y - ys[0]) / (ys[1] - ys[0]), 0, ny - 1.001); i, j = fx.astype(int), fy.astype(int); a, b = fx - i, fy - j; return F[i, j] * (1 - a) * (1 - b) + F[i + 1, j] * a * (1 - b) + F[i, j + 1] * (1 - a) * b + F[i + 1, j + 1] * a * b
def nrm(F): gx, gy = np.gradient(F, xs, ys); q = np.stack([-gx, -gy, np.ones_like(gx)], -1); return q / np.linalg.norm(q, axis=-1, keepdims=True)
nf, nb = nrm(h), nrm(hs); st = 3; ix, iy = np.unique(np.r_[np.arange(0, nx, st), nx - 1]), np.unique(np.r_[np.arange(0, ny, st), ny - 1]); X, Y = np.meshgrid(xs[ix], ys[iy], indexing='ij'); i = np.arange(X.size).reshape(X.shape); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
v = np.stack([X, -hs[np.ix_(ix, iy)], Y], -1).reshape(-1, 3); full = bpy.data.objects.new('w', to_mesh('w', v, q)); sc.collection.objects.link(full); md = full.modifiers.new('d', 'DECIMATE'); md.ratio = 200000 / (2 * len(q)); md.use_collapse_triangulate = True; me = evaluated(full); bpy.data.objects.remove(full)
v = arr(me, me.vertices, 'co', 3).astype(float); t = arr(me, me.loops, 'vertex_index', 1, np.int32).reshape(-1, 3).copy(); bk = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])[:, 1] > 0; t[bk] = t[bk][:, ::-1]
def cut(v, t, y):                                                                      # split every triangle that crosses the line y, so that each tile ends exactly where its texture does
    s = v[:, 2] - y; s[np.abs(s) < 1e-4] = 0; q = np.sign(s)[t]; go = (q.min(1) < 0) & (q.max(1) > 0); keep, new, pts, seen = [t[~go]], [], [v], {}
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in seen: r = s[a] / (s[a] - s[b]); pts.append((v[a] + (v[b] - v[a]) * r)[None]); seen[k] = len(v) + len(seen)
        return seen[k]
    for tri in t[go]:
        out = {1: [], -1: []}
        for a, b in zip(tri, np.roll(tri, -1)):
            if s[a] >= 0: out[1].append(a)
            if s[a] <= 0: out[-1].append(a)
            if s[a] * s[b] < 0: m = mid(a, b); out[1].append(m); out[-1].append(m)
        for p in out.values(): new += [(p[0], p[i], p[i + 1]) for i in range(1, len(p) - 1)]
    return np.concatenate(pts), np.concatenate(keep + ([np.array(new, np.int32)] if new else []))
for k in range(1, BANDS): v, t = cut(v, t, TOP * k / BANDS)
v = np.round(v / LATTICE) * LATTICE; v[:, 0] = np.clip(v[:, 0], -WALL_W / 2, WALL_W / 2)                      # every wall point sits on the common lattice, so the panels decode without gaps
vn = np.stack([sample(nb[..., k], v[:, 0], v[:, 2]) for k in range(3)], -1); vn = np.stack([vn[:, 0], -vn[:, 2], vn[:, 1]], -1); band = np.clip((v[t][:, :, 2].mean(1) / TOP * BANDS).astype(int), 0, BANDS - 1)
kw = 1020 / WALL_W; BH = -TOP / BANDS; kw = min(kw, 2030 / 4 / (BH + .5)); cell = lambda k: (4 + (k % 2) * 1024, 12 + (k // 2) * int((BH + .4) * kw + 2)); print('wall texture %.1f px per unit' % kw)
for k in range(BANDS):
    u, inv = np.unique(t[band == k], return_inverse=True); inv = inv.reshape(-1, 3); b = to_mesh('wall_%d' % (k + 1), v[u], np.c_[inv, np.full(len(inv), -1)]); b.validate(); b.shade_smooth(); b.normals_split_custom_set_from_vertices(vn[u].tolist()); x0, y0 = cell(k); ylo = TOP * (k + 1) / BANDS - .2
    li = arr(b, b.loops, 'vertex_index', 1, np.int32); q = v[u][li]; b.uv_layers.new(name='atlas').data.foreach_set('uv', np.stack([(x0 + (q[:, 0] + WALL_W / 2) * kw) / A, (y0 + (q[:, 2] - ylo) * kw) / A], -1).astype(np.float32).ravel())
    o = bpy.data.objects.new(b.name, b); o['atlas'] = 5; cw.objects.link(o); exp.append(o); W_, H_ = int(WALL_W * kw) + 1, int((BH + .4) * kw); gx, gy = np.meshgrid((np.arange(W_) + .5) / kw - WALL_W / 2, (np.arange(H_) + .5) / kw + ylo)
    a_, c_ = (np.stack([sample(F[..., j], gx, gy) for j in range(3)], -1) for F in (nf, nb)); T = np.array([1., 0, 0]) - c_ * c_[..., :1]; T /= np.linalg.norm(T, axis=-1, keepdims=True); B = np.cross(c_, T); s = (5, slice(y0, y0 + H_), slice(x0, x0 + W_)); N[s] = np.stack([(a_ * T).sum(-1), (a_ * B).sum(-1), (a_ * c_).sum(-1)], -1)
    lap = sample(h - hs, gx, gy); O[s][..., 1] = np.clip(.73 - 1.2 * lap + .03 * noise2(gx * .4, gy * .4, 1), .66, .80); Dm[s][..., 0] = np.clip(sample(h, gx, gy) / 2.5, 0, 1); Dm[s][..., 1] = np.clip(.5 + 6 * lap, 0, 1); Dm[s][..., 2] = 1
# occlusion of everything on the wall: photographed in place
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); c.type = 'ORTHO'; c.clip_end = 100; co.rotation_euler = (math.radians(90), 0, 0); sc.camera = co; sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for q in pr.devices: q.use = q.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 48; sc.cycles.max_bounces = 0; wd = bpy.data.worlds.new('w'); sc.world = wd; wd.light_settings.distance = 1.4; sc.view_layers[0].use_pass_ambient_occlusion = True; ch.hide_render = True; im = sc.render.image_settings
try: im.media_type = 'MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format = 'OPEN_EXR_MULTILAYER'; import OpenImageIO as oiio
for k in range(BANDS):
    x0, y0 = cell(k); W_, H_ = int(WALL_W * kw) + 1, int((BH + .4) * kw); ylo = TOP * (k + 1) / BANDS - .2; sc.render.resolution_x, sc.render.resolution_y = W_, H_; c.ortho_scale = max(W_, H_) / kw; co.location = (W_ / kw / 2 - WALL_W / 2, -30, ylo + H_ / kw / 2); f = os.path.join(D, 'wao.exr'); sc.render.filepath = f; bpy.ops.render.render(write_still=True); I = oiio.ImageInput.open(f); j = 0
    while I.seek_subimage(j, 0):
        sp = I.spec()
        if 'Ambient' in sp.channelnames[0] or 'AO' in sp.channelnames[0]: ao = np.asarray(I.read_image(j, 0, 0, sp.nchannels, oiio.FLOAT)).reshape(H_, W_, -1)[::-1, :, 0]
        j += 1
    I.close(); O[5, y0:y0 + H_, x0:x0 + W_, 0] = np.clip(.45 + .55 * blur(ao, 1), 0, 1); Dm[5, y0:y0 + H_, x0:x0 + W_, 2] = ao
bpy.data.objects.remove(co); os.remove(f)
# ---------------------------------------------------------------- materials
def image(n, P):
    m = bpy.data.images.new(n, A, A, alpha=False); m.colorspace_settings.name = 'Non-Color'; m.pixels.foreach_set(np.concatenate([np.clip(P, 0, 1), np.ones((A, A, 1), np.float32)], -1).astype(np.float32).ravel()); m.filepath_raw = os.path.join(TEX, n + '.png'); m.file_format = 'PNG'; m.save(); return m
gt = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); gt.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat'); gt.nodes.new('NodeGroupInput')
for k, n in enumerate(NAMES):
    m = bpy.data.materials.new('plaster_' + n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.60, .61, .625, 1); b.inputs['Metallic'].default_value = 0
    a = nt.nodes.new('ShaderNodeTexImage'); a.image = image(n + '_normal', N[k] / np.linalg.norm(N[k], axis=-1, keepdims=True) * .5 + .5); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'atlas'; nt.links.new(a.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    r = nt.nodes.new('ShaderNodeTexImage'); r.image = image(n + '_orm', O[k]); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(r.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic']); g = nt.nodes.new('ShaderNodeGroup'); g.node_tree = gt; nt.links.new(s.outputs[0], g.inputs['Occlusion']); mats.append(m)
    if k < 5: bpy.data.images.remove(image(n + '_lightstudies', Lm[k]))
    bpy.data.images.remove(image(n + '_height_cavity_ao', Dm[k]))
ma = bpy.data.materials.new('accents'); ma.use_nodes = True; b = ma.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .60; q = ma.node_tree.nodes.new('ShaderNodeVertexColor'); q.layer_name = 'target_colour'; ma.node_tree.links.new(q.outputs[0], b.inputs['Base Color'])
mg = bpy.data.materials.new('glass_alabaster'); mg.use_nodes = True; b = mg.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*GLASS[0], 1); b.inputs['Roughness'].default_value = GLASS[1]
for o in acc_objs: o.data.materials.clear(); o.data.materials.append(ma)
for o in glass_objs: o.data.materials.clear(); o.data.materials.append(mg)
clay = bpy.data.materials.new('clay_high'); clay.use_nodes = True; clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.60, .61, .625, 1); clay.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .7
for o in exp: o.data.materials.clear(); o.data.materials.append(mats[o['atlas']])
for o in ch.objects: o.data.materials.append(clay)
for o in list(exp) + list(ch.objects): del o['atlas']
# ---------------------------------------------------------------- save, export
tn = bpy.data.objects['tennis']; b = np.load(os.path.join(D, 'b_tennis.npz'))['msk']; p = plan['tennis']; uv = arr(tn.data, tn.data.uv_layers['atlas'].data, 'uv', 2) * A; uv = np.stack([(uv[:, 0] - p['x']) / b.shape[1], (uv[:, 1] - p['y']) / b.shape[0]], -1); uv[(uv.min(1) < 0) | (uv.max(1) > 1)] = .002; tn.data.uv_layers.new(name='mask').data.foreach_set('uv', uv.astype(np.float32).ravel())
mi = bpy.data.images.new('tennis_masks', b.shape[1], b.shape[0], alpha=False); mi.colorspace_settings.name = 'Non-Color'; mi.pixels.foreach_set(np.concatenate([np.clip(b, 0, 1), np.ones((*b.shape[:2], 1), np.float32)], -1).astype(np.float32).ravel()); mi.filepath_raw = os.path.join(TEX, 'tennis_masks.png'); mi.file_format = 'PNG'; mi.save()
mt = tn.data.materials[0].copy(); mt.name = 'plaster_tennis'; nt = mt.node_tree; q = nt.nodes.new('ShaderNodeTexImage'); q.image = mi; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'mask'; nt.links.new(u.outputs[0], q.inputs[0]); bs = nt.nodes['Principled BSDF']; nt.links.new(q.outputs[0], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = 1; tn.data.materials[0] = mt
rg = lambda ks: json.dumps({k: dict(id=REGION[k][0], linear=REGION[k][1], roughness=REGION[k][2]) for k in ks}); COLOURS = {k: q for k, q in REGION.items()}
for o in acc_objs: ids = sorted({int(round(q * 16)) for q in arr(o.data, o.data.uv_layers['mask'].data, 'uv', 2)[:, 0].tolist()}); o['regions'] = rg([k for k, q in REGION.items() if q[0] in ids])
for o in glass_objs: o['glass'] = json.dumps(dict(linear=GLASS[0], roughness=GLASS[1]))
tn['masks'] = json.dumps(dict(felt=dict(channel='r', linear=(.52, .70, .06), roughness=.92), seam=dict(channel='g', linear=(.70, .72, .62), roughness=.75)))
cs = coll('06 Studio (not exported)'); cam = bpy.data.objects.new('Wall camera', bpy.data.cameras.new('Wall camera')); cs.objects.link(cam); cam.location = (0, -40, -67); cam.rotation_euler = (math.radians(90), 0, 0); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 138; cam.data.clip_end = 200; sc.camera = cam
sun = bpy.data.objects.new('Key', bpy.data.lights.new('Key', 'SUN')); cs.objects.link(sun); sun.data.energy = 3; sun.data.angle = .05; sun.rotation_euler = (math.radians(48), math.radians(-28), 0); ch.hide_viewport = True
exp += acc_objs + glass_objs
g = os.path.join(proj, 'app', 'assets', 'creative-wall-v4.glb')
def export(path, objs):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False, export_animations=False, export_vertex_color='MATERIAL', export_image_format='WEBP', export_image_quality=88,
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=15, export_draco_normal_quantization=10, export_draco_texcoord_quantization=14, export_draco_color_quantization=12, export_extras=True)
    import struct; d = open(path, 'rb').read(); n_ = struct.unpack('<I', d[12:16])[0]; J = json.loads(d[20:20 + n_])                                  # the mask picture travels in the emissive slot, switched off
    for m in J.get('materials', []):
        if m['name'].startswith('plaster_tennis'): m['emissiveFactor'] = [0, 0, 0]; m.pop('extensions', None)
    if not any('extensions' in m for m in J.get('materials', [])): J['extensionsUsed'] = [q for q in J.get('extensionsUsed', []) if q != 'KHR_materials_emissive_strength']
    q = json.dumps(J, separators=(',', ':')).encode(); q += b' ' * (-len(q) % 4); rest = d[20 + n_:]; open(path, 'wb').write(d[:8] + struct.pack('<I', 20 + len(q) + len(rest)) + struct.pack('<I', len(q)) + d[16:20] + q + rest)
export(g, exp)
for n, f in ():              # each benchmark alone, centred on the origin
    ob = [o for o in exp if o.name == n or o.name.startswith(n + '_a') or o.name.startswith(n + '_g')]; lc = [o.location.copy() for o in ob]
    for o in ob: o.location = (0, 0, 0)
    export(os.path.join(proj, 'app', 'assets', f), ob); [setattr(o, 'location', l) for o, l in zip(ob, lc)]; print('CHK alone', f, [o.name for o in ob], '%.2f MB' % (os.path.getsize(os.path.join(proj, 'app', 'assets', f)) / 1e6))
for i_ in bpy.data.images:
    if i_.filepath_raw: i_.pack()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'creative-wall-v4-master.blend'), compress=True)
print('CHK v4', len(exp), 'objects', sum(len(o.data.polygons) for o in exp), 'tris; high', sum(len(o.data.polygons) for o in ch.objects), 'faces; glb %.2f MB master %.0f MB %.0fs' % (os.path.getsize(g) / 1e6, os.path.getsize(os.path.join(OUT, 'creative-wall-v4-master.blend')) / 1e6, time.time() - t0))
