"""Writes the Bambu Studio projects (A1, 0.4 nozzle) with every setting baked in, plus STLs in print orientation.
Needs: build/assembly.npz (cad/build.py), numpy, an installed Bambu Studio for its official presets.
  python make_projects.py            -> print/*.3mf and stl/*.stl
  python make_projects.py --single D -> one single-part project per part in D (for weighing by slicing)"""
import json, os, sys, uuid, zipfile
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(D, '..'); sys.path.insert(0, R+'/cad'); import params as P
PROF = '/Applications/BambuStudio.app/Contents/Resources/profiles/BBL'
def flat(kind, name):
    d = json.load(open(f'{PROF}/{kind}/{name}.json')); o = flat(kind, d['inherits']) if d.get('inherits') else {}
    for i in d.get('include') or []: o.update({k: v for k, v in flat(kind, i).items() if k not in ('name', 'type', 'from', 'instantiation', 'setting_id')})
    o.update(d); return o
MACHINE, PROCESS = 'Bambu Lab A1 0.4 nozzle', '0.20mm Standard @BBL A1'
z = np.load(R+'/build/assembly.npz'); G = {k.split('/')[1]: (z[k].astype(float), z[k[:-1]+'t']) for k in z.files if k.startswith('printed') and k.endswith('/v')}

# ---- print orientation: rows are bed X, Y, Z in aircraft axes. Wing trailing edges point to the back so the seam hides there
def elevon_rot(s):
    v = G['elevon_'+s][0]; m = v[:, 0] > P.xle(np.abs(v[:, 1]))+.80*P.chord(v[:, 1]); a = v[m]; c = np.c_[a[:, 0], a[:, 1], np.ones(len(a))]
    lo = a[:, 2] < c@np.linalg.lstsq(c, a[:, 2], rcond=None)[0]; k = np.linalg.lstsq(c[lo], a[lo, 2], rcond=None)[0]
    n = np.array([-k[0], -k[1], 1]); n /= np.linalg.norm(n); h = np.array([P.SWEEP-P.HINGE*P.DC, 1 if s == 'R' else -1, 0.]); h -= n*(h@n); h /= np.linalg.norm(h); h *= np.sign(h[1]); u = np.cross(h, n); return np.array([u, h, n])   # hinge line parallel to bed Y
UP_X = [[0, 1, 0], [0, 0, 1], [1, 0, 0]]
ROT = {'wing_R': [[0, 0, 1], [1, 0, 0], [0, 1, 0]], 'wing_L': [[0, 0, -1], [1, 0, 0], [0, -1, 0]], 'elevon_R': elevon_rot('R'), 'elevon_L': elevon_rot('L'),
 'fin_R': [[0, -1, 0], [1, 0, 0], [0, 0, 1]], 'fin_L': [[0, -1, 0], [1, 0, 0], [0, 0, 1]], 'shell': UP_X, 'canopy': UP_X, 'nose': UP_X, 'core': [[1, 0, 0], [0, -1, 0], [0, 0, -1]],
 'joiner': np.eye(3), 'cam_clip': UP_X, 'cover_R': [[0, 0, 1], [1, 0, 0], [0, 1, 0]], 'cover_L': [[0, 0, -1], [1, 0, 0], [0, -1, 0]], 'horn_R': [[0, 0, 1], [1, 0, 0], [0, 1, 0]], 'horn_L': [[0, 0, 1], [1, 0, 0], [0, 1, 0]]}
def box(x0, x1, y0, y1, z0, z1):
    v = np.array([(x, y, w) for w in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], float)
    return v, np.array([(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)])
# ---- denser zones inside the light parts (aircraft axes, right side)
ZONES = {'wing': [('joiner and spar root', box(P.SPAR_X-12, P.REAR_X+10, P.Y_ROOT, 54, -12, 14), {'sparse_infill_density': '35%'}),
                  ('servo bay', box(P.SERVO_X0-10, P.SERVO_X0+30, 76, 121, -12, 14), {'sparse_infill_density': '25%'}),
                  ('fin pins', box(P.xle(270)-2, P.xle(270)+64, 252, P.Y_TIP, -12, 14), {'sparse_infill_density': '35%'})]}
WING = dict(wall_loops=3, sparse_infill_density='4%', sparse_infill_pattern='gyroid', top_shell_layers=3, bottom_shell_layers=2, brim_type='outer_only', brim_width=8, seam_position='back')
CTRL = dict(wall_loops=3, sparse_infill_density='15%', sparse_infill_pattern='gyroid', top_shell_layers=4, bottom_shell_layers=4, brim_type='outer_only', brim_width=5, seam_position='back')
SKIN = dict(wall_loops=2, sparse_infill_density='10%', sparse_infill_pattern='gyroid', top_shell_layers=4, bottom_shell_layers=3, brim_type='outer_only', brim_width=6, seam_position='aligned')
HARD = dict(wall_loops=6, sparse_infill_density='45%', sparse_infill_pattern='gyroid', top_shell_layers=6, bottom_shell_layers=6, brim_type='no_brim', brim_width=0, seam_position='aligned')
SET = {'wing': WING, 'elevon': CTRL, 'fin': dict(CTRL, wall_loops=2, sparse_infill_density='8%', brim_width=8), 'shell': SKIN, 'canopy': SKIN, 'nose': SKIN, 'core': HARD, 'joiner': dict(HARD, sparse_infill_density='100%', sparse_infill_pattern='zig-zag'),
 'cam_clip': HARD, 'horn': dict(HARD, sparse_infill_density='100%', sparse_infill_pattern='zig-zag'), 'cover': dict(HARD, brim_type='outer_only', brim_width=6)}
