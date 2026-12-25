"""Third sculpting kit. Wood is built from turning planes, not grooves; fine marks are rare and die out; contact with the wall is found and lost."""
from clay import *


def limb3(M, P, R, seed=0, twist=.30, planes=.55, knots=(), grain=.5, tip='taper', flat=.88, n=None, collar=0.0):
    """P: points (x, y, z). R: radii at even steps along the limb. knots: (t, angle in degrees from the right-hand side, size)."""
    P = spline(np.asarray(P, float), 260); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n = n or max(40, int(L / .032)); C = resample(P, n); t = np.linspace(0, 1, n); s = t * L
    R = np.asarray(R, float); r = spline(np.c_[np.linspace(0, 1, len(R)), R], 200); r = np.interp(t, r[:, 0], r[:, 1]); r = np.maximum(r, .018)
    r = r * (1 + .07 * noise2(s * .42, 0 * s + seed * 1.7, 1))
    if collar: r = r + collar * r[0] * np.exp(-(s / (1.7 * r[0] + .05)) ** 1.8)
    for k, _, h in knots: r = r * (1 + .10 * h * np.exp(-((t - k) * L / (1.5 * r)) ** 2))
    if tip == 'taper': r = r * np.clip((L - s) / (5 * r[-1] + .10), .05, 1) ** .6
    T = np.gradient(C[:, :2], axis=0); hd = np.unwrap(np.arctan2(T[:, 1], T[:, 0])); kap = np.gradient(hd, s); w = max(3, int(.35 / (L / n)) | 1); kap = np.convolve(np.pad(kap, w // 2, 'edge'), np.ones(w) / w, 'valid')
    rm = float(r.mean())

    def disp(q, a):
        q, a = (np.array(v) for v in np.broadcast_arrays(q, a)); S = q * L; Rr = np.interp(S, s, r); K = np.interp(S, s, kap)
        ph = twist * S / max(rm, .22) * .55 + .9 * noise2(S * .28, 0 * S + seed, 1)
        d = (.085 + .06 * noise2(S * .33, 0 * S + seed + 7, 1)) * np.cos(2 * (a - ph))                                         # never round
        b = a - .8 * ph + .32 * np.sin(a + seed) + .20 * np.sin(2 * a - .5 * ph + 2 * seed); m = 5; c = np.mod(b, 2 * pi / m) - pi / m      # broad planes, softly turned into one another
        pol = math.cos(pi / m) / np.cos(c); soft = pol - .035 * np.exp(-((np.abs(c) - pi / m) / .20) ** 2)
        d += planes * (.45 + .55 * sstep(-.5, .4, noise2(S * .30, a * .5 + seed + 3, 1))) * (soft - .91)
        ins = np.clip(-np.cos(a) * np.sign(K), 0, 1) * np.clip(np.abs(K) * Rr * 1.5, 0, 1)                                         # the inside of a bend is pushed together, the outside is stretched flat
        out = np.clip(np.cos(a) * np.sign(K), 0, 1) * np.clip(np.abs(K) * Rr * 1.5, 0, 1); u = S / (.42 * Rr + .03) + 1.6 * noise2(S * 1.1, a * .8 + seed, 1)
        d += ins * (.06 - .085 * np.abs(np.sin(u * .5 * pi)) ** 6) - .05 * out
        if grain and rm > .13:                                                                                                       # a few drawn marks, in patches
            g = sstep(.18, .55, noise2(S * .26 / max(rm, .3) ** .5, a * .55 + 2.3 * seed, 1)); wv = a * Rr * 4.2 + 1.3 * noise2(S * .55, a * .9 + seed, 1) + .35 * S * twist
            d += grain * g * (.050 * (.42 - np.abs(noise2(S * .22, wv, 1)) * 2.0).clip(-.6, .42) + .018 * noise2(S * .5, wv * 2.4, 1))
            d += grain * (1 - g) * .020 * noise2(S * .8, a * 1.6 + seed, 1)
        o = d * Rr
        for k, an, h in knots:
            x, y = (S - k * L) / (.80 * rm + .05), GR(a - math.radians(an)) * Rr / (.62 * rm + .05); e = np.hypot(x, y) + .10 * noise2(S * 2, a * 2, 1)
            o += rm * h * (.20 * np.exp(-(e / 1.05) ** 2) + .07 * np.exp(-((e - .62) / .22) ** 2) - .11 * np.exp(-(e / .36) ** 2))
        return o
    M.tube(C, r, seg=int(np.clip(2 * pi * max(R) / .034, 14, 170)), disp=disp, flat=flat)
    if tip == 'cut': M.ball(C[-1], (r[-1] * 1.0, r[-1] * 1.0, r[-1] * .82), None, lambda D: .05 * noise(D, 2.0) - .14 * np.clip(D @ (T3 := (C[-1] - C[-5]) / np.linalg.norm(C[-1] - C[-5])) - .55, 0, 1), 26)
    return C, r


def at(C, r, t):
    """Point, heading (degrees) and radius on a limb."""
    k = int(np.clip(t, 0, 1) * (len(C) - 1)); T = C[min(k + 3, len(C) - 1)] - C[max(k - 3, 0)]; return C[k], math.degrees(math.atan2(T[1], T[0])), r[k]


# ------------------------------------------------------------------ one mass out of many
def fuse(soup, voxel=.028, it=24, kc=.62, ka=.03):
    """Several masses become one piece of clay: hollows between them are filled by the thumb, crests stay."""
    ob = bpy.data.objects.new('f', to_mesh('f', np.vstack(soup.v), np.vstack(soup.f))); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    me = evaluated(ob); bpy.data.objects.remove(ob); v, e, n = read_mesh(me); deg = np.bincount(e.ravel(), minlength=len(v)).astype(float)
    for k in range(it):
        Lp = laplace(v, e, deg); s = (Lp * n).sum(1) / voxel; v += Lp * (kc * np.clip(s * 6, 0, 1) + ka)[:, None]
        if k % 3 == 2: me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.update(); _, _, n = read_mesh(me)
    me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.update(); return me


def faces(me):
    me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); return np.c_[t, np.full(len(t), -1)] if False else t


class Wood:
    """Limbs are gathered first, fused into one growing body, and only then marked, sparingly, along the grain."""

    def __init__(self, M, seed=0): self.M, self.seed, self.s, self.L = M, seed, Soup(), []

    def limb(self, P, R, seed=0, child=False, **k):
        C, r = limb3(self.s, P, R, seed + self.seed * 31, grain=0, collar=.30 if child else 0, **k); self.L.append((C, r, child)); return C, r

    def twig(self, C, r, t, side, L, turn=.7, curl=-.6, z1=.2, rel=.55, seed=0, end=.022):
        """A shoot that leaves along the parent's own direction, then turns away."""
        p, h, R = at(C, r, t); Q = gesture(p, h + side * 14, L, side * turn, side * curl, .16, seed + self.seed, max(p[2] - .1 * R, .08), z1); q = max(.055, rel * R); return self.limb(Q[::6], [q, q * .74, q * .58, q * .42, end], seed, True, planes=.3)

    def done(self, grain=1.0, voxel=.028):
        me = fuse(self.s, voxel); v, _, n = read_mesh(me); cc = np.vstack([c for c, _, _ in self.L]); st = max(1, len(cc) // 9000); rr = np.concatenate([r for _, r, _ in self.L]); ss, tt, ll, ch = [], [], [], []
        for i, (C, r, q) in enumerate(self.L):
            d = np.linalg.norm(np.diff(C, axis=0), axis=1); ss.append(np.r_[0, np.cumsum(d)]); T = np.gradient(C, axis=0); tt.append(T / np.linalg.norm(T, axis=1, keepdims=True)); ll.append(np.full(len(C), i)); ch.append(np.full(len(C), q))
        ss, tt, ll, ch = np.concatenate(ss), np.vstack(tt), np.concatenate(ll), np.concatenate(ch); K = KDTree(len(cc[::st])); [K.insert(q, i * st) for i, q in enumerate(cc[::st].tolist())]; K.balance()
        up = np.where(v[:, 2] > -.02)[0]; j = np.array([K.find(q)[1] for q in v[up].tolist()]); p, C, T, R, S, I = v[up], cc[j], tt[j], rr[j], ss[j], ll[j]
        S = S + ((p - C) * T).sum(1); N = np.stack([-T[:, 1], T[:, 0], 0 * S], -1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; a = np.arctan2(p[:, 2] - C[:, 2], ((p - C) * N).sum(1)); k = I * 7.3 + self.seed
        near = np.where(ch[j], np.exp(-(S / (2.2 * R + .1)) ** 2), 0)                                                 # tension lines gather where a limb leaves its parent
        g = np.clip(sstep(.12, .50, noise2(S * .30, a * .6 + k, 1)) + .9 * near, 0, 1); W = a * np.maximum(R, .12); warp = .55 * noise2(S * .5, W * 1.1 + k, 1)
        c1 = np.exp(-(noise2(S * .24 + k, W * 2.3 + warp + .10 * S, 1) / .085) ** 2) * sstep(-.35, .35, noise2(S * .55, W * 1.6 + k + 9, 1)); c2 = noise2(S * .40, W * 7.5 + 2 * warp, 1)
        d = -.042 * g * c1 + .010 * g * c2 + .022 * noise2(S * .8, a * 1.1 + k, 1); dot = noise(np.stack([S * 1.7, W * 2.6, k], -1), 1.0); d += .022 * sstep(.55, .78, dot)
        d = d * np.clip(R / .34, .12, 1.25) * grain * sstep(-.02, .12, p[:, 2]); full = np.zeros(len(v)); full[up] = d; me2, e, _ = read_mesh(me); deg = np.bincount(e.ravel(), minlength=len(v)).astype(float); 
        for _ in range(3): full = full + .6 * laplace(np.repeat(full[:, None], 3, 1), e, deg)[:, 0]
        
        v += n * full[:, None]; f0 = self.M.facet, self.M.melt; self.M.facet, self.M.melt = .22, .9; self.M.add(v, faces(me)); self.M.facet, self.M.melt = f0; bpy.data.meshes.remove(me)


# ------------------------------------------------------------------ calm leaves
def leaf4(M, p, ang, L=1.4, w=.36, fold=.35, bend=.2, roll=0.0, tilt=0.0, z=.2, z1=None, seed=0, veins=.35, res=(60, 33), melt=.5, arch=.13, blunt=False):
    """One sheet with a spine. fold: how far the halves stand up. tilt: the whole blade turns on its spine, so one half is lost. z1: height of the tip; below nothing it sinks into the wall."""
    rng = np.random.default_rng(abs(int(seed)) + 11); u, v = np.linspace(0, 1, res[0]), np.linspace(-1, 1, res[1]); U, V = np.meshgrid(u, v, indexing='ij'); A = np.abs(V)
    a = math.radians(ang) + bend * u + rng.normal(0, .14) * u ** 3; ds = L / (res[0] - 1); cx, cy = p[0] + np.r_[0, np.cumsum(np.cos(a[:-1]))] * ds, p[1] + np.r_[0, np.cumsum(np.sin(a[:-1]))] * ds
    pk = rng.uniform(.60, .84, 2); hw = rng.uniform(.88, 1.10, 2); prof = lambda i: w * hw[i] * (np.sin(pi * u ** pk[i]) ** .95 * (1 - .30 * u ** 2) * (1 - .55 * sstep(.70, 1, u)) + .07 * np.exp(-(u / .05) ** 2))[:, None]
    if blunt: prof = lambda i: w * hw[i] * (np.clip(np.sin(pi * np.clip(u, 0, 1) ** 1.42), 0, 1) ** .62 * (1 + .05 * np.abs(np.sin(u * 26))) + .05 * np.exp(-(u / .05) ** 2))[:, None]
    wid = np.where(V < 0, prof(0), prof(1)) * (1 + .035 * noise2(U * 4, np.sign(V) + seed, 1) * A ** 2)
    th = tilt * (.35 + .65 * np.sin(pi * np.clip(u, 0, 1) * .85)[:, None]) + rng.normal(0, .10); x_ = wid * V; h = wid * (fold * A ** 1.35 * (1 - .35 * U)) - .30 * w * np.exp(-(V / (.10 + .05 * (1 - U))) ** 2) * sstep(1, .75, U) * sstep(0, .06, U)
    ph = U * rng.uniform(4, 5.4) - A * 1.25; h = h + veins * .10 * w * (np.abs(np.sin(pi * ph)) ** .8 - .6) * np.sin(pi * A ** .8) * sstep(.05, .25, U) * sstep(.95, .65, U) * (.4 + .6 * sstep(-.3, .4, noise2(U * 2, V + seed, 1)))
    h = h + .10 * w * noise2(U * 1.6, V * .9 + seed, 1) - roll * w * sstep(.55, 1, A) ** 2 * np.where(V > 0, 1, .3); side = x_ * np.cos(th) - h * np.sin(th); Z = x_ * np.sin(th) + h * np.cos(th)
    z1 = z if z1 is None else z1; Z = Z + z + (z1 - z) * u[:, None] ** 1.3 + arch * L * np.sin(pi * u ** .9)[:, None]
    f0 = M.facet, M.melt; M.facet, M.melt = .10, melt; M.shell(np.stack([cx[:, None] - np.sin(a)[:, None] * side, cy[:, None] + np.cos(a)[:, None] * side, Z], -1), .085 * (1 - .5 * A ** 2) + .02); M.facet, M.melt = f0


def spray(M, C, r, n=4, size=1.0, seed=0, spread=62, first=None, sunk=0.0):
    """Leaves at a twig's end, each on its own short stalk, at its own age and angle."""
    rng = np.random.default_rng(abs(int(seed)) + 3); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))][-1]; sd = rng.choice([-1, 1])
    for i in range(n):
        back = .0 if i == 0 else (.10 + .24 * i * rng.uniform(.75, 1.25)) * size; p, h, q = at(C, r, 1 - back / L_); sd = -sd if rng.random() < .8 else sd; o = rng.uniform(-14, 14) if i == 0 else sd * spread * rng.uniform(.62, 1.25)
        L = size * (rng.uniform(1.2, 1.7) if i == 0 else rng.uniform(.60, 1.45)); w = L * rng.uniform(.17, .29); deep = rng.random() < sunk; kind = rng.random(); e = math.radians(h + o * .6); s = .16 * size * rng.uniform(.6, 1.4); q_ = (p[0] + s * math.cos(e), p[1] + s * math.sin(e))
        z = max(p[2], .03) + (0 if deep else .05 * i); M.tube(np.array([p, [(p[0] + q_[0]) / 2, (p[1] + q_[1]) / 2, z + .02], [*q_, z + .02]]), np.linspace(max(.03, q[()] if hasattr(q, 'shape') else q), .030, 3), seg=10)
        leaf4(M, q_, h + o, L, w * (.55 if kind > .85 else 1), .25 if kind < .4 else (.75 if kind < .7 else .45), -np.sign(o) * rng.uniform(.05, .75), rng.uniform(0, .5), (rng.uniform(.55, 1.0) * rng.choice([-1, 1]) if .4 < kind < .85 else rng.uniform(-.3, .3)), z, -.07 if deep else z * rng.uniform(.6, 1.35), seed * 7 + i, melt=1.4 if deep else .5)


