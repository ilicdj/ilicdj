"""A squirrel on the rising part of the bough, where a bird was taking off. Built from distances like the frogs, see Body in frogs7.py.
x to the right (where it looks), y up, z towards the viewer. It is about 2.2 units tall with its tail; the wood under it rises by `RISE`."""
import math
import numpy as np
from frogs7 import Body, curve, step

RISE = .48


def tail(B, P, r, k):
    """A brush: broad locks lie on each other like shingles and point to its tip. They also break the outline. The middle line lies almost flat, so place and side are worked out once, seen from the front."""
    P, r = np.asarray(P, float), np.asarray(r, float); R = r.max() * 1.5 + .06; w, x, y, z = B.box(P.min(0) - R, P.max(0) + R); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; best = np.full((x.shape[0], y.shape[1], 1), 9.); S, V, Rr, Z = (np.zeros_like(best) for _ in range(4))
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
        v = b - a; t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / (v[0] ** 2 + v[1] ** 2), 0, 1); qx, qy = x - a[0] - t * v[0], y - a[1] - t * v[1]; rr = r[i] + (r[i + 1] - r[i]) * t; q = np.sqrt(qx ** 2 + qy ** 2); d = q - rr; m = d < best; side = np.sign(qy * v[0] - qx * v[1])
        best = np.where(m, d, best); S = np.where(m, L[i] + (L[i + 1] - L[i]) * t, S); V = np.where(m, side * q / rr, V); Rr = np.where(m, rr, Rr); Z = np.where(m, a[2] + v[2] * t, Z)
    A = np.abs(V); ph = S * 2.05 - 1.05 * A + .30 * (V > 0); saw = ph - np.floor(ph); lock = np.where(saw < .80, (saw / .80) ** 1.35, step(1., .80, saw)); strand = .5 * np.cos(V * 8.5 + 1.9 * np.sin(S * 2.3)) + .5 * np.cos(V * 15 - S * 2.6); full = step(.05, .55, S) * step(L[-1] + .02, L[-1] - .35, S)              # each lock rises slowly towards its tip and then drops to the next
    e = np.sqrt(((A * Rr) ** 2) + ((z - Z) * 1.16) ** 2) - Rr * (1 + full * (.20 * lock - .085 + .026 * strand)); B.join(w, e.astype(np.float32), k)


