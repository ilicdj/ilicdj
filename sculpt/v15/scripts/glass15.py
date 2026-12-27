"""The strawberry glass after its fall: pieces with two faces, a thin broken edge between them and the old lip where they reach the rim; a part of the heavy foot; and how all of it has
come to rest on the bench.

Everything is first laid out in a plain room: X right, Y up, Z towards the viewer, in the glass's own units, the bench a level floor at Y = 0. Pieces are put down there as gravity would
leave them. Only then is the room seen from VIEW degrees above and pressed into the relief. The two numbers fit the slope of the bench exactly, so what touches the floor touches the bench.

build() returns glass and print as plain arrays, in wall units around the middle of the scene `still`, like the finished meshes of the master."""
import math, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh, bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from cracks15 import HT, RT, WALL, CHIPS, PIECES, FRUIT, broken_line, crack, cutfoot, dome, even, inside, loop, prints, rad, through
AUTHOR, GLASS = 1.24, .58                                                               # scale of the scene on the wall, and of the glass in the scene: both as before, see layout7.py
K = AUTHOR * GLASS                                                                      # one unit of the glass in units of the scene
BACK, FRONT = (-3.0, .02), (-4.28, .90)                                                 # upper and front edge of the bench: y and height off the wall, see PLANE in layout7.py
VIEW = math.radians(30.); PRESS = (FRONT[1] - BACK[1]) / (BACK[0] - FRONT[0]) * math.tan(VIEW)          # .397: how flat the relief is
FRESH = 1.25                                                                            # added to the first number of the mask on broken edges, so the material knows them

wall_point = lambda s, y, d: np.stack([(rad(y) - d) * np.sin(s / RT), y + 0 * s, (rad(y) - d) * np.cos(s / RT)], -1)


class Body:
    """Points in the room, triangles or quads, and the mask of every corner."""
    def __init__(s): s.v, s.f, s.uv, s.n = [], [], [], 0
    def add(s, v, f, uv):
        """uv: per point (n, 2), or one pair for all."""
        v = np.asarray(v, float); f = [tuple(int(i) for i in q) for q in f]; uv = np.broadcast_to(np.asarray(uv, float), (len(v), 2)); s.v.append(v); s.f += [tuple(i + s.n for i in q) for q in f]; s.uv += [uv[list(q)] for q in f]; s.n += len(v); return s
    def points(s): return np.vstack(s.v)


def triangles(P, h, holes=None):
    """Fills outline P with triangles about h wide."""
    lo, hi = P.min(0), P.max(0); gx, gy = np.arange(lo[0] + .5 * h, hi[0], h), np.arange(lo[1] + .5 * h, hi[1], h * .87); G = np.array([(x + (.5 * h if j % 2 else 0), y) for j, y in enumerate(gy) for x in gx]).reshape(-1, 2); G = G[inside(P, G)] if len(G) else G
    if len(G): a, b = P, np.roll(P, -1, 0); e = b - a; t = np.clip(np.einsum('pij,ij->pi', G[:, None] - a[None], e) / (np.einsum('ij,ij->i', e, e) + 1e-12), 0, 1); G = G[np.linalg.norm(G[:, None] - a[None] - t[..., None] * e[None], axis=-1).min(1) > .45 * h]
    Q = np.vstack([P, G]) if len(G) else P; n = len(P); v, _, f, *_ = delaunay_2d_cdt([Vector(q) for q in Q], [(i, (i + 1) % n) for i in range(n)], [], 0, 1e-7); v = np.array([tuple(q) for q in v]); f = np.array([tuple(q) for q in f]); return v, f[inside(P, v[f].mean(1))]


def shrink(P, b):
    """Moves an outline inwards by b (a number per point), never further than a corner allows."""
    e = np.roll(P, -1, 0) - P; e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-12; n = np.stack([-e[:, 1], e[:, 0]], -1); m = n + np.roll(n, 1, 0); return P + m / np.maximum((m * m).sum(1), .7)[:, None] * 2 * np.asarray(b).reshape(-1, 1)


