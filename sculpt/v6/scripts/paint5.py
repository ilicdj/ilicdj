"""The paint box for night5.py. Colours are sRGB and our own reading of the painting: cobalt and ultramarine, sulphur and orange lights, a cold blue-green country, near-black cypresses."""
import numpy as np
hexs = lambda s: np.array([[int(q[i:i + 2], 16) / 255 for i in (0, 2, 4)] for q in s.split()])
DEEP, MID, PALE = hexs('16265c 1a3170 1d3d84 24498f 1b3668'), hexs('2f60a6 3f74b5 356bb0 5187bf 2a579b'), hexs('7fadd0 9cc3d2 b9d5d3 8fb8cf d6e0c4')
WARM, GLOW = hexs('f8d95c f4c63f f0ab32 fbe588'), hexs('e6e598 d3dfa4 f1e88c b9d6b6')
P = dict(hill=hexs('1f3f78 28508a 1a3163 3a6a98 5f8daa 214a7c'), fields=hexs('24506c 2f6370 1d3f5e 4a7f7c 335a5a 6c9a86'), front=hexs('24424c 32564f 1b303f 466b55 2a4a5c'), cypress=hexs('141d1c 1f2a20 2c3824 3d4226 57431f 18262c'),
         tree=hexs('24524e 34705a 1c3d4a 4c8763 2b5f66'), wall=hexs('5f7b98 8193a0 46628a 98a39b 6f7fa0'), roof=hexs('2b4468 38557c 7a4632 23395a 5c4a4e'), window=hexs('ffd75a ffc23c ffe48a'))


class Paint:
    def __init__(s, X, Y, SW, ST, MOON, hill, hill2):
        s.X, s.Y, s.SW, s.ST, s.MOON, s.hill = X, Y, SW, ST, MOON, hill; s.r = np.random.default_rng(77); s.zone = 'sky'; s.C = np.ones((*X.shape, 3)) * hexs('2a539a')[0]; s.cur = s.C; s.A = np.ones(X.shape)

    def pick(s, L, w=None): return L[s.r.choice(len(L), p=w)]

    def sky(s, x, y):
        """Which paint the brush carries at this place."""
        best = min(((np.hypot(x - cx, y - cy) / R, R) for cx, cy, R in s.ST + [s.MOON]), key=lambda q: q[0]); t = best[0] + s.r.normal(0, .10)
        if t < .52: return s.pick(WARM)
        if t < .84: return s.pick(np.vstack([WARM[:2], GLOW]))
        if t < 1.16: return s.pick(GLOW)
        if t < 1.55 and s.r.random() < .72: return s.pick(PALE)
        lit = 0.
        for cx, cy, R, sg in s.SW:                                                  # light and dark arms wind into the spirals
            dx, dy = x - cx, (y - cy) * 1.12; r = np.hypot(dx, dy) + 1e-6
            if r < R * 1.25: lit = max(lit, .5 + .5 * np.sin(np.arctan2(dy, dx) - sg * np.log(r + .15) * 3.6)) if r > .25 * R else .95
        low = np.clip(1 - (y - s.hill(x)) / 1.6, 0, 1)                                 # the pale band over the hills
        q = s.r.random() + .55 * lit + .42 * low + .10 * np.sin((y - .55 * np.sin(x * .42 + .5)) * 2.1)
        return s.pick(PALE) if q > 1.12 else s.pick(MID) if q > .55 else s.pick(DEEP)

    def lay(s, at, win, p, t, v):
        c = s.sky(*p) if s.zone == 'sky' else s.pick(P[s.zone]); c = np.clip(c * s.r.uniform(.90, 1.10) + s.r.normal(0, .012, 3), 0, 1); k = s.r.uniform(0, 9)
        q = (1 + .085 * np.sin(v * 8 + k + 1.5 * t) - .16 * np.abs(v) ** 5 + .05 * (.5 - t))[..., None]; o = s.cur[at]; a = np.where(win, .93, 0)[..., None]; o += (np.clip(c * q, 0, 1) - o) * a
        if s.zone == 'sky':                                                           # towards the calm wall the strokes stop one by one; the lights hold on longest
            near = min(np.hypot(p[0] - cx, p[1] - cy) / R for cx, cy, R in s.ST + [s.MOON]); keep = s.r.random() < np.clip((4.72 + .22 * np.sin(p[0] * .9) - p[1]) / 2.3, 0, 1) ** .8 * (1 if near > 1.25 else 0) + (near <= 1.25) * np.clip((4.95 - p[1]) / .5, 0, 1); A = s.A[at]; A[win] = float(keep)

    def start(s, zone): s.zone = zone; s.cur = np.ones_like(s.C) * P[zone][2]
    def join(s, m): s.C += (s.cur - s.C) * m[..., None]; s.A = np.maximum(s.A, m); s.cur = s.C

    def lights(s, stars):
        for (cx, cy, R), r in stars: a = np.clip((1.02 - r) / .10, 0, 1)[..., None]; s.A = np.maximum(s.A, a[..., 0]); c = hexs('fff9dc')[0] + (hexs('f9cf4a')[0] - hexs('fff9dc')[0]) * np.clip(r, 0, 1)[..., None] ** 1.5; s.C += (c - s.C) * a
        cx, cy, R = s.MOON; r, i = np.hypot(s.X - cx, s.Y - cy), np.hypot(s.X - cx - .38, s.Y - cy - .15); d = np.clip((R * .74 - r) / .08 + .5, 0, 1); s.A = np.maximum(s.A, d); c = np.clip((i - R * .56) / .08 + .5, 0, 1); s.C += (hexs('f0a52e')[0] - s.C) * (d * .92)[..., None]; s.C += (hexs('ffdf6e')[0] * (1 + .05 * np.sin(r * 26))[..., None] - s.C) * (d * c)[..., None]

    def tree(s, m, q, an, tx):
        if m.any(): k = np.sin(2 * an[m] + q[m] * 9 + tx); a, b = s.pick(P['tree']), s.pick(P['tree']); s.C[m] = np.clip((a + (b - a) * (.5 + .5 * k)[:, None]) * (1.12 - .45 * q[m])[:, None], 0, 1)

    def fill(s, m, zone, key, v): c = P[zone][int(abs(np.sin(key * 12.9)) * 997) % len(P[zone])]; s.C += (np.clip(c * (1 - .28 * np.asarray(v))[..., None] if np.ndim(v) else c, 0, 1) - s.C) * m[..., None]

    def save(s, path, keep, sstep, noise2):
        import bpy
        from wall_lib import blur
        a = blur(s.A.astype(float), 1) * sstep(0, .22, 5 - s.Y); q = np.concatenate([np.clip(s.C, 0, 1), a[..., None]], -1).transpose(1, 0, 2).astype(np.float32); h, w = q.shape[:2]
        m = bpy.data.images.new('n', w, h, alpha=True); m.alpha_mode = 'CHANNEL_PACKED'; m.pixels.foreach_set(q.ravel()); m.filepath_raw = path; m.file_format = 'PNG'; m.save(); print('CHK night colours', w, h)
