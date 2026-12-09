"""Core rotated-frame geometry engine, MeshBuilder, architectural openings & furniture helpers for Schowe House (Rank 219)."""
from __future__ import annotations

import math
import random
from typing import Iterable, Sequence
import bpy

# Exact Purdue GIS FID 295 orthogonal axis (+20.04 deg CCW)
THETA_DEG = 20.04
THETA_RAD = math.radians(THETA_DEG)
COS_T = math.cos(THETA_RAD)
SIN_T = math.sin(THETA_RAD)


def uv_to_local(u: float, v: float) -> tuple[float, float]:
    return (u * COS_T - v * SIN_T, u * SIN_T + v * COS_T)


def local_to_uv(lx: float, ly: float) -> tuple[float, float]:
    return (lx * COS_T + ly * SIN_T, -lx * SIN_T + ly * COS_T)


def uvw_to_local(u: float, v: float, z: float) -> tuple[float, float, float]:
    lx, ly = uv_to_local(u, v)
    return (lx, ly, z)


class MeshBuilder:
    """Fast O(1) mesh builder with per-face materials & UVs, emitting directly in local (lx, ly, z)."""

    def __init__(self, name: str):
        self.name = name
        self.verts: list[tuple[float, float, float]] = []
        self.faces: list[tuple[int, ...]] = []
        self.face_uvs: list[list[tuple[float, float]]] = []
        self.face_mats: list[int] = []
        self.mat_index: dict[str, int] = {}
        self.mat_names: list[str] = []

    def _mat_id(self, mat_name: str) -> int:
        idx = self.mat_index.get(mat_name)
        if idx is None:
            idx = len(self.mat_names)
            self.mat_index[mat_name] = idx
            self.mat_names.append(mat_name)
        return idx

    def add_face_local(
        self,
        pts_local: Sequence[tuple[float, float, float]],
        mat_name: str,
        uvs: Sequence[tuple[float, float]] | None = None,
    ) -> None:
        if len(pts_local) < 3:
            return
        base = len(self.verts)
        self.verts.extend(pts_local)
        self.faces.append(tuple(range(base, base + len(pts_local))))
        self.face_mats.append(self._mat_id(mat_name))
        if uvs is not None:
            self.face_uvs.append(list(uvs))
        else:
            # Auto box-projected UVs using rotated (u, v, z) so brick/wood/slate stay aligned!
            p0, p1, p2 = pts_local[0], pts_local[1], pts_local[2]
            e1 = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
            e2 = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2])
            nx = e1[1] * e2[2] - e1[2] * e2[1]
            ny = e1[2] * e2[0] - e1[0] * e2[2]
            nz = e1[0] * e2[1] - e1[1] * e2[0]
            nu, nv = local_to_uv(nx, ny)
            anu, anv, anz = abs(nu), abs(nv), abs(nz)
            fuv: list[tuple[float, float]] = []
            for lx, ly, z in pts_local:
                u, v = local_to_uv(lx, ly)
                if anz >= anu and anz >= anv:
                    fuv.append((u * 0.5, v * 0.5))
                elif anu >= anv:
                    fuv.append((v * 0.5, z * 0.5))
                else:
                    fuv.append((u * 0.5, z * 0.5))
            self.face_uvs.append(fuv)

    def add_face_uv(
        self,
        pts_uvz: Sequence[tuple[float, float, float]],
        mat_name: str,
        uvs: Sequence[tuple[float, float]] | None = None,
    ) -> None:
        self.add_face_local([uvw_to_local(u, v, z) for (u, v, z) in pts_uvz], mat_name, uvs=uvs)

    def add_box_uv(
        self,
        u0: float,
        u1: float,
        v0: float,
        v1: float,
        z0: float,
        z1: float,
        mat: str,
        uv_scale: float = 0.5,
        skip_faces: Iterable[str] = (),
    ) -> None:
        if u1 < u0:
            u0, u1 = u1, u0
        if v1 < v0:
            v0, v1 = v1, v0
        if z1 < z0:
            z0, z1 = z1, z0
        if (u1 - u0) < 1e-5 or (v1 - v0) < 1e-5 or (z1 - z0) < 1e-5:
            return
        skip = set(skip_faces)
        du, dv, dz = (u1 - u0) * uv_scale, (v1 - v0) * uv_scale, (z1 - z0) * uv_scale
        p000 = uvw_to_local(u0, v0, z0)
        p100 = uvw_to_local(u1, v0, z0)
        p110 = uvw_to_local(u1, v1, z0)
        p010 = uvw_to_local(u0, v1, z0)
        p001 = uvw_to_local(u0, v0, z1)
        p101 = uvw_to_local(u1, v0, z1)
        p111 = uvw_to_local(u1, v1, z1)
        p011 = uvw_to_local(u0, v1, z1)
        if "-z" not in skip:
            self.add_face_local([p000, p010, p110, p100], mat, [(0, 0), (0, dv), (du, dv), (du, 0)])
        if "+z" not in skip:
            self.add_face_local([p001, p101, p111, p011], mat, [(0, 0), (du, 0), (du, dv), (0, dv)])
        if "-v" not in skip:
            self.add_face_local([p000, p100, p101, p001], mat, [(0, 0), (du, 0), (du, dz), (0, dz)])
        if "+v" not in skip:
            self.add_face_local([p110, p010, p011, p111], mat, [(0, 0), (du, 0), (du, dz), (0, dz)])
        if "-u" not in skip:
            self.add_face_local([p010, p000, p001, p011], mat, [(0, 0), (dv, 0), (dv, dz), (0, dz)])
        if "+u" not in skip:
            self.add_face_local([p100, p110, p111, p101], mat, [(0, 0), (dv, 0), (dv, dz), (0, dz)])

    def add_box_rot_uv(
        self,
        cu: float,
        cv: float,
        z0: float,
        z1: float,
        su: float,
        sv: float,
        yaw_deg: float,
        mat: str,
        uv_scale: float = 0.5,
    ) -> None:
        rad = math.radians(yaw_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        hu, hv = su * 0.5, sv * 0.5
        corners = [(-hu, -hv), (hu, -hv), (hu, hv), (-hu, hv)]
        b = [uvw_to_local(cu + x * ca - y * sa, cv + x * sa + y * ca, z0) for x, y in corners]
        t = [uvw_to_local(cu + x * ca - y * sa, cv + x * sa + y * ca, z1) for x, y in corners]
        du, dv, dz = su * uv_scale, sv * uv_scale, (z1 - z0) * uv_scale
        self.add_face_local([b[0], b[3], b[2], b[1]], mat, [(0, 0), (0, dv), (du, dv), (du, 0)])
        self.add_face_local([t[0], t[1], t[2], t[3]], mat, [(0, 0), (du, 0), (du, dv), (0, dv)])
        for i in range(4):
            j = (i + 1) % 4
            w = du if (i % 2 == 0) else dv
            self.add_face_local([b[i], b[j], t[j], t[i]], mat, [(0, 0), (w, 0), (w, dz), (0, dz)])

    def add_prism_uv(self, poly_uv: Sequence[tuple[float, float]], z0: float, z1: float, mat: str) -> None:
        pts = list(poly_uv)
        area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        if area < 0:
            pts.reverse()
        bot = [uvw_to_local(u, v, z0) for u, v in pts]
        top = [uvw_to_local(u, v, z1) for u, v in pts]
        self.add_face_local(list(reversed(bot)), mat)
        self.add_face_local(top, mat)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            self.add_face_local([bot[i], bot[j], top[j], top[i]], mat)

    def add_prism_uz(self, poly_uz: Sequence[tuple[float, float]], v0: float, v1: float, mat: str) -> None:
        if v1 < v0:
            v0, v1 = v1, v0
        pts = list(poly_uz)
        area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        if area < 0:
            pts.reverse()
        # poly CCW in (u, z): normal of (u, v0, z) in CCW order is -v!
        f_neg = [uvw_to_local(u, v0, z) for u, z in pts]
        f_pos = [uvw_to_local(u, v1, z) for u, z in pts]
        self.add_face_local(f_neg, mat)
        self.add_face_local(list(reversed(f_pos)), mat)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            self.add_face_local([f_neg[j], f_neg[i], f_pos[i], f_pos[j]], mat)

    def add_prism_vz(self, poly_vz: Sequence[tuple[float, float]], u0: float, u1: float, mat: str) -> None:
        if u1 < u0:
            u0, u1 = u1, u0
        pts = list(poly_vz)
        area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        if area < 0:
            pts.reverse()
        # poly CCW in (v, z): normal of (u1, v, z) in CCW order is +u!
        f_neg = [uvw_to_local(u0, v, z) for v, z in pts]
        f_pos = [uvw_to_local(u1, v, z) for v, z in pts]
        self.add_face_local(list(reversed(f_neg)), mat)
        self.add_face_local(f_pos, mat)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            self.add_face_local([f_pos[j], f_pos[i], f_neg[i], f_neg[j]], mat)

    def add_cyl_uv(
        self,
        cu: float,
        cv: float,
        z0: float,
        z1: float,
        r0: float,
        r1: float,
        mat: str,
        segs: int = 12,
        caps: bool = True,
    ) -> None:
        ring0, ring1 = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            ring0.append(uvw_to_local(cu + r0 * ca, cv + r0 * sa, z0))
            ring1.append(uvw_to_local(cu + r1 * ca, cv + r1 * sa, z1))
        for i in range(segs):
            j = (i + 1) % segs
            self.add_face_local([ring0[i], ring0[j], ring1[j], ring1[i]], mat)
        if caps and r0 > 1e-4:
            self.add_face_local(list(reversed(ring0)), mat)
        if caps and r1 > 1e-4:
            self.add_face_local(ring1, mat)

    def add_ellipsoid_uv(
        self,
        cu: float,
        cv: float,
        cz: float,
        ru: float,
        rv: float,
        rz: float,
        mat: str,
        rings: int = 6,
        segs: int = 10,
    ) -> None:
        pts_rings = []
        for ir in range(1, rings):
            phi = -math.pi * 0.5 + math.pi * ir / rings
            cphi, sphi = math.cos(phi), math.sin(phi)
            ring = []
            for s in range(segs):
                th = 2.0 * math.pi * s / segs
                ring.append(uvw_to_local(cu + ru * cphi * math.cos(th), cv + rv * cphi * math.sin(th), cz + rz * sphi))
            pts_rings.append(ring)
        south = uvw_to_local(cu, cv, cz - rz)
        north = uvw_to_local(cu, cv, cz + rz)
        for s in range(segs):
            sn = (s + 1) % segs
            self.add_face_local([south, pts_rings[0][sn], pts_rings[0][s]], mat)
            self.add_face_local([north, pts_rings[-1][s], pts_rings[-1][sn]], mat)
        for ir in range(len(pts_rings) - 1):
            r0, r1 = pts_rings[ir], pts_rings[ir + 1]
            for s in range(segs):
                sn = (s + 1) % segs
                self.add_face_local([r0[s], r0[sn], r1[sn], r1[s]], mat)

    def add_sign_quad_uv(
        self,
        cu: float,
        cv: float,
        cz: float,
        w: float,
        h: float,
        face_dir: str,
        mat: str,
    ) -> None:
        """Guaranteed outward-normal, un-mirrored textured sign/artwork quad."""
        hw, hh = w * 0.5, h * 0.5
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        if face_dir == "+u":
            pts = [(cu, cv - hw, cz - hh), (cu, cv + hw, cz - hh), (cu, cv + hw, cz + hh), (cu, cv - hw, cz + hh)]
        elif face_dir == "-u":
            pts = [(cu, cv + hw, cz - hh), (cu, cv - hw, cz - hh), (cu, cv - hw, cz + hh), (cu, cv + hw, cz + hh)]
        elif face_dir == "+v":
            pts = [(cu + hw, cv, cz - hh), (cu - hw, cv, cz - hh), (cu - hw, cv, cz + hh), (cu + hw, cv, cz + hh)]
        elif face_dir == "-v":
            pts = [(cu - hw, cv, cz - hh), (cu + hw, cv, cz - hh), (cu + hw, cv, cz + hh), (cu - hw, cv, cz + hh)]
        else:
            raise ValueError(f"Unknown face_dir: {face_dir}")
        self.add_face_uv(pts, mat, uvs=uvs)

    def add_glass_quad_uv(
        self,
        cu: float,
        cv: float,
        cz: float,
        w: float,
        h: float,
        face_dir: str,
        mat: str = "glass_arch",
    ) -> None:
        self.add_sign_quad_uv(cu, cv, cz, w, h, face_dir, mat)

    def build_object(self, col: bpy.types.Collection, mats: dict[str, bpy.types.Material], parent: bpy.types.Object | None = None) -> bpy.types.Object:
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts, [], self.faces)
        for mname in self.mat_names:
            mesh.materials.append(mats[mname])
        uv_layer = mesh.uv_layers.new(name="UVMap")
        for poly, m_idx, uvs in zip(mesh.polygons, self.face_mats, self.face_uvs):
            poly.material_index = m_idx
            poly.use_smooth = False
            for loop_idx, uv in zip(poly.loop_indices, uvs):
                uv_layer.data[loop_idx].uv = uv
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        col.objects.link(obj)
        if parent is not None:
            obj.parent = parent
        return obj


