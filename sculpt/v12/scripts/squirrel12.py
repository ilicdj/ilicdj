"""The squirrel, fast asleep. It lies on its back on the rising bough, head uphill on the right, and enjoys the warmth of the wood: eyes closed, both paws where they fell, legs loose, the tail along the bark.
It is meant to be found on a second look, so it is low, close to the wood and about 85 % as large as the one in sculpt/v11/scripts/squirrel11.py, whose hands, feet and way onto the bough it uses.
Laid out on level ground, x along the branch towards the head, y up from the bark, z towards the viewer, and then bent along the real bough."""
import math, os, sys
sys.dont_write_bytecode = True; ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path[:0] = [os.path.join(ROOT, v, 'scripts') for v in ('v11', 'v8', 'v6')]
import numpy as np
from frogs7 import Body, curve, step
from squirrel7 import tail as brush
import squirrel11
from squirrel11 import arm, bough, foot, paw, unit
from eyes11 import draw, seen, sink, skin


def shut(B, e, M, W, sag, depth, wide):
    """A closed eye: the lid lies over the ball in one calm curve, and a fine line shows where it ends. No opening. M: see `seen` in eyes11.py. The middle of the line lies lower than its ends."""
    to = lambda p, q: np.array([*(np.asarray(e, float)[:2] + M @ np.array([p, q])), 0.]); P = np.linspace(-1, 1, 21); draw(B, [to(W * p, -sag * (1 - p * p)) for p in P], depth, wide, .05)


