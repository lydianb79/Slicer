"""Moves the parts along their real assembly paths and reports any collision. blender -b --factory-startup --python wing/check_assembly.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../tools'); from where import *
import bpy, numpy as np, params as P, parts as Q; from kit import *
bpy.ops.wm.read_factory_settings(use_empty=True)
d = np.load(DIR+'/build/assembly.npz'); S = {k.split('/')[1]: (d[k].astype(float), d[k[:-1]+'t']) for k in d.files if k.endswith('/v')}
def worst(moving, fixed, poses):
    m = (0, None)
    for lab, f in poses:
        for a in moving:
            for b in fixed:
                A = f(S[a]); 
                if np.any(A[0].min(0) >= S[b][0].max(0)) or np.any(S[b][0].min(0) >= A[0].max(0)): continue
                c = common(A, S[b]); v = volume(c) if len(c[1]) else 0
                if v > m[0]: m = (v, f'{a} in {b} at {lab}')
    return m
def report(n, r): print(f'{"OK  " if r[0] < 1 else "FAIL"} {n}: worst overlap {r[0]:.2f} mm3 {r[1] or ""}'); return r[0] < 1
sl = lambda ax, vals: [(f'{v:+.0f} mm', lambda s, v=v: move(s, np.eye(3)['xyz'.index(ax)]*v)) for v in vals]
ok = [report('core + motor slide in from the front', worst(['core', 'motor', 'screws_motor'], ['shell'], sl('x', -np.arange(0, 240, 6.)))),
 report('main + rear spar slide through', worst(['spar_main', 'spar_rear', 'joiner'], ['shell', 'core'], sl('y', np.arange(0, 340, 20.)))),
 report('wing slides onto spars and joiner', worst(['wing_R'], ['spar_main', 'spar_rear', 'joiner', 'shell'], sl('y', np.arange(0, 160, 8.)))),
 report('nose slides on', worst(['nose'], ['shell', 'battery'], sl('x', -np.arange(0, 14, 1.)))),
 report('camera into nose from behind', worst(['camera'], ['nose'], sl('x', np.arange(0.2, 50, 2.)))),
 report('video module into nose from behind', worst(['o4'], ['nose'], sl('x', np.arange(0, 40, 2.)))),
 report('servo with ears and motor in from below', worst(['servo_R'], ['wing_R'], sl('z', -np.arange(0, 20, .5)))),
 report('canopy tilts in (rear up, pivot at front)', worst(['canopy'], ['shell', 'battery', 'core'], [(f'{a} deg', lambda s, a=a: rot(s, 'y', -a, (54, 0, 17))) for a in (0, 1, 2, 4, 6)])),
 report('battery lifts straight out', worst(['battery'], ['shell'], sl('z', np.arange(0, 40, 4.))))]
h0, h1 = (Q.HX(76), 76, Q.HZ(76)), (Q.HX(269), 269, Q.HZ(269)); ax = np.array(h1)-h0; ax /= np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
def swing(s, a): a = np.radians(a); M = np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K; return (s[0]-h0)@M.T+h0, s[1]
ok.append(report('elevon swings +-20 deg', worst(['elevon_R', 'horn_R'], ['wing_R', 'fin_R', 'shell'], [(f'{a} deg', lambda s, a=a: swing(s, a)) for a in (-20, -12, -6, 0, 6, 12, 20)])))
sys.exit(0 if all(ok) else 1)
