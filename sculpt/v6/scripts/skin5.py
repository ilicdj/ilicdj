"""-- <built dir> <texture dir> : the hand in the plaster.
strokes  Some three thousand pulls of a trowel, each covering part of the one before, flowing round the motifs and wandering where nothing is in their way. Their large forms go into the wall geometry
         (wall.npz, read by assemble3.py); their full detail becomes plaster_strokes.png: R = light on the strokes (0.5 = flat), G = how coarse the plaster is here.
The sand, pits and scratches are a separate tile, see grain5.py."""
import sys, os, math, time
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
D, TEX = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(TEX, exist_ok=True); t0 = time.time()
# the calm ground of version 4 first: same drags, same swellings
g = {'__name__': 'carve', '__file__': os.path.join(HERE, 'carve3.py')}; exec(compile(open(os.path.join(HERE, 'carve3.py'), encoding='utf8').read(), 'carve3.py', 'exec'), g)
from wall_lib import *
from layout3 import *
h0, X, Y, xs, ys, flow, wide, occ, wet, K, cn, cm, H = (g[k] for k in 'h X Y xs ys flow wide occ wet K cn cm H'.split()); nx, ny = h0.shape; h0 = np.asarray(h0, float); print('ground %.0fs' % (time.time() - t0), flush=True)
KEYSHARE = .606; lit = lambda gx, gy: 1 + KEYSHARE * (gx - .7 * gy)                      # same sun as the baked light: from the upper left, in front of the wall
rng = np.random.default_rng(515); S = np.zeros((nx, ny), np.float32)
ci, cj = np.arange(cn)[:, None] * H * K, np.arange(cm)[None] * H * K; wander = -.45 + 1.5 * noise2(ci, cj, .085, 31.) + .5 * noise2(ci, cj, .24, 12.); near = sstep(.015, .16, wide)
ang = np.arctan2(np.sin(flow) * near + np.sin(wander) * (1 - near), np.cos(flow) * near + np.cos(wander) * (1 - near)); ang = np.where(wet > .3, wander * .12, ang)
busy = np.clip(.52 + .85 * noise2(ci, cj, .11, 71.) + .25 * near, .16, 1.)                 # quiet places and worked ones
line = np.cumsum(rng.standard_normal((400, 512)), 1); line -= np.linspace(0, 1, 512)[None] * line[:, -1:]; line = line - blur(line[:, :, None].repeat(1, 2)[:, :, 0], 9); line /= line.std(1, keepdims=True)      # what the teeth and the sand leave behind in the pull


def pull(x, y, a, L, w, amp, bend, sg, tex):
    R = L + w; i0, i1, j0, j1 = max(0, int((x - R + WALL_W / 2) / H)), min(nx, int((x + R + WALL_W / 2) / H)), max(0, int((y - R - TOP) / H)), min(ny, int((y + R - TOP) / H))
    if i1 - i0 < 4 or j1 - j0 < 4: return
    dx, dy = X[i0:i1, j0:j1] - x, Y[i0:i1, j0:j1] - y; u = (dx * math.cos(a) + dy * math.sin(a)) / L; v = (-dx * math.sin(a) + dy * math.cos(a) - bend * u * u * L) / w; q = line[tex]; c = lambda t: q[np.clip(((t * .5 + .5) * 511).astype(int), 0, 511)]
    rag = .10 * c(v * .9); m = sstep(1.0, .90, np.abs(v) + .05 * np.sin(u * 9 + tex)) * sstep(-1.0, -.93, u + rag) * sstep(1.0, .55, u + 1.6 * rag)      # sharp where the blade was set down, torn where it lifted off
    k = (u * 7 + .4 * np.sin(v * 5 + tex)); teeth = c(v + .010 * np.sin(k)) * (.45 + .55 * np.sin(u * 2.3 + tex) ** 2); f = amp * (.55 * sg * v + .34 * np.exp(-((np.abs(v) - .90) / .07) ** 2) * (v * sg > 0) + .115 * teeth + .20 * np.sin(u * 3 + tex)); s = S[i0:i1, j0:j1]; s += (f - s) * m


