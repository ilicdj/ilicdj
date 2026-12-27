"""Old wood: knotted, forking limbs that grow away from what they carry."""
from flora import *


def limb(M, C, r0, r1, seed=0, bark=1.0, stub=False, flare=.45, knots=3, sink=False):
    """One limb. Radius swells at knots and at its base, bark ridges twist slowly along it."""
    C = np.asarray(C, float)
    L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum()
    n = max(24, int(L / .055))
    C = resample(C, n)
    s = np.linspace(0, L, n)
    t = s / L
    rng = np.random.default_rng(seed)
    r = r1 + (r0 - r1) * (1 - t) ** .85
    r = r * (1 + .13 * noise2(s * .9, s * 0 + seed, 1)) + flare * r0 * np.exp(-(s / (1.7 * r0 + .05)) ** 2)
    kn = [(rng.uniform(.1, .92) * L, rng.uniform(0, 2 * pi), rng.uniform(.16, .34)) for _ in range(knots)]
    for k, _, h in kn:
        r = r * (1 + .5 * h * np.exp(-((s - k) / (1.1 * r0 + .04)) ** 2))
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.c_[-T[:, 1], T[:, 0], 0 * s]
    env = np.minimum(1, s / (3 * r0 + .1))
    C = C + N * (env * r * .55 * noise2(s * 1.25, s * 0 + 7 + seed, 1))[:, None]
    if sink:                                      # the root end grows out of the plaster
        C[:, 2] -= 2.6 * r0 * np.exp(-(s / (2.4 * r0)) ** 2)
    if not stub:
        r = r * np.clip((L - s) / (2.2 * r1 + .06), .12, 1) ** .5
    k1, k2 = (5, 11) if r0 > .28 else (4, 7)

    def disp(q, a):
        q, a = (np.array(v) for v in np.broadcast_arrays(q, a))
        S = q * L
        w = 1.5 * noise2(S * .55, np.cos(a) * .8 + seed, 1)
        d = .085 * (np.abs(np.sin(.5 * k1 * a + S * .55 + 1.6 * w)) ** .7 - .6) + .040 * np.sin(k2 * a - S * .8 + 3 * w)
        d = d + .055 * noise2(S * 2.6, a * 1.3 + seed, 1)
        if r0 > .2:                               # fine split bark, running lengthwise
            d = d + .050 * noise2(S * 1.3 + 3 * w, a * 6.5 + seed, 1) + .030 * noise2(S * 5, a * 4 + seed, 1)
        out = bark * d * np.interp(S, s, r)
        for k, b, h in kn:                        # healed knots: a swelling with a dimple
            e = ((S - k) / (.85 * r0 + .03)) ** 2 + ((np.angle(np.exp(1j * (a - b)))) / .75) ** 2
            out = out + r0 * h * (np.exp(-e) - .9 * np.exp(-e * 7))
        return out
    M.tube(C, r, seg=30 if r0 > .2 else 16, disp=disp, flat=.86)
    return C, r


def spray(M, p, ang, seed=0, n=3, L=1.15, z=.2, flat=False):
    """Leaves at a twig end: one leads, the others hang off at uneven angles."""
    rng = np.random.default_rng(seed)
    for i, o in enumerate((rng.uniform(-14, 14), rng.uniform(38, 66), rng.uniform(-70, -40), rng.uniform(85, 115))[:n]):
        l = L * (1.0 if i == 0 else rng.uniform(.62, .88))
        a = math.radians(ang + o)
        q = (p[0] + .05 * math.cos(a), p[1] + .05 * math.sin(a), (.03 if flat else z) + .04 * i)
        leaf2(M, q, ang + o, l, l * rng.uniform(.21, .27), rng.uniform(-.55, .55), .05 if flat else rng.uniform(.16, .40), 0, 5, .30, .16, .70,
              seed=seed + i, res=(38, 19), vein=.035, relief=.45 if flat else .9, thick=.065)


class Tree:
    """Grows children off drawn limbs, refusing any that would cross a hero or another limb."""

    def __init__(self, M, seed=0, keep_out=(), bounds=(6, 5)):
        self.M, self.rng, self.keep, self.b, self.pts = M, np.random.default_rng(seed), keep_out, bounds, []
        self.k = seed * 100

    def free(self, C, r, own=0):
        for (cx, cy, a, b) in self.keep:
            if ((((C[:, 0] - cx) / a) ** 2 + ((C[:, 1] - cy) / b) ** 2) < 1).any():
                return False
        if (np.abs(C[:, 0]) > self.b[0]).any() or (np.abs(C[:, 1]) > self.b[1]).any():
            return False
        if self.pts:
            P = np.vstack(self.pts)
            tail = C[int(len(C) * .4):]
            if (np.sqrt(((tail[:, None, :2] - P[None, :, :2]) ** 2).sum(-1)) - P[None, :, 2] - r < .17).any():
                return False
        return True

    def main(self, pts, r0, r1, **k):
        self.k += 1
        C, r = limb(self.M, spline([(*p, .30 * r0 + .10) if len(p) == 2 else p for p in pts], 160), r0, r1, self.k, sink=True, **k)
        self.pts.append(np.c_[C[::3, :2], r[::3]])
        return C, r

    def walk(self, p, ang, L, wind):
        n = max(14, int(L / .10))
        a, w, q, out = math.radians(ang), wind, np.array(p[:2], float), []
        for i in range(n):
            out.append(q.copy())
            w = .90 * w + self.rng.normal(0, .035)
            a += w * .10 / .10 * .55
            q = q + (L / n) * np.array([math.cos(a), math.sin(a)])
        return np.array(out), math.degrees(a)

    def grow(self, C, r, at, depth=0, scale=1.0, leafy=1.0, sides=None):
        """Children at parameters `at` along a finished limb."""
        T = np.gradient(C, axis=0)
        side = self.rng.choice([-1, 1])
        for i, t in enumerate(at):
            k = int(t * (len(C) - 1))
            base = math.degrees(math.atan2(T[k, 1], T[k, 0]))
            side = sides[i] if sides else -side
            for attempt in range(14):
                L = scale * self.rng.uniform(1.7, 3.3) * (.62 ** depth) * (1 - .045 * attempt)
                P, end = self.walk(C[k], base + side * self.rng.uniform(30, 62), L, -side * self.rng.uniform(.02, .10))
                if self.free(P, .06):
                    break
                if attempt == 7 and not sides:
                    side = -side
            else:
                continue
            self.k += 1
            rr = max(.045, min(.62 * r[k], .30 * scale))
            u = np.linspace(0, 1, len(P))
            z = C[k, 2] * (1 - .55 * u) + .10 * np.sin(u * 5 + self.k)
            stub = depth == 0 and self.rng.random() < .14
            C2, r2 = limb(self.M, np.c_[P, np.maximum(z, .05)], rr, rr * (.62 if stub else .34), self.k, stub=stub, knots=2 if depth == 0 else 1)
            self.pts.append(np.c_[C2[::2, :2], r2[::2]])
            if depth < 2 and not stub:
                m = 2 if depth == 0 else int(self.rng.random() < .55)
                self.grow(C2, r2, np.sort(self.rng.uniform(.32, .88, m)), depth + 1, scale, leafy)
            if not stub and self.rng.random() < leafy:
                spray(self.M, C2[-2], end, self.k, int(self.rng.integers(2, 5)), self.rng.uniform(1.0, 1.45), C2[-1, 2], flat=self.rng.random() < .28)
            elif not stub:
                bud(self.M, C2[-2], end, .34, C2[-1, 2])
