# Hicks Library second pass - mesh helpers and geometry (box frame -> asset local via rot3)
import bpy, math
from mathutils import Vector, Matrix

CX, CY = 0.025, -0.6
TH = math.radians(0.38)
C_, S_ = math.cos(TH), math.sin(TH)

def rot3(p):
    x, y, z = p
    return (CX + C_ * (x - CX) - S_ * (y - CY), CY + S_ * (x - CX) + C_ * (y - CY), z)

def newell(P):
    n = Vector((0.0, 0.0, 0.0))
    for i in range(len(P)):
        a = P[i]; b = P[(i + 1) % len(P)]
        n.x += (a.y - b.y) * (a.z + b.z)
        n.y += (a.z - b.z) * (a.x + b.x)
        n.z += (a.x - b.x) * (a.y + b.y)
    return n

class MB:
    def __init__(self, name):
        self.name = name; self.verts = []; self.faces = []; self.uvs = []; self.mi = []; self.mats = []

    def _m(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def face(self, pts, mat, want=None, uv=None):
        P = []; U = []
        for k, p in enumerate(pts):
            p = Vector(p)
            if P and (p - P[-1]).length < 1e-6:
                continue
            P.append(p)
            if uv is not None:
                U.append(uv[k])
        if len(P) > 2 and (P[0] - P[-1]).length < 1e-6:
            P.pop()
            if U:
                U.pop()
        if len(P) < 3:
            return
        n = newell(P)
        if n.length < 1e-9:
            return
        n.normalize()
        if want is not None and n.dot(Vector(want)) < 0:
            P.reverse(); U.reverse(); n = -n
        if not U:
            if abs(n.z) > 0.95:
                t = Vector((1.0, 0.0, 0.0))
            else:
                t = Vector((0.0, 0.0, 1.0)).cross(n).normalized()
            b = n.cross(t)
            U = [(p.dot(t), p.dot(b)) for p in P]
        base = len(self.verts)
        self.verts.extend(P)
        self.faces.append(list(range(base, base + len(P))))
        self.uvs.append(U); self.mi.append(self._m(mat))

    def build(self, coll, root, log=None):
        if not self.faces:
            return None
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([rot3(v) for v in self.verts], [], self.faces)
        uvl = me.uv_layers.new(name='UVMap')
        for pi, poly in enumerate(me.polygons):
            for k, li in enumerate(poly.loop_indices):
                uvl.data[li].uv = self.uvs[pi][k]
        me.polygons.foreach_set('material_index', self.mi)
        for m in self.mats:
            me.materials.append(m)
        me.validate(verbose=False, clean_customdata=False)
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        ob.parent = root
        ob.matrix_parent_inverse = Matrix.Identity(4)
        if log is not None:
            log.append({'name': ob.name, 'verts': len(me.vertices), 'faces': len(me.polygons),
                        'materials': [m.name for m in self.mats]})
        return ob

FACES = {
    '-x': ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)),
    '+x': ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
    '-y': ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)),
    '+y': ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)),
    '-z': ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)),
    '+z': ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)),
}
WANT = {'-x': (-1, 0, 0), '+x': (1, 0, 0), '-y': (0, -1, 0), '+y': (0, 1, 0), '-z': (0, 0, -1), '+z': (0, 0, 1)}

def box(mb, x0, x1, y0, y1, z0, z1, mat, skip=(), fm=None):
    xs = (min(x0, x1), max(x0, x1)); ys = (min(y0, y1), max(y0, y1)); zs = (min(z0, z1), max(z0, z1))
    for k, cs in FACES.items():
        if k in skip:
            continue
        pts = [(xs[a], ys[b], zs[c]) for a, b, c in cs]
        mb.face(pts, (fm or {}).get(k, mat), WANT[k])

def obox(mb, fr, u0, u1, n0, n1, z0, z1, mat, skip=(), fm=None):
    """Box in a (u, n, z) frame. fr(u, n, z) -> (x, y, z). Keys -u +u -n +n -z +z."""
    us = (min(u0, u1), max(u0, u1)); ns = (min(n0, n1), max(n0, n1)); zs = (min(z0, z1), max(z0, z1))
    o = Vector(fr(0, 0, 0)); du = Vector(fr(1, 0, 0)) - o; dn = Vector(fr(0, 1, 0)) - o; dz = Vector((0, 0, 1))
    keymap = {'-x': '-u', '+x': '+u', '-y': '-n', '+y': '+n', '-z': '-z', '+z': '+z'}
    wants = {'-u': -du, '+u': du, '-n': -dn, '+n': dn, '-z': -dz, '+z': dz}
    for k, cs in FACES.items():
        kk = keymap[k]
        if kk in skip:
            continue
        pts = [fr(us[a], ns[b], zs[c]) for a, b, c in cs]
        mb.face(pts, (fm or {}).get(kk, mat), tuple(wants[kk]))

def hexa(mb, bot, top, mat, skip=()):
    """bot/top: 4 corner points each (same order around). Faces: sides 0..3, 'b', 't'."""
    c = sum((Vector(p) for p in bot + top), Vector()) / 8.0
    def add(pts, key):
        if key in skip:
            return
        n = newell([Vector(p) for p in pts])
        ctr = sum((Vector(p) for p in pts), Vector()) / len(pts)
        mb.face(pts, mat, tuple(ctr - c))
    add(list(bot), 'b'); add(list(top), 't')
    for i in range(4):
        j = (i + 1) % 4
        add([bot[i], bot[j], top[j], top[i]], i)

def grid_region(rect, excl):
    """rect minus union(excl) as merged rectangles. rect = (x0, x1, y0, y1)."""
    x0, x1, y0, y1 = rect
    xs = {x0, x1}; ys = {y0, y1}
    for e in excl:
        for v in (e[0], e[1]):
            if x0 < v < x1:
                xs.add(v)
        for v in (e[2], e[3]):
            if y0 < v < y1:
                ys.add(v)
    xs = sorted(xs); ys = sorted(ys); out = []
    for j in range(len(ys) - 1):
        cy = 0.5 * (ys[j] + ys[j + 1]); run = None
        for i in range(len(xs) - 1):
            cx = 0.5 * (xs[i] + xs[i + 1])
            inside = any(e[0] <= cx <= e[1] and e[2] <= cy <= e[3] for e in excl)
            if not inside:
                run = [run[0], xs[i + 1]] if run else [xs[i], xs[i + 1]]
            elif run:
                out.append((run[0], run[1], ys[j], ys[j + 1])); run = None
        if run:
            out.append((run[0], run[1], ys[j], ys[j + 1]))
    return out

def hquad(mb, r, z, mat, up=True):
    x0, x1, y0, y1 = r
    mb.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, (0, 0, 1) if up else (0, 0, -1))

# ---- 2D line helpers for berms ----
def V2(p):
    return Vector((p[0], p[1]))

def offset_line(p, q, d, toward):
    P, Q = V2(p), V2(q); dv = (Q - P).normalized(); nr = Vector((-dv.y, dv.x))
    if (V2(toward) - P).dot(nr) < 0:
        nr = -nr
    return (P + nr * d, Q + nr * d)

def isect(l1, l2):
    p, q = l1; r, s = l2
    d1 = q - p; d2 = s - r
    den = d1.x * d2.y - d1.y * d2.x
    t = ((r.x - p.x) * d2.y - (r.y - p.y) * d2.x) / den
    return p + d1 * t

def P3(v, z):
    return (v.x, v.y, z)
