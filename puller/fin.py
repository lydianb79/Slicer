"""Tail at speed: fin and stabiliser bending, the tail joint, elevator servo load.  PLANE=puller python puller/fin.py
Assumed: PLA Aero layers hold about 8 MPa across the print direction, 15 MPa along the walls; loads act at the worst angle at the same time as top speed."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../tools'); from where import *
import numpy as np, params as P, flutter as F
pi = np.pi; T = .84e-3; q = lambda V: .6*(V/3.6)**2
def shell_I(c, h0, b, t=T, n=300):                         # thin skins around a wedge section, h(x) = half thickness, chord c (m); solid where thinner than the walls
    x = np.linspace(0, c, n); h = np.minimum(np.sqrt(np.maximum(x, 0)*.004), h0+b*(c-x)); hi = np.maximum(h-t, 0); return np.trapezoid(2/3*(h**3-hi**3), x), h.max()
def surface(name, chord, span, h0, b, alpha_max=10):       # one half of a surface: chord(y) and span in m
    y = np.linspace(0, span, 400); S = np.trapezoid(chord(y), y); AR = (2*span)**2/(2*S); sw = np.tan(np.radians(35)); a = 2*pi*AR/(2+np.sqrt(4+AR**2*(1+sw**2))); arm = np.trapezoid(chord(y)*y, y)/S
    I, c = shell_I(chord(0), h0, b)
    for V in (310, 350):
        for lab, cl in ((f'{alpha_max//2} deg', a*np.radians(alpha_max/2)), (f'{alpha_max} deg', a*np.radians(alpha_max)), ('stalled', 1.1)):
            L = q(V)*S*min(cl, 1.1); print(f'{name:10s} {V} km/h {lab:8s} load {L:5.1f} N   root {L*arm:4.2f} Nm   {L*arm*c/I/1e6:4.1f} MPa')
    return S, a, arm
def flut(chord, span, h0, b, back=0., mback=0., E=1e9, t=T, rho=730., n=60):
    """Bending-torsion flutter of one half of a surface, root fixed. back: chord of the movable part behind the hinge (m), mback: its mass per metre. Same method as wing/fin.py."""
    y = (np.arange(n)+.5)/n*span; dy = span/n; c = np.maximum(chord(y), .006); EI = np.zeros(n); GJ = np.zeros(n); m = np.zeros(n); Ia = np.zeros(n); Sa = np.zeros(n); ct = c+back
    for i in range(n):
        x = np.linspace(0, c[i], 200); h = np.minimum(np.sqrt(x*.004), h0+b*(c[i]-x)); hi = np.maximum(h-t, 0); EI[i] = E*np.trapezoid(2/3*(h**3-hi**3), x); hm = np.maximum(h-t/2, h/2); A = 2*np.trapezoid(hm, x); GJ[i] = E/2.7*4*A*A*min(t, h.max())/(2*c[i])
        q = rho*2*np.minimum(h, t)+45*2*hi; m1 = np.trapezoid(q, x); xc = np.trapezoid(q*x, x)/m1; m[i] = m1+mback; xg = (m1*xc+mback*(c[i]+.4*back))/m[i]; xe = .45*c[i]                    # elastic axis at 45 % of the fixed part
        Ia[i] = np.trapezoid(q*(x-xe)**2, x)+mback*(c[i]+.4*back-xe)**2; Sa[i] = m[i]*(xg-xe)
    w = (y/span)**2*(3-y/span)/2; th = np.sin(pi/2*y/span)
    for _ in range(40):
        V = np.cumsum((m*w*dy)[::-1])[::-1]; Mb = np.cumsum(V[::-1])[::-1]*dy; kap = Mb/EI; w = np.cumsum(np.cumsum(kap)*dy)*dy; s = w[-1]; w, kap = w/s, kap/s
        g = np.cumsum((Ia*th*dy)[::-1])[::-1]/GJ; th = np.cumsum(g)*dy; s = th[-1]; th, g = th/s, g/s
    K = np.diag([np.sum(EI*kap**2)*dy, np.sum(GJ*g**2)*dy]); M = np.array([[np.sum(m*w*w)*dy, np.sum(Sa*w*th)*dy], [0, np.sum(Ia*th*th)*dy]]); M[1, 0] = M[0, 1]
    S = ct.sum()*dy; AR = 2*span**2/S; a = float(np.average(2*(.45*c/ct)-1, weights=ct)); U, _ = F.flutter_speed(M, K, ct/2, dy, w, th, a, 1.2, np.arange(30, 500, 2.), AR/(AR+2)); return U*3.6, np.sqrt(K[0, 0]/M[0, 0])/2/pi, np.sqrt(K[1, 1]/M[1, 1])/2/pi
if __name__ == '__main__':
    X = (P.X_HINGE)/1000; xl = lambda y: (P.TAIL_X0+np.maximum(y*1000-P.TAIL_Y0, 0))/1000
    y0 = .022; Sh, ah, _ = surface('stabiliser', lambda y: np.maximum(X-xl(y+y0), .01), P.TAIL_SPAN/2000-y0, P.TAIL_H/1000, P.TAIL_B)
    f = lambda z: (P.X_END-P.FIN_X0-(z*1000+16-P.FIN_Z0))/1000
    Sf, af, zf = surface('fin', lambda z: np.maximum(f(z), .01), (P.FIN_TOP-16)/1000, 1.2e-3, .027)
    # joint: collar with 4 screws M3 in printed PLA, lever from the joint to the tail load
    lever = (P.X_HINGE-30-P.X_JOINT)/1000
    for V in (310, 350):
        L = 2*q(V)*Sh*min(ah*np.radians(10), 1.1); M = L*lever; print(f'tail joint {V} km/h, 10 deg at the tail: {L:.0f} N, {M:.1f} Nm into the joint; screw pairs 38 mm across and 12 mm apart carry {M/.036/2:.0f} N each if the collar carried nothing')
        yb = P.TAIL_SPAN/1000; ce = P.ELEV_C/1000; print(f'           elevator servo at {V} km/h: '+', '.join(f'{d} deg {q(V)*ce**2*yb*.94*np.radians(d)*10.197:.2f} kg cm' for d in (2, 4, 6, 8)))
        ya = np.linspace(P.EY0, P.EY1, 400); cf = (1-P.HINGE)*P.chord(ya)/1000; print(f'           aileron servo at {V} km/h:  '+', '.join(f'{d} deg {q(V)*np.trapezoid(cf**2, ya/1000)*.94*np.radians(d)*10.197:.2f} kg cm' for d in (2, 4, 6, 8)))
    me = .0067/(P.TAIL_SPAN/1000)                            # elevator, kg per metre of span
    for lab, E in (('E 1.0 GPa', 1e9), ('E 0.7 GPa', .7e9)):
        for n, r in (('stabiliser with elevator', flut(lambda y: np.maximum(X-xl(y+y0), .006), P.TAIL_SPAN/2000-y0, P.TAIL_H/1000, P.TAIL_B, P.ELEV_C/1000, me, E)), ('fin', flut(lambda z: np.maximum(f(z), .006), (P.FIN_TOP-16)/1000, .5e-3, .027, E=E))):
            print(f'{n:25s} {lab}: bending {r[1]:.0f} Hz, torsion {r[2]:.0f} Hz, flutter '+(f'{r[0]:.0f} km/h' if np.isfinite(r[0]) else 'none below 1800 km/h'))
