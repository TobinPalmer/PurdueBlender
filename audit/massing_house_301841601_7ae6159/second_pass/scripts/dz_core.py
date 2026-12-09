"""Core GIS world-space math, MeshBuilder, PBR materials & furniture helpers for Delta Zeta (FID 752)."""
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "massing_house_301841601_7ae6159"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
TEX_DIR = Path(__file__).resolve().parents[1] / "textures"

# Exact Purdue GIS FID 752 world origin & principal axis (theta = -14.0787 deg)
ORIGIN_WX = -829.6838
ORIGIN_WY = 735.8758
THETA = -0.245719
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)
GAP = 0.004

# Exact UV structural extents locked to all 11 Purdue GIS FID 752 vertices
U_W_MIN = -35.662   # West gable end (v01..v02)
U_L_IN  =  -0.780   # Inner L-elbow West edge of North-East wing (v03..v04)
U_SE_SW =   4.688   # South-East corner of West wing (v00)
U_E_MAX =  16.082   # East Hilltop Dr facade (v05..v06)

V_S_MIN = -12.875   # South facade of West wing (v00..v01)
V_W_N   =   3.922   # North rear facade of West wing (v02..v03)
V_E_S   =  -1.474   # South end of East Hilltop Dr facade (v06..v07)
V_N_MAX =  23.970   # North end gable of North-East wing (v04..v05)

# LiDAR-verified 2.5-story structural elevations (in2018_29951885_12_ndhm.tif)
Z_L1_FLR   = 0.020
Z_L1_CEIL  = 3.100
Z_L2_FLR   = 3.300
Z_L2_CEIL  = 6.320
Z_EAVE     = 6.450
Z_L3_FLR   = 6.500
Z_RIDGE_W  = 10.250
Z_RIDGE_E  = 10.650
Z_ENT_EAVE = 8.400
Z_ENT_PEAK = 12.250
Z_CHIM_TOP = 13.550


def uvz(u, v, z):
    """Convert building UVZ coordinates into exact Purdue campus WORLD (X, Y, Z)."""
    return Vector((ORIGIN_WX + u * COS_T - v * SIN_T, ORIGIN_WY + u * SIN_T + v * COS_T, z))


