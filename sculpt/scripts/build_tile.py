"""blender --background --factory-startup --python build_tile.py -- <tile> <outdir>"""
import sys, os, time, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from wall_lib import *
name, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
T = {}
for m in ('scenes_tech', 'scenes_interests'):
    try:
        T.update(importlib.import_module(m).TILES)
    except ModuleNotFoundError as e:
        if e.name != m: raise
t0 = time.time()
fn, post = T[name]
M = Soup(); fn(M); t1 = time.time()
ob = finish(name, M, post=post); t2 = time.time()
z = np.array([v.co.z for v in ob.data.vertices])
print('TILE', name, 'tris', len(ob.data.polygons), 'depth pct', np.percentile(z, [50, 75, 90, 99, 100]).round(2).tolist(), 'build %.0fs finish %.0fs' % (t1 - t0, t2 - t1), flush=True)
bpy.data.libraries.write(os.path.join(out, name + '.blend'), {ob})
studio([ob], os.path.join(out, name + '.png'))
print('DONE', name, '%.0fs' % (time.time() - t0))
