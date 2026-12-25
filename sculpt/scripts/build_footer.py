"""Starry Night panorama as three abutting 13.2 wide pieces."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from wall_lib import *
from starry import starry_height, FW
out = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
t0 = time.time()
nx, ny = 3 * 480, 364
x, y = np.linspace(-FW / 2, FW / 2, nx + 1), np.linspace(-5, 5, ny + 1)
X, Y = np.meshgrid(x, y, indexing='ij')
Z = starry_height(X, Y)
Z = Z + .006 * noise2(X, Y, 5) * (Z > .05)
obs = []
for k, n in enumerate(('footer_left', 'footer_centre', 'footer_right')):
    s = slice(k * 480, (k + 1) * 480 + 1)
    P = np.stack([X[s] - (k - 1) * W, Y[s], Z[s]], -1)
    i = np.arange(P.shape[0] * P.shape[1]).reshape(P.shape[:2])
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    ob = bpy.data.objects.new(n, to_mesh(n, P.reshape(-1, 3), f))
    bpy.context.scene.collection.objects.link(ob)
    # keep the seams between pieces identical on both sides
    g = ob.vertex_groups.new(name='inner')
    inner = i[2:-2].ravel().tolist()
    g.add(inner, 1, 'REPLACE')
    d = ob.modifiers.new('d', 'DECIMATE')
    d.ratio = 95000 / (2 * len(f)); d.vertex_group = 'inner'; d.vertex_group_factor = 10; d.use_collapse_triangulate = True
    me = evaluated(ob); ob.modifiers.clear(); ob.vertex_groups.clear(); ob.data = me; me.name = n; me.shade_smooth()
    ob.location.x = (k - 1) * W
    obs.append(ob)
    print('TILE', n, 'tris', len(me.polygons), flush=True)
bpy.data.libraries.write(os.path.join(out, 'footer.blend'), set(obs))
studio(obs, os.path.join(out, 'footer.png'), scale=40.4, rx=2000, ry=520)
print('DONE footer %.0fs' % (time.time() - t0))