def trace(M, p, ang, L, seed=0, n=5, size=.9, z=.015):
    """A twig that the wall has nearly closed over."""
    C = gesture(p, ang, L, .5, -.9, .12, seed, z + .035, .0); M.as_(.1, 1.0); r = np.linspace(.070, .030, len(C)); M.tube(C, r, seg=14, flat=.8); rng = np.random.default_rng(seed + 9)
    for i in range(n):
        q, h, _ = at(C, r, .28 + .70 * i / max(1, n - 1)); o = 0 if i == n - 1 else (-1) ** i * rng.uniform(32, 62); leaf4(M, q[:2], h + o, size * rng.uniform(.75, 1.25), size * rng.uniform(.20, .28), .10, -np.sign(o) * .4, 0, rng.uniform(-.10, .10), .055, rng.uniform(-.03, .05), seed + i, .5, melt=.9, arch=.02)
    M.as_()


def stroke(M, pts, w=.3, h=.05, seed=0):
    """One wide pull of the spatula: begins from nothing, leans on one side, dies away."""
    C = spline(np.asarray(pts, float), 150)[:, :2]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); q = np.linspace(-1, 1, 150); e = np.clip(1 - q ** 2, 0, 1) ** 1.1 * (.75 + .4 * noise2(q * 2, 0 * q + seed, 1)); v = np.linspace(-1, 1, 21)[None]; pr = np.clip(1 - np.abs(v) ** 2.2, 0, 1) * (.35 + .65 * sstep(-.9, .7, v))
    W = w * np.clip(e, .04, 2)[:, None] * v; M.facet, M.melt, f0 = 0., 1., (M.facet, M.melt); M.shell(np.stack([C[:, :1] - T[:, 1:] * W, C[:, 1:] + T[:, :1] * W, h * e[:, None] * pr - .012], -1), .08); M.facet, M.melt = f0


