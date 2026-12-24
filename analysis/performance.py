"""Top speed from a drag build-up of the real geometry and APC's published propeller data (downloaded on first use)."""
import os, sys, re, math, urllib.request
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D+'/../cad', D]
import params as P
rho, nu = 1.2, 1.5e-5
def load(n):
    f = f'{D}/../build/PER3_{n}.dat'
    if not os.path.exists(f): os.makedirs(D+'/../build', exist_ok=True); urllib.request.urlretrieve(f'https://www.apcprop.com/files/PER3_{n}.dat', f)
    d, r = {}, None
    for l in open(f, errors='ignore'):
        m = re.search(r'PROP RPM\s*=\s*(\d+)', l)
        if m: r = int(m[1]); d[r] = []; continue
        t = l.split()
        if r and len(t) >= 11:
            try: v = [float(x) for x in t]
            except ValueError: continue
            d[r].append((v[0]*.44704, v[8], v[9], v[10]))
    return {k: np.array(v) for k, v in d.items() if v}
def prop(d, rpm, V):
    ks = sorted(d); i = np.searchsorted(ks, rpm)
    if i == 0 or i == len(ks): return None
    a, b = ks[i-1], ks[i]; k = (rpm-a)/(b-a)
    if V > d[a][-1, 0] or V > d[b][-1, 0]: return None
    return [(1-k)*np.interp(V, d[a][:, 0], d[a][:, j])+k*np.interp(V, d[b][:, 0], d[b][:, j]) for j in (1, 2, 3)]
def cda(V):
    cf = lambda L: .074/(V*L/nu)**.2; ff = lambda t: 1+2*t+60*t**4
    sw = 2*(P.Y_TIP-P.Y_ROOT)*(P.chord(P.Y_ROOT)+P.chord(P.Y_TIP))/2e6
    p = {'wing skin': 2.04*sw*cf(.130)*ff(P.TC), 'fins': 2.02*2*.00673*cf(.076)*ff(.05), 'body skin': .0415*cf(.273)*1.27, 'motor and base': 1.5e-4, 'camera and cooling air': 1.2e-4, 'linkages, gaps, screws': 1.15e-4}
    p['junctions'] = .08*sum(p.values()); return p
def fly(d, kv, V, U0, Rb=.018, Resc=.004):
    Rm = .045*(1950/kv)**2*1.25; best = None
    for rpm in range(20000, 48000, 100):
        r = prop(d, rpm, V)
        if r is None: continue
        I = r[1]/(60/(2*math.pi*kv))+1.5
        if rpm/kv+I*(Rm+Resc+Rb) > U0: break
        best = (rpm, r[2], r[0], I)
    return best
def top(n, kv=1950, U0=22.8, k=1.0):
    d = load(n); o = None
    for v in range(180, 420, 2):
        b = fly(d, kv, v/3.6, U0)
        if b and b[1] >= .5*rho*(v/3.6)**2*sum(cda(v/3.6).values())*k: o = (v, *b)
    return o
if __name__ == '__main__':
    c = cda(300/3.6); print('CdA %.1f cm2: ' % (sum(c.values())*1e4)+', '.join(f'{k} {v*1e4:.1f}' for k, v in c.items()))
    for n, lim in (('5x75E', '30000/38000'), ('525x625E', '28571/36190')):
        for lab, U0, k in (('fresh pack 24.6 V', 24.6, 1), ('mid pack 22.8 V', 22.8, 1), ('mid pack, 15 % more drag', 22.8, 1.15), ('low pack 21.6 V', 21.6, 1)):
            v, rpm, T, Ps, I = top(n, U0=U0, k=k); print(f'{n:9s} {lab:26s} {v} km/h  {rpm} rpm  {I:.0f} A  shaft {Ps:.0f} W  thrust {T:.1f} N  (APC limit thin-electric/speed-400 {lim})')
