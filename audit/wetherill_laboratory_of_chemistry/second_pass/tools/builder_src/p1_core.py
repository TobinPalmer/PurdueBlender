"""R. B. Wetherill Laboratory of Chemistry: second-pass builder (Rossen batch, 2026-12-07).

Headless and deterministic. Run through the throttled wrapper:

  python audit/second_pass_rossen_next30/tools/run_blender.py --building wetherill_laboratory_of_chemistry -- \
      --python modular/buildings/build_wetherill_laboratory_of_chemistry_second_pass.py -- [--base B] [--out O]

It opens the first-pass asset (SHA-256 e94d053c..., kept as an exact cache copy) and does the following:
  * deletes the first-pass exterior shell (perimeter walls, simple windows, cornice, entry, reliefs, text);
  * rebuilds the exterior from the second-pass research (audit/wetherill_laboratory_of_chemistry/second_pass/);
  * keeps every first-pass interior object by name, gives it new geometry or a new position at the
    evidence-based floor levels, and adds the missing interior;
  * re-levels the first-pass rooftop units onto the 17.5 m flat roof and moves those that sat over the light wells;
  * then saves the asset compressed with procedural materials only.

Coordinates: the building frame (BF) is axis-aligned. It is turned 0.38 deg CCW into the asset-local frame
(+X east, +Y north, metres, origin at the manifest placement origin). Every vertex is rotated once, at mesh creation.
"""
import bpy, math, os, sys, json, hashlib, argparse, re, time
from mathutils import Vector, Matrix

ID = 'wetherill_laboratory_of_chemistry'
WC = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30'
CACHE = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\wetherill_laboratory_of_chemistry'
BASE_DEFAULT = os.path.join(CACHE, 'assets', 'base_e94d053c69ce.blend')
BASE_SHA = 'e94d053c69ce3ca462e0bbee0f44f8c395c39e880964c72c9b8425ef847790c7'
OUT_DEFAULT = os.path.join(WC, 'modular', 'buildings', ID + '.blend')
COLL = 'Asset_' + ID
ROOT = 'AssetRoot_' + ID
THETA = math.radians(0.38)
_S, _C = math.sin(THETA), math.cos(THETA)
T0 = time.time()


def log(*a):
    print('[WTHR %6.1fs]' % (time.time() - T0), *a, flush=True)


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def to_local(p):
    x, y, z = p
    return (x * _C - y * _S, x * _S + y * _C, z)


# ----------------------------------------------------------------------------------------------
# Geometry accumulator
# ----------------------------------------------------------------------------------------------

def newell(pts):
    nx = ny = nz = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1, z1 = pts[i]
        x2, y2, z2 = pts[(i + 1) % n]
        nx += (y1 - y2) * (z1 + z2)
        ny += (z1 - z2) * (x1 + x2)
        nz += (x1 - x2) * (y1 + y2)
    return nx, ny, nz


BOXF = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))


