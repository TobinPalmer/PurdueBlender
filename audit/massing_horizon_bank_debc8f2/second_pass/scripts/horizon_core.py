"""Core geometry primitives, WORLD (u,v) transform, organic multi-frond foliage & furniture for Rank 231: Horizon Bank."""
from __future__ import annotations

import math
import random
import bmesh
import bpy
from mathutils import Vector

# Exact Indiana Statewide Building Footprint OID 430274 orthogonal WORLD frame!
ORIGIN_X = -732.8585
ORIGIN_Y = 2257.1061
THETA_DEG = -0.807
THETA_RAD = math.radians(THETA_DEG)
COS_T = math.cos(THETA_RAD)
SIN_T = math.sin(THETA_RAD)


def uv_to_world(u: float, v: float, z: float = 0.0) -> tuple[float, float, float]:
    """Convert orthogonal building (u, v, z) directly into campus WORLD coordinates (kind = massing)."""
    wx = ORIGIN_X + u * COS_T - v * SIN_T
    wy = ORIGIN_Y + u * SIN_T + v * COS_T
    return (wx, wy, z)


class MeshBuilder:
    """Deterministic multi-material bmesh builder with automatic world-scale box-projected UVs and face normals."""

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
        # Transform world point back to building (u, v, z) for distortion-free brick/stone alignment!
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
        self,
        u0: float, u1: float,
        v0: float, v1: float,
        z0: float, z1: float,
        mat_key: str,
        uv_scale: float = 0.45,
        stretch_uv: bool = False,
    ) -> None:
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        c = [
            uv_to_world(u0, v0, z0), uv_to_world(u1, v0, z0), uv_to_world(u1, v1, z0), uv_to_world(u0, v1, z0),
            uv_to_world(u0, v0, z1), uv_to_world(u1, v0, z1), uv_to_world(u1, v1, z1), uv_to_world(u0, v1, z1),
        ]
        bverts = [self.bm.verts.new(p) for p in c]
        slot = self._slot(mat_key)
        quads = [
            (0, 3, 2, 1), (4, 5, 6, 7),
            (0, 1, 5, 4), (2, 3, 7, 6),
            (1, 2, 6, 5), (3, 0, 4, 7),
        ]
        for q in quads:
            pts = [c[i] for i in q]
            v0p, v1p, v2p = Vector(pts[0]), Vector(pts[1]), Vector(pts[2])
            n = (v1p - v0p).cross(v2p - v0p)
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
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
            pts = [c[i] for i in q]
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            self._add_face_uv(pts, [self._box_project_uv(p, n, uv_scale) for p in pts], mat_key)

    def add_prism_uz(self, poly_uz: list[tuple[float, float]], v0: float, v1: float, mat_key: str, uv_scale: float = 0.45) -> None:
        """Extrude convex 2D (u, z) polygon along v ∈ [v0, v1]."""
        if v1 <= v0 + 1e-5 or len(poly_uz) < 3:
            return
        # Ensure CCW in (u, z)
        area = sum(poly_uz[i][0] * poly_uz[(i + 1) % len(poly_uz)][1] - poly_uz[(i + 1) % len(poly_uz)][0] * poly_uz[i][1] for i in range(len(poly_uz)))
        pts2 = list(poly_uz) if area > 0 else list(reversed(poly_uz))
        k = len(pts2)
        f0 = [uv_to_world(u, v0, z) for u, z in pts2]
        f1 = [uv_to_world(u, v1, z) for u, z in pts2]
        for pts in (f0, list(reversed(f1))):
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            self._add_face_uv(pts, [self._box_project_uv(p, n, uv_scale) for p in pts], mat_key)
        for i in range(k):
            j = (i + 1) % k
            pts = [f0[j], f0[i], f1[i], f1[j]]
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            self._add_face_uv(pts, [self._box_project_uv(p, n, uv_scale) for p in pts], mat_key)

    def add_prism_vz(self, poly_vz: list[tuple[float, float]], u0: float, u1: float, mat_key: str, uv_scale: float = 0.45) -> None:
        """Extrude convex 2D (v, z) polygon along u ∈ [u0, u1]."""
        if u1 <= u0 + 1e-5 or len(poly_vz) < 3:
            return
        area = sum(poly_vz[i][0] * poly_vz[(i + 1) % len(poly_vz)][1] - poly_vz[(i + 1) % len(poly_vz)][0] * poly_vz[i][1] for i in range(len(poly_vz)))
        pts2 = list(poly_vz) if area > 0 else list(reversed(poly_vz))
        k = len(pts2)
        f0 = [uv_to_world(u0, v, z) for v, z in pts2]
        f1 = [uv_to_world(u1, v, z) for v, z in pts2]
        for pts in (list(reversed(f0)), f1):
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            self._add_face_uv(pts, [self._box_project_uv(p, n, uv_scale) for p in pts], mat_key)
        for i in range(k):
            j = (i + 1) % k
            pts = [f0[i], f0[j], f1[j], f1[i]]
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            self._add_face_uv(pts, [self._box_project_uv(p, n, uv_scale) for p in pts], mat_key)

    def add_poly_extrude_z(self, poly_uv: list[tuple[float, float]], z0: float, z1: float, mat_key: str, uv_scale: float = 0.45) -> None:
        if z1 <= z0 + 1e-5 or len(poly_uv) < 3:
            return
        area = sum(poly_uv[i][0] * poly_uv[(i + 1) % len(poly_uv)][1] - poly_uv[(i + 1) % len(poly_uv)][0] * poly_uv[i][1] for i in range(len(poly_uv)))
        pts2 = list(poly_uv) if area > 0 else list(reversed(poly_uv))
        k = len(pts2)
        b = [uv_to_world(u, v, z0) for u, v in pts2]
        t = [uv_to_world(u, v, z1) for u, v in pts2]
        for pts in (list(reversed(b)), t):
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            self._add_face_uv(pts, [self._box_project_uv(p, n, uv_scale) for p in pts], mat_key)
        for i in range(k):
            j = (i + 1) % k
            pts = [b[i], b[j], t[j], t[i]]
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            self._add_face_uv(pts, [self._box_project_uv(p, n, uv_scale) for p in pts], mat_key)

    def add_quad_3d_thick(
        self, pts_uvz: list[tuple[float, float, float]], thick_z: float, mat_key: str, uv_scale: float = 0.45,
    ) -> None:
        """Sloped roof quad/polygon given in building (u, v, z) extruded vertically by +thick_z."""
        k = len(pts_uvz)
        if k < 3:
            return
        # Ensure CCW in (u, v) so top face points +Z
        area = sum(pts_uvz[i][0] * pts_uvz[(i + 1) % k][1] - pts_uvz[(i + 1) % k][0] * pts_uvz[i][1] for i in range(k))
        pts = list(pts_uvz) if area > 0 else list(reversed(pts_uvz))
        b = [uv_to_world(u, v, z) for u, v, z in pts]
        t = [uv_to_world(u, v, z + thick_z) for u, v, z in pts]
        for face in (list(reversed(b)), t):
            n = (Vector(face[1]) - Vector(face[0])).cross(Vector(face[2]) - Vector(face[0]))
            self._add_face_uv(face, [self._box_project_uv(p, n, uv_scale) for p in face], mat_key)
        for i in range(k):
            j = (i + 1) % k
            face = [b[i], b[j], t[j], t[i]]
            n = (Vector(face[1]) - Vector(face[0])).cross(Vector(face[2]) - Vector(face[0]))
            self._add_face_uv(face, [self._box_project_uv(p, n, uv_scale) for p in face], mat_key)

    def add_cyl_uv(
        self, uc: float, vc: float, z0: float, z1: float,
        r0: float, r1: float, mat_key: str, segs: int = 20, uv_scale: float = 0.6,
    ) -> None:
        b = [uv_to_world(uc + r0 * math.cos(2 * math.pi * i / segs), vc + r0 * math.sin(2 * math.pi * i / segs), z0) for i in range(segs)]
        t = [uv_to_world(uc + r1 * math.cos(2 * math.pi * i / segs), vc + r1 * math.sin(2 * math.pi * i / segs), z1) for i in range(segs)]
        for face in (list(reversed(b)), t):
            n = (Vector(face[1]) - Vector(face[0])).cross(Vector(face[2]) - Vector(face[0]))
            self._add_face_uv(face, [self._box_project_uv(p, n, uv_scale) for p in face], mat_key)
        for i in range(segs):
            j = (i + 1) % segs
            face = [b[i], b[j], t[j], t[i]]
            n = (Vector(face[1]) - Vector(face[0])).cross(Vector(face[2]) - Vector(face[0]))
            self._add_face_uv(face, [self._box_project_uv(p, n, uv_scale) for p in face], mat_key)

    def add_sign_quad_uv(self, uc: float, vc: float, zc: float, width: float, height: float, face_dir: str, mat_key: str) -> None:
        """Unmirrored upright UV-mapped sign/screen/artwork quad facing +u/-u/+v/-v."""
        hw, hh = 0.5 * width, 0.5 * height
        if face_dir == "-u":
            pts = [uv_to_world(uc, vc + hw, zc - hh), uv_to_world(uc, vc - hw, zc - hh), uv_to_world(uc, vc - hw, zc + hh), uv_to_world(uc, vc + hw, zc + hh)]
        elif face_dir == "+u":
            pts = [uv_to_world(uc, vc - hw, zc - hh), uv_to_world(uc, vc + hw, zc - hh), uv_to_world(uc, vc + hw, zc + hh), uv_to_world(uc, vc - hw, zc + hh)]
        elif face_dir == "+v":
            pts = [uv_to_world(uc + hw, vc, zc - hh), uv_to_world(uc - hw, vc, zc - hh), uv_to_world(uc - hw, vc, zc + hh), uv_to_world(uc + hw, vc, zc + hh)]
        else:  # "-v"
            pts = [uv_to_world(uc - hw, vc, zc - hh), uv_to_world(uc + hw, vc, zc - hh), uv_to_world(uc + hw, vc, zc + hh), uv_to_world(uc - hw, vc, zc + hh)]
        self._add_face_uv(pts, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)], mat_key)

    def add_glass_quad_uv(self, uc: float, vc: float, zc: float, width: float, height: float, out_dir: str, mat_key: str = "glass_arch") -> None:
        """Single-sheet Backfacing glazing quad with outward normal strictly aligned with out_dir!"""
        self.add_sign_quad_uv(uc, vc, zc, width, height, out_dir, mat_key)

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
        ring0 = [tuple(a + (t1 * math.cos(2 * math.pi * i / segs) + t2 * math.sin(2 * math.pi * i / segs)) * r0) for i in range(segs)]
        ring1 = [tuple(b + (t1 * math.cos(2 * math.pi * i / segs) + t2 * math.sin(2 * math.pi * i / segs)) * r1) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            self._add_face_uv([ring0[i], ring0[j], ring1[j], ring1[i]], [(0, 0), (1, 0), (1, 1), (0, 1)], mat_key)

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
    mb_ext: MeshBuilder,
    mb_int: MeshBuilder,
    axis: str,
    pos_ext: float,
    out_sign: int,
    s0: float,
    s1: float,
    z0: float,
    z1: float,
    openings: list[tuple[float, float, float, float]],
    ext_mat: str,
    int_mat: str = "plaster_warm",
    wall_thick: float = 0.26,
    ext_thick: float = 0.14,
) -> None:
    """Split exterior masonry + interior plaster wall cleanly around openings (ZERO SAT overlap, ZERO raw brick indoors!)."""
    ops = sorted([(max(s0, a), min(s1, b), max(z0, za), min(z1, zb)) for a, b, za, zb in openings if b > a + 0.01 and zb > za + 0.01])

    def _emit_slab(mb: MeshBuilder, a: float, b: float, za: float, zb: float, d0: float, d1: float, mat: str) -> None:
        if b <= a + 0.004 or zb <= za + 0.004:
            return
        if axis == "u":
            mb.add_box_uv(min(d0, d1), max(d0, d1), a, b, za, zb, mat)
        else:
            mb.add_box_uv(a, b, min(d0, d1), max(d0, d1), za, zb, mat)

    e0, e1 = pos_ext, pos_ext - out_sign * ext_thick
    i0, i1 = pos_ext - out_sign * (ext_thick + 0.016), pos_ext - out_sign * wall_thick

    cur = s0
    for oa, ob, oza, ozb in ops:
        if oa > cur + 0.012:
            _emit_slab(mb_ext, cur, oa - 0.012, z0, z1, e0, e1, ext_mat)
            if int_mat:
                _emit_slab(mb_int, cur, oa - 0.012, z0 + 0.095, z1 - 0.012, i0, i1, int_mat)
        if oza > z0 + 0.012:
            _emit_slab(mb_ext, oa, ob, z0, oza - 0.012, e0, e1, ext_mat)
            if int_mat and oza > z0 + 0.110:
                _emit_slab(mb_int, oa, ob, z0 + 0.095, oza - 0.012, i0, i1, int_mat)
        if ozb < z1 - 0.012:
            _emit_slab(mb_ext, oa, ob, ozb + 0.012, z1, e0, e1, ext_mat)
            if int_mat:
                _emit_slab(mb_int, oa, ob, ozb + 0.012, z1 - 0.012, i0, i1, int_mat)
        cur = ob + 0.012
    if cur < s1 - 0.012:
        _emit_slab(mb_ext, cur, s1, z0, z1, e0, e1, ext_mat)
        if int_mat:
            _emit_slab(mb_int, cur, s1, z0 + 0.095, z1 - 0.012, i0, i1, int_mat)


