from wall_lib import *

FW = W * 3


def starry_height(X, Y):
    """Van Gogh, The Starry Night (1889), restaged as a 39.6 x 10 panorama."""
    ex = (-13.2, 13.2)
    swirls = [(-3.2, 1.55, 2.5, 1), (1.6, .55, 1.75, -1), (9.2, 1.9, 1.7, 1), (-10.6, -.1, 1.35, -1)]
    stars = [(-18.2, 3.6, .62), (-13.9, 2.6, .75), (-12.0, 4.05, .5), (-8.2, 3.35, .85), (-6.9, .55, .6), (.6, 3.9, .6), (4.4, 3.5, .8), (6.7, 1.1, .55), (12.0, 3.95, .62), (13.1, 1.35, .7), (18.6, .9, .55)]
    moon = (16.2, 3.1, 1.15)
    # flow field
    U = 1 + .25 * np.sin(Y * .9)
    V = .42 * np.cos(X * .42 + .5) + .18 * np.cos(X * .95 + Y)
    for cx, cy, R, s in swirls:
        dx, dy = X - cx, (Y - cy) * 1.12
        r = np.hypot(dx, dy) + 1e-6
        w = np.exp(-(r / (R * 1.02)) ** 4) * 6
        U = U + w * (-s * dy / r - .22 * dx / r)
        V = V + w * (s * dx / r - .22 * dy / r)
    for cx, cy, R in stars + [moon]:
        dx, dy = X - cx, Y - cy
        r = np.hypot(dx, dy) + 1e-6
        w = np.exp(-(r / (R * 1.55)) ** 4) * 9
        U = U + w * (-dy / r)
        V = V + w * (dx / r)
    hill = -2.15 + .55 * np.sin(X * .21 + .4) + .42 * np.sin(X * .52 + 2.0) + .16 * np.sin(X * 1.3) + 1.1 * sstep(6, 19, X)
    hill2 = -3.0 + .35 * np.sin(X * .35 + 2.6) + .22 * np.sin(X * .9 + .5) + .5 * sstep(8, 19, X)
    front = -4.0 + .25 * np.sin(X * .5 + 1)
    land = Y < hill
    U = np.where(land, 1, U)
    V = np.where(land, .55 * np.cos(X * .6 + Y * 1.3), V)
    cyp = [(-16.4, 4.55, 1.35), (-14.75, .7, .85)]
    cm = np.zeros(X.shape)
    for cx, top, wd in cyp:
        h = np.clip((Y + 5.1) / (top + 5.1), 0, 1.0)
        half = wd * (1 - h) ** .62 * (.62 + .5 * np.sin(np.clip(h * 1.25, 0, 1) * pi)) * (1 + .16 * np.sin(Y * 3.1 + cx) + .08 * np.sin(Y * 7.3))
        c = cx + .16 * np.sin(Y * 1.5 + cx) * (1 - h * .4)
        cm = np.maximum(cm, np.where(Y < top, np.clip(1 - np.abs(X - c) / np.maximum(half, 1e-3), 0, 1), 0))
    U = np.where(cm > 0, .55 * np.sin(Y * 2.0 + X * 2.4), U)
    V = np.where(cm > 0, 1, V)
    m = np.hypot(U, V)
    U, V = U / m, V / m
    # brush strokes: noise dragged along the flow
    res = X[1, 0] - X[0, 0]
    rng = np.random.default_rng(4)
    ns = blur(rng.standard_normal(X.shape), 2)
    ns /= ns.std()
    I, J = np.meshgrid(np.arange(X.shape[0]), np.arange(X.shape[1]), indexing='ij')
    acc = ns.copy()
    for sg in (1, -1):
        px, py = I.astype(float), J.astype(float)
        for _ in range(17):
            ii, jj = np.clip(px.round().astype(int), 0, X.shape[0] - 1), np.clip(py.round().astype(int), 0, X.shape[1] - 1)
            px, py = px + sg * U[ii, jj] * 1.5, py + sg * V[ii, jj] * 1.5
            acc += ns[np.clip(px.round().astype(int), 0, X.shape[0] - 1), np.clip(py.round().astype(int), 0, X.shape[1] - 1)]
    acc = blur(acc, 1)
    acc /= acc.std()
    st = np.tanh(acc * 1.1)
    z = .13 + .085 * st
    # rolling bands and spirals
    band = np.sin((Y - .55 * np.sin(X * .42 + .5)) * 3.4)
    z += .07 * band * (Y > hill)
    for cx, cy, R, s in swirls:
        dx, dy = X - cx, (Y - cy) * 1.12
        r = np.hypot(dx, dy) + 1e-6
        an = np.arctan2(dy, dx)
        g = np.exp(-(r / R) ** 4)
        sp = np.sin(an * 1 - s * np.log(r + .12) * 4.6 + 1)
        z += g * (.26 * sp * sstep(0, .25, r) + .26 * (1 - r / R / 1.6))
    for cx, cy, R in stars:
        r = np.hypot(X - cx, Y - cy)
        z += .46 * np.sqrt(np.clip(1 - (r / (R * .46)) ** 2, 0, 1)) + .13 * np.cos(r / R * 9) * np.exp(-(r / (R * 1.35)) ** 3) + .10 * np.exp(-(r / (R * 1.5)) ** 2)
    cx, cy, R = moon
    r = np.hypot(X - cx, Y - cy)
    rin = np.hypot(X - cx - .36, Y - cy - .16)
    cres = sstep(.04, -.04, r - R * .72) * sstep(-.04, .04, rin - R * .56)
    prof = np.sqrt(np.clip(1 - ((r - R * .40) / (R * .42)) ** 2, .1, 1))
    z += .14 * np.exp(-(r / (R * 1.6)) ** 2) + .12 * np.cos((r / R - .72) * 9) * np.exp(-(r / (R * 1.5)) ** 4) * sstep(R * .72, R * .9, r)
    z = z * (1 - .8 * sstep(.05, -.05, r - R * .78)) + (.24 + .05 * st) * .8 * sstep(.05, -.05, r - R * .78) + .62 * cres * prof - .10 * np.exp(-((r - R * .86) / (R * .10)) ** 2)
    # hills, trees, village
    def layer(z, top, h, soft, k):
        d = top - Y
        b = h + .18 * (1 - np.exp(-np.maximum(d, 0) / soft)) + k * st + .05 * np.exp(-((d - .06) / .07) ** 2)
        return z + (b - z) * sstep(-.04, .05, d)
    z = layer(z, hill, .30, .30, .055)
    z = layer(z, hill2, .45, .30, .06)
    bx = np.sin(X * 2.6) + np.sin(X * 4.3 + 1)
    trng = np.random.default_rng(9)
    for tx in np.sort(trng.uniform(-13, 19.3, 46)):
        rr = trng.uniform(.26, .52)
        ty = np.interp(tx, X[:, 0], hill2[:, 0]) - trng.uniform(.25, 1.0)
        q = np.hypot(X - tx, (Y - ty) * 1.1) / rr
        dome = .46 + .30 * np.sqrt(np.clip(1 - q ** 2, 0, 1)) + .05 * np.sin(np.arctan2(Y - ty, X - tx) * 2 + q * 11)
        z = np.maximum(z, z + (dome - z) * sstep(1.05, .92, q))
    z = layer(z, front, .46, .25, .05)
    houses = [(-9.6, -4.1, .95, .62, .6), (-8.3, -3.85, .8, .55, .5), (-7.1, -4.25, 1.05, .6, .65), (-5.7, -3.9, .75, .6, .5), (-4.4, -4.3, 1.0, .6, .6), (-2.95, -3.95, .85, .6, .55),
              (1.2, -4.05, .95, .6, .6), (2.55, -4.3, .85, .55, .55), (3.8, -3.95, 1.0, .62, .6), (5.3, -4.25, .9, .6, .55), (6.8, -4.0, .8, .55, .5), (8.2, -4.3, 1.0, .6, .6)]
    def house(z, cx, by, w, wall, roof, lift=.72, gable=True):
        aa = lambda q: sstep(-.028, .028, q)
        dx = np.abs(X - cx)
        body = aa(w / 2 - dx) * aa(Y - by) * aa(by + wall - Y)
        z = z + (lift + .02 * st - z) * body
        for q in (-.24, .2):
            z = z - .16 * aa(.085 - np.abs(X - cx - q * w)) * aa(.12 - np.abs(Y - by - wall * .5))
        t = (Y - by - wall) / roof
        slope = 1 - np.clip(t, 0, 1) if gable else 1 - .30 * np.clip(t, 0, 1)
        rf = aa((t + .12) * roof) * aa((1 - t) * roof) * aa((w / 2 + .13) * slope - dx)
        ridge = -.16 * dx / w if gable else -.13 * np.clip(t, 0, 1)
        return z + (lift + .19 + ridge + .016 * np.sin(Y * 38) - z) * rf
    for i, h in enumerate(houses):
        cx, by, w, wall, roof = h
        z = house(z, *h) if i % 3 == 0 else house(z, cx, by, w * 1.15, wall * .9, roof * .72, .70, False)
    z = house(z, -.75, -4.2, 1.5, .95, .75, .80)
    z = house(z, -.15, -4.2, .62, 1.75, 2.35, .92)
    # cypress flames
    fl = np.where(cm > 0, .50 + .62 * np.sqrt(np.clip(cm, 0, 1)) + .13 * st + .07 * np.sin(X * 9 + 3 * np.sin(Y * 1.6)), -1)
    z = np.maximum(z, fl)
    # frame melts to the calm wall at the top edge and the sides
    e = sstep(0, 1.3, 5 - Y) * sstep(0, 1.15, Y + 5) * sstep(0, .9, FW / 2 - np.abs(X))
    keep = np.maximum(e, sstep(0, .25, 5 - Y) * (cm > 0) * sstep(0, 1.15, Y + 5))
    return np.maximum(z, 0) * keep
