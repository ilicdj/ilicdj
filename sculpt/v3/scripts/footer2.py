"""blender --background --factory-startup --python footer2.py -- <outdir> [res]
The Starry Night (Van Gogh, 1889, public domain) as one relief 39.6 x 10, laid down stroke by stroke like clay from a knife, then cut in three."""
import sys, os, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from wall_lib import *
a_ = sys.argv[sys.argv.index('--') + 1:]; out = a_[0]; RES = float(a_[1]) if len(a_) > 1 else .0165
t0 = time.time(); FW, FH = 39.6, 10.0
nx, ny = 3 * int(round(13.2 / RES)) + 1, int(round(FH / RES)) + 1
x, y = np.linspace(-FW / 2, FW / 2, nx), np.linspace(-5, 5, ny); X, Y = np.meshgrid(x, y, indexing='ij'); h_ = x[1] - x[0]
rng = np.random.default_rng(8)
SW = [(-3.2, 1.75, 2.45, 1), (1.7, .55, 1.70, -1), (9.4, 1.8, 1.75, 1), (-10.4, .2, 1.30, -1)]
ST = [(-18.2, 3.5, .62), (-13.6, 2.7, .75), (-11.6, 4.0, .46), (-7.9, 3.4, .85), (-6.8, .55, .55), (.6, 3.9, .58), (4.6, 3.4, .80), (6.6, .9, .52), (12.2, 3.9, .58), (13.2, 1.3, .68), (18.6, .7, .52)]
MOON = (16.2, 3.0, 1.15)
hillf = lambda x: -2.15 + .55 * np.sin(x * .21 + .4) + .42 * np.sin(x * .52 + 2.0) + .16 * np.sin(x * 1.3) + 1.1 * sstep(6, 19, x)
hill2f = lambda x: -3.0 + .35 * np.sin(x * .35 + 2.6) + .22 * np.sin(x * .9 + .5) + .5 * sstep(8, 19, x)
CYP = [(-16.5, 4.62, 1.45), (-14.7, .9, .85)]


def cyp(x, y):
    m = np.zeros(np.broadcast(x, y).shape)
    for cx, top, wd in CYP:
        h = np.clip((y + 5.1) / (top + 5.1), 0, 1); half = wd * (1 - h) ** .62 * (.62 + .5 * np.sin(np.clip(h * 1.25, 0, 1) * pi)) * (1 + .15 * np.sin(y * 3.1 + cx) + .07 * np.sin(y * 7.3))
        c = cx + .18 * np.sin(y * 1.5 + cx) * (1 - h * .4); m = np.maximum(m, np.where(y < top, np.clip(1 - np.abs(x - c) / np.maximum(half, 1e-3), 0, 1), 0))
    return m


def sky(x, y):
    """Direction of the hand anywhere in the sky."""
    U = 1 + .25 * np.sin(y * .9); V = .42 * np.cos(x * .42 + .5) + .18 * np.cos(x * .95 + y)
    for cx, cy, R, s in SW:
        dx, dy = x - cx, (y - cy) * 1.12; r = np.hypot(dx, dy) + 1e-6; w = np.exp(-(r / (R * 1.05)) ** 4) * 6
        U = U + w * (-s * dy / r - .30 * dx / r); V = V + w * (s * dx / r - .30 * dy / r)
    for cx, cy, R in ST + [MOON]:
        dx, dy = x - cx, y - cy; r = np.hypot(dx, dy) + 1e-6; w = np.exp(-(r / (R * 1.6)) ** 4) * 9; U = U + w * (-dy / r); V = V + w * (dx / r)
    m = np.hypot(U, V); return U / m, V / m


# 1. masses: broad swellings under the paint
Z = .10 + .10 * noise2(X * .22, Y * .5, 1) + .05 * np.sin((Y - .55 * np.sin(X * .42 + .5)) * 2.1)
for cx, cy, R, s in SW:
    dx, dy = X - cx, (Y - cy) * 1.12; r = np.hypot(dx, dy) + 1e-6; g = np.exp(-(r / R) ** 4); an = np.arctan2(dy, dx)
    arm = np.sin(an - s * np.log(r + .15) * 3.6 + .5 * noise2(X * .8, Y * .8, 1)); Z += g * (.20 * (1 - r / R / 1.5) + .17 * arm * sstep(.05, .5, r))
for cx, cy, R in ST: r = np.hypot(X - cx, Y - cy); Z += .15 * np.exp(-(r / (R * 1.1)) ** 2)
cx, cy, R = MOON; r = np.hypot(X - cx, Y - cy); Z += .16 * np.exp(-(r / (R * 1.5)) ** 2)
top0 = np.full(X.shape, -9.0)                                       # strokes, highest wins, each with its own small shadow