# ------------------------------------------------------------------ bird: anatomy first
def bird4(M, p, s=1.0, d=1, tilt=0, seed=0, z=.1, look=0.0):
    """p: where the feet hold. Head, breast and back are one calm mass; feathers belong to the wing and the tail."""
    rng = np.random.default_rng(abs(int(seed)) + 50); ct, st = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))

    def pt(u, v, w=0.0):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); u, v = u * ct - v * st, u * st + v * ct; return np.stack(np.broadcast_arrays(p[0] + s * d * u, p[1] + s * v, z + s * np.asarray(w, float)), -1).astype(float)
    b = Soup(); K = spline(np.array([(-1.28, .42, .07), (-1.00, .54, .17), (-.62, .72, .32), (-.18, .96, .465), (.20, 1.20, .52), (.46, 1.46, .445), (.62, 1.72, .345), (.74, 1.92, .30)]), 90); b.tube(pt(K[:, 0], K[:, 1], .46), K[:, 2] * s, seg=60, flat=.88)
    b.ball(pt(.84, 2.02 + look, .52), (.345 * s, .325 * s, .31 * s), n=40); b.ball(pt(1.02, 1.97 + look, .52), (.24 * s, .22 * s, .22 * s), n=30); b.ball(pt(.36, 1.16, .56), (.44 * s, .46 * s, .42 * s), n=36)               # skull, face, breast
    for u in (-.22, .06): b.tube(np.vstack([pt(u - .08, .86, .46), pt(u - .04, .58, .50), pt(u, .40, .50)]), s * np.array([.21, .15, .075]), seg=20)                                                                 # thighs under the belly feathers
    me = fuse(b, .026 * s, 34, .62, .10); v, _, n = read_mesh(me); u_ = ((v - pt(0, 0)) @ np.array([d * ct, st, 0])) / s; w_ = ((v - pt(0, 0)) @ np.array([-d * st, ct, 0])) / s
    low = np.exp(-((u_ + .30) / .5) ** 2 - ((w_ - .66) / .30) ** 2); v += n * (s * (.012 * noise2(u_ * 2.2, w_ * 2.2 + seed, 1) + .030 * low * noise2(u_ * 5.5 + 3 * w_, w_ * 2.0 - 2 * u_, 1)))[:, None]                    # only the belly is a little loose
    f0 = M.facet, M.melt; M.facet, M.melt = .0, .25; M.add(v, faces(me)); bpy.data.meshes.remove(me)
    hx, hy = 1.19, 1.985 + look; t = np.linspace(0, 1, 30)
    for dy, w, L in ((.020, .084, .40), (-.024, .062, .375)): M.fine.tube(pt(hx - .07 + L * t, hy + dy - .055 * t ** 2, .52), s * (w * (1 - t) ** .75 + .004), seg=20)
    ex, ey = 1.00, 2.085 + look; M.fine.ball(pt(ex, ey, .800), s * .046, n=18); q = np.linspace(0, 2 * pi, 40); M.tube(pt(ex + .078 * np.cos(q), ey + .064 * np.sin(q), .785), s * .017, seg=8)

    def feather(root, a0, L, w, w0, w1, bend=0.0, tip=.22, k=0, cup=.05, nu=36, nv=11, over=.035):
        u, v = 1 - (1 - np.linspace(0, 1, nu)) ** 1.7, np.linspace(-1, 1, nv)[None]; an = math.radians(a0) + bend * u; ds = L * np.diff(u); x, y = root[0] + np.r_[0, np.cumsum(np.cos(an[:-1]) * ds)], root[1] + np.r_[0, np.cumsum(np.sin(an[:-1]) * ds)]
        hw = w * np.clip((1 - u) / tip, 0, 1) ** .55 * (.62 + .38 * np.clip(u / .45, 0, 1)) + .018; quill = .016 * np.exp(-(v / .13) ** 2) * (1 - .7 * u[:, None]); W_ = (w0 + (w1 - w0) * u ** 1.3)[:, None] + cup * (1 - v ** 2) + over * v + quill
        M.crisp.shell(pt(x[:, None] - np.sin(an)[:, None] * hw[:, None] * v, y[:, None] + np.cos(an)[:, None] * hw[:, None] * v, W_), .045 * s)
    J = lambda q: rng.uniform(1 - q, 1 + q)
    for k in (0, 5, 1, 4, 2, 3): f = (k - 2.5) / 2.5; feather((-.86, .555 + .045 * f), 201 - 8.5 * f + rng.normal(0, .8), 1.72 * (1 - .13 * abs(f) ** 1.4) * J(.03), .120 + .018 * rng.uniform(-1, 1), .38 + .07 * (1 - abs(f)), .30 + .06 * (1 - abs(f)), -.07 * f + .03, .13, k)                # tail
    t = np.linspace(0, 1, 70); q = spline(np.vstack([pt(.50, 1.44, .62), pt(.16, 1.22, .78), pt(-.36, .92, .72), pt(-.92, .60, .52)]), 70); wg = Soup(); wg.tube(q, s * .35 * np.sin(np.linspace(.30, 2.95, 70)) ** .65, seg=44, flat=.72); wg.ball(pt(.30, 1.33, .74), (.27 * s, .25 * s, .20 * s), n=30)
    me = fuse(wg, .026 * s, 16, .6, .08); v, _, n = read_mesh(me); u_ = ((v - pt(0, 0)) @ np.array([d * ct, st, 0])) / s; w_ = ((v - pt(0, 0)) @ np.array([-d * st, ct, 0])) / s; g = (-u_ * .85 - w_ * .52)                 # the shoulder: scales suggested by a change of plane, more and more towards the elbow
    row = g * 4.6 + 5; fr = row % 1; c_ = np.abs(((w_ * .85 - u_ * .52) * 6 + .5 * (np.floor(row) % 2)) % 1 * 2 - 1); v += n * (s * .010 * (1 - fr) * (1 - c_ ** 2.5) * sstep(-1.25, -.55, g) * sstep(.3, .1, g))[:, None] * sstep(.75, .95, (v[:, 2] - z) / s)[:, None]; M.add(v, faces(me)); bpy.data.meshes.remove(me)
    # the folded wing: one carved surface, shoulder to tip. Rows of feathers lie on it like shingles, each flush at its root and lifted at its end
    na, nc = 300, 121; A = np.linspace(0, 1, na); cl = spline(np.array([(.40, 1.33, .84), (.14, 1.17, 1.005), (-.22, .955, 1.035), (-.66, .665, .955), (-1.14, .325, .80), (-1.62, -.04, .63)]), na); ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cl[:, :2], axis=0), axis=1))]; LT = ln[-1]
    tg = np.gradient(cl[:, :2], axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); nr = np.c_[tg[:, 1], -tg[:, 0]]; HW = np.interp(A, [0, .10, .24, .42, .62, .82, .94, 1], [.16, .29, .355, .335, .255, .150, .070, .006]); HW = np.convolve(np.pad(HW, 12, mode='edge'), np.ones(25) / 25, 'valid'); HW *= np.clip((1 - A) / .05, 0, 1) ** .5; HW += .004
    c = np.sin(np.linspace(-pi / 2, pi / 2, nc)) * .5 + np.linspace(-1, 1, nc) * .5; X, Y = np.broadcast_to(ln[:, None], (na, nc)), HW[:, None] * c[None]; H_ = np.zeros((na, nc))

    def lay(x0, y0, an, L, w, lift, tip, side):
        an = math.radians(an); dx, dy = X - x0, Y - y0; u = (dx * math.cos(an) + dy * math.sin(an)) / L; q = -dx * math.sin(an) + dy * math.cos(an); hw = w * np.clip((1 - u) / tip, 0, 1) ** .5; v = q / np.maximum(hw, 1e-4); ins = (np.abs(v) < 1) & (u > 0) & (u < 1); uu = np.clip(u, 0, 1)
        h = lift * uu ** .8 * (.55 + .45 * side * v) + .10 * w * (1 - v ** 2) * uu + .007 * np.exp(-(q / .008) ** 2) * uu * (1 - uu) * 3 + .0008 * np.sin((q * side + .35 * dx) * 210) * uu * (1 - v ** 2); np.maximum(H_, np.where(ins, h, 0), out=H_)
    for k in range(6): f = k / 5; lay(.95 - .05 * f, .20 - .38 * f, -7 + 13 * f + rng.normal(0, .5), LT - 1.00 - .22 * f + .02 * rng.normal(), .062 + .010 * f, .030, .10, 1)              # primaries, closed to a point
    for k in range(7): f = k / 6; lay(.62 - .04 * f, .27 - .52 * f, -5 + 9 * f + rng.normal(0, .7), (.92 - .20 * f) * J(.03), .078, .040, .16, 1)                                          # secondaries
    for k in range(7): f = k / 6; lay(.44, .30 - .58 * f, -3 + 6 * f + rng.normal(0, 1), (.50 - .06 * f) * J(.04), .078, .042, .30, 1)                                                     # greater coverts
    for r_ in range(3):
        for k in range(6 + r_ % 2): f = (k + .5 * (1 - r_ % 2)) / 6; lay(.34 - .13 * r_, .30 - .60 * f, rng.normal(0, 2), (.30 - .05 * r_) * J(.05), .070, .026 - .007 * r_, .55, 1)       # three rows of small ones, quieter towards the shoulder
    edge = np.interp(A, [0, .15, .35, .7, 1], [.34, .33, .20, .12, .05]); top = cl[:, 2][:, None] - edge[:, None] * np.abs(c[None]) ** 2.6 + H_ * sstep(.05, .20, A)[:, None]
    px, py = cl[:, 0][:, None] + nr[:, 0][:, None] * Y, cl[:, 1][:, None] + nr[:, 1][:, None] * Y; low_ = np.minimum(top.min(1, keepdims=True), .60) - .16; back = np.broadcast_to(low_, (na, 12)); ib = np.linspace(nc - 1, 0, 12).astype(int)
    M.crisp.grid(np.concatenate([pt(px, py, top), pt(px[:, ib], py[:, ib], back)], 1)[:, ::int(-d)], lambda q: q, wrap_v=True)
    for u, w in ((-.20, .50), (.08, .56)):
        M.tube(np.vstack([pt(u - .01, .46, w), pt(u + .03, .24, w + .03), pt(u + .03, .05, w)]), s * np.array([.062, .046, .055]), seg=14)
        for o, L in ((.17, .22), (.04, .28), (-.09, .24)): C2 = spline(np.vstack([pt(u + .03, .07, w + .01), pt(u + .03 + o * .6, .10, w + .10), pt(u + .03 + o * 1.3, -.02, w + .13), pt(u + .03 + o * 1.5, -L * .7, w + .03)]), 20); M.tube(C2, s * np.linspace(.052, .024, 20), seg=10)
    M.facet, M.melt = f0


