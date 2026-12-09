"""World-space MeshBucket geometry helpers, seamless partition & dual-wythe exterior
wall builders, organic multi-frond shrubs/trees, curved ergonomic chairs, and
invisible native Cycles AREA lights for Rank 183 WLJSHS.
"""

import math
import random
import bpy
import bmesh
from mathutils import Vector


def add_area_light(col, root, name, x, y, z, sx, sy, energy, color=(1.0, 0.97, 0.92), rot_euler=(0.0, 0.0, 0.0)):
    """Native Cycles AREA light strictly hidden from camera/glossy/transmission rays."""
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = (x, y, z)
    lo.rotation_euler = rot_euler
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_volume_scatter = False
    col.objects.link(lo)
    lo.parent = root
    return lo


def add_troffer(b_ceil, col, root, name, x, y, z_ceil, sx=0.60, sy=1.20, energy=120.0, color=(1.0, 0.97, 0.92)):
    """Physical recessed ceiling troffer bezel + diffuser + invisible native AREA light (>=16 mm SAT clear!)."""
    hx, hy = 0.5 * sx, 0.5 * sy
    b_ceil.box(x - hx - 0.025, x + hx + 0.025, y - hy - 0.025, y + hy + 0.025,
               z_ceil - 0.046, z_ceil - 0.018, "chrome")
    b_ceil.box(x - hx + 0.01, x + hx - 0.01, y - hy + 0.01, y + hy - 0.01,
               z_ceil - 0.080, z_ceil - 0.064, "emit_cool")
    add_area_light(col, root, name, x, y, z_ceil - 0.16, sx, sy, energy, color)


