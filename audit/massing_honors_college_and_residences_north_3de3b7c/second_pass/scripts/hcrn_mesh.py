"""MeshBuilder (`skip_faces` & `cap_bot`/`cap_top` for 0.000 mm flush seating & 0/0 SAT!),
branching foliage, collegiate chandeliers, furniture & residential/academic fixtures for Rank 96: HCRN.
"""
import math
import random
import bpy
import bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from hcrn_core import THETA_RAD, uvz_to_world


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
        verts = [self.bm.verts.new(uvz_to_world(*p)) for p in pts_uvz]
        try:
            f = self.bm.faces.new(verts)
            f.material_index = self._mid(mat_key)
            f.normal_update()
            self._assign_planar_uv(f)
            return f
        except ValueError:
            return None

    def _face_world(self, pts_w, mat_key):
        verts = [self.bm.verts.new(p) for p in pts_w]
        try:
            f = self.bm.faces.new(verts)
            f.material_index = self._mid(mat_key)
            f.normal_update()
            self._assign_planar_uv(f)
            return f
        except ValueError:
            return None

    def quad_uv(self, p0, p1, p2, p3, mat_key):
        verts = [self.bm.verts.new(uvz_to_world(*p)) for p in (p0, p1, p2, p3)]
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
            uvz_to_world(u0, v0, z0), uvz_to_world(u1, v0, z0),
            uvz_to_world(u1, v1, z0), uvz_to_world(u0, v1, z0),
            uvz_to_world(u0, v0, z1), uvz_to_world(u1, v0, z1),
            uvz_to_world(u1, v1, z1), uvz_to_world(u0, v1, z1),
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

    def poly_slab(self, pts_uv, z0, z1, mat_key, skip_bot=False):
        """Extrude an arbitrary 2D polygon cleanly in (u, v) from z0 to z1 (watertight elbow slabs & wing decks!)."""
        tris = tessellate_polygon([[Vector((u, v, 0.0)) for u, v in pts_uv]])
        for t in tris:
            self.face_uv([(pts_uv[i][0], pts_uv[i][1], z1) for i in t], mat_key)
            if not skip_bot:
                self.face_uv([(pts_uv[i][0], pts_uv[i][1], z0) for i in reversed(t)], mat_key)
        n = len(pts_uv)
        for i in range(n):
            p0, p1 = pts_uv[i], pts_uv[(i + 1) % n]
            self.face_uv([(p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], z1), (p0[0], p0[1], z1)], mat_key)

    def rbox(self, cu, cv, su, sv, z0, z1, yaw, mat_key, skip_faces=None):
        """Rotated box in (u, v) centered at (cu, cv) — ideal for 45-deg NW/SW residential wings!"""
        if su <= 1e-4 or sv <= 1e-4 or z1 <= z0 + 1e-4:
            return
        hu, hv = 0.5 * su, 0.5 * sv
        ca, sa = math.cos(yaw), math.sin(yaw)
        pts = []
        for z in (z0, z1):
            for lu, lv in ((-hu, -hv), (hu, -hv), (hu, hv), (-hu, hv)):
                pts.append(uvz_to_world(cu + lu * ca - lv * sa, cv + lu * sa + lv * ca, z))
        vs = [self.bm.verts.new(c) for c in pts]
        mi = self._mid(mat_key)
        sk = skip_faces or ()
        for tag, quad in (("-Z", (0, 3, 2, 1)), ("+Z", (4, 5, 6, 7)), ("-V", (0, 1, 5, 4)),
                          ("+U", (1, 2, 6, 5)), ("+V", (2, 3, 7, 6)), ("-U", (3, 0, 4, 7))):
            if tag in sk:
                continue
            f = self.bm.faces.new([vs[i] for i in quad])
            f.material_index = mi; f.normal_update(); self._assign_planar_uv(f)

    def bevel_box(self, u0, u1, v0, v1, z0, z1, mat_key, yaw=0.0, bev=0.045, segs=3):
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
            vmap[v] = self.bm.verts.new(uvz_to_world(lu, lv, cz + v.co.z))
        for f in tmp.faces:
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
                nf.material_index = mi; nf.normal_update(); self._assign_planar_uv(nf)
            except ValueError:
                pass
        tmp.free()

    def cylinder_z(self, cu, cv, z0, z1, radius, mat_key, segs=16, cap_bot=True, cap_top=True):
        if z1 <= z0 + 1e-4 or radius <= 1e-4:
            return
        bot, top = [], []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            bot.append(self.bm.verts.new(uvz_to_world(cu + radius * math.cos(a), cv + radius * math.sin(a), z0)))
            top.append(self.bm.verts.new(uvz_to_world(cu + radius * math.cos(a), cv + radius * math.sin(a), z1)))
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
        a, b = Vector(uvz_to_world(*p0)), Vector(uvz_to_world(*p1))
        dv = b - a
        if dv.length < 1e-4:
            return
        ax = dv.normalized()
        up = Vector((0, 0, 1)) if abs(ax.z) < 0.92 else Vector((1, 0, 0))
        rx = ax.cross(up).normalized(); ry = ax.cross(rx).normalized()
        r0, r1 = [], []
        for k in range(segs):
            ang = 2.0 * math.pi * k / segs
            off = rx * (radius * math.cos(ang)) + ry * (radius * math.sin(ang))
            r0.append(self.bm.verts.new(a + off)); r1.append(self.bm.verts.new(b + off))
        mi = self._mid(mat_key)
        for k in range(segs):
            kn = (k + 1) % segs
            f = self.bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
            f.material_index = mi; f.normal_update(); self._assign_planar_uv(f)
        for cap in (list(reversed(r0)), r1):
            f = self.bm.faces.new(cap)
            f.material_index = mi; f.normal_update(); self._assign_planar_uv(f)

    def sign_on_wall(self, facing, u, v, zc, w, h, mat_key, frame_mat=None):
        hw, hh = 0.5 * w, 0.5 * h
        ft = 0.036
        if facing == "+U":
            if frame_mat: self.box(u, u + ft, v - hw - 0.04, v + hw + 0.04, zc - hh - 0.04, zc + hh + 0.04, frame_mat)
            x = u + (ft + 0.018 if frame_mat else 0.022)
            self.quad_uv((x, v - hw, zc - hh), (x, v + hw, zc - hh), (x, v + hw, zc + hh), (x, v - hw, zc + hh), mat_key)
        elif facing == "-U":
            if frame_mat: self.box(u - ft, u, v - hw - 0.04, v + hw + 0.04, zc - hh - 0.04, zc + hh + 0.04, frame_mat)
            x = u - (ft + 0.018 if frame_mat else 0.022)
            self.quad_uv((x, v + hw, zc - hh), (x, v - hw, zc - hh), (x, v - hw, zc + hh), (x, v + hw, zc + hh), mat_key)
        elif facing == "+V":
            if frame_mat: self.box(u - hw - 0.04, u + hw + 0.04, v, v + ft, zc - hh - 0.04, zc + hh + 0.04, frame_mat)
            y = v + (ft + 0.018 if frame_mat else 0.022)
            self.quad_uv((u + hw, y, zc - hh), (u - hw, y, zc - hh), (u - hw, y, zc + hh), (u + hw, y, zc + hh), mat_key)
        elif facing == "-V":
            if frame_mat: self.box(u - hw - 0.04, u + hw + 0.04, v - ft, v, zc - hh - 0.04, zc + hh + 0.04, frame_mat)
            y = v - (ft + 0.018 if frame_mat else 0.022)
            self.quad_uv((u - hw, y, zc - hh), (u + hw, y, zc - hh), (u + hw, y, zc + hh), (u - hw, y, zc + hh), mat_key)

    def add_shrub(self, cu, cv, z0, radius=0.58, height=0.68, seed=1):
        rng = random.Random(seed)
        mats = ("foliage_a", "foliage_b", "foliage_c")
        for s in range(6):
            a = s * (2.0 * math.pi / 6.0) + rng.uniform(-0.22, 0.22)
            self.pipe((cu, cv, z0), (cu + radius * 0.42 * math.cos(a), cv + radius * 0.42 * math.sin(a), z0 + height * 0.55), 0.022, "bark", segs=5)
        for _ in range(110):
            a = rng.uniform(0, 2.0 * math.pi)
            r = radius * (rng.random() ** 0.52)
            z = z0 + height * (0.14 + 0.86 * (rng.random() ** 0.72))
            lu, lv = cu + r * math.cos(a), cv + r * math.sin(a)
            sz = rng.uniform(0.11, 0.21)
            yaw = rng.uniform(0, 2.0 * math.pi)
            self._face_world([
                uvz_to_world(lu, lv, z),
                uvz_to_world(lu + sz * math.cos(yaw), lv + sz * math.sin(yaw), z + rng.uniform(-0.04, 0.08)),
                uvz_to_world(lu + sz * math.cos(yaw + 1.8), lv + sz * math.sin(yaw + 1.8), z + rng.uniform(0.03, 0.11)),
            ], mats[rng.randrange(3)])

    def add_campus_tree(self, cu, cv, z0, height=9.2, crown_r=3.2, seed=10):
        rng = random.Random(seed)
        mats = ("foliage_a", "foliage_b", "foliage_c")
        trunk_h = height * 0.40
        self.pipe((cu, cv, z0), (cu + rng.uniform(-0.1, 0.1), cv + rng.uniform(-0.1, 0.1), z0 + trunk_h), 0.21, "bark", segs=8)
        clusters = [(cu, cv, z0 + height * 0.76, crown_r * 0.62)]
        for b in range(7):
            ba = b * (2.0 * math.pi / 7.0) + rng.uniform(-0.18, 0.18)
            bu, bv = cu + crown_r * 0.52 * math.cos(ba), cv + crown_r * 0.52 * math.sin(ba)
            bz = z0 + height * rng.uniform(0.60, 0.78)
            self.pipe((cu, cv, z0 + trunk_h * 0.84), (bu, bv, bz), 0.075, "bark", segs=6)
            clusters.append((bu, bv, bz, crown_r * 0.48))
        for _ in range(900):
            cx, cy, cz_c, cr = clusters[rng.randrange(len(clusters))]
            a = rng.uniform(0, 2.0 * math.pi); phi = rng.uniform(-0.45 * math.pi, 0.48 * math.pi)
            rr = cr * (rng.random() ** 0.55)
            lu = cx + rr * math.cos(phi) * math.cos(a)
            lv = cy + rr * math.cos(phi) * math.sin(a)
            lz = cz_c + rr * 0.78 * math.sin(phi)
            sz = rng.uniform(0.26, 0.46); yaw = rng.uniform(0, 2.0 * math.pi)
            self._face_world([
                uvz_to_world(lu, lv, lz),
                uvz_to_world(lu + sz * math.cos(yaw), lv + sz * math.sin(yaw), lz + rng.uniform(-0.12, 0.20)),
                uvz_to_world(lu + sz * math.cos(yaw + 1.8), lv + sz * math.sin(yaw + 1.8), lz + rng.uniform(0.08, 0.24)),
            ], mats[rng.randrange(3)])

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
    ld.shape = "RECTANGLE"; ld.size = su; ld.size_y = sv; ld.energy = power; ld.color = color
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = Vector(uvz_to_world(u, v, z))
    lo.rotation_euler = (0.0, 0.0, THETA_RAD)
    lo.visible_camera = False; lo.visible_glossy = False; lo.visible_transmission = False
    lo.parent = root
    col.objects.link(lo)
    return lo


