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
        for f in {lf for v in ret["verts"] for lf in v.link_faces}:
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


def glass_quad(mb_g: MeshBuilder, a0, a1, d, z0, z1, facing_plus_d: bool, mat, fr: Frame = IDENTITY):
    """Single glazing quad in the (a=u, d=v) plane with METRIC UVs (u, z) so the leaded-diamond came pattern is true-scale."""
    if facing_plus_d:
        return mb_g.add_quad((a1, d, z0), (a0, d, z0), (a0, d, z1), (a1, d, z1), mat,
                             uvs=((a1, z0), (a0, z0), (a0, z1), (a1, z1)), fr=fr)
    return mb_g.add_quad((a0, d, z0), (a1, d, z0), (a1, d, z1), (a0, d, z1), mat,
                         uvs=((a0, z0), (a1, z0), (a1, z1), (a0, z1)), fr=fr)


def add_opening_liners(mb: MeshBuilder, a0, a1, d0, d1, z0, z1, mat, t=0.02, sill=True, head=True, fr: Frame = IDENTITY):
    """Line the four cut faces of a rectangular wall opening (a in [a0,a1], d in [d0,d1]) -> no exposed brick reveals."""
    dm0, dm1 = min(d0, d1), max(d0, d1)
    mb.add_box(a0, a0 + t, dm0, dm1, z0, z1, mat, fr=fr)
    mb.add_box(a1 - t, a1, dm0, dm1, z0, z1, mat, fr=fr)
    if head:
        mb.add_box(a0 + t, a1 - t, dm0, dm1, z1 - t, z1, mat, fr=fr)
    if sill:
        mb.add_box(a0 + t, a1 - t, dm0, dm1, z0, z0 + t, mat, fr=fr)


