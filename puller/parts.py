"""Every Slicer Puller Plane part in aircraft coordinates. Right-hand parts are modelled, left-hand ones are mirrored."""
import numpy as np, params as P
from kit import *
from panel import *

# ------------------------------------------------------------------ body
def body(x):                                                 # half width, bottom, top, corner radius
    m = np.array((P.BODY_W/2, P.Z_BOT, P.Z_TOP, P.BODY_R)); s = lambda t: 1-np.cos(np.pi/2*min(max(t, 0), 1))
    if x < P.X_FULL: return m+(np.array((P.NOSE_W/2, P.NOSE_BOT, P.NOSE_TOP, P.NOSE_R))-m)*s((P.X_FULL-x)/(P.X_FULL-P.X_FIRE))
    if x > P.X_CONE: return m+(np.array((P.END_W/2, P.END_BOT, P.END_TOP, P.END_R))-m)*s((x-P.X_CONE)/(P.X_END-P.X_CONE))
    return m
def sec(x, side=0., top=0., floor=0., at=None):
    w, b, t, r = body(x); b += floor; t -= top; return [(x if at is None else at, y, z) for y, z in rrect(w-side, (t-b)/2, r-side, (t+b)/2)]
def hull(x0, x1, side=0., top=0., floor=0.):
    xs = sorted({x0, x1, *[x for x in np.r_[np.linspace(P.X_FIRE, P.X_FULL, 25), np.linspace(P.X_CONE, P.X_END, 37)] if x0 < x < x1]}); return loft([sec(x, side, top, floor) for x in xs])
def ramp(x0, a0, x1, a1): return loft([sec(x0, *(a0 if np.ndim(a0) else (a0,)*3)), sec(x1, *(a1 if np.ndim(a1) else (a1,)*3))])
PX, PE = 65.4, 206.0                                         # cockpit: camera in front, fairs out over the canopy
def pod(inset=0., x0=PX):
    L = []
    for x in np.r_[x0, [v for v in np.r_[PX+1, PX+2.2, 72, 78, np.linspace(84, PE, 26)] if v > x0+.01]]:
        k = max(0, PX+2.2-x)/2.2; c = 1. if x < 84 else (1+np.cos(np.pi*(x-84)/(PE-84)))/2
        w, t = 3.5+4.8*c-.8*k*k-inset, 19.3+12.4*c-.8*k*k-inset; L.append([(x, y, z) for y, z in rrect(w, (t-12)/2, min(5.5, w-.05)-inset*.5, (t+12)/2)])
    return loft(L)
SL = 1.43                                                    # canopy front arrow, 55 degrees from the print direction
def lid_zone(g=0.):
    x = P.X_LID+g*1.22; a = prism([(x, 0), (x+30/SL, 30), (400, 30), (400, -30), (x+30/SL, -30)], 'z', P.Z_LID+g, 60); q = 90.6+g*1.4
    for s in (1, -1): a = cut(a, prism([(90, 7), (108.9+g, 7), (108.9+g, 8+g), (103.4+g, 13.5+g), (90, 13.5+g)], 'y', min(s*24, s*40), max(s*24, s*40)))      # side walls close at 45 degrees
    r = 77.0+g*1.3; return join(a, prism([(q, 21.6+g), (q-25, 46.6+g), (400, 46.6+g), (400, 21.6+g)], 'y', -9, 9), prism([(r, 0), (r+9.6, 12), (400, 12), (400, -12), (r+9.6, -12)], 'z', 28.4+g, 60))
def through(X, Z, w, h=None, L=60.):
    return rod((X, -L, Z), (X, L, Z), w/2) if h is None else box(X-w/2, X+w/2, -L, L, Z-h/2, Z+h/2)
