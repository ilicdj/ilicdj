"""blender -b --factory-startup -P nightstrokes.py -- <build dir> <texture dir>
Sculpts The Starry Night once more, stroke by stroke, with the unchanged script of version 6, and only watches the hand:

    fresco_night_strokes   R, G  how far along a slow wave each point lies, as cosine and sine. The wave runs with every stroke,
                                 and from stroke to stroke with the current of the painting.
                           B     light that the stars, the moon and the windows throw on the relief around them (square root)

It stands in for the paint box of night5.py, so relief and strokes are exactly those of the wall."""
import sys, os, types, math, time
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); V6 = os.path.join(HERE, '..', '..', 'v6', 'scripts'); sys.path.insert(0, os.path.abspath(V6))
import numpy as np
D, TEX = (os.path.abspath(q) for q in sys.argv[sys.argv.index('--') + 1:][:2]); t0 = time.time()
WAVES = .17                                                               # waves per unit of the painting


class Watch:
    """Has the same handles as the paint box, but writes down phase instead of colour."""
    def __init__(s, X, Y, SW, ST, MOON, hill, hill2): s.X, s.Y, s.SW, s.ST, s.MOON = X, Y, SW, ST, MOON; s.r = np.random.default_rng(3); s.P = np.zeros((*X.shape, 2), np.float32); s.cur = s.P; s.W = np.zeros(X.shape, np.float32)

    def tide(s, x, y):
        u = x * WAVES + .05 * math.sin(y * 1.3)
        for cx, cy, R, sg in s.SW:                                        # round and round the spirals
            dx, dy = x - cx, (y - cy) * 1.12; r = math.hypot(dx, dy)
            if r < R * 1.15: return .16 * cx + sg * math.atan2(dy, dx) / (2 * math.pi) + r * .28
        for cx, cy, R in s.ST + [s.MOON]:
            r = math.hypot(x - cx, y - cy)
            if r < R * 1.9: return .31 * cx + math.atan2(y - cy, x - cx) / (2 * math.pi) + r * .2
        return u

    def lay(s, at, win, p, t, v): a = 2 * math.pi * (s.tide(*p) + s.r.normal(0, .07) + .30 * t); s.cur[at][win] = np.stack([np.cos(a), np.sin(a)], -1)[win]
    def start(s, zone): s.cur = np.zeros_like(s.P)
    def join(s, m): s.P += (s.cur - s.P) * m[..., None]; s.W *= 1 - m; s.cur = s.P
    def lights(s, stars): s.stars = [(cx, cy, R) for (cx, cy, R), _ in stars]
    def tree(s, m, q, an, tx): s.P[m] *= .3
    def fill(s, m, zone, key, v): s.P *= (1 - m)[..., None]; s.W = np.maximum(s.W * (1 - m), m) if zone == 'window' else s.W * (1 - m)

    def save(s, path, keep, sstep, noise2): pass


sys.modules['paint5'] = types.ModuleType('paint5'); sys.modules['paint5'].Paint = Watch
src = open(os.path.join(V6, 'night5.py'), encoding='utf8').read(); src = src[:src.index("Z, keep, X, Y, BUF = ")]; sys.argv = ['x', '--', D, TEX]
scope = {'__name__': 'night5', '__file__': os.path.abspath(os.path.join(V6, 'night5.py'))}; exec(compile(src, 'night5.py', 'exec'), scope); g = scope['g']; Z, X, Y, B, blur, sstep = g['Z'].astype(float), g['X'], g['Y'], g['BUF'], g['blur'], g['sstep']
print('CHK watched %.0fs' % (time.time() - t0), flush=True)
z = np.load(os.path.join(D, 'band_99.npz'))['z'].astype(float); S = 30 / 39.6; i = np.linspace(30, X.shape[0] - 31, 60).astype(int); j = np.linspace(20, X.shape[1] - 60, 40).astype(int); px, py = ((X[i, 0] * S + 15) * 96).astype(int), ((130 - Y[0, j] * S - 126) * 96).astype(int); a, b = Z[np.ix_(i, j)] * S, z[np.ix_(py, px)].T; print('CHK same relief as the wall: correlation %.4f' % np.corrcoef(a.ravel(), b.ravel())[0, 1])

h = X[1, 0] - X[0, 0]; gx, gy = np.gradient(blur(Z, 1), h); E = np.zeros(X.shape)                      # stars as small lamps that stand just in front of the clay
for cx, cy, R, power, high in [(*q, 1., .55) for q in B.stars] + [(B.MOON[0] + .25, B.MOON[1], B.MOON[2], 1.25, .75)]:
    dx, dy = cx - X, cy - Y; d = np.hypot(dx, dy); dz = np.maximum(Z[int((cx + 19.8) / h), int((cy + 5) / h)] + high * R - Z, .05); l = np.sqrt(d * d + dz * dz); lit = np.clip((-gx * dx - gy * dy + dz) / l / np.sqrt(1 + gx * gx + gy * gy), 0, 1); q = d / (R * 1.35); E += power * lit * np.exp(-q * q * .55) * 1.25 + power * lit * .30 / (1 + q ** 3)
w = blur(blur(B.W.astype(float), 9), 9); E += .9 * w / (w.max() + 1e-9) + .5 * B.W; E *= sstep(0, .5, 5 - Y); E = np.clip(E / 1.35, 0, 1)
import bpy
q = np.ones((X.shape[1], X.shape[0], 4), np.float32); q[..., :2] = .5 + .5 * np.clip(B.P, -1, 1).transpose(1, 0, 2); q[..., 2] = np.sqrt(E).T; m = bpy.data.images.new('n', q.shape[1], q.shape[0], alpha=False); m.colorspace_settings.name = 'Non-Color'; m.pixels.foreach_set(q.ravel()); m.filepath_raw = os.path.join(TEX, 'fresco_night_strokes.png'); m.file_format = 'PNG'; m.save(); print('CHK done strokes %dx%d %.0fs' % (q.shape[1], q.shape[0], time.time() - t0))