def _tudor_window(mb_t: MeshBuilder, mb_g: MeshBuilder, a0, a1, d_ext, d_int, z0, z1, facing_plus_d: bool, mats,
                  n_cols=2, transom=False, frosted=False, surround=True, lintel=True, fr: Frame = IDENTITY):
    """Scholer Collegiate-Tudor window: quoined raised limestone surround, projecting sill, recessed frame plane,
    limestone mullion(s)/transom, dark-bronze casement sash per light, leaded diamond-came glass, limestone exterior
    reveals and plaster interior reveals + stool (no exposed brick jambs, glass recessed 0.15 m behind the face)."""
    s = 1.0 if facing_plus_d else -1.0
    ms, mf, md = mats["limestone"], mats["bronze_frame"], mats["drywall"]
    mg = mats["glass_frosted"] if frosted else mats["glass"]

    def db(aa, ab, da, dbb, za, zb, mat):
        mb_t.add_box(aa, ab, min(da, dbb), max(da, dbb), za, zb, mat, fr=fr)

    d_f = d_ext - s * 0.11            # exterior face of the bronze casement frame
    d_f2 = d_f - s * 0.07             # interior face of the frame
    d_g = d_f - s * 0.035             # glazing plane
    d_in = d_int - s * 0.026          # finished plaster face (matches 0.022 drywall liners)
    lt = 0.02
    # Exterior limestone reveals (jambs + soffit) and interior plaster reveals + painted stool
    db(a0, a0 + lt, d_ext, d_f, z0, z1, ms); db(a1 - lt, a1, d_ext, d_f, z0, z1, ms)
    db(a0 + lt, a1 - lt, d_ext, d_f, z1 - lt, z1, ms)
    db(a0, a0 + lt, d_f2, d_in, z0, z1, md); db(a1 - lt, a1, d_f2, d_in, z0, z1, md)
    db(a0 + lt, a1 - lt, d_f2, d_in, z1 - lt, z1, md)
    db(a0 - 0.05, a1 + 0.05, d_f2, d_in - s * 0.035, z0 - 0.02, z0 + 0.03, mats["trim_white"])
    # Projecting weathered limestone sill
    db(a0 - 0.10, a1 + 0.10, d_f2 + s * 0.005, d_ext + s * 0.10, z0 - 0.09, z0 + 0.02, ms)
    if surround:
        # Raised quoined jambs (alternating long/short blocks) + deep lintel head with drip
        nq = max(3, int(round((z1 - z0) / 0.34)))
        hq = (z1 - z0) / nq
        for k in range(nq):
            wq = 0.27 if k % 2 == 0 else 0.17
            za, zb = z0 + k * hq + 0.006, z0 + (k + 1) * hq - 0.006
            db(a0 - wq, a0, d_ext - s * 0.02, d_ext + s * 0.05, za, zb, ms)
            db(a1, a1 + wq, d_ext - s * 0.02, d_ext + s * 0.05, za, zb, ms)
        db(a0 - 0.30, a1 + 0.30, d_ext - s * 0.02, d_ext + s * 0.06, z1 + 0.004, z1 + 0.25, ms)
        db(a0 - 0.34, a1 + 0.34, d_ext - s * 0.02, d_ext + s * 0.11, z1 + 0.25, z1 + 0.31, ms)
    elif lintel:
        db(a0 - 0.10, a1 + 0.10, d_ext - s * 0.02, d_ext + s * 0.035, z1 + 0.004, z1 + 0.20, ms)
    # Limestone mullions + transom spanning frame-back to face
    mw = 0.11
    span = (a1 - a0) - 2 * lt
    edges = [a0 + lt + k * span / n_cols for k in range(n_cols + 1)]
    for k in range(1, n_cols):
        db(edges[k] - mw * 0.5, edges[k] + mw * 0.5, d_f2, d_ext - s * 0.004, z0 + 0.02, z1 - lt, ms)
    z_split = (z0 + 0.70 * (z1 - z0)) if transom else None
    if z_split:
        db(a0 + lt, a1 - lt, d_f2, d_ext - s * 0.004, z_split - 0.05, z_split + 0.05, ms)
    z_bands = [(z0 + 0.02, z_split - 0.05), (z_split + 0.05, z1 - lt)] if z_split else [(z0 + 0.02, z1 - lt)]
    sw = 0.045
    for k in range(n_cols):
        la0 = edges[k] + (mw * 0.5 if k > 0 else 0.0)
        la1 = edges[k + 1] - (mw * 0.5 if k < n_cols - 1 else 0.0)
        if la1 - la0 < 0.16:
            continue
        for za, zb in z_bands:
            if zb - za < 0.16:
                continue
            # Dark-bronze casement sash (4 rails) + glazing
            db(la0 + GAP, la1 - GAP, d_f, d_f2, za + GAP, za + sw, mf)
            db(la0 + GAP, la1 - GAP, d_f, d_f2, zb - sw, zb - GAP, mf)
            db(la0 + GAP, la0 + sw, d_f, d_f2, za + sw + GAP, zb - sw - GAP, mf)
            db(la1 - sw, la1 - GAP, d_f, d_f2, za + sw + GAP, zb - sw - GAP, mf)
            glass_quad(mb_g, la0 + sw + GAP, la1 - sw - GAP, d_g, za + sw + GAP, zb - sw - GAP, facing_plus_d, mg, fr=fr)


def add_tudor_win_u(mb_t: MeshBuilder, mb_g: MeshBuilder, u0, u1, v_ext, v_int, z0, z1,
                    facing_plus_v: bool, mats, n_cols=2, transom=False, frosted=False, surround=True, lintel=True,
                    fr: Frame = IDENTITY):
    """Tudor window in a wall running along U (exterior face at v_ext, interior face at v_int)."""
    _tudor_window(mb_t, mb_g, u0, u1, v_ext, v_int, z0, z1, facing_plus_v, mats, n_cols, transom, frosted,
                  surround, lintel, fr)


def add_tudor_win_v(mb_t: MeshBuilder, mb_g: MeshBuilder, v0, v1, u_ext, u_int, z0, z1,
                    facing_plus_u: bool, mats, n_cols=2, transom=False, frosted=False, surround=True, lintel=True,
                    fr: Frame = IDENTITY):
    """Tudor window in a wall running along V: evaluated in a +90deg child frame where (a, d) = (v, -u)."""
    fr90 = fr.child(0.0, 0.0, 90.0)
    _tudor_window(mb_t, mb_g, v0, v1, -u_ext, -u_int, z0, z1, not facing_plus_u, mats, n_cols, transom, frosted,
                  surround, lintel, fr90)


