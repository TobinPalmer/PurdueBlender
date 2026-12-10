"""Zero-SAT local-XYZ MeshBuilder, branching botanical greenery & articulated architectural props for Rank 110:
Purdue Winifred Parker Residence Hall (`winifred_parker_hall`, `PKRW`).
"""
import math
import random
import bpy
import bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon


class MeshBuilder:
    """Fast local-XYZ mesh accumulator supporting skip_faces & UV mapping for 0.000 mm flush seating (0/0 SAT!)."""
    def __init__(self, name: str, mats: dict):
        self.name = name
        self.mats = mats
        self.mat_list = []
        self.mat_idx = {}
        self.verts = []
        self.faces = []
        self.face_mats = []
        self.face_uvs = []

    def _mi(self, mkey: str) -> int:
        if mkey not in self.mat_idx:
            self.mat_idx[mkey] = len(self.mat_list)
            self.mat_list.append(self.mats[mkey])
        return self.mat_idx[mkey]

    def _v(self, p) -> int:
        idx = len(self.verts)
        self.verts.append((float(p[0]), float(p[1]), float(p[2])))
        return idx

    def face_uv(self, pts, mkey: str, uvs=None):
        ids = [self._v(p) for p in pts]
        self.faces.append(ids)
        self.face_mats.append(self._mi(mkey))
        if uvs is not None:
            self.face_uvs.append(uvs)
        else:
            p0, p1, p2 = Vector(pts[0]), Vector(pts[1]), Vector(pts[2])
            e1 = (p1 - p0)
            if e1.length < 1e-6:
                self.face_uvs.append([(0.0, 0.0)] * len(pts))
                return
            t1 = e1.normalized()
            n = e1.cross(p2 - p0)
            t2 = (n.cross(t1)).normalized() if n.length > 1e-6 else Vector((0.0, 0.0, 1.0))
            self.face_uvs.append([((Vector(p) - p0).dot(t1), (Vector(p) - p0).dot(t2)) for p in pts])

    def quad_uv(self, p0, p1, p2, p3, mkey: str, u0=0.0, v0=0.0, u1=1.0, v1=1.0):
        self.face_uv([p0, p1, p2, p3], mkey, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

    def box(self, x0, x1, y0, y1, z0, z1, mkey: str, skip_faces=None):
        sf = skip_faces or set()
        if x1 < x0: x0, x1 = x1, x0
        if y1 < y0: y0, y1 = y1, y0
        if z1 < z0: z0, z1 = z1, z0
        p000, p100, p110, p010 = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
        p001, p101, p111, p011 = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
        if "-Z" not in sf: self.face_uv([p000, p010, p110, p100], mkey)
        if "+Z" not in sf: self.face_uv([p001, p101, p111, p011], mkey)
        if "-Y" not in sf: self.face_uv([p000, p100, p101, p001], mkey)
        if "+Y" not in sf: self.face_uv([p110, p010, p011, p111], mkey)
        if "-X" not in sf: self.face_uv([p010, p000, p001, p011], mkey)
        if "+X" not in sf: self.face_uv([p100, p110, p111, p101], mkey)

    def rbox(self, cx, cy, wx, wy, z0, z1, yaw, mkey: str, skip_faces=None):
        sf = skip_faces or set()
        ca, sa = math.cos(yaw), math.sin(yaw)
        hx, hy = 0.5 * wx, 0.5 * wy
        def pt(lx, ly, z): return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z)
        p000, p100, p110, p010 = pt(-hx, -hy, z0), pt(hx, -hy, z0), pt(hx, hy, z0), pt(-hx, hy, z0)
        p001, p101, p111, p011 = pt(-hx, -hy, z1), pt(hx, -hy, z1), pt(hx, hy, z1), pt(-hx, hy, z1)
        if "-Z" not in sf: self.face_uv([p000, p010, p110, p100], mkey)
        if "+Z" not in sf: self.face_uv([p001, p101, p111, p011], mkey)
        if "-Y" not in sf: self.face_uv([p000, p100, p101, p001], mkey)
        if "+Y" not in sf: self.face_uv([p110, p010, p011, p111], mkey)
        if "-X" not in sf: self.face_uv([p010, p000, p001, p011], mkey)
        if "+X" not in sf: self.face_uv([p100, p110, p111, p101], mkey)

    def bevel_box(self, x0, x1, y0, y1, z0, z1, mkey: str, bev=0.03):
        if x1 < x0: x0, x1 = x1, x0
        if y1 < y0: y0, y1 = y1, y0
        if z1 < z0: z0, z1 = z1, z0
        b = min(bev, (x1 - x0) * 0.25, (y1 - y0) * 0.25, (z1 - z0) * 0.35)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x = x0 if v.co.x < 0 else x1
            v.co.y = y0 if v.co.y < 0 else y1
            v.co.z = z0 if v.co.z < 0 else z1
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=b, segments=2, affect="EDGES", clamp_overlap=True)
        for f in bm.faces:
            self.face_uv([(v.co.x, v.co.y, v.co.z) for v in f.verts], mkey)
        bm.free()

    def poly_slab(self, poly_xy, z0, z1, mkey: str, skip_bot=False, skip_top=False):
        n = len(poly_xy)
        tris = tessellate_polygon([[Vector((x, y, 0.0)) for x, y in poly_xy]])
        if not skip_top:
            for a, b, c in tris:
                self.face_uv([(poly_xy[a][0], poly_xy[a][1], z1),
                              (poly_xy[b][0], poly_xy[b][1], z1),
                              (poly_xy[c][0], poly_xy[c][1], z1)], mkey)
        if not skip_bot:
            for a, b, c in tris:
                self.face_uv([(poly_xy[c][0], poly_xy[c][1], z0),
                              (poly_xy[b][0], poly_xy[b][1], z0),
                              (poly_xy[a][0], poly_xy[a][1], z0)], mkey)
        for i in range(n):
            p0, p1 = poly_xy[i], poly_xy[(i + 1) % n]
            self.face_uv([(p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], z1), (p0[0], p0[1], z1)], mkey)

    def cylinder_z(self, cx, cy, z0, z1, r, mkey: str, segs=16, cap_bot=True, cap_top=True):
        ring0, ring1 = [], []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            ring0.append((x, y, z0)); ring1.append((x, y, z1))
        for k in range(segs):
            kn = (k + 1) % segs
            self.face_uv([ring0[k], ring0[kn], ring1[kn], ring1[k]], mkey)
        if cap_bot: self.face_uv(list(reversed(ring0)), mkey)
        if cap_top: self.face_uv(ring1, mkey)

    def pipe(self, p0, p1, r, mkey: str, segs=8):
        v0, v1 = Vector(p0), Vector(p1)
        ax = v1 - v0
        if ax.length < 1e-6:
            return
        d = ax.normalized()
        up = Vector((0.0, 0.0, 1.0)) if abs(d.z) < 0.92 else Vector((1.0, 0.0, 0.0))
        t1 = d.cross(up).normalized()
        t2 = d.cross(t1).normalized()
        r0, r1 = [], []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            off = (t1 * math.cos(a) + t2 * math.sin(a)) * r
            r0.append(tuple(v0 + off)); r1.append(tuple(v1 + off))
        for k in range(segs):
            kn = (k + 1) % segs
            self.face_uv([r0[k], r0[kn], r1[kn], r1[k]], mkey)
        self.face_uv(list(reversed(r0)), mkey)
        self.face_uv(r1, mkey)

    def sign_on_wall(self, normal_dir: str, x, y, z, w, h, mkey: str, frame_mat=None, depth=0.024):
        """Wall-mounted plaque/sign guaranteed upright, outward-reading & 0/0 SAT (true 4-sided frame bezel!)."""
        hw, hh = 0.5 * w, 0.5 * h
        off = depth if frame_mat else 0.022
        if normal_dir == "+Y":
            if frame_mat: self.box(x - hw - 0.04, x + hw + 0.04, y, y + depth, z - hh - 0.04, z + hh + 0.04, frame_mat, skip_faces={"-Y", "+Y"})
            self.quad_uv((x + hw, y + off, z - hh), (x - hw, y + off, z - hh), (x - hw, y + off, z + hh), (x + hw, y + off, z + hh), mkey)
        elif normal_dir == "-Y":
            if frame_mat: self.box(x - hw - 0.04, x + hw + 0.04, y - depth, y, z - hh - 0.04, z + hh + 0.04, frame_mat, skip_faces={"+Y", "-Y"})
            self.quad_uv((x - hw, y - off, z - hh), (x + hw, y - off, z - hh), (x + hw, y - off, z + hh), (x - hw, y - off, z + hh), mkey)
        elif normal_dir == "+X":
            if frame_mat: self.box(x, x + depth, y - hw - 0.04, y + hw + 0.04, z - hh - 0.04, z + hh + 0.04, frame_mat, skip_faces={"-X", "+X"})
            self.quad_uv((x + off, y - hw, z - hh), (x + off, y + hw, z - hh), (x + off, y + hw, z + hh), (x + off, y - hw, z + hh), mkey)
        elif normal_dir == "-X":
            if frame_mat: self.box(x - depth, x, y - hw - 0.04, y + hw + 0.04, z - hh - 0.04, z + hh + 0.04, frame_mat, skip_faces={"+X", "-X"})
            self.quad_uv((x - off, y + hw, z - hh), (x - off, y - hw, z - hh), (x - off, y - hw, z + hh), (x - off, y + hw, z + hh), mkey)

    def add_campus_tree(self, cx, cy, z0, height=8.5, crown_r=2.8, seed=1):
        """Pure-leaf branching Fibonacci campus tree (ZERO sphere/icosphere blobs!)."""
        rng = random.Random(seed)
        th = height * 0.38
        self.cylinder_z(cx, cy, z0, z0 + th, 0.16, "bark", segs=8, cap_bot=False)
        limbs = []
        for k in range(5):
            a = k * (2.0 * math.pi / 5.0) + rng.uniform(-0.22, 0.22)
            r_l = crown_r * rng.uniform(0.45, 0.72)
            p_end = (cx + r_l * math.cos(a), cy + r_l * math.sin(a), z0 + height * rng.uniform(0.62, 0.80))
            self.pipe((cx, cy, z0 + th * 0.85), p_end, 0.068, "bark", segs=6)
            limbs.append(p_end)
        limbs.append((cx, cy, z0 + height * 0.86))
        for idx, (lx, ly, lz) in enumerate(limbs):
            for lf in range(28):
                phi = lf * 2.39996 + idx
                rad = crown_r * 0.54 * math.sqrt((lf + 0.5) / 28.0)
                dz = rng.uniform(-0.45, 0.55) * crown_r * 0.45
                px, py, pz = lx + rad * math.cos(phi), ly + rad * math.sin(phi), lz + dz
                ls = rng.uniform(0.32, 0.52)
                ya = rng.uniform(0, 6.28); pi = rng.uniform(-0.45, 0.45)
                dx, dy, dzv = ls * math.cos(ya), ls * math.sin(ya), ls * math.sin(pi)
                sx, sy = -0.42 * dy, 0.42 * dx
                mk = "leaf_a" if (lf + idx) % 2 == 0 else "leaf_b"
                self.face_uv([(px - dx * 0.4, py - dy * 0.4, pz - dzv * 0.4),
                              (px + sx, py + sy, pz + 0.08),
                              (px + dx * 0.6, py + dy * 0.6, pz + dzv * 0.6),
                              (px - sx, py - sy, pz - 0.06)], mk)

    def add_shrub(self, cx, cy, z0, radius=0.52, height=0.58, seed=1):
        """Organic multi-frond botanical shrub (ZERO sphere/box blobs!)."""
        rng = random.Random(seed)
        for k in range(34):
            phi = k * 2.39996 + seed
            rr = radius * math.sqrt((k + 0.5) / 34.0)
            px, py = cx + rr * math.cos(phi), cy + rr * math.sin(phi)
            pz = z0 + height * rng.uniform(0.18, 0.92) * (1.0 - 0.42 * (rr / max(radius, 0.01)))
            ls = rng.uniform(0.16, 0.26)
            dx, dy = ls * math.cos(phi), ls * math.sin(phi)
            sx, sy = -0.45 * dy, 0.45 * dx
            self.face_uv([(px - dx * 0.3, py - dy * 0.3, pz - 0.04),
                          (px + sx, py + sy, pz + 0.06),
                          (px + dx * 0.7, py + dy * 0.7, pz + 0.09),
                          (px - sx, py - sy, pz - 0.02)], "shrub_leaf" if k % 3 else "leaf_b")

    def to_object(self, col, root):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts, [], self.faces)
        for mat in self.mat_list:
            mesh.materials.append(mat)
        uv_layer = mesh.uv_layers.new(name="UVMap")
        for fi, poly in enumerate(mesh.polygons):
            poly.material_index = self.face_mats[fi]
            uvs = self.face_uvs[fi]
            for li, lidx in enumerate(poly.loop_indices):
                uv_layer.data[lidx].uv = uvs[li] if li < len(uvs) else (0.0, 0.0)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        col.objects.link(obj)
        obj.parent = root
        return obj


