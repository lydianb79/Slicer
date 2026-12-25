"""Largest battery and ESC that fit. blender -b --factory-startup --python wing/check_limits.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../tools'); from where import *
import bpy, numpy as np, params as P; from kit import *
bpy.ops.wm.read_factory_settings(use_empty=True)
d = np.load(DIR+'/build/assembly.npz'); S = {k.split('/')[1]: (d[k].astype(float), d[k[:-1]+'t']) for k in d.files if k.endswith('/v')}
def rr(hy, hz, r, cy, cz, n=6): return [(cy+sy*(hy-r)+r*np.cos(a), cz+sz*(hz-r)+r*np.sin(a)) for sy, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(np.linspace(a0, a0+90, n))]
def block(size, c, r=.0):
    L, W, H = size
    if r: return loft([[(x, y, z) for y, z in rr(W/2, H/2, r, c[1], c[2])] for x in (c[0]-L/2, c[0]+L/2)])
    return box(c[0]-L/2, c[0]+L/2, c[1]-W/2, c[1]+W/2, c[2]-H/2, c[2]+H/2)
def hits(b, names):
    o = {}
    for n in names:
        if np.any(b[0].min(0) >= S[n][0].max(0)) or np.any(S[n][0].min(0) >= b[0].max(0)): continue
        c = common(b, S[n]); v = volume(c) if len(c[1]) else 0
        if v > 1: o[n] = round(float(v), 1)
    return o
print('names', sorted(S))
fl = -P.PARTS['battery'][4][2]/2+P.PARTS['battery'][3]; print('battery floor z', fl, 'front face x range')
for nm, sz in (('Tattu 850', (60, 45, 30)), ('CNHL 850', (64.5, 46, 30.5)), ('650 pack', (62, 36, 31)), ('limit 66x46x31', (66, 46, 31))):
    for x in (84, 86, 88, 90, 92, 94):
        h = hits(block(sz, (x, 0, fl+sz[2]/2), 4.5), ['shell', 'canopy', 'nose', 'core', 'fc', 'o4', 'camera', 'cam_clip', 'spar_main', 'screw_nose_R', 'screw_nose_L']); print(f'BATT {nm} at x={x}: {h or "clear"}')
e = P.PARTS['esc']; fz = e[3]-e[4][2]/2; print('esc floor', fz)
for sz in ((48, 22, 6), (50, 22, 7), (50, 24, 7), (50, 24, 8), (50, 24, 9)):
    print('ESC', sz, hits(block(sz, (e[1], 0, fz+sz[2]/2)), ['shell', 'core', 'spar_main', 'spar_rear', 'joiner', 'fc', 'motor', 'screws_motor', 'screw_canopy']) or 'clear')