def add_extrude_az(mb: MeshBuilder, poly_az, d0, d1, mat, uv_scale=0.5, fr: Frame = IDENTITY):
    """Extrude a simple 2D profile given in (a=u, z) along the frame's d (=v) axis into a closed solid."""
    n = len(poly_az)
    if n < 3:
        return
    mi = mb.mat_idx(mat)
    va = [mb._v((p[0], d0, p[1]), fr) for p in poly_az]
    vb = [mb._v((p[0], d1, p[1]), fr) for p in poly_az]
    fa = mb.bm.faces.new(list(reversed(va))); fa.material_index = mi
    fb = mb.bm.faces.new(vb); fb.material_index = mi
    for fc, pts in ((fa, list(reversed(poly_az))), (fb, poly_az)):
        for loop, p in zip(fc.loops, pts):
            loop[mb.uv_layer].uv = (p[0] * uv_scale, p[1] * uv_scale)
    dd = abs(d1 - d0) * uv_scale
    acc = 0.0
    for i in range(n):
        j = (i + 1) % n
        L = math.hypot(poly_az[j][0] - poly_az[i][0], poly_az[j][1] - poly_az[i][1]) * uv_scale
        f = mb.bm.faces.new([va[i], va[j], vb[j], vb[i]]); f.material_index = mi
        for loop, uv in zip(f.loops, [(acc, 0), (acc + L, 0), (acc + L, dd), (acc, dd)]):
            loop[mb.uv_layer].uv = uv
        acc += L


def tudor_arch_pts(a, zs, rise, n=12):
    """Four-centred (Tudor) arch intrados from (-a, zs) over the apex (0, zs+rise) to (+a, zs)."""
    pts = []
    for i in range(n + 1):
        x = -a + 2.0 * a * i / n
        sx = min(1.0, abs(x) / a)
        z = zs + rise * (0.55 * (1.0 - sx) + 0.45 * math.sqrt(max(0.0, 1.0 - sx * sx)))
        pts.append((x, z))
    return pts


