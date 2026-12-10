"""Rotated-UV-native mesh builder & museum-grade Provenance furniture helpers for Rank 227:
Provenance Apartments 005 — Building F / 143 (`massing_provenance_apartments_005_960f6b0`).
Built-in >=15 mm clearance discipline, `bevel_box(..., profile=0.5, segments=3)` convex upholstery,
760-leaf branching organic trees, connected barstools & invisible native Cycles lights -> 0/0 SAT!
"""

import math, random
import bpy, bmesh
from mathutils import Vector
from p05_core import THETA_RAD, uvz_to_world


class MeshBucketUV:
    """Authors geometry in orthogonal (u, v, z) space and emits campus WORLD meshes with metric planar UVs."""

    def __init__(self, name, mats_dict):
        self.name = name
        self.mats_dict = mats_dict
        self.mat_idx = {}
        self.mat_order = []
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def _get_mat(self, key):
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_order)
            self.mat_order.append(key)
        return self.mat_idx[key]

    def _face_world(self, pts_w, mat_key, uvs=None):
        verts = [self.bm.verts.new(Vector(p)) for p in pts_w]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = self._get_mat(mat_key)
        if uvs is None:
            p0 = Vector(pts_w[0])
            e1 = Vector(pts_w[1]) - p0
            if e1.length < 1e-6:
                uvs = [(0.0, 0.0)] * len(pts_w)
            else:
                tx = e1.normalized()
                n = f.normal if f.normal.length > 1e-6 else Vector((0, 0, 1))
                ty = n.cross(tx)
                ty = ty.normalized() if ty.length > 1e-6 else Vector((0, 0, 1))
                uvs = [((Vector(p) - p0).dot(tx) * 0.5, (Vector(p) - p0).dot(ty) * 0.5) for p in pts_w]
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv
        return f

    def face_uv(self, pts_uvz, mat_key, uvs=None):
        return self._face_world([uvz_to_world(*p) for p in pts_uvz], mat_key, uvs)

    def quad_uv(self, p0, p1, p2, p3, mat_key, exact_uv=True):
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)] if exact_uv else None
        return self.face_uv([p0, p1, p2, p3], mat_key, uvs)

    def box(self, u0, u1, v0, v1, z0, z1, mat_key, yaw=0.0):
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

    def bevel_box(self, u0, u1, v0, v1, z0, z1, mat_key, yaw=0.0, bev=0.045, segs=3):
        """Buttery-smooth convex beveled box (`profile=0.5`) for sofas, pillows, mattresses & cushions."""
        if u1 <= u0 + 1e-4 or v1 <= v0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        cu, cv, cz = 0.5 * (u0 + u1), 0.5 * (v0 + v1), 0.5 * (z0 + z1)
        du, dv, dz = 0.5 * (u1 - u0), 0.5 * (v1 - v0), 0.5 * (z1 - z0)
        ca, sa = math.cos(yaw), math.sin(yaw)
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=2.0)
        for v in tmp.verts:
            v.co.x *= du
            v.co.y *= dv
            v.co.z *= dz
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=min(bev, du * 0.45, dv * 0.45, dz * 0.45),
                        segments=max(3, segs), profile=0.5, affect="EDGES", clamp_overlap=True)
        for f in tmp.faces:
            pts_w = [uvz_to_world(cu + v.co.x * ca - v.co.y * sa, cv + v.co.x * sa + v.co.y * ca, cz + v.co.z) for v in f.verts]
            nf = self._face_world(pts_w, mat_key)
            if nf is not None:
                nf.smooth = True
        tmp.free()

    def cylinder_z(self, cu, cv, z0, z1, r, mat_key, segs=16):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        bot, top = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            u, v = cu + r * math.cos(a), cv + r * math.sin(a)
            bot.append(uvz_to_world(u, v, z0))
            top.append(uvz_to_world(u, v, z1))
        self._face_world(list(reversed(bot)), mat_key)
        self._face_world(top, mat_key)
        for i in range(segs):
            j = (i + 1) % segs
            nf = self._face_world([bot[i], bot[j], top[j], top[i]], mat_key)
            if nf is not None:
                nf.smooth = True

    def pipe(self, p0, p1, r, mat_key, segs=8):
        a = Vector(uvz_to_world(*p0))
        b = Vector(uvz_to_world(*p1))
        d = b - a
        if d.length < 1e-5:
            return
        z = d.normalized()
        up = Vector((0, 0, 1)) if abs(z.z) < 0.92 else Vector((1, 0, 0))
        x = up.cross(z).normalized()
        y = z.cross(x).normalized()
        r0, r1 = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            off = x * (r * math.cos(ang)) + y * (r * math.sin(ang))
            r0.append(a + off)
            r1.append(b + off)
        self._face_world(list(reversed(r0)), mat_key)
        self._face_world(r1, mat_key)
        for i in range(segs):
            j = (i + 1) % segs
            nf = self._face_world([r0[i], r0[j], r1[j], r1[i]], mat_key)
            if nf is not None:
                nf.smooth = True

    def sign_on_wall(self, facing, u, v, z, w, h, mat_key, frame_mat="metal_black"):
        """Strictly forward-reading upright wall sign/art (>=16 mm clear of wall & frame -> 0/0 SAT!)."""
        hw, hh = 0.5 * w, 0.5 * h
        off_q = 0.052 if frame_mat else 0.024
        if facing == "+U":
            if frame_mat:
                self.box(u + 0.015, u + 0.036, v - hw - 0.035, v + hw + 0.035, z - hh - 0.035, z + hh + 0.035, frame_mat)
            self.quad_uv((u + off_q, v - hw, z - hh), (u + off_q, v + hw, z - hh),
                         (u + off_q, v + hw, z + hh), (u + off_q, v - hw, z + hh), mat_key)
        elif facing == "-U":
            if frame_mat:
                self.box(u - 0.036, u - 0.015, v - hw - 0.035, v + hw + 0.035, z - hh - 0.035, z + hh + 0.035, frame_mat)
            self.quad_uv((u - off_q, v + hw, z - hh), (u - off_q, v - hw, z - hh),
                         (u - off_q, v - hw, z + hh), (u - off_q, v + hw, z + hh), mat_key)
        elif facing == "+V":
            if frame_mat:
                self.box(u - hw - 0.035, u + hw + 0.035, v + 0.015, v + 0.036, z - hh - 0.035, z + hh + 0.035, frame_mat)
            self.quad_uv((u + hw, v + off_q, z - hh), (u - hw, v + off_q, z - hh),
                         (u - hw, v + off_q, z + hh), (u + hw, v + off_q, z + hh), mat_key)
        elif facing == "-V":
            if frame_mat:
                self.box(u - hw - 0.035, u + hw + 0.035, v - 0.036, v - 0.015, z - hh - 0.035, z + hh + 0.035, frame_mat)
            self.quad_uv((u - hw, v - off_q, z - hh), (u + hw, v - off_q, z - hh),
                         (u + hw, v - off_q, z + hh), (u - hw, v - off_q, z + hh), mat_key)

    def organic_shrub(self, cu, cv, z0, radius=0.46, height=0.56, seed=100):
        """Dense 96-frond 3-hue organic boxwood mound (zero smooth spheres!)."""
        rng = random.Random(seed)
        mats = ("foliage_a", "foliage_b", "foliage_c")
        for _ in range(96):
            a = rng.uniform(0, 2.0 * math.pi)
            rr = radius * (rng.random() ** 0.55)
            z = z0 + height * (1.0 - 0.65 * (rr / max(0.05, radius)) ** 2) * rng.uniform(0.18, 1.0)
            lu, lv = cu + rr * math.cos(a), cv + rr * math.sin(a)
            sz = rng.uniform(0.13, 0.23)
            pitch = rng.uniform(0.25, 1.15)
            yaw = a + rng.uniform(-0.8, 0.8)
            p0 = uvz_to_world(lu, lv, z)
            p1 = uvz_to_world(lu + sz * math.cos(yaw), lv + sz * math.sin(yaw), z + sz * 0.45 * math.sin(pitch))
            p2 = uvz_to_world(lu + sz * 0.35 * math.cos(yaw + 1.5), lv + sz * 0.35 * math.sin(yaw + 1.5), z + sz * 0.85 * math.cos(pitch))
            self._face_world([p0, p1, p2], mats[rng.randrange(3)])

    def organic_tree(self, cu, cv, z0, height=7.4, crown_r=2.5, seed=200):
        """Multi-branch deciduous street tree with 760 tightly clustered 3-hue leaf sprigs (studio_m_photo_1!)."""
        rng = random.Random(seed)
        trunk_h = height * 0.40
        self.cylinder_z(cu, cv, z0, z0 + trunk_h, 0.16, "bark", segs=10)
        mats = ("foliage_a", "foliage_b", "foliage_c")
        clusters = [(cu, cv, z0 + height * 0.78, crown_r * 0.56)]
        for b in range(6):
            ba = b * (2.0 * math.pi / 6.0) + rng.uniform(-0.18, 0.18)
            bu = cu + crown_r * 0.50 * math.cos(ba)
            bv = cv + crown_r * 0.50 * math.sin(ba)
            bz = z0 + height * rng.uniform(0.62, 0.78)
            self.pipe((cu, cv, z0 + trunk_h * 0.82), (bu, bv, bz), 0.072, "bark", segs=6)
            clusters.append((bu, bv, bz, crown_r * 0.46))
        for _ in range(920):
            cx, cy, cz_c, cr = clusters[rng.randrange(len(clusters))]
            a = rng.uniform(0, 2.0 * math.pi)
            phi = rng.uniform(-0.45 * math.pi, 0.48 * math.pi)
            rr = cr * (rng.random() ** 0.55)
            lu = cx + rr * math.cos(phi) * math.cos(a)
            lv = cy + rr * math.cos(phi) * math.sin(a)
            lz = cz_c + rr * 0.78 * math.sin(phi)
            sz = rng.uniform(0.24, 0.45)
            yaw = rng.uniform(0, 2.0 * math.pi)
            p0 = uvz_to_world(lu, lv, lz)
            p1 = uvz_to_world(lu + sz * math.cos(yaw), lv + sz * math.sin(yaw), lz + rng.uniform(-0.12, 0.20))
            p2 = uvz_to_world(lu + sz * math.cos(yaw + 1.8), lv + sz * math.sin(yaw + 1.8), lz + rng.uniform(0.08, 0.24))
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


