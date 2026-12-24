"""Builds docs/index.html: one self-contained page with the CAD model, animated build steps and figures from the analysis."""
import os, sys, json, base64, re
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = D+'/..'; sys.path[:0] = [R+'/cad', R+'/analysis']
import params as P, aero as A, performance as S, flutter as F
z = np.load(R+'/build/assembly.npz'); W, O, H, K, B, G = (.93, .94, .96), (.93, .29, .06), (.17, .19, .23), (.10, .47, .86), (.06, .06, .07), (.66, .69, .73)
# name: colour, explode offset, label
C = {'wing': (W, (0, 120, 0), 'Wing'), 'elevon': (O, (85, 120, 0), 'Elevon'), 'fin': (O, (20, 205, 0), 'Fin'), 'cover': (W, (0, 120, -62), 'Servo cover'), 'horn': (K, (85, 120, 42), 'Elevon horn'),
 'nose': (O, (-95, 0, 0), 'Nose'), 'shell': (H, (0, 0, 0), 'Body'), 'canopy': (H, (0, 0, 105), 'Canopy'), 'core': (K, (105, 0, 48), 'Power core'), 'joiner': (K, (0, 0, -62), 'Wing joiner'), 'cam_clip': (K, (-55, 0, 0), None),
 'camera': (B, (-155, 0, 0), 'Camera'), 'o4': ((.35, .37, .4), (-50, 0, -48), 'O4 Lite video unit'), 'battery': ((.93, .74, .12), (0, 0, 58), '6S battery'), 'fc': ((.07, .42, .25), (0, 0, 50), 'Wing Mini'), 'esc': ((.42, .16, .5), (30, 0, -50), 'ESC'),
 'motor': (G, (160, 0, 48), 'Motor'), 'prop': (B, (195, 0, 48), 'Propeller'), 'nut': (G, (222, 0, 48), None), 'spar_main': (B, (0, 0, -62), 'Main spar, 8 mm'), 'spar_rear': (B, (0, 0, -62), 'Rear spar, 5 mm'), 'servo': ((.16, .18, .5), (0, 120, -36), 'Servo'),
 'rod': (G, (40, 120, 62), 'Pushrod'), 'wire': (G, (85, 300, 0), 'Hinge wire'), 'pins': (B, (10, 165, 0), None), 'screw_wing': (G, (0, 120, -90), None), 'screw_canopy': (G, (0, 0, 135), None), 'screw_nose': (G, (-60, 40, 0), None), 'screws_motor': (G, (125, 0, 48), None)}
META = []; BIN = bytearray()
def put(a):
    while len(BIN) % 4: BIN.append(0)
    o = len(BIN); BIN.extend(a.tobytes()); return o