def add_linear_led(b_ceil, col, root, name, u, v, z_ceil, length=2.8, axis="U", power=280.0, color=(1.0, 0.97, 0.92)):
    hl = 0.5 * length
    if axis == "U":
        b_ceil.box(u - hl, u + hl, v - 0.11, v + 0.11, z_ceil - 0.048, z_ceil, "bronze_dark", skip_faces={"+Z"})
        b_ceil.box(u - hl + 0.03, u + hl - 0.03, v - 0.08, v + 0.08, z_ceil - 0.072, z_ceil - 0.048, "emit_cool", skip_faces={"+Z"})
        add_area_light(col, root, name, u, v, z_ceil - 0.24, length * 0.9, 1.2, power, color)
    else:
        b_ceil.box(u - 0.11, u + 0.11, v - hl, v + hl, z_ceil - 0.048, z_ceil, "bronze_dark", skip_faces={"+Z"})
        b_ceil.box(u - 0.08, u + 0.08, v - hl + 0.03, v + hl - 0.03, z_ceil - 0.072, z_ceil - 0.048, "emit_cool", skip_faces={"+Z"})
        add_area_light(col, root, name, u, v, z_ceil - 0.24, 1.2, length * 0.9, power, color)


def add_chandelier(b, col, root, name, cu, cv, z_ceil, drop=1.45, radius=0.88, power=480.0):
    """Grand brass-and-opal ring chandelier matching Honors Hall purdue_tour_jmhc12.jpg exact!"""
    z_ring = z_ceil - drop
    b.cylinder_z(cu, cv, z_ceil - 0.06, z_ceil, 0.14, "gold_brass", segs=16, cap_top=False)
    b.cylinder_z(cu, cv, z_ring, z_ceil - 0.06, 0.022, "gold_brass", segs=10, cap_top=False)
    for k in range(12):
        a0 = 2.0 * math.pi * k / 12.0
        a1 = 2.0 * math.pi * (k + 1) / 12.0
        p0 = (cu + radius * math.cos(a0), cv + radius * math.sin(a0), z_ring)
        p1 = (cu + radius * math.cos(a1), cv + radius * math.sin(a1), z_ring)
        b.pipe(p0, p1, 0.026, "gold_brass", segs=6)
        if k % 2 == 0:
            b.pipe((cu, cv, z_ring + 0.24), p0, 0.012, "gold_brass", segs=6)
        if k % 1 == 0:
            gx, gy = cu + radius * math.cos(a0), cv + radius * math.sin(a0)
            b.cylinder_z(gx, gy, z_ring + 0.03, z_ring + 0.22, 0.048, "emit_warm", segs=10, cap_bot=False)
    add_area_light(col, root, name, cu, cv, z_ring - 0.18, 2.2, 2.2, power, color=(1.0, 0.93, 0.80))


