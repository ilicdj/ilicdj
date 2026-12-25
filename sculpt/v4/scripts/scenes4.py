"""Version 4: palm beside the pineapple, two dashboard clusters, a pond without the palm. The Lucide paths are the official ones (ISC licence)."""
from scenes3 import *
from scenes_tech import ICONS
import scenes

box = lambda x, y, w, h, r=1: 'M%g %gh%ga%g %g 0 0 1 %g %gv%ga%g %g 0 0 1 %g %gH%ga%g %g 0 0 1 %g %gV%ga%g %g 0 0 1 %g %gz' % (x + r, y, w - 2 * r, r, r, r, r, h - 2 * r, r, r, -r, r, x + r, r, r, -r, -r, y + r, r, r, r, -r)
DOT = lambda x, y: (x, y, 0)
ICONS4 = {**ICONS,
 'dashboard': [box(3, 3, 7, 9), box(14, 3, 7, 5), box(14, 12, 7, 9), box(3, 16, 7, 5)],
 'column': ['M3 3v16a2 2 0 0 0 2 2h16', 'M18 17V9', 'M13 17V5', 'M8 17v-3'],
 'pie': ['M21 12c.552 0 1.005-.449.95-.998a10 10 0 0 0-8.953-8.951c-.55-.055-.998.398-.998.95v8a1 1 0 0 0 1 1z', 'M21.21 15.89A10 10 0 1 1 8 2.83'],
 'filter': ['M2 5h20', 'M6 12h12', 'M9 19h6'],
 'sliders': ['M10 5H3', 'M12 19H3', 'M14 3v4', 'M16 17v4', 'M21 12h-9', 'M21 19h-5', 'M21 5h-7', 'M8 10v4', 'M8 12H3'],
 'bell': ['M10.268 21a2 2 0 0 0 3.464 0', 'M3.262 15.326A1 1 0 0 0 4 17h16a1 1 0 0 0 .74-1.673C19.41 13.956 18 12.499 18 8A6 6 0 0 0 6 8c0 4.499-1.411 5.956-2.738 7.326'],
 'calendar': ['M8 2v3', 'M16 2v3', box(3, 3, 18, 18, 2), 'M3 9h18', *(DOT(x, y) for x, y in ((8, 13), (12, 13), (16, 13), (8, 17), (12, 17), (16, 17)))],
 'users': ['M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2', 'M16 3.128a4 4 0 0 1 0 7.744', 'M22 21v-2a4 4 0 0 0-3-3.87', (9, 7, 4)],
 'folder': ['M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z'],
 'file': ['M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z', 'M14 2v5a1 1 0 0 0 1 1h5', 'M10 9H8', 'M16 13H8', 'M16 17H8'],
 'download': ['M12 15V3', 'M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4', 'M7 10l5 5 5-5'],
 'refresh': ['M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8', 'M21 3v5h-5', 'M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16', 'M8 16H3v5']}