def stroke(px, py, fld, L, w, h, base, lip=.5, taper=(.12, .30), clipf=None, steps=None):
    """One knife stroke along the flow: loads up quickly, thins out, one edge stands higher, bristle lines inside."""
    n = steps or max(6, int(L / .10)); P = np.empty((n, 2)); q = np.array([px, py], float); d = L / (n - 1)
    for k in range(n):
        P[k] = q; u, v = fld(q[0], q[1]); q = q + np.array([float(u), float(v)]) * d
        if clipf is not None and not clipf(q[0], q[1]): P = P[:k + 1]; break
    if len(P) < 4: return
    n = len(P); lo, hi = P.min(0) - w * 1.3, P.max(0) + w * 1.3
    i0, i1, j0, j1 = max(0, int((lo[0] + FW / 2) / h_)), min(nx, int((hi[0] + FW / 2) / h_) + 2), max(0, int((lo[1] + 5) / h_)), min(ny, int((hi[1] + 5) / h_) + 2)
    if i1 - i0 < 3 or j1 - j0 < 3: return
    A, B = X[i0:i1, j0:j1], Y[i0:i1, j0:j1]; best = np.full(A.shape, 1e9); tt = np.zeros(A.shape); sd = np.zeros(A.shape)
    for k in range(n - 1):
        e = P[k + 1] - P[k]; l = e @ e + 1e-12; t = np.clip(((A - P[k, 0]) * e[0] + (B - P[k, 1]) * e[1]) / l, 0, 1); ex, ey = A - P[k, 0] - t * e[0], B - P[k, 1] - t * e[1]
        dd = ex * ex + ey * ey; m = dd < best; best[m] = dd[m]; tt[m] = (k + t[m]) / (n - 1); sd[m] = np.sign(e[0] * ey - e[1] * ex)[m]
    k1, k2 = rng.uniform(0, 9, 2); wd = w * np.clip(tt / taper[0], .15, 1) ** .6 * np.clip((1 - tt) / taper[1], .08, 1) ** .6 * (1 + .22 * np.sin(tt * 7 + k1)); v = sd * np.sqrt(best) / wd; on = np.abs(v) < 1
    prof = np.clip(1 - np.abs(v) ** 2.6, 0, 1) ** .6 * (1 - lip * .5 + lip * .5 * v) + .10 * np.sin(v * 8 + k2 + 1.5 * tt) * (1 - v * v) * .8
    H = base(A, B) + h * prof * (.55 + .45 * np.clip((1 - tt) / .5, 0, 1)); S = top0[i0:i1, j0:j1]; S[on] = np.maximum(S[on] - .012, H[on])


def paint(n, pick, fld, L, w, h, base, clipf=None, **k):
    for _ in range(n):
        q = pick()
        if q is not None: stroke(*q, fld, rng.uniform(*L), rng.uniform(*w), rng.uniform(*h), base, lip=rng.uniform(.1, .9) * rng.choice([-1, 1]), clipf=clipf, **k)


Zb = Z.copy(); at = lambda F: (lambda A, B: F[(slice(int(round((A[0, 0] + FW / 2) / h_)), int(round((A[-1, 0] + FW / 2) / h_)) + 1), slice(int(round((B[0, 0] + 5) / h_)), int(round((B[0, -1] + 5) / h_)) + 1))])
isky = lambda x, y: -20 < x < 20 and hillf(x) - .15 < y < 5.1


def psky():
    q = rng.uniform(-19.8, 19.8), rng.uniform(-3, 5.0); return q if isky(*q) else None


paint(3400, psky, sky, (.9, 2.6), (.10, .20), (.05, .12), at(Zb), isky)
paint(1700, psky, sky, (.5, 1.5), (.05, .10), (.08, .16), at(Zb), isky)
for cx, cy, R, s in SW:                                             # long confident strokes that make the spiral
    for _ in range(46):
        a, q = rng.uniform(0, 2 * pi), R * rng.uniform(.12, 1.05) ** .8; stroke(cx + q * math.cos(a), cy + q * math.sin(a) / 1.12, sky, rng.uniform(.8, 2.4) * (.5 + q / R), rng.uniform(.07, .17), rng.uniform(.10, .20), at(Zb), .8 * rng.choice([-1, 1]), clipf=isky)