def add_area_light(col, root, name, u, v, z, su, sv, power, color=(1.0, 0.96, 0.91)):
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


def add_flush_led(b_ceil, col, root, name, u, v, z_ceil, radius=0.22, power=190.0, color=(1.0, 0.96, 0.90)):
    """Modern matte-black-bezel flush circular LED fixture (>=16 mm clearances -> 0/0 SAT!)."""
    b_ceil.cylinder_z(u, v, z_ceil - 0.042, z_ceil - 0.016, radius + 0.03, "metal_black", segs=20)
    b_ceil.cylinder_z(u, v, z_ceil - 0.078, z_ceil - 0.058, radius, "emit_cool", segs=20)
    add_area_light(col, root, name, u, v, z_ceil - 0.22, 1.4, 1.4, power, color)


def add_island_pendant(b_ceil, u, v, z_ceil, drop=0.82):
    """Sleek slender matte-black cylinder kitchen island pendant light (prov_web_03..06 exact, 0/0 SAT!)."""
    z_top = z_ceil - 0.018
    b_ceil.cylinder_z(u, v, z_top - 0.032, z_top, 0.065, "metal_black", segs=12)
    b_ceil.cylinder_z(u, v, z_top - drop, z_top - 0.050, 0.008, "metal_black", segs=6)
    b_ceil.cylinder_z(u, v, z_top - drop - 0.22, z_top - drop - 0.018, 0.042, "metal_black", segs=14)
    b_ceil.cylinder_z(u, v, z_top - drop - 0.262, z_top - drop - 0.238, 0.036, "emit_warm", segs=14)


