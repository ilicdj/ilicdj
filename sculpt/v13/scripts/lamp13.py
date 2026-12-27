"""The orange glass lamp between the guitar and the tennis balls: IKEA VARMBLIXT, 30 cm across, 11 cm deep, hung on the wall.

Everything is one cross-section turned round the axis of the lamp. Its numbers are centimetres on the real lamp, taken from IKEA's
front view, level side view and view from behind; only `DIAMETER` says how large it hangs here. r = distance from the axis, z = out of the wall.

    shade   from the rear edge round the full shoulder, over the front and down into the opening, then out again towards the wall
    mount   collar round the opening, plate, the thin lip behind the glass, and a foot that goes into the plaster

The page needs smoother normals than a file can hold: glass shows every step of them. So each point carries where it lies on the
cross-section and which way that faces (uv map `mask`), and the shader works out the normal from these two, see app/wall/lamp.ts."""
import math
import numpy as np

DIAMETER, REAL = 4.4, 30.0                               # wall units; centimetres
CENTRE = (0.0, -91.4)                                    # x, y on the wall. The same numbers stand in wall.config.ts
WALL = .052                                              # height of the plaster that carries the mount: it varies from .035 to .068 here
SINK = .026                                              # so far the foot goes on behind that, below the lowest plaster under it
WIDEST, CREST, THROAT = (15.0, 5.9), (9.1, 11.0), (2.75, 4.7)
REAR, RETURN = (13.1, 1.40), (4.75, 1.15)                # where the glass begins and ends
FULL, LIGHT = (160, 50, 24), (104, 34, 15)               # steps round the axis, points along the shade, points along the mount
SCALE = DIAMETER / REAL


def arc(a, b, first, n=2., steps=400):
    """A quarter of a superellipse from a to b. `first`: leaves a along r (0) or along z (1)."""
    t = np.linspace(0, math.pi / 2, steps); c, s = np.cos(t) ** (2 / n), np.sin(t) ** (2 / n); p = [0, 0]
    p[first] = a[first] + (b[first] - a[first]) * s; p[1 - first] = b[1 - first] + (a[1 - first] - b[1 - first]) * c; return np.stack(p, -1)


def even(p, n):
    """The same line in n equal steps."""
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, p[:, k]) for k in (0, 1)], -1)


def calm(p, reach, n=4000):
    """Evens out how fast the line turns, so that a reflection glides over the joins of the arcs. `reach` in centimetres."""
    p = even(p, n); step = np.hypot(*np.diff(p, axis=0).T).mean(); a = np.unwrap(np.arctan2(*np.diff(p, axis=0).T[::-1])); k = np.arange(-int(4 * reach / step), int(4 * reach / step) + 1); g = np.exp(-.5 * (k * step / reach) ** 2); g /= g.sum(); m = len(k) // 2
    a = np.convolve(np.concatenate([2 * a[0] - a[m:0:-1], a, 2 * a[-1] - a[-2:-m - 2:-1]]), g, 'valid'); return np.concatenate([[p[0]], p[0] + np.cumsum(np.stack([np.cos(a), np.sin(a)], -1) * step, 0)])


def shade():
    """Cross-section of the glass, finely stepped."""
    foot = 5.9 * math.sqrt(1 - ((WIDEST[1] - REAR[1]) / 6.1) ** 2) + WIDEST[0] - 5.9; assert abs(foot - REAR[0]) < .15, foot
    t = np.linspace(math.asin((WIDEST[1] - REAR[1]) / 6.1), 0, 300); low = np.stack([WIDEST[0] - 5.9 + 5.9 * np.cos(t), WIDEST[1] - 6.1 * np.sin(t)], -1)
    p = np.concatenate([low, arc(WIDEST, CREST, 1, 2.05)[1:], arc(CREST, THROAT, 0, 2.05)[1:], arc(THROAT, RETURN, 1, 2.)[1:260]]); p = calm(p, .55)
    # the evening-out moves the extremes by a hair: put them back where they were measured
    r, z = p.T; k = int(np.argmin(r)); r = THROAT[0] + (r - r[k]) * (WIDEST[0] - THROAT[0]) / (r.max() - r[k]); z = REAR[1] + (z - z[0]) * (CREST[1] - REAR[1]) / (z.max() - z[0]); return np.stack([r, z], -1)


