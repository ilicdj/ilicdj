"""Version 2 of the motifs."""
from birds2 import *
import pieces, heroes
from scenes_interests import strawberry


def ts(M):
    """The block has been set into an old bough: one corner sinks into the wall, a fork rises behind it, blossom leans on its shoulder."""
    B = Bough(M, 41, [(1.45, 1.75, 1.95, 1.9), (-3.55, 1.55, 1.7, 1.6)], (8.5, 5.7))
    C, r = B.main([(-9.0, -3.3, .10), (-7.7, -2.55, .46), (-6.2, -1.55, .52), (-4.4, -1.10, .50), (-2.6, -1.35, .46), (-.9, -1.28, .40), (.9, -.62, .34), (2.7, -.86, .34), (4.3, -.55, .30)], .82, .30, twist=.5, rough=.9, knots=3, power=.9, tip='cut')
    # the limb divides: one half climbs past the block, the other runs out low
    C2, r2 = B.main([(3.3, -.80, .32), (4.5, -.35, .34), (5.15, .75, .36), (5.0, 2.1, .30), (5.6, 3.3, .24), (6.8, 3.9, .22), (7.7, 4.75, .16)], .34, .05, root='', collar=.25, knots=1)
    C3, r3 = B.main([(3.6, -.70, .30), (5.0, -1.25, .30), (6.2, -1.15, .22), (7.2, -1.75, .12), (8.3, -1.70, .03)], .29, .035, root='', collar=.25, knots=1)
    M.as_(.8, .5)
    x = trs(1.45, 1.52, .02, rx=7, ry=-6, rz=5)
    slab(M, rrect(3.55, 3.55, .24, 10), .50, (.035, .26), .10, 4, x)
    M.fine.text('TS', 2.10, .20, chain(trs(.42, -.72, .52), x), 'segoeuib.ttf', .045)
    M.as_()
    B.fork(C, r, .20, -1, 3.0, .50, .9, -.9, .10, 3, 1); B.fork(C, r, .47, -1, 3.4, .46, .7, -1.0, .22, 4, 2); B.fork(C, r, .69, -1, 2.2, .40, .8, -.5, .02, 2, 0)
    B.fork(C, r, .12, 1, 2.3, .42, .8, -.6, .06, 2, 1); B.fork(C2, r2, .42, -1, 1.9, .62, .8, -.8, .28, 3, 1); B.fork(C2, r2, .70, 1, 1.7, .66, .8, -.5, .10, 3, 0); B.fork(C3, r3, .45, -1, 1.8, .70, .8, -.8, .05, 3, 0)
    tuft(M, C2[-2], 45, 3, 1.05, 5); tuft(M, C3[-3], -5, 2, .8, 8, True)
    # a thin shoot from behind the block bends over its upper corner
    Q = gesture((-.42, -1.0), 104, 4.7, .08, -1.25, .10, 12, .40, .74); M.tube(Q, np.linspace(.095, .035, len(Q)), seg=14, disp=lambda t, a: .012 * noise2(t * 30, a * 2, 1))
    leaf3(M, Q[-2], -8, 1.30, .34, 'curl', -.5, 31, z=.78); leaf3(M, Q[44], 118, 1.05, .28, 'fold', .4, 33, z=.52); leaf3(M, Q[30], 170, .95, .25, 'open', -.4, 35, z=.30)
    songbird(M, (C[int(.33 * len(C))][0], C[int(.33 * len(C))][1] + r[int(.33 * len(C))] * .80), 1.0, 1, 2, 1, .16)
    for t, dx, dy, R, k, f in ((.565, .0, .10, .92, 3, (16, -8)), (.605, .78, -.42, .62, 9, (28, 22)), (.075, .1, .55, .74, 6, (-10, 24))):
        q = C[int(t * len(C))]; bloom(M, (q[0] + dx, q[1] + dy, q[2] + r[int(t * len(C))] * .62), R, k, f)
    ghost(M, (-5.4, .8), 128, 2.6, 3, 4); ghost(M, (5.9, .3), -12, 2.2, 7, 3)


def pondtest(M):
    pad2(M, (-3.6, -2.3), 1.7, 30, .50, 1, .32); pad2(M, (-.6, -3.0), 1.35, 200, .48, 2, .26); pad2(M, (3.0, -2.5), 1.8, 330, .50, 5, .34, .10); pad2(M, (.6, -1.6), 1.2, 100, .5, 8, .10, .0)
    stalk(M, [(-2.6, -2.2, .12), (-2.2, -.6, .28), (-2.6, .7, .32)]); lotus2(M, (-2.6, .7), 2.0, 96, .30, 3, .55)
    stalk(M, [(3.4, -2.2, .12), (3.9, -.6, .26), (3.5, .9, .30)]); cup2(M, (3.5, .95), 1.7, 96, .28, 4)
    stalk(M, [(.4, -2.6, .1), (.8, -.6, .2), (.6, 1.4, .26)], .085, .06); bud2(M, (.6, 1.4), 84, 1.35, .24, 2)
    for i, (a, b, y) in enumerate(((-5.4, -.8, -3.45), (-1.9, 2.3, -3.85), (1.2, 5.4, -3.55), (-5.0, -3.4, -1.6), (4.2, 5.6, -1.5), (-3.2, .6, -4.3))): water(M, a, b, y, .15, .11, i)


class Still:
    """Stands in for the old tree: gives back the line, draws nothing."""

    def __init__(self, *a): pass

    def main(self, pts, r0, r1, **k):
        C = spline([(*p, .30 * r0 + .10) if len(p) == 2 else p for p in pts], 160); return C, np.linspace(r0, r1, 160)

    def grow(self, *a, **k): pass


none = lambda *a, **k: None


def borrow(fn, M, **over):
    """Run an earlier motif with some of its parts swapped."""
    old = {k: getattr(pieces, k) for k in over}; [setattr(pieces, k, v) for k, v in over.items()]
    try: fn(M)
    finally: [setattr(pieces, k, v) for k, v in old.items()]


