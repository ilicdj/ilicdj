"""blender -b --factory-startup -P compose15.py -- <version 13 master.blend> <folder with band_09.npz of version 13> <version 15 master.blend>
Opens the master of version 13, takes the intact tumbler and the old pieces off the bench, foot, reflections, fruit and masks included, lays the one broken glass of version 15 there and saves under a new
name. Glass is the whole of the mesh `still_glass`. Its fruit shares `still_accents` with the straw hat: there only what is not hat (regions 8 and 10) goes. The master of version 13 is only read."""
import sys, os, json, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
import glass15
src, bands, out = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:3]); t0 = time.time(); assert src != out; bpy.ops.wm.open_mainfile(filepath=src); HAT, NEUTRAL = (8, 10), 5 / 2048       # NEUTRAL: a texel of the old atlases that shows nothing
G, A = bpy.data.objects['still_glass'], bpy.data.objects['still_accents']; count = {o.name: len(o.data.vertices) for o in bpy.data.objects if o.type == 'MESH'}
(g, p), facts = glass15.objects(False, bands); [print('CHK', k, v) for k, v in facts.items()]


def regions(me): li, u, r = np.empty(len(me.loops), np.int32), np.empty(len(me.loops) * 2, np.float32), np.zeros(len(me.vertices), int); me.loops.foreach_get('vertex_index', li); me.uv_layers['mask'].data.foreach_get('uv', u); r[li] = np.round(u[::2] * 16).astype(int); return r


def points(me): v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); return v.reshape(-1, 3)


for q, o in ((g, G), (p, A)):                                                            # the same layers in the same order as the meshes of the master
    me = q.data; mask = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['mask'].data.foreach_get('uv', mask); me.uv_layers.remove(me.uv_layers['mask']); me.uv_layers.new(name='atlas').data.foreach_set('uv', np.full(len(me.loops) * 2, NEUTRAL, np.float32)); me.uv_layers.new(name='mask').data.foreach_set('uv', mask); [me.materials.append(m) for m in o.data.materials]; q.location = o.location
old = G.data; n = old.name; G.data = g.data; bpy.data.meshes.remove(old); G.data.name = n; bpy.data.objects.remove(g); print('CHK still_glass', len(G.data.vertices), 'points', len(G.data.polygons), 'faces')
me = A.data; r = regions(me); hat = points(me)[np.isin(r, HAT)].copy(); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.flatnonzero(~np.isin(r, HAT)).tolist()], context='VERTS'); bm.to_mesh(me); bm.free()
colour = {i: c for i, c in ((6, (.560, .030, .034)), (7, (.860, .600, .230)), (2, (.090, .235, .060)))}; m2 = p.data; r2 = regions(m2); li = np.empty(len(m2.loops), np.int32); m2.loops.foreach_get('vertex_index', li); m2.color_attributes.new('target_colour', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.array([(*colour[i], 1.) for i in r2[li]], np.float32).ravel())
if 'shard' in me.attributes: me.attributes.remove(me.attributes['shard'])
home = list(A.users_collection); [c.objects.unlink(p) for c in list(p.users_collection)]; bpy.context.scene.collection.objects.link(p); bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); hidden = [(c, c.hide_viewport) for c in home]; [setattr(c, 'hide_viewport', False) for c in home]; A.hide_set(False); p.select_set(True); A.select_set(True); bpy.context.view_layer.objects.active = A; bpy.ops.object.join(); [setattr(c, 'hide_viewport', h) for c, h in hidden]
me = A.data; r = regions(me); same = np.array_equal(points(me)[np.isin(r, HAT)], hat); k = json.loads(A['regions']); [k.pop(q, None) for q in ('berry', 'seed')]; A['regions'] = json.dumps(k); print('CHK still_accents', len(me.vertices), 'points, regions', np.unique(r).tolist(), 'hat to the last digit:', same, [u.name for u in me.uv_layers], [m.name for m in me.materials]); assert same
moved = [o.name for o in bpy.data.objects if o.type == 'MESH' and o.name not in ('still_glass', 'still_accents') and count.get(o.name) != len(o.data.vertices)]; assert not moved, moved
bpy.ops.outliner.orphans_purge(do_recursive=True); os.makedirs(os.path.dirname(out), exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print('CHK saved %.0f MB %.0fs' % (os.path.getsize(out) / 1e6, time.time() - t0))
