"""Birds as characters. One anatomy, but every bird has its own pose, build and mood: a singer, a curious wren, one that is just landing, a pair under one wing, and three swallows at three moments of flight."""
from clay3 import *

RAD = math.radians
rot2 = lambda x, y, a: (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))


class Frame:
    """Bird space (u forward, v up, w towards the viewer) placed on the wall."""
    def __init__(self, p, s, d, tilt, z): self.p, self.s, self.d, self.z, self.a = p, s, d, z, RAD(tilt)
    def __call__(self, u, v, w=0.):
        u, v, w = np.broadcast_arrays(*(np.asarray(q, float) for q in (u, v, w))); u, v = rot2(u, v, self.a); return np.stack([self.p[0] + self.s * self.d * u, self.p[1] + self.s * v, self.z + self.s * w], -1).astype(float)
    def back(self, P): x, y = (P[:, 0] - self.p[0]) * self.d / self.s, (P[:, 1] - self.p[1]) / self.s; u, v = rot2(x, y, -self.a); return u, v, (P[:, 2] - self.z) / self.s


def feather(M, F, root, a0, L, w, w0, w1, bend=0., tip=.22, k=0, cup=.045, over=.030, nu=32, nv=9, side=1):
    """One blade: quill, two vanes, one edge a little higher, so that it lies on the next like a shingle."""
    u, v = 1 - (1 - np.linspace(0, 1, nu)) ** 1.5, np.linspace(-1, 1, nv)[None]; an = RAD(a0) + bend * u; ds = L * np.diff(u); x, y = root[0] + np.r_[0, np.cumsum(np.cos(an[:-1]) * ds)], root[1] + np.r_[0, np.cumsum(np.sin(an[:-1]) * ds)]
    hw = w * np.clip((1 - u) / tip, 0, 1) ** .55 * (.62 + .38 * np.clip(u / .45, 0, 1)) + .014; nick = 1 - .20 * np.exp(-((u - (.52 + .22 * math.sin(k * 2.7))) / .020) ** 2) * (math.sin(k * 5.1) > .1)      # here and there a vane has split
    W_ = (w0 + (w1 - w0) * u ** 1.3)[:, None] + cup * (1 - v ** 2) + over * v * side + .015 * np.exp(-(v / .13) ** 2) * (1 - .7 * u[:, None]) + .0045 * np.sin(u[:, None] * L * 58 + 6 * np.abs(v) + k) * sstep(.15, .4, np.abs(v))
    G = F(x[:, None] - np.sin(an)[:, None] * (hw * nick)[:, None] * v, y[:, None] + np.cos(an)[:, None] * (hw * nick)[:, None] * v, W_); M.crisp.shell(G if F.d > 0 else G[:, ::-1], .042 * F.s)


def fan(M, F, path, a, L, n, w, z0, seed=0, bend=.16, dz=.010, rows=3, arm=.13, tip=.20, slot=.0, bow=0., outer=1):
    """An open wing. path: shoulder, elbow, wrist, hand (u, v, w). a, L: angle and length of the innermost and the outermost feather."""
    rng = np.random.default_rng(seed + 90); P = spline(np.asarray(path, float), 80); J = lambda q: rng.uniform(1 - q, 1 + q); order = range(n) if outer > 0 else range(n - 1, -1, -1)
    ang = lambda f: a[0] + (a[1] - a[0]) * (f ** 1.25 + slot * f ** 5); ln = lambda f: (L[0] + (L[1] - L[0]) * sstep(.05, .86, f)) * (1 - .10 * sstep(.9, 1, f))
    for i, k in enumerate(order): f = k / (n - 1); b = P[int(f * 79)]; feather(M, F, b[:2], ang(f) + rng.normal(0, 1.2), ln(f) * J(.035), w * (1.10 - .34 * f), z0 + b[2] + dz * i, z0 + b[2] + dz * i - .05 + bow, bend * (1.2 - f) * np.sign(a[1] - a[0]) * -1, tip * (1 + .5 * (1 - f)), k + seed, side=outer)
    for r in range(rows):
        q = (.52, .33, .20)[r]; m = n - 1 - r
        for i in range(m): f = (i + .3) / m; b = P[int(f * 79)]; feather(M, F, b[:2], ang(f) + rng.normal(0, 2.5), ln(f) ** .72 * q * 1.12 * J(.07), w * (.98 - .08 * r), z0 + b[2] + dz * n + .035 * (r + 1), z0 + b[2] + dz * n + .035 * (r + 1) - .03, bend * .6, .55, i + 17 * r, over=.014, cup=.035, nu=24, side=outer)
    M.tube(F(P[:, 0], P[:, 1], P[:, 2] + z0 + .16), F.s * arm * np.interp(np.linspace(0, 1, 80), [0, .3, .65, 1], [1.15, .95, .72, .28]), seg=20, flat=.75)