def perch(M, C, r, u, s=1.0, d=1, tilt=0, seed=0, axis=0):
    k = int(np.argmin(np.abs(C[:, 0] - u))); songbird(M, (C[k, 0], C[k, 1] + r[k] * .80), s, d, tilt, seed, .14)


def vue(M):
    """Two folded planes. A young limb comes up behind the left arm and looks out through the notch."""
    B = Bough(M, 7, [(0, .3, 1.15, 2.4)], (5.4, 5.0))
    C, r = B.main([(-5.6, -4.3, .0), (-4.4, -3.2, .26), (-3.2, -2.3, .26), (-1.7, -1.5, .10), (-.5, .2, .05), (.1, 2.0, .22), (.0, 3.2, .34), (.75, 4.3, .30)], .40, .06, rough=.8, twist=.6)
    B.fork(C, r, .24, 1, 2.3, .6, .7, -.8, .05, 3, 1); B.fork(C, r, .16, -1, 2.2, .55, .8, -.9, .12, 3, 1); B.fork(C, r, .84, -1, 1.5, .8, .9, -.4, .22, 2, 0, size=.9)
    tuft(M, C[-2], 60, 3, 1.0, 3)
    M.as_(.75, .7); x = trs(.35, .15, .10, rx=-7, ry=8, rz=5); k = 3.1; p = lambda q: [(a * k, b * k) for a, b in q]
    inlay(M, p([(-1, .87), (-.605, .87), (0, -.175), (.605, .87), (1, .87), (0, -.87)]), lambda X, Y: .50 + .055 * np.abs(X) - .05 * Y, (.03, .20), x, 1)
    inlay(M, p([(-.625, .87), (-.235, .87), (0, .465), (.235, .87), (.625, .87), (0, -.21)]), lambda X, Y: .86 - .10 * np.abs(X) + .03 * Y, (.03, .17), x, 5); M.as_()
    leaf3(M, (2.9, -1.1, .3), 118, 1.5, .40, 'curl', .5, 11, z=.36); ghost(M, (1.3, -1.9), -34, 2.6, 4, 4)


def vscode(M):
    """A ribbon folded twice. The heavy bar stands proud; the loose ends slip back into the plaster."""
    M.as_(.75, .9); x = trs(.1, .1, .05, rx=3, ry=-9, rz=-3); k = .052; f = lambda P: [((a - 50) * k, (50 - b) * k) for a, b in P]
    inlay(M, f([(71, 1), (75, 4), (75, 27.5), (12.4, 75.2), (8.2, 75.4), (1.4, 69.2), (1.2, 64.2)]), lambda X, Y: .30 + .055 * X, (.04, .18), x, 2)
    inlay(M, f([(1.2, 35.8), (1.4, 30.8), (8.2, 24.6), (12.4, 24.8), (75, 72.5), (75, 96), (71, 99)]), lambda X, Y: .46 + .02 * X - .02 * Y, (.04, .20), x, 6)
    inlay(M, f([(70.5, .8), (75.5, 1.1), (96, 11), (99.5, 17), (99.5, 83), (96, 89), (75.5, 98.9), (70.5, 99.2), (75, 94), (75, 6)]), lambda X, Y: .66 + .10 * (X - 1.8) + .02 * Y, (.05, .26), x, 9); M.as_()
    B = Bough(M, 19, [(.3, .1, 2.4, 2.3)], (4.8, 4.6)); C, r = B.main([(4.9, -3.9, .0), (3.6, -3.3, .24), (1.9, -3.25, .28), (.2, -2.75, .24), (-1.6, -2.85, .20), (-3.4, -2.2, .10), (-4.4, -1.1, .02)], .34, .045, rough=.8)
    B.fork(C, r, .30, 1, 2.0, .6, .8, -.7, .04, 3, 1); B.fork(C, r, .66, -1, 1.8, .7, 1.0, -.8, .20, 3, 0); B.fork(C, r, .16, -1, 2.4, .6, 1.1, -.9, .25, 3, 0); tuft(M, C[-3], 130, 3, .9, 4, True)


