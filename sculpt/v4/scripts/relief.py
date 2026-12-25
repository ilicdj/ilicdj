"""Everything the bake and the future vertex shader must agree on."""
import math
from layout3 import WALL_W, TOP, BANDS
REST = .03                                                      # share of the full depth left at rest
k_of = lambda h: REST + (1 - REST) * h                          # depth factor for a relief height h in 0..1
HEIGHTS = (0., .2, .4, .6, .8, 1.)
ALB, KEY, SKY, KEY_ANGLE, KEY_DIR = .8, 3.2, .42, .30, (1, -.7, -1.0)   # white, sun strength, sky, softness in radians, direction the light travels (x right, y up, z out of the wall)
LMAX = 1.6                                                      # stored = sqrt(light / LMAX)
def wall_cells():
    BH = -TOP / BANDS; kw = min(1020 / WALL_W, 2030 / 4 / (BH + .5)); W_, H_ = int(WALL_W * kw) + 1, int((BH + .4) * kw); return kw, [(4 + (k % 2) * 1024, 12 + (k // 2) * int((BH + .4) * kw + 2), TOP * (k + 1) / BANDS - .2, W_, H_) for k in range(BANDS)]
