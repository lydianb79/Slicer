"""Builds PLANE/docs/index.html (one self-contained page with the CAD model, animated build steps and figures from the analysis) and PLANE/README.md.
Texts, steps and parts list come from the plane's manual.py.   PLANE=wing python tools/docs.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from where import *
import json, base64, re
import numpy as np
from urllib.parse import quote
import params as P, aero as A, performance as S, flutter as F, projects as J, manual as U, bom
z = np.load(DIR+'/build/assembly.npz'); C, STEPS, BOM = U.C, U.STEPS, U.BOM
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
    b = n[:-2] if n.endswith('_R') else n; col, ex, lab = C[b]; META.append(dict(name=b, pair=n.endswith('_R'), col=col, ex=ex, label=lab, spin=int(b in ('prop', 'nut')), tool=int(b in P.TOOLS), **pack(z[f], z[f[:-1]+'t'])))
miss = {m['name'] for m in META} ^ {b for t in STEPS for b in t['add']}; assert not miss, f'in the model or in the steps, not in both: {miss}'
(m8, x8), (m6, x6) = U.BATTERY; M, cg = A.balance(m8, x8); M6, cg6 = A.balance(m6, x6); W_ = M/1000*9.81; stall = np.sqrt(2*W_/(1.2*A.S*.85))*3.6; hi, lo = S.top('5x75E'), S.top('5x75E', k=1.15); calm = S.top('525x625E')
fl, flw = (F.run(t=1.26e-3, tip=P.TIP_MASS, E=e, verbose=False)[0] for e in (1e9, .7e9)); r10 = lambda v: int(v//10*10); root = P.xle(P.Y_ROOT); m_ = lambda f: A.XNP-f*A.MAC-root
FACTS = [(f'{r10(lo[0])} to {r10(hi[0])} km/h', 'calculated top speed, APC 5x7.5E'), (f'{r10(calm[0])} km/h', 'calculated with the calmer 5.25x6.25E'), (f'{M:.0f} g', f'ready to fly with 850 mAh, {M6:.0f} g with 650'), (f'{stall:.0f} km/h', 'calculated stall speed'), (f'{r10(flw)} to {r10(fl)} km/h', 'calculated wing flutter speed'), (U.SPAN, f'wing span, {A.S*100:.1f} dm² wing area'), (f'{100*(A.XNP-cg)/A.MAC:.0f} %', f'stability margin, {100*(A.XNP-cg6)/A.MAC:.0f} % with 650 mAh'), (f'{hi[4]:.0f} A', 'battery current at top speed')]
# ---- plates: names and part lists straight from the projects, time and weight from slicing them
sl = json.load(open(DIR+'/slices.json')); PL = []; assert sorted(sl) == sorted(J.PROJECTS), 'slices.json belongs to other projects, run tools/slices.py'
def names(parts):
    o = {}
    for n, *_ in parts: k = n if n in U.NAMES else n[:-2] if n[-2:] in ('_R', '_L') else n; o[k] = o.get(k, 0)+1
    t = ', '.join(U.NAMES[k] if isinstance(U.NAMES[k], str) else (f'{c} {U.NAMES[k][1]}' if c > 1 else U.NAMES[k][0]) for k, c in o.items()); return t[0].upper()+t[1:]
for key, (p, v) in zip(J._pl, J.PROJECTS.items()):
    for i, (_, parts) in enumerate(v['plates']): PL.append((p, i+1, names(parts), J.LABEL[key], *sl[p][i]))
hm = lambda t: f'{int(t//3600)} h {int(t%3600//60):02d} min'; tot = lambda p: sum(x[1] for x in sl[p]); hours = sum(x[0] for l in sl.values() for x in l)/3600
rows = ''.join(f'<tr><td><a href="../print/{quote(p)}.3mf">{p}</a></td><td>{n}</td><td>{d}</td><td class="q">{hm(t)}</td><td class="q">{g:.0f} g</td></tr>' for p, n, d, f, t, g in PL)
rows += f'<tr><td><b>Total</b></td><td></td><td>{", ".join(f"{tot(p):.0f} g {J.LABEL[k]}" for k, p in zip(J._pl, J.PROJECTS))}</td><td class="q"><b>{hours:.0f} h</b></td><td></td></tr>'
key, share, sample = U.SAMPLE; grams = json.load(open(DIR+'/weights.json'))['printed'][key][0]/share
VAL = {'__AMPS__': f'{hi[4]:.0f}', '__RPM__': f'{round(hi[1], -3):,}', '__CG__': f'{m_(.11):.0f} to {m_(.08):.0f}', '__BURST__': f'{r10(.8*.85*3600/hi[4])}', '__STALL__': f'{stall:.0f}', '__CALM__': f'{r10(calm[0])}', '__CALMA__': f'{calm[4]:.0f}', '__SAMPLEG__': f'{grams:.0f}'}
def fill(s):
    for k, v in VAL.items(): s = s.replace(k, v)
    return s
li = lambda l: ''.join(f'<li>{x}</li>' for x in l)
h = open(TOOLS+'/template.html').read()
for k, v in {'__NAME__': U.NAME, '__LEAD__': U.LEAD, '__WHAT__': U.WHAT, '__HOLDS__': U.HOLDS, '__SETTINGS__': U.SETTINGS, '__SAMPLE__': sample, '__SERVOS__': U.SERVOS[0], '__SERVOSUB__': U.SERVOS[1], '__OTHER__': U.OTHER[0], '__OTHERDIR__': U.OTHER[1], '__PLANEDIR__': PLANE,
 '__WIRING__': li(U.WIRING), '__WARN__': bom.WARN, '__CHECK__': li(f'<b>{a}.</b> {b}' for a, b in U.CHECK), '__HOME__': json.dumps(U.HOME), '__XRAY__': json.dumps(U.XRAY), '__FACTS__': ''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in FACTS), '__PLATES__': rows,
 '__BOM__': ''.join(f'<tr><td class="q">{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in BOM), **VAL, '__META__': json.dumps(META, separators=(',', ':')), '__STEPS__': json.dumps(STEPS), '__BIN__': base64.b64encode(bytes(BIN)).decode()}.items():
    assert k in h, k; h = h.replace(k, v)
assert not re.search(r'__[A-Z0-9]+__', h[:60000]); os.makedirs(DIR+'/docs', exist_ok=True); open(DIR+'/docs/index.html', 'w').write(h); json.dump(FACTS, open(DIR+'/build/facts.json', 'w')); print(f'{PLANE}/docs/index.html {len(h)/1e6:.2f} MB, {sum(m["ni"] for m in META)//3} triangles'); print(FACTS); print('CG window', m_(.11), m_(.08), 'CG', cg-root, cg6-root)

# ---- README with the same data
tx = lambda s: re.sub(r'<(?!a |/a)[^>]+>', '', fill(s)); tx = (lambda f: lambda s: re.sub(r'<a href="([^"]+)">(.*?)</a>', r'[\2](\1)', f(s)))(tx); cap = lambda t: t[0].upper()+t[1:]
plates = '\n'.join(f'| [{p}](print/{quote(p)}.3mf) | {n} | {d} | {hm(t)} | {g:.0f} g |' for p, n, d, f, t, g in PL)
steps = '\n\n'.join(f'**{i+1}. {s["title"]}**\n\nYou need: {tx(s["need"])}\n\n'+'\n'.join('- '+tx(t) for t in s['text']) for i, s in enumerate(STEPS))
f = DIR+'/onshape/README.txt'; onshape = '\n## Onshape\n\n'+re.sub(r'\b(\w+\.fs) is', r'[\1](onshape/\1) is', open(f).read().strip(), count=1)+'\n' if os.path.exists(f) else ''
open(DIR+'/README.md', 'w').write(f"""# {U.NAME}