def skin(): return cut(join(hull(P.X_FIRE, P.X_JOINT), pod()), hull(P.X_FIRE-1, P.X_JOINT+1, P.WALL, P.WALL, P.FLOOR), pod(1.0, 86.))
def shell():
    J = P.X_JOINT; o = skin(); t = box(PX+.3, 90, -8.1, 8.1, 16.9, 20.6)                                   # camera trough, open to the back
    t = cut(t, prism([(87.4, 21), (83, 16.6), (83, 0), (120, 0), (120, 21)], 'y', -20, 20)); t = cut(t, prism([(84.5, -8.2), (76, 0), (84.5, 8.2), (120, 8.2), (120, -8.2)], 'z', 0, 18.05))
    o = join(o, common(t, join(hull(P.X_FIRE, 110), pod())))
    for sy in (1, -1): o = join(o, prism([(P.X_LID+24/SL, sy*25.5), (P.X_LID+28/SL, sy*23.7), (J-6, sy*23.7), (J-6, sy*25.5)], 'z', 5.4, P.Z_LID))    # rails under the canopy edge
    o = cut(o, lid_zone(), box(PX+1.2, 92, -6.85, 6.85, P.CAM_Z-6.35, P.CAM_Z+6.3), rod((PX-1, 0, P.CAM_Z), (PX+1.4, 0, P.CAM_Z), 6.8, 6.0))
    o = cut(o, through(P.SPAR_X, P.SPAR_Z, P.SPAR_D+F), through(P.REAR_X, P.REAR_Z, P.REAR_D+F), through(P.JOIN_X, P.JOIN_Z, P.JOIN_W+F, P.JOIN_T+F), box(P.SERVO_X0+P.TUNNEL[0]-.5, P.SERVO_X0+P.TUNNEL[1]+.5, -40, 40, -1.6, 3.6))
    return o
SCREW_X = 102.1                                              # canopy screw into the post of the chassis
def canopy():
    J = P.X_JOINT; o = common(skin(), lid_zone(.25), box(0, J-.25, -40, 40, 0, 60)); z = P.Z_LID
    for sy in (1, -1):                                       # skirts behind the wing tubes
        a, b = P.REAR_X+11, J-7; web = prism([(a, sy*25.3), (a+3.2, sy*22.1), (b-3.2, sy*22.1), (b, sy*25.3)], 'z', z+.25, z+1.6)
        o = join(o, web, prism([(a+3.2, z+1.6), (a+3.2, z+.25), (a+7.3, 4.2), (b-7.3, 4.2), (b-3.2, z+.25), (b-3.2, z+1.6)], 'y', min(sy*22.1, sy*23.4), max(sy*22.1, sy*23.4)))
    hook = join(box(J-7.2, J-.25, -9, 9, 16.4, 18.3), prism([(J-7.1, 16.4), (J-7.1, 21.5), (J-12.3, 21.5), (J-8.9, 18.2)], 'y', -9, 9))              # slides under the collar of the tail
    rib = prism([(83.6, 23.5), (83.6, 40), (100, 40)], 'y', -5, 5); boss = join(rod((SCREW_X, 0, 19), (SCREW_X, 0, 40), 4.0), prism([(SCREW_X, 19), (SCREW_X, 40), (SCREW_X+25, 40), (SCREW_X+4, 19)], 'y', -2.6, 2.6))
    o = join(o, common(join(hook, rib, boss), join(hull(60, J-.25, .1, .1, 0), pod(.1)), lid_zone(.25)))
    o = cut(o, box(60, 83.5, -6.95, 6.95, P.CAM_Z-7, P.CAM_Z+6.35))
    x, zt = SCREW_X, 28.7; return cut(o, rod((x, 0, 10), (x, 0, 40), 1.7), rod((x, 0, zt-1.7), (x, 0, zt+.05), 1.6, 3.3), rod((x, 0, zt), (x, 0, 40), 3.3))