def add_tudor_window_uv(
    mb_trim: MeshBuilder,
    mb_glass: MeshBuilder,
    mb_int: MeshBuilder,
    axis: str,
    coord_fixed: float,
    out_sign: int,
    t0: float,
    t1: float,
    z0: float,
    z1: float,
    cols: int = 2,
    rows: int = 3,
    glass_mat: str = "glass_arch",
    sill_mat: str = "limestone_trim",
) -> None:
    """Multi-pane dark-bronze Tudor casement/picture window with limestone sill, interior wood casing & single-sheet glass."""
    w = t1 - t0
    h = z1 - z0
    tc = 0.5 * (t0 + t1)
    zc = 0.5 * (z0 + z1)
    ft = 0.055  # outer bronze frame thickness
    fd = 0.24   # full wall-depth bronze/wood jamb liner so ZERO raw exterior brick shows in any interior reveal!
    f_out = coord_fixed + out_sign * 0.018
    f_in = coord_fixed - out_sign * (fd - 0.018)
    f0, f1 = min(f_out, f_in), max(f_out, f_in)
    g_pos = coord_fixed - out_sign * 0.045
    face_dir = (("+u" if out_sign > 0 else "-u") if axis == "u" else ("+v" if out_sign > 0 else "-v"))

    def box(a0: float, a1: float, b0: float, b1: float, za: float, zb: float, mat: str, target: MeshBuilder = mb_trim) -> None:
        if axis == "u":
            target.add_box_uv(a0, a1, b0, b1, za, zb, mat)
        else:
            target.add_box_uv(b0, b1, a0, a1, za, zb, mat)

    # Outer frame perimeter (4 non-overlapping bars)
    box(f0, f1, t0, t1, z0, z0 + ft, "bronze_frame")
    box(f0, f1, t0, t1, z1 - ft, z1, "bronze_frame")
    box(f0, f1, t0, t0 + ft, z0 + ft + 0.002, z1 - ft - 0.002, "bronze_frame")
    box(f0, f1, t1 - ft, t1, z0 + ft + 0.002, z1 - ft - 0.002, "bronze_frame")

    # Limestone sill & header lintel on exterior face (clear of frame)
    sill_a0 = coord_fixed + out_sign * 0.022
    sill_a1 = coord_fixed + out_sign * 0.085
    box(min(sill_a0, sill_a1), max(sill_a0, sill_a1), t0 - 0.06, t1 + 0.06, z0 - 0.09, z0 - 0.004, sill_mat)
    box(min(sill_a0, sill_a1), max(sill_a0, sill_a1), t0 - 0.05, t1 + 0.05, z1 + 0.004, z1 + 0.11, sill_mat)

    # Interior wood trim casing on inner wall face (0.24 m inward from exterior face)
    in_face = coord_fixed - out_sign * 0.24
    ic0, ic1 = min(in_face - out_sign * 0.025, in_face - out_sign * 0.002), max(in_face - out_sign * 0.025, in_face - out_sign * 0.002)
    cw = 0.07
    box(ic0, ic1, t0 - cw, t1 + cw, z0 - cw, z0 - 0.003, "walnut_trim", mb_int)
    box(ic0, ic1, t0 - cw, t1 + cw, z1 + 0.003, z1 + cw, "walnut_trim", mb_int)
    box(ic0, ic1, t0 - cw, t0 - 0.003, z0, z1, "walnut_trim", mb_int)
    box(ic0, ic1, t1 + 0.003, t1 + cw, z0, z1, "walnut_trim", mb_int)

    # Mullions (slim Tudor muntins, clearly offset from glass sheet by 4 mm so 0 SAT!)
    m0 = g_pos + out_sign * 0.006
    m1 = g_pos + out_sign * 0.032
    ma, mb_ = min(m0, m1), max(m0, m1)
    for c in range(1, cols):
        tm = t0 + w * c / cols
        box(ma, mb_, tm - 0.014, tm + 0.014, z0 + ft + 0.004, z1 - ft - 0.004, "bronze_frame")
    for r in range(1, rows):
        zm = z0 + h * r / rows
        # Split horizontal bars cleanly between vertical mullions so 0/0 SAT!
        for c in range(cols):
            seg0 = t0 + w * c / cols + (0.016 if c > 0 else ft + 0.004)
            seg1 = t0 + w * (c + 1) / cols - (0.016 if c < cols - 1 else ft + 0.004)
            if seg1 > seg0 + 0.01:
                box(ma, mb_, seg0, seg1, zm - 0.012, zm + 0.012, "bronze_frame")

    # Single-sheet architectural glass (slightly inset inside frame, 0 overlap!)
    if axis == "u":
        mb_glass.add_glass_quad_uv(g_pos, tc, zc, w - 2 * ft - 0.01, h - 2 * ft - 0.01, face_dir, glass_mat)
    else:
        mb_glass.add_glass_quad_uv(tc, g_pos, zc, w - 2 * ft - 0.01, h - 2 * ft - 0.01, face_dir, glass_mat)


