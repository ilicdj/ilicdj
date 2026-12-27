"""The seal of version 11 with a lifted chin and an open look: the moment in which a pup has spotted something and raises its head for a better view.
Body, flippers, scale, the places where it touches the branch and the turn to the right are those of sculpt/v11/scripts/seal11.py. The muzzle points to the right and is free of the chest; the eyes alone go down to the
place past the right front flipper, where the branch bends upwards.
Built from distances, see Body in sculpt/v8/scripts/frogs7.py. x to the right, y up, z towards the viewer; 0 is the place on the branch under its chest."""
import math, os, sys
sys.dont_write_bytecode = True; ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path[:0] = [os.path.join(ROOT, 'v11', 'scripts'), os.path.join(ROOT, 'v10', 'scripts'), os.path.join(ROOT, 'v8', 'scripts'), os.path.join(ROOT, 'v6', 'scripts')]
import numpy as np
from frogs7 import Body, curve, step
import eyes11
from eyes11 import eye, flat, seen
from seal10 import limb

TARGET = np.array([2.05, .22])                                                          # what it looks at, seen from the page: in the open, past the tip of the right flipper
TURN, DOWN, LEAN = 54, 11, 8                                                            # of the head in degrees: 90 looks straight at the visitor, 0 to the right; the muzzle dips; the crown tips to the right