def git(M):
    B = Bough(M, 13, [(.1, .1, 2.75, 2.6), (4.3, -1.7, 1.7, 1.5)], (8.2, 6.2))
    C, r = B.main([(8.8, -5.3, .0), (7.3, -4.5, .46), (5.4, -3.75, .52), (3.3, -3.55, .46), (1.2, -2.95, .36), (-.9, -3.05, .34), (-2.7, -2.35, .40)], .80, .44, rough=.9, twist=-.5, knots=3, tip='cut')
    C2, r2 = B.main([(-2.2, -2.62, .38), (-3.5, -1.75, .42), (-4.1, -.3, .42), (-4.0, 1.4, .36), (-4.9, 2.9, .30), (-4.6, 4.4, .24), (-3.4, 5.3, .16)], .44, .05, root='', collar=.25, knots=2)
    C3, r3 = B.main([(-2.3, -2.62, .34), (-3.8, -2.75, .30), (-5.2, -2.1, .24), (-6.7, -2.45, .10), (-7.9, -2.0, .0)], .32, .035, root='', collar=.25, knots=1)
    for t, sd, L, z, n, sb in ((.18, 1, 2.8, .05, 3, 1), (.40, 1, 3.0, .26, 4, 2), (.66, 1, 1.9, .03, 2, 0)): B.fork(C, r, t, sd, L, .45, .8, -.9, z, n, sb)
    for t, sd, L, z, n, sb in ((.34, 1, 2.3, .24, 3, 1), (.52, -1, 1.9, .34, 3, 0), (.76, 1, 1.8, .04, 3, 0)): B.fork(C2, r2, t, sd, L, .62, .8, -.7, z, n, sb)
    B.fork(C3, r3, .45, 1, 1.8, .7, .8, -.8, .05, 3, 0); tuft(M, C2[-2], 15, 4, 1.1, 9); tuft(M, C3[-3], 175, 2, .9, 6, True)
    M.as_(.75, .7); D = trs(.1, -.05, .02, rx=-6, ry=7, rz=3); n1, n2, n3 = (-.02, 1.06), (-.02, -1.24), (1.06, .02); q = rrect(3.65, 3.65, .34, 9); a = pi / 4
    seg = lambda X, Y, p, q: np.hypot(X - p[0] - (t := np.clip(((X - p[0]) * (q[0] - p[0]) + (Y - p[1]) * (q[1] - p[1])) / ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2), 0, 1)) * (q[0] - p[0]), Y - p[1] - t * (q[1] - p[1]))

    def cut(X, Y):
        w = .15 + .035 * noise2(X * 1.3, Y * 1.3, 1)
        g = np.minimum.reduce([np.hypot(X - a_, Y - b_) - .35 for a_, b_ in (n1, n2, n3)] + [seg(X, Y, (-1.0, 2.05), n1) - w, seg(X, Y, n1, n2) - w, seg(X, Y, n1, n3) - w])
        return (.27 + .05 * noise2(X, Y, 1)) * sstep(.05, -.09, g) - .035 * np.exp(-((g - .10) / .06) ** 2)
    inlay(M, [(x_ * math.cos(a) - y_ * math.sin(a), x_ * math.sin(a) + y_ * math.cos(a)) for x_, y_ in q], lambda X, Y: .62 + .05 * X - .04 * Y, (.05, .28), D, 3, cut=cut); M.as_()
    perch(M, C, r, 4.3, .98, -1, -2, 5); leaf3(M, (-2.3, -.9, .4), 62, 1.7, .44, 'curl', -.6, 21, z=.52); ghost(M, (-4.3, .2), 172, 2.6, 5, 4)


def companion(M):
    B = Bough(M, 5, [(-1.4, 1.35, 4.0, 2.75)], (8.4, 6.2))
    C, r = B.main([(8.9, 3.4, .0), (7.5, 2.3, .52), (6.2, .8, .56), (4.7, -.45, .50), (2.9, -1.45, .40), (.8, -1.62, .30), (-1.6, -1.62, .30), (-3.4, -2.3, .34)], .98, .46, rough=.9, twist=.5, knots=4, tip='cut')
    C2, r2 = B.main([(-2.9, -2.10, .32), (-4.4, -3.1, .36), (-5.9, -3.2, .34), (-7.0, -2.2, .26), (-7.3, -.8, .18), (-8.0, .2, .08)], .42, .045, root='', collar=.25, knots=2)
    C3, r3 = B.main([(5.0, -.35, .46), (5.7, -1.7, .44), (5.2, -3.2, .36), (3.8, -4.1, .28), (2.1, -4.0, .20), (.9, -4.7, .06)], .50, .045, root='', collar=.3, knots=2)
    for t, sd, L, z, n, sb in ((.20, -1, 2.0, .05, 2, 0), (.50, 1, 2.6, .24, 3, 1), (.72, 1, 2.6, .05, 3, 1)): B.fork(C, r, t, sd, L, .42, .8, -.8, z, n, sb)
    for t, sd, L, z, n, sb in ((.30, 1, 2.2, .20, 3, 1), (.55, -1, 1.9, .34, 3, 0), (.74, 1, 1.6, .05, 2, 0)): B.fork(C2, r2, t, sd, L, .62, .8, -.8, z, n, sb)
    for t, sd, L, z, n, sb in ((.34, 1, 1.9, .08, 3, 0), (.55, -1, 2.0, .30, 3, 1)): B.fork(C3, r3, t, sd, L, .6, .8, -.8, z, n, sb)
    tuft(M, C2[-2], 120, 3, 1.05, 3); tuft(M, C3[-3], 205, 2, .9, 4, True); M.as_(.55, .3); borrow(pieces.companion, M, Tree=Still, leaf2=lambda M, p, a, L=1, w=.3, b=.3, l=.3, *q, xf=None, **k: old_leaf(M, p, a, L, w, b, l, xf)); M.as_()


def old_leaf(M, p, a, L, w, b, l, xf):
    leaf2(M, p, a, L, w, b, l, veins=4, fold=.42, vein=.05, xf=xf, res=(44, 21), thick=.12, seed=int(abs(a)), shape=.82)


def pinia(M):
    """The same sleepy face; a crown whose leaves crowd, fold and shade one another."""
    M.as_(.9, 1.2); borrow(pieces.pinia, M, leaf2=none); M.as_(.7, .4)
    for i, (an, L, w, kd, b, z) in enumerate(((158, 1.7, .46, 'curl', .75, .05), (28, 1.8, .46, 'turn', -.7, .05), (134, 2.5, .56, 'open', .45, .16), (54, 2.35, .54, 'fold', -.5, .14), (103, 3.0, .60, 'open', .10, .24), (76, 2.8, .54, 'curl', -.25, .30), (118, 1.8, .50, 'fold', .3, .52), (66, 1.6, .46, 'open', -.4, .56), (92, 2.0, .54, 'curl', .08, .66))):
        leaf3(M, (.12 + .42 * math.cos(math.radians(an)), 1.02 + .06 * (i % 3)), an - 6, L, w, kd, b, i + 3, z=z)
    M.as_(); leaf3(M, (-1.5, -2.6), 205, 2.1, .55, 'open', -.4, 41, True); leaf3(M, (1.5, -2.7), -28, 2.3, .58, 'open', .5, 43, True); leaf3(M, (.9, -3.0), -62, 1.5, .42, 'curl', .5, 45, z=.05); ghost(M, (-2.2, .4), 150, 2.0, 3, 3)