def lean_of_break(P, rim):
    """A break never runs square through the wall. Depends on the place alone, so both neighbours get the same."""
    s, y = P.T; k = np.clip((HT - y) / .12, 0, 1) * (1 - rim); return np.stack([.020 * np.sin(5.1 * s + 2.3 * y) + .009 * np.sin(17 * y - 4 * s), .018 * np.sin(4.3 * y - 3.1 * s + 1) + .009 * np.sin(15 * s + 2)], -1) * k[:, None]


ROWS = 10
LIP = [(WALL / 2 * (1 - math.cos(a)), .027 * math.sin(a) ** .9) for a in np.linspace(0, math.pi, ROWS)]      # the old rim: how far in, how far up. Round enough for one unbroken line of light


def shard(name, step=.026, h=.075, rows=ROWS):
    """One piece where it was on the whole glass. Returns glass and print, two bodies."""
    P, edge = loop(name, step); rim = (P[:, 1] > HT - 1e-6).astype(float); G = Body(); small = name in CHIPS; b = (.007 if small else .0095) * (1 - rim)
    skew = lean_of_break(P, rim) * (.6 if small else 1); depth = np.r_[0, np.linspace(.010, WALL - .010, rows - 2), WALL]; share = np.clip((depth - .010) / (WALL - .020), 0, 1)
    shells = .0036 * np.sin(np.pi * share) * (0 if small else 1); L = []                      # shallow ripples in the break, like in a shell
    for j in range(rows):
        q = P + skew * share[j]; q = shrink(q, b) if j in (0, rows - 1) else shrink(q, shells[j] * (1 + np.sin(np.arange(len(P)) * 1.7 * step / .024)) * (1 - rim))
        d = np.where(rim > 0, LIP[j][0], depth[j]); q = q + np.stack([0 * rim, rim * LIP[j][1]], -1); L.append((q, d))
    for j, out in ((0, 1.), (rows - 1, 0.)):
        v, f = triangles(L[j][0], h); f = f if j == 0 else f[:, ::-1]; G.add(wall_point(v[:, 0], v[:, 1], WALL * (j > 0)), f, np.stack([np.clip(v[:, 1] / HT, 0, 1), np.full(len(v), out)], -1))
    n = len(P); at = np.stack([np.stack([np.sin(q[:, 0] / RT) * (rad(np.minimum(q[:, 1], HT)) - d), q[:, 1], np.cos(q[:, 0] / RT) * (rad(np.minimum(q[:, 1], HT)) - d)], -1) for q, d in L]); i = np.arange(n); k = (i + 1) % n
    for flag, uv in ((True, (1., .5)), (False, None)):
        m = edge == flag; v = at.reshape(-1, 3); f = [(j * n + a, (j + 1) * n + a, (j + 1) * n + c, j * n + c) for j in range(rows - 1) for a, c in zip(i[m], k[m])]
        if f: G.add(v, f, np.stack([np.ones(rows * n), np.repeat(np.linspace(1, 0, rows), n)], -1) if flag else np.stack([np.tile(np.clip(P[:, 1] / HT, 0, 1) + FRESH, rows), np.repeat(np.linspace(1, 0, rows), n)], -1))
    return G, decorate(L[0][0], step)


