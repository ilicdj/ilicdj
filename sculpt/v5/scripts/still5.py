"""Still life, third version. Strawberries and nothing else on the glasses, tumbling freely round them; a summer hat with a linen band, red poppies and a turned-up brim. All designs are our own."""
import still
from still4 import *
import sys; S4 = sys.modules["still4"]; draw_still = S4.still4

R_ = still.REGION
for k in ('leaf', 'blossom'): R_.pop(k, None)
R_.update({'berry': (1, (.560, .030, .034), .50), 'crown': (2, (.090, .235, .060), .60), 'seed': (3, (.860, .600, .230), .60), 'poppy': (4, (.600, .022, .016), .62), 'poppy_heart': (5, (.016, .018, .022), .70),
           'shard_berry': (6, (.560, .030, .034), .50), 'shard_seed': (7, (.860, .600, .230), .60), 'rear': (9, (.600, .400, .385), .55), 'band': (10, (.660, .560, .400), .88)})
still.COL.clear(); still.COL.update({**{k: q[1] for k, q in R_.items()}, 'glass': still.GLASS[0]}); still.ROUGH.clear(); still.ROUGH.update({**{k: q[2] for k, q in R_.items()}, 'glass': still.GLASS[1]})

# (angle round the glass, height, size, tilt): big and small, high and low, no row and no rhythm
FRUIT = ((-1.02, 3.02, .205, .35), (-.44, 2.62, .285, -.28), (.24, 3.10, .235, .22), (.86, 2.70, .265, .46), (-.92, 1.98, .235, -.50), (-.12, 1.72, .200, .62), (.52, 1.86, .290, -.18), (1.22, 1.78, .195, .12), (-.56, 1.14, .180, .15), (.98, 1.02, .165, -.40), (-1.38, 2.52, .200, .1), (1.38, 3.12, .180, -.2))


def strawberry(a):
    """Our berry: broad shoulders with a dip in the middle, one side fuller, a blunt tip."""
    s, c = np.sin(a), np.cos(a); return (1.02 + .10 * np.clip(s, 0, 1) * np.abs(c) ** .8 - .20 * np.clip(s, 0, 1) ** 6 - .10 * np.clip(-s, 0, 1) * np.abs(c) + .20 * np.clip(-s, 0, 1) ** 3 + .045 * c)


# the second glass was printed on another day
FRUIT2 = ((-1.20, 2.74, .230, -.2), (-.66, 3.10, .200, .42), (-.30, 2.36, .270, .18), (.30, 2.70, .215, -.52), (1.02, 3.08, .230, .1), (.74, 2.20, .250, .34), (1.34, 2.36, .180, -.3), (-.98, 1.62, .275, .25), (.08, 1.46, .235, -.22), (.86, 1.30, .205, .5), (-.40, .98, .165, -.45), (1.36, 1.52, .17, .2))
REAR = ((-.70, 1.62, .15, .3), (.20, 2.12, .17, -.4), (.66, 1.22, .14, .2)), ((-.62, 2.02, .16, -.2), (.40, 1.72, .15, .5), (.0, .84, .13, .1))


def berries(s, on, top, back):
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
    if back:                                                                          # the far side, seen through the glass: pale, a little higher
        lift = lambda u: 2 * RT * np.cos(u) * math.tan(math.radians(TILT)) * .92
        for u0, v0, k, rot in REAR[which]:
            c, t = math.cos(rot), math.sin(rot); a = np.linspace(0, 2 * pi, 44)[None]; q = np.linspace(0, 1, 5)[:, None]; r = strawberry(a) * k * q; X, Y = r * np.cos(a), r * np.sin(a); put('rear', u0 + (X * c - Y * t) / RT, v0 + X * t + Y * c + float(lift(u0)), .006 + .004 * (1 - q ** 2))


S4.garland = berries

# ------------------------------------------------------------------ hat
UP0 = 2.35                                                                            # where the brim is turned up (angle), over about a quarter of the round


def hat_point5(s, a):
    P = hat_point0(s, a).copy(); s, a = np.broadcast_arrays(np.asarray(s, float), np.asarray(a, float)); b = np.clip(s - 1, 0, 1); g = np.exp(-(GR(a - UP0) / .62) ** 2); r = np.hypot(P[..., 0], P[..., 2]) + 1e-9
    P[..., 1] += g * 1.35 * b ** 1.7; k = 1 - g * .20 * b ** 1.5; P[..., 0] *= k; P[..., 2] *= k                                                      # turned up and drawn in
    P[..., 1] += b ** 1.8 * .12 * np.sin(5 * a + .7) * (1 - g) - np.exp(-((GR(a - .9) / .5) ** 2 + ((s - .42) / .22) ** 2)) * .16                                      # soft from use, a dent in the crown
    return P


hat_point0 = S4.hat_point4; S4.hat_point4 = hat_point5


def poppy(M, xf, k, seed, turn=0.):
    """Four crumpled petals like wet paper, a dark heart, a ring of stamens."""
    rng = np.random.default_rng(seed)
    for j, (o, R, z) in enumerate(((0, 1.0, 0.), (pi, .96, .01), (pi / 2, .88, .07), (-pi / 2, .90, .08))):
        a = np.linspace(-1.12, 1.12, 46)[None]; q = np.linspace(.04, 1, 24)[:, None]; e = 1 + .07 * np.sin(a * 5 + seed + j) + .045 * np.sin(a * 13 + 2 * j) - .16 * np.abs(a / 1.12) ** 3; r = R * k * q * e; t = a + o + turn; fold = .055 * np.sin(a * 9 + seed * 1.3 + j) * q ** 1.5 + .030 * np.sin(a * 21 + j) * q ** 2; h = z + .34 * q ** 1.8 - .13 * q ** 5 + fold; acc(M, 'poppy').shell(np.stack([r * np.cos(t), r * np.sin(t), h * k], -1), .030 * k, xf)
    acc(M, 'poppy_heart').ball((0, 0, .17 * k), (.17 * k, .17 * k, .15 * k), xf, None, 18)
    for i in range(20): an = 2 * pi * i / 20 + rng.normal(0, .08); rr = k * rng.uniform(.27, .36); acc(M, 'poppy_heart').ball((rr * math.cos(an), rr * math.sin(an), k * .21), (.030 * k, .030 * k, .030 * k), xf, None, 8)


def hat5(M, xf):
    hat4_(M, xf); sg = 1
    for a, s, k, seed, lift in ((1.86, .93, .50, 3, .20), (1.32, .90, .40, 8, .16), (2.34, .92, .36, 5, .15), (1.36, 1.20, .30, 12, .34)):   # poppies tucked under the band, on the side that faces us
        p = hat_point5(s, a); c = p * [1, 0, 1]; n = c / np.linalg.norm(c) + np.array([0, .35 if s < 1 else 1.2, 0]); n /= np.linalg.norm(n); u = np.cross([0, 1, 0], n); u /= np.linalg.norm(u); v = np.cross(n, u); R = np.stack([u, v, n], -1); o = p + n * lift
        poppy(M, (lambda q, R=R, o=o: xf(np.asarray(q, float) @ R.T + o)), k * 1.15, seed, seed * .7)


hat4_ = S4.hat4; S4.hat4 = hat5
STILL5 = {'still': (draw_still, 20.4, 13.0, 56000, dict(ground=still_ground4, paddle=.12, lost=((-9.4, -5.6, 1.1, .6), (9.0, -5.9, 1.0, .6))))}
