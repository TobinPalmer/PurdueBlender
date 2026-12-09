"""Shared geometry primitives, footprint constants, and mesh builder for WALC."""
import math
import bpy
import bmesh
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

COLL = "Asset_walc"
ROOT = "AssetRoot_walc"

# Floor elevations and wall plate (metres, local frame: X east, Y north, Z up)
LB, L1, L2, L3, TOP = -5.0, 0.0, 5.5, 10.5, 15.6
FLOOR_T = 0.35


def ccw(poly):
    a = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    return poly if a > 0 else poly[::-1]


def X(py):
    """Floor-plan PDF (130 dpi) pixel row -> local X (east), registered to GIS FID 906."""
    return -16.9 + (860.0 - py) / 11.6


def Y(px):
    """Floor-plan PDF (130 dpi) pixel col -> local Y (north), registered to GIS FID 906."""
    return -44.3 + (1195.0 - px) / 11.6


def R(px0, px1, py0, py1, dx=0.0):
    return (X(py1), X(py0), Y(px1 - dx), Y(px0 - dx))


# GIS FID 906 footprint (lightly regularised) and upper-floor setback over Lecture Hall 1018
GROUND = ccw([
    (-10.8, -44.3), (-0.9, -44.2), (3.7, -39.7), (39.1, -39.7), (39.1, -26.6), (40.0, -26.6),
    (40.0, -12.7), (42.1, -12.7), (42.1, -7.8), (36.0, -7.8), (36.0, 10.7), (39.9, 10.7),
    (39.9, 25.1), (38.8, 25.1), (38.8, 43.9), (-16.9, 43.9), (-16.8, 23.6), (-14.7, 23.6),
    (-14.7, 16.6), (-10.5, 16.6), (-10.5, -18.4), (-16.7, -18.4), (-16.6, -39.7), (-15.4, -39.7),
])
EAST_RECESS_X, RECESS_Y = 30.5, (-18.0, 17.6)
UPPER = ccw([
    (-10.8, -44.3), (-0.9, -44.2), (3.7, -39.7), (39.1, -39.7), (39.1, -26.6), (40.0, -26.6),
    (40.0, -18.0), (30.5, -18.0), (30.5, 17.6), (39.9, 17.6), (39.9, 25.1), (38.8, 25.1),
    (38.8, 43.9), (-16.9, 43.9), (-16.8, 23.6), (-14.7, 23.6), (-14.7, 16.6), (-10.5, 16.6),
    (-10.5, -18.4), (-16.7, -18.4), (-16.6, -39.7), (-15.4, -39.7),
])
PIERS_Y = [(-14.2, -13.0), (-9.1, -7.9), (-4.0, -2.9), (1.0, 2.2), (6.1, 7.3), (11.2, 12.4)]
WEST_X = -10.5
ARCADE_D, ARCADE_H = 2.8, 4.6

# Major multi-story architectural voids
ATRIUM = R(540, 830, 500, 600)          # X: 5.51..14.13, Y: -12.83..12.16
READING_VOID = (-10.5, -2.2, -18.0, 16.6)
MONITOR = (5.0, 17.0, -15.0, 13.5)