def decorate(P, step):
    """The print on one piece, cut along the same outline. Every part is closed down to the glass on all sides."""
    out = {'berry': Body(), 'crown': Body(), 'seed': Body()}; lo, hi = P.min(0) - .01, P.max(0) + .01
    for kind, i, Q, mid in prints(step < .035):
        if (Q.max(0) < lo).any() or (Q.min(0) > hi).any(): continue
        whole = inside(P, Q); within = whole.all() and not inside(Q, P).any()
        if not whole.any() and not inside(Q, P).any() and kind != 'berry': continue
        if within: v, f = triangles(Q, .055 if kind == 'berry' else .5)
        else:
            n, m = len(Q), len(P); g = np.stack(np.meshgrid(np.arange(Q[:, 0].min(), Q[:, 0].max(), .055), np.arange(Q[:, 1].min(), Q[:, 1].max(), .050)), -1).reshape(-1, 2) if kind == 'berry' else np.zeros((0, 2)); g = g[inside(Q, g) & inside(P, g)] if len(g) else g
            v, _, f, *_ = delaunay_2d_cdt([Vector(q) for q in np.vstack([Q, P, g])], [(a, (a + 1) % n) for a in range(n)] + [(n + a, n + (a + 1) % m) for a in range(m)], [], 0, 1e-7); v = np.array([tuple(q) for q in v]); f = np.array([tuple(q) for q in f]); c = v[f].mean(1); f = f[inside(Q, c) & inside(P, c)]
            if not len(f): continue
            u, inv = np.unique(f, return_inverse=True); v, f = v[u], inv.reshape(-1, 3)
        if kind == 'berry': up = dome(i, v[:, 0], v[:, 1])
        else:                                                                           # crown and seeds lie on the fruit, and where a leaf reaches past it, on the glass
            if within: v = np.vstack([v, mid if kind == 'seed' else mid[1:-1]]); w = len(v) - len(mid if kind == 'seed' else mid[1:-1]); v, f = redo(v, Q)
            r = np.array([np.linalg.norm(mid - q, axis=1).min() for q in v]); up = dome(i, v[:, 0], v[:, 1]) + (.006 + .008 * np.clip(1 - r / .012, 0, 1) if kind == 'seed' else .012 + .009 * np.clip(1 - r / .030, 0, 1))
        e = {}
        for a, b, c in f.tolist():
            for q in ((a, b), (b, c), (c, a)): e[q] = 1
        skirt = [(a, b) for a, b in e if (b, a) not in e]; n = len(v); base = -.003 if kind == 'berry' else dome(i, v[:, 0], v[:, 1]) - .004; top, low = (np.stack([(rad(v[:, 1]) + z) * np.sin(v[:, 0] / RT), v[:, 1], (rad(v[:, 1]) + z) * np.cos(v[:, 0] / RT)], -1) for z in (up, base + 0 * up))
        out[kind].add(np.vstack([top, low]), [tuple(t) for t in f.tolist()] + [(a, a + n, b + n, b) for a, b in skirt], (0, 0))
    return out


def redo(v, Q):
    n = len(Q); w, _, f, *_ = delaunay_2d_cdt([Vector(q) for q in np.vstack([Q, v[len(Q):]])], [(a, (a + 1) % n) for a in range(n)], [], 0, 1e-7); w = np.array([tuple(q) for q in w]); f = np.array([tuple(q) for q in f]); return w, f[inside(Q, w[f].mean(1))]


# ------------------------------------------------------------------ the foot
# how high the wall still stands, by the angle round the foot: 90 = towards the viewer, 180 = left, 270 = towards the wall. Only one short stretch at the back left rises
TOP = [(-20, .525), (4, .505), (22, .545), (40, .515), (66, .54), (88, .505), (120, .53), (170, .52), (197, .56), (203, .82), (210, 1.02), (216, .94), (225, .88), (231, .93), (238, .75), (246, .78), (255, .63), (264, .55), (280, .515), (296, .56), (314, .51), (328, .54)]
CUT = [(-1.35, -.28), (-1.02, -.10), (-.62, .10), (-.30, .16), (.06, .52), (.30, .80), (.44, 1.35)]      # seen from above (X, Z): what lay in front of this line is gone


def closed(me, tag=None):
    """Welds and turns all faces outwards. tag: one mask for every corner."""
    if tag: me.uv_layers.new(name='mask').data.foreach_set('uv', np.tile(np.array(tag, np.float32), len(me.loops)))
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); assert all(len(e.link_faces) == 2 for e in bm.edges), me.name; bm.to_mesh(me); bm.free(); return me


def slab(S, T, round_=False):
    """A closed body between two sheets of points with the same rows and columns. round_: the last row is the first again."""
    c, r = S.shape[:2]; ix = np.arange(2 * c * r).reshape(2, c, r); F = []
    for a in (0, 1): F += np.stack([ix[a, :-1, :-1], ix[a, 1:, :-1], ix[a, 1:, 1:], ix[a, :-1, 1:]], -1).reshape(-1, 4).tolist()
    rim_ = [(i, 0) for i in range(c)] + [(c - 1, j) for j in range(1, r)] + [(i, r - 1) for i in range(c - 2, -1, -1)] + [(0, j) for j in range(r - 2, 0, -1)]; F += [(int(ix[0][a]), int(ix[1][a]), int(ix[1][b]), int(ix[0][b])) for a, b in zip(rim_, rim_[1:] + rim_[:1]) if not (round_ and a[0] == b[0])]; me = bpy.data.meshes.new('slab'); me.from_pydata(np.stack([S, T]).reshape(-1, 3).tolist(), [], F); return me