def sign(M, name, x, y, s, rz=0, z=.10, w=.045, over=(), seed=0):
    """One Lucide sign as soft rolls of clay. Where a limb runs underneath, the roll climbs over it instead of cutting through."""
    k, r = s / 24, w * s; c, q = math.cos(math.radians(rz)), math.sin(math.radians(rz)); M.as_(.25, .12)
    def lay(P, closed):
        P = np.c_[(P[:, 0] - 12) * k, (12 - P[:, 1]) * k]; P = np.c_[P[:, 0] * c - P[:, 1] * q + x, P[:, 0] * q + P[:, 1] * c + y]; h = np.full(len(P), z + .02 * float(noise2(np.array([x]), np.array([y + seed]), 1)[0]))
        for C, R in over:
            d2 = ((P[:, None] - C[None, :, :2]) ** 2).sum(-1); j = d2.argmin(1); d = np.sqrt(d2[np.arange(len(P)), j]); top = C[j, 2] + .86 * R[j] * np.sqrt(np.clip(1 - (d / (R[j] + .55 * r)) ** 2, 0, 1)); h = np.where(d < R[j] + .55 * r, np.maximum(h, top + .15 * r), h)
        n = max(1, int(.9 * r / max(np.linalg.norm(P[1] - P[0]), 1e-6))) if len(P) > 1 else 1; g = np.exp(-(np.arange(-3 * n, 3 * n + 1) / (1.2 * n)) ** 2); g /= g.sum(); pad_ = np.pad(h, 3 * n, mode='wrap' if closed else 'edge'); return np.c_[P, np.maximum(np.convolve(pad_, g, 'valid'), z)]
    for p in ICONS4[name]:
        if isinstance(p, tuple) and p[2] == 0: e = lay(np.array([[p[0], p[1]]], float), False)[0]; M.ball(e, (r * 1.12, r * 1.12, r * 1.05), n=16); continue
        for t in ([circle(p[2], 120, p[0], p[1])] if isinstance(p, tuple) else svg_path(p, .30)):
            closed = isinstance(p, tuple) or (len(t) > 3 and np.linalg.norm(t[0] - t[-1]) < 1e-6); t = np.asarray(t, float); t = t[np.r_[True, np.linalg.norm(np.diff(t, axis=0), axis=1) > 1e-6]]; L = np.linalg.norm(np.diff(t, axis=0), axis=1).sum() * k; n = max(6, int(L / .045))
            C = lay(resample(np.vstack([t, t[:1]]) if closed else t, n + 1)[:-1] if closed else resample(t, n), closed); u = np.linspace(0, 6, len(C)); M.tube(C, r * (1 + .05 * noise2(u, 0 * u + x + seed, 1)), seg=18, closed=closed)
            if not closed: M.ball(C[0], r * 1.0, n=16); M.ball(C[-1], r * 1.0, n=16)
    M.as_()


# ------------------------------------------------------------------ analytics
def dash(M):
    """What a day at work looks like, laid out in a tree: a big layout, its charts, and the small controls that nearly sink away."""
    W = Wood(M, 9)
    C, r = W.limb([(-9.3, -2.2, -1.25), (-7.9, -.9, -.18), (-6.2, .75, .36), (-4.4, 1.65, .44), (-2.5, 1.75, .44), (-.6, .85, .46), (1.2, -.75, .46), (3.0, -1.55, .42), (4.9, -.95, .36), (6.7, -1.25, .24), (8.6, -.15, .04)], [.98, .92, .78, .66, .60, .54, .48, .41, .32, .20, .05], 1, twist=.35, knots=((.19, 60, 1.), (.55, 110, .7)))
    C2, r2 = W.limb([(-.95, 1.1, .44), (.35, 2.35, .44), (.65, 3.9, .36), (-.15, 5.3, .28), (.25, 6.7, .16), (1.1, 7.6, .04)], [.46, .38, .31, .24, .14, .05], 2, True, knots=((.4, 40, .7),))
    C3, r3 = W.limb([(2.1, -1.3, .40), (2.75, -2.7, .34), (2.0, -4.1, .26), (2.35, -5.6, .12), (2.1, -7.2, -.05)], [.36, .28, .21, .14, .05], 3, True)
    C4, r4 = W.limb([(-6.9, .1, .32), (-7.35, -1.7, .36), (-6.35, -3.1, .34), (-5.9, -4.6, .28), (-7.0, -6.2, .14), (-6.9, -7.3, -.03)], [.44, .35, .28, .22, .13, .05], 4, True, knots=((.3, 200, .6),))
    E = [(C, r, 4, 1.0, .3), (C2, r2, 4, 1.0, .2), (C3, r3, 3, .9, .7), (C4, r4, 3, .95, .6)]
    for c, q, t, sd, L, z, n, sz, sd_, sk in ((C, r, .30, 1, 1.9, .12, 3, .95, 11, .4), (C, r, .80, 1, 1.6, .22, 3, .85, 12, .2), (C2, r2, .48, -1, 1.4, .10, 2, .8, 13, .5), (C2, r2, .66, 1, 1.5, .24, 3, .85, 14, 0), (C3, r3, .50, 1, 1.1, .08, 2, .75, 15, .7), (C4, r4, .40, -1, 1.4, .16, 2, .8, 16, .3)): c_, q_ = W.twig(c, q, t, sd, L, .7, -.7, z, .5, sd_); E.append((c_, q_, n, sz, sk))
    W.done(); O = ((C, r), (C2, r2), (C3, r3), (C4, r4))
    sign(M, 'dashboard', -3.5, 3.25, 5.7, 4, .14, .043, O); sign(M, 'column', 4.55, 2.55, 4.2, -5, .12, .044, O); sign(M, 'pie', -4.35, -3.7, 3.9, -8, .12, .044, O)
    sign(M, 'sliders', -.35, -3.9, 2.8, 5, .05, .043); sign(M, 'filter', 5.5, -4.1, 2.2, 8, .02, .042); sign(M, 'refresh', 3.6, 6.35, 2.1, -10, .03, .042)
    for i, (c, q, n, s, sk) in enumerate(E): spray(M, c, q, n, s, 40 + i, sunk=sk)
    k = int(np.argmin(np.abs(C[:, 0] - 6.0))); bird4(M, (C[k, 0], C[k, 1] + .84 * r[k]), .92, -1, 3, 5, C[k, 2] * .6)
    trace(M, (-8.3, 3.4), 62, 2.2, 21, 4, .9); M.as_()


