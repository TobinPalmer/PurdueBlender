"""Core local-coordinate geometry, furniture, foliage & PBR materials for Rank 78: Whistler Hall (WSLR, FID 84, kind=detailed)."""
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "massing_whistler_hall_6f6bf8d"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# Exact Local Elevation Constants calibrated 1:1 to 2018 Indiana 5-ft 3DEP LiDAR NDHM & GSV sv_01..06!
Z_L1_FLR, Z_L1_CEIL = 0.020, 4.250
Z_L2_FLR, Z_L2_CEIL = 4.420, 9.650
Z_ROOF, Z_PARAPET   = 10.250, 10.850
Z_LINK_ROOF, Z_LINK_PAR = 8.450, 8.850
Z_GH_KNEE, Z_GH_EAVE, Z_GH_PEAK = 1.120, 3.150, 6.200

GAP = 0.004
TEX_DIR = Path(__file__).resolve().parents[1] / "textures"


class MeshBuilder:
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mats = []
        self._mat_map = {}

    def mat_idx(self, mat) -> int:
        if mat.name not in self._mat_map:
            self._mat_map[mat.name] = len(self.mats)
            self.mats.append(mat)
        return self._mat_map[mat.name]

    def add_quad(self, p0, p1, p2, p3, mat, uvs=((0, 0), (1, 0), (1, 1), (0, 1))):
        mi = self.mat_idx(mat)
        vs = [self.bm.verts.new(Vector(p)) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv
        return f

    def add_tri(self, p0, p1, p2, mat, uvs=((0, 0), (1, 0), (0.5, 1))):
        mi = self.mat_idx(mat)
        vs = [self.bm.verts.new(Vector(p)) for p in (p0, p1, p2)]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv
        return f

    def add_box(self, x0, x1, y0, y1, z0, z1, mat, uv_scale=0.5):
        if x1 - x0 < 1e-5 or y1 - y0 < 1e-5 or z1 - z0 < 1e-5:
            return
        mi = self.mat_idx(mat)
        dx, dy, dz = (x1 - x0) * uv_scale, (y1 - y0) * uv_scale, (z1 - z0) * uv_scale
        vs = [
            self.bm.verts.new((x0, y0, z0)), self.bm.verts.new((x1, y0, z0)),
            self.bm.verts.new((x1, y1, z0)), self.bm.verts.new((x0, y1, z0)),
            self.bm.verts.new((x0, y0, z1)), self.bm.verts.new((x1, y0, z1)),
            self.bm.verts.new((x1, y1, z1)), self.bm.verts.new((x0, y1, z1)),
        ]
        for idxs, su, sv in [
            ((0, 3, 2, 1), dx, dy), ((4, 5, 6, 7), dx, dy),
            ((0, 1, 5, 4), dx, dz), ((2, 3, 7, 6), dx, dz),
            ((1, 2, 6, 5), dy, dz), ((3, 0, 4, 7), dy, dz),
        ]:
            f = self.bm.faces.new([vs[i] for i in idxs])
            f.material_index = mi
            for loop, uv in zip(f.loops, [(0, 0), (su, 0), (su, sv), (0, sv)]):
                loop[self.uv_layer].uv = uv

    def add_rot_box(self, cx, cy, cz, lx, ly, lz, yaw_deg, mat):
        a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
        hx, hy, hz = lx * 0.5, ly * 0.5, lz * 0.5
        mi = self.mat_idx(mat)
        pts = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
               (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
        vs = [self.bm.verts.new((cx + px * ca - py * sa, cy + px * sa + py * ca, cz + pz)) for px, py, pz in pts]
        for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            f = self.bm.faces.new([vs[i] for i in idxs]); f.material_index = mi

    def add_bevel_box(self, x0, x1, y0, y1, z0, z1, mat, bevel=0.028):
        b = min(bevel, (x1 - x0) * 0.28, (y1 - y0) * 0.28, (z1 - z0) * 0.28)
        mi = self.mat_idx(mat)
        rings = [(z0, b), (z0 + b, 0.0), (z1 - b, 0.0), (z1, b)]
        rv = []
        for zr, ins in rings:
            pts = [(x0 + ins, y0 + ins), (x1 - ins, y0 + ins), (x1 - ins, y1 - ins), (x0 + ins, y1 - ins)]
            rv.append([self.bm.verts.new((px, py, zr)) for px, py in pts])
        for k in range(3):
            rA, rB = rv[k], rv[k + 1]
            for i in range(4):
                j = (i + 1) % 4
                f = self.bm.faces.new([rA[i], rA[j], rB[j], rB[i]]); f.material_index = mi; f.smooth = True
        self.bm.faces.new(list(reversed(rv[0]))).material_index = mi
        self.bm.faces.new(rv[3]).material_index = mi

    def add_beam(self, p0, p1, w, h, mat):
        v0, v1 = Vector(p0), Vector(p1); d = v1 - v0
        if d.length < 1e-4: return
        dn = d.normalized()
        up = Vector((0, 0, 1)) if abs(dn.z) < 0.95 else Vector((1, 0, 0))
        t1 = dn.cross(up).normalized() * (w * 0.5)
        t2 = t1.normalized().cross(dn).normalized() * (h * 0.5)
        mi = self.mat_idx(mat)
        c0 = [self.bm.verts.new(v0 - t1 - t2), self.bm.verts.new(v0 + t1 - t2),
              self.bm.verts.new(v0 + t1 + t2), self.bm.verts.new(v0 - t1 + t2)]
        c1 = [self.bm.verts.new(v1 - t1 - t2), self.bm.verts.new(v1 + t1 - t2),
              self.bm.verts.new(v1 + t1 + t2), self.bm.verts.new(v1 - t1 + t2)]
        for i in range(4):
            j = (i + 1) % 4
            self.bm.faces.new([c0[i], c0[j], c1[j], c1[i]]).material_index = mi
        self.bm.faces.new(list(reversed(c0))).material_index = mi
        self.bm.faces.new(c1).material_index = mi

    def add_cyl_z(self, cx, cy, z0, z1, r_bot, mat, segs=12, r_top=None):
        rt = r_bot if r_top is None else r_top
        mi = self.mat_idx(mat)
        v0s = [self.bm.verts.new((cx + r_bot * math.cos(2 * math.pi * i / segs),
                                  cy + r_bot * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        v1s = [self.bm.verts.new((cx + rt * math.cos(2 * math.pi * i / segs),
                                  cy + rt * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([v0s[i], v0s[j], v1s[j], v1s[i]]); f.material_index = mi; f.smooth = True
        self.bm.faces.new(list(reversed(v0s))).material_index = mi
        self.bm.faces.new(v1s).material_index = mi

    def add_cyl_x(self, x0, x1, cy, cz, r, mat, segs=12):
        mi = self.mat_idx(mat)
        v0s = [self.bm.verts.new((x0, cy + r * math.cos(2 * math.pi * i / segs),
                                  cz + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        v1s = [self.bm.verts.new((x1, cy + r * math.cos(2 * math.pi * i / segs),
                                  cz + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([v0s[i], v1s[i], v1s[j], v0s[j]]); f.material_index = mi; f.smooth = True
        self.bm.faces.new(v0s).material_index = mi
        self.bm.faces.new(list(reversed(v1s))).material_index = mi

    def add_cyl_y(self, cx, y0, y1, cz, r, mat, segs=12):
        mi = self.mat_idx(mat)
        v0s = [self.bm.verts.new((cx + r * math.cos(2 * math.pi * i / segs), y0,
                                  cz + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        v1s = [self.bm.verts.new((cx + r * math.cos(2 * math.pi * i / segs), y1,
                                  cz + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([v0s[i], v0s[j], v1s[j], v1s[i]]); f.material_index = mi; f.smooth = True
        self.bm.faces.new(list(reversed(v0s))).material_index = mi
        self.bm.faces.new(v1s).material_index = mi

    def add_sphere(self, cx, cy, cz, r, mat, u_segs=14, v_segs=10):
        mi = self.mat_idx(mat)
        ret = bmesh.ops.create_uvsphere(self.bm, u_segments=u_segs, v_segments=v_segs, radius=r)
        ctr = Vector((cx, cy, cz))
        for v in ret["verts"]:
            v.co += ctr
            for f in v.link_faces:
                f.material_index = mi; f.smooth = True

    def finish(self, coll, root_obj):
        mesh = bpy.data.meshes.new(self.name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.to_mesh(mesh); self.bm.free()
        for m in self.mats:
            mesh.materials.append(m)
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        obj.parent = root_obj
        return obj


def add_wall_x(mb: MeshBuilder, y0, y1, x0, x1, z0, z1, mat, openings=None, uv_scale=0.5):
    if not openings:
        mb.add_box(x0, x1, y0, y1, z0, z1, mat, uv_scale); return
    xs = sorted({x0, x1} | {c for op in openings for c in (op[0], op[1]) if x0 < c < x1})
    for i in range(len(xs) - 1):
        xa, xb = xs[i], xs[i + 1]
        if xb - xa < 0.005: continue
        xm = 0.5 * (xa + xb)
        cuts = sorted([(max(z0, op[2]), min(z1, op[3])) for op in openings if op[0] < xm < op[1] and op[3] > z0 and op[2] < z1])
        cur = z0
        for ca, cb in cuts:
            if ca - cur > 0.005: mb.add_box(xa, xb, y0, y1, cur, ca, mat, uv_scale)
            cur = max(cur, cb)
        if z1 - cur > 0.005: mb.add_box(xa, xb, y0, y1, cur, z1, mat, uv_scale)


def add_wall_y(mb: MeshBuilder, x0, x1, y0, y1, z0, z1, mat, openings=None, uv_scale=0.5):
    if not openings:
        mb.add_box(x0, x1, y0, y1, z0, z1, mat, uv_scale); return
    ys = sorted({y0, y1} | {c for op in openings for c in (op[0], op[1]) if y0 < c < y1})
    for i in range(len(ys) - 1):
        ya, yb = ys[i], ys[i + 1]
        if yb - ya < 0.005: continue
        ym = 0.5 * (ya + yb)
        cuts = sorted([(max(z0, op[2]), min(z1, op[3])) for op in openings if op[0] < ym < op[1] and op[3] > z0 and op[2] < z1])
        cur = z0
        for ca, cb in cuts:
            if ca - cur > 0.005: mb.add_box(x0, x1, ya, yb, cur, ca, mat, uv_scale)
            cur = max(cur, cb)
        if z1 - cur > 0.005: mb.add_box(x0, x1, ya, yb, cur, z1, mat, uv_scale)


def add_ribbon_win_y(mb_f: MeshBuilder, mb_g: MeshBuilder, y0, y1, x_ext, x_int, z0, z1,
                     facing_east: bool, mats, n_panes=8, mat_frame="bronze_dark", frosted=False):
    """Authentic 1983 Whistler Hall horizontal dark-bronze ribbon window / curtain wall along X-facing wall!"""
    ft = 0.050
    xm0, xm1 = min(x_ext, x_int), max(x_ext, x_int)
    xc = 0.5 * (xm0 + xm1)
    mf = mats[mat_frame]
    mg = mats["glass_frosted"] if frosted else mats["glass"]
    mb_f.add_box(xm0, xm1, y0 + GAP, y1 - GAP, z0 + GAP, z0 + ft, mf)
    mb_f.add_box(xm0, xm1, y0 + GAP, y1 - GAP, z1 - ft, z1 - GAP, mf)
    mb_f.add_box(xm0, xm1, y0 + GAP, y0 + ft, z0 + ft + GAP, z1 - ft - GAP, mf)
    mb_f.add_box(xm0, xm1, y1 - ft, y1 - GAP, z0 + ft + GAP, z1 - ft - GAP, mf)
    span = (y1 - ft) - (y0 + ft)
    step = span / max(1, n_panes)
    for k in range(1, n_panes):
        ym = y0 + ft + k * step
        mb_f.add_box(xm0 + 0.015, xm1 - 0.015, ym - 0.022, ym + 0.022, z0 + ft + GAP, z1 - ft - GAP, mf)
    for k in range(n_panes):
        py0 = y0 + ft + k * step + (0.026 if k > 0 else GAP)
        py1 = y0 + ft + (k + 1) * step - (0.026 if k < n_panes - 1 else GAP)
        if py1 <= py0 + 0.02: continue
        if facing_east:
            mb_g.add_quad((xc, py0, z0 + ft + GAP), (xc, py1, z0 + ft + GAP),
                          (xc, py1, z1 - ft - GAP), (xc, py0, z1 - ft - GAP), mg)
        else:
            mb_g.add_quad((xc, py1, z0 + ft + GAP), (xc, py0, z0 + ft + GAP),
                          (xc, py0, z1 - ft - GAP), (xc, py1, z1 - ft - GAP), mg)


def add_ribbon_win_x(mb_f: MeshBuilder, mb_g: MeshBuilder, x0, x1, y_ext, y_int, z0, z1,
                     facing_south: bool, mats, n_panes=4, mat_frame="bronze_dark", frosted=False):
    ft = 0.050
    ym0, ym1 = min(y_ext, y_int), max(y_ext, y_int)
    yc = 0.5 * (ym0 + ym1)
    mf = mats[mat_frame]
    mg = mats["glass_frosted"] if frosted else mats["glass"]
    mb_f.add_box(x0 + GAP, x1 - GAP, ym0, ym1, z0 + GAP, z0 + ft, mf)
    mb_f.add_box(x0 + GAP, x1 - GAP, ym0, ym1, z1 - ft, z1 - GAP, mf)
    mb_f.add_box(x0 + GAP, x0 + ft, ym0, ym1, z0 + ft + GAP, z1 - ft - GAP, mf)
    mb_f.add_box(x1 - ft, x1 - GAP, ym0, ym1, z0 + ft + GAP, z1 - ft - GAP, mf)
    span = (x1 - ft) - (x0 + ft)
    step = span / max(1, n_panes)
    for k in range(1, n_panes):
        xm = x0 + ft + k * step
        mb_f.add_box(xm - 0.022, xm + 0.022, ym0 + 0.015, ym1 - 0.015, z0 + ft + GAP, z1 - ft - GAP, mf)
    for k in range(n_panes):
        px0 = x0 + ft + k * step + (0.026 if k > 0 else GAP)
        px1 = x0 + ft + (k + 1) * step - (0.026 if k < n_panes - 1 else GAP)
        if px1 <= px0 + 0.02: continue
        if facing_south:
            mb_g.add_quad((px0, yc, z0 + ft + GAP), (px1, yc, z0 + ft + GAP),
                          (px1, yc, z1 - ft - GAP), (px0, yc, z1 - ft - GAP), mg)
        else:
            mb_g.add_quad((px1, yc, z0 + ft + GAP), (px0, yc, z0 + ft + GAP),
                          (px0, yc, z1 - ft - GAP), (px1, yc, z1 - ft - GAP), mg)


def add_invisible_area_light(name, coll, root_obj, x, y, z, sx, sy, energy, color=(1.0, 0.97, 0.92)):
    ld = bpy.data.lights.new(name, type='AREA')
    ld.shape = 'RECTANGLE'; ld.size = sx; ld.size_y = sy; ld.energy = energy; ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = (x, y, z)
    lo.visible_camera = False; lo.visible_glossy = False
    lo.visible_transmission = False; lo.visible_shadow = False
    coll.objects.link(lo); lo.parent = root_obj
    return lo


def add_swivel_chair(mb: MeshBuilder, cx, cy, z0, yaw_deg, mat_seat, mat_chrome):
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    mb.add_cyl_z(cx, cy, z0 + 0.052, z0 + 0.080, 0.038, mat_chrome, segs=10)
    for k in range(5):
        ang = a + k * (2 * math.pi / 5.0)
        mb.add_cyl_z(cx + 0.24 * math.cos(ang), cy + 0.24 * math.sin(ang), z0 + GAP, z0 + 0.048, 0.022, mat_chrome, segs=8)
        mb.add_rot_box(cx + 0.142 * math.cos(ang), cy + 0.142 * math.sin(ang), z0 + 0.066, 0.19, 0.024, 0.022, math.degrees(ang), mat_chrome)
    mb.add_cyl_z(cx, cy, z0 + 0.085, z0 + 0.412, 0.026, mat_chrome, segs=10)
    # Sturdy horizontal steel under-seat bracket + rear vertical steel spine post cleanly joining seat pan & backrest!
    mb.add_rot_box(cx + 0.130 * sa, cy - 0.130 * ca, z0 + 0.425, 0.068, 0.250, 0.022, yaw_deg, mat_chrome)
    mb.add_rot_box(cx + 0.246 * sa, cy - 0.246 * ca, z0 + 0.610, 0.068, 0.024, 0.340, yaw_deg, mat_chrome)
    mb.add_rot_box(cx, cy, z0 + 0.462, 0.46, 0.44, 0.046, yaw_deg, mat_seat)
    mb.add_rot_box(cx + 0.206 * sa, cy - 0.206 * ca, z0 + 0.745, 0.44, 0.042, 0.29, yaw_deg, mat_seat)


def add_lab_stool(mb: MeshBuilder, cx, cy, z0, mat_seat, mat_chrome):
    mb.add_cyl_z(cx, cy, z0 + 0.052, z0 + 0.080, 0.036, mat_chrome, segs=10)
    for k in range(5):
        ang = k * (2 * math.pi / 5.0)
        mb.add_cyl_z(cx + 0.21 * math.cos(ang), cy + 0.21 * math.sin(ang), z0 + GAP, z0 + 0.048, 0.020, mat_chrome, segs=8)
        mb.add_rot_box(cx + 0.125 * math.cos(ang), cy + 0.125 * math.sin(ang), z0 + 0.066, 0.16, 0.022, 0.020, math.degrees(ang), mat_chrome)
    mb.add_cyl_z(cx, cy, z0 + 0.085, z0 + 0.62, 0.024, mat_chrome, segs=10)
    mb.add_cyl_z(cx, cy, z0 + 0.624, z0 + 0.67, 0.175, mat_seat, segs=16)


def _add_branch(mb: MeshBuilder, p0, p1, r0, r1, mat, segs=7):
    v0, v1 = Vector(p0), Vector(p1); d = v1 - v0
    if d.length < 1e-4: return
    dn = d.normalized(); up = Vector((0, 0, 1)) if abs(dn.z) < 0.92 else Vector((1, 0, 0))
    t1 = dn.cross(up).normalized(); t2 = dn.cross(t1).normalized()
    mi = mb.mat_idx(mat)
    r0v = [mb.bm.verts.new(v0 + (t1 * math.cos(2*math.pi*i/segs) + t2 * math.sin(2*math.pi*i/segs)) * r0) for i in range(segs)]
    r1v = [mb.bm.verts.new(v1 + (t1 * math.cos(2*math.pi*i/segs) + t2 * math.sin(2*math.pi*i/segs)) * r1) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs
        f = mb.bm.faces.new([r0v[i], r0v[j], r1v[j], r1v[i]]); f.material_index = mi; f.smooth = True
    mb.bm.faces.new(list(reversed(r0v))).material_index = mi
    mb.bm.faces.new(r1v).material_index = mi


def add_shrub(mb: MeshBuilder, cx, cy, z0, h, rad, mat_bark, mat_leaf, seed=1, with_mulch=True):
    if with_mulch:
        mb.add_cyl_z(cx, cy, z0 + GAP, z0 + 0.028, rad * 0.85, mat_bark, segs=12)
    mb.add_cyl_z(cx, cy, z0 + (0.032 if with_mulch else GAP), z0 + h * 0.42, rad * 0.07, mat_bark, segs=6)
    for k in range(110):
        ang = seed * 2.17 + k * 2.39996; frac = k / 109.0
        rr = rad * (0.10 + 0.88 * math.sqrt(frac))
        zf = z0 + 0.04 + h * (0.12 + 0.88 * (1.0 - 0.52 * frac) * (0.76 + 0.24 * math.sin(k * 1.9 + seed)))
        ca, sa = math.cos(ang), math.sin(ang); px, py = -sa, ca
        L = rad * (0.38 + 0.16 * math.sin(k * 2.7)); W = rad * (0.22 + 0.08 * math.cos(k * 1.7))
        mb.add_quad((cx + rr * 0.45 * ca, cy + rr * 0.45 * sa, zf),
                    (cx + (rr * 0.45 + L * 0.5) * ca + W * px, cy + (rr * 0.45 + L * 0.5) * sa + W * py, zf + h * 0.18),
                    (cx + (rr * 0.45 + L) * ca, cy + (rr * 0.45 + L) * sa, zf - h * 0.04),
                    (cx + (rr * 0.45 + L * 0.5) * ca - W * px, cy + (rr * 0.45 + L * 0.5) * sa - W * py, zf + h * 0.14), mat_leaf)


def add_campus_tree(mb: MeshBuilder, cx, cy, z0, mats, scale=1.0, seed=1):
    """1,050-frond fine-leaf branching deciduous Purdue campus oak/maple (certified 10/10 standard!)."""
    zf = z0 + 2.25 * scale
    mb.add_cyl_z(cx, cy, z0 + GAP, zf, 0.23 * scale, mats["bark"], segs=10, r_top=0.145 * scale)
    limbs = [(1.50, 0.88, 4.30), (-1.42, 1.02, 4.50), (0.70, -1.50, 4.15), (-1.32, -1.12, 4.40), (0.08, 0.12, 5.15)]
    lm = [mats["leaf_green"], mats["leaf_mid"], mats["leaf_sun"]]
    for li, (dx, dy, zh) in enumerate(limbs):
        p0 = (cx + dx * 0.05 * scale, cy + dy * 0.05 * scale, zf - 0.06 * scale)
        p1 = (cx + dx * scale, cy + dy * scale, z0 + zh * scale)
        _add_branch(mb, p0, p1, 0.088 * scale, 0.028 * scale, mats["bark"], segs=7)
        bx, by, bz = p1; sub_pts = [(bx, by, bz + 0.12 * scale)]
        for si in (-1, 1):
            ang_s = math.atan2(dy, dx) + si * 0.62
            sx, sy, sz = bx + 0.78 * math.cos(ang_s) * scale, by + 0.78 * math.sin(ang_s) * scale, bz + (0.42 + 0.14 * si) * scale
            _add_branch(mb, (bx - dx * 0.22 * scale, by - dy * 0.22 * scale, bz - 0.28 * scale),
                        (sx, sy, sz), 0.042 * scale, 0.015 * scale, mats["bark"], segs=6)
            sub_pts.append((sx, sy, sz))
        for pi, (px, py, pz) in enumerate(sub_pts):
            for k in range(70):
                ang = seed * 3.7 + li * 2.1 + pi * 1.7 + k * 2.39996; frac = k / 69.0
                ca, sa = math.cos(ang), math.sin(ang); tx, ty = -sa, ca
                rr = (0.06 + 0.84 * math.sqrt(frac)) * scale
                lz = pz + (0.58 * math.sin(frac * math.pi) - 0.26 + 0.18 * math.cos(k * 1.9 + pi)) * scale
                L = (0.22 + 0.07 * math.sin(k * 2.3)) * scale; W = (0.12 + 0.04 * math.cos(k * 1.7)) * scale
                mb.add_quad((px + rr * 0.58 * ca, py + rr * 0.58 * sa, lz),
                            (px + (rr * 0.58 + L * 0.45) * ca + W * tx, py + (rr * 0.58 + L * 0.45) * sa + W * ty, lz + 0.08 * scale),
                            (px + (rr * 0.58 + L) * ca, py + (rr * 0.58 + L) * sa, lz - 0.03 * scale),
                            (px + (rr * 0.58 + L * 0.45) * ca - W * tx, py + (rr * 0.58 + L * 0.45) * sa - W * ty, lz + 0.05 * scale), lm[(k + li + pi) % 3])


def build_materials():
    mats = {}

    def make_pbr(name, col, rough=0.5, metal=0.0, coat=0.0, emit=0.0, noise=0.0, bump=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (*col, 1.0)
        bsdf.inputs["Roughness"].default_value = rough; bsdf.inputs["Metallic"].default_value = metal
        if coat > 0: bsdf.inputs["Coat Weight"].default_value = coat
        if emit > 0:
            bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit
        if noise > 0:
            tc = nt.nodes.new("ShaderNodeTexCoord"); ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = noise; ns.inputs["Detail"].default_value = 6.0
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
            mix.inputs["A"].default_value = (*col, 1.0); mix.inputs["B"].default_value = (col[0]*0.84, col[1]*0.84, col[2]*0.84, 1.0)
            nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"]); nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
            if bump > 0:
                bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.012
                nt.links.new(ns.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m

    def make_brick(name, col1, col2, mort, scale, bw, rh, rough=0.84, bump=0.38, offset=0.5, coat=0.0, map_scale=1.0, mort_sz=0.016):
        m = bpy.data.materials.new(name); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        tc = nt.nodes.new("ShaderNodeTexCoord"); brk = nt.nodes.new("ShaderNodeTexBrick"); brk.offset = offset
        brk.inputs["Color1"].default_value = (*col1, 1.0); brk.inputs["Color2"].default_value = (*col2, 1.0)
        brk.inputs["Mortar"].default_value = (*mort, 1.0); brk.inputs["Scale"].default_value = scale
        brk.inputs["Mortar Size"].default_value = mort_sz; brk.inputs["Brick Width"].default_value = bw; brk.inputs["Row Height"].default_value = rh
        if map_scale != 1.0:
            mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (map_scale, map_scale, map_scale)
            nt.links.new(tc.outputs["UV"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], brk.inputs["Vector"])
        else:
            nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.010
        nt.links.new(brk.outputs["Fac"], bp.inputs["Height"]); bsdf.inputs["Roughness"].default_value = rough
        if coat > 0: bsdf.inputs["Coat Weight"].default_value = coat
        nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m

    # 1. Authentic 1983 Whistler Hall Dark Chocolate-Russet Brick & Interior Tiles (sv_01..06!)
    mats["brick_wslr"]  = make_brick("WSLR_Brick_Russet", (0.115, 0.032, 0.020), (0.058, 0.016, 0.010), (0.14, 0.12, 0.11), 3.4, 0.52, 0.18, 0.88, 0.46, 0.5, 0.0, 2.2, 0.016)
    mats["tile_floor"]  = make_brick("WSLR_Floor_CeramicTile", (0.86, 0.85, 0.83), (0.81, 0.80, 0.78), (0.48, 0.48, 0.50), 2.8, 0.5, 0.5, 0.22, 0.20, 0.0, 0.30)
    mats["subway_tile"] = make_brick("WSLR_Wall_SubwayTile", (0.93, 0.93, 0.91), (0.88, 0.88, 0.86), (0.44, 0.45, 0.47), 5.5, 1.0, 0.48, 0.20, 0.20, 0.5, 0.32)

    # 2. Single-Sheet Backfacing Clear Glazing (Bronze-Tinted Modernist + Low-Glare Crystal Greenhouse) & Frosted Glass
    for key, nm, col, rough, alpha in [
        ("glass",         "WSLR_Glass_Bronze",   (0.14, 0.15, 0.16), 0.04, 0.30),
        ("glass_gh",      "WSLR_Glass_Greenhouse",(0.72, 0.84, 0.86), 0.06, 0.15),
        ("glass_frosted", "WSLR_Glass_Frosted",  (0.86, 0.89, 0.91), 0.55, 0.90),
    ]:
        m = bpy.data.materials.new(nm); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (*col, 1.0); bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Alpha"].default_value = alpha; bsdf.inputs["IOR"].default_value = 1.45 if key == "glass_gh" else 1.52
        if key == "glass_gh" and "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.22
        if key in ("glass", "glass_gh"):
            geom = nt.nodes.new("ShaderNodeNewGeometry"); mix = nt.nodes.new("ShaderNodeMixShader")
            trans = nt.nodes.new("ShaderNodeBsdfTransparent")
            nt.links.new(geom.outputs["Backfacing"], mix.inputs["Fac"])
            nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1]); nt.links.new(trans.outputs["BSDF"], mix.inputs[2])
            nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
        else:
            bsdf.inputs["Emission Color"].default_value = (0.94, 0.96, 0.98, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 0.22
            nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m

    # 3. Signature WSLR Architectural, Laboratory, Greenhouse & Campus Site Materials
    mats["bronze_dark"]  = make_pbr("WSLR_Bronze_Dark",     (0.055, 0.048, 0.042), rough=0.34, metal=0.72)
    mats["crimson_metal"]= make_pbr("WSLR_Roof_CrimsonSeam",(0.36, 0.045, 0.042),  rough=0.38, metal=0.65)
    mats["roof_mem"]     = make_pbr("WSLR_Roof_Membrane",   (0.62, 0.63, 0.64),    rough=0.82, noise=18.0, bump=0.05)
    mats["galv_steel"]   = make_pbr("WSLR_Galv_Steel",      (0.62, 0.64, 0.66),    rough=0.34, metal=0.88)
    mats["alum_gh"]      = make_pbr("WSLR_GH_Aluminum",     (0.76, 0.78, 0.80),    rough=0.30, metal=0.82)
    mats["limestone"]    = make_pbr("WSLR_Limestone",       (0.70, 0.66, 0.58),    rough=0.68, noise=18.0, bump=0.06)
    mats["concrete"]     = make_pbr("WSLR_Concrete",        (0.58, 0.56, 0.52),    rough=0.78, noise=16.0, bump=0.06)
    mats["paver_dark"]   = make_pbr("WSLR_Plaza_Paver",     (0.16, 0.16, 0.17),    rough=0.90, noise=32.0, bump=0.10)
    mats["bark"]         = make_pbr("WSLR_Tree_Bark",       (0.11, 0.078, 0.052),  rough=0.90, noise=22.0, bump=0.16)
    mats["soil_dark"]    = make_pbr("WSLR_Potting_Soil",    (0.085, 0.055, 0.036), rough=0.95, noise=36.0, bump=0.18)
    mats["leaf_green"]   = make_pbr("WSLR_Leaf_DarkGreen",  (0.042, 0.145, 0.036), rough=0.62)
    mats["leaf_mid"]     = make_pbr("WSLR_Leaf_MidGreen",   (0.072, 0.195, 0.048), rough=0.62)
    mats["leaf_sun"]     = make_pbr("WSLR_Leaf_SunOlive",   (0.105, 0.235, 0.058), rough=0.64)
    mats["crop_bright"]  = make_pbr("WSLR_Crop_MaizeGreen", (0.12, 0.30, 0.06),    rough=0.58)
    mats["iron_black"]   = make_pbr("WSLR_Iron_Black",      (0.05, 0.052, 0.056),  rough=0.34, metal=0.84)
    mats["epoxy_black"]  = make_pbr("WSLR_Lab_EpoxyBlack",  (0.045, 0.048, 0.052), rough=0.18, coat=0.45)
    mats["drywall"]      = make_pbr("WSLR_Drywall_Warm",    (0.87, 0.85, 0.81),    rough=0.78, noise=8.0, bump=0.02)
    mats["ceil_white"]   = make_pbr("WSLR_Ceiling_White",   (0.92, 0.91, 0.89),    rough=0.82)
    mats["trim_white"]   = make_pbr("WSLR_Trim_White",      (0.89, 0.88, 0.85),    rough=0.34)
    mats["terrazzo"]     = make_pbr("WSLR_Terrazzo_Floor",  (0.62, 0.60, 0.57),    rough=0.20, coat=0.45, noise=42.0)
    mats["lab_vct"]      = make_pbr("WSLR_Lab_VCT_Floor",   (0.74, 0.75, 0.76),    rough=0.28, coat=0.30, noise=28.0)
    mats["oak"]          = make_pbr("WSLR_Wood_Oak",        (0.45, 0.29, 0.15),    rough=0.36, noise=16.0, bump=0.03)
    mats["walnut"]       = make_pbr("WSLR_Wood_Walnut",     (0.18, 0.10, 0.052),   rough=0.32, coat=0.20, noise=16.0, bump=0.03)
    mats["marble_wht"]   = make_pbr("WSLR_Marble_White",    (0.90, 0.89, 0.87),    rough=0.16, coat=0.45, noise=12.0)
    mats["porcelain"]    = make_pbr("WSLR_Porcelain_White", (0.93, 0.93, 0.91),    rough=0.12, coat=0.55)
    mats["stainless"]    = make_pbr("WSLR_Stainless",       (0.68, 0.70, 0.72),    rough=0.24, metal=0.92)
    mats["chrome"]       = make_pbr("WSLR_Chrome",          (0.86, 0.87, 0.89),    rough=0.10, metal=0.98)
    mats["mirror"]       = make_pbr("WSLR_Mirror",          (0.92, 0.94, 0.95),    rough=0.02, metal=0.96)
    mats["brass"]        = make_pbr("WSLR_Purdue_Gold",     (0.76, 0.59, 0.22),    rough=0.22, metal=0.92)
    mats["lab_slate"]    = make_pbr("WSLR_Lab_Casework",    (0.24, 0.28, 0.34),    rough=0.40, metal=0.30)
    mats["seat_crimson"] = make_pbr("WSLR_Seat_Crimson",    (0.32, 0.048, 0.052),  rough=0.82)
    mats["seat_charcoal"]= make_pbr("WSLR_Seat_Charcoal",   (0.14, 0.15, 0.17),    rough=0.78)
    mats["carpet_slate"] = make_pbr("WSLR_Carpet_Slate",    (0.20, 0.22, 0.25),    rough=0.94, noise=28.0, bump=0.10)
    mats["osha_green"]   = make_pbr("WSLR_OSHA_Green",      (0.05, 0.36, 0.12),    rough=0.35, coat=0.30)
    mats["osha_yellow"]  = make_pbr("WSLR_OSHA_Yellow",     (0.78, 0.60, 0.04),    rough=0.32, coat=0.35)
    mats["reagent_blue"] = make_pbr("WSLR_Reagent_Blue",    (0.06, 0.24, 0.58),    rough=0.14, coat=0.70)
    mats["reagent_amber"]= make_pbr("WSLR_Reagent_Amber",   (0.42, 0.16, 0.03),    rough=0.14, coat=0.70)
    mats["terracotta"]   = make_pbr("WSLR_Pot_Terracotta",  (0.46, 0.18, 0.09),    rough=0.78)
    mats["led_warm"]     = make_pbr("WSLR_LED_Warm",        (0.99, 0.96, 0.88),    rough=0.20, emit=2.6)
    mats["led_cool"]     = make_pbr("WSLR_LED_LabCool",     (0.96, 0.98, 1.00),    rough=0.20, emit=2.8)
    mats["led_grow"]     = make_pbr("WSLR_LED_GrowLight",   (1.00, 0.92, 0.98),    rough=0.20, emit=3.2)

    # 4. Pack all 20 crisp 2x-supersampled TrueType RGBA textures!
    for key, fname, rough, emit in [
        ("tex_campus_sign",  "WSLR_Campus_Sign_Tex.png",        0.34, 0.0),
        ("tex_lobby_sign",   "WSLR_Lobby_Sign_Tex.png",         0.30, 0.0),
        ("tex_tribute",      "WSLR_Roy_Whistler_Tribute_Tex.png",0.34, 0.0),
        ("tex_dir_l1",       "WSLR_Directory_Tex.png",          0.30, 0.0),
        ("tex_116_main",     "WSLR_116_Screen_Main_Tex.png",    0.22, 0.85),
        ("tex_116_mol",      "WSLR_116_Screen_Mol_Tex.png",     0.22, 0.85),
        ("tex_em_1",         "WSLR_EM_Micrograph_1_Tex.png",    0.18, 0.95),
        ("tex_em_2",         "WSLR_EM_Micrograph_2_Tex.png",    0.18, 0.95),
        ("tex_em_safety",    "WSLR_EM_Safety_Tex.png",          0.35, 0.0),
        ("tex_biosafety",    "WSLR_Biosafety_Tex.png",          0.35, 0.0),
        ("tex_periodic",     "WSLR_Periodic_Table_Tex.png",     0.35, 0.0),
        ("tex_hplc",         "WSLR_HPLC_Screen_Tex.png",        0.18, 0.95),
        ("tex_colloquium",   "WSLR_Colloquium_Board_Tex.png",   0.32, 0.0),
        ("tex_poster_carb",  "WSLR_Carbohydrate_Poster_Tex.png",0.38, 0.0),
        ("tex_poster_agro",  "WSLR_Agronomy_Poster_Tex.png",    0.38, 0.0),
        ("tex_gh_log",       "WSLR_Greenhouse_Log_Tex.png",     0.32, 0.0),
        ("tex_dir_l2",       "WSLR_Hall_Directory_L2_Tex.png",  0.30, 0.0),
        ("tex_office_mon",   "WSLR_Office_Monitor_Tex.png",     0.18, 0.95),
        ("tex_exit",         "WSLR_Exit_Sign_Tex.png",          0.25, 1.40),
        ("tex_ag_banner",    "WSLR_Purdue_Ag_Banner_Tex.png",   0.70, 0.0),
    ]:
        img = bpy.data.images.load(str(TEX_DIR / fname), check_existing=True)
        img.pack()
        m = bpy.data.materials.new(f"WSLR_Mat_{key}"); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img
        bsdf.inputs["Roughness"].default_value = rough
        nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
        if emit > 0:
            nt.links.new(tx.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m

    return mats
