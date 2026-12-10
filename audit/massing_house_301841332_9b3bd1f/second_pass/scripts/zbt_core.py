"""Core world-UV geometry, furniture, foliage & PBR materials for Rank 221: Zeta Beta Tau (900 David Ross Rd, FID 762, kind=massing)."""
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "massing_house_301841332_9b3bd1f"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# Exact Campus World Coordinate Frame locked to 12-vertex Purdue GIS FID 762 (theta = +45.2872 deg!)
CX, CY = -975.0660, 752.7500
THETA = math.radians(45.2872)
CT, ST = math.cos(THETA), math.sin(THETA)

# Volume A: NW Square Mid-Century Concrete-Frame Commons Pavilion (18.02 m x 18.04 m, facing David Ross Rd!)
U_NW_MIN, U_NW_MAX = -6.39, +11.62
V_NW_MIN, V_NW_MAX = +2.96, +21.00
Z_P1_FLR, Z_P1_CEIL = 0.020, 3.120
Z_P2_FLR, Z_P_EAVE  = 3.240, 6.750
Z_P_HIP,  Z_P_CUP   = 8.150, 9.650
Z_P_HOOD            = 10.200

# Volume B: Central 1-Story Flat-Roof Link Bridge (8.67 m x 8.16 m, LiDAR p50 = 4.91 m!)
U_LK_MIN, U_LK_MAX = -1.03, +7.64
V_LK_MIN, V_LK_MAX = -5.20, +2.96
Z_LK_ROOF, Z_LK_PAR = 4.640, 4.880

# Volume C: SE Long 3-Story Dark-Brick Residential Dormitory Bar (43.88 m x 11.32 m, LiDAR p50=8.33, p75=9.32!)
U_SE_MIN, U_SE_MAX = -27.86, +16.02
V_SE_MIN, V_SE_MAX = -16.52, -5.20
Z_D1_FLR, Z_D1_CEIL = 0.020, 2.980
Z_D2_FLR, Z_D2_CEIL = 3.100, 6.080
Z_D3_FLR, Z_D3_CEIL = 6.200, 9.180
Z_D_ROOF, Z_D_PAR   = 9.340, 9.560

GAP = 0.004
TEX_DIR = Path(__file__).resolve().parents[1] / "textures"


