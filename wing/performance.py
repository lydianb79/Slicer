"""Top speed from a drag build-up of the real geometry and APC's published propeller data."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../tools'); from where import *
import params as P, propdata
from propdata import nu
def cda(V):
    cf = lambda L: .074/(V*L/nu)**.2; ff = lambda t: 1+2*t+60*t**4
    sw = 2*(P.Y_TIP-P.Y_ROOT)*(P.chord(P.Y_ROOT)+P.chord(P.Y_TIP))/2e6
    p = {'wing skin': 2.04*sw*cf(.130)*ff(P.TC), 'fins': 2.02*2*.00673*cf(.076)*ff(P.FIN_T), 'body skin': .0415*cf(.273)*1.27, 'motor and base': 1.5e-4, 'camera and cooling air': 1.2e-4, 'linkages, gaps, screws': 1.15e-4}
    p['junctions'] = .08*sum(p.values()); return p
top = lambda n, **k: propdata.top(cda, n, **k)
if __name__ == '__main__': propdata.report(cda)