def folded(M, F, at=(.40, 1.33), turn=0., k=1., z=0., seed=0, droop=0.):
    """The closed wing: one carved surface from shoulder to tip with three generations of feathers."""
    rng = np.random.default_rng(seed + 50); J = lambda q: rng.uniform(1 - q, 1 + q); na, nc = 260, 111; A = np.linspace(0, 1, na); c0 = np.array([(.40, 1.33, .84), (.14, 1.17, 1.005), (-.22, .955, 1.035), (-.66, .665, .955), (-1.14, .325, .80), (-1.62, -.04, .63)]); x, y = (c0[:, 0] - .40) * k, (c0[:, 1] - 1.33) * k; y = y - droop * (x / 2) ** 2; x, y = rot2(x, y, RAD(turn)); cl = spline(np.c_[at[0] + x, at[1] + y, c0[:, 2] + z], na)
    ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cl[:, :2], axis=0), axis=1))]; LT = ln[-1]; g = LT / 2.435; tg = np.gradient(cl[:, :2], axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); nr = np.c_[tg[:, 1], -tg[:, 0]]; HW = np.interp(A, [0, .10, .24, .42, .62, .82, .94, 1], [.16, .29, .355, .335, .255, .150, .070, .006]) * k; HW = np.convolve(np.pad(HW, 12, mode='edge'), np.ones(25) / 25, 'valid'); HW = HW * np.clip((1 - A) / .05, 0, 1) ** .5 + .004
    c = np.sin(np.linspace(-pi / 2, pi / 2, nc)) * .5 + np.linspace(-1, 1, nc) * .5; X, Y = np.broadcast_to(ln[:, None], (na, nc)) / g, HW[:, None] * c[None] / k; H_ = np.zeros((na, nc))
    def lay(x0, y0, an, L, w, lift, tip):
        an = RAD(an); dx, dy = X - x0, Y - y0; u = (dx * math.cos(an) + dy * math.sin(an)) / L; q = -dx * math.sin(an) + dy * math.cos(an); hw = w * np.clip((1 - u) / tip, 0, 1) ** .5; v = q / np.maximum(hw, 1e-4); ins = (np.abs(v) < 1) & (u > 0) & (u < 1); uu = np.clip(u, 0, 1); h = lift * uu ** .8 * (.55 + .45 * v) + .12 * w * (1 - v ** 2) * uu + .009 * np.exp(-(q / .009) ** 2) * uu * (1 - uu) * 3; np.maximum(H_, np.where(ins, h, 0), out=H_)
    LT_ = 2.435
    for i in range(6): f = i / 5; lay(.95 - .05 * f, .20 - .38 * f, -7 + 13 * f + rng.normal(0, .8), LT_ - 1.00 - .22 * f + .03 * rng.normal(), .062 + .010 * f, .034, .10)
    for i in range(7): f = i / 6; lay(.62 - .04 * f, .27 - .52 * f, -5 + 9 * f + rng.normal(0, 1), (.92 - .20 * f) * J(.05), .078, .046, .16)
    for i in range(7): f = i / 6; lay(.44, .30 - .58 * f, -3 + 6 * f + rng.normal(0, 1.5), (.50 - .06 * f) * J(.06), .078, .048, .30)
    for r in range(3):
        for i in range(6 + r % 2): f = (i + .5 * (1 - r % 2)) / 6; lay(.34 - .13 * r, .30 - .60 * f, rng.normal(0, 3), (.30 - .05 * r) * J(.07), .070, .030 - .007 * r, .55)
    e = np.interp(A, [0, .15, .35, .7, 1], [.34, .33, .20, .12, .05]); top = cl[:, 2][:, None] - e[:, None] * np.abs(c[None]) ** 2.6 + H_ * sstep(.05, .20, A)[:, None]; Yk = Y * k; px, py = cl[:, 0][:, None] + nr[:, 0][:, None] * Yk, cl[:, 1][:, None] + nr[:, 1][:, None] * Yk; low = np.minimum(top.min(1, keepdims=True), .60 + z) - .16; ib = np.linspace(nc - 1, 0, 12).astype(int); M.crisp.grid(np.concatenate([F(px, py, top), F(px[:, ib], py[:, ib], np.broadcast_to(low, (na, 12)))], 1)[:, ::int(-F.d)], lambda q: q, wrap_v=True)


