"""Version 9: only two scenes changed, and both stay where they were. x across (-15..15), y down from 0, scale, rotation, as in sculpt/v6/scripts/layout3.py."""
PLACE9 = {'vscode': (9.6, -14.8, 1.04, 0), 'dash': (-5.6, -47.2, 1.0, 0)}
# Long strokes of the trowel ran round the five dashboard signs, and the wall must not remember them: left, right, foot, top in wall units.
# The refresh sign, the bird's end of the branch and everything from the icons on stay outside. Used like FORGOTTEN in sculpt/v8/scripts/layout7.py.
FORGOTTEN9 = ((-13.4, -4.4, -46.2, -40.6), (-12.6, -2.6, -54.4, -48.0), (-3.4, 1.6, -47.0, -42.0), (-1.9, 1.7, -53.4, -49.6))


def forget9(walls):
    import sys, os; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'v8', 'scripts')); import layout7
    was = layout7.FORGOTTEN; layout7.FORGOTTEN = FORGOTTEN9
    try: return layout7.forget(walls)
    finally: layout7.FORGOTTEN = was