def hung(M, C, r, e, sag=0.0, seed=0):
    """A cord from a point on the thing to the limb above, with a turn round the wood."""
    k = int(np.argmin(np.abs(C[:, 0] - e[0]))); q, R = C[k], r[k]
    P = spline([(e[0], e[1], e[2]), (e[0] + sag, (e[1] + q[1] - R) / 2, .5 * (e[2] + q[2] + R) + .05), (q[0], q[1] - R * .95, q[2] + R * .55), (q[0] + .04, q[1] + .1 * R, q[2] + R * .95), (q[0] + .08, q[1] + R * .92, q[2] + R * .15)], 90)
    M.tube(P, .066, seg=12, disp=lambda t, a: .018 * np.sin(t * 150 + 2 * a)); M.ball((e[0], e[1] - .03, e[2]), (.13, .15, .11), None, lambda D: .1 * noise(D, 4), 18)


def table(M):
    B = Bough(M, 77, [(0, .0, 4.9, 3.7), (1.2, 6.8, 1.7, 1.4)], (8.9, 8.4))
    C, r = B.main([(-9.2, 2.6, .0), (-8.0, 3.9, .48), (-6.4, 4.9, .52), (-4.4, 4.75, .48), (-2.3, 5.25, .42), (-.2, 5.05, .40), (1.9, 5.45, .38), (3.9, 5.15, .34)], .84, .36, rough=.9, twist=.55, knots=3, tip='cut')
    C2, r2 = B.main([(3.4, 5.25, .36), (4.9, 5.6, .36), (6.2, 6.6, .30), (7.6, 6.7, .22), (8.6, 7.7, .10)], .34, .04, root='', collar=.25, knots=1)
    C3, r3 = B.main([(3.5, 5.15, .32), (5.0, 4.7, .34), (6.0, 3.4, .30), (5.85, 1.9, .24), (6.6, .5, .14), (6.4, -.9, .03)], .30, .035, root='', collar=.25, knots=1)
    for t, sd, L, z, n, sb in ((.13, -1, 2.4, .05, 3, 1), (.24, 1, 2.7, .24, 3, 1), (.44, 1, 2.0, .04, 3, 0)): B.fork(C, r, t, sd, L, .45, .8, -.8, z, n, sb)
    B.fork(C2, r2, .45, -1, 1.7, .7, .8, -.8, .20, 3, 0); B.fork(C3, r3, .30, 1, 2.0, .7, .8, -.7, .25, 3, 1); B.fork(C3, r3, .62, 1, 1.7, .8, .8, -.7, .04, 3, 0); tuft(M, C2[-2], 40, 3, 1.0, 3); tuft(M, C3[-3], -80, 2, .9, 6, True)
    M.as_(.5, .9); pieces.table(M); M.as_(); x = trs(0, 0, .22, rx=1.2, ry=1.8, rz=3)
    for sx in (-3.7, 3.45): hung(M, C, r, x(np.array([[sx, 2.92, .34]]))[0], .03, 1)
    perch(M, C, r, 1.0, .96, -1, 2, 9); leaf3(M, (-4.5, -2.0, .2), 38, 1.8, .46, 'curl', -.5, 17, z=.42); leaf3(M, (-4.6, -2.3, .1), 78, 1.4, .36, 'open', .4, 19, z=.22); leaf3(M, (-4.4, -2.5), 200, 1.5, .4, 'open', .4, 23, True); ghost(M, (3.6, -3.0), -30, 2.4, 9, 4)


def form(M):
    M.as_(.5, 1.1); pieces.form(M); M.as_(); B = Bough(M, 31, [(0, 0, 2.7, 3.3)], (4.6, 5.0))
    C, r = B.main([(-4.7, -4.4, .0), (-3.6, -3.9, .24), (-2.0, -4.1, .28), (-.2, -3.65, .28), (1.5, -3.8, .24), (2.9, -3.0, .24), (3.3, -1.4, .24), (3.1, .4, .20), (3.7, 1.9, .10), (3.5, 3.1, .02)], .36, .04, rough=.8)
    B.fork(C, r, .20, -1, 1.8, .6, .8, -.7, .05, 3, 0); B.fork(C, r, .48, -1, 1.7, .6, .9, -.6, .22, 3, 0); B.fork(C, r, .72, -1, 1.4, .8, .8, -.7, .05, 2, 0); leaf3(M, (2.95, -2.6, .3), 142, 1.45, .38, 'curl', -.5, 7, z=.62); leaf3(M, (3.1, -.6, .3), 128, 1.0, .28, 'fold', .5, 9, z=.52); tuft(M, C[-3], 95, 2, .9, 5, True)


def icons(M):
    """The strokes stand in one long, shallow tendril that wanders from sign to sign."""
    M.as_(.25, .10); pieces.icons(M); M.as_(.6, .5)
    C = spline([(-3.6, 7.9, -.02), (-3.9, 6.6, .07), (-4.3, 4.6, .05), (-2.7, 3.2, .09), (-.6, 3.5, .08), (1.0, 4.6, .06), (1.8, 4.3, .09), (2.2, 2.6, .04), (1.5, .9, .09), (1.3, -.6, .07), (-.4, -1.3, .10), (-2.2, -.9, .06), (-3.0, -2.2, .09), (-3.7, -4.2, .06), (-2.2, -5.7, .10), (.2, -5.6, .08), (1.6, -4.3, .05), (2.6, -4.2, .02)], 420)
    s = np.linspace(0, 1, 420); M.tube(C, .085 * (1 + .35 * noise2(s * 14, 0 * s, 1)) * np.clip((1 - s) / .1, .15, 1) * np.clip(s / .05, .3, 1), seg=16, flat=.85, disp=lambda t, a: .02 * np.sin(2 * a + 60 * t)); M.as_()
    for i, (k, o, L, kd, pr) in enumerate(((40, 50, 1.2, 'open', True), (75, -60, 1.0, 'fold', False), (118, 55, 1.15, 'curl', False), (150, -48, .9, 'open', True), (188, 58, 1.0, 'turn', False), (232, -55, 1.1, 'open', True), (262, 50, 1.2, 'curl', False), (300, 62, 1.0, 'open', True), (335, -52, 1.2, 'fold', False), (372, 48, 1.0, 'open', True), (410, 5, 1.0, 'open', True))):
        T = C[k + 3] - C[k - 3]; leaf3(M, C[k], math.degrees(math.atan2(T[1], T[0])) + o, L, L * .27, kd, .3 * np.sign(o), i + 60, pr, z=None if pr else .14)


