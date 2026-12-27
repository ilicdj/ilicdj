"""The two animals of version 11 inside their meshes. Each was joined as a closed body of its own, see parts10.py."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'v10', 'scripts')); import parts10
# mesh of the scene: its scale on the wall, and a frame in the mesh that holds the animal, old or new, and no other whole body: left, right, foot, top
SCENES = {'dash': (1., (-6.3, -1.2, 1.2, 4.8)), 'still': (1.24, (-1.1, 3.2, 4.0, 8.0))}
points = parts10.points


def find(me, scene, box=None): return parts10.find(me, box or SCENES[scene][1])


def make(scene, h=1.):
    """The new animal in the units of its mesh: right, up, out of the wall."""
    if scene == 'dash': import seal11; v, q = seal11.mesh(*seal11.limb(), h=.0125 * h)
    else: import squirrel11; v, q = squirrel11.mesh(*squirrel11.bough(), h=.0098 * h)
    return v * SCENES[scene][0], q
