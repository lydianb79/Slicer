"""Small solid-modelling kit on top of Blender's Manifold booleans. A solid is (verts Nx3 float, tris Mx3 int)."""
import bpy, numpy as np

def _obj(s):
    me = bpy.data.meshes.new('t'); me.from_pydata([tuple(map(float, v)) for v in s[0]], [], [tuple(map(int, f)) for f in s[1]])
    o = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(o); return o
def _tris(me):
    me.calc_loop_triangles(); v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v)
    t = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('vertices', t)
    return v.reshape(-1, 3).astype(float), t.reshape(-1, 3)
def _drop(o): m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
def solid(verts, faces):
    o = _obj((verts, faces)); s = _tris(o.data); _drop(o)
    return s if volume(s) > 0 else (s[0], s[1][:, ::-1])
def volume(s):
    a, b, c = (s[0][s[1][:, i]] for i in range(3)); return float(np.sum(np.einsum('ij,ij->i', a, np.cross(b, c)))/6)
def centroid(s):
    a, b, c = (s[0][s[1][:, i]] for i in range(3)); w = np.einsum('ij,ij->i', a, np.cross(b, c)); return ((a+b+c)*w[:, None]).sum(0)/4/w.sum()
def area(s):
    a, b, c = (s[0][s[1][:, i]] for i in range(3)); return float(np.linalg.norm(np.cross(b-a, c-a), axis=1).sum()/2)
def boolean(a, b, op):
    if len(a[1]) == 0 or len(b[1]) == 0: return a if op != 'INTERSECT' else (np.zeros((0, 3)), np.zeros((0, 3), int))
    A, B = _obj(a), _obj(b); m = A.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.solver = 'MANIFOLD'; m.object = B
    dg = bpy.context.evaluated_depsgraph_get(); e = A.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e); s = _tris(me)
    bpy.data.meshes.remove(me); _drop(A); _drop(B); return s
def cut(a, *bs):
    for b in bs: a = boolean(a, b, 'DIFFERENCE')
    return a
def join(a, *bs):
    for b in bs: a = boolean(a, b, 'UNION')
    return a
def common(a, *bs):
    for b in bs: a = boolean(a, b, 'INTERSECT')
    return a
def loft(loops):
    """loops: list of equally long closed point loops, consistently ordered"""
    L = [np.asarray(l, float) for l in loops]; n = len(L[0]); V = np.vstack(L); F = []
    for k in range(len(L)-1):
        for i in range(n): j = (i+1) % n; F.append((k*n+i, k*n+j, (k+1)*n+j, (k+1)*n+i))
    F.append(tuple(range(n))[::-1]); F.append(tuple((len(L)-1)*n+i for i in range(n))); return solid(V, F)
def prism(poly, axis, a, b):
    """extrude a 2D polygon along 'x','y' or 'z' from a to b; polygon axes are the other two in xyz order"""
    ax = 'xyz'.index(axis); o = [i for i in range(3) if i != ax]; loops = []
    for h in (a, b): p = np.zeros((len(poly), 3)); p[:, o] = poly; p[:, ax] = h; loops.append(p)
    return loft(loops)
def box(x0, x1, y0, y1, z0, z1): return prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'z', z0, z1)
def rod(p, q, r0, r1=None, n=48):
    p, q = np.array(p, float), np.array(q, float); r1 = r0 if r1 is None else r1; d = (q-p)/np.linalg.norm(q-p)
    u = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u)
    a = np.linspace(0, 2*np.pi, n, endpoint=False); c = np.outer(np.cos(a), u)+np.outer(np.sin(a), v); return loft([p+r0*c, q+r1*c])
def move(s, d): return s[0]+np.array(d, float), s[1]
def mirror(s): return s[0]*[1, -1, 1], s[1][:, ::-1]
def rot(s, axis, deg, at=(0, 0, 0)):
    a = np.radians(deg); c, k = np.cos(a), np.sin(a); i = 'xyz'.index(axis); p, q = (i+1) % 3, (i+2) % 3
    M = np.eye(3); M[p, p] = c; M[p, q] = -k; M[q, p] = k; M[q, q] = c; at = np.array(at, float); return (s[0]-at)@M.T+at, s[1]
def check(s):
    """returns (open or non-manifold edge count, number of separate shells)"""
    v, inv = np.unique(np.round(s[0], 4), axis=0, return_inverse=True); t = inv.reshape(-1)[s[1]]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); key = e[:, 0].astype(np.int64)*len(v)+e[:, 1]; rk = e[:, 1].astype(np.int64)*len(v)+e[:, 0]
    u, c = np.unique(key, return_counts=True); ur, cr = np.unique(rk, return_counts=True)
    bad = 0 if len(u) == len(ur) and np.array_equal(u, ur) and np.array_equal(c, cr) else len(np.setxor1d(u, ur))+int(np.sum(c != 1))
    p = np.arange(len(v))
    def f(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for a, b, c_ in t: p[f(a)] = f(b); p[f(b)] = f(c_)
    return bad, len({f(i) for i in np.unique(t)})
def stl(s, path):
    a, b, c = (s[0][s[1][:, i]] for i in range(3)); n = np.cross(b-a, c-a); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    d = np.zeros(len(a), dtype=[('f', '<f4', (12,)), ('a', '<u2')]); d['f'] = np.hstack([n, a, b, c])
    with open(path, 'wb') as h: h.write(b'Slicer'.ljust(80)); h.write(np.uint32(len(a)).tobytes()); h.write(d.tobytes())