def add_commercial_window_uv(
    mb_trim: MeshBuilder,
    mb_glass: MeshBuilder,
    mb_int: MeshBuilder,
    axis: str,
    pos_ext: float,
    out_sign: int,
    s0: float,
    s1: float,
    z0: float,
    z1: float,
    cols: int = 1,
    has_transom: bool = True,
    glass_mat: str = "glass_arch",
    wall_thick: float = 0.26,
    add_limestone_lintel: bool = True,
    add_limestone_sill: bool = True,
) -> None:
    """Dark-bronze commercial bank window w/ limestone lintel/sill, full-depth interior jamb liners & single-sheet Backfacing glass."""
    out_dir = ("+u" if out_sign > 0 else "-u") if axis == "u" else ("+v" if out_sign > 0 else "-v")
    ft = 0.052
    d_fr0 = pos_ext - out_sign * 0.036
    d_fr1 = pos_ext - out_sign * 0.142
    d_gl = pos_ext - out_sign * 0.088
    d_in0 = pos_ext - out_sign * 0.150
    d_in1 = pos_ext - out_sign * (wall_thick + 0.014)

    def _box(mb: MeshBuilder, a: float, b: float, d_a: float, d_b: float, za: float, zb: float, mat: str) -> None:
        if axis == "u":
            mb.add_box_uv(min(d_a, d_b), max(d_a, d_b), a, b, za, zb, mat)
        else:
            mb.add_box_uv(a, b, min(d_a, d_b), max(d_a, d_b), za, zb, mat)

    if add_limestone_lintel:
        _box(mb_trim, s0 - 0.08, s1 + 0.08, pos_ext + out_sign * 0.016, pos_ext + out_sign * 0.078, z1 + 0.014, z1 + 0.165, "limestone_trim")
    if add_limestone_sill:
        _box(mb_trim, s0 - 0.06, s1 + 0.06, pos_ext + out_sign * 0.016, pos_ext + out_sign * 0.084, z0 - 0.118, z0 - 0.014, "limestone_trim")

    # Dark-bronze perimeter frame cleanly inset inside opening (>= 12 mm joints -> 0 SAT!)
    _box(mb_trim, s0 + 0.004, s0 + ft, d_fr0, d_fr1, z0 + 0.004, z1 - 0.004, "bronze_frame")
    _box(mb_trim, s1 - ft, s1 - 0.004, d_fr0, d_fr1, z0 + 0.004, z1 - 0.004, "bronze_frame")
    _box(mb_trim, s0 + ft + 0.012, s1 - ft - 0.012, d_fr0, d_fr1, z0 + 0.004, z0 + ft, "bronze_frame")
    _box(mb_trim, s0 + ft + 0.012, s1 - ft - 0.012, d_fr0, d_fr1, z1 - ft, z1 - 0.004, "bronze_frame")

    # Interior warm walnut reveal liners sealing 100% of wall cavity & brick edges indoors (8 mm clear of bronze frame & plaster -> 0 SAT!)
    _box(mb_int, s0 - 0.004, s0 + 0.028, d_in0, d_in1, z0 + 0.038, z1 - 0.038, "walnut_trim")
    _box(mb_int, s1 - 0.028, s1 + 0.004, d_in0, d_in1, z0 + 0.038, z1 - 0.038, "walnut_trim")
    _box(mb_int, s0 - 0.004, s1 + 0.004, d_in0, d_in1, z0 - 0.004, z0 + 0.030, "walnut_trim")
    _box(mb_int, s0 - 0.004, s1 + 0.004, d_in0, d_in1, z1 - 0.030, z1 + 0.004, "walnut_trim")

    # Vertical mullions & optional transom bar
    span = (s1 - s0) - 2 * ft
    zt = z1 - 0.46 if (has_transom and (z1 - z0) > 1.55) else None
    if zt is not None:
        _box(mb_trim, s0 + ft + 0.008, s1 - ft - 0.008, d_fr0 - out_sign * 0.012, d_fr1 + out_sign * 0.012, zt - 0.022, zt + 0.022, "bronze_frame")
    for k in range(1, cols):
        ms = s0 + ft + span * k / cols
        if zt is not None:
            _box(mb_trim, ms - 0.020, ms + 0.020, d_fr0 - out_sign * 0.012, d_fr1 + out_sign * 0.012, z0 + ft + 0.008, zt - 0.030, "bronze_frame")
            _box(mb_trim, ms - 0.020, ms + 0.020, d_fr0 - out_sign * 0.012, d_fr1 + out_sign * 0.012, zt + 0.030, z1 - ft - 0.008, "bronze_frame")
        else:
            _box(mb_trim, ms - 0.020, ms + 0.020, d_fr0 - out_sign * 0.012, d_fr1 + out_sign * 0.012, z0 + ft + 0.008, z1 - ft - 0.008, "bronze_frame")

    # Single-sheet Backfacing glazing cleanly centered in opening
    sc = 0.5 * (s0 + s1)
    zc = 0.5 * (z0 + z1)
    gw = (s1 - s0) - 2 * ft - 0.016
    gh = (z1 - z0) - 2 * ft - 0.016
    if axis == "u":
        mb_glass.add_glass_quad_uv(d_gl, sc, zc, gw, gh, out_dir, glass_mat)
    else:
        mb_glass.add_glass_quad_uv(sc, d_gl, zc, gw, gh, out_dir, glass_mat)