class Acc:
    """Collects vertices, faces and a material name per face (all in BF metres)."""

    def __init__(self):
        self.v = []
        self.f = []
        self.fm = []

    def poly(self, pts, mat, n=None):
        if len(pts) < 3:
            return
        nn = newell(pts)
        area2 = math.sqrt(nn[0] ** 2 + nn[1] ** 2 + nn[2] ** 2)
        if area2 < 1e-7:
            return
        if n is not None and (nn[0] * n[0] + nn[1] * n[1] + nn[2] * n[2]) < 0:
            pts = list(reversed(pts))
        i = len(self.v)
        self.v.extend(pts)
        self.f.append(tuple(range(i, i + len(pts))))
        self.fm.append(mat)

    def box(self, x0, y0, z0, x1, y1, z1, mat):
        if x1 < x0: x0, x1 = x1, x0
        if y1 < y0: y0, y1 = y1, y0
        if z1 < z0: z0, z1 = z1, z0
        if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
            return
        i = len(self.v)
        self.v.extend([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                       (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])
        for f in BOXF:
            self.f.append((i + f[0], i + f[1], i + f[2], i + f[3]))
            self.fm.append(mat)

    def obox(self, o, a, b, c, mat):
        """Oriented box: origin corner o, edge vectors a, b, c (right-handed: a x b . c > 0)."""
        ox, oy, oz = o
        P = []
        for (i, j, k) in ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)):
            P.append((ox + a[0] * i + b[0] * j + c[0] * k, oy + a[1] * i + b[1] * j + c[1] * k,
                      oz + a[2] * i + b[2] * j + c[2] * k))
        cr = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
        if cr[0] * c[0] + cr[1] * c[1] + cr[2] * c[2] < 0:
            P = [P[1], P[0], P[3], P[2], P[5], P[4], P[7], P[6]]
        i = len(self.v)
        self.v.extend(P)
        for f in BOXF:
            self.f.append((i + f[0], i + f[1], i + f[2], i + f[3]))
            self.fm.append(mat)

    def beam(self, p0, p1, w, h, mat, up=(0, 0, 1)):
        """Box of width w (horizontal) and height h centred on the segment p0-p1."""
        d = Vector(p1) - Vector(p0)
        L = d.length
        if L < 1e-5:
            return
        dn = d / L
        u = Vector(up)
        s = dn.cross(u)
        if s.length < 1e-6:
            s = dn.cross(Vector((1, 0, 0)))
        s.normalize()
        t = s.cross(dn)
        t.normalize()
        o = Vector(p0) - s * (w / 2) - t * (h / 2)
        self.obox(tuple(o), tuple(s * w), tuple(d), tuple(t * h), mat)

    def cyl(self, cx, cy, z0, z1, r, mat, n=12, cap=True, r1=None):
        r1 = r if r1 is None else r1
        i0 = len(self.v)
        for k in range(n):
            a = 2 * math.pi * k / n
            self.v.append((cx + r * math.cos(a), cy + r * math.sin(a), z0))
        for k in range(n):
            a = 2 * math.pi * k / n
            self.v.append((cx + r1 * math.cos(a), cy + r1 * math.sin(a), z1))
        for k in range(n):
            k2 = (k + 1) % n
            self.f.append((i0 + k, i0 + k2, i0 + n + k2, i0 + n + k))
            self.fm.append(mat)
        if cap:
            self.f.append(tuple(i0 + k for k in reversed(range(n))))
            self.fm.append(mat)
            self.f.append(tuple(i0 + n + k for k in range(n)))
            self.fm.append(mat)

    def sphere(self, cx, cy, cz, r, mat, nu=10, nv=6):
        i0 = len(self.v)
        self.v.append((cx, cy, cz - r))
        for j in range(1, nv):
            phi = -math.pi / 2 + math.pi * j / nv
            for k in range(nu):
                a = 2 * math.pi * k / nu
                self.v.append((cx + r * math.cos(phi) * math.cos(a), cy + r * math.cos(phi) * math.sin(a),
                               cz + r * math.sin(phi)))
        top = len(self.v)
        self.v.append((cx, cy, cz + r))
        for k in range(nu):
            k2 = (k + 1) % nu
            self.f.append((i0, i0 + 1 + k2, i0 + 1 + k))
            self.fm.append(mat)
        for j in range(nv - 2):
            b = i0 + 1 + j * nu
            for k in range(nu):
                k2 = (k + 1) % nu
                self.f.append((b + k, b + k2, b + nu + k2, b + nu + k))
                self.fm.append(mat)
        b = i0 + 1 + (nv - 2) * nu
        for k in range(nu):
            k2 = (k + 1) % nu
            self.f.append((b + k, b + k2, top))
            self.fm.append(mat)

    def extend(self, other):
        i = len(self.v)
        self.v.extend(other.v)
        for f in other.f:
            self.f.append(tuple(i + k for k in f))
        self.fm.extend(other.fm)