def seal(g, front, h=.0125):
    """g(x): height of the branch under it. front(x, y): how far the branch stands out there, in the seal's own depth."""
    B = Body(h, (-3.30, -1.62, -.90), (1.78, 2.36, 1.42)); C = np.array([.60, 1.38, .12]); I = lambda n, *q: np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(q)), q)
    a, down, lean = (math.radians(q) for q in (TURN, DOWN, LEAN)); f = np.array([math.cos(a) * math.cos(down), -math.sin(down), math.sin(a) * math.cos(down)]); u = np.array([math.sin(lean), math.cos(lean), 0]); u -= f * (u @ f); u /= np.linalg.norm(u); l = np.cross(u, f); at = lambda q, b, c=0.: C + q * f + b * u + c * l
    skin = lambda p, o=0.: eyes11.skin(B, p, o); draw = lambda *q, **k: eyes11.draw(B, *q, **k)
    # ---------------------------------------------------------- the body: a plump spindle, the neck as thick as the head
    B.limb(curve([(.50, 1.16, .08), (.28, .80, .04), (-.08, .66, .00), (-.72, g(-.72) + .57, .10), (-1.28, g(-1.28) + .44, .22), (-1.76, g(-1.76) + .29, .24), (-2.10, g(-2.10) + .19, .20)], 8), I(49, .700, .715, .700, .630, .485, .305, .165), 0)
    B.limb(curve([(.42, 1.32, .06), (.06, .93, .04), (-.42, .66, .06)], 8), I(17, .640, .560, .505), .17)                                                                     # nape and shoulders in one line with the back of the head, low enough for the leaf behind it to show
    B.limb(curve([(-1.42, g(-1.42) + .17, .36), (-.90, g(-.90) + .15, .56), (-.35, g(-.35) + .15, .60), (.12, g(.12) + .21, .48), (.42, g(.42) + .32, .26)], 8), I(33, .130, .215, .245, .240, .220), .20)                       # the belly gives where it lies on the wood and swells a little over its edge
    B.limb(curve([(.78, 1.02, .22), (.62, .78, .22), (.40, .60, .20)], 8), I(17, .400, .420, .440), .20)                                                                       # the throat follows the turned head and stays behind the chin, which is free
    # ---------------------------------------------------------- the head: rounded skull, full cheeks, a short broad muzzle that grows out of them
    B.egg(C + .055 * u - .02 * f, (.755, .690, .690), .16); [B.egg(at(.12, -.165, s * .295), (.495, .465, .510), .20) for s in (1, -1)]
    B.egg(at(.520, -.190), (.370, .285, .385), .17); B.egg(at(.650, -.040), (.210, .180, .165), .16)                                                                           # root of the muzzle, bridge of the nose
    [B.egg(at(.770, -.205, s * .168), (.208, .160, .204), .100) for s in (1, -1)]; B.egg(at(.630, -.400), (.210, .120, .225), .130)                                       # two rounded pads, a small chin
    # ---------------------------------------------------------- nose: a small soft triangle with two shallow slits, a short groove under it, a quiet mouth
    n = [skin(at(.93, b, c), .012) for b, c in ((-.066, -.086), (-.056, 0.), (-.066, .086), (-.158, 0.))]; B.limb([n[0], n[1], n[2]], .050, .022); B.limb([n[1], n[3]], (.066, .036), .022); B.egg((n[1] + n[3]) / 2 + [0, 0, .012], (.088, .060, .052), .020)
    draw([at(.93, -.040, -.140), at(.93, -.112, -.118), at(.93, -.208, -.034), at(.93, -.208, .034), at(.93, -.112, .118), at(.93, -.040, .140)], .012, .026)                                     # it sits in the muzzle
    for s in (1, -1):                                                                    # two slits that lean towards each other. They go straight in like the eyes, only a little way
        q = curve([at(.93, -.076, s * .068), at(.93, -.102, s * .056), at(.93, -.132, s * .029)], 6); w, x, y, z = B.box([*(q[:, :2].min(0) - .08), .2], [*(q[:, :2].max(0) + .08), 1.42]); d, _ = flat(q, x[..., 0], y[..., 0]); top = float(skin(q[6])[2]); c = np.maximum((d - (.0170 if s < 0 else .0125))[..., None] + .10 * (top - z), top - (.120 if s < 0 else .055) - z); v = B.d[w]; hh = np.clip(.5 + .5 * (v + c) / .012, 0, 1); B.d[w] = (v * hh - c * (1 - hh) + .012 * hh * (1 - hh)).astype(np.float32)
    draw(curve([at(.91, -.190), at(.91, -.230), at(.90, -.262)], 5), .015, .0210)
    for s, k in ((-1, 1.),): draw(curve([at(.90, -.290, s * .004), at(.88, -.316, s * k * .070), at(.84, -.312, s * k * .150), at(.77, -.258, s * k * .232)], 8), .030, .0230)                                  # closed, its corners a little higher than its middle
    # ---------------------------------------------------------- eyes: openings a third smaller than before, dark all over, under a heavy lid
    for s in (1, -1):                                                                    # s = 1: the far one, on the right. Its narrowness is only perspective: the same eye, seen from the side
        k = .392 if s < 0 else .372; c, n = at(.62, .130, s * k), .62 * f + .130 * u + s * k * l; e = skin(c); M = seen(.62 * n / np.linalg.norm(n) + .38 * f, s * l, u); way = TARGET - e[:2]; way = np.linalg.inv(M) @ (way / np.linalg.norm(way)); way /= np.linalg.norm(way)      # towards the target, in the plane of the eye
        eye(B, e, M, .132, .082, .094, way * (.036, .030), .86, -.02, light=(way[0] * .012 - .004, .026, .023), ball=.056, blend=.075, lid=(.008, .016, .020), under=(.006, .010))      # the lid lies higher and is thin, the rim runs softly into the face: awake, and no shadow round it
    # ---------------------------------------------------------- whiskers: few and fine, out of each pad, bending down
    for s in (-1,):                                                                      # the far ones are hidden by the muzzle
        for b0, c0, b1, c1, sag in ((-.130, .320, -.085, .690, .030), (-.185, .350, -.235, .700, .040), (-.245, .335, -.385, .640, .045), (-.295, .285, -.520, .530, .040)):
            Q = [at(.6, b0 + (b1 - b0) * t + sag * math.sin(math.pi * t), s * (c0 + (c1 - c0) * t)) for t in np.linspace(0, 1, 15)]; far = next((i for i, q in enumerate(Q) if not len(eyes11.column(B, q)) or skin(q)[2] < .30), len(Q)); Q = Q[:max(far, 0)]
            if len(Q) < 5: continue
            P = curve([skin(q, .002) for q in Q[::2]], 4); z = np.convolve(np.pad(P[:, 2], 4, 'edge'), np.ones(9) / 9, 'valid'); P[:, 2] = z; B.limb(P, I(len(P), .0090, .0205, .0165, .0080), .012)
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
    """On the limb with the middle line C and the thickness r, chest at x. The same numbers as in versions 9 to 11."""
    from wall_lib import noise
    D = deep * S; o = np.argsort(C[:, 0]); cx, cy, cr = C[o, 0], C[o, 1], r[o]; top = lambda X: np.interp(X, cx, cy + .90 * cr); y = float(top(x)); g = lambda q: (float(top(x + S * q)) - y) / S
    def front(q, w): X, Y = x + S * q, y + S * w; i = np.argmin((C[:, 0] - X) ** 2 + (C[:, 1] - Y) ** 2); e = min(np.hypot(C[i, 0] - X, C[i, 1] - Y) / r[i], .98); return (C[i, 2] + .88 * r[i] * math.sqrt(1 - e * e) - back) / D
    v, q = seal(g, front, h).mesh(); a_, b_, c_ = (v[q[:, i]] for i in range(3)); f = np.cross(b_ - a_, c_ - a_); n = np.zeros_like(v); [np.add.at(n, q[:, i], f) for i in range(4)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; face = step(.62, .42, np.hypot(v[:, 0] - .86, (v[:, 1] - 1.22)))[:, None]
    v = v + n * (.0070 * noise(v * 2.6, 1.) + .0036 * noise(v * 7.5 + 4, 1.) + .0020 * noise(v * [8., 24., 9.] + 7, 1.))[:, None] * (1 - .6 * face); v = np.stack([x + S * v[:, 0], y + S * v[:, 1], back + D * v[:, 2]], -1); q = q[(v[q][..., 2] > -.02).any(1)]; use = np.unique(q); new = np.full(len(v), -1); new[use] = np.arange(len(use)); return v[use], new[q]
