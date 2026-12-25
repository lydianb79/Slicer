"""Swings every control surface together with horn, pushrod and servo arm. Reports the smallest gap to the fixed parts and how far the linkage moves before anything touches.
PLANE=wing|puller blender -b --factory-startup --python tools/check_hinges.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from where import *
import bpy, numpy as np, params as P, parts as Q; from kit import *; from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True); ROLL = 'aileron' if P.END_SLOPE else 'elevon'; rng = np.random.default_rng(1); ok = []
d = np.load(DIR+'/build/assembly.npz'); S = {k.split('/')[1]: (d[k].astype(float), d[k[:-1]+'t']) for k in d.files if k.endswith('/v')}
GAP, FREE = .40, 25                                          # smallest gap in mm up to 8 deg (planned travel; 0.08 less at 20 deg), degrees the linkage has to move freely
def hit(A, B):
    if np.any(A[0].min(0) >= B[0].max(0)) or np.any(B[0].min(0) >= A[0].max(0)): return 0.
    c = common(A, B); return volume(c) if len(c[1]) else 0.
def skew(v): return np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
def about(p, ax, deg): a = np.radians(deg); K = skew(ax/np.linalg.norm(ax)); M = np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K; return lambda v: (v-p)@M.T+p
def align(a0, c0, a1, c1): u, w = (c0-a0)/np.linalg.norm(c0-a0), (c1-a1)/np.linalg.norm(c1-a1); K = skew(np.cross(u, w)); M = np.eye(3)+K+K@K/(1+u@w); return lambda x: (x-a0)@M.T+a1
def points(m, n=40000):
    T = m[0][m[1]]; A = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1); i = rng.choice(len(T), n, p=A/A.sum()); u, v = rng.random((2, n)); f = u+v > 1; u[f], v[f] = 1-u[f], 1-v[f]
    return np.r_[T[i, 0]+(T[i, 1]-T[i, 0])*u[:, None]+(T[i, 2]-T[i, 0])*v[:, None], T.reshape(-1, 3)]
def surface(name, surf, horn, rodn, arm, shaft, a0, c0, hp, hax, near, far):
    pts = points(S[surf]); tree = {f: BVHTree.FromPolygons(S[f][0].tolist(), S[f][1].tolist()) for f in near}; res = []
    for deg in (0, 8, -8, 20, -20):
        w = about(hp, hax, deg)(pts).tolist(); g = min(((r[3], f, q) for f in near for q in w for r in (tree[f].find_nearest(q, 2.),) if r[3] is not None), key=lambda t: t[0]); res.append((deg, *g))
    good = all(g >= GAP-.08*(abs(a) > 8) for a, g, *_ in res) and all(hit(S[surf], S[f]) == 0 for f in near); t = min(res, key=lambda r: r[1])
    print(f'{"OK  " if good else "FAIL"} {name} gap: '+', '.join(f'{a:+d} deg {g:.2f}' for a, g, *_ in res)+f' mm; tightest to {t[2]} at {[round(x) for x in t[3]]}'); ok.append(good)
    L = np.linalg.norm(c0-a0); y = np.array([0, 1., 0]); B = np.linspace(-60, 60, 2401); A = np.array([about(shaft, y, b)(a0[None])[0] for b in B])
    def touch(deg):
        sw = about(hp, hax, deg); c1 = sw(c0[None])[0]; e = np.linalg.norm(A-c1, axis=1)-L; i = np.where(np.sign(e[:-1]) != np.sign(e[1:]))[0]
        if not len(i): return None
        i = i[np.argmin(abs(B[i]))]; f = lambda s, m: (m(s[0]), s[1]); m = {surf: f(S[surf], sw), horn: f(S[horn], sw), 'arm': f(arm, about(shaft, y, B[i])), rodn: f(S[rodn], align(a0, c0, A[i], c1))}
        o = {(k, q): hit(m[k], S[q]) for k in m for q in near+far}; o[rodn, surf] = hit(m[rodn], m[surf]); o['arm', surf] = hit(m['arm'], m[surf]); return o
    base = touch(0); out = []
    for s in (1, -1):
        last, why = 0, ''
        for deg in (8, 16, 20, 25, 30, 35):
            o = touch(s*deg); bad = ['rod cannot reach'] if o is None else [f'{k[0]} on {k[1]}' for k, v in o.items() if v-base[k] > .5]
            if bad: why = bad[0]; break
            last = deg
        out.append((s, last, why))
    good = all(l >= FREE for _, l, _ in out); print(f'{"OK  " if good else "FAIL"} {name} with horn, rod and servo arm moves freely: '+', '.join(f'{s*l:+d} deg {w}'.strip() for s, l, w in out)); ok.append(good)
hp = np.array((Q.HX(P.EY0), P.EY0, Q.HZ(P.EY0))); hax = np.array((Q.HX(P.EY1), P.EY1, Q.HZ(P.EY1)))-hp; Y = P.ARM_Y; px = P.SERVO_X0+P.SERVO_SHAFT
arm = common(prism([(px-3.2, 0), (px+3.2, 0), (px+1.8, 13.6), (px-1.8, 13.6)], 'y', Y-.8, Y+.8), box(px-9, px+9, P.SERVO_Y0, P.SERVO_Y0+30, -4, 20))             # same arm as servo_set() in panel.py
surface(ROLL, 'elevon_R', 'horn_R', 'rod_R', arm, np.array((px, Y, 1.6)), np.array((px, Y+1.6, 12.2)), np.array((Q.HX(Y), Y+1.6, Q.HZ(Y)+11)), hp, hax, [k for k in ('wing_R', 'fin_R', 'tail') if k in S], ['cover_R', 'shell'])
if 'elevator' in S:
    px, sz, ya = P.ESERVO_X0+P.SERVO_SHAFT, P.ESERVO_Z, P.ESERVO_Y1+2.7; arm = common(prism([(px-3.2, sz), (px+3.2, sz), (px+1.8, sz-12.4), (px-1.8, sz-12.4)], 'y', ya-.8, ya+.8), box(px-9, px+9, 0, 30, -40, 20))     # same arm as bought() in parts.py
    surface('elevator', 'elevator', 'horn_E', 'rod_E', arm, np.array((px, ya, sz)), np.array((px, ya-1.6, P.ROD_Z)), np.array((P.X_HINGE, Q.EH_Y+2., P.Z_TAIL-11)), np.array((P.X_HINGE, 0, P.Z_TAIL)), np.array([0, 1., 0]), ['tail'], ['keel', 'shell', 'fc', 'battery', 'spar_main', 'spar_rear', 'joiner'])
sys.exit(0 if all(ok) else 1)