def add_wall_with_openings_uv(
    mb_ext: MeshBuilder,
    mb_int: MeshBuilder,
    axis: str,
    ext_face: float,
    out_sign: int,
    t0: float,
    t1: float,
    z0: float,
    z1: float,
    openings: Sequence[tuple[float, float, float, float]],
    ext_mat: str,
    int_mat: str = "plaster_warm",
    wall_thick: float = 0.24,
    ext_thick: float = 0.14,
) -> None:
    """Two-layer wall (outer masonry/siding + inner warm plaster, 2 mm gap between layers -> 0 SAT) with crisp cutouts."""
    if t1 < t0:
        t0, t1 = t1, t0
    int_thick = wall_thick - ext_thick - 0.004
    e0 = ext_face
    e1 = ext_face - out_sign * ext_thick
    i0 = ext_face - out_sign * (ext_thick + 0.004)
    i1 = ext_face - out_sign * wall_thick
    ea, eb = min(e0, e1), max(e0, e1)
    ia, ib = min(i0, i1), max(i0, i1)

    ops = sorted([op for op in openings if op[1] > t0 + 0.01 and op[0] < t1 - 0.01], key=lambda x: x[0])

    def emit(b0: float, b1: float, za: float, zb: float) -> None:
        if (b1 - b0) < 0.01 or (zb - za) < 0.01:
            return
        if axis == "u":
            mb_ext.add_box_uv(ea, eb, b0, b1, za, zb, ext_mat)
            if int_mat:
                mb_int.add_box_uv(ia, ib, b0, b1, za, zb, int_mat)
        else:
            mb_ext.add_box_uv(b0, b1, ea, eb, za, zb, ext_mat)
            if int_mat:
                mb_int.add_box_uv(b0, b1, ia, ib, za, zb, int_mat)

    cur = t0
    for ot0, ot1, oz0, oz1 in ops:
        ot0_c = max(t0, ot0)
        ot1_c = min(t1, ot1)
        if ot0_c > cur + 0.006:
            emit(cur, ot0_c - 0.002, z0, z1)
        if oz0 > z0 + 0.006:
            emit(ot0_c, ot1_c, z0, oz0 - 0.002)
        if oz1 < z1 - 0.006:
            emit(ot0_c, ot1_c, oz1 + 0.002, z1)
        cur = ot1_c + 0.002
    if cur < t1 - 0.006:
        emit(cur, t1, z0, z1)


