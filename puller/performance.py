"""Top speed of the Puller from a drag build-up of the real geometry and APC's published propeller data."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../tools'); from where import *
import numpy as np, params as P, propdata
from propdata import nu
WASH = 1.15                                                  # prop wash over everything behind the disc: about 7 % more airspeed
def cda(V):
    cf = lambda L: .074/(V*L/nu)**.2; ff = lambda t: 1+2*t+60*t**4; S2 = P.TAIL_SPAN/2
    sw = 2*(P.Y_TIP-P.Y_ROOT)*(P.chord(P.Y_ROOT)+P.chord(P.Y_TIP))/2e6; sh = 2*np.trapezoid([P.X_HINGE+P.ELEV_C-(P.TAIL_X0+y-P.TAIL_Y0) for y in np.linspace(16, S2, 50)], np.linspace(16, S2, 50))/1e6
    sf = .5*((P.X_END-P.FIN_X0-6)+(P.X_END-P.FIN_X0-P.FIN_TOP+P.FIN_Z0))*(P.FIN_TOP-14)/1e6
    body = (.150*.064+.164*.146+.115*.180)                   # wetted area: nose, straight part, tail cone
    p = {'wing skin': 2.05*sw*cf(.122)*ff(P.TC)*(1+.12*(WASH-1)), 'tail': 2.03*sh*cf(.08)*ff(.065)*(1+.4*(WASH-1)), 'fin': 2.03*sf*cf(.07)*ff(.07)*(1+.5*(WASH-1)), 'body skin': body*cf(.40)*1.27*WASH,
         'cockpit and camera': 1.7e-4*WASH, 'motor and cooling air': 1.6e-4*WASH, 'linkages, gaps, screws': 1.2e-4}
    p['junctions'] = .08*sum(p.values()); return p
top = lambda n, **k: propdata.top(cda, n, **k)
if __name__ == '__main__': propdata.report(cda)