class MB:
    """Mesh accumulator grouped by material; supports explicit UVs and smooth-shaded geometry."""

    def __init__(self):
        self.parts = {}

    def poly(self, mat, pts, uvs=None, smooth=False):
        self.parts.setdefault(mat, []).append(([Vector(p) for p in pts], uvs, smooth))

    def box(self, mat, origin, ax, ay, sx, sy, z0, z1, skip=(), end_mat=None):
        o = Vector((origin[0], origin[1]))
        a, b = Vector(ax) * sx, Vector(ay) * sy
        c = [o, o + a, o + a + b, o + b]
        lo = [Vector((p.x, p.y, z0)) for p in c]
        hi = [Vector((p.x, p.y, z1)) for p in c]
        faces = {
            "bottom": [lo[0], lo[3], lo[2], lo[1]],
            "top": [hi[0], hi[1], hi[2], hi[3]],
            "f0": [lo[0], lo[1], hi[1], hi[0]],
            "f1": [lo[1], lo[2], hi[2], hi[1]],
            "f2": [lo[2], lo[3], hi[3], hi[2]],
            "f3": [lo[3], lo[0], hi[0], hi[3]],
        }
        for k, f in faces.items():
            if k not in skip:
                m = end_mat if (end_mat and k in ("f1", "f3")) else mat
                self.poly(m, f)

    def abox(self, mat, x0, x1, y0, y1, z0, z1, skip=()):
        self.box(mat, (min(x0, x1), min(y0, y1)), (1, 0), (0, 1), abs(x1 - x0), abs(y1 - y0), z0, z1, skip)

    def cyl(self, mat, cx, cy, r, z0, z1, n=24, cap=True, smooth=True):
        pts = [Vector((cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n))) for k in range(n)]
        for k in range(n):
            a, b = pts[k], pts[(k + 1) % n]
            self.poly(mat, [(a.x, a.y, z0), (b.x, b.y, z0), (b.x, b.y, z1), (a.x, a.y, z1)], smooth=smooth)
        if cap:
            self.poly(mat, [(p.x, p.y, z1) for p in pts], smooth=False)
            self.poly(mat, [(p.x, p.y, z0) for p in pts[::-1]], smooth=False)

    def hcyl(self, mat, P, Q, r, n=12, smooth=True):
        """Arbitrary 3D tube/pipe/handrail from P to Q."""
        P, Q = Vector(P), Vector(Q)
        axis = Q - P
        L = axis.length
        if L < 1e-5:
            return
        a = axis / L
        ref = Vector((0, 0, 1)) if abs(a.z) < 0.95 else Vector((1, 0, 0))
        u = a.cross(ref).normalized()
        v = a.cross(u).normalized()
        ring0 = [P + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * r for k in range(n)]
        ring1 = [p + axis for p in ring0]
        for k in range(n):
            kn = (k + 1) % n
            self.poly(mat, [ring0[k], ring0[kn], ring1[kn], ring1[k]], smooth=smooth)
        self.poly(mat, ring0[::-1], smooth=False)
        self.poly(mat, ring1, smooth=False)

    def build(self, name, M, parent):
        objs = []
        for mat, items in self.parts.items():
            bm = bmesh.new()
            uvl = bm.loops.layers.uv.new("UVMap")
            for q, uvs, sm in items:
                vs = [bm.verts.new(p) for p in q]
                try:
                    f = bm.faces.new(vs)
                except ValueError:
                    continue
                f.smooth = sm
                if uvs is not None:
                    for l, uv_co in zip(f.loops, uvs):
                        l[uvl].uv = uv_co
                else:
                    n = (q[1] - q[0]).cross(q[2] - q[0])
                    if n.length < 1e-9:
                        continue
                    n.normalize()
                    if abs(n.z) > 0.7:
                        for l in f.loops:
                            l[uvl].uv = (l.vert.co.x, l.vert.co.y)
                    else:
                        t = Vector((-n.y, n.x, 0)).normalized()
                        for l in f.loops:
                            l[uvl].uv = (l.vert.co.dot(t), l.vert.co.z)
            if len(bm.verts) < 60000:
                bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
            me = bpy.data.meshes.new(f"{name}_{mat}")
            bm.to_mesh(me)
            bm.free()
            me.materials.append(M[mat])
            ob = bpy.data.objects.new(f"{name}_{mat}", me)
            bpy.data.collections[COLL].objects.link(ob)
            ob.parent = parent
            objs.append(ob)
        self.parts = {}
        return objs


def seg_frame(A, B):
    A, B = Vector(A), Vector(B)
    d = B - A
    L = d.length
    t = d / L
    return A, t, Vector((t.y, -t.x)), L