class Face:
    """An axis-aligned facade plane. u runs along +X (axis 'y') or +Y (axis 'x'); d is the outward offset."""

    def __init__(self, axis, c, sign, name=''):
        self.axis, self.c, self.sign, self.name = axis, c, sign, name

    def p(self, u, d, z):
        if self.axis == 'y':
            return (u, self.c + self.sign * d, z)
        return (self.c + self.sign * d, u, z)

    def n(self):
        return (0.0, float(self.sign), 0.0) if self.axis == 'y' else (float(self.sign), 0.0, 0.0)

    def un(self):
        return (1.0, 0.0, 0.0) if self.axis == 'y' else (0.0, 1.0, 0.0)

    def box(self, acc, u0, u1, d0, d1, z0, z1, mat):
        a = self.p(u0, d0, z0)
        b = self.p(u1, d1, z1)
        acc.box(a[0], a[1], a[2], b[0], b[1], b[2], mat)

    def quad(self, acc, u0, u1, z0, z1, d, mat, out=True):
        n = self.n() if out else tuple(-k for k in self.n())
        acc.poly([self.p(u0, d, z0), self.p(u1, d, z0), self.p(u1, d, z1), self.p(u0, d, z1)], mat, n)

    def polyuz(self, acc, pts_uz, d, mat, out=True):
        n = self.n() if out else tuple(-k for k in self.n())
        acc.poly([self.p(u, d, z) for (u, z) in pts_uz], mat, n)

    def prism(self, acc, pts_uz, d0, d1, mat):
        """Extrude a (u, z) polygon between offsets d0 and d1."""
        self.polyuz(acc, pts_uz, d1, mat, out=True)
        self.polyuz(acc, pts_uz, d0, mat, out=False)
        m = len(pts_uz)
        cu = sum(p[0] for p in pts_uz) / m
        cz = sum(p[1] for p in pts_uz) / m
        for i in range(m):
            (u0, z0), (u1, z1) = pts_uz[i], pts_uz[(i + 1) % m]
            # side normal: perpendicular to the edge, away from the centroid (in u-z), mapped to 3D
            eu, ez = u1 - u0, z1 - z0
            nu, nz = ez, -eu
            if nu * ((u0 + u1) / 2 - cu) + nz * ((z0 + z1) / 2 - cz) < 0:
                nu, nz = -nu, -nz
            un = self.un()
            nv = (un[0] * nu, un[1] * nu, nz)
            acc.poly([self.p(u0, d0, z0), self.p(u1, d0, z1), self.p(u1, d1, z1), self.p(u0, d1, z0)], mat, nv)


# ----------------------------------------------------------------------------------------------
# Rings, offsets and profile sweeps
# ----------------------------------------------------------------------------------------------

def seg_normals(pts, closed):
    n = len(pts)
    segs = n if closed else n - 1
    out = []
    for i in range(segs):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        out.append(((y1 - y0) / L, -(x1 - x0) / L))
    return out


def mitres(pts, closed):
    nr = seg_normals(pts, closed)
    n = len(pts)
    out = []
    for i in range(n):
        if closed:
            a, b = nr[i - 1], nr[i % len(nr)]
        elif i == 0:
            a = b = nr[0]
        elif i == n - 1:
            a = b = nr[-1]
        else:
            a, b = nr[i - 1], nr[i]
        k = 1.0 / (1.0 + a[0] * b[0] + a[1] * b[1])
        out.append(((a[0] + b[0]) * k, (a[1] + b[1]) * k))
    return out


def offset_pts(pts, d, closed=True):
    m = mitres(pts, closed)
    return [(p[0] + d * q[0], p[1] + d * q[1]) for p, q in zip(pts, m)]


def sweep(acc, pts, profile, mat, closed=False, caps=True):
    """Sweep a (d, z) profile (d = outward offset from the wall line) along a CCW wall polyline."""
    n = len(pts)
    nr = seg_normals(pts, closed)
    mt = mitres(pts, closed)
    segs = len(nr)
    rings = [[(pts[i][0] + d * mt[i][0], pts[i][1] + d * mt[i][1], z) for i in range(n)] for (d, z) in profile]
    for j in range(len(profile) - 1):
        (d0, z0), (d1, z1) = profile[j], profile[j + 1]
        dd, dz = d1 - d0, z1 - z0
        L = math.hypot(dd, dz)
        if L < 1e-6:
            continue
        nd, nz = dz / L, -dd / L
        A, B = rings[j], rings[j + 1]
        for i in range(segs):
            i2 = (i + 1) % n
            nv = (nd * nr[i][0], nd * nr[i][1], nz)
            acc.poly([A[i], A[i2], B[i2], B[i]], mat, nv)
    if caps and not closed:
        for idx, sgn, seg in ((0, -1, 0), (n - 1, 1, segs - 1)):
            (x0, y0), (x1, y1) = pts[seg], pts[seg + 1]
            L = math.hypot(x1 - x0, y1 - y0)
            dv = ((x1 - x0) / L * sgn, (y1 - y0) / L * sgn, 0.0)
            acc.poly([rings[j][idx] for j in range(len(profile))], mat, dv)


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def in_rect(x, y, r, eps=0.0):
    return r[0] - eps < x < r[2] + eps and r[1] - eps < y < r[3] + eps


