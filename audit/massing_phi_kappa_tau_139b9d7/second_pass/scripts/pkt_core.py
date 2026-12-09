"""Core geometry, O(1) MeshBuilder, furniture & organic foliage helpers for Phi Kappa Tau (R213)."""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

# Exact FID 820 world coordinates (campus world meters, 416 N Chauncey Ave)
X_W = 588.05
X_E = 600.59
X_SE = 596.17
Y_S = 78.71
Y_STEP = 84.73
Y_N = 108.19
Y_MID = 0.5 * (Y_S + Y_N)  # 93.45

# Vertical datum (calibrated to 2018 Indiana 5-ft 3DEP LiDAR NDHM)
Z_GROUND = 0.00
Z_F1 = 1.30
Z_F2 = 4.30
Z_F3 = 7.30
Z_EAVE_W = 7.55
Z_EAVE_E = 9.85
Z_RIDGE = 11.45
X_RIDGE = 594.00
WALL_T = 0.28


def roof_z_at_x(x):
    """Exact underside-compatible outer roof height along main N-S gable."""
    if x <= X_RIDGE:
        t = (x - (X_W - 0.35)) / (X_RIDGE - (X_W - 0.35))
        return Z_EAVE_W + max(0.0, min(1.0, t)) * (Z_RIDGE - Z_EAVE_W)
    t = (x - X_RIDGE) / ((X_E + 0.35) - X_RIDGE)
    return Z_RIDGE - max(0.0, min(1.0, t)) * (Z_RIDGE - Z_EAVE_E)