# ------------------------------------------------------------------ chassis: carries motor, ESC, video unit, battery, flight controller and elevator servo
def keel():
    z0, zt, xf = P.KEEL_Z, P.KEEL_Z+P.KEEL_T, P.X_FIRE; J = P.X_JOINT
    ch = lambda x, b, w: [(x, -b, z0), (x, b, z0), (x, w, z0+w-b), (x, w, 40), (x, -w, 40), (x, -w, z0+w-b)]
    env = join(loft([ch(xf, 8.6, 30), ch(P.X_FULL, 20.6, 30)]), loft([ch(P.X_FULL-.01, 20.6, 24.8), ch(J-7, 20.6, 24.8)]), loft([ch(J-7.01, 18.2, 23.3), ch(P.X_KEEL, 18.2, 23.3)]))
    env = common(env, hull(xf, P.X_KEEL, 1.2, 1.4, 1.2)); b2 = lambda x0, x1, y0, y1, a, b: join(box(x0, x1, y0, y1, a, b), box(x0, x1, -y1, -y0, a, b))
    o = box(xf, P.X_KEEL, -30, 30, z0, zt)
    for x0, x1, w in ((54, 94, 9), (109, 138, 14), (139, 170, 14), (180, 202, 12), (212, 242, 13)):                          # weight-saving windows
        c = min(w, (x1-x0)/2-1); o = cut(o, prism([(x0, -w+c), (x0+c, -w), (x1-c, -w), (x1, -w+c), (x1, w-c), (x1-c, w), (x0+c, w), (x0, w-c)], 'z', -30, 0))
    o = join(o, box(xf, xf+6, -30, 30, z0, 15.6))                                                                            # motor mount
    o = join(o, b2(xf+5, 98.5, 15.3, 17.2, z0, 5.6))                                                                          # side walls with ledges for the video unit
    for s in (1, -1):
        m = lambda *q: [(s*y, z) for y, z in q]
        o = join(o, prism(m((13.2, -2.2), (15.6, -2.2), (15.6, -5.6), (13.2, -3.2)), 'x', xf+5, 98.5), prism(m((15.4, 4.3), (15.4, 5.6), (14.8, 4.95)), 'x', 66, 82))
        o = join(o, prism(m((8, z0), (17.2, z0), (17.2, 5.6), (15.4, 5.6)), 'x', xf+5, xf+7), prism([(xf+5.9, s*10), (xf+5.9, s*17.2), (xf+13.2, s*17.2)], 'z', z0, 5.6))
    o = join(o, b2(99.3, 101.5, 13.2, 24.8, z0, 0), b2(100, 176, 23.5, 24.8, z0, 0))                                             # battery stop and side lips
    for s in (1, -1): o = join(o, prism([(s*17.8, z0), (s*20.6, z0), (s*25, z0+4.4), (s*25, z0+7.2)], 'x', 100, 176), prism([(s*15.4, z0), (s*18.2, z0), (s*23.4, z0+5.2), (s*23.4, z0+8)], 'x', P.REAR_X+8, P.X_KEEL))      # sloped feet of lips and rails
    o = join(o, box(SCREW_X-2.8, SCREW_X+2.8, -5, 5, z0, 18.8), rod((SCREW_X, 0, 11.4), (SCREW_X, 0, 13.4), 1.8, 3.8), rod((SCREW_X, 0, 13.4), (SCREW_X, 0, 18.8), 3.8))
    o = join(o, b2(99.3, 104.9, 0, 14, z0, zt+1.5))
    o = join(o, b2(174.6, P.REAR_X+9, 20.2, 23.4, z0, 8.0), b2(174.6, 176.6, 9, 24.8, z0, -5))                                  # cheeks for the carbon tubes
    o = join(o, b2(P.REAR_X+8, P.X_KEEL, 21.0, 23.3, z0, 3.9), b2(P.X_KEEL-10, P.X_KEEL, 17.0, 23.3, z0, 9.0))                  # side rails, posts for the tail screws
    sx, y1, sz = P.ESERVO_X0, P.ESERVO_Y1, P.ESERVO_Z; ye = y1-6.25
    o = join(o, box(sx-6.5, sx+30, ye-3, ye, z0, sz+4.4), box(P.X_KEEL-4, P.X_KEEL-1.8, -22, 22, z0, -10.4), box(sx-6.5, sx-4.3, -22, 22, z0, -4))      # servo wall and cross ribs
    o = common(o, env); o = cut(o, box(sx-.15, sx+23.65, ye-6, ye+3, sz-4.15, 40))
    for x in (sx-1.5, sx+25): o = cut(o, rod((x, ye-9, sz), (x, ye+9, sz), .8, n=20))                                           # ear screws, 26.5 mm apart
    o = cut(o, through(P.SPAR_X, P.SPAR_Z, P.SPAR_D+.2), through(P.REAR_X, P.REAR_Z, P.REAR_D+.2), through(P.JOIN_X, P.JOIN_Z, P.JOIN_W+.25, P.JOIN_T+.25))
    o = cut(o, rod((SCREW_X, 0, 12.4), (SCREW_X, 0, 20), 2.0))
    for z in (-6.5, 4.0): o = cut(o, rod((P.X_KEEL-5, -30, z), (P.X_KEEL-5, -17.6, z), 2.0), rod((P.X_KEEL-5, 17.6, z), (P.X_KEEL-5, 30, z), 2.0))
    for a in (45, 135, 225, 315): y, z = 8*np.cos(np.radians(a)), 8*np.sin(np.radians(a)); o = cut(o, rod((xf-1, y, z), (xf+8, y, z), 1.65), rod((xf+6, y, z), (xf+20, y, z), 3.1))
    o = cut(o, rod((xf-1, 0, 0), (xf+8, 0, 0), 4.0), prism([(-6.4, -20), (6.4, -20), (6.4, -13.4), (0, -7.2), (-6.4, -13.4)], 'x', xf-1, xf+9))    # shaft end, motor wires
    for y in (11.6, -11.6): o = cut(o, rod((xf-1, y, 9.3), (xf+8, y, 9.3), 2.6))                                                 # cooling air
    for x in (222, 236): o = cut(o, prism([(x-6, -4.5), (x, -10.5), (x+6, -4.5), (x, 1.5)], 'y', -30, 30))
    return cut(o, prism([(P.SERVO_X0+P.TUNNEL[0]-1, -2), (P.SERVO_X0+P.TUNNEL[1]+1, -2), (P.SERVO_X0+P.TUNNEL[1]+1, 1), (P.SERVO_X0+P.TUNNEL[0]-1, 1)], 'y', -30, 30))
