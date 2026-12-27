"""-- <built dir with footer.blend> <out.png> : colours for The Starry Night (Van Gogh, 1889, public domain).
Runs footer2.py once more, stroke by stroke, with a second random generator for the paint: the relief stays exactly the same, and every sculpted stroke receives its own colour.
Writes a front view (sRGB, alpha = how much paint is there) and checks the relief against footer.blend."""
import sys, os, re
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, numpy as np
D, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; src = open(os.path.join(HERE, 'footer2.py'), encoding='utf8').read()
def sub(a, b, n=1):
    global src; assert src.count(a) >= 1, a[:60]; src = src.replace(a, b) if n == 0 else src.replace(a, b, n)
sub("a_ = sys.argv[sys.argv.index('--') + 1:]; out = a_[0]; RES = float(a_[1]) if len(a_) > 1 else .0165", "RES = .0165")
sub("# 1. masses:", "from paint5 import *\nBUF = Paint(X, Y, SW, ST, MOON, hillf, hill2f)\n# 1. masses:")
sub("S[on] = np.maximum(S[on] - .012, H[on])", "win = np.zeros(on.shape, bool); win[on] = H[on] >= S[on] - .012; BUF.lay((slice(i0, i1), slice(j0, j1)), win, P[0], tt, v); S[on] = np.maximum(S[on] - .012, H[on])")
sub("Z = SKY\n", "Z = SKY; BUF.lights(zip(ST, STARK))\n")
sub("for cx, cy, R in ST:                                                # hearts", "STARK = []\nfor cx, cy, R in ST:                                                # hearts")
sub("    SKY = np.where(r < 1, np.maximum(SKY, b", "    STARK.append(r)\n    SKY = np.where(r < 1, np.maximum(SKY, b")
sub("    global top0\n    ln = line(X)", "    global top0\n    BUF.start({3: 'hill', 7: 'fields', 11: 'front'}[seed])\n    ln = line(X)")
sub("L_ = np.where(top0 > -5, np.maximum(top0, B - .02), B); return Z", "L_ = np.where(top0 > -5, np.maximum(top0, B - .02), B); BUF.join(sstep(-.035, .045, d)); return Z")
sub("    if m.any(): Z[m] = ", "    BUF.tree(m, q, an, tx)\n    if m.any(): Z[m] = ")
sub("    Z = Z + (lift + tone + .10 * x_ / w - Z) * aa(w / 2 - dx) * aa(y_) * aa(wall - y_)", "    BUF.fill(aa(w / 2 - dx) * aa(y_) * aa(wall - y_), 'wall', cx, x_ / w)\n    Z = Z + (lift + tone + .10 * x_ / w - Z) * aa(w / 2 - dx) * aa(y_) * aa(wall - y_)")
sub("in ((-.25, 1), (.19, .8)): Z = Z", "in ((-.25, 1), (.19, .8)): BUF.fill(aa(.075 * s - np.abs(x_ - q * w)) * aa(.12 * s - np.abs(y_ - wall * (.52 + .1 * q))), 'window', cx + q, 0); Z = Z")
sub("    return Z + (lift + .17", "    BUF.fill(aa((t + .10) * roof) * aa((1 - t) * roof) * aa((w / 2 + .13) * sl - dx), 'roof', cx, (row % 1) - .5)\n    return Z + (lift + .17")
sub("cm = cyp(X, Y); B =", "BUF.start('cypress'); cm = cyp(X, Y); B =")
sub("Z = np.where(cm > .005, np.maximum(Z, C_), Z)", "BUF.join(np.where((cm > .005) & (C_ >= Z - .02), 1., 0.)); Z = np.where(cm > .005, np.maximum(Z, C_), Z)")
src = src[:src.index("np.savez_compressed(")]; g = {'__name__': 'night', '__file__': os.path.join(HERE, 'footer2.py')}; exec(compile(src, 'footer2.py', 'exec'), g)
Z, keep, X, Y, BUF = g['Z'], g['keep'], g['X'], g['Y'], g['BUF']
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(os.path.join(D, 'footer.blend')) as (a, d): d.objects = ['footer_1_high']
me = d.objects[0].data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); m = (X.shape[0] - 1) // 3; q = Z[m:2 * m + 1].ravel(); print('CHK relief identical', len(q) == len(v), 'largest difference %.6f' % np.abs(q - v[:, 2]).max())
BUF.save(OUT, keep, g['sstep'], g['noise2'])