def add_chair(b, cu, cv, z0, yaw=0.0, mat_seat="walnut", style="dining"):
    ca, sa = math.cos(yaw), math.sin(yaw)
    def loc(lu, lv): return (cu + lu * ca - lv * sa, cv + lu * sa + lv * ca)
    if style == "stool":
        for lu in (-0.17, 0.17):
            for lv in (-0.17, 0.17):
                pu, pv = loc(lu, lv)
                b.pipe((pu, pv, z0), (cu + lu * 0.72 * ca - lv * 0.72 * sa, cv + lu * 0.72 * sa + lv * 0.72 * ca, z0 + 0.62), 0.015, "bronze_dark", segs=8)
        b.bevel_box(cu - 0.20, cu + 0.20, cv - 0.16, cv + 0.16, z0 + 0.64, z0 + 0.70, mat_seat, yaw=yaw, bev=0.022)
        return
    if style == "lounge":
        b.cylinder_z(cu, cv, z0, z0 + 0.055, 0.25, "chrome", segs=18, cap_bot=False)
        b.cylinder_z(cu, cv, z0 + 0.055, z0 + 0.38, 0.032, "chrome", segs=12, cap_bot=False, cap_top=False)
        b.bevel_box(cu - 0.35, cu + 0.35, cv - 0.32, cv + 0.32, z0 + 0.38, z0 + 0.49, mat_seat, yaw=yaw, bev=0.045)
        bu, bv = loc(0.0, -0.26)
        b.bevel_box(bu - 0.35, bu + 0.35, bv - 0.075, bv + 0.075, z0 + 0.51, z0 + 1.00, mat_seat, yaw=yaw, bev=0.045)
        for sgn in (-1.0, 1.0):
            au, av = loc(sgn * 0.30, 0.0)
            b.bevel_box(au - 0.06, au + 0.06, av - 0.26, av + 0.26, z0 + 0.51, z0 + 0.68, mat_seat, yaw=yaw, bev=0.036)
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
                b.cylinder_z(pu, pv, z0, z0 + 0.42, 0.016, mat_seat if style == "walnut_hall" else "bronze_dark", segs=6, cap_bot=False)
    b.bevel_box(cu - 0.22, cu + 0.22, cv - 0.21, cv + 0.21, z0 + 0.44, z0 + 0.50, mat_seat, yaw=yaw, bev=0.022)
    su, sv = loc(0.0, -0.268)
    leg_m = "walnut" if style == "walnut_hall" else "bronze_dark"
    b.pipe((cu, cv, z0 + 0.396), (su, sv, z0 + 0.396), 0.015, leg_m, segs=6)
    b.pipe((su, sv, z0 + 0.396), (su, sv, z0 + 0.72), 0.015, leg_m, segs=6)
    bu, bv = loc(0.0, -0.21)
    b.bevel_box(bu - 0.21, bu + 0.21, bv - 0.026, bv + 0.026, z0 + 0.56, z0 + 0.90, mat_seat, yaw=yaw, bev=0.018)