def rect_fill(u0, u1, z0, z1, holes):
    zs = sorted({z0, z1, *[h[2] for h in holes if z0 < h[2] < z1], *[h[3] for h in holes if z0 < h[3] < z1]})
    out = []
    for za, zb in zip(zs, zs[1:]):
        zm = (za + zb) / 2
        hs = sorted([(h[0], h[1]) for h in holes if h[2] <= zm <= h[3]])
        u = u0
        for a, b in hs:
            if a > u:
                out.append((u, a, za, zb))
            u = max(u, b)
        if u < u1:
            out.append((u, u1, za, zb))
    return out


def wall(mb, A, B, z0, z1, thick, openings=(), mat="brick", inset=0.2, mull=1.3, frame="frame",
         inner="white", trans=None, units=False, glass_mat="glass", end_mat=None):
    """Straight wall A->B (outer face on line, thickness inward) with framed openings."""
    A, t, n, L = seg_frame(A, B)
    inw = -n
    for (u0, u1, za, zb) in rect_fill(0, L, z0, z1, [o[:4] for o in openings]):
        mb.box(mat, A + t * u0, t, inw, u1 - u0, thick, za, zb, skip=("f2",), end_mat=end_mat)
        p0, p1 = A + t * u0 + inw * thick, A + t * u1 + inw * thick
        mb.poly(inner, [(p1.x, p1.y, za), (p0.x, p0.y, za), (p0.x, p0.y, zb), (p1.x, p1.y, zb)])
    for o in openings:
        u0, u1, za, zb = o[:4]
        kind = o[4] if len(o) > 4 else "win"
        if kind == "void":
            continue
        mb.box(glass_mat, A + t * u0 + inw * inset, t, inw, u1 - u0, 0.025, za, zb)
        p = A + inw * (inset - 0.06)
        fw = 0.08
        mb.box(frame, p + t * u0, t, inw, fw, 0.065, za, zb)
        mb.box(frame, p + t * (u1 - fw), t, inw, fw, 0.065, za, zb)
        mb.box(frame, p + t * u0, t, inw, u1 - u0, 0.065, za, za + fw)
        mb.box(frame, p + t * u0, t, inw, u1 - u0, 0.065, zb - fw, zb)
        w = u1 - u0
        if units and kind == "win":
            nu = max(1, int(round(w / 1.25)))
            uw = w / nu
            for k in range(nu):
                a = u0 + k * uw
                if k:
                    mb.box(frame, p + t * (a - 0.06), t, inw, 0.12, 0.085, za, zb)
                mb.box(frame, p + t * (a + uw / 2 - 0.025), t, inw, 0.05, 0.06, za, zb)
            bars = [za + 0.42, zb - 0.44]
            h = zb - za
            if h > 4.0:
                nseg = int(round((h - 0.85) / 2.2))
                bars += [za + 0.42 + (h - 0.86) * j / nseg for j in range(1, nseg)]
            for zz in bars:
                mb.box(frame, p + t * u0, t, inw, w, 0.06, zz, zz + 0.05)
            continue
        nm = max(0, int(round(w / mull)) - 1)
        for k in range(1, nm + 1):
            mb.box(frame, p + t * (u0 + w * k / (nm + 1) - 0.025), t, inw, 0.05, 0.06, za, zb)
        if kind == "door":
            mb.box(frame, p + t * u0, t, inw, w, 0.07, za + 2.35, za + 2.45)
        elif trans:
            k = 1
            while za + k * trans < zb - 0.3:
                zz = za + k * trans
                mb.box(frame, p + t * u0, t, inw, w, 0.06, zz, zz + 0.05)
                k += 1
        elif zb - za > 2.6:
            bars = [za + (zb - za) * 0.72] if zb - za < 6 else [za + 2.6 + k * 2.4 for k in range(int((zb - za - 2.6) / 2.4))]
            for zz in bars:
                mb.box(frame, p + t * u0, t, inw, w, 0.06, zz, zz + 0.06)


