"""python lay16.py <build folder of version 15> <folder with bands 8 and 9 of version 16, taken with CLEAR=1> <build folder of version 16>     (or: blender -b -P lay16.py -- ...)
Lays the arrow into the photographs of version 15. Only a frame around it is new. Light from the sky is multiplied by what the arrow has changed about it, so the contact shadows of the broken glass
stay as contact15.py made them, and every pixel outside the frame keeps its value."""
import os, sys
import numpy as np
old, shot, new = sys.argv[-3:]; P = 64; X = (np.arange(1920) + .5) / P - 15; step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); FRAME = (-6.6, -2.2, 105.5, 108.7)           # left, right, top, foot in wall units
for b in (8, 9):
    a, c, k = (dict(np.load(os.path.join(q, 'band_%02d.npz' % b))) for q in (old, shot, os.path.join(old, 'clear'))); Y = b * 12 + (np.arange(len(a['z'])) + .5) / P
    m = (step(FRAME[0], FRAME[0] + .4, X) * step(FRAME[1], FRAME[1] - .4, X))[None] * (step(FRAME[2], FRAME[2] + .4, Y) * step(FRAME[3], FRAME[3] - .4, Y))[:, None]; here = np.abs(c['z'].astype(np.float32) - k['z'].astype(np.float32)) > 1e-3; assert not (here & (m < .999)).any(), 'the arrow leaves its frame'
    grow = here.copy()
    for _ in range(2): grow[1:] |= grow[:-1].copy(); grow[:-1] |= grow[1:].copy(); grow[:, 1:] |= grow[:, :-1].copy(); grow[:, :-1] |= grow[:, 1:].copy()
    for q in ('n', 'z', 'fz'): a[q] = np.where(grow[..., None] if a[q].ndim == 3 else grow, c[q], a[q])
    halo = here.astype(np.float32)                                                      # a thin dark line where it sits on the plaster. The sun runs along the lower wing, which would melt into the wall without it
    for ax in (0, 1, 0, 1): halo = sum(np.roll(halo, k, ax) for k in range(-1, 2)) / 3
    touch = 1 - .62 * halo * ~here
    for q in ('sky', 'fsky'): r = np.clip(c[q].astype(np.float32) / np.maximum(k[q].astype(np.float32), .02), 0, 3); a[q] = np.clip(a[q].astype(np.float32) * (1 + (r - 1) * m) * touch, 0, 1.2).astype(np.float16)
    np.savez(os.path.join(new, 'band_%02d.npz' % b), **a); print('CHK band', b, 'arrow on %d pixels, frame %.1f %% of the band' % (here.sum(), 100 * (m > 0).mean()))
