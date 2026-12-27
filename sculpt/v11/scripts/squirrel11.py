"""The squirrel that has found the best place on the tree. It lies on its back along the rising bough, head uphill on the right, one paw behind its head, the other on its belly, ankles crossed, the tail behind it.
Built from distances, see Body in sculpt/v8/scripts/frogs7.py. The animal of version 8 (squirrel7.py) sat upright in the same place; head, paws and scale are its own.
It is laid out on level ground, x along the branch towards the head, y up from the bark, z towards the viewer, and then bent along the real bough."""
import math, os, sys
sys.dont_write_bytecode = True; ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path[:0] = [os.path.join(ROOT, 'v8', 'scripts'), os.path.join(ROOT, 'v6', 'scripts')]
import numpy as np
from frogs7 import Body, curve, step
from squirrel7 import tail as brush
from eyes11 import draw, eye, seen, sink, skin

unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
ramp = lambda n, *q: np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(q)), q)


def arm(B, P, r, k):
    """A limb through a few points whose thickness changes evenly."""
    C = curve(P, 24); B.limb(C, ramp(len(C), *r), k)


def paw(B, wrist, tips, r, k=.010, palm=1.5):
    """A small hand: a palm and slender fingers that bend."""
    wrist = np.asarray(wrist, float); tips = np.asarray(tips, float); m = wrist + (tips.mean(0) - wrist) * .28; B.egg(m, (r * palm, r * palm, r * 1.05), .026)
    for t in tips: B.limb(curve([m, (m + t) / 2 + [0, 0, r * .40], t], 5), np.linspace(r * .70, r * .46, 11), k)


def foot(B, heel, toe, side, r=.066):
    """A long hind foot from the heel to the ball, and five toes. side: direction across it."""
    heel, toe, side = (np.asarray(q, float) for q in (heel, toe, side)); d = toe - heel; b = heel + d * .60; B.egg(heel, (r * .98, r * .92, r * .98), .02); C = curve([heel, heel + d * .32 + [0, 0, .012], b], 16); B.limb(C, ramp(len(C), r * .84, r * .86, r * 1.06), .024)
    for o, q in ((-1.0, .80), (-.52, .97), (0., 1.03), (.52, .98), (1.0, .78)): t = heel + d * q + side * o * r * 1.02; C = curve([b + side * o * r * .58, (b + t) / 2 + side * o * r * .10 + [0, 0, .020], t, t + d * .055 - [0, 0, .034]], 7); B.limb(C, ramp(len(C), r * .46, r * .40, r * .33, r * .12), .012)