def add_tudor_arch_portal(mb_t: MeshBuilder, a_door, zs, rise, A, z_top, d_front, d_back, z_base, mats,
                          door_d=(-0.16, -0.22), facing_plus_d=True, label=True, fr: Frame = IDENTITY):
    """Carved limestone Tudor-arched portal: solid jamb+spandrel surround (two closed halves), label/hood mould with
    drop ends, and a single dark-oak arched plank door with a small dark lite, iron strap hinges and ring pull."""
    ms = mats["limestone"]
    arch = tudor_arch_pts(a_door, zs, rise, 12)
    left = [(-A, z_base), (-a_door, z_base)] + [p for p in arch if p[0] <= 1e-6] + [(0.0, z_top), (-A, z_top)]
    right = [(a_door, z_base), (A, z_base), (A, z_top), (0.0, z_top), (0.0, zs + rise)] + [p for p in arch if p[0] > 1e-6]
    add_extrude_az(mb_t, left, d_front, d_back, ms, fr=fr)
    add_extrude_az(mb_t, right, d_front, d_back, ms, fr=fr)
    s = 1.0 if facing_plus_d else -1.0
    df = max(d_front, d_back) if facing_plus_d else min(d_front, d_back)
    # Chamfered inner arch roll (thin projecting moulding band following the arch)
    for i in range(len(arch) - 1):
        (x0, z0), (x1, z1) = arch[i], arch[i + 1]
        mb_t.add_beam((x0 * 1.06, df + s * 0.02, z0 + 0.06), (x1 * 1.06, df + s * 0.02, z1 + 0.06), 0.06, 0.10, ms, fr=fr)
    if label:
        mb_t.add_box(-A - 0.10, A + 0.10, min(df - s * 0.02, df + s * 0.12), max(df - s * 0.02, df + s * 0.12), z_top, z_top + 0.14, ms, fr=fr)
        for sx in (-1, 1):
            xa, xb = sorted((sx * (A + 0.10), sx * (A - 0.06)))
            mb_t.add_box(xa, xb, min(df - s * 0.02, df + s * 0.12), max(df - s * 0.02, df + s * 0.12), z_top - 0.42, z_top + 0.002, ms, fr=fr)
            # carved square label stop
            mb_t.add_box(xa - 0.02, xb + 0.02, min(df, df + s * 0.15), max(df, df + s * 0.15), z_top - 0.54, z_top - 0.42, ms, fr=fr)
    # Single dark-oak arched plank door
    a_l = a_door - 0.01
    leaf = [(-a_l, z_base + 0.005), (a_l, z_base + 0.005)] + [p for p in reversed(tudor_arch_pts(a_l, zs, rise - 0.01, 12))]
    add_extrude_az(mb_t, leaf, door_d[0], door_d[1], mats["door_oak_dk"], fr=fr)
    dface = max(door_d) if facing_plus_d else min(door_d)
    for k in range(1, 6):
        x = -a_l + 2 * a_l * k / 6.0
        # r03: dark recessed plank joints (were lighter walnut strips that read as tan stripes on the dark-oak leaf)
        mb_t.add_box(x - 0.006, x + 0.006, min(dface, dface + s * 0.004), max(dface, dface + s * 0.004), z_base + 0.06, zs - 0.05, mats["iron_black"], fr=fr)
    for zh in (z_base + 0.45, zs - 0.35):
        mb_t.add_box(-a_l + 0.04, -a_l * 0.15, min(dface, dface + s * 0.014), max(dface, dface + s * 0.014), zh, zh + 0.06, mats["iron_black"], fr=fr)
    lz0, lz1 = zs - 0.55, zs - 0.12
    mb_t.add_box(-0.16, 0.16, min(dface - s * 0.004, dface + s * 0.012), max(dface - s * 0.004, dface + s * 0.012), lz0, lz1, mats["iron_black"], fr=fr)
    mb_t.add_box(-0.13, 0.13, min(dface, dface + s * 0.016), max(dface, dface + s * 0.016), lz0 + 0.03, lz1 - 0.03, mats["glass_dark_lite"], fr=fr)
    mb_t.add_cyl_v(a_l * 0.55, dface, dface + s * 0.05, z_base + 1.05, 0.05, mats["iron_black"], segs=10, fr=fr)


def add_iron_lantern(mb_t: MeshBuilder, cu, cv, z_mid, out_sign, mats, fr: Frame = IDENTITY):
    """Wall-bracket black wrought-iron Tudor lantern with warm glowing lite (cv = wall face, projects out_sign*v)."""
    s = out_sign
    mi = mats["iron_black"]
    vb0, vb1 = sorted((cv, cv + s * 0.30))
    mb_t.add_box(cu - 0.03, cu + 0.03, vb0, vb1, z_mid + 0.30, z_mid + 0.34, mi, fr=fr)
    vc = cv + s * 0.30
    mb_t.add_cyl_z(cu, vc, z_mid - 0.24, z_mid - 0.20, 0.13, mi, segs=8, fr=fr)
    mb_t.add_cyl_z(cu, vc, z_mid - 0.20, z_mid + 0.18, 0.10, mats["led_warm"], segs=8, r_top=0.12, fr=fr)
    for k in range(4):
        ang = math.pi * 0.25 + k * math.pi * 0.5
        mb_t.add_box(cu + 0.11 * math.cos(ang) - 0.012, cu + 0.11 * math.cos(ang) + 0.012,
                     vc + 0.11 * math.sin(ang) - 0.012, vc + 0.11 * math.sin(ang) + 0.012, z_mid - 0.20, z_mid + 0.18, mi, fr=fr)
    mb_t.add_cyl_z(cu, vc, z_mid + 0.18, z_mid + 0.34, 0.15, mi, segs=8, r_top=0.02, fr=fr)


