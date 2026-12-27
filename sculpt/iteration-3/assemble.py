"""blender --background --factory-startup --python assemble.py -- <built pieces dir> <project dir>
Puts every piece on one bare wall, saves the .blend and exports the GLB."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Matrix
from layout import *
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
def place(o, c, x, y, s, rot):
    me = o.data; me.materials.clear(); me.materials.append(mat)
    me.transform(UP @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(s, 4)); me.validate(); me.update()
    for q in list(o.users_collection): q.objects.unlink(o)
    c.objects.link(o); o.location = (x, 0, y); me.name = o.name
m, f, w = coll('01 Motifs'), coll('02 Footer'), coll('03 Bare wall')
for n, (x, y, s, r) in PLACE.items(): place(bring('p_%s.blend' % n, [n])[0], m, x, y, s, r)
for k, o in enumerate(bring('footer.blend', ['footer_left', 'footer_centre', 'footer_right'])): place(o, f, (k - 1) * 13.2 * FOOTER_S, FOOTER_Y, FOOTER_S, 0)
top = FOOTER_Y + 5 * FOOTER_S                                   # wall stops where the footer relief starts
nx, nz = 30, int(round(-top))
X, Z = np.meshgrid(np.linspace(-WALL_W / 2, WALL_W / 2, nx + 1), np.linspace(top, 0, nz + 1), indexing='ij')
v = np.stack([X, 0 * X, Z], -1).reshape(-1, 3); i = np.arange(len(v)).reshape(nx + 1, nz + 1)
q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
me = bpy.data.meshes.new('wall'); me.from_pydata(v.tolist(), [], q.tolist()); me.materials.append(mat); me.shade_smooth()
w.objects.link(bpy.data.objects.new('wall', me))
exp = [o for c in (m, f, w) for o in c.objects]
st = coll('Studio (not exported)')
cam = bpy.data.objects.new('Wall camera', bpy.data.cameras.new('Wall camera')); st.objects.link(cam); cam.location = (0, -40, -53); cam.rotation_euler = (math.radians(90), 0, 0)
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 108; cam.data.clip_end = 200; sc.camera = cam
sun = bpy.data.objects.new('Key', bpy.data.lights.new('Key', 'SUN')); st.objects.link(sun); sun.data.energy = 3; sun.data.angle = .05; sun.rotation_euler = (math.radians(48), math.radians(-28), 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(proj, 'sculpt', 'creative-wall.blend'))
for o in exp: o.select_set(True)
g = os.path.join(proj, 'app', 'assets', 'creative-wall.glb')
bpy.ops.export_scene.gltf(filepath=g, export_format='GLB', use_selection=True, export_yup=True, export_texcoords=False, export_normals=True, export_animations=False,
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=15, export_draco_normal_quantization=9)
print('CHK assembled', len(exp), 'objects', sum(len(o.data.polygons) for o in exp), 'tris', '%.2f MB' % (os.path.getsize(g) / 1e6))