def add_partition_with_doors_uv(
    mb_int: MeshBuilder,
    axis: str,
    center: float,
    t0: float,
    t1: float,
    z0: float,
    z1: float,
    doors: Sequence[tuple[float, float, float]],
    mat: str = "plaster_warm",
    thick: float = 0.12,
    trim_mat: str = "walnut_trim",
) -> None:
    """Interior partition wall with clean unobstructed doorways & walnut doorway casings."""
    a0, a1 = center - thick * 0.5, center + thick * 0.5
    ds = sorted(doors, key=lambda x: x[0])

    def emit(b0: float, b1: float, za: float, zb: float, m: str = mat) -> None:
        if (b1 - b0) < 0.008 or (zb - za) < 0.008:
            return
        if axis == "u":
            mb_int.add_box_uv(a0, a1, b0, b1, za, zb, m)
        else:
            mb_int.add_box_uv(b0, b1, a0, a1, za, zb, m)

    cur = t0
    for dt0, dt1, dz1 in ds:
        if dt0 > cur + 0.006:
            emit(cur, dt0 - 0.002, z0, z1)
        if dz1 < z1 - 0.006:
            emit(dt0, dt1, dz1 + 0.002, z1)
        # Door jamb trim strips (non-overlapping)
        c0, c1 = a0 - 0.016, a1 + 0.016
        if axis == "u":
            mb_int.add_box_uv(c0, c1, dt0, dt0 + 0.045, z0, dz1 - 0.002, trim_mat)
            mb_int.add_box_uv(c0, c1, dt1 - 0.045, dt1, z0, dz1 - 0.002, trim_mat)
            mb_int.add_box_uv(c0, c1, dt0, dt1, dz1 - 0.045, dz1, trim_mat)
        else:
            mb_int.add_box_uv(dt0, dt0 + 0.045, c0, c1, z0, dz1 - 0.002, trim_mat)
            mb_int.add_box_uv(dt1 - 0.045, dt1, c0, c1, z0, dz1 - 0.002, trim_mat)
            mb_int.add_box_uv(dt0, dt1, c0, c1, dz1 - 0.045, dz1, trim_mat)
        cur = dt1 + 0.002
    if cur < t1 - 0.006:
        emit(cur, t1, z0, z1)