def mount():
    s = -SINK / SCALE; return calm(np.array([(5.15, s), (5.05, .55), (5.10, .92), (5.40, 1.02), (12.10, 1.02), (12.45, 1.12), (12.70, 1.50), (13.05, 1.52), (13.32, 1.42), (13.36, 1.26), (13.22, 1.10), (12.90, .94), (12.45, .45), (12.25, .10), (12.20, s)]), .07)


def turn(p, around, along):
    """Points, faces, and for each point its place on the cross-section 0..1 and the direction it faces: 0 = backwards, .25 = outwards, .5 = to the viewer, .75 = to the axis."""
    d = np.gradient(p, axis=0); a = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); bend = np.abs(np.gradient(a)); step = np.hypot(*np.gradient(p, axis=0).T); w = np.cumsum(step / step.sum() + 1.4 * bend / bend.sum()); w = (w - w[0]) / (w[-1] - w[0]); at = np.interp(np.linspace(0, 1, along), w, np.arange(len(p)))
    q = np.stack([np.interp(at, np.arange(len(p)), p[:, k]) for k in (0, 1)], -1) * SCALE; way = at / (len(p) - 1); face = np.interp(at, np.arange(len(p)), a)
    if p[0, 0] > p[-1, 0]: face = face - math.pi / 2             # the line of the shade runs from the rim to the axis: outside lies to its right
    else: face = face + math.pi / 2                              # the line of the mount runs the other way
    face = (face + math.pi / 2) / (2 * math.pi); face -= math.floor(face.min() + .02); t = np.arange(around) / around * 2 * math.pi
    v = np.stack([np.outer(q[:, 0], np.cos(t)), np.outer(q[:, 0], np.sin(t)), np.repeat(q[:, 1:], around, 1) + WALL], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(along - 1), np.arange(around), indexing='ij'); k = (j + 1) % around
    f = np.stack([i * around + j, i * around + k, (i + 1) * around + k, (i + 1) * around + j], -1).reshape(-1, 4); f = f if p[0, 0] > p[-1, 0] else f[:, ::-1]
    return v, f, np.stack([np.repeat(way, around), np.repeat(face, around)], -1)


def parts(light=False):
    n, a, b = LIGHT if light else FULL; return {'lamp_shade': turn(shade(), n, a), 'lamp_mount': turn(mount(), n, b)}


def build(bpy, light=False, tag=''):
    """Makes both parts as objects of their own at their place on the wall. Materials are only names here, the page has the real ones."""
    out = []
    for name, (v, f, uv) in parts(light).items():
        me = bpy.data.meshes.new(name + tag); me.from_pydata(np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1).tolist(), [], f.tolist()); me.shade_smooth()
        idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', idx); u = me.uv_layers.new(name='mask'); w = uv[idx].astype(np.float32); w[:, 1] = 1 - w[:, 1]; u.data.foreach_set('uv', w.ravel())          # glTF counts v from the other end
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.diffuse_color = (.67, .2, .02, 1); me.materials.append(m)
        o = bpy.data.objects.new(name + tag, me); o.location = (CENTRE[0], 0, CENTRE[1]); out.append(o)
    return out


if __name__ == '__main__':
    p = shade(); r, z = p.T; crest = r[z.argmax()]; q = mount()
    print('CHK r max %.2f  crest r %.2f z %.2f  throat r %.2f z %.2f  ends r %.2f z %.2f / r %.2f z %.2f' % (r.max(), crest, z.max(), r.min(), z[r.argmin()], r[0], z[0], r[-1], z[-1])); print('CHK depth / diameter %.3f  opening / diameter %.3f  crest / radius %.3f' % (z.max() / (2 * r.max()), r.min() / r.max(), crest / r.max()))
    print('CHK mount r %.2f..%.2f z %.2f..%.2f' % (q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()))
    for light in (False, True):
        for n, (v, f, uv) in parts(light).items():
            a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; g = np.cross(b - a, c - a); g /= np.linalg.norm(g, axis=1, keepdims=True); th = (uv[f[:, 0], 1] + uv[f[:, 2], 1]) * math.pi - math.pi / 2; m = v[f].mean(1); e = np.hypot(m[:, 0], m[:, 1])[:, None]; w = np.concatenate([m[:, :2] / e * np.cos(th)[:, None], np.sin(th)[:, None]], 1)
            print('CHK', n, 'light' if light else 'full', len(v), 'points', 2 * len(f), 'triangles  facing %.3f..%.3f' % (uv[:, 1].min(), uv[:, 1].max()), ' face against stored normal: worst %.3f' % (g * w).sum(1).min())