def pond(M):
    borrow(pieces.pond, M, lotus=lambda M, c, R, an, z, sd, op: lotus2(M, c, R * 1.12, an, z, sd, .55 if op == 1 else .25), lotus_bud=lambda M, p, an, L: bud2(M, p, an, L * 1.1, .26, int(an)), cup_leaf=lambda M, p, R, an, z, sd: cup2(M, p, R * 1.1, an, z, sd),
           pad=lambda M, c, R, an, sq, t, z, cu, sd: pad2(M, c, R * 1.08, an, .50, sd, .10 + 1.8 * cu, z * .6), ripples=none, stem=lambda M, p, a, b: stalk(M, p, a, b, int(abs(p[0][0]) * 7)))
    leaf3(M, (-1.8, -2.3), 128, 1.7, .4, 'open', .5, 3, True); leaf3(M, (-1.6, -2.4), 70, 1.5, .34, 'open', -.4, 5, True); ghost(M, (-9.6, -1.6), 110, 2.4, 6, 4)


def lilies(M):
    borrow(pieces.lilies, M, lotus=lambda M, c, R, an, z, sd: lotus2(M, c, R * 1.2, an, z, sd + 4, .75), lotus_bud=lambda M, p, an, L: bud2(M, p, an, L * 1.1, .26, 4), pad=lambda M, c, R, an, sq, t, z, cu, sd: pad2(M, c, R * 1.08, an, .50, sd + 11, .10 + 1.8 * cu, z * .6), ripples=none,
           stem=lambda M, p, a, b: stalk(M, p, a, b, 3))
    for k, (a, b, y) in enumerate(((-5.0, -1.2, -2.75), (-.8, 3.4, -2.95), (2.2, 5.0, -2.05), (-5.2, -3.6, -1.1))): water(M, a, b, y, .16, .11, k + 20)


def guitar(M):
    M.as_(.30, .8); heroes.guitar(M); M.as_(); B = Bough(M, 53, [(-2.9, -1.7, 2.8, 2.6)], (7.6, 5.2))
    ghost(M, (1.0, -1.0), 12, 2.6, 5, 4); ghost(M, (-3.6, 1.6), 128, 2.3, 8, 4)


def tennis(M):
    M.as_(.35, .8); heroes.tennis(M); M.as_()


def tall(M, x, broken=False, seed=0):
    """A drinking glass: straight walls, thin lip, thick cut foot. A strawberry plant climbs it from the base, in leaf, in flower and in fruit."""
    H_, nA = 5.0, 420; A = np.linspace(0, 2 * pi, nA, endpoint=False); r0, r1 = 1.12, 1.28; n1 = 190
    R = lambda y: r0 + (r1 - r0) * np.asarray(y, float) / H_
    prof = np.vstack([[(0, 0), (.95, 0), (1.06, .03)], np.c_[R(np.linspace(.08, H_, n1)), np.linspace(.08, H_, n1)], [(r1 - .015, H_ + .045), (r1 - .055, H_ + .055), (r1 - .10, H_ + .02)], np.c_[R(np.linspace(H_ - .1, 1.05, 70)) - .125, np.linspace(H_ - .1, 1.05, 70)], [(.55, .90), (0, .86)]])
    ix = np.arange(len(prof))[:, None]; chip = np.zeros(nA)
    if broken: chip = np.interp(A, [.62, .74, .92, 1.02, 1.20, 1.31, 1.46, 1.60, 1.78, 1.96, 2.06, 2.26, 2.44], [0, .46, .40, 1.05, .92, 1.75, 2.12, 1.62, 1.46, .72, .80, .26, 0], 0, 0) + .03 * noise2(A * 14, 0 * A, 1) * ((A > .62) & (A < 2.44))
    cr = [np.array(c) for c in ([(1.46, 3.0), (1.40, 2.65), (1.52, 2.2), (1.38, 1.75), (1.47, 1.35)], [(1.40, 2.65), (1.12, 2.42), (1.04, 2.0), (.80, 1.82)], [(1.52, 2.2), (1.80, 2.05), (1.92, 1.66), (2.2, 1.5)], [(1.92, 4.3), (2.12, 3.75), (2.02, 3.3), (2.3, 2.9)], [(.94, 3.95), (.78, 3.5), (.86, 3.1)])] if broken else []

    def fn(P, a, t):
        P = P.copy(); y0 = P[..., 1].copy(); aa = np.broadcast_to(a, y0.shape); out = (ix > 2) & (ix < 3 + n1); k = 0 * y0
        f = (aa * 11 / (2 * pi) + .06 * np.sin(3 * aa)) % 1; top = 1.02 + .10 * np.cos(2 * pi * (f - .5)) + .05 * noise2(aa * 2, 0 * aa, 1)
        k = k - out * .052 * (1 - np.abs(2 * f - 1) ** 2.4) * sstep(top, top - .22, y0) * sstep(.05, .22, y0)             # long thumb-cuts in the thick foot
        k = k + out * (.030 * np.exp(-((y0 - 1.22) / .05) ** 2) + .018 * np.exp(-((y0 - H_ + .10) / .06) ** 2)) + out * .014 * noise2(aa * 2, y0 * .8, 1)
        for c in cr: k = k - out * .085 * np.exp(-(poly_dist(aa * 1.22, y0, c * [1.22, 1], False) / .025) ** 2)
        P[..., 1] = np.where(y0 > 1.3, np.minimum(y0, H_ + .055 - chip[None]), y0); q = np.hypot(P[..., 0], P[..., 2]) + 1e-9
        for i in (0, 2): P[..., i] *= 1 + k / q
        return P
    M.as_(.12, .5); M.lathe(prof, x, nA, fn)
    on = lambda u, y, l=0.0: ((float(R(y)) + l) * math.sin(u), y, (float(R(y)) + l) * math.cos(u))
    turn = lambda u, y, l=0.0: chain(trs(ry=math.degrees(u)), trs(*on(u, y, l)), x)
    run = [(-.75, 1.30), (-.62, 1.95), (-.20, 2.45), (-.02, 3.05), (.42, 3.45), (.52, 4.0)] if not broken else [(.72, 1.30), (.55, 1.7), (.80, 2.15), (.62, 2.6), (-.55, 1.6)][:4]
    M.tube(spline([on(u, y, .02) for u, y in run], 90), np.linspace(.060, .030, 90), x, 10)
    fruit = ((-.78, 2.55, .33, 8), (.34, 2.45, .37, -6), (-.42, 3.62, .29, 10), (.80, 3.10, .25, -14)) if not broken else ((.98, 1.95, .27, -8), (-.62, 2.55, .34, 7), (-.85, 1.75, .24, 12))
    for i, (u, y, s, rz) in enumerate(fruit):
        k = min(run, key=lambda q: (q[0] - u) ** 2 + .3 * (q[1] - y - .5) ** 2); M.tube(spline([on(*k, .02), on((k[0] + u) / 2, max(k[1], y) + .28, .06), on(u, y + s * .9, .05)], 24), .026, x, 8)
        strawberry(M, (0, 0, 0), s, -90 + rz, i, turn(u, y, .02), .62, False)
    for i, (u, y, an) in enumerate(((-.70, 2.0, 150), (.02, 3.05, 25), (.48, 3.9, 80)) if not broken else ((.60, 2.6, 110), (.66, 1.95, 200))):
        for o in (0, 62, -62): leaf2(M, (0, 0, .02), an + o, .50 if o == 0 else .42, .16, -.3 * np.sign(o), .07, 6, 3, .34, .05, xf=turn(u, y), res=(34, 17), thick=.075, seed=i + int(o) + 70)
    for u, y in (((.16, 3.95), (-.12, 1.75)) if not broken else ((-.28, 1.95),)):
        for o in range(5): petal2(M, (0, 0), 72 * o + 11 * u, .21, .10, .12, .3, .2, 0, o, .03, turn(u, y), .045)
        M.fine.ball((0, 0, .07), (.06, .06, .04), turn(u, y), n=10)
    M.as_()


