"""Collects print time and weight per plate into PLANE/slices.json.  PLANE=wing python tools/slices.py SLICE_DIR"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from where import *
import re, json, zipfile, glob; o = {}
for n in sorted(os.path.basename(f)[:-4] for f in glob.glob(DIR+'/print/*.3mf')):
    t = zipfile.ZipFile(f'{sys.argv[1]}/{n}/{n}.gcode.3mf').read('Metadata/slice_info.config').decode()
    o[n] = [(int(a), float(b)) for a, b in zip(re.findall(r'key="prediction" value="(\d+)"', t), re.findall(r'key="weight" value="([\d.]+)"', t))]
json.dump(o, open(DIR+'/slices.json', 'w'), indent=1); print(o)
