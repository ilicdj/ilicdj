"""blender -b --factory-startup -P craft.py -- <build dir> <texture dir> <job>
Turns the photographs of gbuffer.py into the maps the website reads. All maps are linear data, seen from the front.

    form    fresco_form_1 / _2 / _night     R, G = wall-space normal (x, y), B = light from an even sky
            The sculpture itself, plus the hand that made it: fibres that follow each form, facets of the tool, worn edges.
    trowel  fresco_trowel                   R, G = normal of the trowel marks, B = hollow (0.5 = level)
    grain   fresco_grain                    R, G = normal of sand, pits and scratches, B = hollow. A tile, 8 wall units.
    front   fresco_accents                  sky light on the coloured parts, which hide the plaster behind them

Normals are stored as 0.5 + 0.5 * sign(n) * sqrt(|n|). Raking light multiplies the smallest slopes, and the square root spends
the eight bits where those are: one step near a flat wall is 0.00002 instead of 0.008."""
import sys, os, math, time, json
import bpy, numpy as np

a_ = sys.argv[sys.argv.index('--') + 1:]
D, TEX, JOB = os.path.abspath(a_[0]), os.path.abspath(a_[1]), a_[2]
os.makedirs(TEX, exist_ok=True); t0 = time.time(); pi = math.pi
P, WIDTH, HEIGHT, SPLIT, NIGHT = 64, 30.0, 133.8, 69.0, 126.0
sstep = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
say = lambda *q: print('CHK', *q, '%.0fs' % (time.time() - t0), flush=True)


def box(a, r, ax):
    """Running mean by sums: the cost does not grow with r."""
    if r < 1: return a
    q = np.concatenate([np.repeat(np.take(a, [0], ax), r + 1, ax), a, np.repeat(np.take(a, [-1], ax), r, ax)], ax); s = np.cumsum(q, ax, dtype=np.float64); n = a.shape[ax]
    hi = [slice(None)] * a.ndim; lo = list(hi); hi[ax] = slice(2 * r + 1, 2 * r + 1 + n); lo[ax] = slice(0, n); return ((s[tuple(hi)] - s[tuple(lo)]) / (2 * r + 1)).astype(np.float32)


def soft(a, r, k=2):
    for _ in range(k): a = box(box(a, r, 0), r, 1)
    return a


def clouds(h, w, size, seed, octaves=3):
    """Smooth noise about -1..1, `size` in pixels."""
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1.
    for o in range(octaves):
        s = max(2., size / 2 ** o); g = r.standard_normal((int(h / s) + 4, int(w / s) + 4)).astype(np.float32); y, x = np.arange(h) / s, np.arange(w) / s; i, j = y.astype(int), x.astype(int); f = lambda t: t * t * (3 - 2 * t); a, b = f(y - i)[:, None].astype(np.float32), f(x - j)[None].astype(np.float32)
        out += amp * ((g[np.ix_(i, j)] * (1 - b) + g[np.ix_(i, j + 1)] * b) * (1 - a) + (g[np.ix_(i + 1, j)] * (1 - b) + g[np.ix_(i + 1, j + 1)] * b) * a); amp *= .5
    return out / 1.3


def slopes(h, ppu): gy, gx = np.gradient(h); return gx * ppu, -gy * ppu                    # rows run downwards, y runs up


def pack(n): return .5 + .5 * np.sign(n) * np.sqrt(np.abs(np.clip(n, -1, 1)))


def save(name, ch):
    h, w = ch[0].shape; q = np.ones((h, w, 4), np.float32)
    for i, c in enumerate(ch): q[..., i] = np.clip(c, 0, 1)
    m = bpy.data.images.new(name, w, h, alpha=False); m.colorspace_settings.name = 'Non-Color'; m.pixels.foreach_set(q[::-1].ravel()); m.filepath_raw = os.path.join(TEX, name + '.png'); m.file_format = 'PNG'; m.save(); bpy.data.images.remove(m); say('saved', name, w, h)


