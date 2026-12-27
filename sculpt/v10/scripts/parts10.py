"""Finds the seal in the mesh `dash`. It was joined to the branch as a closed body of its own (build9.py), so its points are one unbroken run that no edge leaves."""
import numpy as np


def runs(me):
    """Start and end of every run of points that is not connected to any other."""
    n = len(me.vertices); e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); lo, hi = e.min(1), e.max(1); c = np.zeros(n + 1, np.int64); np.add.at(c, lo + 1, 1); np.add.at(c, hi + 1, -1); cut = np.flatnonzero(np.cumsum(c)[:n] == 0); return np.c_[cut, np.r_[cut[1:], n]]


def points(me): v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); return np.stack([v[:, 0], v[:, 2], -v[:, 1]], -1)      # right, up, out of the wall


def find(me, box=(-6.3, -1.2, 1.2, 4.8), most=.3):
    """Mask of the seal. box: where it lies in the scene, left, right, foot, top. Only one large body lies wholly in there."""
    v = points(me); R = runs(me); R = R[R[:, 1] - R[:, 0] > 3000]; ok = [(a, b) for a, b in R if v[a:b, 0].min() > box[0] and v[a:b, 0].max() < box[1] and v[a:b, 1].min() > box[2] and v[a:b, 1].max() < box[3]]; assert len(ok) == 1, (len(ok), R[-6:].tolist()); m = np.zeros(len(v), bool); m[ok[0][0]:ok[0][1]] = True; return m