def add_area_light(col, root, name, x, y, z, sx, sy, energy, color=(1.0, 0.96, 0.88)):
    """Native Cycles AREA light strictly invisible to camera, glossy & transmission rays!"""
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.shape = "RECTANGLE"
    ldata.size = float(sx)
    ldata.size_y = float(sy)
    ldata.energy = float(energy)
    ldata.color = color
    lobj = bpy.data.objects.new(name, ldata)
    lobj.location = (float(x), float(y), float(z))
    lobj.rotation_euler = (0.0, 0.0, 0.0)
    lobj.visible_camera = False
    lobj.visible_glossy = False
    lobj.visible_transmission = False
    col.objects.link(lobj)
    lobj.parent = root
    return lobj


def add_linear_led(b_ceil, col, root, name, cx, cy, z_ceil, length, axis="Y", power=340.0):
    hw = 0.11; hl = 0.5 * length
    if axis == "Y":
        b_ceil.box(cx - hw, cx + hw, cy - hl, cy + hl, z_ceil - 0.08, z_ceil, "bronze_dark", skip_faces={"+Z", "-Z"})
        b_ceil.box(cx - hw + 0.015, cx + hw - 0.015, cy - hl + 0.02, cy + hl - 0.02, z_ceil - 0.10, z_ceil - 0.08, "emit_cool", skip_faces={"+Z"})
        add_area_light(col, root, name, cx, cy, z_ceil - 0.22, 0.55, max(1.2, length * 0.85), power)
    else:
        b_ceil.box(cx - hl, cx + hl, cy - hw, cy + hw, z_ceil - 0.08, z_ceil, "bronze_dark", skip_faces={"+Z", "-Z"})
        b_ceil.box(cx - hl + 0.02, cx + hl - 0.02, cy - hw + 0.015, cy + hw - 0.015, z_ceil - 0.10, z_ceil - 0.08, "emit_cool", skip_faces={"+Z"})
        add_area_light(col, root, name, cx, cy, z_ceil - 0.22, max(1.2, length * 0.85), 0.55, power)


