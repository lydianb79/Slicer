"""Sizing checks for Slicer: airfoil moment, neutral point, balance, stall, spar stress, flutter.
Run: python aero.py   (needs numpy only)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cad'))
import params as P
rho = 1.2; V = 300/3.6; q = .5*rho*V*V

# ---------- 2D linear-vorticity panel method (alpha0, cm0) ----------
def panel(alpha):
    x, zu, zl = P.airfoil(80)
    X = np.r_[x[::-1], x[1:]]; Z = np.r_[zl[::-1], zu[1:]]      # clockwise from TE, lower first
    n = len(X)-1; xc, zc = (X[1:]+X[:-1])/2, (Z[1:]+Z[:-1])/2
    S = np.hypot(np.diff(X), np.diff(Z)); th = np.arctan2(np.diff(Z), np.diff(X))
    A = np.zeros((n+1, n+1)); B = np.zeros((n, n+1)); rhs = np.zeros(n+1)
    for i in range(n):
        for j in range(n):
            if i == j: c1n, c2n, c1t, c2t = -1, 1, np.pi/2, np.pi/2
            else:
                a = -(xc[i]-X[j])*np.cos(th[j])-(zc[i]-Z[j])*np.sin(th[j])
                b = (xc[i]-X[j])**2+(zc[i]-Z[j])**2
                c = np.sin(th[i]-th[j]); d = np.cos(th[i]-th[j])
                e = (xc[i]-X[j])*np.sin(th[j])-(zc[i]-Z[j])*np.cos(th[j])
                f = np.log(1+S[j]*(S[j]+2*a)/b); g = np.arctan2(e*S[j], b+a*S[j])
                p = (xc[i]-X[j])*np.sin(th[i]-2*th[j])+(zc[i]-Z[j])*np.cos(th[i]-2*th[j])
                r = (xc[i]-X[j])*np.cos(th[i]-2*th[j])-(zc[i]-Z[j])*np.sin(th[i]-2*th[j])
                c2n = d+.5*r*f/S[j]-(a*c+d*e)*g/S[j]; c1n = .5*d*f+c*g-c2n
                c2t = c+.5*p*f/S[j]+(a*d-c*e)*g/S[j]; c1t = .5*c*f-d*g-c2t
            A[i,j] += c1n; A[i,j+1] += c2n; B[i,j] += c1t; B[i,j+1] += c2t
        rhs[i] = np.sin(th[i]-alpha)
    A[n,0] = A[n,n] = 1
    g = np.linalg.solve(A, rhs)
    Vt = np.cos(th-alpha)+B@g; cp = 1-Vt**2
    fx, fz = -cp*S*-np.sin(th), -cp*S*np.cos(th)               # outward normal is (-sin, cos) for this order
    cl = np.sum(fz)*np.cos(alpha)-np.sum(fx)*np.sin(alpha)
    cm = -np.sum(fz*(xc-.25))+np.sum(fx*zc)
    return cl, cm
c0, m0 = panel(0.0); c1, m1 = panel(np.radians(4))
a2d = (c1-c0)/np.radians(4); al0 = -c0/a2d; cm0 = m0-c0*(m1-m0)/(c1-c0)

# ---------- 3D vortex lattice (CL slope, neutral point) ----------
def vlm(ny=24, nx=6):
    ys = P.Y_TIP*np.sin(np.linspace(-np.pi/2, np.pi/2, 2*ny+1))
    cps, segs, area = [], [], []
    for j in range(2*ny):
        for i in range(nx):
            f = lambda y, k: (P.xle(y)+P.chord(y)*(i+k)/nx)/1000
            y1, y2 = ys[j], ys[j+1]; ym = (y1+y2)/2
            segs.append((f(y1,.25), y1/1000, f(y2,.25), y2/1000)); cps.append((f(ym,.75), ym/1000))
            area.append((y2-y1)*P.chord(ym)/nx/1e6)
    N = len(cps); A = np.zeros((N, N))
    for k, (xa, ya, xb, yb) in enumerate(segs):
        for m, (x, y) in enumerate(cps):
            r1, r2 = np.hypot(x-xa, y-ya), np.hypot(x-xb, y-yb)
            cr = (x-xa)*(y-yb)-(y-ya)*(x-xb)
            w = 0 if abs(cr) < 1e-14 else ((xb-xa)*((x-xa)/r1-(x-xb)/r2)+(yb-ya)*((y-ya)/r1-(y-yb)/r2))/cr
            w += -(1+(x-xa)/r1)/(y-ya)+(1+(x-xb)/r2)/(y-yb)
            A[m, k] = w/(4*np.pi)
    G = np.linalg.solve(A, -np.ones(N))
    if G.sum() < 0: G = -G
    dy = np.array([s[3]-s[1] for s in segs]); xm = np.array([(s[0]+s[2])/2 for s in segs])
    L = 2*G*dy; S = sum(area)
    y = np.array([(s[1]+s[3])/2 for s in segs])
    return L.sum()/S, (L*xm).sum()/L.sum()*1000, S, y, L/L.sum()
CLa, XNP, S, ylat, lift = vlm()
yy = np.linspace(-P.Y_TIP, P.Y_TIP, 4001); MAC = np.trapezoid(P.chord(yy)**2, yy)/np.trapezoid(P.chord(yy), yy)
vol = 0.00044; dnp = 2*vol*.86/(S*MAC/1000)/CLa*MAC            # body moves the neutral point forward (Munk)
XNP -= dnp

# ---------- balance: airframe masses replaced by sliced weights once known ----------
import json
# sliced weights in g (Bambu Studio, brim included) and skin centroids from the CAD; estimates only for wiring
_w = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'weights.json')))
AIR = {k: tuple(v) for k, v in _w['printed'].items()}
AIR.update({'main spar': (11.3, P.SPAR_X), 'rear spar': (5.6, P.REAR_X), 'servos': (17, P.SERVO_X0+12), 'wiring, XT60, capacitor': (26, 165), 'receiver': (3, 160), 'screws, wire, rods': (12, 225)})
def balance(bat=145, xb=None):
    it = [(m, x) for m, x in AIR.values()]+[(p[0], p[1]) for n, p in P.PARTS.items() if n != 'battery']
    it.append((bat, P.PARTS['battery'][1] if xb is None else xb))
    M = sum(m for m, _ in it); return M, sum(m*x for m, x in it)/M

if __name__ == '__main__':
    M, cg = balance(); W = M/1000*9.81
    print(f'airfoil  t/c {P.TC:.3f}  cl_alpha {a2d:.2f}/rad  alpha0 {np.degrees(al0):.2f} deg  cm0 {cm0:+.4f}')
    print(f'wing     area {S*100:.2f} dm2  span {2*P.Y_TIP:.0f}  MAC {MAC:.1f}  CL_alpha {CLa:.2f}/rad')
    print(f'balance  mass {M:.0f} g  CG x={cg:.1f}  neutral point x={XNP:.1f}  static margin {100*(XNP-cg)/MAC:.1f} % MAC')
    for b, n in ((145,'850 mAh'),(120,'650 mAh')):
        want = XNP-.08*MAC; m0_, c0_ = balance(b); xb = P.PARTS['battery'][1]+(want-c0_)*m0_/b
        print(f'         {n}: battery centre at x={xb:.1f} gives an 8 % margin')
    CLt = W/(q*S); print(f'trim     CL at 300 km/h {CLt:.4f}, needs cm0 {CLt*(XNP-cg)/MAC:+.4f}, airfoil gives {cm0:+.4f}')
    print(f'stall    {np.sqrt(2*W/(rho*S*.85))*3.6:.0f} km/h at CLmax 0.85')
    ng = 25; r = ylat*1000 > P.Y_ROOT
    BM = np.sum(lift[r]*(ylat[r]*1000-P.Y_ROOT))*ng*W
    I = np.pi/64*(P.SPAR_D**4-P.SPAR_ID**4)
    print(f'spar     {ng} g: root moment {BM/1000:.2f} Nm, stress {BM*P.SPAR_D/2/I:.0f} MPa in the main tube alone')