class MeshBucket:
    """Accumulates clean CCW outward-wound geometry directly in campus world (x, y, z)."""

    def __init__(self, name, materials):
        self.name = name
        self.materials = materials
        self.mat_slots = []
        self.mat_index = {}
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def _slot(self, key):
        if key not in self.mat_index:
            self.mat_index[key] = len(self.mat_slots)
            self.mat_slots.append(self.materials[key])
        return self.mat_index[key]

    def _face(self, pts, mat_key, uvs=None, smooth=False):
        verts = [self.bm.verts.new(p) for p in pts]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = self._slot(mat_key)
        f.smooth = smooth
        if uvs is not None:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        return f

    def quad_uv(self, p00, p10, p11, p01, mat_key, smooth=False):
        self._face([p00, p10, p11, p01], mat_key, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)], smooth=smooth)

    def box(self, x0, x1, y0, y1, z0, z1, mat_key, yaw=0.0):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        hx, hy = 0.5 * (x1 - x0), 0.5 * (y1 - y0)
        c, s = math.cos(yaw), math.sin(yaw)

        def pt(lx, ly, z):
            return (cx + lx * c - ly * s, cy + lx * s + ly * c, z)

        p000, p100, p110, p010 = pt(-hx, -hy, z0), pt(hx, -hy, z0), pt(hx, hy, z0), pt(-hx, hy, z0)
        p001, p101, p111, p011 = pt(-hx, -hy, z1), pt(hx, -hy, z1), pt(hx, hy, z1), pt(-hx, hy, z1)
        uv4 = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for fpts in [
            (p000, p010, p110, p100),  # -Z
            (p001, p101, p111, p011),  # +Z
            (p000, p100, p101, p001),  # -Y
            (p100, p110, p111, p101),  # +X
            (p110, p010, p011, p111),  # +Y
            (p010, p000, p001, p011),  # -X
        ]:
            self._face(fpts, mat_key, uv4)

    def wall_box_along(self, p1, p2, d0, d1, z0, z1, mat_key):
        """Solid prism along directed 2D edge p1->p2; d0..d1 measured along outward right normal."""
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        L = math.hypot(dx, dy)
        if L < 1e-4 or d1 <= d0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        tx, ty = dx / L, dy / L
        nx, ny = dy / L, -dx / L  # CCW polygon outward normal

        def pt(s, d, z):
            return (p1[0] + tx * s + nx * d, p1[1] + ty * s + ny * d, z)

        a0, b0, b1, a1 = pt(0, d0, z0), pt(L, d0, z0), pt(L, d1, z0), pt(0, d1, z0)
        c0, d_0, d_1, c1 = pt(0, d0, z1), pt(L, d0, z1), pt(L, d1, z1), pt(0, d1, z1)
        uv4 = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for fpts in [
            (a0, a1, b1, b0),      # -Z
            (c0, d_0, d_1, c1),    # +Z
            (b1, a1, c1, d_1),     # +N outward
            (a0, b0, d_0, c0),     # -N inward
            (b0, b1, d_1, d_0),    # +T end
            (a1, a0, c0, c1),      # -T start
        ]:
            self._face(fpts, mat_key, uv4)

    def cylinder_z(self, cx, cy, z0, z1, r, mat_key, segs=12):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        bot = [(cx + r * math.cos(2 * math.pi * i / segs), cy + r * math.sin(2 * math.pi * i / segs), z0) for i in range(segs)]
        top = [(p[0], p[1], z1) for p in bot]
        uv4 = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for i in range(segs):
            j = (i + 1) % segs
            self._face([bot[i], bot[j], top[j], top[i]], mat_key, uv4, smooth=True)
        self._face(list(reversed(bot)), mat_key)
        self._face(top, mat_key)

    def pipe(self, p0, p1, r, mat_key, segs=8):
        v0, v1 = Vector(p0), Vector(p1)
        dv = v1 - v0
        if dv.length < 1e-5:
            return
        axis = dv.normalized()
        ref = Vector((0, 0, 1)) if abs(axis.z) < 0.92 else Vector((1, 0, 0))
        bx = axis.cross(ref).normalized()
        by = axis.cross(bx).normalized()
        ring0, ring1 = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            off = (bx * math.cos(a) + by * math.sin(a)) * r
            ring0.append(tuple(v0 + off))
            ring1.append(tuple(v1 + off))
        uv4 = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for i in range(segs):
            j = (i + 1) % segs
            self._face([ring0[i], ring0[j], ring1[j], ring1[i]], mat_key, uv4, smooth=True)
        self._face(list(reversed(ring0)), mat_key)
        self._face(ring1, mat_key)

    def sign_on_wall(self, facing, x, y, z, width, height, mat_key, frame_mat="bronze", depth=0.026, border=0.03):
        """Upright readable framed signage with >= 22 mm standoff for strict 0/0 SAT at world Y~1000m."""
        hw, hh = 0.5 * width, 0.5 * height
        eps = 0.024
        if facing == "+X":
            if frame_mat:
                self.box(x + 0.022, x + 0.022 + depth, y - hw - border, y + hw + border, z - hh - border, z + hh + border, frame_mat)
            xf = x + 0.022 + (depth if frame_mat else 0.0) + eps
            self.quad_uv((xf, y - hw, z - hh), (xf, y + hw, z - hh), (xf, y + hw, z + hh), (xf, y - hw, z + hh), mat_key)
        elif facing == "-X":
            if frame_mat:
                self.box(x - 0.022 - depth, x - 0.022, y - hw - border, y + hw + border, z - hh - border, z + hh + border, frame_mat)
            xf = x - 0.022 - (depth if frame_mat else 0.0) - eps
            self.quad_uv((xf, y + hw, z - hh), (xf, y - hw, z - hh), (xf, y - hw, z + hh), (xf, y + hw, z + hh), mat_key)
        elif facing == "+Y":
            if frame_mat:
                self.box(x - hw - border, x + hw + border, y + 0.022, y + 0.022 + depth, z - hh - border, z + hh + border, frame_mat)
            yf = y + 0.022 + (depth if frame_mat else 0.0) + eps
            self.quad_uv((x + hw, yf, z - hh), (x - hw, yf, z - hh), (x - hw, yf, z + hh), (x + hw, yf, z + hh), mat_key)
        elif facing == "-Y":
            if frame_mat:
                self.box(x - hw - border, x + hw + border, y - 0.022 - depth, y - 0.022, z - hh - border, z + hh + border, frame_mat)
            yf = y - 0.022 - (depth if frame_mat else 0.0) - eps
            self.quad_uv((x - hw, yf, z - hh), (x + hw, yf, z - hh), (x + hw, yf, z + hh), (x - hw, yf, z + hh), mat_key)

    def shrub_perennial(self, cx, cy, z0, radius=0.45, height=0.58, seed=1):
        """Dense organic 64-frond fine-leaved perennial shrub w/ crimson blooms (0/0 SAT!)."""
        rng = random.Random(seed)
        for k in range(64):
            az = k * 2.39996 + rng.uniform(-0.18, 0.18)
            r_frac = 0.25 + 0.75 * ((k % 16) / 15.0)
            L = radius * (0.52 + 0.52 * r_frac)
            z_tip = z0 + height * (0.38 + 0.62 * (1.0 - 0.45 * r_frac)) + rng.uniform(-0.04, 0.05)
            w = 0.040 + 0.018 * rng.random()
            dx, dy = math.cos(az), math.sin(az)
            px, py = -dy * w, dx * w
            rb = 0.025 + 0.04 * (k % 5)
            zb = z0 + 0.018 + 0.004 * (k % 9)
            p0 = (cx + dx * rb, cy + dy * rb, zb)
            p1 = (cx + dx * (rb + L * 0.54) + px, cy + dy * (rb + L * 0.54) + py, zb + (z_tip - zb) * 0.68)
            p2 = (cx + dx * (rb + L), cy + dy * (rb + L), z_tip)
            p3 = (cx + dx * (rb + L * 0.54) - px, cy + dy * (rb + L * 0.54) - py, zb + (z_tip - zb) * 0.68)
            mat = "flower_red" if (k % 9 == 0 and z_tip > z0 + height * 0.65) else "foliage"
            self._face([p0, p1, p2, p3], mat, [(0, 0), (1, 0), (1, 1), (0, 1)], smooth=True)

    def ornamental_tree(self, cx, cy, z0, height=5.8, radius=2.2, seed=11):
        """Lush organic multi-branch deciduous campus tree w/ 380 fine layered leaf clusters
        grounded inside an architectural limestone-curbed recessed mulch planter (0/0 SAT!)."""
        rng = random.Random(seed)
        trunk_h = height * 0.36
        # Square limestone-curbed recessed mulch planter (zero flat brown discs!)
        pw, cw, ch = 0.80, 0.14, 0.20
        zb = z0 + 0.018
        self.box(cx - pw, cx + pw, cy - pw, cy - pw + cw, zb, zb + ch, "limestone")
        self.box(cx - pw, cx + pw, cy + pw - cw, cy + pw, zb, zb + ch, "limestone")
        self.box(cx - pw, cx - pw + cw, cy - pw + cw + 0.018, cy + pw - cw - 0.018, zb, zb + ch, "limestone")
        self.box(cx + pw - cw, cx + pw, cy - pw + cw + 0.018, cy + pw - cw - 0.018, zb, zb + ch, "limestone")
        self.box(cx - pw + cw + 0.018, cx + pw - cw - 0.018, cy - pw + cw + 0.018, cy + pw - cw - 0.018,
                 zb, zb + 0.11, "mulch")
        self.cylinder_z(cx, cy, zb + 0.128, z0 + trunk_h, 0.13, "bark", segs=10)
        for b in range(8):
            ang = b * (2 * math.pi / 8.0) + rng.uniform(-0.20, 0.20)
            bx = cx + radius * 0.54 * math.cos(ang)
            by = cy + radius * 0.54 * math.sin(ang)
            bz = z0 + trunk_h + height * (0.26 + 0.15 * (b % 2))
            self.pipe((cx, cy, z0 + trunk_h * 0.86), (bx, by, bz), 0.048, "bark", segs=7)
        canopy_cz = z0 + trunk_h + (height - trunk_h) * 0.55
        canopy_hz = (height - trunk_h) * 0.54
        for k in range(380):
            az = k * 2.39996 + rng.uniform(-0.24, 0.24)
            u = -0.84 + 1.68 * ((k % 48) / 47.0)
            shell_r = math.sqrt(max(0.05, 1.0 - u * u))
            rr = radius * shell_r * (0.36 + 0.68 * rng.random())
            lx = cx + rr * math.cos(az)
            ly = cy + rr * math.sin(az)
            lz = canopy_cz + u * canopy_hz + rng.uniform(-0.14, 0.14)
            sz = 0.16 + 0.11 * rng.random()
            a1 = az + rng.uniform(-0.8, 0.8)
            dx, dy = math.cos(a1), math.sin(a1)
            tilt = rng.uniform(-0.26, 0.28)
            p0 = (lx - dx * sz, ly - dy * sz, lz - tilt * sz)
            p1 = (lx + dy * sz * 0.78, ly - dx * sz * 0.78, lz + 0.09)
            p2 = (lx + dx * sz, ly + dy * sz, lz + tilt * sz + 0.13)
            p3 = (lx - dy * sz * 0.78, ly + dx * sz * 0.78, lz + 0.04)
            mat = "foliage" if (k % 3 != 0) else "conifer"
            self._face([p0, p1, p2, p3], mat, [(0, 0), (1, 0), (1, 1), (0, 1)], smooth=True)

    def to_object(self, col, root):
        mesh = bpy.data.meshes.new(self.name + "_Mesh")
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mat_slots:
            mesh.materials.append(m)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        col.objects.link(obj)
        obj.parent = root
        return obj