def bands(y0, y1, keys):
    """Rows y0..y1 (wall units from the top, positive) of the 64-pixel photographs."""
    out = {k: [] for k in keys}
    for b in range(int(y0 // 12), int(math.ceil(y1 / 12))):
        z = np.load(os.path.join(D, 'band_%02d.npz' % b)); r0, r1 = int(round((max(y0, b * 12) - b * 12) * P)), int(round((min(y1, (b + 1) * 12) - b * 12) * P))
        for k in keys: out[k].append(z[k][r0:r1].astype(np.float32))
    return [np.concatenate(out[k]) for k in keys]


# where the hand worked differently: x0, x1, y0, y1 (wall units), fibre, facet
PLACES = [(-15, 15, -200, 0, 1., 1.), (-10.8, -3.3, -9.9, -2.5, .22, 1.7), (6.75, 12.8, -17.5, -11.9, .22, 1.7), (3.0, 8.5, -63.9, -58.5, .15, 1.6), (4.4, 7.9, -29, -26.4, .1, 1.), (-5.6, -1.8, -18.9, -15.6, .3, 1.1), (-8.5, -4, -37, -32, .3, .8), (4.2, 15, -8.6, -1.4, .35, .2), (4.0, 14.6, -53, -38, .12, 1.25), (-15, -5, -93, -83.5, .06, .22), (5.8, 12.6, -94.4, -87.8, .0, .0), (-13.2, 14, -81.4, -69.3, .45, .45), (5.8, 9, -103.7, -96.6, .15, .3), (.3, 3.3, -100.3, -96.5, .45, .3), (-6.5, -1.9, -105.2, -101.4, .15, .6), (8.6, 13.4, -65.4, -61.4, .4, .5), (-11.6, -6.9, -45.7, -42.5, .30, .6), (-8.95, -7.0, -44.4, -42.5, .06, .22), (-10.9, -5.8, -52.7, -50.0, .28, .8), (-10.3, -5.8, -50.05, -47.7, .10, .7), (-1.05, .35, -100.45, -99.4, .45, .3), (1.85, 2.80, -99.35, -98.4, .06, .20)]      # the last six: seal, its face, whale, its cargo, feet and tail of the squirrel, its face
CALM = [(-3.4, 2.6, -47.7, -42.2, .95), (-1.9, 1.7, -53.2, -49.8, .72), (-11.6, -3.9, -53.6, -47.8, .72)]                          # empty plaster where signs have gone: strokes that happen to run straight there would look like their outlines. x0, x1, y0, y1, how much of a stroke is taken back


def work(n, z, y0, ppu, night=False):
    """Adds the tool to the sculpture. Everything follows the form: no grain is laid across a branch."""
    h, w = z.shape; k = ppu / 64; nx, ny, nz = (n[..., i] for i in range(3)); l = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6; nx, ny, nz = nx / l, ny / l, np.maximum(nz / l, .05)
    raised = sstep(.05, .22, soft(z, max(1, round(2 * k))))
    fib, fac = np.zeros((h, 1), np.float32) + np.zeros((1, w), np.float32), np.zeros((h, w), np.float32); X = (np.arange(w) + .5) / ppu - 15; Y = -(y0 + (np.arange(h) + .5) / ppu)
    for x0, x1, ya, yb, f, c in PLACES: m = np.ix_((Y > ya) & (Y < yb), (X > x0) & (X < x1)); fib[m] = f; fac[m] = c
    fib, fac = soft(fib, round(20 * k)), soft(fac, round(20 * k))
    # direction in which a form does not bend: along a limb, along a quill, along a leaf
    gxx, gxy, gyy = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for q in (nx, ny): s = soft(q, 1, 1); b, a = np.gradient(s); gxx += a * a; gxy += a * b; gyy += b * b
    R = round(9 * k); gxx, gxy, gyy = soft(gxx, R), soft(gxy, R), soft(gyy, R); th = .5 * np.arctan2(2 * gxy, gxx - gyy) + pi / 2; co = np.sqrt((gxx - gyy) ** 2 + 4 * gxy ** 2) / (gxx + gyy + 1e-5); ux, uy = np.cos(th).astype(np.float32), np.sin(th).astype(np.float32); del gxx, gxy, gyy
    # Noise is dragged along the form. Never finer than three pixels: anything smaller would fight with the pixels of the screen
    r = np.random.default_rng(5); white = r.standard_normal((h, w)).astype(np.float32); one = lambda q: q / q.std()
    fine = one(soft(white, 1) - soft(white, 5)) * .55 + one(soft(white, 2) - soft(white, 9)) * .8; fine = fine.astype(np.float32); acc = fine.copy(); jj, ii = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    for sg in (1, -1):
        px, py, vx, vy = jj.copy(), ii.copy(), sg * ux, sg * uy
        for s in range(8 if night else 14):
            px += vx * 2.6; py += vy * 2.6; a, b = np.clip(py + .5, 0, h - 1).astype(np.int32), np.clip(px + .5, 0, w - 1).astype(np.int32); acc += fine[a, b] * (1 - s / 16); tx, ty = ux[a, b], uy[a, b]; f = np.where(tx * vx + ty * vy < 0, -1, 1); vx, vy = tx * f, ty * f
    acc = one(acc); say('fibres', h, w)
    big, mid = clouds(h, w, 90 * k, 3), clouds(h, w, 16 * k, 9, 2)
    amp = (.0045 if night else .0072) * fib * raised * (.25 + .75 * sstep(.25, .8, co)) * np.clip(.5 + .75 * big, .08, 1.25)
    # facets where a spatula has flattened the clay, and lumps it has left
    H = acc * amp + raised * fac * (.0075 * np.abs(mid) ** .8 * np.sign(mid) * (.6 + .4 * np.clip(big, -1, 1)) + .0016 * soft(white, 1, 1) * 3)
    # edges: outside curves lose a little of themselves, unevenly
    cv = np.gradient(nx, axis=1) - np.gradient(ny, axis=0); edge = sstep(.05, .30, soft(cv, 1, 1)) * raised; H -= edge * (.010 if not night else .004) * np.clip(clouds(h, w, 9 * k, 21, 2) + .15, 0, 1.6) * np.maximum(fac, .3)
    if night: H = acc * amp
    gx, gy = slopes(H, ppu); face = sstep(.18, .6, nz)[..., None]; q = np.stack([nx / nz - gx * face[..., 0], ny / nz - gy * face[..., 0], np.ones_like(nx)], -1); q /= np.linalg.norm(q, axis=-1, keepdims=True); say('worked', 'tilt before %.3f after %.3f' % (np.hypot(nx, ny).mean(), np.hypot(q[..., 0], q[..., 1]).mean())); return q


if JOB in ('form_1', 'form_2'):
    y0, y1 = (0, SPLIT) if JOB == 'form_1' else (SPLIT, NIGHT + .5); n, z, sky = bands(y0, y1, ('n', 'z', 'sky')); q = work(n, z, y0, P); save('fresco_' + JOB, [pack(q[..., 0]), pack(q[..., 1]), np.clip(sky, 0, 1)])
if JOB == 'form_night':
    d = np.load(os.path.join(D, 'band_99.npz')); q = work(d['n'].astype(np.float32), d['z'].astype(np.float32), NIGHT, 96, True); save('fresco_form_night', [pack(q[..., 0]), pack(q[..., 1]), np.clip(d['sky'].astype(np.float32), 0, 1)])
if JOB == 'front':
    out = []
    for x0, x1, y0, y1 in ((-10.05, 10.45, 103.1, 110.8), (.6, 4.2, 26.4, 30.4)):                            # hat and glasses; the pixel friend
        b0, b1 = int(y0 // 12), int(y1 // 12); f = np.concatenate([np.load(os.path.join(D, 'band_%02d.npz' % b))['fsky'].astype(np.float32) for b in range(b0, b1 + 1)]); out.append(f[round((y0 - b0 * 12) * P):round((y1 - b0 * 12) * P), round((x0 + 15) * P):round((x1 + 15) * P)])
    w = out[0].shape[1]; q = np.ones((out[0].shape[0] + out[1].shape[0] + 4, w), np.float32); q[:out[0].shape[0]] = out[0]; q[out[0].shape[0] + 4:, :out[1].shape[1]] = out[1]; print('CHK rects', out[0].shape, out[1].shape, q.shape); save('fresco_accents', [q, q, q])
if JOB == 'grain':
    N, U = 1024, 8.0; fr = np.fft.fftfreq(N) * N; FX, FY = np.meshgrid(fr, fr)

    def band(lo, hi, seed, turn=None, ax=1.):
        g = np.random.default_rng(seed); u, v = (FX, FY) if turn is None else (FX * math.cos(turn) + FY * math.sin(turn), -FX * math.sin(turn) + FY * math.cos(turn)); f = np.hypot(u * ax, v); e = np.exp(-(np.log((f + 1e-3) / math.sqrt(lo * hi)) / math.log(hi / lo) * 1.7) ** 2); q = np.fft.ifft2(np.fft.fft2(g.standard_normal((N, N))) * e).real; return q / q.std()

    def stamp(A, x, y, r_, fn): k = int(r_) + 2; i, j = np.arange(int(y) - k, int(y) + k + 1), np.arange(int(x) - k, int(x) + k + 1); a, b = np.meshgrid(j - x, i - y); A[np.ix_(i % N, j % N)] += fn(a, b)
    g = np.random.default_rng(9); lie, passed, polished = (sstep(-.4, 1.1, band(2, 7, s)) for s in (3, 13, 23))
    h = .0021 * band(70, 200, 1) * (.35 + lie) + .0040 * band(45, 160, 2, .5, 6.) * passed + .0027 * band(45, 150, 6, -.7, 7.) * polished + .0014 * band(190, 400, 5) * (.4 + lie) + .0042 * band(16, 44, 4) * (.4 + polished)
    for _ in range(620): q = g.uniform(1.5, 8.) * g.uniform(.4, 1.); e, t = g.uniform(1, 2.4), g.uniform(0, pi); d = g.uniform(.006, .020) * q / 5; k = g.uniform(0, 6); stamp(h, g.uniform(0, N), g.uniform(0, N), q * 2, lambda x, y: -d * np.exp(-((np.hypot(x * math.cos(t) + y * math.sin(t), (-x * math.sin(t) + y * math.cos(t)) * e) / q / (1 + .25 * np.sin(3 * np.arctan2(y, x) + k))) ** 4)))      # pores
    for _ in range(900): q = g.uniform(1.0, 3.2); d = g.uniform(.004, .013); stamp(h, g.uniform(0, N), g.uniform(0, N), q * 2.4, lambda x, y: d * np.exp(-(np.hypot(x, y) / q) ** 2.5))                     # raised crumbs that catch the sun
    for _ in range(120):                                                       # long light scratches
        n = int(g.uniform(50, 420)); t = g.uniform(-1.1, .6) + np.cumsum(g.normal(0, .004, n)) + g.normal(0, .0015) * np.arange(n); px, py = g.uniform(0, N) + np.cumsum(np.cos(t)), g.uniform(0, N) + np.cumsum(np.sin(t)); d = g.uniform(.0025, .008) * np.sin(np.linspace(0, pi, n)) ** .7
        for o, k in ((-1, .35), (0, 1.), (1, .5), (2, -.25)): np.add.at(h, ((py + o).astype(int) % N, px.astype(int) % N), -d * k)
    ppu = N / U; gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * ppu / 2, -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) * ppu / 2; l = np.sqrt(gx * gx + gy * gy + 1); low = np.fft.ifft2(np.fft.fft2(h) * np.exp(-(np.hypot(FX, FY) / 24) ** 2)).real; q = h - low; say('grain slope', '%.3f' % np.hypot(gx, gy).mean()); save('fresco_grain', [pack(-gx / l), pack(-gy / l), .5 + .5 * np.clip(q / (3 * q.std()), -1, 1)])
if JOB == 'trowel':
    G = 40; z, = bands(0, NIGHT + .5, ('z',)); s = P // 4; hh = z.shape[0] // s; occ = (z[:hh * s, :WIDTH.__int__() * P].reshape(hh, s, -1, s).max((1, 3)) > .16).astype(np.float32); del z        # coarse map, 4 cells per unit
    wide = soft(occ, 3); gy, gx = np.gradient(soft(occ, 5)); flow = np.arctan2(gy, gx) + pi / 2; ch, cw = occ.shape; near = sstep(.02, .22, wide); wander = -.45 + 1.4 * clouds(ch, cw, 46, 31) + .5 * clouds(ch, cw, 17, 12)
    ang = np.arctan2(np.sin(flow) * near + np.sin(wander) * (1 - near), np.cos(flow) * near + np.cos(wander) * (1 - near)); busy = np.clip(.50 + .55 * clouds(ch, cw, 38, 71) + .2 * near, .12, 1.)
    quiet = np.zeros((ch, cw), np.float32); [quiet.__setitem__((slice(int(-b * 4), int(-a * 4)), slice(int((x0 + 15) * 4), int((x1 + 15) * 4))), q) for x0, x1, a, b, q in CALM]; busy = busy * (1 - soft(quiet, 3, 1))
    H_, W_ = int(NIGHT * G) + 20, int(WIDTH * G); S = np.zeros((H_, W_), np.float32); g = np.random.default_rng(1907); L_ = np.cumsum(g.standard_normal((300, 512)), 1); L_ -= np.linspace(0, 1, 512)[None] * L_[:, -1:]; L_ = L_ - np.apply_along_axis(lambda q: np.convolve(np.pad(q, 9, 'edge'), np.ones(19) / 19, 'valid'), 1, L_); L_ = (L_ / L_.std(1, keepdims=True)).astype(np.float32)
    n = 3300; xs, ys = g.uniform(-.5, 30.5, n), g.uniform(-.5, NIGHT + .5, n)
    for x, y in zip(xs, ys):
        i, j = min(ch - 1, max(0, int(y * 4))), min(cw - 1, max(0, int(x * 4))); b = busy[i, j]; a = ang[i, j] + g.normal(0, .22) + (pi if g.random() < .5 else 0); L, w = g.uniform(.8, 2.7), g.uniform(.22, .85) * (.7 + .5 * b); amp = .050 * b * g.uniform(.45, 1.25); bend = g.normal(0, .16); sg = g.choice([-1, 1]); tex = int(g.integers(300)); ca, sa = math.cos(a), math.sin(a); rx, ry = abs(ca) * L + abs(sa) * (w + abs(bend) * L), abs(sa) * L + abs(ca) * (w + abs(bend) * L)
        i0, i1, j0, j1 = max(0, int((y - ry) * G)), min(H_, int((y + ry) * G) + 1), max(0, int((x - rx) * G)), min(W_, int((x + rx) * G) + 1)
        if i1 - i0 < 4 or j1 - j0 < 4: continue
        dx, dy = ((np.arange(j0, j1) + .5) / G - x)[None].astype(np.float32), ((np.arange(i0, i1) + .5) / G - y)[:, None].astype(np.float32); u = (dx * ca + dy * sa) / L; v = (-dx * sa + dy * ca - bend * u * u * L) / w; q = L_[tex]; c = lambda t: q[np.clip((t * .5 + .5) * 511, 0, 511).astype(np.int16)]
        rag = .10 * c(v * .9); m = sstep(1.0, .90, np.abs(v) + .05 * np.sin(u * 9 + tex)) * sstep(-1.0, -.93, u + rag) * sstep(1.0, .55, u + 1.6 * rag); teeth = c(v + .010 * np.sin(u * 7)) * (.45 + .55 * np.sin(u * 2.3 + tex) ** 2); f = amp * (.55 * sg * v + .36 * np.exp(-((np.abs(v) - .90) / .06) ** 2) * (v * sg > 0) + .105 * teeth + .20 * np.sin(u * 3 + tex)); s = S[i0:i1, j0:j1]; s += (f - s) * m
    say('strokes')
    for _ in range(30): k = g.integers(80, 260); a = g.uniform(0, 2 * pi) + np.cumsum(g.normal(0, .20, k)); px, py = (g.uniform(1, 29) * G + np.cumsum(np.cos(a))).astype(int), (g.uniform(1, NIGHT) * G + np.cumsum(np.sin(a))).astype(int); o = (px > 1) & (px < W_ - 2) & (py > 1) & (py < H_ - 2); S[py[o], px[o]] -= .016 * np.sin(np.linspace(0, pi, k))[o] ** .5      # hairline cracks
    for _ in range(190):                                                       # flakes that have come away
        x, y, r_ = g.uniform(.2, 29.8), g.uniform(0, NIGHT), g.uniform(.05, .22) * g.uniform(.6, 1.4); i0, i1, j0, j1 = max(0, int((y - 2 * r_) * G)), min(H_, int((y + 2 * r_) * G) + 1), max(0, int((x - 2 * r_) * G)), min(W_, int((x + 2 * r_) * G) + 1)
        if i1 - i0 < 3 or j1 - j0 < 3: continue
        dx, dy = (np.arange(j0, j1) / G - x)[None], (np.arange(i0, i1) / G - y)[:, None]; an = np.arctan2(dy, dx); k = g.uniform(0, 6); d = np.hypot(dx, dy * g.uniform(1, 1.8)) / r_ / (1 + .22 * np.sin(3 * an + k) + .12 * np.sin(7 * an + 2 * k)); S[i0:i1, j0:j1] -= g.uniform(.008, .022) * sstep(1.0, .80, d)
    S = .8 * S + .2 * soft(S, 1, 1); swell = .055 * clouds(H_, W_, 210, 5, 2) + .022 * clouds(H_, W_, 74, 6, 2); gx, gy = slopes(S + swell, G); l = np.sqrt(gx * gx + gy * gy + 1); hol = S - soft(S, 5); say('trowel slope', '%.3f' % np.hypot(gx, gy).mean()); save('fresco_trowel', [pack(-gx / l), pack(-gy / l), .5 + .5 * np.clip(hol / (3 * hol.std()), -1, 1)])
if JOB == 'pigment':
    # Which clay once carried which colour. Outlines are given in wall units (x, y downwards); the relief itself decides where a form ends.
    Q = 24; hexs = lambda c: np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32); HH = int(HEIGHT * Q); C = np.zeros((HH, int(WIDTH * Q), 3), np.float32); A = np.zeros(C.shape[:2], np.float32)

    class Patch:
        def __init__(s, x0, x1, y0, y1):
            s.c, s.r = slice(round((x0 + 15) * P), round((x1 + 15) * P)), y0; s.z = np.concatenate([(lambda q: (q['fz'] if 'fz' in q.files else q['z']))(np.load(os.path.join(D, 'band_%02d.npz' % b)))[round((max(y0, b * 12) - b * 12) * P):round((min(y1, (b + 1) * 12) - b * 12) * P), s.c].astype(np.float32) for b in range(int(y0 // 12), int(math.ceil(y1 / 12)))])
            h, w = s.z.shape; s.X, s.Y = np.meshgrid(x0 + (np.arange(w) + .5) / P, y0 + (np.arange(h) + .5) / P); s.col, s.a, s.x0, s.y0 = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32), x0, y0

        def poly(s, pts):
            on = np.zeros(s.z.shape, bool); p = np.array(pts, float)
            for (ax, ay), (bx, by) in zip(p, np.roll(p, -1, 0)): k = (ay > s.Y) != (by > s.Y); on ^= k & (s.X < (bx - ax) * (s.Y - ay) / (by - ay + 1e-12) + ax)
            return on

        def line(s, pts, r):
            d = np.full(s.z.shape, 9., np.float32); r = np.broadcast_to(r, len(pts)); p = np.array(pts, float)
            for i in range(len(p) - 1): e = p[i + 1] - p[i]; t = np.clip(((s.X - p[i, 0]) * e[0] + (s.Y - p[i, 1]) * e[1]) / (e @ e + 1e-9), 0, 1); d = np.minimum(d, np.hypot(s.X - p[i, 0] - t * e[0], s.Y - p[i, 1] - t * e[1]) - (r[i] + (r[i + 1] - r[i]) * t))
            return d < 0

        def oval(s, x, y, a, b, turn=0, k=2.): t = math.radians(turn); u, v = (s.X - x) * math.cos(t) - (s.Y - y) * math.sin(t), (s.X - x) * math.sin(t) + (s.Y - y) * math.cos(t); return np.abs(u / a) ** k + np.abs(v / b) ** k < 1

        def plane(s, *boxes):
            m = np.zeros(s.z.shape, bool)
            for x0, x1, y0, y1 in boxes: m |= (s.X > x0) & (s.X < x1) & (s.Y > y0) & (s.Y < y1)
            B = np.stack([s.X[m], s.Y[m], np.ones(m.sum())], 1); z = s.z[m]; w = np.ones(len(z), bool)
            for _ in range(4): k = np.linalg.lstsq(B[w], z[w], rcond=None)[0]; e = np.abs(B @ k - z); w = e < max(.02, 1.5 * np.median(e))
            return s.z - (k[0] * s.X + k[1] * s.Y + k[2])

        def lay(s, m, c, a=1.): s.col[m] = hexs(c); s.a[m] = a

        def done(s, name):
            k = np.arange(-3, 4); w = s.a[..., None]; num, den = s.col * w, s.a.copy()
            for _ in range(3): num = np.stack([box(box(num[..., i], 3, 0), 3, 1) for i in range(3)], -1); den = box(box(den, 3, 0), 3, 1); num = np.where(w > 0, s.col * w, num); den = np.where(s.a > 0, s.a, den)          # colour reaches a little past its edge, so that no dark rim appears when the picture shrinks
            full = num / np.maximum(den, 1e-4)[..., None]; a = soft(s.a, 1, 1); H2, W2 = int(s.z.shape[0] / P * Q), int(s.z.shape[1] / P * Q); f = P / Q; iy, ix = ((np.arange(H2)[:, None] + (np.arange(3) + .5)[None] / 3) * f).astype(int), ((np.arange(W2)[:, None] + (np.arange(3) + .5)[None] / 3) * f).astype(int)
            r0, c0 = round(s.y0 * Q), round((s.x0 + 15) * Q); small = lambda F: F[iy.ravel()][:, ix.ravel()].reshape(H2, 3, W2, 3, -1).mean((1, 3)); o = small(a)[..., 0]; q = small(full); t = (slice(r0, r0 + H2), slice(c0, c0 + W2)); k = o >= A[t]; C[t] = np.where((den_ := small(den)) > .003, q, C[t]); A[t] = np.maximum(A[t], o); say(name, 'covers %.1f units2' % (s.a.sum() / P / P))
    p = Patch(-12, -2, 1, 11); inner = p.poly([(-9.0, 3.02), (-7.3, 2.8), (-6.48, 4.42), (-5.9, 2.7), (-4.2, 2.6), (-4.4, 3.1), (-6.18, 6.95)]) & (p.z > .5); p.lay(p.poly([(-10.7, 3.1), (-8.95, 2.95), (-6.5, 4.3), (-4.4, 2.6), (-3.4, 3.4), (-5.95, 9.75), (-6.2, 9.7)]) & (p.z > .19), '5f9c80'); p.lay(inner, '43626a'); p.done('vue')
    p = Patch(-8, 0, 13, 22); e = p.plane((-5.2, -2.2, 16.7, 17.6), (-5.2, -4.2, 17.6, 18.8)); s_ = p.poly([(-5.98, 15.6), (-1.9, 15.1), (-1.36, 19.2), (-5.5, 19.7)]); p.lay(s_ & (np.abs(e) < .085), '4d70a4'); p.lay(s_ & (e > .06) & (e < .30) & p.poly([(-4.05, 17.6), (-2.1, 17.35), (-2.0, 18.95), (-3.95, 19.1)]), 'e8e0cd'); p.done('ts')
    p = Patch(5, 14, 11, 19); hull = p.poly([(6.9, 13.6), (7.5, 12.9), (8.8, 13.75), (10.9, 11.8), (12.55, 12.6), (12.5, 16.4), (12.05, 17.1), (10.6, 17.6), (7.1, 14.1)]) & (p.z > .17); p.lay(hull, '5f90b6'); p.lay(hull & p.poly([(6.9, 13.6), (7.5, 12.9), (10.95, 15.85), (10.95, 17.7), (10.5, 17.7), (7.1, 14.1)]), '74a2c0'); p.lay(hull & (p.X > 10.93 - (p.Y - 12) * .012), '4a7ba6')
    arm = p.poly([(7.02, 15.33), (7.2, 15.13), (7.65, 14.82), (7.96, 14.58), (8.3, 14.7), (8.75, 15.2), (8.52, 15.33), (8.1, 15.63), (7.64, 15.97), (7.46, 16.0), (7.28, 15.98), (7.2, 15.92), (7.09, 15.76), (7.01, 15.58), (6.97, 15.45)]) & (p.z > .065) & ~hull; p.lay(arm, '5f90b6'); p.done('vscode')               # the lower left arm belongs to the rear ribbon and has its blue. It lies lower than the rest, so its outline is drawn closely and little height is asked of it
    p = Patch(-15, -2, 26, 39); body = p.oval(-6.23, 34.45, 2.2, 2.52, -6, 2.25) & (p.z > .16); crown = p.poly([(-8.7, 30.2), (-7.0, 28.9), (-6.6, 28.8), (-4.5, 29.5), (-3.6, 30.8), (-3.6, 32.5), (-6.2, 32.7), (-8.6, 32.6)]) & (p.z > .16); trunk = p.line([(-11.5, 29.4), (-11.35, 30.9), (-10.75, 32.65), (-9.7, 34.3), (-8.2, 35.55)], [.24, .27, .32, .36, .46]) & (p.z > .14)
    p.lay(trunk & ~body, 'b28c5d', .95); p.lay(p.oval(-11.5, 29.1, 3.0, 2.85) & (p.z > .13) & (p.X < -8.45) & ~trunk, '5c9079'); p.lay(p.oval(-11.5, 28.95, .34, .34) & (p.z > .6), '9a6440'); p.lay(crown & ~(body & (p.Y > 32.25)), '6e8d50'); p.lay(body & ~(crown & (p.Y < 32.25)), 'c69a45'); p.lay(p.oval(-4.9, 37.15, .62, .62) & (p.z > .15) & ~body, '6e8d50'); p.done('pinia')
    p = Patch(0, 12, 24, 33); body = p.oval(6.13, 27.74, 1.60, 1.24, 4, 3.6); T = p.line([(4.7, 28.05), (4.15, 28.45), (3.6, 28.82)], [.17, .15, .17]) | p.oval(3.58, 28.83, .24, .2) | p.line([(7.55, 27.65), (8.05, 27.85), (8.12, 28.15), (7.95, 28.6)], .16) | p.line([(5.5, 28.8), (5.53, 29.65)], .21) | p.oval(5.55, 29.78, .36, .23, -4) | p.line([(6.85, 28.75), (7.12, 29.55)], .21) | p.oval(7.2, 29.68, .36, .23, 6)
    p.lay(T, 'b2603f'); p.lay(p.line([(5.55, 26.6), (5.22, 26.08)], .12) | p.oval(4.93, 25.78, .62, .36, -42) | p.line([(6.6, 26.5), (6.85, 26.08)], .12) | p.oval(7.02, 25.62, .70, .36, 52), '6e8d50', .95); p.lay(body, 'b9643f'); p.lay(p.oval(6.2, 27.72, 1.03, .73, 4, 3.6), '5b4238'); p.lay(p.line([(5.52, 27.38), (5.93, 27.63), (5.56, 27.9)], .085) | p.line([(6.3, 27.93), (6.86, 27.89)], .085), 'ead9ba'); p.done('terminal')
    p = Patch(1, 11, 56, 66); e = p.plane((4.4, 5.3, 61.5, 62.5), (6.3, 7.4, 61.6, 62.2), (4.6, 5.2, 59.8, 60.6)); s_ = p.poly([(5.55, 58.45), (8.55, 61.03), (5.92, 63.8), (2.95, 61.38)]); p.lay(s_ & (e < .10) & (p.z > .2), 'b65f43'); p.lay(s_ & (e < -.085) & p.poly([(4.6, 58.9), (5.6, 58.7), (7.6, 60.6), (7.6, 61.6), (6.5, 61.5), (6.5, 63.3), (5.2, 63.3), (5.2, 60.4)]) & (p.z > .1), 'e8decb'); p.done('git')
    # outlines that scenes have written down themselves. The cloth of version 7, quieter than hat and berries; the whale of version 10 (docker10.py): blue, deeper in seams and ribs, lighter on the faces of its containers. `bare` stays plaster
    INK = {'cloth': ('5b6b86', .78), 'bare': ('d8d1c7', 0.), 'body': ('3a8fd6', 1.), 'line': ('1f5a9e', 1.), 'pupil': ('1c4c86', 1.), 'seam': ('1f5a9e', 1.), 'rim': ('3683c8', 1.), 'face': ('62abe0', 1.), 'rib': ('2a6db2', 1.)}
    for name, where, least in (('still', (-6, 10, 96.5, 111), .12), ('whale', (-11.4, -3.6, 47.2, 53.2), .10)):
        marks = os.path.join(D, 'marks_%s.json' % name)
        if not os.path.exists(marks): continue
        p = Patch(*where)
        for key, pts in json.load(open(marks)): p.lay(p.poly(pts) & (p.z > least), *INK[key])
        p.done(name)
    h, w = A.shape; q = np.concatenate([np.clip(C, 0, 1), np.clip(A, 0, 1)[..., None]], -1).astype(np.float32); m = bpy.data.images.new('p', w, h, alpha=True); m.alpha_mode = 'CHANNEL_PACKED'; m.pixels.foreach_set(q[::-1].ravel()); m.filepath_raw = os.path.join(TEX, 'fresco_pigment.png'); m.file_format = 'PNG'; m.save(); print('CHK saved fresco_pigment', w, h)
print('CHK done', JOB, '%.0fs' % (time.time() - t0))
