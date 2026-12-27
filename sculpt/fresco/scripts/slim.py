"""blender -b --factory-startup -P slim.py -- <master.blend> <version 6 light.glb> <out dir> [light.glb of the version before]
Writes creative-wall.glb and creative-wall-light.glb without what only the old light pictures needed: their texture
coordinates and the baked colours. Shapes, names, places and region masks stay as they are.

high    every motif straight from the master. Bare wall and painted night from the light file: both are nearly flat, and their
        surface comes from the normal maps.
light   the light file, but every scene in NEW comes from the master and is thinned out here. Those are the scenes that changed
        after version 6. The hat keeps its light mesh. The broken glass (sculpt/v15) is not thinned either: glass15.py cuts the same
        pieces along the same lines, only in fewer steps, so rim, breaks and fruit keep their outlines. The bare wall forgets the same old outlines as the
        master does, see also sculpt/v9/scripts/layout9.py.

With the light file of the version before, `dash` and `still` are taken from there and only seal and squirrel are exchanged (sculpt/v12). The frogs go (sculpt/v17).
Everything else in those meshes, whale, branches, leaves and birds, then keeps the very same points in the light model as well.

The lamp (sculpt/v13) is not thinned: lamp13.py turns the same cross-section in fewer steps, so its profile stays what it is.

After writing, both files are read back and every mesh is compared with the master."""
import bpy, sys, os, time, math
import numpy as np
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', v, 'scripts') for v in ('v8', 'v9', 'v12', 'v13', 'v15', 'v17')]; import parts12, parts17, lamp13, glass15; from layout7 import HAT, keep_one_glass, drop, forget; from layout9 import forget9
master, lite, OUT, *LAST = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:4]); t0 = time.time()
STEP = 30.0 / (2 ** 15 - 1); FLAT = ('wall_', 'starry_night_'); MOTIFS = ['vue', 'swallows', 'ts', 'vscode', 'companion', 'pinia', 'dash', 'icons', 'people', 'git', 'pond', 'guitar', 'tennis', 'still', 'door', 'still_accents', 'still_glass', 'companion_accents', 'lamp_shade', 'lamp_mount']
# share of the faces that stays in the light file, and places (x, y in wall units, radius) whose small shapes are thinned more gently
NEW = {'git': (.42, [(11.0, -63.4, 2.2)]), 'guitar': (.62, []), 'still': (.40, [(-1.0, -108.2, 2.7), (6.8, -100.9, 2.2)]), 'door': (.55, []),
       'vscode': (.36, [(7.7, -15.6, .9)]), 'dash': (.40, [(-8.0, -43.45, 1.25), (-10.1, -51.2, .55), (-7.4, -49.0, 2.3)])}; BANDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'v13')            # front views that show the bench without the glass, see bench() in glass15.py
meshes = lambda: [o for o in bpy.data.objects if o.type == 'MESH']


def torn(me):
    """Longest edge of a mesh, and how many are longer than any that belongs there. Flat ground may have triangles of any size."""
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); up = np.maximum(-v[e[:, 0], 1], -v[e[:, 1], 1]) > .25; l = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1) * up; return float(l.max()), int((l > 1.6).sum())


def bring(names):
    with bpy.data.libraries.load(master) as (a, d): d.objects = list(names)
    for o, n in zip(d.objects, names):
        bpy.context.scene.collection.objects.link(o); o.name = n; o.parent = None
        for s in o.material_slots:                                          # the website knows the surfaces by these names, so a second `accents` must not become `accents.001`
            was = bpy.data.materials.get(s.material.name.split('.')[0])
            if was: s.material = was
    return d.objects


def thin(o, ratio, places=()):
    """As in lite.py: borders stay where they are."""
    bpy.context.view_layer.objects.active = o; g = o.vertex_groups.new(name='free'); e = {}
    for p in o.data.polygons:
        for k in p.edge_keys: e[k] = e.get(k, 0) + 1
    rim = {v for k, c in e.items() if c == 1 for v in k}; g.add([v.index for v in o.data.vertices if v.index not in rim], 1.0, 'REPLACE'); g.add(list(rim), .0, 'REPLACE')
    for x, y, r in places: g.add([v.index for v in o.data.vertices if v.index not in rim and math.hypot(v.co.x + o.location.x - x, v.co.z + o.location.z - y) < r], .30, 'REPLACE')
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True; m.vertex_group = 'free'; m.vertex_group_factor = 1.0; bpy.ops.object.modifier_apply(modifier='d'); o.vertex_groups.clear()