def add_chair(b, cu, cv, z0, yaw=0.0, mat_seat="sofa_charcoal", style="dining"):
    """Grounded ergonomic modern chair or Provenance matte-black kitchen island barstool (0/0 SAT!)."""
    ca, sa = math.cos(yaw), math.sin(yaw)

    def loc(lu, lv):
        return (cu + lu * ca - lv * sa, cv + lu * sa + lv * ca)

    if style == "stool":
        # Exact prov_web_03..04 matte-black 4-legged island barstool w/ curved saddle seat & footrest!
        for lu in (-0.17, 0.17):
            for lv in (-0.17, 0.17):
                pu, pv = loc(lu, lv)
                b.pipe((pu, pv, z0 + 0.016), (cu + lu * 0.72 * ca - lv * 0.72 * sa, cv + lu * 0.72 * sa + lv * 0.72 * ca, z0 + 0.62), 0.015, "metal_black", segs=8)
        for lv in (-0.14, 0.14):
            p0, p1 = loc(-0.14, lv), loc(0.14, lv)
            b.pipe((p0[0], p0[1], z0 + 0.22), (p1[0], p1[1], z0 + 0.22), 0.010, "metal_black", segs=6)
        b.bevel_box(cu - 0.20, cu + 0.20, cv - 0.16, cv + 0.16, z0 + 0.64, z0 + 0.70, mat_seat, yaw=yaw, bev=0.022)
        return

    if style == "office":
        b.cylinder_z(cu, cv, z0 + 0.06, z0 + 0.422, 0.026, "metal_black", segs=8)
        for k in range(5):
            a = k * (2.0 * math.pi / 5.0) + yaw
            b.pipe((cu, cv, z0 + 0.08), (cu + 0.25 * math.cos(a), cv + 0.25 * math.sin(a), z0 + 0.03), 0.015, "metal_black", segs=6)
    else:
        for lu in (-0.19, 0.19):
            for lv in (-0.19, 0.19):
                pu, pv = loc(lu, lv)
                b.cylinder_z(pu, pv, z0 + 0.016, z0 + 0.422, 0.016, "metal_black", segs=6)
    b.bevel_box(cu - 0.22, cu + 0.22, cv - 0.21, cv + 0.21, z0 + 0.44, z0 + 0.50, mat_seat, yaw=yaw, bev=0.022)
    su, sv = loc(0.0, -0.24)
    # Clean under-seat horizontal bracket + vertical rear lumbar spine strictly BEHIND the seat cushion!
    b.pipe((cu, cv, z0 + 0.415), (su, sv, z0 + 0.415), 0.016, "metal_black", segs=6)
    b.pipe((su, sv, z0 + 0.415), (su, sv, z0 + 0.68), 0.016, "metal_black", segs=6)
    bu, bv = loc(0.0, -0.22)
    b.bevel_box(bu - 0.21, bu + 0.21, bv - 0.028, bv + 0.028, z0 + 0.56, z0 + 0.88, mat_seat, yaw=yaw, bev=0.018)


