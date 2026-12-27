"""Eyes and soft lines for both animals of version 11, taken over from sculpt/v10/scripts/seal10.py and made to work at any angle of the head.
Only depth is dark in plaster. An eye is therefore an opening that goes straight in, seen from the page, under a soft lid."""
import numpy as np
from frogs7 import step


def flat(P, x, y):
    """Distance to a line, seen from the front, and how far along it the nearest point lies, 0..1."""
    d = np.full(np.broadcast_shapes(x.shape, y.shape), 9., np.float32); s = np.zeros_like(d)
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])): v = b[:2] - a[:2]; t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / (v @ v + 1e-12), 0, 1); q = np.hypot(x - a[0] - t * v[0], y - a[1] - t * v[1]); m = q < d; d = np.where(m, q, d); s = np.where(m, (i + t) / (len(P) - 1), s)
    return d, s


def column(B, p): i, j = (int(np.clip(round((p[k] - B.lo[k]) / B.h), 0, B.n[k] - 1)) for k in (0, 1)); return np.where(B.d[i, j] < 0)[0]


def skin(B, p, o=0., none=.10):
    """The same place, brought to the surface as the page camera sees it."""
    k = column(B, p); return np.array([p[0], p[1], (B.lo[2] + B.h * (k.max() + .5) if len(k) else none) + o])


def draw(B, P, depth, wide, lo=.15, grow=None):
    """A soft line pressed in from the front, or raised if depth is negative. grow: share of it over which it comes out of nothing."""
    P = np.asarray(P, float); w, x, y, z = B.box([*(P[:, :2].min(0) - 4 * wide), lo], [*(P[:, :2].max(0) + 4 * wide), B.hi[2]]); d, q = flat(P, x[..., 0], y[..., 0]); B.d[w] += (depth * (step(0, grow, q) if grow else 1.) * np.exp(-(d / wide) ** 2))[..., None].astype(np.float32)


def sink(B, w, c, k):
    """Takes a shape away, with a soft rim."""
    v = B.d[w]; h = np.clip(.5 + .5 * (v + c) / k, 0, 1); B.d[w] = (v * h - c * (1 - h) + k * h * (1 - h)).astype(np.float32)


def seen(n, across, crown):
    """How the plane of an eye that looks along n is seen from the front: its width and its height as columns. across: direction from the inner to the outer corner, roughly; crown: towards the top of the head."""
    n = n / np.linalg.norm(n); a = across - n * (across @ n); a /= np.linalg.norm(a); b = np.cross(n, a); b = b if b @ crown > 0 else -b; return np.c_[a[:2], b[:2]]


def eye(B, e, M, W, U, L, look=(0., 0.), size=.90, turn=0., lid=(.022, .038, .042), under=(.018, .030), ball=.055, deep=.50, light=(-.040, .018, .027), k=.016, blend=.055):
    """e: middle. M: see `seen`. W: half the width. U, L: how far the opening reaches up and down. look: where the pupil sits in it. size: of the pupil against the opening. turn: outer corner lower, in radians."""
    c, s = np.cos(turn), np.sin(turn); M = M @ np.array([[c, s], [-s, c]]); inv = np.linalg.inv(M); e = np.asarray(e, float)[:2]; to = lambda p, q: np.array([*(e + M @ np.array([p, q])), 0.]); I = lambda n, *q: np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(q)), q); arc = lambda t, p: np.clip(1 - np.asarray(t) ** 2, 1e-4, 1) ** p
    P = np.linspace(-W * 1.12, W * 1.12, 15); B.limb([skin(B, to(p, .010 + U * arc(p / W / 1.2, .7)), -.022) for p in P], I(15, *lid, *lid[-2::-1]), blend)
    P = np.linspace(-W * .95, W * .95, 13); B.limb([skin(B, to(p, -.026 - L * arc(p / W / 1.15, .62)), -.026) for p in P], I(13, *under, under[0]), blend)
    R = W + .11; w, x, y, z = B.box([e[0] - R, e[1] - R, .0], [e[0] + R, e[1] + R, B.hi[2]]); X, Y = x[..., 0] - e[0], y[..., 0] - e[1]; p, q = inv[0, 0] * X + inv[0, 1] * Y, inv[1, 0] * X + inv[1, 1] * Y + .012; top = float(skin(B, [*e, 0])[2]); narrow = min(1., float(np.linalg.norm(M[:, 0])))
    gap = lambda ox, oy, m: (np.maximum(np.maximum((q - oy) - m * U * arc((p - ox) / W / m, .62), -(q - oy) - m * L * arc((p - ox) / W / m, .62)), (np.abs(p - ox) - W * m) * .8) * (.35 + .65 * narrow)).astype(np.float32)
    sink(B, w, np.maximum(gap(0, 0, 1.)[..., None], top - ball - z), k); hole = np.maximum(gap(*look, size), gap(0, 0, 1.)); sink(B, w, np.maximum(hole[..., None] + .09 * (top - z), top - deep - z), k)
    i = np.array([*(e + M @ (np.asarray(look) + light[:2])), top - ball - .020]); B.limb([i, i - [0, 0, deep - .06]], (light[2], light[2] * 1.3), 0)