DF = drags(([(-7.6, 6.4), (-5.0, 7.0), (-2.4, 6.6)], .7, .045), ([(5.8, .9), (7.4, 1.9), (8.2, 3.6)], .5, .05), ([(-2.2, -6.2), (0, -6.6), (1.6, -6.2)], .6, .04))


def dash_ground(x, y): g = lambda a, b, c, d, h: h * np.exp(-((x - a) / c) ** 2 - ((y - b) / d) ** 2); return g(-4.6, 1.0, 3.6, 1.1, .16) + g(3.2, -1.2, 2.6, .9, .12) + DF(x, y)


# ------------------------------------------------------------------ people, notifications, files
def people(M):
    """A shoot from the tree above wanders on past people, a bell and a few files."""
    W = Wood(M, 12)
    C, r = W.limb([(5.0, 6.3, -.05), (4.55, 5.0, .14), (4.75, 3.2, .26), (3.4, 1.55, .32), (1.2, .85, .34), (-1.2, .55, .34), (-3.3, -.45, .30), (-5.0, -.35, .20), (-6.2, -1.5, .02)], [.06, .13, .20, .26, .28, .26, .21, .13, .04], 1, twist=.3, knots=((.45, 80, .7),))
    C2, r2 = W.limb([(-1.0, .55, .32), (-1.75, -1.1, .32), (-1.15, -2.8, .30), (-1.8, -4.4, .20), (-1.3, -5.7, .03)], [.24, .20, .16, .11, .04], 2, True); C3, r3 = W.limb([(2.6, 1.15, .32), (2.35, -.5, .30), (3.1, -2.1, .24), (2.8, -3.6, .12), (3.3, -5.0, -.02)], [.21, .17, .13, .09, .04], 3, True)
    E = [(C, r, 3, .95, .3), (C2, r2, 3, .9, .4), (C3, r3, 3, .8, .7)]
    for c, q, t, sd, L, z, n, sz, sd_, sk in ((C, r, .20, 1, 1.2, .16, 2, .8, 11, .1), (C, r, .70, 1, 1.3, .10, 2, .8, 12, .5), (C2, r2, .62, -1, 1.1, .12, 2, .75, 13, .3)): c_, q_ = W.twig(c, q, t, sd, L, .7, -.7, z, .55, sd_); E.append((c_, q_, n, sz, sk))
    W.done(); O = ((C, r), (C2, r2), (C3, r3))
    sign(M, 'users', -2.4, 3.15, 4.4, 4, .13, .044, O); sign(M, 'bell', 2.0, 4.15, 3.0, 10, .10, .045, O); sign(M, 'folder', -3.0, -3.0, 4.0, 5, .12, .044, O)
    sign(M, 'calendar', 4.55, -.75, 2.9, -7, .06, .042, O); sign(M, 'file', .95, -2.9, 2.6, -6, .05, .043, O); sign(M, 'download', 5.0, -4.3, 2.4, 7, .10, .046)
    for i, (c, q, n, s, sk) in enumerate(E): spray(M, c, q, n, s, 60 + i, sunk=sk)
    trace(M, (-5.6, 2.2), 100, 1.8, 31, 4, .8); M.as_()