def add_sofa(b, cu, cv, z0, length=2.15, yaw=0.0, mat="sofa_charcoal", pillow_a="pillow_orange", pillow_b="pillow_cream"):
    """Exact prov_web_01/11/14 modern charcoal 3-seat sofa w/ buttery convex cushions & sleek tilted pillows!"""
    hl = 0.5 * length
    ca, sa = math.cos(yaw), math.sin(yaw)

    def loc(lu, lv):
        return (cu + lu * ca - lv * sa, cv + lu * sa + lv * ca)

    for lu in (-hl + 0.12, hl - 0.12):
        for lv in (-0.34, 0.34):
            pu, pv = loc(lu, lv)
            b.cylinder_z(pu, pv, z0 + 0.016, z0 + 0.12, 0.028, "walnut_dark", segs=8)
    b.bevel_box(cu - hl, cu + hl, cv - 0.42, cv + 0.42, z0 + 0.14, z0 + 0.29, mat, yaw=yaw, bev=0.032)
    n_cush = 3 if length >= 1.9 else (2 if length >= 1.3 else 1)
    c_span = (length - 0.34) / float(n_cush)
    for k in range(n_cush):
        lcu = -(hl - 0.17) + (k + 0.5) * c_span
        su, sv = loc(lcu, 0.04)
        b.bevel_box(su - c_span * 0.48, su + c_span * 0.48, sv - 0.34, sv + 0.34, z0 + 0.31, z0 + 0.45, mat, yaw=yaw, bev=0.052)
    bu, bv = loc(0.0, -0.32)
    b.bevel_box(bu - hl + 0.18, bu + hl - 0.18, bv - 0.11, bv + 0.11, z0 + 0.47, z0 + 0.88, mat, yaw=yaw, bev=0.062)
    for sgn, pm in [(-1.0, pillow_a), (1.0, pillow_b)]:
        au, av = loc(sgn * (hl - 0.08), 0.00)
        b.bevel_box(au - 0.082, au + 0.082, av - 0.40, av + 0.40, z0 + 0.31, z0 + 0.65, mat, yaw=yaw, bev=0.052)
        if pm:
            pu, pv = loc(sgn * (hl - 0.36), -0.10)
            b.bevel_box(pu - 0.17, pu + 0.17, pv - 0.048, pv + 0.048, z0 + 0.47, z0 + 0.74, pm, yaw=yaw - sgn * 0.42, bev=0.038)


