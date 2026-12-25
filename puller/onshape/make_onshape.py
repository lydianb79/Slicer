"""Writes puller/onshape/slicer_puller.fs from puller/params.py. Shared functions come from the Slicer Wing's template (@USE lines).
Options: --test keel,tail  prints a variant with only the named part functions, reporting bodies, volume, box and centre of each."""
import os, sys, re, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D+'/..', D+'/../../tools']; import params as P
W = open(D+'/../../wing/onshape/onshape_template.fs').read(); s = open(D+'/onshape_template.fs').read()
def body(src, n):                                            # one-line functions end at the line end, the others at the first closing brace in column 0
    a = re.search(rf'^function {n}\(', src, re.M).start(); line = src[a:src.index('\n', a)+1]; return line if '{ return ' in line else src[a:src.index('\n}\n', a)+3]
s = re.sub(r'^@USE ([^@]*)@\n', lambda m: ''.join(body(W, n) for n in m[1].split()), s, flags=re.M)
x, u, l = P.airfoil(27); h = P.HINGE; hu, hl = np.interp(h, x, u), np.interp(h, x, l); m = (u+l)/2
f = lambda pts: '['+', '.join('['+', '.join(f'{v:.5f}' for v in q)+']' for q in pts)+']'
loop = list(zip(x, u, m))[::-1]+[q for q in zip(x[1:], l[1:], m[1:]) if q[0] < h-.004]+[(h, hl, (hu+hl)/2)]; top = [(h, hu)]+[q for q in zip(x, u) if q[0] > h+.004]
q = P.PARTS; ex = {'camera': (-45, 0, 40), 'o4': (0, 0, -28), 'esc': (0, 0, -32), 'battery': (0, 0, 50), 'fc': (0, 0, 50)}; nm = {'camera': 'Camera', 'o4': 'O4 Lite video unit', 'battery': '6S battery', 'fc': 'Wing Mini', 'esc': 'ESC'}
r = lambda v: round(float(v), 4); B = ', '.join(f'["{nm[k]}", {r(q[k][1])}, {r(q[k][3])}, {list(ex[k])}, {q[k][4][0]}, {q[k][4][1]}, {q[k][4][2]}]' for k in nm)
T = open(D+'/../../tools/panel.py').read(); Q = open(D+'/../parts.py').read()          # cover recess and screws, cockpit range, arrow slope, canopy screw and elevator horn are defined in the part files
RC, CS = (eval(re.search(rf'^{n} = (.*)$', T, re.M)[1], {'P': P}) for n in ('RECESS', 'COVER_SCREWS'))
PX, PE = eval(re.search(r'^PX, PE = ([^#]*)', Q, re.M)[1]); SLP, CSX, EHY = (eval(re.search(rf'^{n} = ([^#]*)', Q, re.M)[1]) for n in ('SL', 'SCREW_X', 'EH_Y'))
XI = .5*(1-np.cos(np.linspace(0, np.pi, 30))); NACM = ((.2969*np.sqrt(XI)-.126*XI-.3516*XI**2+.2843*XI**3-.1015*XI**4)/.1-.021*XI).max()
px = P.ESERVO_X0+P.SERVO_SHAFT; ya = P.ESERVO_Y1+2.7; te = P.TABS[-1]-P.TABS[0]
tabs = '['+', '.join(str(r(P.TABS[0])) if i == 0 else 'e' if i == len(P.TABS)-1 else f'{r(P.TABS[0])} + {(t-P.TABS[0])/te:.4f} * (e - {r(P.TABS[0])})' for i, t in enumerate(P.TABS))+']'
V = dict(VER='3149', LOOP=f(loop), TOP=f(top), TEL=f'{l[-1]:.5f}', HINGE=h, HMID=f'{(hu+hl)/2:.6f}', HRAD=f'{(hu-hl)/2:.6f}',
 XF=P.X_FIRE, XFULL=P.X_FULL, XJ=P.X_JOINT, XCONE=P.X_CONE, XEND=P.X_END, BW=P.BODY_W, ZB=P.Z_BOT, ZT=P.Z_TOP, BR=P.BODY_R, NW=P.NOSE_W, NB=P.NOSE_BOT, NT=P.NOSE_TOP, NR=P.NOSE_R, EW=P.END_W, EB=P.END_BOT, ET=P.END_TOP, ER=P.END_R,
 WALL=P.WALL, FLOOR=P.FLOOR, ZL=P.Z_LID, XLID=P.X_LID, CZ=P.CAM_Z, PX=PX, PE=PE, SLP=SLP, CSX=CSX, KZ=r(P.KEEL_Z), KT=P.KEEL_T, XK=P.X_KEEL,
 ZTAIL=P.Z_TAIL, XH=P.X_HINGE, TX0=P.TAIL_X0, TY0=P.TAIL_Y0, TSPAN=P.TAIL_SPAN, TAILH=P.TAIL_H, TAILB=P.TAIL_B, ELC=P.ELEV_C, ETABS=str(list(P.ELEV_TABS)), FX0=P.FIN_X0, FZ0=P.FIN_Z0, FTOP=P.FIN_TOP, NACM=f'{NACM:.6f}', EHY=EHY,
 GX=r(px), GZ=-75, GL=r(np.linalg.norm(np.array((P.X_HINGE, EHY+2.0, P.Z_TAIL-11))-(px, ya-1.6, P.ROD_Z))), GK=r(P.xle(P.ARM_Y)+P.HINGE*P.chord(P.ARM_Y)-P.SERVO_X0-P.SERVO_SHAFT),      # rod gauge: place below the plane, lengths of both rods
 ESX=P.ESERVO_X0, ESY=P.ESERVO_Y1, ESZ=P.ESERVO_Z, EROD=f'[{r(px)}, {r(ya-1.6)}, {r(P.ROD_Z)}], [{P.X_HINGE}, {EHY+2.0}, {r(P.Z_TAIL-11)}]',
 SX=P.SPAR_X, SZ=P.SPAR_Z, SD=P.SPAR_D, SL=P.SPAR_L, RX=P.REAR_X, RZ=P.REAR_Z, RD=P.REAR_D, RL=P.REAR_L, JX=P.JOIN_X, JZ=P.JOIN_Z, JW=P.JOIN_W, JT=P.JOIN_T, JL=P.JOIN_L, JS=P.JOIN_SCREW_Y,
 YR=P.Y_ROOT, YT=P.Y_TIP, TIPR=P.TIP_ROUND, C0=P.C0, DC=P.DC, X0=P.X0, SWEEP=P.SWEEP, EY0=P.EY0, OUT=r(P.Y_TIP-P.EY1), TABE=r(P.EY1-P.TABS[-1]), TABS=tabs, FIT=P.FIT, PIN=P.PIN_D, ARM=P.ARM_Y,
 SVX=P.SERVO_X0, SVY=P.SERVO_Y0, SVE=P.SERVO_EAR, SVM=P.SERVO_MOTOR, EARY=r(P.EAR_Y), TU0=P.TUNNEL[0], TU1=P.TUNNEL[1], RCX0=r(RC[0]), RCX1=r(RC[1]), RCY0=r(RC[2]), RCY1=r(RC[3]), CSCREWS=str([[r(a), r(b)] for a, b in CS]), BOUGHT=B)