def pack(v, t):
    v = v.astype(float); u, inv = np.unique(np.round(v, 3), axis=0, return_inverse=True); t = inv.reshape(-1)[t]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    fn = np.cross(u[t[:, 1]]-u[t[:, 0]], u[t[:, 2]]-u[t[:, 0]]); ar = np.linalg.norm(fn, axis=1); k = ar > 1e-9; t, fn, ar = t[k], fn[k], ar[k]; nn = fn/ar[:, None]
    ang = np.stack([np.arccos(np.clip(np.einsum('ij,ij->i', *(lambda a, b: (a/np.maximum(np.linalg.norm(a, axis=1), 1e-9)[:, None], b/np.maximum(np.linalg.norm(b, axis=1), 1e-9)[:, None]))(u[t[:, (i+1) % 3]]-u[t[:, i]], u[t[:, (i+2) % 3]]-u[t[:, i]])), -1, 1)) for i in range(3)], 1)
    at = [[] for _ in u]
    for f, tri in enumerate(t):
        for c in range(3): at[tri[c]].append((f, c))
    N = np.zeros((len(t), 3, 3))
    for l in at:
        if not l: continue
        f = np.array([a for a, _ in l]); w = np.array([ang[a, b] for a, b in l]); q = nn[f]; ok = q@q.T > .80; m = (ok*w)@q; m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
        for (a, b), r in zip(l, m): N[a, b] = r
    lo, hi = u.min(0), u.max(0); ext = np.maximum(hi-lo, 1e-6); q = np.round((u[t.reshape(-1)]-lo)/ext*65535).astype(np.uint16); n8 = np.c_[np.round(N.reshape(-1, 3)*127), np.zeros(len(t)*3)].astype(np.int8)
    key = np.hstack([q.astype(np.int64), n8.astype(np.int64)]); _, first, idx = np.unique(key, axis=0, return_index=True, return_inverse=True); idx = idx.reshape(-1); assert len(first) < 65536
    e = {}
    for f, tri in enumerate(t):
        for c in range(3): a, b = int(tri[c]), int(tri[(c+1) % 3]); e.setdefault((min(a, b), max(a, b)), []).append((f, c))
    ed = [(idx[l[0][0]*3+l[0][1]], idx[l[0][0]*3+(l[0][1]+1) % 3]) for l in e.values() if len(l) != 2 or nn[l[0][0]]@nn[l[1][0]] < .80]
    ed = np.array(ed, np.uint16).reshape(-1); i16 = np.r_[idx.astype(np.uint16), ed]
    return dict(p=put(q[first]), n=put(n8[first]), i=put(i16), nv=len(first), ni=len(idx), ne=len(ed), lo=[round(float(x), 3) for x in lo], ext=[round(float(x), 3) for x in ext], c=[round(float(x), 1) for x in (lo+hi)/2])
for f in z.files:
    if not f.endswith('/v'): continue
    n = f.split('/')[1]
    if n.endswith('_L'): continue
    b = n.replace('_R', ''); col, ex, lab = C[b]; META.append(dict(name=b, pair=n.endswith('_R'), col=col, ex=ex, label=lab, spin=int(b in ('prop', 'nut')), **pack(z[f], z[f[:-1]+'t'])))