def add_baseboard(b, axis, fixed, a0, a1, z0, mkey="walnut", side=1, h=0.11, t=0.022):
    if axis == "X":
        x0, x1 = (fixed, fixed + t) if side > 0 else (fixed - t, fixed)
        b.box(x0, x1, a0, a1, z0, z0 + h, mkey, skip_faces={"-Z", "-X" if side > 0 else "+X"})
    else:
        y0, y1 = (fixed, fixed + t) if side > 0 else (fixed - t, fixed)
        b.box(a0, a1, y0, y1, z0, z0 + h, mkey, skip_faces={"-Z", "-Y" if side > 0 else "+Y"})


def build_partition(b, axis, fixed, a0, a1, z0, z1, thick=0.14, mat="wall_white", doors=None, door_h=2.25):
    ht = 0.5 * thick
    segs = sorted(doors or [])
    cur = a0
    for da, db in segs:
        if da > cur + 0.04:
            if axis == "X": b.box(fixed - ht, fixed + ht, cur, da, z0, z1, mat, skip_faces={"-Z", "+Z"})
            else:           b.box(cur, da, fixed - ht, fixed + ht, z0, z1, mat, skip_faces={"-Z", "+Z"})
        if z0 + door_h < z1 - 0.05:
            if axis == "X":
                b.box(fixed - ht, fixed + ht, da, db, z0 + door_h, z1, mat, skip_faces={"-Y", "+Y", "+Z"})
                b.box(fixed - ht - 0.022, fixed + ht + 0.022, da + 0.002, da + 0.052, z0, z0 + door_h - 0.05, "walnut", skip_faces={"-Z", "+Z", "-Y"})
                b.box(fixed - ht - 0.022, fixed + ht + 0.022, db - 0.052, db - 0.002, z0, z0 + door_h - 0.05, "walnut", skip_faces={"-Z", "+Z", "+Y"})
                b.box(fixed - ht - 0.022, fixed + ht + 0.022, da + 0.002, db - 0.002, z0 + door_h - 0.05, z0 + door_h, "walnut", skip_faces={"+Z", "-Y", "+Y"})
            else:
                b.box(da, db, fixed - ht, fixed + ht, z0 + door_h, z1, mat, skip_faces={"-X", "+X", "+Z"})
                b.box(da + 0.002, da + 0.052, fixed - ht - 0.022, fixed + ht + 0.022, z0, z0 + door_h - 0.05, "walnut", skip_faces={"-Z", "+Z", "-X"})
                b.box(db - 0.052, db - 0.002, fixed - ht - 0.022, fixed + ht + 0.022, z0, z0 + door_h - 0.05, "walnut", skip_faces={"-Z", "+Z", "+X"})
                b.box(da + 0.002, db - 0.002, fixed - ht - 0.022, fixed + ht + 0.022, z0 + door_h - 0.05, z0 + door_h, "walnut", skip_faces={"+Z", "-X", "+X"})
        cur = max(cur, db)
    if cur < a1 - 0.04:
        if axis == "X": b.box(fixed - ht, fixed + ht, cur, a1, z0, z1, mat, skip_faces={"-Z", "+Z"})
        else:           b.box(cur, a1, fixed - ht, fixed + ht, z0, z1, mat, skip_faces={"-Z", "+Z"})


