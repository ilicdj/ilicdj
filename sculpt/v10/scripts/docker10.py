"""blender -b --factory-startup -P docker10.py -- <build dir>     writes marks_whale.json: which places of the whale carry which blue, for the job `pigment` of craft.py
Outlines come from the same numbers the whale was built from (sculpt/v9/scripts/whale9.py), so colour ends where the form ends. In wall units, y downwards."""
import json, math, os, sys
sys.dont_write_bytecode = True; ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path[:0] = [os.path.join(ROOT, v, 'scripts') for v in ('v9', 'v8', 'v6')]
import numpy as np
from frogs7 import curve
from layout9 import PLACE9
from whale9 import JOINTS, MID, WIDE, COLUMNS, ROWS, STACK
WIDTH, AT, TURN = 6.7, (-1.82, -2.98), -2.5                                             # as in dash9 and relief()
out = os.path.abspath(sys.argv[sys.argv.index('--') + 1]); k = WIDTH / WIDE; a = math.radians(TURN); X, Y, S, _ = PLACE9['dash']


def wall(P): p = (np.asarray(P, float) - MID) * [k, -k]; x, y = AT[0] + p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a), AT[1] + p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a); return np.c_[X + S * x, -(Y + S * y)].round(4).tolist()
ring = lambda x, y, r: [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]; rect = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def band(P, r): P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.c_[-T[:, 1], T[:, 0]] * r; return np.vstack([P + N, (P - N)[::-1]])


whole = np.vstack([np.asarray(curve(p, 10) if len(p) > 2 else p, float)[:-1] for p in JOINTS]); lip = curve([(55, 263), (70, 264.6), (88, 263), (110, 257.5), (131, 249.5)], 12); jaw = np.vstack([lip, curve([(131, 249.5), (143, 266), (162, 283), (189, 298)], 12), [(189, 312), (30, 312), (40, 262)]])
M = [('body', whole), ('bare', jaw), ('line', band(lip, 3.6)), ('bare', ring(156.5, 224.8, 14.6)), ('pupil', ring(156.5, 224.8, 9.4)), ('bare', ring(161., 219.4, 3.9))]
for box in ((53.5, 310.5, 104, 147.6), (107, 256.5, 57, 110), (210, 256.5, 9.5, 60)): M.append(('seam', rect(*box)))                                         # what lies between the containers
for c, l in STACK:
    x0, x1, y1, y0 = COLUMNS[c] + 1.55, COLUMNS[c + 1] - 1.55, ROWS[l] - (1.55 if l else -.6), ROWS[l + 1] + 1.55; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; M += [('rim', rect(x0, x1, y0, y1)), ('face', rect(x0 + 4.6, x1 - 4.6, y0 + 4.6, y1 - 4.6))] + [('rib', rect(cx + o - 2.7, cx + o + 2.7, cy - 11.6, cy + 11.6)) for o in (-11.8, 0, 11.8)]
json.dump([(n, wall(P)) for n, P in M], open(os.path.join(out, 'marks_whale.json'), 'w')); q = np.array(wall(whole)); print('CHK whale outline x %.2f..%.2f y %.2f..%.2f, %d outlines' % (q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max(), len(M)))