def people_ground(x, y): g = lambda a, b, c, d, h: h * np.exp(-((x - a) / c) ** 2 - ((y - b) / d) ** 2); return g(-.6, .5, 3.2, .9, .11) + g(-2.6, -3.0, 1.8, 1.4, .06)


# ------------------------------------------------------------------ pineapple and palm
def merge(M, B, s, dx, dy):
    n0 = M.n
    for v, f, k in zip(B.v, B.f, B.kind): M.v.append(np.asarray(v, float) * s + [dx, dy, 0]); M.f.append(np.where(np.asarray(f) >= 0, np.asarray(f) + n0, -1)); M.kind.append(k)
    M.n = n0 + B.n


def tropics(M):
    """The palm grows up behind the pineapple's shoulder and leans away from its crown."""
    A = Clay(); scenes.pinia(A); merge(M, A, .98, 2.55, -.75); M.as_(.35, .6)
    C = spline([(1.60, -2.75, .12), (.45, -2.35, .36), (-1.15, -.75, .50), (-2.05, 1.3, .56), (-2.35, 3.35, .60)], 200); t = np.linspace(0, 1, 200)
    M.tube(C, np.linspace(.36, .19, 200) + .10 * np.exp(-t * 9) + .03 * np.exp(-((t - .97) / .05) ** 2), seg=26, disp=lambda t, a: .050 * ((t * 15 + .07 * np.sin(a) + .10 * noise2(t * 6, 0 * a, 1)) % 1.0) - .022 + .012 * np.sin(9 * a), flat=.9); M.as_(.2, .5); p = (-2.35, 3.4)
    for i, (an, L, b, z) in enumerate(((186, 2.55, .95, .50), (156, 2.7, .75, .62), (122, 2.35, .50, .50), (88, 2.2, -.35, .62), (52, 2.35, -.75, .52), (18, 2.55, -.95, .64), (-22, 2.1, -.70, .46), (222, 2.0, .70, .44))): frond(M, p, an, L, b, .90, 13, z, .22, 56, .076, i + 3, droop=.32, r=.062, t0=.10)
    for q in ((-.14, -.22), (.18, -.18), (.02, -.40)): M.ball((p[0] + q[0], p[1] + q[1], .80), (.17, .18, .16), n=20)
    M.as_(.1, 1.2)
    for k, (an, L) in enumerate(((150, 1.1), (118, .9), (186, 1.2), (64, .7))): leaf4(M, (.35, -3.35), an, L, L * .13, .5, .3 * (-1) ** k, .1, .3, .14, .02, 80 + k, 0, melt=1.2)
    M.as_()


TF = drags(([(-5.2, -2.9), (-3.0, -3.7), (-.6, -3.9)], .5, .05), ([(-4.8, .6), (-4.2, -.8), (-3.2, -1.8)], .4, .05))
def tropics_ground(x, y): g = lambda a, b, c, d, h: h * np.exp(-((x - a) / c) ** 2 - ((y - b) / d) ** 2); return g(.3, -3.6, 1.9, .5, .16) + g(2.6, -2.9, 2.4, .8, .10) + TF(x, y)