def add_indoor_plant(b, cx, cy, z0, height=1.55, seed=1):
    rng = random.Random(seed)
    b.cylinder_z(cx, cy, z0, z0 + 0.42, 0.22, "wall_warm", segs=16, cap_bot=False)
    b.cylinder_z(cx, cy, z0 + 0.36, z0 + 0.44, 0.19, "mulch", segs=14, cap_bot=False)
    for st in range(3):
        a = st * 2.094 + rng.uniform(-0.2, 0.2)
        p_top = (cx + 0.14 * math.cos(a), cy + 0.14 * math.sin(a), z0 + height * rng.uniform(0.74, 0.92))
        b.pipe((cx, cy, z0 + 0.42), p_top, 0.018, "bark", segs=6)
        for lf in range(14):
            phi = lf * 2.39996 + st
            rad = 0.26 * math.sqrt((lf + 0.5) / 14.0)
            px, py = p_top[0] + rad * math.cos(phi), p_top[1] + rad * math.sin(phi)
            pz = p_top[2] + rng.uniform(-0.22, 0.16)
            ls = rng.uniform(0.14, 0.22)
            dx, dy = ls * math.cos(phi), ls * math.sin(phi)
            sx, sy = -0.45 * dy, 0.45 * dx
            b.face_uv([(px - dx * 0.3, py - dy * 0.3, pz - 0.03),
                       (px + sx, py + sy, pz + 0.04),
                       (px + dx * 0.7, py + dy * 0.7, pz + 0.05),
                       (px - sx, py - sy, pz - 0.02)], "leaf_a" if lf % 2 == 0 else "leaf_b")


