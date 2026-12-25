"""Wing panel with servo bay, hinged surface, cover and horn. Shared by both planes, sizes come from the plane's params.py."""
import numpy as np, params as P
from kit import *
FOIL = P.airfoil(70); HX = lambda y: P.xle(y)+P.HINGE*P.chord(y)
_m = lambda f: np.interp(P.HINGE, FOIL[0], f)
HZ = lambda y: (_m(FOIL[1])+_m(FOIL[2]))/2*P.chord(y); HR = lambda y: (_m(FOIL[1])-_m(FOIL[2]))/2*P.chord(y)

def rrect(hw, hh, r, cz=0., n=14):
    r = max(min(r, hw-.01, hh-.01), .3); a = np.linspace(0, np.pi/2, n+1); o = []
    for k, (sy, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        t = a+k*np.pi/2; o += list(zip(sy*(hw-r)+r*np.cos(t), cz+sz*(hh-r)+r*np.sin(t)))
    return o
def foil_loop(y, dz=0.):
    x, u, l = FOIL; c = P.chord(y); X = P.xle(y)+c*np.r_[x, x[::-1][:-1]]; Z = c*np.r_[u, l[::-1][:-1]]+dz
    return np.c_[X, np.full(len(X), y), Z]
F = P.FIT
# ------------------------------------------------------------------ wing
def hinge_rod(y0, y1, extra, r=None):
    f = lambda y: (HX(y), y, HZ(y)); return rod(f(y0), f(y1), (HR(y0) if r is None else r)+extra, (HR(y1) if r is None else r)+extra, 40)
def wing_solid(dz=0.):
    L = [foil_loop(P.Y_ROOT, dz), foil_loop(P.Y_TIP-P.TIP_ROUND, dz)]
    if P.TIP_ROUND:                                          # thickness and leading edge round off towards the tip
        for s in (.3, .5, .66, .79, .89, .96, 1.):
            y = P.Y_TIP-P.TIP_ROUND*(1-s); a = foil_loop(y, dz); k = np.sqrt(1-(.93*s)**2); n = len(FOIL[0]); X = a[:, 0]; hi = X[n-1]; m = np.interp(X, a[:n, 0], (a[:n, 2]+np.r_[a[0, 2], a[n:, 2][::-1]])/2)
            a[:, 2] = m+(a[:, 2]-m)*k; a[:, 0] = hi-(hi-X)*(1-.10*(1-k)); L.append(a)
    return loft(L)
def tab(y):                                                  # 45 degree underside: prints without support
    r = HR(y); h = 2*r+1.0; X = HX(y); top = y+h+4.0
    poly = [(X-r-3, y-3), (X-r-.6, y-.6), (X+r, y+2*r), (X+r, top), (X-r-3, top)]
    return common(prism(poly, 'z', -20, 20), join(hinge_rod(y-6, top+2, -.02), prism([(X-r-3, y-6), (X, y-6), (X, top+2), (X-r-3, top+2)], 'z', HZ(y)-r*.72, HZ(y)+r*.72))), (y-.8, top)
RECESS = (P.SERVO_X0-9.5, P.SERVO_X0+28.1, P.SERVO_Y0-14, P.SERVO_Y0+35)
COVER_SCREWS = ((P.SERVO_X0-6, P.SERVO_Y0+4.5), (P.SERVO_X0+19, P.SERVO_Y0-9.1), (P.SERVO_X0+13.5, P.SERVO_Y0+31.8))
Y_END = P.EY1 if P.END_SLOPE else P.Y_TIP+4                   # outer end of the hinge cut
END_GAP, TAB_GAP = 1.15, .95                                  # space at the ends of the moving surface and beside the hinge tabs; the tabs stop it sideways before the ends touch
def wing():
    o = wing_solid(); y0 = P.EY0-END_GAP; y1 = Y_END
    k = lambda y, d: HX(y)-.25*HR(y)+d
    slab = prism([(k(y0, 0), y0), (k(y0, 90), y0), (k(y1, 90), y1+90*P.END_SLOPE), (k(y1, 0), y1)], 'z', -20, 20)
    groove = common(hinge_rod(y0-9, y1, .45), box(-50, 900, y0, 900, -20, 20))      # inner end square to the body like the surface, so its front corner stays clear
    if P.END_SLOPE: x0 = HX(y1)-HR(y1)-.45; groove = common(hinge_rod(y0-9, y1+9, .45), prism([(-50, y0), (x0-60, y0), (x0-60, max(y1-60, y0+1)), (x0, y1), (x0+60, y1+60), (x0+60, y0)], 'z', -20, 20))      # closes at 45 degrees from the front wall
    o = cut(o, slab, groove)
    for t in P.TABS: o = join(o, common(tab(t)[0], wing_solid()))
    o = cut(o, hinge_rod(P.Y_ROOT-2 if P.END_SLOPE else P.EY0-12, y1+(6 if P.END_SLOPE else 0), 0, (P.PIN_D+.25)/2))
    r = lambda X, Z, d, L: rod((X, 0, Z), (X, L, Z), d/2)
    o = cut(o, r(P.SPAR_X, P.SPAR_Z, P.SPAR_D+F, P.SPAR_L/2+1), r(P.REAR_X, P.REAR_Z, P.REAR_D+F, P.REAR_L/2+1),
            box(P.JOIN_X-P.JOIN_W/2-F/2, P.JOIN_X+P.JOIN_W/2+F/2, 0, P.JOIN_L/2+1, P.JOIN_Z-P.JOIN_T/2-F/2, P.JOIN_Z+P.JOIN_T/2+F/2))
    X, Y = P.JOIN_X, P.JOIN_SCREW_Y; o = cut(o, rod((X, Y, -9), (X, Y, 0), 1.7), rod((X, Y, -2.55), (X, Y, -.75), 3.2, 1.6), rod((X, Y, -6), (X, Y, -2.5), 3.2))
    sx, sy = P.SERVO_X0, P.SERVO_Y0                            # servo bay, arm bay, arm slot, cable tunnel, cover recess
    ye, h, g = sy+21.9, 6.9, 1.4                               # bay roof slopes in from three sides so it prints without support
    o = cut(o, loft([[(sx-.25+g*k, ye+k, -9), (sx+23.75-g*k, ye+k, -9), (sx+23.75-g*k, ye+k, 5.75-g*k), (sx-.25+g*k, ye+k, 5.75-g*k)] for k in (0, h)]))
    for X, Z, D_, L_ in ((P.SPAR_X, P.SPAR_Z, P.SPAR_D+F, P.SPAR_L/2+1), (P.REAR_X, P.REAR_Z, P.REAR_D+F, P.REAR_L/2+1)): o = cut(o, rod((X, L_-.01, Z), (X, L_+D_/2-.4, Z), D_/2, .4))      # pointed hole ends
    e, w = P.EAR_Y-.3, P.SERVO_EAR+.25                       # ear pockets hold the servo lengthwise; their outer side slopes so it prints without support
    for X, s in ((sx, -1), (sx+23.5, 1)): o = cut(o, prism([(X-s*.5, e), (X+s*w, e), (X+s*w, e+1.6), (X+s*.2, e+3.8), (X-s*.5, e+3.8)], 'z', -9, 5.75))
    o = cut(o, box(sx-.25, sx+9, sy-P.SERVO_MOTOR-.5, sy, -9, 5.75))      # motor pocket
    o = cut(o, box(sx-.25, sx+23.75, sy-4.2, ye, -9, 5.75), prism([(sx+10, ye-5.2), (sx+26, ye-5.2), (sx+26, ye), (sx+19.6, ye+3.7), (sx+16.4, ye+3.7), (sx+10, ye)], 'z', 0, 20), box(sx+P.TUNNEL[0], sx+P.TUNNEL[1], 0, sy+1, -1.3, 3.3))
    x0, x1, ya, yb = RECESS; o = cut(o, cut(box(x0, x1, ya, yb, -12, 3), wing_solid(1.35)))
    for X, Y in COVER_SCREWS: o = cut(o, rod((X, Y, -9), (X, Y, 3.5), .8, n=20))
    if P.WING_PINS: o = join(o, tongue())
    for f in P.WING_PINS: X = P.xle(P.Y_TIP)+f*P.chord(P.Y_TIP); o = cut(o, rod((X, P.Y_TIP-14, 1.6), (X, P.Y_TIP+4, 1.6), 1.6))
    return o
def tongue(gap=0., deep=2.0):                                # tapered plug on the wing tip, with gap > 0 the pocket for it in the fin. The 55 degree flanks centre the fin and print without support
    L = []; x, u, l = FOIL; c = P.chord(P.Y_TIP)
    for h in (-.6, deep):
        i = 1.5-gap*1.22+.7*h; X = np.linspace(8.0+i-1.5, 38.6-i+1.5, 24); L.append([(P.xle(P.Y_TIP)+a, P.Y_TIP+h, c*np.interp(a/c, x, u)-i) for a in X]+[(P.xle(P.Y_TIP)+a, P.Y_TIP+h, c*np.interp(a/c, x, l)+i) for a in X[::-1]])
    return loft(L)
def cover():
    x0, x1, ya, yb = RECESS; g = .2; o = common(cut(wing_solid(), wing_solid(1.2)), box(x0+g, x1-g, ya+g, yb-g, -12, 0))
    for X, Y in COVER_SCREWS: o = cut(o, rod((X, Y, -9), (X, Y, 3), 1.1, n=24), rod((X, Y, -5.2), (X, Y, -3.0), 2.4, 1.0, 24))
    return o
def elevon():
    x, u, l = FOIL; L = []
    m = x > P.HINGE+.012; X = np.r_[x[m], x[m][::-1]]
    yo = P.EY1+45*P.END_SLOPE
    for y in (P.EY0, yo):
        c = P.chord(y); r = HR(y); a = np.linspace(-np.pi/2, -3*np.pi/2, 21)
        nose_ = [(HX(y)+r*np.cos(t), y, HZ(y)+r*np.sin(t)) for t in a]
        L.append([(P.xle(y)+c*xx, y, c*zz) for xx, zz in zip(X, np.r_[u[m], l[m][::-1]])]+nose_)
    o = loft(L)
    if P.END_SLOPE: q = P.EY1-END_GAP; X = HX(q); o = cut(o, prism([(X-9, q), (X, q), (X+60, q+60*P.END_SLOPE), (X+60, 400), (X-9, 400)], 'z', -20, 20))
    for t in P.TABS: _, (a, b) = tab(t); o = cut(o, hinge_rod(a-TAB_GAP, b+TAB_GAP, .4))
    o = cut(o, hinge_rod(P.EY0-2, P.EY1+1 if P.END_SLOPE else P.Y_TIP, 0, (P.PIN_D+.3)/2)); Y = P.ARM_Y; X = HX(Y)
    return cut(o, box(X+4.4, X+15.2, Y-1.1, Y+1.1, -9, 9))
def horn():
    Y = P.ARM_Y; X, Z = HX(Y), HZ(Y); a = np.radians(np.linspace(-20, 200, 16)); skin = lambda x, y, side: P.chord(y)*np.interp((x-P.xle(y))/P.chord(y), FOIL[0], FOIL[side])      # side 1 = upper, 2 = lower surface
    pts = [(X+3.4*np.cos(t), Z+11+3.4*np.sin(t)) for t in a]+[(X+4.6, Z+3.2), (X+4.6, skin(X+4.6, Y, 2)+.1), (X+15, skin(X+15, Y, 2)+.1), (X+15, Z+3.2)]
    foot = loft([[(x, y, skin(x, y, 1)+1.4) for x in s]+[(x, y, skin(x, y, 1)+.05) for x in s[::-1]] for y in (Y-1.0, Y+9.0) for s in (np.linspace(HX(y)+4.6, HX(y)+17, 6),)])      # sits flat on top of the surface: sets the depth and keeps the blade upright. The horn goes in from above, its eye is ahead of the slot
    return cut(join(prism(pts, 'y', Y-1.0, Y+1.0), foot), rod((X, Y-5, Z+11), (X, Y+5, Z+11), .85, n=24))
def servo_set(o):                                             # servo, pushrod
    sx, sy = P.SERVO_X0, P.SERVO_Y0; px = sx+P.SERVO_SHAFT
    arm = common(prism([(px-3.2, 0), (px+3.2, 0), (px+1.8, 13.6), (px-1.8, 13.6)], 'y', P.ARM_Y-.8, P.ARM_Y+.8), box(px-9, px+9, sy, sy+30, -4, 20))
    o['servo_R'] = join(box(sx, sx+23.5, sy, sy+16.8, -2.4, 5.6), box(sx-P.SERVO_EAR, sx+23.5+P.SERVO_EAR, P.EAR_Y, P.EAR_Y+1, -2.4, 5.6), rod((sx+4.6, sy-P.SERVO_MOTOR, 1.6), (sx+4.6, sy+1, 1.6), 3.5),
                        rod((px, sy+16, 1.6), (px, sy+20, 1.6), 1.95), rod((px, P.ARM_Y-1.6, 1.6), (px, P.ARM_Y+.8, 1.6), 3.1), arm)
    h = (HX(P.ARM_Y), HZ(P.ARM_Y)+11); a, c = np.array((px, P.ARM_Y+1.6, 12.2)), np.array((h[0], P.ARM_Y+1.6, h[1])); o['rod_R'] = join(rod(a, c, .75, n=16), rod(a-[0, 3.2, 0], a+[0, .6, 0], .75, n=16), rod(c-[0, 3.6, 0], c+[0, .6, 0], .75, n=16))
