"""Collects sliced weights + skin centroids into PLANE/weights.json.  PLANE=wing python tools/weights.py SLICE_DIR"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from where import *
import re, json, zipfile, numpy as np, params as P
R = DIR; d = sys.argv[1]; z = np.load(R+'/build/assembly.npz'); o = {}
for n in [k.split('/')[1] for k in z.files if k.startswith('printed/') and k.endswith('/v') and not k.endswith('_L/v') and k.split('/')[1] not in P.TOOLS]:
    t = zipfile.ZipFile(f'{d}/{n}/{n}.gcode.3mf').read('Metadata/slice_info.config').decode(); g = float(re.search(r'key="weight" value="([\d.]+)"', t)[1])
    v, f = z[f'printed/{n}/v'].astype(float), z[f'printed/{n}/t']; a, b, c = (v[f[:, i]] for i in range(3)); w = np.linalg.norm(np.cross(b-a, c-a), axis=1)
    m = 2 if n.endswith('_R') else 1; o[n.replace('_R', 's (pair)')] = (round(g*m, 1), round(float((((a+b+c)/3)[:, 0]*w).sum()/w.sum()), 1))
json.dump({'printed': o}, open(R+'/weights.json', 'w'), indent=1); print(o)