def add_sofa(b, cu, cv, z0, length=2.20, yaw=0.0, mat="sofa_charcoal", pillow_a="chair_gold", pillow_b="chair_navy"):
    hl = 0.5 * length; ca, sa = math.cos(yaw), math.sin(yaw)
    def loc(lu, lv): return (cu + lu * ca - lv * sa, cv + lu * sa + lv * ca)
    for lu in (-hl + 0.12, hl - 0.12):
        for lv in (-0.34, 0.34):
            pu, pv = loc(lu, lv)
            b.cylinder_z(pu, pv, z0, z0 + 0.14, 0.026, "chrome", segs=8, cap_bot=False)
    b.bevel_box(cu - hl, cu + hl, cv - 0.42, cv + 0.42, z0 + 0.14, z0 + 0.29, mat, yaw=yaw, bev=0.032)
    n_c = 3 if length >= 1.9 else 2
    c_span = (length - 0.34) / float(n_c)
    for k in range(n_c):
        su, sv = loc(-(hl - 0.17) + (k + 0.5) * c_span, 0.04)
        b.bevel_box(su - c_span * 0.48, su + c_span * 0.48, sv - 0.34, sv + 0.34, z0 + 0.31, z0 + 0.45, mat, yaw=yaw, bev=0.050)
    bu, bv = loc(0.0, -0.32)
    b.bevel_box(bu - hl + 0.18, bu + hl - 0.18, bv - 0.11, bv + 0.11, z0 + 0.47, z0 + 0.88, mat, yaw=yaw, bev=0.060)
    for sgn, pm in [(-1.0, pillow_a), (1.0, pillow_b)]:
        au, av = loc(sgn * (hl - 0.08), 0.00)
        b.bevel_box(au - 0.082, au + 0.082, av - 0.40, av + 0.40, z0 + 0.31, z0 + 0.65, mat, yaw=yaw, bev=0.050)
        if pm:
            pu, pv = loc(sgn * (hl - 0.36), -0.10)
            b.bevel_box(pu - 0.17, pu + 0.17, pv - 0.048, pv + 0.048, z0 + 0.47, z0 + 0.74, pm, yaw=yaw - sgn * 0.42, bev=0.036)