wingset = ['wing', 'servo', 'cover', 'elevon', 'horn', 'wire', 'fin', 'pins', 'rod']
hx = P.xle(P.ARM_Y)+P.HINGE*P.chord(P.ARM_Y); rodL = hx-(P.SERVO_X0+18); wireL = 211*np.hypot(1, P.SWEEP-P.HINGE*P.DC)
STEPS = [
 dict(title='Bolt the motor to the power core', add=['core', 'motor', 'screws_motor'], move={'motor': [70, 0, 0, 0, .5], 'screws_motor': [-60, 0, 0, .55, .5]}, cam=[125, 28, 330, [245, 0, 0]], need='power core, motor, 4 screws M3x10, 1 threaded insert M3',
  text=['Press the insert into the small round boss on the core with a soldering iron at about 200 °C.', 'Put the motor on the flat end face and fit the screws from the inside.', 'The screws reach 4 mm into the motor. Check that they do not touch the windings.']),
 dict(title='Solder the ESC to the motor', add=['esc'], move={'esc': [-80, 0, -10, 0, .8]}, cam=[140, 38, 360, [235, 0, 0]], need='ESC, capacitor, solder',
  text=['Lead the three motor wires through the gap under the end face.', 'Solder them to the ESC and add the capacitor at the power pads.', 'Test the spin direction now, without a prop.']),
 dict(title='Slide the core into the body', add=['shell'], ghost=['shell'], move={b: [-215, 0, 0, .1, 1] for b in ('core', 'motor', 'screws_motor', 'esc')}, cam=[140, 26, 560, [150, 0, 0]], dur=6, need='body, core with motor and ESC',
  text=['Push the core in from the front, motor first.', 'It stops by itself when the tapered tail grips it and the motor sticks out at the back.', 'Tape the ESC to the floor with thin foam tape.']),
 dict(title='Lock it with the carbon tubes', add=['spar_main', 'spar_rear', 'joiner'], ghost=['shell'], move={'spar_main': [0, 300, 0, 0, .55], 'spar_rear': [0, 300, 0, .3, .55], 'joiner': [0, 190, 0, .6, .5]}, cam=[150, 34, 680, [190, 30, 0]], dur=6, need='tube 8x6x330, tube 5x3x290, wing joiner with 2 inserts M3',
  text=['Press an insert into each end of the joiner, flush with the bottom.', 'Slide both tubes and the joiner through body and core. Centre them.', 'The motor is now locked to the carbon.']),
 dict(title='Fit the servos into the wings', add=['wing', 'servo', 'cover'], only=['wing', 'servo', 'cover'], right=1, move={'servo': [0, 0, -60, 0, .55], 'cover': [0, 0, -60, .6, .5]}, cam=[150, -32, 470, [205, 130, 0]], dur=6, need='2 wings, 2 servos, 2 covers, 4 screws M2x6',
  text=['Centre the servo electrically and fit the arm so it points straight up.', 'Thread the cable through the tunnel to the wing root.', 'Fix the servo with a little hot glue. Screw the cover on flush.']),
 dict(title='Glue on the fins', add=['fin', 'pins'], only=wingset, right=1, move={'pins': [0, 50, 0, 0, .5], 'fin': [0, 95, 0, .4, .6]}, cam=[120, 24, 480, [240, 210, 20]], need='2 fins, 4 carbon pins 3x17, thin CA glue',
  text=['Glue two pins into the wing tip.', 'Push the fin on and glue it. The fin points up and stands square to the wing.']),
 dict(title='Hang the elevons', add=['elevon', 'horn', 'wire'], only=wingset, right=1, move={'horn': [75, 0, -40, 0, .4], 'elevon': [75, 0, 0, .3, .45], 'wire': [60, 220, 0, .65, .6]}, cam=[52, 30, 520, [260, 175, 0]], dur=7, need=f'2 elevons, 2 horns, 2 spring steel wires 1.0 mm, {wireL+8:.0f} mm long',
  text=['Glue the horn into the elevon slot from below.', 'Push the elevon forward onto the four hinge tabs.', 'Slide the wire in through the hole in the fin. Bend the last 6 mm over and tape it down.', 'The elevon has to drop under its own weight.']),
 dict(title='Slide the wings on', add=['screw_wing'], move={**{b: [0, 190, 0, 0, .75] for b in wingset if b != 'rod'}, 'screw_wing': [0, 0, -60, .8, .4]}, cam=[158, -26, 1150, [210, 0, 0]], dur=6, need='2 countersunk screws M3x6',
  text=['Feed the servo cable through the body first.', 'Slide each wing over the tubes until it sits tight against the body.', 'Fasten one screw per wing from below. Hand tight is enough.']),
 dict(title='Connect the pushrods', add=['rod'], move={'rod': [0, 0, 55, 0, .8]}, cam=[125, 42, 420, [225, 100, 10]], need=f'2 steel rods 1.5 mm, {rodL:.0f} mm from hole to hole',
  text=['Bend the ends so they fit without any play.', 'With the servo centred, the elevon sits 1 mm above neutral.']),
 dict(title='Install the flight controller', add=['fc'], ghost=['shell'], move={'fc': [0, 0, 75, 0, .8]}, cam=[150, 48, 420, [150, 0, 0]], need='Wing Mini, receiver, soft foam tape',
  text=['Stick it to the floor in front of the tubes, arrow towards the nose.', 'Connect battery lead, ESC, servos and receiver as in the wiring plan.']),
 dict(title='Load the nose', add=['nose', 'camera', 'cam_clip', 'o4'], only=['nose', 'camera', 'cam_clip', 'o4'], ghost=['nose'], move={'camera': [75, 0, 0, 0, .5], 'cam_clip': [0, 45, 0, .45, .3], 'o4': [75, 0, 0, .65, .5]}, cam=[130, 24, 230, [30, 0, 0]], dur=6, need='nose with 2 inserts M3, O4 Lite, camera clip',
  text=['Push the camera in from behind until the lens sits in the front opening.', 'Lock it with the clip through the side slot. The cable runs through the notch.', 'Slide the video unit into its two rails.']),
 dict(title='Attach the nose', add=['screw_nose'], move={**{b: [-85, 0, 0, 0, .7] for b in ('nose', 'camera', 'cam_clip', 'o4')}, 'screw_nose': [0, 45, 0, .8, .35]}, cam=[150, 20, 430, [70, 0, 0]], need='2 button-head screws M3x6',
  text=['Lead the video cable back to the flight controller and connect it.', 'Push the nose into the body and fasten one screw per side.']),
 dict(title='Battery and canopy', add=['battery', 'canopy', 'screw_canopy'], move={'battery': [0, 0, 80, 0, .5], 'canopy': [-4, 0, 80, .5, .5], 'screw_canopy': [0, 0, 60, 1.0, .25]}, cam=[148, 30, 560, [130, 0, 0]], dur=6, need='6S battery, hook-and-loop strip, 1 countersunk screw M3x8',
  text=['Fix the battery with hook-and-loop strip on the floor.', 'Hook the canopy under the front ring, lower it and fasten the screw.', 'Balance the plane before you screw it shut.']),
 dict(title='Prop on last', add=['prop', 'nut'], move={'prop': [70, 0, 0, 0, .6], 'nut': [80, 0, 0, .5, .5]}, cam=[48, 22, 720, [210, 0, 10]], need='APC prop, ring for 5 mm shaft, lock nut M5',
  text=['Fit the prop only when everything else is set up and tested.', 'The lettering faces the nose.', 'From now on, treat the plane as live whenever a battery is connected.'])]
