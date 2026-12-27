"""Still life, fourth version. Strawberries only round the upper part of the glasses, clear glass below; a straw hat with a creased crown, a turned-up brim and one plain red ribbon, nothing else on it. All designs are our own."""
import still
from still4 import *
import sys; S4 = sys.modules["still4"]; draw_still = S4.still4

R_ = still.REGION
for k in ('leaf', 'blossom', 'rear'): R_.pop(k, None)
R_.update({'berry': (1, (.560, .030, .034), .50), 'crown': (2, (.090, .235, .060), .60), 'seed': (3, (.860, .600, .230), .60), 
           'shard_berry': (6, (.560, .030, .034), .50), 'shard_seed': (7, (.860, .600, .230), .60), 'band': (10, (.520, .020, .022), .78)})
still.COL.clear(); still.COL.update({**{k: q[1] for k, q in R_.items()}, 'glass': still.GLASS[0]}); still.ROUGH.clear(); still.ROUGH.update({**{k: q[2] for k, q in R_.items()}, 'glass': still.GLASS[1]})

# (angle round the glass, height, size, tilt): large and small ones by turns, only between 71 and 94 % of the height, clear glass below
FRUIT = ((-1.42, 3.10, .250, .16), (-1.02, 3.32, .135, -.40), (-.66, 3.06, .285, -.22), (-.24, 2.90, .140, .38), (.12, 3.14, .265, .20), (.52, 3.33, .130, -.18), (.86, 3.05, .280, -.12), (1.26, 2.92, .140, .30), (1.52, 3.16, .240, .10))


def strawberry(a):
    """Our berry: broad shoulders with a dip in the middle, one side fuller, a blunt tip."""
    s, c = np.sin(a), np.cos(a); return (1.02 + .10 * np.clip(s, 0, 1) * np.abs(c) ** .8 - .20 * np.clip(s, 0, 1) ** 6 - .10 * np.clip(-s, 0, 1) * np.abs(c) + .20 * np.clip(-s, 0, 1) ** 3 + .045 * c)


# the second glass left the same workshop, but the hand that printed it was not the same
FRUIT2 = ((-1.46, 3.18, .225, -.10), (-1.10, 2.92, .140, .32), (-.74, 3.12, .280, .20), (-.32, 3.34, .125, -.25), (.02, 3.05, .260, -.24), (.44, 3.20, .200, .2), (.88, 3.02, .270, .12), (1.24, 3.32, .130, -.35), (1.50, 3.04, .250, -.15))


def berries(s, on, top, back):                                                        # nothing is painted on the far side any more
    which = int(float(top(np.array(.75))) < HT - .1)                                  # the broken one
    K = lambda u, y: np.minimum(y, top(u) - .012)
    def put(key, u, y, l): acc(s, key).grid(on(u, K(u, y), l))
    for i, (u0, v0, k, rot) in enumerate((FRUIT, FRUIT2)[which]):
        if float(top(np.array(u0))) < v0 - .55 * k: continue                          # this one went with the piece that broke out
        c, t = math.cos(rot), math.sin(rot); P = lambda X, Y: (u0 + (X * c - Y * t) / RT, v0 + X * t + Y * c); a = np.linspace(0, 2 * pi, 64)[None]; q = np.linspace(0, 1, 12)[:, None]; r = strawberry(a) * k * q; put('berry', *P(r * np.cos(a), r * np.sin(a)), .006 + .034 * k / .25 * (1 - q ** 2.2))
        for j in range(5):                                                            # a small cap that sits on the berry
            an = pi / 2 + (j - 2) * .62 + .1 * math.sin(i * 3 + j); L = k * (.46 if j % 2 else .56); w = k * .125; g = np.linspace(0, 1, 14)[:, None]; v = np.linspace(-1, 1, 5)[None]; W = w * np.sin(pi * np.clip(g, .02, 1) ** .72) ** .9 + .003; b = an + (.9 if j < 2 else -.9 if j > 2 else 0) * g; x0, y0 = L * g * np.cos(b), k * .80 + L * g * np.sin(b) * (.34 if j != 2 else .62) - .10 * k * g; put('crown', *P(x0 - W * v * np.sin(b), y0 + W * v * np.cos(b)), .040 + .010 * (1 - v ** 2))
        n = int(8 + 40 * k)
        for j in range(n):
            an, rr = j * 2.39996, .80 * math.sqrt((j + .7) / n); x0, y0 = rr * k * strawberry(np.array(an)) * math.cos(an), rr * k * strawberry(np.array(an)) * math.sin(an) - .04 * k
            if y0 > .62 * k: continue
            g = np.linspace(0, 2 * pi, 10)[None]; q = np.linspace(0, 1, 4)[:, None]; put('seed', *P(x0 + .0085 * q * np.cos(g), y0 + .0145 * q * np.sin(g)), .010 + .034 * k / .25 * (1 - rr ** 2.2) + .007 * (1 - q ** 2))


S4.garland = berries

# ------------------------------------------------------------------ hat
UP0 = 2.35                                                                            # where the brim is turned up (angle), over about a quarter of the round


def hat_point6(s, a):
    """A crown pressed by hand: higher sides, a crease along the top, a dent on either side of its front."""
    P = hat_point0(s, a).copy(); s, a = np.broadcast_arrays(np.asarray(s, float), np.asarray(a, float)); t = np.clip(s, 0, 1); b = np.clip(s - 1, 0, 1); q = t * pi / 2
    r0 = CR4 * np.sin(q) ** .80; r1 = CR4 * np.sin(q) ** .58 * (1 - .10 * np.cos(q)); k = np.where(b > 0, 1, (r1 + 1e-9) / (r0 + 1e-9)); P[..., 0] *= k; P[..., 2] *= k
    X = P[..., 0] * math.cos(FRONT) + P[..., 2] * math.sin(FRONT); Y = -P[..., 0] * math.sin(FRONT) + P[..., 2] * math.cos(FRONT); up = sstep(.86, .30, t)                                  # along the crease, and across it
    P[..., 1] -= up * (.56 * np.exp(-(Y / .56) ** 2) * sstep(-1.75, -.9, X) + .20 * sstep(-.4, 1.5, X))
    for sd in (-1, 1): g = np.exp(-(((X - .92) / .52) ** 2 + ((Y - sd * .92) / .40) ** 2)) * sstep(.95, .70, t) * sstep(.10, .35, t); P[..., 0] -= g * .34 * (math.cos(FRONT) * .3 - sd * math.sin(FRONT)); P[..., 2] -= g * .34 * (math.sin(FRONT) * .3 + sd * math.cos(FRONT))
    g = np.exp(-(GR(a - UP0) / .62) ** 2); P[..., 1] += g * 1.35 * b ** 1.7; k = 1 - g * .20 * b ** 1.5; P[..., 0] *= k; P[..., 2] *= k                       # turned up and drawn in
    P[..., 1] += b ** 1.8 * .12 * np.sin(5 * a + .7) * (1 - g); return P                                                                              # soft from use


FRONT = 1.05; hat_point0 = S4.hat_point4; S4.hat_point4 = hat_point6
STILL6 = {'still': (draw_still, 20.4, 13.0, 56000, dict(ground=still_ground4, paddle=.12, lost=((-9.4, -5.6, 1.1, .6), (9.0, -5.9, 1.0, .6))))}
