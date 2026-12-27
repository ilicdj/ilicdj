"""python around14.py <folder of version 13> <folder of version 14>     (or: blender -b -P around14.py -- …)
A new photograph of a band differs from the last one by a breath of noise, everywhere. This keeps the new one only where the glass stood or stands, and gives every other pixel its old value
back, so nothing else on the wall changes. Shapes must be the same in both but for rounding: checked first."""
import os, sys
import numpy as np
old, new = sys.argv[-2:]; P = 64; X = (np.arange(1920) + .5) / P - 15; step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
for band in (8, 9):
    a, f = np.load(os.path.join(old, 'band_%02d.npz' % band)), os.path.join(new, 'band_%02d.npz' % band); b = np.load(f); d = {k: b[k] for k in b.files}; b.close(); Y = band * 12 + (np.arange(d['z'].shape[0]) + .5) / P
    off = [float(np.abs(a[k].astype(np.float32) - d[k].astype(np.float32)).max()) for k in ('z', 'n')]; assert max(off) < .004, off; d['z'], d['n'] = a['z'], a['n']; m = (step(-.5, -1.5, X)[None] * step(101.5, 102.5, Y)[:, None] * step(112.5, 111.5, Y)[:, None]).astype(np.float32)
    for k in ('sky', 'fsky'): d[k] = (a[k] * (1 - m) + d[k] * m).astype(np.float16)
    np.savez(f + '.tmp.npz', **d); os.replace(f + '.tmp.npz', f); print('CHK band', band, 'new in %.0f %% of it, elsewhere as before. Shapes were off by %.5f and %.5f' % (100 * (m > 0).mean(), *off))
