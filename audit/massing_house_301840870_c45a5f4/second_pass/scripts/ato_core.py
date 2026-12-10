"""Core WORLD (u,v) transform, MeshBuilder, Collegiate Gothic limestone/white-muntin windows, partitions & foliage for Rank 104: ATO."""
from __future__ import annotations

import math
import random
import bmesh
import bpy
from mathutils import Vector

# Exact Purdue GIS FID 785 orthogonal WORLD frame!
ORIGIN_X = -425.2839
ORIGIN_Y = 65.0183
THETA_DEG = 1.4017
THETA_RAD = math.radians(THETA_DEG)
COS_T = math.cos(THETA_RAD)
SIN_T = math.sin(THETA_RAD)


def uv_to_world(u: float, v: float, z: float = 0.0) -> tuple[float, float, float]:
    """Convert orthogonal building (u, v, z) directly into campus WORLD coordinates (kind = massing)."""
    wx = ORIGIN_X + u * COS_T - v * SIN_T
    wy = ORIGIN_Y + u * SIN_T + v * COS_T
    return (wx, wy, z)


class MeshBuilder:
    """Deterministic multi-material bmesh builder with world-scale box-projected UVs and clean outward normals."""

    def __init__(self, name: str, mats: dict[str, bpy.types.Material]) -> None:
        self.name = name
        self.mats = mats
        self.mat_order: list[str] = []
        self.mat_idx: dict[str, int] = {}
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def _slot(self, mat_key: str) -> int:
        if mat_key not in self.mat_idx:
            self.mat_idx[mat_key] = len(self.mat_order)
            self.mat_order.append(mat_key)
        return self.mat_idx[mat_key]

    def _add_face_uv(self, pts_world: list[tuple[float, float, float]], uvs: list[tuple[float, float]], mat_key: str) -> None:
        verts = [self.bm.verts.new(p) for p in pts_world]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return
        f.material_index = self._slot(mat_key)
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv

    def _box_project_uv(self, p: tuple[float, float, float], n: Vector, scale: float) -> tuple[float, float]:
        dx, dy = p[0] - ORIGIN_X, p[1] - ORIGIN_Y
        u = dx * COS_T + dy * SIN_T
        v = -dx * SIN_T + dy * COS_T
        z = p[2]
        nu = abs(n.x * COS_T + n.y * SIN_T)
        nv = abs(-n.x * SIN_T + n.y * COS_T)
        nz = abs(n.z)
        if nz >= nu and nz >= nv:
            return (u * scale, v * scale)
        if nu >= nv:
            return (v * scale, z * scale)
        return (u * scale, z * scale)

    def add_box_uv(
        self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
        mat_key: str, uv_scale: float = 0.48, stretch_uv: bool = False,
    ) -> None:
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        c = [
            uv_to_world(u0, v0, z0), uv_to_world(u1, v0, z0), uv_to_world(u1, v1, z0), uv_to_world(u0, v1, z0),
            uv_to_world(u0, v0, z1), uv_to_world(u1, v0, z1), uv_to_world(u1, v1, z1), uv_to_world(u0, v1, z1),
        ]
        bverts = [self.bm.verts.new(p) for p in c]
        slot = self._slot(mat_key)
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
            pts = [c[i] for i in q]
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)] if stretch_uv else [self._box_project_uv(p, n, uv_scale) for p in pts]
            try:
                f = self.bm.faces.new([bverts[i] for i in q])
            except ValueError:
                continue
            f.material_index = slot
            for loop, uv in zip(f.loops, uvs):
                loop[self.uv_layer].uv = uv

    def add_box_rot_uv(
        self, uc: float, vc: float, z0: float, z1: float,
        lu: float, lv: float, yaw_deg: float, mat_key: str, uv_scale: float = 0.5,
    ) -> None:
        rad = math.radians(yaw_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        hu, hv = 0.5 * lu, 0.5 * lv
        local = [(-hu, -hv), (hu, -hv), (hu, hv), (-hu, hv)]
        b = [uv_to_world(uc + x * ca - y * sa, vc + x * sa + y * ca, z0) for x, y in local]
        t = [uv_to_world(uc + x * ca - y * sa, vc + x * sa + y * ca, z1) for x, y in local]
        c = b + t
        bverts = [self.bm.verts.new(p) for p in c]
        slot = self._slot(mat_key)
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
            pts = [c[i] for i in q]
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            try:
                f = self.bm.faces.new([bverts[i] for i in q])
            except ValueError:
                continue
            f.material_index = slot
            for loop, p in zip(f.loops, pts):
                loop[self.uv_layer].uv = self._box_project_uv(p, n, uv_scale)

    def add_prism_uz(self, poly_uz: list[tuple[float, float]], v0: float, v1: float, mat_key: str, uv_scale: float = 0.48) -> None:
        if v1 <= v0 + 1e-5 or len(poly_uz) < 3:
            return
        area = sum(poly_uz[i][0] * poly_uz[(i + 1) % len(poly_uz)][1] - poly_uz[(i + 1) % len(poly_uz)][0] * poly_uz[i][1] for i in range(len(poly_uz)))
        pts2 = list(poly_uz) if area > 0 else list(reversed(poly_uz))
        k = len(pts2)
        f0 = [uv_to_world(u, v0, z) for u, z in pts2]
        f1 = [uv_to_world(u, v1, z) for u, z in pts2]
        v_0 = [self.bm.verts.new(p) for p in f0]
        v_1 = [self.bm.verts.new(p) for p in f1]
        slot = self._slot(mat_key)
        for vs, pts in ((v_0, f0), (list(reversed(v_1)), list(reversed(f1)))):
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            try:
                f = self.bm.faces.new(vs)
                f.material_index = slot
                for loop, p in zip(f.loops, pts):
                    loop[self.uv_layer].uv = self._box_project_uv(p, n, uv_scale)
            except ValueError:
                pass
        for i in range(k):
            j = (i + 1) % k
            vs = [v_0[j], v_0[i], v_1[i], v_1[j]]
            pts = [f0[j], f0[i], f1[i], f1[j]]
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            try:
                f = self.bm.faces.new(vs)
                f.material_index = slot
                for loop, p in zip(f.loops, pts):
                    loop[self.uv_layer].uv = self._box_project_uv(p, n, uv_scale)
            except ValueError:
                pass

    def add_prism_vz(self, poly_vz: list[tuple[float, float]], u0: float, u1: float, mat_key: str, uv_scale: float = 0.48) -> None:
        if u1 <= u0 + 1e-5 or len(poly_vz) < 3:
            return
        area = sum(poly_vz[i][0] * poly_vz[(i + 1) % len(poly_vz)][1] - poly_vz[(i + 1) % len(poly_vz)][0] * poly_vz[i][1] for i in range(len(poly_vz)))
        pts2 = list(poly_vz) if area > 0 else list(reversed(poly_vz))
        k = len(pts2)
        f0 = [uv_to_world(u0, v, z) for v, z in pts2]
        f1 = [uv_to_world(u1, v, z) for v, z in pts2]
        v_0 = [self.bm.verts.new(p) for p in f0]
        v_1 = [self.bm.verts.new(p) for p in f1]
        slot = self._slot(mat_key)
        for vs, pts in ((list(reversed(v_0)), list(reversed(f0))), (v_1, f1)):
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            try:
                f = self.bm.faces.new(vs)
                f.material_index = slot
                for loop, p in zip(f.loops, pts):
                    loop[self.uv_layer].uv = self._box_project_uv(p, n, uv_scale)
            except ValueError:
                pass
        for i in range(k):
            j = (i + 1) % k
            vs = [v_0[i], v_0[j], v_1[j], v_1[i]]
            pts = [f0[i], f0[j], f1[j], f1[i]]
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            try:
                f = self.bm.faces.new(vs)
                f.material_index = slot
                for loop, p in zip(f.loops, pts):
                    loop[self.uv_layer].uv = self._box_project_uv(p, n, uv_scale)
            except ValueError:
                pass

    def add_quad_3d_thick(
        self, pts_uvz: list[tuple[float, float, float]], thick_z: float, mat_key: str, uv_scale: float = 0.45,
    ) -> None:
        k = len(pts_uvz)
        if k < 3:
            return
        area = sum(pts_uvz[i][0] * pts_uvz[(i + 1) % k][1] - pts_uvz[(i + 1) % k][0] * pts_uvz[i][1] for i in range(k))
        pts = list(pts_uvz) if area > 0 else list(reversed(pts_uvz))
        b = [uv_to_world(u, v, z) for u, v, z in pts]
        t = [uv_to_world(u, v, z + thick_z) for u, v, z in pts]
        vb = [self.bm.verts.new(p) for p in b]
        vt = [self.bm.verts.new(p) for p in t]
        slot = self._slot(mat_key)
        for vs, fpts in ((list(reversed(vb)), list(reversed(b))), (vt, t)):
            n = (Vector(fpts[1]) - Vector(fpts[0])).cross(Vector(fpts[2]) - Vector(fpts[0]))
            try:
                f = self.bm.faces.new(vs)
                f.material_index = slot
                for loop, p in zip(f.loops, fpts):
                    loop[self.uv_layer].uv = self._box_project_uv(p, n, uv_scale)
            except ValueError:
                pass
        for i in range(k):
            j = (i + 1) % k
            vs = [vb[i], vb[j], vt[j], vt[i]]
            fpts = [b[i], b[j], t[j], t[i]]
            n = (Vector(fpts[1]) - Vector(fpts[0])).cross(Vector(fpts[2]) - Vector(fpts[0]))
            try:
                f = self.bm.faces.new(vs)
                f.material_index = slot
                for loop, p in zip(f.loops, fpts):
                    loop[self.uv_layer].uv = self._box_project_uv(p, n, uv_scale)
            except ValueError:
                pass

    def add_cyl_uv(
        self, uc: float, vc: float, z0: float, z1: float,
        r0: float, r1: float, mat_key: str, segs: int = 20, uv_scale: float = 0.6,
    ) -> None:
        b = [uv_to_world(uc + r0 * math.cos(2 * math.pi * i / segs), vc + r0 * math.sin(2 * math.pi * i / segs), z0) for i in range(segs)]
        t = [uv_to_world(uc + r1 * math.cos(2 * math.pi * i / segs), vc + r1 * math.sin(2 * math.pi * i / segs), z1) for i in range(segs)]
        vb = [self.bm.verts.new(p) for p in b]
        vt = [self.bm.verts.new(p) for p in t]
        slot = self._slot(mat_key)
        for vs, fpts in ((list(reversed(vb)), list(reversed(b))), (vt, t)):
            n = (Vector(fpts[1]) - Vector(fpts[0])).cross(Vector(fpts[2]) - Vector(fpts[0]))
            try:
                f = self.bm.faces.new(vs)
                f.material_index = slot
                for loop, p in zip(f.loops, fpts):
                    loop[self.uv_layer].uv = self._box_project_uv(p, n, uv_scale)
            except ValueError:
                pass
        for i in range(segs):
            j = (i + 1) % segs
            vs = [vb[i], vb[j], vt[j], vt[i]]
            fpts = [b[i], b[j], t[j], t[i]]
            n = (Vector(fpts[1]) - Vector(fpts[0])).cross(Vector(fpts[2]) - Vector(fpts[0]))
            try:
                f = self.bm.faces.new(vs)
                f.material_index = slot
                for loop, p in zip(f.loops, fpts):
                    loop[self.uv_layer].uv = self._box_project_uv(p, n, uv_scale)
            except ValueError:
                pass

    def add_sign_quad_uv(
        self, uc: float, vc: float, zc: float, width: float, height: float, face_dir: str, mat_key: str, flip_u: bool = False,
    ) -> None:
        hw, hh = 0.5 * width, 0.5 * height
        if face_dir == "-u":
            pts = [uv_to_world(uc, vc + hw, zc - hh), uv_to_world(uc, vc - hw, zc - hh), uv_to_world(uc, vc - hw, zc + hh), uv_to_world(uc, vc + hw, zc + hh)]
        elif face_dir == "+u":
            pts = [uv_to_world(uc, vc - hw, zc - hh), uv_to_world(uc, vc + hw, zc - hh), uv_to_world(uc, vc + hw, zc + hh), uv_to_world(uc, vc - hw, zc + hh)]
        elif face_dir == "+v":
            pts = [uv_to_world(uc + hw, vc, zc - hh), uv_to_world(uc - hw, vc, zc - hh), uv_to_world(uc - hw, vc, zc + hh), uv_to_world(uc + hw, vc, zc + hh)]
        else:
            pts = [uv_to_world(uc - hw, vc, zc - hh), uv_to_world(uc + hw, vc, zc - hh), uv_to_world(uc + hw, vc, zc + hh), uv_to_world(uc - hw, vc, zc + hh)]
        uvs = [(1.0, 0.0), (0.0, 0.0), (0.0, 1.0), (1.0, 1.0)] if flip_u else [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        self._add_face_uv(pts, uvs, mat_key)

    def add_glass_quad_uv(self, uc: float, vc: float, zc: float, width: float, height: float, out_dir: str, mat_key: str = "glass_arch") -> None:
        self.add_sign_quad_uv(uc, vc, zc, width, height, out_dir, mat_key)

    def add_sphere_uv(self, uc: float, vc: float, zc: float, r: float, mat_key: str, segs: int = 14, rings: int = 8) -> None:
        slot = self._slot(mat_key)
        bot = self.bm.verts.new(uv_to_world(uc, vc, zc - r))
        top = self.bm.verts.new(uv_to_world(uc, vc, zc + r))
        ring_v: list[list] = []
        for ri in range(1, rings):
            phi = -0.5 * math.pi + math.pi * ri / rings
            zr = zc + r * math.sin(phi)
            rr = r * math.cos(phi)
            row = [self.bm.verts.new(uv_to_world(uc + rr * math.cos(2 * math.pi * si / segs), vc + rr * math.sin(2 * math.pi * si / segs), zr)) for si in range(segs)]
            ring_v.append(row)
        for si in range(segs):
            sj = (si + 1) % segs
            for vs in ([bot, ring_v[0][sj], ring_v[0][si]], [ring_v[-1][si], ring_v[-1][sj], top]):
                try:
                    f = self.bm.faces.new(vs)
                    f.material_index = slot
                except ValueError:
                    pass
        for ri in range(len(ring_v) - 1):
            for si in range(segs):
                sj = (si + 1) % segs
                try:
                    f = self.bm.faces.new([ring_v[ri][si], ring_v[ri][sj], ring_v[ri + 1][sj], ring_v[ri + 1][si]])
                    f.material_index = slot
                except ValueError:
                    pass

    def add_branch_seg_uv(self, p0_uvz: tuple[float, float, float], p1_uvz: tuple[float, float, float], r0: float, r1: float, mat_key: str, segs: int = 7) -> None:
        a = Vector(uv_to_world(*p0_uvz))
        b = Vector(uv_to_world(*p1_uvz))
        axis = b - a
        if axis.length < 1e-4:
            return
        axis.normalize()
        ref = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
        t1 = axis.cross(ref).normalized()
        t2 = axis.cross(t1).normalized()
        ring0 = [self.bm.verts.new(tuple(a + (t1 * math.cos(2 * math.pi * i / segs) + t2 * math.sin(2 * math.pi * i / segs)) * r0)) for i in range(segs)]
        ring1 = [self.bm.verts.new(tuple(b + (t1 * math.cos(2 * math.pi * i / segs) + t2 * math.sin(2 * math.pi * i / segs)) * r1)) for i in range(segs)]
        slot = self._slot(mat_key)
        for i in range(segs):
            j = (i + 1) % segs
            try:
                f = self.bm.faces.new([ring0[i], ring0[j], ring1[j], ring1[i]])
                f.material_index = slot
                for loop, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
                    loop[self.uv_layer].uv = uv
            except ValueError:
                pass

    def add_leaf_card_uv(self, center_uvz: tuple[float, float, float], yaw: float, pitch: float, length: float, width: float, mat_key: str) -> None:
        c = Vector(uv_to_world(*center_uvz))
        cy, sy = math.cos(yaw), math.sin(yaw)
        cp, sp = math.cos(pitch), math.sin(pitch)
        fwd = Vector((cy * cp, sy * cp, sp))
        right = Vector((-sy, cy, 0.0))
        hl, hw = 0.5 * length, 0.5 * width
        pts = [tuple(c - fwd * hl), tuple(c + right * hw), tuple(c + fwd * hl), tuple(c - right * hw)]
        self._add_face_uv(pts, [(0.5, 0.0), (1.0, 0.5), (0.5, 1.0), (0.0, 0.5)], mat_key)

    def build_object(self, collection: bpy.types.Collection, parent: bpy.types.Object) -> bpy.types.Object:
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name + "_Mesh")
        self.bm.to_mesh(me)
        self.bm.free()
        for mk in self.mat_order:
            me.materials.append(self.mats[mk])
        ob = bpy.data.objects.new(self.name, me)
        collection.objects.link(ob)
        ob.parent = parent
        return ob


def add_wall_with_openings_uv(
    mb_ext: MeshBuilder, mb_int: MeshBuilder, axis: str, pos_ext: float, out_sign: int,
    s0: float, s1: float, z0: float, z1: float,
    openings: list[tuple[float, float, float, float]], ext_mat: str, int_mat: str = "plaster_warm",
    wall_thick: float = 0.26, ext_thick: float = 0.14,
    int_s0: float | None = None, int_s1: float | None = None,
) -> None:
    """2D-grid exterior masonry + interior plaster wall split around multi-story openings (0 SAT, 0 blocked glazing!)."""
    ops = [(max(s0, a), min(s1, b), max(z0, za), min(z1, zb)) for a, b, za, zb in openings if b > a + 0.01 and zb > za + 0.01]
    is0 = s0 if int_s0 is None else int_s0
    is1 = s1 if int_s1 is None else int_s1

    def _emit(mb: MeshBuilder, a: float, b: float, za: float, zb: float, d0: float, d1: float, mat: str) -> None:
        if b <= a + 0.006 or zb <= za + 0.006:
            return
        if axis == "u":
            mb.add_box_uv(min(d0, d1), max(d0, d1), a, b, za, zb, mat)
        else:
            mb.add_box_uv(a, b, min(d0, d1), max(d0, d1), za, zb, mat)

    e0, e1 = pos_ext, pos_ext - out_sign * ext_thick
    i0, i1 = pos_ext - out_sign * (ext_thick + 0.016), pos_ext - out_sign * wall_thick
    zi0, zi1 = z0 + 0.012, z1 - 0.012
    z_breaks = sorted({z0, z1} | {za for _, _, za, _ in ops} | {zb for _, _, _, zb in ops})
    for zi in range(len(z_breaks) - 1):
        za, zb = z_breaks[zi], z_breaks[zi + 1]
        if zb - za < 0.015:
            continue
        zm = 0.5 * (za + zb)
        band_ops = sorted([(oa, ob) for oa, ob, oza, ozb in ops if oza < zm < ozb])
        merged: list[tuple[float, float]] = []
        for oa, ob in band_ops:
            if merged and oa <= merged[-1][1] + 0.01:
                merged[-1] = (merged[-1][0], max(merged[-1][1], ob))
            else:
                merged.append((oa, ob))
        e_za = za + (0.0028 if zi > 0 else 0.0)
        e_zb = zb - (0.0028 if zi < len(z_breaks) - 2 else 0.0)
        i_za, i_zb = max(zi0, e_za), min(zi1, e_zb)
        cur = s0
        for oa, ob in merged:
            if oa - 0.010 > cur + 0.008:
                _emit(mb_ext, cur, oa - 0.010, e_za, e_zb, e0, e1, ext_mat)
                if int_mat:
                    _emit(mb_int, max(cur, is0), min(oa - 0.010, is1), i_za, i_zb, i0, i1, int_mat)
            cur = ob + 0.010
        if s1 > cur + 0.008:
            _emit(mb_ext, cur, s1, e_za, e_zb, e0, e1, ext_mat)
            if int_mat:
                _emit(mb_int, max(cur, is0), min(s1, is1), i_za, i_zb, i0, i1, int_mat)


def add_gothic_window_uv(
    mb_trim: MeshBuilder, mb_glass: MeshBuilder, mb_int: MeshBuilder,
    axis: str, pos_ext: float, out_sign: int, s0: float, s1: float, z0: float, z1: float,
    cols: int = 3, rows: int = 2, glass_mat: str = "glass_arch",
    wall_thick: float = 0.26, limestone_quoin: bool = True,
) -> None:
    """Authentic Maltese Manor window: warm buff Indiana limestone surround/quoins + crisp WHITE multi-pane wood sash + split Backfacing glass (0 SAT, 0 blocked!)."""
    out_dir = ("+u" if out_sign > 0 else "-u") if axis == "u" else ("+v" if out_sign > 0 else "-v")
    ft = 0.052
    d_fr0 = pos_ext - out_sign * 0.028
    d_fr1 = pos_ext - out_sign * 0.142
    d_gl = pos_ext - out_sign * 0.086
    d_in0 = pos_ext - out_sign * 0.150
    d_in1 = pos_ext - out_sign * (wall_thick + 0.014)

    def _box(mb: MeshBuilder, a: float, b: float, d_a: float, d_b: float, za: float, zb: float, mat: str) -> None:
        if axis == "u":
            mb.add_box_uv(min(d_a, d_b), max(d_a, d_b), a, b, za, zb, mat)
        else:
            mb.add_box_uv(a, b, min(d_a, d_b), max(d_a, d_b), za, zb, mat)

    # Warm buff Indiana limestone lintel, sill & stepped quoin jamb blocks (gsv_01/03/04!)
    if limestone_quoin:
        _box(mb_trim, s0 - 0.12, s1 + 0.12, pos_ext + out_sign * 0.012, pos_ext + out_sign * 0.070, z1 + 0.012, z1 + 0.165, "limestone_trim")
        _box(mb_trim, s0 - 0.12, s1 + 0.12, pos_ext + out_sign * 0.012, pos_ext + out_sign * 0.082, z0 - 0.135, z0 - 0.012, "limestone_trim")
        qh = (z1 - z0) / 5.0
        for k in range(5):
            qw = 0.145 if (k % 2 == 0) else 0.085
            za_q = z0 + k * qh + 0.008
            zb_q = z0 + (k + 1) * qh - 0.008
            _box(mb_trim, s0 - qw, s0 - 0.012, pos_ext + out_sign * 0.012, pos_ext + out_sign * 0.056, za_q, zb_q, "limestone_trim")
            _box(mb_trim, s1 + 0.012, s1 + qw, pos_ext + out_sign * 0.012, pos_ext + out_sign * 0.056, za_q, zb_q, "limestone_trim")
    else:
        _box(mb_trim, s0 - 0.08, s1 + 0.08, pos_ext + out_sign * 0.012, pos_ext + out_sign * 0.062, z1 + 0.012, z1 + 0.12, "limestone_trim")
        _box(mb_trim, s0 - 0.08, s1 + 0.08, pos_ext + out_sign * 0.012, pos_ext + out_sign * 0.072, z0 - 0.10, z0 - 0.012, "limestone_trim")

    # Crisp WHITE exterior wood casement frame sealing brick edge (matching gsv_01/03/04!)
    _box(mb_trim, s0 + 0.004, s0 + ft, d_fr0, d_fr1, z0 + 0.004, z1 - 0.004, "window_white")
    _box(mb_trim, s1 - ft, s1 - 0.004, d_fr0, d_fr1, z0 + 0.004, z1 - 0.004, "window_white")
    _box(mb_trim, s0 + ft + 0.010, s1 - ft - 0.010, d_fr0, d_fr1, z0 + 0.004, z0 + ft, "window_white")
    _box(mb_trim, s0 + ft + 0.010, s1 - ft - 0.010, d_fr0, d_fr1, z1 - ft, z1 - 0.004, "window_white")

    # Interior dark-walnut reveal liners sealing 100% of wall cavity indoors (0 SAT!)
    _box(mb_int, s0 - 0.002, s0 + 0.028, d_in0, d_in1, z0 + 0.036, z1 - 0.036, "walnut_dark")
    _box(mb_int, s1 - 0.028, s1 + 0.002, d_in0, d_in1, z0 + 0.036, z1 - 0.036, "walnut_dark")
    _box(mb_int, s0 - 0.002, s1 + 0.002, d_in0, d_in1, z0 + 0.004, z0 + 0.030, "walnut_dark")
    _box(mb_int, s0 - 0.002, s1 + 0.002, d_in0, d_in1, z1 - 0.030, z1 - 0.004, "walnut_dark")

    # White vertical mullions + optional horizontal transom bar, with glass panes strictly split between every muntin (0 blocked!)
    span_s = (s1 - s0) - 2 * ft
    span_z = (z1 - z0) - 2 * ft
    for k in range(1, cols):
        ms = s0 + ft + span_s * k / cols
        _box(mb_trim, ms - 0.020, ms + 0.020, d_fr0 - out_sign * 0.010, d_fr1 + out_sign * 0.010, z0 + ft + 0.008, z1 - ft - 0.008, "window_white")
    for r in range(1, rows):
        mz = z0 + ft + span_z * r / rows
        for k in range(cols):
            pa = s0 + ft + span_s * k / cols + (0.026 if k > 0 else 0.008)
            pb = s0 + ft + span_s * (k + 1) / cols - (0.026 if k < cols - 1 else 0.008)
            _box(mb_trim, pa, pb, d_fr0 - out_sign * 0.010, d_fr1 + out_sign * 0.010, mz - 0.018, mz + 0.018, "window_white")
    for r in range(rows):
        za_p = z0 + ft + span_z * r / rows + (0.024 if r > 0 else 0.008)
        zb_p = z0 + ft + span_z * (r + 1) / rows - (0.024 if r < rows - 1 else 0.008)
        zc_p, gh = 0.5 * (za_p + zb_p), zb_p - za_p
        for k in range(cols):
            pa = s0 + ft + span_s * k / cols + (0.026 if k > 0 else 0.008)
            pb = s0 + ft + span_s * (k + 1) / cols - (0.026 if k < cols - 1 else 0.008)
            sc_p, gw = 0.5 * (pa + pb), pb - pa
            if gw > 0.07 and gh > 0.07:
                if axis == "u":
                    mb_glass.add_glass_quad_uv(d_gl, sc_p, zc_p, gw, gh, out_dir, glass_mat)
                else:
                    mb_glass.add_glass_quad_uv(sc_p, d_gl, zc_p, gw, gh, out_dir, glass_mat)


def add_baseboard_strip_uv(
    mb: MeshBuilder, axis: str, pos: float, sign: int, s0: float, s1: float, z0: float,
    skips: list[tuple[float, float]] | None = None, mat: str = "walnut_dark",
    height: float = 0.088, thick: float = 0.012,
) -> None:
    """Continuous wood/tile baseboard strip split cleanly around doors/walls (0 SAT!)."""
    d0 = pos + sign * 0.005
    d1 = pos + sign * (0.005 + thick)
    lo, hi = min(d0, d1), max(d0, d1)
    za, zb = z0 + 0.0145, z0 + 0.0145 + height
    intervals = sorted([(max(s0, a), min(s1, b)) for a, b in (skips or []) if b > a + 0.01])
    cur = s0
    for a, b in intervals:
        if a > cur + 0.03:
            if axis == "u":
                mb.add_box_uv(lo, hi, cur, a, za, zb, mat)
            else:
                mb.add_box_uv(cur, a, lo, hi, za, zb, mat)
        cur = max(cur, b)
    if s1 > cur + 0.03:
        if axis == "u":
            mb.add_box_uv(lo, hi, cur, s1, za, zb, mat)
        else:
            mb.add_box_uv(cur, s1, lo, hi, za, zb, mat)


def add_partition_with_doors_uv(
    mb_int: MeshBuilder, axis: str, pos: float, s0: float, s1: float, z0: float, z1: float,
    doors: list[tuple[float, float, float]], mat: str = "plaster_warm", thick: float = 0.14,
    add_baseboard: bool = True, bb_mat: str = "walnut_dark",
) -> None:
    ht = 0.5 * thick
    za_w, zb_w = z0 + 0.0095, z1 - 0.0055
    d_list = sorted(doors)
    cur = s0

    def _w(a: float, b: float, za: float, zb: float, m: str, half_t: float = ht) -> None:
        if b <= a + 0.008 or zb <= za + 0.008:
            return
        if axis == "u":
            mb_int.add_box_uv(pos - half_t, pos + half_t, a, b, za, zb, m)
        else:
            mb_int.add_box_uv(a, b, pos - half_t, pos + half_t, za, zb, m)

    for da, db, dz in d_list:
        zd = z0 + dz if dz < 3.0 else dz
        zd = min(zd, zb_w - 0.06)
        _w(cur, da - 0.006, za_w, zb_w, mat)
        _w(da, db, zd + 0.006, zb_w, mat)
        _w(da, da + 0.034, za_w, zd - 0.044, "walnut_dark", ht + 0.014)
        _w(db - 0.034, db, za_w, zd - 0.044, "walnut_dark", ht + 0.014)
        _w(da, db, zd - 0.036, zd, "walnut_dark", ht + 0.014)
        cur = db + 0.006
    _w(cur, s1, za_w, zb_w, mat)
    if add_baseboard:
        skips = [(da - 0.025, db + 0.025) for da, db, _ in d_list]
        for sgn in (-1, 1):
            add_baseboard_strip_uv(mb_int, axis, pos + sgn * ht, sgn, s0 + 0.12, s1 - 0.12, z0, skips=skips, mat=bb_mat, height=0.088, thick=0.012)


def add_organic_tree_uv(
    mb: MeshBuilder, uc: float, vc: float, z0: float,
    height: float = 8.4, crown_r: float = 3.2, seed: int = 1040,
) -> None:
    rng = random.Random(seed)
    trunk_h = height * 0.36
    mb.add_branch_seg_uv((uc, vc, z0), (uc, vc, z0 + trunk_h), 0.20 * (height / 8.0), 0.13 * (height / 8.0), "bark_brown", segs=8)
    tips: list[tuple[float, float, float]] = []
    for k in range(8):
        ang = 2 * math.pi * k / 8.0 + rng.uniform(-0.22, 0.22)
        reach = crown_r * rng.uniform(0.55, 0.88)
        z_top = z0 + trunk_h + height * rng.uniform(0.34, 0.56)
        p_mid = (uc + reach * 0.55 * math.cos(ang), vc + reach * 0.55 * math.sin(ang), z0 + trunk_h + (z_top - z0 - trunk_h) * 0.52)
        p_tip = (uc + reach * math.cos(ang), vc + reach * math.sin(ang), z_top)
        mb.add_branch_seg_uv((uc, vc, z0 + trunk_h * 0.92), p_mid, 0.085, 0.048, "bark_brown", segs=6)
        mb.add_branch_seg_uv(p_mid, p_tip, 0.048, 0.022, "bark_brown", segs=5)
        tips.extend([p_mid, p_tip])
        ang2 = ang + rng.choice((-0.45, 0.45))
        p_fork = (p_mid[0] + reach * 0.40 * math.cos(ang2), p_mid[1] + reach * 0.40 * math.sin(ang2), z_top - rng.uniform(0.15, 0.55))
        mb.add_branch_seg_uv(p_mid, p_fork, 0.036, 0.018, "bark_brown", segs=5)
        tips.append(p_fork)
    for i in range(1150):
        base = tips[i % len(tips)]
        rr = rng.uniform(0.08, crown_r * 0.44)
        a = rng.uniform(0, 2 * math.pi)
        dz = rng.uniform(-0.55, 0.72)
        pos = (base[0] + rr * math.cos(a), base[1] + rr * math.sin(a), max(z0 + trunk_h * 0.85, base[2] + dz))
        mb.add_leaf_card_uv(pos, rng.uniform(0, 6.28), rng.uniform(-0.7, 0.7), rng.uniform(0.32, 0.50), rng.uniform(0.20, 0.30), rng.choice(("leaf_dark", "leaf_mid", "leaf_light")))


def add_organic_shrub_uv(mb: MeshBuilder, uc: float, vc: float, z0: float, r: float = 0.55, h: float = 0.68, seed: int = 1) -> None:
    rng = random.Random(seed)
    for k in range(6):
        a = 2 * math.pi * k / 6.0 + rng.uniform(-0.3, 0.3)
        mb.add_branch_seg_uv((uc, vc, z0), (uc + r * 0.45 * math.cos(a), vc + r * 0.45 * math.sin(a), z0 + h * 0.55), 0.024, 0.012, "bark_brown", segs=5)
    for _ in range(110):
        rad = r * (rng.random() ** 0.52)
        ang = rng.uniform(0, 2 * math.pi)
        dz = rng.uniform(0.06, h) * (1.0 - 0.32 * (rad / max(r, 0.1)) ** 2)
        mb.add_leaf_card_uv((uc + rad * math.cos(ang), vc + rad * math.sin(ang), z0 + dz), rng.uniform(0, 6.28), rng.uniform(-0.85, 0.85), rng.uniform(0.18, 0.28), rng.uniform(0.12, 0.20), rng.choice(("leaf_dark", "leaf_mid", "leaf_box")))


def add_ceiling_drum_uv(mb: MeshBuilder, uc: float, vc: float, zc: float, r: float = 0.22) -> None:
    mb.add_cyl_uv(uc, vc, zc - 0.048, zc - 0.008, r + 0.022, r + 0.022, "brass_metal", segs=24)
    mb.add_cyl_uv(uc, vc, zc - 0.098, zc - 0.056, r, r, "lamp_shade", segs=24)