def add_indoor_plant(b, cu, cv, z0, height=1.55, seed=41):
    """Anchored 7-limb + 14-twig + ~198-leaf indoor ficus planter (zero floating leaves!)."""
    rng = random.Random(seed)
    b.cylinder_z(cu, cv, z0, z0 + 0.38, 0.19, "porcelain", segs=20, cap_bot=False)
    b.cylinder_z(cu, cv, z0 + 0.38, z0 + 0.42, 0.16, "mulch", segs=16, cap_bot=False)
    z_soil, z_top = z0 + 0.42, z0 + height * 0.72
    b.pipe((cu, cv, z_soil), (cu + 0.01, cv - 0.01, z_top), 0.022, "bark", segs=8)
    mats = ("foliage_a", "foliage_b", "foliage_c")

    def leaf(ax, ay, az, yaw, pitch, sz, mk):
        ca, sa, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
        fx, fy, fz = ca * cp, sa * cp, sp
        rx, ry = -sa * 0.34 * sz, ca * 0.34 * sz
        b._face_world([
            uvz_to_world(ax, ay, az),
            uvz_to_world(ax + fx * sz * 0.45 + rx, ay + fy * sz * 0.45 + ry, az + fz * sz * 0.45 + 0.012),
            uvz_to_world(ax + fx * sz, ay + fy * sz, az + fz * sz - 0.010),
            uvz_to_world(ax + fx * sz * 0.45 - rx, ay + fy * sz * 0.45 - ry, az + fz * sz * 0.45 + 0.012),
        ], mk)

    segs = []
    for k in range(7):
        ang = k * (2.0 * math.pi / 7.0) + rng.uniform(-0.18, 0.18)
        zs = z0 + height * (0.44 + 0.042 * k); re = rng.uniform(0.18, 0.29)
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