def joiner():
    L, w, t = P.JOIN_L/2, P.JOIN_W/2, P.JOIN_T/2; X, Z = P.JOIN_X, P.JOIN_Z
    o = prism([(X-w+1.5, -L), (X+w-1.5, -L), (X+w, -L+2), (X+w, L-2), (X+w-1.5, L), (X-w+1.5, L), (X-w, L-2), (X-w, -L+2)], 'z', Z-t, Z+t)
    for s in (1, -1): o = cut(o, rod((X, s*P.JOIN_SCREW_Y, -9), (X, s*P.JOIN_SCREW_Y, 9), 2.0))
    return o

# ------------------------------------------------------------------ tail
XI = .5*(1-np.cos(np.linspace(0, np.pi, 30))); NAC = (.2969*np.sqrt(XI)-.126*XI-.3516*XI**2+.2843*XI**3-.1015*XI**4)/.1; NAC = np.maximum(NAC-NAC[-1]*XI, 0); NAC /= NAC.max()
def strip(x0, x1, h, b):                                     # half thickness of a surface: round nose, bulge, thickness h at the rear
    d = XI*(x1-x0); r = np.minimum(d/min(9., x1-x0), 1); return x0+d, h*np.sqrt(1-(1-r)**2)+b*NAC
def stab():
    L = []; S = P.TAIL_SPAN/2
    for y in (0, 15, 30, 45, 60, 75, 88, 98, S-2.5, S-1, S):
        xl = P.TAIL_X0+y-P.TAIL_Y0; k = 1. if y < S-2 else (.82 if y < S else .55); x, t = strip(xl, P.X_HINGE+4, P.TAIL_H*k, max(0, P.TAIL_B*(P.X_HINGE-xl-7))); L.append([(a, y, P.Z_TAIL+q) for a, q in zip(x, t)]+[(a, y, P.Z_TAIL-q) for a, q in zip(x[::-1][:-1], t[::-1][:-1])])
    return loft(L)
