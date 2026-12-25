"""Vortex lattice for several lifting surfaces: lift slope and centre of each one, with their mutual downwash. Validated against the single-surface code in wing/aero.py."""
import numpy as np
def solve(surfs, ny=16, nx=5, inc=None):
    """surfs: list of (leading edge x(y), chord(y), half span, z) in mm. Returns [(lift per q per rad in m2, centre x in mm)] and the area of the first one in m2.
    inc: angle of each surface in rad, default 1 for all (= whole aircraft pitches)."""
    cps, segs, area, own = [], [], [], []
    for s, (xle, ch, yt, z) in enumerate(surfs):
        ys = yt*np.sin(np.linspace(-np.pi/2, np.pi/2, 2*ny+1)); f = lambda y, k: (xle(abs(y))+ch(abs(y))*k/nx)/1000
        for j in range(2*ny):
            y1, y2 = ys[j], ys[j+1]; ym = (y1+y2)/2
            for i in range(nx): segs.append((f(y1, i+.25), y1/1000, f(y2, i+.25), y2/1000, z/1000)); cps.append((f(ym, i+.75), ym/1000, z/1000)); area.append((y2-y1)*ch(abs(ym))/nx/1e6); own.append(s)
    cps, segs, own, area = map(np.array, (cps, segs, own, area)); N = len(cps); A = np.zeros((N, N))
    def seg(p, a, b):
        r1, r2 = p-a, p-b; c = np.cross(r1, r2); n = (c**2).sum(-1); k = ((b-a)*(r1/np.linalg.norm(r1, axis=-1)[:, None]-r2/np.linalg.norm(r2, axis=-1)[:, None])).sum(-1); return np.where(n[:, None] < 1e-14, 0, c*(k/np.maximum(n, 1e-14))[:, None])/(4*np.pi)
    for k, (xa, ya, xb, yb, z) in enumerate(segs):
        a, b = np.array([xa, ya, z]), np.array([xb, yb, z]); A[:, k] = (seg(cps, a+[50, 0, 0], a)+seg(cps, a, b)+seg(cps, b, b+[50, 0, 0]))[:, 2]
    w = np.ones(len(surfs)) if inc is None else np.array(inc, float); G = np.linalg.solve(A, -w[own]); L = 2*G*(segs[:, 3]-segs[:, 1]); xm = (segs[:, 0]+segs[:, 2])/2
    if inc is None and L.sum() < 0: L = -L
    return [(L[own == s].sum(), (L[own == s]*xm[own == s]).sum()/L[own == s].sum()*1000 if abs(L[own == s].sum()) > 1e-12 else 0) for s in range(len(surfs))], area[own == 0].sum(), (segs[own == 0][:, 1]+segs[own == 0][:, 3])/2, L[own == 0]