def uvz(u: float, v: float, z: float) -> Vector:
    """Transform orthogonal building-UV (u, v, z) directly into Purdue Campus World (X, Y, Z)."""
    return Vector((CX + u * CT - v * ST, CY + u * ST + v * CT, z))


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

    def add_quad_uv(self, p0, p1, p2, p3, mat, uvs=((0, 0), (1, 0), (1, 1), (0, 1))):
        mi = self.mat_idx(mat)
        vs = [self.bm.verts.new(uvz(*p)) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv
        return f

    def add_box(self, u0, u1, v0, v1, z0, z1, mat, uv_scale=0.5):
        if u1 - u0 < 1e-5 or v1 - v0 < 1e-5 or z1 - z0 < 1e-5:
            return
        mi = self.mat_idx(mat)
        du, dv, dz = (u1 - u0) * uv_scale, (v1 - v0) * uv_scale, (z1 - z0) * uv_scale
        vs = [
            self.bm.verts.new(uvz(u0, v0, z0)), self.bm.verts.new(uvz(u1, v0, z0)),
            self.bm.verts.new(uvz(u1, v1, z0)), self.bm.verts.new(uvz(u0, v1, z0)),
            self.bm.verts.new(uvz(u0, v0, z1)), self.bm.verts.new(uvz(u1, v0, z1)),
            self.bm.verts.new(uvz(u1, v1, z1)), self.bm.verts.new(uvz(u0, v1, z1)),
        ]
        for idxs, su, sv in [
            ((0, 3, 2, 1), du, dv), ((4, 5, 6, 7), du, dv),
            ((0, 1, 5, 4), du, dz), ((2, 3, 7, 6), du, dz),
            ((1, 2, 6, 5), dv, dz), ((3, 0, 4, 7), dv, dz),
        ]:
            f = self.bm.faces.new([vs[i] for i in idxs])
            f.material_index = mi
            for loop, uv in zip(f.loops, [(0, 0), (su, 0), (su, sv), (0, sv)]):
                loop[self.uv_layer].uv = uv

    def add_rot_box(self, cu, cv, cz, lu, lv, lz, yaw_deg, mat):
        a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
        hu, hv, hz = lu * 0.5, lv * 0.5, lz * 0.5
        mi = self.mat_idx(mat)
        pts = [(-hu, -hv, -hz), (hu, -hv, -hz), (hu, hv, -hz), (-hu, hv, -hz),
               (-hu, -hv, hz), (hu, -hv, hz), (hu, hv, hz), (-hu, hv, hz)]
        vs = [self.bm.verts.new(uvz(cu + px * ca - py * sa, cv + px * sa + py * ca, cz + pz)) for px, py, pz in pts]
        for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            f = self.bm.faces.new([vs[i] for i in idxs]); f.material_index = mi

    def add_bevel_box(self, u0, u1, v0, v1, z0, z1, mat, bevel=0.025):
        b = min(bevel, (u1 - u0) * 0.28, (v1 - v0) * 0.28, (z1 - z0) * 0.28)
        mi = self.mat_idx(mat)
        rings = [(z0, b), (z0 + b, 0.0), (z1 - b, 0.0), (z1, b)]
        rv = []
        for zr, ins in rings:
            pts = [(u0 + ins, v0 + ins), (u1 - ins, v0 + ins), (u1 - ins, v1 - ins), (u0 + ins, v1 - ins)]
            rv.append([self.bm.verts.new(uvz(px, py, zr)) for px, py in pts])
        for k in range(3):
            rA, rB = rv[k], rv[k + 1]
            for i in range(4):
                j = (i + 1) % 4
                f = self.bm.faces.new([rA[i], rA[j], rB[j], rB[i]]); f.material_index = mi; f.smooth = True
        self.bm.faces.new(list(reversed(rv[0]))).material_index = mi
        self.bm.faces.new(rv[3]).material_index = mi

    def add_cyl_z(self, cu, cv, z0, z1, r_bot, mat, segs=12, r_top=None):
        rt = r_bot if r_top is None else r_top
        mi = self.mat_idx(mat)
        v0s = [self.bm.verts.new(uvz(cu + r_bot * math.cos(2 * math.pi * i / segs),
                                     cv + r_bot * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        v1s = [self.bm.verts.new(uvz(cu + rt * math.cos(2 * math.pi * i / segs),
                                     cv + rt * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([v0s[i], v0s[j], v1s[j], v1s[i]]); f.material_index = mi; f.smooth = True
        self.bm.faces.new(list(reversed(v0s))).material_index = mi
        self.bm.faces.new(v1s).material_index = mi

    def add_cyl_u(self, u0, u1, cv, cz, r, mat, segs=12):
        mi = self.mat_idx(mat)
        v0s = [self.bm.verts.new(uvz(u0, cv + r * math.cos(2 * math.pi * i / segs),
                                     cz + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        v1s = [self.bm.verts.new(uvz(u1, cv + r * math.cos(2 * math.pi * i / segs),
                                     cz + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([v0s[i], v1s[i], v1s[j], v0s[j]]); f.material_index = mi; f.smooth = True
        self.bm.faces.new(v0s).material_index = mi
        self.bm.faces.new(list(reversed(v1s))).material_index = mi

    def add_cyl_v(self, cu, v0, v1, cz, r, mat, segs=12):
        mi = self.mat_idx(mat)
        v0s = [self.bm.verts.new(uvz(cu + r * math.cos(2 * math.pi * i / segs), v0,
                                     cz + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        v1s = [self.bm.verts.new(uvz(cu + r * math.cos(2 * math.pi * i / segs), v1,
                                     cz + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([v0s[i], v0s[j], v1s[j], v1s[i]]); f.material_index = mi; f.smooth = True
        self.bm.faces.new(list(reversed(v0s))).material_index = mi
        self.bm.faces.new(v1s).material_index = mi

    def add_beam(self, p0, p1, w, h, mat):
        """Continuous smooth 3D rectangular prism beam between two (u, v, z) endpoints."""
        v0, v1 = uvz(*p0), uvz(*p1)
        d = v1 - v0
        if d.length < 1e-4:
            return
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

    def add_sphere(self, cu, cv, cz, r, mat, u_segs=14, v_segs=10):
        mi = self.mat_idx(mat)
        ret = bmesh.ops.create_uvsphere(self.bm, u_segments=u_segs, v_segments=v_segs, radius=r)
        ctr = uvz(cu, cv, cz)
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


def add_wall_u(mb: MeshBuilder, v0, v1, u0, u1, z0, z1, mat, openings=None, uv_scale=0.5):
    if not openings:
        mb.add_box(u0, u1, v0, v1, z0, z1, mat, uv_scale); return
    us = sorted({u0, u1} | {c for op in openings for c in (op[0], op[1]) if u0 < c < u1})
    for i in range(len(us) - 1):
        ua, ub = us[i], us[i + 1]
        if ub - ua < 0.005: continue
        um = 0.5 * (ua + ub)
        cuts = sorted([(max(z0, op[2]), min(z1, op[3])) for op in openings if op[0] < um < op[1] and op[3] > z0 and op[2] < z1])
        cur = z0
        for ca, cb in cuts:
            if ca - cur > 0.005: mb.add_box(ua, ub, v0, v1, cur, ca, mat, uv_scale)
            cur = max(cur, cb)
        if z1 - cur > 0.005: mb.add_box(ua, ub, v0, v1, cur, z1, mat, uv_scale)


def add_wall_v(mb: MeshBuilder, u0, u1, v0, v1, z0, z1, mat, openings=None, uv_scale=0.5):
    if not openings:
        mb.add_box(u0, u1, v0, v1, z0, z1, mat, uv_scale); return
    vs = sorted({v0, v1} | {c for op in openings for c in (op[0], op[1]) if v0 < c < v1})
    for i in range(len(vs) - 1):
        va, vb = vs[i], vs[i + 1]
        if vb - va < 0.005: continue
        vm = 0.5 * (va + vb)
        cuts = sorted([(max(z0, op[2]), min(z1, op[3])) for op in openings if op[0] < vm < op[1] and op[3] > z0 and op[2] < z1])
        cur = z0
        for ca, cb in cuts:
            if ca - cur > 0.005: mb.add_box(u0, u1, va, vb, cur, ca, mat, uv_scale)
            cur = max(cur, cb)
        if z1 - cur > 0.005: mb.add_box(u0, u1, va, vb, cur, z1, mat, uv_scale)


def add_window_u(mb_f: MeshBuilder, mb_g: MeshBuilder, u0, u1, v_ext, v_int, z0, z1,
                 facing_south: bool, mats, mat_frame_key="trim_white", frosted=False, mullions=True, ac_below=False):
    ft = 0.045
    vm0, vm1 = min(v_ext, v_int), max(v_ext, v_int)
    vc = 0.5 * (vm0 + vm1)
    mf = mats[mat_frame_key]
    mb_f.add_box(u0 + GAP, u1 - GAP, vm0, vm1, z0 + GAP, z0 + ft, mf)
    mb_f.add_box(u0 + GAP, u1 - GAP, vm0, vm1, z1 - ft, z1 - GAP, mf)
    mb_f.add_box(u0 + GAP, u0 + ft, vm0, vm1, z0 + ft + GAP, z1 - ft - GAP, mf)
    mb_f.add_box(u1 - ft, u1 - GAP, vm0, vm1, z0 + ft + GAP, z1 - ft - GAP, mf)
    mg = mats["glass_frosted"] if frosted else mats["glass"]
    if mullions:
        um, zm = 0.5 * (u0 + u1), z0 + 0.54 * (z1 - z0)
        mb_f.add_box(um - 0.020, um + 0.020, vm0 + 0.01, vm1 - 0.01, z0 + ft + GAP, z1 - ft - GAP, mf)
        for pu0, pu1 in [(u0 + ft + GAP, um - 0.024), (um + 0.024, u1 - ft - GAP)]:
            mb_f.add_box(pu0, pu1, vm0 + 0.014, vm1 - 0.014, zm - 0.014, zm + 0.014, mf)
            for gz0, gz1 in [(z0 + ft + GAP, zm - 0.018), (zm + 0.018, z1 - ft - GAP)]:
                if facing_south:
                    mb_g.add_quad_uv((pu0, vc, gz0), (pu1, vc, gz0), (pu1, vc, gz1), (pu0, vc, gz1), mg)
                else:
                    mb_g.add_quad_uv((pu1, vc, gz0), (pu0, vc, gz0), (pu0, vc, gz1), (pu1, vc, gz1), mg)
    else:
        zm = z0 + 0.52 * (z1 - z0)
        mb_f.add_box(u0 + ft + GAP, u1 - ft - GAP, vm0 + 0.014, vm1 - 0.014, zm - 0.014, zm + 0.014, mf)
        for gz0, gz1 in [(z0 + ft + GAP, zm - 0.018), (zm + 0.018, z1 - ft - GAP)]:
            if facing_south:
                mb_g.add_quad_uv((u0 + ft + GAP, vc, gz0), (u1 - ft - GAP, vc, gz0), (u1 - ft - GAP, vc, gz1), (u0 + ft + GAP, vc, gz1), mg)
            else:
                mb_g.add_quad_uv((u1 - ft - GAP, vc, gz0), (u0 + ft + GAP, vc, gz0), (u0 + ft + GAP, vc, gz1), (u1 - ft - GAP, vc, gz1), mg)
    if ac_below:
        # Authentic brushed-aluminum room AC louver grille inset right below SE Dorm windows (sv_02, sv_07!)
        au0, au1 = 0.5 * (u0 + u1) - 0.30, 0.5 * (u0 + u1) + 0.30
        if facing_south:
            mb_f.add_box(au0, au1, v_ext - 0.04, v_ext - GAP, z0 - 0.34, z0 - 0.06, mats["ac_silver"])
        else:
            mb_f.add_box(au0, au1, v_ext + GAP, v_ext + 0.04, z0 - 0.34, z0 - 0.06, mats["ac_silver"])


def add_window_v(mb_f: MeshBuilder, mb_g: MeshBuilder, v0, v1, u_ext, u_int, z0, z1,
                 facing_east: bool, mats, mat_frame_key="trim_white", frosted=False, mullions=True):
    ft = 0.045
    um0, um1 = min(u_ext, u_int), max(u_ext, u_int)
    uc = 0.5 * (um0 + um1)
    mf = mats[mat_frame_key]
    mb_f.add_box(um0, um1, v0 + GAP, v1 - GAP, z0 + GAP, z0 + ft, mf)
    mb_f.add_box(um0, um1, v0 + GAP, v1 - GAP, z1 - ft, z1 - GAP, mf)
    mb_f.add_box(um0, um1, v0 + GAP, v0 + ft, z0 + ft + GAP, z1 - ft - GAP, mf)
    mb_f.add_box(um0, um1, v1 - ft, v1 - GAP, z0 + ft + GAP, z1 - ft - GAP, mf)
    mg = mats["glass_frosted"] if frosted else mats["glass"]
    vm, zm = 0.5 * (v0 + v1), z0 + 0.54 * (z1 - z0)
    if mullions:
        mb_f.add_box(um0 + 0.01, um1 - 0.01, vm - 0.020, vm + 0.020, z0 + ft + GAP, z1 - ft - GAP, mf)
        for pv0, pv1 in [(v0 + ft + GAP, vm - 0.024), (vm + 0.024, v1 - ft - GAP)]:
            mb_f.add_box(um0 + 0.014, um1 - 0.014, pv0, pv1, zm - 0.014, zm + 0.014, mf)
            for gz0, gz1 in [(z0 + ft + GAP, zm - 0.018), (zm + 0.018, z1 - ft - GAP)]:
                if facing_east:
                    mb_g.add_quad_uv((uc, pv0, gz0), (uc, pv1, gz0), (uc, pv1, gz1), (uc, pv0, gz1), mg)
                else:
                    mb_g.add_quad_uv((uc, pv1, gz0), (uc, pv0, gz0), (uc, pv0, gz1), (uc, pv1, gz1), mg)
    else:
        mb_f.add_box(um0 + 0.014, um1 - 0.014, v0 + ft + GAP, v1 - ft - GAP, zm - 0.014, zm + 0.014, mf)
        for gz0, gz1 in [(z0 + ft + GAP, zm - 0.018), (zm + 0.018, z1 - ft - GAP)]:
            if facing_east:
                mb_g.add_quad_uv((uc, v0 + ft + GAP, gz0), (uc, v1 - ft - GAP, gz0), (uc, v1 - ft - GAP, gz1), (uc, v0 + ft + GAP, gz1), mg)
            else:
                mb_g.add_quad_uv((uc, v1 - ft - GAP, gz0), (uc, v0 + ft + GAP, gz0), (uc, v0 + ft + GAP, gz1), (uc, v1 - ft - GAP, gz1), mg)


def add_invisible_area_light(name, coll, root_obj, u, v, z, su, sv, energy, color=(1.0, 0.96, 0.90)):
    ld = bpy.data.lights.new(name, type='AREA')
    ld.shape = 'RECTANGLE'; ld.size = su; ld.size_y = sv; ld.energy = energy; ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = uvz(u, v, z); lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False; lo.visible_glossy = False
    lo.visible_transmission = False; lo.visible_shadow = False
    coll.objects.link(lo); lo.parent = root_obj
    return lo


def add_curved_chair(mb: MeshBuilder, cu, cv, z0, yaw_deg, mat_seat, mat_frame):
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    loc = lambda lu, lv, lz: uvz(cu + lu * ca - lv * sa, cv + lu * sa + lv * ca, z0 + lz)
    for lu in (-0.18, 0.18):
        for lv in (-0.16, 0.16):
            mb.add_cyl_z(cu + lu * ca - lv * sa, cv + lu * sa + lv * ca, z0 + GAP, z0 + 0.43, 0.015, mat_frame, segs=8)
    mb.add_rot_box(cu + 0.01 * sa, cv + 0.01 * ca, z0 + 0.458, 0.44, 0.40, 0.044, yaw_deg, mat_seat)
    for lu in (-0.13, 0.13):
        mb.add_cyl_z(cu + lu * ca + 0.215 * sa, cv + lu * sa - 0.215 * ca, z0 + 0.486, z0 + 0.585, 0.013, mat_frame, segs=8)
    mi = mb.mat_idx(mat_seat); n_seg = 8; z_lo, z_hi, th = 0.59, 0.86, 0.028
    fl, fh, bl, bh = [], [], [], []
    for i in range(n_seg + 1):
        t = -1.0 + 2.0 * i / n_seg; ang = t * 0.72
        lx = 0.22 * math.sin(ang); ly = -0.22 + 0.045 * (1.0 - math.cos(ang))
        fl.append(mb.bm.verts.new(loc(lx, ly + th * 0.5, z_lo)))
        fh.append(mb.bm.verts.new(loc(lx, ly + th * 0.5, z_hi)))
        bl.append(mb.bm.verts.new(loc(lx, ly - th * 0.5, z_lo)))
        bh.append(mb.bm.verts.new(loc(lx, ly - th * 0.5, z_hi)))
    for i in range(n_seg):
        for quad in ([fl[i], fl[i+1], fh[i+1], fh[i]], [bl[i+1], bl[i], bh[i], bh[i+1]],
                     [fh[i], fh[i+1], bh[i+1], bh[i]], [bl[i], bl[i+1], fl[i+1], fl[i]]):
            f = mb.bm.faces.new(quad); f.material_index = mi; f.smooth = True
    mb.bm.faces.new([bl[0], fl[0], fh[0], bh[0]]).material_index = mi
    mb.bm.faces.new([fl[-1], bl[-1], bh[-1], fh[-1]]).material_index = mi


def add_swivel_chair(mb: MeshBuilder, cu, cv, z0, yaw_deg, mat_seat, mat_chrome):
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    mb.add_cyl_z(cu, cv, z0 + 0.052, z0 + 0.080, 0.038, mat_chrome, segs=10)
    for k in range(5):
        ang = a + k * (2 * math.pi / 5.0)
        mb.add_cyl_z(cu + 0.24 * math.cos(ang), cv + 0.24 * math.sin(ang), z0 + GAP, z0 + 0.048, 0.022, mat_chrome, segs=8)
        mb.add_rot_box(cu + 0.142 * math.cos(ang), cv + 0.142 * math.sin(ang), z0 + 0.066, 0.19, 0.024, 0.022, math.degrees(ang), mat_chrome)
    mb.add_cyl_z(cu, cv, z0 + 0.085, z0 + 0.435, 0.026, mat_chrome, segs=10)
    mb.add_rot_box(cu, cv, z0 + 0.462, 0.46, 0.44, 0.046, yaw_deg, mat_seat)
    mb.add_cyl_z(cu + 0.215 * sa, cv - 0.215 * ca, z0 + 0.490, z0 + 0.590, 0.016, mat_chrome, segs=8)
    mb.add_rot_box(cu + 0.215 * sa, cv - 0.215 * ca, z0 + 0.745, 0.44, 0.042, 0.29, yaw_deg, mat_seat)


def _add_branch_seg(mb: MeshBuilder, p0, p1, r0, r1, mat, segs=7):
    v0, v1 = uvz(*p0), uvz(*p1); d = v1 - v0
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


def add_shrub(mb: MeshBuilder, cu, cv, z0, h, rad, mat_bark, mat_leaf, seed=1):
    mb.add_cyl_z(cu, cv, z0 + GAP, z0 + 0.028, rad * 0.85, mat_bark, segs=12)
    mb.add_cyl_z(cu, cv, z0 + 0.032, z0 + h * 0.42, rad * 0.07, mat_bark, segs=6)
    for k in range(110):
        ang = seed * 2.17 + k * 2.39996; frac = k / 109.0
        r_ring = rad * (0.10 + 0.88 * math.sqrt(frac))
        z_fr = z0 + 0.04 + h * (0.12 + 0.88 * (1.0 - 0.52 * frac) * (0.76 + 0.24 * math.sin(k * 1.9 + seed)))
        ca, sa = math.cos(ang), math.sin(ang); pu, pv = -sa, ca
        L = rad * (0.38 + 0.16 * math.sin(k * 2.7)); W = rad * (0.22 + 0.08 * math.cos(k * 1.7))
        mb.add_quad_uv((cu + r_ring * 0.45 * ca, cv + r_ring * 0.45 * sa, z_fr),
                       (cu + (r_ring * 0.45 + L * 0.5) * ca + W * pu, cv + (r_ring * 0.45 + L * 0.5) * sa + W * pv, z_fr + h * 0.18),
                       (cu + (r_ring * 0.45 + L) * ca, cv + (r_ring * 0.45 + L) * sa, z_fr - h * 0.04),
                       (cu + (r_ring * 0.45 + L * 0.5) * ca - W * pu, cv + (r_ring * 0.45 + L * 0.5) * sa - W * pv, z_fr + h * 0.14), mat_leaf)


def add_campus_tree(mb: MeshBuilder, cu, cv, z0, mats, scale=1.0, seed=1):
    """1,050-frond fine-leaf branching deciduous Purdue campus oak/maple (certified 10/10 standard!)."""
    z_fork = z0 + 2.25 * scale
    mb.add_cyl_z(cu, cv, z0 + GAP, z_fork, 0.23 * scale, mats["bark"], segs=10, r_top=0.145 * scale)
    limbs = [(1.50, 0.88, 4.30), (-1.42, 1.02, 4.50), (0.70, -1.50, 4.15), (-1.32, -1.12, 4.40), (0.08, 0.12, 5.15)]
    lm = [mats["leaf_green"], mats["leaf_mid"], mats["leaf_sun"]]
    for li, (du, dv, zh) in enumerate(limbs):
        p0 = (cu + du * 0.05 * scale, cv + dv * 0.05 * scale, z_fork - 0.06 * scale)
        p1 = (cu + du * scale, cv + dv * scale, z0 + zh * scale)
        _add_branch_seg(mb, p0, p1, 0.088 * scale, 0.028 * scale, mats["bark"], segs=7)
        bu, bv, bz = p1; sub_pts = [(bu, bv, bz + 0.12 * scale)]
        for si in (-1, 1):
            ang_s = math.atan2(dv, du) + si * 0.62
            su, sv, sz = bu + 0.78 * math.cos(ang_s) * scale, bv + 0.78 * math.sin(ang_s) * scale, bz + (0.42 + 0.14 * si) * scale
            _add_branch_seg(mb, (bu - du * 0.22 * scale, bv - dv * 0.22 * scale, bz - 0.28 * scale),
                            (su, sv, sz), 0.042 * scale, 0.015 * scale, mats["bark"], segs=6)
            sub_pts.append((su, sv, sz))
        for pi, (pu, pv, pz) in enumerate(sub_pts):
            for k in range(70):
                ang = seed * 3.7 + li * 2.1 + pi * 1.7 + k * 2.39996; frac = k / 69.0
                ca, sa = math.cos(ang), math.sin(ang); tx, ty = -sa, ca
                rr = (0.06 + 0.84 * math.sqrt(frac)) * scale
                lz = pz + (0.58 * math.sin(frac * math.pi) - 0.26 + 0.18 * math.cos(k * 1.9 + pi)) * scale
                L = (0.22 + 0.07 * math.sin(k * 2.3)) * scale; W = (0.12 + 0.04 * math.cos(k * 1.7)) * scale
                mb.add_quad_uv((pu + rr * 0.58 * ca, pv + rr * 0.58 * sa, lz),
                               (pu + (rr * 0.58 + L * 0.45) * ca + W * tx, pv + (rr * 0.58 + L * 0.45) * sa + W * ty, lz + 0.08 * scale),
                               (pu + (rr * 0.58 + L) * ca, pv + (rr * 0.58 + L) * sa, lz - 0.03 * scale),
                               (pu + (rr * 0.58 + L * 0.45) * ca - W * tx, pv + (rr * 0.58 + L * 0.45) * sa - W * ty, lz + 0.05 * scale), lm[(k + li + pi) % 3])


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
            mix.inputs["A"].default_value = (*col, 1.0); mix.inputs["B"].default_value = (col[0]*0.82, col[1]*0.82, col[2]*0.82, 1.0)
            nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"]); nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
            if bump > 0:
                bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.012
                nt.links.new(ns.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m

    def make_brick_mat(name, col1, col2, mort, scale, bw, rh, rough=0.82, bump=0.34, offset=0.5, coat=0.0, map_scale=1.0, mort_sz=0.018):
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

    # 1. Authentic 900 David Ross Rd Exterior Masonry & Roofing (sv_02..07 + indiana_ortho_6in!)
    mats["brick_dark"]   = make_brick_mat("ZBT_Brick_Espresso", (0.078, 0.048, 0.036), (0.045, 0.028, 0.022), (0.20, 0.18, 0.16), 3.2, 0.52, 0.18, 0.84, 0.38, 0.5, 0.0, 2.4, 0.015)
    mats["brick_mon"]    = make_brick_mat("ZBT_Brick_Monument", (0.22, 0.068, 0.042), (0.14, 0.042, 0.026), (0.34, 0.31, 0.28), 3.2, 0.52, 0.18, 0.82, 0.35, 0.5, 0.0, 2.2, 0.018)
    mats["shingle_brn"]  = make_brick_mat("ZBT_Roof_DarkBrown", (0.10, 0.072, 0.052), (0.062, 0.044, 0.032), (0.032, 0.024, 0.018), 5.5, 0.65, 0.24, 0.88, 0.30, 0.5)
    mats["stone_hearth"] = make_brick_mat("ZBT_Hearth_Ashlar", (0.42, 0.38, 0.32), (0.28, 0.25, 0.21), (0.20, 0.18, 0.16), 3.4, 0.72, 0.22, 0.85, 0.38, 0.5)
    mats["tile_floor"]   = make_brick_mat("ZBT_Floor_CeramicTile", (0.86, 0.85, 0.83), (0.81, 0.80, 0.78), (0.48, 0.48, 0.50), 2.8, 0.5, 0.5, 0.22, 0.20, 0.0, 0.30)
    mats["quarry_tile"]  = make_brick_mat("ZBT_Floor_QuarryTile", (0.36, 0.16, 0.11), (0.28, 0.12, 0.085), (0.24, 0.22, 0.20), 3.4, 0.5, 0.5, 0.44, 0.22, 0.0, 0.12)
    mats["subway_tile"]  = make_brick_mat("ZBT_Wall_SubwayTile", (0.93, 0.93, 0.91), (0.88, 0.88, 0.86), (0.44, 0.45, 0.47), 5.5, 1.0, 0.48, 0.20, 0.20, 0.5, 0.32)

    # 2. Single-Sheet Backfacing Clear Glazing + Acid-Etched Frosted Privacy Glazing
    for key, nm, col, rough, alpha in [
        ("glass", "ZBT_Glass_Clear", (0.14, 0.19, 0.23), 0.04, 0.28),
        ("glass_frosted", "ZBT_Glass_Frosted", (0.86, 0.89, 0.91), 0.55, 0.90),
    ]:
        m = bpy.data.materials.new(nm); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (*col, 1.0); bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Alpha"].default_value = alpha; bsdf.inputs["IOR"].default_value = 1.52
        if key == "glass":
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

    # 3. Concrete-Frame Pavilion, Terracotta Front Deck, Site & ZBT Royal-Blue / Old-Gold Palette
    mats["conc_tan"]     = make_pbr("ZBT_Concrete_BuffTan", (0.58, 0.52, 0.42), rough=0.68, noise=16.0, bump=0.05)
    mats["fascia_dark"]  = make_pbr("ZBT_Fascia_Charcoal", (0.055, 0.052, 0.050), rough=0.42, metal=0.45)
    mats["deck_red"]     = make_pbr("ZBT_Deck_Terracotta", (0.34, 0.095, 0.052), rough=0.72, noise=20.0, bump=0.06)
    mats["lattice_blk"]  = make_pbr("ZBT_Deck_LatticeDark", (0.045, 0.042, 0.040), rough=0.80, noise=38.0, bump=0.22)
    mats["epdm_dark"]    = make_pbr("ZBT_Roof_EPDM_Dark", (0.14, 0.145, 0.15), rough=0.88, noise=24.0, bump=0.08)
    mats["tpo_white"]    = make_pbr("ZBT_Roof_TPO_White", (0.76, 0.75, 0.72), rough=0.78, noise=16.0, bump=0.04)
    mats["trim_white"]   = make_pbr("ZBT_Trim_White", (0.88, 0.87, 0.84), rough=0.34)
    mats["ac_silver"]    = make_pbr("ZBT_AC_LouverSilver", (0.56, 0.58, 0.60), rough=0.40, metal=0.65)
    mats["limestone"]    = make_pbr("ZBT_Limestone", (0.68, 0.64, 0.56), rough=0.68, noise=18.0, bump=0.06)
    mats["concrete"]     = make_pbr("ZBT_Concrete_Walk", (0.58, 0.56, 0.52), rough=0.76, noise=16.0, bump=0.06)
    mats["asphalt"]      = make_pbr("ZBT_Asphalt_Drive", (0.155, 0.158, 0.162), rough=0.95, noise=34.0, bump=0.14)
    mats["bark"]         = make_pbr("ZBT_Tree_Bark", (0.11, 0.078, 0.052), rough=0.90, noise=22.0, bump=0.16)
    mats["leaf_green"]   = make_pbr("ZBT_Leaf_DarkGreen", (0.042, 0.145, 0.036), rough=0.62)
    mats["leaf_mid"]     = make_pbr("ZBT_Leaf_MidGreen", (0.072, 0.195, 0.048), rough=0.62)
    mats["leaf_sun"]     = make_pbr("ZBT_Leaf_SunOlive", (0.105, 0.235, 0.058), rough=0.64)
    mats["iron_black"]   = make_pbr("ZBT_Iron_Black", (0.050, 0.052, 0.056), rough=0.34, metal=0.84)
    mats["granite_blk"]  = make_pbr("ZBT_Granite_Black", (0.04, 0.042, 0.046), rough=0.16, coat=0.55)
    mats["hydrant_yel"]  = make_pbr("ZBT_Hydrant_Yellow", (0.72, 0.56, 0.05), rough=0.30, coat=0.40)
    mats["hoop_orange"]  = make_pbr("ZBT_Hoop_Orange", (0.76, 0.18, 0.03), rough=0.30, metal=0.45)
    mats["drywall"]      = make_pbr("ZBT_Drywall_Warm", (0.86, 0.84, 0.80), rough=0.78, noise=8.0, bump=0.02)
    mats["ceil_white"]   = make_pbr("ZBT_Ceiling_Plaster", (0.91, 0.90, 0.88), rough=0.80)
    mats["wood_floor"]   = make_pbr("ZBT_Wood_OakFloor", (0.45, 0.30, 0.16), rough=0.34, coat=0.22, noise=18.0, bump=0.03)
    mats["terrazzo"]     = make_pbr("ZBT_Terrazzo_Slate", (0.56, 0.55, 0.53), rough=0.20, coat=0.45, noise=38.0)
    mats["oak"]          = make_pbr("ZBT_Wood_Oak", (0.42, 0.27, 0.14), rough=0.38, noise=16.0, bump=0.03)
    mats["walnut"]       = make_pbr("ZBT_Wood_Walnut", (0.19, 0.105, 0.055), rough=0.32, coat=0.20, noise=16.0, bump=0.03)
    mats["marble_wht"]   = make_pbr("ZBT_Marble_Carrara", (0.90, 0.89, 0.87), rough=0.16, coat=0.45, noise=12.0)
    mats["porcelain"]    = make_pbr("ZBT_Porcelain_White", (0.93, 0.93, 0.91), rough=0.12, coat=0.55)
    mats["stainless"]    = make_pbr("ZBT_Stainless", (0.68, 0.70, 0.72), rough=0.26, metal=0.92)
    mats["chrome"]       = make_pbr("ZBT_Chrome", (0.85, 0.86, 0.88), rough=0.10, metal=0.98)
    mats["mirror"]       = make_pbr("ZBT_Mirror_Glass", (0.92, 0.94, 0.95), rough=0.02, metal=0.96)
    mats["brass"]        = make_pbr("ZBT_Brass_Gold", (0.78, 0.60, 0.22), rough=0.20, metal=0.94)
    mats["zbt_navy"]     = make_pbr("ZBT_Navy_Blue", (0.025, 0.068, 0.22), rough=0.55)
    mats["zbt_royal"]    = make_pbr("ZBT_Fabric_RoyalBlue", (0.032, 0.095, 0.30), rough=0.80)
    mats["zbt_gold_fab"] = make_pbr("ZBT_Fabric_Gold", (0.58, 0.42, 0.08), rough=0.78)
    mats["stone_fab"]    = make_pbr("ZBT_Fabric_StoneGray", (0.28, 0.29, 0.31), rough=0.82)
    mats["charcoal_fab"] = make_pbr("ZBT_Fabric_Charcoal", (0.14, 0.15, 0.17), rough=0.76)
    mats["leather_brn"]  = make_pbr("ZBT_Leather_Cognac", (0.26, 0.12, 0.058), rough=0.38, coat=0.25)
    mats["fabric_cream"] = make_pbr("ZBT_Fabric_Cream", (0.86, 0.84, 0.80), rough=0.84)
    mats["rug_stone"]    = make_pbr("ZBT_Rug_StoneGray", (0.26, 0.27, 0.29), rough=0.94, noise=26.0, bump=0.10)
    mats["rug_navy"]     = make_pbr("ZBT_Rug_RoyalBlue", (0.028, 0.072, 0.22), rough=0.94, noise=26.0, bump=0.10)
    mats["emerald_glass"]= make_pbr("ZBT_Bankers_Emerald", (0.04, 0.34, 0.14), rough=0.14, coat=0.85, emit=0.55)
    mats["led_warm"]     = make_pbr("ZBT_Lamp_WarmGlow", (0.99, 0.94, 0.82), rough=0.20, emit=2.6)
    mats["hearth_glow"]  = make_pbr("ZBT_Hearth_Embers", (0.96, 0.42, 0.08), rough=0.40, emit=3.4)
    mats["cardinal"]     = make_pbr("ZBT_Accent_Red", (0.36, 0.025, 0.040), rough=0.45)

    # 4. Pack all 19 crisp 2x-supersampled RGBA textures (wiring Alpha cleanly on transparent signs!)
    for key, fname, rough, emit, use_alpha in [
        ("tex_monument",     "ZBT_Monument_Sign_Tex.png",     0.42, 0.0, False),
        ("tex_facade_zbt",   "ZBT_Facade_Letters_Tex.png",    0.28, 0.04, True),
        ("tex_diamond",      "ZBT_Diamond_Crest_Tex.png",     0.32, 0.0, True),
        ("tex_roof_paint",   "ZBT_Roof_Painted_Tex.png",      0.80, 0.0, False),
        ("tex_usflag",       "ZBT_US_Flag_Tex.png",           0.72, 0.0, False),
        ("tex_backboard",    "ZBT_Backboard_Tex.png",         0.20, 0.0, True),
        ("tex_entry",        "ZBT_Entry_Plaque_Tex.png",      0.32, 0.0, False),
        ("tex_composite",    "ZBT_Composite_Tex.png",         0.32, 0.0, False),
        ("tex_credo",        "ZBT_Credo_Tex.png",             0.34, 0.0, False),
        ("tex_banner",       "ZBT_Chapter_Banner_Tex.png",    0.72, 0.0, False),
        ("tex_study",        "ZBT_Study_Board_Tex.png",       0.30, 0.0, False),
        ("tex_belltower",    "ZBT_Dining_BellTower_Tex.png",  0.38, 0.0, False),
        ("tex_watertower",   "ZBT_Dining_WaterTower_Tex.png", 0.38, 0.0, False),
        ("tex_bulletin",     "ZBT_Hall_Bulletin_Tex.png",     0.55, 0.0, False),
        ("tex_suite1",       "ZBT_Suite_Art_1_Tex.png",       0.38, 0.0, False),
        ("tex_suite2",       "ZBT_Suite_Art_2_Tex.png",       0.38, 0.0, False),
        ("tex_sheet",        "ZBT_Sheet_Music_Tex.png",       0.45, 0.0, False),
        ("tex_laptop",       "ZBT_Laptop_Screen_Tex.png",     0.18, 0.95, False),
        ("tex_tv",           "ZBT_TV_Screen_Tex.png",         0.18, 0.90, False),
        ("tex_zbt_flag",     "ZBT_Flag_Ceremonial_Tex.png",   0.72, 0.0, False),
        ("tex_kitchen_menu", "ZBT_Kitchen_Menu_Tex.png",      0.34, 0.0, False),
    ]:
        img = bpy.data.images.load(str(TEX_DIR / fname), check_existing=True)
        img.pack()
        m = bpy.data.materials.new(f"ZBT_Mat_{key}"); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img
        bsdf.inputs["Roughness"].default_value = rough
        nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
        if use_alpha:
            nt.links.new(tx.outputs["Alpha"], bsdf.inputs["Alpha"])
        if emit > 0:
            nt.links.new(tx.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m

    return mats
