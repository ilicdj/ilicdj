"""The seal on the bend of the branch. Head, muzzle, whiskers and look follow the seal in the official Podman artwork (github.com/containers/podman, folder logo):
a high round head without a neck, eyes far apart with a ring round them, small raised brows, a round muzzle between the eyes, three whiskers on each side.
Built from distances like frogs and squirrel, see Body in frogs7.py. x to the right, y up, z towards the viewer; 0 is the place on the branch under its chest."""
import math
import numpy as np
from frogs7 import Body, curve, step

R = .77                                                                                 # half the width of the head


def near(P, x, y, z): return np.min([np.sqrt((x - q[0]) ** 2 + (y - q[1]) ** 2 + (z - q[2]) ** 2) for q in P], 0)


def seal(g, front, h=.0115):
    """g(x): height of the branch under it. front(x, y): how far the branch stands out there, in the seal's own depth."""
    B = Body(h, (-3.30, -1.62, -.90), (1.72, 2.36, 1.42)); C = np.array([.60, 1.38, .12])
    # ---------------------------------------------------------- one plump mass from the crown of the head to the hips
    B.egg(C, (R, .80, .74), 0); B.limb(curve([C + [0, -.02, 0], (.47, .98, .08), (.24, .72, .02), (-.10, .64, -.02)], 8), np.interp(np.linspace(0, 1, 25), [0, .35, .7, 1], [.735, .725, .710, .680]), .10)
    B.limb(curve([(-.10, .64, -.02), (-.72, g(-.72) + .56, .10), (-1.28, g(-1.28) + .43, .22), (-1.76, g(-1.76) + .29, .22), (-2.14, g(-2.14) + .19, .16)], 8), np.interp(np.linspace(0, 1, 33), [0, .25, .5, .75, 1], [.680, .620, .480, .310, .170]), .10); B.egg((-.30, g(-.30) + .37, .16), (.60, .39, .56), .14)
    # ---------------------------------------------------------- the face looks at us and down, head to one side
    a, down, lean = math.radians(82), math.radians(15), math.radians(9); f = np.array([math.cos(a) * math.cos(down), -math.sin(down), math.sin(a) * math.cos(down)]); u = np.array([math.sin(lean), math.cos(lean), 0]); u -= f * (u @ f); u /= np.linalg.norm(u); l = np.cross(u, f)
    at = lambda q, b, c=0.: C + q * f + b * u + c * l
    skin = lambda b, c, o=0.: at(math.sqrt(max((R + o) ** 2 - c * c - max(b, 0) ** 2 - .35 * min(b, 0) ** 2, .02)), b, c)                                                  # a place on the round of the head
    B.egg(at(.55, -.125), (.275, .255, .290), .035)                                      # the round muzzle
    for s in (1, -1): B.egg(at(.730, -.190, s * .125), (.155, .135, .155), .030)         # whisker pads
    B.egg(at(.690, -.310), (.125, .080, .115), .030); B.egg(at(.80, -.020), (.105, .072, .112), .030)                                                                      # chin, bridge of the nose
    w, x, y, z = B.box(at(.88, -.05) - .22, at(.88, -.05) + .22); nose = curve([at(.872, -.022, -.062), at(.895, -.012, 0), at(.872, -.022, .062)], 6); B.press(at(.88, -.05) - .24, at(.88, -.05) + .24, lambda x, y, z: .068 * np.exp(-((near(np.vstack([nose, [at(.885, -.075)]]), x, y, z) - .086) / .026) ** 2))      # a groove round the nose keeps it dark
    B.limb(nose, .060, .004); B.egg(at(.885, -.060), (.062, .060, .056), .020); [B.press(at(.93, -.066, s * .046) - .09, at(.93, -.066, s * .046) + .09, lambda x, y, z, q=at(.93, -.066, s * .046): .075 * np.exp(-((x - q[0]) ** 2 + (y - q[1]) ** 2) / .024 ** 2)) for s in (1, -1)]
    for P in (curve([at(.875, -.105), at(.885, -.150), at(.870, -.200)], 6), *(curve([at(.870, -.200), at(.865, -.262, s * .060), at(.835, -.272, s * .135), at(.775, -.232, s * .205)], 8) for s in (1, -1))): B.press(P.min(0) - .10, P.max(0) + .10, lambda x, y, z: .095 * np.exp(-(near(P, x, y, z) / .028) ** 2))                      # the mouth of the picture: a small w
    for s in (1, -1):
        c = skin(.105, s * .385, -.030); n = .82 * f + .56 * s * l + .04 * u; n /= np.linalg.norm(n); t = np.linspace(0, 2 * math.pi, 40); p, q = np.cross(n, u), None; p /= np.linalg.norm(p); q = np.cross(p, n)
        B.press(c - .26, c + .26, lambda x, y, z: .052 * np.exp(-((np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) - .205) / .030) ** 2)); B.egg(c, (.168, .168, .168), .004)
        look = f - .10 * u + .16 * s * l; look /= np.linalg.norm(look); e = c + look * .136          # both look the same way, down. The pupil is a well, because only depth is dark in plaster, and it goes straight in, so that its rim stays clean
        for o, q in ((0, .124), (.09, .112), (.18, .100), (.27, .086), (.35, .070)): m = e - [0, 0, o]; w, x, y, z = B.box(m - .18, m + .18); B.d[w] = np.maximum(B.d[w], (q - np.sqrt((x - m[0]) ** 2 + (y - m[1]) ** 2 + (z - m[2]) ** 2)).astype(np.float32))
        i = e + u * .050 + l * .045 - [0, 0, .030]; B.limb([i, i - [0, 0, .34]], (.050, .062), 0)                                                     # one light stands in it
        B.limb(curve([skin(.415, s * .262, .004), skin(.450, s * .362, .008), skin(.388, s * .476, .004)], 8), np.interp(np.linspace(0, 1, 17), [0, .5, 1], [.030, .046, .028]), .020)                                                                   # brow
        for i, (b0, b1, c1, sag) in enumerate(((-.105, -.075, .712, .030), (-.190, -.270, .690, .045), (-.275, -.470, .610, .055))): t = np.linspace(0, 1, 9); P = np.array([skin(b0 + (b1 - b0) * q + sag * math.sin(math.pi * q), s * (.235 + (c1 - .235) * q), .014) for q in t]); B.limb(curve(P, 4), np.interp(np.linspace(0, 1, 33), [0, .55, 1], [.052, .050, .030]), .020)      # whiskers lie on the cheek, broad enough for the light model
    # ---------------------------------------------------------- flippers: broad paddles, five long fingers in one skin
    def paddle(axis, wide, thick, long, wood=None, k=.055, claws=.0):
        """axis: middle line from the body to the tip. wide: half the breadth along it. long: how far each finger reaches, from the leading edge on. wood: height above the branch, once the paddle has reached it."""
        A = curve(axis, 10); t = np.linspace(0, 1, len(A)); W = np.interp(t, np.linspace(0, 1, len(wide)), wide); T = np.gradient(A[:, :2], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.c_[-T[:, 1], T[:, 0]]; th = np.interp(t, np.linspace(0, 1, len(thick)), thick)
        for i, q in enumerate(long):
            o = -1 + 2 * i / (len(long) - 1); m = t <= q; P = A[m].copy(); P[:, :2] += N[m] * (o * W[m])[:, None]
            if wood is not None: P[:, 2] = np.maximum(P[:, 2], np.array([front(a, b) for a, b in P[:, :2]]) + wood)
            B.limb(P, th[m], k)
            if claws: d = P[-1] - P[-4]; d /= np.linalg.norm(d); B.limb([P[-1] + d * th[m][-1] * .5 + [0, 0, .035], P[-1] + d * (th[m][-1] + claws) + [0, 0, .020]], (.020, .009), .006)
    # the near one hangs over the edge of the branch: out of the shoulder, over the round of the wood, fingers down
    B.egg((.08, .60, .56), (.26, .28, .20), .16); paddle([(.12, .60, .60), (.05, .26, .74), (-.07, -.12, .80), (-.24, -.54, .78)], (.05, .13, .178, .130), (.18, .140, .100, .064), (.80, .90, .97, 1., .94), wood=.075, k=.065)
    # the far one lies on the wood in front of the chest
    paddle([(.86, .58, .14), (1.06, .30, .26), (1.25, g(1.25) + .06, .40), (1.41, g(1.41) - .12, .50)], (.03, .12, .170, .125), (.19, .135, .092, .060), (.94, 1., .97, .90, .80), k=.065)
    # the hind ones lie together behind it, one fan a little open
    A = np.array([-2.08, g(-2.08) + .20, .15]); paddle([A, A + [-.26, .14, .02], A + [-.54, .35, .05], A + [-.74, .57, .06]], (.02, .09, .175, .235), (.150, .100, .070, .050), (1., .93, .87, .90, .97), k=.045)
    paddle([A + [.02, -.04, .16], (-2.38, g(-2.38) + .12, .24), (-2.66, g(-2.66) + .09, .30), (-2.92, g(-2.92) + .05, .34)], (.02, .07, .135, .175), (.140, .094, .068, .048), (.97, .90, .85, .91, 1.), k=.045)
    # two soft folds where the head is turned, one across the hips
    for P, d in ((curve([(-.20, 1.16, .30), (-.16, .98, .52), (-.02, .84, .66)], 8), .020), (curve([(-.42, 1.14, .30), (-.40, .94, .56), (-.28, .78, .68)], 8), .013), (curve([(-1.44, g(-1.44) + .80, .40), (-1.38, g(-1.38) + .56, .62), (-1.42, g(-1.42) + .30, .66)], 8), .011)): B.press(P.min(0) - .2, P.max(0) + .2, lambda x, y, z: d * np.exp(-(near(P, x, y, z) / .055) ** 2))
    return B


def relief(M, C, r, x=-2.98, S=1., deep=.60, back=.55, h=.0125, most=20000):
    """Lies on the limb with the middle line C and the thickness r, chest at x."""
    from wall_lib import noise
    D = deep * S; o = np.argsort(C[:, 0]); cx, cy, cz, cr = C[o, 0], C[o, 1], C[o, 2], r[o]; top = lambda X: np.interp(X, cx, cy + .90 * cr); y = float(top(x)); g = lambda q: (float(top(x + S * q)) - y) / S
    def front(q, w): X, Y = x + S * q, y + S * w; i = np.argmin((C[:, 0] - X) ** 2 + (C[:, 1] - Y) ** 2); e = min(np.hypot(C[i, 0] - X, C[i, 1] - Y) / r[i], .98); return (C[i, 2] + .88 * r[i] * math.sqrt(1 - e * e) - back) / D
    v, q = seal(g, front, h).mesh(); a_, b_, c_ = (v[q[:, i]] for i in range(3)); f = np.cross(b_ - a_, c_ - a_); n = np.zeros_like(v); [np.add.at(n, q[:, i], f) for i in range(4)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    v = v + n * (.0070 * noise(v * 2.6, 1.) + .0036 * noise(v * 7.5 + 4, 1.) + .0020 * noise(v * [8., 24., 9.] + 7, 1.))[:, None]; v = np.stack([x + S * v[:, 0], y + S * v[:, 1], back + D * v[:, 2]], -1); q = q[(v[q][..., 2] > -.02).any(1)]; use = np.unique(q); new = np.full(len(v), -1); new[use] = np.arange(len(use)); M.apart = getattr(M, 'apart', []) + [(v[use], new[q], most)]
