"""Bending-torsion flutter of one wing panel: Rayleigh modes + Theodorsen strip theory, p-k method.
Validated against the classic typical-section example (see selftest).
Elevon is treated as locked: the servo linkage must have no play."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from where import *
import numpy as np
import params as P
from math import pi

def C(k):                                             # Theodorsen function, Jones approximation
    s = 1j*np.maximum(k, 1e-6); return 1-0.165*s/(s+0.0455)-0.335*s/(s+0.3)

def pk(M, K, b, dy, w, th, a, rho, U, cla=1.0):
    """M,K 2x2 structural matrices; h down positive, alpha nose up. Returns the two roots p."""
    roots = []
    for r0 in np.sort(np.sqrt(np.linalg.eigvals(np.linalg.solve(M, K)).real)):
        p = 1j*r0
        for _ in range(60):
            c = C(abs(p.imag)*b/U)*cla; I = lambda f: np.sum(f)*dy
            Aa = np.array([[-pi*rho*I(b**2*w*w),        pi*rho*I(b**3*a*w*th)],
                           [ pi*rho*I(b**3*a*w*th),    -pi*rho*I(b**4*(.125+a*a)*th*th)]], complex)
            q = 2*pi*rho*U*b*c
            Ac = np.array([[-I(q*w*w),                 -pi*rho*U*I(b**2*w*th)-I(q*b*(.5-a)*w*th)],
                           [ I(q*b*(.5+a)*w*th),       -pi*rho*U*I(b**3*(.5-a)*th*th)+I(q*b*b*(.5+a)*(.5-a)*th*th)]], complex)
            Ak = np.array([[0, -I(q*U*w*th)], [0, I(q*U*b*(.5+a)*th*th)]], complex)
            m = M-Aa; Z = np.zeros((2, 2)); E = np.eye(2)
            ev = np.linalg.eigvals(np.block([[Z, E], [-np.linalg.solve(m, K-Ak), np.linalg.solve(m, Ac)]]))
            ev = ev[ev.imag > 1e-6*r0] if np.any(ev.imag > 1e-6*r0) else ev
            pn = ev[np.argmin(abs(ev-p))]
            if abs(pn-p) < 1e-6*r0: p = pn; break
            p = .5*(p+pn)
        roots.append(p)
    return roots

def flutter_speed(M, K, b, dy, w, th, a, rho, Us, cla=1.0):
    for U in Us:
        for p in pk(M, K, b, dy, w, th, a, rho, U, cla):
            if p.real > 1e-4*abs(p) and p.imag > 1: return U, p.imag
    return float('inf'), 0

def selftest():
    """a=-0.2, x_alpha=0.1, mu=20, r2=0.24, omega ratio 0.4: literature (k-method, Theodorsen) U/(b w_a) ~ 2.17, w/w_a ~ 0.64"""
    rho = 1.2; b = np.array([1.0]); m = 20*pi*rho; wa = 50.
    M = m*np.array([[1, .1], [.1, .24]]); K = m*np.diag([(.4*wa)**2, .24*wa**2])
    o = np.ones(1); U, w = flutter_speed(M, K, b, 1.0, o, o, -.2, rho, np.arange(20, 200, .25))
    return U/wa, w/wa

def section(y, t, E, rhos, rhoi):
    x, zu, zl = P.airfoil(60); c = P.chord(y)/1000
    X = np.r_[x[::-1], x[1:]]*c; Z = np.r_[zu[::-1], zl[1:]]*c
    k = X <= (P.HINGE*c if P.EY0 < y < P.EY1 else c)+1e-9; X, Z = X[k], Z[k]
    A = .5*abs(np.dot(X, np.roll(Z, 1))-np.dot(Z, np.roll(X, 1)))
    ds = np.hypot(np.diff(X, append=X[0]), np.diff(Z, append=Z[0])); s = ds.sum()
    return E/2.7*4*A*A*t/s, E*np.sum(Z*Z*ds)*t, s*t*rhos+.66*P.TC*c*c*rhoi, c

def run(E=1.0e9, t=0.88e-3, rhos=730., rhoi=35., xcg=.43, xea=.40, tip=.009, verbose=True):
    n = 80; L = (P.Y_TIP-P.Y_ROOT)/1000; y = (np.arange(n)+.5)/n*L; dy = L/n; Y = P.Y_ROOT+1000*y
    GJ, EI, m, c = np.array([section(v, t, E, rhos, rhoi) for v in Y]).T
    for D, d, h in ((P.SPAR_D, P.SPAR_ID, P.SPAR_L/2), (P.REAR_D, P.REAR_ID, P.REAR_L/2)):
        EI = EI+np.where(Y < h, 110e9*pi/64*(D**4-d**4)*1e-12, 0); m = m+np.where(Y < h, 1550*pi/4*(D*D-d*d)*1e-6, 0)
    m = m+np.where((Y > P.SERVO_Y0-1.5) & (Y < P.SERVO_Y0+22.5), .0085/.024, 0)
    Ia, Sa = m*(.26*c)**2, m*(xcg-xea)*c
    w = (y/L)**2*(3-y/L)/2; th = np.sin(pi/2*y/L); Itip = tip*(.055**2+.035**2)
    for _ in range(40):
        f = m*w*dy; f[-1] += tip*w[-1]; V = np.cumsum(f[::-1])[::-1]; Mb = np.cumsum(V[::-1])[::-1]*dy
        kap = Mb/EI; w = np.cumsum(np.cumsum(kap)*dy)*dy; s = w[-1]; w = w/s; kap = kap/s
        f = Ia*th*dy; f[-1] += Itip*th[-1]; T = np.cumsum(f[::-1])[::-1]; g = T/GJ; th = np.cumsum(g)*dy; s = th[-1]; th = th/s; g = g/s
    K = np.diag([np.sum(EI*kap**2)*dy, np.sum(GJ*g**2)*dy])
    M = np.array([[np.sum(m*w*w)*dy+tip, np.sum(Sa*w*th)*dy+tip*.03], [0, np.sum(Ia*th*th)*dy+Itip]]); M[1, 0] = M[0, 1]
    AR = 2*P.Y_TIP/np.mean(P.chord(np.linspace(0, P.Y_TIP, 99))); cla = AR/(AR+2)*1.05
    lam = np.arctan(P.SWEEP-.25*P.DC)
    U, om = flutter_speed(M, K, c/2, dy, w, th, 2*xea-1, 1.2, np.arange(20, 320, 1.), cla)
    U /= np.cos(lam); fh, fa = np.sqrt(K[0, 0]/M[0, 0])/2/pi, np.sqrt(K[1, 1]/M[1, 1])/2/pi
    if verbose: print(f'bending {fh:4.0f} Hz  torsion {fa:4.0f} Hz  flutter {U*3.6:4.0f} km/h at {om/2/pi:.0f} Hz')
    return U*3.6, fh, fa
if __name__ == '__main__':
    print('selftest U/(b wa)=%.3f  w/wa=%.3f   (literature about 2.17 and 0.64)' % selftest())
    # sliced walls: 0.42 mm per wall. TIP_MASS = what sits on the wing tip (Slicer Wing: fin with pins, rod and glue; Puller: nothing)
    m = P.TIP_MASS
    for lab, kw in (('as printed, 3 walls 1.26 mm', dict(t=1.26e-3)), ('same, weak filament E 0.7 GPa', dict(t=1.26e-3, E=.7e9)), ('2 walls 0.84 mm', dict(t=.84e-3)),
        ('2 walls, weak filament', dict(t=.84e-3, E=.7e9)), ('3 walls, balance 3 % further aft', dict(t=1.26e-3, xcg=.46))): print(f'{lab:34s}', end=''); run(tip=m, **kw)