class MeshBuilder:
    """True O(1) per-primitive BMesh builder supporting multi-material meshes & clean UVs."""

    def __init__(self, name, mats):
        self.name = name
        self.mats = mats
        self.mat_idx = {}
        self.mat_list = []
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def _mid(self, mat_name):
        if mat_name not in self.mat_idx:
            self.mat_idx[mat_name] = len(self.mat_list)
            self.mat_list.append(self.mats[mat_name])
        return self.mat_idx[mat_name]

    def _add_face(self, verts, mid, uvs=None):
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = mid
        if uvs is not None:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        return f

    def _box_uv(self, f, scale=1.0):
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in f.loops:
            co = lp.vert.co
            if az >= ax and az >= ay:
                lp[self.uv_layer].uv = (co.x * scale, co.y * scale)
            elif ax >= ay:
                lp[self.uv_layer].uv = (co.y * scale, co.z * scale)
            else:
                lp[self.uv_layer].uv = (co.x * scale, co.z * scale)

    def _add_hex(self, pts, mat, uv_scale=0.5):
        mid = self._mid(mat)
        vs = [self.bm.verts.new(p) for p in pts]
        quads = [
            (vs[0], vs[3], vs[2], vs[1]),
            (vs[4], vs[5], vs[6], vs[7]),
            (vs[0], vs[1], vs[5], vs[4]),
            (vs[1], vs[2], vs[6], vs[5]),
            (vs[2], vs[3], vs[7], vs[6]),
            (vs[3], vs[0], vs[4], vs[7]),
        ]
        for q in quads:
            f = self._add_face(q, mid)
            if f is not None:
                f.normal_update()
                self._box_uv(f, uv_scale)

    def box(self, x0, x1, y0, y1, z0, z1, mat, uv_scale=0.5):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        pts = [
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ]
        self._add_hex(pts, mat, uv_scale)

    def obox(self, center, dims, mat, rot_z=0.0, rot_y=0.0, rot_x=0.0, uv_scale=0.5):
        hx, hy, hz = dims[0] * 0.5, dims[1] * 0.5, dims[2] * 0.5
        R = Matrix.Rotation(rot_z, 3, 'Z') @ Matrix.Rotation(rot_y, 3, 'Y') @ Matrix.Rotation(rot_x, 3, 'X')
        c = Vector(center)
        local = [
            Vector((-hx, -hy, -hz)), Vector((hx, -hy, -hz)), Vector((hx, hy, -hz)), Vector((-hx, hy, -hz)),
            Vector((-hx, -hy, hz)), Vector((hx, -hy, hz)), Vector((hx, hy, hz)), Vector((-hx, hy, hz)),
        ]
        self._add_hex([c + R @ p for p in local], mat, uv_scale)

    def cyl(self, cx, cy, z0, z1, r, mat, segs=16, r_top=None):
        if r_top is None:
            r_top = r
        mid = self._mid(mat)
        bot = [self.bm.verts.new((cx + r * math.cos(2 * math.pi * i / segs),
                                  cy + r * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        top = [self.bm.verts.new((cx + r_top * math.cos(2 * math.pi * i / segs),
                                  cy + r_top * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self._add_face((bot[i], bot[j], top[j], top[i]), mid)
            if f:
                f.smooth = True
        self._add_face(tuple(reversed(bot)), mid)
        self._add_face(tuple(top), mid)

    def cyl_axis(self, p0, p1, r0, r1, mat, segs=16):
        v0, v1 = Vector(p0), Vector(p1)
        dv = v1 - v0
        L = dv.length
        if L < 1e-5:
            return
        z = dv / L
        ref = Vector((0, 0, 1)) if abs(z.z) < 0.9 else Vector((1, 0, 0))
        x = z.cross(ref).normalized()
        y = z.cross(x).normalized()
        mid = self._mid(mat)
        bot = [self.bm.verts.new(v0 + (x * math.cos(2 * math.pi * i / segs) + y * math.sin(2 * math.pi * i / segs)) * r0) for i in range(segs)]
        top = [self.bm.verts.new(v1 + (x * math.cos(2 * math.pi * i / segs) + y * math.sin(2 * math.pi * i / segs)) * r1) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self._add_face((bot[i], bot[j], top[j], top[i]), mid)
            if f:
                f.smooth = True
        self._add_face(tuple(reversed(bot)), mid)
        self._add_face(tuple(top), mid)

    def sphere(self, center, r, mat, segs=16, rings=10, scale_xyz=(1.0, 1.0, 1.0)):
        cx, cy, cz = center
        sx, sy, sz = scale_xyz
        mid = self._mid(mat)
        v_bot = self.bm.verts.new((cx, cy, cz - r * sz))
        v_top = self.bm.verts.new((cx, cy, cz + r * sz))
        grid = []
        for ri in range(1, rings):
            phi = -math.pi * 0.5 + math.pi * ri / rings
            cp, sp = math.cos(phi), math.sin(phi)
            ring = [self.bm.verts.new((cx + r * cp * math.cos(2 * math.pi * s / segs) * sx,
                                       cy + r * cp * math.sin(2 * math.pi * s / segs) * sy,
                                       cz + r * sp * sz)) for s in range(segs)]
            grid.append(ring)
        for s in range(segs):
            sn = (s + 1) % segs
            f1 = self._add_face((v_bot, grid[0][sn], grid[0][s]), mid)
            f2 = self._add_face((v_top, grid[-1][s], grid[-1][sn]), mid)
            if f1: f1.smooth = True
            if f2: f2.smooth = True
        for ri in range(len(grid) - 1):
            for s in range(segs):
                sn = (s + 1) % segs
                f = self._add_face((grid[ri][s], grid[ri][sn], grid[ri + 1][sn], grid[ri + 1][s]), mid)
                if f: f.smooth = True

    def leaf_frond(self, center, rx, ry, rz, yaw, pitch, mat):
        """Diamond/elliptical thin leaf frond for feathery organic trees & shrubs."""
        mid = self._mid(mat)
        R = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(pitch, 3, 'Y')
        c = Vector(center)
        pts = [
            Vector((rx, 0, 0)), Vector((0, ry, rz)), Vector((-rx, 0, 0)), Vector((0, -ry, rz)),
            Vector((0, 0, -rz)),
        ]
        vs = [self.bm.verts.new(c + R @ p) for p in pts]
        for tri in ((vs[0], vs[1], vs[2]), (vs[0], vs[2], vs[3]),
                    (vs[0], vs[4], vs[1]), (vs[1], vs[4], vs[2]),
                    (vs[2], vs[4], vs[3]), (vs[3], vs[4], vs[0])):
            f = self._add_face(tri, mid)
            if f:
                f.smooth = True

    def prism_xz(self, pts_xz, y0, y1, mat, uv_scale=0.5):
        """Extrude a 2D (x, z) CCW polygon along Y from y0 to y1."""
        mid = self._mid(mat)
        v0 = [self.bm.verts.new((x, y0, z)) for (x, z) in pts_xz]
        v1 = [self.bm.verts.new((x, y1, z)) for (x, z) in pts_xz]
        n = len(pts_xz)
        f_front = self._add_face(tuple(v0), mid)
        f_back = self._add_face(tuple(reversed(v1)), mid)
        if f_front:
            f_front.normal_update(); self._box_uv(f_front, uv_scale)
        if f_back:
            f_back.normal_update(); self._box_uv(f_back, uv_scale)
        for i in range(n):
            j = (i + 1) % n
            f = self._add_face((v0[i], v1[i], v1[j], v0[j]), mid)
            if f:
                f.normal_update(); self._box_uv(f, uv_scale)

    def prism_yz(self, pts_yz, x0, x1, mat, uv_scale=0.5):
        """Extrude a 2D (y, z) CCW polygon along X from x0 to x1."""
        mid = self._mid(mat)
        v0 = [self.bm.verts.new((x0, y, z)) for (y, z) in pts_yz]
        v1 = [self.bm.verts.new((x1, y, z)) for (y, z) in pts_yz]
        n = len(pts_yz)
        f_w = self._add_face(tuple(reversed(v0)), mid)
        f_e = self._add_face(tuple(v1), mid)
        if f_w:
            f_w.normal_update(); self._box_uv(f_w, uv_scale)
        if f_e:
            f_e.normal_update(); self._box_uv(f_e, uv_scale)
        for i in range(n):
            j = (i + 1) % n
            f = self._add_face((v0[i], v0[j], v1[j], v1[i]), mid)
            if f:
                f.normal_update(); self._box_uv(f, uv_scale)

    def quad_uv(self, p0, p1, p2, p3, mat):
        """Single textured quad with exact (0,0)->(1,0)->(1,1)->(0,1) UVs."""
        mid = self._mid(mat)
        vs = [self.bm.verts.new(p) for p in (p0, p1, p2, p3)]
        self._add_face(tuple(vs), mid, uvs=((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))

    def sign_quad(self, cx, cy, z0, z1, width, facing, mat):
        """Guaranteed un-mirrored, outward-facing sign quad for facing in ('-X','+X','-Y','+Y')."""
        hw = width * 0.5
        if facing == "-X":
            p0, p1, p2, p3 = (cx, cy + hw, z0), (cx, cy - hw, z0), (cx, cy - hw, z1), (cx, cy + hw, z1)
        elif facing == "+X":
            p0, p1, p2, p3 = (cx, cy - hw, z0), (cx, cy + hw, z0), (cx, cy + hw, z1), (cx, cy - hw, z1)
        elif facing == "-Y":
            p0, p1, p2, p3 = (cx - hw, cy, z0), (cx + hw, cy, z0), (cx + hw, cy, z1), (cx - hw, cy, z1)
        else:  # "+Y"
            p0, p1, p2, p3 = (cx + hw, cy, z0), (cx - hw, cy, z0), (cx - hw, cy, z1), (cx + hw, cy, z1)
        self.quad_uv(p0, p1, p2, p3, mat)

    def glass_sheet(self, x0, x1, y0, y1, z0, z1, axis, mat="glass_arch"):
        """Zero-thickness single-sheet Backfacing glazing."""
        mid = self._mid(mat)
        if axis == "X":
            xm = 0.5 * (x0 + x1)
            vs = [self.bm.verts.new(p) for p in ((xm, y0, z0), (xm, y1, z0), (xm, y1, z1), (xm, y0, z1))]
        else:
            ym = 0.5 * (y0 + y1)
            vs = [self.bm.verts.new(p) for p in ((x0, ym, z0), (x1, ym, z0), (x1, ym, z1), (x0, ym, z1))]
        self._add_face(tuple(vs), mid, uvs=((0, 0), (1, 0), (1, 1), (0, 1)))

    def finalize(self, collection, parent=None):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mat_list:
            mesh.materials.append(m)
        obj = bpy.data.objects.new(self.name, mesh)
        collection.objects.link(obj)
        if parent is not None:
            obj.parent = parent
        return obj


def add_invisible_area_light(collection, parent, name, loc, energy, size_x, size_y, color=(1.0, 0.93, 0.82)):
    """Native Cycles invisible ceiling AREA light (visible_camera=False, zero floating emitters)."""
    ld = bpy.data.lights.new(name, type='AREA')
    ld.shape = 'RECTANGLE'
    ld.size = size_x
    ld.size_y = size_y
    ld.energy = energy
    ld.color = color
    obj = bpy.data.objects.new(name, ld)
    obj.location = loc
    obj.visible_camera = False
    obj.visible_glossy = False
    collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


# --- Museum-Grade Shared Furniture & Foliage Helpers ---
def add_chair(mb, cx, cy, z0, yaw=0.0, wood="oak_wood", seat_mat="upholstery_crimson"):
    """Curved-back dining/study chair with tapered legs & padded seat."""
    R = Matrix.Rotation(yaw, 3, 'Z')
    c = Vector((cx, cy, z0))
    for lx in (-0.19, 0.19):
        for ly in (-0.19, 0.19):
            p0 = c + R @ Vector((lx, ly, 0.0))
            p1 = c + R @ Vector((lx * 0.92, ly * 0.92, 0.44))
            mb.cyl_axis(p0, p1, 0.018, 0.014, wood, segs=8)
    mb.obox(c + R @ Vector((0, 0, 0.455)), (0.44, 0.44, 0.04), wood, rot_z=yaw)
    mb.obox(c + R @ Vector((0, 0, 0.49)), (0.40, 0.40, 0.045), seat_mat, rot_z=yaw)
    for lx in (-0.18, 0.18):
        p0 = c + R @ Vector((lx, -0.19, 0.46))
        p1 = c + R @ Vector((lx, -0.22, 0.88))
        mb.cyl_axis(p0, p1, 0.016, 0.014, wood, segs=8)
    for rz in (0.64, 0.76, 0.86):
        mb.obox(c + R @ Vector((0, -0.21, rz)), (0.38, 0.028, 0.042), wood, rot_z=yaw)


def add_plush_sofa(mb, cx, cy, z0, length=2.05, yaw=0.0, fab="upholstery_navy", pillow="upholstery_gold"):
    """Rolled-arm plush sofa with tufted seat/back cushions & angled throw pillows."""
    R = Matrix.Rotation(yaw, 3, 'Z')
    c = Vector((cx, cy, z0))
    hl = length * 0.5
    # Tapered walnut feet
    for sx in (-hl + 0.12, hl - 0.12):
        for sy in (-0.34, 0.34):
            mb.cyl_axis(c + R @ Vector((sx, sy, 0.0)), c + R @ Vector((sx, sy, 0.11)), 0.025, 0.018, "mahogany_wood", 8)
    # Base plinth (0.11..0.33) & back frame / rolled arms starting strictly at 0.335 (0 SAT!)
    mb.obox(c + R @ Vector((0, 0, 0.22)), (length, 0.86, 0.22), fab, rot_z=yaw)
    mb.obox(c + R @ Vector((0, -0.34, 0.60)), (length - 0.38, 0.18, 0.52), fab, rot_z=yaw)
    for sx in (-hl + 0.09, hl - 0.09):
        mb.obox(c + R @ Vector((sx, 0.02, 0.48)), (0.18, 0.82, 0.29), fab, rot_z=yaw)
        mb.cyl_axis(c + R @ Vector((sx, -0.37, 0.63)), c + R @ Vector((sx, 0.41, 0.63)), 0.095, 0.095, fab, 12)
    # 3 plush seat cushions + 3 back cushions
    cw = (length - 0.40) / 3.0
    for i in range(3):
        ox = -hl + 0.20 + cw * (i + 0.5)
        mb.obox(c + R @ Vector((ox, 0.06, 0.40)), (cw - 0.025, 0.64, 0.15), fab, rot_z=yaw)
        mb.obox(c + R @ Vector((ox, -0.22, 0.66)), (cw - 0.03, 0.16, 0.38), fab, rot_z=yaw, rot_x=0.14)
    # Soft sculpted ellipsoid throw pillows (zero sharp box pillows!)
    for sx, ang in ((-hl + 0.30, 0.34), (hl - 0.30, -0.34)):
        pc = c + R @ Vector((sx, -0.09, 0.61))
        mb.sphere(pc, 0.21, pillow, segs=16, rings=10, scale_xyz=(0.92, 0.42, 0.90))


def add_ceiling_fixture(mb, cx, cy, zc, style="drum"):
    """Visible architectural ceiling flush drum or recessed LED troffer."""
    if style == "troffer":
        mb.box(cx - 0.52, cx + 0.52, cy - 0.26, cy + 0.26, zc - 0.035, zc - 0.002, "stainless")
        mb.box(cx - 0.46, cx + 0.46, cy - 0.20, cy + 0.20, zc - 0.042, zc - 0.025, "warm_led")
    else:
        mb.cyl(cx, cy, zc - 0.05, zc - 0.002, 0.22, "brass_metal", 18)
        mb.cyl(cx, cy, zc - 0.11, zc - 0.04, 0.19, "warm_led", 18)


def add_bookshelf(mb, cx, cy, z0, facing="-X", w=1.05):
    """Open-front stocked oak bookcase with visible shelves & colorful varied-height books (0 SAT)!"""
    yaw = {"-X": 0.0, "+X": math.pi, "-Y": math.pi * 0.5, "+Y": -math.pi * 0.5}[facing]
    c_cos, c_sin = math.cos(yaw), math.sin(yaw)
    def pt(lx, ly, lz):
        return (cx + lx * c_cos - ly * c_sin, cy + lx * c_sin + ly * c_cos, z0 + lz)
    # Non-overlapping panels: back (0.14..0.17), base (0.005..0.10), top (2.00..2.04), sides strictly between!
    mb.obox(pt(0.155, 0.0, 1.02), (0.028, w - 0.004, 2.03), "oak_wood", rot_z=yaw)
    mb.obox(pt(-0.02, 0.0, 0.052), (0.31, w, 0.094), "oak_wood", rot_z=yaw)
    mb.obox(pt(-0.02, 0.0, 2.022), (0.32, w, 0.036), "oak_wood", rot_z=yaw)
    mb.obox(pt(-0.02, -w * 0.5 + 0.02, 1.05), (0.30, 0.036, 1.89), "oak_wood", rot_z=yaw)
    mb.obox(pt(-0.02, w * 0.5 - 0.02, 1.05), (0.30, 0.036, 1.89), "oak_wood", rot_z=yaw)
    book_mats = ("book_red", "book_blue", "book_green", "book_gold", "upholstery_crimson", "upholstery_navy")
    for si, sz in enumerate((0.42, 0.82, 1.22, 1.62)):
        mb.obox(pt(-0.02, 0.0, sz), (0.29, w - 0.085, 0.028), "oak_wood", rot_z=yaw)
        for bi in range(9):
            off = -w * 0.38 + bi * (w * 0.76 / 8.0)
            bh = 0.22 + 0.06 * ((bi * 3 + si) % 3)
            mb.obox(pt(0.01, off, sz + 0.020 + bh * 0.5), (0.20, 0.052, bh), book_mats[(bi + si * 2) % 6], rot_z=yaw)


def add_recessed_sink_vanity(mb, cx, cy, z0, width, facing="-Y", n_sinks=1):
    """Articulated Shaker granite vanity (flush side gables, toe-kick, doors/handles, hollow white porcelain bowls)."""
    yaw = {"+Y": 0.0, "-Y": math.pi, "-X": math.pi * 0.5, "+X": -math.pi * 0.5}[facing]
    R = Matrix.Rotation(yaw, 3, 'Z')
    c = Vector((cx, cy, z0))
    depth = 0.56
    # Recessed dark toe-kick plinth (0..0.10) + lower cabinet (0.10..0.695 strictly below bowl bottom 0.72!)
    mb.obox(c + R @ Vector((0, -0.02, 0.05)), (width - 0.06, depth - 0.08, 0.10), "dark_wood", rot_z=yaw)
    mb.obox(c + R @ Vector((0, 0.0, 0.395)), (width - 0.05, depth - 0.04, 0.59), "oak_wood", rot_z=yaw)
    # Full-height flush side gable panels up to countertop underside (z0+0.10..z0+0.835 — ZERO overhang gap!)
    for sx in (-width * 0.5 + 0.02, width * 0.5 - 0.02):
        mb.obox(c + R @ Vector((sx, 0.0, 0.465)), (0.036, depth - 0.02, 0.73), "oak_wood", rot_z=yaw)
    # Front decorative upper apron + articulated Shaker doors & chrome bar pulls!
    mb.obox(c + R @ Vector((0, depth * 0.5 - 0.025, 0.765)), (width - 0.04, 0.04, 0.14), "oak_wood", rot_z=yaw)
    n_doors = max(2, n_sinks * 2)
    dw = (width - 0.08) / n_doors
    for di in range(n_doors):
        dx = -width * 0.5 + 0.04 + dw * (di + 0.5)
        mb.obox(c + R @ Vector((dx, depth * 0.5 - 0.008, 0.40)), (dw - 0.028, 0.024, 0.56), "mahogany_wood", rot_z=yaw)
        hx = dx + (dw * 0.32 if di % 2 == 0 else -dw * 0.32)
        mb.cyl_axis(c + R @ Vector((hx, depth * 0.5 + 0.014, 0.52)), c + R @ Vector((hx, depth * 0.5 + 0.014, 0.64)), 0.008, 0.008, "chrome_metal", 8)
    # Flush granite countertop perimeter + backsplash
    mb.obox(c + R @ Vector((0, -depth * 0.5 + 0.055, 0.855)), (width + 0.01, 0.11, 0.045), "granite_counter", rot_z=yaw)
    mb.obox(c + R @ Vector((0, depth * 0.5 - 0.045, 0.855)), (width + 0.01, 0.09, 0.045), "granite_counter", rot_z=yaw)
    mb.obox(c + R @ Vector((0, -depth * 0.5 + 0.015, 0.94)), (width + 0.01, 0.03, 0.13), "granite_counter", rot_z=yaw)
    # Bridges between/outside basins + recessed porcelain oval bowls + chrome faucets
    slot = width / n_sinks
    bw = 0.44
    for i in range(n_sinks):
        ox = -width * 0.5 + slot * (i + 0.5)
        left_w = (slot - bw) * 0.5
        if left_w > 0.01:
            mb.obox(c + R @ Vector((ox - bw * 0.5 - left_w * 0.5, 0.01, 0.855)), (left_w + 0.01, depth - 0.18, 0.045), "granite_counter", rot_z=yaw)
            mb.obox(c + R @ Vector((ox + bw * 0.5 + left_w * 0.5, 0.01, 0.855)), (left_w + 0.01, depth - 0.18, 0.045), "granite_counter", rot_z=yaw)
        mb.obox(c + R @ Vector((ox, 0.01, 0.725)), (bw, 0.34, 0.025), "porcelain_white", rot_z=yaw)
        for sx in (-bw * 0.5 + 0.02, bw * 0.5 - 0.02):
            mb.obox(c + R @ Vector((ox + sx, 0.01, 0.795)), (0.035, 0.34, 0.14), "porcelain_white", rot_z=yaw)
        for sy in (-0.16, 0.18):
            mb.obox(c + R @ Vector((ox, sy, 0.795)), (bw, 0.035, 0.14), "porcelain_white", rot_z=yaw)
        mb.cyl_axis(c + R @ Vector((ox, 0.01, 0.735)), c + R @ Vector((ox, 0.01, 0.745)), 0.025, 0.025, "chrome_metal", 10)
        mb.cyl_axis(c + R @ Vector((ox, -0.19, 0.875)), c + R @ Vector((ox, -0.19, 1.03)), 0.016, 0.013, "chrome_metal", 10)
        mb.cyl_axis(c + R @ Vector((ox, -0.19, 1.03)), c + R @ Vector((ox, -0.04, 1.01)), 0.012, 0.011, "chrome_metal", 10)
        mb.cyl_axis(c + R @ Vector((ox + 0.16, -0.18, 0.875)), c + R @ Vector((ox + 0.16, -0.18, 0.99)), 0.028, 0.024, "porcelain_white", 10)
    # Bronze-framed mirror & glowing LED vanity light bar above
    mb.obox(c + R @ Vector((0, -depth * 0.5 + 0.018, 1.48)), (width - 0.08, 0.025, 0.86), "bronze_metal", rot_z=yaw)
    mb.obox(c + R @ Vector((0, -depth * 0.5 + 0.032, 1.48)), (width - 0.15, 0.012, 0.79), "mirror_glass", rot_z=yaw)
    mb.obox(c + R @ Vector((0, -depth * 0.5 + 0.045, 2.02)), (width - 0.24, 0.06, 0.055), "warm_led", rot_z=yaw)


def add_grounded_toilet(mb, cx, cy, z0, facing="-Y"):
    """Sculpted close-coupled porcelain toilet + cistern + flush lever + chrome ADA grab bar + TP roll stand."""
    yaw = {"+Y": 0.0, "-Y": math.pi, "-X": math.pi * 0.5, "+X": -math.pi * 0.5}[facing]
    R = Matrix.Rotation(yaw, 3, 'Z')
    c = Vector((cx, cy, z0))
    mb.cyl_axis(c + R @ Vector((0, 0.10, 0.0)), c + R @ Vector((0, 0.10, 0.34)), 0.14, 0.11, "porcelain_white", 14)
    mb.sphere(c + R @ Vector((0, 0.14, 0.35)), 0.19, "porcelain_white", segs=16, rings=8, scale_xyz=(0.95, 1.18, 0.62))
    mb.obox(c + R @ Vector((0, 0.14, 0.435)), (0.36, 0.42, 0.03), "porcelain_white", rot_z=yaw)
    mb.obox(c + R @ Vector((0, -0.14, 0.62)), (0.40, 0.19, 0.38), "porcelain_white", rot_z=yaw)
    mb.obox(c + R @ Vector((0, -0.14, 0.82)), (0.43, 0.21, 0.03), "porcelain_white", rot_z=yaw)
    mb.cyl_axis(c + R @ Vector((-0.20, -0.05, 0.76)), c + R @ Vector((-0.26, -0.05, 0.76)), 0.01, 0.01, "chrome_metal", 8)
    # Chrome rear ADA grab bar + floor-standing chrome TP holder w/ white paper roll!
    mb.cyl_axis(c + R @ Vector((-0.44, -0.24, 0.88)), c + R @ Vector((0.44, -0.24, 0.88)), 0.018, 0.018, "chrome_metal", 10)
    mb.cyl_axis(c + R @ Vector((0.36, 0.12, 0.0)), c + R @ Vector((0.36, 0.12, 0.62)), 0.014, 0.014, "chrome_metal", 10)
    mb.cyl_axis(c + R @ Vector((0.36, 0.12, 0.0)), c + R @ Vector((0.36, 0.12, 0.025)), 0.085, 0.085, "chrome_metal", 12)
    mb.cyl_axis(c + R @ Vector((0.30, 0.12, 0.56)), c + R @ Vector((0.42, 0.12, 0.56)), 0.055, 0.055, "linen_white", 14)


def add_organic_shrub(mb, cx, cy, z0, r=0.72, h=0.92, seed=1):
    """Lush dense multi-frond organic foundation shrub (zero geometric spheres)."""
    for k in range(64):
        ang = (k * 2.39996 + seed * 1.13)
        rad = r * (0.20 + 0.76 * ((k % 9) / 8.0))
        fz = z0 + 0.12 + h * (0.12 + 0.84 * (((k * 5 + seed) % 13) / 12.0)) * (1.0 - 0.34 * (rad / r))
        mat = "foliage_dark" if (k % 3 != 0) else ("foliage_mid" if k % 6 != 0 else "foliage_light")
        mb.leaf_frond((cx + rad * math.cos(ang), cy + rad * math.sin(ang), fz),
                      0.22, 0.14, 0.055, ang + 0.5, 0.28 - 0.56 * ((k % 4) / 3.0), mat)


def add_campus_tree(mb, cx, cy, z0, height=5.8, crown_r=2.1, seed=1, blossom=False):
    """Multi-branching campus tree w/ feathery multi-frond canopy + brick tree ring."""
    # Circular brick tree ring at base (matches pkt_house_416_chauncey.png!)
    mb.cyl(cx, cy, z0, z0 + 0.18, 0.92, "brick_red", segs=18)
    mb.cyl(cx, cy, z0 + 0.01, z0 + 0.19, 0.76, "mulch_red", segs=16)
    # Tapered trunk + 5 angled boughs
    trunk_h = height * 0.42
    mb.cyl_axis((cx, cy, z0 + 0.15), (cx, cy, z0 + trunk_h), 0.15, 0.10, "tree_bark", 10)
    bough_tips = []
    for i in range(6):
        ang = i * (2 * math.pi / 6) + seed * 0.45
        tip = (cx + crown_r * 0.52 * math.cos(ang), cy + crown_r * 0.52 * math.sin(ang), z0 + height * (0.64 + 0.12 * (i % 2)))
        mb.cyl_axis((cx, cy, z0 + trunk_h * 0.88), tip, 0.065, 0.028, "tree_bark", 8)
        bough_tips.append(tip)
    bough_tips.append((cx, cy, z0 + height * 0.86))
    # Feathery multi-frond foliage clusters (0.25 x 0.17 x 0.045 fronds)
    mats = ("foliage_blossom", "foliage_mid", "foliage_dark") if blossom else ("foliage_dark", "foliage_mid", "foliage_light")
    for bi, (bx, by, bz) in enumerate(bough_tips):
        for k in range(28):
            a = k * 2.39996 + bi * 1.7 + seed
            rr = crown_r * (0.16 + 0.42 * ((k % 6) / 5.0))
            dz = (0.35 - 0.70 * ((k % 5) / 4.0)) * crown_r * 0.46
            mb.leaf_frond((bx + rr * math.cos(a), by + rr * math.sin(a), bz + dz),
                          0.26, 0.17, 0.048, a, 0.30 - 0.60 * ((k % 3) / 2.0), mats[(k + bi) % len(mats)])
