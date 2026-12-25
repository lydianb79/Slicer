"""Tip fin at speed: side load, bending of the fin, the joint to the wing, and flutter of the fin on a flexible joint.  python wing/fin.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../tools'); from where import *
import numpy as np, params as P, flutter as F
pi = np.pi; Z0, Z1 = .005, .084; CR = P.chord(P.Y_TIP)+5; ch = lambda z: (CR-.47*(z*1000+4.7))/1000            # exposed fin, m
S = np.trapezoid(ch(np.linspace(Z0, Z1, 200)), np.linspace(Z0, Z1, 200)); H = Z1-Z0; AR = 1.55*H*H/S                    # wing acts as end plate
CLA = 2*pi*AR/(2+np.sqrt(4+AR**2*(1+np.tan(np.radians(25))**2))); ZL = Z0+.45*H                                          # height of the side force
def load(V, beta): return .6*(V/3.6)**2*S*min(CLA*np.radians(beta), 1.1) if beta else .6*(V/3.6)**2*S*1.1
xs = np.linspace(0, 1, 400); yt = 5*(.2969*np.sqrt(xs)-.126*xs-.3516*xs**2+.2843*xs**3-.1015*xs**4)
def sec(c, t, tc):                                        # thin-walled fin section: I and torsion constant
    y = np.maximum(yt*tc*c-t/2, 0); dx = np.diff(xs)*c; ym = (y[1:]+y[:-1])/2; I = 2*np.sum(ym**2*dx)*t; A = 2*np.sum(ym*dx); return I, 4*A*A*t/(2*c), y.max()+t/2
def bend(t, tc, M, carbon=0): I, J, c = sec(ch(Z0), t, tc); return M*c/(I+carbon)/1e6
def joint(M, glue_x):                                     # wing tip face: glued skins only, 1.26 mm wide, front to hinge line
    x, u, l = P.airfoil(200); k = x <= glue_x; c = P.chord(P.Y_TIP)/1000; t = 1.26e-3; zm = np.average((u+l)[k]/2); I = np.trapezoid((u[k]-zm)**2+(l[k]-zm)**2, x[k])*c**3*t
    return M*max(u[k].max()-zm, zm-l[k].min())*c/I/1e6
def flut(E, t, tc, rho, kjoint, carbonEI=0, G=None):
    n = 60; L = H; z = (np.arange(n)+.5)/n*L; dy = L/n; c = ch(Z0+z); q = np.array([sec(v, t, tc) for v in c]); EI = E*q[:, 0]+carbonEI; GJ = (G or E/2.7)*q[:, 1]; m = rho*(2*t+.08*tc*.6*c)*c
    w = (z/L)**2*(3-z/L)/2; th = np.sin(pi/2*z/L); b = c/2; xea, xcg = .42, .45; Ia, Sa = m*(.26*c)**2, m*(xcg-xea)*c
    for _ in range(40):
        f = m*w*dy; V = np.cumsum(f[::-1])[::-1]; Mb = np.cumsum(V[::-1])[::-1]*dy; kap = Mb/EI; r0 = Mb[0]/kjoint; w = np.cumsum(r0+np.cumsum(kap)*dy)*dy; s = w[-1]; w, kap, r0 = w/s, kap/s, r0/s
        T = np.cumsum((Ia*th*dy)[::-1])[::-1]; g = T/GJ; th = np.cumsum(g)*dy; s = th[-1]; th, g = th/s, g/s
    K = np.diag([np.sum(EI*kap**2)*dy+kjoint*r0**2, np.sum(GJ*g**2)*dy]); M = np.array([[np.sum(m*w*w)*dy, np.sum(Sa*w*th)*dy], [0, np.sum(Ia*th*th)*dy]]); M[1, 0] = M[0, 1]
    U, om = F.flutter_speed(M, K, b, dy, w, th, 2*xea-1, 1.2, np.arange(30, 400, 1.), AR/(AR+2)); return U*3.6/np.cos(np.radians(25)), np.sqrt(K[0, 0]/M[0, 0])/2/pi, np.sqrt(K[1, 1]/M[1, 1])/2/pi
if __name__ == '__main__':                                 # assumed: LW-PLA E 1.0 GPa, carbon rod E 120 GPa
    E, Ec, r = 1e9, 120e9, .0015; Ic = pi/4*r**4; I, J, c = sec(ch(Z0), .84e-3, P.FIN_T); EI = E*I+Ec*Ic; pins = 2*pi*r**3/4
    print(f'area {S*1e4:.0f} cm2, lift slope {CLA:.2f}/rad, side force acts {ZL*1000:.0f} mm above the wing plane')
    for V in (310, 350):
        for b in (5, 10, 0):
            L = load(V, b); M = L*ZL; Mf = L*(ZL-Z0)
            print(f'{V} km/h {"stalled (worst case)" if not b else f"{b} deg sideways":21s} side force {L:5.1f} N | fin root: plastic {Mf*c*E/EI/1e6:4.1f} MPa, without rod {Mf*c/I/1e6:4.1f}, rod alone {Mf*r/Ic/1e6:4.0f} | glue joint {joint(M, P.HINGE):4.1f} MPa | pins alone {M/pins/1e6:4.0f} MPa')
    print(f'push test, 10 N at the fin tip: {10*.080/(load(350, 10)*ZL):.1f} times the 10 deg load at 350 km/h')
    for lab, a in (('E 1.0 GPa', 1e9), ('E 0.7 GPa', .7e9)): print(f'fin flutter {lab}, without rod:', ', '.join(f'{flut(a, .84e-3, P.FIN_T, 730, k)[0]:.0f} km/h with joint {k:.0f} Nm/rad' for k in (200., 60., 20.)))
    q = .6*(350/3.6)**2; y = np.linspace(P.EY0, P.EY1, 400); cf = (1-P.HINGE)*P.chord(y)/1000
    print('servo load at 350 km/h:', ', '.join(f'{d} deg {q*np.trapezoid(cf**2, y/1000)*.94*np.radians(d)*10.197:.2f} kg cm' for d in (2, 4, 6, 8)))
