"""blender -b --factory-startup -P corner.py -- <out.png> [pixels per unit] [samples]
404: the corner of the fresco that was never finished. A piece of the surface has chipped off, underneath a branch goes on as the
sculptor's wire drawing, and the wren leans over the break to see what is going on down there."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room import *
a_ = sys.argv[sys.argv.index('--') + 1:]; out = a_[0]; ppu = float(a_[1]) if len(a_) > 1 else 60; spp = int(a_[2]) if len(a_) > 2 else 48; near_ = a_[3:4] == ['near']; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); rng = np.random.default_rng(404)
say = lambda *q: print('CHK', *q, '%.0fs' % (time.time() - t0), flush=True)
W_, H_, STEP = 14., 10.6, .0125
LEDGE = -.36                                             # where the wren stands
# the break, anticlockwise from the right end of the ledge
EDGE = [(3.05, -.40), (3.40, .02), (3.16, .66), (2.30, .98), (1.38, 1.12), (.62, 1.66), (-.42, 2.02), (-1.30, 1.70), (-2.55, 1.52), (-2.98, .74), (-3.52, .06), (-3.35, -.95), (-3.50, -1.65), (-2.65, -2.45), (-1.65, -2.42), (-.90, -2.70), (-.02, -2.26), (.44, -1.55), (.38, -.98), (.80, -.46), (1.55, -.34), (2.35, -.42)]


def torn(P, depth=4, rough=.085):
    """Straight breaks, broken again and again, less each time."""
    P = np.array(P, float)
    for k in range(depth):
        Q = np.roll(P, -1, 0); d = Q - P; L = np.hypot(*d.T)[:, None]; m = (P + Q) / 2 + np.c_[-d[:, 1], d[:, 0]] / (L + 1e-9) * L * rng.normal(0, rough * (.6, .9, 1., .9)[k], (len(P), 1)); P = np.stack([P, m], 1).reshape(-1, 2)
    return P


x, y = np.linspace(-W_ / 2, W_ / 2, int(W_ / STEP) + 1), np.linspace(H_ / 2, -H_ / 2, int(H_ / STEP) + 1); X, Y = np.meshgrid(x, y); near = (np.abs(X) < 5) & (np.abs(Y) < 4); r0, r1 = np.where(near.any(1))[0][[0, -1]]; c0, c1 = np.where(near.any(0))[0][[0, -1]]; S = np.s_[r0:r1 + 1, c0:c1 + 1]
P = torn(EDGE); D = np.full(X.shape, -9.); D[S] = poly_dist(X[S], Y[S], P) * np.where(inside(X[S], Y[S], P), 1, -1); say('break', len(P))
N1, N2, N3 = noise2(X, Y, 1.3, 1.), noise2(X, Y, 4.2, 2.), noise2(X, Y, 15., 3.)
gy = blur(np.gradient(blur(np.maximum(D, -.6), 4), axis=0) / -STEP, 10); up = sstep(.25, .8, gy) * sstep(-3.4, -2.4, X)              # 1 where the broken edge faces upwards: there it is a ledge
# the lower left was already being closed again: a skim of fresh plaster that gets thicker towards the edge
skim = sstep(-.95, -2.75, Y * .62 + X * .60 + .30 * N1 + .10 * N2) * sstep(-.35, .1, D)
D1 = D + .028 * N2 + .008 * N3; coat = .15 + .03 * N1; w1 = .045 + .17 * up; shelf = np.clip(.10 + .15 * N1 + .10 * N2, .02, .5) * (1 - .6 * up); w2 = .09 + .22 * up
low = coat * sstep(0, 1, D1 / w1) + (.50 + .04 * N1) * sstep(0, 1, (D1 - w1 - shelf) / w2); floor = low.max() * 0 + coat + .50 + .04 * N1; Z = -low * (1 - skim) - .015 * skim * sstep(0, .5, D) * (1 + N2)
inner = sstep(w1 + shelf + w2 * .5, w1 + shelf + w2, D1) * (1 - skim); under = sstep(w1 * .8, w1 * .95, D1) * (1 - inner) * (1 - skim); chalk = sstep(-.05, .01, D1) * sstep(w1 * 1.02, w1 * .75, D1) * (1 - skim); broken = sstep(-.01, .02, D1) * (1 - skim)
Z += broken * (.016 * N3 + .022 * N2) + inner * (.012 * noise2(X, Y, 30., 5.) + .035 * N1); Z += .022 * np.exp(-((D + .035) / .035) ** 2) * (.5 + .5 * N2) * (1 - skim)                      # the lip stands up a little where the coat let go
swell = np.exp(-((X - 1.9) / 1.25) ** 4) * np.exp(-((Y - LEDGE + .50) / .42) ** 2) * sstep(.10, -.06, D); Z += .15 * swell                                     # what carries the bird is a little thicker
for q in ([(3.38, .08), (3.95, .22), (4.35, .02), (4.95, .12)], [(-.32, 2.02), (-.12, 2.50), (-.30, 2.85), (-.05, 3.35)], [(-3.58, .10), (-4.05, .32), (-4.42, .25)]):                                          # hairlines that run on from the corners
    C = spline(np.array(q, float), 40); C = C + np.c_[noise2(C[:, 0], C[:, 1], 6.), noise2(C[:, 1], C[:, 0], 6., 4.)] * .035; e = np.full(X.shape, 9.); e[S] = poly_dist(X[S], Y[S], C, False); a = sstep(1, 0, np.hypot(X - q[0][0], Y - q[0][1]) / np.hypot(*(np.array(q[-1]) - q[0]))); Z -= .05 * a ** .5 * np.exp(-(e / (.010 + .012 * a)) ** 2) * (D < .02)
say('surface')
mix3 = lambda a, b, t: a * (1 - t[..., None]) + np.asarray(b) * t[..., None]
tone = np.broadcast_to(np.array(PLASTER), (*X.shape, 3)) * (1 + .05 * N1[..., None]); tone = mix3(tone, (.755, .715, .645), chalk); tone = mix3(tone, np.array((.30, .235, .175)), under); tone = mix3(tone, np.array((.395, .343, .285)), inner); tone = tone * (1 + (.10 * N2 + .12 * N3)[..., None] * (inner + under)[..., None])

# ------------------------------------------------------------------ the branch, as far as it was drawn
STEM = spline(np.array([(-4.75, -3.15, -.30), (-4.10, -2.72, -.30), (-3.35, -2.30, -.29), (-2.62, -1.80, -.23), (-1.95, -1.15, -.25), (-1.55, -.50, -.30)]), 200)
from mathutils.geometry import tessellate_polygon


def blade(root, ang, L, w, bend, fold, z0, z1, nu, nv, curl=.0):
    """The leaf of the wall (leaf4) reduced to as few points as describe it."""
    u, v = np.linspace(0, 1, nu), np.linspace(-1, 1, nv); a = math.radians(ang) + bend * u; ds = L / (nu - 1); cx, cy = root[0] + np.r_[0, np.cumsum(np.cos(a[:-1]))] * ds, root[1] + np.r_[0, np.cumsum(np.sin(a[:-1]))] * ds
    hw = w * np.sin(pi * np.clip(u, 0, 1) ** .74) ** .95 * (1 - .28 * u ** 2); side = hw[:, None] * v; Z_ = (z0 + (z1 - z0) * u + .13 * L * np.sin(pi * u ** .9))[:, None] + hw[:, None] * fold * np.abs(v) ** 1.2 - curl * (hw[:, None] * np.maximum(v, 0)) ** 2 * 1.2
    return np.stack([cx[:, None] - np.sin(a)[:, None] * side, cy[:, None] + np.cos(a)[:, None] * side, Z_], -1)


def drawn(G, wrap=False):
    """Points and edges of a grid cut into triangles, the diagonals turning with every field."""
    nu, nv = G.shape[:2]; i = np.arange(nu * nv).reshape(nu, nv); E = [(i[a, b], i[a + 1, b]) for a in range(nu - 1) for b in range(nv)]; m = nv if wrap else nv - 1
    E += [(i[a, b], i[a, (b + 1) % nv]) for a in range(nu) for b in range(m)]; E += [((i[a, b], i[a + 1, (b + 1) % nv]) if (a + b) % 2 else (i[a + 1, b], i[a, (b + 1) % nv])) for a in range(nu - 1) for b in range(m)]; return G.reshape(-1, 3), E


def wires(name, parts, r, m):
    V, E = [], []; n = 0
    for v, e in parts:
        e = np.array(e); keep = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1) > 1e-3; V.append(v); E.append(e[keep] + n); n += len(v)
    V, E = np.vstack(V), np.vstack(E); s = Soup(); a = np.linspace(0, 2 * pi, 8, endpoint=False)
    for p, q in V[E]:
        T = (q - p) / np.linalg.norm(q - p); A = np.cross(T, [0, 0, 1.]); A = A / np.linalg.norm(A) if np.linalg.norm(A) > .05 else np.array([1., 0, 0]); B = np.cross(T, A); R = r * (np.cos(a)[:, None] * A + np.sin(a)[:, None] * B); s.grid(np.stack([p + R, q + R]), wrap_v=True)
    for p in V: s.ball(p, r * 1.5, n=7)
    ob = bpy.data.objects.new(name, to_mesh(name, np.vstack(s.v), np.vstack(s.f))); bpy.context.scene.collection.objects.link(ob); ob.data.materials.append(m); ob.data.shade_smooth(); return ob


def ring(C, r, n=6, flat=.85): T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); A = np.cross(T, [0, 0, 1.]); A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(A, T); k = np.arange(len(C))[:, None] % 2 * pi / n; a = np.linspace(0, 2 * pi, n, endpoint=False)[None] + k; return C[:, None] + np.asarray(r)[:, None, None] * (np.cos(a)[..., None] * A[:, None] + flat * np.sin(a)[..., None] * B[:, None])


t = np.linspace(.42, 1, 11); C = np.stack([np.interp(t, np.linspace(0, 1, 200), STEM[:, k]) for k in range(3)], 1); R = np.interp(t, [0, 1], [.21, .075]); tip = STEM[-1]; fork = STEM[146]
DRAWN = [drawn(ring(C, R, 5), True), drawn(blade(tip, 62, 2.05, .60, -.62, .42, -.30, -.20, 9, 5)), drawn(blade(fork, 128, 1.40, .37, .45, .50, -.24, -.24, 6, 5)), drawn(blade(STEM[165], -12, 1.40, .35, .30, .40, -.28, -.34, 6, 5))]
line = clay('wire', (.655, .595, .52), .75); wires('drawing', DRAWN, .0142, line)
# under the fresh plaster it goes on as a swelling that soon dies away: the wall has kept that much of it
k = np.linspace(0, 1, 200); e, w = np.full(X.shape, 9.), np.zeros(X.shape)
for i in range(0, 200, 2): q = np.hypot(X[S] - STEM[i, 0], Y[S] - STEM[i, 1]); m = q < e[S]; e[S] = np.where(m, q, e[S]); w[S] = np.where(m, k[i], w[S])
rise = .125 * sstep(.0, .42, w) * sstep(.80, .42, w) * np.exp(-(e / .19) ** 2) * (1 + .35 * N2); Z += rise * np.maximum(skim, D < 0) * (1 - inner)
say('branch')

# ------------------------------------------------------------------ the wren, and what has crumbled
B = Clay(); BX = 1.98; bird(B, (BX, LEDGE + .02), .92, -1, -.42, -40, 22, 20, tilt=-15, head=(.74, 1.50)); wren = solid('wren', B, .013, 6); say('wren', *(np.round(q, 2) for q in (np.array(wren.bound_box).min(0), np.array(wren.bound_box).max(0))))
wall = field('wall', Z.astype(np.float32), W_, H_, tone.astype(np.float32)); n, hollow = marks(W_, H_, 100, (-3.4, 30)); quiet = 1.
nm = np.concatenate([.5 + .5 * np.clip(n, -.9, .9), np.ones((*n.shape[:2], 1), np.float32)], -1); nm[..., 2] = .5 + .5 * np.sqrt(np.clip(1 - (n ** 2).sum(-1), .05, 1)); wall.data.materials.append(clay('plaster', normal=image('marks', nm), attribute='tone')); skin = speckle(clay('stone')); wren.data.materials.append(skin)
K = Soup(); height = lambda px, py: Z[int(np.clip((H_ / 2 - py) / STEP, 0, Z.shape[0] - 1)), int(np.clip((px + W_ / 2) / STEP, 0, Z.shape[1] - 1))]
for px, py, s in ((1.12, -.36, .085), (1.27, -.40, .045), (2.86, -.33, .10), (3.02, -.30, .05), (.93, -.38, .04), (-.62, -2.42, .11), (-.80, -2.47, .055), (-.34, -2.28, .06), (.28, -1.45, .05), (2.62, -.36, .035), (-1.42, -2.30, .045)):
    o = rng.uniform(0, 99); K.ball((px, py, height(px, py) + s * .62), s * np.array([1.15, .82, .8]), disp=lambda d: .42 * noise(d + o, 1.25) - .10 * np.clip(np.abs(d).max(-1) - .75, 0, 1), n=16)
crumbs = bpy.data.objects.new('crumbs', to_mesh('crumbs', np.vstack(K.v), np.vstack(K.f))); bpy.context.scene.collection.objects.link(crumbs); crumbs.data.materials.append(speckle(clay('chalk', (.78, .745, .68)), 60)); crumbs.data.shade_flat()
studio(*LIGHT['corner'], W_, H_, ppu, spp); look(BX - .25, .55, 3.2) if near_ else None; say('ready'); shoot(out); say('done')