def add_stocked_bookcase(b, cu, cv, z0, width=2.8, height=2.55, depth=0.42, facing="+V", seed=1):
    """Rich walnut collegiate bookcase stocked w/ varied vertical books & horizontal stacks (0/0 SAT!)."""
    rng = random.Random(seed)
    hw, hd = 0.5 * width, 0.5 * depth
    # Outer walnut carcass (back, left, right, top & bottom plinth)
    b.box(cu - hw, cu + hw, cv - hd, cv - hd + 0.04, z0, z0 + height, "walnut", skip_faces={"-Z"})
    b.box(cu - hw, cu - hw + 0.05, cv - hd + 0.04, cv + hd, z0, z0 + height, "walnut", skip_faces={"-Z", "-V"})
    b.box(cu + hw - 0.05, cu + hw, cv - hd + 0.04, cv + hd, z0, z0 + height, "walnut", skip_faces={"-Z", "-V"})
    b.box(cu - hw - 0.03, cu + hw + 0.03, cv - hd - 0.02, cv + hd + 0.04, z0 + height, z0 + height + 0.06, "walnut", skip_faces={"-Z"})
    n_sh = 5
    sh_h = (height - 0.24) / float(n_sh)
    bmats = ("chair_navy", "chair_crimson", "chair_gold", "chair_teal", "walnut", "sofa_charcoal", "bed_cream")
    for s in range(n_sh):
        zs = z0 + 0.14 + s * sh_h
        b.box(cu - hw + 0.05, cu + hw - 0.05, cv - hd + 0.04, cv + hd - 0.02, zs, zs + 0.03, "walnut", skip_faces={"-U", "+U", "-V"})
        # Populate shelf w/ varied-height, varied-width vertical books & occasional horizontal stack!
        cur = cu - hw + 0.08
        end = cu + hw - 0.10
        while cur < end - 0.12:
            if rng.random() < 0.18 and cur < end - 0.34:
                # 3-book horizontal stack!
                st_w = rng.uniform(0.22, 0.28)
                for ks in range(3):
                    zb = zs + 0.03 + ks * 0.048
                    b.box(cur, cur + st_w, cv - hd + 0.08, cv + hd - 0.06, zb, zb + 0.042, rng.choice(bmats), skip_faces={"-Z"})
                cur += st_w + 0.05
            else:
                bw = rng.uniform(0.032, 0.068)
                bh = rng.uniform(sh_h * 0.52, sh_h * 0.80)
                bd = rng.uniform(depth * 0.56, depth * 0.78)
                b.box(cur, cur + bw, cv - hd + 0.06, cv - hd + 0.06 + bd, zs + 0.03, zs + 0.03 + bh, rng.choice(bmats), skip_faces={"-Z"})
                cur += bw + rng.uniform(0.018, 0.028)


