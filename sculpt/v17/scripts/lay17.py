"""blender -b --factory-startup -P lay17.py -- <build folder of version 15> <folder with the new bands 8 and 9> <build folder of version 17>
Lays the new photograph of the left half of the bench into those of version 15: without frogs, and with the broken glass as a solid thing again, which shades the bench and has a shading of its own.
Every pixel outside a soft frame keeps its old value, so hat, plaque and everything else do not change."""
import os, sys
import numpy as np
old, new, out = sys.argv[-3:]; P = 64; X = (np.arange(1920) + .5) / P - 15; step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
for band in (8, 9):
    a, b = (np.load(os.path.join(q, 'band_%02d.npz' % band)) for q in (old, new)); Y = band * 12 + (np.arange(a['z'].shape[0]) + .5) / P; m = (step(2.4, 1.4, X)[None] * step(101.5, 102.5, Y)[:, None] * step(112.5, 111.5, Y)[:, None]).astype(np.float32); d = {}
    for k in a.files:
        w = m if a[k].ndim == 2 else m[..., None]; far = np.abs(a[k].astype(np.float32) - b[k].astype(np.float32))[m == 0]; print('CHK band %d %-4s off by %.4f at most outside the frame' % (band, k, far.max()))
        d[k] = (a[k] * (1 - w) + b[k] * w).astype(np.float16); d[k][m == 0] = a[k][m == 0]
    np.savez(os.path.join(out, 'band_%02d.npz' % band), **d); print('CHK band', band, 'new in %.0f %% of it' % (100 * (m > 0).mean()))
