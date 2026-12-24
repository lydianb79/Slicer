"""Collects print time and weight per plate into analysis/slices.json.  python slices.py SLICE_DIR"""
import sys, os, re, json, zipfile
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); o = {}
for n in ('Slicer_1_LW-PLA_wings_tail', 'Slicer_2_PLA_body_core'):
    t = zipfile.ZipFile(f'{sys.argv[1]}/{n}/{n}.gcode.3mf').read('Metadata/slice_info.config').decode()
    o[n] = [(int(a), float(b)) for a, b in zip(re.findall(r'key="prediction" value="(\d+)"', t), re.findall(r'key="weight" value="([\d.]+)"', t))]
json.dump(o, open(R+'/analysis/slices.json', 'w'), indent=1); print(o)
