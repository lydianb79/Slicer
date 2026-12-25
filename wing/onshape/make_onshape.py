"""Writes wing/onshape/slicer.fs from wing/params.py. Options: --test body|wings|all writes a variant that prints part volumes to stdout."""
import os, sys, re, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D+'/..', D+'/../../tools']; import params as P
x, u, l = P.airfoil(27); h = P.HINGE; hu, hl = np.interp(h, x, u), np.interp(h, x, l)
f = lambda pts: '['+', '.join(f'[{a:.5f}, {b:.5f}]' for a, b in pts)+']'
loop = list(zip(x[::-1], u[::-1]))+[(a, b) for a, b in zip(x[1:], l[1:]) if a < h-.004]+[(h, hl)]; top = [(h, hu)]+[(a, b) for a, b in zip(x, u) if a > h+.004]
q = P.PARTS; ex = {'camera': (-155, 0, 0), 'o4': (-50, 0, -48), 'battery': (0, 0, 58), 'fc': (0, 0, 50), 'esc': (30, 0, -50)}; nm = {'camera': 'Camera', 'o4': 'O4 Lite video unit', 'battery': '6S battery', 'fc': 'Wing Mini', 'esc': 'ESC'}
B = ', '.join(f'["{nm[k]}", {q[k][1]}, {q[k][3]}, {list(ex[k])}, {q[k][4][0]}, {q[k][4][1]}, {q[k][4][2]}]' for k in nm)
r = lambda v: round(float(v), 4); T = open(D+'/../../tools/panel.py').read()      # cover recess and cover screws are defined in tools/panel.py
RC, CS = (eval(re.search(rf'^{n} = (.*)$', T, re.M)[1], {'P': P}) for n in ('RECESS', 'COVER_SCREWS'))
TG = [float(v)/P.chord(P.Y_TIP) for v in re.search(r'np\.linspace\(([\d.]+)\+i-1\.5, ([\d.]+)-i\+1\.5', T).groups()]      # length of the fin tongue
V = dict(VER='3149', LOOP=f(loop), TOP=f(top), TEL=f'{l[-1]:.5f}', HINGE=h, HMID=f'{(hu+hl)/2:.6f}', HRAD=f'{(hu-hl)/2:.6f}', BW=P.BODY_W, BH=P.BODY_H, BR=P.BODY_R, XN=P.X_NOSE, XS=P.X_SPIGOT, XT=P.X_TAPER, XF=P.X_FIRE, TW=P.TAIL_W, TH=P.TAIL_H, XL0=P.X_LID0, XL1=P.X_LID1, ZL=P.Z_LID, WALL=P.WALL, FLOOR=P.FLOOR,
 SX=P.SPAR_X, SZ=P.SPAR_Z, SD=P.SPAR_D, SL=P.SPAR_L, RX=P.REAR_X, RZ=P.REAR_Z, RD=P.REAR_D, RL=P.REAR_L, JX=P.JOIN_X, JZ=P.JOIN_Z, JW=P.JOIN_W, JT=P.JOIN_T, JL=P.JOIN_L, JS=P.JOIN_SCREW_Y, YR=P.Y_ROOT, YT=P.Y_TIP, C0=P.C0, DC=P.DC, X0=P.X0, SWEEP=P.SWEEP, EY0=P.EY0, SVX=P.SERVO_X0, SVY=P.SERVO_Y0, ARM=P.ARM_Y, FIT=P.FIT, PIN=P.PIN_D, BOUGHT=B,
 SVE=P.SERVO_EAR, SVM=P.SERVO_MOTOR, EARY=r(P.EAR_Y), FINDY=r(P.FIN_Y-P.Y_TIP), FINK=r(P.chord(P.Y_TIP)+5), FINT=P.FIN_T, FINZ=P.FIN_ROD_Z0, FINL=P.FIN_ROD_L, FINF=f'{(P.FIN_ROD_X-P.xle(P.Y_TIP))/P.chord(P.Y_TIP):.8f}',
 RCX0=r(RC[0]), RCX1=r(RC[1]), RCY0=r(RC[2]), RCY1=r(RC[3]), TG0=f'{TG[0]:.6f}', TG1=f'{TG[1]:.6f}', CSCREWS=str([[r(a), r(b)] for a, b in CS]))
s = open(D+'/onshape_template.fs').read(); t = sys.argv[2] if '--test' in sys.argv else None
s = s.replace('@REPORT@', 'println(q[0] ~ " " ~ size(evaluateQuery(context, q[1])) ~ " " ~ roundToPrecision(evVolume(context, { "entities" : q[1] }) / millimeter ^ 3, 1));' if t else '').replace('                \n', '')
for k, v in V.items(): s = s.replace(f'@{k}@', str(v))
assert not re.search(r'@[A-Z0-9]+@', s), re.findall(r'@[A-Z0-9]+@', s)
if t: s = s.replace('{ "body" : true, "wings" : true, "bought" : true,', '{ "body" : %s, "wings" : %s, "bought" : %s,' % tuple(str(t in (k, 'all')).lower() for k in ('body', 'wings', 'bought'))); print(s)
else: open(D+'/slicer.fs', 'w').write(s); print('wing/onshape/slicer.fs', len(s))