M, cg = A.balance(145, 88); M6, cg6 = A.balance(120, 84); W_ = M/1000*9.81; stall = np.sqrt(2*W_/(1.2*A.S*.85))*3.6; hi, lo = S.top('5x75E'), S.top('5x75E', k=1.15); calm = S.top('525x625E'); fl = F.run(t=1.26e-3, tip=.0100, verbose=False)[0]; flw = F.run(t=1.26e-3, tip=.0100, E=.7e9, verbose=False)[0]
r10 = lambda v: int(v//10*10); root = P.xle(P.Y_ROOT); m_ = lambda f: A.XNP-f*A.MAC-root
FACTS = [(f'{r10(lo[0])} to {r10(hi[0])} km/h', 'calculated top speed, APC 5x7.5E'), (f'{r10(calm[0])} km/h', 'calculated with the calmer 5.25x6.25E'), (f'{M:.0f} g', f'ready to fly with 850 mAh, {M6:.0f} g with 650'), (f'{stall:.0f} km/h', 'calculated stall speed'), (f'{r10(flw)} to {r10(fl)} km/h', 'calculated wing flutter speed'), ('540 mm', f'wing span, {A.S*100:.1f} dm² wing area'), (f'{100*(A.XNP-cg)/A.MAC:.0f} %', f'stability margin, {100*(A.XNP-cg6)/A.MAC:.0f} % with 650 mAh'), (f'{hi[4]:.0f} A', 'battery current at top speed')]
sl = json.load(open(R+'/analysis/slices.json')); PL = [('Slicer_1_LW-PLA_wings_tail', 1, 'Right wing', 'PLA Aero'), ('Slicer_1_LW-PLA_wings_tail', 2, 'Left wing', 'PLA Aero'), ('Slicer_1_LW-PLA_wings_tail', 3, '2 elevons, 2 fins', 'PLA Aero'), ('Slicer_2_PLA_body_core', 1, 'Body, canopy, nose', 'PLA Basic'), ('Slicer_2_PLA_body_core', 2, 'Power core, joiner, camera clip, 2 horns, 2 servo covers', 'PLA Basic')]
rows = ''.join(f'<tr><td><a href="../print/{p}.3mf">{p}.3mf</a></td><td>{n}</td><td>{d}</td><td>{f}</td><td class="q">{int(sl[p][n-1][0]//3600)} h {int(sl[p][n-1][0]%3600//60)} min</td><td class="q">{sl[p][n-1][1]:.0f} g</td></tr>' for p, n, d, f in PL)
rows += f'<tr><td><b>Total</b></td><td></td><td></td><td>{sum(x[1] for x in sl[PL[0][0]]):.0f} g PLA Aero, {sum(x[1] for x in sl[PL[3][0]]):.0f} g PLA Basic</td><td class="q"><b>{sum(x[0] for l in sl.values() for x in l)/3600:.0f} h</b></td><td></td></tr>'
BOM = [('1', 'Motor 2207, 1950 KV, 6S', '16x16 mm M3 mount, 5 mm shaft, 31 to 35 g. For example T-Motor Velox V2207 <b>V3</b> 1950 KV. The V2 is listed with a 4 mm shaft and does not fit the prop.'), ('2+', 'Propeller APC 5.25x6.25E', 'For setup and first flights. You need the ring for a 5 mm shaft.'), ('2+', 'Propeller APC 5x7.5E', 'The fast one. Buy spares.'), ('1', 'ESC, 80 A, 6S, single', 'At most 50 x 24 x 9 mm. For example Foxeer Reaper 80A (48 x 22 x 5.5 mm).'), ('1', 'Capacitor 1000 µF, 35 V', 'Low ESR.'), ('1', 'SpeedyBee F405 Wing Mini', '37 x 26 x 14 mm.'), ('1', 'DJI O4 Air Unit (Lite)', '30 x 30 x 6 mm unit, 13.4 x 12.4 x 16.5 mm camera.'), ('2', 'Servo KST X08 V6 or same size', '23.5 x 8 x 16.8 mm, metal gears, no play. Do not save money here.'), ('1', 'Receiver', 'Small serial type, for example ELRS nano.'), ('1+', 'Battery 6S, 650 to 860 mAh, 100 C or more', 'At most 66 x 46 x 31 mm, plug and cable not counted. Tattu R-Line V5 850 (60 x 30 x 45 mm, 145 g) fits and can slide 6 mm for balance. A 66 mm pack can only slide 2 mm.'), ('1', 'Carbon tube 8 x 6 mm, 330 mm long', 'Pultruded or wrapped. One piece.'), ('1', 'Carbon tube 5 x 3 mm, 290 mm long', 'One piece.'), ('4', 'Carbon rod 3 mm, 17 mm long', 'Pins for the fins.'), ('2', f'Spring steel wire 1.0 mm, {wireL+8:.0f} mm long', 'Elevon hinges.'), ('2', 'Steel wire 1.5 mm, about 90 mm long', f'Pushrods, {rodL:.0f} mm between the bends.'), ('5', 'Threaded insert M3 x 4 mm', 'For a 4.0 mm hole.'), ('4', 'Socket screw M3x10', 'Motor.'), ('2', 'Countersunk screw M3x6', 'Wings.'), ('1', 'Countersunk screw M3x8', 'Canopy.'), ('2', 'Button-head screw M3x6', 'Nose.'), ('4', 'Countersunk plastic screw M2x6', 'Servo covers.'), ('', 'Small stuff', 'XT60 plug, 14 AWG wire, thin CA glue, hot glue, foam tape, hook-and-loop strip.')]
fin_g = json.load(open(R+'/analysis/weights.json'))['printed']['fins (pair)'][0]/2
h = open(D+'/template.html').read()
for k, v in {'__FACTS__': ''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in FACTS), '__PLATES__': rows, '__BOM__': ''.join(f'<tr><td class="q">{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in BOM), '__AMPS__': f'{hi[4]:.0f}', '__RPM__': f'{round(hi[1], -3):,}', '__CG__': f'{m_(.11):.0f} to {m_(.08):.0f}', '__BURST__': f'{r10(.8*.85*3600/hi[4])}', '__STALL__': f'{stall:.0f}', '__CALM__': f'{r10(calm[0])}', '__CALMA__': f'{calm[4]:.0f}', '__FIN__': f'{fin_g:.0f}', '__META__': json.dumps(META, separators=(',', ':')), '__STEPS__': json.dumps(STEPS), '__BIN__': base64.b64encode(bytes(BIN)).decode()}.items():
    assert k in h, k; h = h.replace(k, v)
assert not re.search(r'__[A-Z]+__', h[:60000]); open(R+'/docs/index.html', 'w').write(h); json.dump(FACTS, open(R+'/build/facts.json', 'w')); print(f'docs/index.html {len(h)/1e6:.2f} MB, {sum(m["ni"] for m in META)//3} triangles'); print(FACTS); print('CG window', m_(.11), m_(.08), 'wire', wireL, 'rod', rodL)

# ---- README with the same data
tx = lambda s: re.sub(r'<[^>]+>', '', s)
plates = '\n'.join(f'| [{p}.3mf](print/{p}.3mf) | {n} | {d} | {f} | {int(sl[p][n-1][0]//3600)} h {int(sl[p][n-1][0]%3600//60)} min | {sl[p][n-1][1]:.0f} g |' for p, n, d, f in PL)
steps = '\n\n'.join(f'**{i+1}. {s["title"]}**\n\nYou need: {tx(s["need"])}\n\n'+'\n'.join('- '+tx(t) for t in s['text']) for i, s in enumerate(STEPS))
onshape = '## Onshape\n\n'+open(R+'/cad/onshape/README.txt').read().strip().replace('slicer.fs is', '[slicer.fs](cad/onshape/slicer.fs) is', 1) if os.path.exists(R+'/cad/onshape/README.txt') else ''
open(R+'/README.md', 'w').write(f"""# Slicer

A 540 mm printed FPV wing for 6S, made for the Bambu Lab A1. Two one-piece carbon tubes run through the wings, the body and the power core that carries the motor.

**Open [docs/index.html](docs/index.html) in a browser** for the rotatable model, the exploded view, the animated build and the full manual. It works offline.

| | |
|---|---|
""" + '\n'.join(f'| {b} | {a} |' for a, b in FACTS) + f"""

These are calculated values. Slicer has not been printed or flown yet. Work up to full throttle in steps.

## Safety

The 5x7.5E prop spins at about {round(hi[1], -3):,} rpm, above the 30,000 rpm that APC allows for thin-electric props of this size. It can burst and throw its blades sideways. Go to full throttle only in the air, with nobody level with the prop disc, and take the prop off for bench work. Start with the 5.25x6.25E. At full throttle the 5x7.5E also pulls about {hi[4]:.0f} A, more than the 45 A peak that motors of this size are listed with. Keep bursts under 10 seconds.

## Print

| Project | Plate | Parts | Filament | Time | Weight |
|---|---|---|---|---|---|
{plates}

All settings are in the projects. The `stl` folder holds the same parts for other slicers.

## Parts to buy

| Qty | Part | What to look for |
|---|---|---|
""" + '\n'.join(f'| {a} | {b} | {tx(c)} |' for a, b, c in BOM) + f"""

## Build

{steps}

Balance the wing {m_(.11):.0f} to {m_(.08):.0f} mm behind its leading edge, measured where the wing meets the body. A 650 mAh pack has to sit right at the front, against the nose. Wiring, control setup and first flights are in the manual.

## Change the design

All sizes are in [cad/params.py](cad/params.py). `scripts/rebuild.sh` builds the parts, checks collisions, writes the print projects, slices them and updates this page and the manual. It needs Blender and Bambu Studio on macOS.

{onshape}
""")