# ------------------------------------------------------------------ finishing
def finish3(name, M, tris, width, height, voxel=.0195, paddle=.16, skirt=.07, seed=0, crisp=.16, ground=None, lost=(), soften=1.0, draft=False, fuzz=None):
    """One clay body. ground(x, y): the plaster itself rises to meet the forms. lost: (x, y, radius, how much) where a form is pressed back until its edge is gone."""
    import bmesh; hw, hh = width / 2 + .3, height / 2 + .3; b = np.array([[x, y, z] for x in (-hw, hw) for y in (-hh, hh) for z in (-.22, 0)]); Soup.add(M, b, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]); M.kind.append(np.tile([0., 1.], (8, 1)))
    ob = bpy.data.objects.new(name, to_mesh(name, np.vstack(M.v), np.vstack(M.f))); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; me = evaluated(ob); ob.modifiers.clear(); ob.data = me
    v, e, n = read_mesh(me); deg = np.bincount(e.ravel(), minlength=len(v)).astype(float); put = lambda: (me.vertices.foreach_set('co', v.astype(np.float32).ravel()), me.update())
    src, kd = np.vstack(M.v)[:-8], np.vstack(M.kind)[:-8]; st = max(1, len(src) // 200000); src, kd = src[::st], kd[::st]; T = KDTree(len(src)); [T.insert(q, i) for i, q in enumerate(src.tolist())]; T.balance(); up = v[:, 2] > .012; ids = np.where(up)[0]; kv = np.zeros((len(v), 2)); kv[:, 1] = .6; kv[ids] = kd[[T.find(q)[1] for q in v[ids].tolist()]]
    # contact: found in one place, lost in the next
    lostn = sstep(-.05, .45, noise2(v[:, 0], v[:, 1], .42, 5.0 + seed)); near = np.exp(-(np.clip(v[:, 2], 0, 9) / .16) ** 2) * (v[:, 2] > -.03); press = np.zeros(len(v))
    for x, y, R, q in lost: press = np.maximum(press, q * np.exp(-(((v[:, 0] - x) ** 2 + (v[:, 1] - y) ** 2) / R ** 2) ** 1.5))
    v[:, 2] = np.where(v[:, 2] > 0, v[:, 2] * (1 - press), v[:, 2]); w_c = near * (.10 + .62 * np.clip(lostn * kv[:, 1] + 1.2 * press, 0, 1)) * soften
    for k in range(18):
        Lp = laplace(v, e, deg); s = np.clip((Lp * n).sum(1) / voxel * 5, 0, 1); v += Lp * (s * w_c + (.30 * s * .4 + (.22 if k < 2 else .0)) * (k < 6))[:, None]
        if k % 3 == 2: put(); _, _, n = read_mesh(me)
    # the plaster rises by itself
    fr = v[:, 2] > -.1; edge = sstep(0, .9, np.minimum(width / 2 - np.abs(v[:, 0]), height / 2 - np.abs(v[:, 1])))
    if ground is not None:
        G = np.clip(ground(v[:, 0], v[:, 1]), 0, 2) * edge; G = G ** 2 / (G + .05); k = .07; x = np.clip(.5 + .5 * (G - v[:, 2]) / k, 0, 1); nz = v[:, 2] * (1 - x) + G * x + k * x * (1 - x) * sstep(0, .22, G); v[:, 2] = np.where(fr & (n[:, 2] > -.2), np.maximum(nz, v[:, 2]), v[:, 2])
    # skirt: a little plaster climbs against melted forms
    g = .05; gx, gy = int(width / g) + 1, int(height / g) + 1; ix, iy = np.clip(((v[:, 0] + width / 2) / g).astype(int), 0, gx - 1), np.clip(((v[:, 1] + height / 2) / g).astype(int), 0, gy - 1); occ = np.zeros((gx, gy), bool); q = v[:, 2] > .16; occ[ix[q], iy[q]] = True
    ml = np.zeros((gx, gy)); np.maximum.at(ml, (ix[q], iy[q]), kv[q, 1]); d = edt(occ, g); ml = blur(ml, 9) / (blur(occ.astype(float), 9) + 1e-6); X, Y = np.meshgrid(np.arange(gx) * g - width / 2, np.arange(gy) * g - height / 2, indexing='ij'); ns = noise2(X.ravel(), Y.ravel(), .34, 2.0 + seed).reshape(X.shape)
    H = blur(skirt * np.clip(ml, 0, 1.6) * sstep(-.15, .45, ns) * np.exp(-(d / .42) ** 1.6) * np.clip(blur(occ.astype(float), 14) * 5, 0, 1), 5); H = np.maximum(H - .006, 0) * 1.1; fx, fy = np.clip((v[:, 0] + width / 2) / g, 0, gx - 1.001), np.clip((v[:, 1] + height / 2) / g, 0, gy - 1.001); i0, j0 = fx.astype(int), fy.astype(int); a, c = fx - i0, fy - j0
    hs = (H[i0, j0] * (1 - a) * (1 - c) + H[i0 + 1, j0] * a * (1 - c) + H[i0, j0 + 1] * (1 - a) * c + H[i0 + 1, j0 + 1] * a * c) * edge; base = v[:, 2]; k = .06; x = np.clip(.5 + .5 * (hs - base) / k, 0, 1); nz = base * (1 - x) + hs * x + k * x * (1 - x) * sstep(0, .20, hs); v[:, 2] = np.where(fr & (n[:, 2] > -.2), np.maximum(nz, base), base); put(); _, _, n = read_mesh(me)
    # quiet touches of the paddle on what asked for them
    rng = np.random.default_rng(abs(int(seed)) + 5); body = np.where((v[:, 2] > .10) & (kv[:, 0] > .05))[0]
    if len(body) and paddle:
        site = .30; si = rng.choice(body, min(int(len(body) * voxel ** 2 / site ** 2 * 1.5), len(body) // 4), replace=False); T = KDTree(len(si)); [T.insert(q, i) for i, q in enumerate(v[si].tolist())]; T.balance(); f = [T.find_n(q, 5) for q in v[body].tolist()]; ii = np.array([[c_[1] for c_ in q] for q in f]); dd = np.array([[c_[2] for c_ in q] for q in f]); ln = n.copy()
        for _ in range(12): ln = ln + laplace(ln, e, deg) * .8
        ln /= np.linalg.norm(ln, axis=1, keepdims=True) + 1e-9; sp, sn = v[si], ln[si]; dd = np.where((ln[body][:, None] * sn[ii]).sum(-1) > .45, dd, 9.); o_ = np.argsort(dd, 1); ii, dd = np.take_along_axis(ii, o_, 1), np.take_along_axis(dd, o_, 1); i1, i2, d1, d2 = ii[:, 0], ii[:, 1], dd[:, 0], dd[:, 1]; i2 = np.where(d2 > 8, i1, i2); bl = .5 + .5 * sstep(0, .09, d2 - d1)
        off = lambda i: ((sp[i] - v[body]) * sn[i]).sum(1); o = np.clip(off(i1) * bl + off(i2) * (1 - bl), -.05, .05); v[body] += (ln[body] * (o * sstep(.45, .8, (ln[body] * sn[i1]).sum(1)) * (d1 < 1) * paddle * np.clip(kv[body, 0], 0, 1.3))[:, None])
    if fuzz is not None: put(); _, _, n = read_mesh(me); v += n * (fuzz(v, n) * fr)[:, None]
    v += n * (((.0022 if fuzz is None else 0) * noise(v, 6.0)) * fr * sstep(.03, .10, v[:, 2]))[:, None]; flat = fr & (v[:, 2] < .03) & (v[:, 2] > -.02); v[:, 2] = np.where(flat, v[:, 2] * sstep(.001, .014, v[:, 2]), v[:, 2]); v[:, 2] = np.where(flat & (v[:, 2] < .0012), 0, v[:, 2]); put(); strip_back(me)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(q.co.z for q in f.verts) < .0012], context='FACES'); bm.to_mesh(me); bm.free(); hi = ob; hi.name = name + '_high'; hi.data.shade_smooth()
    if draft: lo = None
    else: lo = bpy.data.objects.new(name, hi.data.copy()); bpy.context.scene.collection.objects.link(lo); decimate(lo, tris); hv, _, hn = read_mesh(hi.data); lo.data.attributes.new('body', 'INT', 'POINT').data.foreach_set('value', np.ones(len(lo.data.vertices), np.int32))
    for o_ in (hi,) if draft else (hi, lo):
        trim(o_.data, width / 2, height / 2)
        if M.crisp.n:
            q_ = bpy.data.objects.new('crisp', to_mesh('crisp', np.vstack(M.crisp.v), np.vstack(M.crisp.f))); bpy.context.scene.collection.objects.link(q_)
            if o_ is lo: w_ = q_.modifiers.new('w', 'WELD'); w_.merge_threshold = 1e-5; d_ = q_.modifiers.new('d', 'DECIMATE'); d_.ratio = crisp; d_.use_collapse_triangulate = True
            me_ = evaluated(q_); bm = bmesh.new(); bm.from_mesh(o_.data); bm.from_mesh(me_); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(o_.data); bm.free(); bpy.data.objects.remove(q_); o_.data.shade_smooth()
        if M._fine is not None: join_fine(o_, M._fine)
        else: o_.data.shade_smooth()
        bm = bmesh.new(); bm.from_mesh(o_.data)
        for q in bm.verts:
            if q.co.z < .0015: q.co.z = 0
        bm.normal_update(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(q.co.z == 0 for q in f.verts) or (f.normal.z < .02 and max(q.co.z for q in f.verts) < .02)], context='FACES'); bm.to_mesh(o_.data); bm.free(); o_.data.update()
    if not draft: settle(lo, hv, hn)
    return hi, lo


