"""blender -b --factory-startup -P compose13.py -- <version 12 master.blend> <version 13 master.blend>
Opens the master of version 12, hangs the lamp among the coloured parts and saves under a new name. Nothing else is touched, and the master of version 12 is only read.
Being a coloured part, the lamp darkens the plaster round it in the front views but is never in them itself, see gbuffer.py."""
import sys, os, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, lamp13
src, out = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:2]); t0 = time.time(); assert src != out; bpy.ops.wm.open_mainfile(filepath=src)
home, = [c for c in bpy.data.collections if c.name.startswith('02')]; before = len(bpy.data.objects); assert not [o for o in bpy.data.objects if o.name.startswith('lamp_')]
for o in lamp13.build(bpy): home.objects.link(o); print('CHK', o.name, len(o.data.vertices), 'points at', tuple(round(q, 2) for q in o.location), [m.name for m in o.data.materials], 'in', home.name)
assert len(bpy.data.objects) == before + 2; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print('CHK saved %.0f MB %.0fs' % (os.path.getsize(out) / 1e6, time.time() - t0))
