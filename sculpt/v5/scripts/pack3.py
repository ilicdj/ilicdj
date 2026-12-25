"""-- <dir> <texture dir> : six lighting states -> two RGB master textures per atlas. stored = sqrt(light / LMAX), light 1.0 = bare flat wall."""
import sys, os, json, math
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from wall_lib import *
from layout3 import *
from relief import *
D, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(OUT, exist_ok=True); A = 2048; plan = json.load(open(os.path.join(D, 'plan.json'))); NAMES = ['tech_and_interests_a', 'tech_and_interests_b', 'tech_and_interests_c', 'tech_and_interests_d', 'starry_night', 'bare_wall', 'coloured_parts']
bpy.ops.wm.read_factory_settings(use_empty=True); R = np.ones((7, A, A, 6), np.float32); keys = ['%03d' % round(h * 100) for h in HEIGHTS]; seen = []
def put(k, x, y, f):
    z = np.load(f); v = np.stack([z[q] for q in keys], -1); h, w = v.shape[:2]; y0, x0 = max(0, -y), max(0, -x); y1, x1 = min(h, A - y), min(w, A - x); R[k, y + y0:y + y1, x + x0:x + x1] = v[y0:y1, x0:x1]
for n, p in plan.items():
    f = os.path.join(D, 'l_%s.npz' % n)
    if os.path.exists(f): put(p['atlas'], p['x'] - 6, p['y'] - 6, f); seen.append(n)
kw, cells = wall_cells()
for k, (x0, y0, ylo, W_, H_) in enumerate(cells):
    f = os.path.join(D, 'l_wall_%d.npz' % (k + 1))
    if os.path.exists(f): put(5, x0 - 2, y0 - 2, f); seen.append('wall_%d' % (k + 1))
R[:, :10, :10] = 1 - .45 * np.array(HEIGHTS, np.float32)             # faces that never look at the viewer
print('CHK items', len(seen), 'over range %.4f%%' % (100 * (R > LMAX).mean())); E = np.sqrt(np.clip(R / LMAX, 0, 1)); np.save(os.path.join(D, 'relief_all.npy'), R.astype(np.float16))
for k, n in enumerate(NAMES):
    for j, q in enumerate('AB'):
        m = bpy.data.images.new('x', A, A, alpha=False); m.colorspace_settings.name = 'Non-Color'; px = np.concatenate([E[k, ..., 3 * j:3 * j + 3], np.ones((A, A, 1), np.float32)], -1); m.pixels.foreach_set(px.ravel()); m.filepath_raw = os.path.join(OUT, 'relief_lighting_%s_%s.png' % (q, n)); m.file_format = 'PNG'; m.save(); bpy.data.images.remove(m)
# the in-between test: 50 % rendered for real against the blend of its neighbours
for n in list(plan) + ['wall_%d' % (k + 1) for k in range(BANDS)]:
    f = os.path.join(D, 'lx_%s.npz' % n)
    if not os.path.exists(f): continue
    z, t = np.load(os.path.join(D, 'l_%s.npz' % n)), np.load(f)
    for q in t.files:
        h = int(q) / 100; i = min(int(h * 5), 4); a = h * 5 - i; b = z[keys[i]] * (1 - a) + z[keys[i + 1]] * a; e = b - t[q]; far = z['000'] * (1 - h) + z['100'] * h - t[q]
        print('CHK between %s %s: rms %.4f, 99th pct %.4f, bias %+.4f | two states only: rms %.4f, 99th pct %.4f' % (n, q, np.sqrt((e ** 2).mean()), np.percentile(np.abs(e), 99), e.mean(), np.sqrt((far ** 2).mean()), np.percentile(np.abs(far), 99)))