def foot(fine=True):
    """The heavy bottom: outside, facets, floor and its thickness as in tumbler4(). The wall has broken off all round, but for one short stretch, and a large corner is gone, so it is no cup any more.
    Both breaks are real cuts through the whole bottom."""
    n = 150 if fine else 80; A = np.linspace(0, 2 * np.pi, n, endpoint=False); top = 1.45; ring = lambda r, y: np.stack([r * np.cos(A), y * np.ones_like(A), r * np.sin(A)], -1); L, m = [], []
    def add(r, y, out): L.append(ring(r, y)); m.append(np.full((n, 2), (y / HT, out)))
    for r, y in ((.02, 0.), (.45, 0.), (.72, 0.), (.87, .012), (.945, .05)): add(r * RT, y, 1.)
    for y in np.linspace(.12, top, 22 if fine else 13): add(rad(y) + cutfoot(y, A), y, 1.)
    for y in np.linspace(top, .72, 10 if fine else 6): add(rad(y) - WALL, y, 0.)
    for r, y in ((rad(.66) - WALL, .66), (.915 * RT, .605), (.86 * RT, .56), (.77 * RT, .525), (.66 * RT, .50), (.35 * RT, .478), (.02, .470)): add(r if r < .95 and y == .66 else r, y, 0.)
    V, U = np.array(L), np.array(m); k = len(V); i = np.arange(k * n).reshape(k, n); j = np.roll(i, -1, 1); f = [tuple(q) for q in np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4).tolist()] + [tuple(i[0].tolist()), tuple(i[-1][::-1].tolist())]; me = bpy.data.meshes.new('foot'); me.from_pydata(V.reshape(-1, 3).tolist(), [], f); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); me.uv_layers.new(name='mask').data.foreach_set('uv', U.reshape(-1, 2)[li].astype(np.float32).ravel()); closed(me)
    # what lay above: a sheet that follows TOP round the axis. Corners of the break are kept exactly
    a, t = np.array(TOP).T; a = np.radians(a); D = np.unique(np.r_[a, np.linspace(a[0], a[0] + 2 * np.pi, 140 if fine else 72, endpoint=False)]); T = np.interp(D, np.r_[a, a[0] + 2 * np.pi], np.r_[t, t[0]]) + (.010 if fine else .006) * broken_line(D, 6, .10) * np.clip(np.abs(D - a[0]) / .1, 0, 1); D, T = np.r_[D, a[0] + 2 * np.pi], np.r_[T, T[0]]; r = np.array([.03, .4, .8, .93, 1.02, 1.3]); lean = .05 * np.sin(D * 3 + 1)[:, None] * np.clip(r - .97, -.12, .3)[None]
    sheet = lambda y: np.stack([r[None] * np.cos(D)[:, None], y, r[None] * np.sin(D)[:, None]], -1); up = closed(slab(sheet(T[:, None] + lean), sheet(np.full((len(D), len(r)), 1.9)), True), (FRESH + .22, .6))
    # the corner broke along a curtain. Its ripples run in arcs from one point, as in every thick piece of broken glass
    s = .035 if fine else .07; C = even(through(CUT, 40), s); G = np.gradient(C, axis=0); G /= np.linalg.norm(G, axis=1, keepdims=True); N = np.stack([-G[:, 1], G[:, 0]], -1); y = np.linspace(-.3, 2.1, 55 if fine else 28); l = np.arange(len(C)) * s; LL, YY = np.meshgrid(l, y, indexing='ij'); R = np.hypot(LL - 1.0, YY + .10); W = .026 * np.sin(R * 13) * np.exp(-R * 1.1) + .030 * np.sin(YY * 4.2 + 1.0) + .012 * broken_line(l, 11, .16)[:, None]
    S = np.stack([C[:, :1] + N[:, :1] * W, YY, C[:, 1:] + N[:, 1:] * W], -1); front = closed(slab(S, S + np.array([-.8, 0, 2.6])), (FRESH + .06, .6)); objs = [bpy.data.objects.new(q.name, q) for q in (me, up, front)]; [bpy.context.scene.collection.objects.link(q) for q in objs]; o = objs[0]
    for x in objs[1:]: q = o.modifiers.new('b', 'BOOLEAN'); q.operation = 'DIFFERENCE'; q.object = x; q.solver = 'EXACT'
    got = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); [bpy.data.objects.remove(q) for q in objs]; bm = bmesh.new(); bm.from_mesh(got); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-4); uv = bm.loops.layers.uv['mask']
    new = lambda f_: sum(q[uv].uv.x > 1.1 for q in f_.loops) * 2 > len(f_.loops); edge = [e for e in bm.edges if len(e.link_faces) == 2 and new(e.link_faces[0]) != new(e.link_faces[1])]
    if fine:                                                                            # a hair of a bevel along the fresh break
        was = set(bm.faces); bv = bmesh.ops.bevel(bm, geom=edge, offset=.007, segments=1, profile=.5, affect='EDGES', clamp_overlap=True, material=-1)
        for q in bv['faces']:
            for z in q.loops: z[uv].uv = (FRESH + .22, .6)
    open_ = sum(len(e.link_faces) != 2 for e in bm.edges); bmesh.ops.triangulate(bm, faces=[q for q in bm.faces if len(q.verts) > 4]); bm.normal_update(); v = np.array([tuple(z.co) for z in bm.verts]); bm.verts.index_update(); B = Body(); B.v, B.n = [v], len(v); B.open = open_
    for q in bm.faces:
        h = np.array([v[z.vert.index][1] for z in q.loops]); m_ = np.array([tuple(z[uv].uv) for z in q.loops]); keep = m_[:, 0].max() > 1.1 and abs(m_[0, 0] - FRESH - .22) < 1e-4      # on the upper break the mask tells the real height
        if keep: m_[:, 0] = FRESH + h / HT
        B.f.append(tuple(z.vert.index for z in q.loops)); B.uv.append(m_)
    bm.free(); return B