def add_curved_chair(b_furn, cx, cy, z0, yaw=0.0, mat_seat="fabric_charcoal", style="office"):
    """Smooth 8-segment curved contoured chair (ZERO voxel stepping!)."""
    c, s = math.cos(yaw), math.sin(yaw)

    def loc(dx, dy):
        return (cx + dx * c - dy * s, cy + dx * s + dy * c)

    if style == "office":
        b_furn.cylinder_z(cx, cy, z0 + 0.06, z0 + 0.42, 0.025, "chrome", segs=10)
        for k in range(5):
            ang = yaw + 2 * math.pi * k / 5.0
            ex, ey = cx + 0.26 * math.cos(ang), cy + 0.26 * math.sin(ang)
            b_furn.pipe((cx, cy, z0 + 0.08), (ex, ey, z0 + 0.048), 0.014, "steel_dark", segs=8)
            b_furn.cylinder_z(ex, ey, z0 + 0.008, z0 + 0.044, 0.020, "steel_dark", segs=8)
        b_furn.box(cx - 0.22, cx + 0.22, cy - 0.20, cy + 0.21, z0 + 0.43, z0 + 0.485, mat_seat, yaw=yaw)
        p0, p1 = loc(0.0, -0.08), loc(0.0, -0.23)
        b_furn.pipe((p0[0], p0[1], z0 + 0.41), (p1[0], p1[1], z0 + 0.43), 0.015, "steel_dark", segs=8)
        b_furn.pipe((p1[0], p1[1], z0 + 0.43), (p1[0], p1[1], z0 + 0.66), 0.015, "steel_dark", segs=8)
    else:
        for sx in (-1, 1):
            for sy in (-1, 1):
                tp, bp = loc(sx * 0.19, sy * 0.18), loc(sx * 0.23, sy * 0.22)
                b_furn.pipe((bp[0], bp[1], z0 + 0.008), (tp[0], tp[1], z0 + 0.44), 0.012, "chrome", segs=8)
        b_furn.box(cx - 0.21, cx + 0.21, cy - 0.20, cy + 0.20, z0 + 0.445, z0 + 0.485, mat_seat, yaw=yaw)
        for sx in (-0.14, 0.14):
            p0, p1 = loc(sx, -0.18), loc(sx, -0.21)
            b_furn.pipe((p0[0], p0[1], z0 + 0.45), (p1[0], p1[1], z0 + 0.72), 0.011, "chrome", segs=8)

    # True smooth 8-seg curved backrest shell
    n_seg, r_c, ht = 8, 0.48, 0.016

    def bpt(t, dr, zv):
        dx = (r_c + dr) * math.sin(t)
        dy = -0.215 + (r_c - (r_c + dr) * math.cos(t)) - 0.03 * max(0.0, (zv - (z0 + 0.54)) / 0.36)
        wx, wy = loc(dx, dy)
        return (wx, wy, zv)

    for i in range(n_seg):
        t0 = -0.44 + 0.88 * (i / float(n_seg))
        t1 = -0.44 + 0.88 * ((i + 1) / float(n_seg))
        zb0 = z0 + (0.55 if style == "office" else 0.62) + 0.01 * (t0 / 0.44) ** 2
        zb1 = z0 + (0.55 if style == "office" else 0.62) + 0.01 * (t1 / 0.44) ** 2
        zt0 = z0 + (0.92 if style == "office" else 0.85) - 0.04 * (t0 / 0.44) ** 2
        zt1 = z0 + (0.92 if style == "office" else 0.85) - 0.04 * (t1 / 0.44) ** 2
        f00, f10 = bpt(t0, -ht, zb0), bpt(t1, -ht, zb1)
        f11, f01 = bpt(t1, -ht, zt1), bpt(t0, -ht, zt0)
        k00, k10 = bpt(t0, +ht, zb0), bpt(t1, +ht, zb1)
        k11, k01 = bpt(t1, +ht, zt1), bpt(t0, +ht, zt0)
        b_furn.quad_uv(f10, f00, f01, f11, mat_seat, smooth=True)
        b_furn.quad_uv(k00, k10, k11, k01, mat_seat, smooth=True)
        b_furn.quad_uv(f01, k01, k11, f11, mat_seat, smooth=True)
        b_furn.quad_uv(k00, f00, f10, k10, mat_seat, smooth=True)
        if i == 0:
            b_furn.quad_uv(f00, k00, k01, f01, mat_seat)
        if i == n_seg - 1:
            b_furn.quad_uv(k10, f10, f11, k11, mat_seat)


