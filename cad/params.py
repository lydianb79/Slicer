"""Slicer - single source of truth. All lengths in mm.
x runs aft from the nose tip, y to the right wing tip, z up. The wing plane is z = 0."""
import os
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
SPAR_Z, REAR_Z, JOIN_Z = 2.0, 1.3, 1.5                        # refined by cad/check_spars.py
FIT = 0.30                                                    # hole diameter allowance on tubes

# ---- elevon -----------------------------------------------------------------
HINGE    = 0.76             # hinge line, fraction of chord
EY0, EY1 = 76.0, Y_TIP-0.6  # elevon span, runs out to the fin
PIN_D    = 1.0              # steel hinge wire
TABS     = (84.0, 146.0, 206.0, 254.0)   # hinge tab stations

# ---- servo (KST X08 class, 23.5 x 8 x 16.8 mm) lying flat ahead of the main spar ----
SERVO    = (23.5, 16.8, 8.0)             # x, y, z
SERVO_X0, SERVO_Y0, ARM_Y = 173.0, 82.0, 102.8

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

def airfoil(n=60, tc=TC, xh=HINGE):
    """MH 45 scaled to tc, cosine spaced, TE -> upper -> LE -> lower -> TE.
    The lower side aft of the hinge is made straight so elevons print flat on the bed."""
    p = np.loadtxt(os.path.join(os.path.dirname(__file__), 'mh45.dat'), skiprows=1)
    i = p[:,0].argmin()
    up, lo = p[:i+1][::-1], p[i:]
    x = 0.5*(1-np.cos(np.linspace(0, np.pi, n)))
    zu, zl = np.interp(x, up[:,0], up[:,1]), np.interp(x, lo[:,0], lo[:,1])
    cam, th = (zu+zl)/2, (zu-zl)
    th *= tc/th.max()
    te = 0.0050                                   # finite trailing edge, printable
    th = th + te*np.clip((x-0.5)/0.5, 0, 1)
    zu, zl = cam+th/2, cam-th/2
    zh = np.interp(xh, x, zl)
    m = x > xh
    zl[m] = zh + (zl[-1]-zh)*(x[m]-xh)/(1-xh)
    return x, zu, zl