def squirrel(h=.0098):
    B = Body(h, (-1.66, -.42, -.74), (2.22, 2.62, .98))
    brush(B, curve([(.02, .20, -.18), (-.22, .30, -.25), (-.44, .66, -.28), (-.50, 1.14, -.27), (-.34, 1.62, -.24), (.02, 1.95, -.20), (.42, 1.95, -.16), (.63, 1.68, -.12), (.52, 1.42, -.08)], 40), np.interp(np.linspace(0, 1, 321), [0, .10, .24, .42, .58, .72, .84, .92, 1], [.14, .24, .33, .395, .405, .370, .295, .210, .085]), .05); tail = B.d.copy(); B.d[:] = 9.
    for a in range(3): tail = (np.roll(tail, 1, a) + 2 * tail + np.roll(tail, -1, a)) / 4                                                                                # soft edges on the tufts
    fur = lambda P, r=.060, k=.034: B.limb(curve(P, 6), np.linspace(r, .010, 6 * (len(P) - 1) + 1), k)                                                                # a pointed lock
    # ---------------------------------------------------------- the body on its back, rolled a little towards us: short, round and soft. Hips and shoulders lie on the wood
    roll = math.radians(42); belly = np.array([0, math.cos(roll), math.sin(roll)])
    B.egg((-.02, .365, .00), (.430, .385, .375), 0); B.egg((.32, .405, .02), (.42, .375, .365), .16); B.egg((.66, .385, .02), (.36, .330, .315), .16); B.egg(np.array([.24, .37, .02]) + belly * .185, (.420, .325, .320), .18)                    # hips, waist, ribs, a full soft belly
    arm(B, [(.78, .38, .02), (1.02, .42, .05), (1.18, .45, .08)], (.290, .275, .270), .14)                                                                              # a thick furry neck, chin a little lifted
    # ---------------------------------------------------------- the far arm: up past the cheek, elbow out, the paw under the head like a pillow
    arm(B, [(.86, .50, -.12), (1.00, .78, -.18), (1.130, 1.015, -.18)], (.175, .150, .108), .07); B.egg((1.140, 1.025, -.18), (.112, .108, .102), .03); arm(B, [(1.140, 1.020, -.18), (1.38, .70, -.27), (1.50, .20, -.14)], (.108, .100, .080), .016)
    paw(B, (1.52, .135, -.04), ((1.680, .235, .190), (1.728, .165, .215), (1.718, .098, .225), (1.655, .045, .220)), .064, .020); fur([(1.06, .94, -.15), (.985, 1.00, -.14), (.955, 1.07, -.14)])
    # ---------------------------------------------------------- the head: round, with full cheeks and a short muzzle. The crown points uphill, the nose to us and up to the left
    C = np.array([1.335, .510, .120]); lift = math.radians(37); up = np.array([math.cos(lift), math.sin(lift), 0.]); out = np.array([-math.sin(lift), math.cos(lift), 0.]); face = math.radians(44); f = unit(math.cos(face) * np.array([0, 0, 1.]) + math.sin(face) * out - .06 * up); u = unit(up - f * (up @ f)); l = np.cross(u, f); l = l if l[2] > 0 else -l       # l: towards the near cheek
    at = lambda q, b, c=0.: C + q * f + b * u + c * l
    B.egg(C, (.335, .325, .325), .12); B.egg(at(.06, .07), (.290, .285, .285), .06); [B.egg(at(.095, -.120, s * .165), (.215, .210, .200), .08) for s in (1, -1)]; B.egg(at(-.12, -.18), (.29, .27, .26), .12)
    B.egg(at(.262, -.090), (.160, .150, .160), .09); B.egg(at(.352, -.092), (.108, .098, .108), .07); B.egg(at(.215, -.190), (.110, .085, .105), .08); B.egg(at(.448, -.050), (.038, .035, .045), .012)                                       # a short muzzle, a chin that lies back, the nose
    for b, m in ((-.06, .19), (-.15, .22), (-.24, .19)): fur([at(.03, b + .02, .235), at(-.08, b - .02, .275), at(-.02 - m * .80, b - .085, .245)], .066)               # fur of the cheek, brushed back
    # ears: broad at the foot, with the long tufts of a red squirrel. The far one stands up, the near one is tilted back
    for s, E in ((-1, [at(-.03, .205, -.150), at(-.035, .310, -.190), at(-.050, .405, -.215), at(-.060, .465, -.225)]), (1, [at(-.05, .190, .165), at(-.125, .275, .225), at(-.215, .335, .275), at(-.280, .365, .300)])):
        E = curve(E, 7); B.limb(E, np.interp(np.linspace(0, 1, 22), [0, .4, .75, 1], [.115, .142, .100, .040]), .05); o = unit((f if s < 0 else .8 * f + .6 * u) * [1, 1, 1.6]); e = E[3:16] + o * .120; w, x, y, z = B.box(e.min(0) - .16, e.max(0) + .16); d = np.min([np.sqrt((x - q[0]) ** 2 + (y - q[1]) ** 2 + (z - q[2]) ** 2) for q in e], 0); sink(B, w, d - .070, .024)      # a soft hollow
        a = E[-1]; d = unit(E[-1] - E[-6]); g = np.cross(d, f); [B.limb(curve([a - d * .10 + g * o_ * .5, a + d * .07 + g * o_ * .8, a + d * q + g * o_ * 1.05], 6), np.linspace(.054, .010, 13), .044) for o_, q in ((-.044, .17), (.0, .25), (.040, .18))]
    # half-open eyes under a heavy lid, looking out along the branch and at whoever comes by; a mouth that hardly smiles
    for s in (1, -1): n = unit(.74 * f + s * (.67 if s > 0 else .45) * l + .05 * u); e = skin(B, at(.215, .062, s * (.176 if s > 0 else .150))); eye(B, e, seen(n, s * l, u), .100, .020, .088, (-.006, .0), .94, .05, (.014, .024, .028) if s > 0 else (.006, .012, .016), (.006, .009) if s > 0 else (.004, .006), .040, .40 if s > 0 else .20, (-.026, .000, .019), .016, .045)
    draw(B, curve([at(.415, -.140, -.010), at(.400, -.158, .035), at(.345, -.166, .085), at(.290, -.148, .122)], 8), .020, .0165, .05); draw(B, curve([at(.445, -.084), at(.425, -.138)], 6), .016, .0150, .05)       # one corner lies a little higher
    # ---------------------------------------------------------- the near arm lies along the side, the paw rests on the belly
    B.egg((.78, .43, .17), (.225, .205, .200), .10); arm(B, [(.78, .42, .25), (.68, .32, .37), (.55, .300, .44)], (.165, .145, .118), .06); B.egg((.545, .302, .440), (.118, .112, .104), .03); arm(B, [(.545, .304, .440), (.43, .44, .485), (.345, .560, .475)], (.114, .094, .074), .016)
    paw(B, (.335, .575, .470), ((.195, .600, .455), (.190, .655, .425), (.212, .710, .390), (.270, .748, .360)), .064, .018); fur([(.60, .27, .43), (.66, .20, .44), (.735, .165, .43)], .056)
    # ---------------------------------------------------------- legs: big round haunches, short shins, long feet. The near one is stretched out along the bark, the far one has its knee up and crosses it at the ankle
    B.egg((-.12, .330, .20), (.385, .325, .245), .07, 0, 6); arm(B, [(-.18, .31, .24), (-.46, .245, .33), (-.64, .205, .35)], (.300, .225, .150), .06); arm(B, [(-.64, .205, .35), (-.86, .170, .33), (-1.04, .145, .31)], (.148, .112, .084), .024); foot(B, (-1.075, .115, .31), (-1.215, .620, .345), (.96, .25, .12), .084)
    B.egg((-.08, .53, -.03), (.330, .315, .250), .09); arm(B, [(-.08, .55, -.01), (-.23, .74, .04), (-.35, .865, .09)], (.290, .250, .165), .07); B.egg((-.360, .875, .095), (.164, .158, .145), .03); arm(B, [(-.365, .870, .100), (-.54, .64, .26), (-.715, .385, .410)], (.156, .120, .084), .022); foot(B, (-.740, .330, .425), (-.875, .830, .460), (.96, .25, .10), .084)
    for P in ([(-.44, .20, .42), (-.55, .10, .44), (-.66, .055, .43)], [(-.30, .15, .42), (-.40, .055, .44), (-.50, .010, .42)], [(-.40, .96, .10), (-.49, 1.00, .10), (-.565, .985, .10)], [(-.46, .84, .16), (-.565, .855, .17), (-.64, .825, .18)]): fur(P)                                                            # at the back of the haunch and on the knee
    # ---------------------------------------------------------- fur: a few soft pointed locks on the chest, long soft ones down the belly
    for q in (((1.00, .58, .26), (.88, .640, .31), (.76, .645, .33)), ((.97, .48, .33), (.86, .535, .38), (.75, .540, .39)), ((1.02, .68, .15), (.90, .74, .19), (.78, .745, .21))): fur(q, .084, .040)
    B.press((-.05, .30, .05), (.74, 1.0, .70), lambda x, y, z: .0060 * step(.10, .24, z) * step(.00, .18, x) * step(.68, .50, x) * np.sin((y * .74 + z * .60) * 32 + 2.2 * np.sin(x * 6)) * step(.48, .62, y))
    body = B.d; B.d = np.minimum(body, tail); return B