def bird5(M, p, s=1., d=1, tilt=0, z=.1, seed=0, spine=None, chest=(.36, 1.16, .44), head=(.84, 2.02), hr=1., pitch=0., yaw=0., beak=(.40, 1., 0.), eye='open', crest=0, tail=(201, 1.72, 17, 6, .12), wing=None, legs=(-.20, .08), stand=.46, scales=0., loose=1., throat=0.):
    """spine: (u, v, radius) from the root of the tail to the neck. head: centre of the skull; pitch lifts the beak, yaw turns the face to the viewer. beak: length, thickness, how far open."""
    F = Frame(p, s, d, tilt, z); rng = np.random.default_rng(seed + 50); f0 = M.facet, M.melt; spine = spine or [(-1.28, .42, .07), (-1.00, .54, .17), (-.62, .72, .32), (-.18, .96, .465), (.20, 1.20, .52), (.46, 1.46, .445), (.62, 1.72, .345), (.74, 1.92, .30)]
    ph, ya = RAD(pitch), RAD(yaw); D = np.array([math.cos(ph) * math.cos(ya), math.sin(ph), math.cos(ph) * math.sin(ya)]); sd = np.cross(D, [0, 1, 0]); sd /= np.linalg.norm(sd); sd = -sd if sd[2] < 0 or (abs(sd[2]) < 1e-6 and sd[0] > 0) else sd; upv = np.cross(sd, D); upv = upv if upv[1] > 0 else -upv; H = np.array([*head, .52]); at_ = lambda a, b, c=0.: H + hr * (a * D + b * upv + c * sd)
    b = Soup(); K = spline(np.array(spine, float), 90); b.tube(F(K[:, 0], K[:, 1], .46), K[:, 2] * s, seg=60, flat=.88); b.ball(F(*H), (.315 * s * hr, .290 * s * hr, .30 * s * hr), n=40); b.ball(F(*at_(.16, -.045)), (.245 * s * hr, .215 * s * hr, .225 * s * hr), n=30); b.ball(F(*at_(.30, -.025)), (.15 * s * hr, .125 * s * hr, .14 * s * hr), n=24); nk = .62 * H + .38 * np.array([K[-1, 0], K[-1, 1], .48]); b.ball(F(*nk), (.275 * s * hr, .275 * s * hr, .28 * s * hr), n=24); b.ball(F(chest[0], chest[1], .56), (chest[2] * s, (chest[2] + .02) * s, .42 * s), n=36)
    if throat: b.ball(F(*at_(-.03, -.30)), (.22 * s * hr * throat, .30 * s * hr * throat, .24 * s * hr), n=26)
    for u in legs: b.tube(np.vstack([F(u - .08, stand + .42, .46), F(u - .04, stand + .13, .50), F(u, stand - .06, .50)]), s * np.array([.21, .15, .075]), seg=20)
    me = fuse(b, .026 * s, 30, .62, .10); v, _, n = read_mesh(me); u_, w_, q_ = F.back(v); low = np.exp(-((u_ - chest[0] + .5) / .6) ** 2 - ((w_ - chest[1] + .45) / .36) ** 2); dsp = .012 * noise2(u_ * 2.2, w_ * 2.2 + seed, 1) + loose * .034 * low * noise2(u_ * 5.5 + 3 * w_, w_ * 2.0 - 2 * u_, 1)
    if True:                                                                       # breast feathers in soft rows, largest in the middle, lost towards throat and belly
        r = np.hypot(u_ - chest[0] + .9, w_ - chest[1] - 1.1) * 6.4; a = np.arctan2(w_ - chest[1] - 1.1, u_ - chest[0] + .9) * 11; fr = r % 1; c_ = np.abs((a + .5 * (np.floor(r) % 2)) % 1 * 2 - 1); far = np.hypot(u_ - H[0], w_ - H[1]); dsp = dsp + (.010 + scales * .020 * np.exp(-((u_ - chest[0] - .12) / .42) ** 2 - ((w_ - chest[1] - .05) / .50) ** 2)) * fr ** 1.6 * (1 - c_ ** 2.4) * sstep(.30, .62, far); al = (u_ - spine[0][0]) * (H[1] - spine[0][1]) - (w_ - spine[0][1]) * (H[0] - spine[0][0]); dsp = dsp + .0045 * noise2(al * 15, (u_ + w_) * 2.2 + seed, 1)      # fine lie of the plumage
    v += n * (s * dsp)[:, None]; M.facet, M.melt = .0, .25; M.add(v, faces(me)); bpy.data.meshes.remove(me)
    L, th, op = beak; t = np.linspace(0, 1, 30)[:, None]
    for q, k, l, off in ((op * .55, .084, 1., .022), (-op * .45, .062, .93, -.024)):
        e = D * math.cos(RAD(q)) + upv * math.sin(RAD(q)); C = at_(.30, off) + (e * t - upv * .055 * t ** 2) * L * l; M.fine.tube(F(*C.T), s * th * (k * (1 - t[:, 0]) ** .75 + .004), seg=20)
    if op > 8: M.fine.ball(F(*at_(.36, 0)), (.055 * s, .05 * s, .05 * s), n=14)
    for sg in ((1, -1) if yaw > 25 else (1,)):
        q = np.linspace(0, 2 * pi, 40); E = at_(.165, .062, .236 * sg)
        if eye == 'open':
            M.fine.ball(F(*(E + sd * sg * .012)), s * .044 * hr, n=18); R = E[None] + hr * (.064 * np.cos(q)[:, None] * D + .054 * np.sin(q)[:, None] * upv); M.tube(F(*R.T), s * .012, seg=8); t_ = np.linspace(-1, 1, 24)[:, None]; B = E[None] + hr * (t_ * .115 * D + (.088 - .045 * t_ ** 2 + .012 * t_) * upv) - sd * sg * .012; M.tube(F(*B.T), s * .015 * (1 - .7 * t_[:, 0] ** 2), seg=8)
        else:                                                                         # asleep, content: the lid is one downward curve with a few lashes
            t_ = np.linspace(-1, 1, 30)[:, None]; B = E[None] + hr * (t_ * .105 * D - (.050 - .075 * t_ ** 2) * upv) + sd * sg * .018; M.fine.tube(F(*B.T), s * .019 * (1 - .55 * np.abs(t_[:, 0]) ** 3), seg=10); M.ball(F(*(E - sd * sg * .02)), (.080 * s * hr, .066 * s * hr, .045 * s), n=18)
    for i in range(crest):
        f = i / max(1, crest - 1); q = at_(.02 - .20 * f, .245 - .02 * f); t_ = np.linspace(0, 1, 22); e = math.atan2(D[1], D[0]) + RAD(112 + 34 * f); l = (.50 - .20 * abs(f - .35)) * hr; x_, y_ = q[0] + np.cumsum(np.cos(e + .9 * t_)) * l / 22, q[1] + np.cumsum(np.sin(e + .9 * t_)) * l / 22; M.fine.tube(F(x_, y_, .52 + .10 * (i % 2) - .05 * t_), s * (.040 * np.sin(pi * np.clip(t_ * .82 + .12, 0, 1)) ** .8 + .004), seg=10, flat=.5)
    a, TL, sp, nt, tw = tail; root = spine[0]
    for k in sorted(range(nt), key=lambda k: -abs(k - (nt - 1) / 2)): f = (k - (nt - 1) / 2) / ((nt - 1) / 2); feather(M, F, (root[0] + .42 * math.cos(RAD(a + 180)), root[1] + .42 * math.sin(RAD(a + 180)) + .045 * f), a - sp * .5 * f + rng.normal(0, .9), TL * (1 - .13 * abs(f) ** 1.4) * rng.uniform(.96, 1.03), tw * rng.uniform(.9, 1.1), .38 + .07 * (1 - abs(f)), .30 + .06 * (1 - abs(f)), -.07 * f, .13, k)
    if wing is not None:
        pr = spline(np.vstack([F(wing['at'][0] + .04, wing['at'][1] + .03, .56), F(wing['at'][0] - .24, wing['at'][1] - .12, .76), F(wing['at'][0] - .74, wing['at'][1] - .42, .66)]), 50); M.tube(pr, s * .25 * wing.get('k', 1.) * np.sin(np.linspace(.30, 2.9, 50)) ** .7, seg=36, flat=.66); folded(M, F, seed=seed, **wing)
    for u, w in zip(legs, (.50, .56)):
        M.tube(np.vstack([F(u - .01, stand, w), F(u + .03, stand * .52, w + .03), F(u + .03, .05, w)]), s * np.array([.062, .046, .055]), seg=14)
        for o, l in ((.17, .22), (.04, .28), (-.09, .24)): M.tube(spline(np.vstack([F(u + .03, .07, w + .01), F(u + .03 + o * .6, .10, w + .10), F(u + .03 + o * 1.3, -.02, w + .13), F(u + .03 + o * 1.5, -l * .7, w + .03)]), 20), s * np.linspace(.052, .024, 20), seg=10)
    M.facet, M.melt = f0; return F