def squirrel(h=.0098):
    B = Body(h, (-1.55, -.36, -.46), (1.12, 2.52, .74)); g = lambda x: RISE * (x - .12)
    tail(B, curve([(-.16, .30, -.12), (-.46, .20, -.12), (-.80, .38, -.10), (-.92, .82, -.08), (-.74, 1.26, -.08), (-.62, 1.66, -.06), (-.80, 2.02, -.04), (-1.10, 2.04, .00), (-1.20, 1.80, .03), (-1.04, 1.66, .05)], 40), np.interp(np.linspace(0, 1, 361), [0, .10, .24, .42, .58, .72, .82, .91, 1], [.10, .18, .26, .315, .305, .275, .215, .140, .055]), .05); brush = B.d.copy(); B.d[:] = 9.
    for a in range(3): brush = (np.roll(brush, 1, a) + 2 * brush + np.roll(brush, -1, a)) / 4                                                                             # soft edges on the locks
    # ---------------------------------------------------------- a pear that sits: round haunches, narrow shoulders, a soft chest
    B.egg((.02, .44, -.04), (.41, .41, .30), .05); B.egg((.13, .84, -.02), (.29, .47, .255), .14, 0, -9); B.egg((.26, .86, .06), (.215, .35, .205), .10, 0, -6); B.egg((.27, 1.17, .02), (.20, .20, .19), .10)
    # ---------------------------------------------------------- the head looks to the right and a little out of the wall, and leans to one side
    C, a, up, lean = np.array([.330, 1.440, .070]), math.radians(36), math.radians(4), math.radians(12); f = np.array([math.cos(a) * math.cos(up), math.sin(up), math.sin(a) * math.cos(up)]); u = np.array([-math.sin(lean), math.cos(lean), 0]); u -= f * (u @ f); u /= np.linalg.norm(u); l = np.cross(f, u); l = l if l[2] > 0 else -l
    at = lambda q, b, c=0.: C + q * f + b * u + c * l
    B.egg(C, (.335, .310, .320), .08); B.egg(at(.05, .07), (.285, .265, .280), .06); [B.egg(at(.095, -.125, s * .155), (.180, .160, .165), .07) for s in (1, -1)]; B.egg(at(-.10, -.24), (.23, .17, .22), .10)                 # skull, forehead, cheeks full of nuts, fur of the neck
    B.egg(at(.255, -.100), (.150, .125, .150), .07); B.egg(at(.372, -.092), (.104, .080, .096), .05); B.egg(at(.245, -.190), (.090, .060, .085), .04)                                     # a short muzzle that tapers, a small chin
    B.egg(at(.470, -.050), (.048, .037, .048), .008)                                    # nose
    for s in (1, -1):
        # ears: upright leaves, hollow in front, with a tuft
        E = curve([at(-.050, .215, s * .160), at(-.060, .345, s * .200), at(-.080, .470, s * .225), at(-.090, .560, s * .232)], 7); B.limb(E, np.interp(np.linspace(0, 1, 22), [0, .4, .75, 1], [.092, .112, .070, .020]), .035); e = E[3:17] + f * .088 + s * l * .012; w, x, y, z = B.box(e.min(0) - .12, e.max(0) + .12); d = np.min([np.sqrt((x - q[0]) ** 2 + (y - q[1]) ** 2 + (z - q[2]) ** 2) for q in e], 0); B.d[w] = np.maximum(B.d[w], (.052 - d).astype(np.float32))
        for q, c, n in ((-.185, .235, .735), (-.140, .255, .800), (-.095, .220, .770)): B.limb(curve([at(-.085, .47, s * .225), at(-.105, .59, s * (.225 + (c - .225) * .5)), at(q, n, s * c)], 6), np.linspace(.050, .007, 13), .024)
        # eyes: large and round, set into the face, with a deep pupil and one light standing in it
        far = s < 0; c = at(.205, .050, .172) if not far else at(.198, .050, -.150); n = .66 * f + .74 * s * l + .06 * u; n /= np.linalg.norm(n); B.press(c - .2, c + .2, lambda x, y, z: .017 * np.exp(-((np.sqrt((x - c[0]) ** 2 + ((y - c[1]) / 1.16) ** 2 + (z - c[2]) ** 2) - .114) / .020) ** 2) * (.4 if far else 1.)); B.egg(c, (.101, .120, .101), .004)
        p = c + n * .099 + f * .022 + u * .006; w, x, y, z = B.box(p - .12, p + .12); e = ((x - p[0]) ** 2 + ((y - p[1]) / 1.15) ** 2 + (z - p[2]) ** 2) ** .5; B.d[w] = np.maximum(B.d[w], (.070 - e).astype(np.float32)); B.egg(p - n * .026 + u * .034 + f * .020, (.029, .029, .029), 0)
        t = np.linspace(-1, 1, 18); v = np.cross(n, u); far or B.limb(c + n * (.066 - .050 * t ** 2)[:, None] + v * (.108 * t)[:, None] + u * (.122 - .070 * t ** 2)[:, None], .013 * (1.05 - .7 * np.abs(t) ** 2.5), .012)                                                            # the lid follows the ball
        # cheek fur: short points that lie backwards
        for b, m in ((-.09, .23), (-.17, .23), (-.245, .19)): B.limb(curve([at(.03, b + .02, s * .20), at(-.08, b - .02, s * .245), at(-.02 - m * .80, b - .085, s * .215)], 6), np.linspace(.068, .010, 13), .030)
    m = curve([at(.425, -.138, .004), at(.380, -.168, .062), at(.285, -.172, .124), at(.205, -.120, .166)], 8); w, x, y, z = B.box(m.min(0) - .08, m.max(0) + .08); d = np.min([np.sqrt((x - q[0]) ** 2 + (y - q[1]) ** 2 + (z - q[2]) ** 2) for q in m], 0); B.d[w] += (.046 * np.exp(-(d / .0190) ** 2)).astype(np.float32)          # a smile
    # chest fur: a few pointed locks under the chin
    for q in (((.36, 1.16, .16), (.44, 1.06, .19), (.45, .95, .18)), ((.30, 1.14, .22), (.35, 1.02, .27), (.33, .90, .27)), ((.43, 1.14, .08), (.50, 1.05, .10), (.52, .96, .09)), ((.22, 1.08, .24), (.24, .97, .28), (.20, .87, .27))): B.limb(curve(q, 6), np.linspace(.085, .010, 13), .030)
    # ---------------------------------------------------------- little hands held close to the chest
    for A, r_, hand, F in (([(.17, 1.02, .19), (.13, .76, .31), (.33, .855, .385), (.405, .915, .375)], (.112, .092, .066, .050), (.440, .945, .368), ((.525, .990, .345), (.545, .945, .372), (.530, .898, .392), (.480, .868, .398))), ([(.38, 1.00, -.01), (.50, .79, .04), (.545, .865, .17), (.560, .920, .215)], (.095, .076, .056, .046), (.580, .950, .225), ((.650, .990, .205), (.668, .945, .232), (.650, .900, .252)))):
        B.limb(A[:3], r_[:3], .030); B.limb(A[2:], r_[2:], .014); B.egg(hand, (.064, .058, .050), .016); [B.limb(curve([hand, ((hand[0] + q[0]) / 2, (hand[1] + q[1]) / 2 + .010, (hand[2] + q[2]) / 2 + .014), q], 5), np.linspace(.030, .019, 11), .008) for q in F]
    # ---------------------------------------------------------- hind legs: big thighs, long feet that hold on to the slope
    B.egg((.03, .385, .215), (.325, .325, .185), .022, 0, 14); B.egg((.245, .420, .245), (.150, .165, .130), .04)
    for z0, dx, near in ((.330, 0., 1), (-.010, .165, 0)):
        x0, x1 = .00 + dx, .37 + dx; B.limb(curve([(x0, g(x0) + .095, z0 - .06), (.19 + dx, g(.19 + dx) + .100, z0), (x1, g(x1) + .078, z0 + .01)], 7), np.interp(np.linspace(0, 1, 15), [0, .3, 1], [.078, .094, .072]), .030); h0 = np.array([x1, g(x1) + .062, z0 + .01])
        for q, zt, down in ((.185, -.075, .030), (.215, -.018, .026), (.200, .042, .032), (.150, .094, .050)): t = np.array([x1 + q, g(x1 + q) + .040 - down, z0 + zt]); B.limb(curve([h0, (h0 + t) / 2 + [0, .030, .004], t, t + [.022, -.050, .004]], 5), np.linspace(.044, .026, 16), .010)                               # toes that bend over the bark
    # chest and belly: a few long soft locks
    B.press((-.05, .45, -.1), (.62, 1.28, .5), lambda x, y, z: .011 * step(.05, .20, z) * step(.02, .16, x) * np.sin((x - .30 + .16 * (1.2 - y)) * 34 + 2.5 * np.sin(y * 5)) * step(1.24, 1.08, y) * step(.46, .62, y))
    body = B.d; B.d = np.minimum(body, brush); return B


