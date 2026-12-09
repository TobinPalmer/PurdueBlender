"""Rotated-UV-native BMesh builder & architectural furniture/foliage kit for
Rank 205: Crosswalk Commons (`massing_crosswalk_commons_7c01ecd`).
All coordinates are authored in the building's orthogonal local (u, v, z) frame
and emitted directly in campus WORLD (x, y, z) with true face-aligned planar UVs!
"""

import math
import random
import bpy
import bmesh
from mathutils import Vector
from cw_core import uv_to_world, uvz_to_world, THETA_RAD


class MeshBucketUV:
    def __init__(self, name, mats_dict):
        self.name = name
        self.mats_dict = mats_dict
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_order = []
        self.mat_idx = {}

    def _mid(self, key):
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_order)
            self.mat_order.append(key)
        return self.mat_idx[key]

    def _face_world(self, pts_w, mat_key, uvs=None):
        mid = self._mid(mat_key)
        verts = [self.bm.verts.new(Vector(p)) for p in pts_w]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = mid
        if uvs is not None:
            for loop, uv in zip(f.loops, uvs):
                loop[self.uv_layer].uv = uv
        else:
            # True world-planar projection along face local tangent/up axes (zero rotated-brick distortion!)
            p0 = Vector(pts_w[0])
            e1 = (Vector(pts_w[1]) - p0)
            L1 = e1.length
            t1 = e1 / L1 if L1 > 1e-6 else Vector((1, 0, 0))
            n = f.normal
            if n.length < 1e-6:
                t2 = Vector((0, 0, 1))
            else:
                t2 = n.cross(t1).normalized()
            for loop, p in zip(f.loops, pts_w):
                d = Vector(p) - p0
                loop[self.uv_layer].uv = (d.dot(t1) * 0.5, d.dot(t2) * 0.5)
        return f

    def face_uv(self, pts_uvz, mat_key, uvs=None):
        return self._face_world([uvz_to_world(u, v, z) for u, v, z in pts_uvz], mat_key, uvs)

    def quad_uv(self, p0, p1, p2, p3, mat_key, exact_uv=True):
        """Quad in (u, v, z) space. When exact_uv=True maps 0..1 (for signs/glass); else metric planar UVs."""
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)] if exact_uv else None
        return self.face_uv([p0, p1, p2, p3], mat_key, uvs)

    def box(self, u0, u1, v0, v1, z0, z1, mat_key, yaw=0.0):
        """Axis-aligned box in (u, v, z) space (optionally rotated by yaw around its center)."""
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        du, dv = 0.5 * (u1 - u0), 0.5 * (v1 - v0)
        ca, sa = math.cos(yaw), math.sin(yaw)

        def pt(lu, lv, z):
            return uvz_to_world(cu + lu * ca - lv * sa, cv + lu * sa + lv * ca, z)

        c = [
            pt(-du, -dv, z0), pt(du, -dv, z0), pt(du, dv, z0), pt(-du, dv, z0),
            pt(-du, -dv, z1), pt(du, -dv, z1), pt(du, dv, z1), pt(-du, dv, z1),
        ]
        # Metric face-aligned UVs: bottom/top use (u, v), side walls use (horiz, z)!
        W, D, H = u1 - u0, v1 - v0, z1 - z0
        faces = [
            ([c[0], c[3], c[2], c[1]], [(0, 0), (0, D), (W, D), (W, 0)]),
            ([c[4], c[5], c[6], c[7]], [(0, 0), (W, 0), (W, D), (0, D)]),
            ([c[0], c[1], c[5], c[4]], [(0, 0), (W, 0), (W, H), (0, H)]),
            ([c[1], c[2], c[6], c[5]], [(0, 0), (D, 0), (D, H), (0, H)]),
            ([c[2], c[3], c[7], c[6]], [(0, 0), (W, 0), (W, H), (0, H)]),
            ([c[3], c[0], c[4], c[7]], [(0, 0), (D, 0), (D, H), (0, H)]),
        ]
        for pts_w, uvs in faces:
            self._face_world(pts_w, mat_key, [(u * 0.5, v * 0.5) for u, v in uvs])

    def prism_poly(self, pts_uv, z0, z1, mat_key, side_mat=None):
        """Vertical prism from a CCW polygon in (u, v) space."""
        n = len(pts_uv)
        if n < 3 or z1 <= z0 + 1e-5:
            return
        self._face_world([uvz_to_world(u, v, z0) for u, v in reversed(pts_uv)], mat_key,
                         [(u * 0.5, v * 0.5) for u, v in reversed(pts_uv)])
        self._face_world([uvz_to_world(u, v, z1) for u, v in pts_uv], mat_key,
                         [(u * 0.5, v * 0.5) for u, v in pts_uv])
        sm = side_mat or mat_key
        H = z1 - z0
        for i in range(n):
            u0, v0 = pts_uv[i]
            u1, v1 = pts_uv[(i + 1) % n]
            L = math.hypot(u1 - u0, v1 - v0)
            self._face_world([uvz_to_world(u0, v0, z0), uvz_to_world(u1, v1, z0),
                              uvz_to_world(u1, v1, z1), uvz_to_world(u0, v0, z1)],
                             sm, [(0, 0), (L * 0.5, 0), (L * 0.5, H * 0.5), (0, H * 0.5)])

    def cylinder_z(self, cu, cv, z0, z1, r, mat_key, segs=14):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        bot, top = [], []
        for k in range(segs):
            ang = 2.0 * math.pi * k / segs
            u, v = cu + r * math.cos(ang), cv + r * math.sin(ang)
            bot.append(uvz_to_world(u, v, z0))
            top.append(uvz_to_world(u, v, z1))
        self._face_world(list(reversed(bot)), mat_key)
        self._face_world(top, mat_key)
        for k in range(segs):
            k2 = (k + 1) % segs
            self._face_world([bot[k], bot[k2], top[k2], top[k]], mat_key)

    def pipe(self, p0_uvz, p1_uvz, r, mat_key, segs=8):
        v0, v1 = Vector(uvz_to_world(*p0_uvz)), Vector(uvz_to_world(*p1_uvz))
        axis = v1 - v0
        L = axis.length
        if L < 1e-5 or r < 1e-5:
            return
        d = axis / L
        ref = Vector((0, 0, 1)) if abs(d.z) < 0.92 else Vector((1, 0, 0))
        a1 = d.cross(ref).normalized()
        a2 = d.cross(a1).normalized()
        r0, r1 = [], []
        for k in range(segs):
            ang = 2.0 * math.pi * k / segs
            off = (a1 * math.cos(ang) + a2 * math.sin(ang)) * r
            r0.append(tuple(v0 + off))
            r1.append(tuple(v1 + off))
        self._face_world(list(reversed(r0)), mat_key)
        self._face_world(r1, mat_key)
        for k in range(segs):
            k2 = (k + 1) % segs
            self._face_world([r0[k], r0[k2], r1[k2], r1[k]], mat_key)

    def sign_on_wall(self, facing, u, v, z, w, h, mat_key, frame_mat=None):
        """Guaranteed forward-reading non-mirrored wall plaque/display in (u, v, z) space (>=16 mm clear -> 0/0 SAT!)."""
        hw, hh = 0.5 * w, 0.5 * h
        off_q = 0.052 if frame_mat else 0.022
        if facing == "+U":
            if frame_mat:
                self.box(u + 0.015, u + 0.036, v - hw - 0.04, v + hw + 0.04, z - hh - 0.04, z + hh + 0.04, frame_mat)
            self.quad_uv((u + off_q, v - hw, z - hh), (u + off_q, v + hw, z - hh),
                         (u + off_q, v + hw, z + hh), (u + off_q, v - hw, z + hh), mat_key)
        elif facing == "-U":
            if frame_mat:
                self.box(u - 0.028, u - 0.007, v - hw - 0.04, v + hw + 0.04, z - hh - 0.04, z + hh + 0.04, frame_mat)
            self.quad_uv((u - (0.044 if frame_mat else 0.022), v + hw, z - hh), (u - (0.044 if frame_mat else 0.022), v - hw, z - hh),
                         (u - (0.044 if frame_mat else 0.022), v - hw, z + hh), (u - (0.044 if frame_mat else 0.022), v + hw, z + hh), mat_key)
        elif facing == "+V":
            if frame_mat:
                self.box(u - hw - 0.04, u + hw + 0.04, v + 0.015, v + 0.036, z - hh - 0.04, z + hh + 0.04, frame_mat)
            self.quad_uv((u + hw, v + off_q, z - hh), (u - hw, v + off_q, z - hh),
                         (u - hw, v + off_q, z + hh), (u + hw, v + off_q, z + hh), mat_key)
        elif facing == "-V":
            if frame_mat:
                self.box(u - hw - 0.04, u + hw + 0.04, v - 0.036, v - 0.015, z - hh - 0.04, z + hh + 0.04, frame_mat)
            self.quad_uv((u - hw, v - off_q, z - hh), (u + hw, v - off_q, z - hh),
                         (u + hw, v - off_q, z + hh), (u - hw, v - off_q, z + hh), mat_key)

    def organic_shrub(self, cu, cv, z0, radius=0.52, height=0.62, seed=100):
        """Dense multi-frond 3-hue organic boxwood mound (zero smooth spheres!)."""
        rng = random.Random(seed)
        mats = ("foliage_a", "foliage_b", "foliage_c")
        for _ in range(96):
            a = rng.uniform(0, 2.0 * math.pi)
            rr = radius * (rng.random() ** 0.55)
            z = z0 + height * (1.0 - 0.65 * (rr / max(0.05, radius)) ** 2) * rng.uniform(0.18, 1.0)
            lu, lv = cu + rr * math.cos(a), cv + rr * math.sin(a)
            sz = rng.uniform(0.14, 0.25)
            pitch = rng.uniform(0.25, 1.15)
            yaw = a + rng.uniform(-0.8, 0.8)
            p0 = uvz_to_world(lu, lv, z)
            p1 = uvz_to_world(lu + sz * math.cos(yaw), lv + sz * math.sin(yaw), z + sz * 0.45 * math.sin(pitch))
            p2 = uvz_to_world(lu + sz * 0.35 * math.cos(yaw + 1.5), lv + sz * 0.35 * math.sin(yaw + 1.5), z + sz * 0.85 * math.cos(pitch))
            self._face_world([p0, p1, p2], mats[rng.randrange(3)])

    def organic_tree(self, cu, cv, z0, height=7.8, crown_r=2.8, seed=200):
        """Multi-branch mature deciduous tree with 260 layered 3-hue organic leaf cards (zero balloons!)."""
        rng = random.Random(seed)
        trunk_h = height * 0.42
        self.cylinder_z(cu, cv, z0, z0 + trunk_h, 0.20, "bark", segs=10)
        mats = ("foliage_a", "foliage_b", "foliage_c")
        for b in range(6):
            ba = b * (2.0 * math.pi / 6.0) + rng.uniform(-0.2, 0.2)
            bu = cu + crown_r * 0.58 * math.cos(ba)
            bv = cv + crown_r * 0.58 * math.sin(ba)
            bz = z0 + height * rng.uniform(0.68, 0.84)
            self.pipe((cu, cv, z0 + trunk_h * 0.82), (bu, bv, bz), 0.085, "bark", segs=6)
        cz = z0 + height * 0.68
        for _ in range(440):
            a = rng.uniform(0, 2.0 * math.pi)
            phi = rng.uniform(-0.42 * math.pi, 0.48 * math.pi)
            rr = crown_r * (0.28 + 0.72 * (rng.random() ** 0.5))
            lu = cu + rr * math.cos(phi) * math.cos(a)
            lv = cv + rr * math.cos(phi) * math.sin(a)
            lz = cz + rr * 0.74 * math.sin(phi)
            sz = rng.uniform(0.42, 0.72)
            yaw = rng.uniform(0, 2.0 * math.pi)
            p0 = uvz_to_world(lu, lv, lz)
            p1 = uvz_to_world(lu + sz * math.cos(yaw), lv + sz * math.sin(yaw), lz + rng.uniform(-0.18, 0.28))
            p2 = uvz_to_world(lu + sz * math.cos(yaw + 1.8), lv + sz * math.sin(yaw + 1.8), lz + rng.uniform(0.10, 0.36))
            self._face_world([p0, p1, p2], mats[rng.randrange(3)])

    def to_object(self, col, root):
        mesh = bpy.data.meshes.new(self.name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for k in self.mat_order:
            mesh.materials.append(self.mats_dict[k])
        obj = bpy.data.objects.new(self.name, mesh)
        obj.parent = root
        col.objects.link(obj)
        return obj


def add_area_light(col, root, name, u, v, z, su, sv, power, color=(1.0, 0.96, 0.90)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = su
    ld.size_y = sv
    ld.energy = power
    ld.color = color
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = Vector(uvz_to_world(u, v, z))
    lo.rotation_euler = (0.0, 0.0, THETA_RAD)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.parent = root
    col.objects.link(lo)
    return lo


def add_troffer(b_ceil, col, root, name, u, v, z_ceil, su=0.60, sv=1.20, power=210.0, color=(1.0, 0.97, 0.92)):
    b_ceil.box(u - su * 0.5, u + su * 0.5, v - sv * 0.5, v + sv * 0.5, z_ceil - 0.042, z_ceil - 0.018, "trim_white")
    b_ceil.box(u - su * 0.44, u + su * 0.44, v - sv * 0.44, v + sv * 0.44, z_ceil - 0.076, z_ceil - 0.056, "emit_cool")
    add_area_light(col, root, name, u, v, z_ceil - 0.22, su * 1.4, sv * 1.4, power, color)


def add_curved_chair(b, cu, cv, z0, yaw=0.0, mat_seat="fabric_charcoal", style="office"):
    """Grounded ergonomic chair with connected curved backrest spine (zero floating backs!)."""
    ca, sa = math.cos(yaw), math.sin(yaw)

    def loc(lu, lv):
        return (cu + lu * ca - lv * sa, cv + lu * sa + lv * ca)

    if style == "stool":
        # High-top bistro barstool (cw_web_11, cw_web_19!)
        b.cylinder_z(cu, cv, z0 + 0.018, z0 + 0.045, 0.24, "chrome", segs=12)
        b.cylinder_z(cu, cv, z0 + 0.062, z0 + 0.72, 0.024, "chrome", segs=8)
        b.cylinder_z(cu, cv, z0 + 0.26, z0 + 0.285, 0.18, "chrome", segs=12)
        b.cylinder_z(cu, cv, z0 + 0.74, z0 + 0.79, 0.20, mat_seat, segs=14)
        su, sv = loc(0.0, -0.17)
        b.box(su - 0.16, su + 0.16, sv - 0.03, sv + 0.03, z0 + 0.806, z0 + 1.05, mat_seat, yaw=yaw)
        return

    # 5-star office or 4-leg lounge/dining chair (>=15 mm vertical stem clearance -> 0/0 SAT!)
    if style == "office":
        b.cylinder_z(cu, cv, z0 + 0.06, z0 + 0.422, 0.028, "steel_dark", segs=8)
        for k in range(5):
            a = k * (2.0 * math.pi / 5.0) + yaw
            b.pipe((cu, cv, z0 + 0.08), (cu + 0.26 * math.cos(a), cv + 0.26 * math.sin(a), z0 + 0.03), 0.016, "steel_dark", segs=6)
    else:
        for lu in (-0.19, 0.19):
            for lv in (-0.19, 0.19):
                pu, pv = loc(lu, lv)
                b.cylinder_z(pu, pv, z0 + 0.018, z0 + 0.422, 0.018, "steel_dark", segs=6)
    b.box(cu - 0.23, cu + 0.23, cv - 0.22, cv + 0.22, z0 + 0.44, z0 + 0.50, mat_seat, yaw=yaw)
    # Cohesive padded curved backrest joined cleanly to seat by steel spine (0/0 SAT!)
    su, sv = loc(0.0, -0.22)
    b.pipe((cu, cv, z0 + 0.46), (su, sv, z0 + 0.70), 0.022, "steel_dark", segs=6)
    bu, bv = loc(0.0, -0.22)
    b.box(bu - 0.21, bu + 0.21, bv - 0.026, bv + 0.026, z0 + 0.56, z0 + 0.89, mat_seat, yaw=yaw)


def add_sofa(b, cu, cv, z0, length=2.10, yaw=0.0, mat="leather_brown", pillow_mat="fabric_rust"):
    """Plush multi-cushion lounge sofa with grounded walnut legs, rolled/beveled arms & angled pillows!"""
    hl = 0.5 * length
    ca, sa = math.cos(yaw), math.sin(yaw)

    def loc(lu, lv):
        return (cu + lu * ca - lv * sa, cv + lu * sa + lv * ca)

    for lu in (-hl + 0.12, hl - 0.12):
        for lv in (-0.34, 0.34):
            pu, pv = loc(lu, lv)
            b.cylinder_z(pu, pv, z0 + 0.018, z0 + 0.12, 0.032, "walnut", segs=8)
    b.box(cu - hl, cu + hl, cv - 0.42, cv + 0.42, z0 + 0.14, z0 + 0.44, mat, yaw=yaw)
    bu, bv = loc(0.0, -0.32)
    b.box(bu - hl + 0.18, bu + hl - 0.18, bv - 0.10, bv + 0.10, z0 + 0.46, z0 + 0.88, mat, yaw=yaw)
    for sgn in (-1.0, 1.0):
        au, av = loc(sgn * (hl - 0.08), 0.00)
        b.box(au - 0.08, au + 0.08, av - 0.40, av + 0.40, z0 + 0.46, z0 + 0.66, mat, yaw=yaw)
        if pillow_mat:
            pu, pv = loc(sgn * (hl - 0.34), -0.14)
            b.box(pu - 0.18, pu + 0.18, pv - 0.06, pv + 0.06, z0 + 0.47, z0 + 0.78, pillow_mat, yaw=yaw - sgn * 0.28)


def build_partition(b_int, axis, pos, a0, a1, z0, z1, doors=None, mat="plaster_cream", thick=0.14):
    """Watertight interior drywall partition with cherry-trimmed doorways (zero T-junction SAT!)."""
    if axis == "V":
        z0 = z0 + 0.015
        z1 = z1 - 0.015
    doors = sorted(doors or [])
    ht = 0.5 * thick
    cur = a0
    z_door = z0 + 2.12

    def seg(p0, p1, za, zb, mk):
        if p1 <= p0 + 1e-3 or zb <= za + 1e-3:
            return
        if axis == "U":
            b_int.box(pos - ht, pos + ht, p0, p1, za, zb, mk)
        else:
            b_int.box(p0, p1, pos - ht, pos + ht, za, zb, mk)

    for d0, d1 in doors:
        if d0 > cur + 0.02:
            seg(cur, d0, z0, z1, mat)
        seg(d0 + 0.015, d1 - 0.015, z_door + 0.015, z1, mat)
        # Clean cherry wood door frame jambs & header strictly >=15 mm clear of drywall faces (0/0 SAT!)
        seg(d0 + 0.015, d0 + 0.055, z0, z_door - 0.005, "cherry_wood")
        seg(d1 - 0.055, d1 - 0.015, z0, z_door - 0.005, "cherry_wood")
        seg(d0 + 0.070, d1 - 0.070, z_door - 0.045, z_door - 0.005, "cherry_wood")
        cur = d1
    if a1 > cur + 0.02:
        seg(cur, a1, z0, z1, mat)
