"""The stack of frogs inside the mesh `still`. It was joined as a closed body of its own (sculpt/v8/scripts/build7.py), so it can be taken out without touching a neighbour, see parts10.py. The bench runs on unbroken under it."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', '..', v, 'scripts') for v in ('v10', 'v8', 'v6')]; import parts10
HOME, BOX = (.2, -104.6), (-3.8, .9, -5.7, -.9)                    # the scene on the wall, and a frame in the mesh (wall units from there: left, right, foot, top) that held the frogs and no other whole body
points = parts10.points


def find(me): return parts10.find(me, BOX)