# ------------------------------------------------------------------ how it lies
def turn(ax, deg): a = math.radians(deg); c, s = math.cos(a), math.sin(a); return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])


def onto(n, m):
    """The turn that brings direction n to direction m."""
    n, m = n / np.linalg.norm(n), m / np.linalg.norm(m); return np.array(Vector(n).rotation_difference(Vector(m)).to_matrix())


def settle(v, down, w=None):
    """Lets go of a body that is held with `down` below: it comes to rest on that side of its hull which carries its middle and needs the least turning. Returns the turn, and how many points touch."""
    bm = bmesh.new(); [bm.verts.new(q) for q in v[::1]]; got = bmesh.ops.convex_hull(bm, input=bm.verts, use_existing_faces=False); bm.normal_update(); c = v.mean(0) if w is None else w; best = None
    for f in [g for g in got['geom'] if isinstance(g, bmesh.types.BMFace)]:
        n = np.array(f.normal); p = np.array(f.verts[0].co); n = n if (p - c) @ n > 0 else -n; foot_ = c + n * ((p - c) @ n); q = [np.array(z.co) for z in f.verts]
        if f.calc_area() < 1e-5: continue
        # coplanar neighbours count as one side
        near = v[np.abs((v - p) @ n) < .004]; e1 = np.cross(n, [.3, .5, .81]); e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1); a = np.sort(np.arctan2((near - foot_) @ e2, (near - foot_) @ e1)); gap = np.max(np.diff(np.r_[a, a[0] + 2 * np.pi])) if len(a) > 2 else 9
        if gap > np.pi - .02: continue
        k = n @ (down / np.linalg.norm(down))
        if best is None or k > best[0]: best = (k, n, len(near))
    bm.free(); return onto(best[1], np.array([0, -1., 0])), best[2], math.degrees(math.acos(min(1, best[0])))


def tree(B): return BVHTree.FromPolygons([tuple(q) for q in B.points()], B.f, epsilon=0.)


def moved(B, R, t): C = Body(); C.v = [B.points() @ R.T + t]; C.f, C.uv, C.n = B.f, B.uv, B.n; return C


