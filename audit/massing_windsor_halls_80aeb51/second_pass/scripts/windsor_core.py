"""Core LOCAL-space Frame geometry, Walter Scholer Tudor fenestration, furniture, foliage & PBR materials for Rank 102: Windsor Halls."""
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "massing_windsor_halls_80aeb51"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
PLACEMENT_XY = (-617.8, -96.6)
GAP = 0.005
TEX_DIR = Path(__file__).resolve().parents[1] / "textures"


class Frame:
    """2D rigid local frame (ox, oy, yaw_deg) mapping wing (u, v, z) -> asset-local (x, y, z)."""
    def __init__(self, ox: float = 0.0, oy: float = 0.0, yaw_deg: float = 0.0):
        self.ox, self.oy, self.yaw_deg = ox, oy, yaw_deg
        a = math.radians(yaw_deg)
        self.c, self.s = math.cos(a), math.sin(a)

    def pt(self, u: float, v: float, z: float = 0.0) -> Vector:
        return Vector((self.ox + u * self.c - v * self.s, self.oy + u * self.s + v * self.c, z))

    def child(self, du: float, dv: float, dyaw_deg: float) -> "Frame":
        p = self.pt(du, dv, 0.0)
        return Frame(p.x, p.y, self.yaw_deg + dyaw_deg)


IDENTITY = Frame(0.0, 0.0, 0.0)


