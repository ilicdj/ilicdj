"""blender -b --factory-startup -P look_frogs7.py -- <reference facing left.png> <reference facing right.png> <out dir>
The frogs in plain grey from both reference angles, next to the supplied renders. No texture, no colour. Prints how well the outlines agree."""
import sys, os, math, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
import frogs7
A, B, out = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:3]); t0 = time.time(); os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
v, q = frogs7.frogs(.010).mesh(); me = bpy.data.meshes.new('f'); me.from_pydata(v.tolist(), [], q.tolist()); me.update(); me.shade_smooth(); o = bpy.data.objects.new('f', me); sc.collection.objects.link(o); print('CHK mesh', len(v), 'points, volume side', '%.0fs' % (time.time() - t0))
n = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('normal', n); c = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('center', c); n, c = n.reshape(-1, 3), c.reshape(-1, 3)
if ((c - v.mean(0)) * n).sum() < 0: me.flip_normals()
m = bpy.data.materials.new('g'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.36, .39, .385, 1); b.inputs['Roughness'].default_value = .55; me.materials.append(m)
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.lens = 50
def lamp(az, el, e, size): l = bpy.data.lights.new('l', 'SUN'); l.energy = e; l.angle = size; k = bpy.data.objects.new('l', l); sc.collection.objects.link(k); return k, az, el
L = [lamp(-20, 55, 1.9, .5), lamp(35, 15, .8, .8)]; wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.33, .35, .35, 1)
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'
def load(p): i = bpy.data.images.load(p); w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); return a.reshape(h, w, 4)[::-1]
def box(k): y, x = np.where(k); return x.min(), x.max(), y.min(), y.max()
rows = []
for ref, side, (dist, el, tz) in ((A, 1, (6.0, 8, 1.0)), (B, -1, (6.0, 8, 1.0))):
    R = load(ref); g = R[..., :3].mean(-1); h, w = g.shape; edge = np.zeros_like(g, bool); edge[8:-8, 8:-8] = True; mask = (g > .335) & edge
    for _ in range(2): q_ = mask.copy(); q_[1:] |= mask[:-1]; q_[:-1] |= mask[1:]; q_[:, 1:] |= mask[:, :-1]; q_[:, :-1] |= mask[:, 1:]; mask = q_
    for _ in range(2): q_ = mask.copy(); q_[1:] &= mask[:-1]; q_[:-1] &= mask[1:]; q_[:, 1:] &= mask[:, :-1]; q_[:, :-1] &= mask[:, 1:]; mask = q_
    a = math.radians(side * 50); e = math.radians(el); T = Vector((0, 0, tz)); co.location = T + dist * Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); co.rotation_euler = (co.location - T).to_track_quat('Z', 'Y').to_euler()
    for k, az, le in L: d = a + math.radians(az * -side); k.rotation_euler = Vector((math.cos(d) * math.cos(math.radians(le)), math.sin(d) * math.cos(math.radians(le)), math.sin(math.radians(le)))).to_track_quat('Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = w * 2, h * 2; f = os.path.join(out, 'grey_%s.png' % ('left' if side > 0 else 'right')); sc.render.filepath = f; bpy.ops.render.render(write_still=True); M = load(f); al = M[..., 3] > .5
    x0, x1, y0, y1 = box(mask); u0, u1, v0, v1 = box(al); s = (y1 - y0) / (v1 - v0); yy, xx = np.mgrid[0:h, 0:w]; cx, cy = (x0 + x1) / 2, y1; ux = ((xx - cx) / s + (u0 + u1) / 2); uy = ((yy - cy) / s + v1); i, j = np.clip(np.round(uy).astype(int), 0, M.shape[0] - 1), np.clip(np.round(ux).astype(int), 0, M.shape[1] - 1); inside = (ux >= 0) & (ux < M.shape[1]) & (uy >= 0) & (uy < M.shape[0]); mine = al[i, j] & inside
    print('CHK %s: outlines agree %.3f (shared / together), width to height %.3f, reference %.3f' % (os.path.basename(f), (mine & mask).sum() / (mine | mask).sum(), (u1 - u0) / (v1 - v0), (x1 - x0) / (y1 - y0)))
    bg = np.full((h, w, 3), .222); rgb = np.where((M[i, j, 3:] * inside[..., None]) > 0, M[i, j, :3] * M[i, j, 3:] + bg * (1 - M[i, j, 3:]), bg); over = np.stack([mask * .85, mine * .75, mine * .75], -1) + .08; rows.append(np.concatenate([R[..., :3], rgb, over], 1))
W = min(r.shape[1] for r in rows); I = np.concatenate([r[:, :W] for r in rows], 0); hh, ww = I.shape[:2]; im = bpy.data.images.new('s', ww, hh); im.colorspace_settings.name = 'sRGB'; im.pixels.foreach_set(np.concatenate([I, np.ones((hh, ww, 1))], -1).astype(np.float32)[::-1].ravel()); im.filepath_raw = os.path.join(out, 'frogs_compare.png'); im.file_format = 'PNG'; im.save(); print('CHK %.0fs' % (time.time() - t0))