for cx, cy, R in ST + [MOON]:                                       # light laid in short dabs round each star
    for ring, m in ((.62, 9), (.92, 13), (1.28, 17), (1.62, 20)):
        for i in range(m):
            if rng.random() < .16 + .1 * ring: continue
            a = 2 * pi * (i + rng.uniform(-.3, .3)) / m; q = R * ring * rng.uniform(.93, 1.08); stroke(cx + q * math.cos(a), cy + q * math.sin(a), sky, R * rng.uniform(.34, .62), R * rng.uniform(.085, .13), .19 - .075 * ring + rng.uniform(0, .05), at(Zb), .3, clipf=isky)
SKY = np.where(top0 > -5, np.maximum(top0, Z - .02), Z); print('sky %.0fs' % (time.time() - t0), flush=True)
for cx, cy, R in ST:                                                # hearts of the stars: thumbed pellets, no two alike
    k = rng.uniform(0, 6); r = np.hypot((X - cx) * rng.uniform(.9, 1.1), (Y - cy) * rng.uniform(.9, 1.1)) / (R * .40) * (1 + .09 * np.sin(3 * np.arctan2(Y - cy, X - cx) + k)); b = Zb[int((cx + FW / 2) / h_), int((cy + 5) / h_)]
    SKY = np.where(r < 1, np.maximum(SKY, b + .10 + .24 * np.sqrt(np.clip(1 - r ** 2, 0, 1)) - .07 * np.exp(-(((X - cx - .1 * R) ** 2 + (Y - cy - .08 * R) ** 2) / (.13 * R) ** 2))), SKY)
cx, cy, R = MOON; r = np.hypot(X - cx, Y - cy); rin = np.hypot(X - cx - .38, Y - cy - .15); an = np.arctan2(Y - cy, X - cx)
disc = sstep(.05, -.05, r - R * .74); cres = disc * sstep(-.05, .05, rin - R * .56); SKY = SKY * (1 - disc) + disc * (.30 + .06 * noise2(X * 2, Y * 2, 1) + cres * (.36 * np.clip(1 - ((r - R * .44) / (R * .40)) ** 2, .05, 1) ** .6 + .03 * np.sin(r * 26 + 2 * an)))
Z = SKY


def land(Z, line, h0, n, fld, L, w, h, seed):
    """A ridge standing in front of what is behind it: rounded brow, strokes running down and along it."""
    global top0
    ln = line(X) + .05 * noise2(X * 2.2, 0 * X + seed, 1); d = ln - Y; B = h0 + .16 * (1 - np.exp(-np.maximum(d, 0) / .35)) + .07 * np.exp(-((d - .10) / .10) ** 2) + .07 * noise2(X * .7, Y * 1.1 + seed, 1) - .07 * np.clip(d - .5, 0, 1.5)
    top0 = np.full(X.shape, -9.0); inl = lambda x, y: -20 < x < 20 and -5.1 < y < line(x) + .02

    def pk():
        q = rng.uniform(-19.8, 19.8); q = q, line(q) - rng.uniform(.03, 1.0) ** 1.4 * 2.4; return q if q[1] > -5 else None
    paint(n, pk, fld, L, w, h, at(B), inl); L_ = np.where(top0 > -5, np.maximum(top0, B - .02), B); return Z + (L_ - Z) * sstep(-.035, .045, d)


f1 = lambda x, y: (lambda s: (math.cos(s), math.sin(s)))(math.atan(.21 * .55 * math.cos(x * .21 + .4) + .52 * .42 * math.cos(x * .52 + 2)) - .25 + .5 * math.sin(x * .8 + y * 1.5))
f2 = lambda x, y: (lambda s: (math.cos(s), math.sin(s)))(.55 * math.sin(x * .9 + 1.3 * y))
Z = land(Z, hillf, .34, 900, f1, (.6, 1.7), (.07, .15), (.05, .12), 3); Z = land(Z, hill2f, .50, 700, f2, (.5, 1.3), (.07, .14), (.05, .11), 7)
for tx in np.sort(rng.uniform(-13, 19.4, 44)):                       # orchard: curled strokes round each crown
    rr = rng.uniform(.26, .54); ty = hill2f(tx) - rng.uniform(.2, .95); an = np.arctan2(Y - ty, X - tx); q = np.hypot(X - tx, (Y - ty) * 1.12) / (rr * (1 + .10 * np.sin(5 * an + tx) + .05 * np.sin(9 * an))); m = q < 1.02
    if m.any(): Z[m] = np.maximum(Z[m], .50 + .32 * np.sqrt(np.clip(1 - q[m] ** 2, 0, 1)) + .055 * np.sign(np.sin(2 * an[m] + q[m] * 9 + tx)) * np.abs(np.sin(2 * an[m] + q[m] * 9 + tx)) ** .7 * np.clip(1.1 - q[m], 0, 1))