# ------------------------------------------------------------------ the characters
def singer(M, p, s, d, z):
    """Early morning on the old limb: drawn up tall, throat full, the whole body behind one note."""
    return bird5(M, p, s, d, 6, z, 11, [(-.92, .16, .07), (-.78, .36, .17), (-.55, .66, .33), (-.20, 1.02, .47), (.10, 1.38, .49), (.28, 1.72, .41), (.36, 2.02, .34), (.40, 2.22, .30)], (.16, 1.30, .45), (.46, 2.40), 1.0, 38, 14, (.40, .95, 34), 'open', 4, (238, 1.45, 13, 6, .115), dict(at=(.12, 1.62), turn=26, k=.90, droop=.10), (-.22, .06), .44, 1.0, .6, 1.0)


def wren(M, p, s, d, z):
    """A small round one that has seen you. Tail up, head on one side."""
    return bird5(M, p, s, d, -6, z, 23, [(-.80, 1.02, .08), (-.66, .98, .22), (-.40, .92, .40), (-.02, .96, .52), (.28, 1.12, .50), (.46, 1.32, .42), (.54, 1.46, .36)], (.24, 1.00, .47), (.64, 1.66), 1.10, 9, 26, (.33, .70, 0), 'open', 0, (122, 1.12, 20, 5, .100), dict(at=(.20, 1.32), turn=16, k=.70), (-.10, .18), .40, .9, 1.5)


