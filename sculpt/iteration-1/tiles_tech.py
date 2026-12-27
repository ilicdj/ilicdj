from wall_lib import *


def stack(M):
    """Vue, TypeScript, Pinia, TanStack Query as fruit of one ginkgo tree."""
    t = vine(M, [(-1.2, -4.9, .05), (-.9, -3.6, .2), (-.1, -2.2, .28), (-.35, -.7, .3), (.35, .8, .28), (.1, 2.3, .22), (.7, 3.9, .14)], .40, .10, 170, 1, twine=True)
    a = vine(M, [t[50], (-1.6, -1.3, .25), (-2.9, -1.35, .22), (-3.9, -2.0, .15), (-5.2, -1.9, .08)], .2, .05, 90, 2)
    b = vine(M, [t[68], (1.1, -.9, .28), (2.4, -.55, .25), (3.6, -1.0, .2), (4.9, -.5, .14), (5.7, .2, .08)], .2, .05, 90, 3)
    c = vine(M, [t[110], (-.8, 1.3, .25), (-2.0, 1.1, .22), (-3.1, .55, .18), (-4.6, .6, .12), (-5.6, 1.3, .07)], .17, .05, 90, 4)
    d = vine(M, [t[131], (1.2, 2.6, .22), (2.4, 2.2, .2), (3.6, 1.6, .16), (5.0, 1.9, .1)], .15, .05, 90, 5)
    vine(M, [(-1.0, -4.0, .15), (-2.2, -4.5, .1), (-3.6, -4.35, .04)], .2, .05, 50, 6)
    vine(M, [(-.8, -4.0, .15), (.6, -4.55, .1), (2.3, -4.4, .04)], .2, .05, 50, 7)
    # Vue: two folded chevrons, upper left
    x = trs(-2.95, 2.75, .22, rx=-9, ry=7, rz=5, s=1.62)
    M.plate([[(-1, .87), (-.58, .87), (0, -.14), (.58, .87), (1, .87), (0, -.87)]], .26, .05, x)
    M.plate([[(-.62, .87), (-.24, .87), (0, .45), (.24, .87), (.62, .87), (0, -.21)]], .44, .06, x)
    # TypeScript: carved block, right
    x = trs(3.35, 3.55, .18, rx=7, ry=-9, rz=-6)
    M.plate([rrect(2.5, 2.5, .3)], .42, .09, x)
    M.text('TS', 1.55, .2, chain(trs(.24, -.45, .38), x), 'segoeuib.ttf', .03)
    # Pinia: a pineapple, lower left
    def skin(D):
        th = np.arctan2(D[..., 0], D[..., 2])
        h = np.arcsin(np.clip(D[..., 1], -1, 1))
        p, q = th * 4 + h * 5.2, th * 4 - h * 5.2
        return .11 * (np.abs(np.cos(p) * np.cos(q)) ** .45 - .5) * sstep(0, .5, np.cos(h)) + .05 * np.exp(-((np.cos(p) * np.cos(q)) ** 2 - 1) ** 2 / .01)
    x = trs(-4.0, -3.3, .42, rz=14, zs=.62)
    M.ball((0, 0, 0), (.95, 1.25, .95), x, skin, 90)
    for i, (an, L) in enumerate([(90, 1.35), (68, 1.2), (112, 1.2), (46, 1.0), (134, 1.0), (28, .75), (152, .75)]):
        leaf(M, (-4.0 - .29, -3.3 + 1.12, .5 - .03 * i), an + 14, L, .2, bend=.5 * np.sign(90 - an) * -1, lift=.35, puff=.2, seed=i)
    # TanStack: palm on its island, lower right
    M.ball((3.4, -3.75, .02), (1.75, .42, .34), None, lambda D: .05 * noise(D, 4))
    p = vine(M, [(3.15, -3.65, .3), (3.0, -2.9, .42), (3.25, -2.2, .5), (3.7, -1.72, .52)], .17, .11, 50, 3, .16)
    for i, an in enumerate((5, 42, 88, 135, 172, 208, -28)):
        leaf(M, (p[-1][0], p[-1][1], .5), an, 1.22, .24, bend=-.95 if abs(an) < 90 else .95, lift=.34, puff=.3, seed=i + 20)
    for q in ((-.12, -.12), (.14, -.13), (.02, -.24)):
        M.ball((p[-1][0] + q[0], p[-1][1] + q[1], .66), .13, n=14)
    for k in range(3):
        current(M, [(1.5 + .3 * k, -4.2 - .2 * k), (2.6, -4.05 - .2 * k), (3.6, -4.28 - .2 * k), (4.7, -4.08 - .2 * k), (5.6 - .3 * k, -4.25 - .2 * k)], 1, r=.05, z=.04, seed=k)
    # foliage
    ginkgo(M, (-5.25, -1.75), 150, 1.05, seed=1, stem=0)
    ginkgo(M, (5.65, .3), 60, 1.15, seed=2, stem=0)
    ginkgo(M, (-5.6, 1.35), 115, 1.0, seed=3, stem=0)
    ginkgo(M, (5.0, 1.95), 8, .95, seed=4, stem=0)
    ginkgo(M, (.75, 4.0), 78, 1.2, seed=5, stem=0)
    ginkgo(M, (-.1, 2.6, .25), 132, .85, seed=6, stem=.35)
    ginkgo(M, (1.2, -2.6, .15), -38, .95, seed=7, stem=1.2, stem_bend=-.6)
    for C, i, an, L in ((a, .45, 60, .9), (a, .7, -55, .8), (b, .35, 60, .95), (b, .62, 55, .85), (c, .42, -60, .85), (c, .68, 55, .8), (d, .5, -60, .9), (t, .3, 60, .8), (t, .72, -50, .9)):
        sprout(M, C, i, an, L, .24, seed=int(i * 90))
    for q, C in enumerate((a, b, c, d)):
        foliage(M, C, 6, 1.2, .3, .22, .9, 10 * q)
    foliage(M, t, 6, 1.15, .3, .22, .95, 77)
    current(M, [(-6.2, 4.45), (-5.4, 4.75), (-4.7, 4.5), (-4.2, 4.6)], 3, seed=4)


