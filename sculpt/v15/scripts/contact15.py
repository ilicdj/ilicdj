"""blender -b --factory-startup -P contact15.py -- <build folder of version 13> <folder with bands 8 and 9 taken with CLEAR=1> <build folder of version 15>
Light goes through clear glass, so the plaster under it is as bright as if the glass were not there. Only where a piece touches down, or nearly, a thin line stays dark. This works that line out from
the pieces themselves, lays it into the photograph taken without them, and leaves every pixel away from the glass as it was in version 13 (see around14.py)."""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import glass15
old, clear, new = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:3]); P = 64; bpy.ops.wm.read_factory_settings(use_empty=True); got, _ = glass15.build(False, old); v, f, _ = got['glass']; v = v + [.2, -104.6, 0]; T = BVHTree.FromPolygons([tuple(q) for q in v], f)
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); X = (np.arange(1920) + .5) / P - 15
def soft(a, r):
    for ax in (0, 1):
        for _ in range(3): q = np.cumsum(np.concatenate([np.repeat(np.take(a, [0], ax), r + 1, ax), a, np.repeat(np.take(a, [-1], ax), r, ax)], ax), ax); n = a.shape[ax]; a = (np.take(q, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(q, range(n), ax)) / (2 * r + 1)
    return a
A, C = ({b: dict(np.load(os.path.join(q, 'band_%02d.npz' % b))) for b in (8, 9)} for q in (old, clear)); z = np.concatenate([A[8]['z'], A[9]['z']]).astype(float); Y = 96 + (np.arange(len(z)) + .5) / P
for b in (8, 9): assert np.abs(A[b]['z'].astype(np.float32) - C[b]['z'].astype(np.float32)).max() < .004
gap = np.full(z.shape, 9.); r0, r1, c0, c1 = int((-v[:, 1].max() - 96) * P) - 2, int((-v[:, 1].min() - 96) * P) + 3, int((v[:, 0].min() + 15) * P) - 2, int((v[:, 0].max() + 15) * P) + 3
for r in range(r0, r1):
    for c in range(c0, c1):
        h = T.ray_cast(Vector((X[c], -Y[r], z[r, c] - .05)), Vector((0, 0, 1)), 3.)
        if h[0] is not None: gap[r, c] = max(0., h[0].z - z[r, c])
near = np.exp(-gap / .030) * (gap < 8); inside = (gap < 8).astype(float)
line = np.clip(1.5 * (near - soft(near, 2)), 0, 1); halo = soft(near, 2) * (1 - inside); dark = np.clip(.80 * line + .80 * halo + .04 * soft(inside, 3), 0, .60)
m = step(-.5, -1.5, X)[None] * step(101.5, 102.5, Y)[:, None] * step(112.5, 111.5, Y)[:, None]
for i, b in enumerate((8, 9)):
    s = slice(i * 768, (i + 1) * 768); d = dict(A[b])
    for k in ('sky', 'fsky'): d[k] = (A[b][k] * (1 - m[s]) + C[b][k] * (1 - (dark[s] if k == 'sky' else 0)) * m[s]).astype(np.float16)
    for k in ('fz',): d[k] = C[b][k]
    np.savez(os.path.join(new, 'band_%02d.npz' % b), **d)
print('CHK contact: %d pixels under glass, %.0f %% of them darkened by more than a tenth, darkest %.2f' % (inside.sum(), 100 * (dark[inside > 0] > .1).mean(), dark.max()))