def finp():
    L = []
    for z in (6, 25, 45, 65, 85, 100, P.FIN_TOP-3, P.FIN_TOP-1, P.FIN_TOP):
        xl = P.FIN_X0+z-P.FIN_Z0; k = 1. if z < P.FIN_TOP-2 else (.8 if z < P.FIN_TOP else .5); x, t = strip(xl, P.X_END, .5*k, .027*(P.X_END-xl)*k); L.append([(a, q, z) for a, q in zip(x, t)]+[(a, -q, z) for a, q in zip(x[::-1][:-1], t[::-1][:-1])])
    return loft(L)
HZT = P.Z_TAIL
def tail():
    J, XH, r = P.X_JOINT, P.X_HINGE, P.TAIL_H; s = common(stab(), box(200, XH-.25*r, -200, 200, -50, 50)); o = join(hull(J+.45, P.X_END), ramp(J, .45, J+.451, 0.), s, mirror(s), finp())
    void = common(hull(J-9, P.X_END+2, P.WALL, P.WALL, P.WALL), prism([(J+1.05, -40), (J+1.05, 40), (367, 40), (367, 16), (383.6, -.6), (460, -.6), (460, -40)], 'y', -40, 40))
    o = cut(o, void, ramp(J-.5, (2.4, 2.4, 2.6), J+1.051, .9), rod((XH, -200, HZT), (XH, 200, HZT), r+.45))
    o = join(o, cut(hull(J-5.5, J+.5, 1.05, 1.05, 1.45), hull(J-6, J+1, 2.4, 2.4, 2.6)))                                     # collar that slides into body and canopy
    o = cut(o, ramp(J-.5, (2.4, 2.4, 2.6), J+1.051, .9))
    for y in P.ELEV_TABS:
        for c in (y, -y): o = join(o, box(XH-4, XH, c-4, c+4, HZT-r, HZT+r), rod((XH, c-4, HZT), (XH, c+4, HZT), r))          # hinge knuckles
    for s in (1, -1):                                        # pads for the four tail screws
        q = [(277.5, 25.4), (279.6, 23.4), (293, 23.4), (295, 25.4)]; o = join(o, common(prism([(a, s*b) for a, b in q], 'z', -10.5, 8.5), hull(270, 300, .3, .3, .3)))
        for z in (-6.5, 4.0): o = cut(o, rod((P.X_KEEL-5, s*18, z), (P.X_KEEL-5, s*40, z), 1.7))
    o = cut(o, rod((XH, -200, HZT), (XH, 200, HZT), (P.PIN_D+.25)/2, n=24))
    return cut(o, prism([(370, 3.5), (377, -1.5), (450, -1.5), (450, 8.5), (377, 8.5)], 'z', -40, -.6))                                  # belly slot: elevator rod and air outlet
EH_Y = 3.0                                                   # elevator horn blade
def elevator():
    XH, r, c, S = P.X_HINGE, P.TAIL_H-.05, P.ELEV_C, P.TAIL_SPAN/2-.4; a = np.linspace(-np.pi/2, -3*np.pi/2, 17)
    pts = [(XH, HZT-r), (XH+c, HZT-.4), (XH+c, HZT+.4), (XH, HZT+r)]+[(XH+r*np.cos(t), HZT+r*np.sin(t)) for t in a[::-1][1:-1]]
    o = common(prism(pts, 'y', -S, S), prism([(XH-5, -S), (XH+c-9, -S), (XH+c, -S+9), (XH+c, S-9), (XH+c-9, S), (XH-5, S)], 'z', -20, 20))
    for y in P.ELEV_TABS:
        for q in (y, -y): o = cut(o, rod((XH, q-4.8, HZT), (XH, q+4.8, HZT), r+.5))
    return cut(o, rod((XH, -200, HZT), (XH, 200, HZT), (P.PIN_D+.3)/2, n=24), box(XH+4.4, XH+15.2, EH_Y-1.1, EH_Y+1.1, -9, 19))