def landing(M, p, s, d, z):
    """The moment before the feet close: wings still up, tail spread as a brake, eyes on the branch."""
    F = Frame(p, s, d, 8, z); fan(M, F, [(.02, 1.42, .10), (.10, 2.02, .06), (-.22, 2.72, .02), (-.42, 3.10, .0)], (158, 74), (1.10, 1.95), 15, .125, .10, 5, slot=.12, outer=-1)              # the far wing, lower in the plaster
    B = bird5(M, p, s, d, 8, z, 37, [(-.98, .34, .07), (-.82, .50, .18), (-.52, .76, .33), (-.16, 1.06, .46), (.16, 1.36, .48), (.40, 1.64, .40), (.56, 1.88, .33)], (.20, 1.26, .44), (.76, 2.06), .98, -24, 8, (.40, .9, 10), 'open', 0, (222, 1.42, 62, 8, .14), None, (.02, .30), .56, .8, .8)
    fan(M, F, [(.22, 1.52, .42), (-.22, 2.00, .52), (-.92, 2.34, .48), (-1.30, 2.62, .42)], (232, 122), (1.05, 2.05), 16, .130, .34, 9, slot=.14, bow=-.03, outer=1); return B


def pair(M, p1, p2, s, z):
    """Two that share one branch. The tall one has bent down and put a wing round the small one; both have closed their eyes."""
    F = Frame(p1, s, 1, -4, z); fan(M, F, [(.46, 1.52, .16), (1.05, 2.10, .10), (1.95, 2.28, .06), (2.62, 2.10, .02)], (-104, -28), (1.25, 1.62), 15, .135, .02, 3, bend=.10, slot=.10, outer=-1)                   # the far wing, laid behind the little one like a blanket
    bird5(M, p1, s, 1, -4, z, 41, [(-1.18, .30, .07), (-.98, .48, .17), (-.66, .74, .31), (-.26, 1.08, .43), (.06, 1.42, .45), (.26, 1.78, .36), (.40, 2.08, .28), (.52, 2.28, .27)], (.12, 1.28, .42), (.74, 2.40), .96, -34, 0, (.36, .85, 0), 'closed', 5, (214, 1.80, 12, 6, .11), dict(at=(.10, 1.60), turn=10, k=.98), (-.24, .02), .46, .5, .5)
    bird5(M, p2, s * .80, -1, 4, z + .10, 43, [(-1.00, .60, .08), (-.82, .66, .22), (-.50, .78, .42), (-.08, .92, .56), (.24, 1.08, .55), (.42, 1.28, .46), (.52, 1.44, .40)], (.20, .98, .52), (.62, 1.66), 1.14, 26, 0, (.27, .70, 0), 'closed', 0, (196, 1.10, 16, 5, .105), dict(at=(.18, 1.30), turn=8, k=.76), (-.12, .14), .36, 1.1, 1.7)