def slab_cells(acc, poly, holes, z0, z1, mat_top, mat_bot, mat_side, extra_x=(), extra_y=(), top_fn=None,
               sides=True):
    """Fill a rectilinear polygon minus rectangular holes with box cells (no booleans)."""
    xs = sorted(set([round(p[0], 4) for p in poly] + [round(h[0], 4) for h in holes] +
                    [round(h[2], 4) for h in holes] + [round(v, 4) for v in extra_x]))
    ys = sorted(set([round(p[1], 4) for p in poly] + [round(h[1], 4) for h in holes] +
                    [round(h[3], 4) for h in holes] + [round(v, 4) for v in extra_y]))
    nx, ny = len(xs) - 1, len(ys) - 1
    inc = [[False] * ny for _ in range(nx)]
    for i in range(nx):
        cx = (xs[i] + xs[i + 1]) / 2
        for j in range(ny):
            cy = (ys[j] + ys[j + 1]) / 2
            if point_in_poly(cx, cy, poly) and not any(in_rect(cx, cy, h) for h in holes):
                inc[i][j] = True
    for i in range(nx):
        for j in range(ny):
            if not inc[i][j]:
                continue
            x0, x1, y0, y1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
            mt = top_fn((x0 + x1) / 2, (y0 + y1) / 2) if top_fn else mat_top
            if mt is not None:
                acc.poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], mt, (0, 0, 1))
            if mat_bot is not None:
                acc.poly([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], mat_bot, (0, 0, -1))
            if not sides or mat_side is None:
                continue
            if i == 0 or not inc[i - 1][j]:
                acc.poly([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], mat_side, (-1, 0, 0))
            if i == nx - 1 or not inc[i + 1][j]:
                acc.poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], mat_side, (1, 0, 0))
            if j == 0 or not inc[i][j - 1]:
                acc.poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], mat_side, (0, -1, 0))
            if j == ny - 1 or not inc[i][j + 1]:
                acc.poly([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], mat_side, (0, 1, 0))


# ----------------------------------------------------------------------------------------------
# Walls with openings (outer face, inner face, reveals; no booleans)
# ----------------------------------------------------------------------------------------------

def wall(acc, face, u0, u1, z0, z1, T, openings, matfn, inner_mat, ucuts=(), zcuts=(), top=True, bottom=False,
         caps=(False, False)):
    ops = [o for o in openings if o[1] > u0 + 1e-6 and o[0] < u1 - 1e-6 and o[3] > z0 + 1e-6 and o[2] < z1 - 1e-6]
    us = set([u0, u1])
    zs = set([z0, z1])
    for o in ops:
        us.update([max(u0, o[0]), min(u1, o[1])])
        zs.update([max(z0, o[2]), min(z1, o[3])])
    us.update([u for u in ucuts if u0 < u < u1])
    zs.update([z for z in zcuts if z0 < z < z1])
    us = sorted(set(round(u, 5) for u in us))
    zs = sorted(set(round(z, 5) for z in zs))
    for i in range(len(us) - 1):
        ua, ub = us[i], us[i + 1]
        cu = (ua + ub) / 2
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            cz = (za + zb) / 2
            if any(o[0] < cu < o[1] and o[2] < cz < o[3] for o in ops):
                continue
            face.quad(acc, ua, ub, za, zb, 0.0, matfn(cu, cz), out=True)
            if inner_mat is not None:
                face.quad(acc, ua, ub, za, zb, -T, inner_mat, out=False)
    un = face.un()
    fn = face.n()
    for o in ops:
        a0, a1 = max(u0, o[0]), min(u1, o[1])
        b0, b1 = max(z0, o[2]), min(z1, o[3])
        rm = o[4]
        acc.poly([face.p(a0, 0, b0), face.p(a0, -T, b0), face.p(a0, -T, b1), face.p(a0, 0, b1)], rm, un)
        acc.poly([face.p(a1, 0, b0), face.p(a1, -T, b0), face.p(a1, -T, b1), face.p(a1, 0, b1)], rm,
                 (-un[0], -un[1], 0))
        acc.poly([face.p(a0, 0, b1), face.p(a1, 0, b1), face.p(a1, -T, b1), face.p(a0, -T, b1)], rm, (0, 0, -1))
        acc.poly([face.p(a0, 0, b0), face.p(a1, 0, b0), face.p(a1, -T, b0), face.p(a0, -T, b0)], rm, (0, 0, 1))
    capm = matfn((u0 + u1) / 2, z1 - 0.01)
    if top:
        acc.poly([face.p(u0, 0, z1), face.p(u1, 0, z1), face.p(u1, -T, z1), face.p(u0, -T, z1)], capm, (0, 0, 1))
    if bottom:
        acc.poly([face.p(u0, 0, z0), face.p(u1, 0, z0), face.p(u1, -T, z0), face.p(u0, -T, z0)], capm, (0, 0, -1))
    if caps[0]:
        acc.poly([face.p(u0, 0, z0), face.p(u0, -T, z0), face.p(u0, -T, z1), face.p(u0, 0, z1)], capm,
                 (-un[0], -un[1], 0))
    if caps[1]:
        acc.poly([face.p(u1, 0, z0), face.p(u1, -T, z0), face.p(u1, -T, z1), face.p(u1, 0, z1)], capm, un)