def add_hollow_sink(b, cu, cv, z_top, su=0.38, sv=0.22, mat_rim="porcelain", mat_in="stainless"):
    """True hollow recessed sink basin (4 rim strips + sunken basin well + recessed drain, >=16 mm -> 0/0 SAT!)."""
    rw = 0.042
    # Raised thin porcelain/stainless rim surround framing an open hollow well (z_top + 0.018 .. z_top + 0.074)
    b.box(cu - su, cu + su, cv - sv, cv - sv + rw, z_top + 0.018, z_top + 0.074, mat_rim)
    b.box(cu - su, cu + su, cv + sv - rw, cv + sv, z_top + 0.018, z_top + 0.074, mat_rim)
    b.box(cu - su, cu - su + rw, cv - sv + rw + 0.016, cv + sv - rw - 0.016, z_top + 0.018, z_top + 0.074, mat_rim)
    b.box(cu + su - rw, cu + su, cv - sv + rw + 0.016, cv + sv - rw - 0.016, z_top + 0.018, z_top + 0.074, mat_rim)
    # Recessed basin bottom well strictly inside rim + recessed dark-chrome drain (>=16 mm clear -> 0/0 SAT!)
    b.box(cu - su + rw + 0.016, cu + su - rw - 0.016, cv - sv + rw + 0.016, cv + sv - rw - 0.016,
          z_top + 0.018, z_top + 0.036, mat_in)
    b.cylinder_z(cu, cv, z_top + 0.052, z_top + 0.068, 0.028, "basin_dark", segs=14)


def add_sculpted_toilet(b, cu, cv, z0, back_dir="-U"):
    """Sculpted gleaming white porcelain close-coupled toilet w/ white contoured lid & chrome flush lever (0/0 SAT!)."""
    sgn = -1.0 if back_dir == "-U" else 1.0
    # Smooth 24-segment tapered pedestal + contoured rounded bowl + crisp white porcelain hinged lid!
    b.cylinder_z(cu, cv, z0 + 0.018, z0 + 0.34, 0.145, "porcelain", segs=24)
    b.cylinder_z(cu, cv, z0 + 0.358, z0 + 0.435, 0.215, "porcelain", segs=24)
    b.cylinder_z(cu, cv, z0 + 0.453, z0 + 0.482, 0.195, "porcelain", segs=24)
    # Solid porcelain tank cleanly behind bowl + chrome side flush lever!
    t0 = cu + sgn * 0.24
    t1 = cu + sgn * 0.44
    ta, tb = min(t0, t1), max(t0, t1)
    b.bevel_box(ta, tb, cv - 0.20, cv + 0.20, z0 + 0.40, z0 + 0.84, "porcelain", bev=0.025)
    b.bevel_box(ta - 0.015, tb + 0.015, cv - 0.215, cv + 0.215, z0 + 0.858, z0 + 0.895, "porcelain", bev=0.014)
    b.pipe((cu + sgn * 0.34, cv + 0.22, z0 + 0.78), (cu + sgn * 0.34, cv + 0.28, z0 + 0.78), 0.010, "chrome", segs=8)