# ------------------------------------------------------------------ the pond, quiet on its left side
def pond4(M):
    pad = lambda c, R, an, z, cu, sd: pad2(M, c, R * 1.08, an, .50, sd, .10 + 1.8 * cu, z * .6)
    for k, (a, b, y) in enumerate(((-10.6, -6.6, -2.30), (-7.4, -2.6, -3.30), (-10.9, -8.2, -3.75), (-3.4, 1.2, -2.55), (-1.0, 2.6, -4.65), (1.4, 5.8, -5.05), (4.6, 9.4, -4.75), (6.9, 11.2, -2.55), (-7.8, -3.4, -5.15), (9.0, 11.6, -3.6), (-2.6, -.2, -5.35))): water(M, a, b, y, .15 + .05 * (k % 3), .10 + .03 * (k % 2), k)
    for i, (x, y, R, an, z, cu) in enumerate(((1.0, -3.0, 1.35, 40, .16, .10), (3.6, -3.85, 1.55, 200, .20, .12), (6.4, -3.1, 1.25, 330, .16, .12), (-1.6, -4.1, 1.10, 120, .14, .10), (8.9, -4.0, 1.20, 160, .14, .10), (-4.6, -4.35, 1.0, 20, .12, .08), (4.9, -1.9, 1.15, 90, .03, .02), (.0, -1.75, .90, 250, .02, .02), (8.6, -1.7, 1.0, 20, .02, .02), (-9.3, -4.55, .85, 200, .06, .05), (-7.0, -2.75, 1.30, 300, .16, .11), (-4.55, -2.35, .90, 150, .05, .04), (-9.1, -1.75, .70, 60, .02, .01))): pad((x, y), R, an, z, cu, i)
    for x, y, qx, qy, R, an, k in ((2.6, -2.9, 2.2, 1.0, 1.75, 96, 1), (6.9, -2.6, 7.7, 2.6, 1.45, 74, 2), (5.0, -3.4, 5.1, -1.6, 1.35, 92, 3), (9.6, -3.5, 10.2, -.7, 1.05, 66, 4)): stalk(M, [(x, y, .10), ((x + qx) / 2 + .35, (y + qy) / 2, .26), (qx - .03, qy, .30)], .105, .085, int(abs(x) * 7)); lotus2(M, (qx, qy), R * 1.12, an, .30, k * 7, .25 if k == 4 else .55)
    for x, y, qx, qy, an, L in ((4.2, -3.1, 4.5, 2.7, 82, 1.15), (.4, -2.9, -.4, .3, 108, .95), (-6.3, -2.6, -6.75, -.35, 100, .80)): stalk(M, [(x, y, .08), ((x + qx) / 2 - .3, (y + qy) / 2, .22), (qx, qy, .28)], .080, .060, int(abs(x) * 7)); bud2(M, (qx, qy), an, L * 1.1, .26, int(an))
    for x, y, qx, qy, R, an, k in ((1.4, -2.6, .3, 2.7, 1.35, 104, 1), (8.3, -2.8, 9.7, 1.4, 1.20, 70, 3)): stalk(M, [(x, y, .08), ((x + qx) / 2 + .3, (y + qy) / 2, .22), (qx, qy - .1, .26)], .085, .065, int(abs(x) * 7)); cup2(M, (qx, qy), R * 1.1, an, .28, k)
    leaf3(M, (-1.8, -2.3), 128, 1.7, .4, 'open', .5, 3, True); leaf3(M, (-1.6, -2.4), 70, 1.5, .34, 'open', -.4, 5, True)


def pond_ground(x, y):
    """Rings that run out from the pads on the left and are gone before they reach anything."""
    z = 0 * x
    for a, b, R, h in ((-7.0, -2.75, 1.45, .075), (-9.3, -4.55, .95, .05), (-4.55, -2.35, 1.0, .05)): d = np.hypot(x - a, (y - b) / .42) - R; z = np.maximum(z, h * np.clip(np.cos(d * 7.0), 0, 1) ** 2 * np.exp(-np.maximum(d, 0) / 1.0) * sstep(.1, .5, d) * (.55 + .45 * np.sin(np.arctan2(y - b, x - a) * 2 + a)))
    return z


SCENES4 = {'dash': (dash, 19.4, 17.4, 80000, dict(ground=dash_ground, lost=((-9.0, -2.0, 2.2, .92), (2.1, -7.0, 1.2, .7), (-6.9, -7.0, 1.2, .7), (8.5, -.2, 1.0, .5), (-5.7, 5.2, 1.1, .6), (6.1, .9, .9, .5), (-3.0, -5.2, .9, .5), (6.5, -3.3, .6, .35), (3.0, 7.0, .7, .5)))),
    'people': (people, 14.4, 14.4, 54000, dict(ground=people_ground, lost=((4.9, 6.0, 1.2, .8), (-6.1, -1.5, .9, .6), (3.3, -5.0, .9, .7), (-4.5, -4.2, 1.1, .62), (-1.0, 4.6, .7, .45), (.1, -4.0, .8, .55), (5.7, -1.7, .8, .5)))),
    'pinia': (tropics, 12.4, 12.4, 74000, dict(ground=tropics_ground, lost=((.9, -3.6, .9, .5),))),
    'pond': (pond4, 24.4, 13.0, 150000, dict(voxel=.023, ground=pond_ground))}