def add_office_chair_uv(mb: MeshBuilder, cu: float, cv: float, z0: float, yaw_deg: float, mat: str = "leather_dark") -> None:
    """Refined executive swivel chair with 5-star base, contoured layered cushion, lumbar bolster & angled armrests."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    # 5-star caster base + pneumatic lift
    mb.add_cyl_uv(cu, cv, z0 + 0.06, z0 + 0.43, 0.030, 0.026, "chrome_metal", segs=12)
    for k in range(5):
        a = rad + k * 2.0 * math.pi / 5.0
        mb.add_box_rot_uv(cu + 0.15 * math.cos(a), cv + 0.15 * math.sin(a), z0 + 0.02, z0 + 0.055, 0.25, 0.032, math.degrees(a), "bronze_frame")
        mb.add_cyl_uv(cu + 0.26 * math.cos(a), cv + 0.26 * math.sin(a), z0 + 0.002, z0 + 0.032, 0.022, 0.022, "bronze_frame", segs=8)
    # Contoured 2-tier upholstered seat cushion (beveled silhouette)
    mb.add_box_rot_uv(cu, cv, z0 + 0.434, z0 + 0.485, 0.46, 0.46, yaw_deg, mat)
    mb.add_box_rot_uv(cu + 0.01 * ca, cv + 0.01 * sa, z0 + 0.488, z0 + 0.525, 0.42, 0.42, yaw_deg, mat)
    # Sculpted backrest with lumbar bolster & upper head-pad
    bu, bv = cu - 0.20 * ca, cv - 0.20 * sa
    mb.add_box_rot_uv(bu, bv, z0 + 0.528, z0 + 0.98, 0.055, 0.44, yaw_deg, mat)
    mb.add_box_rot_uv(bu + 0.035 * ca, bv + 0.035 * sa, z0 + 0.56, z0 + 0.74, 0.032, 0.38, yaw_deg, mat)
    mb.add_box_rot_uv(bu + 0.025 * ca, bv + 0.025 * sa, z0 + 0.78, z0 + 0.95, 0.025, 0.36, yaw_deg, mat)
    # Curved tubular support + padded armrests
    for s in (-1.0, 1.0):
        au = cu - 0.02 * ca - s * 0.23 * sa
        av = cv - 0.02 * sa + s * 0.23 * ca
        mb.add_box_rot_uv(au, av, z0 + 0.488, z0 + 0.665, 0.032, 0.032, yaw_deg, "chrome_metal")
        mb.add_box_rot_uv(au + 0.01 * ca, av + 0.01 * sa, z0 + 0.668, z0 + 0.70, 0.32, 0.052, yaw_deg, mat)


def add_open_bookcase_uv(
    mb: MeshBuilder,
    cu: float,
    cv: float,
    z0: float,
    width: float,
    depth: float,
    height: float,
    face_dir: str,
    wood_mat: str = "walnut_trim",
    seed: int = 1,
) -> None:
    """Open-front stocked oak/walnut academic bookcase cleanly facing `face_dir` (+u/-u/+v/-v), 0 SAT overlaps."""
    rng = random.Random(seed)
    book_mats = ["book_navy", "book_burgundy", "book_gold", "book_forest", "book_cream"]
    # Build in local (lx = depth axis with +lx = front open, ly = width axis)
    if face_dir == "+u":
        def bx(x0, x1, y0, y1, za, zb, m): mb.add_box_uv(cu + x0, cu + x1, cv + y0, cv + y1, za, zb, m)
    elif face_dir == "-u":
        def bx(x0, x1, y0, y1, za, zb, m): mb.add_box_uv(cu - x1, cu - x0, cv - y1, cv - y0, za, zb, m)
    elif face_dir == "+v":
        def bx(x0, x1, y0, y1, za, zb, m): mb.add_box_uv(cu - y1, cu - y0, cv + x0, cv + x1, za, zb, m)
    else:  # "-v"
        def bx(x0, x1, y0, y1, za, zb, m): mb.add_box_uv(cu + y0, cu + y1, cv - x1, cv - x0, za, zb, m)

    hd, hw, t = depth * 0.5, width * 0.5, 0.03
    # Back panel
    bx(-hd, -hd + 0.022, -hw, hw, z0, z0 + height, wood_mat)
    # Left & right side panels (clear of back panel by 2 mm)
    bx(-hd + 0.025, hd, -hw, -hw + t, z0, z0 + height, wood_mat)
    bx(-hd + 0.025, hd, hw - t, hw, z0, z0 + height, wood_mat)
    # Shelves (5 tiers including top/bottom)
    n_shelves = 5
    for i in range(n_shelves):
        sz = z0 + 0.04 + i * (height - 0.08) / (n_shelves - 1)
        bx(-hd + 0.026, hd - 0.004, -hw + t + 0.003, hw - t - 0.003, sz, sz + 0.026, wood_mat)
        if i < n_shelves - 1:
            # Stock colorful academic volumes cleanly resting on shelf
            y_cur = -hw + t + 0.03
            while y_cur < hw - t - 0.08:
                bw = rng.uniform(0.032, 0.058)
                bh = rng.uniform(0.21, 0.30)
                bd = rng.uniform(depth * 0.55, depth * 0.72)
                bx(-hd + 0.035, -hd + 0.035 + bd, y_cur, y_cur + bw, sz + 0.029, sz + 0.029 + bh, rng.choice(book_mats))
                y_cur += bw + rng.uniform(0.005, 0.014)


def add_desk_workstation_uv(
    mb: MeshBuilder,
    cu: float,
    cv: float,
    z0: float,
    width: float,
    depth: float,
    face_dir: str,
    wood_mat: str = "walnut_trim",
    dual_monitor: bool = False,
) -> None:
    """Executive/research desk with articulated pedestals, monitor/laptop, and keyboard facing `face_dir`."""
    yaw = {"+u": 0.0, "+v": 90.0, "-u": 180.0, "-v": -90.0}[face_dir]
    rad = math.radians(yaw)
    ca, sa = math.cos(rad), math.sin(rad)

    def place(ox: float, oy: float, za: float, zb: float, sx: float, sy: float, mat: str) -> None:
        mb.add_box_rot_uv(cu + ox * ca - oy * sa, cv + ox * sa + oy * ca, za, zb, sx, sy, yaw, mat)

    # Desktop slab
    place(0.0, 0.0, z0 + 0.72, z0 + 0.76, depth, width, wood_mat)
    # Left & right drawer pedestals
    place(0.0, -(width * 0.5 - 0.22), z0, z0 + 0.716, depth - 0.06, 0.38, wood_mat)
    place(0.0, +(width * 0.5 - 0.22), z0, z0 + 0.716, depth - 0.06, 0.38, wood_mat)
    # Modesty panel
    place(depth * 0.35, 0.0, z0 + 0.14, z0 + 0.715, 0.03, width - 0.86, wood_mat)
    # Monitor(s) or open laptop
    if dual_monitor:
        for sy in (-0.28, 0.28):
            place(0.16, sy, z0 + 0.764, z0 + 0.785, 0.14, 0.18, "bronze_frame")
            place(0.18, sy, z0 + 0.788, z0 + 0.90, 0.035, 0.04, "bronze_frame")
            place(0.16, sy, z0 + 0.902, z0 + 1.22, 0.03, 0.50, "bronze_frame")
            place(0.142, sy, z0 + 0.918, z0 + 1.205, 0.004, 0.46, "screen_glow")
    else:
        place(0.12, 0.0, z0 + 0.764, z0 + 0.782, 0.24, 0.34, "chrome_metal")
        place(0.22, 0.0, z0 + 0.786, z0 + 1.02, 0.018, 0.34, "chrome_metal")
        place(0.208, 0.0, z0 + 0.80, z0 + 1.005, 0.004, 0.31, "screen_glow")
    # Keyboard & desk lamp
    place(-0.10, 0.0, z0 + 0.764, z0 + 0.778, 0.13, 0.38, "bronze_frame")
    place(0.12, width * 0.36, z0 + 0.764, z0 + 0.79, 0.14, 0.14, "brass_metal")
    place(0.12, width * 0.36, z0 + 0.794, z0 + 1.06, 0.025, 0.025, "brass_metal")
    place(0.08, width * 0.36, z0 + 1.064, z0 + 1.15, 0.16, 0.16, "lamp_shade")


def add_ceiling_drum_light_uv(mb: MeshBuilder, cu: float, cv: float, z_ceil: float, r: float = 0.22) -> None:
    """Visible flush-mounted brass & warm opal-glass ceiling drum fixture."""
    mb.add_cyl_uv(cu, cv, z_ceil - 0.035, z_ceil - 0.003, r + 0.02, r + 0.02, "brass_metal", segs=16)
    mb.add_cyl_uv(cu, cv, z_ceil - 0.105, z_ceil - 0.038, r, r, "lamp_shade", segs=16)


def add_restroom_fixtures_uv(
    mb_int: MeshBuilder,
    u0: float,
    u1: float,
    v0: float,
    v1: float,
    z0: float,
) -> None:
    """Museum-grade ADA restroom fixtures: articulated Shaker granite vanity w/ hollow porcelain sink, bronze mirror, sculpted toilet + chrome ADA grab bar + TP holder, towel dispenser & bin."""
    # Vanity along -v wall (u ∈ [u0+0.12, u0+1.18], v ∈ [v0+0.04, v0+0.58])
    vu0, vu1 = u0 + 0.12, u0 + 1.18
    vv0, vv1 = v0 + 0.04, v0 + 0.58
    # Shaker side gables, toe kick & front stiles (flush non-overlapping!)
    mb_int.add_box_uv(vu0, vu0 + 0.03, vv0, vv1, z0 + 0.004, z0 + 0.80, "walnut_trim")
    mb_int.add_box_uv(vu1 - 0.03, vu1, vv0, vv1, z0 + 0.004, z0 + 0.80, "walnut_trim")
    mb_int.add_box_uv(vu0 + 0.034, vu1 - 0.034, vv0, vv1 - 0.06, z0 + 0.004, z0 + 0.10, "walnut_trim")
    mb_int.add_box_uv(vu0 + 0.034, vu1 - 0.034, vv0 + 0.02, vv1 - 0.02, z0 + 0.104, z0 + 0.80, "walnut_trim")
    # Shaker cabinet door fronts with brass pulls
    mid_u = 0.5 * (vu0 + vu1)
    mb_int.add_box_uv(vu0 + 0.05, mid_u - 0.015, vv1 - 0.018, vv1 + 0.004, z0 + 0.14, z0 + 0.76, "oak_cabinet")
    mb_int.add_box_uv(mid_u + 0.015, vu1 - 0.05, vv1 - 0.018, vv1 + 0.004, z0 + 0.14, z0 + 0.76, "oak_cabinet")
    mb_int.add_box_uv(mid_u - 0.055, mid_u - 0.035, vv1 + 0.007, vv1 + 0.025, z0 + 0.58, z0 + 0.68, "brass_metal")
    mb_int.add_box_uv(mid_u + 0.035, mid_u + 0.055, vv1 + 0.007, vv1 + 0.025, z0 + 0.58, z0 + 0.68, "brass_metal")
    # Granite countertop with recessed hollow porcelain sink cutout (4 surround granite slabs!)
    su0, su1 = mid_u - 0.22, mid_u + 0.22
    sv0, sv1 = vv0 + 0.12, vv1 - 0.08
    mb_int.add_box_uv(vu0 - 0.015, su0 - 0.002, vv0, vv1 + 0.02, z0 + 0.804, z0 + 0.845, "granite_counter")
    mb_int.add_box_uv(su1 + 0.002, vu1 + 0.015, vv0, vv1 + 0.02, z0 + 0.804, z0 + 0.845, "granite_counter")
    mb_int.add_box_uv(su0, su1, vv0, sv0 - 0.002, z0 + 0.804, z0 + 0.845, "granite_counter")
    mb_int.add_box_uv(su0, su1, sv1 + 0.002, vv1 + 0.02, z0 + 0.804, z0 + 0.845, "granite_counter")
    # Hollow white porcelain basin + chrome faucet
    mb_int.add_box_uv(su0 + 0.004, su1 - 0.004, sv0 + 0.004, sv1 - 0.004, z0 + 0.68, z0 + 0.70, "porcelain_white")
    mb_int.add_box_uv(su0 + 0.004, su0 + 0.024, sv0 + 0.004, sv1 - 0.004, z0 + 0.704, z0 + 0.842, "porcelain_white")
    mb_int.add_box_uv(su1 - 0.024, su1 - 0.004, sv0 + 0.004, sv1 - 0.004, z0 + 0.704, z0 + 0.842, "porcelain_white")
    mb_int.add_box_uv(su0 + 0.028, su1 - 0.028, sv0 + 0.004, sv0 + 0.024, z0 + 0.704, z0 + 0.842, "porcelain_white")
    mb_int.add_box_uv(su0 + 0.028, su1 - 0.028, sv1 - 0.024, sv1 - 0.004, z0 + 0.704, z0 + 0.842, "porcelain_white")
    mb_int.add_cyl_uv(mid_u, sv0 - 0.045, z0 + 0.848, z0 + 0.99, 0.016, 0.014, "chrome_metal", segs=10)
    mb_int.add_box_uv(mid_u - 0.014, mid_u + 0.014, sv0 - 0.04, sv0 + 0.08, z0 + 0.975, z0 + 1.00, "chrome_metal")
    # Framed bronze mirror above vanity
    mb_int.add_box_uv(vu0 + 0.14, vu1 - 0.14, v0 + 0.015, v0 + 0.04, z0 + 1.12, z0 + 1.92, "bronze_frame")
    mb_int.add_box_uv(vu0 + 0.18, vu1 - 0.18, v0 + 0.042, v0 + 0.048, z0 + 1.16, z0 + 1.88, "mirror_glass")

    # Sculpted ADA toilet on +u wall (smooth 20-seg bowl, crisp tank lid & chrome flush handle)
    tu = u1 - 0.50
    tv = v0 + 0.58
    mb_int.add_box_uv(u1 - 0.26, u1 - 0.06, tv - 0.21, tv + 0.21, z0 + 0.42, z0 + 0.82, "porcelain_white")
    mb_int.add_box_uv(u1 - 0.275, u1 - 0.045, tv - 0.225, tv + 0.225, z0 + 0.824, z0 + 0.855, "porcelain_white")
    mb_int.add_box_uv(u1 - 0.28, u1 - 0.264, tv + 0.10, tv + 0.18, z0 + 0.74, z0 + 0.765, "chrome_metal")
    mb_int.add_cyl_uv(tu, tv, z0 + 0.004, z0 + 0.38, 0.13, 0.17, "porcelain_white", segs=20)
    mb_int.add_ellipsoid_uv(tu - 0.04, tv, z0 + 0.39, 0.22, 0.18, 0.058, "porcelain_white", rings=7, segs=20)
    # Chrome ADA grab bar on -v wall next to toilet & TP holder
    mb_int.add_box_uv(tu - 0.35, u1 - 0.12, v0 + 0.06, v0 + 0.095, z0 + 0.84, z0 + 0.875, "chrome_metal")
    mb_int.add_box_uv(tu - 0.18, tu - 0.04, v0 + 0.04, v0 + 0.13, z0 + 0.62, z0 + 0.72, "chrome_metal")
    # Articulated paper towel dispenser (with dark bottom dispense slot) & open-top brushed-steel waste bin
    mb_int.add_box_uv(vu1 + 0.14, vu1 + 0.44, v0 + 0.02, v0 + 0.14, z0 + 1.24, z0 + 1.62, "chrome_metal")
    mb_int.add_box_uv(vu1 + 0.17, vu1 + 0.41, v0 + 0.06, v0 + 0.12, z0 + 1.225, z0 + 1.238, "bronze_frame")
    mb_int.add_box_uv(vu1 + 0.16, vu1 + 0.42, v0 + 0.06, v0 + 0.28, z0 + 0.004, z0 + 0.45, "chrome_metal")
    mb_int.add_box_uv(vu1 + 0.18, vu1 + 0.40, v0 + 0.08, v0 + 0.26, z0 + 0.452, z0 + 0.464, "bronze_frame")


def _add_limb_uv(
    mb: MeshBuilder,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    r0: float,
    r1: float,
    mat: str,
    segs: int = 7,
) -> None:
    """True 3D angled tapering cylinder limb connecting p0 -> p1 cleanly (zero floating sticks!)."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    if L < 1e-4:
        return
    ax, ay, az = dx / L, dy / L, dz / L
    # Orthonormal frame perpendicular to limb axis
    if abs(az) < 0.9:
        rx, ry, rz = 0.0, 0.0, 1.0
    else:
        rx, ry, rz = 1.0, 0.0, 0.0
    t1x = ay * rz - az * ry
    t1y = az * rx - ax * rz
    t1z = ax * ry - ay * rx
    l1 = math.sqrt(t1x * t1x + t1y * t1y + t1z * t1z)
    t1x, t1y, t1z = t1x / l1, t1y / l1, t1z / l1
    t2x = ay * t1z - az * t1y
    t2y = az * t1x - ax * t1z
    t2z = ax * t1y - ay * t1x
    ring0, ring1 = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        nx, ny, nz = t1x * ca + t2x * sa, t1y * ca + t2y * sa, t1z * ca + t2z * sa
        ring0.append(uvw_to_local(p0[0] + r0 * nx, p0[1] + r0 * ny, p0[2] + r0 * nz))
        ring1.append(uvw_to_local(p1[0] + r1 * nx, p1[1] + r1 * ny, p1[2] + r1 * nz))
    for i in range(segs):
        j = (i + 1) % segs
        mb.add_face_local([ring0[i], ring0[j], ring1[j], ring1[i]], mat)
    mb.add_face_local(ring1, mat)