def glasses(M):
    """Two that were bought together. One leans towards the other; the other has already gone."""
    tall(M, chain(trs(0, -2.5, 0), trs(-1.85, .35, .60, rx=17, rz=4, s=1.12, zs=.36))); tall(M, chain(trs(0, -2.5, 0), trs(1.75, -.05, .60, rx=17, rz=-9, s=1.12, zs=.36)), True)
    for i, (px, py, s, rz, tl) in enumerate(((3.75, -2.55, .60, 12, 14), (4.55, -1.75, .40, 75, 20), (3.35, -1.60, .27, 150, 9), (4.75, -2.85, .30, 200, 16), (5.35, -2.25, .20, 40, 8), (4.05, -3.45, .24, 280, 10), (5.55, -3.2, .12, 100, 5), (3.0, -3.35, .15, 20, 5))):
        rng = np.random.default_rng(i + 3); m = 3 + i % 3; th = np.sort(rng.uniform(0, 2 * pi / m * .55, m) + np.arange(m) * 2 * pi / m); q = np.c_[np.cos(th) * rng.uniform(.45, .75, m), np.sin(th) * rng.uniform(.6, 1.15, m)]; M.facet = .1
        M.plate([q * s], .12, .022, trs(px, py, .10, rx=-tl, ry=tl * .7, rz=rz)); M.facet = 1


def door(M):
    B = Bough(M, 63, [(-.6, -2.5, 3.0, 2.2), (-1.0, 2.6, 2.7, 1.7)], (8.5, 6.6))
    C, r = B.main([(9.0, 4.2, .0), (7.6, 3.1, .50), (6.0, 1.75, .54), (4.2, 1.35, .48), (2.2, .72, .42), (.2, .88, .38), (-1.9, .55, .36), (-3.7, .85, .32)], .86, .36, rough=.9, twist=-.5, knots=3, tip='cut')
    C2, r2 = B.main([(-3.2, .78, .34), (-4.7, 1.35, .34), (-5.6, 2.6, .30), (-6.9, 3.1, .22), (-7.5, 4.4, .10)], .34, .04, root='', collar=.25, knots=1); C3, r3 = B.main([(-3.3, .74, .30), (-4.7, .2, .30), (-6.0, -.6, .24), (-7.0, -.4, .14), (-8.1, -1.1, .02)], .30, .035, root='', collar=.25, knots=1)
    for t, sd, L, z, n, sb in ((.16, 1, 2.8, .20, 3, 1), (.26, -1, 2.8, .26, 4, 1), (.40, 1, 2.0, .05, 3, 0)): B.fork(C, r, t, sd, L, .45, .8, -.8, z, n, sb)
    B.fork(C2, r2, .40, 1, 1.9, .7, .8, -.8, .24, 3, 0); B.fork(C2, r2, .62, -1, 1.7, .7, .8, -.6, .05, 3, 0); B.fork(C3, r3, .42, 1, 2.0, .7, .8, -.8, .22, 3, 1); tuft(M, C2[-2], 95, 3, 1.0, 5); tuft(M, C3[-3], 200, 2, .9, 7, True)
    x = trs(-.6, -2.5, .24, rx=-3, ry=3, rz=-3); M.as_(.7, .9); block(M, rrect(5.1, 3.4, .42, 10), .30, (.05, .24), .02, 9, x, .5); M.as_()
    M.fine.text('707', 2.15, .24, chain(trs(0, .40, .29), x), 'palab.ttf', .05, spacing=1.05); M.fine.text('ナナ', .92, .15, chain(trs(0, -.98, .29), x), 'YuGothB.ttc', .02, spacing=1.25)
    for sx in (-2.1, 2.1): hung(M, C, r, x(np.array([[sx, 1.42, .34]]))[0], .03)
    perch(M, C, r, -2.15, .92, 1, 3, 2); perch(M, C, r, .38, .86, -1, -2, 3); leaf3(M, (1.9, -4.0, .2), 132, 1.5, .4, 'curl', .5, 8, z=.40); leaf3(M, (2.0, -4.1), -20, 1.6, .4, 'open', -.4, 10, True)


