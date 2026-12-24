"""Every Slicer part in aircraft coordinates. Right-hand parts are modelled, left-hand ones are mirrored."""
import numpy as np, params as P
from kit import *
FOIL = P.airfoil(70); HX = lambda y: P.xle(y)+P.HINGE*P.chord(y)
_m = lambda f: np.interp(P.HINGE, FOIL[0], f)
HZ = lambda y: (_m(FOIL[1])+_m(FOIL[2]))/2*P.chord(y); HR = lambda y: (_m(FOIL[1])-_m(FOIL[2]))/2*P.chord(y)

# ------------------------------------------------------------------ body
def rrect(hw, hh, r, cz=0., n=14):
    r = max(min(r, hw-.01, hh-.01), .3); a = np.linspace(0, np.pi/2, n+1); o = []
    for k, (sy, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        t = a+k*np.pi/2; o += list(zip(sy*(hw-r)+r*np.cos(t), cz+sz*(hh-r)+r*np.sin(t)))
    return o
def body(x):
    W, H, r = P.BODY_W/2, P.BODY_H/2, P.BODY_R
    if x < P.X_NOSE: s = 1-(1-x/P.X_NOSE)**2; return 11+(W-11)*s, 9.5+(H-9.5)*s, 7.5+(r-7.5)*s
    if x > P.X_TAPER: s = 1-np.cos(np.pi/2*(x-P.X_TAPER)/(P.X_FIRE-P.X_TAPER)); return W+(P.TAIL_W/2-W)*s, H+(P.TAIL_H/2-H)*s, r+(P.TAIL_H/2-.1-r)*s
    return W, H, r
def hull(x0, x1, side=0., top=0., floor=0.):
    xs = sorted({x0, x1, *[x for x in np.r_[np.linspace(0, P.X_NOSE, 23), np.linspace(P.X_TAPER, P.X_FIRE, 27)] if x0 < x < x1]}); L = []
    for x in xs:
        w, h, r = body(min(max(x, 0), P.X_FIRE)); L.append([(x, y, z) for y, z in rrect(w-side, h-(top+floor)/2, r-side, (floor-top)/2)])
    return loft(L)
def ramp(x0, a0, x1, a1, f0=0., f1=0.):                      # body section that grows from offset a0 to a1 (45 degree print ramps)
    L = []
    for x, a, f in ((x0, a0, f0), (x1, a1, f1)): w, h, r = body(x); L.append([(x, y, z) for y, z in rrect(w-a, h-(a+f)/2, max(r-a, .3), (f-a)/2)])
    return loft(L)
def foil_loop(y, dz=0.):
    x, u, l = FOIL; c = P.chord(y); X = P.xle(y)+c*np.r_[x, x[::-1][:-1]]; Z = c*np.r_[u, l[::-1][:-1]]+dz
    return np.c_[X, np.full(len(X), y), Z]
def lid_zone(gap=0.):
    g = gap; xe, w = P.X_LID1, 27.; return prism([(P.X_LID0+g, -w-5), (xe-1.4*g-5, -w-5), (xe+w-1.4*g, 0), (xe-1.4*g-5, w+5), (P.X_LID0+g, w+5)], 'z', P.Z_LID+g, 40)
def through(X, Z, w, h=None, L=60.):
    return rod((X, -L, Z), (X, L, Z), w/2) if h is None else box(X-w/2, X+w/2, -L, L, Z-h/2, Z+h/2)
F = P.FIT
def shell():
    s = P.Y_ROOT; a, b = foil_loop(s), foil_loop(s); a[:, 1] = -s
    o = join(hull(P.X_NOSE, P.X_FIRE), common(loft([a, b]), box(150, P.X_FIRE, -30, 30, -30, 30)))
    o = cut(o, hull(P.X_NOSE-1, P.X_FIRE+1, P.WALL, P.WALL, P.FLOOR))
    for sy in (1, -1):                                       # rails that carry the canopy skirt
        o = join(o, prism([(P.X_LID0-2, sy*25.5), (P.X_LID0, sy*23.7), (P.X_LID1+3, sy*23.7), (P.X_LID1+3, sy*25.5)], 'z', 5.4, P.Z_LID))
    lip = common(cut(hull(P.X_LID0-1, P.X_LID0+.9), ramp(P.X_LID0-1, P.WALL+1, P.X_LID0+.9, 0.)), box(P.X_LID0-1, P.X_LID0+.9, -40, 40, P.Z_LID+.6, 40))
    o = cut(o, cut(lid_zone(), lip), through(P.SPAR_X, P.SPAR_Z, P.SPAR_D+F), through(P.REAR_X, P.REAR_Z, P.REAR_D+F), through(P.JOIN_X, P.JOIN_Z, P.JOIN_W+F, P.JOIN_T+F),
            box(177, 187, -40, 40, -1.6, 3.6))
    for sy in (1, -1): o = cut(o, rod((48, sy*20, 0), (48, sy*30, 0), 1.7))
    return o
def canopy():
    o = common(cut(hull(P.X_LID0, 200), hull(P.X_LID0-1, 201, P.WALL, P.WALL, 0)), lid_zone(.25))
    a, b = P.X_LID0+.25, P.X_LID0+1.4                        # front tongue: hooks under the shell ring, 45 degree ramp out to the skin
    o = cut(o, cut(hull(a-1, b, -.5, -.5), ramp(a-1, b-a+1, b, 0.)))
    t = join(hull(48.5, a, 1.15, 1.15, 0), ramp(a, 1.15, b, .0), hull(b, 58.5, .3, .3, 0))
    t = cut(t, hull(48, 57, 2.45, 2.45, 0), ramp(57, 2.45, 58.6, .85)); o = join(o, common(t, box(48, 60, -30, 30, P.Z_LID+.25, 40)))
    for sy in (1, -1):
        web = prism([(118, sy*25.3), (121.5, sy*22.1), (P.X_LID1-6, sy*22.1), (P.X_LID1-6, sy*25.3)], 'z', P.Z_LID+.25, P.Z_LID+1.6)
        o = join(o, web, prism([(121.5, P.Z_LID+1.6), (121.5, P.Z_LID+.25), (125.6, 4.2), (P.X_LID1-6, 4.2), (P.X_LID1-6, P.Z_LID+1.6)], 'y', min(sy*22.1, sy*23.4), max(sy*22.1, sy*23.4)))
    boss = common(join(rod((192, 0, 15.15), (192, 0, 18.2), 4.2), prism([(184.6, 18.2), (185, 17.8), (188.4, 15.15), (192, 15.15), (192, 18.2)], 'y', -3.4, 3.4)), hull(150, 210, .1, .1, 0))
    return cut(join(o, boss), rod((192, 0, 10), (192, 0, 20), 1.7), rod((192, 0, 16.7), (192, 0, 18.45), 1.6, 3.3))
def core():
    c = P.WALL+.3; f = P.FLOOR+.3; zone = box(186, P.X_FIRE, -30, 30, -12, 15); o = common(hull(180, P.X_FIRE, c, c, f), zone)
    t = 2.8; xf = P.X_FIRE-6.0
    o = common(o, box(180, 280, -23.3, 23.3, -30, 30))        # slides between the canopy rails
    xm = 221.0; inner = join(hull(xm, xf, c+t, c+t, -9), box(xm, xf, -12, 12, 0, 30))      # aft of xm the rails follow the rounded hull at constant thickness, open on top
    void = join(common(hull(170, xm+.01, c+t, -9, -9), box(170, 280, -20.4, 20.4, -30, 30)), common(inner, box(xm, xf-7, -20.4, 20.4, -30, 30)))
    w = min(body(xf-7)[0]-c-t, 20.4); g = 7.0                            # gusseted corner between rails and firewall
    void = join(void, common(prism([(xf-7.01, -w), (xf-7.01, w), (xf, w-g), (xf, -w+g)], 'z', -30, 30), inner))
    deck = common(hull(186, 201, c, c, f), box(186, 201, -23.3, 23.3, 12.4, 15))
    o = join(cut(o, void), deck, common(rod((192, 0, 8.6), (192, 0, 15), 4.4), hull(180, 210, c, c, f)))
    o = cut(o, rod((192, 0, 5), (192, 0, 20), 2.0), through(P.SPAR_X, P.SPAR_Z, P.SPAR_D+.2), through(P.REAR_X, P.REAR_Z, P.REAR_D+.2), through(P.JOIN_X, P.JOIN_Z, P.JOIN_W+.25, P.JOIN_T+.25))
    for a in (45, 135, 225, 315): y, z = 8*np.cos(np.radians(a)), 8*np.sin(np.radians(a)); o = cut(o, rod((250, y, z), (280, y, z), 1.65))
    o = cut(o, rod((250, 0, 0), (280, 0, 0), 4.0))
    for y, z in ((11.6, 9.3), (-11.6, 9.3), (11.6, -8.2), (-11.6, -8.2)): o = cut(o, rod((250, y, z), (280, y, z), 2.6))
    for sy in (1, -1):                                       # weight-saving windows in the rails
        o = cut(o, prism([(240, -8), (250, -8), (256, 1), (250, 10), (240, 10), (237, 1)], 'y', min(sy*8, sy*30), max(sy*8, sy*30)))
    return o
def joiner():
    L, w, t = P.JOIN_L/2, P.JOIN_W/2, P.JOIN_T/2; X, Z = P.JOIN_X, P.JOIN_Z
    o = prism([(X-w+1.5, -L), (X+w-1.5, -L), (X+w, -L+2), (X+w, L-2), (X+w-1.5, L), (X-w+1.5, L), (X-w, L-2), (X-w, -L+2)], 'z', Z-t, Z+t)
    for s in (1, -1): o = cut(o, rod((X, s*P.JOIN_SCREW_Y, -9), (X, s*P.JOIN_SCREW_Y, 9), 2.0))
    return o
def nose():
    o = join(hull(0, P.X_NOSE), common(hull(P.X_NOSE-3, P.X_SPIGOT, P.WALL+.15, P.WALL+.15, P.FLOOR+.15), join(box(30, 47.6, -40, 40, -40, 40), box(47, 60, -40, 40, -40, 4.5))))
    o = cut(o, hull(1.8, 42.3, 1.25, 1.25, 1.25), ramp(42.3, 1.25, P.X_NOSE, 2.6, 1.25, 2.9), hull(P.X_NOSE, P.X_SPIGOT+1, 2.6, 2.6, 2.9))
    o = join(o, box(0.5, 20.5, -8.7, 8.7, -8.1, 8.1))                                                # camera box
    for s in (1, -1):
        rail = prism([(10, s*23), (20.5, s*14.0), (P.X_SPIGOT, s*14.0), (P.X_SPIGOT, s*23)], 'z', -13.4, -4.6)
        o = join(o, common(rail, join(hull(5, P.X_NOSE, 1.0, 1.0, 1.0), hull(P.X_NOSE-.5, P.X_SPIGOT, P.WALL+.15, P.WALL+.15, P.FLOOR+.15))))
        o = join(o, common(prism([(38, s*25.6), (44, s*19.6), (48, s*19.6), (48, s*25.6)], 'z', -3.2, 3.2), hull(30, 48, 1.1, 1.1, 1.5)))
        o = join(o, common(rod((48, s*19.6, 0), (48, s*26, 0), 4.0), hull(P.X_NOSE-.5, P.X_SPIGOT, P.WALL+.15, P.WALL+.15, P.FLOOR+.15)))
        o = cut(o, rod((48, s*18, 0), (48, s*30, 0), 2.0), box(21.2, 60, min(0, s*15.25), max(0, s*15.25), -12.3, -5.7), prism([(5, -3.4), (13, -3.4), (15, 0), (13, 3.4), (5, 3.4), (3.5, 0)], 'y', min(s*9.6, s*30), max(s*9.6, s*30)))
    o = cut(o, box(1.0, 30, -6.85, 6.85, -6.3, 6.3), rod((-1, 0, 0), (1.2, 0, 0), 6.9, 6.0), box(17.2, 19.4, -12, 12, -4.2, 4.2), prism([(4.5, -4.5), (9.5, -4.5), (14, 0), (9.5, 4.5), (4.5, 4.5)], 'z', -30, -9.2))
    return o
def cam_clip():
    return cut(box(17.35, 19.25, -10.5, 10.5, -4.0, 4.0), box(17, 20, -3.2, 3.2, -4.1, 1.5))

# ------------------------------------------------------------------ wing
def hinge_rod(y0, y1, extra, r=None):
    f = lambda y: (HX(y), y, HZ(y)); return rod(f(y0), f(y1), (HR(y0) if r is None else r)+extra, (HR(y1) if r is None else r)+extra, 40)
def wing_solid(dz=0.): return loft([foil_loop(P.Y_ROOT, dz), foil_loop(P.Y_TIP, dz)])
def tab(y):                                                  # 45 degree underside: prints without support
    r = HR(y); h = 2*r+1.0; X = HX(y); top = y+h+4.0
    poly = [(X-r-3, y-3), (X-r-.6, y-.6), (X+r, y+2*r), (X+r, top), (X-r-3, top)]
    return common(prism(poly, 'z', -20, 20), join(hinge_rod(y-6, top+2, -.02), prism([(X-r-3, y-6), (X, y-6), (X, top+2), (X-r-3, top+2)], 'z', HZ(y)-r*.72, HZ(y)+r*.72))), (y-.8, top)
RECESS = (P.SERVO_X0-9.5, P.SERVO_X0+26.6, P.SERVO_Y0-3, 118.5)
COVER_SCREWS = ((P.SERVO_X0-5, 90.0), (185.0, 115.3))
def wing():
    o = wing_solid(); y0 = P.EY0-.5; y1 = P.Y_TIP+4
    k = lambda y, d: HX(y)-.25*HR(y)+d
    slab = loft([[(k(y, 0), y, -20), (k(y, 90), y, -20), (k(y, 90), y, 20), (k(y, 0), y, 20)] for y in (y0, y1)])
    o = cut(o, slab, hinge_rod(y0, y1, .45))
    for t in P.TABS: o = join(o, common(tab(t)[0], wing_solid()))
    o = cut(o, hinge_rod(P.EY0-12, y1, 0, (P.PIN_D+.25)/2))
    r = lambda X, Z, d, L: rod((X, 0, Z), (X, L, Z), d/2)
    o = cut(o, r(P.SPAR_X, P.SPAR_Z, P.SPAR_D+F, P.SPAR_L/2+1), r(P.REAR_X, P.REAR_Z, P.REAR_D+F, P.REAR_L/2+1),
            box(P.JOIN_X-P.JOIN_W/2-F/2, P.JOIN_X+P.JOIN_W/2+F/2, 0, P.JOIN_L/2+1, P.JOIN_Z-P.JOIN_T/2-F/2, P.JOIN_Z+P.JOIN_T/2+F/2))
    X, Y = P.JOIN_X, P.JOIN_SCREW_Y; o = cut(o, rod((X, Y, -9), (X, Y, 0), 1.7), rod((X, Y, -2.55), (X, Y, -.75), 3.2, 1.6), rod((X, Y, -6), (X, Y, -2.5), 3.2))
    sx, sy = P.SERVO_X0, P.SERVO_Y0                            # servo bay, arm bay, arm slot, cable tunnel, cover recess
    ye, h, g = 105.4, 6.9, 1.4                               # bay roof slopes in from three sides so it prints without support
    o = cut(o, loft([[(sx-.25+g*k, ye+k, -9), (sx+23.75-g*k, ye+k, -9), (sx+23.75-g*k, ye+k, 5.75-g*k), (sx-.25+g*k, ye+k, 5.75-g*k)] for k in (0, h)]))
    for X, Z, D_, L_ in ((P.SPAR_X, P.SPAR_Z, P.SPAR_D+F, P.SPAR_L/2+1), (P.REAR_X, P.REAR_Z, P.REAR_D+F, P.REAR_L/2+1)): o = cut(o, rod((X, L_-.01, Z), (X, L_+D_/2-.4, Z), D_/2, .4))      # pointed hole ends
    o = cut(o, box(sx-.25, sx+23.75, sy-.25, ye, -9, 5.75), prism([(sx+10, ye-5.2), (sx+26, ye-5.2), (sx+26, ye), (sx+19.6, ye+3.7), (sx+16.4, ye+3.7), (sx+10, ye)], 'z', 0, 20), box(177.5, 186.5, 0, sy+1, -1.3, 3.3))
    x0, x1, ya, yb = RECESS; o = cut(o, cut(box(x0, x1, ya, yb, -12, 3), wing_solid(1.35)))
    for X, Y in COVER_SCREWS: o = cut(o, rod((X, Y, -9), (X, Y, 3.5), .8, n=20))
    for f in (.22, .50): X = P.xle(P.Y_TIP)+f*P.chord(P.Y_TIP); o = cut(o, rod((X, P.Y_TIP-14, 1.6), (X, P.Y_TIP+1, 1.6), 1.6))
    return o
def cover():
    x0, x1, ya, yb = RECESS; g = .2; o = common(cut(wing_solid(), wing_solid(1.2)), box(x0+g, x1-g, ya+g, yb-g, -12, 0))
    for X, Y in COVER_SCREWS: o = cut(o, rod((X, Y, -9), (X, Y, 3), 1.1, n=24), rod((X, Y, -5.2), (X, Y, -3.0), 2.4, 1.0, 24))
    return o
def elevon():
    x, u, l = FOIL; L = []
    m = x > P.HINGE+.012; X = np.r_[x[m], x[m][::-1]]
    for y in (P.EY0, P.EY1):
        c = P.chord(y); r = HR(y); a = np.linspace(-np.pi/2, -3*np.pi/2, 21)
        nose_ = [(HX(y)+r*np.cos(t), y, HZ(y)+r*np.sin(t)) for t in a]
        L.append([(P.xle(y)+c*xx, y, c*zz) for xx, zz in zip(X, np.r_[u[m], l[m][::-1]])]+nose_)
    o = loft(L)
    for t in P.TABS: _, (a, b) = tab(t); o = cut(o, hinge_rod(a-.4, b+.4, .4))
    o = cut(o, hinge_rod(P.EY0-2, P.Y_TIP, 0, (P.PIN_D+.3)/2)); Y = P.ARM_Y; X = HX(Y)
    return cut(o, box(X+4.4, X+15.2, Y-1.1, Y+1.1, -9, 9))
def horn():
    Y = P.ARM_Y; X, Z = HX(Y), HZ(Y); a = np.radians(np.linspace(-20, 200, 16)); zb = -1.3
    pts = [(X+3.4*np.cos(t), Z+11+3.4*np.sin(t)) for t in a]+[(X+4.6, Z+3.2), (X+4.6, zb), (X+15, zb), (X+15, Z+3.2)]
    return cut(prism(pts, 'y', Y-1.0, Y+1.0), rod((X, Y-5, Z+11), (X, Y+5, Z+11), .85, n=24))
def fin():
    ym = P.Y_TIP+2.7; t = np.linspace(0, np.pi, 40); x = .5*(1-np.cos(t))
    h = 5*(.2969*np.sqrt(x)-.126*x-.3516*x**2+.2843*x**3-.1015*x**4)*.05+.0028*x; z0, z1 = -4.7, 84.; X0 = P.xle(P.Y_TIP)-2.5; L = []
    for z in (z0, z1):
        xl = X0+.62*(z-z0); c = P.chord(P.Y_TIP)+5-.47*(z-z0)
        L.append([(xl+c*a, ym+c*b, z) for a, b in zip(x, h)]+[(xl+c*a, ym-c*b, z) for a, b in zip(x[::-1][:-1], h[::-1][:-1])])
    a = foil_loop(P.Y_TIP); b = a.copy(); b[:, 1] = ym; o = join(loft(L), loft([a, b]))
    for f in (.22, .50): X = P.xle(P.Y_TIP)+f*P.chord(P.Y_TIP); o = cut(o, rod((X, 268, 1.6), (X, 280, 1.6), 1.6))
    return cut(o, hinge_rod(262, 280, 0, .7))
PRINTED = {'nose': nose, 'shell': shell, 'canopy': canopy, 'core': core, 'joiner': joiner, 'cam_clip': cam_clip, 'wing_R': wing, 'elevon_R': elevon, 'fin_R': fin, 'cover_R': cover, 'horn_R': horn}
def bought():
    q = P.PARTS; o = {}; b = lambda n: (lambda x, y, z, s: box(x-s[0]/2, x+s[0]/2, y-s[1]/2, y+s[1]/2, z-s[2]/2, z+s[2]/2))(*q[n][1:])
    o['camera'] = join(b('camera'), rod((-.6, 0, 0), (2, 0, 0), 5.2)); o['o4'] = b('o4'); n_, X_, Y_, Z_, z_ = q['battery'][0:5]; o['battery'] = loft([[(xx, yy, zz) for yy, zz in rrect(z_[1]/2, z_[2]/2, 4.5, Z_, 6)] for xx in (X_-z_[0]/2, X_+z_[0]/2)]); o['fc'] = b('fc'); o['esc'] = b('esc')
    X = P.X_FIRE; m = rod((X, 0, 0), (X+3, 0, 0), 13.4)
    m = join(m, rod((X+2.5, 0, 0), (X+6, 0, 0), 10.5), rod((X+5.2, 0, 0), (X+18, 0, 0), 13.9), rod((X+17.5, 0, 0), (X+20, 0, 0), 13.9, 9), rod((X+19, 0, 0), (X+33, 0, 0), 2.5)); o['motor'] = m
    R = 63.5; hub = rod((X+20.2, 0, 0), (X+29, 0, 0), 6.2); L = []
    for r in np.linspace(3, R, 26):
        f = r/R; c = 13.5*np.sin(np.pi*min(1, .22+.95*f))**.6*(1 if f < .9 else np.sqrt(max(.12, 1-((f-.9)/.1)**2))); th = c*(.17-.09*f); be = np.arctan(7.5*25.4/(2*np.pi*max(r, 9)))
        a = np.linspace(0, 2*np.pi, 20, endpoint=False); u, v = c/2*np.cos(a), th/2*np.sin(a); L.append(np.c_[X+24.6+u*np.sin(be)-v*np.cos(be), u*np.cos(be)+v*np.sin(be), np.full(20, r)])
    bl = loft(L); o['prop'] = join(hub, bl, rot(bl, 'x', 180)); o['nut'] = rod((X+29, 0, 0), (X+34, 0, 0), 4.6, n=6)
    tube = lambda X, Z, D, d, L: cut(rod((X, -L/2, Z), (X, L/2, Z), D/2), rod((X, -L, Z), (X, L, Z), d/2))
    o['spar_main'] = tube(P.SPAR_X, P.SPAR_Z, P.SPAR_D, P.SPAR_ID, P.SPAR_L); o['spar_rear'] = tube(P.REAR_X, P.REAR_Z, P.REAR_D, P.REAR_ID, P.REAR_L)
    sx, sy = P.SERVO_X0, P.SERVO_Y0; px = sx+18
    arm = common(prism([(px-3.2, 0), (px+3.2, 0), (px+1.8, 13.6), (px-1.8, 13.6)], 'y', P.ARM_Y-.8, P.ARM_Y+.8), box(px-9, px+9, 90, 110, -4, 20))
    o['servo_R'] = join(box(sx, sx+23.5, sy, sy+16.8, -2.4, 5.6), rod((px, sy+16, 1.6), (px, P.ARM_Y+.8, 1.6), 2.6), arm)
    h = (HX(P.ARM_Y), HZ(P.ARM_Y)+11); a, c = np.array((px, P.ARM_Y+1.6, 12.2)), np.array((h[0], P.ARM_Y+1.6, h[1])); o['rod_R'] = join(rod(a, c, .75, n=16), rod(a-[0, 3.2, 0], a+[0, .6, 0], .75, n=16), rod(c-[0, 3.6, 0], c+[0, .6, 0], .75, n=16))
    o['wire_R'] = rod((HX(P.EY0-11), P.EY0-11, HZ(P.EY0-11)), (HX(276), 276, HZ(276)), P.PIN_D/2, n=16)
    o['pins_R'] = None
    p = [rod((P.xle(270)+f*95, 257, 1.6), (P.xle(270)+f*95, 274.6, 1.6), 1.5, n=24) for f in (.22, .50)]; o['pins_R'] = (np.vstack([p[0][0], p[1][0]]), np.vstack([p[0][1], p[1][1]+len(p[0][0])]))
    def screw(p, d, L, head='flat'):
        p, d = np.array(p, float), np.array(d, float); return join(rod(p, p+d*L, 1.45, n=20), rod(p, p+d*1.7, 2.9, 1.45, 24) if head == 'flat' else rod(p-d*3, p, 2.75, n=24))
    o['screw_wing_R'] = screw((P.JOIN_X, P.JOIN_SCREW_Y, -2.45), (0, 0, 1), 6); o['screw_canopy'] = screw((192, 0, 18.35), (0, 0, -1), 8)
    o['screw_nose_R'] = screw((48, 26, 0), (0, -1, 0), 5.5, 'cap')
    ms = [screw((P.X_FIRE-6, 8*np.cos(t), 8*np.sin(t)), (1, 0, 0), 9.5, 'cap') for t in np.radians((45, 135, 225, 315))]; o['screws_motor'] = join(ms[0], *ms[1:])
    return o
