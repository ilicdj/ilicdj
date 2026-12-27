"""blender -b --factory-startup -P colour16.py -- <texture dir>     writes fresco_arrow.png, the colours of the arrow seen from the front, and fresco_arrow_form.png, its slopes, finer than fresco_form_2
has them. Prints where both lie on the wall, for `frame.arrow` in wall.config.ts"""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, arrow16
out = os.path.abspath(sys.argv[sys.argv.index('--') + 1]); os.makedirs(out, exist_ok=True)
for name, (q, at) in (('fresco_arrow', arrow16.picture()), ('fresco_arrow_form', arrow16.slopes())):
    h, w = q.shape[:2]; m = bpy.data.images.new(name, w, h, alpha=True); m.colorspace_settings.name = 'Non-Color'; m.alpha_mode = 'CHANNEL_PACKED'; m.pixels.foreach_set(q[::-1].astype(np.float32).ravel()); m.filepath_raw = os.path.join(out, name + '.png'); m.file_format = 'PNG'; m.save(); print('CHK', name, '%d x %d at' % (w, h), {k: round(float(v), 4) for k, v in zip(('x', 'y', 'w', 'h'), at)})
