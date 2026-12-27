"""-- <dir> : three abutting parts from the relief, full and light."""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from wall_lib import *
D = sys.argv[sys.argv.index('--') + 1]; bpy.ops.wm.read_factory_settings(use_empty=True); d = np.load(os.path.join(D, 'footer.npz')); z, x, y = d['z'].astype(float), d['x'], d['y']; m = (len(x) - 1) // 3; obs = []; N = np.stack([-np.gradient(z, x, axis=0), -np.gradient(z, y, axis=1), np.ones_like(z)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); Ns = np.stack([blur(N[..., k], 1) for k in range(3)], -1); Ns /= np.linalg.norm(Ns, axis=-1, keepdims=True)
for k in range(3):
    s = slice(k * m, (k + 1) * m + 1); X, Y = np.meshgrid(x[s] - (k - 1) * 13.2, y, indexing='ij'); i = np.arange(X.size).reshape(X.shape); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); v = np.stack([X, Y, z[s]], -1).reshape(-1, 3)
    hi = bpy.data.objects.new('footer_%d_high' % k, to_mesh('footer_%d_high' % k, v, q)); hi.data.shade_smooth(); lo = bpy.data.objects.new('footer_%d' % k, hi.data.copy())
    for o in (hi, lo): bpy.context.scene.collection.objects.link(o)
    g = lo.vertex_groups.new(name='inner'); g.add(i[2:-2].ravel().tolist(), 1, 'REPLACE'); md = lo.modifiers.new('d', 'DECIMATE'); md.ratio = 92000 / (2 * len(q)); md.vertex_group = 'inner'; md.vertex_group_factor = 10; md.use_collapse_triangulate = True
    me = evaluated(lo); lo.modifiers.clear(); lo.vertex_groups.clear(); lo.data = me; me.name = 'footer_%d' % k; me.shade_smooth(); v, _, _ = read_mesh(me); ix = np.clip(((v[:, 0] + (k - 1) * 13.2 - x[0]) / (x[1] - x[0])).round().astype(int), 0, len(x) - 1); iy = np.clip(((v[:, 1] - y[0]) / (y[1] - y[0])).round().astype(int), 0, len(y) - 1); me.normals_split_custom_set_from_vertices(Ns[ix, iy].tolist())
    print('TILE footer', k, len(q) * 2, len(me.polygons), flush=True); obs += [hi, lo]
bpy.data.libraries.write(os.path.join(D, 'footer.blend'), set(obs), compress=True)