# where things are: X, Z in the glass's own units from the middle of the foot, turn on the floor in degrees
PLACE = dict(x=-5.66, z=.80, foot=-6.)                                                  # middle of the foot: x in units of the scene, distance from the back edge of the bench
MAIN = dict(face=-7., back=50., at=14., middle=-.64)                                                   # turned to the right by, leaning back by, and where round the foot it stands (0 = straight in front). Turned a little away from the sun: its face is a shade darker than the bench, lip and right break are lit
TIP = dict(by=9., on='t3', aside=.0)                                                                       # the lower half: raised at its far end by this many degrees, on a chip
PAIR = dict(yaw=28., at=(1.86, 1.16), gap=.055, slide=-.030, twist=-6.)
REST = {'plain': (-150., (-1.46, 1.40)), 'splinter': (62., (-.34, 1.80)), 'bitten': (30., (.56, 2.16)), 't1': (10., (1.42, 2.02)), 't2': (70., (-.70, 1.62)), 't3': (200., (2.42, 2.02)), 't5': (120., (2.98, 1.12))}


def tipped(made, R, t, away, side):
    """The far end of the lower half lies on one of the chips, so it is raised a little and turned towards the light. The chip is put under it where the two really touch."""
    v = made['lower'][0].points() @ R.T + t; low = v[v[:, 1] < .012]; hinge = low[(low @ away).argmin()]; ax = np.cross([0, 1., 0], away); a = TIP['by']; r = np.array(Matrix.Rotation(math.radians(a), 3, Vector(ax))); w = (v - hinge) @ r.T + hinge
    if w[:, 1].min() < -.05: r = r.T; w = (v - hinge) @ r.T + hinge
    d = np.array([0, -w[:, 1].min(), 0]); return r @ R, r @ (t - hinge) + hinge + d, dict(by=a, far_end_up=round(float((w + d)[(w @ away).argmax(), 1]), 3))


