"""Reads the settings back out of the finished Bambu projects and out of the sliced G-code.  PLANE=wing python tools/check_projects.py SLICE_DIR
1. the project file holds the intended printer, plate, filament and process  2. Bambu Studio kept every object and zone setting when it loaded the file
3. the G-code really contains them: temperatures, flow, wall count, infill, brim, no supports, inside the bed"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from where import *
import json, re, zipfile, xml.etree.ElementTree as ET, projects as M
D = sys.argv[1]; bad = []
def want(c, t):
    if not c: bad.append(t); print('  FAIL', t)
one = lambda v: v[0] if isinstance(v, list) else v
num = lambda s: float(str(s).rstrip('%'))
def same(a, b):
    try: return abs(num(one(a))-num(one(b))) < 1e-6
    except ValueError: return str(one(a)) == str(one(b))
def objects(z):                                             # name -> settings of the object and of its zones
    r = ET.fromstring(z.read('Metadata/model_settings.config')); md = lambda e: {m.get('key'): m.get('value') for m in e.findall('metadata') if m.get('key')}
    return {md(o)['name']: (md(o), {md(p)['name']: md(p) for p in o.findall('part') if p.get('subtype') == 'modifier_part'}) for o in r.findall('object')}
def gcode(z, n):
    f = {}; feat = None; x = y = 0.; hi = [0, 0, 0]; lo = [999, 999]; cfg = {}; rel = True; ex = []
    for l in z.open(f'Metadata/plate_{n}.gcode'):
        if l[:1] == b';':
            l = l.decode(errors='ignore'); m = re.match(r'; ([a-z_0-9]+) = (.*)', l)
            if m: cfg[m[1]] = m[2].strip()
            elif l.startswith('; FEATURE: '): feat = l[11:].strip()
            continue
        if l[:2] in (b'G1', b'G0', b'G2', b'G3'):
            q = dict((c[:1], c[1:]) for c in l.split(b';')[0].split()[1:] if len(c) > 1)
            try: nx, ny, e, zz = float(q.get(b'X', x)), float(q.get(b'Y', y)), float(q.get(b'E', 0)), q.get(b'Z')
            except ValueError: continue
            if e > 0 and feat and feat != 'Custom' and (nx != x or ny != y): f[feat] = f.get(feat, 0)+((nx-x)**2+(ny-y)**2)**.5; hi = [max(hi[0], nx), max(hi[1], ny), hi[2]]; lo = [min(lo[0], nx), min(lo[1], ny)]
            if zz and feat != 'Custom': hi[2] = max(hi[2], float(zz)) if e > 0 or feat else hi[2]
            x, y = nx, ny
    return cfg, f, lo, hi
MATS = {'light': ('Bambu PLA Aero @BBL A1', 'PLA-AERO'), 'solid': ('Bambu PLA Basic @BBL A1', 'PLA')}
for (key, plates_), (name, p) in zip(M._pl.items(), M.PROJECTS.items()):
    print(name); z = zipfile.ZipFile(f'{DIR}/print/{name}.3mf'); c = json.loads(z.read('Metadata/project_settings.config')); fil = M.flat('filament', p['filament'])
    for k, v in {'printer_settings_id': M.MACHINE, 'print_settings_id': M.PROCESS, 'filament_settings_id': MATS[key][0], 'nozzle_diameter': '0.4', 'printer_model': 'Bambu Lab A1', 'spiral_mode': '0', **M.COMMON, **p['process']}.items(): want(k in c and same(c[k], v), f'{k} is {c.get(k)}, wanted {v}')
    want(len(c['filament_settings_id']) == 1, 'more than one filament')
    changed = [k for k in ('nozzle_temperature', 'nozzle_temperature_initial_layer', 'textured_plate_temp', 'filament_flow_ratio', 'filament_max_volumetric_speed', 'fan_max_speed', 'fan_min_speed') if not same(c[k], fil[k])]; want(not changed, f'differs from the Bambu preset: {changed}')
    s = zipfile.ZipFile(f'{D}/{name}/{name}.gcode.3mf'); A, B = objects(z), objects(s); n = 0
    for o in [q[0] for _, l in plates_ for q in l]:
        kind = o if o in M.SET else o.split('_')[0]
        for src, lab in ((A, 'project'), (B, 'after loading in Bambu Studio')):
            for k, v in M.SET[kind].items(): n += 1; want(same(src[o][0].get(k, 'missing'), v), f'{o} {k} {lab}: {src[o][0].get(k)}, wanted {v}')
            for zn, _, st in M.ZONES.get(kind, []):
                for k, v in st.items(): n += 1; want(zn in src[o][1] and same(src[o][1][zn].get(k, 'missing'), v), f'{o} zone "{zn}" {k} {lab}')
    print(f'  {n} object and zone settings read back')
    for i, (pn, parts) in enumerate(plates_):
        g, f, lo, hi = gcode(s, i+1); w = f.get('Inner wall', 0)/max(f.get('Outer wall', 0)+f.get('Overhang wall', 0), 1)
        want(same(g['filament_settings_id'].strip('"'), MATS[key][0]) and same(g['filament_flow_ratio'], fil['filament_flow_ratio']) and same(g['nozzle_temperature'], fil['nozzle_temperature']), f'{pn}: filament values in the G-code'); want(not any('upport' in k for k in f), f'{pn}: supports'); want(f.get('Brim', 0) > 0, f'{pn}: brim')
        want(g['curr_bed_type'] == 'Textured PEI Plate' and g['printer_model'] == 'Bambu Lab A1', f'{pn}: printer or plate'); want(min(lo) > 0 and max(hi) < 256, f'{pn}: outside the bed {lo} {hi}')
        print(f'  plate {i+1} {pn:26s} {g["nozzle_temperature"]:>3s} C nozzle, {g["textured_plate_temp"]} C bed, flow {g["filament_flow_ratio"]}, layer {g["layer_height"]}, inner/outer wall {w:.2f}, infill {f.get("Sparse infill", 0)/1000:.0f} m, brim {f.get("Brim", 0)/1000:.1f} m, x {lo[0]:.0f}-{hi[0]:.0f} y {lo[1]:.0f}-{hi[1]:.0f} height {hi[2]:.0f}')
print('OK  ' if not bad else f'FAIL {len(bad)}', PLANE, 'print projects'); sys.exit(1 if bad else 0)
