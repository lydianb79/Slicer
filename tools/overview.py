"""Writes the overview README.md in the project root from both planes' figures (build/facts.json, written by tools/docs.py)."""
import os, json, importlib.util as il
from urllib.parse import quote
from where import *
F = {p: json.load(open(f'{ROOT}/{p}/build/facts.json')) for p in ('wing', 'puller')}; name = {'wing': 'Slicer Wing', 'puller': 'Slicer Puller Plane'}
pr = {p: sorted(f for f in os.listdir(f'{ROOT}/{p}/print') if f.endswith('.3mf')) for p in F}; row = lambda t, f: f'| {t} | {f("wing")} | {f("puller")} |'
label = {0: 'Top speed, APC 5x7.5E', 1: 'Top speed, calmer 5.25x6.25E', 2: 'Weight with 850 mAh', 3: 'Stall speed', 4: 'Wing flutter speed', 6: 'Stability margin', 7: 'Battery current at top speed'}
open(ROOT+'/README.md', 'w').write('\n'.join(['# Slicer', '', 'Two printed 6S FPV planes for the Bambu Lab A1. Both use the same motor, ESC, SpeedyBee F405 Wing Mini, DJI O4 Lite and batteries from 650 to 860 mAh.', '',
 '| | Slicer Wing | Slicer Puller Plane |', '|---|---|---|', '| Layout | Tailless wing, motor at the back | Motor in the front, wing with ailerons, normal tail |', '| Servos (same type) | 2 | 3 |',
 *[row(t, lambda p: F[p][i][0]) for i, t in label.items()],
 row('Print projects', lambda p: '<br>'.join(f'[{f[:-4].split(" - ")[1]}]({p}/print/{quote(f)})' for f in pr[p])), row('Manual', lambda p: f'[README]({p}/README.md), animated: `{p}/docs/index.html`'), '',
 'All figures are calculated. Neither plane has been printed or flown yet.', '',
 'Open `docs/index.html` of a plane in a browser for the rotatable model, the exploded view and the animated build. There is one print project per material, named after the material, with all settings inside.', '',
 '## Folders', '', '- `wing/` and `puller/`: sizes (`params.py`), parts (`parts.py`), print projects, STL files, manual and Onshape code of each plane', '- `tools/`: shared code. `tools/rebuild.sh wing` or `tools/rebuild.sh puller` rebuilds and checks one plane', '']))
print('README.md written')
