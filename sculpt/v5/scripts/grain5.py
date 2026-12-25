"""-- <texture dir> : plaster_grain.png, a tile without borders, 1024 pixels = 9 wall units.
R = sand, pits and crumbs, G = lumps and long scratches, both as light under the same sun as the bake (0.5 = flat)."""
import sys, os, math
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from wall_lib import *
TEX = sys.argv[sys.argv.index('--') + 1]; N = 1024; U = 9.0; KEYSHARE = .606; fr = np.fft.fftfreq(N) * N; FX, FY = np.meshgrid(fr, fr, indexing='ij')


def band(lo, hi, seed, turn=None, ax=1.):
    """Noise between two sizes (waves per tile), seamless. turn, ax: drawn out in one direction, as sand is when the float passes over it."""
    r = np.random.default_rng(seed); u, v = (FX, FY) if turn is None else (FX * math.cos(turn) + FY * math.sin(turn), -FX * math.sin(turn) + FY * math.cos(turn)); f = np.hypot(u * ax, v); w = np.exp(-(np.log((f + 1e-3) / math.sqrt(lo * hi)) / math.log(hi / lo) * 1.7) ** 2); q = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * w).real; return q / q.std()


def stamp(A, x, y, r, fn): k = int(r) + 2; i, j = np.arange(int(x) - k, int(x) + k + 1), np.arange(int(y) - k, int(y) + k + 1); A[np.ix_(i % N, j % N)] += fn(*np.meshgrid(i - x, j - y, indexing='ij'))


r = np.random.default_rng(9); p1, p2, p3 = (sstep(-.4, 1.1, band(2, 7, s)) for s in (3, 13, 23))                # where sand lies, where the float has passed, where it is polished
a = (.0030 * band(60, 170, 1) * (.25 + p1) + .0044 * band(45, 150, 2, .5, 5.) * p2 + .0030 * band(40, 120, 6, -.7, 6.) * p3 + .0012 * band(170, 330, 5) * p1); b = .015 * band(7, 22, 4) + .007 * band(24, 70, 7) * (.3 + p2)
for _ in range(430): q = r.uniform(1.6, 9.5) * r.uniform(.4, 1.); e, t = r.uniform(1, 2.2), r.uniform(0, pi); d = r.uniform(.008, .026) * q / 5; k = r.uniform(0, 6); stamp(a, r.uniform(0, N), r.uniform(0, N), q * 2, lambda x, y: -d * np.exp(-((np.hypot(x * math.cos(t) + y * math.sin(t), (-x * math.sin(t) + y * math.cos(t)) * e) / q / (1 + .2 * np.sin(3 * np.arctan2(y, x) + k))) ** 4)))      # pits where air was caught
for _ in range(420): q = r.uniform(1.2, 3.4); d = r.uniform(.004, .013); stamp(a, r.uniform(0, N), r.uniform(0, N), q * 2.2, lambda x, y: d * np.exp(-(np.hypot(x, y) / q) ** 2.5))                          # crumbs
for _ in range(90):                                                                      # scratches: long, light, a little curved
    n = int(r.uniform(60, 460)); t = r.uniform(-.9, .5) + r.normal(0, .2) + np.cumsum(r.normal(0, .004, n)) + r.normal(0, .0015) * np.arange(n); px, py = r.uniform(0, N) + np.cumsum(np.cos(t)), r.uniform(0, N) + np.cumsum(np.sin(t)); d = r.uniform(.003, .010) * np.sin(np.linspace(0, pi, n)) ** .7
    for o, k in ((0, .6), (1, 1.), (2, .6)): np.add.at(b, ((px + o).astype(int) % N, py.astype(int) % N), -d * k)
def light(q): k = N / U; return np.clip(1 + KEYSHARE * ((np.roll(q, -1, 0) - np.roll(q, 1, 0)) - .7 * (np.roll(q, -1, 1) - np.roll(q, 1, 1))) * k / 2, .5, 1.5)
A, B = light(a), light(b); q = np.stack([A - .5, B - .5, 0 * A, 0 * A + 1], -1).transpose(1, 0, 2).astype(np.float32); m = bpy.data.images.new('g', N, N, alpha=False); m.colorspace_settings.name = 'Non-Color'; m.pixels.foreach_set(q.ravel()); m.filepath_raw = os.path.join(TEX, 'plaster_grain.png'); m.file_format = 'PNG'; m.save(); print('CHK grain spread %.4f %.4f' % (A.std(), B.std()))
