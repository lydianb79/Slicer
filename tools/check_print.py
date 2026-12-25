"""Goes through every printed part layer by layer in print orientation and looks for areas that start in mid-air or hang out too far.
PLANE=wing python tools/check_print.py [part ...]   Reach = how far plastic extends past the layer below, along the layer."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from where import *
import numpy as np, projects as M
G, H, ANG = .2, .2, .35                     # grid, layer height, sideways growth per layer that prints cleanly (60 degrees)
def layer(v, t, z, x0, y0, nx, ny):
    q = v[t]; s = q[:, :, 2] > z; m = s.any(1) & ~s.all(1); q, s = q[m], s[m]; P = []
    for i in range(3):
        j = (i+1) % 3; k = s[:, i] != s[:, j]; a, b = q[:, i], q[:, j]; f = np.where(k, (z-a[:, 2])/np.where(k, b[:, 2]-a[:, 2], 1), np.nan)[:, None]; P.append(np.where(k[:, None], a[:, :2]+(b[:, :2]-a[:, :2])*f, np.nan))
    P = np.stack(P, 1); ok = ~np.isnan(P[:, :, 0]); A = P[np.arange(len(P)), ok.argmax(1)]; B = P[np.arange(len(P)), 2-ok[:, ::-1].argmax(1)]
    g = np.zeros((ny, nx+1), np.int32); ya, yb = np.minimum(A[:, 1], B[:, 1]), np.maximum(A[:, 1], B[:, 1]); i0 = np.ceil((ya-y0)/G-.5).astype(int); i1 = np.ceil((yb-y0)/G-.5).astype(int)
    n = np.maximum(i1-i0, 0); r = np.repeat(np.arange(len(n)), n); row = np.arange(n.sum())-np.repeat(np.cumsum(n)-n, n)+i0[r]; yy = y0+(row+.5)*G
    xx = A[r, 0]+(B[r, 0]-A[r, 0])*(yy-A[r, 1])/(B[r, 1]-A[r, 1]); c = np.clip(np.ceil((xx-x0)/G-.5).astype(int), 0, nx); np.add.at(g, (row, c), 1); return np.cumsum(g, 1)[:, :nx] % 2 == 1
def grow(a, diag):
    b = a.copy(); b[1:] |= a[:-1]; b[:-1] |= a[1:]; b[:, 1:] |= a[:, :-1]; b[:, :-1] |= a[:, 1:]
    if diag: b[1:, 1:] |= a[:-1, :-1]; b[:-1, :-1] |= a[1:, 1:]; b[1:, :-1] |= a[:-1, 1:]; b[:-1, 1:] |= a[1:, :-1]
    return b
def printable(a):                           # drops features thinner than two grid cells (0.4 mm), the slicer cannot print them
    e = a[:-1, :-1] & a[1:, :-1] & a[:-1, 1:] & a[1:, 1:]; b = np.zeros_like(a); b[:-1, :-1] |= e; b[1:, :-1] |= e; b[:-1, 1:] |= e; b[1:, 1:] |= e; return b
def run(n):
    v, t = M.oriented(n); lo, hi = v.min(0)-1.03, v.max(0)+1; nx, ny = (np.ceil((hi-lo)[:2]/G)).astype(int); prev = None; out = []; zs = np.arange(H/2, v[:, 2].max(), H)
    for z in zs:
        L = printable(layer(v, t, z+.0007, lo[0], lo[1], nx, ny))
        if prev is not None:
            s = grow(grow(prev, 1), 0) & L; miss = L & ~s; k = 0
            while miss.any() and k < 200:
                s2 = grow(s, k % 2) & L
                if (s2 == s).all() and k % 2: break
                s = s2; miss = L & ~s; k += 1
            if miss.any():
                if miss.sum()*G*G > .3: i, j = np.argwhere(miss).mean(0); out.append((99, z, lo[0]+j*G, lo[1]+i*G, miss.sum()*G*G))
            elif k*G > .8: far = L & ~grow(prev, 1); i, j = np.argwhere(far).mean(0); out.append((k*G+.4, z, lo[0]+j*G, lo[1]+i*G, far.sum()*G*G))
        prev = L
    C = (v.min(0)+v.max(0))/2; R = np.array(M.ROT[n], float); g0 = M.G[n][0]@R.T; o = np.r_[(g0[:, :2].min(0)+g0[:, :2].max(0))/2, g0[:, 2].min()]
    isl = [e for e in out if e[0] == 99]; ov = sorted((e for e in out if e[0] < 99), reverse=True); f = lambda e: 'aircraft x %.1f y %.1f z %.1f' % tuple(R.T@(np.array([e[2], e[3], e[1]])+o)); first = layer(v, t, .0507, lo[0], lo[1], nx, ny).sum()*G*G
    print(f'{"FAIL" if isl else "OK  "} {n:9s} {len(zs):4d} layers, first layer {first:6.0f} mm2, mid-air starts {len(isl)}'+(f' first: height {isl[0][1]:.1f}, {isl[0][4]:.1f} mm2, {f(isl[0])}' if isl else ''), flush=True); seen = []
    for e in ov:
        if all(abs(e[1]-s) > 3 for s in seen): seen.append(e[1]); print(f'       reach {e[0]:4.1f} mm over {e[4]:5.1f} mm2 at height {e[1]:5.1f}, {f(e)}', flush=True)
        if len(seen) > 6: break
    return not isl
if __name__ == '__main__': sys.exit(0 if all([run(n) for n in (sys.argv[1:] or [k for k in M.G if not k.endswith('_L')])]) else 1)