COMMON = dict(layer_height='0.2', initial_layer_print_height='0.2', wall_generator='arachne', enable_support='0', reduce_crossing_wall='1', curr_bed_type='Textured PEI Plate', detect_thin_wall='0', only_one_wall_top='0', precise_outer_wall='1')
PROJECTS = {
 'Slicer_1_LW-PLA_wings_tail': dict(filament='Bambu PLA Aero @BBL A1', color='#F2F4F7',
   process=dict(outer_wall_speed=['80'], inner_wall_speed=['120'], sparse_infill_speed=['120'], internal_solid_infill_speed=['100'], top_surface_speed=['80'], gap_infill_speed=['60'], default_acceleration=['3000'], outer_wall_acceleration=['1500'], inner_wall_acceleration=['2500'], travel_acceleration=['5000']),
   plates=[('Right wing', [('wing_R', 128, 128)]), ('Left wing', [('wing_L', 128, 128)]), ('Elevons and fins', [('elevon_R', 55, 128), ('elevon_L', 110, 128), ('fin_R', 165, 128), ('fin_L', 205, 128)])]),
 'Slicer_2_PLA_body_core': dict(filament='Bambu PLA Basic @BBL A1', color='#2B3038',
   process=dict(outer_wall_speed=['120'], inner_wall_speed=['180'], sparse_infill_speed=['180'], default_acceleration=['4000'], outer_wall_acceleration=['2500'], inner_wall_acceleration=['4000']),
   plates=[('Body, canopy, nose', [('shell', 75, 90), ('canopy', 175, 90), ('nose', 128, 180)]),
           ('Power core and small parts', [('core', 75, 90), ('joiner', 150, 100), ('cam_clip', 180, 60), ('horn_R', 185, 90), ('horn_L', 205, 90), ('cover_R', 75, 170), ('cover_L', 150, 190)])])}
def oriented(n, s=None):
    M = np.array(ROT[n], float); v = G[n][0]@M.T; o = np.r_[(v[:, :2].min(0)+v[:, :2].max(0))/2, v[:, 2].min()]
    if s is None: return v-o, G[n][1]
    q, t = s
    if n.endswith('_L'): q = q*[1, -1, 1]; t = t[:, ::-1]
    return q@M.T-o, t
