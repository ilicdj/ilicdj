"""The seal of version 9, sculpted again in the same pose: a harbour seal pup that rests on the bend and quietly watches the whale.
Place, size, lean, tilt of the head and the points where it touches the branch are those of sculpt/v9/scripts/seal9.py. Anatomy after photographs of harbour seal pups (Phoca vitulina):
eyes that are dark all over under a heavy soft lid, a nose like a small V, two broad whisker pads, a short closed mouth, a neck as thick as the head, hind flippers held together like two fans.
Built from distances, see Body in sculpt/v8/scripts/frogs7.py. x to the right, y up, z towards the viewer; 0 is the place on the branch under its chest."""
import math, os, sys
sys.dont_write_bytecode = True; ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path[:0] = [os.path.join(ROOT, 'v8', 'scripts'), os.path.join(ROOT, 'v6', 'scripts')]
import numpy as np
from frogs7 import Body, curve, step

LOOK = np.array([.012, -.026])                                                          # where both eyes look, seen from the page: down to the whale, a little to the right. The same for both, as for anything far away


def flat(P, x, y):
    """Distance to a line, seen from the front, and how far along it the nearest point lies, 0..1."""
    d = np.full(np.broadcast_shapes(x.shape, y.shape), 9., np.float32); s = np.zeros_like(d)
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])): v = b[:2] - a[:2]; t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / (v @ v + 1e-12), 0, 1); q = np.hypot(x - a[0] - t * v[0], y - a[1] - t * v[1]); m = q < d; d = np.where(m, q, d); s = np.where(m, (i + t) / (len(P) - 1), s)
    return d, s