def interface(M):
    """A data table and a form, overgrown."""
    x = trs(-2.35, .75, .16, rx=-4, ry=7, rz=2.5)
    M.plate([rrect(6.6, 5.2, .32)], .24, .09, x)
    on = lambda a, b, z=.22, **k: chain(trs(a, b, z, **k), x)
    M.plate([rrect(6.1, .78, .16)], .16, .05, on(0, 2.02))
    cols = (-2.55, -.35, 1.75)
    for s, c in zip(('Motif', 'Year', 'State'), cols):
        M.fine.text(s, .6, .1, on(c, 2.0, .36), 'segoeuib.ttf', .012, 'LEFT')
    rows = (('Racket', '24', 1), ('Room', '707', 1), ('Ring', '1', 0), ('Stars', '1889', 1), ('Garden', '2026', 2))
    for i, (n, y, st) in enumerate(rows):
        yy = 1.18 - i * .78
        if i % 2 == 0:
            M.plate([rrect(6.1, .66, .14)], .07, .03, on(0, yy))
        z = .28 if i % 2 == 0 else .215
        M.fine.text(n, .56, .09, on(cols[0], yy, z), 'seguisb.ttf', .016, 'LEFT')
        M.fine.text(y, .56, .09, on(cols[1], yy, z), 'seguisb.ttf', .016, 'LEFT')
        M.plate([rrect(1.25, .4, .19)], .12, .045, on(2.3, yy, z))
        if st == 1:
            M.tube(spline([(2.12, yy, z + .14), (2.25, yy - .11, z + .14), (2.5, yy + .12, z + .14)], 24) if False else
                   resample(np.array([(2.12, yy, z + .14), (2.25, yy - .11, z + .14), (2.5, yy + .12, z + .14)], float), 24), .04, x, 10)
        elif st == 0:
            M.tube(np.c_[2.3 + .11 * np.cos(np.linspace(0, 2 * pi, 28, endpoint=False)), yy + .11 * np.sin(np.linspace(0, 2 * pi, 28, endpoint=False)), np.full(28, z + .14)], .036, x, 10, closed=True)
        else:
            for k in (-.2, 0, .2):
                M.ball((2.3 + k, yy, z + .14), .055, x, n=12)
    # form, closer to the viewer
    x2 = trs(3.35, -.95, .5, rx=5, ry=-8, rz=-4)
    M.plate([rrect(4.1, 5.9, .34)], .26, .1, x2)
    M.plate([rrect(3.0, 4.6, .3)], .5, .1, chain(trs(0, 0, -.45), x2))
    on2 = lambda a, b, z=.24, **k: chain(trs(a, b, z, **k), x2)
    def field(yy, lab, val, focus=False):
        M.fine.text(lab, .42, .07, on2(-1.62, yy + .54), 'segoeuib.ttf', .012, 'LEFT')
        M.plate([rrect(3.35, .62, .16), rrect(3.15, .42, .1)[::-1]], .13 if not focus else .2, .04, on2(0, yy))
        M.fine.text(val, .46, .08, on2(-1.42, yy + .01, .23), 'seguisb.ttf', .014, 'LEFT')
    field(1.75, 'Type', 'INFJ-T')
    field(.45, 'Message', 'hello, world', True)
    M.tube(np.array([[.72, .3, .3], [.72, .45, .31], [.72, .6, .3]]), .03, x2, 8)
    M.plate([rrect(.92, .46, .22)], .14, .05, on2(-1.17, -.62))
    M.ball((-.94, -.62, .36), (.19, .19, .12), x2, n=18)
    M.fine.text('Remember me', .42, .07, on2(-.52, -.62), 'seguisb.ttf', .013, 'LEFT')
    M.plate([rrect(3.35, .78, .36)], .28, .1, on2(0, -1.85))
    M.fine.text('Submit', .54, .1, on2(0, -1.83, .5), 'segoeuib.ttf', .014)
    # growth
    a = vine(M, [(-6.0, -4.6, .05), (-5.2, -3.5, .2), (-3.6, -2.9, .3), (-1.8, -3.3, .3), (-.3, -2.7, .35), (.7, -3.4, .3), (2.2, -4.45, .22), (4.4, -4.4, .15), (6.0, -4.75, .05)], .28, .09, 170, 1, twine=True)
    b = vine(M, [a[40], (-5.1, -2.0, .25), (-5.95, -.4, .25), (-5.75, 1.3, .3), (-6.05, 2.9, .22), (-5.2, 4.1, .3), (-3.7, 4.25, .3), (-2.7, 3.75, .55)], .17, .05, 130, 2)
    c = vine(M, [(6.1, -2.9, .15), (5.95, -1.2, .3), (5.75, .7, .55), (5.9, 2.3, .4), (4.9, 3.3, .4), (3.5, 3.0, .5), (2.4, 2.3, .85)], .15, .05, 110, 3)
    d = vine(M, [c[70], (4.6, 4.2, .25), (3.2, 4.5, .15), (2.0, 4.2, .08)], .1, .045, 50, 4)
    ginkgo(M, (-2.65, 3.75, .5), 38, 1.1, seed=1, stem=0)
    ginkgo(M, (2.4, 2.3, .8), 140, 1.05, seed=2, stem=0, lift=.3)
    ginkgo(M, (1.95, 4.2), 165, 1.05, seed=3, stem=0)
    ginkgo(M, (-5.0, 4.15, .3), 98, .85, seed=4, stem=0)
    ginkgo(M, (-1.8, -3.2, .3), -70, 1.15, seed=5, stem=.3)
    ginkgo(M, (.65, -3.3, .35), 62, 1.0, seed=6, stem=0, lift=.6)
    flower(M, (-4.35, -2.75, .45), 1.05, (18, -14), seed=2)
    flower(M, (5.45, -4.0, .35), .9, (12, 16), seed=5)
    flower(M, (5.5, 3.1, .4), .62, (-14, 10), seed=8)
    foliage(M, a, 8, 1.15, .3, .1, .97, 5)
    foliage(M, b, 7, 1.05, .27, .1, .8, 15)
    foliage(M, c, 7, 1.0, .26, .08, .85, 25)
    for C, i, an, L in ((a, .1, 60, .8), (a, .42, -60, .8), (a, .72, -45, .9), (a, .85, 60, .75), (b, .3, 60, .8), (b, .47, 65, .75), (b, .62, 60, .8), (c, .25, -60, .75), (c, .45, -55, .8), (d, .5, -60, .7)):
        sprout(M, C, i, an, L, .23, seed=int(i * 77))


