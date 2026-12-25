"""Skin left between each spar tunnel and the wing surface along the span; finds the best height."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from where import *
import numpy as np, params as P
x, zu, zl = P.airfoil(200)
def surf(X, y): f = (X-P.xle(y))/P.chord(y); return np.interp(f, x, zu)*P.chord(y), np.interp(f, x, zl)*P.chord(y), f
def skin(X, r, z, y):
    a = np.linspace(0, 2*np.pi, 73); m = 9
    for t in a:
        u, l, _ = surf(X+r*np.cos(t), y); m = min(m, u-(z+r*np.sin(t)), (z+r*np.sin(t))-l)
    return m
if __name__ == '__main__':
    for n, X, r, L in (('main', P.SPAR_X, (P.SPAR_D+P.FIT)/2, P.SPAR_L/2+1), ('rear', P.REAR_X, (P.REAR_D+P.FIT)/2, P.REAR_L/2+1)):
        ys = np.linspace(P.Y_ROOT, L, 40)
        z = max(np.arange(-1, 5, .05), key=lambda z: min(skin(X, r, z, y) for y in ys))
        s = [skin(X, r, z, y) for y in ys]; print(f'{n}: best z {z:.2f}, min skin {min(s):.2f} mm at y={ys[int(np.argmin(s))]:.0f}, root {s[0]:.2f}, end {s[-1]:.2f}, chord fraction {surf(X,26)[2]:.2f} -> {surf(X,L)[2]:.2f}')
    ys = np.linspace(P.Y_ROOT, P.JOIN_L/2, 9)
    g = [(surf(P.JOIN_X+s*6.2, y)[0], surf(P.JOIN_X+s*6.2, y)[1]) for y in ys for s in (-1, 1)]
    print(f'joiner: surfaces {min(a for a,_ in g):.2f} / {max(b for _,b in g):.2f}')
    for y in (P.SERVO_Y0-11, P.SERVO_Y0-1.5, P.SERVO_Y0+15.5, P.SERVO_Y0+22.5):
        for X in (P.SERVO_X0-.3, P.SERVO_X0+23.8): u, l, f = surf(X, y); print(f'servo corner x={X:.0f} y={y}: z {l:.2f}..{u:.2f} thick {u-l:.2f} at {f:.2f}c')
    for y in (P.EY0, P.EY1): u, l, f = surf(P.xle(y)+P.HINGE*P.chord(y), y); print(f'hinge y={y}: thick {u-l:.2f} mid z {(u+l)/2:.2f}, elevon chord {(1-P.HINGE)*P.chord(y):.1f}')
