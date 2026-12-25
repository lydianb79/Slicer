"""Slicer Wing - single source of truth. All lengths in mm.
x runs aft from the nose tip, y to the right wing tip, z up. The wing plane is z = 0."""
import numpy as np

# ---- wing planform (straight taper, no twist) -------------------------------
C0, DC   = 176.0, 0.30      # chord(y) = C0 - DC*|y|
SWEEP    = 0.50             # leading edge moves aft SWEEP mm per mm of span
Y_ROOT   = 26.0             # half body width = wing root face
Y_TIP    = 270.0            # wing panel end (panel is 244 mm tall on the A1)
X0       = 98.0             # wing leading edge at the centreline
TC       = 0.088            # airfoil thickness ratio
chord = lambda y: C0 - DC*np.abs(y)
xle   = lambda y: X0 + SWEEP*np.abs(y)

# ---- carbon -----------------------------------------------------------------
# main spar, rear spar and joiner all cross the body in one piece at the same height
SPAR_X, SPAR_D, SPAR_ID, SPAR_L = X0+108.0, 8.0, 6.0, 330.0
REAR_X, REAR_D, REAR_ID, REAR_L = X0+131.0, 5.0, 3.0, 290.0
JOIN_X, JOIN_W, JOIN_T, JOIN_L  = X0+120.2, 11.0, 4.0, 98.0   # printed, takes one M3 wing screw per side
JOIN_SCREW_Y = 39.0
SPAR_Z, REAR_Z, JOIN_Z = 2.0, 1.3, 1.5                        # refined by tools/check_spars.py
FIT = 0.30                                                    # hole diameter allowance on tubes

# ---- elevon -----------------------------------------------------------------
HINGE    = 0.76             # hinge line, fraction of chord
EY0, EY1 = 76.0, Y_TIP-0.9  # elevon span, runs out to the fin
PIN_D    = 1.0              # steel hinge wire
TABS     = (84.0, 146.0, 206.0, 254.0)   # hinge tab stations
END_SLOPE = 0.0             # outer elevon end: 0 = runs out to the fin, 1 = 45 degree cut
TIP_MASS = 0.0115           # kg on each wing tip: fin, pins, rod, glue (for tools/flutter.py)
TIP_ROUND = 0.0             # rounded wing tip over this many mm
WING_PINS = (.22, .50)      # fin pins in the wing tip, fractions of the tip chord
TOOLS    = ()               # printed helpers that do not fly

# ---- servo: KST X08 V6.0 or X08 Plus (from the KST drawings), lying flat ahead of the main spar, shaft towards the tip ----
# mounting ears: 29.5 mm overall, 1 mm thick, 5.25 mm below the shaft side of the case. The motor sticks out up to 10.3 mm on the cable side
SERVO    = (23.5, 16.8, 8.0)             # x, y, z
SERVO_X0, SERVO_Y0, ARM_Y = 171.5, 83.5, 102.8
SERVO_SHAFT, SERVO_EAR, SERVO_MOTOR = 23.5-6.14, 3.0, 10.3   # shaft from the front case end, ear length per side, motor length
EAR_Y = SERVO_Y0+16.8-6.25                                   # inner face of the ears
TUNNEL = (6.0, 15.0)                                         # cable tunnel to the body, behind SERVO_X0

# ---- fin: carbon rod standing upright in the fin root, carries the bending load across the print layers ----
FIN_Y = Y_TIP+3.1            # fin centre plane
FIN_T, FIN_ROD_X, FIN_ROD_Z0, FIN_ROD_L = 0.06, X0+SWEEP*Y_TIP+42.5, -4.4, 40.0

# ---- body -------------------------------------------------------------------
BODY_W, BODY_H, BODY_R = 52.0, 36.8, 8.5
WALL, FLOOR = 0.9, 1.3
X_NOSE, X_SPIGOT = 44.0, 52.0    # nose / shell joint, end of the nose spigot
X_LID0, X_LID1 = 54.0, 172.0     # canopy opening, then a 45 degree arrow tail
Z_LID    = 8.0
X_TAPER  = 206.0                 # boat tail starts
X_FIRE   = 273.0                 # motor mounting face = end of the shell
TAIL_W, TAIL_H = 34.0, 33.0
PROP_X   = X_FIRE+25.0

# ---- bought parts: mass g, x, y, z of the centre, size (x,y,z) ------------------
PARTS = {
 'camera':  (3.1,    9.1, 0, 0, (16.5,13.44,12.36)),
 'o4':      (6.0,   36.4, 0,-9, (30,30,6)),
 'battery': (145.0, 86, 0,-1.6, (60,45,30)),
 'fc':      (19.0, 148, 0,-9, (37,26,14)),
 'esc':     (14.0, 214, 0,-12,(48,22,6)),
 'motor':   (34.0, X_FIRE+11, 0, 0, (20,28,28)),
 'prop':    (5.0,  PROP_X, 0, 0, (8,127,12)),
}

import airfoil as _a
airfoil = lambda n=60, tc=TC, xh=HINGE: _a.make(n, tc, xh)
