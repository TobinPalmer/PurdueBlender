"""Non-overlapping MeshBucket geometry primitives, organic foliage/conifers,
and invisible native Cycles AREA light helpers for R159 TERY.
"""

import math
import bpy
import bmesh
from mathutils import Vector


def add_area_light(col, root, fr, name, u, v, z, sx, sy, energy, color=(1.0, 0.96, 0.90)):
    """Native Cycles AREA light strictly hidden from camera/glossy/transmission rays."""
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.shape = "RECTANGLE"
    ldata.size = sx
    ldata.size_y = sy
    ldata.energy = energy
    ldata.color = color
    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    lobj.location = fr.uv_to_world(u, v, z)
    yaw = math.atan2(fr.ex[1], fr.ex[0])
    lobj.rotation_euler = (0.0, 0.0, yaw)
    lobj.visible_camera = False
    lobj.visible_glossy = False
    lobj.visible_transmission = False
    lobj.visible_volume_scatter = False
    col.objects.link(lobj)
    lobj.parent = root
    return lobj


def add_troffer_and_light(b_ceil, col, root, fr, name, u, v, z_ceil,
                          sx=0.60, sy=1.18, energy=62.0, color=(1.0, 0.96, 0.91)):
    """Physical recessed 2x4 ceiling troffer bezel + diffuser + invisible AREA light."""
    hx, hy = 0.5 * sx, 0.5 * sy
    # Bezel drops cleanly below ceiling plane by >= 8 mm (zero SAT coplanar overlap!)
    b_ceil.box(u - hx - 0.025, u + hx + 0.025, v - hy - 0.025, v + hy + 0.025,
               z_ceil - 0.032, z_ceil - 0.008, "chrome")
    b_ceil.box(u - hx + 0.01, u + hx - 0.01, v - hy + 0.01, v + hy - 0.01,
               z_ceil - 0.044, z_ceil - 0.033, "emit_cool")
    add_area_light(col, root, fr, name, u, v, z_ceil - 0.10, sx, sy, energy, color)