def band(mb, A, B, z0, z1, proj=0.08, mat="stone", ext=0.05):
    A, t, n, L = seg_frame(A, B)
    mb.box(mat, A - t * ext + n * proj, t, -n, L + 2 * ext, proj + 0.05, z0, z1)


def inside(p, poly):
    c = False
    n = len(poly)
    for k in range(n):
        a, b = poly[k], poly[(k + 1) % n]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            c = not c
    return c


def slab(mb, mat, poly, holes, z, z_under=None, under_mat="white"):
    verts, edges = [], []

    def loop(pts):
        i0 = len(verts)
        verts.extend(Vector(p) for p in pts)
        edges.extend((i0 + k, i0 + (k + 1) % len(pts)) for k in range(len(pts)))
    loop(poly)
    hp = [[(h[0], h[2]), (h[1], h[2]), (h[1], h[3]), (h[0], h[3])] for h in holes]
    for h in hp:
        loop(h)
    ov, _, of, _, _, _ = delaunay_2d_cdt(verts, edges, [], 0, 1e-4)
    for f in of:
        P = [ov[q] for q in f]
        c = ((P[0].x + P[1].x + P[2].x) / 3, (P[0].y + P[1].y + P[2].y) / 3)
        if not inside(c, poly) or any(inside(c, h) for h in hp):
            continue
        tri = [Vector((p.x, p.y, z)) for p in P]
        if (tri[1] - tri[0]).cross(tri[2] - tri[0]).z < 0:
            tri = tri[::-1]
        mb.poly(mat, tri)
        if z_under is not None:
            mb.poly(under_mat, [Vector((v.x, v.y, z_under)) for v in tri][::-1])


def strut(mb, P, Q, w, d, mat="steel"):
    P, Q = Vector(P), Vector(Q)
    a = Q - P
    L = a.length
    if L < 1e-5:
        return
    a.normalize()
    side = Vector((-a.y, a.x, 0)).normalized() if abs(a.z) < 0.99 else Vector((0, 1, 0))
    up = side.cross(a).normalized()
    c = [P + side * s * d / 2 + up * u * w / 2 for (s, u) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    e = [p + a * L for p in c]
    for k in range(4):
        mb.poly(mat, [c[k], c[(k + 1) % 4], e[(k + 1) % 4], e[k]])
    mb.poly(mat, c[::-1])
    mb.poly(mat, e)


def grid(box, sx, sy, margin=1.2):
    x0, x1, y0, y1 = box
    nx = max(1, int((x1 - x0 - 2 * margin) / sx))
    ny = max(1, int((y1 - y0 - 2 * margin) / sy))
    for i in range(nx):
        for j in range(ny):
            yield (
                x0 + margin + (i + 0.5) * (x1 - x0 - 2 * margin) / nx,
                y0 + margin + (j + 0.5) * (y1 - y0 - 2 * margin) / ny,
            )


def clamp_box(box, poly, pad=0.6):
    x0, x1, y0, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def span(c, along_x):
        hits = []
        n = len(poly)
        for k in range(n):
            a, b = poly[k], poly[(k + 1) % n]
            (ua, va), (ub, vb) = ((a[0], a[1]), (b[0], b[1])) if along_x else ((a[1], a[0]), (b[1], b[0]))
            if (va > c) != (vb > c):
                hits.append(ua + (c - va) * (ub - ua) / (vb - va))
        hits.sort()
        m = cx if along_x else cy
        for u0, u1 in zip(hits[0::2], hits[1::2]):
            if u0 <= m <= u1:
                return u0, u1
        return None

    sx, sy = span(cy, True), span(cx, False)
    if sx:
        x0, x1 = max(x0, sx[0] + pad), min(x1, sx[1] - pad)
    if sy:
        y0, y1 = max(y0, sy[0] + pad), min(y1, sy[1] - pad)
    return (x0, x1, y0, y1)
