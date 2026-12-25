"""Moves the parts along their real assembly paths and reports any collision. PLANE=puller blender -b --factory-startup --python puller/check_assembly.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../tools'); from where import *
import bpy, numpy as np, params as P, parts as Q; from kit import *
bpy.ops.wm.read_factory_settings(use_empty=True)
d = np.load(DIR+'/build/assembly.npz'); S = {k.split('/')[1]: (d[k].astype(float), d[k[:-1]+'t']) for k in d.files if k.endswith('/v')}
def hit(A, b):
    if np.any(A[0].min(0) >= S[b][0].max(0)) or np.any(S[b][0].min(0) >= A[0].max(0)): return 0
    c = common(A, S[b]); return volume(c) if len(c[1]) else 0
def worst(moving, fixed, poses):
    m = (0, None)
    for lab, f in poses:
        for a in moving:
            for b in fixed:
                v = hit(f(S[a]), b)
                if v > m[0]: m = (v, f'{a} in {b} at {lab}')
    return m
def report(n, r, lim=1): print(f'{"OK  " if r[0] < lim else "FAIL"} {n}: worst overlap {r[0]:.2f} mm3 {r[1] or ""}'); return r[0] < lim
sl = lambda ax, vals: [(f'{v:+.1f} mm', lambda s, v=v: move(s, np.eye(3)['xyz'.index(ax)]*v)) for v in vals]
load = ['keel', 'motor', 'screws_motor', 'esc', 'o4', 'fc', 'servo_E', 'rod_E']
ok = [report('loaded chassis slides in from behind', worst(load, ['shell', 'camera'], sl('x', np.arange(0, 250, 8.)))),
 report('main + rear spar and joiner slide through', worst(['spar_main', 'spar_rear', 'joiner'], ['shell', 'keel', 'battery', 'fc', 'esc'], sl('y', np.arange(0, 340, 20.)))),
 report('tail slides on from behind, over servo and rod', worst(['tail'], ['shell', 'keel', 'servo_E', 'rod_E', 'fc'], sl('x', np.r_[np.arange(0, 12, 1.), np.arange(12, 200, 9.)]))),
 report('wing slides onto spars and joiner', worst(['wing_R'], ['spar_main', 'spar_rear', 'joiner', 'shell', 'tail', 'screw_tail_R'], sl('y', np.arange(0, 160, 8.)))),
 report('camera into the cockpit from behind and above', worst(['camera'], ['shell', 'keel'], sl('x', np.arange(.2, 14.6, 1.2))+[(f'14.6 back, {v} up', lambda s, v=v: move(s, (14.6, 0, v))) for v in range(1, 24, 3)])),
 report('video unit clicks into the chassis from above', worst(['o4'], ['keel', 'esc'], sl('z', np.arange(0, 20, .5))), 40),
 report('elevator servo into its wall from above', worst(['servo_E'], ['keel'], sl('z', np.arange(0, 40, 2.)))),
 report('wing servo with ears and motor in from below', worst(['servo_R'], ['wing_R'], sl('z', -np.arange(0, 20, .5)))),
 report('battery lifts straight out', worst(['battery'], ['shell', 'keel', 'tail', 'camera'], sl('z', np.arange(0, 48, 3.))))]
# canopy: collar hook first, then swing down. Looks for a free path over (shift forward, front lifted)
free = {}
for s in np.arange(0, 11, 1.):
    for a in (0, .5, 1, 2, 3, 4.5, 6, 8, 10, 13):
        m = move(rot(S['canopy'], 'y', a, (P.X_JOINT, 0, 18)), (-s, 0, 0)); free[s, a] = all(hit(m, b) < 1 for b in ('shell', 'tail', 'keel', 'battery', 'camera'))
A = sorted({a for _, a in free}); X = sorted({s for s, _ in free}); seen = {(0., 0)} if free[0., 0] else set(); todo = list(seen)
while todo:
    s, a = todo.pop(); i, j = X.index(s), A.index(a)
    for k, l in ((i+1, j), (i-1, j), (i, j+1), (i, j-1), (i+1, j+1)):
        if 0 <= k < len(X) and 0 <= l < len(A) and free[X[k], A[l]] and (X[k], A[l]) not in seen: seen.add((X[k], A[l])); todo.append((X[k], A[l]))
out = any(s >= 8 for s, _ in seen); print(f'{"OK  " if out else "FAIL"} canopy hooks in at the back and swings down: free path from {max((s for s, _ in seen), default=0):.0f} mm forward, front lifted {max((a for _, a in seen), default=0)} deg'); ok.append(out)
if not out: print('\n'.join(f'{s:4.0f} '+' '.join('.' if free[s, a] else 'X' for a in A) for s in X))
h0, h1 = (Q.HX(50), 50, Q.HZ(50)), (Q.HX(205), 205, Q.HZ(205)); ax = np.array(h1)-h0; ax /= np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
def swing(s, a): a = np.radians(a); M = np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K; return (s[0]-h0)@M.T+h0, s[1]
ang = (-20, -12, -6, 0, 6, 12, 20); ok.append(report('aileron swings +-20 deg', worst(['elevon_R', 'horn_R'], ['wing_R', 'shell', 'tail'], [(f'{a} deg', lambda s, a=a: swing(s, a)) for a in ang])))
ok.append(report('elevator swings +-20 deg', worst(['elevator', 'horn_E'], ['tail'], [(f'{a} deg', lambda s, a=a: rot(s, 'y', a, (P.X_HINGE, 0, P.Z_TAIL))) for a in ang])))
sys.exit(0 if all(ok) else 1)
