"""Print orientation, settings and plates of the Slicer Wing. Used by tools/projects.py."""
import numpy as np, params as P
UP_X = [[0, 1, 0], [0, 0, 1], [1, 0, 0]]
def make(box, elevon_rot, WING, CTRL, SKIN, HARD):
    rot = {'wing_R': [[0, 0, 1], [1, 0, 0], [0, 1, 0]], 'wing_L': [[0, 0, -1], [1, 0, 0], [0, -1, 0]], 'elevon_R': elevon_rot('R'), 'elevon_L': elevon_rot('L'),
     'fin_R': [[0, -1, 0], [1, 0, 0], [0, 0, 1]], 'fin_L': [[0, -1, 0], [1, 0, 0], [0, 0, 1]], 'shell': UP_X, 'canopy': UP_X, 'nose': UP_X, 'core': [[1, 0, 0], [0, -1, 0], [0, 0, -1]],
     'joiner': np.eye(3), 'cam_clip': UP_X, 'cover_R': [[0, 0, 1], [1, 0, 0], [0, 1, 0]], 'cover_L': [[0, 0, -1], [1, 0, 0], [0, -1, 0]], 'horn_R': [[0, 0, 1], [1, 0, 0], [0, 1, 0]], 'horn_L': [[0, 0, -1], [1, 0, 0], [0, -1, 0]]}
    # denser zones inside the light parts (aircraft axes, right side)
    zones = {'wing': [('joiner and spar root', box(P.SPAR_X-12, P.REAR_X+10, P.Y_ROOT, 54, -12, 14), {'sparse_infill_density': '35%'}),
                      ('servo bay', box(P.SERVO_X0-10, P.SERVO_X0+30, 68, 121, -12, 14), {'sparse_infill_density': '25%'}),
                      ('fin pins', box(P.xle(270)-2, P.xle(270)+64, 252, P.Y_TIP+2.2, -12, 14), {'sparse_infill_density': '35%'})]}
    sets = {'wing': WING, 'elevon': CTRL, 'fin': dict(CTRL, wall_loops=2, sparse_infill_density='8%', brim_width=8), 'shell': SKIN, 'canopy': SKIN, 'nose': SKIN, 'core': HARD, 'joiner': dict(HARD, sparse_infill_density='100%', sparse_infill_pattern='zig-zag'),
     'cam_clip': HARD, 'horn': dict(HARD, sparse_infill_density='100%', sparse_infill_pattern='zig-zag'), 'cover': dict(HARD, brim_type='outer_only', brim_width=6)}
    plates = {'light': [('Right wing', [('wing_R', 128, 128)]), ('Left wing', [('wing_L', 128, 128)]), ('Elevons and fins', [('elevon_R', 55, 128), ('elevon_L', 110, 128), ('fin_R', 165, 128), ('fin_L', 205, 128)])],
              'solid': [('Body, canopy, nose', [('shell', 75, 90), ('canopy', 175, 90), ('nose', 128, 180)]),
                        ('Power core and small parts', [('core', 75, 90), ('joiner', 150, 100), ('cam_clip', 180, 60), ('horn_R', 185, 90), ('horn_L', 205, 90), ('cover_R', 75, 170), ('cover_L', 150, 190)])]}
    return rot, zones, sets, plates