def relief(M, C, r, x=1.42, S=.93, deep=.58, back=.30):
    """Sits on the bough. C, r: its middle line and thickness."""
    from wall_lib import noise
    top = lambda X: (lambda k: C[k, 1] + r[k] * .93)(int(np.argmin(np.abs(C[:, 0] - X) + 9 * (C[:, 1] < 1.2)))); y = np.mean([top(x + S * q) - S * RISE * (q - .12) for q in (-.1, .1, .3, .5)]) - .070
    v, q = squirrel().mesh(); a_, b_, c_ = (v[q[:, i]] for i in range(3)); f = np.cross(b_ - a_, c_ - a_); n = np.zeros_like(v); [np.add.at(n, q[:, i], f) for i in range(4)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    v = v + n * (.0050 * noise(v * 3.4, 1.) + .0030 * noise(v * 9. + 4, 1.) + .0024 * noise(v * [26., 8., 9.] + 7, 1.))[:, None]; low = np.exp(-(np.clip(v[:, 1] - RISE * (v[:, 0] - .12) - .06, 0, 9) / .20) ** 2)      # the same hand as on birds and rabbit
    M.apart = getattr(M, 'apart', []) + [(np.stack([x + S * v[:, 0], y + S * v[:, 1], back + deep * S * v[:, 2] + .16 * low * (v[:, 0] > -.3)], -1), q, 17000)]