order = rng.permutation(3400); P = np.c_[rng.uniform(-15.5, 15.5, 3400), rng.uniform(TOP - .5, .5, 3400)]
for n in order:
    x, y = P[n]; i, j = min(cn - 1, max(0, int((x + 15) / H / K))), min(cm - 1, max(0, int((y - TOP) / H / K))); b = busy[i, j]; pull(x, y, ang[i, j] + rng.normal(0, .22) + (pi if rng.random() < .5 else 0), rng.uniform(.9, 2.9), rng.uniform(.22, .80) * (.7 + .5 * b), .050 * b * rng.uniform(.5, 1.25), rng.normal(0, .16), rng.choice([-1, 1]), int(rng.integers(400)))
print('strokes %.0fs' % (time.time() - t0), flush=True)
# a few hairline cracks and places where a flake has come away
for _ in range(26):
    n = rng.integers(60, 190); a = rng.uniform(0, 2 * pi); da = np.cumsum(rng.normal(0, .22, n)); px, py = rng.uniform(-14, 14) + np.cumsum(np.cos(a + da)) * .030, rng.uniform(TOP, 0) + np.cumsum(np.sin(a + da)) * .030; i, j = ((px + 15) / H).astype(int), ((py - TOP) / H).astype(int); k = (i > 1) & (i < nx - 2) & (j > 1) & (j < ny - 2); S[i[k], j[k]] -= .020 * np.sin(np.linspace(0, pi, n))[k] ** .5
for _ in range(150):
    x, y, r = rng.uniform(-14.8, 14.8), rng.uniform(TOP, 0), rng.uniform(.06, .24) * rng.uniform(.6, 1.4); i0, i1, j0, j1 = max(0, int((x - 2 * r + 15) / H)), min(nx, int((x + 2 * r + 15) / H) + 1), max(0, int((y - 2 * r - TOP) / H)), min(ny, int((y + 2 * r - TOP) / H) + 1)
    if i1 - i0 < 3 or j1 - j0 < 3: continue
    dx, dy = X[i0:i1, j0:j1] - x, Y[i0:i1, j0:j1] - y; an = np.arctan2(dy, dx); k = rng.uniform(0, 6); d = np.hypot(dx, dy * rng.uniform(1, 1.8)) / r / (1 + .22 * np.sin(3 * an + k) + .12 * np.sin(7 * an + 2 * k)); S[i0:i1, j0:j1] -= rng.uniform(.012, .030) * sstep(1.0, .82, d)
S = S.astype(float); S = S * .75 + blur(S, 1) * .25; gx, gy = np.gradient(S, xs, ys); shade = np.clip(lit(gx, gy), .55, 1.40); print('CHK strokes light  1%% %.3f  median %.3f  99%% %.3f  spread %.4f' % (*np.percentile(shade, (1, 50, 99)), shade.std()))
fx, fy = np.arange(nx) / K, np.arange(ny) / K; co = busy[np.ix_(np.minimum(fx.round().astype(int), cn - 1), np.minimum(fy.round().astype(int), cm - 1))]; co = np.clip(blur(co, 6), 0, 1)


def save(n, A):                                                                       # A[x, y, 3], 0..1, y upwards
    q = np.concatenate([np.clip(A, 0, 1), np.ones((*A.shape[:2], 1))], -1).transpose(1, 0, 2).astype(np.float32); m = bpy.data.images.new(n, A.shape[0], A.shape[1], alpha=False); m.colorspace_settings.name = 'Non-Color'; m.pixels.foreach_set(q.ravel()); m.filepath_raw = os.path.join(TEX, n + '.png'); m.file_format = 'PNG'; m.save()


save('plaster_strokes', np.stack([shade - .5, co, 0 * co], -1))
big = blur(S, 2); base = h0 + np.clip(big - np.percentile(big, 2), 0, .09) * sstep(0, 1.1, Y - TOP) * 1.0; np.savez_compressed(os.path.join(D, 'wall.npz'), h=base.astype(np.float32), xs=xs, ys=ys); print('CHK wall mean %.3f max %.3f  %.0fs' % (base.mean(), base.max(), time.time() - t0), flush=True)