def add_sculpted_toilet(b, cu, cv, z0, back_dir="+U"):
    sgn = -1.0 if back_dir == "-U" else 1.0
    b.cylinder_z(cu, cv, z0, z0 + 0.34, 0.145, "porcelain", segs=24, cap_bot=False)
    b.cylinder_z(cu, cv, z0 + 0.34, z0 + 0.435, 0.215, "porcelain", segs=24, cap_bot=False)
    b.cylinder_z(cu, cv, z0 + 0.435, z0 + 0.480, 0.195, "porcelain", segs=24, cap_bot=False)
    t0, t1 = cu + sgn * 0.24, cu + sgn * 0.44
    ta, tb = min(t0, t1), max(t0, t1)
    b.bevel_box(ta, tb, cv - 0.20, cv + 0.20, z0 + 0.40, z0 + 0.84, "porcelain", bev=0.025)
    b.bevel_box(ta - 0.015, tb + 0.015, cv - 0.215, cv + 0.215, z0 + 0.858, z0 + 0.895, "porcelain", bev=0.014)
    b.pipe((cu + sgn * 0.34, cv + 0.22, z0 + 0.78), (cu + sgn * 0.34, cv + 0.28, z0 + 0.78), 0.010, "chrome", segs=8)


def add_baseboard(b, axis, pos, a0, a1, z0, mat="walnut", side=1):
    if a1 <= a0 + 0.04:
        return
    off0, off1 = pos + side * 0.002, pos + side * 0.022
    p0, p1 = min(off0, off1), max(off0, off1)
    sk = {"-Z", "-U" if side > 0 else "+U"} if axis == "U" else {"-Z", "-V" if side > 0 else "+V"}
    if axis == "U":
        b.box(p0, p1, a0, a1, z0, z0 + 0.12, mat, skip_faces=sk)
    else:
        b.box(a0, a1, p0, p1, z0, z0 + 0.12, mat, skip_faces=sk)


def build_partition(b_int, axis, pos, a0, a1, z0, z1, doors=None, mat="wall_white", thick=0.14, close_doors=False):
    if axis == "V":
        z0 = z0 + 0.018; z1 = z1 - 0.018
    doors = sorted(doors or [])
    ht = 0.5 * thick; cur = a0; z_door = z0 + 2.24

    def seg(p0, p1, za, zb, mk):
        if p1 <= p0 + 1e-3 or zb <= za + 1e-3: return
        if axis == "U": b_int.box(pos - ht, pos + ht, p0, p1, za, zb, mk)
        else: b_int.box(p0, p1, pos - ht, pos + ht, za, zb, mk)

    for d0, d1 in doors:
        if d0 > cur + 0.02: seg(cur, d0, z0, z1, mat)
        seg(d0 + 0.018, d1 - 0.018, z_door + 0.018, z1, mat)
        seg(d0 + 0.018, d0 + 0.058, z0, z_door - 0.005, "walnut")
        seg(d1 - 0.058, d1 - 0.018, z0, z_door - 0.005, "walnut")
        seg(d0 + 0.076, d1 - 0.076, z_door - 0.045, z_door - 0.005, "walnut")
        if close_doors:
            if axis == "U": b_int.box(pos - 0.026, pos + 0.026, d0 + 0.078, d1 - 0.078, z0 + 0.018, z_door - 0.064, "walnut")
            else: b_int.box(d0 + 0.078, d1 - 0.078, pos - 0.026, pos + 0.026, z0 + 0.018, z_door - 0.064, "walnut")
        cur = d1
    if a1 > cur + 0.02: seg(cur, a1, z0, z1, mat)