# ----------------------------------------------------------------------------------------------
# Text to mesh (incised inscriptions, signs); the temporary font objects are removed afterwards
# ----------------------------------------------------------------------------------------------

_TEXT_CACHE = {}
_FONTS = {}


def get_font(kind):
    if kind in _FONTS:
        return _FONTS[kind]
    paths = {'serif': [r'C:\Windows\Fonts\times.ttf'], 'sans': [r'C:\Windows\Fonts\arialbd.ttf'],
             'sansreg': [r'C:\Windows\Fonts\arial.ttf']}.get(kind, [])
    f = None
    for p in paths:
        if os.path.exists(p):
            f = bpy.data.fonts.load(p, check_existing=True)
            break
    _FONTS[kind] = f
    return f


def text_polys(body, size, kind='serif', extrude=0.004, spacing=1.0):
    """Return polygons [(x, y, z), ...] of the text in a local frame (x right, y up, z out), centred."""
    key = (body, round(size, 4), kind, round(extrude, 4), spacing)
    if key in _TEXT_CACHE:
        return _TEXT_CACHE[key]
    cu = bpy.data.curves.new('_tmp_text', 'FONT')
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.resolution_u = 3
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.space_character = spacing
    f = get_font(kind)
    if f is not None:
        cu.font = f
    ob = bpy.data.objects.new('_tmp_text', cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    polys = []
    vs = [tuple(v.co) for v in me.vertices]
    for p in me.polygons:
        polys.append([vs[k] for k in p.vertices])
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    bpy.data.meshes.remove(me)
    _TEXT_CACHE[key] = polys
    return polys


def text_on_face(acc, face, body, uc, zc, d, size, mat, kind='serif', extrude=0.004, spacing=1.0, mirror_u=False):
    """Place text on a facade plane: text x -> +u (or -u when the face is read from the -u side), text z -> outward."""
    polys = text_polys(body, size, kind, extrude, spacing)
    # A viewer facing the face sees +u to the right when the outward normal is -Y (south) or +X (east).
    sgn = 1.0
    n = face.n()
    if (face.axis == 'y' and face.sign > 0) or (face.axis == 'x' and face.sign < 0):
        sgn = -1.0
    if mirror_u:
        sgn = -sgn
    for P in polys:
        pts = [face.p(uc + sgn * x, d + z + extrude, zc + y) for (x, y, z) in P]
        acc.poly(pts, mat)


def text_in_frame(acc, body, origin, xdir, ydir, size, mat, kind='sans', extrude=0.01, spacing=1.0):
    """Place text with its x along xdir, y along ydir and z along xdir x ydir (all BF unit vectors)."""
    polys = text_polys(body, size, kind, extrude, spacing)
    X, Y = Vector(xdir), Vector(ydir)
    Z = X.cross(Y)
    O = Vector(origin)
    for P in polys:
        pts = [tuple(O + X * x + Y * y + Z * (z + extrude)) for (x, y, z) in P]
        acc.poly(pts, mat)