block = slab


def hat(M):
    B = Bough(M, 23, [(-.5, -1.7, 4.2, 3.0), (4.0, 4.9, 1.7, 1.4)], (8.4, 6.4))
    C, r = B.main([(-8.9, .6, .0), (-7.8, 1.9, .50), (-6.2, 2.75, .54), (-4.2, 2.75, .50), (-2.1, 3.25, .44), (.2, 3.05, .42), (2.3, 3.5, .40), (4.2, 3.3, .34)], .88, .38, rough=.9, twist=.5, knots=4, tip='cut')
    C2, r2 = B.main([(3.7, 3.38, .36), (5.3, 3.8, .36), (6.3, 4.9, .30), (7.7, 5.1, .20), (8.3, 6.0, .08)], .35, .04, root='', collar=.25, knots=1); C3, r3 = B.main([(3.8, 3.25, .32), (5.3, 2.7, .34), (6.4, 1.4, .28), (6.3, -.1, .18), (7.2, -1.2, .04)], .30, .035, root='', collar=.25, knots=1)
    for t, sd, L, z, n, sb in ((.12, -1, 2.2, .05, 2, 0), (.22, 1, 2.6, .24, 3, 1), (.42, 1, 2.0, .04, 3, 0)): B.fork(C, r, t, sd, L, .45, .8, -.8, z, n, sb)
    B.fork(C2, r2, .45, -1, 1.7, .7, .8, -.8, .20, 3, 0); B.fork(C3, r3, .35, 1, 1.9, .7, .8, -.8, .24, 3, 1); tuft(M, C2[-2], 45, 3, 1.0, 3); tuft(M, C3[-3], -50, 2, .9, 6, True)
    M.as_(.10, .3); x = trs(-.5, -1.95, .10, rz=-9); RX, RY = 3.75, 3.05

    def straw(X, Y):
        """Braid coiled from the crown outwards, sewn a little unevenly; strands lean one way in one round and the other in the next."""
        a = np.arctan2(Y / RY, X / RX); q = np.hypot(X / RX, Y / RY); wob = 1 + .018 * np.sin(3 * a + 1) + .012 * np.sin(7 * a) + .010 * noise2(np.cos(a) * 4, np.sin(a) * 4, 1); q = q / wob; R = q * 3.4
        lift = .34 + .26 * sstep(.45, 1, q) * (.5 + .5 * np.sin(2 * a + .9)) + .10 * np.sin(3 * a + 2) * sstep(.5, 1, q) - .10 * sstep(.38, .60, q) * sstep(.85, .6, q)         # brim waves
        cx, cy = X - .05, Y - .42; b = np.arctan2(cy / 1.32, cx / 1.52); p = np.hypot(cx / 1.52, cy / 1.32)
        crown = .98 * np.clip(1 - np.clip(p, 0, 1) ** 3.2, 0, 1) ** .55; dent = .34 * np.exp(-(cx / .30) ** 2 - ((cy - .28) / .85) ** 2) + .15 * (np.exp(-((cx - .62) / .28) ** 2 - ((cy + .30) / .42) ** 2) + np.exp(-((cx + .60) / .28) ** 2 - ((cy + .34) / .42) ** 2))
        on = sstep(1.02, .97, p); base = lift + on * np.maximum(crown - dent, 0)
        d = np.where(p < 1, p * 1.45, R + .3); an = np.where(p < 1, b, a); row = d / .235 + an / (2 * pi) + .10 * noise2(an * 2, d, 1); n = np.floor(row); f = row - n
        m = np.maximum(np.round((n + 1.5) * 7), 9); s_ = an * m / (2 * pi) * 1.0 + (f - .5) * np.where(n % 2 == 0, .9, -.9) + .07 * np.sin(5 * n); st = np.abs(np.sin(pi * s_)) ** .55
        braid = np.sin(pi * np.clip(f, 0, 1)) ** .55 * (.62 + .38 * st) * (1 + .25 * noise2(an * 3, n * 1.7, 1))
        seam = sstep(.88, .96, p) * sstep(1.10, 1.02, p)                                                                      # the cloth cord round the crown
        z = base + .085 * braid * (1 - seam) + seam * (.10 + .10 * np.sqrt(np.clip(1 - ((p - .99) / .085) ** 2, 0, 1)) + .022 * np.sin(b * 46 + 9 * p))
        z = z - .22 * (1 - np.sqrt(np.clip(1 - np.clip((q - .955) / .05, 0, 1) ** 2, 0, 1)))
        fray = .012 * np.maximum(noise2(an * 40, 0 * an, 1), 0); return np.where(q < 1 + fray, z, -.3)
    M.patch(-4.1, 4.1, -3.4, 3.4, straw, .018, -.05, x)
    k = int(np.argmin(np.abs(C[:, 0] + .45))); q = C[k]; R_ = r[k]                                                         # cord tied through two eyelets, over the limb
    for sg in (-1, 1):
        e = x(np.array([[sg * 2.15, 1.72, .62]]))[0]; T_ = spline([(e[0] - sg * .02, e[1] - .16, .42), (e[0], e[1], e[2] + .06), ((e[0] + q[0]) / 2 + sg * .22, (e[1] + q[1] - R_) / 2 - .10, .80), (q[0] + sg * .10, q[1] - .7 * R_, q[2] + R_ * .92), (q[0] - sg * .02, q[1] + .1 * R_, q[2] + R_ * 1.02), (q[0] - sg * .06, q[1] + .95 * R_, q[2] + .2 * R_)], 110)
        M.tube(T_, .070, seg=12, disp=lambda t, a: .018 * np.sin(t * 170 + 2 * a)); M.ball((e[0], e[1] - .05, e[2]), (.15, .15, .10), n=16)
    M.as_(); perch(M, C, r, 3.35, .94, -1, 2, 7)