def add_organic_shrub_uv(mb: MeshBuilder, cu: float, cv: float, z0: float, radius: float, height: float, seed: int) -> None:
    """Dense fine-leaved organic botanical shrub (32 small irregular frond tufts, zero polyhedral balls)."""
    rng = random.Random(seed)
    mats = ["foliage_shrub_a", "foliage_shrub_b", "foliage_tree_a"]
    for _ in range(5):
        ang = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.03, radius * 0.30)
        _add_limb_uv(mb, (cu, cv, z0), (cu + r * math.cos(ang), cv + r * math.sin(ang), z0 + height * 0.55), 0.025, 0.012, "bark_wood", segs=5)
    for i in range(32):
        ang = rng.uniform(0, 2 * math.pi)
        dist = radius * rng.uniform(0.10, 0.82)
        zh = z0 + height * rng.uniform(0.22, 0.88)
        ru = radius * rng.uniform(0.18, 0.30)
        rv = radius * rng.uniform(0.16, 0.28)
        rz = height * rng.uniform(0.16, 0.28)
        mb.add_ellipsoid_uv(cu + dist * math.cos(ang), cv + dist * math.sin(ang), zh, ru, rv, rz, mats[i % 3], rings=3, segs=6)


def add_spruce_tree_uv(mb: MeshBuilder, cu: float, cv: float, z0: float, height: float, base_r: float, seed: int) -> None:
    """Signature lush Norway spruce with 16 dense overlapping conical needle-frond tiers (matching 2025 PCRD photo!)."""
    rng = random.Random(seed)
    mb.add_cyl_uv(cu, cv, z0, z0 + height * 0.88, base_r * 0.13, 0.04, "bark_wood", segs=10)
    tiers = 16
    mats = ["foliage_spruce_a", "foliage_spruce_b", "foliage_shrub_a"]
    for t in range(tiers):
        frac = t / (tiers - 1)
        zt = z0 + height * (0.09 + 0.84 * frac)
        rt = base_r * (1.0 - 0.78 * (frac ** 1.15))
        n_boughs = max(6, int(11 - 4 * frac))
        for b in range(n_boughs):
            ang = 2.0 * math.pi * (b + 0.42 * (t % 3)) / n_boughs + rng.uniform(-0.15, 0.15)
            ca, sa = math.cos(ang), math.sin(ang)
            for k, kf in enumerate((0.35, 0.68, 0.92)):
                if frac > 0.80 and k == 2:
                    continue
                dist = rt * kf
                zd = zt - 0.18 * rt * kf + rng.uniform(-0.06, 0.06)
                pr = max(0.28, rt * (0.34 - 0.05 * k))
                mb.add_ellipsoid_uv(cu + dist * ca, cv + dist * sa, zd, pr * 1.12, pr * 0.92, pr * 0.56, mats[(b + t + k) % 3], rings=4, segs=7)
    mb.add_ellipsoid_uv(cu, cv, z0 + height * 0.95, 0.34, 0.34, 0.65, "foliage_spruce_a", rings=4, segs=7)