def drags(*L):
    """Soft pulls of the spatula in the wall itself: (points, width, height). They start from nothing, lean to one side and die."""
    Q = [(spline(np.asarray(P, float), 70)[:, :2], w, h) for P, w, h in L]

    def fn(x, y):
        z = np.zeros(len(x))
        for C, w, h in Q:
            q = np.where((x > C[:, 0].min() - 3 * w) & (x < C[:, 0].max() + 3 * w) & (y > C[:, 1].min() - 3 * w) & (y < C[:, 1].max() + 3 * w))[0]
            if not len(q): continue
            dx, dy = x[q, None] - C[None, :, 0], y[q, None] - C[None, :, 1]; k = np.argmin(dx ** 2 + dy ** 2, 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); i = np.arange(len(q)); e = -dx[i, k] * T[k, 1] + dy[i, k] * T[k, 0]; al = dx[i, k] * T[k, 0] + dy[i, k] * T[k, 1]; ds_ = np.linalg.norm(C[1] - C[0]); u = np.clip((k + al / ds_) / 69, 0, 1)
            ww = w * (.55 + .45 * np.sin(pi * u)) * np.where(e > 0, .62, 1.25); z[q] += h * np.exp(-(e / ww) ** 2 - (al / w) ** 2 * ((k == 0) | (k == 69))) * np.sin(pi * np.clip(u, 0, 1)) ** 1.3
        return z
    return fn