class MeshBuilder:
    """Builds geometry in local asset meters via optional Frame transforms, guaranteeing clean UVs and welded solids."""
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

    def _v(self, p, fr: Frame = IDENTITY):
        return self.bm.verts.new(fr.pt(p[0], p[1], p[2]))

    def add_quad(self, p0, p1, p2, p3, mat, uvs=((0, 0), (1, 0), (1, 1), (0, 1)), fr: Frame = IDENTITY):
        mi = self.mat_idx(mat)
        vs = [self._v(p, fr) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs); f.material_index = mi
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv
        return f

    def add_tri(self, p0, p1, p2, mat, uvs=((0, 0), (1, 0), (0.5, 1)), fr: Frame = IDENTITY):
        mi = self.mat_idx(mat)
        vs = [self._v(p, fr) for p in (p0, p1, p2)]
        f = self.bm.faces.new(vs); f.material_index = mi
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv
        return f

    def add_box(self, u0, u1, v0, v1, z0, z1, mat, uv_scale=0.5, fr: Frame = IDENTITY):
        if u1 - u0 < 1e-5 or v1 - v0 < 1e-5 or z1 - z0 < 1e-5:
            return
        mi = self.mat_idx(mat)
        du, dv, dz = (u1 - u0) * uv_scale, (v1 - v0) * uv_scale, (z1 - z0) * uv_scale
        pts = [(u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
               (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)]
        vs = [self._v(p, fr) for p in pts]
        for idxs, su, sv in [
            ((0, 3, 2, 1), du, dv), ((4, 5, 6, 7), du, dv),
            ((0, 1, 5, 4), du, dz), ((2, 3, 7, 6), du, dz),
            ((1, 2, 6, 5), dv, dz), ((3, 0, 4, 7), dv, dz),
        ]:
            f = self.bm.faces.new([vs[i] for i in idxs]); f.material_index = mi
            for loop, uv in zip(f.loops, [(0, 0), (su, 0), (su, sv), (0, sv)]):
                loop[self.uv_layer].uv = uv

    def add_rot_box(self, cu, cv, cz, lu, lv, lz, yaw_deg, mat, fr: Frame = IDENTITY):
        fsub = fr.child(cu, cv, yaw_deg)
        self.add_box(-lu * 0.5, lu * 0.5, -lv * 0.5, lv * 0.5, cz - lz * 0.5, cz + lz * 0.5, mat, fr=fsub)

    def add_bevel_box(self, u0, u1, v0, v1, z0, z1, mat, bevel=0.026, fr: Frame = IDENTITY):
        b = min(bevel, (u1 - u0) * 0.28, (v1 - v0) * 0.28, (z1 - z0) * 0.28)
        mi = self.mat_idx(mat)
        rings = [(z0, b), (z0 + b, 0.0), (z1 - b, 0.0), (z1, b)]
        rv = [[self._v((pu, pv, zr), fr) for pu, pv in
               ((u0 + ins, v0 + ins), (u1 - ins, v0 + ins), (u1 - ins, v1 - ins), (u0 + ins, v1 - ins))]
              for zr, ins in rings]
        for k in range(3):
            rA, rB = rv[k], rv[k + 1]
            for i in range(4):
                j = (i + 1) % 4
                f = self.bm.faces.new([rA[i], rA[j], rB[j], rB[i]]); f.material_index = mi; f.smooth = True
        self.bm.faces.new(list(reversed(rv[0]))).material_index = mi
        self.bm.faces.new(rv[3]).material_index = mi

    def add_prism(self, ring_uv, z0, z1, mat, uv_scale=0.5, fr: Frame = IDENTITY):
        """Extrude an arbitrary 2D CCW polygon ring_uv into a watertight solid prism [z0, z1] w/ running perimeter UVs."""
        n = len(ring_uv)
        if n < 3 or z1 - z0 < 1e-5:
            return
        mi = self.mat_idx(mat)
        vbot = [self._v((p[0], p[1], z0), fr) for p in ring_uv]
        vtop = [self._v((p[0], p[1], z1), fr) for p in ring_uv]
        dz = (z1 - z0) * uv_scale
        f_bot = self.bm.faces.new(list(reversed(vbot))); f_bot.material_index = mi
        f_top = self.bm.faces.new(vtop); f_top.material_index = mi
        for fcap in (f_bot, f_top):
            for loop in fcap.loops:
                co = loop.vert.co
                loop[self.uv_layer].uv = (co.x * uv_scale, co.y * uv_scale)
        acc = 0.0
        for i in range(n):
            j = (i + 1) % n
            L = math.hypot(ring_uv[j][0] - ring_uv[i][0], ring_uv[j][1] - ring_uv[i][1]) * uv_scale
            f = self.bm.faces.new([vbot[i], vbot[j], vtop[j], vtop[i]]); f.material_index = mi
            for loop, uv in zip(f.loops, [(acc, 0), (acc + L, 0), (acc + L, dz), (acc, dz)]):
                loop[self.uv_layer].uv = uv
            acc += L

    def add_beam(self, p0, p1, w, h, mat, fr: Frame = IDENTITY):
        v0, v1 = fr.pt(*p0), fr.pt(*p1); d = v1 - v0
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

    def add_cyl_z(self, cu, cv, z0, z1, r_bot, mat, segs=12, r_top=None, fr: Frame = IDENTITY):
        rt = r_bot if r_top is None else r_top; mi = self.mat_idx(mat)
        v0s = [self._v((cu + r_bot * math.cos(2 * math.pi * i / segs), cv + r_bot * math.sin(2 * math.pi * i / segs), z0), fr) for i in range(segs)]
        v1s = [self._v((cu + rt * math.cos(2 * math.pi * i / segs), cv + rt * math.sin(2 * math.pi * i / segs), z1), fr) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([v0s[i], v0s[j], v1s[j], v1s[i]]); f.material_index = mi; f.smooth = True
        self.bm.faces.new(list(reversed(v0s))).material_index = mi; self.bm.faces.new(v1s).material_index = mi

    def add_cyl_u(self, u0, u1, cv, cz, r, mat, segs=10, fr: Frame = IDENTITY):
        mi = self.mat_idx(mat)
        v0s = [self._v((u0, cv + r * math.cos(2 * math.pi * i / segs), cz + r * math.sin(2 * math.pi * i / segs)), fr) for i in range(segs)]
        v1s = [self._v((u1, cv + r * math.cos(2 * math.pi * i / segs), cz + r * math.sin(2 * math.pi * i / segs)), fr) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([v0s[i], v1s[i], v1s[j], v0s[j]]); f.material_index = mi; f.smooth = True
        self.bm.faces.new(v0s).material_index = mi; self.bm.faces.new(list(reversed(v1s))).material_index = mi

    def add_cyl_v(self, cu, v0, v1, cz, r, mat, segs=10, fr: Frame = IDENTITY):
        mi = self.mat_idx(mat)
        v0s = [self._v((cu + r * math.cos(2 * math.pi * i / segs), v0, cz + r * math.sin(2 * math.pi * i / segs)), fr) for i in range(segs)]
        v1s = [self._v((cu + r * math.cos(2 * math.pi * i / segs), v1, cz + r * math.sin(2 * math.pi * i / segs)), fr) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([v0s[i], v0s[j], v1s[j], v1s[i]]); f.material_index = mi; f.smooth = True
        self.bm.faces.new(list(reversed(v0s))).material_index = mi; self.bm.faces.new(v1s).material_index = mi

    def add_sphere(self, cu, cv, cz, r, mat, subdivs=2, segs=None, rings=None, fr: Frame = IDENTITY):
        mi = self.mat_idx(mat)
        ret = bmesh.ops.create_icosphere(self.bm, subdivisions=subdivs, radius=r)
        wc = fr.pt(cu, cv, cz); vset = set(ret["verts"])
        for v in ret["verts"]: v.co += wc
        for f in self.bm.faces:
            if all(v in vset for v in f.verts): f.material_index = mi; f.smooth = True

    def finish(self, coll, root_obj):
        mesh = bpy.data.meshes.new(self.name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.to_mesh(mesh); self.bm.free()
        for m in self.mats: mesh.materials.append(m)
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj); obj.parent = root_obj
        return obj

    def build(self, coll, parent=None):
        return self.finish(coll, parent)


def add_wall_u(mb: MeshBuilder, v0, v1, u0, u1, z0, z1, mat, openings=None, uv_scale=0.5, fr: Frame = IDENTITY):
    if not openings:
        mb.add_box(u0, u1, v0, v1, z0, z1, mat, uv_scale, fr); return
    us = sorted({u0, u1} | {c for op in openings for c in (op[0], op[1]) if u0 < c < u1})
    for i in range(len(us) - 1):
        ua, ub = us[i], us[i + 1]
        if ub - ua < 0.005: continue
        um = 0.5 * (ua + ub)
        cuts = sorted([(max(z0, op[2]), min(z1, op[3])) for op in openings if op[0] < um < op[1] and op[3] > z0 and op[2] < z1])
        cur = z0
        for ca, cb in cuts:
            if ca - cur > 0.005: mb.add_box(ua, ub, v0, v1, cur, ca, mat, uv_scale, fr)
            cur = max(cur, cb)
        if z1 - cur > 0.005: mb.add_box(ua, ub, v0, v1, cur, z1, mat, uv_scale, fr)


def add_wall_v(mb: MeshBuilder, u0, u1, v0, v1, z0, z1, mat, openings=None, uv_scale=0.5, fr: Frame = IDENTITY):
    if not openings:
        mb.add_box(u0, u1, v0, v1, z0, z1, mat, uv_scale, fr); return
    vs = sorted({v0, v1} | {c for op in openings for c in (op[0], op[1]) if v0 < c < v1})
    for i in range(len(vs) - 1):
        va, vb = vs[i], vs[i + 1]
        if vb - va < 0.005: continue
        vm = 0.5 * (va + vb)
        cuts = sorted([(max(z0, op[2]), min(z1, op[3])) for op in openings if op[0] < vm < op[1] and op[3] > z0 and op[2] < z1])
        cur = z0
        for ca, cb in cuts:
            if ca - cur > 0.005: mb.add_box(u0, u1, va, vb, cur, ca, mat, uv_scale, fr)
            cur = max(cur, cb)
        if z1 - cur > 0.005: mb.add_box(u0, u1, va, vb, cur, z1, mat, uv_scale, fr)


def add_tudor_win_u(mb_t: MeshBuilder, mb_g: MeshBuilder, u0, u1, v_ext, v_int, z0, z1,
                    facing_plus_v: bool, mats, n_cols=2, transom=False, frosted=False, fr: Frame = IDENTITY):
    """Walter Scholer Tudor limestone-quoined paired dark-bronze casement window along a U wall (ZERO SAT, 0 glazing hits!)."""
    vm0, vm1 = min(v_ext, v_int), max(v_ext, v_int); vc = 0.5 * (vm0 + vm1)
    ft = 0.055; mf = mats["bronze_frame"]; ms = mats["limestone"]
    mg = mats["glass_frosted"] if frosted else mats["glass"]
    # Flush interior limestone sill + exterior projecting sill lip + limestone header lintel + alternating corner quoins!
    mb_t.add_box(u0 + GAP, u1 - GAP, vm0, vm1, z0 + GAP, z0 + ft, ms, fr=fr)
    ve0, ve1 = (v_ext + GAP, v_ext + 0.065) if facing_plus_v else (v_ext - 0.065, v_ext - GAP)
    mb_t.add_box(u0 - 0.06, u1 + 0.06, ve0, ve1, z0 + GAP, z0 + ft + 0.02, ms, fr=fr)
    mb_t.add_box(u0 - 0.06, u1 + 0.06, ve0, ve1, z1 - 0.01, z1 + 0.11, ms, fr=fr)
    # Dark-bronze perimeter frame inside opening
    mb_t.add_box(u0 + GAP, u1 - GAP, vm0, vm1, z1 - ft, z1 - GAP, mf, fr=fr)
    mb_t.add_box(u0 + GAP, u0 + ft, vm0, vm1, z0 + ft + GAP, z1 - ft - GAP, mf, fr=fr)
    mb_t.add_box(u1 - ft, u1 - GAP, vm0, vm1, z0 + ft + GAP, z1 - ft - GAP, mf, fr=fr)
    # Optional Tudor limestone/bronze transom bar + vertical center mullions
    z_split = (z0 + 0.68 * (z1 - z0)) if transom else None
    if z_split:
        mb_t.add_box(u0 + ft + GAP, u1 - ft - GAP, vc - 0.024, vc + 0.024, z_split - 0.024, z_split + 0.024, mf, fr=fr)
    span = (u1 - ft) - (u0 + ft); step = span / max(1, n_cols)
    for k in range(1, n_cols):
        um = u0 + ft + k * step
        if z_split:
            mb_t.add_box(um - 0.026, um + 0.026, vc - 0.024, vc + 0.024, z0 + ft + GAP, z_split - 0.028, mf, fr=fr)
            mb_t.add_box(um - 0.026, um + 0.026, vc - 0.024, vc + 0.024, z_split + 0.028, z1 - ft - GAP, mf, fr=fr)
        else:
            mb_t.add_box(um - 0.026, um + 0.026, vc - 0.024, vc + 0.024, z0 + ft + GAP, z1 - ft - GAP, mf, fr=fr)
    z_bands = [(z0 + ft + GAP, z_split - 0.028), (z_split + 0.028, z1 - ft - GAP)] if z_split else [(z0 + ft + GAP, z1 - ft - GAP)]
    for k in range(n_cols):
        pu0 = u0 + ft + k * step + (0.030 if k > 0 else GAP)
        pu1 = u0 + ft + (k + 1) * step - (0.030 if k < n_cols - 1 else GAP)
        if pu1 <= pu0 + 0.03: continue
        for za, zb in z_bands:
            if facing_plus_v:
                mb_g.add_quad((pu1, vc, za), (pu0, vc, za), (pu0, vc, zb), (pu1, vc, zb), mg, fr=fr)
            else:
                mb_g.add_quad((pu0, vc, za), (pu1, vc, za), (pu1, vc, zb), (pu0, vc, zb), mg, fr=fr)


def add_tudor_win_v(mb_t: MeshBuilder, mb_g: MeshBuilder, v0, v1, u_ext, u_int, z0, z1,
                    facing_plus_u: bool, mats, n_cols=2, transom=False, frosted=False, fr: Frame = IDENTITY):
    """Walter Scholer Tudor limestone-quoined paired dark-bronze casement window along a V wall."""
    um0, um1 = min(u_ext, u_int), max(u_ext, u_int); uc = 0.5 * (um0 + um1)
    ft = 0.055; mf = mats["bronze_frame"]; ms = mats["limestone"]
    mg = mats["glass_frosted"] if frosted else mats["glass"]
    mb_t.add_box(um0, um1, v0 + GAP, v1 - GAP, z0 + GAP, z0 + ft, ms, fr=fr)
    ue0, ue1 = (u_ext + GAP, u_ext + 0.065) if facing_plus_u else (u_ext - 0.065, u_ext - GAP)
    mb_t.add_box(ue0, ue1, v0 - 0.06, v1 + 0.06, z0 + GAP, z0 + ft + 0.02, ms, fr=fr)
    mb_t.add_box(ue0, ue1, v0 - 0.06, v1 + 0.06, z1 - 0.01, z1 + 0.11, ms, fr=fr)
    mb_t.add_box(um0, um1, v0 + GAP, v1 - GAP, z1 - ft, z1 - GAP, mf, fr=fr)
    mb_t.add_box(um0, um1, v0 + GAP, v0 + ft, z0 + ft + GAP, z1 - ft - GAP, mf, fr=fr)
    mb_t.add_box(um0, um1, v1 - ft, v1 - GAP, z0 + ft + GAP, z1 - ft - GAP, mf, fr=fr)
    z_split = (z0 + 0.68 * (z1 - z0)) if transom else None
    if z_split:
        mb_t.add_box(uc - 0.024, uc + 0.024, v0 + ft + GAP, v1 - ft - GAP, z_split - 0.024, z_split + 0.024, mf, fr=fr)
    span = (v1 - ft) - (v0 + ft); step = span / max(1, n_cols)
    for k in range(1, n_cols):
        vm = v0 + ft + k * step
        if z_split:
            mb_t.add_box(uc - 0.024, uc + 0.024, vm - 0.026, vm + 0.026, z0 + ft + GAP, z_split - 0.028, mf, fr=fr)
            mb_t.add_box(uc - 0.024, uc + 0.024, vm - 0.026, vm + 0.026, z_split + 0.028, z1 - ft - GAP, mf, fr=fr)
        else:
            mb_t.add_box(uc - 0.024, uc + 0.024, vm - 0.026, vm + 0.026, z0 + ft + GAP, z1 - ft - GAP, mf, fr=fr)
    z_bands = [(z0 + ft + GAP, z_split - 0.028), (z_split + 0.028, z1 - ft - GAP)] if z_split else [(z0 + ft + GAP, z1 - ft - GAP)]
    for k in range(n_cols):
        pv0 = v0 + ft + k * step + (0.030 if k > 0 else GAP)
        pv1 = v0 + ft + (k + 1) * step - (0.030 if k < n_cols - 1 else GAP)
        if pv1 <= pv0 + 0.03: continue
        for za, zb in z_bands:
            if facing_plus_u:
                mb_g.add_quad((uc, pv0, za), (uc, pv1, za), (uc, pv1, zb), (uc, pv0, zb), mg, fr=fr)
            else:
                mb_g.add_quad((uc, pv1, za), (uc, pv0, za), (uc, pv0, zb), (uc, pv1, zb), mg, fr=fr)


def add_invisible_area_light(name, *args, **kwargs):
    """Supports both (name, (x,y,z), sx, sy, energy, color, root_obj, coll) and (name, coll, root_obj, u, v, z, sx, sy, energy, color, fr)."""
    if len(args) >= 7 and isinstance(args[0], (tuple, list, Vector)):
        loc, sx, sy, energy, color, root_obj, coll = args[:7]
        yaw = 0.0
    else:
        coll, root_obj, u, v, z, sx, sy, energy = args[:8]
        color = args[8] if len(args) > 8 else kwargs.get("color", (1.0, 0.96, 0.90))
        fr = args[9] if len(args) > 9 else kwargs.get("fr", IDENTITY)
        loc = fr.pt(u, v, z)
        yaw = math.radians(fr.yaw_deg)
    ld = bpy.data.lights.new(name, type='AREA')
    ld.shape = 'RECTANGLE'; ld.size = sx; ld.size_y = sy; ld.energy = energy; ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = (0.0, 0.0, yaw)
    lo.visible_camera = False; lo.visible_glossy = False
    lo.visible_transmission = False; lo.visible_shadow = False
    coll.objects.link(lo); lo.parent = root_obj
    return lo


def add_spined_chair(mb: MeshBuilder, cu, cv, z0, yaw_deg, mat_seat, mat_chrome, fr: Frame = IDENTITY):
    fsub = fr.child(cu, cv, yaw_deg)
    mb.add_cyl_z(0, 0, z0 + 0.052, z0 + 0.080, 0.038, mat_chrome, segs=10, fr=fsub)
    for k in range(5):
        ang = k * (2 * math.pi / 5.0)
        mb.add_cyl_z(0.24 * math.cos(ang), 0.24 * math.sin(ang), z0 + GAP, z0 + 0.048, 0.022, mat_chrome, segs=8, fr=fsub)
        mb.add_rot_box(0.142 * math.cos(ang), 0.142 * math.sin(ang), z0 + 0.066, 0.19, 0.024, 0.022, math.degrees(ang), mat_chrome, fr=fsub)
    mb.add_cyl_z(0, 0, z0 + 0.085, z0 + 0.412, 0.026, mat_chrome, segs=10, fr=fsub)
    mb.add_box(-0.034, +0.034, -0.255, -0.005, z0 + 0.414, z0 + 0.436, mat_chrome, fr=fsub)
    mb.add_box(-0.034, +0.034, -0.258, -0.234, z0 + 0.440, z0 + 0.780, mat_chrome, fr=fsub)
    mb.add_box(-0.23, +0.23, -0.22, +0.22, z0 + 0.440, z0 + 0.486, mat_seat, fr=fsub)
    mb.add_box(-0.22, +0.22, -0.228, -0.184, z0 + 0.60, z0 + 0.89, mat_seat, fr=fsub)


def add_dining_chair(mb: MeshBuilder, cu, cv, z0, yaw_deg, mat_wood, mat_pad, fr: Frame = IDENTITY):
    fsub = fr.child(cu, cv, yaw_deg)
    for su in (-0.19, +0.19):
        for sv in (-0.19, +0.19):
            mb.add_cyl_z(su, sv, z0 + GAP, z0 + 0.44, 0.020, mat_wood, segs=8, fr=fsub)
    mb.add_box(-0.22, +0.22, -0.22, +0.22, z0 + 0.442, z0 + 0.484, mat_pad, fr=fsub)
    for su in (-0.18, +0.18):
        mb.add_cyl_z(su, -0.20, z0 + 0.488, z0 + 0.676, 0.018, mat_wood, segs=8, fr=fsub)
    mb.add_box(-0.21, +0.21, -0.218, -0.182, z0 + 0.680, z0 + 0.88, mat_wood, fr=fsub)


def add_sofa(mb: MeshBuilder, a1, a2, a3, a4, a5, a6, a7=None, mat_pillow=None, pillow_mat=None, fr: Frame = IDENTITY):
    """Supports centered (cx, cy, z0, yaw_deg, mat_fab, mat_wood) or box (u0, u1, v0, v1, z0, facing, mat_fab, mat_wood)."""
    if not isinstance(a5, str):
        cx, cy, z0, yaw_deg, mat_fab, mat_wood = a1, a2, a3, a4, a5, a6
        fsub = fr.child(cx, cy, yaw_deg)
        u0, u1, v0, v1, facing = -0.98, +0.98, -0.44, +0.44, "+v"
        pm = mat_pillow or pillow_mat
        fr_use = fsub
    else:
        u0, u1, v0, v1, z0, facing, mat_fab, mat_wood = a1, a2, a3, a4, a5, a6, a7, mat_pillow
        pm = pillow_mat
        fr_use = fr
    for lu in (u0 + 0.07, u1 - 0.07):
        for lv in (v0 + 0.07, v1 - 0.07):
            mb.add_cyl_z(lu, lv, z0 + GAP, z0 + 0.12, 0.026, mat_wood, segs=8, fr=fr_use)
    mb.add_bevel_box(u0, u1, v0, v1, z0 + 0.124, z0 + 0.30, mat_fab, 0.025, fr=fr_use)
    bw = 0.24
    if facing in ("+u", "-u"):
        bu0, bu1 = (u0, u0 + bw) if facing == "+u" else (u1 - bw, u1)
        su0, su1 = (u0 + bw + GAP, u1 - 0.04) if facing == "+u" else (u0 + 0.04, u1 - bw - GAP)
        mb.add_bevel_box(bu0, bu1, v0 + 0.02, v1 - 0.02, z0 + 0.304, z0 + 0.86, mat_fab, 0.035, fr=fr_use)
        mb.add_bevel_box(su0, su1, v0, v0 + 0.18, z0 + 0.304, z0 + 0.62, mat_fab, 0.03, fr=fr_use)
        mb.add_bevel_box(su0, su1, v1 - 0.18, v1, z0 + 0.304, z0 + 0.62, mat_fab, 0.03, fr=fr_use)
        mb.add_bevel_box(su0, su1, v0 + 0.19, v1 - 0.19, z0 + 0.304, z0 + 0.46, mat_fab, 0.03, fr=fr_use)
        if pm:
            pu = (su0 + 0.11) if facing == "+u" else (su1 - 0.11)
            for pv in (v0 + 0.36, v1 - 0.36):
                mb.add_bevel_box(pu - 0.07, pu + 0.07, pv - 0.15, pv + 0.15, z0 + 0.466, z0 + 0.72, pm, 0.035, fr=fr_use)
    else:
        bv0, bv1 = (v0, v0 + bw) if facing == "+v" else (v1 - bw, v1)
        sv0, sv1 = (v0 + bw + GAP, v1 - 0.04) if facing == "+v" else (v0 + 0.04, v1 - bw - GAP)
        mb.add_bevel_box(u0 + 0.02, u1 - 0.02, bv0, bv1, z0 + 0.304, z0 + 0.86, mat_fab, 0.035, fr=fr_use)
        mb.add_bevel_box(u0, u0 + 0.18, sv0, sv1, z0 + 0.304, z0 + 0.62, mat_fab, 0.03, fr=fr_use)
        mb.add_bevel_box(u1 - 0.18, u1, sv0, sv1, z0 + 0.304, z0 + 0.62, mat_fab, 0.03, fr=fr_use)
        mb.add_bevel_box(u0 + 0.19, u1 - 0.19, sv0, sv1, z0 + 0.304, z0 + 0.46, mat_fab, 0.03, fr=fr_use)
        if pm:
            pv = (sv0 + 0.11) if facing == "+v" else (sv1 - 0.11)
            for pu in (u0 + 0.36, u1 - 0.36):
                mb.add_bevel_box(pu - 0.15, pu + 0.15, pv - 0.07, pv + 0.07, z0 + 0.466, z0 + 0.72, pm, 0.035, fr=fr_use)


def add_shrub(mb: MeshBuilder, cu, cv, z0, h=None, rad=None, mat_bark=None, mat_leaf=None,
              radius=None, height=None, mat_fol=None, mat_bloom=None, seed=1, fr: Frame = IDENTITY):
    h = height if height is not None else (h if h is not None else 0.85)
    rad = radius if radius is not None else (rad if rad is not None else 0.75)
    ml = mat_fol if mat_fol is not None else mat_leaf
    mb_m = mat_bark if mat_bark is not None else ml
    mb.add_cyl_z(cu, cv, z0 + GAP, z0 + 0.030, rad * 0.84, mb_m, segs=9, fr=fr)
    mb.add_cyl_z(cu, cv, z0 + 0.034, z0 + h * 0.40, rad * 0.07, mb_m, segs=6, fr=fr)
    for k in range(90):
        ang = seed * 2.17 + k * 2.39996; frac = k / 89.0
        rr = rad * (0.10 + 0.88 * math.sqrt(frac))
        zf = z0 + 0.04 + h * (0.12 + 0.88 * (1.0 - 0.50 * frac) * (0.76 + 0.24 * math.sin(k * 1.9 + seed)))
        ca, sa = math.cos(ang), math.sin(ang); px, py = -sa, ca
        L = rad * (0.38 + 0.15 * math.sin(k * 2.7)); W = rad * (0.22 + 0.08 * math.cos(k * 1.7))
        fmat = mat_bloom if (mat_bloom is not None and k % 3 != 0) else ml
        mb.add_quad((cu + rr * 0.45 * ca, cv + rr * 0.45 * sa, zf),
                    (cu + (rr * 0.45 + L * 0.5) * ca + W * px, cv + (rr * 0.45 + L * 0.5) * sa + W * py, zf + h * 0.18),
                    (cu + (rr * 0.45 + L) * ca, cv + (rr * 0.45 + L) * sa, zf - h * 0.04),
                    (cu + (rr * 0.45 + L * 0.5) * ca - W * px, cv + (rr * 0.45 + L * 0.5) * sa - W * py, zf + h * 0.14), fmat, fr=fr)


def _add_branch(mb: MeshBuilder, p0, p1, r0, r1, mat, segs=6, fr: Frame = IDENTITY):
    v0, v1 = fr.pt(*p0), fr.pt(*p1); d = v1 - v0
    if d.length < 1e-4: return
    dn = d.normalized(); up = Vector((0, 0, 1)) if abs(dn.z) < 0.92 else Vector((1, 0, 0))
    t1 = dn.cross(up).normalized(); t2 = dn.cross(t1).normalized(); mi = mb.mat_idx(mat)
    r0v = [mb.bm.verts.new(v0 + (t1 * math.cos(2*math.pi*i/segs) + t2 * math.sin(2*math.pi*i/segs)) * r0) for i in range(segs)]
    r1v = [mb.bm.verts.new(v1 + (t1 * math.cos(2*math.pi*i/segs) + t2 * math.sin(2*math.pi*i/segs)) * r1) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs
        f = mb.bm.faces.new([r0v[i], r0v[j], r1v[j], r1v[i]]); f.material_index = mi; f.smooth = True
    mb.bm.faces.new(list(reversed(r0v))).material_index = mi; mb.bm.faces.new(r1v).material_index = mi


def add_campus_tree(mb: MeshBuilder, cu, cv, z0, mats=None, scale=1.35, height=None, crown_r=None,
                    mat_bark=None, mat_fol=None, seed=1, fr: Frame = IDENTITY):
    if height is not None:
        scale = height / 6.0
    bark_m = mat_bark if mat_bark is not None else mats["bark"]
    lm = [mat_fol, mat_fol, mat_fol] if mat_fol is not None else [mats["leaf_green"], mats["leaf_mid"], mats["leaf_sun"]]
    zf = z0 + 2.30 * scale
    mb.add_cyl_z(cu, cv, z0 + GAP, zf, 0.24 * scale, bark_m, segs=9, r_top=0.14 * scale, fr=fr)
    limbs = [(1.55, 0.90, 4.35), (-1.45, 1.05, 4.55), (0.72, -1.55, 4.20), (-1.35, -1.15, 4.45), (0.08, 0.14, 5.20)]
    for li, (du, dv, zh) in enumerate(limbs):
        p0 = (cu + du * 0.05 * scale, cv + dv * 0.05 * scale, zf - 0.06 * scale)
        p1 = (cu + du * scale, cv + dv * scale, z0 + zh * scale)
        _add_branch(mb, p0, p1, 0.085 * scale, 0.025 * scale, bark_m, segs=6, fr=fr)
        bu, bv, bz = p1; sub_pts = [(bu, bv, bz + 0.10 * scale)]
        for si in (-1, 1):
            ang_s = math.atan2(dv, du) + si * 0.62
            su, sv, sz = bu + 0.78 * math.cos(ang_s) * scale, bv + 0.78 * math.sin(ang_s) * scale, bz + (0.40 + 0.14 * si) * scale
            _add_branch(mb, (bu - du * 0.20 * scale, bv - dv * 0.20 * scale, bz - 0.25 * scale), (su, sv, sz), 0.038 * scale, 0.014 * scale, bark_m, segs=5, fr=fr)
            sub_pts.append((su, sv, sz))
        for pi, (pu, pv, pz) in enumerate(sub_pts):
            for k in range(52):
                ang = seed * 3.7 + li * 2.1 + pi * 1.7 + k * 2.39996; frac = k / 51.0
                ca, sa = math.cos(ang), math.sin(ang); tu, tv = -sa, ca
                rr = (0.06 + 0.84 * math.sqrt(frac)) * scale
                lz = pz + (0.58 * math.sin(frac * math.pi) - 0.26 + 0.18 * math.cos(k * 1.9 + pi)) * scale
                L = (0.24 + 0.07 * math.sin(k * 2.3)) * scale; W = (0.13 + 0.04 * math.cos(k * 1.7)) * scale
                mb.add_quad((pu + rr * 0.58 * ca, pv + rr * 0.58 * sa, lz),
                            (pu + (rr * 0.58 + L * 0.45) * ca + W * tu, pv + (rr * 0.58 + L * 0.45) * sa + W * tv, lz + 0.08 * scale),
                            (pu + (rr * 0.58 + L) * ca, pv + (rr * 0.58 + L) * sa, lz - 0.03 * scale),
                            (pu + (rr * 0.58 + L * 0.45) * ca - W * tu, pv + (rr * 0.58 + L * 0.45) * sa - W * tv, lz + 0.05 * scale), lm[(k + li + pi) % 3], fr=fr)


def build_materials(tex_dir=None):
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

    def make_brick(name, col1, col2, mort, scale, bw, rh, rough=0.90, bump=0.46, offset=0.5, coat=0.0, map_scale=1.0, mort_sz=0.016, spec=0.14):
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

    # 1. Calibrated Walter Scholer Tudor Brick, Charcoal-Brown Slate Roofs, Hardwood Planks & Mosaic/Subway Tiles!
    mats["brick_tudor"] = make_brick("WND_Brick_Tudor",     (0.165, 0.032, 0.017), (0.085, 0.018, 0.010), (0.24, 0.21, 0.18), 3.4, 0.52, 0.18, 0.92, 0.50, 0.5, 0.0, 2.0, 0.015, spec=0.12)
    mats["slate_roof"]  = make_brick("WND_Slate_Roof",      (0.048, 0.044, 0.042), (0.026, 0.026, 0.028), (0.014, 0.014, 0.016), 5.6, 0.60, 0.26, 0.94, 0.40, 0.5, 0.0, 2.2, 0.014, spec=0.12)
    mats["oak_floor"]   = make_brick("WND_Oak_FloorPlank",  (0.32, 0.185, 0.088), (0.24, 0.135, 0.062), (0.10, 0.058, 0.028), 1.8, 2.20, 0.18, 0.34, 0.10, 0.42, 0.24, 1.0, 0.009, spec=0.42)
    mats["slate_floor"] = make_brick("WND_Slate_FloorTile", (0.14, 0.15, 0.16), (0.10, 0.11, 0.12), (0.28, 0.28, 0.29), 2.4, 0.50, 0.50, 0.36, 0.18, 0.5, 0.18, 1.0, 0.012, spec=0.35)
    mats["lobby_tile"]  = make_brick("WND_Lobby_Mosaic",    (0.80, 0.77, 0.70), (0.20, 0.21, 0.23), (0.40, 0.38, 0.35), 2.8, 0.50, 0.50, 0.22, 0.14, 0.5, 0.35, 1.0, 0.014, spec=0.45)
    mats["tile_floor"]  = make_brick("WND_Floor_Tile",      (0.84, 0.83, 0.81), (0.78, 0.77, 0.75), (0.34, 0.35, 0.37), 2.8, 0.50, 0.50, 0.24, 0.20, 0.0, 0.26, 1.0, 0.015, spec=0.40)
    mats["subway_tile"] = make_brick("WND_Subway_Tile",     (0.90, 0.90, 0.88), (0.85, 0.85, 0.83), (0.32, 0.33, 0.36), 5.5, 1.0, 0.48, 0.22, 0.20, 0.5, 0.28, 1.0, 0.015, spec=0.42)

    # 2. Single-Sheet Backfacing Clear Glazing & Frosted Privacy Glazing
    for key, nm, col, rough, alpha in [
        ("glass",         "WND_Glass_Clear",   (0.16, 0.19, 0.22), 0.04, 0.24),
        ("glass_frosted", "WND_Glass_Frosted", (0.88, 0.90, 0.92), 0.55, 0.90),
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
            bsdf.inputs["Emission Color"].default_value = (0.94, 0.96, 0.98, 1.0); bsdf.inputs["Emission Strength"].default_value = 0.20
            nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m

    # 3. Architectural, Tudor Interior, Dining Court & Site PBR Materials
    mats["limestone"]    = make_pbr("WND_Indiana_Limestone", (0.68, 0.64, 0.56), rough=0.76, noise=18.0, bump=0.06, spec=0.20)
    mats["bronze_frame"] = make_pbr("WND_Dark_Bronze",       (0.065, 0.058, 0.050), rough=0.34, metal=0.72)
    mats["copper_pat"]   = make_pbr("WND_Copper_Patina",     (0.18, 0.36, 0.29), rough=0.52, metal=0.55, noise=20.0, bump=0.06)
    mats["door_oak_dk"]  = make_pbr("WND_Door_DarkOak",      (0.11, 0.062, 0.032), rough=0.34, coat=0.25)
    mats["roof_tpo"]     = make_pbr("WND_Roof_TPO_Gray",     (0.54, 0.55, 0.56), rough=0.86, noise=16.0, bump=0.04, spec=0.14)
    mats["concrete"]     = make_pbr("WND_Concrete_Plaza",    (0.58, 0.56, 0.52), rough=0.82, noise=18.0, bump=0.06, spec=0.18)
    mats["asphalt"]      = make_pbr("WND_Asphalt_Drive",     (0.12, 0.125, 0.13), rough=0.90, noise=32.0, bump=0.12)
    mats["petunia_pink"] = make_pbr("WND_Petunia_Pink",      (0.68, 0.045, 0.24), rough=0.72, noise=42.0, bump=0.22)
    mats["bronze_stat"]  = make_pbr("WND_Sculpture_Bronze",  (0.16, 0.12, 0.08), rough=0.32, metal=0.88)
    mats["bark"]         = make_pbr("WND_Bark",              (0.11, 0.078, 0.052), rough=0.90, noise=22.0, bump=0.16)
    mats["leaf_green"]   = make_pbr("WND_Leaf_Green",        (0.042, 0.145, 0.036), rough=0.62)
    mats["leaf_mid"]     = make_pbr("WND_Leaf_Mid",          (0.072, 0.195, 0.048), rough=0.62)
    mats["leaf_sun"]     = make_pbr("WND_Leaf_Sun",          (0.105, 0.235, 0.058), rough=0.64)
    mats["evergreen_dk"] = make_pbr("WND_Evergreen_Dark",    (0.024, 0.088, 0.026), rough=0.68)
    mats["drywall"]      = make_pbr("WND_Plaster_Cream",     (0.88, 0.85, 0.78), rough=0.78, noise=8.0, bump=0.02)
    mats["ceil_white"]   = make_pbr("WND_Ceiling_White",     (0.92, 0.91, 0.88), rough=0.82)
    mats["trim_white"]   = make_pbr("WND_Trim_White",        (0.90, 0.89, 0.86), rough=0.34)
    mats["oak"]          = make_pbr("WND_QuarterSawn_Oak",   (0.38, 0.23, 0.105), rough=0.34, coat=0.24, noise=16.0, bump=0.03)
    mats["walnut"]       = make_pbr("WND_Walnut_Wood",       (0.15, 0.082, 0.040), rough=0.30, coat=0.26, noise=16.0, bump=0.03)
    mats["ebony_piano"]  = make_pbr("WND_Ebony_Piano",       (0.025, 0.025, 0.028), rough=0.12, coat=0.75)
    mats["leather"]      = make_pbr("WND_Leather_Cognac",    (0.24, 0.11, 0.055), rough=0.42, coat=0.20)
    mats["fabric_red"]   = make_pbr("WND_Fabric_Burgundy",   (0.26, 0.030, 0.036), rough=0.84)
    mats["fabric_gold"]  = make_pbr("WND_Fabric_PurdueGold", (0.58, 0.42, 0.14), rough=0.84)
    mats["fabric_navy"]  = make_pbr("WND_Fabric_Navy",       (0.06, 0.10, 0.20), rough=0.84)
    mats["fabric_sage"]  = make_pbr("WND_Fabric_Sage",       (0.16, 0.26, 0.18), rough=0.86)
    mats["carpet_warm"]  = make_pbr("WND_Carpet_Taupe",      (0.32, 0.28, 0.23), rough=0.94, noise=28.0, bump=0.10)
    mats["stall_slate"]  = make_pbr("WND_Stall_Slate",       (0.44, 0.47, 0.50), rough=0.36, metal=0.25)
    mats["marble_wht"]   = make_pbr("WND_Marble_White",      (0.90, 0.89, 0.86), rough=0.16, coat=0.45, noise=12.0)
    mats["granite_dk"]   = make_pbr("WND_Granite_Dark",      (0.12, 0.125, 0.13), rough=0.20, coat=0.40, noise=32.0)
    mats["porcelain"]    = make_pbr("WND_Porcelain",         (0.93, 0.93, 0.91), rough=0.12, coat=0.55)
    mats["stainless"]    = make_pbr("WND_Stainless",         (0.68, 0.70, 0.72), rough=0.24, metal=0.92)
    mats["chrome"]       = make_pbr("WND_Chrome",            (0.86, 0.87, 0.89), rough=0.10, metal=0.98)
    mats["mirror"]       = make_pbr("WND_Mirror",            (0.92, 0.94, 0.95), rough=0.02, metal=0.96)
    mats["brass"]        = make_pbr("WND_Brass_Gold",        (0.76, 0.58, 0.20), rough=0.22, metal=0.92)
    mats["iron_black"]   = make_pbr("WND_Wrought_Iron",      (0.045, 0.047, 0.052), rough=0.36, metal=0.84)
    mats["soot_dark"]    = make_pbr("WND_Firebox_Soot",      (0.024, 0.023, 0.023), rough=0.96)
    mats["fire_glow"]    = make_pbr("WND_Ember_Glow",        (1.00, 0.24, 0.02), rough=0.52, emit=3.4)
    mats["bed_white"]    = make_pbr("WND_Bedding_White",     (0.90, 0.89, 0.86), rough=0.84)
    mats["led_warm"]     = make_pbr("WND_LED_Warm",          (0.99, 0.94, 0.84), rough=0.20, emit=2.8)
    mats["led_cool"]     = make_pbr("WND_LED_Cool",          (0.96, 0.98, 1.00), rough=0.20, emit=2.6)

    # 4. Pack all 20 crisp 2x-supersampled TrueType RGBA textures!
    for key, fname, rough, emit in [
        ("tex_plaque_warren", "WND_Plaque_Warren.png",    0.30, 0.0),
        ("tex_plaque_wood",   "WND_Plaque_Wood.png",      0.30, 0.0),
        ("tex_plaque_vawter", "WND_Plaque_Vawter.png",    0.30, 0.0),
        ("tex_plaque_dining", "WND_Plaque_Dining.png",    0.30, 0.0),
        ("tex_menu_mercado",  "WND_Menu_Mercado.png",     0.24, 0.85),
        ("tex_menu_porto",    "WND_Menu_Portobello.png",  0.24, 0.85),
        ("tex_menu_pizza",    "WND_Menu_Pizza.png",       0.24, 0.85),
        ("tex_menu_harvest",  "WND_Menu_Harvest.png",     0.24, 0.85),
        ("tex_menu_bakery",   "WND_Menu_Bakery.png",      0.24, 0.85),
        ("tex_dining_banner", "WND_Dining_Banner.png",    0.34, 0.0),
        ("tex_tudor_crest",   "WND_Tudor_Crest.png",      0.36, 0.0),
        ("tex_art_bell",      "WND_Art_BellTower.png",    0.38, 0.0),
        ("tex_art_ctyd",      "WND_Art_Courtyard.png",    0.38, 0.0),
        ("tex_directory",     "WND_Directory_Board.png",  0.32, 0.0),
        ("tex_study_board",   "WND_Study_Board.png",      0.32, 0.0),
        ("tex_pennant",       "WND_Purdue_Pennant.png",   0.68, 0.0),
        ("tex_monitor",       "WND_Monitor_Screen.png",   0.18, 0.95),
        ("tex_swipe",         "WND_Swipe_Screen.png",     0.18, 0.95),
        ("tex_exit",          "WND_Exit_Sign.png",        0.24, 1.35),
        ("tex_monument",      "WND_Monument_Sign.png",    0.34, 0.0),
    ]:
        img = bpy.data.images.load(str(TEX_DIR / fname), check_existing=True)
        img.pack()
        m = bpy.data.materials.new(f"WND_Mat_{key}"); m.use_nodes = True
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

    # 5. Clean material aliases & extra site/carpet materials so every module shares calibrated PBR!
    mats["tpo_roof"]      = mats["roof_tpo"]
    mats["hvac_gray"]     = make_pbr("WND_HVAC_Gray",      (0.36, 0.38, 0.40), rough=0.48, metal=0.45)
    mats["concrete_walk"] = mats["concrete"]
    mats["brick_paver"]   = make_brick("WND_Brick_Paver",  (0.26, 0.10, 0.06), (0.19, 0.07, 0.04), (0.28, 0.26, 0.24), 5.0, 0.45, 0.22, 0.90, 0.28, 0.5, 0.0, 1.0, 0.015, spec=0.14)
    mats["soil_mulch"]    = make_pbr("WND_Soil_Mulch",     (0.08, 0.055, 0.036), rough=0.96, noise=38.0, bump=0.25)
    mats["grass"]         = make_pbr("WND_Lawn_Turf",      (0.11, 0.24, 0.07), rough=0.92, noise=26.0, bump=0.14)
    mats["fol_green"]     = mats["leaf_mid"]
    mats["fol_dark"]      = mats["evergreen_dk"]
    mats["flower_pink"]   = mats["petunia_pink"]
    mats["wood_oak"]      = mats["oak"]
    mats["wood_walnut"]   = mats["walnut"]
    mats["wood_ebony"]    = mats["ebony_piano"]
    mats["brass_gold"]    = mats["brass"]
    mats["metal_dark"]    = mats["iron_black"]
    mats["marble_top"]    = mats["marble_wht"]
    mats["lamp_glow"]     = mats["led_warm"]
    mats["fabric_burg"]   = mats["fabric_red"]
    mats["fabric_green"]  = mats["fabric_sage"]
    mats["fabric_cream"]  = mats["bed_white"]
    mats["slate_tile"]    = mats["slate_floor"]
    mats["mosaic_tile"]   = mats["lobby_tile"]
    mats["tex_rug_tudor"] = make_pbr("WND_Tudor_Rug",      (0.32, 0.055, 0.048), rough=0.95, noise=55.0, bump=0.14, spec=0.06)
    mats["monitor_scr"]   = mats["tex_monitor"]
    mats["exit_green"]    = mats["tex_exit"]
    mats["tex_dining_sign"]     = mats["tex_plaque_dining"]
    mats["tex_purdue_crest"]    = mats["tex_tudor_crest"]
    mats["tex_art_campus"]      = mats["tex_art_bell"]
    mats["tex_art_windsor"]     = mats["tex_art_ctyd"]
    mats["tex_menu_portobello"] = mats["tex_menu_porto"]
    mats["tex_menu_burlington"] = mats["tex_menu_mercado"]
    mats["tex_menu_abbey"]      = mats["tex_menu_harvest"]
    mats["tex_menu_chelsea"]    = mats["tex_menu_pizza"]
    mats["tex_menu_piccadilly"] = mats["tex_menu_bakery"]

    return mats