def swallows(M):
    """Three in flight: wings built feather by feather, each caught at another beat."""
    for i, (px, py, s, rz, lift) in enumerate(((-2.0, .6, 1.25, 22, .0), (1.0, -1.45, .88, 40, .28), (3.05, 1.45, .62, 12, -.2))):
        g = trs(px, py, .22, rz=rz, s=s); M.as_(.3, .6)
        C = spline([(0, 1.00, .09), (0, .86, .165), (0, .66, .185), (0, .32, .245), (0, -.10, .22), (0, -.45, .13), (0, -.62, .06)], 70); M.tube(np.c_[C[:, :2], 0 * C[:, 0] + .20], C[:, 2] * .92, g, 40, lambda t, a: .016 * (1 - (t * 13 + .3 * np.sin(5 * a)) % 1) + .006 * noise2(t * 30, a * 5, 1))
        M.tube(np.array([[0, .96, .24], [0, 1.06, .22], [0, 1.15, .17]]), np.array([.055, .035, .008]), g, 10)
        for d in (-1, 1):
            up = lift + .10 * d; sh, el = np.array([.14, .42]), np.array([.80, .72 + up])
            for k in range(11):                                                      # primaries fan from the wrist, secondaries from the arm
                f = k / 10; b = sh + (el - sh) * min(1, f * 1.9); a = -88 + 74 * f ** 1.15 + 40 * up * f; L = .62 + 1.02 * f ** 1.6 - (.10 if k == 10 else 0); t = np.linspace(0, 1, 34); v = np.linspace(-1, 1, 9)[None]; an = np.radians(a) + (.16 - .30 * t)
                x_, y_ = b[0] + np.r_[0, np.cumsum(np.cos(an[:-1]))] * L / 33, b[1] + np.r_[0, np.cumsum(np.sin(an[:-1]))] * L / 33; w = (.105 - .035 * f) * np.clip((1 - t) / .22, .05, 1) ** .55 * (.6 + .4 * np.clip(t / .3, 0, 1))
                X, Y = x_[:, None] - np.sin(an)[:, None] * w[:, None] * v, y_[:, None] + np.cos(an)[:, None] * w[:, None] * v; M.crisp.shell(np.stack([d * X, Y, .10 + .018 * k + .05 * v - .05 * t[:, None] + .03 * np.exp(-(v / .2) ** 2)], -1), .05, g)
            for k in range(7):
                f = k / 6; b = sh + (el - sh) * f; an = math.radians(-80 + 50 * f + 40 * up * f); t, v = np.linspace(0, 1, 16)[:, None], np.linspace(-1, 1, 9)[None]; w = .115 * np.clip((1 - t) / .4, .05, 1) ** .5; L = .36; X, Y = b[0] + np.cos(an) * L * t - np.sin(an) * w * v, b[1] + .05 + np.sin(an) * L * t + np.cos(an) * w * v
                M.crisp.shell(np.stack([d * X, Y, .30 + 0 * X + .012 * k - .06 * t], -1), .08, g)
            M.tube(spline([(d * .08, .44, .18), (d * .45, .66 + .5 * up, .28), (d * .84, .76 + up, .27), (d * 1.05, .70 + up, .20)], 40), np.linspace(.13, .05, 40), g, 16)
            q = spline([(d * .05, -.45, .10), (d * .13, -.95, .11), (d * .36, -1.65, .06)], 40); t = np.linspace(0, 1, 40); M.crisp.shell(np.stack([q[:, None, 0] + (.085 * (1 - t) ** .6 + .008)[:, None] * np.linspace(-1, 1, 9), q[:, None, 1] * np.ones(9), q[:, None, 2] + .03 * np.linspace(-1, 1, 9) * d], -1), .07, g)
    M.as_()


SCENES = {
    'ts': (ts, 17.6, 12.0, 60000), 'vue': (vue, 11.6, 10.6, 42000), 'vscode': (vscode, 10.4, 9.8, 38000), 'git': (git, 17.6, 13.4, 72000), 'companion': (companion, 17.8, 13.4, 80000), 'pinia': (pinia, 9.6, 10.4, 45000),
    'table': (table, 18.4, 17.6, 62000), 'form': (form, 10.0, 10.8, 34000), 'icons': (icons, 13.0, 17.4, 50000), 'pond': (pond, 24.6, 13.4, 100000), 'lilies': (lilies, 11.6, 7.6, 38000), 'guitar': (guitar, 15.6, 11.0, 42000, dict(paddle=.25)),
    'glasses': (glasses, 12.6, 9.4, 70000, dict(paddle=.3, voxel=.017)), 'door': (door, 17.8, 13.8, 74000), 'hat': (hat, 17.8, 13.8, 86000, dict(voxel=.019)), 'tennis': (tennis, 14.0, 11.0, 34000, dict(paddle=.25)), 'swallows': (swallows, 9.6, 6.8, 22000, dict(voxel=.017, crisp=.8))}