def squirrel(h=.0098):
    B = Body(h, (-2.02, -.42, -.74), (1.98, 1.30, .98))
    # ---------------------------------------------------------- the tail lies along the bark beside the legs; only its tip curls up a little, towards the feet
    brush(B, curve([(.04, .20, -.16), (-.30, .27, -.22), (-.72, .30, -.22), (-1.14, .30, -.18), (-1.48, .34, -.12), (-1.68, .50, -.06), (-1.62, .70, -.02), (-1.45, .74, .00)], 45), np.interp(np.linspace(0, 1, 316), [0, .12, .30, .50, .68, .80, .90, 1], [.14, .23, .285, .300, .270, .210, .145, .060]), .05); tail = B.d.copy(); B.d[:] = 9.
    for a in range(3): tail = (np.roll(tail, 1, a) + 2 * tail + np.roll(tail, -1, a)) / 4                                                                                # soft edges on the tufts
    fur = lambda P, r=.060, k=.034: B.limb(curve(P, 6), np.linspace(r, .010, 6 * (len(P) - 1) + 1), k)                                                                # a pointed lock
    # ---------------------------------------------------------- the body has given way to its own weight: flat on the wood below, a soft round belly above
    roll = math.radians(36); belly = np.array([0, math.cos(roll), math.sin(roll)])
    B.egg((-.02, .315, .00), (.420, .345, .380), 0); B.egg((.32, .335, .02), (.44, .345, .385), .18); B.egg((.66, .315, .02), (.38, .305, .340), .18); B.egg(np.array([.24, .30, .02]) + belly * .150, (.430, .315, .330), .20)                    # hips, waist, ribs, belly
    arm(B, [(.76, .31, .02), (1.00, .30, .05), (1.18, .31, .07)], (.285, .270, .275), .16)                                                                              # the neck is loose and lies on the bark as well
    # ---------------------------------------------------------- the head lies back on the wood. The crown points uphill, the nose up and a little to us
    C = np.array([1.315, .345, .105]); lift = math.radians(6); up = np.array([math.cos(lift), math.sin(lift), 0.]); out = np.array([-math.sin(lift), math.cos(lift), 0.]); face = math.radians(30); f = unit(math.cos(face) * np.array([0, 0, 1.]) + math.sin(face) * out - .08 * up); u = unit(up - f * (up @ f)); l = np.cross(u, f); l = l if l[2] > 0 else -l       # l: towards the near cheek
    at = lambda q, b, c=0.: C + q * f + b * u + c * l
    B.egg(C, (.335, .325, .325), .12); B.egg(at(.06, .07), (.290, .285, .285), .06); [B.egg(at(.100, -.120, s * .170), (.225, .220, .210), .08) for s in (1, -1)]; B.egg(at(-.12, -.18), (.29, .26, .26), .12)                           # full cheeks
    B.egg(at(.262, -.088), (.158, .150, .160), .09); B.egg(at(.348, -.090), (.106, .098, .108), .07); B.egg(at(.210, -.190), (.110, .085, .105), .08); B.egg(at(.442, -.048), (.038, .035, .045), .012)                                       # a short muzzle, a chin that lies back, the nose
    for b, m in ((-.08, .18), (-.18, .20)): fur([at(.03, b + .02, .240), at(-.08, b - .02, .280), at(-.02 - m * .80, b - .070, .250)], .062, .040)
    # ears: loose, both fallen back along the wood
    for s, E in ((-1, [at(-.05, .185, -.165), at(-.100, .275, -.215), at(-.175, .350, -.250), at(-.235, .390, -.262)]), (1, [at(-.06, .185, .170), at(-.120, .270, .230), at(-.195, .335, .275), at(-.255, .370, .295)])):
        E = curve(E, 7); B.limb(E, np.interp(np.linspace(0, 1, 22), [0, .4, .75, 1], [.108, .132, .094, .038]), .05); o = unit((.8 * f + .6 * u) * [1, 1, 1.6]); e = E[3:16] + o * .115; w, x, y, z = B.box(e.min(0) - .16, e.max(0) + .16); d = np.min([np.sqrt((x - q[0]) ** 2 + (y - q[1]) ** 2 + (z - q[2]) ** 2) for q in e], 0); sink(B, w, d - .064, .024)      # a soft hollow
        a = E[-1]; d = unit(E[-1] - E[-6]); g = np.cross(d, f); [B.limb(curve([a - d * .10 + g * o_ * .5, a + d * .06 + g * o_ * .8, a + d * q + g * o_], 6), np.linspace(.050, .010, 13), .044) for o_, q in ((-.036, .12), (.0, .18), (.034, .12))]
    # eyes closed. The ball still shows under the lid, a fine line lies where the lid ends. A small mouth at rest
    for s in (1, -1):
        c = at(.200, .060, .165 if s > 0 else -.118); n = unit(.74 * f + (.55 if s > 0 else -.22) * l + .05 * u); B.egg(c, (.098, .098, .098), .045); e = skin(B, c + n * .098); shut(B, e, seen(n, s * l, u), .104 if s > 0 else .084, .040, .036 if s > 0 else .028, .0185)
    draw(B, curve([at(.440, -.082), at(.425, -.128)], 6), .016, .0150, .05); draw(B, curve([at(.408, -.148, -.050), at(.414, -.156, -.024), at(.414, -.151, .0), at(.412, -.156, .028), at(.398, -.147, .066)], 7), .018, .0155, .05)
    # ---------------------------------------------------------- both arms lie where they fell: the far paw on the chest, the near one a little lower on the belly
    arm(B, [(.86, .42, -.16), (.78, .56, -.24), (.71, .63, -.14)], (.150, .130, .105), .06); arm(B, [(.71, .63, -.14), (.69, .660, .02), (.665, .610, .20)], (.108, .090, .072), .020); paw(B, (.660, .590, .235), ((.560, .545, .345), (.590, .490, .385), (.645, .460, .400), (.705, .475, .385)), .062, .020)
    B.egg((.78, .34, .20), (.220, .190, .200), .11); arm(B, [(.78, .33, .27), (.66, .235, .39), (.52, .215, .45)], (.158, .138, .112), .06); B.egg((.515, .217, .450), (.112, .106, .100), .03); arm(B, [(.515, .219, .450), (.40, .310, .500), (.295, .395, .505)], (.108, .090, .072), .018)
    paw(B, (.285, .405, .502), ((.155, .400, .490), (.140, .450, .470), (.158, .505, .445), (.215, .550, .420)), .062, .020)
    # ---------------------------------------------------------- legs: haunches that have fallen open, a gentle bend, one foot a little beyond the other
    B.egg((-.12, .275, .20), (.375, .280, .255), .08, 0, 4); arm(B, [(-.18, .28, .25), (-.40, .325, .36), (-.56, .315, .40)], (.270, .205, .145), .07); arm(B, [(-.56, .315, .40), (-.72, .230, .40), (-.855, .150, .39)], (.142, .108, .080), .030); foot(B, (-.885, .130, .39), (-1.215, .385, .425), (.55, .80, .15), .080)
    B.egg((-.08, .37, -.03), (.330, .270, .250), .10); arm(B, [(-.10, .40, .00), (-.34, .500, .08), (-.52, .490, .14)], (.265, .205, .145), .07); arm(B, [(-.52, .490, .14), (-.76, .385, .20), (-.965, .290, .23)], (.142, .108, .080), .030); foot(B, (-1.000, .270, .235), (-1.330, .540, .270), (.55, .80, .15), .080)
    for q in (((.98, .50, .22), (.88, .545, .27), (.79, .545, .30)), ((.97, .42, .31), (.88, .455, .36), (.79, .455, .38))): fur(q, .078, .044)                                                                                                    # two soft locks under the chin
    B.press((-.05, .20, .05), (.70, .90, .72), lambda x, y, z: .0055 * step(.10, .24, z) * step(.00, .18, x) * step(.62, .46, x) * np.sin((y * .80 + z * .60) * 32 + 2.2 * np.sin(x * 6)) * step(.38, .52, y))
    body = B.d; B.d = np.minimum(body, tail); return B


def mesh(C, r, x=.745, S=.833, press=.060, h=.0098):
    """Bent along the bough as in squirrel11.mesh. 85 % of its size, about the place where the body touches the wood."""
    was = squirrel11.squirrel; squirrel11.squirrel = squirrel
    try: return squirrel11.mesh(C, r, x=x, S=S, press=press, h=h, face=(1.30, .55))
    finally: squirrel11.squirrel = was
