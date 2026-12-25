# Slicer

Two printed 6S FPV planes for the Bambu Lab A1. Both use the same motor, ESC, SpeedyBee F405 Wing Mini, DJI O4 Lite and batteries from 650 to 860 mAh.

| | Slicer Wing | Slicer Puller Plane |
|---|---|---|
| Layout | Tailless wing, motor at the back | Motor in the front, wing with ailerons, normal tail |
| Servos (same type) | 2 | 3 |
| Top speed, APC 5x7.5E | 330 to 350 km/h | 310 to 330 km/h |
| Top speed, calmer 5.25x6.25E | 310 km/h | 300 km/h |
| Weight with 850 mAh | 564 g | 607 g |
| Stall speed | 44 km/h | 47 km/h |
| Wing flutter speed | 400 to 500 km/h | 690 to 840 km/h |
| Stability margin | 10 % | 11 % |
| Battery current at top speed | 62 A | 64 A |
| Print projects | [PLA Aero (LW-PLA)](wing/print/Slicer%20Wing%20-%20PLA%20Aero%20%28LW-PLA%29.3mf)<br>[PLA Basic](wing/print/Slicer%20Wing%20-%20PLA%20Basic.3mf) | [PLA Aero (LW-PLA)](puller/print/Slicer%20Puller%20Plane%20-%20PLA%20Aero%20%28LW-PLA%29.3mf)<br>[PLA Basic](puller/print/Slicer%20Puller%20Plane%20-%20PLA%20Basic.3mf) |
| Manual | [README](wing/README.md), animated: `wing/docs/index.html` | [README](puller/README.md), animated: `puller/docs/index.html` |

All figures are calculated. Neither plane has been printed or flown yet.

Open `docs/index.html` of a plane in a browser for the rotatable model, the exploded view and the animated build. There is one print project per material, named after the material, with all settings inside.

## Folders

- `wing/` and `puller/`: sizes (`params.py`), parts (`parts.py`), print projects, STL files, manual and Onshape code of each plane
- `tools/`: shared code. `tools/rebuild.sh wing` or `tools/rebuild.sh puller` rebuilds and checks one plane
