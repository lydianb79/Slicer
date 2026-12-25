"""PLANE=wing blender -b --factory-startup --python tools/build.py    -> PLANE/build/assembly.npz + report"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from where import *
import bpy, time, numpy as np, json, params as P, parts as Q; from kit import *
bpy.ops.wm.read_factory_settings(use_empty=True); T = time.time(); A = {}
for n, f in Q.PRINTED.items():
    A[n] = f(); bad, k = check(A[n]); lo, hi = A[n][0].min(0), A[n][0].max(0)
    assert bad == 0 and k == 1, f'{n}: {bad} open edges, {k} separate pieces'
    print(f'PART {n:10s} tris {len(A[n][1]):6d} vol {volume(A[n])/1000:7.2f} cm3 size {hi[0]-lo[0]:6.1f} {hi[1]-lo[1]:6.1f} {hi[2]-lo[2]:6.1f}  open edges {bad} shells {k}')
B = Q.bought()
for S in (A, B):
    for n in [n for n in S if n.endswith('_R')]: S[n[:-1]+'L'] = mirror(S[n])
os.makedirs(DIR+'/build', exist_ok=True)
np.savez_compressed(DIR+'/build/assembly.npz', **{f'{g}/{n}/{k}': v for g, S in (('printed', A), ('bought', B)) for n, s in S.items() for k, v in (('v', s[0].astype(np.float32)), ('t', s[1].astype(np.int32)))})
al = {**A, **B}; names = [n for n in al if not n.endswith('_L') and n not in P.TOOLS]; bb = {n: (al[n][0].min(0), al[n][0].max(0)) for n in names}; hit = 0
for i, a in enumerate(names):
    for b in names[i+1:]:
        if np.all(bb[a][0] < bb[b][1]-.01) and np.all(bb[b][0] < bb[a][1]-.01):
            c = common(al[a], al[b]); v = volume(c) if len(c[1]) else 0
            if v > .5: hit += 1; lo, hi = c[0].min(0), c[0].max(0); print(f'CLASH {a} x {b}: {v:.1f} mm3 at x {lo[0]:.1f}..{hi[0]:.1f} y {lo[1]:.1f}..{hi[1]:.1f} z {lo[2]:.1f}..{hi[2]:.1f}')
print(f'pairs checked, {hit} clashes, {time.time()-T:.0f} s')