def add_partition_with_doors_uv(
    mb_int: MeshBuilder, axis: str, pos: float, s0: float, s1: float, z0: float, z1: float,
    doors: list[tuple[float, float, float]], mat: str = "plaster_warm", thick: float = 0.14,
) -> None:
    """Interior wall partition with walnut-cased unobstructed doorways (>=8 mm clear of floor/ceiling/jambs -> 0 SAT!)."""
    ht = 0.5 * thick
    za_w, zb_w = z0 + 0.008, z1 - 0.008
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
        _w(cur, da - 0.008, za_w, zb_w, mat)
        _w(da, db, dz + 0.008, zb_w, mat)
        # Crisp walnut door jamb casing (clean 8 mm separation from lintel/side jambs!)
        _w(da, da + 0.034, za_w, dz - 0.044, "walnut_trim", ht + 0.014)
        _w(db - 0.034, db, za_w, dz - 0.044, "walnut_trim", ht + 0.014)
        _w(da, db, dz - 0.036, dz, "walnut_trim", ht + 0.014)
        cur = db + 0.008
    _w(cur, s1, za_w, zb_w, mat)


def add_organic_tree_uv(
    mb: MeshBuilder, uc: float, vc: float, z0: float,
    height: float = 6.2, crown_r: float = 2.6, seed: int = 231, flowering: bool = False,
) -> None:
    """Organic branching hardwood / flowering serviceberry tree with 520 thin angled leaf cards (ZERO blobs!)."""
    rng = random.Random(seed)
    trunk_h = height * 0.38
    mb.add_branch_seg_uv((uc, vc, z0), (uc, vc, z0 + trunk_h), 0.16 * (height / 6.0), 0.11 * (height / 6.0), "bark_brown", segs=8)
    n_limbs = 7
    tips: list[tuple[float, float, float]] = []
    for k in range(n_limbs):
        ang = 2 * math.pi * k / n_limbs + rng.uniform(-0.22, 0.22)
        reach = crown_r * rng.uniform(0.55, 0.88)
        z_top = z0 + trunk_h + height * rng.uniform(0.32, 0.54)
        p_mid = (uc + reach * 0.55 * math.cos(ang), vc + reach * 0.55 * math.sin(ang), z0 + trunk_h + (z_top - z0 - trunk_h) * 0.52)
        p_tip = (uc + reach * math.cos(ang), vc + reach * math.sin(ang), z_top)
        mb.add_branch_seg_uv((uc, vc, z0 + trunk_h * 0.92), p_mid, 0.075, 0.045, "bark_brown", segs=6)
        mb.add_branch_seg_uv(p_mid, p_tip, 0.045, 0.022, "bark_brown", segs=5)
        tips.extend([p_mid, p_tip])
        # Secondary fork
        ang2 = ang + rng.choice((-0.45, 0.45))
        p_fork = (p_mid[0] + reach * 0.42 * math.cos(ang2), p_mid[1] + reach * 0.42 * math.sin(ang2), z_top - rng.uniform(0.1, 0.5))
        mb.add_branch_seg_uv(p_mid, p_fork, 0.036, 0.018, "bark_brown", segs=5)
        tips.append(p_fork)
    mats = ("blossom_white", "blossom_cream", "leaf_mid") if flowering else ("leaf_dark", "leaf_mid", "leaf_light")
    n_leaves = 480 if not flowering else 420
    for i in range(n_leaves):
        base = tips[i % len(tips)]
        rr = rng.uniform(0.15, crown_r * 0.58)
        a = rng.uniform(0, 2 * math.pi)
        dz = rng.uniform(-0.65, 0.85)
        pos = (base[0] + rr * math.cos(a), base[1] + rr * math.sin(a), max(z0 + trunk_h * 0.85, base[2] + dz))
        mb.add_leaf_card_uv(pos, rng.uniform(0, 6.28), rng.uniform(-0.7, 0.7), rng.uniform(0.28, 0.46), rng.uniform(0.16, 0.28), rng.choice(mats))