def add_sofa(b, cx, cy, z0, length=2.40, yaw=0.0, mat="sofa_charcoal", pillow_a="chair_gold", pillow_b="chair_navy"):
    ca, sa = math.cos(yaw), math.sin(yaw)
    def pt(lx, ly): return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)
    hl = 0.5 * length
    for lx in (-hl + 0.14, hl - 0.14):
        for ly in (-0.34, 0.34):
            px, py = pt(lx, ly)
            b.cylinder_z(px, py, z0, z0 + 0.12, 0.024, "bronze_dark", segs=8, cap_bot=False, cap_top=False)
    b.rbox(cx, cy, length, 0.84, z0 + 0.12, z0 + 0.34, yaw, mat)
    b.rbox(*pt(0.0, -0.32), length - 0.20, 0.20, z0 + 0.34, z0 + 0.80, yaw, mat, skip_faces={"-Z"})
    for sx in (-hl + 0.08, hl - 0.08):
        b.rbox(*pt(sx, 0.02), 0.16, 0.80, z0 + 0.34, z0 + 0.62, yaw, mat, skip_faces={"-Z"})
    n_c = max(2, int(round(length / 0.82)))
    cw = (length - 0.36) / n_c
    for k in range(n_c):
        lx = -0.5 * (length - 0.36) + (k + 0.5) * cw
        b.rbox(*pt(lx, 0.10), cw - 0.04, 0.58, z0 + 0.34, z0 + 0.46, yaw, mat, skip_faces={"-Z"})
    b.rbox(*pt(-hl + 0.34, -0.14), 0.34, 0.14, z0 + 0.46, z0 + 0.72, yaw + 0.20, pillow_a, skip_faces={"-Z"})
    b.rbox(*pt( hl - 0.34, -0.14), 0.34, 0.14, z0 + 0.46, z0 + 0.72, yaw - 0.20, pillow_b, skip_faces={"-Z"})


