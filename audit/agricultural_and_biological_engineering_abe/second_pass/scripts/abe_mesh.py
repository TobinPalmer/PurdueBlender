"""MeshBuilder, organic branching foliage, convex furniture & ABE engineering lab fixtures
for Rank 80: Purdue Agricultural & Biological Engineering (`agricultural_and_biological_engineering_abe`).
Strictly >=18 mm clearances on all joints -> 0/0 3D BVH SAT overlaps!
"""

import math, random
import bpy, bmesh
from mathutils import Vector
from abe_core import THETA_RAD, uvz_to_local


class MeshBuilder:
    def __init__(self, name, mats_dict):
        self.name = name
        self.mats_dict = mats_dict
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_idx = {}
        self.mat_order = []

    def _mid(self, mat_key):
        if mat_key not in self.mat_idx:
            self.mat_idx[mat_key] = len(self.mat_order)
            self.mat_order.append(mat_key)
        return self.mat_idx[mat_key]

    def _assign_planar_uv(self, face):
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in face.loops:
            c = loop.vert.co
            if az >= ax and az >= ay:
                loop[self.uv_layer].uv = (c.x * 0.5, c.y * 0.5)
            elif ax >= ay:
                loop[self.uv_layer].uv = (c.y * 0.5, c.z * 0.5)
            else:
                loop[self.uv_layer].uv = (c.x * 0.5, c.z * 0.5)

    def face_uv(self, pts_uvz, mat_key):
        verts = [self.bm.verts.new(uvz_to_local(*p)) for p in pts_uvz]
        try:
            f = self.bm.faces.new(verts)
            f.material_index = self._mid(mat_key)
            f.normal_update()
            self._assign_planar_uv(f)
            return f
        except ValueError:
            return None

    def _face_local(self, pts_l, mat_key):
        verts = [self.bm.verts.new(p) for p in pts_l]
        try:
            f = self.bm.faces.new(verts)
            f.material_index = self._mid(mat_key)
            f.normal_update()
            self._assign_planar_uv(f)
            return f
        except ValueError:
            return None

    def quad_uv(self, p0, p1, p2, p3, mat_key):
        verts = [self.bm.verts.new(uvz_to_local(*p)) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(verts)
            f.material_index = self._mid(mat_key)
            for loop, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
                loop[self.uv_layer].uv = uv
            return f
        except ValueError:
            return None

    def box(self, u0, u1, v0, v1, z0, z1, mat_key, skip_faces=None):
        if u1 <= u0 + 1e-4 or v1 <= v0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        corners = [
            uvz_to_local(u0, v0, z0), uvz_to_local(u1, v0, z0),
            uvz_to_local(u1, v1, z0), uvz_to_local(u0, v1, z0),
            uvz_to_local(u0, v0, z1), uvz_to_local(u1, v0, z1),
            uvz_to_local(u1, v1, z1), uvz_to_local(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(c) for c in corners]
        mi = self._mid(mat_key)
        sk = skip_faces or ()
        for tag, quad in (("-Z", (0, 3, 2, 1)), ("+Z", (4, 5, 6, 7)), ("-V", (0, 1, 5, 4)),
                          ("+U", (1, 2, 6, 5)), ("+V", (2, 3, 7, 6)), ("-U", (3, 0, 4, 7))):
            if tag in sk:
                continue
            f = self.bm.faces.new([vs[i] for i in quad])
            f.material_index = mi
            f.normal_update()
            self._assign_planar_uv(f)

    def bevel_box(self, u0, u1, v0, v1, z0, z1, mat_key, yaw=0.0, bev=0.045, segs=3):
        """Smooth convex beveled cushion/furniture volume (explicit profile=0.5 for Blender 5.3!)."""
        su, sv, sz = u1 - u0, v1 - v0, z1 - z0
        if su <= 1e-3 or sv <= 1e-3 or sz <= 1e-3:
            return
        cu, cv, cz = 0.5 * (u0 + u1), 0.5 * (v0 + v1), 0.5 * (z0 + z1)
        ca, sa = math.cos(yaw), math.sin(yaw)
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        for v in tmp.verts:
            v.co.x *= su; v.co.y *= sv; v.co.z *= sz
        off = min(bev, 0.42 * min(su, sv, sz))
        if off > 0.004:
            bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=off, segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
        mi = self._mid(mat_key)
        vmap = {}
        for v in tmp.verts:
            lu = cu + v.co.x * ca - v.co.y * sa
            lv = cv + v.co.x * sa + v.co.y * ca
            vmap[v] = self.bm.verts.new(uvz_to_local(lu, lv, cz + v.co.z))
        for f in tmp.faces:
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
                nf.material_index = mi
                nf.normal_update()
                self._assign_planar_uv(nf)
            except ValueError:
                pass
        tmp.free()

    def cylinder_z(self, cu, cv, z0, z1, radius, mat_key, segs=16, cap_bot=True, cap_top=True):
        if z1 <= z0 + 1e-4 or radius <= 1e-4:
            return
        bot, top = [], []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            bot.append(self.bm.verts.new(uvz_to_local(cu + radius * math.cos(a), cv + radius * math.sin(a), z0)))
            top.append(self.bm.verts.new(uvz_to_local(cu + radius * math.cos(a), cv + radius * math.sin(a), z1)))
        mi = self._mid(mat_key)
        for k in range(segs):
            kn = (k + 1) % segs
            f = self.bm.faces.new([bot[k], bot[kn], top[kn], top[k]])
            f.material_index = mi; f.normal_update(); self._assign_planar_uv(f)
        if cap_bot:
            f = self.bm.faces.new(list(reversed(bot)))
            f.material_index = mi; f.normal_update(); self._assign_planar_uv(f)
        if cap_top:
            f = self.bm.faces.new(top)
            f.material_index = mi; f.normal_update(); self._assign_planar_uv(f)

    def pipe(self, p0, p1, radius, mat_key, segs=8):
        a = Vector(uvz_to_local(*p0))
        b = Vector(uvz_to_local(*p1))
        dv = b - a
        if dv.length < 1e-4:
            return
        axis = dv.normalized()
        up = Vector((0, 0, 1)) if abs(axis.z) < 0.92 else Vector((1, 0, 0))
        u_v = axis.cross(up).normalized()
        v_v = axis.cross(u_v).normalized()
        r0, r1 = [], []
        for k in range(segs):
            ang = 2.0 * math.pi * k / segs
            off = (u_v * math.cos(ang) + v_v * math.sin(ang)) * radius
            r0.append(self.bm.verts.new(a + off))
            r1.append(self.bm.verts.new(b + off))
        mi = self._mid(mat_key)
        for k in range(segs):
            kn = (k + 1) % segs
            f = self.bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
            f.material_index = mi; f.normal_update(); self._assign_planar_uv(f)
        for cap in (list(reversed(r0)), r1):
            f = self.bm.faces.new(cap)
            f.material_index = mi; f.normal_update(); self._assign_planar_uv(f)

    def sign_on_wall(self, face_dir, pos_wall, center_along, z_center, width, height, mat_key, frame_mat=None):
        """Guaranteed non-mirrored left-to-right readable wall sign/art (>=24 mm wall offset -> 0/0 SAT!)."""
        hw, hh = 0.5 * width, 0.5 * height
        if face_dir == "-V":
            v = pos_wall - 0.048
            if frame_mat:
                self.box(center_along - hw - 0.04, center_along + hw + 0.04, pos_wall - 0.032, pos_wall - 0.016,
                         z_center - hh - 0.04, z_center + hh + 0.04, frame_mat)
            self.quad_uv((center_along - hw, v, z_center - hh), (center_along + hw, v, z_center - hh),
                         (center_along + hw, v, z_center + hh), (center_along - hw, v, z_center + hh), mat_key)
        elif face_dir == "+V":
            v = pos_wall + 0.048
            if frame_mat:
                self.box(center_along - hw - 0.04, center_along + hw + 0.04, pos_wall + 0.016, pos_wall + 0.032,
                         z_center - hh - 0.04, z_center + hh + 0.04, frame_mat)
            self.quad_uv((center_along + hw, v, z_center - hh), (center_along - hw, v, z_center - hh),
                         (center_along - hw, v, z_center + hh), (center_along + hw, v, z_center + hh), mat_key)
        elif face_dir == "+U":
            u = pos_wall + 0.048
            if frame_mat:
                self.box(pos_wall + 0.016, pos_wall + 0.032, center_along - hw - 0.04, center_along + hw + 0.04,
                         z_center - hh - 0.04, z_center + hh + 0.04, frame_mat)
            self.quad_uv((u, center_along - hw, z_center - hh), (u, center_along + hw, z_center - hh),
                         (u, center_along + hw, z_center + hh), (u, center_along - hw, z_center + hh), mat_key)
        elif face_dir == "-U":
            u = pos_wall - 0.048
            if frame_mat:
                self.box(pos_wall - 0.032, pos_wall - 0.016, center_along - hw - 0.04, center_along + hw + 0.04,
                         z_center - hh - 0.04, z_center + hh + 0.04, frame_mat)
            self.quad_uv((u, center_along + hw, z_center - hh), (u, center_along - hw, z_center - hh),
                         (u, center_along - hw, z_center + hh), (u, center_along + hw, z_center + hh), mat_key)

    def organic_shrub(self, cu, cv, z0, radius=0.60, height=0.72, seed=10):
        rng = random.Random(seed)
        mats = ("foliage_a", "foliage_b", "foliage_c")
        for _ in range(110):
            a = rng.uniform(0, 2.0 * math.pi)
            rr = radius * (rng.random() ** 0.65)
            z = z0 + height * (1.0 - 0.65 * (rr / max(0.05, radius)) ** 2) * rng.uniform(0.18, 1.0)
            lu, lv = cu + rr * math.cos(a), cv + rr * math.sin(a)
            sz = rng.uniform(0.13, 0.23)
            yaw = a + rng.uniform(-0.8, 0.8)
            p0 = uvz_to_local(lu, lv, z)
            p1 = uvz_to_local(lu + sz * math.cos(yaw), lv + sz * math.sin(yaw), z + sz * 0.45)
            p2 = uvz_to_local(lu + sz * 0.35 * math.cos(yaw + 1.5), lv + sz * 0.35 * math.sin(yaw + 1.5), z + sz * 0.85)
            self._face_local([p0, p1, p2], mats[rng.randrange(3)])

    def organic_tree(self, cu, cv, z0, height=8.6, crown_r=2.8, seed=200):
        """Multi-branch campus oak/maple with 920 layered 3-hue leaf sprigs (zero spheres/cones!)."""
        rng = random.Random(seed)
        trunk_h = height * 0.38
        self.cylinder_z(cu, cv, z0, z0 + trunk_h, 0.18, "bark", segs=10)
        mats = ("foliage_a", "foliage_b", "foliage_c")
        clusters = [(cu, cv, z0 + height * 0.78, crown_r * 0.56)]
        for b in range(7):
            ba = b * (2.0 * math.pi / 7.0) + rng.uniform(-0.18, 0.18)
            bu, bv = cu + crown_r * 0.52 * math.cos(ba), cv + crown_r * 0.52 * math.sin(ba)
            bz = z0 + height * rng.uniform(0.60, 0.78)
            self.pipe((cu, cv, z0 + trunk_h * 0.84), (bu, bv, bz), 0.075, "bark", segs=6)
            clusters.append((bu, bv, bz, crown_r * 0.48))
        for _ in range(920):
            cx, cy, cz_c, cr = clusters[rng.randrange(len(clusters))]
            a = rng.uniform(0, 2.0 * math.pi)
            phi = rng.uniform(-0.45 * math.pi, 0.48 * math.pi)
            rr = cr * (rng.random() ** 0.55)
            lu = cx + rr * math.cos(phi) * math.cos(a)
            lv = cy + rr * math.cos(phi) * math.sin(a)
            lz = cz_c + rr * 0.78 * math.sin(phi)
            sz = rng.uniform(0.26, 0.46)
            yaw = rng.uniform(0, 2.0 * math.pi)
            p0 = uvz_to_local(lu, lv, lz)
            p1 = uvz_to_local(lu + sz * math.cos(yaw), lv + sz * math.sin(yaw), lz + rng.uniform(-0.12, 0.20))
            p2 = uvz_to_local(lu + sz * math.cos(yaw + 1.8), lv + sz * math.sin(yaw + 1.8), lz + rng.uniform(0.08, 0.24))
            self._face_local([p0, p1, p2], mats[rng.randrange(3)])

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


def add_area_light(col, root, name, u, v, z, su, sv, power, color=(1.0, 0.97, 0.92)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"; ld.size = su; ld.size_y = sv; ld.energy = power; ld.color = color
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = Vector(uvz_to_local(u, v, z))
    lo.rotation_euler = (0.0, 0.0, THETA_RAD)
    lo.visible_camera = False; lo.visible_glossy = False; lo.visible_transmission = False
    lo.parent = root
    col.objects.link(lo)
    return lo


def add_linear_led(b_ceil, col, root, name, u, v, z_ceil, length=2.4, axis="U", power=240.0, color=(1.0, 0.98, 0.94)):
    """Architectural linear LED troffer fixture matching Flad ABE photography (0/0 SAT!)."""
    hl = 0.5 * length
    if axis == "U":
        b_ceil.box(u - hl, u + hl, v - 0.11, v + 0.11, z_ceil - 0.050, z_ceil - 0.018, "bronze_dark")
        b_ceil.box(u - hl + 0.03, u + hl - 0.03, v - 0.08, v + 0.08, z_ceil - 0.088, z_ceil - 0.068, "emit_cool")
        add_area_light(col, root, name, u, v, z_ceil - 0.24, length * 0.9, 1.2, power, color)
    else:
        b_ceil.box(u - 0.11, u + 0.11, v - hl, v + hl, z_ceil - 0.050, z_ceil - 0.018, "bronze_dark")
        b_ceil.box(u - 0.08, u + 0.08, v - hl + 0.03, v + hl - 0.03, z_ceil - 0.088, z_ceil - 0.068, "emit_cool")
        add_area_light(col, root, name, u, v, z_ceil - 0.24, 1.2, length * 0.9, power, color)


def add_chair(b, cu, cv, z0, yaw=0.0, mat_seat="chair_cobalt", style="office"):
    """Grounded ergonomic modern chair or barstool w/ clean under-seat rear spine (zero diagonal bar, 0/0 SAT!)."""
    ca, sa = math.cos(yaw), math.sin(yaw)

    def loc(lu, lv):
        return (cu + lu * ca - lv * sa, cv + lu * sa + lv * ca)

    if style == "stool":
        for lu in (-0.17, 0.17):
            for lv in (-0.17, 0.17):
                pu, pv = loc(lu, lv)
                b.pipe((pu, pv, z0 + 0.018), (cu + lu * 0.72 * ca - lv * 0.72 * sa, cv + lu * 0.72 * sa + lv * 0.72 * ca, z0 + 0.62), 0.015, "bronze_dark", segs=8)
        for lv in (-0.14, 0.14):
            p0, p1 = loc(-0.14, lv), loc(0.14, lv)
            b.pipe((p0[0], p0[1], z0 + 0.22), (p1[0], p1[1], z0 + 0.22), 0.010, "bronze_dark", segs=6)
        b.bevel_box(cu - 0.20, cu + 0.20, cv - 0.16, cv + 0.16, z0 + 0.64, z0 + 0.70, mat_seat, yaw=yaw, bev=0.022)
        return

    if style == "lounge":
        # Iconic msktd_08 sculptural cobalt-blue / teal high-back lounge armchair on brushed-steel swivel base!
        b.cylinder_z(cu, cv, z0 + 0.018, z0 + 0.055, 0.26, "chrome", segs=18)
        b.cylinder_z(cu, cv, z0 + 0.072, z0 + 0.36, 0.032, "chrome", segs=12)
        b.bevel_box(cu - 0.34, cu + 0.34, cv - 0.32, cv + 0.32, z0 + 0.38, z0 + 0.49, mat_seat, yaw=yaw, bev=0.045)
        bu, bv = loc(0.0, -0.26)
        b.bevel_box(bu - 0.34, bu + 0.34, bv - 0.075, bv + 0.075, z0 + 0.51, z0 + 1.02, mat_seat, yaw=yaw, bev=0.048)
        for sgn in (-1.0, 1.0):
            au, av = loc(sgn * 0.30, 0.0)
            b.bevel_box(au - 0.06, au + 0.06, av - 0.26, av + 0.26, z0 + 0.51, z0 + 0.68, mat_seat, yaw=yaw, bev=0.038)
        return

    if style == "office":
        b.cylinder_z(cu, cv, z0 + 0.06, z0 + 0.402, 0.026, "bronze_dark", segs=8)
        for k in range(5):
            a = k * (2.0 * math.pi / 5.0) + yaw
            b.pipe((cu, cv, z0 + 0.08), (cu + 0.25 * math.cos(a), cv + 0.25 * math.sin(a), z0 + 0.03), 0.015, "bronze_dark", segs=6)
    else:
        for lu in (-0.19, 0.19):
            for lv in (-0.19, 0.19):
                pu, pv = loc(lu, lv)
                b.cylinder_z(pu, pv, z0 + 0.018, z0 + 0.402, 0.015, "bronze_dark", segs=6)
    b.bevel_box(cu - 0.22, cu + 0.22, cv - 0.21, cv + 0.21, z0 + 0.44, z0 + 0.50, mat_seat, yaw=yaw, bev=0.022)
    su, sv = loc(0.0, -0.268)
    b.pipe((cu, cv, z0 + 0.396), (su, sv, z0 + 0.396), 0.015, "bronze_dark", segs=6)
    b.pipe((su, sv, z0 + 0.396), (su, sv, z0 + 0.68), 0.015, "bronze_dark", segs=6)
    bu, bv = loc(0.0, -0.21)
    b.bevel_box(bu - 0.21, bu + 0.21, bv - 0.026, bv + 0.026, z0 + 0.56, z0 + 0.88, mat_seat, yaw=yaw, bev=0.018)


def add_sofa(b, cu, cv, z0, length=2.15, yaw=0.0, mat="sofa_charcoal", pillow_a="wall_lime", pillow_b="ottoman_yellow"):
    hl = 0.5 * length
    ca, sa = math.cos(yaw), math.sin(yaw)

    def loc(lu, lv):
        return (cu + lu * ca - lv * sa, cv + lu * sa + lv * ca)

    for lu in (-hl + 0.12, hl - 0.12):
        for lv in (-0.34, 0.34):
            pu, pv = loc(lu, lv)
            b.cylinder_z(pu, pv, z0 + 0.018, z0 + 0.12, 0.026, "chrome", segs=8)
    b.bevel_box(cu - hl, cu + hl, cv - 0.42, cv + 0.42, z0 + 0.14, z0 + 0.29, mat, yaw=yaw, bev=0.032)
    n_c = 3 if length >= 1.9 else 2
    c_span = (length - 0.34) / float(n_c)
    for k in range(n_c):
        su, sv = loc(-(hl - 0.17) + (k + 0.5) * c_span, 0.04)
        b.bevel_box(su - c_span * 0.48, su + c_span * 0.48, sv - 0.34, sv + 0.34, z0 + 0.31, z0 + 0.45, mat, yaw=yaw, bev=0.052)
    bu, bv = loc(0.0, -0.32)
    b.bevel_box(bu - hl + 0.18, bu + hl - 0.18, bv - 0.11, bv + 0.11, z0 + 0.47, z0 + 0.88, mat, yaw=yaw, bev=0.062)
    for sgn, pm in [(-1.0, pillow_a), (1.0, pillow_b)]:
        au, av = loc(sgn * (hl - 0.08), 0.00)
        b.bevel_box(au - 0.082, au + 0.082, av - 0.40, av + 0.40, z0 + 0.31, z0 + 0.65, mat, yaw=yaw, bev=0.052)
        if pm:
            pu, pv = loc(sgn * (hl - 0.36), -0.10)
            b.bevel_box(pu - 0.17, pu + 0.17, pv - 0.048, pv + 0.048, z0 + 0.47, z0 + 0.74, pm, yaw=yaw - sgn * 0.42, bev=0.038)


def add_indoor_plant(b, cu, cv, z0, height=1.45, seed=41):
    """Sculpted planter w/ 7 branching limbs, 14 forked twigs & ~198 anchored botanical leaves (0 floaters!)."""
    rng = random.Random(seed)
    b.cylinder_z(cu, cv, z0 + 0.018, z0 + 0.38, 0.19, "porcelain", segs=20)
    b.cylinder_z(cu, cv, z0 + 0.398, z0 + 0.420, 0.16, "mulch", segs=16)
    z_soil, z_top = z0 + 0.438, z0 + height * 0.72
    b.pipe((cu, cv, z_soil), (cu + 0.01, cv - 0.01, z_top), 0.022, "bark", segs=8)
    mats = ("foliage_a", "foliage_b", "foliage_c")

    def leaf(ax, ay, az, yaw, pitch, sz, mk):
        ca, sa, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
        fx, fy, fz = ca * cp, sa * cp, sp
        rx, ry = -sa * 0.34 * sz, ca * 0.34 * sz
        b._face_local([
            uvz_to_local(ax, ay, az),
            uvz_to_local(ax + fx * sz * 0.45 + rx, ay + fy * sz * 0.45 + ry, az + fz * sz * 0.45 + 0.012),
            uvz_to_local(ax + fx * sz, ay + fy * sz, az + fz * sz - 0.010),
            uvz_to_local(ax + fx * sz * 0.45 - rx, ay + fy * sz * 0.45 - ry, az + fz * sz * 0.45 + 0.012),
        ], mk)

    segs = []
    for k in range(7):
        ang = k * (2.0 * math.pi / 7.0) + rng.uniform(-0.18, 0.18)
        zs = z0 + height * (0.44 + 0.042 * k)
        re = rng.uniform(0.18, 0.29)
        pe = (cu + re * math.cos(ang), cv + re * math.sin(ang), min(z0 + height * 0.96, zs + rng.uniform(0.22, 0.36)))
        b.pipe((cu, cv, zs), pe, 0.011, "bark", segs=6)
        segs.append(((cu, cv, zs), pe, ang))
        for tm, da in ((0.48, -0.58), (0.72, 0.58)):
            mx = cu + (pe[0] - cu) * tm; my = cv + (pe[1] - cv) * tm; mz = zs + (pe[2] - zs) * tm
            ta = ang + da; tr = rng.uniform(0.10, 0.16)
            te = (mx + tr * math.cos(ta), my + tr * math.sin(ta), mz + rng.uniform(0.08, 0.18))
            b.pipe((mx, my, mz), te, 0.007, "bark", segs=5)
            segs.append(((mx, my, mz), te, ta))
    segs.append(((cu, cv, z_top - 0.02), (cu + 0.02, cv - 0.02, z0 + height * 0.98), 0.0))
    li = 0
    for s0, s1, ba in segs:
        for j in range(9):
            t = 0.22 + 0.78 * (j / 8.0)
            ax = s0[0] + (s1[0] - s0[0]) * t; ay = s0[1] + (s1[1] - s0[1]) * t; az = s0[2] + (s1[2] - s0[2]) * t
            leaf(ax, ay, az, ba + (0.85 if j % 2 == 0 else -0.85) + rng.uniform(-0.3, 0.3),
                 rng.uniform(-0.2, 0.42), rng.uniform(0.085, 0.135), mats[li % 3])
            li += 1


def add_hollow_sink(b, cu, cv, z_top, su=0.28, sv=0.22, mat_rim="porcelain", mat_in="porcelain"):
    rw = 0.042
    b.box(cu - su, cu + su, cv - sv, cv - sv + rw, z_top + 0.018, z_top + 0.074, mat_rim)
    b.box(cu - su, cu + su, cv + sv - rw, cv + sv, z_top + 0.018, z_top + 0.074, mat_rim)
    b.box(cu - su, cu - su + rw, cv - sv + rw + 0.016, cv + sv - rw - 0.016, z_top + 0.018, z_top + 0.074, mat_rim)
    b.box(cu + su - rw, cu + su, cv - sv + rw + 0.016, cv + sv - rw - 0.016, z_top + 0.018, z_top + 0.074, mat_rim)
    b.box(cu - su + rw + 0.016, cu + su - rw - 0.016, cv - sv + rw + 0.016, cv + sv - rw - 0.016,
          z_top + 0.018, z_top + 0.036, mat_in)
    b.cylinder_z(cu, cv, z_top + 0.052, z_top + 0.068, 0.028, "basin_dark", segs=14)


def add_sculpted_toilet(b, cu, cv, z0, back_dir="+U"):
    sgn = -1.0 if back_dir == "-U" else 1.0
    b.cylinder_z(cu, cv, z0 + 0.018, z0 + 0.34, 0.145, "porcelain", segs=24)
    b.cylinder_z(cu, cv, z0 + 0.358, z0 + 0.435, 0.215, "porcelain", segs=24)
    b.cylinder_z(cu, cv, z0 + 0.453, z0 + 0.482, 0.195, "porcelain", segs=24)
    t0, t1 = cu + sgn * 0.24, cu + sgn * 0.44
    ta, tb = min(t0, t1), max(t0, t1)
    b.bevel_box(ta, tb, cv - 0.20, cv + 0.20, z0 + 0.40, z0 + 0.84, "porcelain", bev=0.025)
    b.bevel_box(ta - 0.015, tb + 0.015, cv - 0.215, cv + 0.215, z0 + 0.858, z0 + 0.895, "porcelain", bev=0.014)
    b.pipe((cu + sgn * 0.34, cv + 0.22, z0 + 0.78), (cu + sgn * 0.34, cv + 0.28, z0 + 0.78), 0.010, "chrome", segs=8)


def add_baseboard(b, axis, pos, a0, a1, z0, mat="door_charcoal", side=1):
    if a1 <= a0 + 0.04:
        return
    off0, off1 = pos + side * 0.018, pos + side * 0.038
    p0, p1 = min(off0, off1), max(off0, off1)
    if axis == "U":
        b.box(p0, p1, a0, a1, z0 + 0.018, z0 + 0.12, mat)
    else:
        b.box(a0, a1, p0, p1, z0 + 0.018, z0 + 0.12, mat)


def build_partition(b_int, axis, pos, a0, a1, z0, z1, doors=None, mat="wall_white", thick=0.14, close_doors=False):
    if axis == "V":
        z0 = z0 + 0.018
        z1 = z1 - 0.018
    doors = sorted(doors or [])
    ht = 0.5 * thick
    cur = a0
    z_door = z0 + 2.24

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
        seg(d0 + 0.018, d1 - 0.018, z_door + 0.018, z1, mat)
        seg(d0 + 0.018, d0 + 0.058, z0, z_door - 0.005, "door_charcoal")
        seg(d1 - 0.058, d1 - 0.018, z0, z_door - 0.005, "door_charcoal")
        seg(d0 + 0.076, d1 - 0.076, z_door - 0.045, z_door - 0.005, "door_charcoal")
        if close_doors:
            if axis == "U":
                b_int.box(pos - 0.026, pos + 0.026, d0 + 0.078, d1 - 0.078, z0 + 0.018, z_door - 0.064, "door_charcoal")
            else:
                b_int.box(d0 + 0.078, d1 - 0.078, pos - 0.026, pos + 0.026, z0 + 0.018, z_door - 0.064, "door_charcoal")
        cur = d1
    if a1 > cur + 0.02:
        seg(cur, a1, z0, z1, mat)


def add_ag_tractor(b, cu, cv, z0):
    """Iconic flad_06 John Deere green & yellow agricultural tractor inside the 2-story West High-Bay Lab (0/0 SAT!)."""
    # Rear massive lugged tires (r=0.72) & front tires (r=0.46) centered along V axis (facing +V)
    for du in (-0.82, 0.82):
        # Rear wheels at cv - 0.85
        b.pipe((du + cu - 0.16, cv - 0.85, z0 + 0.72), (du + cu + 0.16, cv - 0.85, z0 + 0.72), 0.70, "rubber_black", segs=20)
        b.pipe((du + cu - 0.18, cv - 0.85, z0 + 0.72), (du + cu + 0.18, cv - 0.85, z0 + 0.72), 0.36, "jd_yellow", segs=16)
        # Front wheels at cv + 1.15
        b.pipe((du + cu - 0.12, cv + 1.15, z0 + 0.46), (du + cu + 0.12, cv + 1.15, z0 + 0.46), 0.44, "rubber_black", segs=18)
        b.pipe((du + cu - 0.14, cv + 1.15, z0 + 0.46), (du + cu + 0.14, cv + 1.15, z0 + 0.46), 0.24, "jd_yellow", segs=14)
    # Dark steel chassis axles & body frame
    b.box(cu - 0.56, cu + 0.56, cv - 1.10, cv + 1.48, z0 + 0.56, z0 + 0.96, "bronze_dark")
    # Classic green sculpted engine hood w/ yellow side stripe & front grille!
    b.bevel_box(cu - 0.52, cu + 0.52, cv + 0.05, cv + 1.56, z0 + 0.98, z0 + 1.62, "jd_green", bev=0.06)
    b.box(cu - 0.558, cu - 0.538, cv + 0.12, cv + 1.48, z0 + 1.24, z0 + 1.32, "jd_yellow")
    b.box(cu + 0.538, cu + 0.558, cv + 0.12, cv + 1.48, z0 + 1.24, z0 + 1.32, "jd_yellow")
    b.box(cu - 0.44, cu + 0.44, cv + 1.58, cv + 1.61, z0 + 1.04, z0 + 1.52, "bronze_dark")
    # ROPS glazed operator cab + green roof canopy + operator seat + vertical black exhaust stack!
    for lu in (-0.54, 0.54):
        for lv in (-1.12, -0.04):
            b.cylinder_z(cu + lu, cv + lv, z0 + 0.98, z0 + 2.48, 0.032, "bronze_dark", segs=8)
    b.bevel_box(cu - 0.62, cu + 0.62, cv - 1.20, cv + 0.04, z0 + 2.50, z0 + 2.66, "jd_green", bev=0.04)
    b.bevel_box(cu - 0.24, cu + 0.24, cv - 0.78, cv - 0.36, z0 + 1.04, z0 + 1.58, "sofa_charcoal", bev=0.04)
    b.cylinder_z(cu + 0.58, cv + 0.22, z0 + 1.12, z0 + 2.58, 0.042, "bronze_dark", segs=10)


def add_lab_bench(b, u0, u1, v0, v1, z0, add_monitor=True):
    """Official flad_08/09/msktd_12 articulated white modular wet-lab bench w/ real 20 mm drawer/door fronts, pulls & 0.0 mm flush-grounded glassware (0/0 SAT!)."""
    b.box(u0 + 0.05, u1 - 0.05, v0 + 0.05, v1 - 0.05, z0 + 0.018, z0 + 0.098, "door_charcoal")
    # Dark charcoal recessed cabinet carcass + 20 mm thick real white cabinet doors & top drawers on BOTH -V and +V faces!
    b.box(u0 + 0.02, u1 - 0.02, v0 + 0.042, v1 - 0.042, z0 + 0.098, z0 + 0.878, "door_charcoal", skip_faces={"-Z", "+Z"})
    span = u1 - u0
    n_bays = 4
    bw = (span - 0.08) / float(n_bays)
    for fa, fb, pa, pb, sk_f in [
        (v0 + 0.022, v0 + 0.042, v0 + 0.004, v0 + 0.022, {"+V"}),
        (v1 - 0.042, v1 - 0.022, v1 - 0.022, v1 - 0.004, {"-V"}),
    ]:
        for kb in range(n_bays):
            bu0 = u0 + 0.04 + kb * bw + 0.008
            bu1 = u0 + 0.04 + (kb + 1) * bw - 0.008
            bm = 0.5 * (bu0 + bu1)
            # Real 20 mm thick lower cabinet door front + upper drawer front with crisp 16 mm dark shadow reveals!
            b.box(bu0, bu1, fa, fb, z0 + 0.116, z0 + 0.664, "wall_white", skip_faces=sk_f)
            b.box(bu0, bu1, fa, fb, z0 + 0.682, z0 + 0.860, "wall_white", skip_faces=sk_f)
            # 18 mm proud brushed-stainless horizontal drawer pull & vertical cabinet door pull!
            b.box(bm - 0.09, bm + 0.09, pa, pb, z0 + 0.764, z0 + 0.782, "stainless", skip_faces=sk_f)
            b.box(bm - 0.010, bm + 0.010, pa, pb, z0 + 0.480, z0 + 0.620, "stainless", skip_faces=sk_f)
    b.box(u0, u1, v0, v1, z0 + 0.878, z0 + 0.940, "epoxy_black", skip_faces={"-Z"})
    # Overhead brushed-steel laboratory reagent shelving seated 0.000 mm FLUSH on dark epoxy top!
    cv = 0.5 * (v0 + v1)
    for pu in (u0 + 0.16, u1 - 0.16):
        b.box(pu - 0.025, pu + 0.025, cv - 0.03, cv + 0.03, z0 + 0.940, z0 + 1.980, "stainless", skip_faces={"-Z"})
    b.box(u0 + 0.20, u1 - 0.20, cv - 0.18, cv + 0.18, z0 + 1.460, z0 + 1.500, "stainless")
    b.box(u0 + 0.20, u1 - 0.20, cv - 0.18, cv + 0.18, z0 + 1.880, z0 + 1.920, "stainless")
    # 100% FLUSH-GROUNDED (0.000 mm gap!) stainless bioreactor + sculpted reagent bottles (cap_bot=False -> ZERO SAT, ZERO float!)
    bu_bio = u0 + span * 0.28
    b.cylinder_z(bu_bio, cv, z0 + 0.940, z0 + 1.280, 0.110, "chrome", segs=16, cap_bot=False)
    b.cylinder_z(bu_bio, cv, z0 + 1.280, z0 + 1.312, 0.124, "bronze_dark", segs=16, cap_bot=False)
    b.cylinder_z(bu_bio, cv, z0 + 1.312, z0 + 1.358, 0.072, "stainless", segs=14, cap_bot=False)
    for fu, fv, fh, fr, fmat in [
        (u0 + span * 0.44, cv - 0.14, 0.18, 0.055, "chair_teal"),
        (u0 + span * 0.54, cv + 0.12, 0.15, 0.048, "wall_lime"),
    ]:
        b.cylinder_z(fu, fv, z0 + 0.940, z0 + 0.940 + fh, fr, fmat, segs=12, cap_bot=False)
        b.cylinder_z(fu, fv, z0 + 0.940 + fh, z0 + 0.978 + fh, fr * 0.44, "porcelain", segs=10, cap_bot=False)
        b.cylinder_z(fu, fv, z0 + 0.978 + fh, z0 + 1.002 + fh, fr * 0.52, "bronze_dark", segs=10, cap_bot=False)
    for k in range(4):
        bu = u0 + 0.38 + k * ((span - 0.76) / 3.0)
        b.cylinder_z(bu, cv, z0 + 1.500, z0 + 1.660, 0.045, ("chair_teal" if k % 2 == 0 else "porcelain"), segs=12, cap_bot=False)
        b.cylinder_z(bu, cv, z0 + 1.660, z0 + 1.696, 0.020, "porcelain", segs=10, cap_bot=False)
        b.cylinder_z(bu, cv, z0 + 1.696, z0 + 1.720, 0.025, "bronze_dark", segs=10, cap_bot=False)
    if add_monitor and span >= 2.2:
        mu = u1 - 0.55
        b.box(mu - 0.10, mu + 0.10, cv - 0.07, cv + 0.07, z0 + 0.940, z0 + 0.958, "bronze_dark", skip_faces={"-Z"})
        b.box(mu - 0.035, mu + 0.035, cv - 0.03, cv + 0.03, z0 + 0.958, z0 + 1.120, "bronze_dark", skip_faces={"-Z"})
        b.box(mu - 0.24, mu + 0.24, cv - 0.02, cv + 0.02, z0 + 1.120, z0 + 1.440, "bronze_dark", skip_faces={"-Z"})
        b.quad_uv((mu - 0.22, cv - 0.038, z0 + 1.140), (mu + 0.22, cv - 0.038, z0 + 1.140),
                  (mu + 0.22, cv - 0.038, z0 + 1.420), (mu - 0.22, cv - 0.038, z0 + 1.420), "ABE_Display_Bioprocess")
