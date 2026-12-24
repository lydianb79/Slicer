"""Collects sliced weights + skin centroids into analysis/weights.json.  python weights.py SLICE_DIR"""
import sys, os, re, json, zipfile, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); d = sys.argv[1]; z = np.load(R+'/build/assembly.npz'); o = {}
for n in ('nose','shell','canopy','core','joiner','cam_clip','wing_R','elevon_R','fin_R','cover_R','horn_R'):
    t = zipfile.ZipFile(f'{d}/{n}/{n}.gcode.3mf').read('Metadata/slice_info.config').decode(); g = float(re.search(r'key="weight" value="([\d.]+)"', t)[1])
    v, f = z[f'printed/{n}/v'].astype(float), z[f'printed/{n}/t']; a, b, c = (v[f[:, i]] for i in range(3)); w = np.linalg.norm(np.cross(b-a, c-a), axis=1)
    m = 2 if n.endswith('_R') else 1; o[n.replace('_R', 's (pair)')] = (round(g*m, 1), round(float((((a+b+c)/3)[:, 0]*w).sum()/w.sum()), 1))
json.dump({'printed': o}, open(R+'/analysis/weights.json', 'w'), indent=1); print(o)
