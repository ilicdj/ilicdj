"""blender -b --factory-startup -P compose9.py -- <version 8 master.blend> <build dir with v_*.blend> <version 9 master.blend>
Opens the master of version 8, puts the two changed scenes in place of the old ones and saves under a new name. The master of version 8 is only read.
Names, places, collections, materials and custom properties stay as they are, as in sculpt/v8/scripts/compose7.py."""
import sys, os, math, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Matrix
from layout9 import PLACE9, forget9
src, D, out = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:3]); t0 = time.time(); assert src != out
bpy.ops.wm.open_mainfile(filepath=src); UP = Matrix.Rotation(math.radians(90), 4, 'X'); NEUTRAL = 5 / 2048                              # a texel of the old atlases that shows nothing, see compose7.py


def clean(me):
    bm = bmesh.new(); bm.from_mesh(me)
    for _ in range(4):
        bad = {f for e in bm.edges if len(e.link_faces) > 2 for f in sorted(e.link_faces, key=lambda f: f.calc_area())[:len(e.link_faces) - 2]} | {f for f in bm.faces if f.calc_area() < 1e-9}
        if not bad: break
        bmesh.ops.delete(bm, geom=list(bad), context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free()


def swap(old, new, M_, loc):
    o = bpy.data.objects[old]; me, was = new.data, o.data; mats = list(was.materials); me.materials.clear(); [me.materials.append(m) for m in mats]
    me.transform(M_); me.update(); assert max(abs(a - b) for a, b in zip(o.location, loc)) < 1e-4, (old, tuple(o.location), loc); o.data = me; bpy.data.objects.remove(new); n = was.name; bpy.data.meshes.remove(was); me.name = n; return o


for n, (x, y, s, rot) in PLACE9.items():
    M_ = UP @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(s, 4)
    with bpy.data.libraries.load(os.path.join(D, 'v_%s.blend' % n)) as (a, d): d.objects = list(a.objects)
    got = {o.name.split('.')[0]: o for o in d.objects}; lo, hi = got[n], got[n + '_high']; clean(lo.data)
    for q in [q.name for q in lo.data.attributes if q.name == 'body']: lo.data.attributes.remove(lo.data.attributes[q])
    u = lo.data.uv_layers.get('atlas') or lo.data.uv_layers.new(name='atlas'); u.data.foreach_set('uv', np.full(len(lo.data.loops) * 2, NEUTRAL, np.float32))
    o = swap(n, lo, M_, (x, 0, y)); swap(n + '_high', hi, M_, (x, 0, y)); print('CHK placed', n, len(o.data.polygons), 'faces', tuple(round(q, 2) for q in o.dimensions))
print('CHK the wall has forgotten old outlines at', forget9([o for o in bpy.data.objects if o.name.startswith('wall_')]), 'points')
bpy.ops.outliner.orphans_purge(do_recursive=True); os.makedirs(os.path.dirname(out), exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print('CHK saved %.0f MB %.0fs' % (os.path.getsize(out) / 1e6, time.time() - t0))