def horn_e():                                                # blade goes through the elevator, the foot is glued to its underside
    XH, Z = P.X_HINGE, HZT; a = np.radians(np.linspace(160, 380, 16)); u = lambda x: Z-P.TAIL_H+(x-XH)*(P.TAIL_H-.4)/P.ELEV_C
    pts = [(XH+3.4*np.cos(t), Z-11+3.4*np.sin(t)) for t in a]+[(XH+15, u(XH+15)-1.4), (XH+15, Z+.8), (XH+4.6, Z+1.3), (XH+4.6, u(XH+4.6)-1.6)]
    o = join(prism(pts, 'y', EH_Y-1, EH_Y+1), prism([(XH+4.6, u(XH+4.6)-.05), (XH+4.6, u(XH+4.6)-1.6), (XH+17, u(XH+17)-1.4), (XH+17, u(XH+17)-.05)], 'y', EH_Y-1, EH_Y+9))
    return cut(o, rod((XH, EH_Y-5, Z-11), (XH, EH_Y+5, Z-11), .85, n=24))
def rod_ends(): return np.array((P.ESERVO_X0+P.SERVO_SHAFT, P.ESERVO_Y1+1.1, P.ROD_Z)), np.array((P.X_HINGE, EH_Y+2.0, HZT-11))        # hole centres of the elevator rod
def gauge():                                                 # not part of the plane: holds the elevator rod at the right length and both bends upright while the glue sets. Local axes: along the rod, across, up
    a, c = rod_ends(); L = np.linalg.norm(c-a); M = np.array(P.gauge_axes(a, c)); k = HX(P.ARM_Y)-(P.SERVO_X0+P.SERVO_SHAFT)
    o = join(box(-7, L+7, -5.5, 5.5, -5.0, -1.5), box(L-5, L+7, -5.5, 5.5, -2, 6.5), *[box(s, s+12, q, q+2, -2, .9) for s in (24, L-40) for q in (1.65, -3.65)])
    o = cut(o, box(L-6, L+.85, -.85, .85, -1.5, 8), *[box(s, s+10, -8, 8, -3.0, 4) for s in (9.5, L-23.5)])                       # slot for the bend that points up; the floor is cut away under both tube ends, so glue cannot catch
    for s in (0, k): o = cut(o, rod((s, 0, -6), (s, 0, 0), .85, n=24), rod((s, 0, -2.6), (s, 0, -1.49), .85, 1.7, 24))              # holes for the bend that points down; k = length of the aileron rods
    return o[0]@M+a, o[1]
PRINTED = {'shell': shell, 'canopy': canopy, 'keel': keel, 'joiner': joiner, 'tail': tail, 'elevator': elevator, 'horn_E': horn_e, 'wing_R': wing, 'elevon_R': elevon, 'cover_R': cover, 'horn_R': horn, 'gauge': gauge}

