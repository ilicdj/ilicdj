"""Version 9. Two scenes, each still the one of sculpt/v6/scripts with one thing changed.

    vscode9   the lower left arm of the logo. It was there all along, but its ribbon sloped into the wall behind the crossing.
    dash9     branch, leaves, bird and the refresh sign as they were. The five dashboard signs are gone; a seal and a whale live there now."""
import os, sys
sys.dont_write_bytecode = True; ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path[:0] = [os.path.join(ROOT, 'v8', 'scripts'), os.path.join(ROOT, 'v6', 'scripts')]
import scenes, scenes4
from scenes4 import *
from scenes4 import DF
from scenes import inlay, Bough, tuft
from birds5 import wren
import seal9, whale9


# ------------------------------------------------------------------ the logo
def soften(P, n=3):
    """Rounds the corners of an open line, ends stay."""
    P = np.asarray(P, float)
    for _ in range(n): a, b = P[:-1], P[1:]; P = np.vstack([P[:1], np.stack([.75 * a + .25 * b, .25 * a + .75 * b], 1).reshape(-1, 2)[1:-1], P[-1:]])
    return P


def vscode9(M):
    """As scenes.vscode. Only the first of the three pieces is different: past the crossing the rear ribbon no longer sinks away, it runs on at an even height and ends in the tip of the logo."""
    M.as_(.75, .9); x = trs(.1, .1, .05, rx=3, ry=-9, rz=-3); k = .052; f = lambda P: [((a - 50) * k, (50 - b) * k) for a, b in P]
    out = lambda X, Y, h: x(np.stack([X, Y, h + 0 * X], -1))[..., 2]; per = float(out(np.zeros(1), np.zeros(1), 1.)[0] - out(np.zeros(1), np.zeros(1), 0.)[0])                                  # how far a point stands out of the wall, and what one unit of h adds to that

    def rear(X, Y):
        h = .30 + .055 * X; z = out(X, Y, h); s = -X                                     # s grows towards the lower left tip
        under = (X + 2.54) * -.671 + (Y - .738) * -.741                                  # distance from the edge of the front ribbon, outwards
        run = .180 + .09 * (.64 * X - .77 * Y + .64) + .02 * sstep(1.4, 2.4, s) - .050 * np.exp(-(under / .13) ** 2)                                # level along its length and leaning a little towards the light like its upper half; a crease where it comes out from behind the front one
        t = np.clip(.5 + .5 * (run - z) / .06, 0, 1); lifted = z * (1 - t) + run * t + .06 * t * (1 - t); return h + (lifted - z) * sstep(.35, .75, s) / per
    tip = soften([(20, 69.4), (12.4, 75.2), (8.2, 75.4), (1.4, 69.2), (1.2, 64.2), (8, 58.3)]); inlay(M, f([(71, 1), (75, 4), (75, 27.5), *tip]), rear, (.04, .18), x, 2)
    inlay(M, f([(1.2, 35.8), (1.4, 30.8), (8.2, 24.6), (12.4, 24.8), (75, 72.5), (75, 96), (71, 99)]), lambda X, Y: .46 + .02 * X - .02 * Y, (.04, .20), x, 6)
    inlay(M, f([(70.5, .8), (75.5, 1.1), (96, 11), (99.5, 17), (99.5, 83), (96, 89), (75.5, 98.9), (70.5, 99.2), (75, 94), (75, 6)]), lambda X, Y: .66 + .10 * (X - 1.8) + .02 * Y, (.05, .26), x, 9); M.as_()
    B = Bough(M, 19, [(.3, .1, 2.4, 2.3)], (4.8, 4.6)); C, r = B.main([(4.9, -3.9, .0), (3.6, -3.3, .24), (1.9, -3.25, .28), (.2, -2.75, .24), (-1.6, -2.85, .20), (-3.4, -2.2, .10), (-4.4, -1.1, .02)], .34, .045, rough=.8)
    B.fork(C, r, .30, 1, 2.0, .6, .8, -.7, .04, 3, 1); B.fork(C, r, .66, -1, 1.8, .7, 1.0, -.8, .20, 3, 0); B.fork(C, r, .16, -1, 2.4, .6, 1.1, -.9, .25, 3, 0); tuft(M, C[-3], 130, 3, .9, 4, True)


# ------------------------------------------------------------------ the branch with its two animals
GONE = ('dashboard', 'column', 'pie', 'sliders', 'filter')


def dash9(M, fine=1.):
    """scenes4.dash draws everything. The five signs are simply not laid down, the bird is the wren of version 6, and the main limb is remembered for the seal."""
    limbs = []; old = scenes4.sign, scenes4.bird4, scenes4.spray
    scenes4.sign = lambda M, name, *a, **k: None if name in GONE else old[0](M, name, *a, **k); scenes4.bird4 = lambda M, p, s, d, tilt, seed, z: wren(M, p, s * 1.12, d, z)
    scenes4.spray = lambda M, C, r, *a, **k: (limbs.append((C, r)), old[2](M, C, r, *a, **k))[1]
    try: scenes4.dash(M)
    finally: scenes4.sign, scenes4.bird4, scenes4.spray = old
    C, r = limbs[0]; seal9.relief(M, C, r, h=.0115 * fine); whale9.relief(M, -1.82, -2.98, h=.0125 * fine)


def ground9(x, y): return scenes4.dash_ground(x, y) - DF(x, y)                           # the swell under the branch stays; the three pulls of the spatula that ran round the signs do not


LOST = tuple(q for q in scenes4.SCENES4['dash'][4]['lost'] if q[:2] not in ((-5.7, 5.2), (-3.0, -5.2), (6.5, -3.3)))        # those three pressed corners of signs into the wall
SCENES9 = {'vscode': (vscode9, *scenes.SCENES['vscode'][1:3], 25500, {}), 'dash': (dash9, *scenes4.SCENES4['dash'][1:3], 58000, dict(ground=ground9, lost=LOST))}
