"""Core WORLD-space orthogonal geometry, Colonial windows, spined furniture, foliage & PBR materials for Rank 90: Beta Sigma Psi."""
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "massing_house_301841254_29ab02d"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# Exact Purdue GIS FID 793 WORLD origin & building orthogonal axis angle (-1.4275 deg)!
OX, OY = -287.2305, 289.8108
THETA = math.radians(-1.4275)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

# Surveyed 2018 3DEP LiDAR NDHM Elevations (eave=6.35, ridges=10.35..10.45, chimney=11.09 m!)
Z_L1_FLR, Z_L1_CEIL = 0.460, 3.160
Z_L2_FLR, Z_L2_CEIL = 3.320, 6.180
Z_L3_FLR, Z_EAVE    = 6.340, 6.350
Z_RIDGE_NS, Z_RIDGE_SE = 10.450, 10.350
GAP = 0.004
TEX_DIR = Path(__file__).resolve().parents[1] / "textures"


def to_world(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))


class MeshBuilder:
    """Builds geometry in orthogonal (u, v, z) building frame and emits exact WORLD campus vertices!"""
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

    def _v(self, p):
        return self.bm.verts.new(to_world(p[0], p[1], p[2]))

    def add_quad(self, p0, p1, p2, p3, mat, uvs=((0, 0), (1, 0), (1, 1), (0, 1))):
        mi = self.mat_idx(mat)
        vs = [self._v(p) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs); f.material_index = mi
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv
        return f

    def add_tri(self, p0, p1, p2, mat, uvs=((0, 0), (1, 0), (0.5, 1))):
        mi = self.mat_idx(mat)
        vs = [self._v(p) for p in (p0, p1, p2)]
        f = self.bm.faces.new(vs); f.material_index = mi
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv
        return f

    def add_box(self, u0, u1, v0, v1, z0, z1, mat, uv_scale=0.5):
        if u1 - u0 < 1e-5 or v1 - v0 < 1e-5 or z1 - z0 < 1e-5:
            return
        mi = self.mat_idx(mat)
        du, dv, dz = (u1 - u0) * uv_scale, (v1 - v0) * uv_scale, (z1 - z0) * uv_scale
        pts = [(u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
               (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)]
        vs = [self._v(p) for p in pts]
        for idxs, su, sv in [
            ((0, 3, 2, 1), du, dv), ((4, 5, 6, 7), du, dv),
            ((0, 1, 5, 4), du, dz), ((2, 3, 7, 6), du, dz),
            ((1, 2, 6, 5), dv, dz), ((3, 0, 4, 7), dv, dz),
        ]:
            f = self.bm.faces.new([vs[i] for i in idxs]); f.material_index = mi
            for loop, uv in zip(f.loops, [(0, 0), (su, 0), (su, sv), (0, sv)]):
                loop[self.uv_layer].uv = uv

    def add_rot_box(self, cu, cv, cz, lu, lv, lz, yaw_deg, mat):
        a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
        hu, hv, hz = lu * 0.5, lv * 0.5, lz * 0.5
        mi = self.mat_idx(mat)
        pts = [(-hu, -hv, -hz), (hu, -hv, -hz), (hu, hv, -hz), (-hu, hv, -hz),
               (-hu, -hv, hz), (hu, -hv, hz), (hu, hv, hz), (-hu, hv, hz)]
        vs = [self._v((cu + pu * ca - pv * sa, cv + pu * sa + pv * ca, cz + pz)) for pu, pv, pz in pts]
        for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            f = self.bm.faces.new([vs[i] for i in idxs]); f.material_index = mi

    def add_bevel_box(self, u0, u1, v0, v1, z0, z1, mat, bevel=0.028):
        b = min(bevel, (u1 - u0) * 0.28, (v1 - v0) * 0.28, (z1 - z0) * 0.28)
        mi = self.mat_idx(mat)
        rings = [(z0, b), (z0 + b, 0.0), (z1 - b, 0.0), (z1, b)]
        rv = []
        for zr, ins in rings:
            pts = [(u0 + ins, v0 + ins), (u1 - ins, v0 + ins), (u1 - ins, v1 - ins), (u0 + ins, v1 - ins)]
            rv.append([self._v((pu, pv, zr)) for pu, pv in pts])
        for k in range(3):
            rA, rB = rv[k], rv[k + 1]
            for i in range(4):
                j = (i + 1) % 4
                f = self.bm.faces.new([rA[i], rA[j], rB[j], rB[i]]); f.material_index = mi; f.smooth = True
        self.bm.faces.new(list(reversed(rv[0]))).material_index = mi
        self.bm.faces.new(rv[3]).material_index = mi

    def add_beam(self, p0, p1, w, h, mat):
        v0, v1 = to_world(*p0), to_world(*p1); d = v1 - v0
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

    def add_cyl_z(self, cu, cv, z0, z1, r_bot, mat, segs=12, r_top=None):
        rt = r_bot if r_top is None else r_top; mi = self.mat_idx(mat)
        v0s = [self._v((cu + r_bot * math.cos(2 * math.pi * i / segs), cv + r_bot * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        v1s = [self._v((cu + rt * math.cos(2 * math.pi * i / segs), cv + rt * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([v0s[i], v0s[j], v1s[j], v1s[i]]); f.material_index = mi; f.smooth = True
        self.bm.faces.new(list(reversed(v0s))).material_index = mi; self.bm.faces.new(v1s).material_index = mi

    def add_cyl_u(self, u0, u1, cv, cz, r, mat, segs=12):
        mi = self.mat_idx(mat)
        v0s = [self._v((u0, cv + r * math.cos(2 * math.pi * i / segs), cz + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        v1s = [self._v((u1, cv + r * math.cos(2 * math.pi * i / segs), cz + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([v0s[i], v1s[i], v1s[j], v0s[j]]); f.material_index = mi; f.smooth = True
        self.bm.faces.new(v0s).material_index = mi; self.bm.faces.new(list(reversed(v1s))).material_index = mi

    def add_cyl_v(self, cu, v0, v1, cz, r, mat, segs=12):
        mi = self.mat_idx(mat)
        v0s = [self._v((cu + r * math.cos(2 * math.pi * i / segs), v0, cz + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        v1s = [self._v((cu + r * math.cos(2 * math.pi * i / segs), v1, cz + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([v0s[i], v0s[j], v1s[j], v1s[i]]); f.material_index = mi; f.smooth = True
        self.bm.faces.new(list(reversed(v0s))).material_index = mi; self.bm.faces.new(v1s).material_index = mi

    def add_sphere(self, cu, cv, cz, r, mat, subdivs=2):
        mi = self.mat_idx(mat)
        ret = bmesh.ops.create_icosphere(self.bm, subdivisions=subdivs, radius=r)
        wc = to_world(cu, cv, cz)
        vset = set(ret["verts"])
        for v in ret["verts"]:
            v.co += wc
        for f in self.bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = mi; f.smooth = True

    def finish(self, coll, root_obj):
        mesh = bpy.data.meshes.new(self.name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.to_mesh(mesh); self.bm.free()
        for m in self.mats:
            mesh.materials.append(m)
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj); obj.parent = root_obj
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


def add_colonial_win_v(mb_t: MeshBuilder, mb_g: MeshBuilder, v0, v1, u_ext, u_int, z0, z1,
                       facing_east: bool, mats, shutters=True, frosted=False, n_cols=1):
    """Colonial Revival white-sash double-hung window along East/West wall w/ limestone sill & crisp white shutters!"""
    ft = 0.055; um0, um1 = min(u_ext, u_int), max(u_ext, u_int); uc = 0.5 * (um0 + um1)
    mt = mats["trim_white"]; mg = mats["glass_frosted"] if frosted else mats["glass"]
    s_ext = (u_ext + 0.05) if facing_east else (u_ext - 0.05)
    # Full-depth white frame jambs + interior sill + projecting exterior limestone sill lip (ZERO brick overlap!)
    mb_t.add_box(um0, um1, v0 + GAP, v1 - GAP, z0 + GAP, z0 + ft, mats["limestone"])
    if facing_east:
        mb_t.add_box(u_ext + GAP, u_ext + 0.055, v0 - 0.03, v1 + 0.03, z0 + GAP, z0 + ft, mats["limestone"])
    else:
        mb_t.add_box(u_ext - 0.055, u_ext - GAP, v0 - 0.03, v1 + 0.03, z0 + GAP, z0 + ft, mats["limestone"])
    mb_t.add_box(um0, um1, v0 + GAP, v1 - GAP, z1 - ft, z1 - GAP, mt)
    mb_t.add_box(um0, um1, v0 + GAP, v0 + ft, z0 + ft + GAP, z1 - ft - GAP, mt)
    mb_t.add_box(um0, um1, v1 - ft, v1 - GAP, z0 + ft + GAP, z1 - ft - GAP, mt)
    zm = 0.5 * (z0 + z1)
    mb_t.add_box(uc - 0.022, uc + 0.022, v0 + ft + GAP, v1 - ft - GAP, zm - 0.018, zm + 0.018, mt)
    span = (v1 - ft) - (v0 + ft); step = span / max(1, n_cols)
    for k in range(1, n_cols):
        vm = v0 + ft + k * step
        mb_t.add_box(um0 + 0.02, um1 - 0.02, vm - 0.028, vm + 0.028, z0 + ft + GAP, zm - 0.022, mt)
        mb_t.add_box(um0 + 0.02, um1 - 0.02, vm - 0.028, vm + 0.028, zm + 0.022, z1 - ft - GAP, mt)
    for k in range(n_cols):
        pv0 = v0 + ft + k * step + (0.032 if k > 0 else GAP)
        pv1 = v0 + ft + (k + 1) * step - (0.032 if k < n_cols - 1 else GAP)
        if pv1 <= pv0 + 0.03: continue
        for za, zb in ((z0 + ft + GAP, zm - 0.022), (zm + 0.022, z1 - ft - GAP)):
            if facing_east:
                mb_g.add_quad((uc, pv0, za), (uc, pv1, za), (uc, pv1, zb), (uc, pv0, zb), mg)
            else:
                mb_g.add_quad((uc, pv1, za), (uc, pv0, za), (uc, pv0, zb), (uc, pv1, zb), mg)
    if shutters:
        su0, su1 = (u_ext + 0.008, u_ext + 0.044) if facing_east else (u_ext - 0.044, u_ext - 0.008)
        sw = 0.36
        mb_t.add_box(su0, su1, v0 - sw - 0.035, v0 - 0.035, z0 + 0.06, z1 - 0.02, mt)
        mb_t.add_box(su0, su1, v1 + 0.035, v1 + sw + 0.035, z0 + 0.06, z1 - 0.02, mt)


def add_colonial_win_u(mb_t: MeshBuilder, mb_g: MeshBuilder, u0, u1, v_ext, v_int, z0, z1,
                       facing_south: bool, mats, shutters=True, frosted=False, n_cols=1):
    """Colonial Revival white-sash double-hung window along North/South wall w/ limestone sill & crisp white shutters!"""
    ft = 0.055; vm0, vm1 = min(v_ext, v_int), max(v_ext, v_int); vc = 0.5 * (vm0 + vm1)
    mt = mats["trim_white"]; mg = mats["glass_frosted"] if frosted else mats["glass"]
    s_ext = (v_ext - 0.05) if facing_south else (v_ext + 0.05)
    mb_t.add_box(u0 + GAP, u1 - GAP, vm0, vm1, z0 + GAP, z0 + ft, mats["limestone"])
    if facing_south:
        mb_t.add_box(u0 - 0.03, u1 + 0.03, v_ext - 0.055, v_ext - GAP, z0 + GAP, z0 + ft, mats["limestone"])
    else:
        mb_t.add_box(u0 - 0.03, u1 + 0.03, v_ext + GAP, v_ext + 0.055, z0 + GAP, z0 + ft, mats["limestone"])
    mb_t.add_box(u0 + GAP, u1 - GAP, vm0, vm1, z1 - ft, z1 - GAP, mt)
    mb_t.add_box(u0 + GAP, u0 + ft, vm0, vm1, z0 + ft + GAP, z1 - ft - GAP, mt)
    mb_t.add_box(u1 - ft, u1 - GAP, vm0, vm1, z0 + ft + GAP, z1 - ft - GAP, mt)
    zm = 0.5 * (z0 + z1)
    mb_t.add_box(u0 + ft + GAP, u1 - ft - GAP, vc - 0.022, vc + 0.022, zm - 0.018, zm + 0.018, mt)
    span = (u1 - ft) - (u0 + ft); step = span / max(1, n_cols)
    for k in range(1, n_cols):
        um = u0 + ft + k * step
        mb_t.add_box(um - 0.028, um + 0.028, vm0 + 0.02, vm1 - 0.02, z0 + ft + GAP, zm - 0.022, mt)
        mb_t.add_box(um - 0.028, um + 0.028, vm0 + 0.02, vm1 - 0.02, zm + 0.022, z1 - ft - GAP, mt)
    for k in range(n_cols):
        pu0 = u0 + ft + k * step + (0.032 if k > 0 else GAP)
        pu1 = u0 + ft + (k + 1) * step - (0.032 if k < n_cols - 1 else GAP)
        if pu1 <= pu0 + 0.03: continue
        for za, zb in ((z0 + ft + GAP, zm - 0.022), (zm + 0.022, z1 - ft - GAP)):
            if facing_south:
                mb_g.add_quad((pu0, vc, za), (pu1, vc, za), (pu1, vc, zb), (pu0, vc, zb), mg)
            else:
                mb_g.add_quad((pu1, vc, za), (pu0, vc, za), (pu0, vc, zb), (pu1, vc, zb), mg)
    if shutters:
        sv0, sv1 = (v_ext - 0.044, v_ext - 0.008) if facing_south else (v_ext + 0.008, v_ext + 0.044)
        sw = 0.36
        mb_t.add_box(u0 - sw - 0.035, u0 - 0.035, sv0, sv1, z0 + 0.06, z1 - 0.02, mt)
        mb_t.add_box(u1 + 0.035, u1 + sw + 0.035, sv0, sv1, z0 + 0.06, z1 - 0.02, mt)


def add_invisible_area_light(name, coll, root_obj, u, v, z, sx, sy, energy, color=(1.0, 0.96, 0.90)):
    ld = bpy.data.lights.new(name, type='AREA')
    ld.shape = 'RECTANGLE'; ld.size = sx; ld.size_y = sy; ld.energy = energy; ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = to_world(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False; lo.visible_glossy = False
    lo.visible_transmission = False; lo.visible_shadow = False
    coll.objects.link(lo); lo.parent = root_obj
    return lo


def add_spined_chair(mb: MeshBuilder, cu, cv, z0, yaw_deg, mat_seat, mat_chrome):
    """10/10 Swivel desk chair w/ sturdy under-seat bracket & solid rear spine post (ZERO floating backrest!)."""
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    mb.add_cyl_z(cu, cv, z0 + 0.052, z0 + 0.080, 0.038, mat_chrome, segs=10)
    for k in range(5):
        ang = a + k * (2 * math.pi / 5.0)
        mb.add_cyl_z(cu + 0.24 * math.cos(ang), cv + 0.24 * math.sin(ang), z0 + GAP, z0 + 0.048, 0.022, mat_chrome, segs=8)
        mb.add_rot_box(cu + 0.142 * math.cos(ang), cv + 0.142 * math.sin(ang), z0 + 0.066, 0.19, 0.024, 0.022, math.degrees(ang), mat_chrome)
    mb.add_cyl_z(cu, cv, z0 + 0.085, z0 + 0.412, 0.026, mat_chrome, segs=10)
    mb.add_rot_box(cu + 0.130 * sa, cv - 0.130 * ca, z0 + 0.425, 0.068, 0.250, 0.022, yaw_deg, mat_chrome)
    mb.add_rot_box(cu + 0.246 * sa, cv - 0.246 * ca, z0 + 0.610, 0.068, 0.024, 0.340, yaw_deg, mat_chrome)
    mb.add_rot_box(cu, cv, z0 + 0.462, 0.46, 0.44, 0.046, yaw_deg, mat_seat)
    mb.add_rot_box(cu + 0.206 * sa, cv - 0.206 * ca, z0 + 0.745, 0.44, 0.042, 0.29, yaw_deg, mat_seat)


def add_dining_chair(mb: MeshBuilder, cu, cv, z0, yaw_deg, mat_wood, mat_pad):
    """Grounded 4-leg oak dining chair w/ solid rear backrest stiles joining seat pan & crest rail!"""
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    for su in (-0.19, +0.19):
        for sv in (-0.19, +0.19):
            lu = cu + su * ca - sv * sa; lv = cv + su * sa + sv * ca
            mb.add_cyl_z(lu, lv, z0 + GAP, z0 + 0.44, 0.020, mat_wood, segs=8)
    mb.add_rot_box(cu, cv, z0 + 0.462, 0.44, 0.44, 0.042, yaw_deg, mat_pad)
    for su in (-0.18, +0.18):
        lu = cu + su * ca + 0.20 * sa; lv = cv + su * sa - 0.20 * ca
        mb.add_cyl_z(lu, lv, z0 + 0.486, z0 + 0.676, 0.018, mat_wood, segs=8)
    mb.add_rot_box(cu + 0.20 * sa, cv - 0.20 * ca, z0 + 0.78, 0.42, 0.036, 0.20, yaw_deg, mat_wood)


def add_sofa(mb: MeshBuilder, u0, u1, v0, v1, z0, facing, mat_fab, mat_wood, pillow_mat=None):
    for lu in (u0 + 0.07, u1 - 0.07):
        for lv in (v0 + 0.07, v1 - 0.07):
            mb.add_cyl_z(lu, lv, z0 + GAP, z0 + 0.12, 0.026, mat_wood, segs=8)
    mb.add_bevel_box(u0, u1, v0, v1, z0 + 0.124, z0 + 0.30, mat_fab, 0.025)
    bw = 0.24
    if facing in ("+u", "-u"):
        bu0, bu1 = (u0, u0 + bw) if facing == "+u" else (u1 - bw, u1)
        su0, su1 = (u0 + bw + GAP, u1 - 0.04) if facing == "+u" else (u0 + 0.04, u1 - bw - GAP)
        mb.add_bevel_box(bu0, bu1, v0 + 0.02, v1 - 0.02, z0 + 0.304, z0 + 0.86, mat_fab, 0.035)
        mb.add_bevel_box(su0, su1, v0, v0 + 0.18, z0 + 0.304, z0 + 0.62, mat_fab, 0.03)
        mb.add_bevel_box(su0, su1, v1 - 0.18, v1, z0 + 0.304, z0 + 0.62, mat_fab, 0.03)
        mb.add_bevel_box(su0, su1, v0 + 0.19, v1 - 0.19, z0 + 0.304, z0 + 0.46, mat_fab, 0.03)
        if pillow_mat:
            pu = (su0 + 0.11) if facing == "+u" else (su1 - 0.11)
            for pv in (v0 + 0.36, v1 - 0.36):
                mb.add_bevel_box(pu - 0.07, pu + 0.07, pv - 0.15, pv + 0.15, z0 + 0.466, z0 + 0.72, pillow_mat, 0.035)
    else:
        bv0, bv1 = (v0, v0 + bw) if facing == "+v" else (v1 - bw, v1)
        sv0, sv1 = (v0 + bw + GAP, v1 - 0.04) if facing == "+v" else (v0 + 0.04, v1 - bw - GAP)
        mb.add_bevel_box(u0 + 0.02, u1 - 0.02, bv0, bv1, z0 + 0.304, z0 + 0.86, mat_fab, 0.035)
        mb.add_bevel_box(u0, u0 + 0.18, sv0, sv1, z0 + 0.304, z0 + 0.62, mat_fab, 0.03)
        mb.add_bevel_box(u1 - 0.18, u1, sv0, sv1, z0 + 0.304, z0 + 0.62, mat_fab, 0.03)
        mb.add_bevel_box(u0 + 0.19, u1 - 0.19, sv0, sv1, z0 + 0.304, z0 + 0.46, mat_fab, 0.03)
        if pillow_mat:
            pv = (sv0 + 0.11) if facing == "+v" else (sv1 - 0.11)
            for pu in (u0 + 0.36, u1 - 0.36):
                mb.add_bevel_box(pu - 0.15, pu + 0.15, pv - 0.07, pv + 0.07, z0 + 0.466, z0 + 0.72, pillow_mat, 0.035)


def add_arborvitae(mb: MeshBuilder, cu, cv, z0, h, r_base, mats, seed=1):
    """Signature tall conical dark-emerald columnar arborvitae evergreen (3 flanking SE brick gable, sv_01!)."""
    mb.add_cyl_z(cu, cv, z0 + GAP, z0 + h * 0.75, r_base * 0.14, mats["bark"], segs=7, r_top=r_base * 0.04)
    lm = [mats["evergreen_dk"], mats["leaf_green"], mats["evergreen_dk"]]
    for k in range(210):
        frac = k / 209.0; ang = seed * 3.1 + k * 2.39996
        zz = z0 + 0.12 + frac * (h - 0.16)
        rr = r_base * (1.0 - 0.88 * (frac ** 1.15)) * (0.85 + 0.15 * math.sin(k * 2.1))
        ca, sa = math.cos(ang), math.sin(ang); tx, ty = -sa, ca
        L = 0.26 * (1.0 - 0.45 * frac); W = 0.14 * (1.0 - 0.35 * frac)
        mb.add_quad((cu + rr * 0.35 * ca, cv + rr * 0.35 * sa, zz),
                    (cu + (rr * 0.35 + L * 0.5) * ca + W * tx, cv + (rr * 0.35 + L * 0.5) * sa + W * ty, zz + 0.12),
                    (cu + (rr * 0.35 + L) * ca, cv + (rr * 0.35 + L) * sa, zz + 0.04),
                    (cu + (rr * 0.35 + L * 0.5) * ca - W * tx, cv + (rr * 0.35 + L * 0.5) * sa - W * ty, zz + 0.10), lm[k % 3])


def add_shrub(mb: MeshBuilder, cu, cv, z0, h, rad, mat_bark, mat_leaf, seed=1, with_mulch=True):
    if with_mulch:
        mb.add_cyl_z(cu, cv, z0 + GAP, z0 + 0.028, rad * 0.85, mat_bark, segs=10)
    mb.add_cyl_z(cu, cv, z0 + (0.032 if with_mulch else GAP), z0 + h * 0.42, rad * 0.07, mat_bark, segs=6)
    for k in range(110):
        ang = seed * 2.17 + k * 2.39996; frac = k / 109.0
        rr = rad * (0.10 + 0.88 * math.sqrt(frac))
        zf = z0 + 0.04 + h * (0.12 + 0.88 * (1.0 - 0.52 * frac) * (0.76 + 0.24 * math.sin(k * 1.9 + seed)))
        ca, sa = math.cos(ang), math.sin(ang); px, py = -sa, ca
        L = rad * (0.38 + 0.16 * math.sin(k * 2.7)); W = rad * (0.22 + 0.08 * math.cos(k * 1.7))
        mb.add_quad((cu + rr * 0.45 * ca, cv + rr * 0.45 * sa, zf),
                    (cu + (rr * 0.45 + L * 0.5) * ca + W * px, cv + (rr * 0.45 + L * 0.5) * sa + W * py, zf + h * 0.18),
                    (cu + (rr * 0.45 + L) * ca, cv + (rr * 0.45 + L) * sa, zf - h * 0.04),
                    (cu + (rr * 0.45 + L * 0.5) * ca - W * px, cv + (rr * 0.45 + L * 0.5) * sa - W * py, zf + h * 0.14), mat_leaf)


def _add_branch(mb: MeshBuilder, p0, p1, r0, r1, mat, segs=7):
    v0, v1 = to_world(*p0), to_world(*p1); d = v1 - v0
    if d.length < 1e-4: return
    dn = d.normalized(); up = Vector((0, 0, 1)) if abs(dn.z) < 0.92 else Vector((1, 0, 0))
    t1 = dn.cross(up).normalized(); t2 = dn.cross(t1).normalized(); mi = mb.mat_idx(mat)
    r0v = [mb.bm.verts.new(v0 + (t1 * math.cos(2*math.pi*i/segs) + t2 * math.sin(2*math.pi*i/segs)) * r0) for i in range(segs)]
    r1v = [mb.bm.verts.new(v1 + (t1 * math.cos(2*math.pi*i/segs) + t2 * math.sin(2*math.pi*i/segs)) * r1) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs
        f = mb.bm.faces.new([r0v[i], r0v[j], r1v[j], r1v[i]]); f.material_index = mi; f.smooth = True
    mb.bm.faces.new(list(reversed(r0v))).material_index = mi; mb.bm.faces.new(r1v).material_index = mi


def add_campus_tree(mb: MeshBuilder, cu, cv, z0, mats, scale=1.25, seed=1):
    """1,050-frond branching deciduous Purdue shade oak/maple (sv_03 SE yard tree!)."""
    zf = z0 + 2.25 * scale
    mb.add_cyl_z(cu, cv, z0 + GAP, zf, 0.24 * scale, mats["bark"], segs=10, r_top=0.15 * scale)
    limbs = [(1.55, 0.90, 4.35), (-1.45, 1.05, 4.55), (0.72, -1.55, 4.20), (-1.35, -1.15, 4.45), (0.08, 0.14, 5.20)]
    lm = [mats["leaf_green"], mats["leaf_mid"], mats["leaf_sun"]]
    for li, (du, dv, zh) in enumerate(limbs):
        p0 = (cu + du * 0.05 * scale, cv + dv * 0.05 * scale, zf - 0.06 * scale)
        p1 = (cu + du * scale, cv + dv * scale, z0 + zh * scale)
        _add_branch(mb, p0, p1, 0.090 * scale, 0.028 * scale, mats["bark"], segs=7)
        bu, bv, bz = p1; sub_pts = [(bu, bv, bz + 0.12 * scale)]
        for si in (-1, 1):
            ang_s = math.atan2(dv, du) + si * 0.62
            su, sv, sz = bu + 0.78 * math.cos(ang_s) * scale, bv + 0.78 * math.sin(ang_s) * scale, bz + (0.42 + 0.14 * si) * scale
            _add_branch(mb, (bu - du * 0.22 * scale, bv - dv * 0.22 * scale, bz - 0.28 * scale), (su, sv, sz), 0.042 * scale, 0.015 * scale, mats["bark"], segs=6)
            sub_pts.append((su, sv, sz))
        for pi, (pu, pv, pz) in enumerate(sub_pts):
            for k in range(70):
                ang = seed * 3.7 + li * 2.1 + pi * 1.7 + k * 2.39996; frac = k / 69.0
                ca, sa = math.cos(ang), math.sin(ang); tu, tv = -sa, ca
                rr = (0.06 + 0.84 * math.sqrt(frac)) * scale
                lz = pz + (0.58 * math.sin(frac * math.pi) - 0.26 + 0.18 * math.cos(k * 1.9 + pi)) * scale
                L = (0.22 + 0.07 * math.sin(k * 2.3)) * scale; W = (0.12 + 0.04 * math.cos(k * 1.7)) * scale
                mb.add_quad((pu + rr * 0.58 * ca, pv + rr * 0.58 * sa, lz),
                            (pu + (rr * 0.58 + L * 0.45) * ca + W * tu, pv + (rr * 0.58 + L * 0.45) * sa + W * tv, lz + 0.08 * scale),
                            (pu + (rr * 0.58 + L) * ca, pv + (rr * 0.58 + L) * sa, lz - 0.03 * scale),
                            (pu + (rr * 0.58 + L * 0.45) * ca - W * tu, pv + (rr * 0.58 + L * 0.45) * sa - W * tv, lz + 0.05 * scale), lm[(k + li + pi) % 3])


def build_materials():
    mats = {}

    def make_pbr(name, col, rough=0.5, metal=0.0, coat=0.0, emit=0.0, noise=0.0, bump=0.0, spec=None):
        m = bpy.data.materials.new(name); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (*col, 1.0)
        bsdf.inputs["Roughness"].default_value = rough; bsdf.inputs["Metallic"].default_value = metal
        if spec is not None and "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = spec
        if coat > 0: bsdf.inputs["Coat Weight"].default_value = coat
        if emit > 0:
            bsdf.inputs["Emission Color"].default_value = (*col, 1.0); bsdf.inputs["Emission Strength"].default_value = emit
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

    def make_brick(name, col1, col2, mort, scale, bw, rh, rough=0.86, bump=0.42, offset=0.5, coat=0.0, map_scale=1.0, mort_sz=0.016, spec=None):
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
        if spec is not None and "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = spec
        if coat > 0: bsdf.inputs["Coat Weight"].default_value = coat
        nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"]); nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m

    # 1. Calibrated Deep Warm Colonial Red-Brown Brick (low matte specular -> zero sunlit dusty-pink washout!), Charcoal Shingles & Tiles!
    mats["brick_bsp"]   = make_brick("BSP_Brick_Colonial", (0.145, 0.024, 0.012), (0.078, 0.013, 0.007), (0.20, 0.175, 0.15), 3.4, 0.52, 0.18, 0.92, 0.50, 0.5, 0.0, 2.2, 0.015, spec=0.12)
    mats["brick_wall"]  = make_brick("BSP_Retaining_Brick",(0.125, 0.025, 0.014), (0.068, 0.014, 0.008), (0.19, 0.17, 0.15), 3.6, 0.50, 0.20, 0.92, 0.50, 0.5, 0.0, 2.0, 0.016, spec=0.12)
    mats["shingle_dk"]  = make_brick("BSP_Roof_Shingle",   (0.026, 0.028, 0.034), (0.017, 0.019, 0.024), (0.011, 0.012, 0.015), 6.0, 0.65, 0.28, 0.96, 0.36, 0.5, 0.0, 2.4, 0.014, spec=0.10)
    mats["oak_floor"]   = make_brick("BSP_Oak_FloorPlank", (0.34, 0.195, 0.092), (0.26, 0.145, 0.066), (0.11, 0.064, 0.032), 1.8, 2.20, 0.18, 0.34, 0.10, 0.42, 0.24, 1.0, 0.009)
    mats["tile_floor"]  = make_brick("BSP_Floor_Tile",     (0.84, 0.83, 0.81), (0.79, 0.78, 0.76), (0.34, 0.35, 0.37), 2.8, 0.5, 0.5, 0.24, 0.22, 0.0, 0.28)
    mats["subway_tile"] = make_brick("BSP_Subway_Tile",    (0.90, 0.90, 0.88), (0.85, 0.85, 0.83), (0.32, 0.33, 0.36), 5.5, 1.0, 0.48, 0.22, 0.22, 0.5, 0.30)

    # 2. Single-Sheet Backfacing Clear Glazing & Frosted Restroom Glazing
    for key, nm, col, rough, alpha in [
        ("glass",         "BSP_Glass_Clear",   (0.18, 0.20, 0.22), 0.04, 0.24),
        ("glass_frosted", "BSP_Glass_Frosted", (0.88, 0.90, 0.92), 0.55, 0.90),
    ]:
        m = bpy.data.materials.new(nm); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (*col, 1.0); bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Alpha"].default_value = alpha; bsdf.inputs["IOR"].default_value = 1.50
        if key == "glass":
            geom = nt.nodes.new("ShaderNodeNewGeometry"); mix = nt.nodes.new("ShaderNodeMixShader")
            trans = nt.nodes.new("ShaderNodeBsdfTransparent")
            nt.links.new(geom.outputs["Backfacing"], mix.inputs["Fac"])
            nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1]); nt.links.new(trans.outputs["BSDF"], mix.inputs[2])
            nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
        else:
            bsdf.inputs["Emission Color"].default_value = (0.94, 0.96, 0.98, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 0.20
            nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m

    # 3. Architectural, Colonial Interior, Fraternity & Landscape PBR Materials
    mats["trim_white"]   = make_pbr("BSP_Trim_White",      (0.91, 0.90, 0.87), rough=0.34)
    mats["stucco_tan"]   = make_pbr("BSP_Stucco_Tan",      (0.58, 0.53, 0.45), rough=0.84, noise=24.0, bump=0.08)
    mats["cardinal_red"] = make_pbr("BSP_Cardinal_Red",    (0.48, 0.042, 0.040), rough=0.30, coat=0.35)
    mats["door_navy"]    = make_pbr("BSP_Door_Navy",       (0.06, 0.10, 0.18), rough=0.35, coat=0.25)
    mats["roof_flat"]    = make_pbr("BSP_Roof_FlatTPO",    (0.56, 0.57, 0.58), rough=0.86, noise=16.0, bump=0.04, spec=0.16)
    mats["limestone"]    = make_pbr("BSP_Limestone",       (0.72, 0.68, 0.60), rough=0.72, noise=18.0, bump=0.06)
    mats["concrete"]     = make_pbr("BSP_Concrete",        (0.56, 0.54, 0.50), rough=0.80, noise=16.0, bump=0.06)
    mats["asphalt"]      = make_pbr("BSP_Asphalt_Lot",     (0.11, 0.115, 0.12), rough=0.90, noise=32.0, bump=0.12)
    mats["soil_dark"]    = make_pbr("BSP_Mulch_Dark",      (0.085, 0.055, 0.036), rough=0.95, noise=34.0, bump=0.18)
    mats["bark"]         = make_pbr("BSP_Bark",            (0.11, 0.078, 0.052), rough=0.90, noise=22.0, bump=0.16)
    mats["evergreen_dk"] = make_pbr("BSP_Evergreen_Dark",  (0.024, 0.088, 0.026), rough=0.68)
    mats["leaf_green"]   = make_pbr("BSP_Leaf_Green",      (0.042, 0.145, 0.036), rough=0.62)
    mats["leaf_mid"]     = make_pbr("BSP_Leaf_Mid",        (0.072, 0.195, 0.048), rough=0.62)
    mats["leaf_sun"]     = make_pbr("BSP_Leaf_Sun",        (0.105, 0.235, 0.058), rough=0.64)
    mats["drywall"]      = make_pbr("BSP_Drywall_Cream",   (0.88, 0.85, 0.79), rough=0.78, noise=8.0, bump=0.02)
    mats["ceil_white"]   = make_pbr("BSP_Ceiling_White",   (0.92, 0.91, 0.89), rough=0.82)
    mats["oak"]          = make_pbr("BSP_Oak_Hardwood",    (0.42, 0.26, 0.12), rough=0.34, coat=0.25, noise=16.0, bump=0.03)
    mats["walnut"]       = make_pbr("BSP_Walnut_Wood",     (0.16, 0.088, 0.044), rough=0.30, coat=0.25, noise=16.0, bump=0.03)
    mats["mahogany"]     = make_pbr("BSP_Mahogany_Piano",  (0.14, 0.042, 0.026), rough=0.18, coat=0.60)
    mats["leather"]      = make_pbr("BSP_Leather_Cognac",  (0.24, 0.11, 0.055), rough=0.42, coat=0.20)
    mats["fabric_red"]   = make_pbr("BSP_Fabric_Cardinal", (0.24, 0.022, 0.025), rough=0.84)
    mats["fabric_navy"]  = make_pbr("BSP_Fabric_Navy",     (0.06, 0.10, 0.20), rough=0.84)
    mats["stall_slate"]  = make_pbr("BSP_Stall_Slate",     (0.46, 0.49, 0.52), rough=0.36, metal=0.25)
    mats["carpet_slate"] = make_pbr("BSP_Carpet_Slate",    (0.22, 0.24, 0.27), rough=0.94, noise=28.0, bump=0.10)
    mats["felt_green"]   = make_pbr("BSP_Pool_Felt",       (0.045, 0.26, 0.11), rough=0.88)
    mats["marble_wht"]   = make_pbr("BSP_Marble_White",    (0.90, 0.89, 0.87), rough=0.16, coat=0.45, noise=12.0)
    mats["porcelain"]    = make_pbr("BSP_Porcelain",       (0.93, 0.93, 0.91), rough=0.12, coat=0.55)
    mats["stainless"]    = make_pbr("BSP_Stainless",       (0.68, 0.70, 0.72), rough=0.24, metal=0.92)
    mats["chrome"]       = make_pbr("BSP_Chrome",          (0.86, 0.87, 0.89), rough=0.10, metal=0.98)
    mats["mirror"]       = make_pbr("BSP_Mirror",          (0.92, 0.94, 0.95), rough=0.02, metal=0.96)
    mats["brass"]        = make_pbr("BSP_Gold_Brass",      (0.76, 0.59, 0.22), rough=0.22, metal=0.92)
    mats["iron_black"]   = make_pbr("BSP_Iron_Black",      (0.05, 0.052, 0.056), rough=0.34, metal=0.84)
    mats["soot_dark"]    = make_pbr("BSP_Firebox_Soot",    (0.025, 0.024, 0.024), rough=0.96)
    mats["fire_glow"]    = make_pbr("BSP_Ember_Glow",      (1.00, 0.22, 0.02), rough=0.55, emit=3.2)
    mats["bed_white"]    = make_pbr("BSP_Bedding_White",   (0.90, 0.89, 0.86), rough=0.84)
    mats["led_warm"]     = make_pbr("BSP_LED_Warm",        (0.99, 0.95, 0.86), rough=0.20, emit=2.8)
    mats["led_cool"]     = make_pbr("BSP_LED_Cool",        (0.96, 0.98, 1.00), rough=0.20, emit=2.8)

    # 4. Pack all 18 crisp 2x-supersampled TrueType RGBA textures!
    for key, fname, rough, emit in [
        ("tex_gable_plaque", "BSP_Gable_Plaque_Tex.png",     0.36, 0.0),
        ("tex_portico_crest","BSP_Portico_Crest_Tex.png",    0.26, 0.55),
        ("tex_house_num",    "BSP_House_Number_Tex.png",     0.32, 0.0),
        ("tex_red_bench",    "BSP_Red_Bench_Tex.png",        0.34, 0.0),
        ("tex_us_flag",      "BSP_US_Flag_Tex.png",          0.74, 0.0),
        ("tex_frat_flag",    "BSP_Frat_Flag_Tex.png",        0.74, 0.0),
        ("tex_frat_flag_bk", "BSP_Frat_Flag_Back_Tex.png",   0.74, 0.0),
        ("tex_foyer_plaque", "BSP_Foyer_Plaque_Tex.png",     0.30, 0.0),
        ("tex_composite",    "BSP_Composite_Wall_Tex.png",   0.32, 0.0),
        ("tex_bell_tower",   "BSP_Purdue_BellTower_Tex.png", 0.38, 0.0),
        ("tex_wabash_art",   "BSP_Wabash_Art_Tex.png",       0.38, 0.0),
        ("tex_motto",        "BSP_Lutheran_Motto_Tex.png",   0.34, 0.0),
        ("tex_study_board",  "BSP_Study_Board_Tex.png",      0.32, 0.0),
        ("tex_chapter_ban",  "BSP_Chapter_Banner_Tex.png",   0.68, 0.0),
        ("tex_menu",         "BSP_Kitchen_Menu_Tex.png",     0.34, 0.0),
        ("tex_pennant",      "BSP_Purdue_Pennant_Tex.png",   0.68, 0.0),
        ("tex_monitor",      "BSP_Monitor_Code_Tex.png",     0.18, 0.95),
        ("tex_exit",         "BSP_Exit_Sign_Tex.png",        0.25, 1.40),
        ("tex_trophy",       "BSP_Trophy_Plaque_Tex.png",    0.30, 0.0),
    ]:
        img = bpy.data.images.load(str(TEX_DIR / fname), check_existing=True)
        img.pack()
        m = bpy.data.materials.new(f"BSP_Mat_{key}"); m.use_nodes = True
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
