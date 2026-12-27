"""blender --background --factory-startup --python assemble.py -- <built pieces dir> <project dir>
Puts every piece on one bare wall, saves the .blend and exports the GLB."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Matrix
from layout import *
sys.dont_write_bytecode = True
src, proj = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
mat = bpy.data.materials.new('Plaster'); mat.use_nodes = True
b = mat.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.62, .63, .64, 1); b.inputs['Roughness'].default_value = .85
UP = Matrix.Rotation(math.radians(90), 4, 'X')
def coll(n):
    c = bpy.data.collections.new(n); sc.collection.children.link(c); return c
def bring(f, names):
    with bpy.data.libraries.load(os.path.join(src, f)) as (a, d): d.objects = list(names)
    return d.objects
def clean(me):
    """Edges shared by three or more faces break Draco (it invents long needles), so take the smallest extra faces away and part what still touches."""
    bm = bmesh.new(); bm.from_mesh(me); n = len(bm.faces)
    for _ in range(4):
        bad = {f for e in bm.edges if len(e.link_faces) > 2 for f in sorted(e.link_faces, key=lambda f: f.calc_area())[:len(e.link_faces) - 2]}
        bad |= {f for f in bm.faces if f.calc_area() < 1e-9}
        if not bad: break
        bmesh.ops.delete(bm, geom=list(bad), context='FACES')
    seen, dup = set(), []
    for f in bm.faces:
        k = frozenset(v.index for v in f.verts)
        if k in seen: dup.append(f)
        seen.add(k)
    bmesh.ops.delete(bm, geom=dup, context='FACES')
    if n != len(bm.faces): print('CHK cleaned', me.name, n - len(bm.faces), 'faces')
    bm.to_mesh(me); bm.free()
def place(o, c, x, y, s, rot):
    clean(o.data); me = o.data; me.materials.clear(); me.materials.append(mat)
    me.transform(UP @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(s, 4)); me.validate(); me.update()
    for q in list(o.users_collection): q.objects.unlink(o)
    c.objects.link(o); o.location = (x, 0, y); me.name = o.name
m, f, w = coll('01 Motifs'), coll('02 Footer'), coll('03 Bare wall')
for n, (x, y, s, r) in PLACE.items(): place(bring('p_%s.blend' % n, [n])[0], m, x, y, s, r)
for k, o in enumerate(bring('footer.blend', ['footer_left', 'footer_centre', 'footer_right'])): place(o, f, (k - 1) * 13.2 * FOOTER_S, FOOTER_Y, FOOTER_S, 0)
top = FOOTER_Y + 5 * FOOTER_S                                   # wall stops where the footer relief starts
from wall_lib import read_mesh, decimate
d = np.load(os.path.join(src, 'wall.npz')); h, xs, ys = d['h'], d['xs'], d['ys']; nx, nz = h.shape
X, Z = np.meshgrid(xs, ys, indexing='ij')
v = np.stack([X, -h, Z], -1).reshape(-1, 3).astype(np.float32); i = np.arange(len(v)).reshape(nx, nz)
q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
def mesh(name, v, f):
    me = bpy.data.meshes.new(name); n, k = f.shape
    me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); me.loops.add(n * k); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel())
    me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * k, k, dtype=np.int32)); me.update(calc_edges=True); me.validate(); me.shade_smooth(); return me
full = bpy.data.objects.new('wall_full', mesh('wall_full', v, q)); sc.collection.objects.link(full)
bpy.context.view_layer.update()
mod = full.modifiers.new('t', 'TRIANGULATE'); dm = full.modifiers.new('d', 'DECIMATE'); dm.ratio = 470000 / (2 * len(q))
me = bpy.data.meshes.new_from_object(full.evaluated_get(bpy.context.evaluated_depsgraph_get()))
v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
gx, gz = np.gradient(h, xs, ys)                                 # shade from the full carving, not from the thinned triangles
fx, fz = np.clip((v[:, 0] - xs[0]) / (xs[1] - xs[0]), 0, nx - 1.001), np.clip((v[:, 2] - ys[0]) / (ys[1] - ys[0]), 0, nz - 1.001)
i0, j0 = fx.astype(int), fz.astype(int); a, b_ = fx - i0, fz - j0
at = lambda G: G[i0, j0] * (1 - a) * (1 - b_) + G[i0 + 1, j0] * a * (1 - b_) + G[i0, j0 + 1] * (1 - a) * b_ + G[i0 + 1, j0 + 1] * a * b_
no = np.stack([-at(gx), -np.ones(len(v)), -at(gz)], -1); no /= np.linalg.norm(no, axis=1, keepdims=True)
t = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', t); t = t.reshape(-1, 3)
p_, q_, r_ = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; back = np.cross(q_ - p_, r_ - p_)[:, 1] > 0; t[back] = t[back][:, ::-1]   # thinning can fold a face over
bpy.data.objects.remove(full)
BANDS = 7; band = np.clip(((-v[t][:, :, 2].mean(1)) / -top * BANDS).astype(int), 0, BANDS - 1)
for k in range(BANDS):                                          # one surface cut into bands: same edge points, same normals, no seam
    u, inv = np.unique(t[band == k], return_inverse=True)
    b_ = mesh('wall_%d' % (k + 1), v[u], inv.reshape(-1, 3)); b_.normals_split_custom_set_from_vertices(no[u].tolist()); b_.materials.append(mat)
    w.objects.link(bpy.data.objects.new(b_.name, b_))
exp = [o for c in (m, f, w) for o in c.objects]
st = coll('Studio (not exported)')
cam = bpy.data.objects.new('Wall camera', bpy.data.cameras.new('Wall camera')); st.objects.link(cam); cam.location = (0, -40, -65); cam.rotation_euler = (math.radians(90), 0, 0)
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 135; cam.data.clip_end = 200; sc.camera = cam
sun = bpy.data.objects.new('Key', bpy.data.lights.new('Key', 'SUN')); st.objects.link(sun); sun.data.energy = 3; sun.data.angle = .05; sun.rotation_euler = (math.radians(48), math.radians(-28), 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(proj, 'sculpt', 'creative-wall.blend'))
for o in exp: o.select_set(True)
g = os.path.join(proj, 'app', 'assets', 'creative-wall.glb')
bpy.ops.export_scene.gltf(filepath=g, export_format='GLB', use_selection=True, export_yup=True, export_texcoords=False, export_normals=True, export_animations=False,
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=15, export_draco_normal_quantization=9)
print('CHK assembled', len(exp), 'objects', sum(len(o.data.polygons) for o in exp), 'tris', '%.2f MB' % (os.path.getsize(g) / 1e6))
