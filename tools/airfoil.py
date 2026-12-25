"""MH 45, shared by both planes."""
import os
import numpy as np

def make(n, tc, xh):
    """MH 45 scaled to tc, cosine spaced, TE -> upper -> LE -> lower -> TE.
    The lower side aft of the hinge is made straight so elevons print flat on the bed."""
    p = np.loadtxt(os.path.join(os.path.dirname(__file__), 'mh45.dat'), skiprows=1)
    i = p[:,0].argmin()
    up, lo = p[:i+1][::-1], p[i:]
    x = 0.5*(1-np.cos(np.linspace(0, np.pi, n)))
    zu, zl = np.interp(x, up[:,0], up[:,1]), np.interp(x, lo[:,0], lo[:,1])
    cam, th = (zu+zl)/2, (zu-zl)
    th *= tc/th.max()
    te = 0.0050                                   # finite trailing edge, printable
    th = th + te*np.clip((x-0.5)/0.5, 0, 1)
    zu, zl = cam+th/2, cam-th/2
    zh = np.interp(xh, x, zl)
    m = x > xh
    zl[m] = zh + (zl[-1]-zh)*(x[m]-xh)/(1-xh)
    return x, zu, zl