def add_chair(b, cx, cy, z0, yaw=0.0, mat_seat="chair_gold", style="dining"):
    ca, sa = math.cos(yaw), math.sin(yaw)
    def pt(lx, ly): return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)
    if style == "lounge":
        b.cylinder_z(cx, cy, z0, z0 + 0.04, 0.24, "chrome", segs=14, cap_bot=False)
        b.cylinder_z(cx, cy, z0 + 0.04, z0 + 0.34, 0.042, "chrome", segs=10, cap_bot=False, cap_top=False)
        b.rbox(cx, cy, 0.72, 0.68, z0 + 0.34, z0 + 0.48, yaw, mat_seat)
        b.rbox(*pt(0.0, -0.26), 0.72, 0.16, z0 + 0.48, z0 + 0.84, yaw, mat_seat, skip_faces={"-Z"})
    elif style == "stool":
        for lx in (-0.16, 0.16):
            for ly in (-0.16, 0.16):
                b.cylinder_z(*pt(lx, ly), z0, z0 + 0.68, 0.015, "bronze_dark", segs=8, cap_bot=False, cap_top=False)
        b.rbox(cx, cy, 0.40, 0.38, z0 + 0.68, z0 + 0.75, yaw, mat_seat)
        b.rbox(*pt(0.0, -0.16), 0.38, 0.06, z0 + 0.75, z0 + 0.94, yaw, mat_seat, skip_faces={"-Z"})
    elif style == "office":
        b.cylinder_z(cx, cy, z0, z0 + 0.04, 0.26, "bronze_dark", segs=12, cap_bot=False)
        b.cylinder_z(cx, cy, z0 + 0.04, z0 + 0.44, 0.028, "bronze_dark", segs=8, cap_bot=False, cap_top=False)
        b.rbox(cx, cy, 0.48, 0.46, z0 + 0.44, z0 + 0.51, yaw, mat_seat)
        b.rbox(*pt(0.0, -0.20), 0.46, 0.06, z0 + 0.51, z0 + 0.90, yaw, mat_seat, skip_faces={"-Z"})
    else:
        for lx in (-0.20, 0.20):
            for ly in (-0.20, 0.20):
                b.cylinder_z(*pt(lx, ly), z0, z0 + 0.44, 0.016, "bronze_dark", segs=8, cap_bot=False, cap_top=False)
        b.rbox(cx, cy, 0.46, 0.44, z0 + 0.44, z0 + 0.50, yaw, mat_seat)
        b.rbox(*pt(0.0, -0.19), 0.44, 0.055, z0 + 0.50, z0 + 0.86, yaw, mat_seat, skip_faces={"-Z"})