def without(o, box, crumbs=False):
    """Takes the animal in that box out of a mesh that has been in a file, where the order of points is lost. crumbs: and every loose bit that lay inside it."""
    v = parts12.points(o.data); x0, x1, y0, y1 = box; parent = list(range(len(v)))
    def root(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    first = {}
    for i, k in enumerate(map(tuple, np.round(v * 2000).astype(int).tolist())): parent[root(i)] = root(first.setdefault(k, i))
    e = np.empty(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get('vertices', e)
    for a, b in e.reshape(-1, 2).tolist(): parent[root(a)] = root(b)
    ids, part = np.unique([root(i) for i in range(len(v))], return_inverse=True); n = np.bincount(part); lo, hi = np.full((len(ids), 2), 9e9), np.full((len(ids), 2), -9e9); np.minimum.at(lo, part, v[:, :2]); np.maximum.at(hi, part, v[:, :2])
    ok = np.flatnonzero((n > 900) & (lo[:, 0] > x0) & (hi[:, 0] < x1) & (lo[:, 1] > y0) & (hi[:, 1] < y1)); assert len(ok) == 1, (n[ok], lo[ok], hi[ok]); k = ok[0]; out = np.arange(len(n)) == k
    if crumbs: out |= (n < 900) & (lo > lo[k]).all(1) & (hi < hi[k]).all(1)
    drop(o.data, out[part]); return int(n[out].sum())


def exchange(o, scene, ratio, places):
    """Puts the animal of the master, thinned out, in the place of the old one."""
    was = without(o, parts12.SCENES[scene][1]); q, = bring([scene]); drop(q.data, ~parts12.find(q.data, scene)); thin(q, ratio, places); [q.data.uv_layers.remove(u) for u in list(q.data.uv_layers)]; m = o.data.materials[0]; q.data.materials.clear(); q.data.materials.append(m); print('CHK', scene, 'in the light file: %d points out, %d in' % (was, len(q.data.vertices)))
    bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); o.name = scene


def write(name):
    walls = [o for o in meshes() if o.name.startswith('wall_')]; forget(walls); forget9(walls)
    for o in meshes():
        me = o.data
        for u in [u.name for u in me.uv_layers if u.name != 'mask' and not (len(me.uv_layers) > 1 and u == me.uv_layers[1])]: me.uv_layers.remove(me.uv_layers[u])
        for a in [a.name for a in me.color_attributes]: me.color_attributes.remove(me.color_attributes[a])
        for s in me.materials: s.use_nodes = False; s.name = s.name.split('.')[0]
        if o.name.startswith('wall_'):                                      # the panels keep to their common lattice, see layout3.py
            for v in me.vertices: x, y, z = (round(q / STEP) * STEP for q in v.co); v.co = (min(15.0, max(-15.0, x)), y, z)
        o.select_set(True)
    f = os.path.join(OUT, name); tris = sum(len(o.data.loop_triangles) or len(o.data.polygons) for o in meshes())
    bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', export_extras=True, export_yup=True, export_apply=False, export_image_format='NONE', export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=15, export_draco_normal_quantization=8, export_draco_texcoord_quantization=12, export_vertex_color='NONE', export_lights=False, export_cameras=False)
    print('CHK wrote %s %d tris %.2f MB %.0fs' % (name, tris, os.path.getsize(f) / 1e6, time.time() - t0), flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); bad = 0
    for o in sorted(meshes(), key=lambda o: o.name):
        l, n = torn(o.data); w = WANT.get(o.name)
        if w and l > w[0] * 1.6 + 1.5 or not o.data.materials: bad += 1; print('CHK TORN', o.name, 'longest %.1f, in the master %.1f' % (l, w[0]), n)
    print('CHK %s: %d meshes read back, %d damaged, masks on %s' % (name, len(meshes()), bad, sorted(o.name for o in meshes() if o.data.uv_layers)), flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True); WANT = {o.name: torn(o.data) for o in bring(MOTIFS)}; print('CHK master', {k: round(v[0], 1) for k, v in WANT.items() if v[0] > 1.6})
bpy.ops.import_scene.gltf(filepath=lite)
for o in [o for o in meshes() if o.name not in WANT and not o.name.startswith(FLAT)]: bpy.data.objects.remove(o)
write('creative-wall.glb')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=lite)
for n in NEW: bpy.data.objects.remove(bpy.data.objects[n])
if LAST:
    LAND = {'dash': (.60, [(-8.0, -43.45, 1.0)]), 'still': (.42, [(2.35, -98.85, .6)])}; [NEW.pop(k) for k in LAND]; have = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=LAST[0]); fresh = [o for o in bpy.data.objects if o not in have]
    for o in fresh:
        k = o.name.split('.')[0]
        if k not in LAND: bpy.data.objects.remove(o); continue
        o.name = k; was = bpy.data.materials.get(o.data.materials[0].name.split('.')[0]); o.data.materials.clear(); o.data.materials.append(was); exchange(o, k, *LAND[k])
        if k == 'still': print('CHK frogs out of the light file:', without(o, parts17.BOX, True), 'points')
for o, (ratio, places) in zip(bring(list(NEW)), NEW.values()): thin(o, ratio, places)
bpy.data.objects.remove(bpy.data.objects['still_glass']); o = bpy.data.objects['still_accents']; u = o.data.uv_layers; keep_one_glass(o.data, u[min(1, len(u) - 1)]); [u.remove(u[0]) for _ in range(len(u) - 1)]; u[0].name = 'mask'; [o.data.color_attributes.remove(q) for q in list(o.data.color_attributes)]       # hat: the light mesh of version 6
li, u, ids = np.empty(len(o.data.loops), np.int32), np.empty(len(o.data.loops) * 2, np.float32), np.zeros(len(o.data.vertices), int); o.data.loops.foreach_get('vertex_index', li); o.data.uv_layers[0].data.foreach_get('uv', u); ids[li] = np.round(u[::2] * 16).astype(int); drop(o.data, ~np.isin(ids, HAT))
(g, p), _ = glass15.objects(True, BANDS)
for q, m in ((g, 'glass_alabaster'), (p, 'accents')): q.location = o.location; q.data.materials.append(next(k for k in bpy.data.materials if k.name.split('.')[0] == m) if m != 'accents' else o.data.materials[0])
g.name = 'still_glass'; bpy.ops.object.select_all(action='DESELECT'); p.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); o.name = 'still_accents'
for o in lamp13.build(bpy, light=True): bpy.context.scene.collection.objects.link(o)
write('creative-wall-light.glb')