# ------------------------------------------------------------------ bought parts
def bought():
    q = P.PARTS; o = {}; b = lambda n: (lambda x, y, z, s: box(x-s[0]/2, x+s[0]/2, y-s[1]/2, y+s[1]/2, z-s[2]/2, z+s[2]/2))(*q[n][1:]); X = P.X_FIRE
    cx = q['camera'][1]; o['camera'] = join(b('camera'), rod((cx-8.9, 0, P.CAM_Z), (cx-6, 0, P.CAM_Z), 5.2)); o['o4'] = b('o4'); o['fc'] = b('fc'); o['esc'] = b('esc')
    _, x, _, z, d = q['battery']; o['battery'] = loft([[(a, u, v) for u, v in rrect(d[1]/2, d[2]/2, 4.5, z, 6)] for a in (x-d[0]/2, x+d[0]/2)])
    m = rod((X, 0, 0), (X-3, 0, 0), 13.4); o['motor'] = join(m, rod((X-2.5, 0, 0), (X-6, 0, 0), 10.5), rod((X-5.2, 0, 0), (X-18, 0, 0), 13.9), rod((X-17.5, 0, 0), (X-20, 0, 0), 13.9, 9), rod((X-19, 0, 0), (X-33, 0, 0), 2.5))
    R = 63.5; hub = rod((X-20.2, 0, 0), (X-29, 0, 0), 6.2); L = []
    for r in np.linspace(3, R, 26):
        f = r/R; c = 13.5*np.sin(np.pi*min(1, .22+.95*f))**.6*(1 if f < .9 else np.sqrt(max(.12, 1-((f-.9)/.1)**2))); th = c*(.17-.09*f); be = np.arctan(7.5*25.4/(2*np.pi*max(r, 9)))
        a = np.linspace(0, 2*np.pi, 20, endpoint=False); u, v = c/2*np.cos(a), th/2*np.sin(a); L.append(np.c_[X-24.6+u*np.sin(be)-v*np.cos(be), u*np.cos(be)+v*np.sin(be), np.full(20, r)])
    bl = loft(L); o['prop'] = join(hub, bl, rot(bl, 'x', 180)); o['nut'] = rod((X-29, 0, 0), (X-34, 0, 0), 4.6, n=6)
    tube = lambda X, Z, D, d, L: cut(rod((X, -L/2, Z), (X, L/2, Z), D/2), rod((X, -L, Z), (X, L, Z), d/2))
    o['spar_main'] = tube(P.SPAR_X, P.SPAR_Z, P.SPAR_D, P.SPAR_ID, P.SPAR_L); o['spar_rear'] = tube(P.REAR_X, P.REAR_Z, P.REAR_D, P.REAR_ID, P.REAR_L)
    servo_set(o)
    sx, y1, sz = P.ESERVO_X0, P.ESERVO_Y1, P.ESERVO_Z; px = sx+P.SERVO_SHAFT; ya = y1+2.7                                    # elevator servo, shaft to the right, arm down
    arm = common(prism([(px-3.2, sz), (px+3.2, sz), (px+1.8, sz-12.4), (px-1.8, sz-12.4)], 'y', ya-.8, ya+.8), box(px-9, px+9, 0, 30, -40, 20))
    o['servo_E'] = join(box(sx, sx+23.5, y1-16.8, y1, sz-4, sz+4), box(sx-3, sx+26.5, y1-6.25, y1-5.25, sz-4, sz+4), rod((sx+4.6, y1-27.1, sz), (sx+4.6, y1-16, sz), 3.5), rod((px, y1-1, sz), (px, y1+3.2, sz), 1.95), rod((px, ya-1.6, sz), (px, ya+.8, sz), 3.1), arm)
    a, c = rod_ends(); d = (c-a)/np.linalg.norm(c-a)
    o['rod_E'] = join(rod(a, c, .75, n=16), rod(a+d*14, c-d*18, 1.5, n=20), rod(a-[0, .6, 0], a+[0, 3.2, 0], .75, n=16), rod(c-[0, 4.0, 0], c+[0, .6, 0], .75, n=16))
    y0, y1_ = P.Y_ROOT+.3, P.EY1+4.5; o['wire_R'] = rod((HX(y0), y0, HZ(y0)), (HX(y1_), y1_, HZ(y1_)), P.PIN_D/2, n=16); o['wire_E'] = rod((P.X_HINGE, -P.TAIL_SPAN/2+.6, HZT), (P.X_HINGE, P.TAIL_SPAN/2-.6, HZT), P.PIN_D/2, n=16)
    def screw(p, d, L, head='flat'):
        p, d = np.array(p, float), np.array(d, float); return join(rod(p, p+d*L, 1.45, n=20), rod(p, p+d*1.7, 2.9, 1.45, 24) if head == 'flat' else rod(p-d*3, p, 2.75, n=24))
    o['screw_wing_R'] = screw((P.JOIN_X, P.JOIN_SCREW_Y, -2.45), (0, 0, 1), 6); o['screw_canopy'] = screw((SCREW_X, 0, 28.65), (0, 0, -1), 16)
    ws = float(body(P.X_KEEL-5)[0]); t = [screw((P.X_KEEL-5, ws+.12, z), (0, -1, 0), 6, 'cap') for z in (-6.5, 4.0)]; o['screw_tail_R'] = join(*t)
    ms = [screw((X+6, 8*np.cos(t), 8*np.sin(t)), (-1, 0, 0), 9.5, 'cap') for t in np.radians((45, 135, 225, 315))]; o['screws_motor'] = join(ms[0], *ms[1:])
    return o