class MeshBucket:
    """Accumulates clean quad/cylinder/pipe/prism/foliage geometry in TeryFrame space."""

    def __init__(self, name, frame, materials):
        self.name = name
        self.frame = frame
        self.materials = materials
        self.mat_slots = []
        self.mat_index = {}
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def _slot(self, mat_key):
        if mat_key not in self.mat_index:
            self.mat_index[mat_key] = len(self.mat_slots)
            self.mat_slots.append(self.materials[mat_key])
        return self.mat_index[mat_key]

    def _add_face(self, pts_world, mat_key, uvs=None, smooth=False):
        verts = [self.bm.verts.new(p) for p in pts_world]
        try:
            face = self.bm.faces.new(verts)
        except ValueError:
            return None
        face.material_index = self._slot(mat_key)
        face.smooth = smooth
        if uvs is not None:
            for lp, uv in zip(face.loops, uvs):
                lp[self.uv_layer].uv = uv
        return face

    def box(self, u0, u1, v0, v1, z0, z1, mat_key, yaw=0.0):
        """Axis-aligned or yaw-rotated solid box in local (u, v, z) space."""
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        cu = 0.5 * (u0 + u1)
        cv = 0.5 * (v0 + v1)
        hu = 0.5 * (u1 - u0)
        hv = 0.5 * (v1 - v0)
        c = math.cos(yaw)
        s = math.sin(yaw)

        def pt(lu, lv, z):
            ru = cu + lu * c - lv * s
            rv = cv + lu * s + lv * c
            return self.frame.uv_to_world(ru, rv, z)

        p000 = pt(-hu, -hv, z0)
        p100 = pt(+hu, -hv, z0)
        p110 = pt(+hu, +hv, z0)
        p010 = pt(-hu, +hv, z0)
        p001 = pt(-hu, -hv, z1)
        p101 = pt(+hu, -hv, z1)
        p111 = pt(+hu, +hv, z1)
        p011 = pt(-hu, +hv, z1)

        faces = [
            (p000, p010, p110, p100),  # -Z
            (p001, p101, p111, p011),  # +Z
            (p000, p100, p101, p001),  # -V
            (p100, p110, p111, p101),  # +U
            (p110, p010, p011, p111),  # +V
            (p010, p000, p001, p011),  # -U
        ]
        uv4 = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for fpts in faces:
            self._add_face(fpts, mat_key, uv4, smooth=False)

    def quad_uv(self, p00, p10, p11, p01, mat_key):
        """Single-sided textured quad in local (u, v, z): p00=BL, p10=BR, p11=TR, p01=TL."""
        pts = [
            self.frame.uv_to_world(*p00),
            self.frame.uv_to_world(*p10),
            self.frame.uv_to_world(*p11),
            self.frame.uv_to_world(*p01),
        ]
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        self._add_face(pts, mat_key, uvs, smooth=False)

    def sign_on_wall(self, facing, u, v, z, width, height, mat_key,
                     frame_mat="bronze", depth=0.024, border=0.028):
        """Framed crisp upright sign panel with guaranteed readable non-mirrored UVs!"""
        hw = 0.5 * width
        hh = 0.5 * height
        eps = 0.020  # >= 20 mm clear of backing plate for strict 0 SAT even at world -725 m!
        if facing == "+U":
            self.box(u + 0.018, u + 0.018 + depth, v - hw - border, v + hw + border,
                     z - hh - border, z + hh + border, frame_mat)
            uf = u + 0.018 + depth + eps
            self.quad_uv((uf, v - hw, z - hh), (uf, v + hw, z - hh),
                         (uf, v + hw, z + hh), (uf, v - hw, z + hh), mat_key)
        elif facing == "-U":
            self.box(u - 0.018 - depth, u - 0.018, v - hw - border, v + hw + border,
                     z - hh - border, z + hh + border, frame_mat)
            uf = u - 0.018 - depth - eps
            self.quad_uv((uf, v + hw, z - hh), (uf, v - hw, z - hh),
                         (uf, v - hw, z + hh), (uf, v + hw, z + hh), mat_key)
        elif facing == "+V":
            self.box(u - hw - border, u + hw + border, v + 0.018, v + 0.018 + depth,
                     z - hh - border, z + hh + border, frame_mat)
            vf = v + 0.018 + depth + eps
            self.quad_uv((u + hw, vf, z - hh), (u - hw, vf, z - hh),
                         (u - hw, vf, z + hh), (u + hw, vf, z + hh), mat_key)
        elif facing == "-V":
            self.box(u - hw - border, u + hw + border, v - 0.018 - depth, v - 0.018,
                     z - hh - border, z + hh + border, frame_mat)
            vf = v - 0.018 - depth - eps
            self.quad_uv((u - hw, vf, z - hh), (u + hw, vf, z - hh),
                         (u + hw, vf, z + hh), (u - hw, vf, z + hh), mat_key)

    def cylinder_z(self, cu, cv, z0, z1, radius, mat_key, segs=16, cap_top=True, cap_bot=True):
        if z1 <= z0 + 1e-5 or radius <= 0.0:
            return
        ring0, ring1 = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            du = radius * math.cos(ang)
            dv = radius * math.sin(ang)
            ring0.append(self.frame.uv_to_world(cu + du, cv + dv, z0))
            ring1.append(self.frame.uv_to_world(cu + du, cv + dv, z1))
        for i in range(segs):
            j = (i + 1) % segs
            self._add_face([ring0[i], ring0[j], ring1[j], ring1[i]], mat_key, smooth=True)
        if cap_top:
            self._add_face(ring1, mat_key, smooth=False)
        if cap_bot:
            self._add_face(list(reversed(ring0)), mat_key, smooth=False)

    def hollow_ring_z(self, cu, cv, z0, z1, r_in, r_out, mat_key, segs=18):
        """True 3D hollow cylinder rim (for porcelain sink bowls and toilet rims!)."""
        if z1 <= z0 + 1e-5 or r_out <= r_in + 1e-4:
            return
        bo, to, bi, ti = [], [], [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ca, sa = math.cos(ang), math.sin(ang)
            bo.append(self.frame.uv_to_world(cu + r_out * ca, cv + r_out * sa, z0))
            to.append(self.frame.uv_to_world(cu + r_out * ca, cv + r_out * sa, z1))
            bi.append(self.frame.uv_to_world(cu + r_in * ca, cv + r_in * sa, z0))
            ti.append(self.frame.uv_to_world(cu + r_in * ca, cv + r_in * sa, z1))
        for i in range(segs):
            j = (i + 1) % segs
            self._add_face([bo[i], bo[j], to[j], to[i]], mat_key, smooth=True)
            self._add_face([bi[j], bi[i], ti[i], ti[j]], mat_key, smooth=True)
            self._add_face([to[i], to[j], ti[j], ti[i]], mat_key, smooth=False)
            self._add_face([bo[j], bo[i], bi[i], bi[j]], mat_key, smooth=False)

    def pipe(self, p0_uvz, p1_uvz, radius, mat_key, segs=14):
        """Smooth-shaded cylindrical pipe/brace between two local (u, v, z) points."""
        w0 = self.frame.uv_to_world(*p0_uvz)
        w1 = self.frame.uv_to_world(*p1_uvz)
        axis = w1 - w0
        length = axis.length
        if length < 1e-4 or radius <= 0.0:
            return
        d = axis / length
        ref = Vector((0.0, 0.0, 1.0)) if abs(d.z) < 0.92 else Vector((1.0, 0.0, 0.0))
        b1 = d.cross(ref).normalized()
        b2 = d.cross(b1).normalized()
        r0, r1 = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            off = (b1 * math.cos(a) + b2 * math.sin(a)) * radius
            r0.append(w0 + off)
            r1.append(w1 + off)
        for i in range(segs):
            j = (i + 1) % segs
            self._add_face([r0[i], r0[j], r1[j], r1[i]], mat_key, smooth=True)
        self._add_face(r1, mat_key, smooth=False)
        self._add_face(list(reversed(r0)), mat_key, smooth=False)

    def prism_poly(self, poly_uv, z0, z1, mat_key):
        """Extrude a simple 2D polygon in local (u, v) from z0 to z1."""
        area = 0.0
        n = len(poly_uv)
        for i in range(n):
            u0, v0 = poly_uv[i]
            u1, v1 = poly_uv[(i + 1) % n]
            area += u0 * v1 - u1 * v0
        pts = list(poly_uv) if area > 0 else list(reversed(poly_uv))
        bot = [self.frame.uv_to_world(u, v, z0) for u, v in pts]
        top = [self.frame.uv_to_world(u, v, z1) for u, v in pts]
        for i in range(n):
            j = (i + 1) % n
            self._add_face([bot[i], bot[j], top[j], top[i]], mat_key, smooth=False)
        f_top = self._add_face(top, mat_key, smooth=False)
        f_bot = self._add_face(list(reversed(bot)), mat_key, smooth=False)
        if f_top is not None and f_bot is not None:
            bmesh.ops.triangulate(self.bm, faces=[f_top, f_bot])

    def shrub_perennial(self, cu, cv, z_base, radius, height, foliage_mat="foliage",
                        bloom_mat=None, seed=1):
        """Dense fine-leaved mounded perennial shrub (84 delicate narrow leaves + 42 tiny flower florets)."""
        # 4 concentric densely packed dome rings of fine small organic leaves (zero chunky diamond shards!)
        rings = [
            (28, 0.62, 0.98, 0.08, 0.42),
            (24, 0.42, 0.84, 0.28, 0.68),
            (18, 0.20, 0.62, 0.52, 0.88),
            (14, 0.04, 0.36, 0.72, 1.00),
        ]
        idx = 0
        for count, r_in_f, r_out_f, z_lo_f, z_hi_f in rings:
            for k in range(count):
                idx += 1
                hsh = (seed * 73 + idx * 31) % 97
                ang = 2.0 * math.pi * (k / float(count)) + (hsh - 48) * 0.015
                ca, sa = math.cos(ang), math.sin(ang)
                pa, pb = -sa, ca
                r0 = radius * r_in_f * (0.86 + 0.26 * (hsh % 5) / 4.0)
                r1 = radius * r_out_f * (0.88 + 0.24 * ((hsh // 5) % 5) / 4.0)
                # Keep individual leaf blades compact & delicate (<= 0.22 m long, 0.065 m wide!)
                r_len = min(0.22, max(0.11, r1 - r0))
                r1 = r0 + r_len
                rm = 0.5 * (r0 + r1)
                z0 = z_base + height * z_lo_f * (0.86 + 0.22 * (hsh % 3) / 2.0)
                z1 = z_base + height * z_hi_f * (0.88 + 0.20 * ((hsh // 3) % 3) / 2.0)
                zm = 0.5 * (z0 + z1) + 0.035
                wf = min(0.065, radius * 0.085)
                p0 = self.frame.uv_to_world(cu + ca * r0, cv + sa * r0, z0)
                p1 = self.frame.uv_to_world(cu + ca * rm + pa * wf, cv + sa * rm + pb * wf, zm)
                p2 = self.frame.uv_to_world(cu + ca * r1, cv + sa * r1, z1 - 0.03)
                p3 = self.frame.uv_to_world(cu + ca * rm - pa * wf, cv + sa * rm - pb * wf, zm)
                self._add_face([p0, p1, p2, p3], foliage_mat, smooth=True)
                # Delicate tiny blossom floret clusters nestled across outer & upper foliage dome
                if bloom_mat is not None and (idx % 2 == 0):
                    br = rm * (0.94 + 0.10 * (hsh % 3))
                    bz = z1 + 0.015 + 0.035 * ((hsh // 7) % 3)
                    bw = 0.032
                    bu = cu + ca * br
                    bv = cv + sa * br
                    f0 = self.frame.uv_to_world(bu - ca * bw, bv - sa * bw, bz - 0.018)
                    f1 = self.frame.uv_to_world(bu + pa * bw, bv + pb * bw, bz + 0.018)
                    f2 = self.frame.uv_to_world(bu + ca * bw, bv + sa * bw, bz + 0.045)
                    f3 = self.frame.uv_to_world(bu - pa * bw, bv - pb * bw, bz + 0.018)
                    self._add_face([f0, f1, f2, f3], bloom_mat, smooth=True)

    def evergreen_tree(self, cu, cv, z_base, radius=1.55, height=4.4, seed=1):
        """Lush densely layered 14-tier coniferous spruce/pine tree (zero skeletal sky gaps!)."""
        self.cylinder_z(cu, cv, z_base, z_base + height * 0.72, radius * 0.09, "bark", segs=10)
        n_tiers = 14
        for t in range(n_tiers):
            frac = t / float(n_tiers - 1)
            zt = z_base + height * (0.10 + 0.85 * frac)
            rt = radius * (1.02 - 0.80 * (frac ** 0.92))
            n_boughs = 16 - (t // 3)
            for b in range(n_boughs):
                ang = 2.0 * math.pi * (b / float(n_boughs)) + t * 0.43 + (seed % 7) * 0.3
                hsh = (seed * 29 + t * 17 + b * 11) % 19
                ca, sa = math.cos(ang), math.sin(ang)
                pa, pb = -sa, ca
                r_var = rt * (0.88 + 0.22 * (hsh / 18.0))
                wb = r_var * 0.34
                # Main outward drooping spruce bough
                p0 = self.frame.uv_to_world(cu + ca * 0.05, cv + sa * 0.05, zt + 0.20)
                p1 = self.frame.uv_to_world(cu + ca * r_var * 0.55 + pa * wb,
                                            cv + sa * r_var * 0.55 + pb * wb, zt + 0.04)
                p2 = self.frame.uv_to_world(cu + ca * r_var, cv + sa * r_var, zt - 0.26)
                p3 = self.frame.uv_to_world(cu + ca * r_var * 0.55 - pa * wb,
                                            cv + sa * r_var * 0.55 - pb * wb, zt + 0.04)
                self._add_face([p0, p1, p2, p3], "evergreen", smooth=True)
                # Secondary angled upper sub-frond filling any vertical gap between tiers!
                if b % 2 == 0:
                    q0 = self.frame.uv_to_world(cu + ca * 0.08, cv + sa * 0.08, zt + 0.28)
                    q1 = self.frame.uv_to_world(cu + ca * r_var * 0.42 + pa * wb * 0.8,
                                                cv + sa * r_var * 0.42 + pb * wb * 0.8, zt + 0.14)
                    q2 = self.frame.uv_to_world(cu + ca * r_var * 0.78, cv + sa * r_var * 0.78, zt - 0.06)
                    q3 = self.frame.uv_to_world(cu + ca * r_var * 0.42 - pa * wb * 0.8,
                                                cv + sa * r_var * 0.42 - pb * wb * 0.8, zt + 0.14)
                    self._add_face([q0, q1, q2, q3], "evergreen", smooth=True)

    def build_object(self, collection, parent_obj):
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for mat in self.mat_slots:
            mesh.materials.append(mat)
        obj = bpy.data.objects.new(self.name, mesh)
        collection.objects.link(obj)
        obj.parent = parent_obj
        return obj
