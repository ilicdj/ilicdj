"""-- <built dir> : the calm ground. A trowelled surface, a few long drags that answer the motifs, streaks near the water. No stamps, no halos."""
import sys, os, math, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from wall_lib import *
from layout2 import *
src = sys.argv[sys.argv.index('--') + 1]; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); H = .034
nx, ny = int(round(WALL_W / H)) + 1, int(round(-TOP / H)) + 1; xs, ys = np.linspace(-WALL_W / 2, WALL_W / 2, nx), np.linspace(TOP, 0, ny); X, Y = np.meshgrid(xs, ys, indexing='ij')
K = 4; cn, cm = nx // K + 1, ny // K + 1; occ, wat = np.zeros((cn, cm)), np.zeros((cn, cm))                     # coarse map of where things are
for n, (px, py, s, rot) in PLACE.items():
    with bpy.data.libraries.load(os.path.join(src, 'v_%s.blend' % n)) as (a, d): d.objects = [n]
    me = d.objects[0].data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v = v[v[:, 2] > .10] * s; c, q = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    i = ((px + v[:, 0] * c - v[:, 1] * q + WALL_W / 2) / H / K).astype(int); j = ((py + v[:, 0] * q + v[:, 1] * c - TOP) / H / K).astype(int); k = (i >= 0) & (i < cn) & (j >= 0) & (j < cm); occ[i[k], j[k]] = 1
    if n in WATER: wat[i[k], j[k]] = 1
def up(F):
    fx, fy = np.arange(nx) / K, np.arange(ny) / K; i, j = np.minimum(fx.astype(int), cn - 2), np.minimum(fy.astype(int), cm - 2); a, b = (fx - i)[:, None], (fy - j)[None]
    return F[np.ix_(i, j)] * (1 - a) * (1 - b) + F[np.ix_(i + 1, j)] * a * (1 - b) + F[np.ix_(i, j + 1)] * (1 - a) * b + F[np.ix_(i + 1, j + 1)] * a * b
wide = blur(blur(occ, 8), 8); gx, gy = np.gradient(blur(blur(occ, 12), 12)); flow = np.arctan2(gy, gx) + pi / 2; wet = np.clip(blur(blur(wat, 10), 10) * 3, 0, 1)
h = np.zeros((nx, ny), np.float32); rng = np.random.default_rng(21); cy_ = np.linspace(TOP, 0, cm)[None] * np.ones((cn, 1)); near_f = np.exp(-((cy_ - TOP) / 3.2) ** 2)
def drag(x, y, a, L, w, A, k, sg, ph):
    R = L * 1.05 + w * 2; i0, i1, j0, j1 = max(0, int((x - R + WALL_W / 2) / H)), min(nx, int((x + R + WALL_W / 2) / H)), max(0, int((y - R - TOP) / H)), min(ny, int((y + R - TOP) / H))
    if i1 - i0 < 3 or j1 - j0 < 3: return
    dx, dy = X[i0:i1, j0:j1] - x, Y[i0:i1, j0:j1] - y; u = (dx * math.cos(a) + dy * math.sin(a)) / L; v = (-dx * math.sin(a) + dy * math.cos(a) - k * u * u * L) / (w * (1 + .3 * np.sin(2.2 * u + ph))) * sg
    env = np.clip(1 - u * u, 0, 1) ** 1.2 * (.7 + .3 * np.sin(3.1 * u + ph)); f = A * env * (np.exp(-((v - .70) / .42) ** 2) + .50 * sstep(-1.3, .6, v) * sstep(1.25, .7, v) * (1 + .16 * np.sin(v * 9 + ph))); h[i0:i1, j0:j1] = np.maximum(h[i0:i1, j0:j1], f)
def pick(W, n): p = W.ravel() / W.sum(); k = rng.choice(p.size, n, p=p); return zip(k // cm, k % cm)
gate = sstep(.05, .5, noise2(np.arange(cn)[:, None] * H * K, np.arange(cm)[None] * H * K, .13, 5.0))
for i, j in pick(sstep(.02, .22, wide) * (1 - occ) * gate * (1 - wet) + 1e-9, 300): drag(i * H * K - WALL_W / 2, TOP + j * H * K, flow[i, j] + rng.normal(0, .25), rng.uniform(.8, 2.4), rng.uniform(.22, .60), rng.uniform(.012, .032), rng.normal(0, .15), rng.choice([-1, 1]), rng.uniform(0, 6))
for i, j in pick(wet * (1 - occ) + 1e-9, 150): drag(i * H * K - WALL_W / 2, TOP + j * H * K, rng.normal(0, .05), rng.uniform(.9, 3.2), rng.uniform(.06, .16), rng.uniform(.015, .045), rng.normal(0, .05), rng.choice([-1, 1]), rng.uniform(0, 6))
for i, j in pick(near_f * (1 - occ) + 1e-9, 230): drag(i * H * K - WALL_W / 2, TOP + j * H * K, .22 * math.sin((i * H * K) * .5) + rng.normal(0, .10), rng.uniform(.7, 2.4), rng.uniform(.07, .16), rng.uniform(.02, .06) * near_f[i, j] ** .5, rng.normal(0, .12), rng.choice([-1, 1]), rng.uniform(0, 6))
def ns(fx, fy, z): return noise(np.stack([X * fx, Y * fy, np.full_like(X, z)], -1), 1.0)
g = ns(.22, .16, 0.) + .5 * ns(.55, .42, 3.); t = np.zeros_like(h)
for a, z in ((.5, 7.), (-.7, 11.), (1.9, 15.)):                       # three directions of trowelling, each only where the hand happened to go
    u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a); t += sstep(.0, .5, noise(np.stack([X * .17, Y * .17, np.full_like(X, z + 1)], -1), 1.0)) * np.clip(noise(np.stack([u * .28, v * 1.7, np.full_like(X, z)], -1), 1.0) + .1, 0, 1)
h = h + .040 * np.clip(g + .6, 0, 1.6) + .020 * t; h = np.maximum(blur(h, 2), 0) * sstep(0, 1.1, Y - TOP)
np.savez_compressed(os.path.join(src, 'wall.npz'), h=h.astype(np.float32), xs=xs, ys=ys); print('CHK wall %dx%d mean %.3f max %.3f %.0fs' % (nx, ny, h.mean(), h.max(), time.time() - t0))