ICONS = {
 'user': ['M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2', (12, 7, 4)],
 'home': ['M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8', 'M3 10a2 2 0 0 1 .709-1.528l7-6a2 2 0 0 1 2.582 0l7 6A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z'],
 'search': ['M21 21L16.66 16.66', (11, 11, 8)],
 'link': ['M15 3h6v6', 'M10 14L21 3', 'M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6'],
 'copy': ['M10 8h10a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H10a2 2 0 0 1-2-2V10a2 2 0 0 1 2-2z', 'M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2'],
 'pencil': ['M21.174 6.812a1 1 0 0 0-3.986-3.987L3.842 16.174a2 2 0 0 0-.5.83l-1.321 4.352a.5.5 0 0 0 .623.622l4.353-1.32a2 2 0 0 0 .83-.497z', 'M15 5l4 4'],
 'trash': ['M3 6h18', 'M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6', 'M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2', 'M10 11v6', 'M14 11v6'],
 'settings': ['M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z', (12, 12, 3)],
}


def icon(M, name, xf, size=1.0, r=.062):
    k = size / 24
    for p in ICONS[name]:
        if isinstance(p, tuple):
            C = [np.c_[circle(p[2], 48, p[0], p[1])]]
        else:
            C = svg_path(p)
        for q in C:
            closed = isinstance(p, tuple) or (len(q) > 3 and np.linalg.norm(q[0] - q[-1]) < 1e-6)
            P = np.c_[(q[:, 0] - 12) * k, (12 - q[:, 1]) * k, np.zeros(len(q))]
            keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6]
            P = P[keep]
            if closed and not isinstance(p, tuple):
                P = resample(np.vstack([P, P[:1]]), 141)[:-1]
            elif not closed:
                P = resample(P, max(6, int(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() / .05)))
            M.tube(P, r, xf, 12, closed=closed)


