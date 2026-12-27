"""blender -b --factory-startup -P bare.py -- <corner | lamp> <out.png> [pixels per unit] [samples]
Bare plaster in the light of one of the stills. It lies behind the whole page, so the still can fade away into its own wall."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room import *
a_ = sys.argv[sys.argv.index('--') + 1:]; ppu = float(a_[2]) if len(a_) > 2 else 64; spp = int(a_[3]) if len(a_) > 3 else 64; bpy.ops.wm.read_factory_settings(use_empty=True); W_ = H_ = 20.
n, hollow = marks(W_, H_, 100, {'corner': (-8.5, 31), 'lamp': (-11, 63)}[a_[0]]); nm = np.concatenate([.5 + .5 * np.clip(n, -.9, .9), np.ones((*n.shape[:2], 1), np.float32)], -1); nm[..., 2] = .5 + .5 * np.sqrt(np.clip(1 - (n ** 2).sum(-1), .05, 1))
wall = field('wall', np.zeros((40, 40), np.float32), W_, H_); wall.data.materials.append(clay('plaster', normal=image('marks', nm))); studio(*LIGHT[a_[0]], W_, H_, ppu, spp); shoot(a_[1]); print('CHK done')