{U.README}

**Open [docs/index.html](docs/index.html) in a browser** for the rotatable model, the exploded view, the animated build and the full manual. It works offline.

| | |
|---|---|
""" + '\n'.join(f'| {cap(b)} | {a} |' for a, b in FACTS) + f"""

These are calculated values. The {U.NAME} has not been printed or flown yet. Work up to full throttle in steps.

## Safety

{tx(bom.WARN)}

## Print

One project per material, named after the material. All settings are inside. The `stl` folder holds the same parts for other slicers.

| Project | Plate | Parts | Time | Weight |
|---|---|---|---|---|
{plates}

## Parts to buy

| Qty | Part | What to look for |
|---|---|---|
""" + '\n'.join(f'| {a} | {b} | {tx(c)} |' for a, b, c in BOM) + f"""

## Build

{steps}

## Wiring

""" + '\n'.join('- '+tx(x) for x in U.WIRING) + """

## Set up and fly

""" + '\n'.join(f'{i+1}. **{a}.** {tx(b)}' for i, (a, b) in enumerate(U.CHECK)) + f"""

## Change the design

All sizes are in [params.py](params.py). `tools/rebuild.sh {PLANE}` builds the parts, checks collisions, writes the print projects, slices them and updates this page and the manual. It needs Blender and Bambu Studio on macOS.
{onshape}""")