def add_stocked_bookcase(b, cx, cy, z0, width=2.20, height=2.25, depth=0.42, axis="X", seed=1):
    rng = random.Random(seed)
    hw, hd = 0.5 * width, 0.5 * depth
    palette = ["chair_navy", "chair_gold", "chair_teal", "brick_purdue", "sofa_charcoal", "bed_cream", "walnut"]
    if axis == "X":
        b.box(cx - hw, cx + hw, cy - hd, cy - hd + 0.03, z0, z0 + height, "walnut", skip_faces={"-Z"})
        b.box(cx - hw, cx - hw + 0.04, cy - hd + 0.03, cy + hd, z0, z0 + height, "walnut", skip_faces={"-Z", "-Y"})
        b.box(cx + hw - 0.04, cx + hw, cy - hd + 0.03, cy + hd, z0, z0 + height, "walnut", skip_faces={"-Z", "-Y"})
        b.box(cx - hw + 0.04, cx + hw - 0.04, cy - hd + 0.03, cy + hd, z0 + height - 0.05, z0 + height, "walnut", skip_faces={"-X", "+X", "-Y"})
        for ks in range(5):
            zs = z0 + 0.14 + ks * 0.41
            b.box(cx - hw + 0.04, cx + hw - 0.04, cy - hd + 0.03, cy + hd - 0.02, zs, zs + 0.032, "walnut", skip_faces={"-X", "+X", "-Y"})
            cur = cx - hw + 0.08
            while cur < cx + hw - 0.16:
                if rng.random() < 0.14:
                    cur += rng.uniform(0.08, 0.14); continue
                bw = rng.uniform(0.042, 0.082); bh = rng.uniform(0.20, 0.31); bd = rng.uniform(0.20, 0.28)
                b.box(cur, cur + bw, cy - hd + 0.055, cy - hd + 0.055 + bd, zs + 0.032, zs + 0.032 + bh, rng.choice(palette), skip_faces={"-Z"})
                cur += bw + 0.022
    else:
        b.box(cx - hd, cx - hd + 0.03, cy - hw, cy + hw, z0, z0 + height, "walnut", skip_faces={"-Z"})
        b.box(cx - hd + 0.03, cx + hd, cy - hw, cy - hw + 0.04, z0, z0 + height, "walnut", skip_faces={"-Z", "-X"})
        b.box(cx - hd + 0.03, cx + hd, cy + hw - 0.04, cy + hw, z0, z0 + height, "walnut", skip_faces={"-Z", "-X"})
        b.box(cx - hd + 0.03, cx + hd, cy - hw + 0.04, cy + hw - 0.04, z0 + height - 0.05, z0 + height, "walnut", skip_faces={"-Y", "+Y", "-X"})
        for ks in range(5):
            zs = z0 + 0.14 + ks * 0.41
            b.box(cx - hd + 0.03, cx + hd - 0.02, cy - hw + 0.04, cy + hw - 0.04, zs, zs + 0.032, "walnut", skip_faces={"-Y", "+Y", "-X"})
            cur = cy - hw + 0.08
            while cur < cy + hw - 0.16:
                if rng.random() < 0.14:
                    cur += rng.uniform(0.08, 0.14); continue
                bw = rng.uniform(0.042, 0.082); bh = rng.uniform(0.20, 0.31); bd = rng.uniform(0.20, 0.28)
                b.box(cx - hd + 0.055, cx - hd + 0.055 + bd, cur, cur + bw, zs + 0.032, zs + 0.032 + bh, rng.choice(palette), skip_faces={"-Z"})
                cur += bw + 0.022