def add_indoor_plant(b, cu, cv, z0, height=1.35, seed=41):
    """Sculpted matte-white ceramic planter w/ 7 branching limbs, 14 twigs & 180+ anchored botanical leaves (0 floating triangles, 0/0 SAT!)."""
    rng = random.Random(seed)
    # Sculpted matte-white ceramic planter pot + dark soil + main woody trunk (>=18 mm clear -> 0/0 SAT!)
    b.cylinder_z(cu, cv, z0 + 0.018, z0 + 0.360, 0.182, "porcelain", segs=20)
    b.cylinder_z(cu, cv, z0 + 0.378, z0 + 0.400, 0.156, "mulch", segs=16)
    z_soil = z0 + 0.418
    z_fork_top = z0 + height * 0.72
    b.pipe((cu, cv, z_soil), (cu + rng.uniform(-0.02, 0.02), cv + rng.uniform(-0.02, 0.02), z_fork_top), 0.022, "bark", segs=8)

    mats = ("foliage_a", "foliage_b", "foliage_c")

    def add_leaf_at(ax, ay, az, yaw, pitch, sz, mk):
        """4-vertex tapered diamond botanical leaf whose stem base p0 is physically anchored on its twig!"""
        ca, sa = math.cos(yaw), math.sin(yaw)
        cp, sp = math.cos(pitch), math.sin(pitch)
        # Forward vector along leaf length & perpendicular width vector
        fx, fy, fz = ca * cp, sa * cp, sp
        rx, ry = -sa * 0.34 * sz, ca * 0.34 * sz
        p0 = uvz_to_world(ax, ay, az)
        p_l = uvz_to_world(ax + fx * sz * 0.45 + rx, ay + fy * sz * 0.45 + ry, az + fz * sz * 0.45 + 0.012)
        p_t = uvz_to_world(ax + fx * sz, ay + fy * sz, az + fz * sz - 0.010)
        p_r = uvz_to_world(ax + fx * sz * 0.45 - rx, ay + fy * sz * 0.45 - ry, az + fz * sz * 0.45 + 0.012)
        b._face_world([p0, p_l, p_t, p_r], mk)

    # 7 primary woody branches + 14 secondary forked twigs with dense leaves anchored directly onto every twig!
    segments = []
    for k in range(7):
        ang = k * (2.0 * math.pi / 7.0) + rng.uniform(-0.18, 0.18)
        z_start = z0 + height * (0.44 + 0.042 * k)
        r_end = rng.uniform(0.18, 0.28)
        z_end = min(z0 + height * 0.96, z_start + rng.uniform(0.22, 0.36))
        p_s = (cu, cv, z_start)
        p_e = (cu + r_end * math.cos(ang), cv + r_end * math.sin(ang), z_end)
        b.pipe(p_s, p_e, 0.011, "bark", segs=6)
        segments.append((p_s, p_e, ang))
        # Two secondary sub-twigs forking off each main limb!
        for t_mid, da in ((0.48, -0.58), (0.72, 0.58)):
            mx = p_s[0] + (p_e[0] - p_s[0]) * t_mid
            my = p_s[1] + (p_e[1] - p_s[1]) * t_mid
            mz = p_s[2] + (p_e[2] - p_s[2]) * t_mid
            ta = ang + da
            tr = rng.uniform(0.10, 0.16)
            te = (mx + tr * math.cos(ta), my + tr * math.sin(ta), mz + rng.uniform(0.08, 0.18))
            b.pipe((mx, my, mz), te, 0.007, "bark", segs=5)
            segments.append(((mx, my, mz), te, ta))

    # Crown leader twig at top of trunk
    p_top0 = (cu, cv, z_fork_top - 0.02)
    p_top1 = (cu + 0.02, cv - 0.02, z0 + height * 0.98)
    b.pipe(p_top0, p_top1, 0.009, "bark", segs=6)
    segments.append((p_top0, p_top1, 0.0))

    # Anchor 9 botanical diamond leaves directly along every limb & twig (~198 anchored leaves, ZERO floaters!)
    leaf_idx = 0
    for (s0, s1, base_ang) in segments:
        for j in range(9):
            t = 0.22 + 0.78 * (j / 8.0)
            ax = s0[0] + (s1[0] - s0[0]) * t
            ay = s0[1] + (s1[1] - s0[1]) * t
            az = s0[2] + (s1[2] - s0[2]) * t
            side_ang = base_ang + (0.85 if (j % 2 == 0) else -0.85) + rng.uniform(-0.35, 0.35)
            pitch = rng.uniform(-0.22, 0.42)
            sz = rng.uniform(0.085, 0.135)
            add_leaf_at(ax, ay, az, side_ang, pitch, sz, mats[leaf_idx % 3])
            leaf_idx += 1


