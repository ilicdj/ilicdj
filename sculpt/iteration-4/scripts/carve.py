"""blender --background --factory-startup --python carve.py -- <built pieces dir>
The bare wall itself: spatula strokes that follow each motif, pressed leaves, crumbs, water. Never below z = 0, so motifs always meet it."""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from wall_lib import *
from layout import *
src = sys.argv[sys.argv.index('--') + 1]
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
H = .046
top = FOOTER_Y + 5 * FOOTER_S
nx, ny = int(round(WALL_W / H)) + 1, int(round(-top / H)) + 1
xs, ys = np.linspace(-WALL_W / 2, WALL_W / 2, nx), np.linspace(top, 0, ny)
X, Y = np.meshgrid(xs, ys, indexing='ij')
cx, cy = (lambda x: (x + WALL_W / 2) / H), (lambda y: (y - top) / H)
occ, water = np.zeros((nx, ny)), np.zeros((nx, ny))
owner = {}
for n, (px, py, s, rot) in PLACE.items():
    with bpy.data.libraries.load(os.path.join(src, 'p_%s.blend' % n)) as (a, d): d.objects = [n]
    me = d.objects[0].data
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    v = v[v[:, 2] > .09] * s; c, q = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    ix, iy = cx(px + v[:, 0] * c - v[:, 1] * q).round().astype(int), cy(py + v[:, 0] * q + v[:, 1] * c).round().astype(int)
    k = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
    occ[ix[k], iy[k]] = 1
    owner[n] = (ix[k], iy[k])
    if n in WATER: water[ix[k], iy[k]] = 1
for _ in range(2): occ = np.maximum.reduce([occ, np.roll(occ, 1, 0), np.roll(occ, -1, 0), np.roll(occ, 1, 1), np.roll(occ, -1, 1)])
wide = blur(blur(occ, 19), 19)                                       # distance-like field round everything
near = np.clip(blur(occ, 14) * 2.4, 0, 1)
gx, gy = np.gradient(blur(blur(occ, 26), 26))
flow = np.arctan2(gy, gx) + pi / 2                                   # along the silhouettes
quiet = np.zeros((nx, ny))
for n in QUIET: quiet[owner[n]] = 1
quiet = np.clip(blur(blur(quiet, 29), 29) * 3, 0, 1)
wet = np.clip(blur(blur(water, 31), 31) * 3, 0, 1)
h = np.zeros((nx, ny)); rng = np.random.default_rng(11)

def stamp(x, y, R, fn):
    """fn(u, v) gives height in local units round x, y; the highest mark wins."""
    i0, i1 = max(0, int(cx(x - R))), min(nx, int(cx(x + R)) + 2)
    j0, j1 = max(0, int(cy(y - R))), min(ny, int(cy(y + R)) + 2)
    if i1 - i0 < 2 or j1 - j0 < 2: return
    h[i0:i1, j0:j1] = np.maximum(h[i0:i1, j0:j1], fn(X[i0:i1, j0:j1] - x, Y[i0:i1, j0:j1] - y))

def pick(weight, n):
    p = weight.ravel() / weight.sum(); k = rng.choice(p.size, n, p=p); return k // ny, k % ny

# 1. spatula strokes: a flat smear with one raised lip, bending with the motif beside it
W1 = sstep(.02, .20, wide) * (1 - occ) * (.25 + sstep(-.3, .5, noise2(X.ravel(), Y.ravel(), .16, 5.0).reshape(X.shape)))
for i, j in zip(*pick(W1, 4600)):
    a = flow[i, j] + rng.normal(0, .30); L, w, k = rng.uniform(.30, 1.5), rng.uniform(.05, .17), rng.normal(0, .22)
    A = rng.uniform(.018, .060) * (.45 + .55 * near[i, j]); sg = rng.choice([-1, 1]); ph = rng.uniform(0, 6)
    def f(x, y):
        u = (x * math.cos(a) + y * math.sin(a)) / L; v = (-x * math.sin(a) + y * math.cos(a) - k * u * u * L) / w * sg
        env = np.clip(1 - u * u, 0, 1) ** .7
        return A * env * (np.exp(-((v - .85) / .20) ** 2) + .38 * sstep(-1.1, .7, v) * sstep(1.2, .8, v) * (.8 + .2 * np.sin(9 * u + ph)))
    stamp(xs[i], ys[j], L * 1.05 + w * 1.5, f)

# 2. leaves, fern tips and pads pressed so shallow that only grazing light finds them
def free(i, j, r):
    r = int(r / H); return occ[max(0, i - r):i + r, max(0, j - r):j + r].mean() < .16