def add_deciduous_tree_uv(mb: MeshBuilder, cu: float, cv: float, z0: float, height: float, crown_r: float, seed: int) -> None:
    """Mature campus hardwood tree with true angled branching limbs & 110 fine irregular botanical leaf clusters."""
    rng = random.Random(seed)
    trunk_h = height * 0.38
    mb.add_cyl_uv(cu, cv, z0, z0 + trunk_h, 0.24, 0.15, "bark_wood", segs=10)
    mats = ["foliage_tree_a", "foliage_tree_b", "foliage_shrub_a", "foliage_shrub_b"]
    # 6 angled primary boughs radiating smoothly from trunk crown + secondary twigs + fine leaf clusters
    for k in range(6):
        ang = k * (2.0 * math.pi / 6.0) + rng.uniform(-0.22, 0.22)
        reach = crown_r * rng.uniform(0.55, 0.78)
        z_start = z0 + trunk_h * rng.uniform(0.84, 0.98)
        z_end = z0 + height * rng.uniform(0.62, 0.78)
        p_end = (cu + reach * math.cos(ang), cv + reach * math.sin(ang), z_end)
        _add_limb_uv(mb, (cu, cv, z_start), p_end, 0.11, 0.045, "bark_wood", segs=7)
        # 2 sub-branches from each primary limb
        for s in (-1, 1):
            sa = ang + s * rng.uniform(0.35, 0.65)
            sr = crown_r * rng.uniform(0.28, 0.46)
            p_sub = (p_end[0] + sr * math.cos(sa), p_end[1] + sr * math.sin(sa), p_end[2] + height * rng.uniform(0.08, 0.18))
            _add_limb_uv(mb, p_end, p_sub, 0.045, 0.02, "bark_wood", segs=5)
            # Fine foliage sprigs clustered densely around each sub-branch tip
            for j in range(8):
                ja = rng.uniform(0, 2 * math.pi)
                jd = crown_r * rng.uniform(0.04, 0.34)
                jz = rng.uniform(-0.32, 0.42) * crown_r * 0.45
                lr = crown_r * rng.uniform(0.14, 0.24)
                mb.add_ellipsoid_uv(p_sub[0] + jd * math.cos(ja), p_sub[1] + jd * math.sin(ja), p_sub[2] + jz, lr, lr * 0.90, lr * 0.68, mats[(k + j) % 4], rings=3, segs=6)
    # Central upper crown dome of fine leaf sprigs
    for i in range(18):
        ang = rng.uniform(0, 2 * math.pi)
        dist = crown_r * rng.uniform(0.0, 0.45)
        zh = z0 + height * rng.uniform(0.68, 0.94)
        lr = crown_r * rng.uniform(0.16, 0.26)
        mb.add_ellipsoid_uv(cu + dist * math.cos(ang), cv + dist * math.sin(ang), zh, lr, lr * 0.92, lr * 0.70, mats[i % 4], rings=3, segs=6)