def bough():
    """The bough of version 8: middle line and thickness, without the rest of the scene."""
    import scenes7; got = []
    class Stop(Exception): pass
    class Only(scenes7.Wood):
        def limb(s, *a, **k): got.append(super().limb(*a, **k)); raise Stop
    was = scenes7.Wood; scenes7.Wood = Only
    try: scenes7.bough(scenes7.Clay())
    except Stop: pass
    finally: scenes7.Wood = was
    return got[0]


def mesh(C, r, x=.70, S=.98, deep=.58, back=.36, press=.055, h=.0098, face=(1.26, .56)):
    """Along the bough with the middle line C and the thickness r, hips at x. deep is that of version 8, S a little larger because it lies down. press: how far it has settled into the bark."""
    from wall_lib import noise
    up = C[:, 1] > 1.2; X, Y = C[up, 0], C[up, 1] + .93 * r[up]; o = np.argsort(X); X, Y = X[o], Y[o]; gx = np.linspace(-3, 5, 1601); gy = np.interp(gx, X, Y); k = np.ones(81) / 81; gy = np.convolve(np.pad(gy, 40, 'edge'), k, 'valid'); s = np.r_[0, np.cumsum(np.hypot(np.diff(gx), np.diff(gy)))]; s -= np.interp(x, gx, s); a = np.convolve(np.pad(np.arctan2(np.gradient(gy), np.gradient(gx)), 120, 'edge'), np.ones(241) / 241, 'valid')
    v, q = squirrel(h).mesh(); a_, b_, c_ = (v[q[:, i]] for i in range(3)); f = np.cross(b_ - a_, c_ - a_); n = np.zeros_like(v); [np.add.at(n, q[:, i], f) for i in range(4)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; calm = step(.44, .32, np.linalg.norm(v[:, :2] - list(face), axis=1))[:, None]
    v = v + n * (.0050 * noise(v * 3.4, 1.) + .0028 * noise(v * 9. + 4, 1.) + .0022 * noise(v * [9., 26., 9.] + 7, 1.))[:, None] * (1 - .6 * calm); t = S * v[:, 0]; m = S * v[:, 1] - press; px, py, an = np.interp(t, s, gx), np.interp(t, s, gy), np.interp(t, s, a)
    v = np.stack([px - m * np.sin(an), py + m * np.cos(an), back + deep * S * v[:, 2]], -1); q = q[(v[q][..., 2] > -.02).any(1)]; use = np.unique(q); new = np.full(len(v), -1); new[use] = np.arange(len(use)); return v[use], new[q]
