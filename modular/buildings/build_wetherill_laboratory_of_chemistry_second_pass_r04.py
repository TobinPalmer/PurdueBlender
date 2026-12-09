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




# ----------------------------------------------------------------------------------------------
# Materials (procedural only; get-or-create by name, node tree rebuilt every run)
# ----------------------------------------------------------------------------------------------

def _inp(node, *names):
    for n in names:
        if n in node.inputs:
            return node.inputs[n]
    return None


def _set(node, names, val):
    s = _inp(node, *names) if isinstance(names, (tuple, list)) else _inp(node, names)
    if s is not None:
        try:
            s.default_value = val
        except Exception:
            pass
    return s


def _new_mat(name):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    out.location = (600, 0)
    return m, nt, out


def _rgba(c):
    return (c[0], c[1], c[2], 1.0)


def _principled(nt, color, rough, metal=0.0, spec=0.5):
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.location = (300, 0)
    _set(b, 'Base Color', _rgba(color))
    _set(b, 'Roughness', rough)
    _set(b, 'Metallic', metal)
    _set(b, ('Specular IOR Level', 'Specular'), spec)
    return b


def _uv(nt):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    tc.location = (-900, 0)
    return tc.outputs['UV']


def _ramp(nt, fac_socket, c0, c1, p0=0.3, p1=0.7):
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position = p0
    r.color_ramp.elements[0].color = _rgba(c0)
    r.color_ramp.elements[1].position = p1
    r.color_ramp.elements[1].color = _rgba(c1)
    nt.links.new(fac_socket, r.inputs['Fac'])
    return r.outputs['Color']


def _noise(nt, vec, scale, detail=4.0, rough=0.55):
    n = nt.nodes.new('ShaderNodeTexNoise')
    _set(n, 'Scale', scale)
    _set(n, 'Detail', detail)
    _set(n, 'Roughness', rough)
    nt.links.new(vec, n.inputs['Vector'])
    return n.outputs['Fac']


def _bump(nt, b, height_socket, strength, dist=0.02, invert=False):
    bn = nt.nodes.new('ShaderNodeBump')
    bn.invert = invert
    _set(bn, 'Strength', strength)
    _set(bn, 'Distance', dist)
    nt.links.new(height_socket, bn.inputs['Height'])
    nt.links.new(bn.outputs['Normal'], b.inputs['Normal'])


def mat_plain(name, color, rough=0.6, metal=0.0, spec=0.5, noise=0.0, emit=None, estr=0.0):
    m, nt, out = _new_mat(name)
    b = _principled(nt, color, rough, metal, spec)
    if noise > 0:
        uv = _uv(nt)
        f = _noise(nt, uv, 6.0)
        c0 = tuple(max(0.0, k * (1 - noise)) for k in color)
        c1 = tuple(min(1.0, k * (1 + noise)) for k in color)
        nt.links.new(_ramp(nt, f, c0, c1), b.inputs['Base Color'])
    if emit is not None:
        _set(b, ('Emission Color', 'Emission'), _rgba(emit))
        _set(b, 'Emission Strength', estr)
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_brick(name, c1, c2, mortar, bw=0.2127, rh=0.0677, ms=0.0095, rough=0.84):
    m, nt, out = _new_mat(name)
    b = _principled(nt, c1, rough)
    uv = _uv(nt)
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = 0.5
    br.offset_frequency = 2
    br.squash = 1.0
    br.squash_frequency = 1
    _set(br, 'Scale', 1.0)
    _set(br, 'Mortar Size', ms)
    _set(br, 'Mortar Smooth', 0.12)
    _set(br, 'Bias', -0.08)
    _set(br, 'Brick Width', bw)
    _set(br, 'Row Height', rh)
    nt.links.new(uv, br.inputs['Vector'])
    # Multi-scale brick variegation: subtle kiln-fired crimson/russet/clinker variation across wall
    f1 = _noise(nt, uv, 3.2, 4.0, 0.6)
    f2 = _noise(nt, uv, 0.75, 2.0, 0.5)
    c1a = tuple(k * 0.72 for k in c1)
    c1b = tuple(min(1.0, k * 1.18) for k in c1)
    nt.links.new(_ramp(nt, f1, c1a, c1b, 0.25, 0.75), br.inputs['Color1'])
    c2a = tuple(k * 0.78 for k in c2)
    c2b = tuple(min(1.0, k * 1.25) for k in c2)
    nt.links.new(_ramp(nt, f2, c2a, c2b, 0.30, 0.72), br.inputs['Color2'])
    br.inputs['Mortar'].default_value = _rgba(mortar)
    nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
    _bump(nt, b, br.outputs['Fac'], 0.32, 0.012, invert=True)
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_stone(name, c0, c1, rough=0.68, scale=1.6, bump=0.08, joints=False):
    m, nt, out = _new_mat(name)
    b = _principled(nt, c1, rough)
    uv = _uv(nt)
    f = _noise(nt, uv, scale, 5.0, 0.6)
    col_out = _ramp(nt, f, c0, c1, 0.22, 0.78)
    if joints:
        # Subtle dressed Indiana limestone ashlar joints & per-block tonal nuance
        br = nt.nodes.new('ShaderNodeTexBrick')
        br.offset = 0.5
        br.offset_frequency = 2
        _set(br, 'Scale', 1.0)
        _set(br, 'Mortar Size', 0.005)
        _set(br, 'Mortar Smooth', 0.35)
        _set(br, 'Brick Width', 1.35)
        _set(br, 'Row Height', 0.52)
        nt.links.new(uv, br.inputs['Vector'])
        nt.links.new(col_out, br.inputs['Color1'])
        br.inputs['Color2'].default_value = _rgba(tuple(k * 0.94 for k in c1))
        br.inputs['Mortar'].default_value = _rgba(tuple(k * 0.76 for k in c0))
        nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
        _bump(nt, b, br.outputs['Fac'], 0.14, 0.006, invert=True)
    else:
        nt.links.new(col_out, b.inputs['Base Color'])
        f2 = _noise(nt, uv, 40.0, 3.0, 0.5)
        _bump(nt, b, f2, bump, 0.005)
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_ashlar(name, c0, c1, mortar, bw=1.25, rh=0.46, rough=0.7):
    m, nt, out = _new_mat(name)
    b = _principled(nt, c1, rough)
    uv = _uv(nt)
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = 0.5
    br.offset_frequency = 2
    _set(br, 'Scale', 1.0)
    _set(br, 'Mortar Size', 0.012)
    _set(br, 'Mortar Smooth', 0.2)
    _set(br, 'Brick Width', bw)
    _set(br, 'Row Height', rh)
    nt.links.new(uv, br.inputs['Vector'])
    f = _noise(nt, uv, 1.8, 4.0)
    nt.links.new(_ramp(nt, f, c0, c1, 0.3, 0.7), br.inputs['Color1'])
    br.inputs['Color2'].default_value = _rgba(tuple(k * 0.97 for k in c1))
    br.inputs['Mortar'].default_value = _rgba(mortar)
    nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
    _bump(nt, b, br.outputs['Fac'], 0.35, 0.012, invert=True)
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_tile(name, c0, c1, period=0.22, course=0.34):
    """Weathered crimson-terracotta ribbed barrel clay roof tile with crisp fluted ribs and course shadow."""
    m, nt, out = _new_mat(name)
    b = _principled(nt, c1, 0.58)
    uv = _uv(nt)
    w = nt.nodes.new('ShaderNodeTexWave')
    w.wave_type = 'BANDS'
    w.bands_direction = 'X'
    w.wave_profile = 'SIN'
    _set(w, 'Scale', 1.0 / period)
    _set(w, 'Distortion', 0.0)
    nt.links.new(uv, w.inputs['Vector'])
    w2 = nt.nodes.new('ShaderNodeTexWave')
    w2.wave_type = 'BANDS'
    w2.bands_direction = 'Y'
    w2.wave_profile = 'SAW'
    _set(w2, 'Scale', 1.0 / course)
    _set(w2, 'Distortion', 0.0)
    nt.links.new(uv, w2.inputs['Vector'])
    # Combine strong vertical rib shading + horizontal course overlap + subtle weathering mottling
    m1 = nt.nodes.new('ShaderNodeMath')
    m1.operation = 'MULTIPLY'
    nt.links.new(w.outputs['Fac'], m1.inputs[0])
    m1.inputs[1].default_value = 0.55
    m2 = nt.nodes.new('ShaderNodeMath')
    m2.operation = 'MULTIPLY'
    nt.links.new(w2.outputs['Fac'], m2.inputs[0])
    m2.inputs[1].default_value = 0.25
    add1 = nt.nodes.new('ShaderNodeMath')
    add1.operation = 'ADD'
    nt.links.new(m1.outputs[0], add1.inputs[0])
    nt.links.new(m2.outputs[0], add1.inputs[1])
    f = _noise(nt, uv, 0.9, 4.0, 0.6)
    m3 = nt.nodes.new('ShaderNodeMath')
    m3.operation = 'MULTIPLY'
    nt.links.new(f, m3.inputs[0])
    m3.inputs[1].default_value = 0.35
    add2 = nt.nodes.new('ShaderNodeMath')
    add2.operation = 'ADD'
    nt.links.new(add1.outputs[0], add2.inputs[0])
    nt.links.new(m3.outputs[0], add2.inputs[1])
    nt.links.new(_ramp(nt, add2.outputs[0], c0, c1, 0.15, 0.95), b.inputs['Base Color'])
    # Strong fluted tile rib bump combined with course lap
    bh = nt.nodes.new('ShaderNodeMath')
    bh.operation = 'ADD'
    nt.links.new(m1.outputs[0], bh.inputs[0])
    nt.links.new(m2.outputs[0], bh.inputs[1])
    _bump(nt, b, bh.outputs[0], 0.85, 0.045)
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_ceiling_grid(name, c_tile=(0.82, 0.80, 0.76), c_bar=(0.64, 0.63, 0.60), cell=0.61):
    """2x2 ft suspended acoustic ceiling tile with crisp recessed T-bar grid and subtle warm mineral speckle."""
    m, nt, out = _new_mat(name)
    b = _principled(nt, c_tile, 0.88)
    uv = _uv(nt)
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = 0.0
    br.offset_frequency = 1
    _set(br, 'Scale', 1.0)
    _set(br, 'Mortar Size', 0.018)
    _set(br, 'Mortar Smooth', 0.08)
    _set(br, 'Brick Width', cell)
    _set(br, 'Row Height', cell)
    nt.links.new(uv, br.inputs['Vector'])
    f = _noise(nt, uv, 24.0, 5.0, 0.65)
    c0 = tuple(k * 0.94 for k in c_tile)
    nt.links.new(_ramp(nt, f, c0, c_tile, 0.3, 0.75), br.inputs['Color1'])
    br.inputs['Color2'].default_value = _rgba(c_tile)
    br.inputs['Mortar'].default_value = _rgba(c_bar)
    nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
    _bump(nt, b, br.outputs['Fac'], 0.22, 0.008, invert=True)
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_glass(name, trans=(0.5, 0.53, 0.53), refl=(0.85, 0.88, 0.9), base=0.06):
    m, nt, out = _new_mat(name)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs['Color'].default_value = _rgba(trans)
    gl = nt.nodes.new('ShaderNodeBsdfGlossy')
    gl.inputs['Color'].default_value = _rgba(refl)
    _set(gl, 'Roughness', 0.03)
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    _set(lw, 'Blend', 0.35)
    ad = nt.nodes.new('ShaderNodeMath')
    ad.operation = 'ADD'
    ad.use_clamp = True
    nt.links.new(lw.outputs['Fresnel'], ad.inputs[0])
    ad.inputs[1].default_value = base
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(ad.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    try:
        m.blend_method = 'HASHED'
    except Exception:
        pass
    return m


def mat_emit(name, color, strength):
    m, nt, out = _new_mat(name)
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = _rgba(color)
    e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    return m


P = 'WTHR2 | '
MATDEF = {
    # exterior
    # colours re-set from research RR7 / sources/color_calibration_samples.jpg (research commit 7d085665):
    # brick body ~sRGB 125-136/68-82/56-68 with darker headers and pale buff mortar (sunlit pier medians incl.
    # mortar ~141/113/96); limestone ~194-231/189-223/183-203 (near neutral); verdigris copper mottled
    # 60-99/78-128/74-127 over dark bronze-brown recesses 48-66/55-70/52-65; clay tile ~178-215/115-145/95-122.
    # Brick Color1/Color2 are mixed per brick (bias 0), so the mean brick is ~0.5*0.91*c1 + 0.5*c2 = sRGB 125/71/58.
    # r02: the r01 review measured rendered brick ~156/128/116 (10-25 % light vs photos 118-144/95-113/89-98) and
    # limestone ~186/187/182 (cool vs warm cream 194-231/189-223/183-203), so brick and mortar are ~22 % darker
    # (linear) and the limestone family is warmer and slightly lighter.
    # r03: enriched variegated Purdue reddish-crimson brick (matching front_full_1600 / streetview_northwest_2017),
    # deeper weathered crimson-terracotta ribbed tile roof (maps_far_front_georgeon_2017 / oep_wthr_southwest_view),
    # subtle Indiana limestone ashlar joints, darker recessed AC housings, and gridded warm acoustic ceilings.
    'brick': lambda n: mat_brick(n, (0.24, 0.048, 0.032), (0.095, 0.022, 0.017), (0.39, 0.34, 0.26)),
    'brick_court': lambda n: mat_brick(n, (0.42, 0.30, 0.19), (0.34, 0.24, 0.15), (0.45, 0.42, 0.37)),
    'lime': lambda n: mat_stone(n, (0.58, 0.53, 0.44), (0.74, 0.67, 0.55), joints=True),
    'lime_carved': lambda n: mat_stone(n, (0.52, 0.47, 0.385), (0.66, 0.60, 0.50), 0.74, 3.2, 0.18),
    'ashlar': lambda n: mat_ashlar(n, (0.57, 0.52, 0.43), (0.69, 0.625, 0.52), (0.44, 0.40, 0.33), 1.6, 0.78),
    'incised': lambda n: mat_plain(n, (0.15, 0.13, 0.10), 0.9),
    'copper': lambda n: mat_stone(n, (0.045, 0.072, 0.075), (0.11, 0.19, 0.18), 0.55, 2.5, 0.05),
    'copper_dark': lambda n: mat_plain(n, (0.041, 0.048, 0.042), 0.6, 0.1),
    'tile': lambda n: mat_tile(n, (0.145, 0.028, 0.020), (0.32, 0.072, 0.044)),
    'membrane': lambda n: mat_plain(n, (0.42, 0.42, 0.40), 0.85, noise=0.12),
    'gravel': lambda n: mat_plain(n, (0.32, 0.31, 0.29), 0.95, noise=0.25),
    'frame': lambda n: mat_plain(n, (0.022, 0.022, 0.022), 0.5),
    'glass': lambda n: mat_glass(n),
    'panel_dark': lambda n: mat_plain(n, (0.065, 0.070, 0.075), 0.45, 0.2),
    'panel_grey': lambda n: mat_plain(n, (0.14, 0.145, 0.15), 0.55, 0.3),
    'blind': lambda n: mat_plain(n, (0.62, 0.60, 0.55), 0.8),
    'ac': lambda n: mat_plain(n, (0.24, 0.24, 0.23), 0.55, 0.25),
    'louver': lambda n: mat_plain(n, (0.11, 0.11, 0.11), 0.5, 0.45),
    'galv': lambda n: mat_plain(n, (0.62, 0.64, 0.65), 0.32, 0.85),
    'door_dark': lambda n: mat_plain(n, (0.03, 0.028, 0.025), 0.45, 0.3),
    'bronze': lambda n: mat_plain(n, (0.13, 0.08, 0.04), 0.4, 0.8),
    'iron': lambda n: mat_plain(n, (0.015, 0.015, 0.015), 0.5, 0.6),
    'lamp_green': lambda n: mat_plain(n, (0.07, 0.17, 0.12), 0.45, 0.4),
    'lamp_glass': lambda n: mat_plain(n, (0.75, 0.75, 0.70), 0.3),
    'rail_white': lambda n: mat_plain(n, (0.75, 0.75, 0.73), 0.4, 0.2),
    'concrete': lambda n: mat_plain(n, (0.40, 0.39, 0.36), 0.9, noise=0.1),
    'dock_dark': lambda n: mat_plain(n, (0.05, 0.05, 0.05), 0.8),
    'bollard': lambda n: mat_plain(n, (0.6, 0.45, 0.02), 0.5),
    # interior
    'terrazzo': lambda n: mat_stone(n, (0.50, 0.46, 0.40), (0.62, 0.58, 0.51), 0.3, 25.0, 0.01),
    'vinyl': lambda n: mat_plain(n, (0.46, 0.45, 0.42), 0.5, noise=0.05),
    'plaster': lambda n: mat_plain(n, (0.76, 0.73, 0.67), 0.88),
    'ceiling': lambda n: mat_ceiling_grid(n, (0.84, 0.82, 0.77), (0.64, 0.62, 0.58)),
    'ceiling_flat': lambda n: mat_plain(n, (0.85, 0.83, 0.79), 0.88),
    'partition': lambda n: mat_plain(n, (0.72, 0.70, 0.64), 0.85),
    'light_panel': lambda n: mat_emit(n, (1.0, 0.95, 0.86), 2.4),
    'hall_light': lambda n: mat_emit(n, (1.0, 0.94, 0.82), 5.5),
    'lobby_light': lambda n: mat_emit(n, (1.0, 0.91, 0.76), 4.5),
    'plaster_warm': lambda n: mat_plain(n, (0.84, 0.80, 0.72), 0.84),
    'casework': lambda n: mat_plain(n, (0.42, 0.40, 0.35), 0.6),
    'phenolic': lambda n: mat_plain(n, (0.03, 0.03, 0.03), 0.35),
    'hood': lambda n: mat_plain(n, (0.66, 0.66, 0.62), 0.45),
    'steel': lambda n: mat_plain(n, (0.6, 0.6, 0.6), 0.3, 0.9),
    'wood_door': lambda n: mat_plain(n, (0.30, 0.17, 0.08), 0.55, noise=0.08),
    'seat': lambda n: mat_plain(n, (0.10, 0.07, 0.05), 0.7),
    'seat_fabric': lambda n: mat_plain(n, (0.25, 0.04, 0.04), 0.9),
    'wood_panel': lambda n: mat_plain(n, (0.36, 0.21, 0.10), 0.5, noise=0.1),
    'chalkboard': lambda n: mat_plain(n, (0.03, 0.06, 0.045), 0.8),
    'screen': lambda n: mat_plain(n, (0.75, 0.75, 0.75), 0.9),
    'marble': lambda n: mat_stone(n, (0.62, 0.58, 0.52), (0.74, 0.71, 0.66), 0.2, 4.0, 0.0),
    'teal': lambda n: mat_plain(n, (0.0, 0.17, 0.18), 0.5),
    'accent_green': lambda n: mat_plain(n, (0.08, 0.30, 0.10), 0.5),
    'oak': lambda n: mat_plain(n, (0.45, 0.30, 0.16), 0.5, noise=0.1),
    'sculpt_black': lambda n: mat_plain(n, (0.015, 0.015, 0.017), 0.42, 0.25),
    # Tuned for AgX +2.0 EV interior exposure (4x linear -> ~3.1) for vivid neon cyan/emerald/coral matching leighty_commons_1.jpg.
    'sculpt_cyan': lambda n: mat_emit(n, (0.0, 0.58, 1.0), 0.78),
    'sculpt_green': lambda n: mat_emit(n, (0.0, 0.85, 0.16), 0.76),
    'sculpt_coral': lambda n: mat_emit(n, (1.0, 0.14, 0.22), 0.78),
    'mech': lambda n: mat_plain(n, (0.30, 0.30, 0.29), 0.6, 0.4),
    'stair_tread': lambda n: mat_stone(n, (0.48, 0.46, 0.42), (0.56, 0.54, 0.50), 0.5, 10.0, 0.02),
    'black_mat': lambda n: mat_plain(n, (0.01, 0.01, 0.01), 0.9),
}
_MATS = {}


def M(key):
    m = _MATS.get(key)
    if m is None:
        m = MATDEF[key](P + key)
        _MATS[key] = m
    return m


# ----------------------------------------------------------------------------------------------
# Mesh creation from an accumulator (BF -> local rotation, metric UVs, deterministic materials)
# ----------------------------------------------------------------------------------------------

def mesh_from_acc(name, acc, coll, root, obj=None):
    if not acc.f:
        return None
    order = []
    idx = {}
    for k in acc.fm:
        if k not in idx:
            idx[k] = len(order)
            order.append(k)
    verts = [to_local(p) for p in acc.v]
    me = bpy.data.meshes.new(name + '_mesh')
    me.from_pydata(verts, [], acc.f)
    me.update(calc_edges=True)
    for k in order:
        me.materials.append(M(k))
    mi = [idx[k] for k in acc.fm]
    if len(me.polygons) == len(mi):
        me.polygons.foreach_set('material_index', mi)
    uvl = me.uv_layers.new(name='UVMap')
    uvs = []
    V = acc.v
    for f in acc.f:
        pts = [V[i] for i in f]
        nx, ny, nz = newell(pts)
        L = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nx, ny, nz = nx / L, ny / L, nz / L
        if abs(nz) > 0.995:
            for p in pts:
                uvs.extend((p[0], p[1]))
        elif abs(nz) > 0.7:
            # sloped roof: u along the eave, v up the slope (tile courses follow every roof face)
            h = math.hypot(nx, ny) or 1.0
            tx, ty = -ny / h, nx / h
            sx, sy, sz = -nx * nz / h, -ny * nz / h, h
            for p in pts:
                uvs.extend((p[0] * tx + p[1] * ty, p[0] * sx + p[1] * sy + p[2] * sz))
        else:
            h = math.hypot(nx, ny) or 1.0
            tx, ty = -ny / h, nx / h
            for p in pts:
                uvs.extend((p[0] * tx + p[1] * ty, p[2]))
    if len(uvs) == 2 * len(me.loops):
        uvl.data.foreach_set('uv', uvs)
    me.validate(clean_customdata=False)
    if obj is None:
        obj = bpy.data.objects.new(name, me)
        coll.objects.link(obj)
    else:
        obj.modifiers.clear()
        old = obj.data
        obj.data = me
        if old is not None and old.users == 0:
            bpy.data.meshes.remove(old)
        me.name = name + '_mesh'
    obj.parent = root
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_basis = Matrix.Identity(4)
    if coll not in obj.users_collection:
        coll.objects.link(obj)
    return obj


class Builder:
    """Named accumulators; each becomes one object (kept first-pass names are reused)."""

    def __init__(self, coll, root):
        self.coll, self.root = coll, root
        self.accs = {}
        self.order = []

    def __call__(self, name):
        a = self.accs.get(name)
        if a is None:
            a = Acc()
            self.accs[name] = a
            self.order.append(name)
        return a

    def flush(self):
        made = 0
        removed = 0
        for name in self.order:
            acc = self.accs[name]
            if not acc.f:
                old_obj = bpy.data.objects.get(name)
                if old_obj is not None and old_obj.type == 'MESH':
                    old_me = old_obj.data
                    bpy.data.objects.remove(old_obj, do_unlink=True)
                    if old_me is not None and old_me.users == 0:
                        bpy.data.meshes.remove(old_me)
                    removed += 1
                continue
            obj = bpy.data.objects.get(name)
            if obj is not None and obj.type != 'MESH':
                obj = None
                name = name + '_m'
            mesh_from_acc(name, acc, self.coll, self.root, obj)
            made += 1
        log('meshes written:', made, '| empty base meshes removed:', removed)




# ----------------------------------------------------------------------------------------------
# Exterior constants (BF metres; see research_notes.md "Floor levels" and the facade schedules)
# ----------------------------------------------------------------------------------------------

TW = 0.45                       # exterior wall thickness
ZB = -0.62                      # wall bottom (below the lowest grade)
ZTOP = 14.95                    # wall top (under the copper crown)
DB = (2.15, 2.85, 3.05)         # D belt: fascia bottom, fascia top, moulding top
BB = (10.0, 11.2)               # B belt (4th-floor sill belt)
ROW_C = (3.31, 5.70)
ROW_B = (7.34, 9.72)
ROW_A = (11.37, 13.37)
ROW_D_NE = (-0.24, 1.62)
ROW_D_SW = (0.32, 2.12)
CORN0 = 14.19                   # cornice bottom
RING = [(-38.457, -28.26), (-14.287, -28.26), (-14.287, -31.035), (14.284, -31.035), (14.284, -28.26),
        (38.473, -28.26), (38.473, 20.054), (38.65, 20.054), (38.65, 30.865), (17.547, 30.865),
        (17.547, 28.47), (-17.464, 28.47), (-17.464, 30.865), (-38.457, 30.865)]
INNER = [(-38.007, -27.81), (-13.837, -27.81), (-13.837, -30.585), (13.837, -30.585), (13.837, -27.81),
         (38.023, -27.81), (38.023, 30.415), (17.997, 30.415), (17.997, 28.02), (-17.914, 28.02),
         (-17.914, 30.415), (-38.007, 30.415)]


def _h(*a):
    """Deterministic small hash (0..999) for per-window variation."""
    s = ','.join('%.2f' % x if isinstance(x, float) else str(x) for x in a)
    return int(hashlib.md5(s.encode()).hexdigest()[:6], 16) % 1000


def ext_path(pts, e0, e1):
    """Extend the first and last segments of an open polyline by e0 and e1 metres."""
    p = [list(q) for q in pts]
    (x0, y0), (x1, y1) = pts[0], pts[1]
    L = math.hypot(x1 - x0, y1 - y0)
    p[0] = [x0 - (x1 - x0) / L * e0, y0 - (y1 - y0) / L * e0]
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    L = math.hypot(x1 - x0, y1 - y0)
    p[-1] = [x1 + (x1 - x0) / L * e1, y1 + (y1 - y0) / L * e1]
    return [tuple(q) for q in p]


# ----------------------------------------------------------------------------------------------
# Window and opening infill
# ----------------------------------------------------------------------------------------------

BLIND_F = (0.0, 0.0, 0.0, 0.22, 0.0, 0.45, 0.0, 0.3, 0.0, 0.0, 0.6, 0.0)


def win66(B, face, u0, u1, z0, z1, seed=0, ac=False, blinds=True, sb=0.15, lites=(3, 2)):
    """Double-hung window, each sash lites[0] wide x lites[1] high, dark frames, glass, optional blind/AC."""
    fr = B('WTHR2_Window_Frames')
    gl = B('WTHR2_Window_Glass')
    fw = 0.065
    d0, d1 = -sb - 0.08, -sb
    face.box(fr, u0, u1, d0, d1, z0, z0 + 0.09, 'frame')
    face.box(fr, u0, u1, d0, d1, z1 - fw, z1, 'frame')
    face.box(fr, u0, u0 + fw, d0, d1, z0, z1, 'frame')
    face.box(fr, u1 - fw, u1, d0, d1, z0, z1, 'frame')
    zm = (z0 + 0.09 + z1 - fw) / 2
    face.box(fr, u0 + fw, u1 - fw, d0 - 0.02, d1 + 0.005, zm - 0.04, zm + 0.04, 'frame')
    mw = 0.024
    nc, nr = lites
    for k in range(1, nc):
        uu = u0 + fw + (u1 - u0 - 2 * fw) * k / nc
        face.box(fr, uu - mw / 2, uu + mw / 2, d0 + 0.015, d1 - 0.015, z0 + 0.09, z1 - fw, 'frame')
    for (za, zb) in ((z0 + 0.09, zm - 0.04), (zm + 0.04, z1 - fw)):
        for k in range(1, nr):
            zz = za + (zb - za) * k / nr
            face.box(fr, u0 + fw, u1 - fw, d0 + 0.015, d1 - 0.015, zz - mw / 2, zz + mw / 2, 'frame')
    face.quad(gl, u0 + fw * 0.5, u1 - fw * 0.5, z0 + 0.05, z1 - fw * 0.5, -sb - 0.042, 'glass')
    if blinds:
        f = BLIND_F[seed % len(BLIND_F)]
        if f > 0:
            face.quad(B('WTHR2_Window_Blinds'), u0 + fw, u1 - fw, z1 - fw - f * (z1 - z0 - 0.2), z1 - fw,
                      -sb - 0.14, 'blind')
    if ac:
        # Compact dark recessed sash-mounted AC unit sitting cleanly at the bottom of the lower sash
        # (no stark white filler square rising up the glass; matches front_full_1600 / front_pavilion_crop).
        a = B('WTHR2_Window_AC')
        uc = (u0 + u1) / 2
        ac_z0, ac_z1 = z0 + 0.09, z0 + 0.45
        # Dark accordion side-wing fillers ONLY at AC unit height
        face.box(a, u0 + fw, uc - 0.30, -sb - 0.06, -sb - 0.015, ac_z0, ac_z1, 'frame')
        face.box(a, uc + 0.30, u1 - fw, -sb - 0.06, -sb - 0.015, ac_z0, ac_z1, 'frame')
        # Recessed weathered grey-charcoal chassis and dark louvered front grille
        face.box(a, uc - 0.30, uc + 0.30, -sb - 0.36, -sb + 0.14, ac_z0, ac_z1, 'ac')
        face.box(a, uc - 0.27, uc + 0.27, -sb + 0.14, -sb + 0.155, ac_z0 + 0.03, ac_z1 - 0.03, 'louver')
        for k in range(5):
            zl = ac_z0 + 0.06 + k * 0.055
            face.box(a, uc - 0.26, uc + 0.26, -sb + 0.155, -sb + 0.165, zl, zl + 0.014, 'frame')


def multipane(B, face, u0, u1, z0, z1, nc=3, nr=2, sb=0.15, glass='glass'):
    """Fixed or hopper multi-pane window (row D near grade)."""
    fr = B('WTHR2_Window_Frames')
    fw = 0.06
    d0, d1 = -sb - 0.08, -sb
    face.box(fr, u0, u1, d0, d1, z0, z0 + fw, 'frame')
    face.box(fr, u0, u1, d0, d1, z1 - fw, z1, 'frame')
    face.box(fr, u0, u0 + fw, d0, d1, z0, z1, 'frame')
    face.box(fr, u1 - fw, u1, d0, d1, z0, z1, 'frame')
    mw = 0.03
    for k in range(1, nc):
        uu = u0 + fw + (u1 - u0 - 2 * fw) * k / nc
        face.box(fr, uu - mw / 2, uu + mw / 2, d0 + 0.01, d1 - 0.01, z0, z1, 'frame')
    for k in range(1, nr):
        zz = z0 + fw + (z1 - z0 - 2 * fw) * k / nr
        face.box(fr, u0, u1, d0 + 0.01, d1 - 0.01, zz - mw / 2, zz + mw / 2, 'frame')
    tgt = B('WTHR2_Window_Glass') if glass == 'glass' else fr
    face.quad(tgt, u0 + fw * 0.5, u1 - fw * 0.5, z0 + fw * 0.5, z1 - fw * 0.5, -sb - 0.04, glass)


def panel_infill(B, face, u0, u1, z0, z1, mat='panel_grey', split=0.62, sb=0.12):
    """Opaque infill panel in a dark frame (row D wings / north ground row)."""
    fr = B('WTHR2_Window_Frames')
    fw = 0.06
    d0, d1 = -sb - 0.06, -sb
    face.box(fr, u0, u1, d0, d1, z0, z0 + fw, 'frame')
    face.box(fr, u0, u1, d0, d1, z1 - fw, z1, 'frame')
    face.box(fr, u0, u0 + fw, d0, d1, z0, z1, 'frame')
    face.box(fr, u1 - fw, u1, d0, d1, z0, z1, 'frame')
    if split:
        zz = z0 + (z1 - z0) * split
        face.box(fr, u0, u1, d0, d1, zz - 0.025, zz + 0.025, 'frame')
    face.quad(fr, u0 + fw * 0.5, u1 - fw * 0.5, z0 + fw * 0.5, z1 - fw * 0.5, -sb - 0.03, mat)


def louver_infill(B, face, u0, u1, z0, z1, sb=0.12):
    fr = B('WTHR2_Window_Frames')
    fw = 0.06
    face.box(fr, u0, u1, -sb - 0.08, -sb, z0, z0 + fw, 'frame')
    face.box(fr, u0, u1, -sb - 0.08, -sb, z1 - fw, z1, 'frame')
    face.box(fr, u0, u0 + fw, -sb - 0.08, -sb, z0, z1, 'frame')
    face.box(fr, u1 - fw, u1, -sb - 0.08, -sb, z0, z1, 'frame')
    z = z0 + fw + 0.02
    while z < z1 - fw - 0.06:
        face.box(fr, u0 + fw, u1 - fw, -sb - 0.07, -sb - 0.01, z, z + 0.035, 'louver')
        z += 0.09
    face.quad(fr, u0 + fw, u1 - fw, z0 + fw, z1 - fw, -sb - 0.09, 'dock_dark')


def door_infill(B, face, u0, u1, z0, z1, leaves=2, transom=0.0, mat='door_dark', sb=0.25, glass_frac=0.0):
    """Door leaves (dark), optional transom light, optional vision glass."""
    fr = B('WTHR2_Doors')
    fw = 0.07
    d0, d1 = -sb - 0.06, -sb
    face.box(fr, u0, u1, d0, d1, z1 - fw, z1, 'frame')
    face.box(fr, u0, u0 + fw, d0, d1, z0, z1, 'frame')
    face.box(fr, u1 - fw, u1, d0, d1, z0, z1, 'frame')
    zt = z1 - transom if transom > 0 else z1 - fw
    if transom > 0:
        face.box(fr, u0, u1, d0, d1, zt - 0.05, zt, 'frame')
        face.quad(B('WTHR2_Window_Glass'), u0 + fw, u1 - fw, zt, z1 - fw, -sb - 0.03, 'glass')
        face.quad(fr, u0 + fw, u1 - fw, zt, z1 - fw, -sb - 0.20, 'dock_dark')
    w = (u1 - u0 - 2 * fw) / leaves
    for k in range(leaves):
        a, b = u0 + fw + k * w, u0 + fw + (k + 1) * w
        face.box(fr, a + 0.005, b - 0.005, -sb - 0.05, -sb - 0.01, z0, zt - 0.05, mat)
        if glass_frac > 0:
            ga, gb = a + 0.12, b - 0.12
            gz0, gz1 = zt - 0.05 - (zt - z0) * glass_frac, zt - 0.2
            face.box(fr, ga, gb, -sb - 0.012, -sb - 0.0, gz0, gz1, 'glass')
        # pull handle
        hu = b - 0.12 if k == 0 else a + 0.12
        face.box(fr, hu - 0.015, hu + 0.015, -sb, -sb + 0.06, z0 + 0.85, z0 + 1.25, 'steel')


def grille_infill(B, face, u0, u1, z0, z1, sb=0.12):
    """Low window with an ornamental iron scroll grille in front (portico ground storey)."""
    multipane(B, face, u0, u1, z0, z1, 2, 2, sb + 0.05)
    g = B('WTHR2_Iron_Grilles')
    n = 7
    for k in range(n + 1):
        uu = u0 + 0.05 + (u1 - u0 - 0.1) * k / n
        face.box(g, uu - 0.012, uu + 0.012, -0.06, -0.035, z0 + 0.02, z1 - 0.02, 'iron')
    for zz in (z0 + 0.12, z0 + (z1 - z0) * 0.55, z1 - 0.12):
        face.box(g, u0 + 0.04, u1 - 0.04, -0.07, -0.03, zz - 0.015, zz + 0.015, 'iron')
    # scrolls: small rings between the bars in the top register
    zc = z0 + (z1 - z0) * 0.78
    for k in range(n):
        uc = u0 + 0.05 + (u1 - u0 - 0.1) * (k + 0.5) / n
        r = min(0.09, (u1 - u0) / n * 0.42)
        pts = []
        for i in range(10):
            a = 2 * math.pi * i / 10
            pts.append((uc + r * math.cos(a), zc + r * math.sin(a)))
        for i in range(10):
            (ua, za), (ub, zb) = pts[i], pts[(i + 1) % 10]
            g.beam(face.p(ua, -0.05, za), face.p(ub, -0.05, zb), 0.02, 0.02, 'iron', up=face.n())


# ----------------------------------------------------------------------------------------------
# Facade spec: flush material regions, openings, proud trim, inscriptions
# ----------------------------------------------------------------------------------------------

class FaceSpec:
    def __init__(self, face, u0, u1, z0=ZB, z1=ZTOP, base='brick', wall_obj='WTHR2_Walls',
                 trim_obj='WTHR2_Limestone_Trim'):
        self.face, self.u0, self.u1, self.z0, self.z1, self.base = face, u0, u1, z0, z1, base
        self.wall_obj, self.trim_obj = wall_obj, trim_obj
        self.ops = []
        self.rects = []
        self.boxes = []
        self.texts = []
        self.ucuts, self.zcuts = set(), set()

    def rect(self, u0, u1, z0, z1, mat):
        self.rects.append((u0, u1, z0, z1, mat))
        self.ucuts.update((u0, u1))
        self.zcuts.update((z0, z1))

    def matfn(self, u, z):
        for r in self.rects:
            if r[0] <= u <= r[1] and r[2] <= z <= r[3]:
                return r[4]
        return self.base

    def op(self, u0, u1, z0, z1, kind='w66', reveal=None, **kw):
        self.ops.append((u0, u1, z0, z1, kind, reveal, kw))

    def box(self, u0, u1, d0, d1, z0, z1, mat='lime'):
        self.boxes.append((u0, u1, d0, d1, z0, z1, mat))

    def text(self, body, uc, zc, d=0.0, size=0.16, kind='serif', mat='incised', spacing=1.0):
        self.texts.append((body, uc, zc, d, size, kind, mat, spacing))


def build_face(B, fs):
    face = fs.face
    acc = B(fs.wall_obj)
    tr = B(fs.trim_obj)
    ops = []
    for (u0, u1, z0, z1, kind, reveal, kw) in fs.ops:
        rv = reveal or fs.matfn((u0 + u1) / 2, z0 - 0.02)
        ops.append((u0, u1, z0, z1, rv))
    wall(acc, face, fs.u0, fs.u1, fs.z0, fs.z1, getattr(fs, 'T', TW), ops, fs.matfn, getattr(fs, 'inner', 'plaster'),
         sorted(fs.ucuts), sorted(fs.zcuts), top=getattr(fs, 'top', True), bottom=False,
         caps=getattr(fs, 'caps', (False, False)))
    for (u0, u1, d0, d1, z0, z1, mat) in fs.boxes:
        face.box(tr, u0, u1, d0, d1, z0, z1, mat)
    for (u0, u1, z0, z1, kind, reveal, kw) in fs.ops:
        seed = _h(face.name, round((u0 + u1) / 2, 1), round(z0, 1))
        if kind == 'w66':
            win66(B, face, u0, u1, z0, z1, seed, kw.get('ac', False), kw.get('blinds', True),
                  lites=kw.get('lites', (3, 2)))
        elif kind == 'multi':
            multipane(B, face, u0, u1, z0, z1, kw.get('nc', 3), kw.get('nr', 2))
        elif kind == 'panel':
            panel_infill(B, face, u0, u1, z0, z1, kw.get('mat', 'panel_grey'), kw.get('split', 0.62))
        elif kind == 'louver':
            louver_infill(B, face, u0, u1, z0, z1)
        elif kind == 'door':
            door_infill(B, face, u0, u1, z0, z1, kw.get('leaves', 2), kw.get('transom', 0.0),
                        kw.get('mat', 'door_dark'), kw.get('sb', 0.25), kw.get('glass_frac', 0.0))
        elif kind == 'grille':
            grille_infill(B, face, u0, u1, z0, z1)
        elif kind == 'open':
            pass
    for (body, uc, zc, d, size, kind, mat, spacing) in fs.texts:
        text_on_face(tr, face, body, uc, zc, d, size, mat, kind=kind, extrude=0.003, spacing=spacing)


# ----------------------------------------------------------------------------------------------
# Composite bay helpers (south-wing type window column, row A unit, quoins)
# ----------------------------------------------------------------------------------------------

def wing_column(fs, c, W=1.6, name=None, ac_rows=(), rowD='panel', d_rows=ROW_D_SW, strip=0.15,
                with_A=True, a_frame=0.12):
    """Limestone strip (row C window, name panel, row B window) between brick piers, plus row A and row D."""
    a, b = c - W / 2, c + W / 2
    s0, s1 = a - strip, b + strip
    # flush limestone strip from the D-belt top to the B belt
    fs.rect(s0, s1, DB[2], BB[0], 'lime')
    fs.op(a, b, ROW_C[0], ROW_C[1], 'w66', 'lime', ac=('C' in ac_rows))
    fs.op(a, b, ROW_B[0], ROW_B[1], 'w66', 'lime', ac=('B' in ac_rows))
    # base block (C sill) and cap block under the B belt
    fs.box(s0 - 0.08, s1 + 0.08, 0.0, 0.07, DB[2], ROW_C[0], 'lime')
    fs.box(s0 - 0.12, s1 + 0.12, 0.0, 0.06, ROW_B[1] + 0.02, BB[0] + 0.01, 'lime')
    # thin proud surrounds of the two windows
    for (z0, z1) in (ROW_C, ROW_B):
        fs.box(s0, a, 0.0, 0.035, z0, z1, 'lime')
        fs.box(b, s1, 0.0, 0.035, z0, z1, 'lime')
    fs.box(a - 0.05, b + 0.05, 0.0, 0.07, ROW_B[0] - 0.09, ROW_B[0], 'lime')     # B sill
    # name panel between C and B: raised border, incised name
    pz0, pz1 = ROW_C[1] + 0.16, ROW_B[0] - 0.18
    fs.box(s0, s1, 0.0, 0.035, ROW_C[1], pz0, 'lime')
    fs.box(s0, s1, 0.0, 0.035, pz1, ROW_B[0] - 0.09, 'lime')
    fs.box(s0, a + 0.04, 0.0, 0.035, pz0, pz1, 'lime')
    fs.box(b - 0.04, s1, 0.0, 0.035, pz0, pz1, 'lime')
    if name:
        fs.text(name, c, (pz0 + pz1) / 2, 0.0, 0.17, 'serif', 'incised', 1.05)
    if with_A:
        fs.rect(a - a_frame, b + a_frame, ROW_A[0] - 0.12, ROW_A[1] + a_frame, 'lime')
        fs.op(a, b, ROW_A[0], ROW_A[1], 'w66', 'lime', ac=('A' in ac_rows), lites=(3, 2))
        fs.box(a - a_frame - 0.04, b + a_frame + 0.04, 0.0, 0.07, ROW_A[0] - 0.12, ROW_A[0], 'lime')
    if rowD == 'panel':
        fs.op(a + 0.06, b - 0.06, d_rows[0], d_rows[1], 'panel', 'brick')
    elif rowD == 'panel_dark':
        fs.op(a + 0.03, b - 0.03, d_rows[0], d_rows[1], 'panel', 'brick', mat='panel_dark', split=0.58)
    elif rowD == 'multi':
        fs.op(a + 0.06, b - 0.06, d_rows[0], d_rows[1], 'multi', 'brick', nc=3, nr=2)
    elif rowD == 'win':
        fs.op(a + 0.06, b - 0.06, d_rows[0], d_rows[1], 'w66', 'brick')


def quoins(fs, u_corner, direction, z0, z1, long=0.95, short=0.55, course=0.46, proud=0.02, mat='lime'):
    """Alternating long/short limestone blocks at a corner; direction +1 = blocks extend toward +u."""
    z = z0
    k = 0
    while z < z1 - 0.05:
        zt = min(z1, z + course)
        w = long if k % 2 == 0 else short
        if direction > 0:
            fs.box(u_corner, u_corner + w, 0.0, proud, z + 0.012, zt - 0.012, mat)
        else:
            fs.box(u_corner - w, u_corner, 0.0, proud, z + 0.012, zt - 0.012, mat)
        z = zt
        k += 1


def belts_sweep(B, path, plinth_top, with_D=True, with_B=True, e0=0.0, e1=0.0, name='WTHR2_Belts'):
    """Plinth, D belt and B belt as profile sweeps along a CCW wall polyline."""
    acc = B(name)
    pp = ext_path(path, e0, e1)
    sweep(acc, pp, [(0.0, ZB), (0.07, ZB), (0.07, plinth_top - 0.07), (0.0, plinth_top)], 'lime', False, True)
    if with_D:
        sweep(acc, pp, [(0.0, DB[0]), (0.05, DB[0]), (0.05, DB[1]), (0.10, DB[1] + 0.03), (0.16, DB[1] + 0.08),
                        (0.16, DB[2] - 0.03), (0.0, DB[2])], 'lime', False, True)
    if with_B:
        sweep(acc, pp, [(0.0, BB[0]), (0.04, BB[0]), (0.04, BB[1] - 0.22), (0.09, BB[1] - 0.18),
                        (0.15, BB[1] - 0.1), (0.15, BB[1] - 0.03), (0.0, BB[1])], 'lime', False, True)




# ----------------------------------------------------------------------------------------------
# Small carved pieces shared by the west face and the portico
# ----------------------------------------------------------------------------------------------

def disc(acc, face, cu, cz, r, d0, d1, mat, n=14):
    pts = [(cu + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    face.prism(acc, pts, d0, d1, mat)


def ionic_capital(acc, face, uc, w, z0, h, d0, proud):
    """Simplified Ionic capital: echinus with egg-and-dart, volute cushion, two spiral volutes, abacus."""
    d1 = d0 + proud
    face.box(acc, uc - w / 2 - 0.10, uc + w / 2 + 0.10, d0, d1 + 0.07, z0 + h - 0.08, z0 + h, 'lime_carved')
    face.box(acc, uc - w / 2 - 0.06, uc + w / 2 + 0.06, d0, d1 + 0.035, z0 + h * 0.42, z0 + h - 0.08,
             'lime_carved')
    face.box(acc, uc - w / 2 + 0.03, uc + w / 2 - 0.03, d0, d1 + 0.05, z0, z0 + h * 0.42, 'lime_carved')
    ne = max(3, int(w / 0.14))
    for k in range(ne):
        u = uc - w / 2 + 0.06 + (w - 0.12) * (k + 0.5) / ne
        disc(acc, face, u, z0 + h * 0.21, 0.045, d1 + 0.05, d1 + 0.075, 'lime_carved', 8)
    r = h * 0.36
    for s in (-1, 1):
        cu = uc + s * (w / 2 - r * 0.15)
        cz = z0 + h * 0.46
        disc(acc, face, cu, cz, r, d1, d1 + 0.07, 'lime_carved', 16)
        disc(acc, face, cu, cz, r * 0.62, d1 + 0.07, d1 + 0.095, 'lime_carved', 14)
        disc(acc, face, cu, cz, r * 0.24, d1 + 0.095, d1 + 0.12, 'lime_carved', 10)
    face.box(acc, uc - w / 2 - 0.02, uc + w / 2 + 0.02, d0, d1 + 0.04, z0 - 0.07, z0, 'lime_carved')


def shell(acc, face, uc, zb, r, d0, d1, mat='lime_carved', n=9):
    """Scallop shell / fan (half disc with ribs) standing on z = zb."""
    pts = [(uc, zb)]
    for k in range(n * 2 + 1):
        a = math.pi * k / (n * 2)
        pts.append((uc + r * math.cos(a), zb + r * math.sin(a)))
    face.prism(acc, pts, d0, d1, mat)
    for k in range(1, n):
        a = math.pi * k / n
        u1, z1 = uc + r * 0.95 * math.cos(a), zb + r * 0.95 * math.sin(a)
        acc.beam(face.p(uc, d1 + 0.01, zb + 0.02), face.p(u1, d1 + 0.01, z1), 0.025, 0.03, mat, up=face.n())


def rustic(fs, u0, u1, z0, z1, course=0.46, proud=0.025):
    """Rusticated limestone pier: flush limestone plus proud blocks with sunk joints."""
    fs.rect(u0, u1, z0, z1, 'lime')
    quoins(fs, u0, 1, z0, z1, long=u1 - u0, short=u1 - u0, course=course, proud=proud)


def corner_quoins(fs, u_corner, direction, z0, z1, long=0.9, short=0.5):
    w = min(long, short)
    if direction > 0:
        fs.rect(u_corner, u_corner + w, z0, z1, 'lime')
    else:
        fs.rect(u_corner - w, u_corner, z0, z1, 'lime')
    quoins(fs, u_corner, direction, z0, z1, long, short, 0.46, 0.025)


# ----------------------------------------------------------------------------------------------
# Face schedules: wings, west, north, east, connector stub
# ----------------------------------------------------------------------------------------------

S_W_COLS = [-34.99, -31.82, -28.65, -25.48, -22.31, -19.14, -15.97]
S_E_COLS = [16.81, 19.98, 23.15, 26.32, 29.49, 32.66, 35.83]
# Spandrel names (research RR3, south_west_wing_5_names_proof.jpg + purdue_front.jpg; Ludomir 2022 GIBBS/FARADAY).
# The SW wing keeps 7 columns: oep_wthr_southwest_view.jpg shows 7 columns between the SW corner and the pavilion;
# purdue_front.jpg (camera SE of the pavilion) sees only the 5 western ones because the projecting pavilion hides
# the two nearest it. Their names are not legible in any source, so those two panels stay blank.
S_W_NAMES = {-34.99: 'WILLSTATTER', -31.82: "VAN'T HOFF", -28.65: 'LEWIS', -25.48: 'LAVOISIER', -22.31: 'GOMBERG'}
S_E_NAMES = {16.81: 'BUNSEN', 19.98: 'CURIE', 23.15: 'DALTON', 26.32: 'FARADAY', 29.49: 'GIBBS', 32.66: 'PASTEUR',
             35.83: 'RAMSAY'}
AC_SOUTH = {(-28.65, 'A'), (-19.14, 'B'), (26.32, 'A'), (32.66, 'C')}


def face_south_wings(B):
    f = Face('y', -28.26, -1, 'S_W')
    fs = FaceSpec(f, -38.457, -13.837)
    # SW corner: brick corner pier, rusticated limestone pier, brick, then the window columns
    rustic(fs, -37.457, -36.607, DB[2], BB[0])
    fs.rect(-37.457, -36.607, BB[1], CORN0, 'lime')
    for c in S_W_COLS:
        ac = tuple(r for (cc, r) in AC_SOUTH if cc == c)
        wing_column(fs, c, 1.6, S_W_NAMES.get(c), ac, 'panel_dark', ROW_D_SW)
    build_face(B, fs)
    f = Face('y', -28.26, -1, 'S_E')
    fs = FaceSpec(f, 13.834, 38.473)
    corner_quoins(fs, 38.473, -1, DB[2], BB[0])
    fs.rect(38.473 - 0.5, 38.473, BB[1], CORN0, 'lime')
    for c in S_E_COLS:
        ac = tuple(r for (cc, r) in AC_SOUTH if cc == c)
        wing_column(fs, c, 1.6, S_E_NAMES.get(c), ac, 'panel_dark', ROW_D_SW)
    build_face(B, fs)


# West face (r02). Openings from the wthr_floorplan_1.jpg west-wall profile (my wall_runs.py read, 14.35 px/m;
# deviations.md A11); treatment from pbuildings:1170 (earchives_pbuildings_1170_west_14cols.jpg),
# oep_wthr_southwest_view.jpg and sergeev_1999_june_nw_west.jpg. North to south: plain brick NW corner pier
# (no quoins in the 1999 photo), 14 punched 6/6 window columns in brick at 2.771 m (the 7th from the south,
# y 7.64, has the 1S05 double door at grade), a plain rusticated limestone pier, 4 bays between Ionic
# pilasters at 3.1 m (1S06 door under the 3rd), the SW corner bay, the rusticated pier and the brick corner.
W_BRICK = [round(-8.99 + 2.771 * k, 3) for k in range(14)]
W_DOOR_K = 6
W_PIL_BAYS = [-12.65, -15.75, -18.85, -21.95, -25.3]      # the last one is the SW corner bay
W_PIL_U = [-14.2, -17.3, -20.4, -23.625]                  # Ionic pilaster centres
W_PIER_N = (-11.5, -10.4)                                 # plain rusticated pier, north end of the pilasters
W_PIER_SW = (-27.5, -26.3)                                # rusticated pier beside the brick SW corner
W_1S06 = -18.85
W_WIN = 1.35
W_DOOR_HW = 0.76                                          # half opening: two ~0.77 m leaf arcs on the plan


def surface_vent(fs, c, zc, d, w=0.76, h=0.28):
    """Small dark louvered vent laid on a wall or band face (no hole through the wall)."""
    fs.box(c - w / 2, c + w / 2, d + 0.002, d + 0.012, zc - h / 2, zc + h / 2, 'dock_dark')
    for k in range(3):
        zz = zc - h / 2 + h * (k + 1) / 4.0
        fs.box(c - w / 2 + 0.03, c + w / 2 - 0.03, d + 0.012, d + 0.022, zz - 0.012, zz + 0.012, 'louver')


def brick_vents(fs, c):
    """pbuildings:1170 and sergeev_1999_june_nw_west.jpg (research README.md:206): a dark vent in the C-B
    spandrel under every row B window and one in the B belt under every row A window."""
    surface_vent(fs, c, 6.62, 0.0, 0.80, 0.30)
    surface_vent(fs, c, 10.50, 0.04, 0.72, 0.28)


def west_door(B, fs, c):
    """Stair grade exits 1S05 / 1S06: double-leaf outswing doors on wthr_floorplan_1.jpg; limestone surround and
    one central overdoor lantern in pbuildings:1170; grey leaves (1S06 reads grey behind the trees in
    oep_wthr_southwest_view.jpg). Head and cornice stay under the D belt; the plinth is broken here."""
    hw = W_DOOR_HW
    z0, z1 = FFL[1], FFL[1] + 2.30
    fs.op(c - hw, c + hw, z0, z1, 'door', 'lime', leaves=2, transom=0.0, mat='panel_grey')
    fs.rect(c - hw - 0.26, c + hw + 0.26, ZB, DB[0], 'lime')
    fs.box(c - hw - 0.26, c - hw, 0.0, 0.11, z0, z1 + 0.24, 'lime')            # jambs
    fs.box(c + hw, c + hw + 0.26, 0.0, 0.11, z0, z1 + 0.24, 'lime')
    fs.box(c - hw - 0.26, c - hw - 0.19, 0.11, 0.145, z0, z1 + 0.24, 'lime_carved')   # moulded outer architrave
    fs.box(c + hw + 0.19, c + hw + 0.26, 0.11, 0.145, z0, z1 + 0.24, 'lime_carved')
    fs.box(c - hw, c + hw, 0.0, 0.11, z1, z1 + 0.24, 'lime')                    # head
    fs.box(c - hw - 0.26, c + hw + 0.26, 0.11, 0.145, z1 + 0.18, z1 + 0.24, 'lime_carved')
    # console brackets supporting the flat cornice hood
    for sg in (-1, 1):
        bu = c + sg * (hw + 0.15)
        fs.box(bu - 0.07, bu + 0.07, 0.11, 0.25, z1 + 0.02, z1 + 0.24, 'lime_carved')
    fs.box(c - hw - 0.36, c + hw + 0.36, 0.0, 0.26, z1 + 0.24, z1 + 0.36, 'lime')   # cornice
    fs.box(c - hw - 0.40, c + hw + 0.40, 0.0, 0.30, z1 + 0.36, z1 + 0.42, 'lime')   # cornice cap
    fs.box(c - hw - 0.30, c + hw + 0.30, 0.0, 0.60, ZB, z0 + 0.02, 'lime')         # sill / landing
    f = fs.face
    lp = B('WTHR2_Lamp_Posts')
    za = 2.60                                       # bracket arm from the D-belt fascia
    lp.beam(f.p(c, 0.0, za), f.p(c, 0.42, za), 0.05, 0.05, 'lamp_green')
    lp.beam(f.p(c, 0.0, za - 0.22), f.p(c, 0.30, za), 0.03, 0.03, 'lamp_green')
    q = f.p(c, 0.40, 0.0)
    zb = za - 0.10
    lp.cyl(q[0], q[1], zb, za, 0.015, 'lamp_green', 6, True)
    lp.cyl(q[0], q[1], zb - 0.10, zb, 0.14, 'lamp_green', 8, True, 0.05)
    lp.cyl(q[0], q[1], zb - 0.50, zb - 0.10, 0.095, 'lamp_glass', 8, True, 0.115)
    for k in range(4):
        ang = math.pi * k / 2.0 + math.pi / 4.0
        dx, dy = math.cos(ang), math.sin(ang)
        lp.beam((q[0] + 0.105 * dx, q[1] + 0.105 * dy, zb - 0.50),
                (q[0] + 0.125 * dx, q[1] + 0.125 * dy, zb - 0.10), 0.014, 0.014, 'lamp_green')
    lp.cyl(q[0], q[1], zb - 0.58, zb - 0.50, 0.05, 'lamp_green', 8, True, 0.105)
    lp.sphere(q[0], q[1], zb - 0.61, 0.03, 'lamp_green', 6, 3)


def west_brick_column(fs, c, door=False, rowd='w66'):
    """pbuildings:1170: 6/6 windows punched in brick with limestone sills (rows C, B), row A in a limestone
    surround above the B belt, vents. Row D (RESEARCH ANSWER 13b: sv_northwest_2017, WTHR.png, plan 1): dark-framed
    6/6 windows, except flat grey panels in the two northernmost columns (room 152, solid wall on plan 1)."""
    a, b = c - W_WIN / 2, c + W_WIN / 2
    brick_column(fs, c, W_WIN, rows=('C', 'B'))
    fs.rect(a - 0.10, b + 0.10, ROW_A[0] - 0.10, ROW_A[1] + 0.10, 'lime')
    fs.op(a, b, ROW_A[0], ROW_A[1], 'w66', 'lime')
    fs.box(a - 0.14, b + 0.14, 0.0, 0.07, ROW_A[0] - 0.10, ROW_A[0], 'lime')
    brick_vents(fs, c)
    if door:
        return
    if rowd == 'w66':
        fs.op(a, b, ROW_D_SW[0], ROW_D_SW[1], 'w66', 'brick')
        fs.box(a - 0.08, b + 0.08, 0.0, 0.08, ROW_D_SW[0] - 0.10, ROW_D_SW[0], 'lime')
    else:
        fs.op(a + 0.05, b - 0.05, ROW_D_SW[0], ROW_D_SW[1], 'panel', 'brick', mat=rowd)


def west_pil_bay(fs, u, door=False, rowd='panel_dark', d_rows=ROW_D_SW, ac_rows=()):
    """Pilastered bay: limestone surround from the D belt to the B belt, recessed spandrel panel, row A unit.
    rowd: 'multi' = multipane row D window, otherwise a recessed panel of that material (west and east faces)."""
    a, b = u - W_WIN / 2, u + W_WIN / 2
    fs.rect(a - 0.12, b + 0.12, DB[2], BB[0], 'lime')
    fs.op(a, b, ROW_C[0], ROW_C[1], 'w66', 'lime', ac=('C' in ac_rows))
    fs.op(a, b, ROW_B[0], ROW_B[1], 'w66', 'lime', ac=('B' in ac_rows))
    pz0, pz1 = ROW_C[1] + 0.14, ROW_B[0] - 0.16
    fs.box(a - 0.12, b + 0.12, 0.0, 0.03, ROW_C[1], pz0, 'lime')
    fs.box(a - 0.12, b + 0.12, 0.0, 0.03, pz1, ROW_B[0], 'lime')
    fs.box(a - 0.12, a + 0.02, 0.0, 0.03, pz0, pz1, 'lime')
    fs.box(b - 0.02, b + 0.12, 0.0, 0.03, pz0, pz1, 'lime')
    fs.box(a - 0.17, b + 0.17, 0.0, 0.07, DB[2], ROW_C[0], 'lime')
    fs.rect(a - 0.12, b + 0.12, ROW_A[0] - 0.12, ROW_A[1] + 0.12, 'lime')
    fs.op(a, b, ROW_A[0], ROW_A[1], 'w66', 'lime')
    fs.box(a - 0.16, b + 0.16, 0.0, 0.07, ROW_A[0] - 0.12, ROW_A[0], 'lime')
    if door:
        return
    if rowd == 'multi':
        fs.op(a + 0.1, b - 0.1, d_rows[0], d_rows[1], 'multi', 'brick', nc=3, nr=2)
    else:
        fs.op(a + 0.05, b - 0.05, d_rows[0], d_rows[1], 'panel', 'brick', mat=rowd)


def ionic_pilasters(B, fs, us, pedestal=False):
    """Giant Ionic pilasters from the D belt to the cornice (pbuildings:1170 west, :1411 east). On the east
    face they stand on plain limestone pedestals below the D belt (pbuildings:1411, e1411 crop)."""
    f = fs.face
    tr = B('WTHR2_Limestone_Trim')
    pw = 0.95
    for u in us:
        fs.rect(u - pw / 2, u + pw / 2, DB[2], CORN0, 'lime')
        fs.box(u - pw / 2, u + pw / 2, 0.0, 0.10, DB[2] + 0.30, 9.45, 'lime')
        fs.box(u - pw / 2 - 0.06, u + pw / 2 + 0.06, 0.0, 0.16, DB[2], DB[2] + 0.30, 'lime')
        ionic_capital(tr, f, u, pw, 9.45, 0.55, 0.0, 0.10)
        fs.box(u - pw / 2, u + pw / 2, 0.0, 0.04, BB[1], CORN0 - 0.02, 'lime')
        if pedestal:
            fs.rect(u - 0.50, u + 0.50, ZB, DB[0], 'lime')
            fs.box(u - 0.50, u + 0.50, 0.0, 0.05, -0.30, DB[0], 'lime')


def face_west(B):
    f = Face('x', -38.457, -1, 'W')
    fs = FaceSpec(f, -28.26, 30.865)
    for (u0, u1) in (W_PIER_SW, W_PIER_N):
        rustic(fs, u0, u1, DB[2], BB[0])
        fs.rect(u0, u1, BB[1], CORN0, 'lime')
    ionic_pilasters(B, fs, W_PIL_U)
    for u in W_PIL_BAYS:
        west_pil_bay(fs, u, door=abs(u - W_1S06) < 0.01)
    for k, c in enumerate(W_BRICK):
        west_brick_column(fs, c, door=(k == W_DOOR_K), rowd=('panel_grey' if k >= 12 else 'w66'))
    for c in (W_BRICK[W_DOOR_K], W_1S06):
        west_door(B, fs, c)
    build_face(B, fs)


# North recess columns are numbered as in the street view looking south (README schedule): col 0 is the
# EAST end (image left, beside the drive-under opening), col 10 the west end (tall door).
REC_COLS = [14.85 - 3.0 * k for k in range(11)]
DOCK_X = (10.45, 16.25)                    # drive-under opening (cols 0-1), east end of the recess
N_NW_COLS = [-27.98 + 3.2 * (k - 2.5) for k in range(6)]
N_NE_COLS = [28.10 + 3.2 * (k - 2.5) for k in range(6)]


def brick_column(fs, c, W, rows=('C', 'B', 'A'), louvers=(), ac=(), sill=True, head=True):
    """North-type window column: 6/6 windows in brick, limestone sills, plain soldier heads."""
    a, b = c - W / 2, c + W / 2
    for r, (z0, z1) in (('C', ROW_C), ('B', ROW_B), ('A', ROW_A)):
        if r not in rows:
            continue
        if r in louvers:
            fs.op(a, b, z0, z1, 'louver', 'brick')
        else:
            fs.op(a, b, z0, z1, 'w66', 'brick', ac=(r in ac))
        if sill:
            fs.box(a - 0.08, b + 0.08, 0.0, 0.08, z0 - 0.10, z0, 'lime')
        if head:
            fs.box(a - 0.04, b + 0.04, 0.0, 0.012, z1, z1 + 0.23, 'brick')


def face_north(B):
    # NW block
    f = Face('y', 30.865, 1, 'N_NW')
    fs = FaceSpec(f, -38.457, -17.464)
    for c in N_NW_COLS:
        brick_column(fs, c, 1.6, ac=(('B',) if abs(c + 26.38) < 0.1 else ()))
        fs.op(c - 0.7, c + 0.7, ROW_D_NE[0], ROW_D_NE[1], 'panel', 'brick')
        brick_vents(fs, c)
    build_face(B, fs)
    # NE block (assumed mirror)
    f = Face('y', 30.865, 1, 'N_NE')
    fs = FaceSpec(f, 17.547, 38.65)
    for c in N_NE_COLS:
        brick_column(fs, c, 1.6, ac=(('C',) if abs(c - 29.7) < 0.1 else ()))
        fs.op(c - 0.7, c + 0.7, ROW_D_NE[0], ROW_D_NE[1], 'panel', 'brick')
    build_face(B, fs)
    # recess north wall (between two reflex corners: extended by TW at both ends)
    f = Face('y', 28.47, 1, 'N_R')
    fs = FaceSpec(f, -17.914, 17.997)
    for k, c in enumerate(REC_COLS):
        lv = ()
        if k == 10:
            lv = ('B',)
        if k == 9:
            lv = ('C',)
        brick_column(fs, c, 1.45, louvers=lv, ac=(('A',) if k in (3, 7) else ()))
    # ground row: drive-under dock (cols 0-1), windows with AC (cols 2, 4), panels (3, 5-9), tall door (10)
    fs.op(DOCK_X[0], DOCK_X[1], -0.60, 2.90, 'open', 'brick')
    fs.box(DOCK_X[0] - 0.2, DOCK_X[1] + 0.2, 0.0, 0.06, 2.90, 3.12, 'lime')
    for k in (2, 4):
        c = REC_COLS[k]
        fs.op(c - 0.7, c + 0.7, ROW_D_NE[0], ROW_D_NE[1], 'w66', 'brick', ac=True, lites=(2, 2))
        fs.box(c - 0.78, c + 0.78, 0.0, 0.08, ROW_D_NE[0] - 0.10, ROW_D_NE[0], 'lime')
    for k in (3, 5, 6, 7, 8, 9):
        c = REC_COLS[k]
        fs.op(c - 0.7, c + 0.7, ROW_D_NE[0], ROW_D_NE[1], 'panel', 'brick')
    # small louvered brick vents in the spandrels (north service street view): under row C at cols 2-3,
    # under row B at cols 0-3, under row A at col 3 (cols 0-2 of the top band are hidden in the photo)
    for (zc, ks) in ((2.55, (2, 3)), (6.6, (0, 1, 2, 3)), (10.9, (3,))):
        for k in ks:
            c = REC_COLS[k]
            fs.op(c - 0.4, c + 0.4, zc - 0.15, zc + 0.15, 'louver', 'brick')
    c = REC_COLS[10]
    fs.op(c - 0.6, c + 0.6, -0.50, 2.35, 'door', 'brick', leaves=1, transom=0.5, mat='panel_grey')
    build_face(B, fs)
    # recess side walls (plain brick)
    f = Face('x', 17.547, -1, 'N_RE')
    build_face(B, FaceSpec(f, 28.47, 30.865))
    f = Face('x', -17.464, 1, 'N_RW')
    build_face(B, FaceSpec(f, 28.47, 30.865))
    # loading dock: dark bay behind the drive-under opening (ceiling = underside of the 2nd-floor slab,
    # 2.25; a dark closure fills the band between the slab and the 2.90 lintel), bollards in front
    xa, xb = DOCK_X
    d = B('WTHR2_Loading_Dock')
    slab_cells(d, [(xa, 24.4), (xb, 24.4), (xb, 28.02), (xa, 28.02)], [], -0.62, -0.60,
               'concrete', None, None)
    d.box(xa, 24.3, -0.6, 17.92, 24.4, 2.25, 'dock_dark')                  # back wall
    d.box(xa, 24.25, -0.6, 17.92, 24.3, 2.25, 'plaster')                   # room side of the back wall
    d.box(xa - 0.1, 24.4, -0.6, xa, 28.02, 2.25, 'dock_dark')
    d.box(xb, 24.4, -0.6, xb + 0.1, 28.02, 2.25, 'dock_dark')
    d.box(xa, 24.4, 2.15, xb, 28.02, 2.25, 'dock_dark')                     # soffit under the slab
    d.box(xa, 27.99, 2.25, xb, 28.02, 2.90, 'dock_dark')                    # closure up to the lintel
    d.box(xa, 27.95, FFL[2], xb, 27.99, 2.90, 'plaster')                   # upstand seen from the room above
    d.box(xa + 1.2, 24.45, -0.6, xa + 3.8, 25.1, 0.75, 'concrete')          # dock platform
    d.box(xa + 0.15, 24.41, 0.2, xa + 0.27, 24.46, 0.6, 'bollard')         # wall bumpers
    d.box(xb - 0.27, 24.41, 0.2, xb - 0.15, 24.46, 0.6, 'bollard')
    for x in (xa + 0.35, (xa + xb) / 2.0, xb - 0.35):
        d.cyl(x, 29.2, -0.60, 0.45, 0.10, 'bollard', 10)
        d.sphere(x, 29.2, 0.45, 0.10, 'bollard', 8, 4)


# East face (r02). Openings from the wthr_floorplan_1.jpg east-wall profile (my wall_runs.py read at px 1345,
# 14.35 px/m, model y = plan y - 0.36; deviations.md A13); treatment from research README.md:169 and :200-201
# and pbuildings:1411 (east_door_1s02_and_east_facade_1411.jpg). South to north: quoined SE corner and the corner
# bay, 4 bays between 5 giant Ionic pilasters at 3.1 m (1S02 under the 2nd), then 5 wing-type columns at the
# plan's 2.77 m brick pitch, the Brown link abutment, and 3 columns north of the link (E_U face).
E_CORNER_BAY = -25.3
E_PIL_BAYS = [-21.95, -18.85, -15.75, -12.65]
E_PIL_U = [-23.5, -20.4, -17.3, -14.2, -11.1]
E_1S02 = -18.85
E_DOOR_HW = 0.78                      # double outswing leaves (two ~0.78 m arcs on the plan)
E_BRICK = [round(-9.04 + 2.773 * k, 3) for k in range(5)]
E_NORTH = [21.845, 25.012, 28.179]
# r02 C6 Brown-link breezeway (README.md:202; wthr_floorplan_1.jpg east wall, 14.35 px/m from the NE corner py 137.5:
# window marks at py 511 / 429 / 383 / 338 / 298 and the double door swing arcs at py 463-483). Row D windows under
# the bridge; the 19.68 window is held at 19.40 to stay south of the E_L | E_U jog at 20.054. The README's door
# figure y ~4.8 is the 4.84 window; the 1H02 door is at the east end of corridor 1H02 (y 5.75..8.7).
E_1H02 = 7.49
E_1H02_HW = 0.85
E_BREEZE_WIN = [4.84, 10.52, 13.72, 16.86, 19.40]
STUB_Z0 = 2.30                         # underside of the bridge edge beam (2nd-floor slab FFL 2.6)


def east_door(B, fs, c):
    """1S02 grade exit of stair S7 (research README.md:200-201; pbuildings:1411 and the 2019 photo): glazed
    double outswing leaves in a moulded limestone surround, a frieze lettered CHEMISTRY under a flat projecting
    cornice hood (kept under the D belt), a carriage lantern on each jamb. The plinth is broken here."""
    hw = E_DOOR_HW
    s = hw + 0.24
    z0, z1 = FFL[1], FFL[1] + 2.15
    fs.op(c - hw, c + hw, z0, z1, 'door', 'lime', leaves=2, transom=0.0, mat='door_dark', glass_frac=0.55)
    fs.rect(c - s, c + s, ZB, DB[0], 'lime')
    fs.box(c - s, c - hw, 0.0, 0.12, z0, z1 + 0.12, 'lime')                  # jambs
    fs.box(c + hw, c + s, 0.0, 0.12, z0, z1 + 0.12, 'lime')
    fs.box(c - s, c - s + 0.07, 0.12, 0.16, z0, z1 + 0.12, 'lime_carved')    # stepped jamb mouldings
    fs.box(c + s - 0.07, c + s, 0.12, 0.16, z0, z1 + 0.12, 'lime_carved')
    fs.box(c - hw, c + hw, 0.0, 0.12, z1, z1 + 0.12, 'lime')                 # architrave
    fs.box(c - s, c + s, 0.12, 0.155, z1 + 0.07, z1 + 0.12, 'lime_carved')   # architrave cap
    fs.box(c - s, c + s, 0.0, 0.10, z1 + 0.12, z1 + 0.38, 'lime')            # frieze
    fs.text('CHEMISTRY', c, z1 + 0.25, 0.10, 0.15, 'serif', 'incised', 1.1)
    # carved stone console brackets flanking the CHEMISTRY frieze under the projecting hood
    for sg in (-1, 1):
        bu = c + sg * (s - 0.08)
        fs.box(bu - 0.07, bu + 0.07, 0.10, 0.28, z1 + 0.06, z1 + 0.38, 'lime_carved')
        fs.box(bu - 0.055, bu + 0.055, 0.28, 0.33, z1 + 0.18, z1 + 0.38, 'lime_carved')
    fs.box(c - s - 0.05, c + s + 0.05, 0.0, 0.34, z1 + 0.38, z1 + 0.49, 'lime')       # cornice hood
    fs.box(c - s - 0.10, c + s + 0.10, 0.0, 0.40, z1 + 0.49, z1 + 0.56, 'lime')       # hood cap
    fs.box(c - hw - 0.30, c + hw + 0.30, 0.0, 0.60, ZB, z0 + 0.02, 'lime')   # landing slab
    f = fs.face
    lp = B('WTHR2_Lamp_Posts')
    for sg in (-1, 1):
        u = c + sg * (hw + 0.13)
        zb = z1 - 0.25
        lp.beam(f.p(u, 0.12, zb + 0.12), f.p(u, 0.34, zb + 0.12), 0.04, 0.04, 'lamp_green')
        lp.beam(f.p(u, 0.12, zb - 0.10), f.p(u, 0.28, zb + 0.12), 0.025, 0.025, 'lamp_green')
        q = f.p(u, 0.34, 0.0)
        lp.cyl(q[0], q[1], zb - 0.48, zb - 0.40, 0.05, 'lamp_green', 8, True, 0.085)
        lp.cyl(q[0], q[1], zb - 0.40, zb - 0.02, 0.075, 'lamp_glass', 8, True, 0.095)
        for k in range(4):
            ang = math.pi * k / 2.0 + math.pi / 4.0
            dx, dy = math.cos(ang), math.sin(ang)
            lp.beam((q[0] + 0.085 * dx, q[1] + 0.085 * dy, zb - 0.40),
                    (q[0] + 0.105 * dx, q[1] + 0.105 * dy, zb - 0.02), 0.012, 0.012, 'lamp_green')
        lp.cyl(q[0], q[1], zb - 0.02, zb + 0.09, 0.115, 'lamp_green', 8, True, 0.045)
        lp.sphere(q[0], q[1], zb + 0.12, 0.03, 'lamp_green', 6, 3)


def breezeway_door(B, fs, c):
    """1H02 accessible double entrance at the east end of corridor 1H02, under the Brown link: modern glazed
    aluminium leaves at grade (no steps), limestone lintel, a push-plate post and a soffit downlight."""
    hw = E_1H02_HW
    z0, z1 = FFL[1], ROW_D_NE[1]
    fs.op(c - hw, c + hw, z0, z1, 'door', 'brick', leaves=2, transom=0.0, mat='frame', glass_frac=0.78)
    fs.box(c - hw - 0.12, c + hw + 0.12, 0.0, 0.05, z1, z1 + 0.20, 'lime')            # lintel
    fs.box(c - hw - 0.05, c + hw + 0.05, 0.0, 0.02, ZB, z0 + 0.01, 'lime')            # flush stone sill
    f = fs.face
    q = f.p(c + hw + 0.5, 0.6, 0.0)
    acc = B('WTHR2_Lamp_Posts')
    acc.box(q[0] - 0.06, q[1] - 0.06, ZB, q[0] + 0.06, q[1] + 0.06, 0.45, 'galv')     # push-plate post
    p0, p1 = f.p(c - 0.25, 0.4, 0.0), f.p(c + 0.25, 0.7, 0.0)
    acc.box(min(p0[0], p1[0]), min(p0[1], p1[1]), STUB_Z0 - 0.02, max(p0[0], p1[0]), max(p0[1], p1[1]),
            STUB_Z0, 'lamp_glass')


def face_east(B):
    f = Face('x', 38.473, 1, 'E_L')
    fs = FaceSpec(f, -28.26, 20.054)
    corner_quoins(fs, -28.26, 1, DB[2], BB[0], long=0.5, short=0.9)
    fs.rect(-28.26, -27.76, BB[1], CORN0, 'lime')
    ionic_pilasters(B, fs, E_PIL_U, pedestal=True)
    west_pil_bay(fs, E_CORNER_BAY, rowd='panel_dark', d_rows=ROW_D_NE)      # README.md:169 dark Row D panel
    for u in E_PIL_BAYS:
        dr = abs(u - E_1S02) < 0.01
        west_pil_bay(fs, u, door=dr, rowd='multi', d_rows=ROW_D_NE, ac_rows=(('B',) if dr else ()))
    for k, c in enumerate(E_BRICK):
        wing_column(fs, c, 1.4, None, (('B',) if k == 1 else ()), 'multi', ROW_D_NE)
    east_door(B, fs, E_1S02)
    for c in E_BREEZE_WIN:
        fs.op(c - 0.6, c + 0.6, ROW_D_NE[0], ROW_D_NE[1], 'multi', 'brick', nc=3, nr=2)
    breezeway_door(B, fs, E_1H02)
    build_face(B, fs)
    f = Face('x', 38.65, 1, 'E_U')
    fs = FaceSpec(f, 20.054, 30.865)
    for c in E_NORTH:
        # RR1: north of the connector the three Row D openings are grey panels, no doors
        wing_column(fs, c, 1.6, None, (), 'panel', ROW_D_NE)
    # T = 0.63 here (inner face aligned with the lower wall); the cap at the jog faces south
    face = fs.face
    acc = B(fs.wall_obj)
    ops = [(o[0], o[1], o[2], o[3], o[5] or 'lime') for o in fs.ops]
    wall(acc, face, fs.u0, fs.u1, fs.z0, fs.z1, 0.63, ops, fs.matfn, 'plaster', sorted(fs.ucuts),
         sorted(fs.zcuts), top=True, caps=(True, False))
    tr = B(fs.trim_obj)
    for (u0, u1, d0, d1, z0, z1, mat) in fs.boxes:
        face.box(tr, u0, u1, d0, d1, z0, z1, mat)
    for (u0, u1, z0, z1, kind, reveal, kw) in fs.ops:
        seed = _h(face.name, round((u0 + u1) / 2, 1), round(z0, 1))
        if kind == 'w66':
            win66(B, face, u0, u1, z0, z1, seed, kw.get('ac', False))
        elif kind == 'multi':
            multipane(B, face, u0, u1, z0, z1, 3, 2)
        elif kind == 'panel':
            panel_infill(B, face, u0, u1, z0, z1)
    # connector to Brown (modern limestone + finely mullioned dark curtain-wall glazing, matching
    # southeast_andrew_2019_crop): fluted limestone piers, closely-spaced vertical aluminum mullions,
    # dark reflective spandrel glass bands, and stepped limestone cornice over the open 1st-floor breezeway.
    c = B('WTHR2_Connector_Stub')
    c.box(38.473, 4.10, STUB_Z0 + 0.18, 39.30, 20.31, 13.85, 'lime')
    c.box(38.473, 3.98, STUB_Z0, 39.42, 20.43, STUB_Z0 + 0.18, 'lime')          # stepped soffit fascia
    c.box(38.473, 4.02, STUB_Z0 + 0.18, 39.38, 20.39, STUB_Z0 + 0.32, 'lime')
    # fluted vertical limestone piers flanking the curtain-wall bays along east face
    for k in range(7):
        yp = 4.35 + k * 2.60
        c.box(39.26, yp - 0.28, STUB_Z0 + 0.32, 39.38, yp + 0.28, 13.85, 'lime')
        for fl in (-0.14, 0.0, 0.14):
            c.box(39.38, yp + fl - 0.035, STUB_Z0 + 0.45, 39.41, yp + fl + 0.035, 13.72, 'lime_carved')
    # finely divided curtain-wall bays on east face (4 narrow vertical lites per bay, crisp aluminum mullions)
    for k in range(6):
        y0, y1 = 4.63 + k * 2.60, 6.67 + k * 2.60
        c.box(39.29, y0, 2.85, 39.31, y1, 13.55, 'panel_dark')
        # spandrel bands at floor slabs
        for (sa, sb) in ((5.95, 6.95), (9.95, 10.95)):
            c.box(39.31, y0, sa, 39.34, y1, sb, 'panel_grey')
            c.box(39.34, y0, sa - 0.025, 39.365, y1, sa + 0.025, 'steel')
            c.box(39.34, y0, sb - 0.025, 39.365, y1, sb + 0.025, 'steel')
        # perimeter frame & intermediate transoms
        for zm in (2.85, 4.45, 8.45, 12.25, 13.55):
            c.box(39.31, y0, zm - 0.028, 39.36, y1, zm + 0.028, 'steel')
        # 4 closely-spaced vertical aluminum mullions per bay
        for j in range(5):
            ym = y0 + (y1 - y0) * j / 4.0
            c.box(39.31, ym - 0.026, 2.85, 39.365, ym + 0.026, 13.55, 'steel')
    # stepped cornice & parapet coping at roof of connector stub
    c.box(38.473, 3.96, 13.85, 39.44, 20.45, 14.02, 'lime')
    c.box(38.473, 3.92, 14.02, 39.48, 20.49, 14.16, 'lime')
    # south & north return faces of connector stub: finely mullioned vertical glass bay matching southeast photo
    for yr, sgn in ((4.09, -1), (20.32, 1)):
        ya, yb = sorted((yr, yr + sgn * 0.04))
        c.box(38.62, ya, 2.85, 39.24, yb, 13.55, 'panel_dark')
        for zm in (2.85, 5.95, 6.95, 9.95, 10.95, 13.55):
            c.box(38.60, ya - 0.015, zm - 0.028, 39.26, yb + 0.015, zm + 0.028, 'steel')
        for xm in (38.62, 38.82, 39.03, 39.24):
            c.box(xm - 0.022, ya - 0.015, 2.85, xm + 0.022, yb + 0.015, 13.55, 'steel')


def plinth_and_belts(B):
    P = RING
    acc = B('WTHR2_Belts')
    # plinth (water table): S/W faces top 0.35, N/E faces top -0.30
    def plinth(path, top, e0, e1):
        sweep(acc, ext_path(path, e0, e1), [(0.0, ZB), (0.07, ZB), (0.07, top - 0.07), (0.0, top)], 'lime',
              False, True)
    # west face: broken at the two stair grade exits (west_door)
    xw, e = P[0][0], W_DOOR_HW + 0.30
    dn, ds = W_BRICK[W_DOOR_K], W_1S06
    plinth([P[13], (xw, dn + e)], 0.35, 0.07, 0.0)
    plinth([(xw, dn - e), (xw, ds + e)], 0.35, 0.0, 0.0)
    plinth([(xw, ds - e), P[0], P[1]], 0.35, 0.0, 0.02)
    plinth([P[4], P[5]], 0.35, 0.02, 0.07)
    # east face: broken at the 1S02 grade exit (east_door) and the 1H02 breezeway door (r02 C6)
    xe, e2, e3 = P[5][0], E_DOOR_HW + 0.30, E_1H02_HW + 0.10
    plinth([P[5], (xe, E_1S02 - e2)], -0.30, 0.0, 0.0)
    plinth([(xe, E_1S02 + e2), (xe, E_1H02 - e3)], -0.30, 0.0, 0.0)
    plinth([(xe, E_1H02 + e3), P[6], P[7], P[8], P[9], P[10], P[11], P[12], P[13]], -0.30, 0.0, 0.0)

    def belts(path, e0, e1):
        pp = ext_path(path, e0, e1)
        sweep(acc, pp, [(0.0, DB[0]), (0.05, DB[0]), (0.05, DB[1]), (0.10, DB[1] + 0.03), (0.16, DB[1] + 0.08),
                        (0.16, DB[2] - 0.03), (0.0, DB[2])], 'lime', False, True)
        sweep(acc, pp, [(0.0, BB[0]), (0.04, BB[0]), (0.04, BB[1] - 0.22), (0.09, BB[1] - 0.18),
                        (0.15, BB[1] - 0.10), (0.15, BB[1] - 0.03), (0.0, BB[1])], 'lime', False, True)
    belts([P[12], P[13], P[0], P[1]], 0.0, 0.02)
    belts([P[4], P[5], P[6], P[7], P[8], P[9]], 0.02, 0.0)


def build_exterior_faces(B):
    face_south_wings(B)
    face_west(B)
    face_north(B)
    face_east(B)
    plinth_and_belts(B)




# ----------------------------------------------------------------------------------------------
# Pavilion (front face x -14.287..14.284 at y -31.035, returns at x -14.287 / 14.284) and portico
# ----------------------------------------------------------------------------------------------

PIL_U = [-8.25, -4.95, -1.65, 1.65, 4.95, 8.25]
BAY_U = [-6.6, -3.3, 0.0, 3.3, 6.6]
PIL_W = 0.9
PIL_PROUD = 0.30
Z_BASECORN = (2.85, 3.05)
Z_ENT = (10.15, 10.5, 11.0, 11.35)       # architrave bottom, frieze bottom, cornice bottom, cornice top
ATTIC_WIN = (11.62, 13.37)
END_WIN_U = 12.4


def overhead_door(B, face, u0, u1, z0, z1, sb=0.2):
    d = B('WTHR2_Doors')
    face.box(d, u0, u1, -sb - 0.05, -sb, z0, z1, 'panel_grey')
    n = 6
    for k in range(1, n):
        z = z0 + (z1 - z0) * k / n
        face.box(d, u0 + 0.02, u1 - 0.02, -sb + 0.0, -sb + 0.012, z - 0.012, z + 0.012, 'frame')
    zg0 = z0 + (z1 - z0) * 4 / n + 0.06
    zg1 = z0 + (z1 - z0) * 5 / n - 0.06
    for k in range(4):
        a = u0 + 0.1 + (u1 - u0 - 0.2) * k / 4
        b = u0 + 0.1 + (u1 - u0 - 0.2) * (k + 1) / 4 - 0.06
        face.box(d, a, b, -sb + 0.0, -sb + 0.006, zg0, zg1, 'glass')
    face.box(d, u0 - 0.06, u1 + 0.06, -sb - 0.05, -sb + 0.04, z1, z1 + 0.08, 'frame')


PORTICO_LABELS = ('ANALYTICAL', 'INORGANIC', 'GENERAL', 'ORGANIC', 'PHYSICAL')


def relief_motif(acc, face, k, uc, zc, d):
    """Five sculpted limestone chemistry bas-relief plaques (front_pavilion_crop.jpg): fuller volumetric
    stone relief forms inside a recessed moulded frame above the inscribed discipline band."""
    m = 'lime_carved'
    # Moulded outer frame around the relief field
    fw = 0.62
    fh = 0.36
    face.box(acc, uc - fw, uc + fw, d, d + 0.025, zc - fh, zc - fh + 0.035, m)
    face.box(acc, uc - fw, uc + fw, d, d + 0.025, zc + fh - 0.035, zc + fh, m)
    face.box(acc, uc - fw, uc - fw + 0.035, d, d + 0.025, zc - fh, zc + fh, m)
    face.box(acc, uc + fw - 0.035, uc + fw, d, d + 0.025, zc - fh, zc + fh, m)
    # Recessed sculpted medallion/backing bed
    face.box(acc, uc - fw + 0.05, uc + fw - 0.05, d, d + 0.012, zc - fh + 0.05, zc + fh - 0.05, 'lime')

    def bm(u0, z0, u1, z1, w=0.045, dp=0.05):
        acc.beam(face.p(u0, d + dp * 0.5, z0), face.p(u1, d + dp * 0.5, z1), w, dp, m, up=face.n())

    if k == 0:      # ANALYTICAL: classical sculpted analytical balance on moulded plinth with hanging pans
        face.prism(acc, [(uc - 0.24, zc - 0.28), (uc + 0.24, zc - 0.28), (uc + 0.16, zc - 0.20),
                         (uc - 0.16, zc - 0.20)], d, d + 0.055, m)
        face.prism(acc, [(uc - 0.055, zc - 0.20), (uc + 0.055, zc - 0.20), (uc + 0.035, zc + 0.22),
                         (uc - 0.035, zc + 0.22)], d, d + 0.052, m)
        disc(acc, face, uc, zc + 0.21, 0.075, d, d + 0.06, m, 12)
        face.prism(acc, [(uc - 0.44, zc + 0.15), (uc + 0.44, zc + 0.15), (uc + 0.40, zc + 0.21),
                         (uc - 0.40, zc + 0.21)], d, d + 0.05, m)
        for s in (-1, 1):
            px = uc + s * 0.36
            bm(px, zc + 0.16, px - 0.13, zc - 0.08, 0.024, 0.038)
            bm(px, zc + 0.16, px + 0.13, zc - 0.08, 0.024, 0.038)
            bm(px, zc + 0.16, px, zc - 0.08, 0.022, 0.035)
            face.prism(acc, [(px - 0.16, zc - 0.07), (px + 0.16, zc - 0.07), (px + 0.11, zc - 0.15),
                             (px - 0.11, zc - 0.15)], d, d + 0.055, m)
    elif k == 1:    # INORGANIC: sculpted retort, Erlenmeyer flask, and curling stone vapour scrolls
        face.prism(acc, [(uc - 0.32, zc - 0.26), (uc + 0.14, zc - 0.26), (uc - 0.03, zc + 0.06),
                         (uc - 0.03, zc + 0.24), (uc - 0.15, zc + 0.24), (uc - 0.15, zc + 0.06)], d, d + 0.058, m)
        face.box(acc, uc - 0.18, uc, d, d + 0.062, zc + 0.22, zc + 0.26, m)
        disc(acc, face, uc + 0.26, zc - 0.10, 0.14, d, d + 0.055, m, 14)
        bm(uc + 0.26, zc + 0.02, uc + 0.02, zc + 0.18, 0.04, 0.045)
        for s in (-1, 1):
            disc(acc, face, uc - 0.09 + s * 0.14, zc + 0.28, 0.055, d, d + 0.042, m, 10)
    elif k == 2:    # GENERAL: sculpted classical urn/alembic flanked by laurel scrolls & periodic frieze
        disc(acc, face, uc, zc - 0.02, 0.22, d, d + 0.055, m, 16)
        face.prism(acc, [(uc - 0.26, zc - 0.28), (uc + 0.26, zc - 0.28), (uc + 0.16, zc - 0.18),
                         (uc - 0.16, zc - 0.18)], d, d + 0.055, m)
        for i in range(6):
            for j in range(2):
                u = uc - 0.46 + i * 0.185
                z = zc + 0.18 - j * 0.18
                if abs(u + 0.07 - uc) < 0.14:
                    continue
                face.box(acc, u, u + 0.13, d, d + 0.044, z - 0.13, z, m)
    elif k == 3:    # ORGANIC: sculpted hexagonal benzene ring & tetrahedral carbon relief with foliate scrolls
        hex_pts = [(uc + 0.24 * math.cos(math.pi / 6 + i * math.pi / 3),
                    zc + 0.02 + 0.24 * math.sin(math.pi / 6 + i * math.pi / 3)) for i in range(6)]
        for i in range(6):
            p0, p1 = hex_pts[i], hex_pts[(i + 1) % 6]
            bm(p0[0], p0[1], p1[0], p1[1], 0.05, 0.055)
            disc(acc, face, p0[0], p0[1], 0.052, d, d + 0.062, m, 10)
        disc(acc, face, uc, zc + 0.02, 0.11, d, d + 0.045, m, 12)
        for s in (-1, 1):
            disc(acc, face, uc + s * 0.42, zc - 0.08, 0.09, d, d + 0.048, m, 12)
            bm(uc + s * 0.22, zc - 0.04, uc + s * 0.38, zc - 0.08, 0.038, 0.045)
    else:           # PHYSICAL: sculpted classical scroll waves, phase curves & optical prism relief
        face.prism(acc, [(uc - 0.42, zc - 0.24), (uc - 0.10, zc - 0.24), (uc - 0.26, zc + 0.18)], d, d + 0.058, m)
        bm(uc - 0.44, zc - 0.26, uc + 0.44, zc - 0.26, 0.045, 0.05)
        pts = [(uc - 0.12 + 0.062 * i, zc - 0.16 + 0.34 * (1 - math.exp(-0.42 * i))) for i in range(10)]
        for i in range(9):
            bm(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 0.042, 0.052)
        for sx in (-0.34, 0.06, 0.34):
            disc(acc, face, uc + sx, zc + 0.14, 0.075, d, d + 0.048, m, 12)


def meander(acc, face, u0, u1, z0, z1, d, mat='lime_carved'):
    """Greek-key band between z0 and z1 (raised fret on a flush ground)."""
    h = z1 - z0
    p = h * 1.2
    n = max(1, int((u1 - u0) / p))
    p = (u1 - u0) / n
    w = h * 0.16
    face.box(acc, u0, u1, d, d + 0.02, z0, z0 + w, mat)
    face.box(acc, u0, u1, d, d + 0.02, z1 - w, z1, mat)
    for i in range(n):
        a = u0 + i * p
        face.box(acc, a, a + w, d, d + 0.02, z0, z1 - w * 2, mat)
        face.box(acc, a, a + p * 0.7, d, d + 0.02, z1 - w * 3, z1 - w * 2, mat)
        face.box(acc, a + p * 0.7 - w, a + p * 0.7, d, d + 0.02, z0 + w * 2, z1 - w * 2, mat)
        face.box(acc, a + p * 0.35, a + p * 0.7, d, d + 0.02, z0 + w * 2, z0 + w * 3, mat)


def face_pavilion(B):
    f = Face('y', -31.035, -1, 'S_P')
    fs = FaceSpec(f, -14.287, 14.284, wall_obj='WTHR2_Pavilion_Walls', trim_obj='WTHR2_Portico')
    tr = B('WTHR2_Portico')
    # flush materials: ashlar ground storey, limestone portico and end-bay frames, brick panels and fields
    fs.rect(-14.4, 14.4, ZB, Z_BASECORN[0], 'ashlar')
    for u in (-1.65, -4.95, 1.65, 4.95):           # recessed brick strips in the attic piers
        fs.rect(u - 0.13, u + 0.13, ATTIC_WIN[0], 13.95, 'brick')
    fs.rect(-8.7, 8.7, Z_BASECORN[0], CORN0, 'lime')
    for s in (-1, 1):
        a, b = sorted((s * 8.7, s * 10.3))
        fs.rect(a, b, Z_BASECORN[0], CORN0, 'brick')
        # end bay: rusticated inner pier, brick field, quoined corner, limestone attic
        p0, p1 = sorted((s * 10.3, s * 11.05))
        rustic(fs, p0, p1, Z_BASECORN[1], BB[0])
        fs.rect(min(s * 10.3, s * 14.287), max(s * 10.3, s * 14.287), BB[1], CORN0, 'lime')
        corner_quoins(fs, s * 14.287, -s, Z_BASECORN[1], BB[0], 0.9, 0.5)
        uc = s * END_WIN_U
        a, b = uc - 0.75, uc + 0.75
        fs.op(a, b, ROW_C[0], ROW_C[1], 'w66', 'lime')
        fs.op(a, b, ROW_B[0], ROW_B[1], 'w66', 'lime')
        fs.op(a, b, ROW_A[0], ROW_A[1], 'w66', 'lime', ac=(s > 0))
        for (z0, z1) in (ROW_C, ROW_B):
            fs.box(a - 0.08, b + 0.08, 0.0, 0.08, z0 - 0.10, z0, 'lime')
            fs.box(a - 0.03, b + 0.03, 0.0, 0.012, z1, z1 + 0.23, 'brick')
        pz0, pz1 = ROW_C[1] + 0.32, ROW_B[0] - 0.30
        fs.rect(a - 0.08, b + 0.08, pz0, pz1, 'lime')
        fs.box(a - 0.08, b + 0.08, 0.0, 0.035, pz0, pz1, 'lime')
        fs.text('BOYLE' if s < 0 else 'BERZELIUS', uc, (pz0 + pz1) / 2, 0.035, 0.17, 'serif', 'incised', 1.05)
        fs.box(a - 0.10, b + 0.10, 0.0, 0.08, ROW_A[0] - 0.10, ROW_A[0], 'lime')
        # raised panels either side of the row-A window
        for (q0, q1) in (sorted((s * 10.45, a if s > 0 else b)), sorted((b if s > 0 else a, s * 14.13))):
            if q1 - q0 > 0.5:
                fs.box(q0 + 0.12, q1 - 0.12, 0.0, 0.03, ROW_A[0] + 0.05, ROW_A[1] - 0.05, 'lime')
        # ground storey of the end bays
        if s < 0:
            fs.op(uc - 0.55, uc + 0.55, 0.9, 2.3, 'multi', 'ashlar', nc=2, nr=2)
        else:
            fs.op(uc - 1.0, uc + 1.0, -0.60, 2.40, 'open', 'ashlar')
            overhead_door(B, f, uc - 1.0, uc + 1.0, -0.60, 2.40)
    # portico: doors, grilles, windows, relief panels, attic windows
    for k, u in enumerate(BAY_U):
        a, b = u - 0.75, u + 0.75
        fs.op(a, b, ROW_C[0], ROW_C[1], 'w66', 'lime')
        fs.op(a, b, ROW_B[0], ROW_B[1], 'w66', 'lime', ac=(k == 3))
        fs.op(u - 0.62, u + 0.62, ATTIC_WIN[0], ATTIC_WIN[1], 'w66', 'lime', ac=(k in (1, 2, 4)))
        fs.box(a - 0.06, b + 0.06, 0.0, 0.07, ROW_C[0] - 0.08, ROW_C[0], 'lime')
        fs.box(u - 0.68, u + 0.68, 0.0, 0.06, ATTIC_WIN[0] - 0.08, ATTIC_WIN[0], 'lime')
        # relief panel between C and B: meander band, sculpted motif plaque, inscribed label band
        pz0, pz1 = ROW_C[1] + 0.12, ROW_B[0] - 0.12
        fs.box(a, b, 0.0, 0.02, pz0, pz1, 'lime')
        meander(tr, f, a + 0.06, b - 0.06, pz1 - 0.24, pz1 - 0.04, 0.02)
        relief_motif(tr, f, k, u, (pz0 + pz1) / 2 + 0.02, 0.02)
        f.box(tr, a + 0.10, b - 0.10, 0.02, 0.042, pz0 + 0.04, pz0 + 0.22, 'lime_carved')
        fs.text(PORTICO_LABELS[k], u, pz0 + 0.13, 0.042, 0.115, 'serif', 'incised', 1.08)
        if u in (-3.3, 0.0, 3.3):
            fs.op(u - 0.85, u + 0.85, 0.80, 2.65, 'door', 'lime', leaves=2, transom=0.45, sb=0.42, glass_frac=0.0)
            # splayed surround, cap and shell crest
            fs.box(u - 1.05, u - 0.85, 0.0, 0.07, 0.80, 2.65, 'lime')
            fs.box(u + 0.85, u + 1.05, 0.0, 0.07, 0.80, 2.65, 'lime')
            fs.box(u - 1.12, u + 1.12, 0.0, 0.12, 2.65, 2.80, 'lime')
            shell(tr, f, u, 2.80, 0.32, 0.0, 0.10)
        else:
            fs.op(u - 0.65, u + 0.65, 1.0, 2.4, 'grille', 'lime')
    # bronze plaque between the west and the centre door
    f.box(tr, -1.95, -1.35, 0.0, 0.03, 1.35, 2.15, 'bronze')
    # pilasters: pedestal, base, shaft, Ionic capital
    for u in PIL_U:
        f.box(tr, u - PIL_W / 2 - 0.10, u + PIL_W / 2 + 0.10, 0.0, PIL_PROUD + 0.10, Z_BASECORN[1], 3.30, 'lime')
        f.box(tr, u - PIL_W / 2 - 0.05, u + PIL_W / 2 + 0.05, 0.0, PIL_PROUD + 0.05, 3.30, 3.55, 'lime')
        f.box(tr, u - PIL_W / 2, u + PIL_W / 2, 0.0, PIL_PROUD, 3.55, 9.70, 'lime')
        ionic_capital(tr, f, u, PIL_W, 9.70, 0.45, 0.0, PIL_PROUD)
        if abs(u) < 8:
            shell(tr, f, u, Z_ENT[3], 0.26, 0.0, 0.08)
    # entablature over the portico (architrave, inscribed frieze, cornice)
    f.box(tr, -8.85, 8.85, 0.0, 0.36, Z_ENT[0], Z_ENT[1], 'lime')
    f.box(tr, -8.85, 8.85, 0.0, 0.33, Z_ENT[1], Z_ENT[2], 'lime')
    f.box(tr, -8.95, 8.95, 0.0, 0.45, Z_ENT[2], Z_ENT[2] + 0.12, 'lime')
    f.box(tr, -9.05, 9.05, 0.0, 0.58, Z_ENT[2] + 0.12, Z_ENT[3], 'lime')
    fs.text('WETHERILL  CHEMISTRY  LABORATORY', 0.0, (Z_ENT[1] + Z_ENT[2]) / 2, 0.33, 0.40, 'serif', 'incised', 1.2)
    build_face(B, fs)
    # returns (2.775 m deep): quoins wrap the front corner, brick field, limestone pier at the wing junction
    for s in (-1, 1):
        f = Face('x', s * 14.287 if s < 0 else 14.284, s, 'S_PR%d' % s)
        fs = FaceSpec(f, -31.035, -28.26, wall_obj='WTHR2_Pavilion_Walls', trim_obj='WTHR2_Portico')
        fs.rect(-31.2, -28.0, ZB, Z_BASECORN[0], 'ashlar')
        corner_quoins(fs, -31.035, 1, Z_BASECORN[1], BB[0], 0.5, 0.9)
        fs.rect(-29.2, -28.26, Z_BASECORN[1], BB[0], 'lime')
        fs.rect(-31.035, -28.26, BB[1], CORN0, 'lime')
        fs.box(-28.95, -28.45, 0.0, 0.03, BB[1] + 0.2, CORN0 - 0.2, 'lime')
        build_face(B, fs)


def pavilion_mouldings(B):
    acc = B('WTHR2_Belts')
    P = RING
    pp = ext_path([P[1], P[2], P[3], P[4]], 0.02, 0.02)
    sweep(acc, pp, [(0.0, Z_BASECORN[0]), (0.08, Z_BASECORN[0]), (0.08, Z_BASECORN[0] + 0.06), (0.18, 2.97),
                    (0.26, 3.0), (0.26, Z_BASECORN[1]), (0.0, Z_BASECORN[1])], 'lime', False, True)
    sweep(acc, pp, [(0.0, BB[0]), (0.05, BB[0]), (0.05, 11.0), (0.12, 11.06), (0.22, 11.2), (0.22, 11.35),
                    (0.0, 11.35)], 'lime', False, True)
    sweep(acc, pp, [(0.0, ZB), (0.10, ZB), (0.10, -0.25), (0.0, -0.18)], 'ashlar', False, True)


def entrance(B):
    """Entrance stairs (x +-5.9, 9 risers to the +0.80 landing), landing, retaining wall, cheeks, lamps, rails."""
    st = B('WTHR2_Entrance_Stairs')
    st.box(-7.2, -38.0, -0.62, 7.2, -37.0, -0.60, 'concrete')
    rise = 1.40 / 9
    for k in range(9):
        y0 = -37.0 + 0.4 * k
        st.box(-5.9, y0, -0.62, 5.9, -33.4, -0.60 + rise * (k + 1), 'lime')
    st.box(-8.7, -33.4, -0.62, 8.7, -31.035, 0.80, 'lime')
    for s in (-1, 1):
        a, b = sorted((s * 5.9, s * 8.7))
        st.box(a, -33.55, -0.62, b, -33.4, 1.05, 'lime')          # retaining wall + low parapet
        st.box(a, -33.6, 1.05, b, -33.35, 1.13, 'lime')
        c0, c1 = sorted((s * 5.9, s * 6.45))
        st.poly([(c0, -37.35, -0.62), (c1, -37.35, -0.62), (c1, -33.4, -0.62), (c0, -33.4, -0.62)], 'lime', (0, 0, -1))
        Acc_cheek = [(-37.35, -0.62), (-37.35, 0.05), (-36.7, 0.05), (-33.4, 1.20), (-33.4, -0.62)]
        side = Face('x', c0, -1)
        side.prism(st, Acc_cheek, 0.0, -(c1 - c0), 'lime')
        # monumental fluted lamp post with octagonal bronze lantern cage at stair foot (front_pavilion_crop)
        lx, ly = s * 6.18, -37.05
        st.box(lx - 0.36, ly - 0.36, 0.05, lx + 0.36, ly + 0.36, 0.42, 'lime')
        st.box(lx - 0.32, ly - 0.32, 0.42, lx + 0.32, ly + 0.32, 0.48, 'lime')
        lp = B('WTHR2_Lamp_Posts')
        lp.cyl(lx, ly, 0.48, 0.68, 0.19, 'lamp_green', 16, True, 0.15)
        lp.cyl(lx, ly, 0.68, 0.92, 0.15, 'lamp_green', 16, True, 0.105)
        lp.cyl(lx, ly, 0.92, 3.22, 0.09, 'lamp_green', 16, True, 0.072)
        lp.cyl(lx, ly, 3.22, 3.34, 0.15, 'lamp_green', 12, True, 0.18)
        lp.cyl(lx, ly, 3.34, 3.96, 0.17, 'lamp_glass', 8, True, 0.21)
        # 8-ribbed octagonal bronze lantern cage around the glass diffuser
        for rk in range(8):
            ang = 2.0 * math.pi * rk / 8.0
            ca, sa = math.cos(ang), math.sin(ang)
            lp.beam((lx + 0.185 * ca, ly + 0.185 * sa, 3.34),
                    (lx + 0.225 * ca, ly + 0.225 * sa, 3.96), 0.02, 0.02, 'lamp_green')
        lp.cyl(lx, ly, 3.94, 4.00, 0.24, 'lamp_green', 8, True, 0.26)
        lp.cyl(lx, ly, 4.00, 4.18, 0.25, 'lamp_green', 8, True, 0.07)
        lp.sphere(lx, ly, 4.22, 0.06, 'lamp_green', 8, 4)
    # double-bar white tubular handrails (top rail + intermediate lower rail) in front of every pier & cheek wall
    # matching front_full_1600 / front_pavilion_crop / oep_wthr_southwest_view
    hr = B('WTHR2_Handrails')
    for x in (-5.75, -4.95, -1.65, 1.65, 4.95, 5.75):
        ya, yb = -37.3, -33.2
        for dz, rad in ((0.92, 0.044), (0.50, 0.032)):
            za = -0.60 + dz
            zb = 0.80 + dz
            hr.beam((x, ya - 0.30, za), (x, ya, za), rad, rad, 'rail_white')
            hr.beam((x, ya, za), (x, yb, zb), rad, rad, 'rail_white')
            hr.beam((x, yb, zb), (x, yb + 0.65, zb), rad, rad, 'rail_white')
        # return loop at bottom & top of each handrail
        hr.cyl(x, ya - 0.30, -0.60 + 0.50, -0.60 + 0.92, 0.02, 'rail_white', 8)
        hr.cyl(x, yb + 0.65, 0.80, 0.80 + 0.92, 0.022, 'rail_white', 8)
        for t in (0.0, 0.25, 0.50, 0.75, 1.0):
            y = ya + (yb - ya) * t
            ztop = (-0.60 + 0.92) + (1.40) * t
            k = min(8, max(0, int((y + 37.0) / 0.4)))
            zbase = -0.60 if y < -37.0 else min(0.80, -0.60 + rise * (k + 1))
            hr.cyl(x, y, zbase, ztop, 0.022, 'rail_white', 8)


def build_pavilion(B):
    face_pavilion(B)
    pavilion_mouldings(B)
    entrance(B)




# ----------------------------------------------------------------------------------------------
# Copper cornice, red tile roof band, flat roof, light courts, monitor, penthouse (roof equipment: p5b)
# (research_notes.md "Roof"; aerial imagery: tile band about 5.6 m deep around a flat centre)
# ----------------------------------------------------------------------------------------------

ROOF_IN = 5.6                    # plan run of the tile band, from the wall line to the curb
Z_RIDGE = 18.05
Z_FLAT = 17.5
Z_FLAT_U = 17.15                 # flat roof underside = 5th-floor ceiling
# finished floor levels and ceilings (slab undersides), interior_layout.md "Levels"
FFL = {1: -0.6, 2: 2.6, 3: 6.6, 4: 10.6, 5: 14.5}
CEIL = {1: 2.25, 2: 6.25, 3: 10.25, 4: 14.15, 5: 17.15}
FFL_2 = FFL[2]
EAVE_D = 0.35                    # tile band starts this far outside the wall line (on the cornice top)
# the 0.18 m jog of the east wall (P6/P7) is dropped for the large inward offsets
RING_ROOF = RING[:6] + [(38.473, 30.865)] + RING[9:]
CORNICE = [(0.0, 14.19), (0.06, 14.19), (0.06, 14.32), (0.13, 14.36), (0.13, 14.40), (0.18, 14.40),
           (0.18, 14.54), (0.30, 14.58), (0.60, 14.60), (0.60, 14.78), (0.63, 14.80), (0.66, 14.86),
           (0.66, 14.95), (0.0, 14.95)]
COURTS = [  # name, x0, y0, x1, y1, court roof (top), floors with court windows
    ('W', -26.5, -17.0, -14.0, -3.3, 3.3, (2, 3, 4, 5)),
    ('H', -9.5, -17.0, 9.5, 5.3, 11.3, (4, 5)),
    ('E', 15.0, -15.0, 26.0, -3.0, 3.5, (3, 4, 5)),
]
COURT_ROWS = {2: (3.62, 5.70), 3: ROW_B, 4: ROW_A, 5: (15.15, 16.85)}
# court windows per (court, wall) -> {floor: count (evenly spaced) or tuple of centres}: CAD plans 2-5,
# interior_layout.md:30-32. W court: 4 per floor on N/W/S (F2-5), 1 at Stair S2 (y -14.5) on E. E court: N 6
# (F2-4), E 4 (F2-4) + 2 (F5), S 4 (F2-5), W none. WTHR 200 well: F4 5 N, 5 S, 2 W, 2 E (y -1..4); F5 3 N, 5 S.
_F25 = {2: 4, 3: 4, 4: 4, 5: 4}
COURT_WIN = {('W', 'N'): _F25, ('W', 'W'): _F25, ('W', 'S'): _F25,
             ('W', 'E'): {fl: (-14.5,) for fl in (2, 3, 4, 5)},
             ('E', 'N'): {2: 6, 3: 6, 4: 6}, ('E', 'E'): {2: 4, 3: 4, 4: 4, 5: 2}, ('E', 'S'): _F25,
             ('H', 'N'): {4: 5, 5: 3}, ('H', 'S'): {4: 5, 5: 5}, ('H', 'W'): {4: (0.25, 2.75)},
             ('H', 'E'): {4: (0.25, 2.75)}}
COURT_WIN_HW = {('E', 'N'): 0.55}       # narrower lights where 6 share the 11 m east-court north wall
# court walls start under the court roof: W and E courts at the 2nd-floor slab underside (the room
# below gets a coffer up to the court roof), the hall well at the 1st-floor slab (WTHR 200 walls)
COURT_WALL_Z0 = {'W': 2.25, 'H': ZB, 'E': 2.25}
HALL_DOORS_S = ((-5.4, -3.1), (3.3, 5.6))         # from the 2nd-floor corridor onto the top cross aisle
HALL_DOORS_N = ((-8.2, -7.0), (7.0, 8.2))         # from the 1st-floor north corridor onto the platform
# east-court raised monitor: an OPAQUE curbed sheet-metal plenum box, not a laylight (research ANSWER 4:
# wthr_floorplan_1.jpg puts the windowless WTHR 104 below; jwmcq_wthr104_wthr320_sheet.jpg shows no daylight)
MONITOR = (18.5, -11.0, 22.5, -7.5, 3.5, 5.2)
# NE penthouse from the 2018 LiDAR blob x 12.6..18.6, y 8.1..15.1, top 22.04 (slab top = zt + 0.25); research
# README:222 gives y ~12..16 from the oblique views, the orthographic LiDAR is used for the plan position
PENTHOUSE = (12.6, 8.2, 18.4, 15.0, Z_FLAT, 21.75)


def court_holes(expand=TW):
    return [(c[1] - expand, c[2] - expand, c[3] + expand, c[4] + expand) for c in COURTS]


def flat_box(acc, x0, y0, x1, y1, z0, z1, top, bot, side=None):
    acc.poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top, (0, 0, 1))
    if bot is not None:
        acc.poly([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], bot, (0, 0, -1))
    if side is not None:
        acc.poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], side, (0, -1, 0))
        acc.poly([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], side, (0, 1, 0))
        acc.poly([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], side, (-1, 0, 0))
        acc.poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], side, (1, 0, 0))


def corner_kinds(pts):
    """+1 for a convex (left-turn) vertex of a CCW ring, -1 for a reflex vertex."""
    out = []
    n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[(i + 1) % n]
        cr = (bx - ax) * (cy - by) - (by - ay) * (cx - bx)
        out.append(1 if cr > 0 else -1)
    return out


def cornice(B):
    acc = B('WTHR2_Cornice')
    sweep(acc, RING, CORNICE, 'copper', closed=True)
    # dentil course in front of the band between 14.40 and 14.54
    n = len(RING)
    kinds = corner_kinds(RING)
    for i in range(n):
        (x0, y0), (x1, y1) = RING[i], RING[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1.0:
            continue
        tx, ty = (x1 - x0) / L, (y1 - y0) / L
        nx, ny = ty, -tx
        s0 = 0.14 + (0.30 if kinds[i] < 0 else 0.0)
        s1 = L - 0.14 - (0.30 if kinds[(i + 1) % n] < 0 else 0.0)
        if kinds[i] > 0:
            s0 -= 0.18          # run the dentils round the convex corner
        if kinds[(i + 1) % n] > 0:
            s1 += 0.18
        cnt = max(1, int((s1 - s0) / 0.17))
        for k in range(cnt + 1):
            s = s0 + (s1 - s0) * k / cnt
            cx, cy = x0 + tx * s + nx * 0.225, y0 + ty * s + ny * 0.225
            hx = abs(tx) * 0.045 + abs(nx) * 0.045
            hy = abs(ty) * 0.045 + abs(ny) * 0.045
            acc.box(cx - hx, cy - hy, 14.415, cx + hx, cy + hy, 14.525, 'copper')


def tile_roof(B):
    acc = B('WTHR2_Tile_Roof')
    sweep(acc, RING_ROOF, [(EAVE_D, 14.95), (-ROOF_IN, Z_RIDGE)], 'tile', closed=True)
    fl = B('WTHR2_Roof_Flashing')
    sweep(fl, RING_ROOF, [(-ROOF_IN + 0.18, Z_RIDGE - 0.1), (-ROOF_IN + 0.18, Z_RIDGE + 0.07),
                          (-ROOF_IN - 0.08, Z_RIDGE + 0.07), (-ROOF_IN - 0.08, Z_FLAT)], 'copper', closed=True)
    mt = mitres(RING_ROOF, True)
    kinds = corner_kinds(RING_ROOF)
    slope = (Z_RIDGE - 14.95) / (EAVE_D + ROOF_IN)
    for i, P in enumerate(RING_ROOF):
        m = mt[i]
        da, db = EAVE_D - 0.05, -ROOF_IN + 0.2
        za, zb = 14.95 + 0.05 * slope, Z_RIDGE - 0.2 * slope
        lift = 0.06 if kinds[i] > 0 else 0.012
        p0 = (P[0] + da * m[0], P[1] + da * m[1], za + lift)
        p1 = (P[0] + db * m[0], P[1] + db * m[1], zb + lift)
        if kinds[i] > 0:
            acc.beam(p0, p1, 0.20, 0.12, 'tile')            # hip ridge tiles
        else:
            fl.beam(p0, p1, 0.34, 0.02, 'copper_dark')      # valley flashing


def flat_roof(B):
    acc = B('WTHR2_Roof')
    poly = offset_pts(RING_ROOF, -ROOF_IN - 0.10)    # runs 2 cm under the curb face (no slot at the edge)
    slab_cells(acc, poly, court_holes(), Z_FLAT_U, Z_FLAT, 'roof_dark', 'ceiling', None, sides=False)
    # roof hatches and drains (hatches kept clear of the p5b fan curbs and ducts)
    for (x, y) in ((-4.6, 14.6), (12.0, 19.0), (-27.7, -1.2), (30.0, 12.0)):
        acc.box(x - 0.55, y - 0.55, Z_FLAT, x + 0.55, y + 0.55, Z_FLAT + 0.35, 'galv')
    for (x, y) in ((-20.0, -20.0), (0.0, -21.0), (20.0, -20.0), (-30.0, 20.0), (0.0, 20.5), (30.0, 22.0)):
        acc.cyl(x, y, Z_FLAT, Z_FLAT + 0.05, 0.18, 'iron', 10)


def court_walls(B):
    rf = B('WTHR2_Court_Roofs')
    for (nm, x0, y0, x1, y1, zr, floors) in COURTS:
        zbot = COURT_WALL_Z0[nm]
        zc = zr - 0.35
        if nm == 'H':
            # Aerial_esri_z20_plain shows a distinct tonal split on WTHR 200's roof: dark charcoal membrane
            # over the south third (Balcony 300 zone, y -17.0..-10.2) and bright white membrane north of it.
            flat_box(rf, x0, y0, x1, -10.2, zc, zr, 'roof_dark_h', 'ceiling')
            flat_box(rf, x0, -10.2, x1, y1, zc, zr, 'roof_white', 'ceiling')
            rf.box(x0, -10.28, zr, x1, -10.12, zr + 0.06, 'galv')              # seam flashing strip
            for dx in (-6.0, 0.0, 6.0):
                rf.cyl(dx, -13.5, zr, zr + 0.06, 0.22, 'iron', 10)             # roof drains
                rf.cyl(dx, -2.5, zr, zr + 0.06, 0.22, 'iron', 10)
        else:
            flat_box(rf, x0, y0, x1, y1, zc, zr, 'gravel', 'ceiling')
            # perimeter gravel-stop flashing and court roof drain/walkway pads seen in aerial_esri_z20_plain
            rf.box(x0 + 0.8, y0 + 0.8, zr, x1 - 0.8, y0 + 1.5, zr + 0.04, 'concrete')
            rf.cyl((x0 + x1) / 2.0, (y0 + y1) / 2.0, zr, zr + 0.05, 0.20, 'iron', 10)
        faces = [(Face('y', y0, 1, 'C%s_S' % nm), x0, x1, True), (Face('y', y1, -1, 'C%s_N' % nm), x0, x1, True),
                 (Face('x', x0, 1, 'C%s_W' % nm), y0, y1, False), (Face('x', x1, -1, 'C%s_E' % nm), y0, y1, False)]
        for (f, a, b, ext) in faces:
            e = TW if ext else 0.0
            fs = FaceSpec(f, a - e, b + e, zbot, Z_FLAT, base='brick_court', wall_obj='WTHR2_Court_Walls',
                          trim_obj='WTHR2_Court_Trim')
            fs.caps = (ext, ext)
            # below the court roof the court-side face is an interior wall (room coffer or lecture hall)
            if nm == 'H':
                fs.rect(a - e, b + e, zbot, 6.2 if f.name == 'CH_N' else 3.8, 'wood_panel')
            fs.rect(a - e, b + e, zbot, zc, 'plaster')
            if f.name == 'CH_S':
                for (u0, u1) in HALL_DOORS_S:
                    fs.op(u0, u1, FFL_2, FFL_2 + 2.2, 'door', None, leaves=2, mat='wood_door', sb=0.12)
                    # Balcony 300 doors from 3H01 onto the rear aisle at FFL3 (interior_layout.md:72, 87;
                    # x assumed equal to the FFL2 doors below: ESTIMATE)
                    fs.op(u0, u1, FFL[3], FFL[3] + 2.2, 'door', None, leaves=2, mat='wood_door', sb=0.12)
            if f.name == 'CH_N':
                for (u0, u1) in HALL_DOORS_N:
                    fs.op(u0, u1, -0.45, 1.75, 'door', None, leaves=1, mat='wood_door', sb=0.12)
            if zbot > 0.0:
                B('WTHR2_Court_Walls').poly([f.p(a - e, 0.0, zbot), f.p(b + e, 0.0, zbot), f.p(b + e, -TW, zbot),
                                             f.p(a - e, -TW, zbot)], 'plaster', (0, 0, -1))
            L = b - a
            hw = COURT_WIN_HW.get((nm, f.name[-1]), 0.62)
            for fl, spec in sorted(COURT_WIN.get((nm, f.name[-1]), {}).items()):
                cs = spec if isinstance(spec, tuple) else [a + L * (k + 0.5) / spec for k in range(spec)]
                z0, z1 = COURT_ROWS[fl]
                if nm == 'H' and fl == 4:
                    z0 = 11.9
                for c in cs:
                    seed = _h(nm, round(c, 1), fl)
                    fs.op(c - hw, c + hw, z0, z1, 'w66', None, ac=(seed % 9 == 0), blinds=True)
                    fs.box(c - hw - 0.08, c + hw + 0.08, 0.0, 0.06, z0 - 0.08, z0, 'lime')          # sill
                    fs.box(c - hw - 0.08, c + hw + 0.08, 0.0, 0.02, z1, z1 + 0.16, 'lime')          # lintel
            build_face(B, fs)
            # parapet and coping above the flat roof
            tr = B('WTHR2_Court_Trim')
            f.box(tr, a - e, b + e, -TW, 0.0, Z_FLAT, Z_FLAT + 0.42, 'brick_court')
            ce = (TW + 0.05) if ext else -0.05
            f.box(tr, a - ce, b + ce, -TW - 0.05 if ext else -TW, 0.05, Z_FLAT + 0.42, Z_FLAT + 0.50, 'lime')


def monitor(B):
    """Opaque plenum box on the east court roof: concrete curb, standing-seam sheet-metal sides, membrane top
    with a metal coping (no glazing anywhere, research ANSWER 4)."""
    x0, y0, x1, y1, zb, zt = MONITOR
    acc = B('WTHR2_Court_Monitor')
    zc = zb + 0.30
    acc.box(x0 - 0.15, y0 - 0.15, zb, x1 + 0.15, y1 + 0.15, zc, 'concrete')
    flat_box(acc, x0, y0, x1, y1, zc, zt, 'membrane', None, 'galv')
    for (a0, b0, a1, b1) in ((x0 - 0.05, y0 - 0.05, x1 + 0.05, y0 + 0.05), (x0 - 0.05, y1 - 0.05, x1 + 0.05, y1 + 0.05),
                             (x0 - 0.05, y0 + 0.05, x0 + 0.05, y1 - 0.05), (x1 - 0.05, y0 + 0.05, x1 + 0.05, y1 - 0.05)):
        acc.box(a0, b0, zt - 0.06, a1, b1, zt + 0.04, 'galv')
    for f, a, b in ((Face('y', y0, -1, 'MON_S'), x0, x1), (Face('y', y1, 1, 'MON_N'), x0, x1),
                    (Face('x', x0, -1, 'MON_W'), y0, y1), (Face('x', x1, 1, 'MON_E'), y0, y1)):
        n = max(2, int((b - a) / 0.45))
        for k in range(1, n):
            u = a + (b - a) * k / n
            f.box(acc, u - 0.012, u + 0.012, 0.0, 0.025, zc, zt - 0.06, 'galv')


def penthouse(B):
    x0, y0, x1, y1, zb, zt = PENTHOUSE
    acc = B('WTHR2_Penthouse')
    acc.box(x0, y0, zb, x1, y1, zt, 'brick_court')
    flat_box(acc, x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12, zt, zt + 0.25, 'membrane', None, 'lime')
    fs = Face('y', y0, -1, 'PH_S')
    fs.box(acc, 14.2, 15.2, 0.0, 0.05, zb, zb + 2.2, 'door_dark')
    fs.box(acc, 14.1, 15.3, 0.0, 0.07, zb + 2.2, zb + 2.3, 'frame')
    fe = Face('x', x1, 1, 'PH_E')
    fe.box(acc, 10.0, 12.4, 0.0, 0.06, zb + 0.9, zb + 2.7, 'frame')
    for k in range(9):
        z = zb + 0.98 + k * 0.19
        fe.box(acc, 10.08, 12.32, 0.06, 0.14, z, z + 0.07, 'louver')
    # no stacks on the penthouse: the LiDAR blob is flat at 22.0 (the exhaust fans stand on the ranges, p5b)


def apply_world(objs, T):
    """Apply a world-space transform to a set of objects exactly once (parents and children together)."""
    def depth(o):
        d = 0
        p = o.parent
        while p is not None:
            d += 1
            p = p.parent
        return d
    tg = {o.name: T @ o.matrix_world.copy() for o in objs}
    for o in sorted(objs, key=lambda o: (depth(o), o.name)):
        o.matrix_world = tg[o.name]
        bpy.context.view_layer.update()


def build_roof(B):
    cornice(B)
    tile_roof(B)
    flat_roof(B)
    court_walls(B)
    monitor(B)
    penthouse(B)
    roof_equipment(B)




# ----------------------------------------------------------------------------------------------
# Roof equipment (C7), traced from the 2018 LiDAR height grid (sources/lidar_in2018_height_raster.jpg; the flat
# roof reads 17.5 m there, the hall roof 11.3 and the court roofs 3.3-3.6, exactly the model levels) and the Esri
# aerial (sources/aerial_esri_z20_plain.jpg; it leans ~0.29 m north per metre of height, so roof items are read
# from the LiDAR and only counted on the aerial). Research README:222 lists the same items: NE penthouse,
# two overruns beside the south end of the WTHR 200 well, silver exhaust clusters over the north and south ranges.
# The fictional first-pass air-handler boxes are deleted (p7 DELETE_PREFIXES) in favour of these.
# ----------------------------------------------------------------------------------------------

MATDEF['roof_dark'] = lambda n: mat_plain(n, (0.26, 0.25, 0.21), 0.9, noise=0.14)    # aerial flat roof (143,140,126)
MATDEF['roof_dark_h'] = lambda n: mat_plain(n, (0.14, 0.145, 0.155), 0.88, noise=0.10)  # south hall roof membrane
MATDEF['roof_white'] = lambda n: mat_plain(n, (0.72, 0.70, 0.66), 0.8, noise=0.06)   # aerial hall roof (234,228,220)
MATDEF['duct_silver'] = lambda n: mat_plain(n, (0.76, 0.78, 0.79), 0.28, 0.80)       # bright galvanized rooftop ducts

# overruns: x0, y0, x1, y1, top (LiDAR blobs x -14.9..-9.4 / 8.6..14.1, y -17.9..-10.4; medians 20.42 / 22.15),
# trimmed to clear the court walls of the model (W court east wall -13.55, well walls -9.95 / 9.95)
OVERRUNS = ((-13.45, -17.3, -10.05, -10.5, 20.4), (10.05, -17.2, 14.0, -10.3, 22.0))
# high-plume lab exhaust fan clusters: name, fan x centres, fan y centres, top (LiDAR red cells 22.0-22.5;
# the aerial shows round fan discs: 2x2 N1, 2x3 N2, N3, S1 and a 2x2 group W1 on the west duct)
FANS = (('N1', (-16.5, -14.3), (14.6, 16.8), 22.2), ('N2', (-10.3, -8.9, -7.5), (14.4, 16.4), 22.3),
        ('N3', (-4.0, -2.8, -1.6), (8.9, 10.6), 22.2), ('W1', (-30.7, -28.6), (6.7, 8.8), 22.0),
        ('S1', (-3.9, -2.5, -1.1), (-22.3, -20.4), 22.1))
# r03 slimmed & branched rooftop exhaust ducts: kept low (top 18.12..18.42 m, tucked below/at the 18.05 m
# hipped tile ridge from ground/elevation views so they NEVER loom as a solid grey parapet wall above the roof;
# width 0.65..0.85 m, depth 0.50..0.68 m) matching aerial_esri_z20_plain and maps_far_front_georgeon_2017.
DUCTS = (
    # west trunk & branches
    (-30.1, -19.6, -29.35, 6.2, 18.35, 0.62), (-30.1, 9.3, -29.35, 19.7, 18.35, 0.62),
    # south collector runs (split & low so only S1 exhaust stacks project cleanly above the ridge)
    (-29.9, -20.35, -4.4, -19.60, 18.22, 0.55), (-0.6, -20.35, 29.8, -19.65, 18.20, 0.54),
    # east branches feeding S1 & east stacks
    (30.4, -19.65, 31.1, 2.2, 18.22, 0.55), (12.8, 1.4, 30.4, 2.05, 18.12, 0.48),
    # north collector manifolds & branched feeders into N1 / N2 / N3
    (-23.2, 20.7, 8.8, 21.45, 18.32, 0.58), (-29.35, 14.5, -17.0, 15.2, 18.35, 0.60),
    (-23.8, 10.0, -4.5, 10.75, 18.28, 0.56), (-24.0, 7.2, -10.2, 7.90, 18.24, 0.54),
    (-1.8, 11.0, -1.05, 20.7, 18.30, 0.56), (-29.35, 0.9, -13.0, 1.55, 18.18, 0.50),
    (-13.3, -7.8, -12.6, 0.9, 18.16, 0.48),
    # smaller feeder spurs matching the dense branched white duct pattern in aerial_esri_z20_plain
    (-28.8, 17.5, -20.5, 18.05, 18.15, 0.45), (-22.0, 18.05, -21.45, 20.7, 18.15, 0.45),
    (8.8, 20.8, 26.5, 21.35, 18.20, 0.48), (26.0, 17.2, 26.55, 21.35, 18.20, 0.48),
    (-26.5, -19.6, -26.0, -17.4, 18.14, 0.44), (-17.8, -19.6, -17.3, -17.4, 18.14, 0.44),
    (18.5, -19.65, 19.0, -17.4, 18.14, 0.44), (25.5, -19.65, 26.0, -17.4, 18.14, 0.44),
)
# NW roof intake manifold (slimmed from a giant 4.8x4.8 solid cube to compact duct manifold curb)
NW_MANIFOLD = (-31.0, 20.0, -28.0, 23.0, 18.55)
# small vent stacks (LiDAR single blobs 19.9-20.6 on the east half): x, y, top
VENTS = ((16.1, 19.4, 20.5), (20.1, 21.9, 20.2), (24.6, 24.1, 20.5), (25.4, 5.6, 20.0), (25.9, -21.4, 20.1),
         (7.1, -23.4, 20.6), (31.2, -1.4, 20.2), (31.2, -7.1, 20.3), (31.2, -17.4, 19.9), (-11.9, -11.0, 22.1))


def duct_run(acc, x0, y0, x1, y1, top, depth):
    zb = max(Z_FLAT + 0.14, top - depth)
    acc.box(x0, y0, zb, x1, y1, top, 'duct_silver')
    along_x = (x1 - x0) >= (y1 - y0)
    a0, a1 = (x0, x1) if along_x else (y0, y1)
    n = max(1, int((a1 - a0) / 2.2))
    for k in range(1, n):                                  # flanged joints
        u = a0 + (a1 - a0) * k / n
        if along_x:
            acc.box(u - 0.022, y0 - 0.025, zb - 0.022, u + 0.022, y1 + 0.025, top + 0.022, 'galv')
        else:
            acc.box(x0 - 0.025, u - 0.022, zb - 0.022, x1 + 0.025, u + 0.022, top + 0.022, 'galv')
    m = max(1, int((a1 - a0) / 3.2))                       # steel stands (sleepers under the low runs)
    for k in range(m + 1):
        u = a0 + 0.25 + (a1 - a0 - 0.5) * k / m
        if along_x:
            acc.box(u - 0.03, y0 - 0.06, Z_FLAT, u + 0.03, y1 + 0.06, zb, 'steel')
        else:
            acc.box(x0 - 0.06, u - 0.03, Z_FLAT, x1 + 0.06, u + 0.03, zb, 'steel')


def exhaust_fan(acc, cx, cy, zb, top):
    acc.cyl(cx, cy, zb, zb + 1.1, 0.46, 'duct_silver', 16)                 # fan and motor housing
    acc.cyl(cx, cy, zb + 1.1, zb + 1.55, 0.46, 'duct_silver', 16, r1=0.32) # transition
    acc.cyl(cx, cy, zb + 1.55, top - 0.45, 0.32, 'duct_silver', 16, r1=0.28)  # discharge nozzle
    acc.cyl(cx, cy, top - 0.45, top, 0.48, 'duct_silver', 16, cap=False, r1=0.52)  # open wind band
    acc.cyl(cx, cy, top - 0.30, top - 0.29, 0.46, 'door_dark', 16)         # dark throat seen from above


def roof_equipment(B):
    acc = B('WTHR2_Roof_Equipment')
    for (x0, y0, x1, y1, top) in OVERRUNS:
        ov = B('WTHR2_Penthouse')
        ov.box(x0, y0, Z_FLAT, x1, y1, top - 0.25, 'brick_court')
        flat_box(ov, x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1, top - 0.25, top, 'membrane', None, 'lime')
        fn = Face('y', y1, 1, 'OV_N')
        cx = 0.5 * (x0 + x1)
        fn.box(ov, cx - 0.5, cx + 0.5, 0.0, 0.05, Z_FLAT, Z_FLAT + 2.15, 'door_dark')
        fn.box(ov, cx - 0.6, cx + 0.6, 0.0, 0.07, Z_FLAT + 2.15, Z_FLAT + 2.25, 'frame')
    nf = 0
    for (nm, xs, ys, top) in FANS:
        px0, px1 = min(xs) - 0.8, max(xs) + 0.8
        py0, py1 = min(ys) - 0.8, max(ys) + 0.8
        zb = Z_FLAT + 1.15
        acc.box(px0, py0, Z_FLAT, px1, py1, Z_FLAT + 0.18, 'concrete')                 # curb
        acc.box(px0 + 0.05, py0 + 0.05, Z_FLAT + 0.18, px1 - 0.05, py1 - 0.05, zb, 'duct_silver')  # plenum
        for x in xs:
            for y in ys:
                exhaust_fan(acc, x, y, zb, top)
                nf += 1
    for d in DUCTS:
        duct_run(acc, *d)
    x0, y0, x1, y1, top = NW_MANIFOLD
    acc.box(x0, y0, Z_FLAT, x1, y1, Z_FLAT + 0.15, 'concrete')
    acc.box(x0 + 0.1, y0 + 0.1, Z_FLAT + 0.15, x1 - 0.1, y1 - 0.1, top, 'duct_silver')
    for (x, y, top) in VENTS:
        zb = Z_FLAT
        for d in DUCTS:
            if d[0] <= x <= d[2] and d[1] <= y <= d[3]:
                zb = d[4]
        for o in OVERRUNS:                                  # the tall stack stands on the west overrun
            if o[0] <= x <= o[2] and o[1] <= y <= o[3]:
                zb = o[4]
        r = 0.45 if top > 21.5 else 0.16
        acc.cyl(x, y, zb, top - 0.25, r, 'galv', 12)
        acc.cyl(x, y, top - 0.25, top, r + 0.16, 'galv', 12, r1=0.06)          # rain cap
    log('roof equipment: overruns %d | exhaust fans %d in %d clusters | duct runs %d | vents %d'
        % (len(OVERRUNS), nf, len(FANS), len(DUCTS), len(VENTS)))




# ----------------------------------------------------------------------------------------------
# Interior shell: slabs, corridors, partitions, doors, stairs, elevator, attic storey, lights, labs
# Layout follows interior_layout.md (ESTIMATE where no public plan exists; labelled there).
# Partitions meet the exterior walls only at piers (window schedules in p3b / p4).
# ----------------------------------------------------------------------------------------------

PT = 0.15
DOOR_W, DOOR_H = 1.0, 2.15
HALL = (-9.5, -17.0, 9.5, 5.3)
HALL_X = (-9.95, -17.45, 9.95, 5.75)
LOBBY = (-4.95, -30.585, 4.95, -23.6)
DOCK = (10.45, 24.4, 16.25, 28.02)        # drive-under loading bay (east end of the north recess)
ELEV = (10.025, -17.45, 12.5, -15.05)
CORRIDORS_BY_FLOOR = {
    # Per-floor CAD corridors read directly from wthr_floorplan_1..5.jpg (r03):
    # F1: south/west/east/middle ring + east breezeway vestibule + short N/NE stubs; NO north corridor
    #     (Store Room 127 and Shop 141A span full north depth y 8.7..28.02).
    1: [(-29.5, -20.0, 29.6, -17.45), (-29.5, -17.45, -26.95, 8.7), (26.45, -17.45, 29.6, 8.7),
        (-26.95, 5.75, 29.6, 8.7), (29.6, 5.75, 38.023, 9.15), (-26.95, 8.7, -24.8, 19.6),
        (17.9, 8.7, 20.6, 17.7)],
    # F2: south/west/middle ring + north corridor ONLY west of x 17.9 (NE block is Biology/Tasker 216/217)
    #     + east corridor ONLY south of y 8.7; middle corridor 2H02 runs east to the Brown connector.
    2: [(-29.5, -20.0, 29.6, -17.45), (-29.5, -17.45, -26.95, 19.6), (26.45, -17.45, 29.6, 8.7),
        (-26.95, 17.7, 17.9, 19.6), (-26.95, 5.75, 38.023, 8.7)],
    # F3: NO north perimeter corridor and NO east corridor north of middle corridor 3H02 (occupied by
    #     large Biology/research suites 316, 317, 327, 333, 345, 357-359); short stubs 3H05 & 3H04.
    3: [(-29.5, -20.0, 29.6, -17.45), (-29.5, -17.45, -26.95, 19.6), (26.45, -17.45, 29.6, 8.7),
        (-26.95, 5.75, 38.023, 8.7), (-2.4, 8.7, 0.2, 18.0)],
    # F4: NO north perimeter corridor and NO east corridor north of middle corridor 499C (occupied by
    #     large suites 415/417, 419/423, 427, 430, 440, 450); short west stub 499H.
    4: [(-29.5, -20.0, 29.6, -17.45), (-29.5, -17.45, -26.95, 18.0), (26.45, -17.45, 29.6, 8.7),
        (-26.95, 5.75, 38.023, 8.7)],
    # F5: Open column-grid attic mechanical/storage floor; ONLY short TA-office south corridor 599A!
    5: [(-10.5, -21.8, 4.2, -19.8)],
}
CORRIDORS = CORRIDORS_BY_FLOOR[2]
# name, hole box, run axis, floor-landing side (-1 = low end), mid-landing depth
STAIRS = [('S1', (-5.0, 10.5, -2.4, 16.3), 'y', 1, 1.3),
          ('S2', (-13.55, -15.95, -9.95, -11.5), 'y', -1, 1.3),
          # 1S05 stair (wthr_floorplan_1.jpg: grade door in the west wall at y 7.64, the k=6 window column of
          # p3b W_BRICK); west mid-landings kept 0.6 m back from the window glass like S8 (r02)
          ('S3', (-37.4, 5.83, -33.0, 8.53), 'x', 1, 1.3),
          # (r02) the r01 east-range stair S5 (x 33..38, y 10..12.7) is removed: wthr_floorplan_1..4.jpg show no
          # stair there (F1 116 suite, F2 216 suite, F3 316/314, F4 415-419), and interior_layout.md:83-86 lists none
          ('S6', (7.35, 21.0, 10.35, 25.6), 'y', -1, 1.3),
          ('S7', (32.6, -20.075, 36.4, -17.825), 'x', -1, 1.0),    # SE stair: 2006 plan hatch east of the corridor end
          # SW stair 1S06-3S06 (interior_layout.md:85: x -38.3..-33.0, y -20.0..-17.5, floor landings at the east end,
          # west mid-landings kept >= 0.6 m back from the west-wall glass); it replaces the SWL lab rooms (r02)
          ('S8', (-37.4, -20.075, -33.0, -17.135), 'x', 1, 1.0)]
S8_HOLE = (-38.05, -20.075, -33.0, -17.135)    # S8 well opens to the west wall; its mid-landings stop 0.6 m short
HOLE_OVR = {'S8': S8_HOLE, 'S3': (-38.05, 5.83, -33.0, 8.53)}    # slab holes that run to the west-wall glass
S_CUTS = [-38.007, -23.895, -17.555, -13.837, -4.95, 4.95, 13.837, 21.565, 27.905, 38.023]
W_CUTS = [-17.06, -7.76, 3.48, 5.83, 8.53, 11.74, 20.1]     # all on brick piers of the r02 west rhythm
E_CUTS = [-17.75, -11.41, -5.08, 0.665, 10.0, 17.7]     # on piers of the r02 east rhythm (p3b E_*)
# 1st floor (r02 C6): the Brown-link breezeway wall has Row D windows at y 4.84/10.52/13.72/16.86/19.40 and the
# 1H02 double door at 7.49 (p3b E_BREEZE_WIN / E_1H02); 116B/D/F offices between them (wthr_floorplan_1.jpg)
E_CUTS_F1 = [-17.75, -11.41, -5.08, 0.665, 12.2, 15.3, 17.7]
N_CUTS = [-24.78, -17.914, -10.65, -4.65, 1.35, 7.35, 10.35, 13.35, 17.997, 24.9]
I_CUTS = [-26.95, -20.2, -13.55, -5.0, -2.4, 2.2, 6.8, 13.4, 20.0, 26.45]
TOP_STAIRS = ('S1', 'S2', 'S3', 'S6')  # CAD wthr_floorplan_5.jpg: S1, S2(599S), S3(599J), S6 reach F5; SW/SE stop at F4
KNEE, KNEE_FLAT = 2.72, 4.544          # attic knee wall and start of the flat ceiling (from the wall line)


def s_cuts(n):
    """South-range cross-partition lines of floor n. 2nd floor (r02): 277 Brown Archive | 273 labs at x -26.6
    and 281 | 277 at x -21.1 (wthr_floorplan_2.jpg room labels; RR11d grid wthr_281_and_mellon_library_grid.jpg
    reads the 277 | 281 wall at x -21.07). Both sit on piers (SW-3|SW-4, SW-5|SW-6 of p3b S_W_COLS); the
    research text's x -22.2 would cut the SW-5 window column (deviations.md A6)."""
    if n == 3:      # Mellon Library (p6b4): 301D x -20.2..-4.95 (on the SW-6|SW-7 pier), 301 x -4.95..13.837
        return sorted([x for x in S_CUTS if x not in (-17.555, -13.837, 4.95)] + [-20.2])
    if n != 2:
        return S_CUTS
    m = ((-23.895, -26.6), (-17.555, -21.1))
    return [next((v for (k, v) in m if abs(x - k) < 1e-6), x) for x in S_CUTS]


def wall_line_y_south(x):
    return -31.035 if abs(x) < 14.28 else -28.26


def wall_line_y_north(x):
    return 28.47 if -17.464 < x < 17.547 else 30.865


def D(u, w=DOOR_W):
    return (u - w / 2.0, u + w / 2.0, 0.0, DOOR_H, 'door')


def G(u0, u1, za=0.9, zb=2.4):
    return (u0, u1, za, zb, 'glass')


def thin_wall(acc, axis, c, a, b, z0, z1, zf, entries=(), mat='partition', t=PT, leaf=None, glass=None,
              caps=(True, True), top=False):
    """Partition centred on the line axis=c, from a to b; entries are door/glass/elevator openings."""
    if b - a < 0.04:
        return
    face = Face(axis, c + t / 2.0, 1)
    ops = []
    for (u0, u1, za, zb, kind) in entries:
        ops.append((u0, u1, zf + za - (0.01 if za <= 0.0 else 0.0), zf + zb, mat))
    wall(acc, face, a, b, z0, z1, t, ops, lambda u, z: mat, mat, top=top, bottom=False, caps=caps)
    for (u0, u1, za, zb, kind) in entries:
        if kind == 'door' and leaf is not None:
            face.box(leaf, u0 + 0.02, u1 - 0.02, -t / 2 - 0.022, -t / 2 + 0.022, zf + 0.005, zf + zb - 0.01,
                     'wood_door')
            hu = u1 - 0.12
            face.box(leaf, hu - 0.012, hu + 0.012, -t / 2 + 0.022, -t / 2 + 0.07, zf + 0.98, zf + 1.1, 'steel')
            face.box(leaf, hu - 0.012, hu + 0.012, -t / 2 - 0.07, -t / 2 - 0.022, zf + 0.98, zf + 1.1, 'steel')
        elif kind == 'glass' and glass is not None:
            face.quad(glass, u0, u1, zf + za, zf + zb, -t / 2, 'glass')
            face.box(leaf, u0, u1, -t, 0.0, zf + za - 0.03, zf + za, 'frame')


def attic_partition(acc, axis, c, u_corr, u_wall, z0, sgn):
    """5th-floor cross partition under the roof slope; sgn = +1 when u grows from the wall line inward."""
    uk, uf = u_wall + sgn * KNEE, u_wall + sgn * KNEE_FLAT
    pts = [(u_corr, z0), (uk, z0), (uk, 16.2), (uf, Z_FLAT_U), (u_corr, Z_FLAT_U)]
    if sgn < 0:
        pts = pts[::-1]
    Face(axis, c, 1).prism(acc, pts, -PT / 2, PT / 2, 'partition')


def corridor_lines(n):
    """(axis, c, a, b, entries) for the corridor walls of floor n, matched to CAD plans wthr_floorplan_1..5.jpg."""
    L = []
    # ---- Floor 5: Open column-grid attic (wthr_floorplan_5.jpg) ----
    if n == 5:
        # TA offices 501-505 south of WTHR 200 well (x -9.5..3.8, y -19.8..-17.45) + corridor 599A (-21.8..-19.8)
        L.append(('y', -19.8, -9.95, 3.8, [D(-8.17), D(-5.51), D(-2.85), D(-0.19), D(2.47)]))
        L.append(('y', -21.8, -10.5, 4.2, [D(-1.5)]))
        L.append(('x', -9.95, -21.8, -17.45, [D(-20.8)]))
        L.append(('x', 3.8, -21.8, -17.45, [D(-20.8)]))
        # Library storage 506 south of East court (x 14.0..26.5, y -19.6..-15.45)
        L.append(('y', -19.6, 12.5, 26.5, [D(19.5)]))
        L.append(('x', 14.0, -19.6, -15.45, [D(-17.5)]))
        L.append(('x', 26.5, -19.6, -15.45, [D(-17.5)]))
        # Swihart/Safety 560 & Wolinsky 562 north of West court (x -26.5..-9.95, y -2.85..5.75)
        L.append(('x', -26.5, -2.85, 5.75, [D(1.5)]))
        L.append(('y', 5.75, -26.5, -9.95, [D(-18.0), D(-11.8)]))
        L.append(('x', -13.625, -2.85, 5.75, [D(3.0)]))
        L.append(('y', 1.4, -13.625, -9.95, [D(-11.8)]))
        # North attic storage rooms 537 (-17.5..-11.2) & 535 (-11.2..-4.8) along y 21.5..25.7
        L.append(('y', 21.5, -17.5, 4.0, [D(-14.3), D(-8.0)]))
        L.append(('x', -17.5, 21.5, 25.7, []))
        L.append(('x', -11.2, 21.5, 25.7, []))
        L.append(('x', -4.8, 21.5, 25.7, []))
        # Room 527 partial L-partition (x 4.0..12.8, y 16.5..25.7)
        L.append(('x', 4.0, 16.5, 21.5, []))
        # West room 565 (x -35.68..-31.5, y -2.5..5.75)
        L.append(('x', -31.5, -2.5, 5.75, [D(1.5)]))
        L.append(('y', -2.5, -35.68, -31.5, []))
        L.append(('y', 5.75, -35.68, -31.5, []))
        # East rooms 516 (x 30.2..35.7, y 5.5..9.2) & 513 (x 28.0..31.5, y -10.5..-7.5)
        L.append(('x', 30.2, 5.5, 9.2, [D(7.35)]))
        L.append(('y', 5.5, 30.2, 35.7, []))
        L.append(('y', 9.2, 30.2, 35.7, []))
        L.append(('x', 28.0, -10.5, -7.5, [D(-9.0)]))
        L.append(('x', 31.5, -10.5, -7.5, []))
        L.append(('y', -10.5, 28.0, 31.5, []))
        L.append(('y', -7.5, 28.0, 31.5, []))
        # Core doors (S2, lift, S3/599J)
        L.append(('y', -17.45, -13.55, -9.95, [D(-11.75)]))
        L.append(('y', -17.45, 10.025, 12.5, [(10.76, 11.76, 0.0, 2.15, 'elev')]))
        return L

    dS = [-26.735, -20.725, -15.696, -9.394, 17.70, 24.735, 28.79]
    if n in (1, 2):
        # 2nd floor west doors read on the RR11d grid: 273, 277, 281 and the 281 alcove (r02)
        west = dS if n == 1 else [-28.3, -22.3, -15.45, -12.05]
        L.append(('y', -20.0, -29.575, -4.95, [D(u) for u in west if u < 0]))
        if n == 2:      # Leighty Commons storefront on the corridor
            L.append(('y', -20.0, 4.95, 29.675, [G(5.5, 8.6, 0.1, 2.6), D(9.4, 1.5), G(10.2, 13.3, 0.1, 2.6)] +
                      [D(u) for u in dS if u > 14.0]))
        else:
            L.append(('y', -20.0, 4.95, 29.675, [D(u) for u in [9.394] + dS if u > 0]))
    elif n == 3:
        # Mellon Library floor (p6b4; interior_layout.md:78-79)
        ds = [(-21.6 if abs(u + 20.725) < 1e-6 else u) for u in dS] + [-4.5]
        L.append(('y', -20.0, -29.575, 29.675, sorted([D(u) for u in ds] + [(-0.725, 0.925, 0.0, 2.6, 'open')])))
        L.append(('x', -4.95, -30.585, -22.8, [D(-29.2)]))
        L.append(('y', -22.8, -14.175, 1.075, [D(0.1, 1.5)]))
        for x in (-14.1, -8.2, -0.8, 1.0):
            L.append(('x', x, -22.8, -20.075, []))
    else:
        # Floor 4: 475 SW, 482/401/402 library upper, 405/409/410 SE
        L.append(('y', -20.0, -29.575, 29.675, [D(u) for u in sorted(dS + [-2.0, 2.0, 9.394])]))
    if n == 1:
        L.append(('y', -17.45, -26.95, -13.55, [D(-25.6), D(-14.9)]))
        L.append(('y', -15.525, 12.5, 26.45, [D(13.55), D(15.7), D(25.35)]))
        L.append(('x', -26.95, -17.45, 5.75, [D(-12.75, 1.5), D(-4.1), D(4.65)]))
        L.append(('x', 26.45, -15.525, 5.75, [D(-10.0, 1.5), D(-3.6), D(1.6)]))
        L.append(('x', -13.625, -17.45, -3.0, [D(-3.9)]))
        L.append(('x', -16.25, -3.0, 5.75, [D(2.6)]))
        L.append(('y', -2.475, 14.625, 26.45, [D(15.7)]))
    else:
        L.append(('y', -17.45, 12.5, 26.45, [D(13.5), D(19.5), D(25.4)]))
        L.append(('x', -26.95, -2.85, 5.75, [D(1.45)]))
        L.append(('x', 26.45, -17.45, -15.45, []))
        L.append(('x', 26.45, -2.55, 5.75, [D(1.6)]))
        if n == 2:      # 281 | 277 + 281 north alcove and 285 remnant
            L.append(('x', -21.1, -27.81, -20.075, [D(-22.1)]))
            L.append(('x', -13.3, -22.3, -20.075, []))
            L.append(('x', -8.0, -22.6, -20.075, []))
            L.append(('y', -22.6, -8.075, -5.05, [D(-6.0)]))
    L.append(('y', -17.45, -13.55, -9.95, [D(-11.75)]))
    L.append(('y', -17.45, 10.025, 12.5, [(10.76, 11.76, 0.0, 2.15, 'elev')]))

    # West corridor outer wall (x = -29.5)
    if n == 1:
        L.append(('x', -29.5, -20.075, 8.775, [D(u) for u in (-18.95, -12.41, -2.51, 4.285, 7.18)]))
        # Short NW stub corridor 1H04 (x -26.95..-24.8, y 8.7..19.6)
        L.append(('x', -26.95, 8.7, 19.675, [D(10.5), D(15.2)]))
        L.append(('x', -24.8, 8.7, 19.675, [D(11.0), D(15.8)]))
        L.append(('y', 19.6, -26.95, -24.8, [D(-25.87)]))
    elif n == 2:
        L.append(('x', -29.5, -20.075, 19.675, [D(u) for u in (-18.95, -12.41, -2.51, 4.285, 7.18, 10.135, 15.67)]))
        L.append(('x', -26.95, 8.7, 17.7, [D(13.2)]))
    elif n == 3:
        # West corridor runs to 3H05 stub (y 19.6) serving 352/354/358/355/353
        L.append(('x', -29.5, -20.075, 19.675, [D(u) for u in (-18.95, -12.41, -2.51, 4.285, 7.18, 11.0, 16.5)]))
        L.append(('x', -26.95, 8.7, 19.675, [D(11.2), D(16.2)]))
        L.append(('y', 19.6, -29.575, -26.95, [D(-28.25)]))
        # Short central north stub 3H04 (x -2.4..0.2, y 8.7..18.0) serving 333/327/331
        L.append(('x', 0.2, 8.7, 18.0, [D(11.5), D(15.8)]))
        L.append(('y', 18.0, -2.4, 0.2, [D(-1.1)]))
    else:  # Floor 4
        L.append(('x', -29.5, -20.075, 18.0, [D(u) for u in (-18.95, -12.41, -2.51, 4.285, 7.18, 13.5)]))
        L.append(('x', -26.95, 8.7, 18.0, [D(13.0)]))
        L.append(('y', 18.0, -29.575, -26.95, [D(-28.25)]))

    # East corridor outer wall (x = 29.6): stops at middle corridor y = 8.7 on ALL floors F1-F4!
    if n == 1:
        # 1H02 runs east through the breezeway vestibule (5.75..9.15) to the east door; 116/117 NE north stub
        L.append(('x', 29.6, -20.075, 9.15, sorted([D(u) for u in (-18.95, -11.0, -2.0, 3.0)] +
                                                    [(5.825, 9.075, 0.0, 2.5, 'open')])))
        L.append(('y', 5.75, 29.675, 38.023, [D(31.4)]))
        L.append(('y', 9.15, 29.675, 38.023, [D(31.4)]))
        # Short 1H02 north stub into 116/117 Resource Room (x 17.9..20.6, y 8.7..17.7)
        L.append(('x', 17.9, 8.7, 17.7, [D(12.5)]))
        L.append(('x', 20.6, 8.7, 17.7, [D(12.5), D(16.0)]))
        L.append(('y', 17.7, 17.9, 20.6, [D(19.25)]))
    else:
        # F2-F4: east corridor stops at y = 8.7; middle corridor runs east to Brown link (y 5.75..8.7, x 29.6..38.023)
        L.append(('x', 29.6, -20.075, 5.75, [D(u) for u in (-18.95, -14.58, -8.245, -1.91, 3.0)]))
        L.append(('y', 5.75, 29.6, 38.023, [D(32.5)]))
        L.append(('y', 8.7, 29.6, 38.023, [D(33.5)]))

    # North corridor walls: ONLY Floor 2 has the north corridor (y 17.7..19.6, x -26.95..17.9)
    if n == 2:
        inner2 = (-23.575, -16.875, -9.275, -3.7, -0.1, 4.5, 10.1, 15.5)
        L.append(('y', 17.7, -26.95, 17.9, [D(u) for u in inner2]))
        L.append(('y', 19.6, -29.575, 17.9, [D(u) for u in (-27.2, -21.35, -14.28, -7.65, -1.65, 4.35, 8.85, 11.85,
                                                              15.67)]))
        L.append(('x', 17.9, 8.7, 19.675, [D(18.65)]))         # closes east end of 2H03 at NE block 217

    # Middle corridor south & north walls (y = 5.75 and y = 8.7)
    L.append(('y', 5.75, -26.95, -13.55, [D(-14.9)] if n == 1 else [D(-20.25)]))
    L.append(('y', 5.75, -13.55, -9.95, [D(-11.75)]))
    L.append(('y', 5.75, 9.95, 26.45, [D(12.3), D(20.5)]))
    if n == 1:
        L.append(('y', 8.7, -24.8, 17.9, [D(-20.0), D(-11.0), D(-3.7), D(4.5), D(13.5)]))
        L.append(('y', 8.7, 20.6, 29.6, [D(25.0)]))
    elif n == 2:
        L.append(('y', 8.7, -26.95, 29.6, [D(u) for u in (-23.575, -16.875, -9.275, -3.7, -0.1, 4.5, 10.1, 15.5, 23.2)]))
    elif n == 3:
        L.append(('y', 8.7, -26.95, -2.4, [D(-22.0), D(-13.5), D(-7.2), D(-3.7)]))
        L.append(('y', 8.7, 0.2, 29.6, [D(5.5), D(13.5), D(23.0)]))
    else:  # Floor 4
        L.append(('y', 8.7, -26.95, 29.6, [D(-21.5), D(-12.5), D(-6.5), D(-3.7), D(5.5), D(13.5), D(23.0)]))
    return L


def suite_lines(n):
    """(axis, c, a, b) cross partitions of floor n, matched to CAD plans wthr_floorplan_1..4.jpg."""
    L = []
    for x in s_cuts(n)[1:-1]:
        if n in (1, 2) and abs(abs(x) - 4.95) < 1e-6:
            continue                      # lobby walls are built with the lobby
        if n == 2 and abs(x + 21.1) < 1e-6:
            continue                      # 281 | 277 is built in corridor_lines with its door
        if n == 3 and abs(x + 4.95) < 1e-6:
            continue                      # 301 | 301D is built in corridor_lines with its door
        if n == 2 and abs(x + 13.837) < 1e-6:
            continue                      # room 281 runs west past this line
        if n == 1 and abs(x + 23.895) < 1e-6:
            continue                      # F1: WTHR 175 is one large SW teaching lab (x -32.5..-17.55)
        if n == 4 and abs(x + 23.895) < 1e-6:
            continue                      # F4: WTHR 475 is one large SW lab (x -33..-17.55)
        y0 = -30.585 if abs(x) < 13.8 else -27.81
        L.append(('x', x, y0, -20.075))
    # West range cross partitions per floor
    if n in (1, 4):
        # F1: 165/168 Mass Spec + 144/148/152 NW; F4: 465 large Mei lab (y -17..5.8) + 454/450 NW
        w_cuts_n = [-17.06, -5.0, 5.83, 8.53, 19.6] if n == 1 else [-17.06, 5.83, 8.53, 19.6]
    elif n == 3:
        # F3: NMR 365/367B/369 + 352/354/358 NW
        w_cuts_n = [-17.06, -11.0, -3.5, 5.83, 8.53, 13.5, 19.6]
    else:
        w_cuts_n = W_CUTS
    for y in w_cuts_n:
        if y in (5.83, 8.53):
            continue
        L.append(('y', y, -38.007, -29.575))

    # East range cross partitions (south of middle corridor y = 5.75)
    if n == 1:
        # 111 + large open 114 ITaP (y -14.2..5.75) + NE 116 offices north of y 9.15
        L.append(('y', -14.2, 29.675, 38.023))
        for y in (12.2, 15.3, 19.6, 24.5):
            L.append(('y', y, 29.675, 38.023))
    elif n == 2:
        # 211 + large 214 ITaP (y -13.0..5.75)
        L.append(('y', -13.0, 29.675, 38.023))
        L.append(('y', -3.5, 29.675, 38.023))
    elif n == 3:
        # 311 + 312/313 Biology + 314
        for y in (-14.0, -3.5):
            L.append(('y', y, 29.675, 38.023))
    else:  # Floor 4: 411 + large 413 Wei lab (y -14.0..5.75)
        L.append(('y', -14.0, 29.675, 38.023))

    # North & NE suites per floor (TRUE CAD layouts!)
    if n == 1:
        # Shop 141A (-17.9..-5.0, y 8.7..28.02), Store Room 127 (-2.4..17.9, y 8.7..28.02),
        # NW Mass Spec 152/151/149/148/150, NE 117/116 Resource Room (x 20.6..38.02)
        L.append(('x', -17.914, 8.775, 30.415))
        L.append(('x', -24.8, 19.675, 30.415))
        L.append(('y', 19.6, -24.8, -17.914))
        L.append(('x', 17.9, 17.7, 30.415))
        L.append(('x', 29.6, 9.15, 30.415))                   # 117 | 116 spine
        for y in (15.5, 22.0):
            L.append(('y', y, 20.6, 29.6))                    # 117A/B/C/D
    elif n == 2:
        # North range (west of x 17.9) + inner north band (west of x 17.9) + large NE Biology 217 & Tasker 216
        for x in (-24.78, -17.914, -10.65, -4.65, 1.35, 13.35):
            y1 = 28.02 if -17.95 < x < 18.0 else 30.415
            L.append(('x', x, 19.675, y1))
        for x in (-20.2, -13.55, 2.2, 6.8, 13.4):
            L.append(('x', x, 8.775, 17.625))
        # NE block (x 17.9..38.023, y 8.7..30.415): 217 Biology (17.9..28.5) | 216 Tasker (28.5..38.023)
        L.append(('x', 28.5, 8.775, 30.415))
        L.append(('y', 21.5, 17.9, 28.5))
        L.append(('y', 19.6, 28.5, 38.023))
    elif n == 3:
        # F3 CAD (wthr_floorplan_3.jpg): NO north corridor! Large suites spanning y 8.7..28.02/30.415:
        # NW 358/359 Mao (-38..-24.8, y 19.6..30.4), 357 Mei (-24.8..-17.9, y 19.6..30.4),
        # 345/333 Skrynnikov (-26.95..-5.0, y 8.7..28.02), 327 Tantama (0.2..17.9, y 8.7..28.02),
        # 317 Biology (17.9..28.5, y 8.7..30.415), 316 Biology (28.5..38.023, y 8.7..30.415)
        L.append(('x', -24.8, 19.6, 30.415))
        L.append(('x', -17.914, 8.775, 30.415))
        L.append(('y', 19.6, -26.95, -17.914))
        L.append(('y', 19.0, -17.914, -5.0))                  # 345 | 333A/B/C sub-division
        L.append(('x', -11.0, 19.0, 28.02))                   # 333C | 333B
        L.append(('x', -5.0, 17.625, 28.02))                  # 333B | 331/327 (closes east wall of 333B!)
        L.append(('x', 6.5, 8.775, 28.02))                    # 327 west | 327 east
        L.append(('y', 19.675, 6.5, 10.35))                   # closes south of S6 stair bay in 327
        L.append(('x', 10.35, 8.775, 19.675))                 # divides 327e clear of S6
        L.append(('x', 17.997, 8.775, 30.415))                # 327 | 317 Biology
        L.append(('x', 28.5, 8.775, 30.415))                  # 317 | 316 Biology
        L.append(('y', 14.5, 28.5, 38.023))                   # 316A | 316 main
    else:
        # F4 CAD (wthr_floorplan_4.jpg): NO north corridor! Large suites spanning y 8.7..28.02/30.415:
        # 450 Negishi (NW), 442/440 Chmielewski, 430 Darkroom/Wei, 427 Wei, 419/423 Uyeda, 415/417 Negishi
        L.append(('y', 19.6, -38.007, -17.914))               # 454 | 450
        L.append(('x', -24.8, 19.6, 30.415))                  # 450A | 450D
        L.append(('x', -17.914, 8.775, 30.415))               # 442/450 | 440
        L.append(('y', 19.6, -17.914, 6.5))                   # 440/428 | 440B/430C
        L.append(('x', -9.0, 8.775, 28.02))                   # 440 | 430
        L.append(('x', 0.5, 8.775, 28.02))                    # 430 | 428
        L.append(('x', 10.5, 8.775, 28.02))                   # 428/430 | 427 Wei
        L.append(('x', 17.997, 8.775, 30.415))                # 427 | 419/423 Uyeda
        L.append(('x', 28.5, 8.775, 30.415))                  # 419/423 | 415/417 Negishi
        L.append(('y', 20.5, 17.997, 38.023))                 # 419/417 | 423/415

    # Central strip (between light courts and WTHR 200)
    if n == 1:
        L.append(('y', -3.0, -26.95, -9.95))           # 172 | 160 and 162; 162B | 162
        L.append(('x', 14.625, -15.525, -2.475))       # 104 | shafts 199 and the 121 south leg
        L.append(('y', -8.4, 9.95, 14.625))            # 121 south leg | shafts 199
        L.append(('x', 19.4, -2.475, 5.75))            # 121 Demo Prep | 120 Outreach
    else:
        L.append(('x', -13.625, -2.85, 5.75))
        L.append(('x', 14.625, -2.55, 5.75))
    return L


def attic_lines():
    """5th floor CAD rooms (wthr_floorplan_5.jpg): open attic; only TA offices 501-505 cross-walls."""
    return []


def core_lines(n=1):
    """Stair and lift shaft walls (axis, c, a, b) of floor n (S6 on the 5th floor is built separately)."""
    L = [('x', -5.0, 8.775, 17.625), ('x', -2.4, 8.775, 17.625), ('y', 10.425, -5.0, -2.4),         # S1
         ('y', -11.5, -13.55, -9.95),                                                             # S2
         ('x', 10.025, -17.45, -15.05), ('x', 12.5, -17.45, -15.05), ('y', -15.05, 10.025, 12.5)]  # lift
    if n < 5:
        L += [('y', 5.83, -38.007, -29.575), ('y', 8.53, -38.007, -29.575),                       # S3
              ('x', 7.35, 19.675, 28.02), ('x', 10.35, 19.675, 28.02), ('y', 25.6, 7.35, 10.35),  # S6
              ('y', -20.175, 29.675, 38.023), ('y', -17.75, 29.675, 38.023),                       # S7 full enclosure
              ('y', -20.175, -38.007, -29.575)]                                                    # S8
        if n > 1:
            L.append(('x', 36.5, -20.275, -17.825))
    else:
        # F5: S3 (599J) reaches F5 inside knee wall (-35.68..-31.5, y 5.83..8.53) -> clipped below roof slope
        L += [('y', 5.83, -33.8, -31.5), ('y', 8.53, -33.8, -31.5)]
    return L


def slab_holes(n):
    if n == 1:
        return [HALL_X, DOCK]
    H = [(c[1] - TW, c[2] - TW, c[3] + TW, c[4] + TW) for c in COURTS]
    for s in STAIRS:
        if n == 5 and s[0] not in TOP_STAIRS:
            continue
        if n == 2 and s[0] == 'S7':
            H.append((31.4, -20.075, 36.6, -17.825))          # F1 straight flight 1S02 from grade landing
        else:
            H.append(HOLE_OVR.get(s[0], s[1]))
    H.append(ELEV)
    if n == 2:
        H.append(LOBBY)
    return H


def floor_mat_for(n):
    corrs = CORRIDORS_BY_FLOOR[n]
    def _fn(x, y):
        for r in corrs:
            if in_rect(x, y, r):
                return 'terrazzo'
        if n in (1, 2) and in_rect(x, y, (-4.95, -30.6, 4.95, -20.0)):
            return 'terrazzo'
        if n == 1 and in_rect(x, y, (36.4, -20.1, 38.05, -17.8)):
            return 'terrazzo'                                  # 1S02 at-grade east entrance landing
        return 'concrete' if n == 5 else 'vinyl'
    return _fn


def hole_edge(acc, rect, side, z0, z1, mat='plaster'):
    """Vertical edge face of a slab hole, facing into the hole (side: 'S','N','W','E' edge of the rect)."""
    x0, y0, x1, y1 = rect
    if side == 'S':
        acc.poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], mat, (0, 1, 0))
    elif side == 'N':
        acc.poly([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], mat, (0, -1, 0))
    elif side == 'W':
        acc.poly([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], mat, (1, 0, 0))
    else:
        acc.poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], mat, (-1, 0, 0))


def build_slabs(B):
    for n in range(1, 6):
        corrs = CORRIDORS_BY_FLOOR[n]
        ex = [r[0] for r in corrs] + [r[2] for r in corrs] + [-4.95, 4.95, 36.4]
        ey = [r[1] for r in corrs] + [r[3] for r in corrs] + [-20.1, -17.8]
        acc = B('WTHR_InteriorFloor_%d' % n)
        z0, z1 = (ZB, FFL[1]) if n == 1 else (CEIL[n - 1], FFL[n])
        slab_cells(acc, INNER, slab_holes(n), z0, z1, None, 'ceiling' if n > 1 else None, None, ex, ey,
                   top_fn=floor_mat_for(n), sides=False)
        if n == 1:
            continue
        for (nm, box, run, land, LD) in STAIRS:
            if n == 5 and nm not in TOP_STAIRS:
                continue
            side = {('y', 1): 'N', ('y', -1): 'S', ('x', 1): 'E', ('x', -1): 'W'}[(run, land)]
            hole_edge(acc, box, side, z0, z1)
        if n == 2:
            hole_edge(acc, LOBBY, 'N', z0, z1)


def stair_flight_set(acc, rail, box, run, land, LD, z0, z1):
    x0, y0, x1, y1 = box
    h = z1 - z0
    nr = max(6, int(math.ceil(h / 2.0 / 0.18)))
    rise = h / 2.0 / nr
    a0, a1, w0, w1 = (y0, y1, x0, x1) if run == 'y' else (x0, x1, y0, y1)
    s_f, s_far, sg = (a0, a1, 1) if land < 0 else (a1, a0, -1)
    tread = (abs(s_far - s_f) - LD) / (nr - 1)
    wm = (w0 + w1) / 2.0

    def sbox(sa, sb, wa, wb, za, zb, mat='stair_tread'):
        if run == 'y':
            acc.box(min(wa, wb), min(sa, sb), za, max(wa, wb), max(sa, sb), zb, mat)
        else:
            acc.box(min(sa, sb), min(wa, wb), za, max(sa, sb), max(wa, wb), zb, mat)

    def P(s, w, z):
        return (w, s, z) if run == 'y' else (s, w, z)

    zm = z0 + h / 2.0
    s_land = s_far - sg * LD
    for k in range(nr - 1):
        sa, sb = s_f + sg * k * tread, s_f + sg * (k + 1) * tread
        zt = z0 + (k + 1) * rise
        sbox(sa, sb, w0, wm - 0.03, max(zt - rise - 0.18, ZB), zt)
        sa2, sb2 = s_land - sg * k * tread, s_land - sg * (k + 1) * tread
        zt2 = zm + (k + 1) * rise
        sbox(sa2, sb2, wm + 0.03, w1, zt2 - rise - 0.18, zt2)
    sbox(s_land, s_far, w0, w1, zm - 0.25, zm)
    # handrails on both sides of the well and balusters
    for (wa, za, zb, sa, sb) in ((wm - 0.06, z0, zm, s_f, s_land), (wm + 0.06, zm, z1, s_land, s_f)):
        rail.beam(P(sa, wa, za + 0.95), P(sb, wa, zb + 0.95), 0.05, 0.05, 'steel')
        cnt = max(2, int(abs(sb - sa) / 0.9))
        for i in range(cnt + 1):
            s = sa + (sb - sa) * i / cnt
            z = za + (zb - za) * i / cnt
            q = P(s, wa, 0)
            rail.box(q[0] - 0.015, q[1] - 0.015, z, q[0] + 0.015, q[1] + 0.015, z + 0.95, 'steel')


def well_guard(rail, box, run, land, LD, zf):
    """Top landing of a stair that does not continue up: glass guard along the well and across the
    open half over the flight below, with a steel cap."""
    x0, y0, x1, y1 = box
    a0, a1, w0, w1 = (y0, y1, x0, x1) if run == 'y' else (x0, x1, y0, y1)
    s_f, s_far, sg = (a0, a1, 1) if land < 0 else (a1, a0, -1)
    wm = (w0 + w1) / 2.0
    s_land = s_far - sg * LD

    def gbox(sa, sb, wa, wb, za, zb, mat):
        if run == 'y':
            rail.box(min(wa, wb), min(sa, sb), za, max(wa, wb), max(sa, sb), zb, mat)
        else:
            rail.box(min(sa, sb), min(wa, wb), za, max(sa, sb), max(wa, wb), zb, mat)
    for (sa, sb, wa, wb) in ((s_f, s_land, wm - 0.03, wm + 0.03),
                             (s_f + sg * 0.02, s_f + sg * 0.08, w0 + 0.02, wm - 0.03)):
        gbox(sa, sb, wa, wb, zf, zf + 0.98, 'glass')
        gbox(sa, sb, wa - 0.01, wb + 0.01, zf + 0.98, zf + 1.03, 'steel')


def build_stairs_and_cores(B):
    for n in range(1, 6):
        tr = B('WTHR_StairTread_F%d' % n)
        rail = B('WTHR2_Stair_Rails')
        if n < 5:
            for (nm, box, run, land, LD) in STAIRS:
                if n == 4 and nm not in TOP_STAIRS:
                    well_guard(rail, box, run, land, LD, FFL[4])
                    continue
                if n == 1 and nm == 'S7':
                    # 1S02 dedicated at-grade east entrance landing (x 36.6..38.023, FFL[1] = -0.60) + straight
                    # CAD flight rising WEST from x = 36.6 to Floor 2 landing x = 31.4 (wthr_floorplan_1.jpg)
                    nr = 18
                    rise = (FFL[2] - FFL[1]) / nr
                    tr_w = (36.6 - 31.4) / nr
                    for k in range(nr):
                        xa = 36.6 - (k + 1) * tr_w
                        xb = 36.6 - k * tr_w
                        zt = FFL[1] + (k + 1) * rise
                        tr.box(xa, -20.02, max(zt - rise - 0.20, ZB), xb, -17.88, zt, 'stair_tread')
                    for yr in (-19.95, -17.95):
                        rail.beam((36.6, yr, FFL[1] + 0.92), (31.4, yr, FFL[2] + 0.92), 0.045, 0.045, 'steel')
                        for t in (0.0, 0.33, 0.66, 1.0):
                            xr = 36.6 - 5.2 * t
                            zr = FFL[1] + (FFL[2] - FFL[1]) * t
                            rail.box(xr - 0.015, yr - 0.015, zr, xr + 0.015, yr + 0.015, zr + 0.92, 'steel')
                    continue
                stair_flight_set(tr, rail, box, run, land, LD, FFL[n], FFL[n + 1])
                if nm in HOLE_OVR:  # S3/S8: glass guard on the free west edge of the mid-landing, 0.6 m off the glass
                    zm = (FFL[n] + FFL[n + 1]) / 2.0
                    rail.box(box[0] - 0.02, box[1], zm, box[0], box[3], zm + 0.98, 'glass')
                    rail.box(box[0] - 0.03, box[1], zm + 0.98, box[0] + 0.01, box[3], zm + 1.03, 'steel')
        else:
            # roof-access stair to the penthouse (straight flight, 5th floor to the roof slab)
            nr = 16
            rise = (Z_FLAT_U - FFL[5]) / nr
            for k in range(nr):
                y = 12.3 + k * 0.21
                tr.box(15.0, y, FFL[5] + k * rise, 16.2, y + 0.21, FFL[5] + (k + 1) * rise, 'stair_tread')
            rail.beam((14.95, 12.3, FFL[5] + 0.95), (14.95, 15.66, Z_FLAT_U), 0.05, 0.05, 'steel')
            for (nm, box, run, land, LD) in STAIRS:
                if nm in TOP_STAIRS:
                    well_guard(rail, box, run, land, LD, FFL[5])
        cw = B('WTHR_StairCoreWall_F%d' % n)
        z0 = ZB if n == 1 else FFL[n] - 0.35
        for (axis, c, a, b) in core_lines(n):
            thin_wall(cw, axis, c, a, b, z0, CEIL[n], FFL[n], mat='plaster', t=0.2)
        if n == 5:
            # S6 stands under the north roof slope: its walls follow the attic ceiling profile
            prof = [(19.675, z0), (25.7, z0), (25.7, 16.226), (23.926, Z_FLAT_U), (19.675, Z_FLAT_U)]
            for xc in (7.35, 10.35):
                Face('x', xc, 1).prism(cw, prof, -0.1, 0.1, 'plaster')
            Face('x', 7.45, 1).prism(cw, [(25.5, z0), (25.7, z0), (25.7, 16.226), (25.5, 16.33)], 0.0, 2.8,
                                     'plaster')
        ed = B('WTHR_ElevatorDoor_F%d' % n)
        f = Face('y', -17.45, -1)
        f.box(ed, 10.78, 11.26, 0.04, 0.07, FFL[n], FFL[n] + 2.12, 'steel')
        f.box(ed, 11.26, 11.74, 0.04, 0.07, FFL[n], FFL[n] + 2.12, 'steel')
        f.box(ed, 10.68, 11.84, 0.075, 0.1, FFL[n] + 2.12, FFL[n] + 2.22, 'frame')
        f.box(ed, 10.68, 10.76, 0.075, 0.1, FFL[n], FFL[n] + 2.12, 'frame')
        f.box(ed, 11.76, 11.84, 0.075, 0.1, FFL[n], FFL[n] + 2.12, 'frame')
        f.box(ed, 11.95, 12.05, 0.075, 0.09, FFL[n] + 1.0, FFL[n] + 1.25, 'steel')        # call button plate


def build_partitions(B):
    glass = B('WTHR2_Interior_Glass')
    for n in range(1, 6):
        cp = B('WTHR_CorridorPartition_F%d' % n)
        sp = B('WTHR_LabSuitePartition_F%d' % n)
        z0, z1 = FFL[n] - 0.02, CEIL[n]
        for (axis, c, a, b, entries) in corridor_lines(n):
            ents = [e for e in entries if a + 0.1 < e[0] and e[1] < b - 0.1]
            # On Floor 5, clip walls that enter the sloped-roof perimeter band (outside KNEE_FLAT) to z = 16.15
            # so no partition edge ever pokes through the sloped terracotta tile roof!
            wz1 = z1
            if n == 5:
                mx = (a + b) / 2.0 if axis == 'y' else c
                my = c if axis == 'y' else (a + b) / 2.0
                if not (under_flat(mx, my) and (under_flat(a, c) if axis == 'y' else under_flat(c, a))
                        and (under_flat(b, c) if axis == 'y' else under_flat(c, b))):
                    wz1 = 16.15
            thin_wall(cp, axis, c, a, b, z0, wz1, FFL[n], ents, leaf=cp, glass=glass)
        if n < 5:
            for (axis, c, a, b) in suite_lines(n):
                thin_wall(sp, axis, c, a, b, z0, z1, FFL[n])
        else:
            # Floor 5 (wthr_floorplan_5.jpg): TA offices 501-505 cross-partitions + open column grid!
            for xc in (-6.84, -4.18, -1.52, 1.14):
                thin_wall(sp, 'x', xc, -19.8, -17.45, z0, z1, FFL[5])
            # Structural attic column grid (~6.3 m spacing across open attic floor per wthr_floorplan_5.jpg)
            cols = B('WTHR2_Attic_Columns')
            col_xs = (-31.5, -25.2, -18.9, -12.6, -6.3, 0.0, 6.3, 12.6, 18.9, 25.2, 31.5)
            col_ys = (-23.8, -16.8, -10.2, -3.6, 3.0, 9.6, 16.2, 22.8)
            for cx in col_xs:
                for cy in col_ys:
                    if not under_flat(cx, cy):
                        continue
                    if any(in_rect(cx, cy, h, 0.6) for h in slab_holes(5)):
                        continue
                    if -9.9 < cx < 3.8 and -21.8 < cy < -17.4:
                        continue
                    cols.box(cx - 0.18, cy - 0.18, FFL[5], cx + 0.18, cy + 0.18, Z_FLAT_U, 'concrete')
            # Attic mechanical air handlers & ductwork in open NW / NE / S bays (matching wthr_floorplan_5.jpg)
            mech = B('WTHR2_Attic_Mech')
            for (mx0, my0, mx1, my1, mz1) in (
                (-31.0, 12.0, -24.5, 16.8, FFL[5] + 2.1),    # NW AHU
                (-22.0, 12.0, -15.5, 15.8, FFL[5] + 1.9),    # N-W fan unit
                (21.0, 18.0, 29.0, 23.5, FFL[5] + 2.1),      # NE attic AHU
                (21.0, 10.5, 27.5, 14.2, FFL[5] + 1.8),      # NE fan unit
                (-31.0, -15.5, -28.0, -6.0, FFL[5] + 1.7),   # West duct plenum
                (-23.0, -24.2, -13.5, -21.8, FFL[5] + 1.7),  # SW attic mechanical
                (17.0, -24.2, 27.5, -21.6, FFL[5] + 1.6),    # 596A library storage racks
            ):
                mech.box(mx0, my0, FFL[5], mx1, my1, mz1, 'mech')
                mech.box(mx0 + 0.2, my0 + 0.2, mz1, mx1 - 0.2, my1 - 0.2, mz1 + 0.18, 'galv')
            # Exposed overhead galvanized supply trunks running beneath the flat roof
            for (dx0, dy0, dx1, dy1) in (
                (-28.0, 14.0, 24.0, 15.0),
                (-29.5, -22.5, -28.6, 14.5),
                (27.5, -18.5, 28.4, 21.0),
            ):
                mech.box(dx0, dy0, Z_FLAT_U - 0.65, dx1, dy1, Z_FLAT_U - 0.10, 'galv')
    # attic storey: knee wall and sloped ceiling under the tile band
    at = B('WTHR2_Attic_Ceiling')
    sweep(at, RING_ROOF, [(-ROOF_IN - 0.10, Z_FLAT_U), (-KNEE_FLAT, Z_FLAT_U), (-KNEE, 16.2), (-KNEE, FFL[5] - 0.02)],
          'plaster', closed=True)





# ----------------------------------------------------------------------------------------------
# Signature interior spaces: entrance lobby, WTHR 200 lecture hall, WTHR 120, Leighty Commons.
# First-pass Commons objects keep their names and get new geometry at the 2nd-floor level.
# Plan outlines are evidence (BCCE 2006 2nd-floor plan); the fit-out is an ESTIMATE (interior_layout.md).
# ----------------------------------------------------------------------------------------------

def mat_marble(name, c0, c1, vein, rough=0.14, vscale=0.55, distortion=11.0):
    """Polished veined stone using 3D Object coordinates (zero UV stretching on sloped balustrades!)."""
    m, nt, out = _new_mat(name)
    b = _principled(nt, c1, rough, spec=0.65)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    tc.location = (-900, 0)
    vec = tc.outputs['Object']
    w = nt.nodes.new('ShaderNodeTexWave')
    w.wave_type = 'BANDS'
    w.bands_direction = 'DIAGONAL'
    _set(w, 'Scale', vscale)
    _set(w, 'Distortion', distortion)
    _set(w, 'Detail', 7.0)
    _set(w, 'Detail Scale', 1.6)
    nt.links.new(vec, w.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB')
    els = r.color_ramp.elements
    els[0].position, els[0].color = 0.0, _rgba(vein)
    els[1].position, els[1].color = 0.010, _rgba(c1)
    for pos, c in ((0.22, c0), (0.60, c1), (1.0, c0)):
        e = els.new(pos)
        e.color = _rgba(c)
    nt.links.new(w.outputs['Fac'], r.inputs['Fac'])
    nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_reeded(name, color, rough=0.22, scale=15.0):
    """Smooth semi-frosted translucent architectural glass screen (matches leighty_commons_1.jpg)."""
    m, nt, out = _new_mat(name)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs['Color'].default_value = _rgba((0.76, 0.78, 0.80))
    gl = nt.nodes.new('ShaderNodeBsdfPrincipled')
    _set(gl, 'Base Color', _rgba(color))
    _set(gl, 'Roughness', rough)
    _set(gl, ('Specular IOR Level', 'Specular'), 0.6)
    mix = nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = 0.52
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    try:
        m.blend_method = 'HASHED'
    except Exception:
        pass
    return m


MATDEF['display'] = lambda n: mat_emit(n, (0.32, 0.52, 0.75), 1.0)
# r03 Leighty Commons / lobby finishes calibrated directly against leighty_commons_1.jpg:
# deep mahogany-burgundy veined marble (3D Object-mapped), smooth frosted glass study screen,
# warm golden-amber cylinder pendants, stepped smooth white plaster coffer.
MATDEF['marble_dark'] = lambda n: mat_marble(n, (0.026, 0.007, 0.008), (0.072, 0.019, 0.018), (0.44, 0.38, 0.35))
MATDEF['glass_reeded'] = lambda n: mat_reeded(n, (0.86, 0.88, 0.90))
MATDEF['cove_light'] = lambda n: mat_emit(n, (1.0, 0.85, 0.60), 5.5)
MATDEF['pendant_glow'] = lambda n: mat_emit(n, (1.0, 0.86, 0.58), 4.8)
MATDEF['counter_stone'] = lambda n: mat_stone(n, (0.58, 0.52, 0.42), (0.68, 0.62, 0.51), 0.35, 6.0, 0.01)
MATDEF['carpet'] = lambda n: mat_plain(n, (0.17, 0.12, 0.11), 0.95, noise=0.08)
MATDEF['label_white'] = lambda n: mat_plain(n, (0.85, 0.85, 0.82), 0.5)

MATDEF['pedestal_grey'] = lambda n: mat_plain(n, (0.40, 0.41, 0.42), 0.55, noise=0.05)
MATDEF['mosaic'] = lambda n: mat_plain(n, (0.16, 0.36, 0.34), 0.3, noise=0.45)
MATDEF['banner_blue'] = lambda n: mat_plain(n, (0.04, 0.10, 0.28), 0.6)
MATDEF['booth_grey'] = lambda n: mat_plain(n, (0.28, 0.29, 0.30), 0.85, noise=0.05)
MATDEF['display_blue'] = lambda n: mat_plain(n, (0.01, 0.025, 0.08), 0.4)
MATDEF['disc_glow'] = lambda n: mat_emit(n, (0.15, 0.45, 1.0), 2.5)
MATDEF['letter_green'] = lambda n: mat_emit(n, (0.35, 1.0, 0.55), 3.0)

LOBBY_W = 4.95                    # lobby side walls on the portico pilaster centres (photos: ~4.4, deviations.md)
VEST_Y, VEST_Z = -27.2, 0.80      # entrance landing behind the vestibule screen = head of all three flights
SCREEN_Y = -27.6                  # glazed vestibule screen
LOBBY_TOP = -23.6                 # head of the two side flights = edge of the 2nd-floor lobby
FLIGHT_X, STRINGER_X = 1.8, 2.8   # centre flight half width / outer face of the marble stringer walls
COUNTER_SIDE = 1                  # the Commons study bar (reeded divider, Commons photo 1) is on the east side
PORTAL_HEAD = 2.60                # 2nd-floor portal head above FFL[2]: head fascia ~2.6 m in Commons photo 1 (r02)
DISP_X0, DISP_X1, DISP_SAG = -3.1, 3.3, 0.25   # 2H01 display wall between the WTHR 200 doors; plan bulge
DOOR_PLAQUE_X = (-5.75, 5.8)      # room plaques beside the two WTHR 200 doors (outer jamb side)
H_CY = 35.0                       # centre of the seat arcs (north of the lecture bench)
FACING = {'N': (0.0, 1.0), 'S': (0.0, -1.0), 'E': (1.0, 0.0), 'W': (-1.0, 0.0)}


def pbox(acc, cx, cy, t, b, u0, u1, v0, v1, z0, z1, mat):
    """Box in a turned plan frame at (cx, cy): u along the unit vector t, v along the unit vector b."""
    o = (cx + t[0] * u0 + b[0] * v0, cy + t[1] * u0 + b[1] * v0, z0)
    acc.obox(o, (t[0] * (u1 - u0), t[1] * (u1 - u0), 0.0), (b[0] * (v1 - v0), b[1] * (v1 - v0), 0.0),
             (0.0, 0.0, z1 - z0), mat)


def chair(seat, back, leg, cx, cy, facing, zf, mat='seat', w=0.44, sh=0.44):
    """Side chair; sh = seat height (0.62 for counter chairs)."""
    f = FACING[facing]
    t = (-f[1], f[0])
    b = (-f[0], -f[1])
    h = w / 2.0
    pbox(seat, cx, cy, t, b, -h, h, -h, h, zf + sh, zf + sh + 0.04, mat)
    pbox(back, cx, cy, t, b, -h, h, h - 0.035, h, zf + sh + 0.06, zf + sh + 0.44, mat)
    for su in (-1, 1):
        for sv in (-1, 1):
            u, v = su * (h - 0.035), sv * (h - 0.035)
            pbox(leg, cx, cy, t, b, u - 0.014, u + 0.014, v - 0.014, v + 0.014, zf, zf + sh, 'steel')


def fume_hood(H, face, u0, u1, zf, zc=None, d0=0.0, D=0.85):
    """Bench-type fume hood against a wall face (d grows into the room): base cabinet, work top, hood, sash."""
    body, sash, sill, mull = H
    face.box(body, u0, u1, d0, d0 + D, zf, zf + 0.86, 'casework')
    face.box(sill, u0 - 0.01, u1 + 0.01, d0, d0 + D + 0.03, zf + 0.86, zf + 0.91, 'phenolic')
    face.box(body, u0, u0 + 0.10, d0, d0 + D, zf + 0.91, zf + 2.35, 'hood')
    face.box(body, u1 - 0.10, u1, d0, d0 + D, zf + 0.91, zf + 2.35, 'hood')
    face.box(body, u0 + 0.10, u1 - 0.10, d0, d0 + 0.06, zf + 0.91, zf + 1.90, 'hood')
    face.box(body, u0, u1, d0, d0 + D, zf + 1.90, zf + 2.35, 'hood')
    face.quad(sash, u0 + 0.10, u1 - 0.10, zf + 1.12, zf + 1.90, d0 + D - 0.05, 'glass')
    face.box(mull, u0 + 0.10, u1 - 0.10, d0 + D - 0.07, d0 + D - 0.03, zf + 1.08, zf + 1.13, 'steel')
    um = (u0 + u1) / 2.0
    face.box(mull, um - 0.015, um + 0.015, d0 + D - 0.07, d0 + D - 0.03, zf + 1.13, zf + 1.90, 'steel')
    if zc is not None and zc - (zf + 2.35) > 0.1:
        face.box(body, um - 0.16, um + 0.16, d0 + 0.20, d0 + 0.52, zf + 2.35, zc, 'galv')      # exhaust duct


# ---------------------------------------------------------------------------------------------- lobby

def bust(acc, ped, cx, cy, ang, zf):
    """Bronze portrait bust on a grey pedestal, turned ang (rad) from facing south (Commons photo 2)."""
    t, b = (math.cos(ang), math.sin(ang)), (-math.sin(ang), math.cos(ang))
    pbox(ped, cx, cy, t, b, -0.26, 0.26, -0.26, 0.26, zf, zf + 1.10, 'pedestal_grey')
    pbox(ped, cx, cy, t, b, -0.30, 0.30, -0.30, 0.30, zf + 1.10, zf + 1.15, 'pedestal_grey')
    pbox(acc, cx, cy, t, b, -0.21, 0.21, -0.10, 0.10, zf + 1.15, zf + 1.36, 'bronze')        # shoulders
    acc.cyl(cx, cy, zf + 1.36, zf + 1.45, 0.055, 'bronze', 10)                           # neck
    acc.sphere(cx, cy, zf + 1.56, 0.115, 'bronze', 12, 8)                                 # head
    pbox(acc, cx, cy, t, b, -0.12, 0.12, -0.275, -0.26, zf + 0.80, zf + 0.95, 'bronze')      # name plate


def build_lobby(B):
    """Entrance lobby: from the entrance landing the centre flight runs DOWN to the 1st-floor lobby 1S01 and
    the two side flights run UP to the 2nd-floor lobby; double-height void with the caffeine sculpture."""
    lb = B('WTHR2_Lobby')
    ls = B('WTHR2_Lobby_Stairs')
    gl = B('WTHR2_Interior_Glass')
    W = LOBBY_W - 0.1
    y_in = -30.585
    # vestibule at the entrance landing level behind the three portico doors
    ls.box(-W, y_in, FFL[1], W, VEST_Y, VEST_Z, 'marble')
    # centre flight down to the 1st floor: 9 risers, 8 treads of 0.30 (solid below)
    n1 = 9
    r1 = (VEST_Z - FFL[1]) / n1
    for k in range(n1 - 1):
        ls.box(-FLIGHT_X, VEST_Y + k * 0.30, FFL[1], FLIGHT_X, VEST_Y + (k + 1) * 0.30, VEST_Z - (k + 1) * r1,
               'marble')
    y_foot = VEST_Y + (n1 - 1) * 0.30
    # side flights up to the 2nd floor: 12 risers, 11 treads, the top riser on the slab edge (solid below)
    n2 = 12
    r2, t2 = (FFL[2] - VEST_Z) / n2, (LOBBY_TOP - VEST_Y) / (n2 - 1)
    for s in (-1, 1):
        a, b = sorted((s * STRINGER_X, s * W))
        for k in range(n2 - 1):
            ls.box(a, VEST_Y + k * t2, FFL[1], b, VEST_Y + (k + 1) * t2, VEST_Z + (k + 1) * r2, 'marble')
        # marble stringer wall between the flights, top 0.95 above the side-flight nosings, dark stone cap
        x0 = FLIGHT_X if s > 0 else -STRINGER_X
        Face('x', x0, 1).prism(ls, [(VEST_Y, FFL[1]), (LOBBY_TOP, FFL[1]), (LOBBY_TOP, FFL[2] + 0.95),
                                    (VEST_Y, VEST_Z + 0.95)], 0.0, STRINGER_X - FLIGHT_X, 'marble')
        Face('x', x0 - 0.02, 1).prism(ls, [(VEST_Y, VEST_Z + 0.95), (LOBBY_TOP, FFL[2] + 0.95),
                                           (LOBBY_TOP, FFL[2] + 1.0), (VEST_Y, VEST_Z + 1.0)],
                                      0.0, STRINGER_X - FLIGHT_X + 0.04, 'marble_dark')
        # wall handrails: side flight on both of its walls (outer one stops at the void pier), centre flight
        ye = -24.05
        ze = VEST_Z + 0.9 + (ye - VEST_Y) * (FFL[2] - VEST_Z) / (LOBBY_TOP - VEST_Y)
        ls.beam((s * (W - 0.07), VEST_Y, VEST_Z + 0.9), (s * (W - 0.07), ye, ze), 0.05, 0.05, 'steel')
        xr = s * (STRINGER_X + 0.07)
        ls.beam((xr, VEST_Y, VEST_Z + 0.9), (xr, LOBBY_TOP, FFL[2] + 0.9), 0.05, 0.05, 'steel')
        xr = s * (FLIGHT_X - 0.07)
        ls.beam((xr, VEST_Y, VEST_Z + 0.9), (xr, y_foot, FFL[1] + r1 + 0.9), 0.05, 0.05, 'steel')
        # bronze busts (Brown, Negishi) on grey pedestals against the wall under WTHR 200, facing the foot of
        # the centre flight across 1S01/1H01 (interior_layout.md 6), each before a reeded glass screen with
        # mosaic edge strips (Commons photo 2; exact positions ESTIMATE)
        bust(lb, lb, s * 1.4, -18.05, -s * math.radians(15.0), FFL[1])
        xa, xb = sorted((s * 0.5, s * 2.3))
        gl.box(xa, -17.49, FFL[1] + 0.1, xb, -17.46, FFL[1] + 2.4, 'glass_reeded')
        for (xs0, xs1) in ((xa - 0.14, xa), (xb, xb + 0.14)):
            lb.box(xs0, -17.51, FFL[1], xs1, -17.455, FFL[1] + 2.5, 'mosaic')
        # square stone piers at the two ends of the void balustrade (interior_layout.md 6)
        pa, pb = sorted((s * 2.55, s * 3.05))
        lb.box(pa, LOBBY_TOP, FFL[1], pb, LOBBY_TOP + 0.5, CEIL[2] - 0.005, 'marble_dark')
    lb.box(-0.30, -17.49, FFL[1] + 0.35, 0.30, -17.465, FFL[1] + 2.45, 'banner_blue')   # banner between the busts
    # glass balustrade on the 2nd-floor edge above the centre flight
    gl.box(-FLIGHT_X, LOBBY_TOP - 0.03, FFL[2], FLIGHT_X, LOBBY_TOP - 0.01, FFL[2] + 1.05, 'glass')
    lb.box(-FLIGHT_X, LOBBY_TOP - 0.05, FFL[2] + 1.05, FLIGHT_X, LOBBY_TOP + 0.01, FFL[2] + 1.10, 'steel')
    # glazed vestibule screen with three pairs of glass doors
    zt = VEST_Z + 2.6
    gl.poly([(-W, SCREEN_Y, VEST_Z), (W, SCREEN_Y, VEST_Z), (W, SCREEN_Y, zt), (-W, SCREEN_Y, zt)], 'glass',
            (0, 1, 0))
    for x in (-W, -4.4, -3.5, -2.6, -1.6, 0.0, 1.6, 2.6, 3.5, 4.4, W):
        lb.box(x - 0.04, SCREEN_Y - 0.05, VEST_Z, x + 0.04, SCREEN_Y + 0.05, zt, 'frame')
    for (za, zb) in ((VEST_Z, VEST_Z + 0.10), (VEST_Z + 2.15, VEST_Z + 2.23), (zt - 0.08, zt)):
        lb.box(-W, SCREEN_Y - 0.05, za, W, SCREEN_Y + 0.05, zb, 'frame')
    for xm in (-3.5, 0.0, 3.5):
        for dx in (-0.14, 0.14):
            for dy in (-0.09, 0.09):
                lb.box(xm + dx - 0.015, SCREEN_Y + dy - 0.015, VEST_Z + 0.85, xm + dx + 0.015,
                       SCREEN_Y + dy + 0.015, VEST_Z + 1.75, 'steel')
    # lobby side walls (double height). 2nd floor: a counter-height portal from the Commons study bar (east)
    # and a parapet portal plus a doorway from the 281 lounge (west) onto the void (Commons photos 1 and 3).
    # West parapet: cap ~1.20, reeded band to the rail at ~1.45-1.48 (Commons photo 1 geometry, r02)
    for s in (-1, 1):
        sill = 0.95 if s == COUNTER_SIDE else 1.20
        ents = [(-29.9, -24.1, sill, PORTAL_HEAD, 'open')]
        ents += [D(-22.5)] if s == COUNTER_SIDE else [(-23.4, -22.4, 0.0, DOOR_H, 'open')]
        thin_wall(lb, 'x', s * LOBBY_W, y_in, -20.075, FFL[1] - 0.02, CEIL[2], FFL[2], ents, mat='plaster_warm',
                  t=0.2, leaf=lb, glass=gl)
        x0 = s * W
        xa, xb = sorted((x0, x0 - s * 0.03))
        # dark veined stone cladding on the lobby faces (up to the portal sill), full-height piers at the void
        lb.box(xa, y_in, FFL[1], xb, LOBBY_TOP, FFL[2] + sill, 'marble_dark')
        lb.box(xa, LOBBY_TOP, FFL[1], xb, -20.075, CEIL[1], 'marble_dark')
        xp0, xp1 = sorted((x0, x0 - s * 0.09))
        for (ya, yb) in ((y_in, y_in + 0.6), (-24.0, -23.4)):
            lb.box(xp0, ya, FFL[1], xp1, yb, CEIL[2] - 0.5, 'marble_dark')
        # light fascia lip over the portal head; 2nd-floor stone wainscot north of the void pier
        xf0, xf1 = sorted((x0, x0 - s * 0.05))
        lb.box(xf0, -29.9, FFL[2] + PORTAL_HEAD, xf1, -24.1, FFL[2] + PORTAL_HEAD + 0.10, 'ceiling')
        lb.box(xa, -21.98 if s == COUNTER_SIDE else -22.38, FFL[2], xb, -20.075, FFL[2] + 0.85, 'marble_dark')
        if s != COUNTER_SIDE:
            # west portal: stone sill cap and a reeded glass parapet band on steel posts
            xw = s * LOBBY_W
            xc0, xc1 = sorted((s * (LOBBY_W - 0.13), s * (LOBBY_W + 0.13)))
            lb.box(xc0, -29.9, FFL[2] + sill, xc1, -24.1, FFL[2] + sill + 0.04, 'marble_dark')
            gl.box(xw - 0.01, -29.9, FFL[2] + sill + 0.04, xw + 0.01, -24.1, FFL[2] + sill + 0.25, 'glass_reeded')
            lb.box(xw - 0.02, -29.9, FFL[2] + sill + 0.25, xw + 0.02, -24.1, FFL[2] + sill + 0.28, 'steel')
            for yp in (-29.85, -27.0, -24.15):
                lb.box(xw - 0.02, yp - 0.02, FFL[2] + sill + 0.04, xw + 0.02, yp + 0.02, FFL[2] + sill + 0.25,
                       'steel')
    # bronze dedication plaque and directory board on the vestibule walls (proud of the stone cladding)
    lb.box(-W + 0.03, -29.6, 1.9, -W + 0.05, -28.4, 2.7, 'bronze')
    lb.box(W - 0.05, -29.8, 1.6, W - 0.03, -28.2, 2.8, 'wood_panel')
    # stepped white ceiling over the entrance volume (two 0.25 m steps) with warm cove-light lines
    lt = B('WTHR2_Lobby_Lights')
    cf = B('WTHR2_Lobby_Coffer')
    zc = CEIL[2] - 0.005
    xa, xb, ya, yb = -W, W, y_in, -20.075
    cf.box(xa, ya, zc - 0.012, xb, yb, zc, 'ceiling_flat')     # smooth white plaster coffer field (no acoustic grid)
    for k, (inset, dz) in enumerate(((0.0, 0.50), (0.75, 0.25))):
        x0, x1, y0, y1 = xa + inset, xb - inset, ya + inset, yb - inset
        w = 0.75
        for (bx0, by0, bx1, by1) in ((x0, y0, x1, y0 + w), (x0, y1 - w, x1, y1), (x0, y0 + w, x0 + w, y1 - w),
                                     (x1 - w, y0 + w, x1, y1 - w)):
            cf.box(bx0, by0, zc - dz, bx1, by1, zc, 'ceiling_flat')
        zl = zc - dz + 0.02
        xi0, xi1, yi0, yi1 = x0 + w + 0.005, x1 - w - 0.005, y0 + w + 0.005, y1 - w - 0.005
        lt.poly([(xi0, yi0, zl), (xi1, yi0, zl), (xi1, yi0, zl + 0.05), (xi0, yi0, zl + 0.05)], 'cove_light', (0, 1, 0))
        lt.poly([(xi0, yi1, zl), (xi1, yi1, zl), (xi1, yi1, zl + 0.05), (xi0, yi1, zl + 0.05)], 'cove_light', (0, -1, 0))
        lt.poly([(xi0, yi0, zl), (xi0, yi1, zl), (xi0, yi1, zl + 0.05), (xi0, yi0, zl + 0.05)], 'cove_light', (1, 0, 0))
        lt.poly([(xi1, yi0, zl), (xi1, yi1, zl), (xi1, yi1, zl + 0.05), (xi1, yi0, zl + 0.05)], 'cove_light', (-1, 0, 0))
    # glass cylinder pendants on long stems around the sculpture (hung from the central ceiling field)
    for x in (-3.0, 3.0):
        for y in (-28.6, -26.3, -24.0, -21.8):
            lt.cyl(x, y, 5.0, zc, 0.006, 'steel', 6)
            lt.cyl(x, y, 4.62, 4.66, 0.075, 'steel', 12)
            lt.cyl(x, y, 4.66, 5.0, 0.07, 'pendant_glow', 12)
            lt.cyl(x, y, 5.0, 5.03, 0.075, 'steel', 12)


# ---------------------------------------------------------------------------------------------- classroom helpers (p6b3)

def table_room(acc, ch, x_rows, y_spans, zf):
    """Rows of 0.6 m tables facing west with chairs on their east side."""
    for xt in x_rows:
        for (ya, yb) in y_spans:
            acc.box(xt, ya, zf + 0.72, xt + 0.6, yb, zf + 0.75, 'oak')
            for yl in (ya + 0.05, (ya + yb) / 2.0 - 0.02, yb - 0.09):
                for xl in (xt + 0.05, xt + 0.51):
                    acc.box(xl, yl, zf, xl + 0.04, yl + 0.04, zf + 0.72, 'steel')
            nseat = int((yb - ya) / 0.6)
            for j in range(nseat):
                chair(ch, ch, ch, xt + 0.85, ya + (yb - ya - nseat * 0.6) / 2.0 + 0.3 + 0.6 * j, 'W', zf)


def board_wall(acc, face, u0, u1, zf):
    face.box(acc, u0, u1, 0.0, 0.03, zf + 0.9, zf + 2.15, 'chalkboard')
    face.box(acc, u0 - 0.1, u1 + 0.1, 0.0, 0.10, zf + 0.86, zf + 0.9, 'oak')


# ---------------------------------------------------------------------------------------------- Leighty Commons

def build_commons(B):
    zf = FFL[2]
    cc = B('Leighty_Commons_CafeCounter')                    # Catalyst Cafe: front counter and back bar
    cc.box(11.6, -26.5, zf, 12.3, -21.5, zf + 1.02, 'oak')
    cc.box(11.5, -26.6, zf + 1.02, 12.35, -21.4, zf + 1.07, 'marble')
    cc.box(13.2, -26.4, zf, 13.76, -21.6, zf + 0.88, 'casework')
    cc.box(13.15, -26.45, zf + 0.88, 13.76, -21.55, zf + 0.92, 'marble')
    cc.box(13.3, -25.4, zf + 0.92, 13.7, -24.6, zf + 1.45, 'steel')          # espresso machine
    cc.box(13.3, -23.2, zf + 0.92, 13.7, -22.6, zf + 1.75, 'steel')          # cooler
    sg = B('Leighty_Commons_CafeSign')
    sg.box(13.70, -26.2, zf + 1.25, 13.76, -21.8, zf + 2.75, 'teal')
    sg.box(13.66, -25.9, zf + 2.0, 13.70, -22.1, zf + 2.6, 'accent_green')
    stl = B('Leighty_Commons_CafeStool')
    for y in (-25.6, -24.8, -24.0, -23.2, -22.4):
        stl.cyl(11.15, y, zf, zf + 0.03, 0.22, 'steel', 12)
        stl.cyl(11.15, y, zf + 0.03, zf + 0.74, 0.025, 'steel', 8)
        stl.cyl(11.15, y, zf + 0.74, zf + 0.79, 0.19, 'oak', 12)
    tb, tl = B('Leighty_Commons_StudyTable'), B('Leighty_Commons_TableLeg')
    cs, cbk, clg = B('Leighty_Commons_ChairSeat'), B('Leighty_Commons_ChairBack'), B('Leighty_Commons_ChairLeg')
    for xc in (7.7, 9.85):                                   # clear of the study-bar chairs

        for yc in (-22.6, -25.4, -28.2):
            tb.box(xc - 0.6, yc - 0.4, zf + 0.72, xc + 0.6, yc + 0.4, zf + 0.75, 'oak')
            for sx in (-1, 1):
                for sy in (-1, 1):
                    tl.box(xc + sx * 0.52 - 0.02, yc + sy * 0.32 - 0.02, zf, xc + sx * 0.52 + 0.02,
                           yc + sy * 0.32 + 0.02, zf + 0.72, 'steel')
            for dx in (-0.3, 0.3):
                chair(cs, cbk, clg, xc + dx, yc + 0.68, 'S', zf, 'accent_green')
                chair(cs, cbk, clg, xc + dx, yc - 0.68, 'N', zf, 'accent_green')
    # study bar on the lobby portal (Commons photo 1): desk-height stone counter, a raised dark ledge with
    # white power outlets on its riser, a reeded glass divider on steel posts on the wall line, lime chairs
    sb = B('Leighty_Commons_StudyBar')
    gl = B('WTHR2_Interior_Glass')
    xw = LOBBY_W + 0.1                                       # Commons face of the lobby wall
    sb.box(xw, -29.9, zf + 0.74, xw + 0.75, -24.1, zf + 0.78, 'counter_stone')
    for yp in (-29.8, -27.0, -24.2):
        sb.box(xw + 0.68, yp - 0.02, zf, xw + 0.72, yp + 0.02, zf + 0.74, 'steel')
    sb.box(xw, -29.9, zf + 0.78, xw + 0.2, -24.1, zf + 0.95, 'casework')
    sb.box(LOBBY_W - 0.13, -29.9, zf + 0.95, xw + 0.2, -24.1, zf + 0.98, 'phenolic')
    gl.box(LOBBY_W - 0.008, -29.9, zf + 0.98, LOBBY_W + 0.008, -24.1, zf + 1.45, 'glass_reeded')
    # Slim brushed-chrome clamps and delicate top edge cap matching leighty_commons_1.jpg
    sb.box(LOBBY_W - 0.012, -29.9, zf + 1.45, LOBBY_W + 0.012, -24.1, zf + 1.468, 'steel')
    for yp in (-29.85, -28.4, -27.0, -25.55, -24.15):
        sb.cyl(LOBBY_W, yp, zf + 0.98, zf + 1.45, 0.011, 'steel', 8)
        for zcl in (zf + 1.06, zf + 1.38):
            sb.box(LOBBY_W - 0.018, yp - 0.025, zcl - 0.022, LOBBY_W + 0.018, yp + 0.025, zcl + 0.022, 'steel')
    for k in range(7):
        y = -29.3 + 0.8 * k
        sb.box(xw + 0.2, y - 0.05, zf + 0.83, xw + 0.21, y + 0.05, zf + 0.90, 'label_white')
        chair(cs, cbk, clg, xw + 1.15, y, 'W', zf, 'accent_green')
    # charging cubbies on the east wall (the lobby wall now holds the study-bar portal)
    cb, cd, chd = B('Leighty_Commons_ChargingCubbies'), B('Leighty_Commons_CubbyDoor'), B('Leighty_Commons_CubbyHandle')
    xf = 13.362
    cb.box(xf, -30.0, zf, 13.762, -27.4, zf + 1.65, 'casework')
    for r in range(3):
        for j in range(3):
            ya, za = -29.95 + j * 0.85, zf + 0.15 + (2 - r) * 0.5
            cd.box(xf - 0.02, ya, za, xf, ya + 0.8, za + 0.45, 'teal')
            chd.box(xf - 0.05, ya + 0.14, za + 0.17, xf - 0.02, ya + 0.18, za + 0.30, 'steel')
    # Catalyst Cafe finishes (Commons photos 4 and 6): teal back wall, mosaic backsplash, reeded glass counter
    # front and a wood-slat canopy on two steel bearers hung from the ceiling
    cf = B('Leighty_Commons_CafeFinish')
    cf.box(13.752, -27.3, zf + 0.92, 13.762, -20.2, zf + 3.4, 'teal')
    cf.box(13.745, -26.4, zf + 0.92, 13.752, -21.6, zf + 1.25, 'mosaic')
    gl.box(11.56, -26.4, zf + 0.08, 11.6, -21.6, zf + 0.98, 'glass_reeded')
    for k in range(22):
        y = -26.9 + k * 0.27
        cf.box(11.1, y, zf + 3.0, 13.74, y + 0.07, zf + 3.08, 'oak')
    for xh in (11.35, 13.45):
        cf.box(xh - 0.03, -26.95, zf + 3.08, xh + 0.03, -21.1, zf + 3.14, 'steel')
        for yh in (-26.5, -24.0, -21.5):
            cf.cyl(xh, yh, zf + 3.14, CEIL[2], 0.006, 'steel', 6)
    build_display_wall(B, zf)
    build_booths(B, zf)


def disp_y(x):
    """Front face of the curved 2H01 display wall (plan parabola bulging south from the hall wall)."""
    xm, hw = (DISP_X0 + DISP_X1) / 2.0, (DISP_X1 - DISP_X0) / 2.0
    return -17.50 - DISP_SAG * (1.0 - ((x - xm) / hw) ** 2)


def disp_angle(x):
    """Plan angle (rad) of the display tangent at x; the outward normal is (sin a, -cos a)."""
    xm, hw = (DISP_X0 + DISP_X1) / 2.0, (DISP_X1 - DISP_X0) / 2.0
    return math.atan(2.0 * DISP_SAG * (x - xm) / (hw * hw))


def build_display_wall(B, zf):
    """Multimedia display in 2H01 (interior_layout.md 6): a curved wall of backlit blue discs between the two
    WTHR 200 doors (HALL_DOORS_S), a central screen, the title in glowing letters (fonts), door plaques."""
    md, ds = B('Leighty_Commons_MultimediaDisplay'), B('Leighty_Commons_DisplayScreen')
    za, zb = zf + 0.3, zf + 3.1
    n = 16
    xs = [DISP_X0 + (DISP_X1 - DISP_X0) * k / n for k in range(n + 1)]
    for k in range(n):
        xa, xb = xs[k], xs[k + 1]
        ya, yb = disp_y(xa), disp_y(xb)
        L = math.hypot(xb - xa, yb - ya)
        ix, iy = -(yb - ya) / L * 0.06, (xb - xa) / L * 0.06          # inward, toward the hall wall
        md.obox((xa, ya, za), (xb - xa, yb - ya, 0.0), (ix, iy, 0.0), (0.0, 0.0, zb - za), 'display_blue')
    # backlit disc grid; the central panel (screen and two title lines) is left clear
    xm = (DISP_X0 + DISP_X1) / 2.0
    r = 0.11
    for i in range(21):
        x = DISP_X0 + 0.2 + 0.3 * i
        a = disp_angle(x)
        tx, ty, nx, ny = math.cos(a), math.sin(a), math.sin(a), -math.cos(a)
        cx, cy = x + 0.004 * nx, disp_y(x) + 0.004 * ny
        for j in range(9):
            z = zf + 0.45 + 0.3 * j
            if abs(x - xm) < 1.5 and z > zf + 0.95:
                continue
            pts = [(cx + r * math.cos(t) * tx, cy + r * math.cos(t) * ty, z + r * math.sin(t))
                   for t in [2.0 * math.pi * q / 8.0 for q in range(8)]]
            ds.poly(pts, 'disc_glow', (nx, ny, 0.0))
    # central screen in a dark bezel
    y0 = disp_y(xm)
    md.box(xm - 1.05, y0 - 0.04, zf + 1.05, xm + 1.05, y0 + 0.02, zf + 2.25, 'frame')
    ds.poly([(xm - 1.0, y0 - 0.041, zf + 1.1), (xm + 1.0, y0 - 0.041, zf + 1.1), (xm + 1.0, y0 - 0.041, zf + 2.2),
             (xm - 1.0, y0 - 0.041, zf + 2.2)], 'display', (0, -1, 0))
    # room plaques beside the two hall doors (text: fonts DisplaySubtitle_-6 / _6)
    for xc in DOOR_PLAQUE_X:
        md.box(xc - 0.17, -17.50, zf + 1.44, xc + 0.17, -17.45, zf + 1.60, 'frame')


def build_booths(B, zf):
    """Four high-back acoustic charging booths with tailored cushions, oak trim caps, power ports,
    and round oak pedestal tables on the hall wall between the east WTHR 200 door and lift (2H01)."""
    bo = B('Leighty_Commons_Booths')
    f = Face('y', -17.45, -1)                                # d grows south into 2H01
    for k in range(4):
        u0 = 6.0 + 0.95 * k
        u1 = u0 + 0.90
        # Sculpted acoustic shell with dark plinth kick and oak cap rail
        f.box(bo, u0, u1, 0.0, 0.11, zf, zf + 1.36, 'booth_grey')                  # back shell
        f.box(bo, u0 - 0.01, u1 + 0.01, 0.0, 0.13, zf + 1.36, zf + 1.40, 'oak')    # oak top cap
        f.box(bo, u0 + 0.05, u1 - 0.05, 0.11, 0.18, zf + 0.56, zf + 1.28, 'teal')  # plush back cushion
        f.box(bo, u0 + 0.05, u1 - 0.05, 0.16, 0.21, zf + 0.56, zf + 0.78, 'teal')  # lumbar bolster
        f.box(bo, u0 + 0.06, u1 - 0.06, 0.08, 0.56, zf, zf + 0.10, 'base_dark')    # recessed toe kick
        f.box(bo, u0 + 0.04, u1 - 0.04, 0.11, 0.60, zf + 0.10, zf + 0.40, 'booth_grey')
        f.box(bo, u0 + 0.04, u1 - 0.04, 0.11, 0.63, zf + 0.40, zf + 0.50, 'teal')  # rounded seat cushion
        # Stepped/tapered acoustic side privacy wings with oak trim edge
        for uw in (u0, u1 - 0.05):
            f.box(bo, uw, uw + 0.05, 0.11, 0.68, zf, zf + 0.85, 'booth_grey')
            f.box(bo, uw, uw + 0.05, 0.11, 0.52, zf + 0.85, zf + 1.36, 'booth_grey')
            f.box(bo, uw - 0.005, uw + 0.055, 0.11, 0.53, zf + 1.36, zf + 1.40, 'oak')
        # Power/USB outlet faceplate on lower side wing
        f.box(bo, u0 + 0.05, u0 + 0.06, 0.34, 0.44, zf + 0.22, zf + 0.30, 'steel')
        p = f.p((u0 + u1) / 2.0, 1.05, 0.0)
        bo.cyl(p[0], p[1], zf + 0.72, zf + 0.755, 0.30, 'oak', 16)                 # round oak table
        bo.cyl(p[0], p[1], zf + 0.02, zf + 0.72, 0.032, 'steel', 10)
        bo.cyl(p[0], p[1], zf, zf + 0.02, 0.22, 'steel', 14)


def place_font(name, pos, theta_deg, width, height, mat):
    ob = bpy.data.objects.get(name)
    if ob is None or ob.type != 'FONT':
        log('font object missing:', name)
        return
    ob.parent = bpy.data.objects[ROOT]
    ob.matrix_parent_inverse = Matrix.Identity(4)
    cu = ob.data
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    cu.materials.clear()
    cu.materials.append(M(mat))
    ob.rotation_mode = 'XYZ'
    ob.rotation_euler = (math.pi / 2.0, 0.0, math.radians(theta_deg) + THETA)
    ob.scale = (1.0, 1.0, 1.0)
    ob.location = to_local(pos)
    bpy.context.view_layer.update()
    dx, dy = ob.dimensions.x, ob.dimensions.y
    s = min(width / dx, height / dy) if dx > 1e-6 and dy > 1e-6 else 0.1
    ob.scale = (s, s, s)
    log('font', name, repr(cu.body), 'scale %.4f' % s)


def set_font_body(name, body):
    ob = bpy.data.objects.get(name)
    if ob is not None and ob.type == 'FONT':
        ob.data.body = body


def relocate_commons_fonts():
    zf = FFL[2]
    place_font('Leighty_Commons_CafeLabel_9', (13.64, -24.0, zf + 2.3), -90.0, 3.4, 0.42, 'label_white')
    for k in range(1, 10):
        r, j = (k - 1) // 3, (k - 1) % 3
        ya, za = -29.95 + j * 0.85, zf + 0.15 + (2 - r) * 0.5
        place_font('Leighty_Commons_CubbyNumber_%d' % k, (13.335, ya + 0.68, za + 0.36), -90.0, 0.10,
                   0.07, 'label_white')
    # display title in two lines over the central screen (the wall curve is tangent to the text at its centre)
    xm = (DISP_X0 + DISP_X1) / 2.0
    yt = disp_y(xm) - 0.012
    for key, body, zt in (('-6', 'Shaping the Future', zf + 2.72), ('6', 'Through Chemistry', zf + 2.44)):
        set_font_body('Leighty_Commons_DisplayTitle_' + key, body)
        place_font('Leighty_Commons_DisplayTitle_' + key, (xm, yt, zt), 0.0, 2.8, 0.24, 'letter_green')
    for key, xc in zip(('-6', '6'), DOOR_PLAQUE_X):
        set_font_body('Leighty_Commons_DisplaySubtitle_' + key, 'WTHR 200')
        place_font('Leighty_Commons_DisplaySubtitle_' + key, (xc, -17.505, zf + 1.52), 0.0, 0.28, 0.08,
                   'label_white')
    # building name on the directory board in the vestibule (facing west)
    xd = LOBBY_W - 0.1 - 0.053
    set_font_body('Leighty_Commons_DisplayTitle_0', 'WETHERILL LABORATORY OF CHEMISTRY')
    place_font('Leighty_Commons_DisplayTitle_0', (xd, -29.0, 2.62), -90.0, 1.45, 0.10, 'label_white')
    set_font_body('Leighty_Commons_DisplaySubtitle_0', 'DEPARTMENT OF CHEMISTRY')
    place_font('Leighty_Commons_DisplaySubtitle_0', (xd, -29.0, 2.45), -90.0, 1.2, 0.07, 'label_white')


def hang_sculpture():
    """Caffeine-molecule light sculpture (r03): re-hung in the double-height entrance volume, thickened
    matte-black tubular bonds (2.45x radial), matte-black carbon hubs (C2/C4/C5/C6/C8), vivid glowing
    emerald-green nitrogens (N1/N3/N7/N9), coral-pink oxygens (O2/O6), and electric-cyan terminal CH3
    clusters matching leighty_commons_1.jpg!"""
    M4 = (Matrix.Translation(to_local((0.0, -27.2, 5.55))) @ Matrix.Rotation(THETA, 4, 'Z') @
          Matrix.Scale(0.75, 4) @ Matrix.Translation((0.0, 0.0, -5.6)))
    objs = [o for o in bpy.data.objects if o.name.startswith('Leighty_Commons_Molecular')]
    apply_world(objs, M4)
    n = len(objs)
    m_black = M('sculpt_black')
    m_cyan = M('sculpt_cyan')
    m_green = M('sculpt_green')
    m_coral = M('sculpt_coral')
    methyl_centers = []
    for o in objs:
        if o.type != 'MESH' or o.data is None:
            continue
        nm = o.name
        if 'MolecularSculpture_Rod' in nm:
            # Thicken bond cylinder radially (2.45x) around its local longest axis without altering length!
            me = o.data
            if me.users > 1:
                me = me.copy()
                o.data = me
            vs = [v.co.copy() for v in me.vertices]
            if vs:
                c = sum(vs, Vector((0, 0, 0))) / len(vs)
                spans = [max(v[i] for v in vs) - min(v[i] for v in vs) for i in range(3)]
                axis_i = spans.index(max(spans))
                for v in me.vertices:
                    d = v.co - c
                    for i in range(3):
                        if i != axis_i:
                            d[i] *= 2.45
                    v.co = c + d
                me.update()
            o.data.materials.clear()
            o.data.materials.append(m_black)
        elif 'MolecularLED_Node_' in nm:
            me = o.data
            if me.users > 1:
                me = me.copy()
                o.data = me
            if '_Methyl_' in nm:
                mat_use, sc = m_black, 1.18          # Methyl C hub is matte black; 3 glowing cyan H globes branch off it!
                methyl_centers.append(o.matrix_world.translation.copy())
            elif any(nm.endswith('_' + k) for k in ('C2', 'C4', 'C5', 'C6', 'C8')):
                mat_use, sc = m_black, 1.24          # Ring carbon junctions are bold matte-black spheres
            elif any(nm.endswith('_' + k) for k in ('N1', 'N3', 'N7', 'N9')):
                mat_use, sc = m_green, 1.12          # Ring nitrogen nodes glow vivid emerald-green
            elif any(nm.endswith('_' + k) for k in ('O2', 'O6')):
                mat_use, sc = m_coral, 1.18          # Carbonyl oxygens glow vivid coral-pink
            else:
                mat_use, sc = m_cyan, 1.15
            vs = [v.co.copy() for v in me.vertices]
            if vs:
                c = sum(vs, Vector((0, 0, 0))) / len(vs)
                for v in me.vertices:
                    v.co = c + (v.co - c) * sc
                me.update()
            o.data.materials.clear()
            o.data.materials.append(mat_use)
    # Add the iconic 3D tetrahedral glowing-cyan hydrogen branches on each Methyl carbon hub (matching
    # leighty_commons_1.jpg where 3 glowing cyan globes radiate in 3D from each matte-black methyl hub!)
    if methyl_centers:
        coll = bpy.data.collections[COLL]
        root = bpy.data.objects[ROOT]
        arm_acc = Acc()
        dirs = [(0.52, 0.36, 0.42), (-0.42, 0.44, -0.45), (0.34, -0.52, -0.32)]
        # Inverse rotate local world coords back to BF so mesh_from_acc rotates them cleanly into local frame
        for idx_m, p_loc in enumerate(methyl_centers):
            bx = p_loc.x * _C + p_loc.y * _S
            by = -p_loc.x * _S + p_loc.y * _C
            bz = p_loc.z
            sgn = 1.0 if idx_m % 2 == 0 else -1.0
            for dx, dy, dz in dirs:
                p0 = (bx, by, bz)
                p1 = (bx + sgn * dx, by + dy, bz + dz)
                arm_acc.beam(p0, p1, 0.085, 0.085, 'sculpt_black')
                arm_acc.sphere(p1[0], p1[1], p1[2], 0.145, 'sculpt_cyan', 14, 10)
        mesh_from_acc('WTHR2_Molecular_MethylArms', arm_acc, coll, root,
                      bpy.data.objects.get('WTHR2_Molecular_MethylArms'))
    log('sculpture objects re-hung & upgraded:', n, '| methyl clusters:', len(methyl_centers))





# ---------------------------------------------------------------------------------------------- WTHR 200 (r02)
# Lecture hall WTHR 200 and its 3rd-floor balcony (Balcony 300), rebuilt for r02.
# EVIDENCE: interior_layout.md:85-88 (outline x -9.5..9.5, y -16.6..5.3; 18 rows A-R rising from the FFL1 pit
# to the FFL2 south doors; 2 aisles in line with the south double doors; booth 200A x -1.2..1.2,
# y -16.6..-14.4; 35 ft chalkboard + projection screen on the north wall; balcony rows S-V over
# y -16.6..-11.5 entered from 3H01 at FFL3; plaster ceiling z 10.0-10.4) and
# sources/registrar_seating_wthr200.jpg (places per row: 7|10|7 on rows B-O and S-U; A 7|6|7 with two
# wheelchair places; P 7|P8, 4 wheelchair places, P9|7; Q 7|-|7; R 4|-|4 on the wall side; V 6|8|6;
# 394 main floor + 92 balcony = 486 stations).
# ESTIMATES (deviations.md B6): row-arc sags and pitch read from the grid sheet, seat width 0.62, even risers,
# balcony rows stepping DOWN from the rear aisle at FFL3 (the doors are at the back), booth height, ceiling 10.2.

# Row edges are arcs through (0, y_mid) and (+-9.5, y_mid + sag). Read on the calibrated grid of
# sources/wthr_200_and_court_rooms_grid.jpg (RR11(b), my 1.6x crop): row A front y -0.68 at x 0 / +0.9 at the
# walls, last riser -14.5 / -12.4, so the rear rows curve MORE than the front ones (not concentric).
H_Y0, H_PITCH, H_NROW = -0.65, 0.813, 18        # row A front at x = 0; row pitch at x = 0; rows A-R
H_SAG = (1.6, 2.1)                              # sag at the side walls of the row A front / row R front
H_SEAT = 0.62                                   # seat width, centre to centre
H_SECT = ((-8.59, -4.25, 7), (-3.10, 3.10, 10), (4.25, 8.59, 7))   # west | centre | east: x0, x1, places
H_CEIL = 10.2                                   # plaster ceiling (interior_layout.md:88: 10.0-10.4)
# Balcony 300: concentric arcs; parapet N face at y -13.0 (x 0) / -11.6 (walls): the same grid gives
# -13.4 / -12.0, the research lead -12.4 / -10.8 (RESEARCH ANSWER 11(b)); 0.9 m rows S-V, rear aisle behind V.
BAL_C = -13.0 + (9.5 ** 2 + 1.4 ** 2) / 2.8     # common centre y of the balcony arcs (sag 1.4 at the parapet)
BAL_R = tuple((BAL_C + 13.0 + d, BAL_C) for d in (0.0, 0.2, 1.1, 2.0, 2.9, 3.8))  # parapet N face; S, T, U, V, aisle
BAL_Z = (5.0, 5.4, 5.8, 6.2, FFL[3])            # tread tops S, T, U, V and the rear aisle (= FFL3 doors)
BAL_PAR = (4.55, 5.85)                          # balcony parapet bottom / top (oak cap above)
BOOTH = (-1.6, -14.3, 1.6)                      # booth 200A: x0, north face, x1 (RR11(b): x -1.6..1.6, y -16.6..-14.2)
H_SEG = 24                                      # plan segments across the hall for the curved tiers
H_ROWNAMES = 'ABCDEFGHIJKLMNOPQR'


def row_arc(ym, sag, half=9.5):
    """(radius, centre y) of the arc through (0, ym) and (+-half, ym + sag)."""
    R = (half * half + sag * sag) / (2.0 * sag)
    return (R, ym + R)


def hall_edge(k):
    """Front edge of main-floor row k (0 = A ... 17 = R); k may be fractional."""
    t = k / float(H_NROW - 1)
    return row_arc(H_Y0 - H_PITCH * k, H_SAG[0] + (H_SAG[1] - H_SAG[0]) * t)


def arc_off(Rc, d):
    """The parallel arc d metres further from the centre (south)."""
    return (Rc[0] + d, Rc[1])


def arc_y(Rc, x):
    """y at x of the arc Rc = (radius, centre y); the rows curve round the lecture bench."""
    return Rc[1] - math.sqrt(Rc[0] * Rc[0] - x * x)


def hall_row_z(i):
    """Tread top of main-floor row i (0 = A): even risers from the FFL1 pit to FFL2 at row R."""
    return FFL[1] + (i + 1) * (FFL[2] - FFL[1]) / H_NROW


def hall_places(row, sec):
    """Places of one section of one row from the registrar chart: list of (j, chair), j counted west->east.
    chair False = wheelchair place (writing desk only)."""
    n = H_SECT[sec][2]
    if row == 'A' and sec == 1:
        return [(j, True) for j in range(2, 8)]                   # A8-A13, wheelchair places at both ends
    if row == 'P' and sec == 1:
        return [(0, True), (3, False), (4, False), (5, False), (6, False), (9, True)]
    if row in ('Q', 'R') and sec == 1:
        return []                                                  # booth 200A and the door landing
    if row == 'R':
        return [(j, True) for j in (range(4) if sec == 0 else range(3, 7))]   # wall side; door landings inside
    if row == 'V':
        return [(j, True) for j in (range(1, 9) if sec == 1 else range(6))]
    return [(j, True) for j in range(n)]


def lecture_place(st, x, Rc, z, chair):
    """Continuous writing desk at the row front with a fixed upholstered seat behind it (v grows backwards)."""
    fy = arc_y(Rc, x)
    R = Rc[0]
    b = (x / R, (fy - Rc[1]) / R)
    t = (-b[1], b[0])
    hd = H_SEAT / 2.0 / max(0.5, -b[1]) + 0.003                     # desks close up along the curve
    pbox(st, x, fy, t, b, -hd, hd, 0.04, 0.30, z + 0.70, z + 0.73, 'oak')
    pbox(st, x, fy, t, b, -hd, hd, 0.04, 0.07, z, z + 0.70, 'wood_panel')
    if not chair:
        return 0
    # Contoured upholstered auditorium seat: angled seat pan, lumbar-contoured backrest with oak top cap, armrests
    pbox(st, x, fy, t, b, -0.24, 0.24, 0.38, 0.68, z + 0.40, z + 0.47, 'seat_fabric')
    pbox(st, x, fy, t, b, -0.24, 0.24, 0.62, 0.70, z + 0.47, z + 0.72, 'seat_fabric')
    pbox(st, x, fy, t, b, -0.23, 0.23, 0.66, 0.74, z + 0.72, z + 0.94, 'seat_fabric')
    pbox(st, x, fy, t, b, -0.24, 0.24, 0.66, 0.75, z + 0.94, z + 0.97, 'oak')
    for sgn in (-1, 1):
        pbox(st, x, fy, t, b, sgn * 0.24 - 0.02, sgn * 0.24 + 0.02, 0.42, 0.68, z + 0.60, z + 0.64, 'seat_arm')
    pbox(st, x, fy, t, b, -0.035, 0.035, 0.48, 0.60, z, z + 0.40, 'steel')
    return 1


def hall_seat_row(st, row, R, z):
    n_ch = 0
    for sec, (sa, sb, n) in enumerate(H_SECT):
        w = (sb - sa) / n
        for (j, ch) in hall_places(row, sec):
            n_ch += lecture_place(st, sa + (j + 0.5) * w, R, z, ch)
    return n_ch


def arc_band(acc, xs, Ra, Rb, z, mat, nrm, yb=None):
    """Horizontal curved band between radii Ra (front) and Rb (back; or the straight wall yb)."""
    for k in range(len(xs) - 1):
        xa, xc = xs[k], xs[k + 1]
        ba, bc = (yb, yb) if Rb is None else (arc_y(Rb, xa), arc_y(Rb, xc))
        acc.poly([(xa, ba, z), (xc, bc, z), (xc, arc_y(Ra, xc), z), (xa, arc_y(Ra, xa), z)], mat, nrm)


def arc_wall(acc, xs, R, z0, z1, mat, nrm):
    """Vertical curved strip on radius R from z0 to z1."""
    for k in range(len(xs) - 1):
        xa, xc = xs[k], xs[k + 1]
        ya, yc = arc_y(R, xa), arc_y(R, xc)
        acc.poly([(xa, ya, z0), (xc, yc, z0), (xc, yc, z1), (xa, ya, z1)], mat, nrm)


def build_hall200(B):
    x0, y0, x1, y1 = HALL
    xs = [x0 + (x1 - x0) * k / H_SEG for k in range(H_SEG + 1)]
    tf = B('WTHR2_Hall200_Tiers')
    tf.box(HALL_X[0], HALL_X[1], ZB, HALL_X[2], HALL_X[3], FFL[1], 'vinyl')
    zp = FFL[1] + 0.15
    tf.box(x0, 0.7, FFL[1], x1, y1, zp, 'oak')                                   # lecture platform
    for i in range(H_NROW):
        z = hall_row_z(i)
        zq = FFL[1] if i == 0 else hall_row_z(i - 1)
        Rf = hall_edge(i)
        last = i == H_NROW - 1                                                  # row R runs to the wall
        arc_band(tf, xs, Rf, None if last else hall_edge(i + 1), z, 'carpet', (0, 0, 1), y0)
        arc_wall(tf, xs, Rf, zq, z, 'wood_panel', (0, 1, 0))
    # seating: 18 main-floor rows and 4 balcony rows, three sections, places per the registrar chart
    st = B('WTHR2_Hall200_Seating')
    n_ch = 0
    for i in range(H_NROW):
        n_ch += hall_seat_row(st, H_ROWNAMES[i], hall_edge(i), hall_row_z(i))
    for k in range(4):
        n_ch += hall_seat_row(st, 'STUV'[k], BAL_R[k + 1], BAL_Z[k])
    print('WTHR 200 fixed seats:', n_ch, '+ 6 wheelchair places (registrar chart: 486 stations)')
    # lecture bench, lectern, 35 ft chalkboard, projection screen, fume hoods on the side walls
    fr = B('WTHR2_Hall200_Front')
    fr.box(-4.0, 2.1, zp, 4.0, 3.0, zp + 0.86, 'casework')
    fr.box(-4.05, 2.05, zp + 0.86, 4.05, 3.05, zp + 0.90, 'phenolic')
    fr.box(-4.0, 2.06, zp + 0.02, 4.0, 2.10, zp + 0.84, 'wood_panel')
    fr.box(-0.35, 2.35, zp + 0.90, 0.35, 2.80, zp + 0.905, 'steel')
    fr.cyl(0.0, 2.9, zp + 0.90, zp + 1.25, 0.015, 'steel', 8)
    fr.box(5.0, 2.2, zp, 5.6, 2.8, zp + 1.10, 'oak')
    fn = Face('y', y1, -1)
    for (a, b) in ((-5.35, -1.81), (-1.76, 1.76), (1.81, 5.35)):                 # 10.7 m = 35 ft of board
        fn.box(fr, a, b, 0.0, 0.04, 0.35, 2.55, 'chalkboard')
    fn.box(fr, -5.45, 5.45, 0.0, 0.05, 2.55, 2.62, 'oak')
    fn.box(fr, -5.45, 5.45, 0.0, 0.12, 0.31, 0.35, 'oak')
    for a in (-5.45, 5.35):
        fn.box(fr, a, a + 0.10, 0.0, 0.05, 0.35, 2.55, 'oak')
    fn.box(fr, -4.8, 4.8, 0.0, 0.02, 3.40, 8.80, 'screen')
    fn.box(fr, -5.0, 5.0, 0.0, 0.20, 8.80, 9.00, 'frame')
    for f in (Face('x', x1, -1), Face('x', x0, 1)):
        fume_hood((fr, fr, fr, fr), f, 2.0, 3.8, zp)
        # Warm vertical oak acoustic wall ribs & sconce washes along WTHR 200 side walls
        for yw in (-14.5, -11.5, -8.5, -5.5, -2.5, 0.5):
            f.box(fr, yw - 0.14, yw + 0.14, 0.0, 0.08, 0.2, H_CEIL - 0.1, 'oak')
            f.box(fr, yw - 0.10, yw + 0.10, 0.08, 0.14, 4.4, 5.1, 'hall_light')
    # Stage wash light strip illuminating the 35 ft chalkboard & demonstration bench
    fr.poly([(-5.2, 3.8, H_CEIL - 0.02), (5.2, 3.8, H_CEIL - 0.02),
             (5.2, 4.4, H_CEIL - 0.02), (-5.2, 4.4, H_CEIL - 0.02)], 'hall_light', (0, 0, -1))
    # projection booth 200A on the back landing, under the balcony
    bt = B('WTHR2_Hall200_Booth')
    bx0, byf, bx1 = BOOTH
    zb0, zf2 = hall_row_z(H_NROW - 2), FFL[2]
    zt = zf2 + 2.4
    bt.box(bx0, y0, zb0, bx0 + 0.12, byf, zt, 'wood_panel')
    bt.box(bx1 - 0.12, y0, zb0, bx1, byf, zt, 'wood_panel')
    bt.box(bx0 + 0.12, byf - 0.12, zb0, bx1 - 0.12, byf, zf2 + 1.0, 'wood_panel')
    bt.box(bx0 + 0.12, byf - 0.12, zf2 + 1.55, bx1 - 0.12, byf, zt, 'wood_panel')
    bt.box(bx0 - 0.04, y0, zt, bx1 + 0.04, byf + 0.04, zt + 0.06, 'oak')
    B('WTHR2_Interior_Glass').poly([(bx0 + 0.12, byf - 0.06, zf2 + 1.0), (bx1 - 0.12, byf - 0.06, zf2 + 1.0),
                                    (bx1 - 0.12, byf - 0.06, zf2 + 1.55), (bx0 + 0.12, byf - 0.06, zf2 + 1.55)],
                                   'glass', (0, 1, 0))
    # Balcony 300: four tiers stepping down from the rear aisle, bright warm plaster soffit & oak fascia
    # (eliminates heavy dark under-balcony band in int_hall200.jpg)
    bl = B('WTHR2_Hall200_Balcony')
    for k in range(5):
        Rf = BAL_R[k + 1]
        Rb = BAL_R[k + 2] if k < 4 else None
        ztop, zbot = BAL_Z[k], BAL_Z[k] - 0.30
        arc_band(bl, xs, Rf, Rb, ztop, 'carpet', (0, 0, 1), y0)
        arc_band(bl, xs, Rf, Rb, zbot, 'plaster_warm', (0, 0, -1), y0)
        if k > 0:
            arc_wall(bl, xs, Rf, BAL_Z[k - 1], ztop, 'oak', (0, 1, 0))
        if Rb is not None:
            arc_wall(bl, xs, Rb, zbot, ztop, 'plaster_warm', (0, -1, 0))
    p0, p1 = BAL_PAR
    arc_wall(bl, xs, BAL_R[0], p0, p1, 'oak', (0, 1, 0))
    arc_wall(bl, xs, BAL_R[1], p0, p1, 'plaster_warm', (0, -1, 0))
    arc_band(bl, xs, BAL_R[0], BAL_R[1], p0, 'plaster_warm', (0, 0, -1))
    ca, cb = arc_off(BAL_R[0], -0.03), arc_off(BAL_R[1], 0.03)
    arc_band(bl, xs, ca, cb, p1 + 0.05, 'oak', (0, 0, 1))
    arc_band(bl, xs, ca, cb, p1, 'oak', (0, 0, -1))
    arc_wall(bl, xs, ca, p1, p1 + 0.05, 'oak', (0, 1, 0))
    arc_wall(bl, xs, cb, p1, p1 + 0.05, 'oak', (0, -1, 0))
    arc_wall(bl, xs, arc_off(BAL_R[0], -0.005), p0, p0 + 0.08, 'oak', (0, 1, 0))  # base rail of the parapet
    # Bright warm recessed soffit downlights across EVERY under-balcony tier + continuous warm cove wash
    for (Rl, zl) in ((arc_off(BAL_R[1], 0.45), BAL_Z[0] - 0.30),
                     (arc_off(BAL_R[2], 0.45), BAL_Z[1] - 0.30),
                     (arc_off(BAL_R[3], 0.45), BAL_Z[2] - 0.30),
                     (arc_off(BAL_R[4], 0.45), BAL_Z[3] - 0.30)):
        for x in (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5):
            bl.cyl(x, arc_y(Rl, x), zl - 0.025, zl - 0.002, 0.16, 'hall_light', 14)
    # Continuous subtle warm linear light cove along the underside front of Balcony 300
    arc_band(bl, xs, arc_off(BAL_R[0], 0.04), arc_off(BAL_R[0], 0.14), p0 - 0.004, 'hall_light', (0, 0, -1))
    # Acoustic ceiling with bright warm auditorium light panels (interior_layout.md:88)
    cl = B('WTHR2_Hall200_Ceiling')
    cl.box(x0, y0, H_CEIL, x1, y1, H_CEIL + 0.1, 'ceiling')
    for cx in (-6.75, -2.25, 2.25, 6.75):
        for cy in (-15.0, -11.5, -8.0, -4.5, -1.0, 2.5):
            cl.poly([(cx - 0.72, cy - 0.72, H_CEIL - 0.01), (cx + 0.72, cy - 0.72, H_CEIL - 0.01),
                     (cx + 0.72, cy + 0.72, H_CEIL - 0.01), (cx - 0.72, cy + 0.72, H_CEIL - 0.01)], 'hall_light', (0, 0, -1))





# ----------------------------------------------------------------------------------------------
# Laboratory fit-out kit: rooms in a (u, v) frame (v = depth from the window wall), wall benches,
# island benches, bench fume hoods, offices, store racks, troffer lights.
# The fit-out pattern (islands perpendicular to the windows, hoods on the corridor wall) is an
# ESTIMATE from public photos of Wetherill teaching and research labs (interior_layout.md "Labs").
# ----------------------------------------------------------------------------------------------

MATDEF['shelf'] = lambda n: mat_plain(n, (0.50, 0.51, 0.52), 0.45, 0.6)
MATDEF['instrument'] = lambda n: mat_plain(n, (0.78, 0.76, 0.70), 0.45)
MATDEF['instrument_dark'] = lambda n: mat_plain(n, (0.12, 0.13, 0.14), 0.4)
MATDEF['amber'] = lambda n: mat_plain(n, (0.35, 0.14, 0.03), 0.15)
MATDEF['reagent'] = lambda n: mat_plain(n, (0.80, 0.82, 0.84), 0.2)
MATDEF['strip_light'] = lambda n: mat_emit(n, (1.0, 0.93, 0.83), 3.2)
MATDEF['desk'] = lambda n: mat_plain(n, (0.52, 0.40, 0.27), 0.5, noise=0.06)
MATDEF['stool'] = lambda n: mat_plain(n, (0.06, 0.06, 0.07), 0.6)
MATDEF['carton'] = lambda n: mat_plain(n, (0.45, 0.33, 0.20), 0.85, noise=0.1)

_LINES = {}
FLAT_POLY = None


def lines_of(n):
    if n not in _LINES:
        L = list(corridor_lines(n))
        if n == 2:
            for s in (-1, 1):
                L.append(('x', s * LOBBY_W, -30.585, -20.075, [D(-22.5)]))
        _LINES[n] = L
    return _LINES[n]


def under_flat(x, y):
    """True where the attic ceiling is flat (at least KNEE_FLAT inside the roof wall line)."""
    global FLAT_POLY
    if FLAT_POLY is None:
        FLAT_POLY = offset_pts(RING_ROOF, -KNEE_FLAT - 0.05)
    return point_in_poly(x, y, FLAT_POLY)


def merge_iv(iv):
    out = []
    for a, b in sorted(iv):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def free_iv(a, b, blocks):
    out, cur = [], a
    for (p, q) in merge_iv(blocks):
        if q <= cur or p >= b:
            continue
        if p > cur:
            out.append((cur, p))
        cur = max(cur, q)
    if cur < b:
        out.append((cur, b))
    return out


def grid(a, b, s):
    if b < a:
        return [(a + b) / 2.0] if b > a - 1.2 else []
    n = int((b - a) / s + 1e-6) + 1
    off = (b - a - (n - 1) * s) / 2.0
    return [a + off + k * s for k in range(n)]


class Room:
    def __init__(self, n, key, rect, front, win=True, kind=None, hood=None, v0=None, islands=True,
                 side_bench=None, attic=False, tv1=None, avoid=()):
        self.n, self.key, self.rect, self.front = n, key, rect, front
        x0, y0, x1, y1 = rect
        if front in 'SN':
            self.U0, self.U1, self.V = x0, x1, y1 - y0
        else:
            self.U0, self.U1, self.V = y0, y1, x1 - x0
        self.U = self.U1 - self.U0
        self.win, self.islands, self.attic, self.avoid = win, islands, attic, avoid
        self.kind = kind or ('office' if (islands and self.U < 3.2) else 'lab')
        self.hood = hood or (self.U0, self.U1)
        self.v0 = v0 if v0 is not None else (0.9 if win else 0.6)
        self.side_bench, self.tv1 = side_bench, tv1
        self.zf = FFL[n]
        self.zc = Z_FLAT_U if n == 5 else CEIL[n]

    def P(self, u, v):
        x0, y0, x1, y1 = self.rect
        f = self.front
        if f == 'S':
            return (u, y0 + v)
        if f == 'N':
            return (u, y1 - v)
        if f == 'W':
            return (x0 + v, u)
        return (x1 - v, u)

    def face(self, which):
        x0, y0, x1, y1 = self.rect
        f = self.front
        if which == 'back':
            return {'S': Face('y', y1, -1), 'N': Face('y', y0, 1), 'W': Face('x', x1, -1), 'E': Face('x', x0, 1)}[f]
        if which == 'front':
            return {'S': Face('y', y0, 1), 'N': Face('y', y1, -1), 'W': Face('x', x0, 1), 'E': Face('x', x1, -1)}[f]
        if f in 'SN':
            return Face('x', x0, 1) if which == 'u0' else Face('x', x1, -1)
        return Face('y', y0, 1) if which == 'u0' else Face('y', y1, -1)

    def side_range(self, va, vb):
        k = 1 if self.front in 'SN' else 0
        p, q = self.P(self.U0, va)[k], self.P(self.U0, vb)[k]
        return min(p, q), max(p, q)

    def doors(self, fc):
        out = []
        for (ax, c, a, b, ents) in lines_of(self.n):
            if ax != fc.axis or abs(c - fc.c) > 0.13:
                continue
            for e in ents:
                if a + 0.1 < e[0] and e[1] < b - 0.1:
                    out.append((e[0], e[1]))
        return out


class Frame:
    """Island frame: w across the island, s along it (s = v for perpendicular, s = u for parallel islands)."""

    def __init__(self, R, swap):
        self.R, self.swap = R, swap

    def P(self, w, s):
        return self.R.P(s, w) if self.swap else self.R.P(w, s)

    def box(self, acc, w0, w1, s0, s1, z0, z1, mat):
        a, b = self.P(w0, s0), self.P(w1, s1)
        acc.box(a[0], a[1], z0, b[0], b[1], z1, mat)


def bottles(acc, fc, u0, u1, d, z, seed):
    k = seed
    u = u0 + 0.15 + (k % 5) * 0.08
    while u < u1 - 0.25:
        k = (k * 37 + 11) % 1000
        for j in range(2 + k % 3):
            r = 0.028 + ((k + j) % 3) * 0.008
            if u + 2 * r > u1 - 0.05:
                break
            h = 0.12 + ((k + 2 * j) % 4) * 0.035
            p = fc.p(u + r, d, 0.0)
            acc.cyl(p[0], p[1], z, z + h, r, ('amber', 'reagent', 'glass')[(k + j) % 3], 6)
            u += 2 * r + 0.025
        u += 0.6 + (k % 4) * 0.2


def stool(acc, x, y, zf):
    acc.cyl(x, y, zf, zf + 0.03, 0.21, 'stool', 6)
    acc.cyl(x, y, zf + 0.03, zf + 0.60, 0.025, 'steel', 4, cap=False)
    acc.cyl(x, y, zf + 0.60, zf + 0.65, 0.17, 'stool', 8)


def wall_bench(R, fc, u0, u1, cab, top, fit, upper=True):
    zf = R.zf
    if u1 - u0 < 0.6:
        return
    fc.box(cab, u0 + 0.02, u1 - 0.02, 0.06, 0.58, zf, zf + 0.10, 'black_mat')
    fc.box(cab, u0, u1, 0.0, 0.62, zf + 0.10, zf + 0.86, 'casework')
    nd = max(1, int(round((u1 - u0) / 0.6)))
    for k in range(1, nd):
        u = u0 + (u1 - u0) * k / nd
        fc.box(cab, u - 0.004, u + 0.004, 0.62, 0.624, zf + 0.12, zf + 0.84, 'black_mat')
    fc.box(top, u0, u1, 0.0, 0.65, zf + 0.86, zf + 0.90, 'phenolic')
    fc.box(top, u0, u1, 0.0, 0.015, zf + 0.90, zf + 1.05, 'phenolic')
    if not upper:
        bottles(fit, fc, u0, u1, 0.45, zf + 0.90, _h(R.key, round(u0, 1), 'k'))
        return
    levels = [zl for zl in ((1.45,) if R.attic else (1.45, 1.85)) if zf + zl + 0.35 < R.zc]
    for zl in levels:
        fc.box(fit, u0, u1, 0.0, 0.30, zf + zl, zf + zl + 0.02, 'shelf')
        bottles(fit, fc, u0, u1, 0.15, zf + zl + 0.02, _h(R.key, round(u0, 1), zl))
    if levels:
        ns = max(1, int((u1 - u0) / 1.2))
        for k in range(ns + 1):
            u = u0 + 0.03 + (u1 - u0 - 0.06) * k / ns
            fc.box(fit, u - 0.012, u + 0.012, 0.0, 0.02, zf + 1.05, zf + levels[-1] + 0.25, 'steel')


def island(F, zf, wc, sa, sb, cab, top, fit, stools_lr, seed):
    """Island bench centred on w = wc from s = sa to sb; cup sink at the sb (aisle) end."""
    F.box(cab, wc - 0.70, wc + 0.70, sa + 0.05, sb - 0.05, zf, zf + 0.10, 'black_mat')
    F.box(cab, wc - 0.75, wc + 0.75, sa, sb, zf + 0.10, zf + 0.86, 'casework')
    nr = max(1, int(round((sb - sa) / 0.9)))
    for k in range(1, nr):
        s = sa + (sb - sa) * k / nr
        for g in (-1, 1):
            F.box(cab, wc + g * 0.75, wc + g * 0.754, s - 0.004, s + 0.004, zf + 0.12, zf + 0.84, 'black_mat')
    F.box(top, wc - 0.78, wc + 0.78, sa - 0.03, sb + 0.03, zf + 0.86, zf + 0.90, 'phenolic')
    se = sb - 0.5
    F.box(fit, wc - 0.06, wc + 0.06, sa, se, zf + 0.90, zf + 1.15, 'casework')
    for zl in (1.25, 1.68):
        F.box(fit, wc - 0.19, wc + 0.19, sa + 0.05, se, zf + zl, zf + zl + 0.025, 'shelf')
    for s in (sa + 0.08, (sa + se) / 2.0, se - 0.03):
        F.box(fit, wc - 0.015, wc + 0.015, s - 0.015, s + 0.015, zf + 1.15, zf + 1.71, 'steel')
    F.box(fit, wc - 0.16, wc + 0.16, sb - 0.42, sb - 0.12, zf + 0.900, zf + 0.906, 'steel')       # cup sink
    p = F.P(wc, sb - 0.45)
    fit.cyl(p[0], p[1], zf + 0.90, zf + 1.22, 0.012, 'steel', 6, cap=False)                      # gooseneck
    for g in (-1, 1):
        k = _h(seed, g)
        s = sa + 0.3
        while s < se - 0.6:
            k = (k * 37 + 11) % 1000
            if k % 4 == 0:
                # Detailed benchtop analytical instrument: stepped chassis, recessed dark LCD display & keypad
                w = 0.36 + (k % 3) * 0.10
                ih = 0.22 + (k % 4) * 0.06
                wa, wb = sorted((wc + g * 0.24, wc + g * 0.62))
                F.box(fit, wa, wb, s, s + w, zf + 0.90, zf + 0.90 + ih, ('instrument', 'instrument_dark')[k % 2])
                F.box(fit, wa + 0.02, wb - 0.02, s + 0.03, s + w - 0.03, zf + 0.90 + ih, zf + 0.90 + ih + 0.04, 'steel')
                face_w = wb if g > 0 else wa
                F.box(fit, face_w - 0.015, face_w + 0.015, s + 0.05, s + w * 0.58, zf + 0.90 + ih * 0.42,
                      zf + 0.90 + ih * 0.86, 'display')
                s += w + 0.32
            elif k % 4 == 1:
                for j in range(2 + k % 3):
                    q = F.P(wc + g * 0.1, s + j * 0.09)
                    fit.cyl(q[0], q[1], zf + 1.275, zf + 1.415 + (j % 2) * 0.05, 0.035,
                            ('amber', 'reagent', 'glass')[(k + j) % 3], 6)
                s += 0.6
            else:
                s += 0.45
    for g in stools_lr:
        for t in (0.3, 0.7):
            q = F.P(wc + g * 1.1, sa + (sb - sa) * t)
            stool(fit, q[0], q[1], zf)


def split_run(a, b, smax=5.6, gap=1.2):
    L = b - a
    n = max(1, int(math.ceil((L + gap) / (smax + gap))))
    s = (L - (n - 1) * gap) / n
    return [(a + k * (s + gap), a + k * (s + gap) + s) for k in range(n)]




def facing_of(fc):
    """Direction a person at a desk against face fc looks (towards the wall)."""
    if fc.axis == 'x':
        return 'W' if fc.sign > 0 else 'E'
    return 'S' if fc.sign > 0 else 'N'


def islands_perp(R, cab, top, fit):
    nI = max(1, int((R.U + 0.2) / 3.2))
    centres = [R.U0 + R.U * (k + 0.5) / nI for k in range(nI)]
    va0, vb0 = R.v0, R.V - 2.25
    if vb0 - va0 < 1.5:
        return False
    if nI == 1 and va0 < 1.55:
        if any(abs((p + q) / 2.0 - centres[0]) < 1.0 for (p, q) in R.doors(R.face('front'))):
            return False
    F = Frame(R, False)
    segs = split_run(va0, vb0)
    for i, wc in enumerate(centres):
        lr = []
        for g in (-1, 1):
            gap = (wc - 0.75 - R.U0) if g < 0 else (R.U1 - wc - 0.75)
            if (i > 0 if g < 0 else i < nI - 1) or gap >= 1.2:
                lr.append(g)
        for (sa, sb) in segs:
            island(F, R.zf, wc, sa, sb, cab, top, fit, lr, _h(R.key, i, round(sa, 1)))
    return True


def bookshelf(fit, fc, u0, u1, zf, zc, seed):
    h = min(2.0, zc - zf - 0.3)
    fc.box(fit, u0, u0 + 0.02, 0.0, 0.35, zf, zf + h, 'oak')
    fc.box(fit, u1 - 0.02, u1, 0.0, 0.35, zf, zf + h, 'oak')
    fc.box(fit, u0, u1, 0.0, 0.02, zf, zf + h, 'oak')
    nl = max(2, int(h / 0.4))
    k = seed
    for i in range(nl + 1):
        z = zf + 0.05 + i * (h - 0.07) / nl
        fc.box(fit, u0, u1, 0.0, 0.35, z, z + 0.02, 'oak')
        if i == nl:
            break
        u = u0 + 0.05
        while u < u1 - 0.3:
            k = (k * 31 + 7) % 1000
            w = 0.25 + (k % 5) * 0.08
            hb = 0.22 + (k % 3) * 0.04
            fc.box(fit, u, min(u + w, u1 - 0.05), 0.03, 0.28, z + 0.02, z + 0.02 + hb,
                   ('carton', 'wood_panel', 'instrument', 'teal')[k % 4])
            u += w + 0.05 + (k % 2) * 0.25


def office(R, fit):
    zf = R.zf
    for side in ('u0', 'u1'):
        fc = R.face(side)
        a, b = R.side_range(R.v0, R.V - 1.0)
        blocks = [(p - 0.35, q + 0.35) for (p, q) in R.doors(fc)]
        for (s, t) in free_iv(a, b, blocks):
            if t - s < 1.2:
                continue
            fc.box(fit, s, t, 0.0, 0.75, zf + 0.72, zf + 0.75, 'desk')
            fc.box(fit, s, s + 0.03, 0.0, 0.72, zf, zf + 0.72, 'desk')
            fc.box(fit, t - 0.03, t, 0.0, 0.72, zf, zf + 0.72, 'desk')
            fc.box(fit, s, t, 0.0, 0.02, zf + 0.30, zf + 0.72, 'desk')
            nseat = max(1, int((t - s) / 1.6))
            for k in range(nseat):
                u = s + (t - s) * (k + 0.5) / nseat
                fc.box(fit, u - 0.27, u + 0.27, 0.12, 0.15, zf + 0.86, zf + 1.18, 'instrument_dark')
                fc.box(fit, u - 0.04, u + 0.04, 0.13, 0.20, zf + 0.75, zf + 0.86, 'instrument_dark')
                p = fc.p(u, 1.05, 0.0)
                chair(fit, fit, fit, p[0], p[1], facing_of(fc), zf, 'seat')


def troffers(R, acc, z=None):
    z = (R.zc if z is None else z) - 0.012
    vlo = 2.45 if R.attic else (1.2 if R.win else 0.9)
    vhi = R.V - 0.9 if R.tv1 is None else min(R.V - 0.9, R.tv1)
    for u in grid(R.U0 + 0.9, R.U1 - 0.9, 2.4):
        for v in grid(vlo, vhi, 2.4):
            c = R.P(u, v)
            if any(in_rect(c[0], c[1], r) for r in R.avoid):
                continue
            a, b = R.P(u - 0.3, v - 0.6), R.P(u + 0.3, v + 0.6)
            x0, x1 = sorted((a[0], b[0]))
            y0, y1 = sorted((a[1], b[1]))
            if R.attic and not all(under_flat(x, y) for x in (x0, x1) for y in (y0, y1)):
                continue
            acc.poly([(x0, y0, z - 0.002), (x1, y0, z - 0.002), (x1, y1, z - 0.002), (x0, y1, z - 0.002)],
                     'light_panel', (0, 0, -1))
            acc.box(x0 - 0.03, y0 - 0.03, z, x1 + 0.03, y1 + 0.03, z + 0.01, 'frame')


def fit_room(R, A):
    cab, top, H, fit, lit = A
    troffers(R, lit)
    if R.kind == 'none':
        return
    zf = R.zf
    back = R.face('back')
    bl = [(p - 0.35, q + 0.35) for (p, q) in R.doors(back)]
    lo, hi = max(R.U0 + 0.1, R.hood[0]), min(R.U1 - 0.1, R.hood[1])
    if R.kind == 'office':
        office(R, fit)
        best = None
        for (a, b) in free_iv(max(lo, R.U0 + 0.8), min(hi, R.U1 - 0.8), bl):
            if b - a >= 0.8 and (best is None or b - a > best[1] - best[0]):
                best = (a, b)
        if best:
            bookshelf(fit, back, best[0], min(best[1], best[0] + 2.4), zf, R.zc, _h(R.key, 'bk'))
        return
    nh = 0
    for (a, b) in free_iv(lo, hi, bl):
        u = a
        while nh < 2 and b - u >= 1.5:
            fume_hood(H, back, u, u + 1.5, zf, R.zc)
            u += 1.55
            nh += 1
        wall_bench(R, back, u, b, cab, top, fit)
    if R.attic:
        wall_bench(R, R.face('front'), R.U0 + 0.1, R.U1 - 0.1, cab, top, fit, upper=False)
        if R.U > 3.6 and R.V > 4.4:
            island(Frame(R, True), zf, (0.65 + R.V - 0.88) / 2.0, R.U0 + 1.2, R.U1 - 1.2, cab, top, fit, (-1, 1),
                   _h(R.key, 'par'))
        return
    ok = R.islands and islands_perp(R, cab, top, fit)
    sides = [R.side_bench] if R.side_bench else ([] if ok else (['u0', 'u1'] if R.U >= 3.0 else ['u0']))
    for sd in sides:
        fc = R.face(sd)
        a, b = R.side_range(R.v0, R.V - 0.95)
        blk = [(p - 0.35, q + 0.35) for (p, q) in R.doors(fc)]
        for (s, t) in free_iv(a, b, blk):
            wall_bench(R, fc, s, t, cab, top, fit)
    # Lab wall architectural trim & fixtures on side walls (prevents bare blank walls in int_lab_n3/w3):
    # dark vinyl cove base, wall service raceway, dry-erase whiteboard + drying pegboard + safety sign
    for idx_s, sd in enumerate(('u0', 'u1')):
        fc = R.face(sd)
        a, b = R.side_range(0.15, R.V - 0.15)
        blk = [(p - 0.15, q + 0.15) for (p, q) in R.doors(fc)]
        for (s, t) in free_iv(a, b, blk):
            if t - s < 0.4:
                continue
            fc.box(fit, s, t, 0.0, 0.015, zf, zf + 0.10, 'base_dark')
            if sd not in sides:
                fc.box(fit, s, t, 0.0, 0.03, zf + 1.12, zf + 1.18, 'steel')          # lab utility/gas raceway
                if t - s >= 2.2:
                    um = (s + t) / 2.0
                    if idx_s == 0:
                        # Framed dry-erase whiteboard + marker tray
                        fc.box(fit, um - 0.95, um + 0.95, 0.0, 0.028, zf + 1.24, zf + 2.28, 'steel')
                        fc.box(fit, um - 0.91, um + 0.91, 0.022, 0.032, zf + 1.28, zf + 2.24, 'label_white')
                        fc.box(fit, um - 0.95, um + 0.95, 0.0, 0.08, zf + 1.22, zf + 1.25, 'steel')
                    else:
                        # Glassware drying pegboard + chemical safety placard + wall cabinet
                        fc.box(fit, um - 0.65, um + 0.25, 0.0, 0.035, zf + 1.26, zf + 2.06, 'phenolic')
                        for px in range(4):
                            for pz in range(3):
                                fc.box(fit, um - 0.56 + px * 0.22, um - 0.52 + px * 0.22, 0.035, 0.11,
                                       zf + 1.38 + pz * 0.24, zf + 1.41 + pz * 0.24, 'label_white')
                        fc.box(fit, um + 0.40, um + 0.85, 0.0, 0.025, zf + 1.45, zf + 1.95, 'accent_green')
                        fc.box(fit, um + 0.45, um + 0.80, 0.022, 0.030, zf + 1.62, zf + 1.88, 'label_white')
    if not R.win and R.v0 >= 1.5:
        fr = R.face('front')
        blk = [(p - 0.35, q + 0.35) for (p, q) in R.doors(fr)]
        for (s, t) in free_iv(R.U0 + 0.1, R.U1 - 0.1, blk):
            wall_bench(R, fr, s, t, cab, top, fit)


STORE_RACKS = [(5.1, 5.7, -30.0, -23.4), (5.1, 5.7, -21.6, -20.3), (13.1, 13.7, -27.0, -20.6),
               (7.3, 7.9, -28.8, -21.6), (9.3, 9.9, -28.8, -21.6)]


def store_racks(fit, zf):
    """Chemistry stores on the 1st floor below the Commons (ESTIMATE): steel shelving with cartons."""
    for (x0, x1, y0, y1) in STORE_RACKS:
        npost = max(1, int(math.ceil((y1 - y0) / 1.8)))
        for k in range(npost + 1):
            y = y0 + (y1 - y0) * k / npost
            for x in (x0, x1 - 0.04):
                fit.box(x, max(y0, y - 0.02), zf, x + 0.04, min(y1, y + 0.02), zf + 2.1, 'shelf')
        for zl in (0.12, 0.72, 1.32, 1.92):
            fit.box(x0, y0, zf + zl, x1, y1, zf + zl + 0.03, 'shelf')
            k = _h(x0, y0, zl)
            y = y0 + 0.05
            while y < y1 - 0.35:
                k = (k * 37 + 11) % 1000
                w = 0.3 + (k % 4) * 0.08
                if k % 5 != 0 and zl < 1.9:
                    fit.box(x0 + 0.04, y, zf + zl + 0.03, x1 - 0.04, min(y + w, y1 - 0.05),
                            zf + zl + 0.28 + (k % 3) * 0.08, 'carton')
                y += w + 0.04




# ---------------------------------------------------------------------------------------------- room lists

W_RANGE = [(-16.985, -7.835), (-7.685, 3.405), (3.555, 5.73), (8.63, 11.665), (11.815, 20.025)]
E_RANGE = [(-17.675, -11.485), (-11.335, -5.155), (-5.005, 0.59), (0.74, 9.925), (10.075, 17.625)]
# 1st floor (r02 C6, wthr_floorplan_1.jpg): 114 north end, the 1H02 breezeway vestibule (p6a corridor_lines), then
# the 116B / 116D / 116F offices of the 116-117 Resource Room suite behind the breezeway windows
E_RANGE_F1 = [(-17.675, -11.485), (-11.335, -5.155), (-5.005, 0.59), (0.74, 5.675)]
E_OFFICES_F1 = [(9.225, 12.125), (12.275, 15.225), (15.375, 17.625)]
N_RANGE = [(-24.705, -17.989), (-17.839, -10.725), (-10.575, -4.725), (-4.575, 1.275), (1.425, 7.25),
           (10.45, 13.275), (13.425, 17.922), (18.072, 24.825)]
I_BAND = [(-26.875, -20.275), (-20.125, -13.625), (-13.475, -5.1), (-2.3, 2.125), (2.275, 6.725),
          (6.875, 13.325), (13.475, 19.925), (20.075, 26.375)]
ATTIC = [  # key, rect, front, hood limits (5th floor under the tile band; knee wall = front)
    ('A1', (-35.687, -25.49, -23.97, -20.075), 'S', (-29.475, -24.07)),
    ('A1L', (-35.687, -20.075, -29.575, -7.835), 'W', None),
    ('A2', (-23.82, -25.49, -5.025, -20.075), 'S', None),
    ('A3', (-4.875, -28.265, 4.875, -20.075), 'S', None),
    ('A4', (5.025, -25.49, 21.49, -20.075), 'S', None),
    ('A5', (21.64, -25.49, 35.703, -20.075), 'S', (21.74, 29.575)),
    ('A5L', (29.675, -20.075, 35.703, -11.485), 'E', None),
    ('A6', (-35.687, -7.685, -29.575, 11.665), 'W', None),
    ('A7', (-35.687, 11.815, -29.575, 19.675), 'W', None),
    ('A8', (-35.687, 19.675, -24.855, 28.095), 'N', (-29.475, -24.955)),
    ('A9', (-24.705, 19.675, -4.725, 25.7), 'N', None),
    ('A10a', (-4.575, 19.675, 7.25, 25.7), 'N', None),
    ('A10b', (10.45, 19.675, 13.275, 25.7), 'N', None),
    ('A11', (13.425, 19.675, 24.825, 25.7), 'N', None),
    ('A12', (24.975, 19.675, 35.703, 28.095), 'N', (25.075, 29.575)),
    ('A13', (29.675, -11.335, 35.703, 0.59), 'E', None),
    ('A14', (29.675, 0.74, 35.703, 19.675), 'E', None),
]


def rooms_of(n):
    """Per-floor CAD rooms matched directly to wthr_floorplan_1..5.jpg (r03)."""
    R = []
    lob = n in (1, 2)
    if n == 5:
        # Floor 5 (wthr_floorplan_5.jpg): open column-grid attic with ONLY the real CAD partitioned rooms!
        ta_xs = [-9.875, -6.84, -4.18, -1.52, 1.14, 3.725]
        for k in range(5):
            R.append(Room(5, 'T50%d' % (k + 1), (ta_xs[k] + 0.06, -19.725, ta_xs[k + 1] - 0.06, -17.525),
                          'N', win=True, kind='office'))
        R.append(Room(5, 'L506', (14.075, -19.525, 26.425, -15.525), 'S', win=False, kind='office'))
        R.append(Room(5, 'S560', (-26.425, -2.775, -13.70, 5.675), 'S', win=True, kind='office'))
        R.append(Room(5, 'S561', (-13.55, 1.475, -10.025, 5.675), 'N', win=False, kind='office'))
        R.append(Room(5, 'S562', (-13.55, -2.775, -10.025, 1.325), 'S', win=False, kind='office'))
        R.append(Room(5, 'N537', (-17.425, 21.575, -11.275, 25.625), 'N', win=False, kind='office', attic=True))
        R.append(Room(5, 'N535', (-11.125, 21.575, -4.875, 25.625), 'N', win=False, kind='office', attic=True))
        R.append(Room(5, 'W565', (-35.60, -2.425, -31.575, 5.675), 'W', win=False, kind='office', attic=True))
        R.append(Room(5, 'E516', (30.275, 5.575, 35.60, 9.125), 'E', win=False, kind='office', attic=True))
        R.append(Room(5, 'E513', (28.075, -10.425, 31.425, -7.575), 'E', win=False, kind='office'))
        # Open attic column-grid lighting zones (no fake benches/walls!)
        for k, rect in enumerate((
            (-33.5, 9.0, -5.5, 21.0), (-2.0, 9.0, 17.5, 21.0), (18.5, 9.5, 33.5, 25.5),
            (-33.5, -24.5, -11.0, -20.2), (14.5, -24.5, 33.5, -20.0),
            (-33.5, -17.0, -27.5, -3.0), (27.5, -15.0, 33.5, 5.0),
        )):
            R.append(Room(5, 'ATT_OPEN_%d' % k, rect, 'S', win=False, kind='none', attic=True,
                          avoid=((14.5, 11.8, 16.8, 16.2),)))
        return R

    # ---- South range (Floors 1-4) ----
    cuts = s_cuts(n)
    if n in (1, 4):
        cuts = [x for x in cuts if abs(x + 23.895) > 1e-6]   # 175 / 475 large SW lab
    last = len(cuts) - 2
    for i in range(last + 1):
        a, b = cuts[i], cuts[i + 1]
        if lob and (abs(a + 4.95) < 1e-6 or abs(a - 4.95) < 1e-6):
            continue
        ia = 0.1 if (lob and abs(abs(a) - 4.95) < 1e-6) else 0.075
        ib = 0.1 if (lob and abs(abs(b) - 4.95) < 1e-6) else 0.075
        x0 = a if i == 0 else a + ia
        x1 = b if i == last else b - ib
        y0 = -30.585 if abs((a + b) / 2.0) < 13.837 else -27.81
        hood = (-29.475, x1 - 0.1) if i == 0 else ((x0 + 0.1, 29.575) if i == last else None)
        kind = None
        if n == 2 and i == 1:
            kind = 'office'                                  # 277 Brown Archive
        elif n == 4 and -14.0 <= a <= 14.0:
            kind = 'office'                                  # 482 / 401A-C / 402 Library upper offices
        R.append(Room(n, 'S%d_%d' % (n, i), (x0, y0, x1, -20.075), 'S', hood=hood, kind=kind))

    # ---- West range (Floors 1-4) ----
    if n == 1:
        w_ranges = [(-16.985, -5.075), (-4.925, 5.73), (8.63, 19.525)]
    elif n == 3:
        w_ranges = [(-16.985, -11.075), (-10.925, -3.575), (-3.425, 5.73), (8.63, 13.425), (13.575, 19.525)]
    elif n == 4:
        w_ranges = [(-16.985, 5.73), (8.63, 19.525)]         # 465 large Mei lab + 454 Negishi
    else:
        w_ranges = W_RANGE
    for k, (a, b) in enumerate(w_ranges):
        kind = 'office' if (n == 2 and k == 1) else None     # 265 Theory offices
        R.append(Room(n, 'W%d_%d' % (n, k), (-38.007, a, -29.575, b), 'W', kind=kind,
                      hood=(11.915, 19.5) if k == len(w_ranges) - 1 else None))

    # ---- East range (south of middle corridor y = 5.75) ----
    if n == 1:
        R.append(Room(1, 'E1_111', (29.675, -17.675, 38.023, -14.275), 'E', kind='office'))
        R.append(Room(1, 'E1_114', (29.675, -14.125, 38.023, 5.675), 'E', kind='office'))     # 114 ITaP computer lab
        for k, (a, b) in enumerate(((9.225, 12.125), (12.275, 15.225), (15.375, 19.525),
                                    (19.675, 24.425), (24.575, 30.415))):
            R.append(Room(1, 'E116_%d' % k, (29.675, a, 38.023, b), 'E', kind='office'))
    elif n == 2:
        R.append(Room(2, 'E2_211', (29.675, -17.675, 38.023, -13.075), 'E', kind='office'))
        R.append(Room(2, 'E2_214a', (29.675, -12.925, 38.023, -3.575), 'E', kind='office'))   # 214 ITaP
        R.append(Room(2, 'E2_214b', (29.675, -3.425, 38.023, 5.675), 'E', kind='office'))
    elif n == 3:
        R.append(Room(3, 'E3_311', (29.675, -17.675, 38.023, -14.075), 'E', kind='office'))
        R.append(Room(3, 'E3_312', (29.675, -13.925, 38.023, -3.575), 'E'))                   # 312/313 Biology
        R.append(Room(3, 'E3_314', (29.675, -3.425, 38.023, 5.675), 'E'))
    else:  # Floor 4
        R.append(Room(4, 'E4_411', (29.675, -17.675, 38.023, -14.075), 'E', kind='office'))
        R.append(Room(4, 'E4_413', (29.675, -13.925, 38.023, 5.675), 'E'))                    # 413 large Wei lab

    # ---- North & NE suites per floor (TRUE CAD layouts!) ----
    if n == 1:
        R.append(Room(1, 'NW1_152', (-38.007, 19.675, -24.875, 30.415), 'N', tv1=8.5))
        R.append(Room(1, 'NW1_151', (-24.725, 19.675, -17.989, 30.415), 'N'))
        R.append(Room(1, 'NW1_149', (-24.725, 8.775, -17.989, 19.525), 'S', win=False))
        R.append(Room(1, 'N1_141A', (-17.839, 8.775, -5.075, 28.02), 'N'))                    # 141A Shop
        R.append(Room(1, 'N1_127', (-2.325, 8.775, 17.825, 24.25), 'S', win=False))           # 127 Store Room
        for k, (a, b) in enumerate(((8.775, 15.425), (15.575, 21.925), (22.075, 30.415))):
            R.append(Room(1, 'NE1_117_%d' % k, (20.675, a, 29.525, b), 'N', win=(k == 2), kind='office'))
    elif n == 2:
        R.append(Room(2, 'NW2', (-38.007, 19.675, -24.855, 30.415), 'N', hood=(-29.475, -24.955), tv1=8.5))
        for k, (a, b) in enumerate(((-24.705, -17.989), (-17.839, -10.725), (-10.575, -4.725),
                                    (-4.575, 1.275), (1.425, 7.25), (10.45, 13.275), (13.425, 17.825))):
            y1 = 30.415 if k == 0 else 28.02
            R.append(Room(2, 'N2_%d' % k, (a, 19.675, b, y1), 'N', kind=('office' if k >= 4 else None)))
        for k, (a, b) in enumerate(((-26.875, -20.275), (-20.125, -13.625), (-13.475, -5.1),
                                    (-2.3, 2.125), (2.275, 6.725), (6.875, 13.325), (13.475, 17.825))):
            R.append(Room(2, 'I2_%d' % k, (a, 8.775, b, 17.625), 'S', win=False, v0=1.6,
                          kind=('office' if k >= 3 else None)))
        # NE block (x 17.98..38.023, y 8.775..30.415): Biology 217 + Tasker 216
        R.append(Room(2, 'NE2_217s', (17.975, 8.775, 28.425, 21.425), 'S', win=False))
        R.append(Room(2, 'NE2_217n', (17.975, 21.575, 28.425, 30.415), 'N'))
        R.append(Room(2, 'NE2_216s', (28.575, 8.775, 38.023, 19.525), 'E'))
        R.append(Room(2, 'NE2_216n', (28.575, 19.675, 38.023, 30.415), 'N'))
    elif n == 3:
        # F3 CAD (wthr_floorplan_3.jpg): NO north corridor; large suites 358/359, 357, 345, 333, 327, 317, 316!
        R.append(Room(3, 'NW3_358', (-38.007, 19.675, -24.875, 30.415), 'N', tv1=8.5))
        R.append(Room(3, 'NW3_357', (-24.725, 19.675, -17.989, 30.415), 'N'))
        R.append(Room(3, 'I3_353', (-26.875, 8.775, -17.989, 19.525), 'S', win=False))
        R.append(Room(3, 'N3_345', (-17.839, 8.775, -5.075, 18.925), 'S', win=False))
        R.append(Room(3, 'N3_333C', (-17.839, 19.075, -11.075, 28.02), 'N'))
        R.append(Room(3, 'N3_333B', (-10.925, 19.075, -5.075, 28.02), 'N'))
        R.append(Room(3, 'N3_327w', (0.275, 8.775, 6.425, 28.02), 'N'))
        R.append(Room(3, 'N3_327m', (6.575, 8.775, 10.275, 19.60), 'S', win=False))          # south of S6 stair
        R.append(Room(3, 'N3_327e', (10.45, 8.775, 17.922, 28.02), 'N'))                     # east of S6 stair
        R.append(Room(3, 'NE3_317', (18.072, 8.775, 28.425, 30.415), 'N'))                   # large Biology 317
        R.append(Room(3, 'NE3_316A', (28.575, 8.775, 38.023, 14.425), 'E', kind='office'))
        R.append(Room(3, 'NE3_316', (28.575, 14.575, 38.023, 30.415), 'N'))                   # large Biology 316
    else:
        # F4 CAD (wthr_floorplan_4.jpg): NO north corridor; large suites 450, 442, 440, 430, 428, 427, 419/423, 415/417!
        R.append(Room(4, 'NW4_450A', (-38.007, 19.675, -24.875, 30.415), 'N', tv1=8.5))
        R.append(Room(4, 'NW4_450D', (-24.725, 19.675, -17.989, 30.415), 'N'))
        R.append(Room(4, 'I4_442', (-26.875, 8.775, -17.989, 19.525), 'S', win=False))
        R.append(Room(4, 'I4_440', (-17.839, 8.775, -9.075, 19.525), 'S', win=False))
        R.append(Room(4, 'N4_440B', (-17.839, 19.675, -9.075, 28.02), 'N'))
        R.append(Room(4, 'N4_430C', (-8.925, 19.675, 0.425, 28.02), 'N'))
        R.append(Room(4, 'I4_428', (0.575, 8.775, 10.425, 19.525), 'S', win=False))
        R.append(Room(4, 'N4_427', (10.575, 8.775, 17.922, 28.02), 'N', avoid=((7.2, 19.5, 10.5, 28.1),)))
        R.append(Room(4, 'NE4_419', (18.072, 8.775, 28.425, 20.425), 'S', win=False))
        R.append(Room(4, 'NE4_423', (18.072, 20.575, 28.425, 30.415), 'N'))
        R.append(Room(4, 'NE4_417', (28.575, 8.775, 38.023, 20.425), 'E'))
        R.append(Room(4, 'NE4_415', (28.575, 20.575, 38.023, 30.415), 'N'))

    # ---- Central strip between light courts and WTHR 200 ----
    if n == 1:
        R.append(Room(1, 'P121A', (9.95, -2.4, 19.325, 5.675), 'S', win=False))
        R.append(Room(1, 'P121B', (9.95, -8.325, 14.55, -2.4), 'N', win=False, islands=False, side_bench='u0'))
        R.append(Room(1, 'SH1', (9.95, -14.95, 14.55, -8.475), 'S', win=False, kind='none'))
        R.append(Room(1, 'R162', (-16.175, -2.925, -9.95, 5.675), 'S', win=False))
        R.append(Room(1, 'NAR1', (-13.55, -11.4, -9.95, -3.075), 'S', win=False, hood=(-12.5, -10.05)))
    else:
        R.append(Room(n, 'WS%d' % n, (-26.875, -2.85, -13.7, 5.675), 'S'))
        # WTHR 320 on Floor 3 is a classroom (fitted with tables/chairs below)
        R.append(Room(n, 'ES%d' % n, (14.7, -2.55, 26.375, 5.675), 'S', win=n >= 3,
                      kind=('none' if n == 3 else None)))
        R.append(Room(n, 'LONG%d' % n, (9.95, -14.95, 14.55, 5.675), 'S', win=False))
        R.append(Room(n, 'SVC%d' % n, (14.55, -17.375, 26.375, -15.45), 'N', win=n >= 3, islands=False))
        R.append(Room(n, 'NAR%d' % n, (-13.55, -11.4, -9.95, 5.675), 'S', win=False))
    return R


def lab_accs(B, n):
    p = 'WTHR2_' if n == 2 else 'WTHR_'
    cab = B(p + 'LabBaseCabinet_F%d' % n)
    top = B(p + 'LabBenchTop_F%d' % n)
    H = tuple(B(p + 'FumeHood%s_F%d' % (s, n)) for s in ('Body', 'Sash', 'Sill', 'Mullion'))
    return cab, top, H, B('WTHR2_Lab_Fittings_F%d' % n), B('WTHR2_Lab_Lights_F%d' % n)


def build_labs(B):
    cnt = {}
    for n in range(1, 6):
        A = lab_accs(B, n)
        for R in rooms_of(n):
            if n == 2 and R.key in COMMONS_ROOMS:
                cnt['lounge'] = cnt.get('lounge', 0) + 1
                continue                      # room 281 lounge (Commons photos 1 and 3): build_commons_west
            if n == 3 and R.key in LIBRARY_ROOMS:
                cnt['library'] = cnt.get('library', 0) + 1
                continue                      # Mellon Library 301 / 301D: build_mellon_library (p6b4)
            fit_room(R, A)
            cnt[R.kind] = cnt.get(R.kind, 0) + 1
    store_racks(B('WTHR2_Lab_Fittings_F1'), FFL[1])
    # WTHR 320 classroom fit-out (Floor 3, north of East court; jwmcq_wthr104_wthr320_sheet.jpg)
    c320 = B('WTHR2_Lab_Fittings_F3')
    board_wall(c320, Face('x', 14.7, 1), -1.8, 4.8, FFL[3])
    table_room(c320, c320, [16.5 + 1.45 * k for k in range(6)], ((-1.9, 1.0), (2.4, 5.1)), FFL[3])
    l1, l2 = B('WTHR2_Lab_Lights_F1'), B('WTHR2_Lab_Lights_F2')
    troffers(Room(1, 'ST', (5.05, -30.585, 13.762, -20.075), 'S', kind='none'), l1)
    troffers(Room(2, 'CM', (5.05, -30.585, 13.762, -20.075), 'S', kind='none'), l2)
    troffers(Room(1, 'C172', (-26.5, -17.0, -14.0, -3.3), 'S', win=False, kind='none'), l1, z=2.95)
    troffers(Room(1, 'C104', (15.0, -15.0, 26.0, -3.0), 'S', win=False, kind='none'), l1, z=3.15)
    troffers(Room(1, 'C160', (-26.875, -2.925, -16.325, 5.675), 'S', win=False, kind='none'), l1)
    troffers(Room(1, 'C120', (19.475, -2.4, 26.375, 5.675), 'S', win=False, kind='none'), l1)
    log('lab rooms fitted:', cnt)


# ---------------------------------------------------------------------------------------------- corridors

CZ = {1: 1.95, 2: 5.85, 3: 9.85, 4: 13.5}
CORR_LIGHTS_BY_FLOOR = {
    1: [('y', -18.725, -28.7, 28.8), ('x', -28.225, -17.0, 8.0), ('x', 28.025, -17.0, 8.0),
        ('y', 7.225, -26.5, 37.3), ('x', -25.875, 9.2, 18.8), ('x', 19.25, 9.2, 17.0)],
    2: [('y', -18.725, -28.7, 28.8), ('x', -28.225, -17.0, 18.8), ('x', 28.025, -17.0, 8.0),
        ('y', 18.65, -26.5, 17.2), ('y', 7.225, -26.5, 37.3)],
    3: [('y', -18.725, -28.7, 28.8), ('x', -28.225, -17.0, 18.8), ('x', 28.025, -17.0, 8.0),
        ('y', 7.225, -26.5, 37.3), ('x', -1.1, 9.2, 17.2)],
    4: [('y', -18.725, -28.7, 28.8), ('x', -28.225, -17.0, 17.2), ('x', 28.025, -17.0, 8.0),
        ('y', 7.225, -26.5, 37.3)],
    5: [('y', -20.8, -9.8, 3.6)],
}
STAIR_LIGHTS = [(30.5, -19.025, 31.7, -18.875), (36.8, -19.025, 37.6, -18.875)]


def build_ceilings_and_lights(B):
    for n in range(1, 6):
        lt = B('WTHR_CorridorLight_F%d' % n)
        if n < 5:
            cs = B('WTHR_CeilingSlab_%d' % n)
            for (x0, y0, x1, y1) in CORRIDORS_BY_FLOOR[n]:
                cs.box(x0 + 0.075, y0 + 0.075, CZ[n], x1 - 0.075, y1 - 0.075, CZ[n] + 0.04, 'ceiling')
            z = CZ[n] - 0.005
        else:
            z = Z_FLAT_U - 0.01
        for (ax, c, a, b) in CORR_LIGHTS_BY_FLOOR[n]:
            k = max(1, int((b - a) / 2.4))
            for i in range(k + 1):
                m = a + (b - a) * i / k
                if ax == 'y':
                    x0, x1, y0, y1 = m - 0.6, m + 0.6, c - 0.075, c + 0.075
                else:
                    x0, x1, y0, y1 = c - 0.075, c + 0.075, m - 0.6, m + 0.6
                lt.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], 'strip_light', (0, 0, -1))
                lt.box(x0 - 0.02, y0 - 0.02, z + 0.001, x1 + 0.02, y1 + 0.02, z + 0.004, 'frame')
        if n < 5:
            zs = CEIL[n] - 0.005
            for (x0, y0, x1, y1) in STAIR_LIGHTS:
                lt.poly([(x0, y0, zs), (x1, y0, zs), (x1, y1, zs), (x0, y1, zs)], 'strip_light', (0, 0, -1))
                lt.box(x0 - 0.02, y0 - 0.02, zs + 0.001, x1 + 0.02, y1 + 0.02, zs + 0.004, 'frame')



# ---------------------------------------------------------------------------------------------- corridor trim

MATDEF['base_dark'] = lambda n: mat_plain(n, (0.07, 0.07, 0.075), 0.55)
MATDEF['cork'] = lambda n: mat_plain(n, (0.50, 0.36, 0.22), 0.95, noise=0.15)
MATDEF['notice'] = lambda n: mat_plain(n, (0.86, 0.85, 0.80), 0.8, noise=0.05)

# corridor-facing side of each corridor wall line (axis, c) -> sign of the face normal
CORR_SIDE = {('y', 19.6): -1, ('y', 17.7): 1, ('y', -20.0): 1, ('y', -17.45): -1, ('x', -29.5): 1,
             ('x', -26.95): -1, ('x', 26.45): 1, ('x', 29.6): -1, ('y', 5.75): 1, ('y', 8.7): -1}


def build_corridor_trim(B):
    """Dark vinyl base on both faces of the corridor walls, painted steel door frames, and cork notice
    boards with pinned sheets between the doors on the corridor side (ESTIMATE: typical finish)."""
    nb = 0
    for n in range(1, 6):
        acc = B('WTHR2_Corridor_Trim_F%d' % n)
        zf = FFL[n]
        for (axis, c, a, b, entries) in corridor_lines(n):
            ents = [e for e in entries if a + 0.1 < e[0] and e[1] < b - 0.1]
            gaps = [(e[0], e[1]) for e in ents if e[2] <= 0.15]
            doors = [(e[0], e[1]) for e in ents if e[4] == 'door']
            for s in (-1, 1):
                f = Face(axis, c + s * PT / 2.0, s)
                for (u0, u1) in free_iv(a, b, gaps):
                    if u1 - u0 > 0.05:
                        f.box(acc, u0, u1, 0.0, 0.012, zf, zf + 0.10, 'base_dark')
                for (u0, u1) in doors:
                    f.box(acc, u0 - 0.06, u0, 0.0, 0.025, zf, zf + DOOR_H + 0.06, 'frame')
                    f.box(acc, u1, u1 + 0.06, 0.0, 0.025, zf, zf + DOOR_H + 0.06, 'frame')
                    f.box(acc, u0 - 0.06, u1 + 0.06, 0.0, 0.025, zf + DOOR_H, zf + DOOR_H + 0.06, 'frame')
            s = CORR_SIDE.get((axis, round(c, 2)))
            if s is None:
                continue
            f = Face(axis, c + s * PT / 2.0, s)
            blocks = [(e[0] - 0.35, e[1] + 0.35) for e in ents]
            for (u0, u1) in free_iv(a + 0.6, b - 0.6, blocks):
                if u1 - u0 < 2.0:
                    continue
                um = (u0 + u1) / 2.0
                w = 1.2 if u1 - u0 > 3.0 else 0.9
                f.box(acc, um - w / 2 - 0.03, um + w / 2 + 0.03, 0.0, 0.02, zf + 1.07, zf + 1.93, 'oak')
                f.box(acc, um - w / 2, um + w / 2, 0.0, 0.026, zf + 1.10, zf + 1.90, 'cork')
                h = _h('nb', n, axis, round(c, 2), round(um, 1))
                for j in range(3 + h % 3):
                    pu = um - w / 2 + 0.12 + ((h // 7 + j * 37) % 90) / 100.0 * (w - 0.36)
                    pz = zf + 1.18 + ((h // 3 + j * 53) % 50) / 100.0
                    f.box(acc, pu, pu + 0.21, 0.026, 0.03, pz, pz + 0.28, 'notice')
                nb += 1
    log('corridor notice boards:', nb)





# ----------------------------------------------------------------------------------------------
# Room 281 lounge (2nd floor, west of the lobby). Evidence: Commons photo 1 (leighty_commons_1.jpg,
# looking west through the lobby's west portal) and Commons photo 3 (leighty_commons_3.jpg, inside 281
# looking west): yellow paint between the south windows, sage return wall with the 3x3 "CHEMISTRY"
# element print, an oak-slat soffit with linear lights and yellow drum pendants over a study counter
# behind the reeded parapet, suspended linear lights, acoustic tile ceiling, a high counter with stools,
# round beige tables with lime chairs, a white high-back booth, a slatted bench and cube seats.
# Every position and size here is an ESTIMATE read from those photos. r02: 281 runs west to the 277 wall
# at x -21.1 (RR11d grid, p6a s_cuts); Commons photo 1 shows the two posters and the 277 door on that wall.
# ----------------------------------------------------------------------------------------------

COMMONS_ROOMS = ('S2_2', 'S2_3')              # lab rooms replaced by the lounge (build_labs skips them)
L_X0, L_X1, L_XW = -13.837, -5.05, -21.025     # return-wall face, lobby-wall face, west (277) partition face
L_YS, L_YW, L_YN = -30.585, -27.81, -20.075   # pavilion south wall, wing south wall, corridor wall faces
L_CEIL = 6.0                                   # acoustic tile ceiling (photo 3); slab soffit is CEIL[2]
SOFFIT = (-8.6, -29.9, -5.05, -24.5, 5.30)     # lowered oak-slat soffit inside the west portal (photo 1)
L_CEIL_RECTS = [(L_XW, -24.5, -5.05, -20.075), (L_XW, -27.81, -13.837, -24.5),
                (-13.837, -30.585, -8.6, -24.5), (-8.6, -30.585, -5.05, -29.9)]
LW_OPP = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}

MATDEF['lounge_carpet'] = lambda n: mat_plain(n, (0.30, 0.28, 0.25), 0.95, noise=0.1)
MATDEF['wall_yellow'] = lambda n: mat_plain(n, (0.66, 0.40, 0.03), 0.8)
MATDEF['wall_sage'] = lambda n: mat_plain(n, (0.47, 0.48, 0.34), 0.8)
MATDEF['tile_ceiling'] = lambda n: mat_plain(n, (0.80, 0.80, 0.78), 0.9, noise=0.06)
MATDEF['tbar'] = lambda n: mat_plain(n, (0.88, 0.88, 0.86), 0.5)
MATDEF['drum_yellow'] = lambda n: mat_plain(n, (0.92, 0.62, 0.04), 0.5, emit=(1.0, 0.72, 0.18), estr=0.8)
MATDEF['booth_white'] = lambda n: mat_plain(n, (0.86, 0.86, 0.84), 0.5)
MATDEF['sofa_brown'] = lambda n: mat_plain(n, (0.30, 0.20, 0.13), 0.9, noise=0.05)
MATDEF['seat_greydark'] = lambda n: mat_plain(n, (0.22, 0.22, 0.23), 0.9, noise=0.05)
MATDEF['cube_green'] = lambda n: mat_plain(n, (0.42, 0.78, 0.14), 0.7)
MATDEF['cube_orange'] = lambda n: mat_plain(n, (0.95, 0.38, 0.06), 0.7)
MATDEF['poster_orange'] = lambda n: mat_plain(n, (0.90, 0.42, 0.08), 0.7)
MATDEF['poster_red'] = lambda n: mat_plain(n, (0.62, 0.06, 0.05), 0.7)
MATDEF['print_paper'] = lambda n: mat_plain(n, (0.86, 0.84, 0.76), 0.7)
MATDEF['desk_dark'] = lambda n: mat_plain(n, (0.20, 0.17, 0.14), 0.5)
MATDEF['column_grey'] = lambda n: mat_plain(n, (0.52, 0.50, 0.46), 0.8)
_LW_TILES = (('cyan', (0.10, 0.50, 0.72)), ('grey', (0.62, 0.64, 0.64)), ('orange', (0.92, 0.42, 0.05)),
             ('lime', (0.45, 0.78, 0.10)), ('teal', (0.04, 0.52, 0.42)), ('pink', (0.88, 0.30, 0.45)))
for _lw_k, _lw_c in _LW_TILES:
    MATDEF['ptile_' + _lw_k] = (lambda c: (lambda n: mat_plain(n, c, 0.6)))(_lw_c)
# element tiles of the print, rows top to bottom, read left to right (photo 3): C H Es / Mg I S / Ti Ra Y
PRINT_TILES = [('C', 'cyan'), ('H', 'grey'), ('Es', 'orange'), ('Mg', 'lime'), ('I', 'teal'), ('S', 'teal'),
               ('Ti', 'pink'), ('Ra', 'lime'), ('Y', 'pink')]


def lw_bar_stool(acc, x, y, zf):
    acc.cyl(x, y, zf, zf + 0.02, 0.20, 'steel', 12)
    acc.cyl(x, y, zf + 0.02, zf + 0.72, 0.025, 'steel', 6, cap=False)
    acc.cyl(x, y, zf + 0.30, zf + 0.32, 0.16, 'steel', 12, cap=False)          # foot ring
    acc.cyl(x, y, zf + 0.72, zf + 0.78, 0.19, 'stool', 14)


def lw_round_table(acc, x, y, zf, chairs=()):
    """Round beige table on a chrome pedestal (photo 3) with lime side chairs on the given sides."""
    acc.cyl(x, y, zf + 0.72, zf + 0.75, 0.40, 'counter_stone', 20)
    acc.cyl(x, y, zf + 0.02, zf + 0.72, 0.035, 'steel', 8, cap=False)
    acc.cyl(x, y, zf, zf + 0.02, 0.24, 'steel', 12)
    for f in chairs:
        dx, dy = FACING[f]
        chair(acc, acc, acc, x + 0.62 * dx, y + 0.62 * dy, LW_OPP[f], zf, 'accent_green')


def lw_drum(acc, x, y, zf, ztop):
    """Yellow drum pendant (photos 1 and 3): shade, glowing diffuser underneath, cord to the ceiling."""
    acc.cyl(x, y, zf + 1.90, zf + 2.06, 0.18, 'drum_yellow', 20)
    acc.cyl(x, y, zf + 1.894, zf + 1.90, 0.165, 'pendant_glow', 16)
    acc.cyl(x, y, zf + 2.06, ztop, 0.004, 'steel', 4, cap=False)


def lw_disc(acc, face, uc, zc, d, r, mat, n=16):
    face.polyuz(acc, [(uc + r * math.cos(2.0 * math.pi * k / n), zc + r * math.sin(2.0 * math.pi * k / n))
                      for k in range(n)], d, mat)


def lw_print(acc, zf):
    """Framed 3x3 element-tile print on the sage return wall (photos 1 and 3)."""
    f = Face('x', L_X0, 1)
    uc, zc = -29.25, zf + 1.70
    f.box(acc, uc - 0.28, uc + 0.28, 0.0, 0.03, zc - 0.43, zc + 0.43, 'frame')
    f.box(acc, uc - 0.25, uc + 0.25, 0.03, 0.032, zc - 0.40, zc + 0.40, 'print_paper')
    for k, (sym, col) in enumerate(PRINT_TILES):
        i, j = divmod(k, 3)
        u, z = uc + (j - 1) * 0.112, zc - 0.05 + (1 - i) * 0.112
        f.box(acc, u - 0.052, u + 0.052, 0.032, 0.034, z - 0.052, z + 0.052, 'ptile_' + col)
        text_in_frame(acc, sym, (L_X0 + 0.0345, u, z), (0, 1, 0), (0, 0, 1), 0.05, 'frame', 'sans', 0.001)


def lw_poster(acc, face, uc, zc, w, h, mat, ring=None):
    face.box(acc, uc - w / 2.0, uc + w / 2.0, 0.0, 0.012, zc - h / 2.0, zc + h / 2.0, mat)
    if ring:
        lw_disc(acc, face, uc, zc + 0.06, 0.013, 0.19, ring)
        lw_disc(acc, face, uc, zc + 0.06, 0.014, 0.11, 'print_paper')
    else:
        face.box(acc, uc - w / 2.0 + 0.05, uc + w / 2.0 - 0.05, 0.012, 0.014, zc + h / 2.0 - 0.18,
                 zc + h / 2.0 - 0.06, 'label_white')


def lw_finishes(fin, lt, zf):
    cz = L_CEIL
    # carpet over the vinyl in both parts of the room (the S2_2 / S2_3 partition is omitted, p6a)
    fin.box(L_X0, L_YS, zf, L_X1, L_YN, zf + 0.008, 'lounge_carpet')
    fin.box(L_XW, L_YW, zf, L_X0, L_YN, zf + 0.008, 'lounge_carpet')
    # paint: yellow between the south windows and on the corridor wall, sage return and west walls
    Face('y', L_YS, 1).box(fin, -11.60, -7.40, 0.0, 0.006, zf + 0.008, cz, 'wall_yellow')
    Face('x', L_X0, 1).box(fin, L_YS, L_YW, 0.0, 0.006, zf + 0.008, cz, 'wall_sage')
    ww, wd = Face('x', L_XW, 1), []
    for (ax, c, a, b, ents) in lines_of(2):
        if ax == 'x' and abs(c + PT / 2.0 - L_XW) < 0.01:      # partition centre line c, east face L_XW
            wd += [(e[0] - 0.06, e[1] + 0.06) for e in ents]
    for (u0, u1) in free_iv(L_YW, L_YN, wd):
        ww.box(fin, u0, u1, 0.0, 0.006, zf + 0.008, cz, 'wall_sage')
    for (u0, u1) in wd:
        ww.box(fin, u0, u1, 0.0, 0.006, zf + DOOR_H + 0.06, cz, 'wall_sage')
    cw = Face('y', L_YN, -1)
    doors = []
    for (ax, c, a, b, ents) in lines_of(2):
        if ax == 'y' and abs(c - L_YN) < 0.13:
            doors += [(e[0] - 0.06, e[1] + 0.06) for e in ents if e[1] > L_XW and e[0] < L_X1]
    for (u0, u1) in free_iv(L_XW, L_X1, doors):
        cw.box(fin, u0, u1, 0.0, 0.006, zf + 0.10, cz, 'wall_yellow')
    for (u0, u1) in doors:
        cw.box(fin, max(u0, L_XW), min(u1, L_X1), 0.0, 0.006, zf + DOOR_H + 0.06, cz, 'wall_yellow')
    # acoustic tile ceiling on a 0.6 m T-bar grid, around the lowered soffit
    for (x0, y0, x1, y1) in L_CEIL_RECTS:
        fin.box(x0, y0, cz, x1, y1, cz + 0.02, 'tile_ceiling')
        for k in range(int(math.ceil(x0 / 0.6)), int(math.floor(x1 / 0.6)) + 1):
            if x0 + 0.05 < k * 0.6 < x1 - 0.05:
                fin.box(k * 0.6 - 0.012, y0, cz - 0.006, k * 0.6 + 0.012, y1, cz, 'tbar')
        for k in range(int(math.ceil(y0 / 0.6)), int(math.floor(y1 / 0.6)) + 1):
            if y0 + 0.05 < k * 0.6 < y1 - 0.05:
                fin.box(x0, k * 0.6 - 0.012, cz - 0.006, x1, k * 0.6 + 0.012, cz, 'tbar')
    # soffit inside the portal: E-W oak slats on a dark backing over its south part, two linear lights
    sx0, sy0, sx1, sy1, sz = SOFFIT
    fin.box(sx0, sy0, sz, sx1, sy1, cz + 0.02, 'ceiling')
    fin.box(sx0, sy0, sz - 0.002, sx1, -27.35, sz, 'frame')
    y = sy0 + 0.03
    while y + 0.045 < -27.4:
        fin.box(sx0 + 0.02, y, sz - 0.035, sx1 - 0.02, y + 0.045, sz - 0.002, 'oak')
        y += 0.065
    for yl in (-26.55, -25.3):
        lt.poly([(sx0 + 0.3, yl - 0.05, sz - 0.003), (sx1 - 0.3, yl - 0.05, sz - 0.003),
                 (sx1 - 0.3, yl + 0.05, sz - 0.003), (sx0 + 0.3, yl + 0.05, sz - 0.003)], 'strip_light', (0, 0, -1))
    # recessed gypsum soffit with four downlights over the N-S high counter (interior_layout.md:108-110)
    fin.box(-17.5, -27.5, cz - 0.35, -15.5, -23.0, cz - 0.001, 'ceiling')
    for y in (-26.6, -25.6, -24.6, -23.6):
        lt.cyl(-16.5, y, cz - 0.354, cz - 0.35, 0.08, 'pendant_glow', 16)
    # pier by the portal's north end: white south face, grey east face with a framed dark poster (photo 1)
    fin.box(-7.2, -24.5, zf, -6.0, -24.0, cz, 'plaster')
    fin.box(-6.0, -24.5, zf + 0.008, -5.995, -24.0, cz, 'column_grey')
    fin.box(-5.995, -24.45, zf + 1.40, -5.985, -24.05, zf + 2.10, 'frame')
    fin.box(-5.985, -24.42, zf + 1.43, -5.983, -24.08, zf + 2.07, 'display_blue')
    lw_disc(fin, Face('x', -5.983, 1), -24.25, zf + 1.85, 0.001, 0.09, 'label_white')
    # suspended N-S linear lights (photo 3), hung on cords from the tile ceiling
    for (x, spans) in ((-12.4, ((-29.7, -27.3), (-26.7, -24.3), (-23.7, -21.3))),
                       (-9.6, ((-29.4, -27.0), (-26.7, -24.3), (-23.7, -21.3))),
                       (-19.0, ((-27.3, -24.9), (-24.3, -21.9)))):
        for (y0, y1) in spans:
            lt.box(x - 0.035, y0, zf + 2.50, x + 0.035, y1, zf + 2.56, 'tbar')
            lt.poly([(x - 0.03, y0 + 0.02, zf + 2.499), (x + 0.03, y0 + 0.02, zf + 2.499),
                     (x + 0.03, y1 - 0.02, zf + 2.499), (x - 0.03, y1 - 0.02, zf + 2.499)], 'strip_light',
                    (0, 0, -1))
            for yc in (y0 + 0.15, y1 - 0.15):
                lt.cyl(x, yc, zf + 2.56, cz - 0.006, 0.004, 'steel', 4, cap=False)


def lw_furniture(fu, lt, art, zf):
    sz = SOFFIT[4]
    # study counter behind the reeded west parapet, bar stools, three drum pendants over it (photo 1)
    fu.box(-5.70, -29.85, zf + 1.02, -5.05, -24.15, zf + 1.06, 'counter_stone')
    fu.box(-5.66, -29.85, zf + 0.80, -5.63, -24.15, zf + 1.02, 'oak')
    for yp in (-29.75, -27.0, -24.25):
        fu.box(-5.62, yp - 0.02, zf, -5.58, yp + 0.02, zf + 1.02, 'steel')
    for y in (-29.3, -28.2, -27.1, -26.0, -24.95):
        lw_bar_stool(fu, -6.05, y, zf)
    # three drums: photo 1 seen through the m_commons camera puts them at px 200/272/355 (model 193/269/343);
    # nothing shows at a fourth position y -28.85 (it would hang in front of the element print)
    for y in (-27.98, -27.11, -26.24):
        lw_drum(lt, -5.6, y, zf, sz - 0.035)
    # N-S high counter in the wing under its gypsum soffit (photo 3; interior_layout.md:108-110), stools
    fu.box(-16.8, -27.1, zf, -16.2, -23.4, zf + 1.0, 'desk')
    fu.box(-16.87, -27.15, zf + 1.0, -16.13, -23.35, zf + 1.04, 'counter_stone')
    for y in (-26.5, -25.5, -24.5):
        lw_bar_stool(fu, -17.27, y, zf)
        lw_bar_stool(fu, -15.73, y, zf)
    # booth pair by the south wall: white high-back seat with a brown cushion facing a dark grey seat
    y0, y1 = -30.35, -29.25
    fu.box(-12.40, y0, zf, -12.28, y1, zf + 1.40, 'booth_white')
    for (ya, yb) in ((y0, y0 + 0.05), (y1 - 0.05, y1)):
        fu.box(-12.40, ya, zf, -11.76, yb, zf + 1.20, 'booth_white')
    fu.box(-12.28, y0 + 0.05, zf, -11.80, y1 - 0.05, zf + 0.40, 'booth_white')
    fu.box(-12.28, y0 + 0.06, zf + 0.40, -11.78, y1 - 0.06, zf + 0.48, 'sofa_brown')
    fu.box(-12.28, y0 + 0.06, zf + 0.55, -12.20, y1 - 0.06, zf + 1.05, 'sofa_brown')
    fu.box(-11.74, y0 + 0.10, zf + 0.72, -11.16, y1 - 0.10, zf + 0.75, 'oak')
    fu.cyl(-11.45, (y0 + y1) / 2.0, zf + 0.02, zf + 0.72, 0.03, 'steel', 8, cap=False)
    fu.cyl(-11.45, (y0 + y1) / 2.0, zf, zf + 0.02, 0.22, 'steel', 12)
    fu.box(-10.62, y0, zf, -10.50, y1, zf + 1.00, 'seat_greydark')
    fu.box(-11.12, y0 + 0.03, zf, -10.62, y1 - 0.03, zf + 0.46, 'seat_greydark')
    # long study table, dark top in an oak edge, lime chairs on the north side and the east end
    fu.box(-10.9, -28.6, zf + 0.70, -9.3, -27.8, zf + 0.735, 'oak')
    fu.box(-10.86, -28.56, zf + 0.735, -9.34, -27.84, zf + 0.74, 'desk_dark')
    for (lx, ly) in ((-10.84, -28.54), (-9.40, -28.54), (-10.84, -27.90), (-9.40, -27.90)):
        fu.box(lx, ly, zf, lx + 0.04, ly + 0.04, zf + 0.70, 'steel')
    for x in (-10.5, -9.7):
        chair(fu, fu, fu, x, -27.18, 'S', zf, 'accent_green')
    chair(fu, fu, fu, -8.68, -28.2, 'W', zf, 'accent_green')
    # round tables with lime chairs
    for (x, y, ch) in ((-11.75, -28.65, 'WN'), (-12.3, -25.0, 'WEN'), (-10.5, -25.1, 'NES'),
                       (-10.65, -21.25, 'WE'), (-16.9, -21.45, 'WE'),
                       (-18.9, -21.45, 'WS'), (-19.25, -25.8, 'WEN')):
        lw_round_table(fu, x, y, zf, ch)
    # 281 north alcove (RESEARCH ANSWER 12f): square column ending the x -13.3 partition (p6a corridor_lines),
    # built-in bar x -11.3..-8.0, y -22.9..-22.3 with the open pass-through west of it; stools are an ESTIMATE
    fu.box(-13.5, -22.7, zf, -13.1, -22.3, L_CEIL, 'plaster')
    fu.box(-11.3, -22.85, zf, -8.075, -22.35, zf + 1.02, 'oak')
    fu.box(-11.3, -22.9, zf + 1.02, -8.075, -22.3, zf + 1.06, 'counter_stone')
    for x in (-10.5, -9.6, -8.7):
        lw_bar_stool(fu, x, -23.25, zf)
    # slatted oak bench on dark legs along the return wall, grey cushion; green and teal cubes (photo 3)
    bx0, bx1, by0, by1 = -13.79, -13.37, -28.9, -27.6
    for k in range(6):
        xs = bx0 + 0.01 + k * 0.07
        fu.box(xs, by0, zf + 0.40, xs + 0.055, by1, zf + 0.44, 'oak')
    for (lx, ly) in ((bx0 + 0.03, by0 + 0.05), (bx1 - 0.07, by0 + 0.05), (bx0 + 0.03, by1 - 0.09),
                     (bx1 - 0.07, by1 - 0.09)):
        fu.box(lx, ly, zf, lx + 0.04, ly + 0.04, zf + 0.40, 'stool')
    fu.box(bx0 + 0.02, -28.25, zf + 0.44, bx1 - 0.02, by1 - 0.02, zf + 0.52, 'seat_greydark')
    fu.box(-13.79, -29.40, zf, -13.34, -28.95, zf + 0.45, 'cube_green')
    fu.box(-14.30, -27.62, zf, -13.90, -27.22, zf + 0.62, 'teal')
    # black cube stool on oak legs and an orange cube seat
    fu.box(-11.40, -27.55, zf + 0.14, -11.00, -27.15, zf + 0.50, 'stool')
    for (lx, ly) in ((-11.37, -27.52), (-11.06, -27.52), (-11.37, -27.21), (-11.06, -27.21)):
        fu.box(lx, ly, zf, lx + 0.03, ly + 0.03, zf + 0.14, 'oak')
    fu.box(-12.81, -26.61, zf, -12.39, -26.19, zf + 0.42, 'cube_orange')
    # art: element print on the return wall, two posters on the west wall (photo 1)
    lw_print(art, zf)
    ww = Face('x', L_XW, 1)
    lw_poster(art, ww, -26.9, zf + 1.75, 0.60, 0.85, 'poster_orange', ring='teal')
    lw_poster(art, ww, -25.3, zf + 1.75, 0.60, 0.85, 'poster_red')


def build_commons_west(B):
    zf = FFL[2]
    fin, lt = B('WTHR2_281_Lounge_Finishes'), B('WTHR2_281_Lounge_Lights')
    fu, art = B('WTHR2_281_Lounge_Furniture'), B('WTHR2_281_Lounge_Art')
    lw_finishes(fin, lt, zf)
    lw_furniture(fu, lt, art, zf)


# ============================================================================================== p6b3
# WTHR 172 / 160 / 104 and classroom 120: 1st-floor rooms under and between the light courts (r02).
# Evidence: interior_layout.md:68-72 (positions, fronts, rows, station counts, doors) and :116 with
# sources/jwmcq_wthr104_wthr320_sheet.jpg (WTHR 104: dark grey carpeted tiers, tan theatre seats with
# brown arms, wall handrails along the side aisles, rear doors at floor level with a short stair up to
# the top tier, oak demo bench with orange end panels and a black top, wide chalkboard, wood upper wall
# band and sage acoustic panels). ESTIMATES (deviations.md B7): row pitch and rise (rows start at FFL1:
# no geometry below grade, brief 1.5), aisle widths, door pockets, the furring that brings the walls
# out to the court walls above, 172 / 160 / 120 finishes.

MATDEF['carpet_grey'] = lambda n: mat_plain(n, (0.16, 0.16, 0.17), 0.95, noise=0.08)
MATDEF['seat_tan'] = lambda n: mat_plain(n, (0.55, 0.42, 0.27), 0.8, noise=0.05)
MATDEF['seat_arm'] = lambda n: mat_plain(n, (0.22, 0.11, 0.08), 0.5)
MATDEF['bench_orange'] = lambda n: mat_plain(n, (0.80, 0.33, 0.05), 0.45)
MATDEF['acoustic_sage'] = lambda n: mat_plain(n, (0.42, 0.46, 0.40), 0.9, noise=0.04)

LR_Z1 = 2.25                      # slab underside = foot of the W / E court walls (p5 COURT_WALL_Z0)
LR_RAIL_DROP = 0.39               # guard rail beside a door pocket where the floor next to it is >= 0.4 m higher


def lr_dedupe(vals):
    out = []
    for v in sorted(vals):
        if not out or v - out[-1] > 1e-4:
            out.append(v)
    return out


class LRFrame:
    """Raked room: u runs along the front wall, d from the front wall (line c) into the room.
    pockets: (u0, u1, d0, d1, step axis 'u'|'d', +1 if the door is on the low side, top z, steps,
    landing at FFL1, seat margin) = a door at floor level and a short stair up to the tiers."""

    def __init__(self, front, c, u0, u1, dfront, dback, pitch, nrow, rise, runs, sp, maxp):
        self.ax = 'y' if front == 'N' else 'x'
        self.c, self.u0, self.u1, self.dfront, self.dback = c, u0, u1, dfront, dback
        self.pitch, self.nrow, self.rise, self.runs, self.sp, self.maxp = pitch, nrow, rise, runs, sp, maxp
        self.zf = FFL[1]
        self.pockets = []

    def xy(self, u, d):
        return (u, self.c - d) if self.ax == 'y' else (self.c - d, u)

    def box(self, acc, u0, u1, d0, d1, z0, z1, mat):
        xa, ya = self.xy(u0, d0)
        xb, yb = self.xy(u1, d1)
        acc.box(xa, ya, z0, xb, yb, z1, mat)

    def beam(self, acc, a, b, w, h, mat):
        """a, b = (u, d, z)."""
        acc.beam(self.xy(a[0], a[1]) + (a[2],), self.xy(b[0], b[1]) + (b[2],), w, h, mat)

    def row_d(self, k):
        return self.dfront + self.pitch * k

    def row_z(self, k):
        return self.zf + self.rise * k

    def rake_z(self, d):
        if d < self.dfront:
            return self.zf
        return self.row_z(min(self.nrow - 1, int((d - self.dfront) / self.pitch + 1e-9)))

    def steps(self, p):
        """Riser positions of pocket p along its step axis, from the door side."""
        lo, hi = (p[0], p[1]) if p[4] == 'u' else (p[2], p[3])
        tr = (hi - lo - p[8]) / p[7]
        if p[5] > 0:
            return [lo + p[8] + j * tr for j in range(p[7])]
        return [hi - p[8] - j * tr for j in range(p[7])]

    def level(self, u, d):
        for p in self.pockets:
            if p[0] <= u <= p[1] and p[2] <= d <= p[3]:
                t = u if p[4] == 'u' else d
                i = sum(1 for cv in self.steps(p) if (t > cv if p[5] > 0 else t < cv))
                return self.zf + i * (p[6] - self.zf) / p[7]
        return self.rake_z(d)

    def breaks(self):
        us, ds = {self.u0, self.u1}, {0.0, self.dback, self.dfront}
        ds.update(self.row_d(k) for k in range(1, self.nrow))
        for p in self.pockets:
            us.update(p[0:2])
            ds.update(p[2:4])
            (us if p[4] == 'u' else ds).update(self.steps(p))
        return lr_dedupe(us), lr_dedupe(ds)


def lr_tiers(acc, F):
    """Carpeted tiers and pocket stairs: a height field of boxes standing on the 1st floor."""
    F.box(acc, F.u0, F.u1, 0.0, F.dback, F.zf, F.zf + 0.004, 'carpet_grey')
    us, ds = F.breaks()
    for d0, d1 in zip(ds, ds[1:]):
        dm, run = (d0 + d1) / 2.0, None
        for u0, u1 in zip(us, us[1:]):
            z = F.level((u0 + u1) / 2.0, dm)
            if run is not None and abs(run[1] - z) < 1e-6:
                continue
            if run is not None and run[1] > F.zf + 0.01:
                F.box(acc, run[0], u0, d0, d1, F.zf, run[1], 'carpet_grey')
            run = (u0, z)
        if run[1] > F.zf + 0.01:
            F.box(acc, run[0], us[-1], d0, d1, F.zf, run[1], 'carpet_grey')


def lr_post(acc, F, u, d, z0, z1):
    F.box(acc, u - 0.02, u + 0.02, d - 0.02, d + 0.02, z0, z1, 'steel')


def lr_pocket_rails(acc, F):
    """Guard rails along the sides of each door pocket where the floor beside it stands higher."""
    us, ds = F.breaks()
    for p in F.pockets:
        if p[4] == 'u':
            edges, ts = (('d', p[2], -1), ('d', p[3], 1)), [t for t in us if p[0] - 1e-6 <= t <= p[1] + 1e-6]
        else:
            edges, ts = (('u', p[0], -1), ('u', p[1], 1)), [t for t in ds if p[2] - 1e-6 <= t <= p[3] + 1e-6]
        for (kind, val, s) in edges:
            walls = (F.u0, F.u1) if kind == 'u' else (0.0, F.dback)
            if min(abs(val - w) for w in walls) < 1e-6:
                continue                                  # this side of the pocket is a wall
            segs = []
            for t0, t1 in zip(ts, ts[1:]):
                tm = (t0 + t1) / 2.0
                if kind == 'd':
                    zi, zo = F.level(tm, val - 0.01 * s), F.level(tm, val + 0.01 * s)
                else:
                    zi, zo = F.level(val - 0.01 * s, tm), F.level(val + 0.01 * s, tm)
                if zo - zi < LR_RAIL_DROP:
                    continue
                if segs and abs(segs[-1][1] - t0) < 1e-6 and abs(segs[-1][2] - zo) < 1e-6:
                    segs[-1][1] = t1
                else:
                    segs.append([t0, t1, zo])
            o = val + 0.05 * s
            for (t0, t1, zo) in segs:
                if kind == 'd':
                    F.beam(acc, (t0, o, zo + 0.9), (t1, o, zo + 0.9), 0.05, 0.05, 'steel')
                    for t in (t0 + 0.03, t1 - 0.03):
                        lr_post(acc, F, t, o, zo, zo + 0.9)
                else:
                    F.beam(acc, (o, t0, zo + 0.9), (o, t1, zo + 0.9), 0.05, 0.05, 'steel')
                    for t in (t0 + 0.03, t1 - 0.03):
                        lr_post(acc, F, o, t, zo, zo + 0.9)


def lr_wall_rail(acc, F, uw, s, k0, k1):
    """Handrail on brackets along a side-aisle wall over rows k0..k1 (104 photos jw_purdue_1_3 / 1_7)."""
    pts = [(uw + 0.07 * s, F.row_d(k) + F.pitch / 2.0, F.row_z(k) + 0.9) for k in range(k0, k1 + 1)]
    for a, b in zip(pts, pts[1:]):
        F.beam(acc, a, b, 0.045, 0.045, 'steel')
    for (u, d, z) in pts:
        F.box(acc, min(uw, u), max(uw, u), d - 0.02, d + 0.02, z - 0.05, z - 0.02, 'steel')


def lr_seats(acc, F):
    """Theatre seats per row and run (centred, at most maxp[k]); returns the seat count."""
    cnt, hw = 0, min(0.23, F.sp / 2.0 - 0.035)
    for k in range(F.nrow):
        z, vb = F.row_z(k), F.row_d(k) + F.pitch
        dm = vb - F.pitch / 2.0
        blocks = [(p[0] - p[9], p[1] + p[9]) for p in F.pockets if p[2] <= dm <= p[3]]
        for (ra, rb) in F.runs:
            for (a, b) in free_iv(ra, rb, blocks):
                m = min(F.maxp[k], int((b - a) / F.sp + 1e-6))
                if m < 1:
                    continue
                u0 = (a + b) / 2.0 - m * F.sp / 2.0
                for j in range(m):
                    uc = u0 + F.sp * (j + 0.5)
                    # Contoured upholstered lecture theatre seat with sculpted lumbar back, wood shell & dark rail
                    F.box(acc, uc - hw, uc + hw, vb - 0.58, vb - 0.18, z + 0.40, z + 0.48, 'seat_tan')
                    F.box(acc, uc - hw + 0.01, uc + hw - 0.01, vb - 0.21, vb - 0.12, z + 0.46, z + 0.72, 'seat_tan')
                    F.box(acc, uc - hw + 0.015, uc + hw - 0.015, vb - 0.17, vb - 0.09, z + 0.72, z + 0.96, 'seat_tan')
                    F.box(acc, uc - hw, uc + hw, vb - 0.12, vb - 0.075, z + 0.44, z + 0.98, 'seat_arm')  # wood shell back
                    F.box(acc, uc - hw, uc + hw, vb - 0.18, vb - 0.075, z + 0.96, z + 0.99, 'oak')       # top trim rail
                    F.box(acc, uc - hw + 0.02, uc + hw - 0.02, vb - 0.54, vb - 0.22, z + 0.36, z + 0.40, 'seat_arm')
                for j in range(m + 1):
                    ue = u0 + F.sp * j
                    if j in (0, m):                       # aisle-end standard
                        F.box(acc, ue - 0.03, ue + 0.03, vb - 0.62, vb - 0.10, z, z + 0.68, 'seat_arm')
                    else:                                 # shared armrest on a narrow standard
                        F.box(acc, ue - 0.025, ue + 0.025, vb - 0.58, vb - 0.12, z + 0.62, z + 0.67, 'seat_arm')
                        F.box(acc, ue - 0.025, ue + 0.025, vb - 0.30, vb - 0.18, z, z + 0.62, 'seat_arm')
                cnt += m
    return cnt


def lr_furring(acc, x0, y0, x1, y1, face, gaps):
    """Plaster furring from FFL1 up to the court wall foot, flush with the court face; face = (axis,
    value, sign into the room). Door gaps get a lintel and a frame casing on the room side."""
    zf = FFL[1]
    ax, fv, s = face
    along_x = ax == 'y'

    def seg(a, b, z0, z1, mat, d0, d1):
        if along_x:
            acc.box(a, d0, z0, b, d1, z1, mat)
        else:
            acc.box(d0, a, z0, d1, b, z1, mat)

    lo, hi = (x0, x1) if along_x else (y0, y1)
    t0, t1 = (y0, y1) if along_x else (x0, x1)
    for (a, b) in free_iv(lo, hi, gaps):
        seg(a, b, zf, LR_Z1, 'plaster', t0, t1)
    for (g0, g1) in gaps:
        seg(g0, g1, zf + DOOR_H, LR_Z1, 'plaster', t0, t1)
        for (a, b, z0, z1) in ((g0 - 0.06, g0, zf, zf + DOOR_H + 0.06), (g1, g1 + 0.06, zf, zf + DOOR_H + 0.06),
                               (g0, g1, zf + DOOR_H, zf + DOOR_H + 0.06)):
            seg(a, b, z0, z1, 'frame', fv, fv + 0.025 * s)


def lr_front(acc, F, board, bench, bmat):
    """Chalkboard with chalk rail on the front wall and the demonstration bench (104: jw_purdue_1_1 / 1_2)."""
    zf = F.zf
    b0, b1 = board
    F.box(acc, b0, b1, 0.0, 0.03, zf + 0.9, zf + 2.15, 'chalkboard')
    F.box(acc, b0 - 0.1, b1 + 0.1, 0.0, 0.10, zf + 0.86, zf + 0.90, 'oak')
    u0, u1, d0, d1 = bench
    F.box(acc, u0, u1, d0 + 0.05, d1 - 0.05, zf, zf + 0.10, 'base_dark')
    F.box(acc, u0, u1, d0, d1, zf + 0.10, zf + 0.86, bmat)
    e = 0.0
    if bmat == 'oak':                                     # orange end panels (104 photos)
        e = 0.04
        F.box(acc, u0 - e, u0, d0 - 0.01, d1 + 0.01, zf, zf + 0.86, 'bench_orange')
        F.box(acc, u1, u1 + e, d0 - 0.01, d1 + 0.01, zf, zf + 0.86, 'bench_orange')
    F.box(acc, u0 - e - 0.03, u1 + e + 0.03, d0 - 0.03, d1 + 0.03, zf + 0.86, zf + 0.90, 'phenolic')


def lr_finish104(acc, F):
    """WTHR 104 walls (jw_purdue_1_7, jw_wthr_104): wood upper band on the court walls and stepped sage
    acoustic panels above the side-aisle handrails."""
    x0, y0, x1, y1, zt = 15.0, -15.0, 26.0, -3.0, 3.12
    acc.box(x0, y0, LR_Z1, x0 + 0.02, y1, zt, 'wood_panel')
    acc.box(x1 - 0.02, y0, LR_Z1, x1, y1, zt, 'wood_panel')
    acc.box(x0 + 0.02, y0, LR_Z1, x1 - 0.02, y0 + 0.02, zt, 'wood_panel')
    acc.box(x0 + 0.02, y1 - 0.02, LR_Z1, x1 - 0.02, y1, zt, 'wood_panel')
    for k in range(F.nrow):
        za, da, db = F.row_z(k) + 1.0, F.row_d(k) + 0.03, F.row_d(k) + F.pitch - 0.03
        F.box(acc, x0, x0 + 0.025, da, db, za, za + 0.85, 'acoustic_sage')
        if not 6.2 < (da + db) / 2.0 < 8.1:               # mid-east double door
            F.box(acc, x1 - 0.025, x1, da, db, za, za + 0.85, 'acoustic_sage')


def lr_frames():
    F172 = LRFrame('N', -3.3, -26.5, -14.0, 2.5, 13.7, 0.87, 12, 0.12, [(-24.9, -14.955)], 0.765,
                   [13] * 10 + [11, 10])
    r, z = F172.row_d, F172.row_z
    F172.pockets = [(-26.5, -24.9, r(7), r(9), 'u', 1, z(7), 5, 0.2, 0.0),      # rear-west double door
                    (-26.5, -24.8, r(10), 13.7, 'd', -1, z(9), 6, 0.7, 0.3),    # rear corner doors
                    (-15.5, -14.0, r(10), 13.7, 'd', -1, z(9), 6, 0.7, 0.3)]
    F104 = LRFrame('N', -3.0, 15.0, 26.0, 2.4, 12.0, 0.95, 9, 0.12, [(16.0, 25.0)], 0.5625, [16] * 8 + [10])
    r, z = F104.row_d, F104.row_z
    F104.pockets = [(25.0, 26.0, r(4), r(6), 'u', -1, z(4), 3, 0.1, 0.0),       # mid-east double door
                    (15.0, 16.5, r(8), 12.0, 'd', -1, z(7), 5, 0.5, 0.3),       # rear doors
                    (24.6, 26.0, r(8), 12.0, 'd', -1, z(7), 5, 0.5, 0.3)]
    F160 = LRFrame('E', -16.325, -2.925, 5.675, 2.5, 10.55, 0.9, 8, 0.11, [(-2.025, 0.775), (1.975, 4.775)],
                   0.7, [4] * 8)
    F160.pockets = [(4.1, 5.675, F160.row_d(5), 10.55, 'd', -1, F160.row_z(4), 4, 1.0, 0.0)]  # rear-NW door
    return F172, F104, F160


# furring boxes (x0, y0, x1, y1, room face, door gaps) between the partitions and the court faces
LR_FUR = {
    '172': [(-26.875, -17.375, -26.5, -3.075, ('x', -26.5, 1), [(-13.5, -12.0), (-4.6, -3.6)]),
            (-26.5, -17.375, -13.7, -17.0, ('y', -17.0, 1), [(-26.1, -25.1), (-15.4, -14.4)]),
            (-14.0, -17.0, -13.7, -3.075, ('x', -14.0, -1), [(-4.4, -3.4)]),
            (-26.5, -3.3, -14.0, -3.075, ('y', -3.3, -1), [])],
    '104': [(14.7, -15.45, 15.0, -2.55, ('x', 15.0, 1), []),
            (26.0, -15.45, 26.375, -2.55, ('x', 26.0, -1), [(-10.75, -9.25), (-4.1, -3.1)]),
            (15.0, -15.45, 26.0, -15.0, ('y', -15.0, 1), [(15.2, 16.2), (24.85, 25.85)]),
            (15.0, -3.0, 26.0, -2.55, ('y', -3.0, -1), [(15.2, 16.2)])],
}


def lr_strip_1h02(B, zf):
    """Corridor strip y -17.45..-15.6 east of the lift (joins 1H02 behind WTHR 104): finishes and lights."""
    B('WTHR_InteriorFloor_1').box(12.6, -17.45, zf, 26.45, -15.6, zf + 0.004, 'terrazzo')
    B('WTHR_CeilingSlab_1').box(12.6, -17.525, CZ[1], 26.525, -15.6, CZ[1] + 0.04, 'ceiling')
    lt, z = B('WTHR_CorridorLight_F1'), CZ[1] - 0.005
    for xc in (14.6, 17.6, 20.6, 23.6):
        x0, x1, y0, y1 = xc - 0.6, xc + 0.6, -16.625, -16.475
        lt.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], 'strip_light', (0, 0, -1))
        lt.box(x0 - 0.02, y0 - 0.02, z + 0.001, x1 + 0.02, y1 + 0.02, z + 0.004, 'frame')


def build_room120(B):
    """1st-floor lecture rooms WTHR 172 / 160 / 104, classroom 120 and the 1H02 strip (name kept for p7)."""
    zf = FFL[1]
    F172, F104, F160 = lr_frames()
    rails, cnt = B('WTHR2_LectureRoom_Rails'), {}
    for key, F, board, bench, bmat in (('172', F172, (-24.5, -16.0), (-22.05, -18.45, 0.9, 1.7), 'casework'),
                                       ('104', F104, (16.6, 24.4), (18.0, 23.0, 0.95, 1.75), 'oak'),
                                       ('160', F160, (-2.0, 1.85), (-1.275, 1.125, 0.9, 1.6), 'casework')):
        acc = B('WTHR2_Room' + key)
        lr_tiers(acc, F)
        lr_pocket_rails(rails, F)
        cnt[key] = lr_seats(B('WTHR2_Room%s_Seats' % key), F)
        lr_front(acc, F, board, bench, bmat)
        for (x0, y0, x1, y1, face, gaps) in LR_FUR.get(key, []):
            lr_furring(acc, x0, y0, x1, y1, face, gaps)
    lr_wall_rail(rails, F172, -26.5, 1, 0, 6)
    lr_wall_rail(rails, F172, -14.0, -1, 0, 9)
    lr_wall_rail(rails, F104, 15.0, 1, 0, 7)
    lr_wall_rail(rails, F104, 26.0, -1, 0, 3)
    lr_wall_rail(rails, F104, 26.0, -1, 6, 7)
    lr_finish104(B('WTHR2_Room104'), F104)
    acc, ch = B('WTHR2_Room120'), B('WTHR2_Room120_Chairs')
    board_wall(acc, Face('x', 19.475, 1), -1.4, 4.4, zf)
    table_room(acc, ch, [21.2 + 1.3 * k for k in range(4)], ((-1.9, 0.8), (2.6, 5.2)), zf)
    lr_strip_1h02(B, zf)
    log('lecture rooms (seats):', cnt)



# ---------------------------------------------------------------------------------------------- Mellon Library
# M. G. Mellon Library of Chemistry, 3rd floor (r02; research interior_layout.md:77-79, RESEARCH ANSWER 13h).
# 301 Main Reading Room x -4.95..13.837 behind the pavilion's 3rd-floor windows, entered by a recessed north
# double door at y -22.8 (x -0.8..1.0) from corridor 3H01; 301D West Stack Room x -20.2..-4.95 with the
# interconnecting door at y -29.2 (both in p6a corridor_lines); offices 301A and 301B/C along y -22.8..-20.2.
# Fit-out from the archival photo pbuildings:2368 (sources/earchives_wthr_interiors_sheet.jpg, bottom left):
# two-tier dark-stained glazed bookcases with multi-pane doors, a rolling ladder on an upper rail, a shallow
# coffered pale plaster ceiling, stem-hung white opal globes, long dark reading tables with wooden chairs.
# Bay counts, table count, the two pier islands' size and the 301D stack layout are ESTIMATES. The internal
# 301D stair to 482 and the 301F stack tier are not modelled (deviations.md A15).

MATDEF['lib_wood'] = lambda n: mat_plain(n, (0.15, 0.085, 0.045), 0.42, noise=0.12)
MATDEF['lib_globe'] = lambda n: mat_plain(n, (0.98, 0.96, 0.90), 0.3, emit=(1.0, 0.92, 0.76), estr=3.8)
MATDEF['lino_brown'] = lambda n: mat_plain(n, (0.29, 0.17, 0.11), 0.6, noise=0.05)
MATDEF['book_red'] = lambda n: mat_plain(n, (0.34, 0.07, 0.05), 0.7, noise=0.1)
MATDEF['book_green'] = lambda n: mat_plain(n, (0.08, 0.19, 0.11), 0.7, noise=0.1)
MATDEF['book_navy'] = lambda n: mat_plain(n, (0.07, 0.09, 0.21), 0.7, noise=0.1)
MATDEF['book_tan'] = lambda n: mat_plain(n, (0.52, 0.40, 0.24), 0.75, noise=0.1)
BOOKS = ('book_red', 'book_green', 'book_navy', 'book_tan', 'carton')

LIBRARY_ROOMS = ('S3_2', 'S3_3')                    # floor-3 lab rooms replaced by 301D and 301 (build_labs skips)
LIB_CZ, LIB_BEAM = 10.0, 0.22          # coffered ceiling plane (slab soffit CEIL[3] = 10.25) and beam depth
LIB_RECT = (-4.875, -30.585, 13.762, -22.875)       # 301 south part (partition faces, pavilion wall face)
LIB_NE = (1.075, -22.875, 13.762, -20.075)          # 301 north-east part beside the entrance recess
LIB_XB = (-1.65, 1.65, 4.95, 8.25, 11.05)           # N-S beams on the pavilion pilaster lines (p4 PIL_U)
LIB_YB = (-28.015, -25.445, -22.875)                # E-W beams (thirds of the south part, office-strip line)
LIB_TABLES = (-2.25, 1.15, 4.55, 7.95, 11.35)       # long N-S reading tables, y -29.4..-25.4
LIB_PIERS = (5.8, 11.8)                             # free-standing piers / bookcase islands at y -23.2
STACK_X = (-19.2, -17.85, -16.5, -15.15, -13.8, -12.45, -11.1, -9.75, -8.4)   # 301D ranges, y -27.3..-23.6


def lib_case_run(acc, gl, fc, u0, u1, seed, ladder_u=None):
    """Two-tier dark-stained glazed bookcase run on face fc (d grows into the room) from u0 to u1."""
    zf, D = FFL[3], 0.42
    nb = max(1, int(round((u1 - u0) / 0.95)))
    w = (u1 - u0) / nb
    fc.box(acc, u0, u1, 0.0, 0.02, zf, zf + 3.12, 'lib_wood')
    fc.box(acc, u0, u1, 0.0, D, zf, zf + 0.12, 'lib_wood')
    fc.box(acc, u0, u1, 0.0, D + 0.05, zf + 2.04, zf + 2.18, 'lib_wood')
    fc.box(acc, u0, u1, 0.0, D + 0.07, zf + 3.00, zf + 3.12, 'lib_wood')
    for i in range(nb + 1):
        u = u0 + i * w
        fc.box(acc, max(u0, u - 0.03), min(u1, u + 0.03), 0.0, D, zf + 0.12, zf + 3.0, 'lib_wood')
    k = seed
    for i in range(nb):
        a, b = u0 + i * w + 0.03, u0 + (i + 1) * w - 0.03
        for (t0, t1, nr) in ((0.12, 2.04, 5), (2.18, 3.00, 2)):
            hs = (t1 - t0) / nr
            for j in range(nr):
                z = zf + t0 + j * hs
                if j:
                    fc.box(acc, a, b, 0.02, D - 0.04, z, z + 0.02, 'lib_wood')
                u = a + 0.01
                while u < b - 0.08:
                    k = (k * 37 + 11) % 1000
                    bw = min(0.10 + (k % 5) * 0.05, b - 0.01 - u)
                    bh = min(hs - 0.06, 0.20 + (k % 4) * 0.035)
                    fc.box(acc, u, u + bw, 0.04, 0.30 - (k % 3) * 0.03, z + 0.02, z + 0.02 + bh, BOOKS[k % 5])
                    u += bw + (0.005 if k % 7 else 0.06)
            zd0, zd1 = zf + t0 + 0.01, zf + t1 - 0.01
            for (p, q) in ((a, (a + b) / 2.0), ((a + b) / 2.0, b)):
                fc.quad(gl, p, q, zd0, zd1, D - 0.02, 'glass')
                fc.box(acc, p, p + 0.045, D - 0.035, D - 0.005, zd0, zd1, 'lib_wood')
                fc.box(acc, q - 0.045, q, D - 0.035, D - 0.005, zd0, zd1, 'lib_wood')
                fc.box(acc, p, q, D - 0.035, D - 0.005, zd0, zd0 + 0.05, 'lib_wood')
                fc.box(acc, p, q, D - 0.035, D - 0.005, zd1 - 0.05, zd1, 'lib_wood')
                m = (p + q) / 2.0
                fc.box(acc, m - 0.008, m + 0.008, D - 0.03, D - 0.01, zd0, zd1, 'lib_wood')
                for r in range(1, nr):
                    zm = zf + t0 + r * hs
                    fc.box(acc, p, q, D - 0.03, D - 0.01, zm - 0.008, zm + 0.008, 'lib_wood')
    if ladder_u is None:
        return
    # brass rail on brackets and a rolling ladder hooked over it (photo)
    fc.box(acc, u0 + 0.05, u1 - 0.05, D + 0.10, D + 0.13, zf + 2.86, zf + 2.89, 'bronze')
    for i in range(nb + 1):
        u = min(max(u0 + i * w, u0 + 0.05), u1 - 0.05)
        fc.box(acc, u - 0.015, u + 0.015, D, D + 0.13, zf + 2.85, zf + 2.90, 'bronze')
    for s in (-0.22, 0.22):
        acc.beam(fc.p(ladder_u + s, D + 0.95, zf), fc.p(ladder_u + s, D + 0.14, zf + 2.92), 0.05, 0.07, 'lib_wood')
    for r in range(1, 10):
        t = r / 10.0
        d, z = D + 0.95 - 0.81 * t, zf + 2.92 * t
        fc.box(acc, ladder_u - 0.22, ladder_u + 0.22, d - 0.02, d + 0.02, z - 0.015, z + 0.015, 'lib_wood')


def lib_chair(acc, cx, cy, facing, zf):
    """Wooden side chair; facing is the direction the sitter looks."""
    h = 0.21
    acc.box(cx - h, cy - h, zf + 0.44, cx + h, cy + h, zf + 0.48, 'lib_wood')
    for (lx, ly) in ((cx - h + 0.02, cy - h + 0.02), (cx + h - 0.055, cy - h + 0.02),
                     (cx - h + 0.02, cy + h - 0.055), (cx + h - 0.055, cy + h - 0.055)):
        acc.box(lx, ly, zf, lx + 0.035, ly + 0.035, zf + 0.44, 'lib_wood')
    bx, by = {'E': (-1, 0), 'W': (1, 0), 'N': (0, -1), 'S': (0, 1)}[facing]
    if bx:
        x0 = cx + bx * (h - 0.02)
        for yy in (cy - h + 0.02, cy + h - 0.02):
            acc.box(x0 - 0.018, yy - 0.018, zf + 0.48, x0 + 0.018, yy + 0.018, zf + 0.92, 'lib_wood')
        acc.box(x0 - 0.015, cy - h + 0.02, zf + 0.82, x0 + 0.015, cy + h - 0.02, zf + 0.92, 'lib_wood')
        acc.box(x0 - 0.01, cy - 0.05, zf + 0.48, x0 + 0.01, cy + 0.05, zf + 0.82, 'lib_wood')
    else:
        y0 = cy + by * (h - 0.02)
        for xx in (cx - h + 0.02, cx + h - 0.02):
            acc.box(xx - 0.018, y0 - 0.018, zf + 0.48, xx + 0.018, y0 + 0.018, zf + 0.92, 'lib_wood')
        acc.box(cx - h + 0.02, y0 - 0.015, zf + 0.82, cx + h - 0.02, y0 + 0.015, zf + 0.92, 'lib_wood')
        acc.box(cx - 0.05, y0 - 0.01, zf + 0.48, cx + 0.05, y0 + 0.01, zf + 0.82, 'lib_wood')


def lib_table(acc, x0, y0, x1, y1, zf):
    """Long dark-wood reading table: top, apron boards, six square legs."""
    acc.box(x0, y0, zf + 0.72, x1, y1, zf + 0.77, 'lib_wood')
    acc.box(x0 + 0.06, y0 + 0.06, zf + 0.60, x0 + 0.09, y1 - 0.06, zf + 0.72, 'lib_wood')
    acc.box(x1 - 0.09, y0 + 0.06, zf + 0.60, x1 - 0.06, y1 - 0.06, zf + 0.72, 'lib_wood')
    acc.box(x0 + 0.06, y0 + 0.06, zf + 0.60, x1 - 0.06, y0 + 0.09, zf + 0.72, 'lib_wood')
    acc.box(x0 + 0.06, y1 - 0.09, zf + 0.60, x1 - 0.06, y1 - 0.06, zf + 0.72, 'lib_wood')
    long_x = (x1 - x0) >= (y1 - y0)
    mids = ((x0 + x1) / 2.0,) if long_x else ((y0 + y1) / 2.0,)
    pts = [(x0 + 0.06, y0 + 0.06), (x1 - 0.14, y0 + 0.06), (x0 + 0.06, y1 - 0.14), (x1 - 0.14, y1 - 0.14)]
    for m in mids:
        pts += [(m - 0.04, y0 + 0.06), (m - 0.04, y1 - 0.14)] if long_x else [(x0 + 0.06, m - 0.04), (x1 - 0.14, m - 0.04)]
    for (lx, ly) in pts:
        acc.box(lx, ly, zf, lx + 0.08, ly + 0.08, zf + 0.72, 'lib_wood')


def lib_stack_range(acc, x, y0, y1, zf, seed):
    """Double-faced steel book stack range running N-S, 0.5 m deep and 2.25 m high (301D)."""
    H, hd = 2.25, 0.25
    nsec = max(1, int(round((y1 - y0) / 0.92)))
    s = (y1 - y0) / nsec
    for i in range(nsec + 1):
        y = y0 + i * s
        acc.box(x - hd, max(y0, y - 0.02), zf, x + hd, min(y1, y + 0.02), zf + H, 'shelf')
    acc.box(x - 0.01, y0, zf + 0.08, x + 0.01, y1, zf + H, 'shelf')
    acc.box(x - hd, y0, zf + H - 0.04, x + hd, y1, zf + H, 'shelf')
    acc.box(x - hd, y0, zf, x + hd, y1, zf + 0.08, 'shelf')
    k = seed
    for sd in (-1, 1):
        xa, xb = sorted((x + sd * 0.012, x + sd * (hd - 0.01)))
        for j in range(7):
            z = zf + 0.08 + j * 0.305
            if j:
                acc.box(xa, y0, z - 0.02, xb, y1, z, 'shelf')
            for i in range(nsec):
                ya, yb = y0 + i * s + 0.02, y0 + (i + 1) * s - 0.02
                y = ya + 0.01
                while y < yb - 0.08:
                    k = (k * 41 + 13) % 1000
                    bw = min(0.14 + (k % 5) * 0.05, yb - 0.01 - y)
                    if k % 9:
                        bx0, bx1 = sorted((x + sd * 0.03, x + sd * (0.19 + (k % 3) * 0.02)))
                        acc.box(bx0, y, z, bx1, y + bw, z + 0.18 + (k % 4) * 0.025, BOOKS[k % 5])
                    y += bw + 0.01


def lib_ceiling(acc, lt):
    """Shallow coffered pale plaster ceiling with a perimeter cornice and a stem-hung opal globe per coffer."""
    z, zb, zf = LIB_CZ, LIB_CZ - LIB_BEAM, FFL[3]
    for (x0, y0, x1, y1) in (LIB_RECT, LIB_NE):
        acc.box(x0, y0, z, x1, y1, z + 0.04, 'plaster')
    for x in LIB_XB:
        y1 = LIB_RECT[3] if x < LIB_NE[0] + 1.0 else LIB_NE[3]
        acc.box(x - 0.15, LIB_RECT[1], zb, x + 0.15, y1, z, 'plaster')
    for y in LIB_YB:
        x0 = LIB_RECT[0] if y < LIB_RECT[3] - 0.01 else LIB_NE[0]
        acc.box(x0, y - 0.15, zb, LIB_RECT[2], y + 0.15, z, 'plaster')
    zc = z - 0.14
    for (x0, y0, x1, y1) in ((-4.875, -30.585, 13.762, -30.485), (-4.875, -30.585, -4.775, -22.875),
                             (-4.875, -22.975, 1.075, -22.875), (1.075, -22.875, 1.175, -20.075),
                             (1.075, -20.175, 13.762, -20.075), (13.662, -30.585, 13.762, -20.075)):
        acc.box(x0, y0, zc, x1, y1, z, 'plaster')
    xs = [LIB_RECT[0]] + list(LIB_XB) + [LIB_RECT[2]]
    ys = [LIB_RECT[1]] + list(LIB_YB)
    cells = [(xs[i], ys[j], xs[i + 1], ys[j + 1]) for i in range(len(xs) - 1) for j in range(len(ys) - 1)]
    xn = [LIB_NE[0]] + [x for x in LIB_XB if x > LIB_NE[0] + 1.0] + [LIB_NE[2]]
    cells += [(xn[i], LIB_NE[1], xn[i + 1], LIB_NE[3]) for i in range(len(xn) - 1)]
    zg = zf + 2.75
    for (x0, y0, x1, y1) in cells:
        ix0, iy0, ix1, iy1 = x0 + 0.25, y0 + 0.25, x1 - 0.25, y1 - 0.25
        for (a, b, c, d) in ((ix0, iy0, ix1, iy0 + 0.05), (ix0, iy1 - 0.05, ix1, iy1),
                             (ix0, iy0, ix0 + 0.05, iy1), (ix1 - 0.05, iy0, ix1, iy1)):
            acc.box(a, b, z - 0.035, c, d, z, 'plaster')
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        lt.cyl(cx, cy, z - 0.03, z, 0.07, 'bronze', 12)
        lt.cyl(cx, cy, zg + 0.15, z - 0.03, 0.012, 'bronze', 6, cap=False)
        lt.cyl(cx, cy, zg + 0.13, zg + 0.19, 0.055, 'bronze', 12)
        lt.sphere(cx, cy, zg, 0.17, 'lib_globe', 12, 8)
    return len(cells)


def build_mellon_library(B):
    zf = FFL[3]
    cw, gl = B('WTHR2_Library_Casework'), B('WTHR2_Interior_Glass')
    ce, lt = B('WTHR2_Library_Ceiling'), B('WTHR2_Library_Lights')
    fu, st = B('WTHR2_Library_Furniture'), B('WTHR2_Library_Stacks')
    # 301: linoleum floor, coffered ceiling, wall bookcases (west, north, recess side, corridor side, east)
    fu.box(LIB_RECT[0], LIB_RECT[1], zf, LIB_RECT[2], LIB_RECT[3], zf + 0.006, 'lino_brown')
    fu.box(LIB_NE[0], LIB_NE[1], zf, LIB_NE[2], LIB_NE[3], zf + 0.006, 'lino_brown')
    ncof = lib_ceiling(ce, lt)
    runs = [(Face('x', -4.875, 1), -30.535, -29.82, None), (Face('x', -4.875, 1), -28.58, -22.925, -25.5),
            (Face('y', -22.875, -1), -4.455, -0.85, None), (Face('x', 1.075, 1), -22.875, -20.495, None),
            (Face('y', -20.075, -1), 1.075, 13.342, 6.4), (Face('x', 13.762, -1), -30.535, -20.495, -26.0)]
    for i, (fc, u0, u1, lad) in enumerate(runs):
        lib_case_run(cw, gl, fc, u0, u1, 11 + 5 * i, lad)
    for j, px in enumerate(LIB_PIERS):
        fu.box(px - 0.25, -23.45, zf, px + 0.25, -22.95, LIB_CZ - LIB_BEAM, 'plaster')
        lib_case_run(cw, gl, Face('y', -23.2, -1), px - 0.75, px + 0.75, 41 + j)
        lib_case_run(cw, gl, Face('y', -23.2, 1), px - 0.75, px + 0.75, 47 + j)
    for x in LIB_TABLES:
        lib_table(fu, x - 0.55, -29.4, x + 0.55, -25.4, zf)
        for y in (-28.9, -27.9, -26.9, -25.9):
            lib_chair(fu, x - 0.80, y, 'E', zf)
            lib_chair(fu, x + 0.80, y, 'W', zf)
    # entrance recess off corridor 3H01: ceiling at the corridor height with one downlight
    ce.box(-0.725, -22.725, CZ[3], 0.925, -20.075, CZ[3] + 0.04, 'ceiling')
    lt.cyl(0.1, -21.4, CZ[3] - 0.004, CZ[3], 0.09, 'pendant_glow', 16)
    # 301D: steel stack ranges, a reading table by the pavilion windows, plain troffers
    for i, x in enumerate(STACK_X):
        lib_stack_range(st, x, -27.3, -23.6, zf, 17 + 7 * i)
    lib_table(fu, -12.6, -29.45, -8.6, -28.55, zf)
    for x in (-12.1, -11.1, -10.1, -9.1):
        lib_chair(fu, x, -28.0, 'S', zf)
        lib_chair(fu, x, -30.0, 'N', zf)
    A = lab_accs(B, 3)
    for (key, rect, win) in (('301D', (-20.125, -27.81, -5.025, -22.875), True),
                             ('301Ds', (-13.762, -30.585, -5.025, -27.81), True),
                             ('301Dn', (-20.125, -22.875, -14.175, -20.075), False)):
        troffers(Room(3, key, rect, 'S', win=win, kind='none'), A[4])
    # offices 301A and 301B/C on the corridor (plain office kit)
    for (key, rect) in (('301A', (-8.125, -22.725, -0.875, -20.075)), ('301BC', (-14.025, -22.725, -8.275, -20.075))):
        fit_room(Room(3, key, rect, 'N', win=False, kind='office'), A)
    log('Mellon Library: coffers', ncof, '| bookcase runs', len(runs) + 2 * len(LIB_PIERS), '| tables',
        len(LIB_TABLES) + 1, '| stack ranges', len(STACK_X))




# ----------------------------------------------------------------------------------------------
# First-pass exterior shell to delete (every other first-pass object is kept by name)
# ----------------------------------------------------------------------------------------------

DELETE_PREFIXES = (
    'WTHR_PerimeterWall_', 'WTHR_LimestoneBase', 'WTHR_StringCourse', 'WTHR_WindowStoneJamb',
    'WTHR_WindowStoneHeadSill', 'WTHR_WindowGlass', 'WTHR_WindowSash', 'WTHR_WindowMullion',
    'WTHR_StonePilaster', 'WTHR_PilasterBase', 'WTHR_PilasterCapital', 'WTHR_MainEntry_',
    'WTHR_Chemistry', 'WTHR_EngravedName_', 'WTHR_CopperCornice', 'WTHR_CorniceMolding', 'WTHR_RoofDeck',
    'WTHR_Rooftop',   # first-pass air handlers, louvers, lids and fan cowls: no LiDAR/aerial support (C7, p5b)
    # first-pass Floor-5 lab benches/fume hoods (r04 WTHR-R03-01): Floor 5 is an open CAD column-grid attic
    # with 0 wet-lab rooms, so these 6 base objects must be deleted rather than left floating in the light courts.
    'WTHR_LabBaseCabinet_F5', 'WTHR_LabBenchTop_F5',
    'WTHR_FumeHoodBody_F5', 'WTHR_FumeHoodSash_F5', 'WTHR_FumeHoodSill_F5', 'WTHR_FumeHoodMullion_F5',
)
# first-pass objects that are handled without a Builder accumulator (moved, re-placed or relabelled)
HANDLED_SUBSTR = ('Rooftop', 'Molecular', 'CafeLabel', 'CubbyNumber', 'DisplayTitle', 'DisplaySubtitle',
                  'AssetRoot')
Z_MIN_OK = -0.621


def parse_args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser(prog='build_wetherill_laboratory_of_chemistry_second_pass')
    ap.add_argument('--base', default=BASE_DEFAULT)
    ap.add_argument('--out', default=OUT_DEFAULT)
    ap.add_argument('--no-save', action='store_true')
    return ap.parse_args(argv)


def resolve_base(base):
    if not os.path.exists(base):
        if os.path.abspath(base) == os.path.abspath(BASE_DEFAULT) and os.path.exists(OUT_DEFAULT) and \
                sha256(OUT_DEFAULT) == BASE_SHA:
            import shutil
            os.makedirs(os.path.dirname(BASE_DEFAULT), exist_ok=True)
            shutil.copy2(OUT_DEFAULT, BASE_DEFAULT)
            log('base restored from the committed first-pass asset')
        else:
            raise RuntimeError('base asset missing: ' + base)
    h = sha256(base)
    if h != BASE_SHA:
        raise RuntimeError('base SHA mismatch: %s (expected %s)' % (h, BASE_SHA))
    return base


def world_bbox(o):
    if o.type not in ('MESH', 'CURVE', 'FONT', 'SURFACE', 'META'):
        return None
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts),
            max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))


def delete_first_pass_shell(coll, root):
    dels = sorted(o.name for o in coll.all_objects if o.name.startswith(DELETE_PREFIXES))
    dset = set(dels)
    # keep the world placement of any surviving child of a deleted object
    for n in dels:
        o = bpy.data.objects.get(n)
        for ch in list(o.children) if o else []:
            if ch.name not in dset:
                mw = ch.matrix_world.copy()
                ch.parent = root
                ch.matrix_world = mw
    for n in dels:
        o = bpy.data.objects.get(n)
        if o is not None:
            bpy.data.objects.remove(o, do_unlink=True)
    log('first-pass shell objects deleted:', len(dels))
    return dset


def remove_temp_ids():
    n = 0
    for o in [o for o in bpy.data.objects if o.name.startswith('_tmp')]:
        bpy.data.objects.remove(o, do_unlink=True)
        n += 1
    for coll_ in (bpy.data.curves, bpy.data.meshes):
        for d in [d for d in coll_ if d.name.startswith('_tmp') and d.users == 0]:
            coll_.remove(d)
    log('temporary objects removed:', n)


def check_kept(first_names, deleted, B):
    missing = [n for n in first_names if n not in deleted and bpy.data.objects.get(n) is None]
    if missing:
        raise RuntimeError('first-pass objects lost: %d %s' % (len(missing), missing[:20]))
    untouched = [n for n in first_names if n not in deleted and n not in B.accs and
                 not any(s in n for s in HANDLED_SUBSTR)]
    log('first-pass objects kept:', len(first_names) - len(deleted), '| rebuilt by name:',
        len([n for n in first_names if n in B.accs]), '| untouched:', len(untouched))
    for i in range(0, len(untouched), 6):
        log('  untouched:', ', '.join(untouched[i:i + 6]))


def check_bounds(coll):
    bpy.context.view_layer.update()
    low = []
    lo = [1e9, 1e9, 1e9]
    hi = [-1e9, -1e9, -1e9]
    for o in coll.all_objects:
        bb = world_bbox(o)
        if bb is None:
            continue
        for i in range(3):
            lo[i] = min(lo[i], bb[i])
            hi[i] = max(hi[i], bb[i + 3])
        if bb[2] < Z_MIN_OK:
            low.append((o.name, round(bb[2], 3)))
    log('min z violations (< %.3f):' % Z_MIN_OK, len(low), low[:12])
    log('asset bounds: (%.2f, %.2f, %.2f) .. (%.2f, %.2f, %.2f)' % tuple(lo + hi))
    return low


def adopt_orphans(coll, root):
    n = 0
    for o in list(coll.all_objects):
        if o is root:
            continue
        if o.parent is None:
            mw = o.matrix_world.copy()
            o.parent = root
            o.matrix_world = mw
            n += 1
    for o in list(root.children_recursive):
        if len(o.users_collection) == 0:
            coll.objects.link(o)
            n += 1
    log('objects re-parented or linked:', n)


def purge():
    try:
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    except Exception as e:
        log('orphans_purge operator failed (%s); manual purge' % e)
    for _ in range(3):
        for coll_ in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.node_groups,
                      bpy.data.textures, bpy.data.images):
            for d in [d for d in coll_ if d.users == 0 and not d.use_fake_user]:
                coll_.remove(d)


def summary(coll):
    objs = list(coll.all_objects)
    meshes = {o.data for o in objs if o.type == 'MESH'}
    faces = sum(len(m.polygons) for m in meshes)
    verts = sum(len(m.vertices) for m in meshes)
    file_imgs = [i.name for i in bpy.data.images if i.source in ('FILE', 'SEQUENCE', 'MOVIE')]
    log('objects in asset collection:', len(objs), '| mesh objects:', len([o for o in objs if o.type == 'MESH']),
        '| unique meshes:', len(meshes), '| faces:', faces, '| verts:', verts)
    log('materials:', len(bpy.data.materials), '| libraries:', len(bpy.data.libraries), '| file images:',
        file_imgs)
    if len(bpy.data.libraries):
        raise RuntimeError('linked libraries present')
    if file_imgs:
        raise RuntimeError('file-based images present: %s' % file_imgs)


def main():
    args = parse_args()
    base = resolve_base(args.base)
    out = os.path.abspath(args.out)
    log('base', base)
    bpy.ops.wm.open_mainfile(filepath=base, load_ui=False)
    coll = bpy.data.collections[COLL]
    root = bpy.data.objects[ROOT]
    log('scene', bpy.context.scene.name, '| root matrix_world', [list(r) for r in root.matrix_world])
    first_names = sorted(o.name for o in coll.all_objects)
    log('first-pass objects in the asset collection:', len(first_names))
    deleted = delete_first_pass_shell(coll, root)
    B = Builder(coll, root)
    steps = [('exterior faces', lambda: build_exterior_faces(B)), ('pavilion', lambda: build_pavilion(B)),
             ('roof and courts', lambda: build_roof(B)),
             ('slabs', lambda: build_slabs(B)), ('stairs and cores', lambda: build_stairs_and_cores(B)),
             ('partitions', lambda: build_partitions(B)), ('lobby', lambda: build_lobby(B)),
             ('WTHR 200', lambda: build_hall200(B)), ('room 120', lambda: build_room120(B)),
             ('Leighty Commons', lambda: build_commons(B)), ('281 lounge', lambda: build_commons_west(B)),
             ('Mellon Library', lambda: build_mellon_library(B)),
             ('labs', lambda: build_labs(B)),
             ('ceilings and lights', lambda: build_ceilings_and_lights(B)),
             ('corridor trim', lambda: build_corridor_trim(B)), ('flush', B.flush),
             ('commons fonts', relocate_commons_fonts), ('sculpture', hang_sculpture),
             ('temporary ids', remove_temp_ids)]
    for (label, fn) in steps:
        t = time.time()
        fn()
        log('step %-20s %.1fs' % (label, time.time() - t))
    check_kept(first_names, deleted, B)
    adopt_orphans(coll, root)
    check_bounds(coll)
    purge()
    summary(coll)
    if args.no_save:
        log('--no-save: asset not written')
        return
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    log('saved', out, '| %.2f MB' % (os.path.getsize(out) / 1048576.0), '| sha256', sha256(out))


if __name__ == '__main__':
    main()