def add_organic_shrub_uv(mb: MeshBuilder, uc: float, vc: float, z0: float, r: float = 0.58, h: float = 0.72, seed: int = 1) -> None:
    """Lush rounded dark-green organic multi-frond boxwood shrub (120 angled leaf sprigs, ZERO polyhedral spheres!)."""
    rng = random.Random(seed)
    for k in range(6):
        a = 2 * math.pi * k / 6.0 + rng.uniform(-0.3, 0.3)
        mb.add_branch_seg_uv((uc, vc, z0), (uc + r * 0.48 * math.cos(a), vc + r * 0.48 * math.sin(a), z0 + h * 0.58), 0.026, 0.012, "bark_brown", segs=5)
    for _ in range(120):
        rad = r * (rng.random() ** 0.52)
        ang = rng.uniform(0, 2 * math.pi)
        dz = rng.uniform(0.06, h) * (1.0 - 0.32 * (rad / max(r, 0.1)) ** 2)
        mb.add_leaf_card_uv((uc + rad * math.cos(ang), vc + rad * math.sin(ang), z0 + dz), rng.uniform(0, 6.28), rng.uniform(-0.85, 0.85), rng.uniform(0.18, 0.30), rng.uniform(0.13, 0.21), rng.choice(("leaf_dark", "leaf_mid", "leaf_box")))


def add_ceiling_drum_uv(mb: MeshBuilder, uc: float, vc: float, zc: float, r: float = 0.24) -> None:
    mb.add_cyl_uv(uc, vc, zc - 0.048, zc - 0.008, r + 0.025, r + 0.025, "brass_metal", segs=24)
    mb.add_cyl_uv(uc, vc, zc - 0.102, zc - 0.056, r, r, "lamp_shade", segs=24)


def add_ceiling_troffer_uv(mb: MeshBuilder, uc: float, vc: float, zc: float, lu: float = 1.18, lv: float = 0.58) -> None:
    hu, hv = 0.5 * lu, 0.5 * lv
    mb.add_box_uv(uc - hu - 0.03, uc + hu + 0.03, vc - hv - 0.03, vc + hv + 0.03, zc - 0.036, zc - 0.008, "stainless_brushed")
    mb.add_box_uv(uc - hu, uc + hu, vc - hv, vc + hv, zc - 0.054, zc - 0.044, "lamp_shade")