Z = land(Z, lambda x: -4.05 + .25 * np.sin(x * .5 + 1), .50, 420, f2, (.4, 1.1), (.06, .12), (.04, .10), 11)


def house(Z, cx, by, w, wall, roof, lift, hip, lean):
    aa = lambda q: sstep(-.026, .026, q); x_ = X - cx - lean * (Y - by) + .012 * noise2(Y * 3, 0 * Y + cx, 1); dx = np.abs(x_); y_ = Y - by + .02 * np.sin(X * 3 + cx); tone = .03 * noise2(X * 3, Y * 3 + cx, 1)
    Z = Z + (lift + tone + .10 * x_ / w - Z) * aa(w / 2 - dx) * aa(y_) * aa(wall - y_)
    for q, s in ((-.25, 1), (.19, .8)): Z = Z - .17 * aa(.075 * s - np.abs(x_ - q * w)) * aa(.12 * s - np.abs(y_ - wall * (.52 + .1 * q)))
    Z = Z - .20 * aa(.07 - np.abs(x_ - .02 * w)) * aa(wall * .42 - y_) * aa(y_ - .01) * (w > .9)
    t = (y_ - wall) / roof; sl = 1 - (.32 if hip else 1) * np.clip(t, 0, 1); row = (y_ - wall) / .105 + .15 * np.sin(x_ * 5); tiles = .030 * (1 - row % 1) + .012 * np.sign(np.sin(x_ * 34 + 1.7 * np.floor(row)))
    return Z + (lift + .17 - .13 * np.clip(t, 0, 1) - (0 if hip else .16 * dx / w) + tiles - Z) * aa((t + .10) * roof) * aa((1 - t) * roof) * aa((w / 2 + .13) * sl - dx)


for i, (cx, by, w, wall, roof) in enumerate(((-9.7, -4.15, .95, .62, .6), (-8.35, -3.8, .8, .5, .45), (-7.15, -4.3, 1.15, .6, .65), (-5.65, -3.85, .72, .58, .5), (-4.45, -4.35, 1.05, .62, .6), (-2.9, -3.9, .85, .55, .5), (1.25, -4.0, 1.0, .6, .6), (2.6, -4.35, .85, .5, .5), (3.75, -3.85, 1.05, .6, .55), (5.35, -4.3, .95, .62, .6), (6.75, -3.9, .75, .5, .45), (8.25, -4.35, 1.05, .6, .6))):
    Z = house(Z, cx, by, w, wall, roof, .74 + .05 * (i % 3), i % 3 != 0, rng.uniform(-.05, .05))
Z = house(Z, -.80, -4.25, 1.5, .95, .75, .86, False, .01); Z = house(Z, -.12, -4.25, .60, 1.75, 2.45, .96, False, -.012)
# cypress: tongues of clay pulled upwards, twisting into one flame
cm = cyp(X, Y); B = .50 + .55 * np.sqrt(cm); top0 = np.full(X.shape, -9.0); ic = lambda x, y: cyp(np.array(x), np.array(y)) > .02
fc = lambda x, y: (lambda s: (math.sin(s), math.cos(s)))(.42 * math.sin(y * 1.9 + x * 2.2) + .18 * math.sin(y * 4.2 + x))


def pc():
    c = CYP[int(rng.random() < .22)]; q = c[0] + rng.uniform(-1.6, 1.6), rng.uniform(-5, c[1]); return q if ic(*q) else None


paint(1900, pc, fc, (.7, 2.1), (.07, .16), (.08, .20), at(B), ic); C_ = np.where(top0 > -5, np.maximum(top0, B - .03), B); Z = np.where(cm > .005, np.maximum(Z, C_), Z)
# the picture does not stop at a frame: strokes thin out one by one towards the calm wall
nz = noise(np.stack([X * .45, Y * 1.5, 0 * X], -1), 1.0) * .8 + .35 * noise(np.stack([X * 1.3, Y * 3.5, 0 * X + 5], -1), 1.0)
fade = sstep(.0, 2.4, 5 - Y + .95 * nz * sstep(0, .5, 5 - Y)) * sstep(0, .5, 5 - Y); keep = np.maximum(fade, (cm > .01) * sstep(0, .30, 4.95 - Y))
Z = np.maximum(blur(Z, 1) * .55 + Z * .45, 0) * keep; Z = Z + .004 * noise(np.stack([X, Y, Z], -1), 9.0) * keep
print('relief %.0fs' % (time.time() - t0), flush=True)
np.savez_compressed(os.path.join(out, 'footer.npz'), z=Z.astype(np.float32), x=x, y=y)