def seal(g, front, h=.0125):
    """g(x): height of the branch under it. front(x, y): how far the branch stands out there, in the seal's own depth."""
    B = Body(h, (-3.30, -1.62, -.90), (1.78, 2.36, 1.42)); C = np.array([.60, 1.38, .12]); I = lambda n, *q: np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(q)), q)
    a, down, lean = math.radians(82), math.radians(15), math.radians(9); f = np.array([math.cos(a) * math.cos(down), -math.sin(down), math.sin(a) * math.cos(down)]); u = np.array([math.sin(lean), math.cos(lean), 0]); u -= f * (u @ f); u /= np.linalg.norm(u); l = np.cross(u, f); at = lambda q, b, c=0.: C + q * f + b * u + c * l
    def skin(p, o=0.):
        """The same place, brought to the surface as the page camera sees it."""
        i, j = (int(np.clip(round((p[k] - B.lo[k]) / B.h), 0, B.n[k] - 1)) for k in (0, 1)); k = np.where(B.d[i, j] < 0)[0]; return np.array([p[0], p[1], (B.lo[2] + B.h * (k.max() + .5) if len(k) else .10) + o])
    def draw(P, depth, wide, lo=.15, grow=None):
        """A soft line pressed in from the front, or raised if depth is negative. grow: share of it over which it comes out of nothing."""
        P = np.asarray(P, float); w, x, y, z = B.box([*(P[:, :2].min(0) - 4 * wide), lo], [*(P[:, :2].max(0) + 4 * wide), 1.42]); d, q = flat(P, x[..., 0], y[..., 0]); B.d[w] += (depth * (step(0, grow, q) if grow else 1.) * np.exp(-(d / wide) ** 2))[..., None].astype(np.float32)
    # ---------------------------------------------------------- the body: a plump spindle, the neck as thick as the head
    B.limb(curve([(.50, 1.16, .08), (.28, .80, .04), (-.08, .66, .00), (-.72, g(-.72) + .57, .10), (-1.28, g(-1.28) + .44, .22), (-1.76, g(-1.76) + .29, .24), (-2.10, g(-2.10) + .19, .20)], 8), I(49, .700, .715, .700, .630, .485, .305, .165), 0)
    B.limb(curve([(.42, 1.32, .06), (.06, .93, .04), (-.42, .66, .06)], 8), I(17, .640, .560, .505), .17)                                                                     # nape and shoulders in one line with the back of the head, low enough for the leaf behind it to show
    B.limb(curve([(-1.42, g(-1.42) + .17, .36), (-.90, g(-.90) + .15, .56), (-.35, g(-.35) + .15, .60), (.12, g(.12) + .21, .48), (.42, g(.42) + .32, .26)], 8), I(33, .130, .215, .245, .240, .220), .20)                       # the belly gives where it lies on the wood and swells a little over its edge
    # ---------------------------------------------------------- the head: rounded skull, full cheeks, a short broad muzzle that grows out of them
    B.egg(C + .055 * u - .02 * f, (.755, .690, .690), .16); [B.egg(at(.12, -.19, s * .290), (.490, .470, .505), .20) for s in (1, -1)]
    B.egg(at(.480, -.190), (.355, .285, .400), .17); B.egg(at(.600, -.030), (.190, .180, .165), .16)                                                                           # root of the muzzle, bridge of the nose
    [B.egg(at(.690, -.225, s * .170), (.200, .160, .205), .110) for s in (1, -1)]; B.egg(at(.560, -.400), (.200, .120, .230), .130)                                       # two rounded pads, a small chin
    # ---------------------------------------------------------- nose: a small soft triangle with two shallow slits, a short groove under it, a quiet mouth
    n = [skin(at(.84, b, c), .012) for b, c in ((-.066, -.086), (-.056, 0.), (-.066, .086), (-.158, 0.))]; B.limb([n[0], n[1], n[2]], .050, .022); B.limb([n[1], n[3]], (.066, .036), .022); B.egg((n[1] + n[3]) / 2 + [0, 0, .012], (.088, .060, .052), .020)
    draw([at(.84, -.040, -.140), at(.84, -.112, -.118), at(.84, -.208, -.034), at(.84, -.208, .034), at(.84, -.112, .118), at(.84, -.040, .140)], .020, .024)                                     # it sits in the muzzle
    for s in (1, -1):                                                                    # two slits that lean towards each other. They go straight in like the eyes, only a little way
        q = curve([at(.84, -.076, s * .068), at(.84, -.102, s * .056), at(.84, -.132, s * .029)], 6); w, x, y, z = B.box([*(q[:, :2].min(0) - .08), .2], [*(q[:, :2].max(0) + .08), 1.42]); d, _ = flat(q, x[..., 0], y[..., 0]); top = float(skin(q[6])[2]); c = np.maximum((d - .0170)[..., None] + .10 * (top - z), top - .120 - z); v = B.d[w]; hh = np.clip(.5 + .5 * (v + c) / .012, 0, 1); B.d[w] = (v * hh - c * (1 - hh) + .012 * hh * (1 - hh)).astype(np.float32)
    draw(curve([at(.82, -.190), at(.82, -.240), at(.81, -.290)], 5), .026, .0220)
    for s in (1, -1): draw(curve([at(.81, -.300), at(.79, -.330, s * .070), at(.75, -.336, s * .150), at(.68, -.312, s * .220)], 8), .034, .0230)
    # ---------------------------------------------------------- eyes: openings a third smaller than before, dark all over, under a heavy lid
    for s in (1, -1):
        e = skin(at(.62, .130, s * .400))[:2]; k = 1. if s < 0 else .93; T = np.array([[math.cos(-lean - s * .07), -math.sin(-lean - s * .07)], [math.sin(-lean - s * .07), math.cos(-lean - s * .07)]])       # outer corners a little lower: relaxed
        to = lambda p, q: np.array([*(e + T @ np.array([p * k, q])), 0.]); W, U, L = .132, .073, .110                                                                           # half the width; how far the opening reaches up and down
        lid = np.array([to(p, .010 + U * (1 - (p / W / 1.2) ** 2) ** .7) for p in np.linspace(-W * 1.12, W * 1.12, 15)]); B.limb([skin(p, -.022) for p in lid], I(15, .022, .038, .042, .038, .022), .060)                                    # the upper lid: one soft fold that lies over the ball
        under = np.array([to(p, -.026 - L * (1 - (p / W / 1.15) ** 2) ** .62) for p in np.linspace(-W * .95, W * .95, 13)]); B.limb([skin(p, -.026) for p in under], I(13, .018, .030, .018), .055)                                       # the lower one flows into the cheek
        draw(curve([to(-s * W * .98, -.030), to(-s * (W + .035), -.075), to(-s * (W + .055), -.130)], 5), .014, .020)                                                       # inner corner, as in every seal
        # the opening is a well that goes straight in. Only depth is dark in plaster, and a clean rim needs a straight wall
        w, x, y, z = B.box([e[0] - .24, e[1] - .24, .1], [e[0] + .24, e[1] + .24, 1.42]); X, Y = x[..., 0] - e[0], y[..., 0] - e[1]; p, q = (X * T[0, 0] + Y * T[1, 0]) / k, X * T[0, 1] + Y * T[1, 1] + .012; t = np.clip(1 - (p / W) ** 2, 1e-4, 1); top = float(skin([*e, 0])[2])
        gap = lambda ox, oy, m: np.maximum(np.maximum((q - oy) - m * U * np.clip(1 - ((p - ox) / W / m) ** 2, 1e-4, 1) ** .62, -(q - oy) - m * L * np.clip(1 - ((p - ox) / W / m) ** 2, 1e-4, 1) ** .62), (np.abs(p - ox) - W * m) * .8).astype(np.float32)
        ball = np.maximum(gap(0, 0, 1.)[..., None], top - .055 - z); pupil = np.maximum(gap(*(LOOK * .5), .90)[..., None] + .09 * (top - z), top - .50 - z)                                              # the ball lies a little deeper than the lids; the pupil in it is what one sees
        for c in (ball, pupil): v, o = B.d[w], .016; hh = np.clip(.5 + .5 * (v + c) / o, 0, 1); B.d[w] = (v * hh - c * (1 - hh) + o * hh * (1 - hh)).astype(np.float32)
        i = np.array([*(e + LOOK * .5 + T @ np.array([-.040, .018])), top - .075]); B.limb([i, i - [0, 0, .46]], (.027, .036), 0)                                                  # one small light, in the same place in both
    # ---------------------------------------------------------- whiskers: few and fine, out of each pad, bending down
    for s in (1, -1):
        for b0, c0, b1, c1, sag in ((-.150, .320, -.165, .690, .030), (-.205, .350, -.325, .690, .045), (-.265, .330, -.470, .610, .050), (-.315, .275, -.580, .480, .040)):
            P = curve([skin(at(.6, b0 + (b1 - b0) * t + sag * math.sin(math.pi * t) ** 1., s * (c0 + (c1 - .07 * (s > 0) - c0) * t)), .002) for t in np.linspace(0, 1, 7)], 4); z = np.convolve(np.pad(P[:, 2], 4, 'edge'), np.ones(9) / 9, 'valid'); P[:, 2] = z; B.limb(P, I(len(P), .0090, .0205, .0165, .0080), .012)
    # ---------------------------------------------------------- flippers
    def paddle(axis, wide, thick, long, wood=None, k=.06, tip=.0):
        """axis: middle line from the body to the tip. wide: half the breadth along it. long: how far each of the five fingers reaches. wood: at least this high above the branch. tip: how much the fingers part at the end."""
        A = curve(axis, 10); t = np.linspace(0, 1, len(A)); W_ = np.interp(t, np.linspace(0, 1, len(wide)), wide); D = np.gradient(A[:, :2], axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); N = np.c_[-D[:, 1], D[:, 0]]; th = np.interp(t, np.linspace(0, 1, len(thick)), thick); lines = []
        for i, q in enumerate(long):
            o = -1 + 2 * i / (len(long) - 1); m = t <= q; P = A[m].copy(); P[:, :2] += N[m] * (o * W_[m])[:, None]; P[:, 2] -= .05 * o * o * t[m]
            if wood is not None: P[:, 2] = np.maximum(P[:, 2], np.array([front(a, b) for a, b in P[:, :2]]) + wood)
            z = np.convolve(np.pad(P[:, 2], 4, 'edge'), np.ones(9) / 9, 'valid'); P[:, 2] = np.maximum(z, P[:, 2] - .03); B.limb(P, th[m], k); lines.append(P)
        for p, q in zip(lines[:-1], lines[1:]): n_ = min(len(p), len(q)); a_ = int(n_ * .45); m = (p[a_:n_] + q[a_:n_]) / 2; tip and draw(m, tip, .022, float(m[:, 2].min()) - .10, .8)                  # shallow valleys between the fingers
    # the near one: a broad root under the shoulder, over the round of the wood, its end lies flat and turns a little to the left
    B.egg((.10, .60, .50), (.36, .36, .28), .20); paddle([(.14, .62, .54), (.06, .28, .72), (.00, -.04, .81), (-.10, -.32, .82), (-.25, -.54, .76)], (.10, .165, .185, .185, .125), (.200, .165, .115, .082, .056), (.85, .95, 1., .96, .86), wood=.060, k=.080, tip=.017)
    # the far one: the same, but it bends the other way at the wrist
    B.egg((.86, .62, .16), (.30, .32, .26), .20); paddle([(.84, .62, .16), (1.08, .36, .28), (1.22, g(1.22) + .12, .40), (1.30, g(1.30) - .02, .48), (1.45, g(1.45) - .13, .50)], (.09, .150, .170, .165, .110), (.200, .155, .108, .078, .054), (.86, .96, 1., .95, .85), wood=.055, k=.080, tip=.016)
    # the hind ones: a pair, held together behind it. Two fans with their long outer fingers, one in front of the other, along the wood and not up among the leaves
    A = np.array([-2.06, g(-2.06) + .19, .20]); paddle([A + [0, .04, -.04], A + [-.24, .13, .00], A + [-.50, .27, .04], A + [-.80, .44, .06]], (.03, .085, .150, .215), (.140, .092, .066, .046), (1., .93, .885, .93, .985), k=.055, tip=.013)
    paddle([A + [.02, -.05, .12], (-2.32, g(-2.32) + .115, .30), (-2.60, g(-2.60) + .075, .40), (-2.90, g(-2.90) + .015, .46)], (.03, .080, .135, .185), (.135, .090, .064, .046), (.985, .93, .885, .93, 1.), k=.055, tip=.013)
    # ---------------------------------------------------------- soft folds: behind the head, where the flipper leaves the chest, across the hips
    for P, d, w in ((curve([(-1.25, g(-1.25) + .40, .5), (-.80, g(-.80) + .44, .6), (-.38, g(-.38) + .46, .6)], 8), .008, .080), (curve([(-.18, 1.30, .3), (-.13, 1.06, .5), (.00, .86, .6)], 8), .014, .060), (curve([(-1.40, g(-1.40) + .80, .4), (-1.34, g(-1.34) + .56, .6), (-1.38, g(-1.38) + .30, .6)], 8), .010, .055)): draw(P, d, w, -.2)
    return B


