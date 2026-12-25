"""Slicer Puller Plane - single source of truth. All lengths in mm.
x runs aft, the motor bolts to the front face at X_FIRE and points towards smaller x. y to the right wing tip, z up. The wing plane is z = 0."""
import numpy as np

# ---- wing planform (straight taper, light sweep: puts the lift behind the battery) ----------------
C0, DC   = 150.0, 0.18      # chord(y) = C0 - DC*|y|
SWEEP    = 0.45             # leading edge moves aft SWEEP mm per mm of span
Y_ROOT, Y_TIP = 26.0, 270.0
SPAR_X   = 181.0
X0       = SPAR_X-88.0      # both tubes run square to the body, at 53 % of the root chord
TC       = 0.10
chord = lambda y: C0 - DC*np.abs(y)
xle   = lambda y: X0 + SWEEP*np.abs(y)

# ---- carbon: same tubes and joiner as the Slicer Wing, main tube 30 mm shorter ------------------------------
SPAR_D, SPAR_ID, SPAR_L = 8.0, 6.0, 300.0
REAR_X, REAR_D, REAR_ID, REAR_L = SPAR_X+23.0, 5.0, 3.0, 290.0
JOIN_X, JOIN_W, JOIN_T, JOIN_L  = SPAR_X+12.2, 11.0, 4.0, 98.0
JOIN_SCREW_Y = 39.0
SPAR_Z, REAR_Z, JOIN_Z = 2.0, 1.2, 1.4
FIT = 0.30

# ---- aileron ---------------------------------------------------------------------
HINGE    = 0.76
EY0, EY1 = 50.0, 205.0      # aileron span at the hinge line
PIN_D    = 1.0
TABS     = (54.0, 104.0, 146.0, 188.0)
END_SLOPE = 1.0             # outer end cut at 45 degrees, so the fixed wing tip prints without support
TIP_MASS = 0.0           # kg on each wing tip (for tools/flutter.py)
TIP_ROUND = 9.0
WING_PINS = ()

# ---- aileron servos, same bay as the Slicer Wing -----------------------------------
SERVO    = (23.5, 16.8, 8.0)
SERVO_X0, SERVO_Y0, ARM_Y = SPAR_X-34.5, 52.0, 71.3
SERVO_SHAFT, SERVO_EAR, SERVO_MOTOR = 23.5-6.14, 3.0, 10.3
EAR_Y = SERVO_Y0+16.8-6.25
TUNNEL = (14.5, 23.5)

# ---- body ---------------------------------------------------------------------------
X_FIRE   = 40.0                  # motor mounting face
X_FULL, X_JOINT, X_CONE, X_END = 104.0, 250.0, 258.0, 436.0   # full section, body / tail joint, tail cone starts, tail cone ends
BODY_W, Z_BOT, Z_TOP, BODY_R = 52.0, -17.6, 21.0, 8.5
NOSE_W, NOSE_BOT, NOSE_TOP, NOSE_R = 35.0, -17.6, 17.0, 13.0
END_W, END_BOT, END_TOP, END_R = 13.0, -3.0, 9.0, 5.5
WALL, FLOOR = 0.9, 1.3
Z_LID, X_LID = 8.0, 86.0         # canopy edge height, tip of its front arrow
CAM_Z    = 24.4

# ---- chassis ("keel") -------------------------------------------------------------------
KEEL_Z   = Z_BOT+2.75            # underside, prints flat on the bed; has to pass through the collar of the tail
KEEL_T   = 2.0
X_KEEL   = 291.0                 # rear end

# ---- tail: one print, leading edges at 45 degrees so it stands without support ------------
Z_TAIL, X_HINGE = 3.0, 440.0
TAIL_X0, TAIL_Y0, TAIL_SPAN = 337.0, 12.0, 220.0        # leading edge passes (TAIL_X0, TAIL_Y0) at 45 degrees
TAIL_H, TAIL_B = 1.6, 0.0175                             # half thickness at the hinge, extra half thickness per mm of chord
ELEV_C   = 22.0
ELEV_TABS = (22.0, 60.0, 96.0)
FIN_X0, FIN_Z0, FIN_TOP = 321.0, 12.0, 110.0
# elevator servo stands on the chassis, arm points down, rod runs inside the tail cone
ESERVO_X0, ESERVO_Y1, ESERVO_Z = 254.0, 6.5, 2.6          # front case end, shaft side of the case, shaft height
ROD_Z    = ESERVO_Z-10.6
TOOLS    = ('gauge',)                                       # printed helpers that do not fly
def gauge_axes(a, c):                                      # rows: along the elevator rod, across, up (towards -y)
    import numpy as np; d = (c-a)/np.linalg.norm(c-a); return [d, [0, 0, 1], np.cross(d, [0, 0, 1])]

# ---- bought parts: mass g, x, y, z of the centre, size (x,y,z) ------------------------------
_k = KEEL_Z+KEEL_T
PARTS = {
 'camera':  (3.1,   74.9, 0, CAM_Z, (16.5,13.44,12.36)),
 'o4':      (6.0,   75.0, 0, 1.0, (30,30,6)),
 'esc':     (14.0,  74.0, 0, _k+3.1, (48,22,6)),
 'battery': (145.0, 139.0, 0, _k+1.0+15, (60,45,30)),
 'fc':      (19.0,  226.5, 0, _k+7.1, (37,26,14)),
 'motor':   (34.0,  X_FIRE-11, 0, 0, (20,28,28)),
 'prop':    (5.0,   X_FIRE-25, 0, 0, (8,127,12)),
}
import airfoil as _a
airfoil = lambda n=60, tc=TC, xh=HINGE: _a.make(n, tc, xh)