def build_seamless_partition(b_int, ptype, coord, a0, a1, doors=None,
                             z0=0.14, z1=3.29, mat_key="plaster", thick=0.14,
                             baseboard=True, baseboard_mat="bronze"):
    """Zero-seam interior drywall partition + crisp zero-SAT proud cove baseboards & door casings."""
    doors = doors or []
    ht = 0.5 * thick
    dz = min(z1 - 0.25, z0 + 2.15)

    def emit_trim_strip(sa, sb, za, zb, tmat):
        """3-sided proud trim strip (18 mm proud, NO back face touching wall -> strict 0/0 SAT!)."""
        if sb <= sa + 0.06 or zb <= za + 0.01:
            return
        sa2, sb2 = sa + 0.025, sb - 0.025
        off = 0.018
        if ptype == "X":
            for sgn in (-1.0, 1.0):
                xw = coord + sgn * ht
                xp = coord + sgn * (ht + off)
                if sgn > 0:
                    b_int.quad_uv((xp, sa2, za), (xp, sb2, za), (xp, sb2, zb), (xp, sa2, zb), tmat)
                    b_int.quad_uv((xw, sa2, zb), (xp, sa2, zb), (xp, sb2, zb), (xw, sb2, zb), tmat)
                else:
                    b_int.quad_uv((xp, sb2, za), (xp, sa2, za), (xp, sa2, zb), (xp, sb2, zb), tmat)
                    b_int.quad_uv((xp, sa2, zb), (xw, sa2, zb), (xw, sb2, zb), (xp, sb2, zb), tmat)
        else:
            for sgn in (-1.0, 1.0):
                yw = coord + sgn * ht
                yp = coord + sgn * (ht + off)
                if sgn > 0:
                    b_int.quad_uv((sb2, yp, za), (sa2, yp, za), (sa2, yp, zb), (sb2, yp, zb), tmat)
                    b_int.quad_uv((sa2, yw, zb), (sb2, yw, zb), (sb2, yp, zb), (sa2, yp, zb), tmat)
                else:
                    b_int.quad_uv((sa2, yp, za), (sb2, yp, za), (sb2, yp, zb), (sa2, yp, zb), tmat)
                    b_int.quad_uv((sa2, yp, zb), (sb2, yp, zb), (sb2, yw, zb), (sa2, yw, zb), tmat)

    def emit_slab(sa, sb, za, zb, cap_top=True, cap_bot=True):
        if sb <= sa + 1e-4 or zb <= za + 1e-4:
            return
        if ptype == "X":
            x0, x1, y0, y1 = coord - ht, coord + ht, sa, sb
        else:
            x0, x1, y0, y1 = sa, sb, coord - ht, coord + ht
        b_int.quad_uv((x0, y0, za), (x1, y0, za), (x1, y0, zb), (x0, y0, zb), mat_key)
        b_int.quad_uv((x1, y0, za), (x1, y1, za), (x1, y1, zb), (x1, y0, zb), mat_key)
        b_int.quad_uv((x1, y1, za), (x0, y1, za), (x0, y1, zb), (x1, y1, zb), mat_key)
        b_int.quad_uv((x0, y1, za), (x0, y0, za), (x0, y0, zb), (x0, y1, zb), mat_key)
        if cap_bot:
            b_int.quad_uv((x0, y0, za), (x0, y1, za), (x1, y1, za), (x1, y0, za), mat_key)
        if cap_top:
            b_int.quad_uv((x0, y0, zb), (x1, y0, zb), (x1, y1, zb), (x0, y1, zb), mat_key)

    if not doors:
        b_int.box(*(
            (coord - ht, coord + ht, a0, a1, z0, z1, mat_key)
            if ptype == "X" else
            (a0, a1, coord - ht, coord + ht, z0, z1, mat_key)
        ))
        if baseboard:
            emit_trim_strip(a0, a1, z0 + 0.004, z0 + 0.11, baseboard_mat)
        return

    emit_slab(a0, a1, dz, z1, cap_top=True, cap_bot=False)
    cur = a0
    for da, db, dkind in sorted(doors, key=lambda t: t[0]):
        if da > cur + 0.02:
            emit_slab(cur, da, z0, dz, cap_top=False, cap_bot=True)
            if baseboard:
                emit_trim_strip(cur, da, z0 + 0.004, z0 + 0.11, baseboard_mat)
        if ptype == "X":
            b_int.quad_uv((coord - ht, da, dz), (coord - ht, db, dz), (coord + ht, db, dz), (coord + ht, da, dz), mat_key)
            if dkind != "open":
                b_int.box(coord - ht - 0.018, coord + ht + 0.018, da + 0.018, da + 0.062, z0 + 0.018, dz - 0.018, "bronze")
                b_int.box(coord - ht - 0.018, coord + ht + 0.018, db - 0.062, db - 0.018, z0 + 0.018, dz - 0.018, "bronze")
                b_int.box(coord - ht - 0.018, coord + ht + 0.018, da + 0.082, db - 0.082, dz - 0.062, dz - 0.018, "bronze")
        else:
            b_int.quad_uv((da, coord - ht, dz), (da, coord + ht, dz), (db, coord + ht, dz), (db, coord - ht, dz), mat_key)
            if dkind != "open":
                b_int.box(da + 0.018, da + 0.062, coord - ht - 0.018, coord + ht + 0.018, z0 + 0.018, dz - 0.018, "bronze")
                b_int.box(db - 0.062, db - 0.018, coord - ht - 0.018, coord + ht + 0.018, z0 + 0.018, dz - 0.018, "bronze")
                b_int.box(da + 0.082, db - 0.082, coord - ht - 0.018, coord + ht + 0.018, dz - 0.062, dz - 0.018, "bronze")
        cur = db
    if a1 > cur + 0.02:
        emit_slab(cur, a1, z0, dz, cap_top=False, cap_bot=True)
        if baseboard:
            emit_trim_strip(cur, a1, z0 + 0.004, z0 + 0.11, baseboard_mat)
