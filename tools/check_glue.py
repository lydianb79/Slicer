"""Checks that every glued part finds its place by itself: how far it can still slip or turn in its guide, that something stops it at the right depth, and that it goes in freely.
Measured with the printed guides only, without the carbon pins.   PLANE=wing|puller blender -b --factory-startup --python tools/check_glue.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from where import *
import bpy, numpy as np, params as P, parts as Q; from kit import *
bpy.ops.wm.read_factory_settings(use_empty=True); ok = []
d = np.load(DIR+'/build/assembly.npz'); S = {k.split('/')[1]: (d[k].astype(float), d[k[:-1]+'t']) for k in d.files if k.endswith('/v')}
SLIP, TURN = .30, 2.5                                        # largest accepted play in mm and degrees
def hit(A, B): c = common(A, B); return volume(c) if len(c[1]) else 0.
def play(f, top, lim=.02):                                   # largest movement before the parts touch; top = no guide found up to there
    lo, hi = 0., top
    if f(top) < lim and all(f(top*k/6) < lim for k in range(1, 6)): return top
    for k in range(1, 7):
        if f(top*k/6) >= lim: lo, hi = top*(k-1)/6, top*k/6; break
    for _ in range(5): m = (lo+hi)/2; lo, hi = (lo, m) if f(m) >= lim else (m, hi)
    return hi
def joint(name, part, seat, at, into, slide, turn, way=25.):  # into = direction in which the part is pushed home; slide, turn = directions and axes the guide has to hold
    p = S[part]; q = p[0]; r = 3.; s = common(S[seat], box(*sum(([a-r, b+r] for a, b in zip(q.min(0), q.max(0))), [])))
    into, at = np.array(into, float), np.array(at, float); base = hit(p, s)
    def spin(ax, a): ax = np.array(ax, float); a = np.radians(a); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); M = np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K; return (q-at)@M.T+at, p[1]
    stop = play(lambda v: hit(move(p, into*v), s)-base, 1.5); q = q+into*min(max(stop-.012, 0), .3); p = q, p[1]                     # pressed home, like with glue on it
    sl = {n: max(play(lambda v: hit(move(p, np.array(ax, float)*v*g), s)-base, 1.5) for g in (1, -1)) for n, ax in slide.items()}
    tu = {n: max(play(lambda v: hit(spin(ax, v*g), s)-base, 6.) for g in (1, -1)) for n, ax in turn.items()}
    free = max(hit(move(p, -into*v), s) for v in np.arange(.5, way, 1.5))
    good = base < .02 and max(sl.values()) <= SLIP and max(tu.values()) <= TURN and stop <= SLIP and free < .02; f = lambda D, u: ', '.join(f'{n} {">" if v >= (1.5 if u == "mm" else 6.) else ""}{v:.2f} {u}' for n, v in D.items())
    print(f'{"OK  " if good else "FAIL"} {name}: slips {f(sl, "mm")}; turns {f(tu, "deg")}; stops within {">" if stop >= 1.5 else ""}{stop:.2f} mm; '+('goes in freely' if free < .02 else f'catches on the way in, {free:.2f} mm3')); ok.append(good)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); y = P.ARM_Y; h = (Q.HX(y)+10, y, Q.HZ(y))
if 'fin_R' in S: joint('fin on the wing tip', 'fin_R', 'wing_R', (P.xle(P.Y_TIP)+25, P.Y_TIP, 1.5), (0, -1, 0), {'fore-aft': X, 'up-down': Z}, {'nose up-down': Y, 'lean': X, 'toe': Z})
joint('horn in the '+('aileron' if P.END_SLOPE else 'elevon'), 'horn_R', 'elevon_R', h, (0, 0, -1), {'fore-aft': X, 'sideways': Y}, {'lean': X, 'fore-aft': Y, 'twist': Z})
if 'elevator' in S:
    joint('horn in the elevator', 'horn_E', 'elevator', (P.X_HINGE+10, Q.EH_Y, P.Z_TAIL), Z, {'fore-aft': X, 'sideways': Y}, {'lean': X, 'fore-aft': Y, 'twist': Z})
    a, c = Q.rod_ends(); M = np.array(P.gauge_axes(a, c)); joint('elevator rod in its gauge', 'rod_E', 'gauge', (a+c)/2, -M[2], {'lengthwise': M[0], 'sideways': M[1]}, {'bends out of line': M[0]}, 12.)
sys.exit(0 if all(ok) else 1)