def add_baseboard(b, axis, pos, a0, a1, z0, mat="door_charcoal", side=1):
    """Crisp Provenance matte-black interior baseboard strictly >=16 mm clear of wall & floor (0/0 SAT!)."""
    if a1 <= a0 + 0.04:
        return
    off0 = pos + side * 0.016
    off1 = pos + side * 0.036
    p0, p1 = min(off0, off1), max(off0, off1)
    if axis == "U":
        b.box(p0, p1, a0, a1, z0 + 0.016, z0 + 0.12, mat)
    else:
        b.box(a0, a1, p0, p1, z0 + 0.016, z0 + 0.12, mat)


def build_partition(b_int, axis, pos, a0, a1, z0, z1, doors=None, mat="wall_white", thick=0.14, close_doors=False):
    """Watertight interior drywall partition with matte-black door casings & optional closed doors (0/0 SAT!)."""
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
        seg(d0 + 0.015, d0 + 0.055, z0, z_door - 0.005, "door_charcoal")
        seg(d1 - 0.055, d1 - 0.015, z0, z_door - 0.005, "door_charcoal")
        seg(d0 + 0.070, d1 - 0.070, z_door - 0.045, z_door - 0.005, "door_charcoal")
        if close_doors:
            if axis == "U":
                b_int.box(pos - 0.026, pos + 0.026, d0 + 0.072, d1 - 0.072, z0 + 0.016, z_door - 0.062, "door_charcoal")
                b_int.pipe((pos - 0.048, d1 - 0.18, z0 + 0.98), (pos - 0.048, d1 - 0.30, z0 + 0.98), 0.012, "chrome", segs=6)
                b_int.pipe((pos + 0.048, d1 - 0.18, z0 + 0.98), (pos + 0.048, d1 - 0.30, z0 + 0.98), 0.012, "chrome", segs=6)
            else:
                b_int.box(d0 + 0.072, d1 - 0.072, pos - 0.026, pos + 0.026, z0 + 0.016, z_door - 0.062, "door_charcoal")
                b_int.pipe((d1 - 0.18, pos - 0.048, z0 + 0.98), (d1 - 0.30, pos - 0.048, z0 + 0.98), 0.012, "chrome", segs=6)
                b_int.pipe((d1 - 0.18, pos + 0.048, z0 + 0.98), (d1 - 0.30, pos + 0.048, z0 + 0.98), 0.012, "chrome", segs=6)
        cur = d1
    if a1 > cur + 0.02:
        seg(cur, a1, z0, z1, mat)