def lay(light=False):
    """All pieces at rest in the room. Returns {name: (glass, print)} and a few facts for the report."""
    step, h = (.045, .12) if light else (.024, .075); facts, out = {}, {}; F0 = foot(not light); facts['foot'] = dict(faces=len(F0.f), open_edges=F0.open); F = moved(F0, turn('y', PLACE['foot']), np.zeros(3)); out['foot'] = (F, {}); T = tree(F); made = {n: shard(n, step, h) for n in ('main', 'upper', 'lower', *REST)}
    put = lambda n, R, t: out.__setitem__(n, (moved(made[n][0], R, t), {k: moved(b, R, t) for k, b in made[n][1].items() if b.n}))
    # the main piece: upright on its broken foot edge, rolled until that edge is level, then leaning back until it touches the heavy bottom
    v = made['main'][0].points(); R0 = turn('y', -math.degrees(MAIN['middle'] / RT)); q = v @ R0.T
    for _ in range(12):                                                                 # level: the two outermost points of the lower edge
        R = turn('x', -MAIN['back']) @ R0 if _ == 0 else R; q = v @ R.T; low = q[q[:, 1] < q[:, 1].min() + .20]; a, b = low[low[:, 0] < np.median(low[:, 0])], low[low[:, 0] >= np.median(low[:, 0])]; a, b = a[a[:, 1].argmin()], b[b[:, 1].argmin()]; R = turn('z', -math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))) @ R
    R = turn('y', MAIN['face']) @ R; q = v @ R.T; q0 = np.array([q[:, 0].mean(), q[:, 1].min(), q[:, 2].mean()]); d = np.array([math.sin(math.radians(MAIN['at'])), 0, math.cos(math.radians(MAIN['at']))]); lo, hi = .4, 3.
    for _ in range(26): m = (lo + hi) / 2; hit = T.overlap(tree(moved(made['main'][0], R, d * m - q0))); lo, hi = (m, hi) if hit else (lo, m)
    put('main', R, d * hi - q0); facts['main'] = dict(distance=round(hi, 3), leans=MAIN['back'], gap_to_the_foot=round(hi - lo, 6), lowest=round(float((v @ R.T + d * hi - q0)[:, 1].min()), 4))
    # the pair: the upper half comes to rest first, the lower one beside it as it once was, then a little apart
    v = made['upper'][0].points(); u = .13 / RT; up = np.array([math.sin(u), 0, math.cos(u)]); R1, n, tilt = settle(v, -up); R1 = turn('y', PAIR['yaw']) @ R1; q = v @ R1.T; t = np.array([PAIR['at'][0] - q[:, 0].mean(), -q[:, 1].min(), PAIR['at'][1] - q[:, 2].mean()]); put('upper', R1, t); facts['upper'] = dict(points_on_the_bench=n)
    w = made['lower'][0].points(); R2, n, tilt = settle(w @ R1.T, np.array([0, -1., 0])); R2 = turn('y', PAIR['twist']) @ R2 @ R1; c = np.array([(crack('split', .02)[:, 0] / RT).mean(), 3.1]); hinge = np.array([rad(3.1) * math.sin(.12), 3.1, rad(3.1) * math.cos(.12)]); q = w @ R2.T; t2 = R1 @ hinge + t - R2 @ hinge; t2[1] = -q[:, 1].min(); g = R1 @ np.array([.66, -.75, 0]); g[1] = 0; g /= np.linalg.norm(g); side = np.array([g[2], 0, -g[0]]); t2 = t2 + side * PAIR['slide']; U_ = tree(out['upper'][0]); gap = PAIR['gap']
    while U_.overlap(tree(moved(made['lower'][0], R2, t2 + g * gap))): gap += .004
    t2 = t2 + g * gap; R3, t3, up_ = tipped(made, R2, t2, g, side)
    while U_.overlap(tree(moved(made['lower'][0], R3, t3))): t3 = t3 + g * .004; gap += .004
    put('lower', R3, t3); facts['lower'] = dict(points_on_the_bench=n, turned=round(tilt, 1), gap=round(gap, 3), tipped=up_)
    for n, (yaw, at) in REST.items():
        v = made[n][0].points(); m = v.mean(0); up = np.array([m[0], 0, m[2]]); R, k, _ = settle(v, -up / np.linalg.norm(up)); R = turn('y', yaw) @ R; q = v @ R.T; at_ = np.array([at[0] - q[:, 0].mean(), -q[:, 1].min(), at[1] - q[:, 2].mean()])
        if n == TIP['on']:                                                              # pushed under the raised end until it touches
            L_ = tree(out['lower'][0]); w = out['lower'][0].points(); far = w[(w @ g).argmax()]; lo, hi = 0., 1.4
            for _ in range(24): m = (lo + hi) / 2; hit = L_.overlap(tree(moved(made[n][0], R, at_ + (far - [at[0], far[1], at[1]]) + g * (m - .7) + side * TIP['aside']))); lo, hi = (m, hi) if hit else (lo, m)
            at_ = at_ + (far - [at[0], far[1], at[1]]) + g * (hi - .7) + side * TIP['aside']; facts['chip under the raised end'] = round(hi - .7, 3)
        put(n, R, at_); facts[n] = dict(points_on_the_bench=k)
    names = list(out); facts['pieces that cut into each other'] = [(a, b, len(k)) for i, a in enumerate(names) for b in names[i + 1:] for k in [tree(out[a][0]).overlap(tree(out[b][0]))] if k]; return out, facts


def relief(v, uneven=None):
    """From the room into the relief, in units of the scene: x, y, height off the wall. uneven(x, y): by how much the real top of the bench lies above or below its plane there. Every point follows
    the floor under it, so what touched in the room still touches."""
    s, c = math.sin(VIEW), math.cos(VIEW); x, y, z = v[:, 0] * K + PLACE['x'], v[:, 1] * K, v[:, 2] * K + PLACE['z']; e = uneven(x, BACK[0] - z * s) if uneven else 0.
    return np.stack([x, BACK[0] + y * c - z * s, BACK[1] + PRESS * (y * s + z * c) + e - SINK], -1)


SINK = .003                                                                             # everything stands a hair in the bench, so no light comes through under it


