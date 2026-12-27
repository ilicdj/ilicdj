"""blender -b --factory-startup -P compose7.py -- <version 6 master.blend> <build dir with v_*.blend> <version 7 master.blend>
Opens the master of version 6, puts the changed scenes in place of the old ones, hangs the 707 plaque over the bench and saves under a new name.
The master of version 6 is only read. Names, collections, materials, masks and custom properties stay as they are."""
import sys, os, math, time
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'v6', 'scripts')]
import bpy, bmesh, numpy as np
from mathutils import Matrix
from layout7 import PLACE7, keep_one_glass, cut_sign, forget
from still6 import R_ as REGION
src, D, out = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:3]); t0 = time.time(); assert src != out
bpy.ops.wm.open_mainfile(filepath=src); UP = Matrix.Rotation(math.radians(90), 4, 'X'); NEUTRAL = 5 / 2048                              # a texel of the old atlases that shows nothing, see unwrap() in assemble6.py
arr = lambda me, what, attr, n, t=np.float32: (lambda v: (what.foreach_get(attr, v), v.reshape(-1, n) if n > 1 else v)[1])(np.empty(len(what) * n, t))


def clean(me):
    bm = bmesh.new(); bm.from_mesh(me)
    for _ in range(4):
        bad = {f for e in bm.edges if len(e.link_faces) > 2 for f in sorted(e.link_faces, key=lambda f: f.calc_area())[:len(e.link_faces) - 2]} | {f for f in bm.faces if f.calc_area() < 1e-9}
        if not bad: break
        bmesh.ops.delete(bm, geom=list(bad), context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free()


def swap(old, new, M_, loc):
    """The old object keeps its name, place in the collections, material and properties, and gets the new shape."""
    o = bpy.data.objects[old]; me, was = new.data, o.data; mats = list(was.materials); me.materials.clear(); [me.materials.append(m) for m in mats]
    me.transform(M_); me.update(); o.data = me; o.location = loc; bpy.data.objects.remove(new); n = was.name; bpy.data.meshes.remove(was); me.name = n; return o


def flat_uv(me, name='atlas'): u = me.uv_layers.get(name) or me.uv_layers.new(name=name); u.data.foreach_set('uv', np.full(len(me.loops) * 2, NEUTRAL, np.float32))


for n, (x, y, s, rot) in PLACE7.items():
    M_ = UP @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(s, 4); loc = (x, 0, y)
    with bpy.data.libraries.load(os.path.join(D, 'v_%s.blend' % n)) as (a, d): d.objects = list(a.objects)
    got = {o.name.split('.')[0]: o for o in d.objects}; lo, hi = got.pop(n), got.pop(n + '_high'); clean(lo.data)
    for q in [q.name for q in lo.data.attributes if q.name == 'body']: lo.data.attributes.remove(lo.data.attributes[q])
    flat_uv(lo.data); o = swap(n, lo, M_, loc); swap(n + '_high', hi, M_, loc); print('CHK placed', n, len(o.data.polygons), 'faces', tuple(round(q, 2) for q in o.dimensions))
    if got: pieces = got                                                                        # coloured and clear parts of the scene; only what is new among them is used below
# Hat and whole glass are the meshes of version 6. What is left of the other glass is new and joins them, with the same regions, masks and properties
FRESH = {'still_glass': ('shards',), 'still_accents': ('shard_berry', 'shard_seed', 'shard_crown')}
for n, keys in FRESH.items():
    o = bpy.data.objects[n]; me = o.data; print('CHK', n, 'hat %d, glass %d, of %d points' % keep_one_glass(me, me.uv_layers['mask'] if n == 'still_accents' else None)); flat_uv(me); new = []; me.attributes.new('shard', 'FLOAT', 'POINT')
    for k in keys:
        q = pieces.pop('still__' + k); m2 = q.data; m2.materials.clear(); [m2.materials.append(m) for m in me.materials]
        if n == 'still_glass': keep = arr(m2, m2.uv_layers['mask'].data, 'uv', 2).copy(); m2.uv_layers.remove(m2.uv_layers['mask'])
        else: i, c, ro = REGION['crown' if k == 'shard_crown' else k]; keep = np.tile(np.array([i / 16, 1 - ro], np.float32), (len(m2.loops), 1)); m2.color_attributes.new('target_colour', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.tile(np.array([*c, 1.], np.float32), len(m2.loops)))
        flat_uv(m2); m2.uv_layers.new(name='mask').data.foreach_set('uv', keep.ravel()); m2.attributes.new('shard', 'FLOAT', 'POINT').data.foreach_set('value', np.ones(len(m2.vertices), np.float32)); x, y, s, rot = PLACE7['still']; m2.transform(UP @ Matrix.Scale(s, 4)); q.location = o.location; [c.objects.unlink(q) for c in list(q.users_collection)]; bpy.context.scene.collection.objects.link(q); new.append(q)
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in new]; o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); print('CHK', n, len(o.data.polygons), 'faces', [u.name for u in o.data.uv_layers], [m.name for m in o.data.materials])
for q in pieces.values(): bpy.data.objects.remove(q)
for k in ('door', 'door_high'): o = bpy.data.objects[k]; o.location = cut_sign(o.data); print('CHK', k, len(o.data.polygons), 'faces of the plaque at', tuple(round(q, 2) for q in o.location))
print('CHK the wall has forgotten old outlines at', forget([o for o in bpy.data.objects if o.name.startswith('wall_')]), 'points')
bpy.ops.outliner.orphans_purge(do_recursive=True); os.makedirs(os.path.dirname(out), exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print('CHK saved %.0f MB %.0fs' % (os.path.getsize(out) / 1e6, time.time() - t0))
