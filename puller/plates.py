"""Print orientation, settings and plates of the Slicer Puller Plane. Used by tools/projects.py."""
import numpy as np, params as P
c = np.sqrt(.5); UP = [[0, 1, 0], [0, 0, 1], [1, 0, 0]]; NOSE_UP = [[0, 1, 0], [0, 0, -1], [-1, 0, 0]]
def make(box, elevon_rot, WING, CTRL, SKIN, HARD):
    k = np.arctan2(P.TAIL_H-.05-.4, P.ELEV_C); s, co = np.sin(k), np.cos(k)
    rot = {'wing_R': [[0, 0, 1], [1, 0, 0], [0, 1, 0]], 'wing_L': [[0, 0, -1], [1, 0, 0], [0, -1, 0]], 'elevon_R': elevon_rot('R'), 'elevon_L': elevon_rot('L'), 'tail': UP, 'elevator': [[co, 0, s], [0, 1, 0], [-s, 0, co]],
     'shell': NOSE_UP, 'canopy': NOSE_UP, 'keel': [[c, c, 0], [-c, c, 0], [0, 0, 1]], 'joiner': np.eye(3), 'cover_R': [[0, 0, 1], [1, 0, 0], [0, 1, 0]], 'cover_L': [[0, 0, -1], [1, 0, 0], [0, -1, 0]],
     'gauge': P.gauge_axes(np.array((P.ESERVO_X0+P.SERVO_SHAFT, P.ESERVO_Y1+1.1, P.ROD_Z)), np.array((P.X_HINGE, 5.0, P.Z_TAIL-11))),
     'horn_R': [[0, 0, 1], [1, 0, 0], [0, 1, 0]], 'horn_L': [[0, 0, -1], [1, 0, 0], [0, -1, 0]], 'horn_E': [[0, 0, 1], [1, 0, 0], [0, 1, 0]]}
    zones = {'wing': [('joiner and spar root', box(P.SPAR_X-12, P.REAR_X+10, P.Y_ROOT, 54, -12, 14), {'sparse_infill_density': '35%'}),
                      ('servo bay', box(P.SERVO_X0-10, P.SERVO_X0+30, 36, 90, -12, 14), {'sparse_infill_density': '25%'})],
             'tail': [('joint to the body', box(P.X_JOINT-6, 296, -30, 30, -20, 24), {'wall_loops': '3'}), ('root of the tail surfaces', box(378, P.X_HINGE+3, -26, 26, -12, 28), {'sparse_infill_density': '20%'})]}
    solid = dict(HARD, sparse_infill_density='100%', sparse_infill_pattern='zig-zag')
    sets = {'wing': WING, 'elevon': CTRL, 'elevator': CTRL, 'tail': dict(CTRL, wall_loops=2, sparse_infill_density='5%', brim_width=6, seam_position='aligned'), 'shell': SKIN, 'canopy': SKIN, 'keel': dict(HARD, brim_type='outer_only', brim_width=4), 'joiner': solid, 'horn': solid, 'gauge': dict(SKIN, sparse_infill_density='15%'), 'cover': dict(HARD, brim_type='outer_only', brim_width=6)}
    plates = {'light': [('Right wing', [('wing_R', 128, 128)]), ('Left wing', [('wing_L', 128, 128)]), ('Tail', [('tail', 128, 128)]), ('Ailerons and elevator', [('elevon_R', 70, 128), ('elevon_L', 120, 128), ('elevator', 170, 128)])],
              'solid': [('Body, canopy, rod gauge', [('shell', 80, 128), ('canopy', 175, 128), ('gauge', 128, 45)]), ('Chassis and small parts', [('keel', 128, 128), ('joiner', 60, 60), ('horn_R', 90, 40), ('horn_L', 110, 40), ('horn_E', 135, 40), ('cover_R', 200, 175), ('cover_L', 165, 215)])]}
    return rot, zones, sets, plates