def offset_convex_ring(ring, t):
    """Inset a convex CCW polygon ring by distance t (positive = inward)."""
    n = len(ring)
    lines = []
    for i in range(n):
        (x0, y0), (x1, y1) = ring[i], ring[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L  # inward normal for CCW ring
        lines.append(((x0 + nx * t, y0 + ny * t), (dx, dy)))
    out = []
    for i in range(n):
        (p, d), (q, e) = lines[i - 1], lines[i]
        den = d[0] * e[1] - d[1] * e[0]
        if abs(den) < 1e-9:
            out.append(q); continue
        tt = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
        out.append((p[0] + d[0] * tt, p[1] + d[1] * tt))
    return out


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
    if not isinstance(a6, str):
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
    for k in range(210):
        ang = seed * 2.17 + k * 2.39996; frac = k / 209.0
        rr = rad * (0.10 + 0.88 * math.sqrt(frac))
        zf = z0 + 0.04 + h * (0.12 + 0.88 * (1.0 - 0.50 * frac) * (0.76 + 0.24 * math.sin(k * 1.9 + seed)))
        ca, sa = math.cos(ang), math.sin(ang); px, py = -sa, ca
        L = rad * (0.24 + 0.09 * math.sin(k * 2.7)); W = rad * (0.13 + 0.05 * math.cos(k * 1.7))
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
                    mat_bark=None, mat_fol=None, seed=1, n_cards=480, fr: Frame = IDENTITY):
    """Mature deciduous campus shade tree: tapered trunk, 5 scaffold limbs with forks, and ~14 irregular ellipsoidal
    foliage clumps of randomly oriented leaf cards (3 tonal leaf materials) -> volumetric, non-blobby canopy."""
    import random
    rng = random.Random(9173 + seed * 131)
    if height is not None:
        scale = height / 6.0
    bark_m = mat_bark if mat_bark is not None else mats["bark"]
    lm = [mat_fol, mat_fol, mat_fol] if mat_fol is not None else [mats["leaf_green"], mats["leaf_mid"], mats["leaf_sun"]]
    zf = z0 + 2.2 * scale
    mb.add_cyl_z(cu, cv, z0 + GAP, zf, 0.25 * scale, bark_m, segs=10, r_top=0.15 * scale, fr=fr)
    mb.add_cyl_z(cu, cv, z0 + GAP, z0 + 0.35 * scale, 0.36 * scale, bark_m, segs=10, r_top=0.25 * scale, fr=fr)
    crown_c = (cu, cv, z0 + 5.0 * scale)
    R_h, R_v = 3.0 * scale, 2.3 * scale
    clumps = []
    n_limb = 5
    for li in range(n_limb):
        ang = seed * 1.3 + li * (2 * math.pi / n_limb) + rng.uniform(-0.3, 0.3)
        reach = rng.uniform(1.4, 2.1) * scale
        p0 = (cu, cv, zf - 0.1 * scale)
        p1 = (cu + reach * math.cos(ang), cv + reach * math.sin(ang), z0 + rng.uniform(4.0, 4.9) * scale)
        _add_branch(mb, p0, p1, 0.10 * scale, 0.04 * scale, bark_m, segs=6, fr=fr)
        for si in (-1, 1):
            a2 = ang + si * rng.uniform(0.35, 0.7)
            p2 = (p1[0] + 0.9 * scale * math.cos(a2), p1[1] + 0.9 * scale * math.sin(a2), p1[2] + rng.uniform(0.4, 0.9) * scale)
            _add_branch(mb, p1, p2, 0.04 * scale, 0.015 * scale, bark_m, segs=5, fr=fr)
            clumps.append(p2)
        clumps.append(p1)
    clumps.append((cu, cv, z0 + 6.3 * scale))
    clumps.append((cu + 0.5 * scale, cv - 0.4 * scale, z0 + 5.6 * scale))
    for ci, (px, py, pz) in enumerate(clumps):
        # pull clump centres onto the crown ellipsoid for a coherent silhouette
        dx, dy, dz = px - crown_c[0], py - crown_c[1], pz - crown_c[2]
        k = math.sqrt((dx / R_h) ** 2 + (dy / R_h) ** 2 + (dz / R_v) ** 2) or 1.0
        f = 0.72 / k if k > 0.72 else 1.0
        cx, cy, cz = crown_c[0] + dx * f, crown_c[1] + dy * f, crown_c[2] + dz * f
        rx = rng.uniform(1.05, 1.45) * scale; rz = rx * rng.uniform(0.62, 0.8)
        for k2 in range(n_cards):
            # point biased towards the clump surface
            while True:
                x, y, z = rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)
                r2 = x * x + y * y + z * z
                if 0.25 < r2 <= 1.0:
                    break
            r = r2 ** 0.25
            lx, ly, lz = cx + x / r * rx * rng.uniform(0.75, 1.0), cy + y / r * rx * rng.uniform(0.75, 1.0), cz + z / r * rz * rng.uniform(0.75, 1.0)
            th = rng.uniform(0, 2 * math.pi); ph = rng.uniform(-0.9, 0.9)
            t1 = (math.cos(th), math.sin(th), 0.0)
            t2 = (-math.sin(th) * math.sin(ph), math.cos(th) * math.sin(ph), math.cos(ph))
            sz = rng.uniform(0.10, 0.16) * scale
            a, b = sz * 0.5, sz * 0.32
            mat = lm[0] if lz < cz - rz * 0.3 else lm[(k2 + ci) % 3] if lz < cz + rz * 0.3 else lm[2 if k2 % 3 else 1]
            mb.add_quad((lx - t1[0] * a, ly - t1[1] * a, lz - t1[2] * a),
                        (lx - t2[0] * b, ly - t2[1] * b, lz - t2[2] * b),
                        (lx + t1[0] * a, ly + t1[1] * a, lz + t1[2] * a),
                        (lx + t2[0] * b, ly + t2[1] * b, lz + t2[2] * b), mat, fr=fr)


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
    mats["slate_roof"]  = make_brick("WND_Slate_Roof",      (0.040, 0.038, 0.040), (0.021, 0.022, 0.025), (0.010, 0.010, 0.012), 5.6, 0.60, 0.26, 0.94, 0.40, 0.5, 0.0, 2.2, 0.014, spec=0.12)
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
            # Leaded diamond cames from METRIC UVs (u, z): lines where |fract(a)-0.5| > 0.44 on two diagonals
            tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])
            def mth(op, a, b=None, va=None, vb=None):
                n = nt.nodes.new("ShaderNodeMath"); n.operation = op
                if a is not None: nt.links.new(a, n.inputs[0])
                else: n.inputs[0].default_value = va
                if b is not None: nt.links.new(b, n.inputs[1])
                elif vb is not None: n.inputs[1].default_value = vb
                return n.outputs[0]
            xs = mth("MULTIPLY", sep.outputs["X"], vb=6.25); ys = mth("MULTIPLY", sep.outputs["Y"], vb=4.17)
            lines = []
            for comb in ("ADD", "SUBTRACT"):
                q = mth(comb, xs, ys)
                f = mth("ABSOLUTE", mth("SUBTRACT", mth("FRACT", q), vb=0.5))
                lines.append(mth("GREATER_THAN", f, vb=0.44))
            lead_fac = mth("MAXIMUM", lines[0], lines[1])
            lead = nt.nodes.new("ShaderNodeBsdfPrincipled")
            lead.inputs["Base Color"].default_value = (0.035, 0.034, 0.033, 1.0)
            lead.inputs["Roughness"].default_value = 0.55; lead.inputs["Metallic"].default_value = 0.6
            mix2 = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(lead_fac, mix2.inputs["Fac"])
            nt.links.new(mix.outputs["Shader"], mix2.inputs[1]); nt.links.new(lead.outputs["BSDF"], mix2.inputs[2])
            nt.links.new(mix2.outputs["Shader"], out.inputs["Surface"])
        else:
            bsdf.inputs["Emission Color"].default_value = (0.94, 0.96, 0.98, 1.0); bsdf.inputs["Emission Strength"].default_value = 0.20
            nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m

    # 3. Architectural, Tudor Interior, Dining Court & Site PBR Materials
    mats["limestone"]    = make_pbr("WND_Indiana_Limestone", (0.60, 0.565, 0.49), rough=0.76, noise=18.0, bump=0.06, spec=0.20)
    mats["bronze_frame"] = make_pbr("WND_Dark_Bronze",       (0.092, 0.070, 0.048), rough=0.36, metal=0.70)
    mats["copper_dk"]    = make_pbr("WND_Copper_Weathered_Brown", (0.13, 0.078, 0.050), rough=0.48, metal=0.62, noise=22.0, bump=0.05)
    mats["glass_dark_lite"] = make_pbr("WND_Door_Lite_DarkGlass", (0.020, 0.024, 0.028), rough=0.06, spec=0.6)
    mats["copper_pat"]   = make_pbr("WND_Copper_Patina",     (0.18, 0.36, 0.29), rough=0.52, metal=0.55, noise=20.0, bump=0.06)
    mats["door_oak_dk"]  = make_pbr("WND_Door_DarkOak",      (0.030, 0.017, 0.009), rough=0.62, noise=22.0, bump=0.02, spec=0.30)
    mats["roof_tpo"]     = make_pbr("WND_Roof_TPO_Gray",     (0.54, 0.55, 0.56), rough=0.86, noise=16.0, bump=0.04, spec=0.14)
    mats["concrete"]     = make_pbr("WND_Concrete_Plaza",    (0.58, 0.56, 0.52), rough=0.82, noise=18.0, bump=0.06, spec=0.18)
    mats["asphalt"]      = make_pbr("WND_Asphalt_Drive",     (0.12, 0.125, 0.13), rough=0.90, noise=32.0, bump=0.12)
    mats["petunia_pink"] = make_pbr("WND_Petunia_Pink",      (0.68, 0.045, 0.24), rough=0.72, noise=42.0, bump=0.22)
    mats["bronze_stat"]  = make_pbr("WND_Sculpture_Bronze",  (0.070, 0.058, 0.042), rough=0.50, metal=0.72, noise=24.0, bump=0.04)
    mats["bark"]         = make_pbr("WND_Bark",              (0.055, 0.045, 0.036), rough=0.90, noise=22.0, bump=0.16)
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
    # Food in the stainless hotel pans (mottled, bumpy -> reads as real food, not flat slabs)
    mats["food_pasta"]   = make_pbr("WND_Food_Pasta",        (0.78, 0.55, 0.20), rough=0.55, noise=60.0, bump=0.35)
    mats["food_greens"]  = make_pbr("WND_Food_Greens",       (0.12, 0.30, 0.06), rough=0.60, noise=70.0, bump=0.40)
    mats["food_sauce"]   = make_pbr("WND_Food_Tomato",       (0.52, 0.08, 0.03), rough=0.38, noise=50.0, bump=0.30)
    mats["food_roast"]   = make_pbr("WND_Food_Roast",        (0.34, 0.16, 0.06), rough=0.52, noise=55.0, bump=0.45)
    mats["food_rice"]    = make_pbr("WND_Food_Rice",         (0.86, 0.82, 0.70), rough=0.70, noise=90.0, bump=0.35)
    mats["food_corn"]    = make_pbr("WND_Food_Corn",         (0.85, 0.66, 0.12), rough=0.50, noise=80.0, bump=0.40)
    # Plain (unleaded) clear glass for sneeze guards / interior glazing
    gp = bpy.data.materials.new("WND_Glass_Plain"); gp.use_nodes = True
    gnt = gp.node_tree; gnt.nodes.clear()
    gout = gnt.nodes.new("ShaderNodeOutputMaterial"); gb = gnt.nodes.new("ShaderNodeBsdfPrincipled")
    gb.inputs["Base Color"].default_value = (0.80, 0.86, 0.86, 1.0); gb.inputs["Roughness"].default_value = 0.02
    gb.inputs["Alpha"].default_value = 0.16; gb.inputs["IOR"].default_value = 1.50
    gnt.links.new(gb.outputs["BSDF"], gout.inputs["Surface"])
    mats["glass_plain"] = gp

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
        ("tex_rug_woven",     "WND_Rug_Woven.png",        0.94, 0.0),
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
    mats["tex_rug_tudor"] = mats["tex_rug_woven"]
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