def bench(bands):
    """Reads the top of the bench from the front views of gbuffer.py (folder with band_09.npz). Returns uneven(x, y) for relief(), in units of the scene."""
    z = np.load(os.path.join(bands, 'band_09.npz'))['z'].astype(float); P = 64; x0, x1, y0, y1 = -7.45, -3.0, -4.22, -3.10; n, m = 150, 40; X, Y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, m), indexing='ij'); c, r = (X * AUTHOR + .2 + 15) * P, (-(Y * AUTHOR - 104.6) - 108) * P
    e = z[np.clip(r.round().astype(int), 0, z.shape[0] - 1), np.clip(c.round().astype(int), 0, z.shape[1] - 1)] / AUTHOR - (BACK[1] + (FRONT[1] - BACK[1]) / (BACK[0] - FRONT[0]) * (BACK[0] - Y)); ok = np.abs(e) < .07; B = lambda x, y: np.stack([np.sin(k * (x - x0) * .9) if k % 2 else np.cos(k * (x - x0) * .9) for k in range(9)] + [y + 3.6, (y + 3.6) ** 2, (y + 3.6) * np.sin(x), (y + 3.6) * np.cos(x)], -1)
    for _ in range(4): w = np.linalg.lstsq(B(X[ok], Y[ok]), e[ok], rcond=None)[0]; d = np.abs(B(X, Y) @ w - e); ok = d < max(.012, 2.5 * np.median(d[ok]))
    print('CHK bench: %.0f %% of it seen, uneven by %.3f, left over %.4f' % (100 * ok.mean(), np.ptp(B(X[ok], Y[ok]) @ w), d[ok].mean())); return lambda x, y: B(np.clip(x, x0, x1), np.clip(y, y0, y1)) @ w


def build(light=False, bands=None):
    """{'glass': (points, faces, mask per corner), 'berry': …, 'crown': …, 'seed': …} in wall units: right, up, out of the wall. Second: facts."""
    laid, facts = lay(light); out = {k: Body() for k in ('glass', 'berry', 'crown', 'seed')}; places = {}; e = bench(bands) if bands else None
    for n, (G, deco) in laid.items():
        for k, B in (('glass', G), *deco.items()): out[k].add(relief(B.points(), e) * AUTHOR, B.f, (0, 0)); out[k].uv[-len(B.f):] = B.uv
        p = relief(G.points(), e) * AUTHOR; places[n] = [round(float(z), 2) for z in (p[:, 0].min() + .2, p[:, 0].max() + .2, p[:, 1].min() - 104.6, p[:, 1].max() - 104.6, p[:, 2].max())]
    facts['on the wall (left, right, foot, top, off the wall)'] = places; return {k: (B.points(), B.f, B.uv) for k, B in out.items()}, facts


REGION = {'berry': 6, 'crown': 2, 'seed': 7}                                            # ids of the pigments, see pigmentRegions in wall.config.ts


def objects(light=False, bands=None):
    """Two Blender objects like the ones in the master: glass, and print with its regions."""
    got, facts = build(light, bands); made = []
    for name, keys in (('glass', ('glass',)), ('print', ('berry', 'crown', 'seed'))):
        V, F, U, o = [], [], [], 0
        for k in keys: v, f, uv = got[k]; V.append(v); F += [tuple(i + o for i in q) for q in f]; U += list(uv) if k == 'glass' else [np.tile([REGION[k] / 16, .5], (len(q), 1)) for q in f]; o += len(v)
        V = np.vstack(V); me = bpy.data.meshes.new(name); me.from_pydata(np.stack([V[:, 0], -V[:, 2], V[:, 1]], -1).tolist(), [], F); me.uv_layers.new(name='mask').data.foreach_set('uv', np.vstack(U).astype(np.float32).ravel()); b = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(b)
        w = b.modifiers.new('w', 'WELD'); w.merge_threshold = 2e-5; b.modifiers.new('t', 'TRIANGULATE'); m2 = bpy.data.meshes.new_from_object(b.evaluated_get(bpy.context.evaluated_depsgraph_get())); b.modifiers.clear(); b.data = m2; bm = bmesh.new(); bm.from_mesh(m2); bmesh.ops.delete(bm, geom=[q for q in bm.verts if not q.link_faces], context='VERTS'); bm.to_mesh(m2); bm.free(); m2.shade_smooth(); m2.set_sharp_from_angle(angle=math.radians(33)); made.append(b)
    return made, facts