W2 = sstep(.03, .16, wide) * sstep(.75, .30, wide) * (1 - occ) * (1 - quiet) ** 2 * (1 - wet) + 1e-9
done = []
for i, j in zip(*pick(W2, 900)):
    L = rng.uniform(1.0, 2.1)
    if len(done) >= 95 or not free(i, j, L * .45) or any((xs[i] - q[0]) ** 2 + (ys[j] - q[1]) ** 2 < 1.7 for q in done): continue
    done.append((xs[i], ys[j])); a = flow[i, j] + rng.normal(0, .7); w = L * rng.uniform(.17, .25); A = rng.uniform(.045, .075); bend = rng.normal(0, .25)
    def f(x, y):
        u = (x * math.cos(a) + y * math.sin(a)) / L + .5; v = -x * math.sin(a) + y * math.cos(a) - bend * L * (u - .5) ** 2
        ww = w * np.sin(pi * np.clip(u, 0, 1) ** .8) ** .8 + 1e-6; q = np.abs(v) / ww
        blade = (u > 0) & (u < 1) & (q < 1.25)
        g = A * (sstep(1.12, .90, q) * (.62 + .38 * q ** 2) - .45 * np.exp(-(v / .035) ** 2) * (q < 1) - .16 * np.abs(np.sin(pi * (u * 6 - q * 1.2))) ** 6 * (q < .95))
        st = A * .8 * np.exp(-(v / .045) ** 2) * (u > -.35) * (u <= .05) * sstep(-.35, -.1, u)
        return np.maximum(np.where(blade, np.maximum(g, 0), 0), st)
    stamp(xs[i], ys[j], L * .95, f)
W3 = sstep(.04, .2, wide) * (1 - occ) * wet + 1e-9; pads = []
for i, j in zip(*pick(W3, 400)):                                     # sunken pads and rings on the water
    R = rng.uniform(.6, 1.25)
    if len(pads) >= 22 or any((xs[i] - q[0]) ** 2 + (ys[j] - q[1]) ** 2 < 3.4 for q in pads): continue
    pads.append((xs[i], ys[j])); A = rng.uniform(.035, .060); ring = rng.random() < .45; c0 = rng.uniform(0, 6)
    def f(x, y):
        r = np.hypot(x, y / .5) / R; t = np.arctan2(y / .5, x) + c0
        if ring: return A * (np.exp(-((r - .55) / .07) ** 2) + .7 * np.exp(-((r - .85) / .06) ** 2)) * sstep(-.4, .5, np.sin(2 * t))
        return A * (sstep(1.02, .95, r) * (.55 + .45 * r ** 3) - .25 * np.abs(np.cos(4 * t)) ** 14 * (r < .93)) * (np.abs(((t + pi) % (2 * pi)) - pi) > .16)
    stamp(xs[i], ys[j], R * 1.2, f)

# 3. crumbs of plaster and dragged nicks where the relief leaves the wall
for i, j in zip(*pick(np.clip(near - .30, 0, 1) * (1 - occ) + 1e-12, 1500)):
    r, A = rng.uniform(.05, .15), rng.uniform(.02, .06); e, a = rng.uniform(.4, 1), rng.uniform(0, pi)
    stamp(xs[i], ys[j], r * 2.2, lambda x, y: A * np.exp(-(((x * math.cos(a) + y * math.sin(a)) / r) ** 2 + ((-x * math.sin(a) + y * math.cos(a)) / (r * e)) ** 2) ** 1.5))
# 4. the trowelled ground: very low, everywhere, so open wall still catches light
g = noise(np.stack([X.ravel() * .30, Y.ravel() * .55, 0 * X.ravel()], -1), 1.0).reshape(X.shape)
g2 = noise(np.stack([X.ravel() * .9 + Y.ravel() * .5, Y.ravel() * 2.6, 0 * X.ravel() + 4], -1), 1.0).reshape(X.shape)
h += .030 * np.clip(g + .3, 0, 1.3) + .012 * np.clip(g2, 0, 1) * (.35 + .65 * np.clip(wide * 3, 0, 1))
h *= sstep(0, .5, Y - top) * .85 + .15
h = np.maximum(blur(h, 1), 0)
print('CHK wall field %dx%d mean %.3f max %.3f, leaves %d pads %d, %.0fs' % (nx, ny, h.mean(), h.max(), len(done), len(pads), time.time() - t0), flush=True)
np.savez_compressed(os.path.join(src, 'wall.npz'), h=h.astype(np.float32), xs=xs, ys=ys)