def mesh(C, r, x=-2.98, S=1., deep=.60, back=.55, h=.0125):
    """On the limb with the middle line C and the thickness r, chest at x. The same numbers as in version 9."""
    from wall_lib import noise
    D = deep * S; o = np.argsort(C[:, 0]); cx, cy, cr = C[o, 0], C[o, 1], r[o]; top = lambda X: np.interp(X, cx, cy + .90 * cr); y = float(top(x)); g = lambda q: (float(top(x + S * q)) - y) / S
    def front(q, w): X, Y = x + S * q, y + S * w; i = np.argmin((C[:, 0] - X) ** 2 + (C[:, 1] - Y) ** 2); e = min(np.hypot(C[i, 0] - X, C[i, 1] - Y) / r[i], .98); return (C[i, 2] + .88 * r[i] * math.sqrt(1 - e * e) - back) / D
    v, q = seal(g, front, h).mesh(); a_, b_, c_ = (v[q[:, i]] for i in range(3)); f = np.cross(b_ - a_, c_ - a_); n = np.zeros_like(v); [np.add.at(n, q[:, i], f) for i in range(4)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; face = step(.62, .42, np.hypot(v[:, 0] - .72, (v[:, 1] - 1.22)))[:, None]
    v = v + n * (.0070 * noise(v * 2.6, 1.) + .0036 * noise(v * 7.5 + 4, 1.) + .0020 * noise(v * [8., 24., 9.] + 7, 1.))[:, None] * (1 - .6 * face); v = np.stack([x + S * v[:, 0], y + S * v[:, 1], back + D * v[:, 2]], -1); q = q[(v[q][..., 2] > -.02).any(1)]; use = np.unique(q); new = np.full(len(v), -1); new[use] = np.arange(len(use)); return v[use], new[q]


def limb():
    """The main limb of the branch: middle line and thickness, without sculpting the rest."""
    import scenes4; got = []
    class Stop(Exception): pass
    class Only(scenes4.Wood):
        def limb(s, *a, **k): got.append(super().limb(*a, **k)); raise Stop
    was = scenes4.Wood; scenes4.Wood = Only
    try: scenes4.dash(scenes4.Clay())
    except Stop: pass
    finally: scenes4.Wood = was
    return got[0]