esc = lambda s: s.replace('&', '&amp;').replace('"', '&quot;')
def write(path, fil, color, proc, plates):
    pr = flat('process', PROCESS); fl = flat('filament', fil); mc = flat('machine', MACHINE); base = dict(pr); pr.update(COMMON); pr.update(proc)
    cfg = {}; skip = ('name', 'type', 'from', 'inherits', 'instantiation', 'setting_id', 'include', 'description', 'compatible_printers', 'compatible_printers_condition', 'compatible_prints', 'filament_id', 'model_id', 'upward_compatible_machine')
    for d in (mc, fl, pr): cfg.update({k: v for k, v in d.items() if k not in skip})
    diff = sorted(k for k in {**COMMON, **proc} if k != 'curr_bed_type' and str(base.get(k)) != str(pr[k]))
    cfg.update({'version': '02.09.02.65', 'name': 'project_settings', 'from': 'project', 'print_settings_id': PROCESS, 'filament_settings_id': [fil], 'printer_settings_id': MACHINE, 'filament_ids': [fl['filament_id']],
      'filament_colour': [color], 'inherits_group': ['', '', ''], 'different_settings_to_system': [';'.join(diff), '', '']})
    n = len(plates); cols = int(np.ceil(np.sqrt(n))); objs = []; items = []; ms = []; pl = []; files = {}; rel = []; oid = 0; pid = 0
    for i, (pname, parts) in enumerate(plates):
        ox, oy = (i % cols)*256*1.2, -(i//cols)*256*1.2; inst = []
        for (name, cx, cy) in parts:
            oid += 1; top = 1000+oid; kind = name.split('_')[0] if name != 'cam_clip' else name; pieces = [(name, oriented(name), None)]+[(a, oriented(name, s), c) for a, s, c in ZONES.get(kind, [])]
            comp = ''; pm = ''; body = ''
            for (pn, (v, t), c) in pieces:
                pid += 1
                body += f'  <object id="{pid}" p:UUID="{uuid.uuid4()}" type="model">\n   <mesh>\n    <vertices>\n'+''.join('     <vertex x="%.5f" y="%.5f" z="%.5f"/>\n' % tuple(q) for q in v)+'    </vertices>\n    <triangles>\n'+''.join('     <triangle v1="%d" v2="%d" v3="%d"/>\n' % tuple(q) for q in t)+'    </triangles>\n   </mesh>\n  </object>\n'
                comp += f'    <component p:path="/3D/Objects/object_{oid}.model" objectid="{pid}" p:UUID="{uuid.uuid4()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
                pm += f'    <part id="{pid}" subtype="{"normal_part" if c is None else "modifier_part"}">\n      <metadata key="name" value="{esc(pn)}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'+''.join(f'      <metadata key="{k}" value="{q}"/>\n' for k, q in (c or {}).items())+f'      <mesh_stat face_count="{len(t)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n'
            hd = '<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
            files[f'3D/Objects/object_{oid}.model'] = hd+' <resources>\n'+body+' </resources>\n <build/>\n</model>\n'; rel.append(oid)
            objs.append(f'  <object id="{top}" p:UUID="{uuid.uuid4()}" type="model">\n   <components>\n{comp}   </components>\n  </object>\n')
            items.append(f'  <item objectid="{top}" p:UUID="{uuid.uuid4()}" transform="1 0 0 0 1 0 0 0 1 {cx+ox:.4f} {cy+oy:.4f} 0" printable="1"/>\n')
            ms.append(f'  <object id="{top}">\n    <metadata key="name" value="{name}"/>\n    <metadata key="extruder" value="1"/>\n'+''.join(f'    <metadata key="{k}" value="{q}"/>\n' for k, q in SET[kind].items())+pm+'  </object>\n'); inst.append(top)
        pl.append(f'  <plate>\n    <metadata key="plater_id" value="{i+1}"/>\n    <metadata key="plater_name" value="{esc(pname)}"/>\n    <metadata key="locked" value="false"/>\n'+''.join(f'    <model_instance>\n      <metadata key="object_id" value="{t}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{100+t}"/>\n    </model_instance>\n' for t in inst)+'  </plate>\n')
    main = hd.replace(' <metadata name="BambuStudio:3mfVersion">', ' <metadata name="Application">BambuStudio-02.09.02.65</metadata>\n <metadata name="BambuStudio:3mfVersion">')+f' <metadata name="Title">{os.path.basename(path)[:-4]}</metadata>\n <resources>\n'+''.join(objs)+f' </resources>\n <build p:UUID="{uuid.uuid4()}">\n'+''.join(items)+' </build>\n</model>\n'
    R_ = 'http://schemas.openxmlformats.org/package/2006/relationships'; T3 = 'http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel'
    files.update({'[Content_Types].xml': '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n</Types>',
      '_rels/.rels': f'<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="{R_}">\n <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="{T3}"/>\n</Relationships>',
      '3D/_rels/3dmodel.model.rels': f'<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="{R_}">\n'+''.join(f' <Relationship Target="/3D/Objects/object_{i}.model" Id="rel-{i}" Type="{T3}"/>\n' for i in rel)+'</Relationships>',
      '3D/3dmodel.model': main, 'Metadata/project_settings.config': json.dumps(cfg, indent=4), 'Metadata/model_settings.config': '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'+''.join(ms)+''.join(pl)+'  <assemble>\n  </assemble>\n</config>\n'})
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for k, v in files.items(): zf.writestr(k, v)
if __name__ == '__main__':
    if '--single' in sys.argv:
        out = sys.argv[sys.argv.index('--single')+1]; os.makedirs(out, exist_ok=True)
        for p in PROJECTS.values():
            for _, parts in p['plates']:
                for n, _, _ in parts:
                    if not n.endswith('_L'): write(f'{out}/{n}.3mf', p['filament'], p['color'], p['process'], [(n, [(n, 128, 128)])])
    else:
        os.makedirs(R+'/print', exist_ok=True); os.makedirs(R+'/stl', exist_ok=True)
        for k, p in PROJECTS.items(): write(f'{R}/print/{k}.3mf', p['filament'], p['color'], p['process'], p['plates']); print('wrote', k)
        for n in G:
            v, t = oriented(n); a, b, c = (v[t[:, i]] for i in range(3)); nn = np.cross(b-a, c-a); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]
            d = np.zeros(len(t), dtype=[('f', '<f4', (12,)), ('a', '<u2')]); d['f'] = np.hstack([nn, a, b, c]); open(f'{R}/stl/Slicer_{n}.stl', 'wb').write(b'Slicer'.ljust(80)+np.uint32(len(t)).tobytes()+d.tobytes())
            print(f'{n:9s} on the bed: {np.ptp(v[:,0]):6.1f} x {np.ptp(v[:,1]):6.1f} x {np.ptp(v[:,2]):6.1f} mm')