def pod(M, c, R, name, rx, ry, rz=0, seed=0):
    """Honesty seed pod: a dished paper coin with a rolled rim, carrying one icon."""
    xf = trs(c[0], c[1], c[2], rx, ry, rz)
    rng = np.random.default_rng(seed)
    f = rng.uniform(0, 6)
    a = np.linspace(0, 2 * pi, 121)
    s = np.linspace(.02, 1, 26)
    S, A = np.meshgrid(s, a, indexing='ij')
    rad = R * S * (1 + .018 * np.sin(3 * A + f) + .012 * np.sin(7 * A + f)) * (1 + .07 * np.exp(-((A - pi / 2) / .13) ** 2))
    Z = .16 * S ** 2.2 + .015 * np.sin(A * 28) * S ** 3 * sstep(.75, 1, S)
    P = np.stack([rad * np.cos(A), rad * np.sin(A), Z], -1)[:, :-1]
    P = np.concatenate([P, P[::-1] - [0, 0, .11]], 0)
    M.grid(P, xf, wrap_u=True, wrap_v=True)
    e = P[25]
    M.tube(e, .065, xf, 12, closed=True)
    M.tube(np.array([[0, -R, .15], [0, -R - .14, .16], [.03, -R - .3, .18]]), np.array([.05, .03, .015]), xf, 8)
    icon(M, name, chain(trs(0, 0, .085), xf), R * 1.22, .068)


def icons(M):
    t = vine(M, [(-6.3, -3.7, .06), (-4.7, -3.1, .22), (-3.1, -1.7, .3), (-1.4, -.6, .3), (.5, -.35, .3), (2.2, .5, .28), (3.6, 1.9, .24), (5.2, 2.7, .16), (6.2, 4.0, .07)], .33, .09, 160, 1, twine=True)
    foliage(M, t, 11, 1.15, .3, .07, .96, 3)
    spots = [('user', (-4.75, -.05, .42), 1.25, 8, -8), ('home', (-2.35, 2.35, .5), 1.42, -8, 6), ('search', (.65, 2.75, .42), 1.18, 6, 8),
             ('link', (3.15, 4.0, .36), 1.02, -6, -8), ('copy', (-2.05, -3.4, .42), 1.18, 8, 8), ('pencil', (1.0, -2.95, .5), 1.36, -7, -6),
             ('trash', (3.85, -1.25, .46), 1.26, 7, 7), ('settings', (4.35, -3.75, .36), 1.02, -8, 8)]
    stems = [(.24, (-4.0, -1.7, .28)), (.40, (-2.7, .3, .3)), (.57, (.2, 1.0, .3)), (.76, (2.9, 2.4, .25)),
             (.30, (-2.4, -1.95, .3)), (.50, (.6, -1.1, .3)), (.62, (2.9, .1, .3)), (.55, (2.35, -1.9, .28))]
    for i, ((n, c, R, rx, ry), (k, mid)) in enumerate(zip(spots, stems)):
        o = t[int(k * 159)]
        d = np.array(c[:2]) - np.array(mid[:2])
        d /= np.linalg.norm(d)
        end = np.array(c[:2]) - d * R * .98
        vine(M, [o, mid, (*end, c[2] + .02)], .11, .055, 50, i)
        pod(M, c, R, n, rx, ry, 0, i)
    ginkgo(M, (6.15, 4.0), 62, .95, seed=1, stem=0)
    ginkgo(M, (-5.4, -3.35, .15), 128, .95, seed=2, stem=.2)
    ginkgo(M, (5.3, 2.7, .2), -58, 1.05, seed=3, stem=.2)
    ginkgo(M, (-5.0, 3.0, .12), 118, 1.15, seed=4, stem=1.5)
    ginkgo(M, (-.3, -4.6, .1), -115, .7, seed=5, stem=.8)
    for i, an, L in ((.1, -60, .85), (.17, 55, .75), (.34, 50, .8), (.44, -60, .8), (.47, 60, .75), (.67, 60, .85), (.72, -55, .8), (.84, 60, .75), (.93, 55, .65)):
        sprout(M, t, i, an, L, .23, seed=int(i * 60))
    current(M, [(-6.2, 4.5), (-5.0, 4.75), (-3.8, 4.45), (-2.2, 4.7)], 3, seed=3)
    current(M, [(-6.1, -4.5), (-4.8, -4.75), (-3.6, -4.5)], 3, seed=6)


TILES = {'tech_stack': (stack, None), 'tech_interface': (interface, None), 'tech_icons': (icons, None)}