def swallow(M, p, s, rz, kind, seed=0):
    """kind: 'glide' (from above, leaning into a curve), 'climb' (from the side, wings at the top of the beat), 'dive' (arms drawn in)."""
    M.as_(.2, .5); F = Frame((p[0], p[1]), s, 1 if kind != 'climb' else -1, rz, .22)
    def body(K, flat=.92): C = spline(np.array(K, float), 70); M.tube(F(C[:, 0], C[:, 1], .20), C[:, 2] * s, seg=44, flat=flat, disp=lambda t, a: s * (.008 * noise2(t * 16, a * 3 + seed, 1)))
    def streamer(P, w0): q = spline(np.array(P, float), 46); t = np.linspace(0, 1, 46); T = np.gradient(q[:, :2], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); W = (w0 * (1 - t) ** .62 * (.55 + .45 * sstep(0, .3, t)) + .003)[:, None] * np.linspace(-1, 1, 9); M.crisp.shell(F(q[:, :1] - T[:, 1:] * W, q[:, 1:2] + T[:, :1] * W, q[:, 2:] + .03 * np.linspace(-1, 1, 9)), .06 * s)
    if kind == 'glide':
        body([(-.80, .0, .05), (-.55, .0, .12), (-.15, .0, .21), (.30, .0, .245), (.62, .02, .20), (.86, .05, .185), (1.04, .08, .11), (1.14, .09, .04)]); M.fine.tube(F(np.linspace(1.08, 1.30, 12), np.linspace(.09, .11, 12), .20), s * np.linspace(.050, .006, 12), seg=12); [M.fine.ball(F(.95, .065 + o, .275), s * .027, n=12) for o in (-.125, .125)]
        fan(M, F, [(.40, .12, .10), (.62, .62, .12), (.42, 1.18, .10), (.20, 1.50, .06)], (178, 128), (.66, 1.75), 15, .105, .10, 3, bend=.24, arm=.115, outer=-1); G = Frame(F.p, s, 1, rz, .22); fan(M, G, [(.40, -.12, .10), (.70, -.52, .16), (.58, -1.02, .20), (.40, -1.30, .20)], (182, 226), (.62, 1.50), 15, .105, .12, 4, bend=.22, arm=.115, outer=1)
        streamer([(-.62, .06, .12), (-1.15, .20, .13), (-1.95, .62, .08)], .085); streamer([(-.62, -.06, .12), (-1.20, -.14, .14), (-2.10, -.22, .10)], .085); [streamer([(-.55, o * .03, .10), (-1.25, o * .08, .10)], .09) for o in (-1, 1)]
    elif kind == 'climb':
        body([(-.90, -.34, .05), (-.66, -.22, .12), (-.26, -.04, .22), (.18, .12, .27), (.52, .30, .23), (.80, .52, .215), (.98, .64, .12), (1.06, .68, .05)], .85)
        for q, l in ((9, .24), (-9, .21)): e = RAD(34 + q); t = np.linspace(0, 1, 14); M.fine.tube(F(1.00 + l * t * math.cos(e), .655 + l * t * math.sin(e), .22), s * (.050 * (1 - t) ** .8 + .004), seg=12)
        M.fine.ball(F(.86, .60, .40), s * .038, n=14); fan(M, F, [(.18, .26, .0), (.42, .84, -.03), (.30, 1.40, -.05), (.20, 1.72, -.06)], (150, 84), (.62, 1.55), 14, .105, .04, 7, bend=.18, arm=.10, outer=-1); fan(M, F, [(.10, .22, .20), (-.02, .80, .26), (-.42, 1.26, .24), (-.70, 1.50, .20)], (205, 122), (.66, 1.72), 15, .108, .16, 8, bend=.20, arm=.115)
        streamer([(-.70, -.24, .14), (-1.25, -.62, .14), (-1.90, -1.30, .08)], .080); streamer([(-.70, -.20, .16), (-1.40, -.46, .15), (-2.25, -.74, .09)], .080)
    else:
        body([(-.95, .0, .05), (-.60, .0, .13), (-.10, .0, .215), (.36, .0, .235), (.68, -.01, .19), (.92, -.02, .175), (1.08, -.03, .10), (1.18, -.03, .04)]); M.fine.tube(F(np.linspace(1.12, 1.34, 12), -.03, .20), s * np.linspace(.050, .006, 12), seg=12); M.fine.ball(F(.98, .10, .28), s * .027, n=12)
        fan(M, F, [(.44, .12, .10), (.74, .40, .12), (.40, .74, .12), (.02, .80, .08)], (176, 172), (.60, 1.95), 13, .092, .10, 12, bend=.10, arm=.11, outer=-1); fan(M, F, [(.44, -.12, .10), (.70, -.34, .16), (.34, -.60, .18), (-.04, -.62, .16)], (184, 190), (.60, 1.85), 13, .092, .12, 13, bend=.10, arm=.11)
        streamer([(-.70, .03, .12), (-1.40, .08, .11), (-2.15, .20, .06)], .070); streamer([(-.70, -.03, .12), (-1.40, -.06, .12), (-2.20, -.08, .06)], .070)
    M.as_()


def swallows5(M):
    """Three at three moments: the first leans into the curve, the second climbs after it, calling, the third, far off, drops with its arms drawn in."""
    swallow(M, (-1.9, .25), 1.12, 118, 'glide', 1); swallow(M, (1.75, -1.25), .86, 14, 'climb', 2); swallow(M, (3.35, 1.95), .58, -128, 'dive', 3)
