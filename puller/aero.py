"""Balance, stability, stall and tail trim of the Puller.  PLANE=puller python puller/aero.py   (needs numpy only)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../tools'); from where import *
import json, numpy as np, params as P, vlm
rho = 1.2; S2 = P.TAIL_SPAN/2
tle = lambda y: P.TAIL_X0-P.TAIL_Y0+y; tch = lambda y: P.X_HINGE+P.ELEV_C-tle(y)
surf = [(P.xle, P.chord, P.Y_TIP, 0.), (lambda y: P.TAIL_X0+np.maximum(y-20, 0)-P.TAIL_Y0+20, lambda y: P.X_HINGE+P.ELEV_C-(P.TAIL_X0+np.maximum(y-20, 0)-P.TAIL_Y0+20), S2, P.Z_TAIL)]
R, S, ylat, lift = vlm.solve(surf); (Lw, xw), (Lt, xt) = R; CLa = (Lw+Lt)/S
yy = np.linspace(0, P.Y_TIP, 2001); MAC = np.trapezoid(P.chord(yy)**2, yy)/np.trapezoid(P.chord(yy), yy); yq = np.linspace(20, S2, 500); ST = 2*(np.trapezoid(tch(yq), yq)+20*tch(20))/1e6
XNP = (Lw*xw+Lt*xt)/(Lw+Lt); vol = .00052; XNP -= 2*vol*.86/(Lw+Lt)*1000          # the body moves the neutral point forward (Munk)
# a prop ahead of the CG destabilises: normal force slope taken as 0.35 per rad on the disc area
AP = np.pi*.0635**2; XNP = (XNP*(Lw+Lt)+(P.X_FIRE-25)*AP*.35)/(Lw+Lt+AP*.35)
# ---------- balance: sliced weights (brim included) and skin centroids, bought parts from params.py, estimates only for wiring
_w = json.load(open(DIR+'/weights.json')); AIR = {k: tuple(v) for k, v in _w['printed'].items()}
AIR.update({'main spar': (10.3, P.SPAR_X), 'rear spar': (5.6, P.REAR_X), 'aileron servos': (18, P.SERVO_X0+12), 'elevator servo': (9, P.ESERVO_X0+12), 'wiring, XT60, capacitor': (26, 165), 'receiver': (3, 200), 'elevator rod and wire': (4, 380), 'screws, inserts, pushrods, glue': (13, 200)})
def balance(bat=145, xb=None):
    it = list(AIR.values())+[(p[0], p[1]) for n, p in P.PARTS.items() if n != 'battery']+[(bat, P.PARTS['battery'][1] if xb is None else xb)]
    M = sum(m for m, _ in it); return M, sum(m*x for m, x in it)/M
def yaw():                                                   # directional stability per rad, fin against body and prop
    Sf = .5*((P.X_END-P.FIN_X0-6)+(P.X_END-P.FIN_X0-P.FIN_TOP+P.FIN_Z0))*(P.FIN_TOP-14)/1e6; b = (P.FIN_TOP-3)/1000; AR = 1.55*b*b/Sf; a = 2*np.pi*AR/(2+np.sqrt(4+AR*AR*2)); M, cg = balance()
    fin = Sf*a*(P.FIN_X0+.55*(P.X_END-P.FIN_X0)-cg)/1000; body = 2*vol*.86; pr = AP*.35*(cg-P.X_FIRE+25)/1000; q = S*2*P.Y_TIP/1000; return fin/q, body/q, pr/q, Sf
if __name__ == '__main__':
    M, cg = balance(); W = M/1000*9.81; print({k: v for k, v in AIR.items()})
    print(f'wing     area {S*100:.2f} dm2  MAC {MAC:.1f}  CL_alpha {CLa:.2f}/rad   tail {ST*1e4:.0f} cm2 = {100*ST/S:.0f} %, carries {100*Lt/(Lw+Lt):.0f} % of the lift slope')
    print(f'balance  mass {M:.0f} g  CG x={cg:.1f}  neutral point x={XNP:.1f}  static margin {100*(XNP-cg)/MAC:.1f} % MAC')
    for m, n, xs in ((145, '850 mAh', (136, 139, 143)), (120, '650 mAh', (137, 139, 143))):
        for x in xs: M_, c = balance(m, x); print(f'         {n} at x={x}: {M_:.0f} g, margin {100*(XNP-c)/MAC:.1f} %, {c-P.xle(P.Y_ROOT):.1f} mm behind the root leading edge')
    f, b, p, Sf = yaw(); print(f'yaw      fin {Sf*1e4:.0f} cm2: Cn_beta fin {f:.3f} - body {b:.3f} - prop {p:.3f} = {f-b-p:+.3f} per rad (want 0.05 or more)')
    print(f'stall    {np.sqrt(2*W/(rho*S*.85))*3.6:.0f} km/h at CLmax 0.85')
    r = ylat*1000 > P.Y_ROOT; L = lift/lift.sum(); BM = np.sum(L[r]*(ylat[r]*1000-P.Y_ROOT))*25*W; I = np.pi/64*(P.SPAR_D**4-P.SPAR_ID**4); print(f'spar     25 g: root moment {BM/1000:.2f} Nm, stress {BM*P.SPAR_D/2/I:.0f} MPa in the main tube alone')
    Rd = vlm.solve(surf, inc=(0, 1))[0]; Me = (Rd[0][0]*(Rd[0][1]-cg)+Rd[1][0]*(Rd[1][1]-cg))/1000; tau = .52                                              # elevator power, hinge at 75 to 80 % of the tail chord
    for V, CL in ((60, W/(.5*rho*(60/3.6)**2*S)), (300, W/(.5*rho*(300/3.6)**2*S))): print(f'trim     {V} km/h: CL {CL:.3f}, elevator {np.degrees(-CL*(XNP-cg)/1000*S/(Me*tau)):+.1f} deg for balance (down positive)')