def add_sculpted_toilet(b, cx, cy, z0, back_dir="+X"):
    b.cylinder_z(cx, cy, z0, z0 + 0.28, 0.15, "porcelain", segs=16, cap_bot=False)
    b.cylinder_z(cx, cy, z0 + 0.28, z0 + 0.42, 0.21, "porcelain", segs=18, cap_bot=False)
    b.cylinder_z(cx, cy, z0 + 0.42, z0 + 0.45, 0.19, "porcelain", segs=16, cap_bot=False)
    if back_dir == "+X":
        b.box(cx + 0.14, cx + 0.38, cy - 0.22, cy + 0.22, z0 + 0.42, z0 + 0.86, "porcelain", skip_faces={"-Z"})
    elif back_dir == "-X":
        b.box(cx - 0.38, cx - 0.14, cy - 0.22, cy + 0.22, z0 + 0.42, z0 + 0.86, "porcelain", skip_faces={"-Z"})
    elif back_dir == "+Y":
        b.box(cx - 0.22, cx + 0.22, cy + 0.14, cy + 0.38, z0 + 0.42, z0 + 0.86, "porcelain", skip_faces={"-Z"})
    else:
        b.box(cx - 0.22, cx + 0.22, cy - 0.38, cy - 0.14, z0 + 0.42, z0 + 0.86, "porcelain", skip_faces={"-Z"})


def add_hollow_sink(b, cx, cy, z_top, wx=0.46, wy=0.54):
    hx, hy = 0.5 * wx, 0.5 * wy
    b.box(cx - hx, cx + hx, cy - hy, cy - hy + 0.04, z_top, z_top + 0.07, "porcelain", skip_faces={"-Z"})
    b.box(cx - hx, cx + hx, cy + hy - 0.04, cy + hy, z_top, z_top + 0.07, "porcelain", skip_faces={"-Z"})
    b.box(cx - hx, cx - hx + 0.04, cy - hy + 0.04, cy + hy - 0.04, z_top, z_top + 0.07, "porcelain", skip_faces={"-Z", "-Y", "+Y"})
    b.box(cx + hx - 0.04, cx + hx, cy - hy + 0.04, cy + hy - 0.04, z_top, z_top + 0.07, "porcelain", skip_faces={"-Z", "-Y", "+Y"})
    b.quad_uv((cx - hx + 0.04, cy - hy + 0.04, z_top + 0.020), (cx + hx - 0.04, cy - hy + 0.04, z_top + 0.020),
              (cx + hx - 0.04, cy + hy - 0.04, z_top + 0.020), (cx - hx + 0.04, cy + hy - 0.04, z_top + 0.020), "porcelain")
    b.cylinder_z(cx, cy, z_top + 0.020, z_top + 0.032, 0.028, "basin_dark", segs=12, cap_bot=False)