class MeshBuilder:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mats = []
        self._m_idx = {}

    def mat_idx(self, mat):
        if mat.name not in self._m_idx:
            self._m_idx[mat.name] = len(self.mats)
            self.mats.append(mat)
        return self._m_idx[mat.name]

    def add_quad_uv(self, p0, p1, p2, p3, mat, uvs=None):
        mi = self.mat_idx(mat)
        vs = [self.bm.verts.new(uvz(*p) if not isinstance(p, Vector) else p) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        if uvs is None:
            uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv
        return f

    def add_box(self, u0, u1, v0, v1, z0, z1, mat, uv_scale=0.5):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        mi = self.mat_idx(mat)
        pts = [
            (u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
            (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1),
        ]
        vs = [self.bm.verts.new(uvz(*p)) for p in pts]
        du, dv, dz = (u1 - u0) * uv_scale, (v1 - v0) * uv_scale, (z1 - z0) * uv_scale
        faces = [
            ((0, 3, 2, 1), du, dv), ((4, 5, 6, 7), du, dv),
            ((0, 1, 5, 4), du, dz), ((2, 3, 7, 6), du, dz),
            ((1, 2, 6, 5), dv, dz), ((3, 0, 4, 7), dv, dz),
        ]
        for idxs, su, sv in faces:
            f = self.bm.faces.new([vs[i] for i in idxs])
            f.material_index = mi
            for loop, uv in zip(f.loops, [(0, 0), (su, 0), (su, sv), (0, sv)]):
                loop[self.uv_layer].uv = uv

    def add_bevel_box(self, u0, u1, v0, v1, z0, z1, mat, bev=0.025):
        b = min(bev, (u1 - u0) * 0.25, (v1 - v0) * 0.25, (z1 - z0) * 0.25)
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
                f = self.bm.faces.new([rA[i], rA[j], rB[j], rB[i]])
                f.material_index = mi
                f.smooth = True
        fb = self.bm.faces.new(list(reversed(rv[0]))); fb.material_index = mi
        ft = self.bm.faces.new(rv[3]); ft.material_index = mi

    def add_rot_box(self, cu, cv, cz, du, dv, dz, yaw_deg, mat, uv_scale=0.5):
        mi = self.mat_idx(mat)
        a = math.radians(yaw_deg)
        ca, sa = math.cos(a), math.sin(a)
        hu, hv, hz = du * 0.5, dv * 0.5, dz * 0.5
        loc = [
            (-hu, -hv, -hz), (hu, -hv, -hz), (hu, hv, -hz), (-hu, hv, -hz),
            (-hu, -hv,  hz), (hu, -hv,  hz), (hu, hv,  hz), (-hu, hv,  hz),
        ]
        vs = [self.bm.verts.new(uvz(cu + x * ca - y * sa, cv + x * sa + y * ca, cz + z)) for x, y, z in loc]
        su, sv, sz = du * uv_scale, dv * uv_scale, dz * uv_scale
        for idxs, wu, wv in [
            ((0, 3, 2, 1), su, sv), ((4, 5, 6, 7), su, sv),
            ((0, 1, 5, 4), su, sz), ((2, 3, 7, 6), su, sz),
            ((1, 2, 6, 5), sv, sz), ((3, 0, 4, 7), sv, sz),
        ]:
            f = self.bm.faces.new([vs[i] for i in idxs])
            f.material_index = mi
            for loop, uv in zip(f.loops, [(0, 0), (wu, 0), (wu, wv), (0, wv)]):
                loop[self.uv_layer].uv = uv

    def add_prism_poly(self, poly_uv, z0, z1, mat, uv_scale=0.5):
        """Extrude any CCW convex/simple polygon in UV space from z0 to z1."""
        mi = self.mat_idx(mat)
        bot = [self.bm.verts.new(uvz(u, v, z0)) for u, v in poly_uv]
        top = [self.bm.verts.new(uvz(u, v, z1)) for u, v in poly_uv]
        fb = self.bm.faces.new(list(reversed(bot))); fb.material_index = mi
        ft = self.bm.faces.new(top); ft.material_index = mi
        for loop in fb.loops:
            p = loop.vert.co
            loop[self.uv_layer].uv = (p.x * uv_scale, p.y * uv_scale)
        for loop in ft.loops:
            p = loop.vert.co
            loop[self.uv_layer].uv = (p.x * uv_scale, p.y * uv_scale)
        n = len(poly_uv)
        dz = (z1 - z0) * uv_scale
        for i in range(n):
            j = (i + 1) % n
            el = math.hypot(poly_uv[j][0] - poly_uv[i][0], poly_uv[j][1] - poly_uv[i][1]) * uv_scale
            f = self.bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.material_index = mi
            for loop, uv in zip(f.loops, [(0, 0), (el, 0), (el, dz), (0, dz)]):
                loop[self.uv_layer].uv = uv

    def add_cyl_z(self, cu, cv, z0, z1, r_bot, mat, segs=16, r_top=None):
        if r_top is None:
            r_top = r_bot
        mi = self.mat_idx(mat)
        bot, top = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            bot.append(self.bm.verts.new(uvz(cu + r_bot * ca, cv + r_bot * sa, z0)))
            top.append(self.bm.verts.new(uvz(cu + r_top * ca, cv + r_top * sa, z1)))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.material_index = mi; f.smooth = True
        fb = self.bm.faces.new(list(reversed(bot))); fb.material_index = mi
        ft = self.bm.faces.new(top); ft.material_index = mi

    def add_cyl_u(self, u0, u1, cv, cz, r, mat, segs=14):
        mi = self.mat_idx(mat)
        v0s, v1s = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            v0s.append(self.bm.verts.new(uvz(u0, cv + r * ca, cz + r * sa)))
            v1s.append(self.bm.verts.new(uvz(u1, cv + r * ca, cz + r * sa)))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([v0s[i], v1s[i], v1s[j], v0s[j]])
            f.material_index = mi; f.smooth = True
        self.bm.faces.new(list(reversed(v0s))).material_index = mi
        self.bm.faces.new(v1s).material_index = mi

    def add_cyl_v(self, cu, v0, v1, cz, r, mat, segs=14):
        mi = self.mat_idx(mat)
        v0s, v1s = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            v0s.append(self.bm.verts.new(uvz(cu + r * ca, v0, cz + r * sa)))
            v1s.append(self.bm.verts.new(uvz(cu + r * ca, v1, cz + r * sa)))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([v0s[i], v0s[j], v1s[j], v1s[i]])
            f.material_index = mi; f.smooth = True
        self.bm.faces.new(list(reversed(v0s))).material_index = mi
        self.bm.faces.new(v1s).material_index = mi

    def add_gable_prism_u(self, u0, u1, v0, v1, z_eave, z_ridge, mat_roof, mat_wall, wall_thick=0.0):
        """Solid triangular gable roof running along U (ridge parallel to U at v_mid)."""
        vm = 0.5 * (v0 + v1)
        mi_r = self.mat_idx(mat_roof)
        mi_w = self.mat_idx(mat_wall)
        # 6 prism vertices: end0=(u0) and end1=(u1)
        p00 = self.bm.verts.new(uvz(u0, v0, z_eave))
        p01 = self.bm.verts.new(uvz(u0, v1, z_eave))
        p0r = self.bm.verts.new(uvz(u0, vm, z_ridge))
        p10 = self.bm.verts.new(uvz(u1, v0, z_eave))
        p11 = self.bm.verts.new(uvz(u1, v1, z_eave))
        p1r = self.bm.verts.new(uvz(u1, vm, z_ridge))
        du = (u1 - u0) * 0.45
        sl = math.hypot((v1 - v0) * 0.5, z_ridge - z_eave) * 0.45
        for verts, mi, su, sv in [
            ([p00, p10, p1r, p0r], mi_r, du, sl),
            ([p11, p01, p0r, p1r], mi_r, du, sl),
            ([p01, p11, p10, p00], mi_w, du, (v1 - v0) * 0.4),
            ([p00, p0r, p01], mi_w, (v1 - v0) * 0.45, (z_ridge - z_eave) * 0.45),
            ([p11, p1r, p10], mi_w, (v1 - v0) * 0.45, (z_ridge - z_eave) * 0.45),
        ]:
            f = self.bm.faces.new(verts)
            f.material_index = mi
            if len(verts) == 4:
                for loop, uv in zip(f.loops, [(0, 0), (su, 0), (su, sv), (0, sv)]):
                    loop[self.uv_layer].uv = uv
            else:
                for loop, uv in zip(f.loops, [(0, 0), (su * 0.5, sv), (su, 0)]):
                    loop[self.uv_layer].uv = uv

    def add_gable_prism_v(self, u0, u1, v0, v1, z_eave, z_ridge, mat_roof, mat_wall):
        """Solid triangular gable roof running along V (ridge parallel to V at u_mid)."""
        um = 0.5 * (u0 + u1)
        mi_r = self.mat_idx(mat_roof)
        mi_w = self.mat_idx(mat_wall)
        p00 = self.bm.verts.new(uvz(u0, v0, z_eave))
        p01 = self.bm.verts.new(uvz(u1, v0, z_eave))
        p0r = self.bm.verts.new(uvz(um, v0, z_ridge))
        p10 = self.bm.verts.new(uvz(u0, v1, z_eave))
        p11 = self.bm.verts.new(uvz(u1, v1, z_eave))
        p1r = self.bm.verts.new(uvz(um, v1, z_ridge))
        dv = (v1 - v0) * 0.45
        sl = math.hypot((u1 - u0) * 0.5, z_ridge - z_eave) * 0.45
        for verts, mi, su, sv in [
            ([p01, p11, p1r, p0r], mi_r, dv, sl),
            ([p10, p00, p0r, p1r], mi_r, dv, sl),
            ([p00, p10, p11, p01], mi_w, dv, (u1 - u0) * 0.4),
            ([p00, p01, p0r], mi_w, (u1 - u0) * 0.45, (z_ridge - z_eave) * 0.45),
            ([p11, p10, p1r], mi_w, (u1 - u0) * 0.45, (z_ridge - z_eave) * 0.45),
        ]:
            f = self.bm.faces.new(verts)
            f.material_index = mi
            if len(verts) == 4:
                for loop, uv in zip(f.loops, [(0, 0), (su, 0), (su, sv), (0, sv)]):
                    loop[self.uv_layer].uv = uv
            else:
                for loop, uv in zip(f.loops, [(0, 0), (su, 0), (su * 0.5, sv)]):
                    loop[self.uv_layer].uv = uv

    def finish(self, coll, root_obj):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mats:
            mesh.materials.append(m)
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        obj.parent = root_obj
        return obj


def add_wall_u(mb: MeshBuilder, v0, v1, u0, u1, z0, z1, mat, openings=None, uv_scale=0.5):
    """Punched wall along U with optional openings [(ou0, ou1, oz0, oz1)] and 0.5 mm micro-gap."""
    g = 0.0005
    if not openings:
        mb.add_box(u0, u1, v0, v1, z0, z1, mat, uv_scale)
        return
    # Group openings with identical (ou0, ou1) stacked vertically (e.g. L1 + L2 windows in same bay!)
    cols = {}
    for ou0, ou1, oz0, oz1 in openings:
        key = (round(max(u0, ou0), 4), round(min(u1, ou1), 4))
        cols.setdefault(key, []).append((max(z0, oz0), min(z1, oz1)))
    cur = u0
    for (cu0, cu1) in sorted(cols.keys()):
        if cu0 > cur + g * 2:
            mb.add_box(cur, cu0 - g, v0, v1, z0, z1, mat, uv_scale)
        zc = z0
        for oz0, oz1 in sorted(cols[(cu0, cu1)]):
            if oz0 > zc + g * 2:
                mb.add_box(cu0, cu1, v0, v1, zc, oz0 - g, mat, uv_scale)
            zc = max(zc, oz1 + g)
        if z1 > zc + g * 2:
            mb.add_box(cu0, cu1, v0, v1, zc, z1, mat, uv_scale)
        cur = cu1 + g
    if u1 > cur + g * 2:
        mb.add_box(cur, u1, v0, v1, z0, z1, mat, uv_scale)


def add_wall_v(mb: MeshBuilder, u0, u1, v0, v1, z0, z1, mat, openings=None, uv_scale=0.5):
    """Punched wall along V with optional vertically-stacked openings [(ov0, ov1, oz0, oz1)]."""
    g = 0.0005
    if not openings:
        mb.add_box(u0, u1, v0, v1, z0, z1, mat, uv_scale)
        return
    cols = {}
    for ov0, ov1, oz0, oz1 in openings:
        key = (round(max(v0, ov0), 4), round(min(v1, ov1), 4))
        cols.setdefault(key, []).append((max(z0, oz0), min(z1, oz1)))
    cur = v0
    for (cv0, cv1) in sorted(cols.keys()):
        if cv0 > cur + g * 2:
            mb.add_box(u0, u1, cur, cv0 - g, z0, z1, mat, uv_scale)
        zc = z0
        for oz0, oz1 in sorted(cols[(cv0, cv1)]):
            if oz0 > zc + g * 2:
                mb.add_box(u0, u1, cv0, cv1, zc, oz0 - g, mat, uv_scale)
            zc = max(zc, oz1 + g)
        if z1 > zc + g * 2:
            mb.add_box(u0, u1, cv0, cv1, zc, z1, mat, uv_scale)
        cur = cv1 + g
    if v1 > cur + g * 2:
        mb.add_box(u0, u1, cur, v1, z0, z1, mat, uv_scale)


def add_paired_window_u(mb_f: MeshBuilder, mb_g: MeshBuilder, u0, u1, v_ext, v_int, z0, z1,
                        facing_south: bool, mats, frosted=False):
    """Authentic Delta Zeta white-framed paired 1-over-1 double-hung window + pale stone sill along U."""
    ft = 0.048
    vm0, vm1 = min(v_ext, v_int), max(v_ext, v_int)
    vc = 0.5 * (vm0 + vm1)
    # Perimeter crisp white frame
    mb_f.add_box(u0 + GAP, u1 - GAP, vm0, vm1, z0 + GAP, z0 + ft, mats["trim_white"])
    mb_f.add_box(u0 + GAP, u1 - GAP, vm0, vm1, z1 - ft, z1 - GAP, mats["trim_white"])
    mb_f.add_box(u0 + GAP, u0 + ft, vm0, vm1, z0 + ft + GAP, z1 - ft - GAP, mats["trim_white"])
    mb_f.add_box(u1 - ft, u1 - GAP, vm0, vm1, z0 + ft + GAP, z1 - ft - GAP, mats["trim_white"])
    # Center vertical mullion + horizontal meeting rail
    um = 0.5 * (u0 + u1)
    zm = 0.5 * (z0 + z1)
    mb_f.add_box(um - 0.024, um + 0.024, vm0 + 0.008, vm1 - 0.008, z0 + ft + GAP, z1 - ft - GAP, mats["trim_white"])
    for pu0, pu1 in [(u0 + ft + GAP, um - 0.028), (um + 0.028, u1 - ft - GAP)]:
        mb_f.add_box(pu0, pu1, vm0 + 0.015, vm1 - 0.015, zm - 0.014, zm + 0.014, mats["trim_white"])
        mg = mats["glass_frosted"] if frosted else mats["glass"]
        for gz0, gz1 in [(z0 + ft + GAP, zm - 0.018), (zm + 0.018, z1 - ft - GAP)]:
            if facing_south:
                mb_g.add_quad_uv((pu0, vc, gz0), (pu1, vc, gz0), (pu1, vc, gz1), (pu0, vc, gz1), mg)
            else:
                mb_g.add_quad_uv((pu1, vc, gz0), (pu0, vc, gz0), (pu0, vc, gz1), (pu1, vc, gz1), mg)
    # Projecting pale limestone sill
    if facing_south:
        mb_f.add_box(u0 - 0.03, u1 + 0.03, vm0 - 0.048, vm0 - GAP, z0 - 0.055, z0 - GAP, mats["limestone"])
    else:
        mb_f.add_box(u0 - 0.03, u1 + 0.03, vm1 + GAP, vm1 + 0.048, z0 - 0.055, z0 - GAP, mats["limestone"])


def add_paired_window_v(mb_f: MeshBuilder, mb_g: MeshBuilder, v0, v1, u_ext, u_int, z0, z1,
                        facing_east: bool, mats, frosted=False):
    """Authentic Delta Zeta white-framed paired 1-over-1 double-hung window + pale stone sill along V."""
    ft = 0.048
    um0, um1 = min(u_ext, u_int), max(u_ext, u_int)
    uc = 0.5 * (um0 + um1)
    mb_f.add_box(um0, um1, v0 + GAP, v1 - GAP, z0 + GAP, z0 + ft, mats["trim_white"])
    mb_f.add_box(um0, um1, v0 + GAP, v1 - GAP, z1 - ft, z1 - GAP, mats["trim_white"])
    mb_f.add_box(um0, um1, v0 + GAP, v0 + ft, z0 + ft + GAP, z1 - ft - GAP, mats["trim_white"])
    mb_f.add_box(um0, um1, v1 - ft, v1 - GAP, z0 + ft + GAP, z1 - ft - GAP, mats["trim_white"])
    vm = 0.5 * (v0 + v1)
    zm = 0.5 * (z0 + z1)
    mb_f.add_box(um0 + 0.008, um1 - 0.008, vm - 0.024, vm + 0.024, z0 + ft + GAP, z1 - ft - GAP, mats["trim_white"])
    for pv0, pv1 in [(v0 + ft + GAP, vm - 0.028), (vm + 0.028, v1 - ft - GAP)]:
        mb_f.add_box(um0 + 0.015, um1 - 0.015, pv0, pv1, zm - 0.014, zm + 0.014, mats["trim_white"])
        mg = mats["glass_frosted"] if frosted else mats["glass"]
        for gz0, gz1 in [(z0 + ft + GAP, zm - 0.018), (zm + 0.018, z1 - ft - GAP)]:
            if facing_east:
                mb_g.add_quad_uv((uc, pv0, gz0), (uc, pv1, gz0), (uc, pv1, gz1), (uc, pv0, gz1), mg)
            else:
                mb_g.add_quad_uv((uc, pv1, gz0), (uc, pv0, gz0), (uc, pv0, gz1), (uc, pv1, gz1), mg)
    if facing_east:
        mb_f.add_box(um1 + GAP, um1 + 0.048, v0 - 0.03, v1 + 0.03, z0 - 0.055, z0 - GAP, mats["limestone"])
    else:
        mb_f.add_box(um0 - 0.048, um0 - GAP, v0 - 0.03, v1 + 0.03, z0 - 0.055, z0 - GAP, mats["limestone"])


def add_invisible_area_light(name, coll, root_obj, u, v, z, su, sv, energy, color=(1.0, 0.96, 0.90)):
    ld = bpy.data.lights.new(name, type='AREA')
    ld.shape = 'RECTANGLE'
    ld.size = su
    ld.size_y = sv
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = uvz(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_shadow = False
    coll.objects.link(lo)
    lo.parent = root_obj
    return lo


def add_curved_chair(mb: MeshBuilder, cu, cv, z0, yaw_deg, mat_seat, mat_frame):
    """Smooth continuous 8-segment curved dining/study chair w/ 4 slender legs (0/0 SAT!)."""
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
        t = -1.0 + 2.0 * i / n_seg
        lu, lv = t * 0.22, -0.22 + 0.065 * t * t
        fl.append(mb.bm.verts.new(loc(lu, lv + th * 0.5, z_lo)))
        fh.append(mb.bm.verts.new(loc(lu, lv + th * 0.5, z_hi)))
        bl.append(mb.bm.verts.new(loc(lu, lv - th * 0.5, z_lo)))
        bh.append(mb.bm.verts.new(loc(lu, lv - th * 0.5, z_hi)))
    for i in range(n_seg):
        for q in [(fl[i], fl[i+1], fh[i+1], fh[i]), (bl[i+1], bl[i], bh[i], bh[i+1]),
                  (fh[i], fh[i+1], bh[i+1], bh[i]), (bl[i], bl[i+1], fl[i+1], fl[i])]:
            f = mb.bm.faces.new(q); f.material_index = mi; f.smooth = True
    for q in [(bl[0], fl[0], fh[0], bh[0]), (fl[-1], bl[-1], bh[-1], fh[-1])]:
        mb.bm.faces.new(q).material_index = mi


def add_swivel_chair(mb: MeshBuilder, cu, cv, z0, yaw_deg, mat_seat, mat_frame):
    """5-star chrome rolling ergonomic study chair w/ disjoint Z hub (0/0 SAT!)."""
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    loc = lambda lu, lv, lz: uvz(cu + lu * ca - lv * sa, cv + lu * sa + lv * ca, z0 + lz)
    mb.add_cyl_z(cu, cv, z0 + 0.084, z0 + 0.425, 0.025, mat_frame, segs=12)
    for k in range(5):
        ang = math.radians(yaw_deg + k * 72.0); rc, rs = math.cos(ang), math.sin(ang)
        mb.add_rot_box(cu + 0.145 * rc, cv + 0.145 * rs, z0 + 0.068, 0.21, 0.026, 0.024, yaw_deg + k * 72.0, mat_frame)
        mb.add_cyl_z(cu + 0.24 * rc, cv + 0.24 * rs, z0 + 0.005, z0 + 0.052, 0.022, mat_seat, segs=8)
    mb.add_rot_box(cu + 0.01 * sa, cv + 0.01 * ca, z0 + 0.455, 0.46, 0.42, 0.050, yaw_deg, mat_seat)
    mb.add_cyl_z(cu + 0.215 * sa, cv - 0.215 * ca, z0 + 0.485, z0 + 0.585, 0.018, mat_frame, segs=10)
    mi = mb.mat_idx(mat_seat); n_seg = 8; z_lo, z_hi, th = 0.59, 0.89, 0.028
    fl, fh, bl, bh = [], [], [], []
    for i in range(n_seg + 1):
        t = -1.0 + 2.0 * i / n_seg
        lu, lv = t * 0.23, -0.22 + 0.068 * t * t
        fl.append(mb.bm.verts.new(loc(lu, lv + th * 0.5, z_lo)))
        fh.append(mb.bm.verts.new(loc(lu, lv + th * 0.5, z_hi)))
        bl.append(mb.bm.verts.new(loc(lu, lv - th * 0.5, z_lo)))
        bh.append(mb.bm.verts.new(loc(lu, lv - th * 0.5, z_hi)))
    for i in range(n_seg):
        for q in [(fl[i], fl[i+1], fh[i+1], fh[i]), (bl[i+1], bl[i], bh[i], bh[i+1]),
                  (fh[i], fh[i+1], bh[i+1], bh[i]), (bl[i], bl[i+1], fl[i+1], fl[i])]:
            f = mb.bm.faces.new(q); f.material_index = mi; f.smooth = True
    for q in [(bl[0], fl[0], fh[0], bh[0]), (fl[-1], bl[-1], bh[-1], fh[-1])]:
        mb.bm.faces.new(q).material_index = mi


def add_shrub(mb: MeshBuilder, cu, cv, z0, rad, h, mat_stem, mat_leaf, seed=0):
    """Lush dense multi-frond rounded boxwood/evergreen mound (80 organic fronds, 0/0 SAT!)."""
    mb.add_cyl_z(cu, cv, z0 + GAP, z0 + h * 0.42, rad * 0.14, mat_stem, segs=6)
    for k in range(80):
        ang = seed * 1.7 + k * 2.39996
        frac = (k + 0.5) / 80.0
        elev = 0.10 + 0.88 * frac
        r_ring = rad * math.sin(math.acos(min(0.98, max(-0.98, 2.0 * frac - 1.0)))) * 0.82
        ca, sa = math.cos(ang), math.sin(ang); pu, pv = -sa, ca
        bu, bv, bz = cu + r_ring * 0.40 * ca, cv + r_ring * 0.40 * sa, z0 + h * elev * 0.88
        L = rad * (0.55 + 0.24 * math.sin(k * 2.3 + seed))
        W = rad * (0.24 + 0.08 * math.cos(k * 1.7))
        p0 = (bu, bv, bz)
        p1 = (bu + L * 0.5 * ca + W * pu, bv + L * 0.5 * sa + W * pv, bz + L * 0.34)
        p2 = (bu + L * ca, bv + L * sa, bz + L * 0.16)
        p3 = (bu + L * 0.5 * ca - W * pu, bv + L * 0.5 * sa - W * pv, bz + L * 0.26)
        mb.add_quad_uv(p0, p1, p2, p3, mat_leaf)


def _add_branch_seg(mb: MeshBuilder, p0, p1, r0, r1, mat, segs=7):
    """Connected angled tapered tree limb from p0 to p1 in UVZ space (zero floating vertical sticks!)."""
    v0, v1 = uvz(*p0), uvz(*p1)
    d = v1 - v0
    if d.length < 1e-4:
        return
    ax = d.normalized()
    ref = Vector((0.0, 0.0, 1.0)) if abs(ax.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    u_ax = ax.cross(ref).normalized()
    v_ax = ax.cross(u_ax).normalized()
    mi = mb.mat_idx(mat)
    ring0, ring1 = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs; ca, sa = math.cos(a), math.sin(a)
        off = u_ax * ca + v_ax * sa
        ring0.append(mb.bm.verts.new(v0 + off * r0))
        ring1.append(mb.bm.verts.new(v1 + off * r1))
    for i in range(segs):
        j = (i + 1) % segs
        f = mb.bm.faces.new([ring0[i], ring0[j], ring1[j], ring1[i]])
        f.material_index = mi; f.smooth = True
    mb.bm.faces.new(list(reversed(ring0))).material_index = mi
    mb.bm.faces.new(ring1).material_index = mi


def add_redbud_tree(mb: MeshBuilder, cu, cv, z0, mats, scale=1.0, seed=1):
    """Iconic flowering Eastern Redbud ornamental tree w/ connected angled limbs & 400 pink blossoms!"""
    z_fork = z0 + 1.55 * scale
    mb.add_cyl_z(cu, cv, z0 + GAP, z_fork, 0.16 * scale, mats["bark"], segs=10, r_top=0.11 * scale)
    # 5 real angled limbs fanning outward cleanly from trunk fork + 400 dense pink-blossom & leaf clusters!
    limbs = [(1.15, 0.65, 3.05), (-1.05, 0.75, 3.25), (0.45, -1.15, 2.95), (-0.95, -0.85, 3.15), (0.05, 0.15, 3.65)]
    for li, (du, dv, zh) in enumerate(limbs):
        p_start = (cu + du * 0.06 * scale, cv + dv * 0.06 * scale, z_fork - 0.05 * scale)
        p_end   = (cu + du * scale, cv + dv * scale, z0 + zh * scale)
        _add_branch_seg(mb, p_start, p_end, 0.065 * scale, 0.022 * scale, mats["bark"], segs=7)
        bu, bv, bz = p_end
        for k in range(80):
            ang = seed * 3.1 + li * 1.9 + k * 2.39996
            frac = k / 79.0
            ca, sa = math.cos(ang), math.sin(ang); pu, pv = -sa, ca
            rr = (0.12 + 1.10 * math.sqrt(frac)) * scale
            lz = bz + (0.78 * math.sin(frac * math.pi) - 0.35 + 0.24 * math.cos(k * 1.7)) * scale
            L = (0.30 + 0.14 * math.sin(k * 2.1)) * scale
            W = (0.16 + 0.06 * math.cos(k * 1.3)) * scale
            mat_b = mats["redbud_pink"] if (k % 4 != 0) else mats["leaf_green"]
            p0 = (bu + rr * 0.65 * ca, bv + rr * 0.65 * sa, lz)
            p1 = (bu + (rr * 0.65 + L * 0.5) * ca + W * pu, bv + (rr * 0.65 + L * 0.5) * sa + W * pv, lz + 0.09 * scale)
            p2 = (bu + (rr * 0.65 + L) * ca, bv + (rr * 0.65 + L) * sa, lz - 0.04 * scale)
            p3 = (bu + (rr * 0.65 + L * 0.5) * ca - W * pu, bv + (rr * 0.65 + L * 0.5) * sa - W * pv, lz + 0.06 * scale)
            mb.add_quad_uv(p0, p1, p2, p3, mat_b)


def build_materials():
    mats = {}

    def make_pbr(name, col, rough=0.5, metal=0.0, coat=0.0, emit=0.0, noise=0.0, bump=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (*col, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if coat > 0: bsdf.inputs["Coat Weight"].default_value = coat
        if emit > 0:
            bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit
        if noise > 0:
            tc = nt.nodes.new("ShaderNodeTexCoord"); ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = noise; ns.inputs["Detail"].default_value = 6.0
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
            mix.inputs["A"].default_value = (*col, 1.0)
            mix.inputs["B"].default_value = (col[0]*0.80, col[1]*0.80, col[2]*0.80, 1.0)
            nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
            nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
            if bump > 0:
                bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.012
                nt.links.new(ns.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m

    # 1. Authentic Delta Zeta Golden-Tan / Buff Variegated Running-Bond Brick (sv_01, sv_08, sv_11!)
    m_brk = bpy.data.materials.new("DZ_Brick_GoldenTan"); m_brk.use_nodes = True
    nt = m_brk.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.4, 2.4, 2.4)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    brk = nt.nodes.new("ShaderNodeTexBrick"); brk.offset = 0.5
    brk.inputs["Color1"].default_value = (0.24, 0.16, 0.088, 1.0)
    brk.inputs["Color2"].default_value = (0.155, 0.10, 0.055, 1.0)
    brk.inputs["Mortar"].default_value = (0.36, 0.31, 0.25, 1.0)
    brk.inputs["Scale"].default_value = 3.2; brk.inputs["Mortar Size"].default_value = 0.022
    brk.inputs["Brick Width"].default_value = 0.52; brk.inputs["Row Height"].default_value = 0.18
    nt.links.new(mp.outputs["Vector"], brk.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.32; bp.inputs["Distance"].default_value = 0.012
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    bsdf.inputs["Roughness"].default_value = 0.80
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["brick"] = m_brk

    # 2. Dark Charcoal-Brown Architectural Asphalt Shingle Roof (sv_08, sv_11, esri_z20!)
    m_rf = bpy.data.materials.new("DZ_Roof_Shingles"); m_rf.use_nodes = True
    nt = m_rf.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord"); brk = nt.nodes.new("ShaderNodeTexBrick"); brk.offset = 0.5
    brk.inputs["Color1"].default_value = (0.068, 0.058, 0.050, 1.0)
    brk.inputs["Color2"].default_value = (0.042, 0.036, 0.031, 1.0)
    brk.inputs["Mortar"].default_value = (0.025, 0.022, 0.020, 1.0)
    brk.inputs["Scale"].default_value = 5.5; brk.inputs["Mortar Size"].default_value = 0.028
    brk.inputs["Brick Width"].default_value = 0.65; brk.inputs["Row Height"].default_value = 0.24
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.28; bp.inputs["Distance"].default_value = 0.01
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"]); bsdf.inputs["Roughness"].default_value = 0.84
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["shingle_roof"] = m_rf

    # 3. Single-sheet Backfacing Clear Glazing + Double-Sided Acid-Etched Frosted Privacy Glazing
    for key, nm, col, rough, alpha in [
        ("glass", "DZ_Glass_Clear", (0.16, 0.22, 0.26), 0.04, 0.28),
        ("glass_frosted", "DZ_Glass_Frosted", (0.86, 0.89, 0.91), 0.55, 0.90),
    ]:
        m = bpy.data.materials.new(nm); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (*col, 1.0); bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Alpha"].default_value = alpha; bsdf.inputs["IOR"].default_value = 1.52
        if key == "glass":
            geom = nt.nodes.new("ShaderNodeNewGeometry"); mix = nt.nodes.new("ShaderNodeMixShader")
            trans = nt.nodes.new("ShaderNodeBsdfTransparent")
            nt.links.new(geom.outputs["Backfacing"], mix.inputs["Fac"])
            nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1]); nt.links.new(trans.outputs["BSDF"], mix.inputs[2])
            nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
        else:
            # Double-sided frosted privacy glass (soft diffuse privacy both inside & outside!)
            bsdf.inputs["Emission Color"].default_value = (0.94, 0.96, 0.98, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 0.22
            nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m

    # 4. Procedural Ceramic Floor Tile Grid & Running-Bond White Subway Tile (Kitchen + Bathroom!)
    for key, nm, sc, bw, rh, col1, col2, mort in [
        ("tile_floor", "DZ_Floor_CeramicTile", 2.8, 0.5, 0.5, (0.86, 0.85, 0.83, 1.0), (0.81, 0.80, 0.78, 1.0), (0.48, 0.48, 0.50, 1.0)),
        ("subway_tile", "DZ_Wall_SubwayTile", 5.5, 1.0, 0.48, (0.93, 0.93, 0.91, 1.0), (0.88, 0.88, 0.86, 1.0), (0.44, 0.45, 0.47, 1.0)),
    ]:
        m = bpy.data.materials.new(nm); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        tc = nt.nodes.new("ShaderNodeTexCoord"); brk = nt.nodes.new("ShaderNodeTexBrick")
        brk.offset = 0.0 if key == "tile_floor" else 0.5
        brk.inputs["Color1"].default_value = col1; brk.inputs["Color2"].default_value = col2
        brk.inputs["Mortar"].default_value = mort; brk.inputs["Scale"].default_value = sc
        brk.inputs["Mortar Size"].default_value = 0.024; brk.inputs["Brick Width"].default_value = bw; brk.inputs["Row Height"].default_value = rh
        nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.20; bp.inputs["Distance"].default_value = 0.005
        nt.links.new(brk.outputs["Fac"], bp.inputs["Height"]); bsdf.inputs["Roughness"].default_value = 0.20; bsdf.inputs["Coat Weight"].default_value = 0.32
        nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"]); mats[key] = m

    # 5. Core Exterior & Interior Materials (incl. coursed landscape retaining block & emerald bankers glass!)
    mats["trim_white"]   = make_pbr("DZ_Trim_White", (0.90, 0.89, 0.86), rough=0.34)
    mats["limestone"]    = make_pbr("DZ_Limestone", (0.76, 0.72, 0.64), rough=0.68, noise=18.0, bump=0.06)
    m_st = bpy.data.materials.new("DZ_Retaining_Stone"); m_st.use_nodes = True
    nt = m_st.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord"); brk = nt.nodes.new("ShaderNodeTexBrick"); brk.offset = 0.5
    brk.inputs["Color1"].default_value = (0.34, 0.27, 0.20, 1.0); brk.inputs["Color2"].default_value = (0.22, 0.17, 0.12, 1.0)
    brk.inputs["Mortar"].default_value = (0.12, 0.10, 0.08, 1.0); brk.inputs["Scale"].default_value = 3.8
    brk.inputs["Mortar Size"].default_value = 0.030; brk.inputs["Brick Width"].default_value = 0.65; brk.inputs["Row Height"].default_value = 0.26
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.40; bp.inputs["Distance"].default_value = 0.015
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"]); bsdf.inputs["Roughness"].default_value = 0.86
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"]); mats["stone_wall"] = m_st
    mats["emerald_glass"] = make_pbr("DZ_Bankers_EmeraldGlass", (0.04, 0.34, 0.14), rough=0.14, coat=0.85, emit=0.55)
    mats["iron_black"]   = make_pbr("DZ_WroughtIron_Black", (0.055, 0.058, 0.062), rough=0.34, metal=0.82)
    mats["granite_blk"]  = make_pbr("DZ_Granite_Black", (0.04, 0.042, 0.046), rough=0.16, coat=0.55)
    mats["concrete"]     = make_pbr("DZ_Concrete_Walk", (0.64, 0.62, 0.58), rough=0.76, noise=16.0, bump=0.06)
    mats["asphalt"]      = make_pbr("DZ_Parking_Asphalt", (0.14, 0.145, 0.15), rough=0.86, noise=32.0, bump=0.10)
    mats["lawn"]         = make_pbr("DZ_Lawn_Turf", (0.12, 0.25, 0.075), rough=0.92, noise=12.0, bump=0.08)
    mats["gravel"]       = make_pbr("DZ_Gravel_Bed", (0.42, 0.38, 0.33), rough=0.88, noise=48.0, bump=0.18)
    mats["bark"]         = make_pbr("DZ_Tree_Bark", (0.20, 0.15, 0.11), rough=0.90, noise=22.0, bump=0.16)
    mats["leaf_green"]   = make_pbr("DZ_Leaf_Evergreen", (0.07, 0.20, 0.06), rough=0.55)
    mats["redbud_pink"]  = make_pbr("DZ_Redbud_Blossom", (0.68, 0.24, 0.46), rough=0.58)
    mats["drywall"]      = make_pbr("DZ_Drywall_Cream", (0.86, 0.84, 0.80), rough=0.78, noise=8.0, bump=0.02)
    mats["drywall_sage"] = make_pbr("DZ_Drywall_Sage", (0.66, 0.74, 0.66), rough=0.76)
    mats["ceil_white"]   = make_pbr("DZ_Ceiling_Plaster", (0.91, 0.90, 0.88), rough=0.80)
    mats["wood_floor"]   = make_pbr("DZ_Wood_OakFloor", (0.48, 0.33, 0.18), rough=0.34, coat=0.22, noise=18.0, bump=0.03)
    mats["oak"]          = make_pbr("DZ_Wood_Oak", (0.44, 0.28, 0.15), rough=0.38, noise=16.0, bump=0.03)
    mats["walnut"]       = make_pbr("DZ_Wood_Walnut", (0.22, 0.12, 0.065), rough=0.32, coat=0.18, noise=16.0, bump=0.03)
    mats["marble_wht"]   = make_pbr("DZ_Marble_Carrara", (0.90, 0.89, 0.87), rough=0.16, coat=0.45, noise=12.0)
    mats["porcelain"]    = make_pbr("DZ_Porcelain_White", (0.93, 0.93, 0.91), rough=0.12, coat=0.55)
    mats["stainless"]    = make_pbr("DZ_Stainless", (0.68, 0.70, 0.72), rough=0.26, metal=0.92)
    mats["chrome"]       = make_pbr("DZ_Chrome", (0.85, 0.86, 0.88), rough=0.10, metal=0.98)
    mats["mirror"]       = make_pbr("DZ_Mirror_Glass", (0.92, 0.94, 0.95), rough=0.02, metal=0.96)
    mats["brass"]        = make_pbr("DZ_Brass_Gold", (0.78, 0.60, 0.22), rough=0.20, metal=0.94)
    mats["dz_rose"]      = make_pbr("DZ_Fabric_Rose", (0.72, 0.26, 0.44), rough=0.78)
    mats["dz_blush"]     = make_pbr("DZ_Fabric_Blush", (0.86, 0.64, 0.72), rough=0.82)
    mats["dz_green"]     = make_pbr("DZ_Fabric_Emerald", (0.11, 0.34, 0.20), rough=0.78)
    mats["dz_sage"]      = make_pbr("DZ_Fabric_Sage", (0.44, 0.58, 0.48), rough=0.82)
    mats["fabric_cream"] = make_pbr("DZ_Fabric_Cream", (0.88, 0.86, 0.82), rough=0.84)
    mats["rug_rose"]     = make_pbr("DZ_Rug_Rose", (0.58, 0.24, 0.36), rough=0.94, noise=26.0, bump=0.10)
    mats["piano_black"]  = make_pbr("DZ_Piano_Black", (0.025, 0.025, 0.028), rough=0.08, coat=0.90)
    mats["led_warm"]     = make_pbr("DZ_Lamp_WarmGlow", (0.99, 0.94, 0.82), rough=0.20, emit=2.6)
    mats["hearth_glow"]  = make_pbr("DZ_Hearth_Embers", (0.96, 0.42, 0.08), rough=0.40, emit=3.4)

    # 6. Pack all 14 crisp 2x-supersampled RGBA textures
    for key, fname, rough, emit in [
        ("tex_monument",      "DZ_Monument_Sign_Tex.png",      0.22, 0.0),
        ("tex_welcome",       "DZ_Welcome_Sign_Tex.png",       0.42, 0.0),
        ("tex_crest",         "DZ_Limestone_Crest_Tex.png",    0.65, 0.0),
        ("tex_medallion",     "DZ_Floor_Medallion_Tex.png",    0.22, 0.0),
        ("tex_composite",     "DZ_Chapter_Composite_Tex.png",  0.32, 0.0),
        ("tex_heraldic",      "DZ_Heraldic_Crest_Tex.png",     0.34, 0.0),
        ("tex_banner",        "DZ_Ritual_Banner_Tex.png",      0.72, 0.0),
        ("tex_study",         "DZ_Study_Board_Tex.png",        0.30, 0.0),
        ("tex_dining",        "DZ_Dining_Art_Tex.png",         0.38, 0.0),
        ("tex_dining_campus", "DZ_Dining_Campus_Art_Tex.png",  0.38, 0.0),
        ("tex_sheet_music",   "DZ_Sheet_Music_Tex.png",        0.45, 0.0),
        ("tex_bedart",        "DZ_Bedroom_Art_Tex.png",        0.38, 0.0),
        ("tex_laptop",        "DZ_Laptop_Screen_Tex.png",      0.18, 0.95),
        ("tex_tv",            "DZ_TV_Screen_Tex.png",          0.18, 0.90),
    ]:
        img = bpy.data.images.load(str(TEX_DIR / fname), check_existing=True)
        img.pack()
        m = bpy.data.materials.new(f"DZ_Mat_{key}"); m.use_nodes = True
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