t = sys.argv[2].split(',') if '--test' in sys.argv else None
s = re.sub(r'^ *@REPORT@\n', '', s, flags=re.M)
for k, v in V.items(): s = s.replace(f'@{k}@', str(v))
assert not re.search(r'@[A-Z0-9]+@', s), set(re.findall(r'@[A-Z0-9]+@', s))
# local check: every sl... name and constant is defined once and used
code = re.sub(r'//[^\n]*', '', s); names = re.findall(r'^(?:function|const) (\w+)', code, re.M); used = set(re.findall(r'\b(sl[A-Z]\w*)\(', code))
assert len(names) == len(set(names)) and used <= set(names), (used-set(names), [n for n in names if names.count(n) > 1])
assert all(len(re.findall(rf'\b{n}\b', code)) > 1 for n in names), [n for n in names if len(re.findall(rf'\b{n}\b', code)) < 2]
assert all(code.count(a) == code.count(b) for a, b in ('()', '[]', '{}'))
if not t: open(D+'/slicer_puller.fs', 'w').write(s); print('puller/onshape/slicer_puller.fs', len(s)); sys.exit()
need = set(); todo = ['sl'+n[0].upper()+n[1:] for n in t]
while todo:
    n = todo.pop()
    if n in need: continue
    need.add(n); todo += [k for k in names if k != n and k.startswith('sl') and re.search(rf'\b{k}\(', body(code, n))]
F = ''.join(body(code, n) for n in names if n in need); C = ''.join(re.search(rf'^const {n} = [^\n]*;', code, re.M)[0].rstrip()+'\n' for n in names if not n.startswith('sl') and re.search(rf'\b{n}\b', F))
call = ', '.join(f'["{n}", sl{n[0].upper()+n[1:]}(c{", d" if "d is map" in body(code, "sl"+n[0].upper()+n[1:]).split(chr(10))[0] else ""})]' for n in t)
print(f'''FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");
{C}{F}annotation {{ "Feature Type Name" : "Slicer Puller Plane" }}
export const slicerPuller = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {{
        annotation {{ "Name" : "Exploded view (0 to 1)" }}
        isReal(definition.explode, {{ (unitless) : [0, 0, 1] }} as RealBoundSpec);
    }}
    {{
        const c = {{ "ctx" : context, "id" : id, "n" : new box(0) }};
        const d = {{ "tip" : 270, "out" : 205, "main" : 8, "rear" : 5, "fit" : 0.3, "bolts" : 16, "wire" : 1, "tabs" : {list(P.TABS)} }};
        for (var q in [{call}])
        {{
            const b = evBox3d(context, {{ "topology" : q[1], "tight" : true }});
            const g = evApproximateCentroid(context, {{ "entities" : q[1] }});
            var t = q[0] ~ " " ~ size(evaluateQuery(context, q[1])) ~ " " ~ roundToPrecision(evVolume(context, {{ "entities" : q[1] }}) / millimeter ^ 3, 1);
            for (var v in [b.minCorner, b.maxCorner, g])
                t = t ~ " | " ~ roundToPrecision(v[0] / millimeter, 2) ~ " " ~ roundToPrecision(v[1] / millimeter, 2) ~ " " ~ roundToPrecision(v[2] / millimeter, 2);
            println(t);
        }}
    }}, {{ "explode" : 0 }});''')
