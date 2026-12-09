"""
Second-Pass Museum-Grade Builder — R200 Alpha Phi Sorority (Delta Mu Chapter)
Asset ID : massing_house_301841331_735e92f
GIS Match: Purdue BuildingShapesZip4 FID 648 | BLDG_ABBR: SOAF | 801 David Ross Rd
Run      : /opt/homebrew/bin/blender --background --python modular/buildings/build_massing_house_301841331_735e92f_second_pass.py
"""

from __future__ import annotations

import math
import os
import random
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

# =============================================================================
# 1. ASSET CONTRACT & EXACT CAMPUS UV -> WORLD BASIS
# =============================================================================

ASSET_ID = "massing_house_301841331_735e92f"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_BLEND = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"
ART_DIR = REPO_ROOT / "audit" / ASSET_ID / "second_pass" / "revision_r01" / "art_textures"
ART_DIR_R02 = REPO_ROOT / "audit" / ASSET_ID / "second_pass" / "revision_r02" / "art_textures"

# Exact orthogonal basis extracted from baseline House_301841331 (v06->v07 & v03->v04)
# Origin at v01 (SW wing W corner): (-1138.0775, 757.0302)
OX, OY = -1138.0775, 757.0302
UX, UY = 0.79565902, -0.60574477   # +U = SE along NE/SE wing (-37.2824 deg)
VX, VY = 0.60574477, 0.79565902    # +V = NE along SW wing (+52.7176 deg)

# Exact 16-vertex UV footprint bounds (matching baseline ring to < 1 cm):
#   R_SW_TOWER : U [ 0.00, 10.83], V [ 0.00,  4.16]
#   R_SW_WING  : U [-0.38, 12.38], V [ 4.16, 18.15]
#   R_NW_CORN  : U [-0.38,  4.26], V [18.15, 23.91]
#   R_NE_MAIN  : U [ 4.26, 24.01], V [18.15, 30.90]
#   R_SE_TOWER : U [24.01, 28.17], V [18.53, 29.31]
FOOTPRINT_RECTS: List[Tuple[float, float, float, float]] = [
    (0.00, 10.83, 0.00, 4.16),
    (-0.38, 12.38, 4.16, 18.15),
    (-0.38, 4.26, 18.15, 23.91),
    (4.26, 24.01, 18.15, 30.90),
    (24.01, 28.17, 18.53, 29.31),
]

# Vertical datum (4 full habitable stories + flat parapet roof)
Z_FOUND = -0.10
Z1_FL, Z1_CL = 0.08, 3.18     # L1 Walkout Dining & Chapter Level (3.10 m clear)
Z2_FL, Z2_CL = 3.48, 6.68     # L2 Main Formal & Entry Level      (3.20 m clear)
Z3_FL, Z3_CL = 6.98, 9.98     # L3 Upper Residential 1            (3.00 m clear)
Z4_FL, Z4_CL = 10.28, 13.28   # L4 Upper Residential 2            (3.00 m clear)
Z_ROOF_TOP = 13.60            # Flat charcoal EPDM roof membrane
Z_PARAPET = 14.08             # Top of cream parapet wall
Z_COPING = 14.16              # Top of metal coping cap

LEVELS = [
    (1, Z1_FL, Z1_CL),
    (2, Z2_FL, Z2_CL),
    (3, Z3_FL, Z3_CL),
    (4, Z4_FL, Z4_CL),
]

WALL_T = 0.36   # Exterior wall thickness (m)
PART_T = 0.14   # Interior partition thickness (m)

# Consistent stairwell slab cutouts across L1->L2, L2->L3, L3->L4
#   SW Fire Stair   : U [0.42, 4.95], V [0.42, 3.80]
#   Central Floating: U [12.50, 16.30], V [18.70, 22.60]
#   SE Fire Stair   : U [24.25, 27.75], V [24.65, 28.88]
STAIR_CUTOUTS: List[Tuple[float, float, float, float]] = [
    (0.42, 4.95, 0.42, 3.80),
    (12.50, 16.30, 18.51, 22.60),
    (24.25, 27.75, 24.65, 28.88),
]

# Tracked invisible AREA lights to link under AssetRoot
LIGHTS_SPEC: List[Tuple[str, Tuple[float, float, float], Tuple[float, float], float, Tuple[float, float, float]]] = []


def uv_to_xy(u: float, v: float) -> Tuple[float, float]:
    return (OX + u * UX + v * VX, OY + u * UY + v * VY)


def uvz_to_world(u: float, v: float, z: float) -> Vector:
    return Vector((OX + u * UX + v * VX, OY + u * UY + v * VY, z))


def subtract_rect(
    rect: Tuple[float, float, float, float],
    hole: Tuple[float, float, float, float],
    eps: float = 1e-4,
) -> List[Tuple[float, float, float, float]]:
    """Subtract axis-aligned hole (hu0,hu1,hv0,hv1) from rect (u0,u1,v0,v1) into disjoint strips."""
    u0, u1, v0, v1 = rect
    hu0, hu1, hv0, hv1 = hole
    iu0, iu1 = max(u0, hu0), min(u1, hu1)
    iv0, iv1 = max(v0, hv0), min(v1, hv1)
    if iu1 - iu0 <= eps or iv1 - iv0 <= eps:
        return [rect]
    out: List[Tuple[float, float, float, float]] = []
    if iu0 - u0 > eps:
        out.append((u0, iu0, v0, v1))
    if u1 - iu1 > eps:
        out.append((iu1, u1, v0, v1))
    if iv0 - v0 > eps:
        out.append((iu0, iu1, v0, iv0))
    if v1 - iv1 > eps:
        out.append((iu0, iu1, iv1, v1))
    return out


def subtract_holes(
    rects: Sequence[Tuple[float, float, float, float]],
    holes: Sequence[Tuple[float, float, float, float]],
) -> List[Tuple[float, float, float, float]]:
    cur = list(rects)
    for h in holes:
        nxt: List[Tuple[float, float, float, float]] = []
        for r in cur:
            nxt.extend(subtract_rect(r, h))
        cur = nxt
    return cur


# =============================================================================
# 2. GEOMETRY BUILDER WITH CENTROID-REFERENCED OUTWARD-NORMAL ENFORCEMENT
# =============================================================================


class GeomBuilder:
    """Clean UV-space BMesh builder that outputs campus world-space meshes with 0 inverted shells."""

    def __init__(self, name: str, mats: Dict[str, bpy.types.Material]):
        self.name = name
        self.mats = mats
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list: List[bpy.types.Material] = []
        self.mat_idx: Dict[str, int] = {}

    def _m(self, mat_name: str) -> int:
        if mat_name not in self.mat_idx:
            mat = self.mats[mat_name]
            self.mat_idx[mat_name] = len(self.mat_list)
            self.mat_list.append(mat)
        return self.mat_idx[mat_name]

    def _assign_box_uv(self, face: bmesh.types.BMFace, scale: float = 0.5) -> None:
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in face.loops:
            co = loop.vert.co
            # Use local UV coordinates for crisp world-aligned brickwork/woodgrain
            du = (co.x - OX) * UX + (co.y - OY) * UY
            dv = (co.x - OX) * VX + (co.y - OY) * VY
            if az >= ax and az >= ay:
                loop[self.uv_layer].uv = (du * scale, dv * scale)
            elif abs(n.x * UX + n.y * UY) >= abs(n.x * VX + n.y * VY):
                loop[self.uv_layer].uv = (dv * scale, co.z * scale)
            else:
                loop[self.uv_layer].uv = (du * scale, co.z * scale)

    def add_box(
        self,
        u0: float, u1: float,
        v0: float, v1: float,
        z0: float, z1: float,
        mat: str,
        uv_scale: float = 0.5,
        rot_z_deg: float = 0.0,
    ) -> None:
        if u0 > u1:
            u0, u1 = u1, u0
        if v0 > v1:
            v0, v1 = v1, v0
        if z0 > z1:
            z0, z1 = z1, z0
        if (u1 - u0) < 1e-4 or (v1 - v0) < 1e-4 or (z1 - z0) < 1e-4:
            return
        cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        ang = math.radians(rot_z_deg)
        ca, sa = math.cos(ang), math.sin(ang)

        def pt(u: float, v: float, z: float) -> Vector:
            if rot_z_deg != 0.0:
                du, dv = u - cu, v - cv
                u = cu + du * ca - dv * sa
                v = cv + du * sa + dv * ca
            return uvz_to_world(u, v, z)

        coords = [
            pt(u0, v0, z0), pt(u1, v0, z0), pt(u1, v1, z0), pt(u0, v1, z0),
            pt(u0, v0, z1), pt(u1, v0, z1), pt(u1, v1, z1), pt(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(c) for c in coords]
        mi = self._m(mat)
        quads = [
            (0, 3, 2, 1),  # -Z
            (4, 5, 6, 7),  # +Z
            (0, 1, 5, 4),  # -V
            (2, 3, 7, 6),  # +V
            (0, 4, 7, 3),  # -U
            (1, 2, 6, 5),  # +U
        ]
        for q in quads:
            f = self.bm.faces.new((vs[q[0]], vs[q[1]], vs[q[2]], vs[q[3]]))
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, uv_scale)

    def add_art_quad_box(
        self,
        u0: float, u1: float,
        v0: float, v1: float,
        z0: float, z1: float,
        art_mat: str,
        back_mat: str,
        face_dir: str,
        uv_rect: Tuple[float, float, float, float] = (0.0, 0.0, 1.0, 1.0),
    ) -> None:
        """Closed thin artwork canvas box whose front face has exact upright UV (supports atlas uv_rect)."""
        if u0 > u1:
            u0, u1 = u1, u0
        if v0 > v1:
            v0, v1 = v1, v0
        if z0 > z1:
            z0, z1 = z1, z0
        coords = [
            uvz_to_world(u0, v0, z0), uvz_to_world(u1, v0, z0),
            uvz_to_world(u1, v1, z0), uvz_to_world(u0, v1, z0),
            uvz_to_world(u0, v0, z1), uvz_to_world(u1, v0, z1),
            uvz_to_world(u1, v1, z1), uvz_to_world(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(c) for c in coords]
        mi_art = self._m(art_mat)
        mi_back = self._m(back_mat)
        ua, va, ub, vb = uv_rect
        quads = {
            "-Z": ((0, 3, 2, 1), None),
            "+Z": ((4, 5, 6, 7), None),
            "-V": ((0, 1, 5, 4), [(ua, va), (ub, va), (ub, vb), (ua, vb)]),
            "+V": ((2, 3, 7, 6), [(ua, va), (ub, va), (ub, vb), (ua, vb)]),
            "-U": ((0, 4, 7, 3), [(ub, va), (ub, vb), (ua, vb), (ua, va)]),
            "+U": ((1, 2, 6, 5), [(ua, va), (ub, va), (ub, vb), (ua, vb)]),
        }
        for dkey, (q, uvc) in quads.items():
            f = self.bm.faces.new((vs[q[0]], vs[q[1]], vs[q[2]], vs[q[3]]))
            f.normal_update()
            if dkey == face_dir and uvc is not None:
                f.material_index = mi_art
                for lp, uv in zip(f.loops, uvc):
                    lp[self.uv_layer].uv = uv
            else:
                f.material_index = mi_back
                self._assign_box_uv(f, 1.0)

    def add_cyl_u(
        self,
        u0: float, u1: float,
        cv: float, cz: float,
        r_a: float, r_b: Optional[float] = None,
        segs: int = 12,
        mat: str = "Mat_Brass_Warm",
        uv_scale: float = 0.5,
    ) -> None:
        """Horizontal closed cylinder aligned along U (for brass curtain rods, standoff pins, handles, logs)."""
        if r_b is None:
            r_b = r_a
        if u0 > u1:
            u0, u1 = u1, u0
            r_a, r_b = r_b, r_a
        if (u1 - u0) < 1e-4 or max(r_a, r_b) < 1e-4:
            return
        mi = self._m(mat)
        va, vb = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            va.append(self.bm.verts.new(uvz_to_world(u0, cv + r_a * ca, cz + r_a * sa)))
            vb.append(self.bm.verts.new(uvz_to_world(u1, cv + r_b * ca, cz + r_b * sa)))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new((va[i], va[j], vb[j], vb[i]))
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, uv_scale)
        fa = self.bm.faces.new(tuple(reversed(va)))
        fb = self.bm.faces.new(tuple(vb))
        for f in (fa, fb):
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, uv_scale)

    def add_cyl_v(
        self,
        cu: float, v0: float, v1: float, cz: float,
        r_a: float, r_b: Optional[float] = None,
        segs: int = 12,
        mat: str = "Mat_Brass_Warm",
        uv_scale: float = 0.5,
    ) -> None:
        """Horizontal closed cylinder aligned along V."""
        if r_b is None:
            r_b = r_a
        if v0 > v1:
            v0, v1 = v1, v0
            r_a, r_b = r_b, r_a
        if (v1 - v0) < 1e-4 or max(r_a, r_b) < 1e-4:
            return
        mi = self._m(mat)
        va, vb = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            va.append(self.bm.verts.new(uvz_to_world(cu + r_a * ca, v0, cz + r_a * sa)))
            vb.append(self.bm.verts.new(uvz_to_world(cu + r_b * ca, v1, cz + r_b * sa)))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new((va[i], vb[i], vb[j], va[j]))
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, uv_scale)
        fa = self.bm.faces.new(tuple(va))
        fb = self.bm.faces.new(tuple(reversed(vb)))
        for f in (fa, fb):
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, uv_scale)

    @staticmethod
    def _ear_clip_2d(pts: Sequence[Tuple[float, float]]) -> List[Tuple[int, int, int]]:
        """Deterministic 2D ear-clipping triangulation for any simple CCW polygon (convex or concave)."""
        def cross2(o, a, b):
            return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

        def pt_in_tri(p, a, b, c):
            c1 = cross2(a, b, p)
            c2 = cross2(b, c, p)
            c3 = cross2(c, a, p)
            return c1 >= -1e-9 and c2 >= -1e-9 and c3 >= -1e-9

        n = len(pts)
        area2 = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
        idxs = list(range(n)) if area2 >= 0 else list(reversed(range(n)))
        tris: List[Tuple[int, int, int]] = []
        guard = 0
        while len(idxs) > 3 and guard < n * n + 10:
            guard += 1
            clipped = False
            m = len(idxs)
            for i in range(m):
                ia, ib, ic = idxs[(i - 1) % m], idxs[i], idxs[(i + 1) % m]
                a, b, c = pts[ia], pts[ib], pts[ic]
                if cross2(a, b, c) <= 1e-9:
                    continue
                if any(pt_in_tri(pts[k], a, b, c) for k in idxs if k not in (ia, ib, ic)):
                    continue
                tris.append((ia, ib, ic))
                idxs.pop(i)
                clipped = True
                break
            if not clipped:
                break
        if len(idxs) == 3:
            tris.append((idxs[0], idxs[1], idxs[2]))
        return tris

    def add_extruded_poly_z(
        self,
        poly_uv: Sequence[Tuple[float, float]],
        z0: float,
        z1: float,
        mat: str,
        uv_scale: float = 0.5,
        smooth_sides: bool = False,
    ) -> None:
        """Closed manifold vertical extrusion of any simple 2D polygon in UV space (convex or concave!)."""
        if z0 > z1:
            z0, z1 = z1, z0
        n = len(poly_uv)
        if n < 3 or (z1 - z0) < 1e-4:
            return
        # Ensure CCW order
        area2 = sum(poly_uv[i][0] * poly_uv[(i + 1) % n][1] - poly_uv[(i + 1) % n][0] * poly_uv[i][1] for i in range(n))
        pts = list(poly_uv) if area2 > 0 else list(reversed(poly_uv))
        tris = self._ear_clip_2d(pts)
        mi = self._m(mat)
        vb = [self.bm.verts.new(uvz_to_world(u, v, z0)) for u, v in pts]
        vt = [self.bm.verts.new(uvz_to_world(u, v, z1)) for u, v in pts]
        for ia, ib, ic in tris:
            ft = self.bm.faces.new((vt[ia], vt[ib], vt[ic]))
            ft.material_index = mi
            ft.normal_update()
            self._assign_box_uv(ft, uv_scale)
            fb = self.bm.faces.new((vb[ia], vb[ic], vb[ib]))
            fb.material_index = mi
            fb.normal_update()
            self._assign_box_uv(fb, uv_scale)
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
            fs.material_index = mi
            fs.smooth = smooth_sides
            fs.normal_update()
            self._assign_box_uv(fs, uv_scale)

    def add_tilted_poly_u(
        self,
        poly_uv: Sequence[Tuple[float, float]],
        u_hinge: float,
        z_hinge: float,
        tilt_deg: float,
        thick: float,
        mat: str,
        uv_scale: float = 0.5,
    ) -> None:
        """Closed extruded 2D polygon hinged along line U = u_hinge and tilted upward (+Z as U increases)."""
        n = len(poly_uv)
        if n < 3:
            return
        area2 = sum(poly_uv[i][0] * poly_uv[(i + 1) % n][1] - poly_uv[(i + 1) % n][0] * poly_uv[i][1] for i in range(n))
        pts = list(poly_uv) if area2 > 0 else list(reversed(poly_uv))
        tris = self._ear_clip_2d(pts)
        mi = self._m(mat)
        rad = math.radians(tilt_deg)
        ct, st = math.cos(rad), math.sin(rad)

        def xform(u: float, v: float, dz_local: float) -> Vector:
            du = u - u_hinge
            uu = u_hinge + du * ct - dz_local * st
            zz = z_hinge + du * st + dz_local * ct
            return uvz_to_world(uu, v, zz)

        vb = [self.bm.verts.new(xform(u, v, 0.0)) for u, v in pts]
        vt = [self.bm.verts.new(xform(u, v, thick)) for u, v in pts]
        for ia, ib, ic in tris:
            ft = self.bm.faces.new((vt[ia], vt[ib], vt[ic]))
            ft.material_index = mi
            ft.normal_update()
            self._assign_box_uv(ft, uv_scale)
            fb = self.bm.faces.new((vb[ia], vb[ic], vb[ib]))
            fb.material_index = mi
            fb.normal_update()
            self._assign_box_uv(fb, uv_scale)
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
            fs.material_index = mi
            fs.normal_update()
            self._assign_box_uv(fs, uv_scale)

    def add_cyl(
        self,
        cu: float, cv: float,
        z0: float, z1: float,
        r_bot: float, r_top: Optional[float] = None,
        segs: int = 16,
        mat: str = "Mat_Bronze_Aluminum",
        uv_scale: float = 0.5,
    ) -> None:
        if r_top is None:
            r_top = r_bot
        if z0 > z1:
            z0, z1 = z1, z0
        if (z1 - z0) < 1e-4 or max(r_bot, r_top) < 1e-4:
            return
        mi = self._m(mat)
        bot_v = []
        top_v = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            bot_v.append(self.bm.verts.new(uvz_to_world(cu + r_bot * ca, cv + r_bot * sa, z0)))
            top_v.append(self.bm.verts.new(uvz_to_world(cu + r_top * ca, cv + r_top * sa, z1)))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new((bot_v[i], bot_v[j], top_v[j], top_v[i]))
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, uv_scale)
        # Caps
        fb = self.bm.faces.new(tuple(reversed(bot_v)))
        fb.material_index = mi
        fb.normal_update()
        self._assign_box_uv(fb, uv_scale)
        ft = self.bm.faces.new(tuple(top_v))
        ft.material_index = mi
        ft.normal_update()
        self._assign_box_uv(ft, uv_scale)

    def add_sphere(
        self,
        cu: float, cv: float, cz: float,
        rx: float, ry: Optional[float] = None, rz: Optional[float] = None,
        u_segs: int = 12, v_segs: int = 8,
        mat: str = "Mat_Lamp_Emissive",
    ) -> None:
        if ry is None:
            ry = rx
        if rz is None:
            rz = rx
        mi = self._m(mat)
        rings = []
        v_bot = self.bm.verts.new(uvz_to_world(cu, cv, cz - rz))
        v_top = self.bm.verts.new(uvz_to_world(cu, cv, cz + rz))
        for j in range(1, v_segs):
            phi = -0.5 * math.pi + math.pi * j / v_segs
            cp, sp = math.cos(phi), math.sin(phi)
            ring = []
            for i in range(u_segs):
                th = 2.0 * math.pi * i / u_segs
                ring.append(self.bm.verts.new(uvz_to_world(cu + rx * cp * math.cos(th), cv + ry * cp * math.sin(th), cz + rz * sp)))
            rings.append(ring)
        # Bottom cap
        for i in range(u_segs):
            j = (i + 1) % u_segs
            f = self.bm.faces.new((v_bot, rings[0][j], rings[0][i]))
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, 0.5)
        # Middle quads
        for r in range(len(rings) - 1):
            for i in range(u_segs):
                j = (i + 1) % u_segs
                f = self.bm.faces.new((rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i]))
                f.material_index = mi
                f.normal_update()
                self._assign_box_uv(f, 0.5)
        # Top cap
        for i in range(u_segs):
            j = (i + 1) % u_segs
            f = self.bm.faces.new((rings[-1][i], rings[-1][j], v_top))
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, 0.5)

    def _add_leaf_tuft(
        self,
        cu: float, cv: float, cz: float,
        ru: float, rv: float, rz: float,
        mat: str,
        seed: int,
    ) -> None:
        """Crisp faceted multi-lobed organic leaf cluster (non-spherical botanical canopy unit)."""
        rng = random.Random(seed)
        u_segs, v_segs = 10, 6
        mi = self._m(mat)
        v_bot = self.bm.verts.new(uvz_to_world(cu, cv, cz - rz * 0.82))
        v_top = self.bm.verts.new(uvz_to_world(cu, cv, cz + rz * 0.92))
        rings = []
        for j in range(1, v_segs):
            phi = -0.5 * math.pi + math.pi * j / v_segs
            cp, sp = math.cos(phi), math.sin(phi)
            ring = []
            for i in range(u_segs):
                th = 2.0 * math.pi * i / u_segs
                spiky = 1.0 + 0.24 * math.sin(3 * th + seed) + 0.16 * math.cos(5 * th - 2 * phi + seed * 1.7) + rng.uniform(-0.10, 0.10)
                ring.append(self.bm.verts.new(uvz_to_world(
                    cu + ru * spiky * cp * math.cos(th),
                    cv + rv * spiky * cp * math.sin(th),
                    cz + rz * sp * (0.92 + 0.16 * math.sin(4 * th + seed)),
                )))
            rings.append(ring)
        for i in range(u_segs):
            j = (i + 1) % u_segs
            f = self.bm.faces.new((v_bot, rings[0][j], rings[0][i]))
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, 1.5)
        for r in range(len(rings) - 1):
            for i in range(u_segs):
                j = (i + 1) % u_segs
                f = self.bm.faces.new((rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i]))
                f.material_index = mi
                f.normal_update()
                self._assign_box_uv(f, 1.5)
        for i in range(u_segs):
            j = (i + 1) % u_segs
            f = self.bm.faces.new((rings[-1][i], rings[-1][j], v_top))
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, 1.5)

    def add_bush(
        self,
        cu: float, cv: float, z_base: float,
        ru: float, rv: float, rz: float,
        mat: str = "Mat_Shrub_Foliage",
        seed: int = 1,
        is_hydrangea: bool = False,
    ) -> None:
        """Layered multi-cluster organic botanical shrub / blooming hydrangea (replaces smooth balls!)."""
        rng = random.Random(seed)
        # Woody branching stems rooted cleanly at z_base
        self.add_cyl(cu, cv, z_base, z_base + rz * 0.65, 0.045, 0.030, 8, "Mat_Walnut_Dark")
        for s_i in range(4):
            ang = math.radians(s_i * 90.0 + rng.uniform(-18, 18))
            su = cu + 0.30 * ru * math.cos(ang)
            sv = cv + 0.30 * rv * math.sin(ang)
            self.add_cyl(su, sv, z_base, z_base + rz * 0.52, 0.025, 0.018, 6, "Mat_Walnut_Dark")

        # Tier 1 (lower skirt: 9 irregular dark/mid evergreen leaf clusters touching mulch & stems)
        for k in range(9):
            a = 2.0 * math.pi * k / 9.0 + rng.uniform(-0.18, 0.18)
            dist = rng.uniform(0.42, 0.68)
            tu = cu + ru * dist * math.cos(a)
            tv = cv + rv * dist * math.sin(a)
            tz = z_base + rz * rng.uniform(0.32, 0.48)
            cr = rng.uniform(0.32, 0.44)
            m_use = "Mat_Shrub_Dark" if k % 2 == 0 else "Mat_Shrub_Foliage"
            self._add_leaf_tuft(tu, tv, max(z_base + rz * cr * 0.84, tz), ru * cr, rv * cr, rz * cr * 0.95, m_use, seed * 31 + k)

        # Tier 2 (mid-canopy: 8 leafy foliage clusters)
        for k in range(8):
            a = 2.0 * math.pi * (k + 0.5) / 8.0 + rng.uniform(-0.20, 0.20)
            dist = rng.uniform(0.28, 0.55)
            tu = cu + ru * dist * math.cos(a)
            tv = cv + rv * dist * math.sin(a)
            tz = z_base + rz * rng.uniform(0.68, 0.98)
            cr = rng.uniform(0.30, 0.42)
            m_use = "Mat_Shrub_Foliage" if k % 3 != 0 else "Mat_Shrub_Dark"
            self._add_leaf_tuft(tu, tv, tz, ru * cr, rv * cr, rz * cr, m_use, seed * 53 + k)

        # Tier 3 (upper crown: 5 leaf clusters + optional blooming hydrangea panicles)
        for k in range(5):
            a = 2.0 * math.pi * k / 5.0 + rng.uniform(-0.25, 0.25)
            dist = rng.uniform(0.06, 0.30)
            tu = cu + ru * dist * math.cos(a)
            tv = cv + rv * dist * math.sin(a)
            tz = z_base + rz * rng.uniform(1.12, 1.38)
            cr = rng.uniform(0.28, 0.38)
            self._add_leaf_tuft(tu, tv, tz, ru * cr, rv * cr, rz * cr, "Mat_Shrub_Foliage", seed * 71 + k)

        if is_hydrangea:
            # 16 distinct textured cream-white & pale-sage hydrangea flower heads nestled into foliage
            for k in range(16):
                a = 2.0 * math.pi * k / 16.0 + rng.uniform(-0.15, 0.15)
                ring_f = 0.22 + 0.52 * ((k % 3) / 2.0)
                tu = cu + ru * ring_f * math.cos(a)
                tv = cv + rv * ring_f * math.sin(a)
                tz = z_base + rz * (1.42 - 0.58 * ring_f + rng.uniform(-0.08, 0.12))
                br = rng.uniform(0.11, 0.16)
                bm = "Mat_Hydrangea_Blossom" if k % 3 != 0 else "Mat_Hydrangea_White"
                self._add_leaf_tuft(tu, tv, tz, br, br, br * 0.88, bm, seed * 97 + k)

    def add_sloped_beam_v(
        self,
        u0: float, u1: float,
        v0: float, z0: float,
        v1: float, z1: float,
        dz: float,
        mat: str,
    ) -> None:
        """Continuous sloped handrail/diagonal prism along V with vertical thickness dz (0 T-tops!)."""
        if u0 > u1:
            u0, u1 = u1, u0
        if v0 > v1:
            v0, z0, v1, z1 = v1, z1, v0, z0
        coords = [
            uvz_to_world(u0, v0, z0), uvz_to_world(u1, v0, z0),
            uvz_to_world(u1, v1, z1), uvz_to_world(u0, v1, z1),
            uvz_to_world(u0, v0, z0 + dz), uvz_to_world(u1, v0, z0 + dz),
            uvz_to_world(u1, v1, z1 + dz), uvz_to_world(u0, v1, z1 + dz),
        ]
        vs = [self.bm.verts.new(c) for c in coords]
        mi = self._m(mat)
        for q in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)]:
            f = self.bm.faces.new((vs[q[0]], vs[q[1]], vs[q[2]], vs[q[3]]))
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, 0.5)

    def add_sloped_beam_u(
        self,
        u0: float, z0: float,
        u1: float, z1: float,
        v0: float, v1: float,
        dz: float,
        mat: str,
    ) -> None:
        """Continuous sloped handrail/diagonal prism along U with vertical thickness dz."""
        if v0 > v1:
            v0, v1 = v1, v0
        if u0 > u1:
            u0, z0, u1, z1 = u1, z1, u0, z0
        coords = [
            uvz_to_world(u0, v0, z0), uvz_to_world(u1, v0, z1),
            uvz_to_world(u1, v1, z1), uvz_to_world(u0, v1, z0),
            uvz_to_world(u0, v0, z0 + dz), uvz_to_world(u1, v0, z1 + dz),
            uvz_to_world(u1, v1, z1 + dz), uvz_to_world(u0, v1, z0 + dz),
        ]
        vs = [self.bm.verts.new(c) for c in coords]
        mi = self._m(mat)
        for q in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)]:
            f = self.bm.faces.new((vs[q[0]], vs[q[1]], vs[q[2]], vs[q[3]]))
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, 0.5)

    def add_oval_ring_v(
        self,
        u0: float, u1: float,
        cv: float, cz: float,
        rv_in: float, rz_in: float,
        rv_out: float, rz_out: float,
        segs: int,
        mat: str,
    ) -> None:
        """Closed smooth extruded oval/circular ring in V-Z plane (for sculpted Greek letter Φ!)."""
        mi = self._m(mat)
        vi0, vo0, vi1, vo1 = [], [], [], []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            ca, sa = math.cos(a), math.sin(a)
            vi0.append(self.bm.verts.new(uvz_to_world(u0, cv + rv_in * ca, cz + rz_in * sa)))
            vo0.append(self.bm.verts.new(uvz_to_world(u0, cv + rv_out * ca, cz + rz_out * sa)))
            vi1.append(self.bm.verts.new(uvz_to_world(u1, cv + rv_in * ca, cz + rz_in * sa)))
            vo1.append(self.bm.verts.new(uvz_to_world(u1, cv + rv_out * ca, cz + rz_out * sa)))
        for k in range(segs):
            kn = (k + 1) % segs
            for q in [
                (vo0[k], vo0[kn], vo1[kn], vo1[k]),
                (vi0[kn], vi0[k], vi1[k], vi1[kn]),
                (vi1[k], vo1[k], vo1[kn], vi1[kn]),
                (vo0[k], vi0[k], vi0[kn], vo0[kn]),
            ]:
                f = self.bm.faces.new(q)
                f.material_index = mi
                f.normal_update()
                self._assign_box_uv(f, 1.0)

    def add_arch_spandrels_u(
        self,
        w0: float, w1: float,
        v0: float, v1: float,
        z_top: float, arch_drop: float,
        mat: str,
        segs: int = 8,
    ) -> None:
        """Smooth curved segmental arch spandrel extruded prism along U (100% manifold, outward normals!)."""
        mi = self._m(mat)
        hw = 0.5 * (w1 - w0)
        for side in (-1.0, 1.0):
            # Clean 2D polygon in (u, z) ordered CCW in (u, z) plane: corner -> curve points
            u_c = w0 if side < 0 else w1
            poly_uz = [(u_c, z_top)]
            for k in range(segs + 1):
                t = k / segs
                u = u_c - side * hw * t
                z = z_top - arch_drop * ((1.0 - t) ** 2)
                poly_uz.append((u, z))
            if side > 0:
                poly_uz.reverse()
            # Front (+V) & back (-V) vertices
            vf = [self.bm.verts.new(uvz_to_world(u, v1, z)) for u, z in poly_uz]
            vb = [self.bm.verts.new(uvz_to_world(u, v0, z)) for u, z in poly_uz]
            n = len(poly_uz)
            # In right-handed (U,V,Z), CCW in (U,Z) has normal -V! So vb uses poly order, vf uses reversed!
            f_back = self.bm.faces.new(tuple(vb))
            f_front = self.bm.faces.new(tuple(reversed(vf)))
            for f in (f_back, f_front):
                f.material_index = mi
                f.normal_update()
                self._assign_box_uv(f, 0.5)
            for k in range(n):
                kn = (k + 1) % n
                fs = self.bm.faces.new((vb[kn], vb[k], vf[k], vf[kn]))
                fs.material_index = mi
                fs.normal_update()
                self._assign_box_uv(fs, 0.5)

    def add_arch_spandrels_v(
        self,
        u0: float, u1: float,
        w0: float, w1: float,
        z_top: float, arch_drop: float,
        mat: str,
        segs: int = 8,
    ) -> None:
        """Smooth curved segmental arch spandrel extruded prism along V (100% manifold, outward normals!)."""
        mi = self._m(mat)
        hw = 0.5 * (w1 - w0)
        for side in (-1.0, 1.0):
            v_c = w0 if side < 0 else w1
            poly_vz = [(v_c, z_top)]
            for k in range(segs + 1):
                t = k / segs
                v = v_c - side * hw * t
                z = z_top - arch_drop * ((1.0 - t) ** 2)
                poly_vz.append((v, z))
            if side > 0:
                poly_vz.reverse()
            vf = [self.bm.verts.new(uvz_to_world(u1, v, z)) for v, z in poly_vz]
            vb = [self.bm.verts.new(uvz_to_world(u0, v, z)) for v, z in poly_vz]
            n = len(poly_vz)
            # In right-handed (U,V,Z), CCW in (V,Z) has normal +U! So vf uses poly order, vb uses reversed!
            f_front = self.bm.faces.new(tuple(vf))
            f_back = self.bm.faces.new(tuple(reversed(vb)))
            for f in (f_front, f_back):
                f.material_index = mi
                f.normal_update()
                self._assign_box_uv(f, 0.5)
            for k in range(n):
                kn = (k + 1) % n
                fs = self.bm.faces.new((vf[kn], vf[k], vb[k], vb[kn]))
                fs.material_index = mi
                fs.normal_update()
                self._assign_box_uv(fs, 0.5)

    def add_ring_wall(
        self,
        cu: float, cv: float,
        r_in: float, r_out: float,
        z0: float, z1: float,
        a0_deg: float, a1_deg: float,
        segs: int,
        mat: str,
        uv_scale: float = 0.5,
    ) -> None:
        """Closed cylindrical arc / full ring wall (for circular stacked-stone firepit & bench)."""
        full = abs((a1_deg - a0_deg) - 360.0) < 1e-3
        mi = self._m(mat)
        n = segs if full else segs + 1
        vi_b, vo_b, vi_t, vo_t = [], [], [], []
        for k in range(n):
            a = math.radians(a0_deg + (a1_deg - a0_deg) * (k / segs))
            ca, sa = math.cos(a), math.sin(a)
            vi_b.append(self.bm.verts.new(uvz_to_world(cu + r_in * ca, cv + r_in * sa, z0)))
            vo_b.append(self.bm.verts.new(uvz_to_world(cu + r_out * ca, cv + r_out * sa, z0)))
            vi_t.append(self.bm.verts.new(uvz_to_world(cu + r_in * ca, cv + r_in * sa, z1)))
            vo_t.append(self.bm.verts.new(uvz_to_world(cu + r_out * ca, cv + r_out * sa, z1)))
        for k in range(segs):
            kn = (k + 1) % segs if full else k + 1
            quads = [
                (vo_b[k], vo_b[kn], vo_t[kn], vo_t[k]),  # outer
                (vi_b[kn], vi_b[k], vi_t[k], vi_t[kn]),  # inner
                (vi_t[k], vo_t[k], vo_t[kn], vi_t[kn]),  # top
                (vo_b[k], vi_b[k], vi_b[kn], vo_b[kn]),  # bottom
            ]
            for q in quads:
                f = self.bm.faces.new(q)
                f.material_index = mi
                f.normal_update()
                self._assign_box_uv(f, uv_scale)
        if not full:
            for q in [
                (vi_b[0], vo_b[0], vo_t[0], vi_t[0]),
                (vo_b[-1], vi_b[-1], vi_t[-1], vo_t[-1]),
            ]:
                f = self.bm.faces.new(q)
                f.material_index = mi
                f.normal_update()
                self._assign_box_uv(f, uv_scale)

    def add_box_z_split(
        self,
        u0: float, u1: float,
        v0: float, v1: float,
        z0: float, z1: float,
        z_splits: Sequence[float],
        mat: str,
        uv_scale: float = 0.5,
    ) -> None:
        """Box cleanly stacked along architectural Z seams (guarantees AABB intersection for rotated wall fixtures!)."""
        zs = [z0] + sorted(z for z in z_splits if z0 + 0.01 < z < z1 - 0.01) + [z1]
        for za, zb in zip(zs[:-1], zs[1:]):
            self.add_box(u0, u1, v0, v1, za, zb, mat, uv_scale=uv_scale)

    def add_wall_u(
        self,
        u0: float, u1: float,
        v0: float, v1: float,
        z0: float, z1: float,
        openings: Sequence[Tuple[float, float, float, float]],
        mat: str,
        uv_scale: float = 0.5,
        z_splits: Sequence[float] = (),
    ) -> None:
        """Wall spanning along U (thickness v0..v1) with disjoint punched openings (ou0, ou1, oz0, oz1)."""
        rects = subtract_holes([(u0, u1, z0, z1)], openings)
        for ru0, ru1, rz0, rz1 in rects:
            if z_splits:
                self.add_box_z_split(ru0, ru1, v0, v1, rz0, rz1, z_splits, mat, uv_scale=uv_scale)
            else:
                self.add_box(ru0, ru1, v0, v1, rz0, rz1, mat, uv_scale=uv_scale)

    def add_wall_v(
        self,
        u0: float, u1: float,
        v0: float, v1: float,
        z0: float, z1: float,
        openings: Sequence[Tuple[float, float, float, float]],
        mat: str,
        uv_scale: float = 0.5,
        z_splits: Sequence[float] = (),
    ) -> None:
        """Wall spanning along V (thickness u0..u1) with disjoint punched openings (ov0, ov1, oz0, oz1)."""
        rects = subtract_holes([(v0, v1, z0, z1)], openings)
        for rv0, rv1, rz0, rz1 in rects:
            if z_splits:
                self.add_box_z_split(u0, u1, rv0, rv1, rz0, rz1, z_splits, mat, uv_scale=uv_scale)
            else:
                self.add_box(u0, u1, rv0, rv1, rz0, rz1, mat, uv_scale=uv_scale)

    def finalize(self, coll: bpy.types.Collection, parent: bpy.types.Object) -> bpy.types.Object:
        """Enforce centroid-referenced outward normals on every closed component (0 inverted shells)."""
        self.bm.verts.ensure_lookup_table()
        self.bm.edges.ensure_lookup_table()
        self.bm.faces.ensure_lookup_table()
        self.bm.verts.index_update()
        self.bm.edges.index_update()
        self.bm.faces.index_update()

        visited = set()
        for f0 in self.bm.faces:
            if f0.index in visited:
                continue
            comp_faces: List[bmesh.types.BMFace] = []
            stack = [f0]
            visited.add(f0.index)
            while stack:
                cf = stack.pop()
                comp_faces.append(cf)
                for e in cf.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            # Check if closed manifold shell
            edges_seen = set()
            is_closed = True
            for cf in comp_faces:
                for e in cf.edges:
                    if e.index not in edges_seen:
                        edges_seen.add(e.index)
                        if len(e.link_faces) != 2:
                            is_closed = False
                            break
                if not is_closed:
                    break
            if is_closed and len(comp_faces) >= 4:
                bmesh.ops.recalc_face_normals(self.bm, faces=comp_faces)
                # Centroid-referenced signed volume avoids float32 cancellation at world coords
                verts_set = set()
                for cf in comp_faces:
                    for v in cf.verts:
                        verts_set.add(v)
                c_ref = sum((v.co for v in verts_set), Vector((0.0, 0.0, 0.0))) / max(1, len(verts_set))
                vol6 = 0.0
                for cf in comp_faces:
                    vs = [v.co - c_ref for v in cf.verts]
                    v0 = vs[0]
                    for i in range(1, len(vs) - 1):
                        vol6 += v0.dot(vs[i].cross(vs[i + 1]))
                if vol6 < 0.0:
                    bmesh.ops.reverse_faces(self.bm, faces=comp_faces)

        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for mat in self.mat_list:
            mesh.materials.append(mat)
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        obj.parent = parent
        return obj


def add_area_light(
    name: str,
    u: float, v: float, z: float,
    size_u: float, size_v: float,
    power: float,
    color: Tuple[float, float, float] = (1.0, 0.92, 0.80),
) -> None:
    LIGHTS_SPEC.append((name, (u, v, z), (size_u, size_v), power, color))


# =============================================================================
# 3. 100% PROCEDURAL PBR + PACKED RGBA TEXTURE MATERIAL LIBRARY (0 FLAT SHADERS)
# =============================================================================


def _make_pbr_mat(
    name: str,
    col_a: Tuple[float, float, float],
    col_b: Tuple[float, float, float],
    rough_a: float,
    rough_b: float,
    metallic: float = 0.0,
    noise_scale: float = 18.0,
    bump_strength: float = 0.08,
    bump_dist: float = 0.01,
    pattern: str = "noise",
    brick_scale: float = 3.2,
    brick_mortar: Tuple[float, float, float] = (0.76, 0.72, 0.65),
    brick_width: float = 0.55,
    brick_height: float = 0.18,
    wave_scale: float = 12.0,
    coat: float = 0.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["UV" if pattern in ("brick", "wood", "tile") else "Object"], mp.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.58
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

    col_mix = nt.nodes.new("ShaderNodeMix")
    col_mix.data_type = "RGBA"
    col_mix.inputs["A"].default_value = (*col_a, 1.0)
    col_mix.inputs["B"].default_value = (*col_b, 1.0)

    rgh_map = nt.nodes.new("ShaderNodeMapRange")
    rgh_map.inputs["To Min"].default_value = rough_a
    rgh_map.inputs["To Max"].default_value = rough_b
    nt.links.new(noise.outputs["Fac"], rgh_map.inputs["Value"])
    nt.links.new(rgh_map.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = bump_dist

    if pattern == "brick":
        brk = nt.nodes.new("ShaderNodeTexBrick")
        brk.offset = 0.5
        brk.inputs["Scale"].default_value = brick_scale
        brk.inputs["Mortar Size"].default_value = 0.018
        brk.inputs["Mortar Smooth"].default_value = 0.25
        brk.inputs["Brick Width"].default_value = brick_width
        brk.inputs["Row Height"].default_value = brick_height
        brk.inputs["Color1"].default_value = (*col_a, 1.0)
        brk.inputs["Color2"].default_value = (*col_b, 1.0)
        brk.inputs["Mortar"].default_value = (*brick_mortar, 1.0)
        nt.links.new(mp.outputs["Vector"], brk.inputs["Vector"])
        # Blend subtle weathering noise over brick
        ov = nt.nodes.new("ShaderNodeMix")
        ov.data_type = "RGBA"
        ov.inputs["Factor"].default_value = 0.16
        nt.links.new(brk.outputs["Color"], ov.inputs["A"])
        nt.links.new(noise.outputs["Fac"], col_mix.inputs["Factor"])
        nt.links.new(col_mix.outputs["Result"], ov.inputs["B"])
        nt.links.new(ov.outputs["Result"], bsdf.inputs["Base Color"])

        # Combine brick mortar & fine stone grain into bump
        bmath = nt.nodes.new("ShaderNodeMath")
        bmath.operation = "MULTIPLY_ADD"
        bmath.inputs[1].default_value = 0.78
        nt.links.new(brk.outputs["Fac"], bmath.inputs[0])
        nt.links.new(noise.outputs["Fac"], bmath.inputs[2])
        nt.links.new(bmath.outputs["Value"], bump.inputs["Height"])
    elif pattern == "tile":
        brk = nt.nodes.new("ShaderNodeTexBrick")
        brk.offset = 0.0
        brk.inputs["Scale"].default_value = brick_scale
        brk.inputs["Mortar Size"].default_value = 0.014
        brk.inputs["Mortar Smooth"].default_value = 0.15
        brk.inputs["Brick Width"].default_value = brick_width
        brk.inputs["Row Height"].default_value = brick_height
        brk.inputs["Color1"].default_value = (*col_a, 1.0)
        brk.inputs["Color2"].default_value = (*col_b, 1.0)
        brk.inputs["Mortar"].default_value = (*brick_mortar, 1.0)
        nt.links.new(mp.outputs["Vector"], brk.inputs["Vector"])
        nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    elif pattern == "wood":
        # Refined fine-grain architectural wood (soft longitudinal grain, zero coarse zebra stripes!)
        mp.inputs["Scale"].default_value = (1.0, 5.5, 1.0)
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.bands_direction = "X"
        wv.inputs["Scale"].default_value = wave_scale
        wv.inputs["Distortion"].default_value = 6.5
        wv.inputs["Detail"].default_value = 6.0
        wv.inputs["Detail Scale"].default_value = 2.0
        nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
        mix_fac = nt.nodes.new("ShaderNodeMix")
        mix_fac.data_type = "FLOAT"
        mix_fac.inputs["Factor"].default_value = 0.45
        nt.links.new(wv.outputs["Fac"], mix_fac.inputs["A"])
        nt.links.new(noise.outputs["Fac"], mix_fac.inputs["B"])
        nt.links.new(mix_fac.outputs["Result"], col_mix.inputs["Factor"])
        nt.links.new(col_mix.outputs["Result"], bsdf.inputs["Base Color"])
        nt.links.new(mix_fac.outputs["Result"], bump.inputs["Height"])
    elif pattern == "marble":
        # Smooth organic veined Carrara marble (never corrugated stripes!)
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.bands_direction = "DIAGONAL"
        wv.wave_profile = "SIN"
        wv.inputs["Scale"].default_value = 1.6
        wv.inputs["Distortion"].default_value = 12.0
        wv.inputs["Detail"].default_value = 8.0
        wv.inputs["Detail Roughness"].default_value = 0.65
        nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeMapRange")
        ramp.inputs["From Min"].default_value = 0.62
        ramp.inputs["From Max"].default_value = 0.96
        ramp.inputs["To Min"].default_value = 0.0
        ramp.inputs["To Max"].default_value = 0.65
        nt.links.new(wv.outputs["Fac"], ramp.inputs["Value"])
        nt.links.new(ramp.outputs["Result"], col_mix.inputs["Factor"])
        nt.links.new(col_mix.outputs["Result"], bsdf.inputs["Base Color"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    else:
        nt.links.new(noise.outputs["Fac"], col_mix.inputs["Factor"])
        nt.links.new(col_mix.outputs["Result"], bsdf.inputs["Base Color"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])

    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _make_glass_mat(
    name: str,
    tint: Tuple[float, float, float],
    roughness: float = 0.04,
    transmission: float = 0.88,
    alpha: float = 0.34,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["IOR"].default_value = 1.52
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    bsdf.inputs["Alpha"].default_value = alpha
    # Subtle micro-rippled glass bump so zero flat 2-node shaders exist
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.0
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.008
    bp.inputs["Distance"].default_value = 0.002
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _make_emissive_mat(name: str, color: Tuple[float, float, float], strength: float) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.18
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 12.0
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.02
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _make_packed_art_mat(name: str, img_path: Path) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.42
    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(str(img_path), check_existing=True)
    img.pack()
    tex.image = img
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    # Subtle canvas weave bump
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 140.0
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.03
    bp.inputs["Distance"].default_value = 0.002
    nt.links.new(tc.outputs["UV"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_materials() -> Dict[str, bpy.types.Material]:
    m: Dict[str, bpy.types.Material] = {}
    # Exterior architectural palette (rich warm cream masonry & deep charcoal roof verified from hplegacy + z21 obliques)
    m["Mat_Cream_CMU_Scored"] = _make_pbr_mat(
        "Mat_Cream_CMU_Scored",
        (0.64, 0.58, 0.47), (0.58, 0.52, 0.42), 0.74, 0.88,
        pattern="brick", brick_scale=3.4, brick_width=0.80, brick_height=0.22,
        brick_mortar=(0.38, 0.34, 0.27), bump_strength=0.18, bump_dist=0.014,
    )
    m["Mat_Cream_Precast"] = _make_pbr_mat(
        "Mat_Cream_Precast",
        (0.70, 0.64, 0.53), (0.64, 0.58, 0.48), 0.62, 0.78,
        noise_scale=16.0, bump_strength=0.07, bump_dist=0.006,
    )
    m["Mat_Bronze_Aluminum"] = _make_pbr_mat(
        "Mat_Bronze_Aluminum",
        (0.045, 0.042, 0.038), (0.075, 0.070, 0.064), 0.24, 0.36,
        metallic=0.86, noise_scale=28.0, bump_strength=0.025,
    )
    m["Mat_Brushed_Aluminum"] = _make_pbr_mat(
        "Mat_Brushed_Aluminum",
        (0.66, 0.67, 0.69), (0.54, 0.55, 0.58), 0.22, 0.34,
        metallic=0.88, noise_scale=42.0, bump_strength=0.02,
    )
    m["Mat_Brushed_Bronze_Sign"] = _make_pbr_mat(
        "Mat_Brushed_Bronze_Sign",
        (0.36, 0.25, 0.13), (0.28, 0.19, 0.09), 0.20, 0.30,
        metallic=0.92, noise_scale=36.0, bump_strength=0.02,
    )
    m["Mat_Roof_EPDM"] = _make_pbr_mat(
        "Mat_Roof_EPDM",
        (0.036, 0.038, 0.042), (0.074, 0.068, 0.060), 0.76, 0.92,
        noise_scale=2.4, bump_strength=0.10, bump_dist=0.01,
    )
    m["Mat_Roof_Gravel"] = _make_pbr_mat(
        "Mat_Roof_Gravel",
        (0.50, 0.46, 0.39), (0.36, 0.33, 0.28), 0.84, 0.95,
        noise_scale=46.0, bump_strength=0.22, bump_dist=0.015,
    )
    m["Mat_Parapet_Coping"] = _make_pbr_mat(
        "Mat_Parapet_Coping",
        (0.58, 0.56, 0.52), (0.48, 0.46, 0.43), 0.32, 0.45,
        metallic=0.65, noise_scale=24.0, bump_strength=0.03,
    )
    m["Mat_HVAC_White"] = _make_pbr_mat(
        "Mat_HVAC_White",
        (0.76, 0.77, 0.78), (0.66, 0.67, 0.69), 0.36, 0.48,
        metallic=0.35, noise_scale=18.0, bump_strength=0.04,
    )
    m["Mat_HVAC_Dark"] = _make_pbr_mat(
        "Mat_HVAC_Dark",
        (0.16, 0.17, 0.18), (0.24, 0.25, 0.26), 0.42, 0.56,
        metallic=0.55, noise_scale=22.0, bump_strength=0.05,
    )
    m["Mat_Patio_Concrete"] = _make_pbr_mat(
        "Mat_Patio_Concrete",
        (0.58, 0.55, 0.49), (0.48, 0.45, 0.40), 0.76, 0.90,
        pattern="tile", brick_scale=1.6, brick_width=0.95, brick_height=0.95,
        brick_mortar=(0.34, 0.32, 0.29), bump_strength=0.10, bump_dist=0.008,
    )
    m["Mat_Balcony_Paver"] = _make_pbr_mat(
        "Mat_Balcony_Paver",
        (0.28, 0.27, 0.26), (0.22, 0.21, 0.20), 0.72, 0.86,
        pattern="tile", brick_scale=2.2, brick_width=0.70, brick_height=0.70,
        brick_mortar=(0.14, 0.14, 0.14), bump_strength=0.09,
    )
    m["Mat_Stacked_Stone"] = _make_pbr_mat(
        "Mat_Stacked_Stone",
        (0.56, 0.50, 0.40), (0.42, 0.37, 0.30), 0.78, 0.92,
        pattern="brick", brick_scale=4.2, brick_width=0.60, brick_height=0.16,
        brick_mortar=(0.28, 0.25, 0.21), bump_strength=0.22, bump_dist=0.018,
    )
    m["Mat_Wrought_Iron"] = _make_pbr_mat(
        "Mat_Wrought_Iron",
        (0.055, 0.058, 0.064), (0.085, 0.088, 0.094), 0.32, 0.46,
        metallic=0.88, noise_scale=32.0, bump_strength=0.035,
    )
    m["Mat_Shrub_Foliage"] = _make_pbr_mat(
        "Mat_Shrub_Foliage",
        (0.08, 0.21, 0.06), (0.16, 0.32, 0.10), 0.64, 0.84,
        noise_scale=36.0, bump_strength=0.32, bump_dist=0.02,
    )
    m["Mat_Shrub_Dark"] = _make_pbr_mat(
        "Mat_Shrub_Dark",
        (0.045, 0.13, 0.035), (0.095, 0.22, 0.065), 0.70, 0.88,
        noise_scale=34.0, bump_strength=0.32, bump_dist=0.02,
    )
    m["Mat_Hydrangea_White"] = _make_pbr_mat(
        "Mat_Hydrangea_White",
        (0.74, 0.78, 0.67), (0.58, 0.66, 0.50), 0.72, 0.88,
        noise_scale=44.0, bump_strength=0.24, bump_dist=0.016,
    )
    m["Mat_Hydrangea_Blossom"] = _make_pbr_mat(
        "Mat_Hydrangea_Blossom",
        (0.86, 0.85, 0.78), (0.72, 0.76, 0.66), 0.70, 0.86,
        noise_scale=52.0, bump_strength=0.26, bump_dist=0.016,
    )
    m["Mat_Mulch_Dark"] = _make_pbr_mat(
        "Mat_Mulch_Dark",
        (0.11, 0.075, 0.05), (0.17, 0.115, 0.08), 0.88, 0.96,
        noise_scale=44.0, bump_strength=0.26, bump_dist=0.018,
    )

    # Glazing & Emissives
    m["Mat_Glass_Arch"] = _make_glass_mat("Mat_Glass_Arch", (0.74, 0.82, 0.86), 0.04, 0.88, 0.34)
    m["Mat_Glass_Frosted"] = _make_glass_mat("Mat_Glass_Frosted", (0.86, 0.90, 0.92), 0.34, 0.70, 0.68)
    m["Mat_Mirror_Chrome"] = _make_pbr_mat(
        "Mat_Mirror_Chrome", (0.86, 0.88, 0.90), (0.82, 0.84, 0.86), 0.03, 0.06,
        metallic=0.98, noise_scale=30.0, bump_strength=0.005,
    )
    m["Mat_Crystal_Glass"] = _make_glass_mat("Mat_Crystal_Glass", (0.96, 0.97, 1.00), 0.03, 0.95, 0.26)
    m["Mat_Lamp_Emissive"] = _make_emissive_mat("Mat_Lamp_Emissive", (1.0, 0.93, 0.80), 4.5)
    m["Mat_Ember_Glow"] = _make_emissive_mat("Mat_Ember_Glow", (1.0, 0.36, 0.08), 5.5)

    # Interior architectural materials
    m["Mat_Plaster_Cream"] = _make_pbr_mat(
        "Mat_Plaster_Cream", (0.82, 0.78, 0.71), (0.77, 0.73, 0.66), 0.68, 0.80,
        noise_scale=14.0, bump_strength=0.035,
    )
    m["Mat_Plaster_WarmTaupe"] = _make_pbr_mat(
        "Mat_Plaster_WarmTaupe", (0.68, 0.62, 0.53), (0.62, 0.56, 0.48), 0.68, 0.80,
        noise_scale=14.0, bump_strength=0.035,
    )
    m["Mat_Ceiling_Coffered"] = _make_pbr_mat(
        "Mat_Ceiling_Coffered", (0.88, 0.87, 0.84), (0.83, 0.82, 0.79), 0.66, 0.78,
        pattern="tile", brick_scale=1.8, brick_width=0.90, brick_height=0.90,
        brick_mortar=(0.74, 0.72, 0.69), bump_strength=0.06,
    )
    m["Mat_Millwork_White"] = _make_pbr_mat(
        "Mat_Millwork_White", (0.86, 0.84, 0.79), (0.82, 0.80, 0.75), 0.34, 0.44,
        noise_scale=22.0, bump_strength=0.02, coat=0.15,
    )
    m["Mat_Brick_Weathered"] = _make_pbr_mat(
        "Mat_Brick_Weathered", (0.40, 0.16, 0.11), (0.28, 0.12, 0.09), 0.76, 0.90,
        pattern="brick", brick_scale=4.6, brick_width=0.52, brick_height=0.18,
        brick_mortar=(0.64, 0.59, 0.52), bump_strength=0.20, bump_dist=0.015,
    )
    m["Mat_Oak_Honey"] = _make_pbr_mat(
        "Mat_Oak_Honey", (0.48, 0.31, 0.16), (0.41, 0.25, 0.12), 0.30, 0.42,
        pattern="wood", wave_scale=24.0, bump_strength=0.028, coat=0.25,
    )
    m["Mat_Oak_Door"] = _make_pbr_mat(
        "Mat_Oak_Door", (0.39, 0.23, 0.11), (0.31, 0.18, 0.08), 0.28, 0.38,
        pattern="wood", wave_scale=22.0, bump_strength=0.026, coat=0.30,
    )
    m["Mat_Oak_Parquet"] = _make_pbr_mat(
        "Mat_Oak_Parquet", (0.46, 0.30, 0.16), (0.40, 0.25, 0.13), 0.28, 0.38,
        pattern="wood", wave_scale=32.0, bump_strength=0.022, coat=0.28,
    )
    m["Mat_Walnut_Dark"] = _make_pbr_mat(
        "Mat_Walnut_Dark", (0.18, 0.105, 0.062), (0.13, 0.072, 0.042), 0.26, 0.38,
        pattern="wood", wave_scale=24.0, bump_strength=0.025, coat=0.30,
    )
    m["Mat_Firebox_Brick"] = _make_pbr_mat(
        "Mat_Firebox_Brick", (0.045, 0.040, 0.038), (0.085, 0.070, 0.062), 0.86, 0.96,
        pattern="brick", brick_scale=5.2, brick_width=0.52, brick_height=0.18,
        brick_mortar=(0.03, 0.028, 0.026), bump_strength=0.22, bump_dist=0.015,
    )
    m["Mat_Wood_Log"] = _make_pbr_mat(
        "Mat_Wood_Log", (0.14, 0.085, 0.05), (0.24, 0.15, 0.09), 0.80, 0.94,
        pattern="wood", wave_scale=18.0, bump_strength=0.18, bump_dist=0.015,
    )
    m["Mat_Porcelain_White"] = _make_pbr_mat(
        "Mat_Porcelain_White", (0.93, 0.93, 0.92), (0.89, 0.89, 0.88), 0.08, 0.14,
        noise_scale=26.0, bump_strength=0.006, coat=0.65,
    )
    m["Mat_Red_Knob"] = _make_pbr_mat(
        "Mat_Red_Knob", (0.58, 0.04, 0.04), (0.44, 0.025, 0.025), 0.16, 0.24,
        noise_scale=28.0, bump_strength=0.01, coat=0.55,
    )
    m["Mat_Piano_Ebony"] = _make_pbr_mat(
        "Mat_Piano_Ebony", (0.025, 0.025, 0.028), (0.04, 0.04, 0.045), 0.08, 0.14,
        noise_scale=24.0, bump_strength=0.008, coat=0.85,
    )
    m["Mat_Terrazzo_Lobby"] = _make_pbr_mat(
        "Mat_Terrazzo_Lobby", (0.76, 0.73, 0.68), (0.58, 0.54, 0.49), 0.20, 0.32,
        noise_scale=38.0, bump_strength=0.03, coat=0.35,
    )
    m["Mat_Tile_Quarry"] = _make_pbr_mat(
        "Mat_Tile_Quarry", (0.46, 0.44, 0.42), (0.40, 0.38, 0.36), 0.46, 0.58,
        pattern="tile", brick_scale=3.8, brick_width=0.50, brick_height=0.50,
        brick_mortar=(0.28, 0.27, 0.26), bump_strength=0.07,
    )
    m["Mat_Tile_Bathroom"] = _make_pbr_mat(
        "Mat_Tile_Bathroom", (0.84, 0.85, 0.86), (0.76, 0.78, 0.80), 0.22, 0.34,
        pattern="tile", brick_scale=4.5, brick_width=0.45, brick_height=0.45,
        brick_mortar=(0.62, 0.64, 0.66), bump_strength=0.06,
    )
    m["Mat_Marble_Carrara"] = _make_pbr_mat(
        "Mat_Marble_Carrara", (0.90, 0.89, 0.87), (0.68, 0.70, 0.72), 0.12, 0.22,
        pattern="marble", noise_scale=18.0, bump_strength=0.008, coat=0.55,
    )
    m["Mat_Stainless_Steel"] = _make_pbr_mat(
        "Mat_Stainless_Steel", (0.70, 0.72, 0.74), (0.58, 0.60, 0.62), 0.22, 0.34,
        metallic=0.92, noise_scale=48.0, bump_strength=0.02,
    )
    m["Mat_Brass_Warm"] = _make_pbr_mat(
        "Mat_Brass_Warm", (0.72, 0.56, 0.26), (0.58, 0.44, 0.20), 0.18, 0.30,
        metallic=0.92, noise_scale=32.0, bump_strength=0.02,
    )

    # Signature Alpha Phi Bordeaux, Silver, Cream & Charcoal textiles
    m["Mat_Bordeaux_Velvet"] = _make_pbr_mat(
        "Mat_Bordeaux_Velvet", (0.19, 0.018, 0.038), (0.12, 0.010, 0.024), 0.72, 0.86,
        noise_scale=52.0, bump_strength=0.08,
    )
    m["Mat_Blush_Linen"] = _make_pbr_mat(
        "Mat_Blush_Linen", (0.74, 0.58, 0.58), (0.66, 0.50, 0.51), 0.78, 0.90,
        noise_scale=58.0, bump_strength=0.07,
    )
    m["Mat_Silver_Linen"] = _make_pbr_mat(
        "Mat_Silver_Linen", (0.68, 0.70, 0.73), (0.60, 0.62, 0.66), 0.74, 0.88,
        noise_scale=56.0, bump_strength=0.07,
    )
    m["Mat_Cream_Velvet"] = _make_pbr_mat(
        "Mat_Cream_Velvet", (0.82, 0.78, 0.71), (0.74, 0.70, 0.63), 0.74, 0.88,
        noise_scale=52.0, bump_strength=0.08,
    )
    m["Mat_Charcoal_Fabric"] = _make_pbr_mat(
        "Mat_Charcoal_Fabric", (0.14, 0.145, 0.16), (0.19, 0.195, 0.21), 0.76, 0.88,
        noise_scale=54.0, bump_strength=0.08,
    )
    m["Mat_Leather_Cognac"] = _make_pbr_mat(
        "Mat_Leather_Cognac", (0.30, 0.14, 0.07), (0.22, 0.10, 0.05), 0.34, 0.48,
        noise_scale=36.0, bump_strength=0.05,
    )
    m["Mat_Carpet_Bordeaux"] = _make_pbr_mat(
        "Mat_Carpet_Bordeaux", (0.17, 0.020, 0.042), (0.25, 0.042, 0.070), 0.84, 0.95,
        noise_scale=64.0, bump_strength=0.12,
    )
    m["Mat_Carpet_Cream"] = _make_pbr_mat(
        "Mat_Carpet_Cream", (0.76, 0.72, 0.66), (0.68, 0.64, 0.58), 0.84, 0.95,
        noise_scale=64.0, bump_strength=0.12,
    )
    m["Mat_Book_Navy"] = _make_pbr_mat(
        "Mat_Book_Navy", (0.08, 0.12, 0.24), (0.12, 0.17, 0.30), 0.62, 0.76,
        noise_scale=40.0, bump_strength=0.04,
    )
    m["Mat_Book_Forest"] = _make_pbr_mat(
        "Mat_Book_Forest", (0.08, 0.20, 0.12), (0.12, 0.26, 0.16), 0.62, 0.76,
        noise_scale=40.0, bump_strength=0.04,
    )
    m["Mat_Book_Ochre"] = _make_pbr_mat(
        "Mat_Book_Ochre", (0.58, 0.42, 0.16), (0.46, 0.32, 0.12), 0.62, 0.76,
        noise_scale=40.0, bump_strength=0.04,
    )

    # Packed RGBA custom museum-grade Alpha Phi artworks (9 images, 100% packed)
    art_files = {
        "Mat_Art_Crest": "aphi_crest_heritage.png",
        "Mat_Art_Monogram": "aphi_bordeaux_monogram.png",
        "Mat_Art_Comp1966": "aphi_composite_1966.png",
        "Mat_Art_Comp2026": "aphi_composite_2026.png",
        "Mat_Art_Botanical": "aphi_botanical_ivy.png",
        "Mat_Art_BellTower": "purdue_bell_tower_oil.png",
        "Mat_Art_Elevation": "aphi_elevation_sketch.png",
        "Mat_Art_Abstract": "midcentury_bordeaux_abstract.png",
        "Mat_Art_Fairway": "indiana_fairway_landscape.png",
        "Mat_Art_ExteriorPlaque": "aphi_exterior_plaque.png",
    }
    for mname, fn in art_files.items():
        p = ART_DIR / fn
        if not p.exists():
            raise FileNotFoundError(f"Missing art texture: {p}")
        m[mname] = _make_packed_art_mat(mname, p)

    art_files_r02 = {
        "Mat_Art_SheetMusic": "piano_sheet_music.png",
        "Mat_Art_RoomPlaques": "room_plaques_atlas.png",
    }
    for mname, fn in art_files_r02.items():
        p = ART_DIR_R02 / fn
        if not p.exists():
            raise FileNotFoundError(f"Missing r02 art texture: {p}")
        m[mname] = _make_packed_art_mat(mname, p)

    return m


# =============================================================================
# 4. EXTERIOR FACADE, WAFFLE-GRID, TERRACE, PORTE-COCHERE, FIREPIT & ROOFSCAPE
# =============================================================================


def _add_window_u(
    g_fr: GeomBuilder,
    g_gl: GeomBuilder,
    u0: float, u1: float,
    v_wall0: float, v_wall1: float,
    z0: float, z1: float,
    mat_frame: str = "Mat_Bronze_Aluminum",
    mat_glass: str = "Mat_Glass_Arch",
    transom_frac: float = 0.72,
    mullions: int = 0,
    is_door: bool = False,
) -> None:
    """Crisp dark-bronze framed window/door set inside wall thickness v_wall0..v_wall1."""
    vc = 0.5 * (v_wall0 + v_wall1)
    fd = 0.08
    fw = 0.055
    # Perimeter frame (non-overlapping top/bot full span, left/right inside)
    g_fr.add_box(u0, u1, vc - fd, vc + fd, z1 - fw, z1, mat_frame)
    if not is_door:
        g_fr.add_box(u0, u1, vc - fd, vc + fd, z0, z0 + fw, mat_frame)
        zb = z0 + fw
    else:
        g_fr.add_box(u0, u1, vc - fd, vc + fd, z0, z0 + 0.03, mat_frame)
        zb = z0 + 0.03
    g_fr.add_box(u0, u0 + fw, vc - fd, vc + fd, zb, z1 - fw, mat_frame)
    g_fr.add_box(u1 - fw, u1, vc - fd, vc + fd, zb, z1 - fw, mat_frame)

    iu0, iu1 = u0 + fw, u1 - fw
    iz0, iz1 = zb, z1 - fw
    # Optional horizontal transom & vertical mullions
    if transom_frac > 0.0:
        zt = iz0 + (iz1 - iz0) * transom_frac
        g_fr.add_box(iu0, iu1, vc - 0.04, vc + 0.04, zt - 0.022, zt + 0.022, mat_frame)
        # Upper and lower glass panes (disjoint from transom bar!)
        if mullions > 0:
            step = (iu1 - iu0) / (mullions + 1)
            for k in range(1, mullions + 1):
                mu = iu0 + k * step
                g_fr.add_box(mu - 0.022, mu + 0.022, vc - 0.04, vc + 0.04, iz0, zt - 0.022, mat_frame)
                g_fr.add_box(mu - 0.022, mu + 0.022, vc - 0.04, vc + 0.04, zt + 0.022, iz1, mat_frame)
            mid = 0.5 * (iu0 + iu1)
            need_center_stile = is_door and (mullions % 2 == 0)
            if need_center_stile:
                g_fr.add_box(mid - 0.028, mid + 0.028, vc - 0.042, vc + 0.042, iz0, zt - 0.022, mat_frame)
            for k in range(mullions + 1):
                pu0 = iu0 + k * step + (0.022 if k > 0 else 0.0)
                pu1 = iu0 + (k + 1) * step - (0.022 if k < mullions else 0.0)
                if need_center_stile and pu0 < mid < pu1:
                    g_gl.add_box(pu0 + 0.002, mid - 0.030, vc - 0.01, vc + 0.01, iz0 + 0.002, zt - 0.024, mat_glass)
                    g_gl.add_box(mid + 0.030, pu1 - 0.002, vc - 0.01, vc + 0.01, iz0 + 0.002, zt - 0.024, mat_glass)
                else:
                    g_gl.add_box(pu0 + 0.002, pu1 - 0.002, vc - 0.01, vc + 0.01, iz0 + 0.002, zt - 0.024, mat_glass)
                g_gl.add_box(pu0 + 0.002, pu1 - 0.002, vc - 0.01, vc + 0.01, zt + 0.024, iz1 - 0.002, mat_glass)
        else:
            if is_door:
                mid = 0.5 * (iu0 + iu1)
                g_fr.add_box(mid - 0.028, mid + 0.028, vc - 0.042, vc + 0.042, iz0, zt - 0.022, mat_frame)
                g_gl.add_box(iu0 + 0.002, mid - 0.030, vc - 0.01, vc + 0.01, iz0 + 0.002, zt - 0.024, mat_glass)
                g_gl.add_box(mid + 0.030, iu1 - 0.002, vc - 0.01, vc + 0.01, iz0 + 0.002, zt - 0.024, mat_glass)
            else:
                g_gl.add_box(iu0 + 0.002, iu1 - 0.002, vc - 0.01, vc + 0.01, iz0 + 0.002, zt - 0.024, mat_glass)
            g_gl.add_box(iu0 + 0.002, iu1 - 0.002, vc - 0.01, vc + 0.01, zt + 0.024, iz1 - 0.002, mat_glass)
    else:
        g_gl.add_box(iu0 + 0.002, iu1 - 0.002, vc - 0.01, vc + 0.01, iz0 + 0.002, iz1 - 0.002, mat_glass)

    # Door handles for French/entry doors
    if is_door:
        mid = 0.5 * (iu0 + iu1)
        for su in (-0.09, 0.09):
            g_fr.add_box(mid + su - 0.015, mid + su + 0.015, vc - 0.09, vc - 0.055, z0 + 0.92, z0 + 1.24, "Mat_Brushed_Aluminum")
            g_fr.add_box(mid + su - 0.015, mid + su + 0.015, vc + 0.055, vc + 0.09, z0 + 0.92, z0 + 1.24, "Mat_Brushed_Aluminum")


def _add_window_v(
    g_fr: GeomBuilder,
    g_gl: GeomBuilder,
    u_wall0: float, u_wall1: float,
    v0: float, v1: float,
    z0: float, z1: float,
    mat_frame: str = "Mat_Bronze_Aluminum",
    mat_glass: str = "Mat_Glass_Arch",
    transom_frac: float = 0.72,
    mullions: int = 0,
    is_door: bool = False,
) -> None:
    """Crisp dark-bronze framed window/door set inside V-running wall thickness u_wall0..u_wall1."""
    uc = 0.5 * (u_wall0 + u_wall1)
    fd = 0.08
    fw = 0.055
    g_fr.add_box(uc - fd, uc + fd, v0, v1, z1 - fw, z1, mat_frame)
    if not is_door:
        g_fr.add_box(uc - fd, uc + fd, v0, v1, z0, z0 + fw, mat_frame)
        zb = z0 + fw
    else:
        g_fr.add_box(uc - fd, uc + fd, v0, v1, z0, z0 + 0.03, mat_frame)
        zb = z0 + 0.03
    g_fr.add_box(uc - fd, uc + fd, v0, v0 + fw, zb, z1 - fw, mat_frame)
    g_fr.add_box(uc - fd, uc + fd, v1 - fw, v1, zb, z1 - fw, mat_frame)

    iv0, iv1 = v0 + fw, v1 - fw
    iz0, iz1 = zb, z1 - fw
    if transom_frac > 0.0:
        zt = iz0 + (iz1 - iz0) * transom_frac
        g_fr.add_box(uc - 0.04, uc + 0.04, iv0, iv1, zt - 0.022, zt + 0.022, mat_frame)
        if mullions > 0:
            step = (iv1 - iv0) / (mullions + 1)
            for k in range(1, mullions + 1):
                mv = iv0 + k * step
                g_fr.add_box(uc - 0.04, uc + 0.04, mv - 0.022, mv + 0.022, iz0, zt - 0.022, mat_frame)
                g_fr.add_box(uc - 0.04, uc + 0.04, mv - 0.022, mv + 0.022, zt + 0.022, iz1, mat_frame)
            mid = 0.5 * (iv0 + iv1)
            need_center_stile = is_door and (mullions % 2 == 0)
            if need_center_stile:
                g_fr.add_box(uc - 0.042, uc + 0.042, mid - 0.028, mid + 0.028, iz0, zt - 0.022, mat_frame)
            for k in range(mullions + 1):
                pv0 = iv0 + k * step + (0.022 if k > 0 else 0.0)
                pv1 = iv0 + (k + 1) * step - (0.022 if k < mullions else 0.0)
                if need_center_stile and pv0 < mid < pv1:
                    g_gl.add_box(uc - 0.01, uc + 0.01, pv0 + 0.002, mid - 0.030, iz0 + 0.002, zt - 0.024, mat_glass)
                    g_gl.add_box(uc - 0.01, uc + 0.01, mid + 0.030, pv1 - 0.002, iz0 + 0.002, zt - 0.024, mat_glass)
                else:
                    g_gl.add_box(uc - 0.01, uc + 0.01, pv0 + 0.002, pv1 - 0.002, iz0 + 0.002, zt - 0.024, mat_glass)
                g_gl.add_box(uc - 0.01, uc + 0.01, pv0 + 0.002, pv1 - 0.002, zt + 0.024, iz1 - 0.002, mat_glass)
        else:
            if is_door:
                mid = 0.5 * (iv0 + iv1)
                g_fr.add_box(uc - 0.042, uc + 0.042, mid - 0.028, mid + 0.028, iz0, zt - 0.022, mat_frame)
                g_gl.add_box(uc - 0.01, uc + 0.01, iv0 + 0.002, mid - 0.030, iz0 + 0.002, zt - 0.024, mat_glass)
                g_gl.add_box(uc - 0.01, uc + 0.01, mid + 0.030, iv1 - 0.002, iz0 + 0.002, zt - 0.024, mat_glass)
            else:
                g_gl.add_box(uc - 0.01, uc + 0.01, iv0 + 0.002, iv1 - 0.002, iz0 + 0.002, zt - 0.024, mat_glass)
            g_gl.add_box(uc - 0.01, uc + 0.01, iv0 + 0.002, iv1 - 0.002, zt + 0.024, iz1 - 0.002, mat_glass)
    else:
        g_gl.add_box(uc - 0.01, uc + 0.01, iv0 + 0.002, iv1 - 0.002, iz0 + 0.002, iz1 - 0.002, mat_glass)

    if is_door:
        mid = 0.5 * (iv0 + iv1)
        for sv in (-0.09, 0.09):
            g_fr.add_box(uc - 0.09, uc - 0.055, mid + sv - 0.015, mid + sv + 0.015, z0 + 0.92, z0 + 1.24, "Mat_Brushed_Aluminum")
            g_fr.add_box(uc + 0.055, uc + 0.09, mid + sv - 0.015, mid + sv + 0.015, z0 + 0.92, z0 + 1.24, "Mat_Brushed_Aluminum")


def _add_waffle_grid_u(
    g_trim: GeomBuilder,
    u_start: float, u_end: float,
    v_face: float, out_sign: float,
    bay_centers: Sequence[float],
    bay_w: float = 0.88,
) -> None:
    """Signature Mid-Century waffle-grid projecting precast concrete stringcourses & vertical fins (L3 & L4)."""
    proj = 0.24
    v0 = v_face if out_sign > 0 else v_face - proj
    v1 = v_face + proj if out_sign > 0 else v_face

    # Continuous horizontal concrete stringcourses at L3 sill, L3->L4 slab, L4 sill, roof cornice
    h_bands = [
        (Z3_FL - 0.08, Z3_FL + 0.14),
        (Z3_FL + 0.62, Z3_FL + 0.78),
        (Z4_FL - 0.08, Z4_FL + 0.14),
        (Z4_FL + 0.62, Z4_FL + 0.78),
        (Z_ROOF_TOP - 0.24, Z_ROOF_TOP),
    ]
    for zb0, zb1 in h_bands:
        g_trim.add_box(u_start, u_end, v0, v1, zb0, zb1, "Mat_Cream_Precast")

    # Projecting vertical fins flanking every window bay & short sill drop-fins (disjoint from h_bands!)
    fin_w = 0.14
    fin_us = set()
    for cu in bay_centers:
        fin_us.add(round(cu - 0.5 * bay_w - 0.5 * fin_w, 3))
        fin_us.add(round(cu + 0.5 * bay_w + 0.5 * fin_w, 3))
    sorted_fins = sorted(fin_us)
    # Merge fins closer than 0.18 m
    merged: List[float] = []
    for fu in sorted_fins:
        if not merged or (fu - merged[-1]) > 0.20:
            merged.append(fu)
        else:
            merged[-1] = 0.5 * (merged[-1] + fu)

    # Vertical spans strictly between horizontal bands (0 SAT overlap!)
    v_spans = [
        (Z3_FL + 0.14, Z3_FL + 0.62),
        (Z3_FL + 0.78, Z4_FL - 0.08),
        (Z4_FL + 0.14, Z4_FL + 0.62),
        (Z4_FL + 0.78, Z_ROOF_TOP - 0.24),
    ]
    for fu in merged:
        if u_start + 0.05 < fu < u_end - 0.05:
            for zs0, zs1 in v_spans:
                g_trim.add_box(fu - 0.5 * fin_w, fu + 0.5 * fin_w, v0, v1, zs0, zs1, "Mat_Cream_Precast")


def _add_waffle_grid_v(
    g_trim: GeomBuilder,
    v_start: float, v_end: float,
    u_face: float, out_sign: float,
    bay_centers: Sequence[float],
    bay_w: float = 0.88,
) -> None:
    """Signature Mid-Century waffle-grid projecting precast concrete stringcourses & vertical fins along V."""
    proj = 0.24
    u0 = u_face if out_sign > 0 else u_face - proj
    u1 = u_face + proj if out_sign > 0 else u_face

    h_bands = [
        (Z3_FL - 0.08, Z3_FL + 0.14),
        (Z3_FL + 0.62, Z3_FL + 0.78),
        (Z4_FL - 0.08, Z4_FL + 0.14),
        (Z4_FL + 0.62, Z4_FL + 0.78),
        (Z_ROOF_TOP - 0.24, Z_ROOF_TOP),
    ]
    for zb0, zb1 in h_bands:
        g_trim.add_box(u0, u1, v_start, v_end, zb0, zb1, "Mat_Cream_Precast")

    fin_w = 0.14
    fin_vs = set()
    for cv in bay_centers:
        fin_vs.add(round(cv - 0.5 * bay_w - 0.5 * fin_w, 3))
        fin_vs.add(round(cv + 0.5 * bay_w + 0.5 * fin_w, 3))
    merged: List[float] = []
    for fv in sorted(fin_vs):
        if not merged or (fv - merged[-1]) > 0.20:
            merged.append(fv)
        else:
            merged[-1] = 0.5 * (merged[-1] + fv)

    v_spans = [
        (Z3_FL + 0.14, Z3_FL + 0.62),
        (Z3_FL + 0.78, Z4_FL - 0.08),
        (Z4_FL + 0.14, Z4_FL + 0.62),
        (Z4_FL + 0.78, Z_ROOF_TOP - 0.24),
    ]
    for fv in merged:
        if v_start + 0.05 < fv < v_end - 0.05:
            for zs0, zs1 in v_spans:
                g_trim.add_box(u0, u1, fv - 0.5 * fin_w, fv + 0.5 * fin_w, zs0, zs1, "Mat_Cream_Precast")


def build_exterior(
    g_wall: GeomBuilder,
    g_trim: GeomBuilder,
    g_roof: GeomBuilder,
    g_hvac: GeomBuilder,
    g_fr: GeomBuilder,
    g_gl: GeomBuilder,
    g_terrace: GeomBuilder,
    g_site: GeomBuilder,
    g_sign: GeomBuilder,
) -> Dict[str, List[Tuple[float, float, float, float]]]:
    """Build complete 4-story Mid-Century Modern exterior on exact 16-vertex campus footprint."""
    # ------------------------------------------------------------------
    # Foundation plinth (-0.10 .. 0.00 m) matching baseline Z_min exactly
    # ------------------------------------------------------------------
    for u0, u1, v0, v1 in FOOTPRINT_RECTS:
        g_wall.add_box(u0, u1, v0, v1, Z_FOUND, 0.00, "Mat_Cream_Precast")

    # ------------------------------------------------------------------
    # 1. NE TERRACE FACADE (v06->v07: U = 4.26..24.01, V = 30.54..30.90)
    # ------------------------------------------------------------------
    # Verified window bay rhythm from hplegacy + east_crop:
    #   L3 & L4: 4 (U=6.0..10.6) - solid - 4 (U=13.2..17.8) - solid - 2 (U=20.6..22.9)
    ne_upper_us = [6.30, 7.50, 8.70, 9.90, 13.45, 14.65, 15.85, 17.05, 20.85, 22.05]
    ne_opens: List[Tuple[float, float, float, float]] = []
    # L1: 5 arched-top dining arcade bays (outer 3 windows, center 2 French doors)
    ne_l1_centers = [7.60, 10.90, 14.20, 17.50, 20.80]
    for idx, cu in enumerate(ne_l1_centers):
        w0, w1 = cu - 1.18, cu + 1.18
        is_door = idx in (2, 3)
        z0 = Z1_FL if is_door else Z1_FL + 0.36
        z1 = Z1_CL - 0.24
        ne_opens.append((w0, w1, z0, z1))
        _add_window_u(g_fr, g_gl, w0, w1, 30.54, 30.90, z0, z1, transom_frac=0.76, mullions=1, is_door=is_door)
        # Smooth 8-segment curved segmental arch spandrels inside the outer reveal (hplegacy exact!)
        g_trim.add_arch_spandrels_u(w0, w1, 30.82, 30.92, z1, 0.34, "Mat_Cream_Precast", segs=8)
    # L2: Floor-to-ceiling dark-bronze sunroom terrace glazing + patio doors (behind cantilevered balcony!)
    ne_l2_bays = [(6.20, 10.60, False), (11.20, 15.40, True), (16.00, 19.60, False), (20.20, 23.20, False)]
    for w0, w1, is_door in ne_l2_bays:
        z0 = Z2_FL if is_door else Z2_FL + 0.14
        z1 = Z2_CL - 0.22
        ne_opens.append((w0, w1, z0, z1))
        _add_window_u(g_fr, g_gl, w0, w1, 30.54, 30.90, z0, z1, transom_frac=0.78, mullions=2 if (w1 - w0) > 3.8 else 1, is_door=is_door)
    # L3 & L4: Waffle-grid recessed bedroom windows (4 - 4 - 2)
    for zfl in (Z3_FL, Z4_FL):
        for cu in ne_upper_us:
            w0, w1 = cu - 0.44, cu + 0.44
            z0, z1 = zfl + 0.78, zfl + 2.86
            ne_opens.append((w0, w1, z0, z1))
            _add_window_u(g_fr, g_gl, w0, w1, 30.54, 30.90, z0, z1, transom_frac=0.72)

    g_wall.add_wall_u(4.26, 24.01, 30.54, 30.90, 0.00, Z4_CL, ne_opens, "Mat_Cream_Precast")
    _add_waffle_grid_u(g_trim, 4.26, 24.01, 30.90, +1.0, ne_upper_us)

    # ------------------------------------------------------------------
    # 2. SE END TOWER (v07->v11: U=24.01..28.17, V=18.53..29.31)
    # ------------------------------------------------------------------
    # v07->v08 step return (U=23.65..24.01, V=29.31..30.54)
    g_wall.add_box(23.65, 24.01, 29.31, 30.54, 0.00, Z4_CL, "Mat_Cream_CMU_Scored")
    # v08->v09 NE return of SE tower (U=24.01..28.17, V=28.95..29.31) - blank scored CMU
    g_wall.add_box(24.01, 28.17, 28.95, 29.31, 0.00, Z4_CL, "Mat_Cream_CMU_Scored")
    # v09->v10 SE Parking-Lot Main Facade (U=27.81..28.17, V=18.53..28.95)
    # Main entrance brushed-aluminum & glass double doors under porte-cochere (V=21.2..25.4, Z=0.08..2.92)
    se_opens = [(21.40, 25.20, Z1_FL, Z1_CL - 0.22)]
    g_wall.add_wall_v(
        27.81, 28.17, 18.53, 28.95, 0.00, Z4_CL, se_opens, "Mat_Cream_CMU_Scored",
        z_splits=(7.60, 7.84, 8.14, 8.26, 8.32, 8.52, 8.68, 8.76, 9.04, 9.22),
    )
    _add_window_v(
        g_fr, g_gl, 27.81, 28.17, 21.40, 25.20, Z1_FL, Z1_CL - 0.22,
        mat_frame="Mat_Brushed_Aluminum", transom_frac=0.76, mullions=2, is_door=True,
    )
    # Horizontal stringcourse belt at L2 slab across SE tower (strictly clear of porte-cochere V=20.54..26.06!)
    g_trim.add_box(28.17, 28.24, 18.53, 20.52, Z2_FL - 0.14, Z2_FL + 0.06, "Mat_Cream_Precast")
    g_trim.add_box(28.17, 28.24, 26.08, 29.31, Z2_FL - 0.14, Z2_FL + 0.06, "Mat_Cream_Precast")
    # Vertical architectural reveal pilasters on blank SE tower (above porte-cochere & clear of Α Φ signage!)
    for rv in (23.20, 26.20):
        g_trim.add_box(28.17, 28.23, rv - 0.06, rv + 0.06, 3.74, Z_ROOF_TOP, "Mat_Cream_Precast")

    # v10->v11 SE tower south return (U=24.13..27.81, V=18.53..18.89)
    # Verified in south_crop & west_crop: 3 tall vertical slit windows on L2, L3, L4 + L1 glazed side entry
    se_ret_opens: List[Tuple[float, float, float, float]] = []
    # L1 recessed side entry door
    se_ret_opens.append((24.65, 25.85, Z1_FL, Z1_CL - 0.45))
    _add_window_u(g_fr, g_gl, 24.65, 25.85, 18.53, 18.89, Z1_FL, Z1_CL - 0.45, transom_frac=0.80, is_door=True)
    # L2, L3, L4: 3 tall vertical narrow slit windows
    for zfl, zcl in [(Z2_FL, Z2_CL), (Z3_FL, Z3_CL), (Z4_FL, Z4_CL)]:
        for su in (25.00, 25.95, 26.90):
            se_ret_opens.append((su - 0.26, su + 0.26, zfl + 0.65, zcl - 0.35))
            _add_window_u(g_fr, g_gl, su - 0.26, su + 0.26, 18.53, 18.89, zfl + 0.65, zcl - 0.35, transom_frac=0.72)
    g_wall.add_wall_u(24.13, 27.81, 18.53, 18.89, 0.00, Z4_CL, se_ret_opens, "Mat_Cream_CMU_Scored")
    # v11->v12 tiny step (U=23.77..24.13, V=18.15..18.53)
    g_wall.add_box(23.77, 24.13, 18.15, 18.53, 0.00, Z4_CL, "Mat_Cream_Precast")

    # ------------------------------------------------------------------
    # 3. INNER COURTYARD SE WING (v12->v13: U=12.38..23.77, V=18.15..18.51)
    # ------------------------------------------------------------------
    # Verified in south_crop & west_crop:
    #   L1: 3 ground lounge/lobby windows
    #   L2: 4 large dark-bronze Library windows (center bay)
    #   L3 & L4: waffle-grid 4 - solid - 2 (U=13.5..17.9 and U=20.7..22.9)
    cs_upper_us = [13.80, 15.00, 16.20, 17.40, 21.05, 22.25]
    cs_opens: List[Tuple[float, float, float, float]] = []
    # L1 windows (strictly clear of structural stair columns at U=12.64 & U=15.62!)
    for cu, hw in [(14.40, 0.94), (18.60, 1.05), (21.80, 1.05)]:
        cs_opens.append((cu - hw, cu + hw, Z1_FL + 0.55, Z1_CL - 0.30))
        _add_window_u(g_fr, g_gl, cu - hw, cu + hw, 18.15, 18.51, Z1_FL + 0.55, Z1_CL - 0.30, transom_frac=0.74, mullions=1)
    # L2: 4 large dark-bronze lounge/library windows (strictly clear of stair columns U=12.64 & U=15.62!)
    for cu, hw in [(14.40, 0.86), (16.65, 0.65), (19.30, 0.86), (21.80, 0.86)]:
        cs_opens.append((cu - hw, cu + hw, Z2_FL + 0.42, Z2_CL - 0.32))
        _add_window_u(g_fr, g_gl, cu - hw, cu + hw, 18.15, 18.51, Z2_FL + 0.42, Z2_CL - 0.32, transom_frac=0.72, mullions=1)
    # L3 & L4 waffle-grid bays
    for zfl in (Z3_FL, Z4_FL):
        for cu in cs_upper_us:
            w0, w1 = cu - 0.44, cu + 0.44
            z0, z1 = zfl + 0.78, zfl + 2.86
            cs_opens.append((w0, w1, z0, z1))
            _add_window_u(g_fr, g_gl, w0, w1, 18.15, 18.51, z0, z1, transom_frac=0.72)

    g_wall.add_wall_u(12.38, 23.77, 18.15, 18.51, 0.00, Z4_CL, cs_opens, "Mat_Cream_Precast")
    _add_waffle_grid_u(g_trim, 12.64, 24.13, 18.15, -1.0, cs_upper_us)

    # ------------------------------------------------------------------
    # 4. INNER COURTYARD SW WING (v13->v14: U=12.02..12.38, V=4.16..18.15)
    # ------------------------------------------------------------------
    # Verified in south_crop, east_crop & panhellenic_alphaphi_02.jpg top-right:
    #   L1: Chapter Lounge windows (V=5.2..12.0) + under-stair arched arcade
    #   L2: Recessed Covered Arched Colonnade / Porch + Main Courtyard Entry Doors (V=11.6..17.4) + Suite window
    #   L3 & L4: waffle-grid 2 - solid - 4 - solid - 2
    cw_upper_vs = [5.65, 6.85, 9.55, 10.75, 11.95, 13.15, 15.65, 16.85]
    cw_opens: List[Tuple[float, float, float, float]] = []
    # L1 Chapter Lounge & Under-Landing Arcade windows (100% CLEAR of exterior concrete stair V=8.40..14.00!)
    cw_opens.append((5.40, 7.80, Z1_FL + 0.55, Z1_CL - 0.30))
    _add_window_v(g_fr, g_gl, 12.02, 12.38, 5.40, 7.80, Z1_FL + 0.55, Z1_CL - 0.30, transom_frac=0.74, mullions=1)
    cw_opens.append((14.70, 16.90, Z1_FL + 0.55, Z1_CL - 0.30))
    _add_window_v(g_fr, g_gl, 12.02, 12.38, 14.70, 16.90, Z1_FL + 0.55, Z1_CL - 0.30, transom_frac=0.74, mullions=1)
    g_trim.add_arch_spandrels_v(12.30, 12.40, 14.70, 16.90, Z1_CL - 0.30, 0.28, "Mat_Cream_Precast", segs=8)
    # L2 House Director & Parlor windows (sills strictly ABOVE sloped stair rail!) + Main Arched Courtyard Entry Doors
    cw_opens.append((5.60, 8.20, Z2_FL + 0.48, Z2_CL - 0.34))
    _add_window_v(g_fr, g_gl, 12.02, 12.38, 5.60, 8.20, Z2_FL + 0.48, Z2_CL - 0.34, transom_frac=0.72, mullions=1)
    cw_opens.append((9.60, 12.60, Z2_FL + 0.48, Z2_CL - 0.34))
    _add_window_v(g_fr, g_gl, 12.02, 12.38, 9.60, 12.60, Z2_FL + 0.48, Z2_CL - 0.34, transom_frac=0.74, mullions=1)
    # Courtyard main arched double entry doors centered squarely on Level-2 top landing (V=14.60..17.00)
    cw_opens.append((14.60, 17.00, Z2_FL, Z2_CL - 0.28))
    _add_window_v(g_fr, g_gl, 12.02, 12.38, 14.60, 17.00, Z2_FL, Z2_CL - 0.28, transom_frac=0.76, mullions=1, is_door=True)
    # Smooth curved segmental arch spandrels framing L2 courtyard openings (panhellenic top-right exact!)
    for av0, av1 in [(9.60, 12.60), (14.60, 17.00)]:
        g_trim.add_arch_spandrels_v(12.30, 12.40, av0, av1, Z2_CL - 0.28 if av0 > 14.0 else Z2_CL - 0.34, 0.32, "Mat_Cream_Precast", segs=8)
    # L3 & L4 waffle-grid bays
    for zfl in (Z3_FL, Z4_FL):
        for cv in cw_upper_vs:
            w0, w1 = cv - 0.44, cv + 0.44
            z0, z1 = zfl + 0.78, zfl + 2.86
            cw_opens.append((w0, w1, z0, z1))
            _add_window_v(g_fr, g_gl, 12.02, 12.38, w0, w1, z0, z1, transom_frac=0.72)

    g_wall.add_wall_v(12.02, 12.38, 4.16, 18.15, 0.00, Z4_CL, cw_opens, "Mat_Cream_Precast")
    _add_waffle_grid_v(g_trim, 4.16, 18.15, 12.38, +1.0, cw_upper_vs)

    # ------------------------------------------------------------------
    # 5. SW END TOWER (v14->v02: U=0.00..10.83, V=0.00..4.16)
    # ------------------------------------------------------------------
    # v14->v15 step (U=10.83..12.02, V=4.16..4.52)
    g_wall.add_box(10.83, 12.02, 4.16, 4.52, 0.00, Z4_CL, "Mat_Cream_CMU_Scored")
    # v15->v00 SE return of SW tower (U=10.47..10.83, V=0.00..4.52)
    g_wall.add_box(10.47, 10.83, 0.00, 4.52, 0.00, Z4_CL, "Mat_Cream_CMU_Scored")
    # v00->v01 SW Blank Scored Masonry End Wall (U=0.00..10.47, V=0.00..0.36)
    g_wall.add_box(0.00, 10.47, 0.00, 0.36, 0.00, Z4_CL, "Mat_Cream_CMU_Scored")
    g_trim.add_box(0.00, 10.83, -0.07, 0.00, Z2_FL - 0.14, Z2_FL + 0.06, "Mat_Cream_Precast")
    for ru in (3.60, 7.20):
        g_trim.add_box(ru - 0.06, ru + 0.06, -0.06, 0.00, Z2_FL + 0.06, Z_ROOF_TOP, "Mat_Cream_Precast")
    # v01->v02 NW return of SW tower (U=0.00..0.36, V=0.36..4.16)
    g_wall.add_box(0.00, 0.36, 0.36, 4.16, 0.00, Z4_CL, "Mat_Cream_CMU_Scored")
    # v02->v03 tiny step (bridges U=-0.02..0.36 without overlapping v03->v04 at U=-0.38..-0.02)
    g_wall.add_box(-0.02, 0.36, 4.16, 4.52, 0.00, Z4_CL, "Mat_Cream_Precast")

    # ------------------------------------------------------------------
    # 6. NW GOLF-COURSE FACADE (v03->v04: U=-0.38..-0.02, V=4.16..23.91)
    # ------------------------------------------------------------------
    # Verified in north_crop & west_crop:
    #   L1: Walkout dark glazing overlooking golf course fairway
    #   L2: Large horizontal window bands (House Director Suite + Executive Boardroom)
    #   L3 & L4: Waffle-grid 4 - solid - 4 - solid - 2 (symmetric to NE facade!)
    nw_upper_vs = [6.00, 7.20, 8.40, 9.60, 12.80, 14.00, 15.20, 16.40, 19.60, 20.80]
    nw_opens: List[Tuple[float, float, float, float]] = []
    # L1 walkout windows (Chapter Lounge, Laundry, Kitchen)
    for cv in (6.40, 9.80, 14.80, 20.40):
        nw_opens.append((cv - 1.25, cv + 1.25, Z1_FL + 0.52, Z1_CL - 0.28))
        _add_window_v(g_fr, g_gl, -0.38, -0.02, cv - 1.25, cv + 1.25, Z1_FL + 0.52, Z1_CL - 0.28, transom_frac=0.74, mullions=1)
    # L2 large dark-bronze windows (House Director Suite, Boardroom)
    for cv in (6.40, 10.60, 15.80, 20.40):
        nw_opens.append((cv - 1.35, cv + 1.35, Z2_FL + 0.40, Z2_CL - 0.28))
        _add_window_v(g_fr, g_gl, -0.38, -0.02, cv - 1.35, cv + 1.35, Z2_FL + 0.40, Z2_CL - 0.28, transom_frac=0.74, mullions=2)
    # L3 & L4 waffle-grid bays (last 2 bays at V=19.6, 20.8 are frosted communal bathroom daylight glazing!)
    for zfl in (Z3_FL, Z4_FL):
        for idx, cv in enumerate(nw_upper_vs):
            w0, w1 = cv - 0.44, cv + 0.44
            z0, z1 = zfl + 0.78, zfl + 2.86
            nw_opens.append((w0, w1, z0, z1))
            gm = "Mat_Glass_Frosted" if idx >= 8 else "Mat_Glass_Arch"
            _add_window_v(g_fr, g_gl, -0.38, -0.02, w0, w1, z0, z1, mat_glass=gm, transom_frac=0.72)

    g_wall.add_wall_v(-0.38, -0.02, 4.16, 23.91, 0.00, Z4_CL, nw_opens, "Mat_Cream_Precast")
    _add_waffle_grid_v(g_trim, 4.16, 23.91, -0.38, -1.0, nw_upper_vs)

    # ------------------------------------------------------------------
    # 7. NORTH OUTER CORNER RETURNS (v04->v05 & v05->v06)
    # ------------------------------------------------------------------
    # v04->v05 (U=-0.02..4.26, V=23.55..23.91) - blank scored masonry + corner slit windows near v05
    v45_opens = []
    for zfl, zcl in [(Z2_FL, Z2_CL), (Z3_FL, Z3_CL), (Z4_FL, Z4_CL)]:
        v45_opens.append((3.00, 3.64, zfl + 0.70, zcl - 0.34))
        _add_window_u(g_fr, g_gl, 3.00, 3.64, 23.55, 23.91, zfl + 0.70, zcl - 0.34, mat_glass="Mat_Glass_Frosted" if zfl >= Z3_FL else "Mat_Glass_Arch", transom_frac=0.72)
    g_wall.add_wall_u(-0.02, 4.26, 23.55, 23.91, 0.00, Z4_CL, v45_opens, "Mat_Cream_CMU_Scored")
    # v05->v06 (U=4.26..4.62, V=23.91..30.54) - blank scored cream return facing NW
    g_wall.add_box(4.26, 4.62, 23.91, 30.54, 0.00, Z4_CL, "Mat_Cream_CMU_Scored")

    # ------------------------------------------------------------------
    # 8. SIGNATURE NE LEVEL-2 CANTILEVERED TERRACE BALCONY (hplegacy exact!)
    # ------------------------------------------------------------------
    # Concrete balcony deck projecting 2.25 m out along +V (U=5.20..24.01, V=30.90..33.15)
    g_terrace.add_box(5.20, 24.01, 30.90, 33.15, Z2_FL - 0.32, Z2_FL - 0.02, "Mat_Cream_Precast")
    # Dark charcoal stone terrace pavers sitting cleanly on top of deck
    g_terrace.add_box(5.26, 23.95, 30.92, 33.09, Z2_FL - 0.02, Z2_FL + 0.02, "Mat_Balcony_Paver")
    # Dark-bronze vertical picket balcony railing (Z = Z2_FL+0.02 .. Z2_FL+1.08)
    rz0, rz1 = Z2_FL + 0.02, Z2_FL + 1.08
    # Top & bottom continuous bronze rails along front (V=33.04) and two ends (U=5.28, U=23.93)
    g_terrace.add_box(5.26, 23.95, 33.01, 33.07, rz1 - 0.045, rz1, "Mat_Bronze_Aluminum")
    g_terrace.add_box(5.26, 23.95, 33.01, 33.07, rz0 + 0.06, rz0 + 0.10, "Mat_Bronze_Aluminum")
    for eu in (5.28, 23.93):
        g_terrace.add_box(eu - 0.03, eu + 0.03, 30.92, 33.01, rz1 - 0.045, rz1, "Mat_Bronze_Aluminum")
        g_terrace.add_box(eu - 0.03, eu + 0.03, 30.92, 33.01, rz0 + 0.06, rz0 + 0.10, "Mat_Bronze_Aluminum")
        for pv in [31.15 + k * 0.18 for k in range(11)]:
            if pv < 32.98:
                g_terrace.add_box(eu - 0.012, eu + 0.012, pv - 0.012, pv + 0.012, rz0 + 0.10, rz1 - 0.045, "Mat_Bronze_Aluminum")
    # Main front vertical pickets + heavier newel posts (strictly disjoint from bottom rail rz0+0.06..rz0+0.10!)
    n_p = int((23.86 - 5.36) / 0.16)
    for k in range(n_p + 1):
        pu = 5.36 + k * ((23.86 - 5.36) / n_p)
        is_post = (k % 12 == 0)
        hw = 0.024 if is_post else 0.012
        if is_post:
            g_terrace.add_box(pu - hw, pu + hw, 33.04 - hw, 33.04 + hw, rz0, rz0 + 0.06, "Mat_Bronze_Aluminum")
        g_terrace.add_box(pu - hw, pu + hw, 33.04 - hw, 33.04 + hw, rz0 + 0.10, rz1 - 0.045, "Mat_Bronze_Aluminum")
    # 3 Spherical milk-glass globe balcony post lamps (exact detail from hplegacy_alpha_phi_exterior.png!)
    for lu in (8.60, 14.60, 20.60):
        g_terrace.add_cyl(lu, 33.04, rz1, rz1 + 0.62, 0.025, 0.025, 10, "Mat_Bronze_Aluminum")
        g_terrace.add_sphere(lu, 33.04, rz1 + 0.78, 0.16, mat="Mat_Lamp_Emissive")
    # Balcony wrought-iron outdoor lounge chairs & side tables (seen on east_crop!)
    for tu in (8.20, 13.00, 18.20, 21.80):
        g_terrace.add_cyl(tu, 32.05, rz0, rz0 + 0.03, 0.22, 0.22, 12, "Mat_Wrought_Iron")
        g_terrace.add_cyl(tu, 32.05, rz0 + 0.03, rz0 + 0.68, 0.03, 0.03, 10, "Mat_Wrought_Iron")
        g_terrace.add_cyl(tu, 32.05, rz0 + 0.68, rz0 + 0.72, 0.38, 0.38, 16, "Mat_Wrought_Iron")
        for su in (-0.68, 0.68):
            cu = tu + su
            g_terrace.add_box(cu - 0.22, cu + 0.22, 31.83, 32.27, rz0 + 0.42, rz0 + 0.46, "Mat_Wrought_Iron")
            for lx in (-0.19, 0.19):
                for ly in (-0.19, 0.19):
                    g_terrace.add_box(cu + lx - 0.015, cu + lx + 0.015, 32.05 + ly - 0.015, 32.05 + ly + 0.015, rz0, rz0 + 0.42, "Mat_Wrought_Iron")
            bx = cu + (0.20 if su > 0 else -0.20)
            g_terrace.add_box(bx - 0.02, bx + 0.02, 31.83, 32.27, rz0 + 0.46, rz0 + 0.86, "Mat_Wrought_Iron")

    # ------------------------------------------------------------------
    # 9. SE MAIN ENTRY PORTE-COCHERE CANOPY & 3D "Α Φ" SIGNAGE
    # ------------------------------------------------------------------
    # Flat-roofed canopy projecting 4.35 m along +U from SE wall (U=28.17..32.52, V=20.60..26.00)
    # Dark-bronze fascia perimeter & soffit deck (Z=3.26..3.66)
    g_terrace.add_box(28.17, 32.52, 20.60, 26.00, 3.26, 3.54, "Mat_Cream_Precast")
    g_terrace.add_box(28.17, 32.58, 20.54, 26.06, 3.54, 3.70, "Mat_Bronze_Aluminum")
    g_terrace.add_box(28.25, 32.44, 20.68, 25.92, 3.70, 3.75, "Mat_Roof_Gravel")
    # 2 sleek cream precast outer support piers seated cleanly on bronze plinths (0.06..0.24 -> 0.24..3.26)
    for pv in (20.95, 25.65):
        g_terrace.add_box(31.84, 32.36, pv - 0.26, pv + 0.26, 0.06, 0.24, "Mat_Bronze_Aluminum")
        g_terrace.add_box(31.88, 32.32, pv - 0.22, pv + 0.22, 0.24, 3.26, "Mat_Cream_Precast")
    # Recessed LED soffit downlights under canopy
    for lu in (29.40, 31.10):
        for lv in (21.90, 23.30, 24.70):
            g_terrace.add_cyl(lu, lv, 3.24, 3.26, 0.09, 0.09, 12, "Mat_Lamp_Emissive")

    # Sculpted 3D Brushed-Bronze "Α Φ" & crisp engraved "ALPHA PHI • 801" plaque pinned cleanly to SE tower (U=28.170!)
    su0, su1 = 28.192, 28.262
    # True diagonal triangular Letter Α (V=19.80..20.92, Z=8.10..9.26) — crossbar connected within 4 mm of BOTH legs!
    g_sign.add_sloped_beam_v(su0, su1, 19.80, 8.10, 20.30, 9.10, 0.16, "Mat_Brushed_Bronze_Sign")
    g_sign.add_sloped_beam_v(su0, su1, 20.42, 9.10, 20.92, 8.10, 0.16, "Mat_Brushed_Bronze_Sign")
    g_sign.add_box(su0, su1, 20.30, 20.42, 9.10, 9.26, "Mat_Brushed_Bronze_Sign")
    g_sign.add_box(su0, su1, 20.044, 20.676, 8.46, 8.58, "Mat_Brushed_Bronze_Sign")
    # Physical cylindrical bronze standoff pins centered strictly behind every bronze stroke of Α to U=28.170!
    for pv, pz in [(19.84, 8.26), (20.09, 8.76), (20.36, 9.18), (20.63, 8.76), (20.88, 8.26), (20.22, 8.52), (20.50, 8.52)]:
        g_sign.add_cyl_u(28.170, su0, pv, pz, 0.015, 0.015, 10, "Mat_Brushed_Bronze_Sign")
    # True circular 24-segment Letter Φ (V=21.36..22.28, Z=8.04..9.32) — inner stem within 4 mm of ring + pinned to wall!
    phi_v, phi_z = 21.82, 8.68
    g_sign.add_oval_ring_v(su0, su1, phi_v, phi_z, 0.34, 0.30, 0.46, 0.42, 24, "Mat_Brushed_Bronze_Sign")
    g_sign.add_box(su0, su1, phi_v - 0.06, phi_v + 0.06, phi_z + 0.42, phi_z + 0.64, "Mat_Brushed_Bronze_Sign")
    g_sign.add_box(su0, su1, phi_v - 0.06, phi_v + 0.06, phi_z - 0.296, phi_z + 0.296, "Mat_Brushed_Bronze_Sign")
    g_sign.add_box(su0, su1, phi_v - 0.06, phi_v + 0.06, phi_z - 0.64, phi_z - 0.42, "Mat_Brushed_Bronze_Sign")
    for pv, pz in [
        (phi_v, phi_z + 0.54), (phi_v, phi_z), (phi_v, phi_z - 0.54),
        (phi_v - 0.40, phi_z), (phi_v + 0.40, phi_z), (phi_v, phi_z + 0.36), (phi_v, phi_z - 0.36),
    ]:
        g_sign.add_cyl_u(28.170, su0, pv, pz, 0.015, 0.015, 10, "Mat_Brushed_Bronze_Sign")
    # Engraved RGBA brushed-bronze plaque ("ALPHA PHI • 801") mounted on 4 corner bronze standoff pins
    g_sign.add_art_quad_box(28.188, 28.232, 19.76, 22.42, 7.52, 7.92, "Mat_Art_ExteriorPlaque", "Mat_Brushed_Bronze_Sign", "+U")
    for pv in (19.86, 22.32):
        for pz in (7.60, 7.84):
            g_sign.add_cyl_u(28.170, 28.188, pv, pz, 0.014, 0.014, 10, "Mat_Brushed_Bronze_Sign")

    # ------------------------------------------------------------------
    # 10. NE DINING PATIO, CIRCULAR STACKED-STONE FIREPIT & COURTYARD STAIR
    # ------------------------------------------------------------------
    # Paved NE stone dining patio (U=5.00..24.40, V=30.90..35.00, Z=-0.10..0.06)
    g_site.add_box(5.00, 24.40, 30.90, 35.00, Z_FOUND, 0.06, "Mat_Patio_Concrete")
    # 4 Black wrought-iron patio café tables & chairs (hplegacy exact!)
    for tu in (8.40, 12.60, 16.80, 21.00):
        tv = 33.40
        g_site.add_cyl(tu, tv, 0.06, 0.09, 0.28, 0.28, 14, "Mat_Wrought_Iron")
        g_site.add_cyl(tu, tv, 0.09, 0.74, 0.035, 0.035, 10, "Mat_Wrought_Iron")
        g_site.add_cyl(tu, tv, 0.74, 0.78, 0.54, 0.54, 18, "Mat_Wrought_Iron")
        for ang_deg in (0, 90, 180, 270):
            a = math.radians(ang_deg)
            cu = tu + 0.86 * math.cos(a)
            cv = tv + 0.86 * math.sin(a)
            g_site.add_box(cu - 0.21, cu + 0.21, cv - 0.21, cv + 0.21, 0.48, 0.52, "Mat_Wrought_Iron", rot_z_deg=ang_deg)
            for lx in (-0.18, 0.18):
                for ly in (-0.18, 0.18):
                    g_site.add_box(cu + lx - 0.015, cu + lx + 0.015, cv + ly - 0.015, cv + ly + 0.015, 0.06, 0.48, "Mat_Wrought_Iron")
            bu = cu + 0.20 * math.cos(a)
            bv = cv + 0.20 * math.sin(a)
            g_site.add_box(bu - 0.02, bu + 0.02, bv - 0.20, bv + 0.20, 0.52, 0.90, "Mat_Wrought_Iron", rot_z_deg=ang_deg)

    # Circular Stacked-Stone Firepit & Smooth Curved Seating Ring (SE NE-patio corner: U=26.90, V=32.85)
    fcu, fcv = 26.90, 32.85
    g_site.add_cyl(fcu, fcv, Z_FOUND, 0.06, 2.38, 2.38, 36, "Mat_Patio_Concrete")
    # Smooth 36-segment curved stacked-limestone seat wall opening directly toward NE dining patio (-U: 135..245 deg!)
    g_site.add_ring_wall(fcu, fcv, 1.74, 2.22, 0.06, 0.54, -115.0, 135.0, 36, "Mat_Stacked_Stone")
    g_site.add_ring_wall(fcu, fcv, 1.69, 2.27, 0.54, 0.60, -115.0, 135.0, 36, "Mat_Cream_Precast")
    # Central circular stacked-stone firepit bowl + glowing ember bed + charred grate & split hardwood logs
    g_site.add_ring_wall(fcu, fcv, 0.46, 0.78, 0.06, 0.48, 0.0, 360.0, 28, "Mat_Stacked_Stone")
    g_site.add_ring_wall(fcu, fcv, 0.42, 0.82, 0.48, 0.54, 0.0, 360.0, 28, "Mat_Cream_Precast")
    g_site.add_cyl(fcu, fcv, 0.06, 0.34, 0.45, 0.45, 20, "Mat_Ember_Glow")
    for gi in (-0.20, 0.0, 0.20):
        g_site.add_box(fcu - 0.32, fcu + 0.32, fcv + gi - 0.015, fcv + gi + 0.015, 0.34, 0.37, "Mat_Wrought_Iron")
    g_site.add_cyl_u(fcu - 0.28, fcu + 0.28, fcv - 0.10, 0.42, 0.048, 0.045, 10, "Mat_Wood_Log")
    g_site.add_cyl_u(fcu - 0.26, fcu + 0.26, fcv + 0.11, 0.42, 0.046, 0.044, 10, "Mat_Wood_Log")
    g_site.add_cyl_v(fcu, fcv - 0.26, fcv + 0.26, 0.50, 0.044, 0.042, 10, "Mat_Wood_Log")

    # Paved SE Entry Plaza under porte-cochere & connecting walkway to firepit (strictly disjoint)
    g_site.add_box(28.17, 33.40, 19.60, 27.60, Z_FOUND, 0.06, "Mat_Patio_Concrete")
    g_site.add_box(24.40, 28.40, 29.31, 30.40, Z_FOUND, 0.06, "Mat_Patio_Concrete")

    # Stone-curbed foundation planting beds & layered multi-cluster evergreen boxwoods / blooming white hydrangea
    g_site.add_box(24.02, 28.15, 29.32, 30.22, 0.06, 0.14, "Mat_Mulch_Dark")
    g_site.add_box(24.02, 28.15, 30.22, 30.30, 0.06, 0.18, "Mat_Cream_Precast")
    for idx_s, su in enumerate((24.70, 25.95, 27.25)):
        g_site.add_bush(su, 29.76, 0.14, 0.48, 0.38, 0.42, mat="Mat_Shrub_Foliage", seed=10 + idx_s)
    g_site.add_box(22.55, 24.32, 30.92, 31.72, 0.06, 0.14, "Mat_Mulch_Dark")
    g_site.add_box(22.55, 24.32, 31.72, 31.80, 0.06, 0.18, "Mat_Cream_Precast")
    g_site.add_bush(23.44, 31.32, 0.14, 0.58, 0.36, 0.42, mat="Mat_Shrub_Foliage", seed=20, is_hydrangea=True)
    # Curbed mulch beds & layered boxwood shrubs flanking SE porte-cochere
    for idx_s, sv in enumerate((19.95, 26.65)):
        g_site.add_box(28.45, 31.15, sv - 0.50, sv + 0.50, 0.06, 0.13, "Mat_Mulch_Dark")
        g_site.add_bush(29.15, sv, 0.13, 0.48, 0.42, 0.42, mat="Mat_Shrub_Foliage", seed=30 + idx_s)
        g_site.add_bush(30.40, sv, 0.13, 0.42, 0.38, 0.38, mat="Mat_Shrub_Foliage", seed=40 + idx_s)

    # Inner L-Courtyard Exterior Precast Concrete Grand Staircase rising to Level-2 Courtyard Entry (v13->v14!)
    # Strictly coordinated with L1/L2 glazing: stair runs V=8.40..14.00 along solid masonry pier, ZERO window clash!
    g_site.add_box(12.38, 16.00, 5.60, 18.14, Z_FOUND, 0.06, "Mat_Patio_Concrete")
    # Top Level-2 landing platform right outside the V=14.60..17.00 arched courtyard double doors (V=14.00..17.60)
    g_site.add_box(12.38, 14.30, 14.00, 17.60, 3.18, Z2_FL, "Mat_Cream_Precast")
    # 2 sleek precast support columns under outer corners of top landing (cleanly flanking L1 window 14.70..16.90!)
    for pv in (14.14, 17.44):
        g_site.add_box(13.94, 14.26, pv - 0.15, pv + 0.15, 0.06, 3.18, "Mat_Cream_Precast")
    # 18 solid smooth precast concrete risers ascending from V=8.40 (Z=0.06) to V=14.00 (Z=3.48) + charcoal nosings!
    n_steps = 18
    dv_s = (14.00 - 8.40) / n_steps
    dz_s = (Z2_FL - 0.06) / n_steps
    for k in range(n_steps):
        sv0 = 8.40 + k * dv_s
        sv1 = sv0 + dv_s
        sz1 = 0.06 + (k + 1) * dz_s
        g_site.add_box(12.40, 14.26, sv0, sv1, 0.06, sz1 - 0.025, "Mat_Cream_Precast")
        g_site.add_box(12.40, 14.26, sv0, sv1, sz1 - 0.025, sz1, "Mat_Balcony_Paver")
    # Matte-black wrought-iron balustrade with vertical corner newel posts (zero protruding rail ends!)
    z_rail0 = 0.06 + 0.94
    z_rail1 = Z2_FL + 0.94
    # Bottom, transition, and north-corner newel posts
    g_site.add_box(14.15, 14.23, 8.38, 8.46, 0.06 + dz_s, z_rail0 + 0.07, "Mat_Wrought_Iron")
    g_site.add_box(14.15, 14.23, 13.96, 14.04, Z2_FL, z_rail1 + 0.07, "Mat_Wrought_Iron")
    g_site.add_box(14.15, 14.23, 17.50, 17.58, Z2_FL, z_rail1 + 0.07, "Mat_Wrought_Iron")
    g_site.add_sloped_beam_v(14.16, 14.22, 8.46, z_rail0, 13.96, z_rail1, 0.05, "Mat_Wrought_Iron")
    for k in range(n_steps):
        sv0 = 8.40 + k * dv_s
        sv = sv0 + 0.5 * dv_s
        if 8.50 < sv < 13.92:
            sz = 0.06 + (k + 1) * dz_s
            frac = (sv - 8.46) / (13.96 - 8.46)
            z_top_bal = z_rail0 + frac * (z_rail1 - z_rail0) - 0.012
            g_site.add_box(14.17, 14.21, sv - 0.012, sv + 0.012, sz, z_top_bal, "Mat_Wrought_Iron")
    # Top landing black wrought-iron railings terminating cleanly into corner newel posts
    g_site.add_box(14.16, 14.22, 14.04, 17.50, Z2_FL + 0.94, Z2_FL + 0.99, "Mat_Wrought_Iron")
    g_site.add_box(12.40, 14.15, 17.51, 17.57, Z2_FL + 0.94, Z2_FL + 0.99, "Mat_Wrought_Iron")
    for k in range(19):
        pv = 14.16 + k * 0.18
        if pv < 17.46:
            g_site.add_box(14.18, 14.21, pv - 0.011, pv + 0.011, Z2_FL, Z2_FL + 0.94, "Mat_Wrought_Iron")
    for k in range(10):
        pu = 12.50 + k * 0.18
        if pu < 14.12:
            g_site.add_box(pu - 0.011, pu + 0.011, 17.52, 17.56, Z2_FL, Z2_FL + 0.94, "Mat_Wrought_Iron")

    # ------------------------------------------------------------------
    # 11. UNIFIED FLAT CHARCOAL EPDM ROOF, PARAPET COPING & ROOFTOP HVAC
    # ------------------------------------------------------------------
    for u0, u1, v0, v1 in FOOTPRINT_RECTS:
        g_roof.add_box(u0, u1, v0, v1, Z4_CL, Z_ROOF_TOP, "Mat_Roof_EPDM")

    # Continuous perimeter cream parapet walls + brushed stone/metal coping around entire 16-vertex perimeter
    # Built as disjoint segments strictly matching the outer boundary (width 0.36 m)
    parapet_segs = [
        # SW tower
        (0.00, 10.83, 0.00, 0.36),        # v00->v01
        (0.00, 0.36, 0.36, 4.16),         # v01->v02
        (10.47, 10.83, 0.36, 4.52),       # v15->v00
        # SW main wing
        (-0.38, 0.00, 4.16, 23.91),       # v03->v04
        (0.00, 4.26, 23.55, 23.91),       # v04->v05
        (12.02, 12.38, 4.16, 18.15),      # v13->v14
        (10.83, 12.02, 4.16, 4.52),       # v14->v15
        # NE/SE main wing
        (4.26, 4.62, 23.55, 30.90),       # v05->v06
        (4.62, 24.01, 30.54, 30.90),      # v06->v07
        (23.65, 24.01, 29.31, 30.54),     # v07->v08
        (12.38, 24.13, 18.15, 18.51),     # v12->v13
        # SE tower
        (24.01, 28.17, 28.95, 29.31),     # v08->v09
        (27.81, 28.17, 18.53, 28.95),     # v09->v10
        (24.13, 27.81, 18.53, 18.89),     # v10->v11
    ]
    for pu0, pu1, pv0, pv1 in parapet_segs:
        g_roof.add_box(pu0, pu1, pv0, pv1, Z_ROOF_TOP, Z_PARAPET, "Mat_Cream_Precast")
        g_roof.add_box(pu0, pu1, pv0, pv1, Z_PARAPET, Z_COPING, "Mat_Parapet_Coping")

    # Rooftop Mechanical Cluster (verified exact count & layout from north_crop & west_crop!):
    # 4 white curved-top HVAC condenser units along NW junction (U=5.2..10.4, V=29.2..30.2)
    for k in range(4):
        cu = 5.65 + k * 1.32
        cv = 29.65
        g_hvac.add_box(cu - 0.52, cu + 0.52, cv - 0.44, cv + 0.44, Z_ROOF_TOP, Z_ROOF_TOP + 0.16, "Mat_HVAC_Dark")
        g_hvac.add_box(cu - 0.48, cu + 0.48, cv - 0.40, cv + 0.40, Z_ROOF_TOP + 0.16, Z_ROOF_TOP + 1.06, "Mat_HVAC_White")
        g_hvac.add_cyl(cu, cv, Z_ROOF_TOP + 1.06, Z_ROOF_TOP + 1.14, 0.34, 0.32, 16, "Mat_HVAC_Dark")
    # 3 white curved-top HVAC condenser units perpendicular beside them (U=11.4, V=24.6..28.2)
    for k in range(3):
        cu = 11.55
        cv = 24.90 + k * 1.32
        g_hvac.add_box(cu - 0.44, cu + 0.44, cv - 0.52, cv + 0.52, Z_ROOF_TOP, Z_ROOF_TOP + 0.16, "Mat_HVAC_Dark")
        g_hvac.add_box(cu - 0.40, cu + 0.40, cv - 0.48, cv + 0.48, Z_ROOF_TOP + 0.16, Z_ROOF_TOP + 1.06, "Mat_HVAC_White")
        g_hvac.add_cyl(cu, cv, Z_ROOF_TOP + 1.06, Z_ROOF_TOP + 1.14, 0.34, 0.32, 16, "Mat_HVAC_Dark")
    # Central rectangular rooftop AHU / duct penthouse (U=15.4..18.4, V=23.6..25.0)
    g_hvac.add_box(15.40, 18.40, 23.60, 25.00, Z_ROOF_TOP, Z_ROOF_TOP + 0.22, "Mat_HVAC_Dark")
    g_hvac.add_box(15.48, 18.32, 23.68, 24.92, Z_ROOF_TOP + 0.22, Z_ROOF_TOP + 1.24, "Mat_HVAC_White")
    g_hvac.add_box(14.10, 15.48, 24.02, 24.58, Z_ROOF_TOP + 0.36, Z_ROOF_TOP + 0.86, "Mat_Brushed_Aluminum")
    # Roof access hatch near SE stair & SW wing exhaust fan
    g_hvac.add_box(23.00, 24.10, 25.80, 26.90, Z_ROOF_TOP, Z_ROOF_TOP + 0.42, "Mat_HVAC_Dark")
    g_hvac.add_box(22.96, 24.14, 25.76, 26.94, Z_ROOF_TOP + 0.42, Z_ROOF_TOP + 0.48, "Mat_HVAC_White")
    g_hvac.add_box(7.80, 9.20, 19.80, 21.00, Z_ROOF_TOP, Z_ROOF_TOP + 0.82, "Mat_HVAC_White")
    # Paired neat white exhaust vents along both wings' parapets (matching west_crop & north_crop!)
    vent_pts = [
        (2.4, 7.0), (2.4, 14.5), (9.6, 7.0), (9.6, 14.5),
        (14.8, 20.4), (20.4, 20.4), (16.4, 28.2), (21.6, 28.2), (25.8, 22.0),
    ]
    for vu, vv in vent_pts:
        g_hvac.add_box(vu - 0.32, vu + 0.32, vv - 0.22, vv + 0.22, Z_ROOF_TOP, Z_ROOF_TOP + 0.34, "Mat_HVAC_White")
        g_hvac.add_box(vu - 0.36, vu + 0.36, vv - 0.26, vv + 0.26, Z_ROOF_TOP + 0.34, Z_ROOF_TOP + 0.40, "Mat_Parapet_Coping")

    return {
        "ne": ne_opens,
        "se_end": se_opens,
        "se_ret": se_ret_opens,
        "cs": cs_opens,
        "cw": cw_opens,
        "nw": nw_opens,
        "v45": v45_opens,
    }


# =============================================================================
# 5. INTERIOR SLABS, PARTITIONS, CONTINUOUS MILLWORK, STAIRCASES & COFFERING
# =============================================================================

# Interior clear floor bounds (strictly inside WALL_T = 0.36 m outer walls so slabs never clip exterior walls!)
INT_FLOOR_RECTS: List[Tuple[float, float, float, float]] = [
    (0.36, 10.47, 0.36, 4.16),      # SW Tower interior
    (0.00, 12.02, 4.16, 18.15),     # SW Main Wing interior (matches NW inner face -0.02 -> 0.00)
    (0.00, 4.26, 18.15, 23.55),     # NW Corner interior
    (4.26, 24.01, 18.51, 30.54),    # NE/SE Main Wing interior (note U=4.26..4.62 is wall at V>23.91, trimmed below!)
    (24.01, 27.81, 18.89, 28.95),   # SE Tower interior
]
# Trim tiny corner strips that belong to exterior walls so slabs NEVER intersect exterior walls:
INT_FLOOR_CLEAN: List[Tuple[float, float, float, float]] = [
    (0.36, 10.47, 0.36, 4.16),      # SW Tower interior
    (0.00, 12.02, 4.52, 18.15),     # SW Main Wing interior (above v14->v15 & v02->v03 steps!)
    (0.36, 10.47, 4.16, 4.52),      # Bridge between SW Tower & SW Main Wing
    (0.00, 4.26, 18.15, 23.55),     # NW Corner interior
    (4.26, 12.38, 18.15, 23.91),    # Central L-Junction interior
    (4.62, 23.65, 23.91, 30.54),    # NE Main Wing interior (Dining / Sunroom / NE Bedrooms)
    (12.38, 23.77, 18.51, 23.91),   # SE Inner Wing interior (Grand Stair / Library / SE Bedrooms)
    (23.65, 24.01, 18.89, 29.31),   # Threshold strip into SE Tower (strictly clear of v07->v08 & v11->v12)
    (24.01, 27.81, 18.89, 28.95),   # SE Tower interior (Entry Vestibule / SE Study / SE Fire Stair)
]
# Wait — check 23.65..24.01 vs 12.38..23.77! Trim SE Inner Wing to U=12.38..23.65!
INT_FLOOR_CLEAN[6] = (12.38, 23.65, 18.51, 23.91)
# And check 23.65..24.01 V bounds: v07->v08 occupies V=29.31..30.54, v11->v12 occupies U=23.77..24.13 V=18.15..18.53,
# so V=18.89..28.95 on U=23.65..24.01 is 100% strictly inside walls & pairwise disjoint from every other rect!
INT_FLOOR_CLEAN[7] = (23.65, 24.01, 18.89, 28.95)


def build_slabs_and_ceilings(g_slab: GeomBuilder, g_mill: GeomBuilder) -> None:
    """Build 4 levels of disjoint interior floors, inter-floor slabs (cut cleanly around 3 stairwells), & L2 coffers."""
    # Level 1 ground floor slab (Z = 0.00 .. Z1_FL = 0.08) — continuous across entire interior!
    for u0, u1, v0, v1 in INT_FLOOR_CLEAN:
        # Material zones on L1: Quarry tile in Kitchen/Laundry, Terrazzo in SE Entry/Hall, Oak Parquet elsewhere
        mat = "Mat_Oak_Parquet"
        if u1 <= 6.80 and v0 >= 12.80 and v1 <= 24.00:
            mat = "Mat_Tile_Quarry"
        elif u0 >= 23.60:
            mat = "Mat_Terrazzo_Lobby"
        g_slab.add_box(u0, u1, v0, v1, 0.00, Z1_FL, mat)

    # Inter-floor structural slabs (L1->L2, L2->L3, L3->L4), cut cleanly around all 3 stairwells!
    floor_pairs = [
        (Z1_CL, Z2_FL, "Mat_Oak_Parquet", "Mat_Ceiling_Coffered"),
        (Z2_CL, Z3_FL, "Mat_Oak_Honey", "Mat_Plaster_Cream"),
        (Z3_CL, Z4_FL, "Mat_Oak_Honey", "Mat_Plaster_Cream"),
    ]
    cut_rects = subtract_holes(INT_FLOOR_CLEAN, STAIR_CUTOUTS)
    for z_bot, z_top, fl_mat, cl_mat in floor_pairs:
        z_mid = 0.5 * (z_bot + z_top)
        for u0, u1, v0, v1 in cut_rects:
            # Bathroom tile zone on L3 & L4 (NW corner U < 5.10, V > 17.50)
            fm = fl_mat
            if z_top >= Z3_FL and u1 <= 5.10 and v0 >= 17.50:
                fm = "Mat_Tile_Bathroom"
            elif z_top == Z2_FL and u0 >= 12.20 and u1 <= 17.80 and v1 <= 24.50:
                fm = "Mat_Terrazzo_Lobby"
            g_slab.add_box(u0, u1, v0, v1, z_bot, z_mid, cl_mat)
            g_slab.add_box(u0, u1, v0, v1, z_mid, z_top, fm)

    # Level 2 Signature Coffered White Architectural Ceiling Grid in Formal Sunroom (panhellenic_alphaphi_02 top-left!)
    # Runs along Z = Z2_CL - 0.14 .. Z2_CL strictly inside Sunroom (U=7.10..23.50, V=24.65..30.40)
    zc0, zc1 = Z2_CL - 0.14, Z2_CL
    coffer_us = [7.10, 9.80, 12.50, 15.20, 17.90, 20.60, 23.30]
    coffer_vs = [24.65, 26.55, 28.45, 30.35]
    bw = 0.16
    # Longitudinal beams along U (full span)
    for cv in coffer_vs:
        g_mill.add_box(coffer_us[0], coffer_us[-1], cv - 0.5 * bw, cv + 0.5 * bw, zc0, zc1, "Mat_Millwork_White")
    # Transverse coffer ribs strictly between longitudinal beams (0 SAT overlap!)
    for cu in coffer_us:
        for i in range(len(coffer_vs) - 1):
            vb0 = coffer_vs[i] + 0.5 * bw
            vb1 = coffer_vs[i + 1] - 0.5 * bw
            g_mill.add_box(cu - 0.5 * bw, cu + 0.5 * bw, vb0, vb1, zc0, zc1, "Mat_Millwork_White")


def _add_partition_u(
    g_part: GeomBuilder,
    g_mill: GeomBuilder,
    u0: float, u1: float,
    v_center: float,
    z_fl: float, z_cl: float,
    doors: Sequence[Tuple[float, float]] = (),
    mat_wall: str = "Mat_Plaster_Cream",
    door_h: float = 2.18,
    t_breaks: Sequence[float] = (),
) -> None:
    """Interior partition along U with cased doorways, baseboards breaking at casings/T-junctions, & continuous crown."""
    ht = 0.5 * PART_T
    v0, v1 = v_center - ht, v_center + ht
    opens = [(du0, du1, z_fl, z_fl + door_h) for du0, du1 in doors]
    g_part.add_wall_u(u0, u1, v0, v1, z_fl, z_cl, opens, mat_wall, z_splits=(z_fl + 1.56, z_fl + 1.88, z_fl + 2.24))

    cw = 0.065
    ct = 0.018
    for du0, du1 in doors:
        g_mill.add_box_z_split(du0, du0 + 0.03, v0, v1, z_fl, z_fl + door_h - 0.03, (z_fl + 0.30, z_fl + 1.08, z_fl + 1.86), "Mat_Millwork_White")
        g_mill.add_box(du1 - 0.03, du1, v0, v1, z_fl, z_fl + door_h - 0.03, "Mat_Millwork_White")
        g_mill.add_box(du0, du1, v0, v1, z_fl + door_h - 0.03, z_fl + door_h, "Mat_Millwork_White")
        for sv in (-1.0, 1.0):
            tv0 = v0 - ct if sv < 0 else v1
            tv1 = v0 if sv < 0 else v1 + ct
            g_mill.add_box(du0 - cw, du0, tv0, tv1, z_fl, z_fl + door_h, "Mat_Millwork_White")
            g_mill.add_box(du1, du1 + cw, tv0, tv1, z_fl, z_fl + door_h, "Mat_Millwork_White")
            g_mill.add_box(du0 - cw, du1 + cw, tv0, tv1, z_fl + door_h, z_fl + door_h + cw, "Mat_Millwork_White")

    bb_h, bb_t = 0.13, 0.016
    bu0, bu1 = u0 + 0.025, u1 - 0.025
    cuts = [(d0 - cw, d1 + cw) for d0, d1 in doors] + [(tb - 0.11, tb + 0.11) for tb in t_breaks]
    cuts.sort()
    cur = bu0
    for c0, c1 in cuts:
        if c0 - cur > 0.04:
            g_mill.add_box(cur, min(c0, bu1), v0 - bb_t, v0, z_fl, z_fl + bb_h, "Mat_Millwork_White")
            g_mill.add_box(cur, min(c0, bu1), v1, v1 + bb_t, z_fl, z_fl + bb_h, "Mat_Millwork_White")
        cur = max(cur, c1)
    if bu1 - cur > 0.04:
        g_mill.add_box(cur, bu1, v0 - bb_t, v0, z_fl, z_fl + bb_h, "Mat_Millwork_White")
        g_mill.add_box(cur, bu1, v1, v1 + bb_t, z_fl, z_fl + bb_h, "Mat_Millwork_White")

    # Continuous crown molding running OVER all doorways (only breaks at perpendicular T-junction walls!)
    cr_h, cr_t = 0.09, 0.04
    cu0, cu1 = u0 + 0.055, u1 - 0.055
    cr_cuts = sorted([(tb - 0.13, tb + 0.13) for tb in t_breaks])
    cur = cu0
    for c0, c1 in cr_cuts:
        if c0 - cur > 0.04:
            g_mill.add_box(cur, min(c0, cu1), v0 - cr_t, v0, z_cl - cr_h, z_cl, "Mat_Millwork_White")
            g_mill.add_box(cur, min(c0, cu1), v1, v1 + cr_t, z_cl - cr_h, z_cl, "Mat_Millwork_White")
        cur = max(cur, c1)
    if cu1 - cur > 0.04:
        g_mill.add_box(cur, cu1, v0 - cr_t, v0, z_cl - cr_h, z_cl, "Mat_Millwork_White")
        g_mill.add_box(cur, cu1, v1, v1 + cr_t, z_cl - cr_h, z_cl, "Mat_Millwork_White")


def _add_partition_v(
    g_part: GeomBuilder,
    g_mill: GeomBuilder,
    u_center: float,
    v0: float, v1: float,
    z_fl: float, z_cl: float,
    doors: Sequence[Tuple[float, float]] = (),
    mat_wall: str = "Mat_Plaster_Cream",
    door_h: float = 2.18,
    t_breaks: Sequence[float] = (),
) -> None:
    """Interior partition along V with cased doorways, baseboards breaking at casings/T-junctions, & continuous crown."""
    ht = 0.5 * PART_T
    u0, u1 = u_center - ht, u_center + ht
    opens = [(dv0, dv1, z_fl, z_fl + door_h) for dv0, dv1 in doors]
    g_part.add_wall_v(u0, u1, v0, v1, z_fl, z_cl, opens, mat_wall, z_splits=(z_fl + 1.44, z_fl + 1.56, z_fl + 1.88))

    cw = 0.065
    ct = 0.018
    for dv0, dv1 in doors:
        g_mill.add_box_z_split(u0, u1, dv0, dv0 + 0.03, z_fl, z_fl + door_h - 0.03, (z_fl + 0.30, z_fl + 1.08, z_fl + 1.86), "Mat_Millwork_White")
        g_mill.add_box(u0, u1, dv1 - 0.03, dv1, z_fl, z_fl + door_h - 0.03, "Mat_Millwork_White")
        g_mill.add_box(u0, u1, dv0, dv1, z_fl + door_h - 0.03, z_fl + door_h, "Mat_Millwork_White")
        for su in (-1.0, 1.0):
            tu0 = u0 - ct if su < 0 else u1
            tu1 = u0 if su < 0 else u1 + ct
            g_mill.add_box(tu0, tu1, dv0 - cw, dv0, z_fl, z_fl + door_h, "Mat_Millwork_White")
            g_mill.add_box(tu0, tu1, dv1, dv1 + cw, z_fl, z_fl + door_h, "Mat_Millwork_White")
            g_mill.add_box(tu0, tu1, dv0 - cw, dv1 + cw, z_fl + door_h, z_fl + door_h + cw, "Mat_Millwork_White")

    bb_h, bb_t = 0.13, 0.016
    bv0, bv1 = v0 + 0.025, v1 - 0.025
    cuts = [(d0 - cw, d1 + cw) for d0, d1 in doors] + [(tb - 0.11, tb + 0.11) for tb in t_breaks]
    cuts.sort()
    cur = bv0
    for c0, c1 in cuts:
        if c0 - cur > 0.04:
            g_mill.add_box(u0 - bb_t, u0, cur, min(c0, bv1), z_fl, z_fl + bb_h, "Mat_Millwork_White")
            g_mill.add_box(u1, u1 + bb_t, cur, min(c0, bv1), z_fl, z_fl + bb_h, "Mat_Millwork_White")
        cur = max(cur, c1)
    if bv1 - cur > 0.04:
        g_mill.add_box(u0 - bb_t, u0, cur, bv1, z_fl, z_fl + bb_h, "Mat_Millwork_White")
        g_mill.add_box(u1, u1 + bb_t, cur, bv1, z_fl, z_fl + bb_h, "Mat_Millwork_White")

    cr_h, cr_t = 0.09, 0.04
    cv0, cv1 = v0 + 0.055, v1 - 0.055
    cr_cuts = sorted([(tb - 0.13, tb + 0.13) for tb in t_breaks])
    cur = cv0
    for c0, c1 in cr_cuts:
        if c0 - cur > 0.04:
            g_mill.add_box(u0 - cr_t, u0, cur, min(c0, cv1), z_cl - cr_h, z_cl, "Mat_Millwork_White")
            g_mill.add_box(u1, u1 + cr_t, cur, min(c0, cv1), z_cl - cr_h, z_cl, "Mat_Millwork_White")
        cur = max(cur, c1)
    if cv1 - cur > 0.04:
        g_mill.add_box(u0 - cr_t, u0, cur, cv1, z_cl - cr_h, z_cl, "Mat_Millwork_White")
        g_mill.add_box(u1, u1 + cr_t, cur, cv1, z_cl - cr_h, z_cl, "Mat_Millwork_White")


def _add_ext_perimeter_millwork(
    g_mill: GeomBuilder,
    z_fl: float,
    z_cl: float,
    lvl: int,
    ext_opens: Dict[str, List[Tuple[float, float, float, float]]],
    part_breaks_u: Dict[str, Sequence[float]],
    part_breaks_v: Dict[str, Sequence[float]],
) -> None:
    """Continuous baseboards & crown molding along ALL interior faces of exterior walls (breaking cleanly at partitions & doors)."""
    bb_h, bb_t = 0.13, 0.016
    cr_h, cr_t = 0.09, 0.04

    def emit_u(u0: float, u1: float, v_face: float, inward: float, opens_key: Optional[str], p_breaks: Sequence[float]) -> None:
        # Baseboard breaks at both partition junctions (+0.09 m) AND floor-reaching openings
        bb_cuts = [(pb - 0.09, pb + 0.09) for pb in p_breaks]
        if opens_key:
            for ou0, ou1, oz0, oz1 in ext_opens[opens_key]:
                if oz0 <= z_fl + bb_h + 0.02 and oz1 >= z_fl:
                    bb_cuts.append((ou0 - 0.04, ou1 + 0.04))
        bb_cuts.sort()
        cur = u0
        v0 = v_face if inward > 0 else v_face - bb_t
        v1 = v_face + bb_t if inward > 0 else v_face
        for c0, c1 in bb_cuts:
            if c0 > cur + 0.04:
                g_mill.add_box(cur, min(c0, u1), v0, v1, z_fl, z_fl + bb_h, "Mat_Millwork_White")
            cur = max(cur, c1)
        if u1 > cur + 0.04:
            g_mill.add_box(cur, u1, v0, v1, z_fl, z_fl + bb_h, "Mat_Millwork_White")

        # Crown breaks ONLY at perpendicular partitions (stays continuous above windows & doors!)
        # Note: skip L2 Sunroom NE wall crown where coffer beam sits at V=30.35!
        if not (lvl == 2 and opens_key == "ne"):
            cr_cuts = sorted([(pb - 0.11, pb + 0.11) for pb in p_breaks])
            cur = u0
            cv0 = v_face if inward > 0 else v_face - cr_t
            cv1 = v_face + cr_t if inward > 0 else v_face
            for c0, c1 in cr_cuts:
                if c0 > cur + 0.04:
                    g_mill.add_box(cur, min(c0, u1), cv0, cv1, z_cl - cr_h, z_cl, "Mat_Millwork_White")
                cur = max(cur, c1)
            if u1 > cur + 0.04:
                g_mill.add_box(cur, u1, cv0, cv1, z_cl - cr_h, z_cl, "Mat_Millwork_White")

    def emit_v(u_face: float, inward: float, v0: float, v1: float, opens_key: Optional[str], p_breaks: Sequence[float]) -> None:
        bb_cuts = [(pb - 0.09, pb + 0.09) for pb in p_breaks]
        if opens_key:
            for ov0, ov1, oz0, oz1 in ext_opens[opens_key]:
                if oz0 <= z_fl + bb_h + 0.02 and oz1 >= z_fl:
                    bb_cuts.append((ov0 - 0.04, ov1 + 0.04))
        bb_cuts.sort()
        cur = v0
        u0 = u_face if inward > 0 else u_face - bb_t
        u1 = u_face + bb_t if inward > 0 else u_face
        for c0, c1 in bb_cuts:
            if c0 > cur + 0.04:
                g_mill.add_box(u0, u1, cur, min(c0, v1), z_fl, z_fl + bb_h, "Mat_Millwork_White")
            cur = max(cur, c1)
        if v1 > cur + 0.04:
            g_mill.add_box(u0, u1, cur, v1, z_fl, z_fl + bb_h, "Mat_Millwork_White")

        cr_cuts = sorted([(pb - 0.11, pb + 0.11) for pb in p_breaks])
        cur = v0
        cu0 = u_face if inward > 0 else u_face - cr_t
        cu1 = u_face + cr_t if inward > 0 else u_face
        for c0, c1 in cr_cuts:
            if c0 > cur + 0.04:
                g_mill.add_box(cu0, cu1, cur, min(c0, v1), z_cl - cr_h, z_cl, "Mat_Millwork_White")
            cur = max(cur, c1)
        if v1 > cur + 0.04:
            g_mill.add_box(cu0, cu1, cur, v1, z_cl - cr_h, z_cl, "Mat_Millwork_White")

    # Apply to all major exterior perimeter inner walls (inset cleanly clear of 2 cm CMU drywall furring -> 0 SAT!)
    emit_u(4.68, 23.58, 30.54, -1.0, "ne", part_breaks_u.get("ne", ()))
    emit_u(12.44, 23.70, 18.51, +1.0, "cs", part_breaks_u.get("cs", ()))
    emit_u(24.18, 27.72, 18.91, +1.0, "se_ret", part_breaks_u.get("se_ret", ()))
    emit_u(0.44, 10.38, 0.38, +1.0, None, part_breaks_u.get("sw_end", ()))
    emit_u(0.06, 4.20, 23.53, -1.0, "v45", ())

    emit_v(-0.02, +1.0, 4.58, 23.48, "nw", part_breaks_v.get("nw", ()))
    emit_v(12.02, -1.0, 4.58, 18.00, "cw", part_breaks_v.get("cw", ()))
    emit_v(27.79, -1.0, 18.97, 28.86, "se_end", part_breaks_v.get("se_end", ()))
    emit_v(4.64, +1.0, 24.48, 30.48, None, ())


def _add_cmu_interior_furring(
    g_part: GeomBuilder,
    g_mill: GeomBuilder,
    z_fl: float,
    z_cl: float,
    lvl: int,
    ext_opens: Dict[str, List[Tuple[float, float, float, float]]],
    se_end_breaks: Sequence[float] = (24.55,),
) -> None:
    """Smooth 2 cm cream plaster interior drywall furring over ALL exposed interior CMU walls (R01-F09!)."""
    # 1. SE Tower East interior face (U=27.79..27.81, V=18.91..28.93), breaking at partitions & openings
    se_o = [(v0, v1, max(z_fl, z0), min(z_cl, z1)) for v0, v1, z0, z1 in ext_opens["se_end"] if z1 > z_fl and z0 < z_cl]
    se_cuts = se_o + [(pb - 0.072, pb + 0.072, z_fl, z_cl) for pb in se_end_breaks]
    g_part.add_wall_v(27.79, 27.81, 18.91, 28.93, z_fl, z_cl, se_cuts, "Mat_Plaster_Cream", z_splits=(z_fl + 1.66,))
    # L1 SE Entry Vestibule glass doorway interior casing & smooth terrazzo/bronze floor threshold (zero raw CMU strip!)
    if lvl == 1:
        g_mill.add_box(27.81, 27.99, 21.40, 25.20, 0.00, z_fl, "Mat_Terrazzo_Lobby")
        g_mill.add_box(27.812, 27.91, 21.40, 21.43, z_fl, z_cl - 0.25, "Mat_Millwork_White")
        g_mill.add_box(27.812, 27.91, 25.17, 25.20, z_fl, z_cl - 0.25, "Mat_Millwork_White")
        g_mill.add_box(27.812, 27.91, 21.40, 25.20, z_cl - 0.25, z_cl - 0.22, "Mat_Millwork_White")
    # 2. SE Tower North & South returns
    g_part.add_box(24.08, 27.79, 28.93, 28.95, z_fl, z_cl, "Mat_Plaster_Cream")
    sr_o = [(u0, u1, max(z_fl, z0), min(z_cl, z1)) for u0, u1, z0, z1 in ext_opens["se_ret"] if z1 > z_fl and z0 < z_cl]
    g_part.add_wall_u(24.13, 27.79, 18.89, 18.91, z_fl, z_cl, sr_o, "Mat_Plaster_Cream")
    # 3. NE/SE Dining/Sunroom corner step return (-U face, -V face & v08->v09 end cap -> ZERO raw CMU anywhere!)
    g_part.add_box_z_split(23.63, 23.65, 29.31, 30.52, z_fl, z_cl, (z_fl + 1.68,), "Mat_Plaster_Cream")
    g_part.add_box(23.63, 23.93, 29.29, 29.31, z_fl, z_cl, "Mat_Plaster_Cream")
    g_part.add_box(23.93, 24.01, 28.95, 29.31, z_fl, z_cl, "Mat_Plaster_Cream")
    # 4. NW Tea Pantry / Kitchen west return (U=4.62..4.64, V=24.48..30.52)
    g_part.add_box_z_split(4.62, 4.64, 24.48, 30.52, z_fl, z_cl, (z_fl + 1.56,), "Mat_Plaster_Cream")
    # 5. NW North return (V=23.53..23.55, U=0.00..4.26) behind bathroom mirrors/stalls
    v45_o = [(u0, u1, max(z_fl, z0), min(z_cl, z1)) for u0, u1, z0, z1 in ext_opens["v45"] if z1 > z_fl and z0 < z_cl]
    g_part.add_wall_u(0.00, 4.26, 23.53, 23.55, z_fl, z_cl, v45_o, "Mat_Plaster_Cream")
    # 6. SW Tower interior returns (breaking at U=6.05 divider)
    g_part.add_box(0.36, 0.38, 0.38, 4.16, z_fl, z_cl, "Mat_Plaster_Cream")
    g_part.add_box(0.38, 5.97, 0.36, 0.38, z_fl, z_cl, "Mat_Plaster_Cream")
    g_part.add_box(6.13, 10.45, 0.36, 0.38, z_fl, z_cl, "Mat_Plaster_Cream")
    g_part.add_box(10.45, 10.47, 0.38, 4.16, z_fl, z_cl, "Mat_Plaster_Cream")


def _add_paneled_door_u(
    g_mill: GeomBuilder,
    du0: float, du1: float,
    v_center: float,
    z_fl: float,
    door_h: float = 2.18,
    swing_sign: float = +1.0,
    open_deg: float = 16.0,
) -> None:
    """Detailed 6-panel swinging oak door (hinged at du0+0.03) with brass hinge barrels & lever handles."""
    u_hinge = du0 + 0.034
    leaf_w = (du1 - du0) - 0.068
    leaf_h = door_h - 0.038
    leaf_t = 0.042
    if leaf_w < 0.45:
        return
    ang = math.radians(swing_sign * open_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    def dpt(lu: float, lv: float, z: float) -> Vector:
        # Local door frame: lu in [0..leaf_w], lv in [-leaf_t/2 .. +leaf_t/2]
        u = u_hinge + lu * ca - lv * sa
        v = v_center + lu * sa + lv * ca
        return uvz_to_world(u, v, z)

    def add_local_box(lu0: float, lu1: float, lv0: float, lv1: float, z0: float, z1: float, mat: str) -> None:
        if lu0 > lu1:
            lu0, lu1 = lu1, lu0
        if lv0 > lv1:
            lv0, lv1 = lv1, lv0
        if z0 > z1:
            z0, z1 = z1, z0
        coords = [
            dpt(lu0, lv0, z0), dpt(lu1, lv0, z0), dpt(lu1, lv1, z0), dpt(lu0, lv1, z0),
            dpt(lu0, lv0, z1), dpt(lu1, lv0, z1), dpt(lu1, lv1, z1), dpt(lu0, lv1, z1),
        ]
        vs = [g_mill.bm.verts.new(c) for c in coords]
        mi = g_mill._m(mat)
        for q in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)]:
            f = g_mill.bm.faces.new((vs[q[0]], vs[q[1]], vs[q[2]], vs[q[3]]))
            f.material_index = mi
            f.normal_update()
            g_mill._assign_box_uv(f, 0.8)

    # Outer stiles + 4 rails + center mullion + 6 recessed inner panels (zero overlap, crisp 6-panel relief!)
    ht = 0.5 * leaf_t
    st_w = 0.11
    # Left & right vertical stiles
    add_local_box(0.0, st_w, -ht, ht, z_fl + 0.008, z_fl + leaf_h, "Mat_Oak_Door")
    add_local_box(leaf_w - st_w, leaf_w, -ht, ht, z_fl + 0.008, z_fl + leaf_h, "Mat_Oak_Door")
    # Horizontal rails (bottom kick, lower-mid, lock rail, top rail)
    iw0, iw1 = st_w, leaf_w - st_w
    mid_u = 0.5 * (iw0 + iw1)
    rails = [(0.008, 0.22), (0.86, 1.04), (1.64, 1.76), (leaf_h - 0.12, leaf_h)]
    for rz0, rz1 in rails:
        add_local_box(iw0, iw1, -ht, ht, z_fl + rz0, z_fl + rz1, "Mat_Oak_Door")
    # 3 vertical panel bays (split by center stile into 6 recessed panels!)
    bays = [(0.22, 0.86), (1.04, 1.64), (1.76, leaf_h - 0.12)]
    for bz0, bz1 in bays:
        add_local_box(mid_u - 0.035, mid_u + 0.035, -ht, ht, z_fl + bz0, z_fl + bz1, "Mat_Oak_Door")
        add_local_box(iw0, mid_u - 0.035, -ht * 0.48, ht * 0.48, z_fl + bz0, z_fl + bz1, "Mat_Oak_Honey")
        add_local_box(mid_u + 0.035, iw1, -ht * 0.48, ht * 0.48, z_fl + bz0, z_fl + bz1, "Mat_Oak_Honey")
    # 3 brass hinge barrels anchoring door leaf cleanly to jamb (0 floating!)
    for hz in (0.30, 1.08, 1.86):
        g_mill.add_cyl(du0 + 0.032, v_center, z_fl + hz - 0.045, z_fl + hz + 0.045, 0.011, 0.011, 8, "Mat_Brass_Warm")
    # Brushed-brass lever handles & escutcheon rosettes on BOTH faces
    hu = leaf_w - 0.065
    hz = z_fl + 0.96
    for side in (-1.0, 1.0):
        add_local_box(hu - 0.028, hu + 0.028, side * ht, side * (ht + 0.010), hz - 0.045, hz + 0.045, "Mat_Brass_Warm")
        add_local_box(hu - 0.010, hu + 0.010, side * (ht + 0.010), side * (ht + 0.056), hz - 0.010, hz + 0.010, "Mat_Brass_Warm")
        add_local_box(hu - 0.115, hu + 0.010, side * (ht + 0.044), side * (ht + 0.062), hz - 0.011, hz + 0.011, "Mat_Brass_Warm")


def _add_paneled_door_v(
    g_mill: GeomBuilder,
    u_center: float,
    dv0: float, dv1: float,
    z_fl: float,
    door_h: float = 2.18,
    swing_sign: float = +1.0,
    open_deg: float = 16.0,
) -> None:
    """Detailed 6-panel swinging oak door along V-wall (hinged at dv0+0.03) with brass hinges & levers."""
    v_hinge = dv0 + 0.034
    leaf_w = (dv1 - dv0) - 0.068
    leaf_h = door_h - 0.038
    leaf_t = 0.042
    if leaf_w < 0.45:
        return
    ang = math.radians(swing_sign * open_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    def dpt(lv_along: float, lu_off: float, z: float) -> Vector:
        u = u_center + lu_off * ca + lv_along * sa
        v = v_hinge + lv_along * ca - lu_off * sa
        return uvz_to_world(u, v, z)

    def add_local_box(lw0: float, lw1: float, lt0: float, lt1: float, z0: float, z1: float, mat: str) -> None:
        if lw0 > lw1:
            lw0, lw1 = lw1, lw0
        if lt0 > lt1:
            lt0, lt1 = lt1, lt0
        if z0 > z1:
            z0, z1 = z1, z0
        coords = [
            dpt(lw0, lt0, z0), dpt(lw0, lt1, z0), dpt(lw1, lt1, z0), dpt(lw1, lt0, z0),
            dpt(lw0, lt0, z1), dpt(lw0, lt1, z1), dpt(lw1, lt1, z1), dpt(lw1, lt0, z1),
        ]
        vs = [g_mill.bm.verts.new(c) for c in coords]
        mi = g_mill._m(mat)
        for q in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)]:
            f = g_mill.bm.faces.new((vs[q[0]], vs[q[1]], vs[q[2]], vs[q[3]]))
            f.material_index = mi
            f.normal_update()
            g_mill._assign_box_uv(f, 0.8)

    ht = 0.5 * leaf_t
    st_w = 0.11
    add_local_box(0.0, st_w, -ht, ht, z_fl + 0.008, z_fl + leaf_h, "Mat_Oak_Door")
    add_local_box(leaf_w - st_w, leaf_w, -ht, ht, z_fl + 0.008, z_fl + leaf_h, "Mat_Oak_Door")
    iw0, iw1 = st_w, leaf_w - st_w
    mid_w = 0.5 * (iw0 + iw1)
    rails = [(0.008, 0.22), (0.86, 1.04), (1.64, 1.76), (leaf_h - 0.12, leaf_h)]
    for rz0, rz1 in rails:
        add_local_box(iw0, iw1, -ht, ht, z_fl + rz0, z_fl + rz1, "Mat_Oak_Door")
    bays = [(0.22, 0.86), (1.04, 1.64), (1.76, leaf_h - 0.12)]
    for bz0, bz1 in bays:
        add_local_box(mid_w - 0.035, mid_w + 0.035, -ht, ht, z_fl + bz0, z_fl + bz1, "Mat_Oak_Door")
        add_local_box(iw0, mid_w - 0.035, -ht * 0.48, ht * 0.48, z_fl + bz0, z_fl + bz1, "Mat_Oak_Honey")
        add_local_box(mid_w + 0.035, iw1, -ht * 0.48, ht * 0.48, z_fl + bz0, z_fl + bz1, "Mat_Oak_Honey")
    for hz in (0.30, 1.08, 1.86):
        g_mill.add_cyl(u_center, dv0 + 0.032, z_fl + hz - 0.045, z_fl + hz + 0.045, 0.011, 0.011, 8, "Mat_Brass_Warm")
    hw = leaf_w - 0.065
    hz = z_fl + 0.96
    for side in (-1.0, 1.0):
        add_local_box(hw - 0.028, hw + 0.028, side * ht, side * (ht + 0.010), hz - 0.045, hz + 0.045, "Mat_Brass_Warm")
        add_local_box(hw - 0.010, hw + 0.010, side * (ht + 0.010), side * (ht + 0.056), hz - 0.010, hz + 0.010, "Mat_Brass_Warm")
        add_local_box(hw - 0.115, hw + 0.010, side * (ht + 0.044), side * (ht + 0.062), hz - 0.011, hz + 0.011, "Mat_Brass_Warm")


def build_partitions(
    g_part: GeomBuilder,
    g_mill: GeomBuilder,
    ext_opens: Dict[str, List[Tuple[float, float, float, float]]],
) -> None:
    """Build complete, unobstructed 4-level partition plans with continuous millwork & zero dark voids."""

    # ------------------------------------------------------------------
    # LEVEL 1: Walkout Dining Hall, Commercial Kitchen, Exposed-Brick Chapter Lounge,
    #          Laundry, Ground Restroom, Main SE Entry Vestibule & Lobby
    # ------------------------------------------------------------------
    zfl, zcl = Z1_FL, Z1_CL
    # SW Tower divider (U=6.05, V=0.36..4.10) separating SW Fire Stair (U<6.05) from SW Storage/Nook
    _add_partition_v(g_part, g_mill, 6.05, 0.36, 4.10, zfl, zcl)
    # South wall of Chapter Lounge / SW Tower separator (V=4.26, U=0.36..10.47) — signature WEATHERED RED BRICK accent wall!
    # Doors at U=5.00..5.95 (SW Stair) and U=8.95..9.95 (SW Nook) leaving wide solid hero brick bays for media wall & composites!
    _add_partition_u(g_part, g_mill, 0.36, 10.47, 4.26, zfl, zcl, doors=[(5.00, 5.95), (8.95, 9.95)], mat_wall="Mat_Brick_Weathered", t_breaks=(6.05,))
    # Chapter Lounge north wall (V=12.80, U=0.00..12.02) with wide double portal (U=5.24..6.86) cleanly clear of corridor walls
    _add_partition_u(g_part, g_mill, 0.00, 12.02, 12.80, zfl, zcl, doors=[(5.24, 6.86)], t_breaks=(5.10, 7.00))
    # SW Spine Corridor walls (V=12.88..17.80): U=5.10 (Laundry) & U=7.00 (Restroom/Workroom)
    _add_partition_v(g_part, g_mill, 5.10, 12.88, 17.80, zfl, zcl, doors=[(14.80, 15.90)])
    _add_partition_v(g_part, g_mill, 7.00, 12.88, 17.80, zfl, zcl, doors=[(14.80, 15.90)])
    # Kitchen south wall (V=17.88, U=0.00..5.02) & Restroom north wall (V=17.88, U=7.08..12.02)
    _add_partition_u(g_part, g_mill, 0.00, 5.02, 17.88, zfl, zcl)
    _add_partition_u(g_part, g_mill, 7.08, 12.02, 17.88, zfl, zcl, doors=[(8.80, 9.90)])
    # Commercial Kitchen east wall (U=6.80, V=24.48..30.54) separating Serving Pantry from Dining Hall (wide swing pass door!)
    _add_partition_v(g_part, g_mill, 6.80, 24.48, 30.54, zfl, zcl, doors=[(26.40, 28.00)])
    # Dining Hall south wall (V=24.40, U=4.62..23.65) with TWO grand arched-style wide openings into L1 Lobby/Corridor!
    _add_partition_u(g_part, g_mill, 4.62, 23.65, 24.40, zfl, zcl, doors=[(8.20, 10.20), (18.20, 20.40)], t_breaks=(6.80,))
    # SE Tower Stair Enclosure (V=24.55, U=24.08..27.81) — door cleanly at west end (U=24.25..25.30) clear of welcome console!
    _add_partition_u(g_part, g_mill, 24.08, 27.81, 24.55, zfl, zcl, doors=[(24.25, 25.30)])
    _add_partition_v(g_part, g_mill, 24.00, 24.62, 28.95, zfl, zcl)
    # SE Ground Entry Vestibule inner portal wall (U=24.00, V=18.89..24.48) with wide welcoming lobby opening!
    _add_partition_v(g_part, g_mill, 24.00, 18.89, 24.48, zfl, zcl, doors=[(20.60, 22.80)])
    _add_ext_perimeter_millwork(
        g_mill, zfl, zcl, 1, ext_opens,
        part_breaks_u={"ne": (6.80,), "cs": (), "se_ret": (), "sw_end": (6.05,)},
        part_breaks_v={"nw": (12.80, 17.88), "cw": (12.80, 17.88), "se_end": (24.55,)},
    )
    _add_cmu_interior_furring(g_part, g_mill, zfl, zcl, 1, ext_opens, se_end_breaks=(24.55,))
    # Paneled oak doors on L1 stairwell & service doorways
    _add_paneled_door_u(g_mill, 5.00, 5.95, 4.26, zfl, swing_sign=-1.0, open_deg=12.0)
    _add_paneled_door_u(g_mill, 24.25, 25.30, 24.55, zfl, swing_sign=+1.0, open_deg=14.0)
    _add_paneled_door_v(g_mill, 5.10, 14.80, 15.90, zfl, swing_sign=-1.0, open_deg=18.0)
    _add_paneled_door_v(g_mill, 7.00, 14.80, 15.90, zfl, swing_sign=+1.0, open_deg=18.0)

    # ------------------------------------------------------------------
    # LEVEL 2: Formal Sunroom/Parlor (Coffered), Grand Foyer & Floating Stair,
    #          Executive Library, Boardroom, House Director Suite, Powder Room, SE Study
    # ------------------------------------------------------------------
    zfl, zcl = Z2_FL, Z2_CL
    _add_partition_v(g_part, g_mill, 6.05, 0.36, 4.10, zfl, zcl)
    _add_partition_u(g_part, g_mill, 0.36, 10.47, 4.26, zfl, zcl, doors=[(5.00, 5.95), (6.15, 7.15)], t_breaks=(6.05, 7.50))
    # House Director's Suite (V=4.26..14.00): Bedroom (U<7.5, V<9.2), En-Suite Bath (U>7.5, V<9.2), Sitting Room (V=9.2..14.0)
    _add_partition_u(g_part, g_mill, 0.00, 12.02, 9.20, zfl, zcl, doors=[(3.20, 4.25), (8.80, 9.80)], t_breaks=(7.50,))
    _add_partition_v(g_part, g_mill, 7.50, 4.34, 9.12, zfl, zcl, doors=[(6.00, 7.00)])
    _add_partition_u(g_part, g_mill, 0.00, 12.02, 14.00, zfl, zcl, doors=[(5.45, 6.55)], t_breaks=(5.10, 7.00))
    # SW Spine Corridor (V=14.08..23.55): Boardroom west (U<5.10), Powder/Coat east (U>7.00, V<18.15)
    _add_partition_v(g_part, g_mill, 5.10, 14.08, 23.55, zfl, zcl, doors=[(15.80, 16.95), (20.20, 21.35)])
    _add_partition_v(g_part, g_mill, 7.00, 14.08, 18.10, zfl, zcl, doors=[(15.40, 16.45)])
    # Sunroom west wall (U=6.80, V=24.48..30.54) separating NW Coat/Tea Pantry from Formal Sunroom
    _add_partition_v(g_part, g_mill, 6.80, 24.48, 30.54, zfl, zcl, doors=[(26.40, 27.60)])
    # Sunroom south wall (V=24.40, U=4.62..23.65) with TWO grand wide cased portals!
    _add_partition_u(g_part, g_mill, 4.62, 23.65, 24.40, zfl, zcl, doors=[(8.20, 10.60), (18.20, 20.60)], mat_wall="Mat_Plaster_WarmTaupe", t_breaks=(6.80, 17.50))
    # Library west divider (U=17.50, V=18.51..24.32) — door shifted cleanly north of bookcases (21.55..22.95)!
    _add_partition_v(g_part, g_mill, 17.50, 18.51, 24.32, zfl, zcl, doors=[(21.55, 22.95)])
    # SE Tower: SE Stair (V>24.55) + SE 2F Study Alcove (V<24.55, lit by the 3 vertical slit windows!)
    _add_partition_u(g_part, g_mill, 24.08, 27.81, 24.55, zfl, zcl, doors=[(24.25, 25.30)])
    _add_partition_v(g_part, g_mill, 24.00, 24.62, 28.95, zfl, zcl)
    _add_partition_v(g_part, g_mill, 24.00, 18.89, 24.48, zfl, zcl, doors=[(21.55, 22.95)])
    _add_ext_perimeter_millwork(
        g_mill, zfl, zcl, 2, ext_opens,
        part_breaks_u={"ne": (6.80,), "cs": (17.50,), "se_ret": (), "sw_end": (6.05,)},
        part_breaks_v={"nw": (9.20, 14.00), "cw": (9.20, 14.00), "se_end": (24.55,)},
    )
    _add_cmu_interior_furring(g_part, g_mill, zfl, zcl, 2, ext_opens, se_end_breaks=(24.55,))
    # Paneled oak doors on L2 suite, boardroom, powder room, pantry & stairwells
    _add_paneled_door_u(g_mill, 5.00, 5.95, 4.26, zfl, swing_sign=-1.0, open_deg=12.0)
    _add_paneled_door_u(g_mill, 5.45, 6.55, 14.00, zfl, swing_sign=-1.0, open_deg=18.0)
    _add_paneled_door_v(g_mill, 5.10, 15.80, 16.95, zfl, swing_sign=-1.0, open_deg=18.0)
    _add_paneled_door_v(g_mill, 7.00, 15.40, 16.45, zfl, swing_sign=+1.0, open_deg=18.0)
    _add_paneled_door_u(g_mill, 24.25, 25.30, 24.55, zfl, swing_sign=+1.0, open_deg=12.0)
    _add_paneled_door_v(g_mill, 6.80, 26.40, 27.60, zfl, swing_sign=-1.0, open_deg=22.0)

    # ------------------------------------------------------------------
    # LEVELS 3 & 4: Double-Loaded L-Corridor with DIRECT corridor access to ALL 3 stairwells!
    # ------------------------------------------------------------------
    for lvl, zfl, zcl in [(3, Z3_FL, Z3_CL), (4, Z4_FL, Z4_CL)]:
        # SW Tower divider (U=6.05) — BOTH SW Fire Stair (5.24..5.94) & SW Study Nook (6.16..6.86) open DIRECTLY into SW corridor!
        _add_partition_v(g_part, g_mill, 6.05, 0.36, 4.10, zfl, zcl)
        _add_partition_u(g_part, g_mill, 0.36, 10.47, 4.26, zfl, zcl, doors=[(5.24, 5.94), (6.16, 6.86)], t_breaks=(5.10, 6.05, 7.00))

        # SW Wing Double-Loaded Spine Corridor: U = 5.10..7.00, V = 4.26..22.80
        _add_partition_v(g_part, g_mill, 5.10, 4.34, 23.55, zfl, zcl, doors=[(7.20, 8.20), (13.80, 14.80), (19.60, 20.80)], t_breaks=(11.00, 17.50))
        _add_partition_u(g_part, g_mill, 0.00, 5.02, 11.00, zfl, zcl)
        _add_partition_u(g_part, g_mill, 0.00, 5.02, 17.50, zfl, zcl)

        # East bedrooms (SW courtyard): Bed CW-1 (V=4.26..10.50), Bed CW-2 (V=10.50..18.08) — FULL north partition encloses Bed CW-2 (R01-F02!)
        _add_partition_v(g_part, g_mill, 7.00, 4.34, 18.15, zfl, zcl, doors=[(6.80, 7.80), (13.40, 14.40)], t_breaks=(10.50, 18.08))
        _add_partition_u(g_part, g_mill, 7.08, 12.02, 10.50, zfl, zcl)
        _add_partition_u(g_part, g_mill, 7.08, 12.02, 18.08, zfl, zcl)

        # NE/SE Wing Double-Loaded Spine Corridor: V = 22.80..24.40, U = 5.10..27.81 (extends cleanly to SE Stair!)
        _add_partition_u(g_part, g_mill, 4.62, 23.65, 24.40, zfl, zcl, doors=[(7.60, 8.60), (14.40, 15.40), (20.40, 21.40)], t_breaks=(11.20, 18.60))
        _add_partition_v(g_part, g_mill, 11.20, 24.48, 30.54, zfl, zcl)
        _add_partition_v(g_part, g_mill, 18.60, 24.48, 30.54, zfl, zcl)

        # South wall of corridor (V=22.80, U=16.50..23.92): 2 SE courtyard bedrooms aligned to 4-2 bays!
        _add_partition_u(g_part, g_mill, 16.50, 23.92, 22.80, zfl, zcl, doors=[(17.80, 18.80), (21.50, 22.50)], t_breaks=(16.50, 20.20))
        _add_partition_v(g_part, g_mill, 16.50, 18.51, 22.72, zfl, zcl)
        _add_partition_v(g_part, g_mill, 20.20, 18.51, 22.72, zfl, zcl)

        # SE Tower: Corridor Vestibule (V=22.80..24.55) connects DIRECTLY to BOTH SE Fire Stair (24.30..25.35) & SE Suite (25.55..26.55)!
        _add_partition_u(g_part, g_mill, 24.08, 27.81, 24.55, zfl, zcl, doors=[(24.30, 25.35)])
        _add_partition_u(g_part, g_mill, 24.08, 27.81, 22.80, zfl, zcl, doors=[(25.55, 26.55)])
        _add_partition_v(g_part, g_mill, 24.00, 24.62, 28.95, zfl, zcl)
        _add_partition_v(g_part, g_mill, 24.00, 18.89, 22.72, zfl, zcl)

        _add_ext_perimeter_millwork(
            g_mill, zfl, zcl, lvl, ext_opens,
            part_breaks_u={"ne": (11.20, 18.60), "cs": (16.50, 20.20), "se_ret": (), "sw_end": (6.05,)},
            part_breaks_v={"nw": (11.00, 17.50), "cw": (10.50, 18.08), "se_end": (22.80, 24.55)},
        )
        _add_cmu_interior_furring(g_part, g_mill, zfl, zcl, lvl, ext_opens, se_end_breaks=(22.80, 24.55))

        # 6-Panel Swinging Oak Doors with brass lever hardware in EVERY L3/L4 bedroom, bath & stairwell doorway (R01-F09!)
        # NE 3 bedrooms (swing +V into room, cleanly clear of wardrobes/beds!)
        for du0, du1 in [(7.60, 8.60), (14.40, 15.40), (20.40, 21.40)]:
            _add_paneled_door_u(g_mill, du0, du1, 24.40, zfl, swing_sign=+1.0, open_deg=20.0)
        # SE 2 courtyard bedrooms (swing -V into room, clear of beds/desks!)
        for du0, du1 in [(17.80, 18.80), (21.50, 22.50)]:
            _add_paneled_door_u(g_mill, du0, du1, 22.80, zfl, swing_sign=-1.0, open_deg=18.0)
        # SE corner suite + SE fire stair doors
        _add_paneled_door_u(g_mill, 25.55, 26.55, 22.80, zfl, swing_sign=-1.0, open_deg=16.0)
        _add_paneled_door_u(g_mill, 24.30, 25.35, 24.55, zfl, swing_sign=+1.0, open_deg=12.0)
        # SW 2 courtyard bedrooms (swing +U into room, clear of wardrobes/beds!)
        for dv0, dv1 in [(6.80, 7.80), (13.40, 14.40)]:
            _add_paneled_door_v(g_mill, 7.00, dv0, dv1, zfl, swing_sign=+1.0, open_deg=20.0)
        # NW 2 bedrooms + Communal Bathroom (swing -U into room, clear of fixtures!)
        for dv0, dv1 in [(7.20, 8.20), (13.80, 14.80), (19.60, 20.80)]:
            _add_paneled_door_v(g_mill, 5.10, dv0, dv1, zfl, swing_sign=-1.0, open_deg=18.0)
        # SW Fire Stair & SW Study Nook doors
        _add_paneled_door_u(g_mill, 5.24, 5.94, 4.26, zfl, swing_sign=-1.0, open_deg=12.0)
        _add_paneled_door_u(g_mill, 6.16, 6.86, 4.26, zfl, swing_sign=-1.0, open_deg=18.0)


def build_staircases(g_stair: GeomBuilder, g_light: GeomBuilder) -> None:
    """Build all 3 complete architectural staircases connecting L1 -> L2 -> L3 -> L4 cleanly with 0 slab clipping."""

    # 1. SIGNATURE CENTRAL GRAND FLOATING HONEY-OAK STAIRCASE (U=12.55..16.25, V=18.75..22.55)
    # R01-F03: Structurally supported steel frame + solid-pier columns + full perimeter mid-landing guardrail +
    # clean newel-post terminated mitered handrails (ZERO crossing/spearing!) + tread saddle risers!
    # Continuous matte-black structural steel columns running Z1_FL..Z4_CL in the pier chase (V=18.60..18.70)
    # strictly clear of oak mid-landings (V>=18.78), guardrails, AND glazing on ALL 4 floors!
    col_us = (12.64, 15.62)
    for cu in col_us:
        g_stair.add_box(cu - 0.045, cu + 0.045, 18.60, 18.70, Z1_FL, Z4_CL, "Mat_Wrought_Iron")

    for f_idx, (z_bot, z_top) in enumerate([(Z1_FL, Z2_FL), (Z2_FL, Z3_FL), (Z3_FL, Z4_FL)]):
        z_mid = 0.5 * (z_bot + z_top)
        # Structural matte-black steel perimeter support frame under oak mid-landing + wall/column tie brackets!
        g_stair.add_box(12.60, 16.20, 18.78, 18.88, z_mid - 0.20, z_mid - 0.12, "Mat_Wrought_Iron")
        g_stair.add_box(12.60, 16.20, 19.80, 19.90, z_mid - 0.20, z_mid - 0.12, "Mat_Wrought_Iron")
        g_stair.add_box(12.60, 12.70, 18.88, 19.80, z_mid - 0.20, z_mid - 0.12, "Mat_Wrought_Iron")
        g_stair.add_box(16.10, 16.20, 18.88, 19.80, z_mid - 0.20, z_mid - 0.12, "Mat_Wrought_Iron")
        for cu in col_us:
            g_stair.add_box(cu - 0.045, cu + 0.045, 18.51, 18.60, z_mid - 0.20, z_mid - 0.12, "Mat_Wrought_Iron")
            g_stair.add_box(cu - 0.045, cu + 0.045, 18.70, 18.78, z_mid - 0.20, z_mid - 0.12, "Mat_Wrought_Iron")
        # Thick honey-oak mid-landing deck sitting squarely atop steel frame
        g_stair.add_box(12.60, 16.20, 18.78, 19.90, z_mid - 0.12, z_mid, "Mat_Oak_Honey")

        # Complete Mid-Landing Perimeter Guardrail (south V=18.82, west U=12.64, east U=16.16) + corner newel posts!
        for nu, nv in [(12.64, 18.82), (16.16, 18.82), (12.64, 19.86), (16.16, 19.86)]:
            g_stair.add_box(nu - 0.03, nu + 0.03, nv - 0.03, nv + 0.03, z_mid, z_mid + 0.99, "Mat_Wrought_Iron")
        # South landing oak top rail + vertical balusters
        g_stair.add_box(12.67, 16.13, 18.79, 18.85, z_mid + 0.92, z_mid + 0.97, "Mat_Oak_Honey")
        for k in range(21):
            bu = 12.80 + k * 0.165
            if bu < 16.08:
                g_stair.add_box(bu - 0.011, bu + 0.011, 18.81, 18.83, z_mid, z_mid + 0.92, "Mat_Wrought_Iron")
        # West & east landing oak top rails + vertical balusters
        for eu in (12.64, 16.16):
            g_stair.add_box(eu - 0.03, eu + 0.03, 18.85, 19.83, z_mid + 0.92, z_mid + 0.97, "Mat_Oak_Honey")
            for k in range(6):
                bv = 18.98 + k * 0.165
                if bv < 19.80:
                    g_stair.add_box(eu - 0.011, eu + 0.011, bv - 0.011, bv + 0.011, z_mid, z_mid + 0.92, "Mat_Wrought_Iron")

        # Inner turnaround newel posts at V=19.87 (lower inner U=14.10, upper inner U=14.70) + horizontal oak turnaround bridge!
        g_stair.add_box(14.07, 14.13, 19.84, 19.90, z_mid, z_mid + 0.99, "Mat_Wrought_Iron")
        g_stair.add_box(14.67, 14.73, 19.84, 19.90, z_mid, z_mid + 0.99, "Mat_Wrought_Iron")
        g_stair.add_box(14.13, 14.67, 19.84, 19.90, z_mid + 0.92, z_mid + 0.97, "Mat_Oak_Honey")
        for bu in (14.28, 14.40, 14.52):
            g_stair.add_box(bu - 0.011, bu + 0.011, 19.86, 19.88, z_mid, z_mid + 0.92, "Mat_Wrought_Iron")

        # Lower flight rising along -V (V=22.45 -> 19.90) on west half (U=12.65..14.15)
        n1 = 9
        dv1 = (22.45 - 19.90) / n1
        dz1 = (z_mid - z_bot) / n1
        # Bottom inner newel post + sloped honey-oak handrail terminating flush between newel posts (ZERO overshoot!)
        g_stair.add_box(14.07, 14.13, 22.42, 22.48, z_bot, z_bot + 1.00, "Mat_Wrought_Iron")
        g_stair.add_sloped_beam_v(14.07, 14.13, 22.42, z_bot + 0.93, 19.90, z_mid + 0.92, 0.05, "Mat_Oak_Honey")
        # Twin continuous matte-black steel stringers touching floor & mid-landing steel frame cleanly!
        for su in (12.90, 13.90):
            g_stair.add_sloped_beam_v(su - 0.035, su + 0.035, 22.45, z_bot, 19.90, z_mid - 0.20, 0.08, "Mat_Wrought_Iron")
        for k in range(n1):
            tv1 = 22.45 - k * dv1
            tv0 = tv1 - dv1 + 0.02
            tz1 = z_bot + (k + 1) * dz1
            g_stair.add_box(12.65, 14.15, tv0, tv1, tz1 - 0.065, tz1, "Mat_Oak_Honey")
            bv = 0.5 * (tv0 + tv1)
            frac = (22.45 - bv) / (22.45 - 19.90)
            # Matte-black steel saddle risers connecting EVERY oak tread solidly to twin steel stringers (0 floating!)
            z_str_top = (z_bot + 0.08) + frac * ((z_mid - 0.12) - (z_bot + 0.08))
            if tz1 - 0.065 > z_str_top + 0.002:
                for su in (12.90, 13.90):
                    g_stair.add_box(su - 0.03, su + 0.03, bv - 0.04, bv + 0.04, z_str_top, tz1 - 0.065, "Mat_Wrought_Iron")
            z_rail = z_bot + 0.93 + ((22.42 - bv) / (22.42 - 19.90)) * ((z_mid + 0.92) - (z_bot + 0.93)) - 0.012
            if bv < 22.38 and bv > 19.94:
                g_stair.add_box(14.085, 14.115, bv - 0.011, bv + 0.011, tz1, z_rail, "Mat_Wrought_Iron")

        # Upper flight rising along +V (V=19.90 -> 22.45) on east half (U=14.65..16.15)
        n2 = 9
        dv2 = (22.45 - 19.90) / n2
        dz2 = (z_top - z_mid) / n2
        # Top inner newel post + sloped honey-oak handrail terminating flush between newel posts (ZERO crossing/spearing!)
        g_stair.add_box(14.67, 14.73, 22.42, 22.48, z_top, z_top + 1.00, "Mat_Wrought_Iron")
        g_stair.add_sloped_beam_v(14.67, 14.73, 19.90, z_mid + 0.92, 22.42, z_top + 0.93, 0.05, "Mat_Oak_Honey")
        for su in (14.90, 15.90):
            g_stair.add_sloped_beam_v(su - 0.035, su + 0.035, 19.90, z_mid - 0.12, 22.45, z_top - 0.24, 0.08, "Mat_Wrought_Iron")
        for k in range(n2):
            tv0 = 19.90 + k * dv2
            tv1 = tv0 + dv2 - 0.02
            tz1 = z_mid + (k + 1) * dz2
            g_stair.add_box(14.65, 16.15, tv0, tv1, tz1 - 0.065, tz1, "Mat_Oak_Honey")
            bv = 0.5 * (tv0 + tv1)
            frac = (bv - 19.90) / (22.45 - 19.90)
            z_str_top = (z_mid - 0.04) + frac * ((z_top - 0.16) - (z_mid - 0.04))
            if tz1 - 0.065 > z_str_top + 0.002:
                for su in (14.90, 15.90):
                    g_stair.add_box(su - 0.03, su + 0.03, bv - 0.04, bv + 0.04, z_str_top, tz1 - 0.065, "Mat_Wrought_Iron")
            z_rail = z_mid + 0.92 + ((bv - 19.90) / (22.42 - 19.90)) * ((z_top + 0.93) - (z_mid + 0.92)) - 0.012
            if bv > 19.94 and bv < 22.38:
                g_stair.add_box(14.685, 14.715, bv - 0.011, bv + 0.011, tz1, z_rail, "Mat_Wrought_Iron")

        # Upper floor safety guardrails along BOTH west (U=12.49) & east (U=16.28) rims of stairwell cutout on L2, L3, L4!
        for gu in (12.49, 16.28):
            g_stair.add_box(gu - 0.03, gu + 0.03, 18.68, 18.74, z_top, z_top + 0.99, "Mat_Wrought_Iron")
            g_stair.add_box(gu - 0.03, gu + 0.03, 22.54, 22.60, z_top, z_top + 0.99, "Mat_Wrought_Iron")
            g_stair.add_box(gu - 0.03, gu + 0.03, 18.74, 22.54, z_top + 0.92, z_top + 0.97, "Mat_Oak_Honey")
            for k in range(21):
                pv = 18.86 + k * 0.18
                if pv < 22.50:
                    g_stair.add_box(gu - 0.011, gu + 0.011, pv - 0.011, pv + 0.011, z_top, z_top + 0.92, "Mat_Wrought_Iron")

    # Grand Multi-Tier Crystal Chandelier suspended down the central stair lightwell (strictly inside U=14.17..14.63!)
    acu, acv = 14.40, 20.65
    g_light.add_cyl(acu, acv, Z4_CL - 0.08, Z4_CL, 0.18, 0.18, 16, "Mat_Brass_Warm")
    tiers = [(Z4_CL - 1.55, 0.21), (Z3_CL - 1.15, 0.22), (Z2_CL - 0.90, 0.23)]
    prev_z = Z4_CL - 0.08
    for tier_z, tier_r in tiers:
        g_light.add_cyl(acu, acv, tier_z + 0.05, prev_z, 0.022, 0.022, 10, "Mat_Brass_Warm")
        g_light.add_cyl(acu, acv, tier_z, tier_z + 0.05, tier_r, tier_r, 20, "Mat_Brass_Warm")
        g_light.add_cyl(acu, acv, tier_z - 0.05, tier_z, 0.022, 0.022, 10, "Mat_Brass_Warm")
        g_light.add_sphere(acu, acv, tier_z - 0.15, 0.10, 0.10, 0.10, mat="Mat_Lamp_Emissive")
        prev_z = tier_z - 0.25
        for k in range(10):
            a = 2.0 * math.pi * k / 10
            px = acu + (tier_r - 0.03) * math.cos(a)
            py = acv + (tier_r - 0.03) * math.sin(a)
            g_light.add_cyl(px, py, tier_z - 0.34, tier_z, 0.018, 0.012, 8, "Mat_Crystal_Glass")

    # 2. SE ENCLOSED FIRE STAIRWELL (U=24.30..27.70, V=24.70..28.82) — L1 -> L2 -> L3 -> L4 (100% grounded, 0 floating!)
    for z_bot, z_top in [(Z1_FL, Z2_FL), (Z2_FL, Z3_FL), (Z3_FL, Z4_FL)]:
        z_mid = 0.5 * (z_bot + z_top)
        g_stair.add_box(24.30, 27.70, 27.75, 28.82, z_mid - 0.22, z_mid, "Mat_Terrazzo_Lobby")
        n = 9
        dv = (27.75 - 25.00) / n
        dz = (z_mid - z_bot) / n
        g_stair.add_sloped_beam_v(26.15, 26.23, 25.00, z_bot + 0.92, 27.75, z_mid + 0.92, 0.05, "Mat_Oak_Honey")
        for k in range(n):
            v0 = 25.00 + k * dv
            tz = z_bot + (k + 1) * dz
            zb = z_bot if k == 0 else tz - dz - 0.08
            g_stair.add_box(26.15, 27.65, v0, v0 + dv, zb, tz, "Mat_Terrazzo_Lobby")
            bv = v0 + 0.5 * dv
            frac = (bv - 25.00) / (27.75 - 25.00)
            z_r = z_bot + 0.92 + frac * (z_mid - z_bot) - 0.012
            g_stair.add_box(26.175, 26.205, bv - 0.011, bv + 0.011, tz, z_r, "Mat_Wrought_Iron")
        dz2 = (z_top - z_mid) / n
        g_stair.add_sloped_beam_v(25.77, 25.85, 27.75, z_mid + 0.92, 25.00, z_top + 0.92, 0.05, "Mat_Oak_Honey")
        for k in range(n):
            v1 = 27.75 - k * dv
            tz = z_mid + (k + 1) * dz2
            zb = z_mid - 0.06 if k == 0 else tz - dz2 - 0.08
            g_stair.add_box(24.35, 25.85, v1 - dv, v1, zb, tz, "Mat_Terrazzo_Lobby")
            bv = v1 - 0.5 * dv
            frac = (27.75 - bv) / (27.75 - 25.00)
            z_r = z_mid + 0.92 + frac * (z_top - z_mid) - 0.012
            g_stair.add_box(25.795, 25.825, bv - 0.011, bv + 0.011, tz, z_r, "Mat_Wrought_Iron")

    # 3. SW ENCLOSED FIRE STAIRWELL (U=0.46..4.90, V=0.46..3.76) — L1 -> L2 -> L3 -> L4 (100% grounded, 0 floating!)
    for z_bot, z_top in [(Z1_FL, Z2_FL), (Z2_FL, Z3_FL), (Z3_FL, Z4_FL)]:
        z_mid = 0.5 * (z_bot + z_top)
        g_stair.add_box(0.46, 1.50, 0.46, 3.76, z_mid - 0.22, z_mid, "Mat_Terrazzo_Lobby")
        n = 9
        du = (4.45 - 1.50) / n
        dz = (z_mid - z_bot) / n
        g_stair.add_sloped_beam_u(4.45, z_bot + 0.92, 1.50, z_mid + 0.92, 1.84, 1.92, 0.05, "Mat_Oak_Honey")
        for k in range(n):
            u1 = 4.45 - k * du
            tz = z_bot + (k + 1) * dz
            zb = z_bot if k == 0 else tz - dz - 0.08
            g_stair.add_box(u1 - du, u1, 0.50, 1.90, zb, tz, "Mat_Terrazzo_Lobby")
            bu = u1 - 0.5 * du
            frac = (4.45 - bu) / (4.45 - 1.50)
            z_r = z_bot + 0.92 + frac * (z_mid - z_bot) - 0.012
            g_stair.add_box(bu - 0.011, bu + 0.011, 1.865, 1.895, tz, z_r, "Mat_Wrought_Iron")
        dz2 = (z_top - z_mid) / n
        g_stair.add_sloped_beam_u(1.50, z_mid + 0.92, 4.45, z_top + 0.92, 2.23, 2.31, 0.05, "Mat_Oak_Honey")
        for k in range(n):
            u0 = 1.50 + k * du
            tz = z_mid + (k + 1) * dz2
            zb = z_mid - 0.06 if k == 0 else tz - dz2 - 0.08
            g_stair.add_box(u0, u0 + du, 2.25, 3.70, zb, tz, "Mat_Terrazzo_Lobby")
            bu = u0 + 0.5 * du
            frac = (bu - 1.50) / (4.45 - 1.50)
            z_r = z_mid + 0.92 + frac * (z_top - z_mid) - 0.012
            g_stair.add_box(bu - 0.011, bu + 0.011, 2.255, 2.285, tz, z_r, "Mat_Wrought_Iron")


# =============================================================================
# 6. MUSEUM-GRADE FURNISHING, ARTWORK & LIGHTING HELPERS (0 FLOATING, 0 CLIPPING)
# =============================================================================


def _add_flush_light(g_l: GeomBuilder, cu: float, cv: float, z_cl: float, power: float = 95.0, r: float = 0.20, name: str = "L") -> None:
    """Ceiling-anchored brass & milk-glass flush-mount fixture + invisible Cycles AREA light."""
    g_l.add_cyl(cu, cv, z_cl - 0.04, z_cl, r, r, 16, "Mat_Brass_Warm")
    g_l.add_cyl(cu, cv, z_cl - 0.11, z_cl - 0.04, r * 0.86, r * 0.92, 16, "Mat_Lamp_Emissive")
    add_area_light(name, cu, cv, z_cl - 0.18, 0.90, 0.90, power)


def _add_chandelier(g_l: GeomBuilder, cu: float, cv: float, z_cl: float, drop: float = 0.72, r: float = 0.42, power: float = 165.0, name: str = "Ch") -> None:
    """Ceiling-anchored tiered crystal & warm brass chandelier (strictly disjoint stem/ring/globe)."""
    g_l.add_cyl(cu, cv, z_cl - 0.05, z_cl, 0.14, 0.14, 14, "Mat_Brass_Warm")
    zt = z_cl - drop
    g_l.add_cyl(cu, cv, zt + 0.045, z_cl - 0.05, 0.018, 0.018, 8, "Mat_Brass_Warm")
    g_l.add_cyl(cu, cv, zt, zt + 0.045, r, r, 18, "Mat_Brass_Warm")
    g_l.add_cyl(cu, cv, zt - 0.04, zt, 0.022, 0.022, 8, "Mat_Brass_Warm")
    g_l.add_sphere(cu, cv, zt - 0.15, 0.12, 0.12, 0.11, mat="Mat_Lamp_Emissive")
    for k in range(10):
        a = 2.0 * math.pi * k / 10
        g_l.add_cyl(cu + (r - 0.04) * math.cos(a), cv + (r - 0.04) * math.sin(a), zt - 0.28, zt, 0.022, 0.015, 8, "Mat_Crystal_Glass")
    add_area_light(name, cu, cv, zt - 0.34, 1.15, 1.15, power)


def _add_framed_art(
    g_art: GeomBuilder,
    cu: float, cv: float, cz: float,
    w: float, h: float,
    face_dir: str,
    art_mat: str,
    frame_mat: str = "Mat_Brass_Warm",
) -> None:
    """Museum-framed RGBA artwork mounted cleanly flush on wall surface (0 wall clipping, 0 floating!)."""
    ft = 0.032
    fw = 0.045
    if face_dir in ("+V", "-V"):
        s = 1.0 if face_dir == "+V" else -1.0
        v0 = cv if s > 0 else cv - ft
        v1 = cv + ft if s > 0 else cv
        # Outer 4 non-overlapping frame rails
        g_art.add_box(cu - 0.5 * w, cu + 0.5 * w, v0, v1, cz + 0.5 * h - fw, cz + 0.5 * h, frame_mat)
        g_art.add_box(cu - 0.5 * w, cu + 0.5 * w, v0, v1, cz - 0.5 * h, cz - 0.5 * h + fw, frame_mat)
        g_art.add_box(cu - 0.5 * w, cu - 0.5 * w + fw, v0, v1, cz - 0.5 * h + fw, cz + 0.5 * h - fw, frame_mat)
        g_art.add_box(cu + 0.5 * w - fw, cu + 0.5 * w, v0, v1, cz - 0.5 * h + fw, cz + 0.5 * h - fw, frame_mat)
        # Inner artwork canvas inset 4 mm inside frame
        cv0 = v0 + 0.004 if s > 0 else v0 + 0.004
        cv1 = v1 - 0.004 if s > 0 else v1 - 0.004
        g_art.add_art_quad_box(cu - 0.5 * w + fw, cu + 0.5 * w - fw, cv0, cv1, cz - 0.5 * h + fw, cz + 0.5 * h - fw, art_mat, "Mat_Walnut_Dark", face_dir)
    else:
        s = 1.0 if face_dir == "+U" else -1.0
        u0 = cu if s > 0 else cu - ft
        u1 = cu + ft if s > 0 else cu
        g_art.add_box(u0, u1, cv - 0.5 * w, cv + 0.5 * w, cz + 0.5 * h - fw, cz + 0.5 * h, frame_mat)
        g_art.add_box(u0, u1, cv - 0.5 * w, cv + 0.5 * w, cz - 0.5 * h, cz - 0.5 * h + fw, frame_mat)
        g_art.add_box(u0, u1, cv - 0.5 * w, cv - 0.5 * w + fw, cz - 0.5 * h + fw, cz + 0.5 * h - fw, frame_mat)
        g_art.add_box(u0, u1, cv + 0.5 * w - fw, cv + 0.5 * w, cz - 0.5 * h + fw, cz + 0.5 * h - fw, frame_mat)
        cu0 = u0 + 0.004
        cu1 = u1 - 0.004
        g_art.add_art_quad_box(cu0, cu1, cv - 0.5 * w + fw, cv + 0.5 * w - fw, cz - 0.5 * h + fw, cz + 0.5 * h - fw, art_mat, "Mat_Walnut_Dark", face_dir)


RUG_T = 0.010


def _add_rug(g: GeomBuilder, u0: float, u1: float, v0: float, v1: float, z_fl: float, mat: str = "Mat_Carpet_Cream") -> None:
    g.add_box(u0, u1, v0, v1, z_fl, z_fl + RUG_T, mat)


def _add_wall_sconce(g_l: GeomBuilder, cu: float, cv: float, cz: float, face_dir: str) -> None:
    """Warm brushed-brass & milk-glass wall sconce mounted flush on drywall (0 floating!)."""
    if face_dir in ("+V", "-V"):
        s = 1.0 if face_dir == "+V" else -1.0
        g_l.add_box(cu - 0.05, cu + 0.05, cv if s > 0 else cv - 0.02, cv + 0.02 if s > 0 else cv, cz - 0.09, cz + 0.09, "Mat_Brass_Warm")
        g_l.add_cyl_v(cu, cv + 0.02 if s > 0 else cv - 0.11, cv + 0.11 if s > 0 else cv - 0.02, cz, 0.012, 0.012, 8, "Mat_Brass_Warm")
        gv = cv + 0.12 if s > 0 else cv - 0.12
        g_l.add_cyl(cu, gv, cz - 0.02, cz + 0.01, 0.045, 0.045, 12, "Mat_Brass_Warm")
        g_l.add_cyl(cu, gv, cz + 0.01, cz + 0.18, 0.048, 0.042, 12, "Mat_Lamp_Emissive")
    else:
        s = 1.0 if face_dir == "+U" else -1.0
        g_l.add_box(cu if s > 0 else cu - 0.02, cu + 0.02 if s > 0 else cu, cv - 0.05, cv + 0.05, cz - 0.09, cz + 0.09, "Mat_Brass_Warm")
        g_l.add_cyl_u(cu + 0.02 if s > 0 else cu - 0.11, cu + 0.11 if s > 0 else cu - 0.02, cv, cz, 0.012, 0.012, 8, "Mat_Brass_Warm")
        gu = cu + 0.12 if s > 0 else cu - 0.12
        g_l.add_cyl(gu, cv, cz - 0.02, cz + 0.01, 0.045, 0.045, 12, "Mat_Brass_Warm")
        g_l.add_cyl(gu, cv, cz + 0.01, cz + 0.18, 0.048, 0.042, 12, "Mat_Lamp_Emissive")


def _add_room_plaque(g_art: GeomBuilder, cu: float, cv: float, cz: float, face_dir: str, room_idx: int) -> None:
    """Brushed-bronze numbered room plaque (301..308, 401..408) mounted 2 mm flush beside bedroom door."""
    row = room_idx // 4
    col = room_idx % 4
    ua, ub = col * 0.25 + 0.005, (col + 1) * 0.25 - 0.005
    # PIL row 0 is top of image -> Blender UV v=[0.75..1.00]
    vb = 1.0 - row * 0.25 - 0.005
    va = 1.0 - (row + 1) * 0.25 + 0.005
    w, h, t = 0.20, 0.10, 0.012
    if face_dir in ("+V", "-V"):
        s = 1.0 if face_dir == "+V" else -1.0
        v0 = cv if s > 0 else cv - t
        v1 = cv + t if s > 0 else cv
        g_art.add_art_quad_box(cu - 0.5 * w, cu + 0.5 * w, v0, v1, cz - 0.5 * h, cz + 0.5 * h,
                               "Mat_Art_RoomPlaques", "Mat_Brushed_Bronze_Sign", face_dir, uv_rect=(ua, va, ub, vb))
    else:
        s = 1.0 if face_dir == "+U" else -1.0
        u0 = cu if s > 0 else cu - t
        u1 = cu + t if s > 0 else cu
        g_art.add_art_quad_box(u0, u1, cv - 0.5 * w, cv + 0.5 * w, cz - 0.5 * h, cz + 0.5 * h,
                               "Mat_Art_RoomPlaques", "Mat_Brushed_Bronze_Sign", face_dir, uv_rect=(ua, va, ub, vb))


def _add_sofa(
    g: GeomBuilder,
    cu: float, cv: float, z_fl: float,
    facing: str,
    length: float = 2.00,
    depth: float = 0.86,
    mat_uphol: str = "Mat_Cream_Velvet",
    mat_pillow: str = "Mat_Bordeaux_Velvet",
) -> None:
    """Contoured boutique sorority sofa with tapered walnut legs, rolled arm bolsters, layered cushions & angled soft pillows."""
    leg_h = 0.15
    seat_h = 0.44
    back_h = 0.84
    arm_h = 0.62
    arm_w = 0.15
    back_t = 0.16

    if facing in ("+V", "-V"):
        s = 1.0 if facing == "+V" else -1.0
        u0, u1 = cu - 0.5 * length, cu + 0.5 * length
        v0, v1 = cv - 0.5 * depth, cv + 0.5 * depth
        # 4 tapered cylindrical walnut legs with brass ferrule tips
        for lu in (u0 + 0.09, u1 - 0.09):
            for lv in (v0 + 0.09, v1 - 0.09):
                g.add_cyl(lu, lv, z_fl, z_fl + 0.03, 0.018, 0.020, 10, "Mat_Brass_Warm")
                g.add_cyl(lu, lv, z_fl + 0.03, z_fl + leg_h, 0.020, 0.032, 10, "Mat_Walnut_Dark")
        # Walnut base rail + upholstered deck
        g.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z_fl + leg_h, z_fl + leg_h + 0.04, "Mat_Walnut_Dark")
        g.add_box(u0, u1, v0, v1, z_fl + leg_h + 0.04, z_fl + 0.30, mat_uphol)
        # Sculpted arms with rounded cylindrical bolster caps
        for au0, au1, ac in [(u0, u0 + arm_w, u0 + 0.5 * arm_w), (u1 - arm_w, u1, u1 - 0.5 * arm_w)]:
            g.add_box(au0, au1, v0, v1, z_fl + 0.30, z_fl + arm_h - 0.06, mat_uphol)
            g.add_cyl_v(ac, v0, v1, z_fl + arm_h - 0.005, 0.055, 0.055, 12, mat_uphol)
        # Backrest frame + 3 distinct plump contoured back cushions
        bv0 = v0 if s > 0 else v1 - back_t
        bv1 = v0 + back_t if s > 0 else v1
        g.add_box(u0 + arm_w, u1 - arm_w, bv0, bv1, z_fl + 0.30, z_fl + back_h - 0.06, mat_uphol)
        g.add_cyl_u(u0 + arm_w, u1 - arm_w, 0.5 * (bv0 + bv1), z_fl + back_h - 0.01, 0.05, 0.05, 10, mat_uphol)
        # 3 seat cushions with softly crowned top decks & 1 cm seam reveals
        sv0 = bv1 + 0.006 if s > 0 else v0 + 0.006
        sv1 = v1 - 0.006 if s > 0 else bv0 - 0.006
        cw = (length - 2 * arm_w - 0.04) / 3.0
        for k in range(3):
            cu0 = u0 + arm_w + 0.01 + k * (cw + 0.01)
            g.add_box(cu0, cu0 + cw, sv0, sv1, z_fl + 0.30, z_fl + seat_h - 0.025, mat_uphol)
            g.add_box(cu0 + 0.015, cu0 + cw - 0.015, sv0 + 0.015, sv1 - 0.015, z_fl + seat_h - 0.025, z_fl + seat_h, mat_uphol)
            # Soft back cushion pillow sitting on seat top
            bcv0 = bv1 + 0.006 if s > 0 else bv0 - 0.105
            bcv1 = bv1 + 0.105 if s > 0 else bv0 - 0.006
            g.add_box(cu0 + 0.01, cu0 + cw - 0.01, bcv0, bcv1, z_fl + seat_h, z_fl + back_h - 0.08, mat_uphol)
        # 2 Plump soft ellipsoid accent throw pillows nestled at the sofa corners (zero sharp bricks!)
        pv = bv1 + 0.18 if s > 0 else bv0 - 0.18
        for pu in (u0 + arm_w + 0.22, u1 - arm_w - 0.22):
            g.add_sphere(pu, pv, z_fl + seat_h + 0.15, 0.17, 0.065, 0.15, u_segs=12, v_segs=8, mat=mat_pillow)
    else:
        s = 1.0 if facing == "+U" else -1.0
        u0, u1 = cu - 0.5 * depth, cu + 0.5 * depth
        v0, v1 = cv - 0.5 * length, cv + 0.5 * length
        for lu in (u0 + 0.09, u1 - 0.09):
            for lv in (v0 + 0.09, v1 - 0.09):
                g.add_cyl(lu, lv, z_fl, z_fl + 0.03, 0.018, 0.020, 10, "Mat_Brass_Warm")
                g.add_cyl(lu, lv, z_fl + 0.03, z_fl + leg_h, 0.020, 0.032, 10, "Mat_Walnut_Dark")
        g.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z_fl + leg_h, z_fl + leg_h + 0.04, "Mat_Walnut_Dark")
        g.add_box(u0, u1, v0, v1, z_fl + leg_h + 0.04, z_fl + 0.30, mat_uphol)
        for av0, av1, ac in [(v0, v0 + arm_w, v0 + 0.5 * arm_w), (v1 - arm_w, v1, v1 - 0.5 * arm_w)]:
            g.add_box(u0, u1, av0, av1, z_fl + 0.30, z_fl + arm_h - 0.06, mat_uphol)
            g.add_cyl_u(u0, u1, ac, z_fl + arm_h - 0.005, 0.055, 0.055, 12, mat_uphol)
        bu0 = u0 if s > 0 else u1 - back_t
        bu1 = u0 + back_t if s > 0 else u1
        g.add_box(bu0, bu1, v0 + arm_w, v1 - arm_w, z_fl + 0.30, z_fl + back_h - 0.06, mat_uphol)
        g.add_cyl_v(0.5 * (bu0 + bu1), v0 + arm_w, v1 - arm_w, z_fl + back_h - 0.01, 0.05, 0.05, 10, mat_uphol)
        su0 = bu1 + 0.006 if s > 0 else u0 + 0.006
        su1 = u1 - 0.006 if s > 0 else bu0 - 0.006
        cw = (length - 2 * arm_w - 0.04) / 3.0
        for k in range(3):
            cv0 = v0 + arm_w + 0.01 + k * (cw + 0.01)
            g.add_box(su0, su1, cv0, cv0 + cw, z_fl + 0.30, z_fl + seat_h - 0.025, mat_uphol)
            g.add_box(su0 + 0.015, su1 - 0.015, cv0 + 0.015, cv0 + cw - 0.015, z_fl + seat_h - 0.025, z_fl + seat_h, mat_uphol)
            bcu0 = bu1 + 0.006 if s > 0 else bu0 - 0.105
            bcu1 = bu1 + 0.105 if s > 0 else bu0 - 0.006
            g.add_box(bcu0, bcu1, cv0 + 0.01, cv0 + cw - 0.01, z_fl + seat_h, z_fl + back_h - 0.08, mat_uphol)
        pu = bu1 + 0.18 if s > 0 else bu0 - 0.18
        for pv in (v0 + arm_w + 0.22, v1 - arm_w - 0.22):
            g.add_sphere(pu, pv, z_fl + seat_h + 0.15, 0.065, 0.17, 0.15, u_segs=12, v_segs=8, mat=mat_pillow)


def _add_table(
    g: GeomBuilder,
    cu: float, cv: float, z_fl: float,
    su: float, sv: float, h: float,
    mat_top: str = "Mat_Oak_Honey",
    mat_leg: str = "Mat_Walnut_Dark",
    runner_mat: Optional[str] = None,
) -> None:
    """Refined 4-leg table with tapered cylindrical legs, recessed apron rails, & optional runner."""
    u0, u1 = cu - 0.5 * su, cu + 0.5 * su
    v0, v1 = cv - 0.5 * sv, cv + 0.5 * sv
    top_t = 0.042
    apron_h = 0.065
    g.add_box(u0, u1, v0, v1, z_fl + h - top_t, z_fl + h, mat_top)
    # Recessed under-top apron box for genuine furniture silhouette
    g.add_box(u0 + 0.07, u1 - 0.07, v0 + 0.07, v1 - 0.07, z_fl + h - top_t - apron_h, z_fl + h - top_t, mat_leg)
    for lu in (u0 + 0.09, u1 - 0.09):
        for lv in (v0 + 0.09, v1 - 0.09):
            g.add_cyl(lu, lv, z_fl, z_fl + h - top_t - apron_h, 0.018, 0.028, 10, mat_leg)
    if runner_mat:
        if su >= sv:
            g.add_box(u0 + 0.08, u1 - 0.08, cv - 0.18, cv + 0.18, z_fl + h, z_fl + h + 0.008, runner_mat)
        else:
            g.add_box(cu - 0.18, cu + 0.18, v0 + 0.08, v1 - 0.08, z_fl + h, z_fl + h + 0.008, runner_mat)


def _add_dining_place_settings(g: GeomBuilder, cu: float, cv: float, z_top: float) -> None:
    """Dress dining banquet table with 6 porcelain dinner plates, silverware, water goblets & brass floral centerpiece."""
    for su in (-0.84, 0.0, 0.84):
        for sv in (-0.32, 0.32):
            px, py = cu + su, cv + sv
            # Porcelain dinner plate + inner salad plate
            g.add_cyl(px, py, z_top, z_top + 0.014, 0.135, 0.145, 14, "Mat_Porcelain_White")
            g.add_cyl(px, py, z_top + 0.014, z_top + 0.022, 0.095, 0.10, 12, "Mat_Cream_Velvet")
            # Silverware fork & knife flanking plate
            g.add_box(px - 0.185, px - 0.165, py - 0.09, py + 0.09, z_top, z_top + 0.008, "Mat_Stainless_Steel")
            g.add_box(px + 0.165, px + 0.185, py - 0.09, py + 0.09, z_top, z_top + 0.008, "Mat_Stainless_Steel")
            # Water goblet
            gy = py - 0.14 if sv > 0 else py + 0.14
            g.add_cyl(px + 0.15, gy, z_top, z_top + 0.008, 0.032, 0.032, 10, "Mat_Crystal_Glass")
            g.add_cyl(px + 0.15, gy, z_top + 0.008, z_top + 0.075, 0.008, 0.008, 8, "Mat_Crystal_Glass")
            g.add_cyl(px + 0.15, gy, z_top + 0.075, z_top + 0.145, 0.028, 0.036, 10, "Mat_Crystal_Glass")
    # Centerpiece on top of runner (z_top + 0.008): brass urn vase + white rose floral crown + 2 taper candles
    zr = z_top + 0.008
    g.add_cyl(cu, cv, zr, zr + 0.02, 0.07, 0.06, 12, "Mat_Brass_Warm")
    g.add_cyl(cu, cv, zr + 0.02, zr + 0.17, 0.055, 0.085, 14, "Mat_Brass_Warm")
    g.add_sphere(cu, cv, zr + 0.22, 0.12, 0.10, 0.075, u_segs=10, v_segs=6, mat="Mat_Shrub_Foliage")
    for fi in (-0.06, 0.0, 0.06):
        g.add_sphere(cu + fi, cv + (0.04 if fi == 0 else -0.02), zr + 0.27, 0.045, 0.045, 0.040, u_segs=8, v_segs=6, mat="Mat_Hydrangea_Blossom")
    for cs in (-0.34, 0.34):
        g.add_cyl(cu + cs, cv, zr, zr + 0.03, 0.04, 0.035, 10, "Mat_Brass_Warm")
        g.add_cyl(cu + cs, cv, zr + 0.03, zr + 0.16, 0.015, 0.014, 10, "Mat_Porcelain_White")
        g.add_sphere(cu + cs, cv, zr + 0.178, 0.010, 0.010, 0.018, u_segs=6, v_segs=5, mat="Mat_Lamp_Emissive")


def _add_chair(
    g: GeomBuilder,
    cu: float, cv: float, z_fl: float,
    facing: str,
    mat_wood: str = "Mat_Oak_Honey",
    mat_seat: str = "Mat_Cream_Velvet",
) -> None:
    """Architectural tapered-leg dining/study chair with padded seat & framed open-spindle backrest (no solid planks!)."""
    w, d = 0.44, 0.44
    u0, u1 = cu - 0.5 * w, cu + 0.5 * w
    v0, v1 = cv - 0.5 * d, cv + 0.5 * d
    sh = 0.45
    bh = 0.89
    # 4 tapered cylindrical legs
    for lu in (u0 + 0.045, u1 - 0.045):
        for lv in (v0 + 0.045, v1 - 0.045):
            g.add_cyl(lu, lv, z_fl, z_fl + sh - 0.055, 0.014, 0.021, 8, mat_wood)
    # Wood seat frame + soft padded upholstered cushion
    g.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.01, v1 - 0.01, z_fl + sh - 0.055, z_fl + sh - 0.025, mat_wood)
    g.add_box(u0, u1, v0, v1, z_fl + sh - 0.025, z_fl + sh, mat_seat)
    # Framed open-spindle backrest (left stile, right stile, crest rail, lower rail, 3 vertical slats!)
    st = 0.036
    if facing in ("+V", "-V"):
        bv0 = v0 + 0.01 if facing == "+V" else v1 - 0.046
        bv1 = v0 + 0.046 if facing == "+V" else v1 - 0.01
        g.add_box(u0 + 0.01, u0 + 0.01 + st, bv0, bv1, z_fl + sh, z_fl + bh, mat_wood)
        g.add_box(u1 - 0.01 - st, u1 - 0.01, bv0, bv1, z_fl + sh, z_fl + bh, mat_wood)
        g.add_box(u0 + 0.01 + st, u1 - 0.01 - st, bv0, bv1, z_fl + bh - 0.065, z_fl + bh, mat_wood)
        g.add_box(u0 + 0.01 + st, u1 - 0.01 - st, bv0, bv1, z_fl + sh + 0.05, z_fl + sh + 0.085, mat_wood)
        for sp in (-0.10, 0.0, 0.10):
            g.add_box(cu + sp - 0.014, cu + sp + 0.014, bv0 + 0.008, bv1 - 0.008, z_fl + sh + 0.085, z_fl + bh - 0.065, mat_wood)
    else:
        bu0 = u0 + 0.01 if facing == "+U" else u1 - 0.046
        bu1 = u0 + 0.046 if facing == "+U" else u1 - 0.01
        g.add_box(bu0, bu1, v0 + 0.01, v0 + 0.01 + st, z_fl + sh, z_fl + bh, mat_wood)
        g.add_box(bu0, bu1, v1 - 0.01 - st, v1 - 0.01, z_fl + sh, z_fl + bh, mat_wood)
        g.add_box(bu0, bu1, v0 + 0.01 + st, v1 - 0.01 - st, z_fl + bh - 0.065, z_fl + bh, mat_wood)
        g.add_box(bu0, bu1, v0 + 0.01 + st, v1 - 0.01 - st, z_fl + sh + 0.05, z_fl + sh + 0.085, mat_wood)
        for sp in (-0.10, 0.0, 0.10):
            g.add_box(bu0 + 0.008, bu1 - 0.008, cv + sp - 0.014, cv + sp + 0.014, z_fl + sh + 0.085, z_fl + bh - 0.065, mat_wood)


def _add_bed(
    g: GeomBuilder,
    cu: float, cv: float, z_fl: float,
    head_dir: str,
    width: float = 1.08,
    length: float = 2.02,
    mat_duvet: str = "Mat_Bordeaux_Velvet",
    mat_sheet: str = "Mat_Cream_Velvet",
) -> None:
    """Sorority bed with paneled oak headboard/footboard, plush mattress, layered duvet, foot throw & plump pillows."""
    throw_mat = "Mat_Cream_Velvet" if mat_duvet == "Mat_Bordeaux_Velvet" else "Mat_Bordeaux_Velvet"
    if head_dir in ("-V", "+V"):
        su, sv = width, length
        u0, u1 = cu - 0.5 * su, cu + 0.5 * su
        v0, v1 = cv - 0.5 * sv, cv + 0.5 * sv
        for lu in (u0 + 0.045, u1 - 0.045):
            for lv in (v0 + 0.045, v1 - 0.045):
                g.add_box(lu - 0.032, lu + 0.032, lv - 0.032, lv + 0.032, z_fl, z_fl + 0.24, "Mat_Oak_Door")
        g.add_box(u0, u1, v0, v1, z_fl + 0.24, z_fl + 0.36, "Mat_Oak_Honey")
        if head_dir == "-V":
            # Paneled headboard (left/right posts + cap rail + recessed inner oak panel) + low footboard rail
            g.add_box(u0, u0 + 0.08, v0, v0 + 0.08, z_fl + 0.36, z_fl + 1.16, "Mat_Oak_Door")
            g.add_box(u1 - 0.08, u1, v0, v0 + 0.08, z_fl + 0.36, z_fl + 1.16, "Mat_Oak_Door")
            g.add_box(u0 + 0.08, u1 - 0.08, v0, v0 + 0.08, z_fl + 1.08, z_fl + 1.16, "Mat_Oak_Door")
            g.add_box(u0 + 0.08, u1 - 0.08, v0 + 0.015, v0 + 0.065, z_fl + 0.36, z_fl + 1.08, "Mat_Oak_Honey")
            g.add_box(u0, u1, v1 - 0.05, v1, z_fl + 0.36, z_fl + 0.48, "Mat_Oak_Door")
            g.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.08, v1 - 0.05, z_fl + 0.36, z_fl + 0.54, mat_sheet)
            g.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.56, v1 - 0.05, z_fl + 0.54, z_fl + 0.59, mat_duvet)
            g.add_box(u0 + 0.01, u1 - 0.01, v1 - 0.50, v1 - 0.06, z_fl + 0.59, z_fl + 0.625, throw_mat)
            # 2 soft ellipsoid sleeping pillows + central accent bolster
            g.add_sphere(u0 + 0.27, v0 + 0.28, z_fl + 0.61, 0.22, 0.16, 0.075, 10, 6, mat_sheet)
            g.add_sphere(u1 - 0.27, v0 + 0.28, z_fl + 0.61, 0.22, 0.16, 0.075, 10, 6, mat_sheet)
            g.add_sphere(cu, v0 + 0.44, z_fl + 0.62, 0.18, 0.07, 0.09, 10, 6, mat_duvet)
        else:
            g.add_box(u0, u0 + 0.08, v1 - 0.08, v1, z_fl + 0.36, z_fl + 1.16, "Mat_Oak_Door")
            g.add_box(u1 - 0.08, u1, v1 - 0.08, v1, z_fl + 0.36, z_fl + 1.16, "Mat_Oak_Door")
            g.add_box(u0 + 0.08, u1 - 0.08, v1 - 0.08, v1, z_fl + 1.08, z_fl + 1.16, "Mat_Oak_Door")
            g.add_box(u0 + 0.08, u1 - 0.08, v1 - 0.065, v1 - 0.015, z_fl + 0.36, z_fl + 1.08, "Mat_Oak_Honey")
            g.add_box(u0, u1, v0, v0 + 0.05, z_fl + 0.36, z_fl + 0.48, "Mat_Oak_Door")
            g.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.05, v1 - 0.08, z_fl + 0.36, z_fl + 0.54, mat_sheet)
            g.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.05, v1 - 0.56, z_fl + 0.54, z_fl + 0.59, mat_duvet)
            g.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.06, v0 + 0.50, z_fl + 0.59, z_fl + 0.625, throw_mat)
            g.add_sphere(u0 + 0.27, v1 - 0.28, z_fl + 0.61, 0.22, 0.16, 0.075, 10, 6, mat_sheet)
            g.add_sphere(u1 - 0.27, v1 - 0.28, z_fl + 0.61, 0.22, 0.16, 0.075, 10, 6, mat_sheet)
            g.add_sphere(cu, v1 - 0.44, z_fl + 0.62, 0.18, 0.07, 0.09, 10, 6, mat_duvet)
    else:
        su, sv = length, width
        u0, u1 = cu - 0.5 * su, cu + 0.5 * su
        v0, v1 = cv - 0.5 * sv, cv + 0.5 * sv
        for lu in (u0 + 0.045, u1 - 0.045):
            for lv in (v0 + 0.045, v1 - 0.045):
                g.add_box(lu - 0.032, lu + 0.032, lv - 0.032, lv + 0.032, z_fl, z_fl + 0.24, "Mat_Oak_Door")
        g.add_box(u0, u1, v0, v1, z_fl + 0.24, z_fl + 0.36, "Mat_Oak_Honey")
        if head_dir == "-U":
            g.add_box(u0, u0 + 0.08, v0, v0 + 0.08, z_fl + 0.36, z_fl + 1.16, "Mat_Oak_Door")
            g.add_box(u0, u0 + 0.08, v1 - 0.08, v1, z_fl + 0.36, z_fl + 1.16, "Mat_Oak_Door")
            g.add_box(u0, u0 + 0.08, v0 + 0.08, v1 - 0.08, z_fl + 1.08, z_fl + 1.16, "Mat_Oak_Door")
            g.add_box(u0 + 0.015, u0 + 0.065, v0 + 0.08, v1 - 0.08, z_fl + 0.36, z_fl + 1.08, "Mat_Oak_Honey")
            g.add_box(u1 - 0.05, u1, v0, v1, z_fl + 0.36, z_fl + 0.48, "Mat_Oak_Door")
            g.add_box(u0 + 0.08, u1 - 0.05, v0 + 0.02, v1 - 0.02, z_fl + 0.36, z_fl + 0.54, mat_sheet)
            g.add_box(u0 + 0.56, u1 - 0.05, v0 + 0.01, v1 - 0.01, z_fl + 0.54, z_fl + 0.59, mat_duvet)
            g.add_box(u1 - 0.50, u1 - 0.06, v0 + 0.01, v1 - 0.01, z_fl + 0.59, z_fl + 0.625, throw_mat)
            g.add_sphere(u0 + 0.28, v0 + 0.27, z_fl + 0.61, 0.16, 0.22, 0.075, 10, 6, mat_sheet)
            g.add_sphere(u0 + 0.28, v1 - 0.27, z_fl + 0.61, 0.16, 0.22, 0.075, 10, 6, mat_sheet)
            g.add_sphere(u0 + 0.44, cv, z_fl + 0.62, 0.07, 0.18, 0.09, 10, 6, mat_duvet)
        else:
            g.add_box(u1 - 0.08, u1, v0, v0 + 0.08, z_fl + 0.36, z_fl + 1.16, "Mat_Oak_Door")
            g.add_box(u1 - 0.08, u1, v1 - 0.08, v1, z_fl + 0.36, z_fl + 1.16, "Mat_Oak_Door")
            g.add_box(u1 - 0.08, u1, v0 + 0.08, v1 - 0.08, z_fl + 1.08, z_fl + 1.16, "Mat_Oak_Door")
            g.add_box(u1 - 0.065, u1 - 0.015, v0 + 0.08, v1 - 0.08, z_fl + 0.36, z_fl + 1.08, "Mat_Oak_Honey")
            g.add_box(u0, u0 + 0.05, v0, v1, z_fl + 0.36, z_fl + 0.48, "Mat_Oak_Door")
            g.add_box(u0 + 0.05, u1 - 0.08, v0 + 0.02, v1 - 0.02, z_fl + 0.36, z_fl + 0.54, mat_sheet)
            g.add_box(u0 + 0.05, u1 - 0.56, v0 + 0.01, v1 - 0.01, z_fl + 0.54, z_fl + 0.59, mat_duvet)
            g.add_box(u0 + 0.06, u0 + 0.50, v0 + 0.01, v1 - 0.01, z_fl + 0.59, z_fl + 0.625, throw_mat)
            g.add_sphere(u1 - 0.28, v0 + 0.27, z_fl + 0.61, 0.16, 0.22, 0.075, 10, 6, mat_sheet)
            g.add_sphere(u1 - 0.28, v1 - 0.27, z_fl + 0.61, 0.16, 0.22, 0.075, 10, 6, mat_sheet)
            g.add_sphere(u1 - 0.44, cv, z_fl + 0.62, 0.07, 0.18, 0.09, 10, 6, mat_duvet)


def _add_desk_set(g: GeomBuilder, cu: float, cv: float, z_fl: float, facing: str) -> None:
    """Study desk + warm brass lamp + neatly tucked framed-spindle study chair."""
    if facing in ("+V", "-V"):
        s = 1.0 if facing == "+V" else -1.0
        _add_table(g, cu, cv, z_fl, 1.16, 0.58, 0.75, "Mat_Oak_Honey", "Mat_Oak_Door")
        g.add_cyl(cu + 0.40, cv - s * 0.12, z_fl + 0.75, z_fl + 0.78, 0.08, 0.08, 12, "Mat_Brass_Warm")
        g.add_cyl(cu + 0.40, cv - s * 0.12, z_fl + 0.78, z_fl + 1.04, 0.016, 0.016, 10, "Mat_Brass_Warm")
        g.add_cyl(cu + 0.40, cv - s * 0.12, z_fl + 1.04, z_fl + 1.22, 0.13, 0.08, 14, "Mat_Lamp_Emissive")
        _add_chair(g, cu, cv + s * 0.58, z_fl, "-V" if s > 0 else "+V", "Mat_Oak_Door", "Mat_Silver_Linen")
    else:
        s = 1.0 if facing == "+U" else -1.0
        _add_table(g, cu, cv, z_fl, 0.58, 1.16, 0.75, "Mat_Oak_Honey", "Mat_Oak_Door")
        g.add_cyl(cu - s * 0.12, cv + 0.40, z_fl + 0.75, z_fl + 0.78, 0.08, 0.08, 12, "Mat_Brass_Warm")
        g.add_cyl(cu - s * 0.12, cv + 0.40, z_fl + 0.78, z_fl + 1.04, 0.016, 0.016, 10, "Mat_Brass_Warm")
        g.add_cyl(cu - s * 0.12, cv + 0.40, z_fl + 1.04, z_fl + 1.22, 0.13, 0.08, 14, "Mat_Lamp_Emissive")
        _add_chair(g, cu + s * 0.58, cv, z_fl, "-U" if s > 0 else "+U", "Mat_Oak_Door", "Mat_Silver_Linen")


def _add_wardrobe(g: GeomBuilder, cu: float, cv: float, z_fl: float, su: float, sv: float, h: float = 1.92, facing: str = "+V") -> None:
    """Paneled sorority wardrobe with recessed toe-kick plinth, twin framed double doors, brass pulls & walnut crown cap."""
    u0, u1 = cu - 0.5 * su, cu + 0.5 * su
    v0, v1 = cv - 0.5 * sv, cv + 0.5 * sv
    # Recessed toe-kick plinth + main cabinet carcass + stepped walnut crown cap
    g.add_box(u0 + 0.03, u1 - 0.03, v0 + 0.03, v1 - 0.03, z_fl, z_fl + 0.08, "Mat_Walnut_Dark")
    g.add_box(u0, u1, v0, v1, z_fl + 0.08, z_fl + h, "Mat_Oak_Honey")
    g.add_box(u0 - 0.018, u1 + 0.018, v0 - 0.018, v1 + 0.018, z_fl + h, z_fl + h + 0.045, "Mat_Walnut_Dark")
    # Twin paneled front doors + brushed-brass vertical pulls on the exposed front face
    if facing in ("+V", "-V"):
        dv0 = v1 if facing == "+V" else v0 - 0.020
        dv1 = v1 + 0.020 if facing == "+V" else v0
        pv0 = v1 + 0.020 if facing == "+V" else v0 - 0.042
        pv1 = v1 + 0.042 if facing == "+V" else v0 - 0.020
        half = 0.5 * su
        for du0, du1 in [(u0 + 0.025, cu - 0.006), (cu + 0.006, u1 - 0.025)]:
            g.add_box(du0, du1, dv0, dv1, z_fl + 0.12, z_fl + h - 0.04, "Mat_Oak_Door")
            g.add_box(du0 + 0.055, du1 - 0.055, dv0 + (0.012 if facing == "+V" else -0.006), dv1 + (0.006 if facing == "+V" else -0.012), z_fl + 0.22, z_fl + h - 0.14, "Mat_Oak_Honey")
        for ps in (-0.055, 0.055):
            g.add_box(cu + ps - 0.008, cu + ps + 0.008, pv0, pv1, z_fl + 0.96, z_fl + 1.16, "Mat_Brass_Warm")
    else:
        du0 = u1 if facing == "+U" else u0 - 0.020
        du1 = u1 + 0.020 if facing == "+U" else u0
        pu0 = u1 + 0.020 if facing == "+U" else u0 - 0.042
        pu1 = u1 + 0.042 if facing == "+U" else u0 - 0.020
        for dv0, dv1 in [(v0 + 0.025, cv - 0.006), (cv + 0.006, v1 - 0.025)]:
            g.add_box(du0, du1, dv0, dv1, z_fl + 0.12, z_fl + h - 0.04, "Mat_Oak_Door")
            g.add_box(du0 + (0.012 if facing == "+U" else -0.006), du1 + (0.006 if facing == "+U" else -0.012), dv0 + 0.055, dv1 - 0.055, z_fl + 0.22, z_fl + h - 0.14, "Mat_Oak_Honey")
        for ps in (-0.055, 0.055):
            g.add_box(pu0, pu1, cv + ps - 0.008, cv + ps + 0.008, z_fl + 0.96, z_fl + 1.16, "Mat_Brass_Warm")


def _add_bookcase(g: GeomBuilder, cu: float, cv: float, z_fl: float, length: float, depth: float, facing: str, h: float = 2.10) -> None:
    """Walnut library bookcase stocked with neat rows of colored hardcover books."""
    book_mats = ["Mat_Bordeaux_Velvet", "Mat_Book_Navy", "Mat_Book_Forest", "Mat_Book_Ochre", "Mat_Silver_Linen"]
    if facing in ("+V", "-V"):
        u0, u1 = cu - 0.5 * length, cu + 0.5 * length
        v0, v1 = cv - 0.5 * depth, cv + 0.5 * depth
        # Back panel + sides
        bv0 = v0 if facing == "+V" else v1 - 0.03
        bv1 = v0 + 0.03 if facing == "+V" else v1
        g.add_box(u0, u1, bv0, bv1, z_fl, z_fl + h, "Mat_Walnut_Dark")
        g.add_box(u0, u0 + 0.04, v0 + 0.03 if facing == "+V" else v0, v1 if facing == "+V" else v1 - 0.03, z_fl, z_fl + h, "Mat_Walnut_Dark")
        g.add_box(u1 - 0.04, u1, v0 + 0.03 if facing == "+V" else v0, v1 if facing == "+V" else v1 - 0.03, z_fl, z_fl + h, "Mat_Walnut_Dark")
        sv0 = v0 + 0.03 if facing == "+V" else v0
        sv1 = v1 if facing == "+V" else v1 - 0.03
        for s_idx in range(6):
            zs = z_fl + 0.06 + s_idx * 0.40
            if zs + 0.03 <= z_fl + h:
                g.add_box(u0 + 0.04, u1 - 0.04, sv0, sv1, zs, zs + 0.03, "Mat_Walnut_Dark")
                if s_idx < 5:
                    n_bk = int((length - 0.16) / 0.16)
                    for b in range(n_bk):
                        bu0 = u0 + 0.07 + b * 0.16
                        bh = 0.24 + 0.05 * ((b + s_idx) % 3)
                        g.add_box(bu0, bu0 + 0.13, sv0 + 0.04, sv1 - 0.04, zs + 0.03, zs + 0.03 + bh, book_mats[(b + s_idx) % len(book_mats)])
    else:
        u0, u1 = cu - 0.5 * depth, cu + 0.5 * depth
        v0, v1 = cv - 0.5 * length, cv + 0.5 * length
        bu0 = u0 if facing == "+U" else u1 - 0.03
        bu1 = u0 + 0.03 if facing == "+U" else u1
        g.add_box(bu0, bu1, v0, v1, z_fl, z_fl + h, "Mat_Walnut_Dark")
        su0 = u0 + 0.03 if facing == "+U" else u0
        su1 = u1 if facing == "+U" else u1 - 0.03
        g.add_box(su0, su1, v0, v0 + 0.04, z_fl, z_fl + h, "Mat_Walnut_Dark")
        g.add_box(su0, su1, v1 - 0.04, v1, z_fl, z_fl + h, "Mat_Walnut_Dark")
        for s_idx in range(6):
            zs = z_fl + 0.06 + s_idx * 0.40
            if zs + 0.03 <= z_fl + h:
                g.add_box(su0, su1, v0 + 0.04, v1 - 0.04, zs, zs + 0.03, "Mat_Walnut_Dark")
                if s_idx < 5:
                    n_bk = int((length - 0.16) / 0.16)
                    for b in range(n_bk):
                        bv0 = v0 + 0.07 + b * 0.16
                        bh = 0.24 + 0.05 * ((b + s_idx) % 3)
                        g.add_box(su0 + 0.04, su1 - 0.04, bv0, bv0 + 0.13, zs + 0.03, zs + 0.03 + bh, book_mats[(b + s_idx) % len(book_mats)])


def _add_baby_grand_piano(g: GeomBuilder, g_art: GeomBuilder, cu: float, cv: float, z_fl: float) -> None:
    """Museum-grade curved-rim gloss-ebony baby grand piano w/ propped lid, golden harp, 28+20 keys, sheet music & bench (R01-F08!)."""
    # 3 tapered ebony legs with brass caster wheels + pedal lyre & 3 brass pedals
    for lu, lv in [(cu - 0.62, cv - 0.58), (cu + 0.62, cv - 0.58), (cu - 0.14, cv + 0.72)]:
        g.add_cyl(lu, lv, z_fl, z_fl + 0.05, 0.024, 0.022, 10, "Mat_Brass_Warm")
        g.add_cyl(lu, lv, z_fl + 0.05, z_fl + 0.72, 0.026, 0.044, 12, "Mat_Piano_Ebony")
    # Curved pedal lyre (twin struts + pedal box + 3 brushed-brass pedals)
    g.add_box(cu - 0.16, cu + 0.16, cv - 0.36, cv - 0.24, z_fl + 0.06, z_fl + 0.13, "Mat_Piano_Ebony")
    for ls in (-0.09, 0.09):
        g.add_cyl(cu + ls, cv - 0.30, z_fl + 0.13, z_fl + 0.72, 0.018, 0.022, 10, "Mat_Piano_Ebony")
    for ps in (-0.08, 0.0, 0.08):
        g.add_cyl_v(cu + ps, cv - 0.44, cv - 0.36, z_fl + 0.085, 0.012, 0.010, 8, "Mat_Brass_Warm")

    # True 16-point S-curved baby grand rim silhouette (straight bass side -U, smooth treble S-curve +U, rounded tail +V!)
    rim_local = [
        (-0.74, -0.70), (0.74, -0.70), (0.74, -0.44), (0.66, -0.26),
        (0.50, -0.10), (0.38, 0.08), (0.34, 0.30), (0.30, 0.54),
        (0.20, 0.74), (0.04, 0.86), (-0.18, 0.90), (-0.42, 0.84),
        (-0.60, 0.68), (-0.70, 0.44), (-0.74, 0.12), (-0.74, -0.32),
    ]
    rim_uv = [(cu + du, cv + dv) for du, dv in rim_local]
    # Extruded curved gloss-ebony soundboard rim
    g.add_extruded_poly_z(rim_uv, z_fl + 0.72, z_fl + 0.94, "Mat_Piano_Ebony", uv_scale=0.5, smooth_sides=True)
    # Recessed golden cast-iron harp plate + steel strings visible beneath the open lid!
    harp_uv = [(cu + du * 0.84 - 0.03, cv + dv * 0.84 + 0.02) for du, dv in rim_local]
    g.add_extruded_poly_z(harp_uv, z_fl + 0.94, z_fl + 0.968, "Mat_Brass_Warm", uv_scale=0.8)
    for k in range(11):
        su = cu - 0.56 + k * 0.095
        v_end = cv + (0.70 - k * 0.085)
        if v_end > cv - 0.48:
            g.add_box(su - 0.004, su + 0.004, cv - 0.50, v_end, z_fl + 0.968, z_fl + 0.976, "Mat_Stainless_Steel")

    # Propped-open 30-deg gloss-ebony grand lid hinged along bass edge (u_hinge = cu - 0.74) + brass prop stick!
    u_hinge = cu - 0.74
    z_hinge = z_fl + 0.972
    tilt_deg = 30.0
    g.add_tilted_poly_u(rim_uv, u_hinge, z_hinge, tilt_deg, 0.030, "Mat_Piano_Ebony", uv_scale=0.5)
    # Brass prop stick connecting harp rim cleanly up to lid underside (0 floating, 0 SAT!)
    # At local du = 0.92 from hinge: u_world = u_hinge + 0.92*cos(30) = cu + 0.0567, z_under = z_hinge + 0.92*sin(30) = z_hinge + 0.460
    pu = u_hinge + 0.92 * math.cos(math.radians(tilt_deg))
    pz_top = z_hinge + 0.92 * math.sin(math.radians(tilt_deg)) - 0.004
    g.add_cyl(pu, cv - 0.16, z_fl + 0.968, pz_top, 0.011, 0.009, 10, "Mat_Brass_Warm")

    # Detailed Keyboard Deck: ebony cheek blocks + 28 individual ivory white keys + 20 raised black sharp keys!
    g.add_box(cu - 0.74, cu + 0.74, cv - 0.94, cv - 0.70, z_fl + 0.68, z_fl + 0.74, "Mat_Piano_Ebony")
    g.add_box(cu - 0.74, cu - 0.64, cv - 0.94, cv - 0.70, z_fl + 0.74, z_fl + 0.84, "Mat_Piano_Ebony")
    g.add_box(cu + 0.64, cu + 0.74, cv - 0.94, cv - 0.70, z_fl + 0.74, z_fl + 0.84, "Mat_Piano_Ebony")
    # Open fallboard backing strip behind keys
    g.add_box(cu - 0.64, cu + 0.64, cv - 0.72, cv - 0.70, z_fl + 0.74, z_fl + 0.86, "Mat_Piano_Ebony")
    n_wk = 28
    kw = (1.26) / n_wk
    for k in range(n_wk):
        ku0 = cu - 0.63 + k * kw + 0.0015
        ku1 = cu - 0.63 + (k + 1) * kw - 0.0015
        g.add_box(ku0, ku1, cv - 0.92, cv - 0.72, z_fl + 0.74, z_fl + 0.775, "Mat_Porcelain_White")
        # Authentic 2-3 chromatic raised black sharp keys
        if (k % 7) in (0, 1, 3, 4, 5) and k < n_wk - 1:
            bk_u = cu - 0.63 + (k + 1) * kw
            g.add_box(bk_u - 0.011, bk_u + 0.011, cv - 0.835, cv - 0.72, z_fl + 0.775, z_fl + 0.798, "Mat_Piano_Ebony")

    # Ebony Music Desk + Packed RGBA Sheet Music ("ALPHA PHI HYMN")!
    g.add_box(cu - 0.36, cu + 0.36, cv - 0.68, cv - 0.64, z_fl + 0.94, z_fl + 0.97, "Mat_Piano_Ebony")
    g.add_box(cu - 0.34, cu + 0.34, cv - 0.66, cv - 0.635, z_fl + 0.97, z_fl + 1.24, "Mat_Piano_Ebony")
    g_art.add_art_quad_box(cu - 0.28, cu + 0.28, cv - 0.674, cv - 0.660, z_fl + 0.98, z_fl + 1.22,
                           "Mat_Art_SheetMusic", "Mat_Porcelain_White", "-V")

    # Tufted Gloss-Ebony & Leather Piano Bench cleanly in front of keyboard (cv - 1.26)
    g.add_box(cu - 0.40, cu + 0.40, cv - 1.44, cv - 1.08, z_fl + 0.43, z_fl + 0.48, "Mat_Piano_Ebony")
    g.add_box(cu - 0.38, cu + 0.38, cv - 1.42, cv - 1.10, z_fl + 0.48, z_fl + 0.53, "Mat_Charcoal_Fabric")
    for lu in (cu - 0.34, cu + 0.34):
        for lv in (cv - 1.38, cv - 1.14):
            g.add_cyl(lu, lv, z_fl, z_fl + 0.03, 0.016, 0.016, 8, "Mat_Brass_Warm")
            g.add_cyl(lu, lv, z_fl + 0.03, z_fl + 0.43, 0.018, 0.026, 10, "Mat_Piano_Ebony")


def _add_marble_fireplace(g: GeomBuilder, u_wall: float, cv: float, z_fl: float) -> None:
    """Carved veined Carrara marble fireplace with TRUE deep recessed dark firebox, grate, split logs & glowing embers (R01-F08!)."""
    # Projecting honed Carrara marble hearth slab
    g.add_box(u_wall, u_wall + 0.68, cv - 1.05, cv + 1.05, z_fl, z_fl + 0.08, "Mat_Marble_Carrara")
    # Left & right carved fluted marble pilasters flanking the open firebox (cv-0.50 .. cv+0.50)
    for pv0, pv1 in [(cv - 0.94, cv - 0.50), (cv + 0.50, cv + 0.94)]:
        g.add_box(u_wall, u_wall + 0.48, pv0, pv1, z_fl + 0.08, z_fl + 1.18, "Mat_Marble_Carrara")
        # Raised pilaster plinth & fluted trim strips
        g.add_box(u_wall + 0.48, u_wall + 0.52, pv0 + 0.04, pv1 - 0.04, z_fl + 0.08, z_fl + 0.22, "Mat_Marble_Carrara")
        g.add_box(u_wall + 0.48, u_wall + 0.51, pv0 + 0.08, pv0 + 0.14, z_fl + 0.22, z_fl + 1.14, "Mat_Marble_Carrara")
        g.add_box(u_wall + 0.48, u_wall + 0.51, pv1 - 0.14, pv1 - 0.08, z_fl + 0.22, z_fl + 1.14, "Mat_Marble_Carrara")
    # Carved marble frieze header above firebox + stepped overhanging mantel shelf
    g.add_box(u_wall, u_wall + 0.48, cv - 0.50, cv + 0.50, z_fl + 0.96, z_fl + 1.18, "Mat_Marble_Carrara")
    g.add_box(u_wall, u_wall + 0.54, cv - 0.98, cv + 0.98, z_fl + 1.18, z_fl + 1.24, "Mat_Marble_Carrara")
    g.add_box(u_wall, u_wall + 0.60, cv - 1.04, cv + 1.04, z_fl + 1.24, z_fl + 1.32, "Mat_Marble_Carrara")
    # TRUE DEEP RECESSED DARK SOOT-BRICK FIREBOX (open on +U front face!)
    g.add_box(u_wall, u_wall + 0.09, cv - 0.50, cv + 0.50, z_fl + 0.08, z_fl + 0.96, "Mat_Firebox_Brick")
    g.add_box(u_wall + 0.09, u_wall + 0.46, cv - 0.50, cv - 0.43, z_fl + 0.08, z_fl + 0.96, "Mat_Firebox_Brick")
    g.add_box(u_wall + 0.09, u_wall + 0.46, cv + 0.43, cv + 0.50, z_fl + 0.08, z_fl + 0.96, "Mat_Firebox_Brick")
    g.add_box(u_wall + 0.09, u_wall + 0.46, cv - 0.43, cv + 0.43, z_fl + 0.90, z_fl + 0.96, "Mat_Firebox_Brick")
    g.add_box(u_wall + 0.09, u_wall + 0.46, cv - 0.43, cv + 0.43, z_fl + 0.08, z_fl + 0.12, "Mat_Firebox_Brick")
    # Wrought-iron fireplace grate, glowing ember bed & stacked split hardwood logs inside the recessed firebox!
    for lu in (u_wall + 0.17, u_wall + 0.39):
        for lv in (cv - 0.28, cv + 0.28):
            g.add_box(lu - 0.015, lu + 0.015, lv - 0.015, lv + 0.015, z_fl + 0.12, z_fl + 0.20, "Mat_Wrought_Iron")
    g.add_box(u_wall + 0.15, u_wall + 0.41, cv - 0.30, cv + 0.30, z_fl + 0.20, z_fl + 0.225, "Mat_Wrought_Iron")
    g.add_box(u_wall + 0.16, u_wall + 0.38, cv - 0.26, cv + 0.26, z_fl + 0.12, z_fl + 0.18, "Mat_Ember_Glow")
    g.add_cyl_v(u_wall + 0.23, cv - 0.32, cv + 0.32, z_fl + 0.275, 0.048, 0.046, 10, "Mat_Wood_Log")
    g.add_cyl_v(u_wall + 0.33, cv - 0.30, cv + 0.30, z_fl + 0.270, 0.044, 0.042, 10, "Mat_Wood_Log")
    g.add_cyl_v(u_wall + 0.28, cv - 0.26, cv + 0.26, z_fl + 0.345, 0.042, 0.040, 10, "Mat_Wood_Log")


def _add_pleated_drapes(g: GeomBuilder, pier_us: Sequence[float], v_wall: float, z_fl: float, z_top: float) -> None:
    """Multi-fold undulating charcoal & sheer linen draperies hung on brushed-brass curtain rods w/ spherical finials (R01-F08!)."""
    z_rod = z_top - 0.04
    v_rod = v_wall - 0.16
    # Continuous brushed-brass curtain rod spanning NE Sunroom bays with wall brackets & spherical finials
    u_min, u_max = pier_us[0] - 0.36, pier_us[-1] + 0.26
    g.add_cyl_u(u_min, u_max, v_rod, z_rod, 0.015, 0.015, 10, "Mat_Brass_Warm")
    g.add_sphere(u_min - 0.03, v_rod, z_rod, 0.035, mat="Mat_Brass_Warm")
    g.add_sphere(u_max + 0.03, v_rod, z_rod, 0.035, mat="Mat_Brass_Warm")
    for du in pier_us:
        # Brass wall mounting bracket anchoring rod solidly to NE wall pier
        g.add_box(du - 0.016, du + 0.016, v_rod, v_wall, z_rod - 0.016, z_rod + 0.016, "Mat_Brass_Warm")
        # 5 sculptural undulating vertical charcoal drapery pleats (non-overlapping cylindrical folds, 1 cm off floor!)
        for k in range(5):
            pu = du - 0.16 + k * 0.08
            pv = v_rod + (0.032 if k % 2 == 0 else -0.026)
            g.add_cyl(pu, pv, z_fl + 0.01, z_rod - 0.015, 0.038, 0.032, 10, "Mat_Charcoal_Fabric")
            # Brass curtain ring connecting pleat top directly onto rod (0 floating!)
            g.add_cyl(pu, v_rod, z_rod - 0.025, z_rod + 0.022, 0.022, 0.022, 8, "Mat_Brass_Warm")
        # Flanking 2-pleat soft sheer silver-linen inner folds
        for side in (-1.0, 1.0):
            for s_k in range(2):
                pu = du + side * (0.23 + s_k * 0.06)
                pv = v_rod + 0.02 + (0.020 if s_k % 2 == 0 else -0.018)
                g.add_cyl(pu, pv, z_fl + 0.01, z_rod - 0.015, 0.028, 0.024, 8, "Mat_Silver_Linen")


def _add_communal_bathroom(g: GeomBuilder, g_light: GeomBuilder, z_fl: float, z_cl: float, lvl: int) -> None:
    """Museum-grade 3F/4F Communal Sorority Bathroom (R01-F07): 4 TRUE hollow undermount porcelain basins, Shaker vanity,
    hardware toilet stalls, & 3 tiled walk-in showers cleanly clear of NW frosted windows!"""
    # 1. DETAILED SHAKER CABINET VANITY WITH 4 TRUE HOLLOW RECESSED PORCELAIN SINKS (U=1.24..4.88, V=17.62..18.24)
    sink_us = (1.72, 2.62, 3.52, 4.42)
    # Recessed dark-oak toe-kick (z_fl..z_fl+0.10) + lower cabinet body (z_fl+0.10..z_fl+0.64)
    g.add_box(1.26, 4.86, 17.62, 18.14, z_fl, z_fl + 0.10, "Mat_Walnut_Dark")
    g.add_box(1.24, 4.88, 17.62, 18.20, z_fl + 0.10, z_fl + 0.64, "Mat_Millwork_White")
    # Upper vanity apron strictly OUTSIDE the 4 hollow recessed sink cavities (z_fl+0.64..z_fl+0.84)
    sink_holes = [(su - 0.22, su + 0.22, 17.78, 18.14) for su in sink_us]
    for ru0, ru1, rv0, rv1 in subtract_holes([(1.24, 4.88, 17.62, 18.20)], sink_holes):
        g.add_box(ru0, ru1, rv0, rv1, z_fl + 0.64, z_fl + 0.84, "Mat_Millwork_White")
    # 8 framed Shaker cabinet doors along front face (V=18.20..18.22) w/ dark-bronze pulls!
    door_w = (4.84 - 1.28) / 8.0
    for k in range(8):
        du0 = 1.28 + k * door_w + 0.008
        du1 = 1.28 + (k + 1) * door_w - 0.008
        g.add_box(du0, du1, 18.20, 18.22, z_fl + 0.13, z_fl + 0.81, "Mat_Millwork_White")
        g.add_box(du0 + 0.045, du1 - 0.045, 18.22, 18.228, z_fl + 0.18, z_fl + 0.76, "Mat_Plaster_Cream")
        pu = du1 - 0.04 if k % 2 == 0 else du0 + 0.04
        g.add_box(pu - 0.008, pu + 0.008, 18.22, 18.248, z_fl + 0.56, z_fl + 0.72, "Mat_Bronze_Aluminum")
    # Carrara marble countertop with 4 TRUE rectangular cutout holes + backsplash lip!
    for ru0, ru1, rv0, rv1 in subtract_holes([(1.22, 4.90, 17.62, 18.26)], sink_holes):
        g.add_box(ru0, ru1, rv0, rv1, z_fl + 0.84, z_fl + 0.89, "Mat_Marble_Carrara")
    g.add_box(1.22, 4.90, 17.58, 17.62, z_fl + 0.89, z_fl + 1.00, "Mat_Marble_Carrara")
    # 4 TRUE HOLLOW RECESSED UNDERMOUNT PORCELAIN BASINS + chrome drains + curved faucets + hot/cold handles + soap pumps!
    for su in sink_us:
        # Hollow basin walls (front/back/left/right) + recessed basin bottom at z_fl+0.64..0.67
        g.add_box(su - 0.22, su + 0.22, 17.78, 18.14, z_fl + 0.64, z_fl + 0.675, "Mat_Porcelain_White")
        g.add_box(su - 0.22, su - 0.19, 17.78, 18.14, z_fl + 0.675, z_fl + 0.84, "Mat_Porcelain_White")
        g.add_box(su + 0.19, su + 0.22, 17.78, 18.14, z_fl + 0.675, z_fl + 0.84, "Mat_Porcelain_White")
        g.add_box(su - 0.19, su + 0.19, 17.78, 17.81, z_fl + 0.675, z_fl + 0.84, "Mat_Porcelain_White")
        g.add_box(su - 0.19, su + 0.19, 18.11, 18.14, z_fl + 0.675, z_fl + 0.84, "Mat_Porcelain_White")
        # Chrome strainer drain disc at bottom of hollow basin
        g.add_cyl(su, 17.96, z_fl + 0.675, z_fl + 0.684, 0.032, 0.032, 12, "Mat_Stainless_Steel")
        # Curved chrome gooseneck faucet + hot/cold lever handles + brass soap dispenser
        g.add_cyl(su, 17.69, z_fl + 0.89, z_fl + 1.07, 0.015, 0.014, 10, "Mat_Stainless_Steel")
        g.add_cyl_v(su, 17.69, 17.86, z_fl + 1.07, 0.013, 0.012, 10, "Mat_Stainless_Steel")
        g.add_cyl(su, 17.86, z_fl + 1.01, z_fl + 1.07, 0.012, 0.012, 10, "Mat_Stainless_Steel")
        for hs in (-0.09, 0.09):
            g.add_cyl(su + hs, 17.69, z_fl + 0.89, z_fl + 0.94, 0.016, 0.014, 8, "Mat_Stainless_Steel")
            g.add_box(su + hs - 0.01, su + hs + 0.01, 17.69, 17.75, z_fl + 0.93, z_fl + 0.945, "Mat_Stainless_Steel")
        # Brushed-brass soap dispenser bottle beside each sink
        g.add_cyl(su + 0.30, 17.74, z_fl + 0.89, z_fl + 1.01, 0.032, 0.028, 10, "Mat_Brass_Warm")
        g.add_cyl(su + 0.30, 17.74, z_fl + 1.01, z_fl + 1.05, 0.008, 0.008, 8, "Mat_Stainless_Steel")

    # Backlit dark-bronze framed vanity mirror + 4 warm brass vanity sconces anchored flush on south wall (V=17.57)!
    g.add_box(1.30, 4.82, 17.57, 17.60, z_fl + 1.14, z_fl + 2.06, "Mat_Mirror_Chrome")
    g.add_box(1.26, 4.86, 17.57, 17.62, z_fl + 2.06, z_fl + 2.10, "Mat_Bronze_Aluminum")
    g.add_box(1.26, 4.86, 17.57, 17.62, z_fl + 1.10, z_fl + 1.14, "Mat_Bronze_Aluminum")
    g.add_box(1.26, 1.30, 17.57, 17.62, z_fl + 1.14, z_fl + 2.06, "Mat_Bronze_Aluminum")
    g.add_box(4.82, 4.86, 17.57, 17.62, z_fl + 1.14, z_fl + 2.06, "Mat_Bronze_Aluminum")
    for mu in (1.42, 4.70):
        g.add_box(mu - 0.02, mu + 0.02, 17.58, 17.62, z_fl + 1.00, z_fl + 1.10, "Mat_Stainless_Steel")
    for su in sink_us:
        _add_wall_sconce(g_light, su, 17.57, z_fl + 2.24, "+V")

    # Wall-mounted brushed-stainless paper-towel dispenser & floor trash receptacle on east wall (U=5.03)
    g.add_box_z_split(4.88, 5.03, 18.55, 18.92, z_fl + 1.22, z_fl + 1.66, (z_fl + 1.26, z_fl + 1.44), "Mat_Stainless_Steel")
    g.add_box(4.86, 4.88, 18.60, 18.87, z_fl + 1.24, z_fl + 1.28, "Mat_Bronze_Aluminum")
    g.add_box(4.66, 4.98, 18.52, 18.96, z_fl, z_fl + 0.64, "Mat_Stainless_Steel")
    g.add_box(4.70, 4.94, 18.56, 18.92, z_fl + 0.64, z_fl + 0.66, "Mat_Bronze_Aluminum")

    # 2. PRIVACY TOILET STALLS WITH CONTINUOUS OVERHEAD HEADRAIL, ADA UNDERCUT, HARDWARE & SCULPTED TOILETS!
    # Continuous brushed-stainless anti-grip overhead headrail tying all 4 pilasters cleanly together
    g.add_box(0.175, 3.585, 22.10, 22.16, z_fl + 2.02, z_fl + 2.07, "Mat_Stainless_Steel")
    for k in range(4):
        pu = 0.20 + k * 1.12
        g.add_box_z_split(pu - 0.025, pu + 0.025, 22.10, 23.51, z_fl + 0.26, z_fl + 2.02, (z_fl + 0.68,), "Mat_Silver_Linen")
        g.add_box(pu - 0.025, pu + 0.025, 22.10, 22.18, z_fl, z_fl + 0.26, "Mat_Stainless_Steel")
    for k in range(3):
        pu0 = 0.20 + k * 1.12 + 0.035
        pu1 = 0.20 + (k + 1) * 1.12 - 0.035
        # Privacy stall door with hinges, exterior pull, interior slide-latch & coat hook!
        g.add_box_z_split(pu0, pu1 - 0.14, 22.12, 22.15, z_fl + 0.28, z_fl + 1.98, (z_fl + 1.76,), "Mat_Silver_Linen")
        g.add_box(pu0 - 0.012, pu0, 22.12, 22.15, z_fl + 0.52, z_fl + 0.64, "Mat_Stainless_Steel")
        g.add_box(pu0 - 0.012, pu0, 22.12, 22.15, z_fl + 1.66, z_fl + 1.78, "Mat_Stainless_Steel")
        # Exterior pull handle & interior slide-bolt latch + brass coat hook
        g.add_box(pu1 - 0.24, pu1 - 0.16, 22.09, 22.12, z_fl + 1.02, z_fl + 1.12, "Mat_Stainless_Steel")
        g.add_box(pu1 - 0.24, pu1 - 0.14, 22.15, 22.18, z_fl + 1.04, z_fl + 1.10, "Mat_Stainless_Steel")
        g.add_cyl_v(0.5 * (pu0 + pu1 - 0.14), 22.15, 22.21, z_fl + 1.76, 0.012, 0.010, 8, "Mat_Brass_Warm")
        # Sculpted porcelain toilet (tapered pedestal, contoured oval bowl, seat ring, cistern tank + chrome flush lever!)
        cu = 0.76 + k * 1.12
        g.add_cyl(cu, 22.92, z_fl, z_fl + 0.24, 0.14, 0.16, 14, "Mat_Porcelain_White")
        g.add_cyl(cu, 22.92, z_fl + 0.24, z_fl + 0.41, 0.16, 0.20, 16, "Mat_Porcelain_White")
        g.add_box(cu - 0.16, cu + 0.16, 23.06, 23.48, z_fl + 0.24, z_fl + 0.41, "Mat_Porcelain_White")
        g.add_cyl(cu, 22.92, z_fl + 0.41, z_fl + 0.435, 0.19, 0.19, 16, "Mat_Millwork_White")
        g.add_box(cu - 0.22, cu + 0.22, 23.22, 23.48, z_fl + 0.41, z_fl + 0.84, "Mat_Porcelain_White")
        g.add_box(cu - 0.235, cu + 0.235, 23.20, 23.50, z_fl + 0.84, z_fl + 0.87, "Mat_Porcelain_White")
        g.add_box(cu - 0.26, cu - 0.22, 23.24, 23.27, z_fl + 0.76, z_fl + 0.78, "Mat_Stainless_Steel")
        # Wall-mounted toilet paper dispenser on left partition
        g.add_box(0.225 + k * 1.12, 0.305 + k * 1.12, 22.64, 22.82, z_fl + 0.62, z_fl + 0.74, "Mat_Stainless_Steel")

    # 3. THREE TILED WALK-IN SHOWERS STRICTLY CLEAR OF NW FROSTED WINDOWS (19.16..20.04 & 20.36..21.24)!
    # Dividers at V = 18.25, 19.08, 20.20, 21.32 -> 8 cm margin on BOTH sides of EVERY frosted window!
    sh_vs = [18.25, 19.08, 20.20, 21.32]
    for pv in sh_vs:
        g.add_box_z_split(0.00, 1.16, pv - 0.03, pv + 0.03, z_fl, z_fl + 2.18, (z_fl + 1.255,), "Mat_Tile_Bathroom")
    for k in range(3):
        va, vb = sh_vs[k] + 0.03, sh_vs[k + 1] - 0.03
        vc = 0.5 * (va + vb)
        # Tiled curb + frosted glass door w/ chrome hinges & pull handle + chrome shower riser, mixing valve & rain head!
        g.add_box(1.11, 1.19, va, vb, z_fl, z_fl + 0.08, "Mat_Tile_Bathroom")
        g.add_box_z_split(1.13, 1.17, va + 0.02, vb - 0.02, z_fl + 0.08, z_fl + 2.08, (z_fl + 1.10,), "Mat_Glass_Frosted")
        g.add_box(1.13, 1.17, va, va + 0.02, z_fl + 0.42, z_fl + 0.52, "Mat_Stainless_Steel")
        g.add_box(1.13, 1.17, va, va + 0.02, z_fl + 1.66, z_fl + 1.76, "Mat_Stainless_Steel")
        g.add_box(1.17, 1.21, vb - 0.14, vb - 0.11, z_fl + 0.96, z_fl + 1.24, "Mat_Stainless_Steel")
        # Vertical chrome shower riser pipe, mixing valve handle, marble soap shelf & rain showerhead on south divider wall
        pv_w = va
        g.add_box(0.32, 0.36, pv_w, pv_w + 0.035, z_fl, z_fl + 2.12, "Mat_Stainless_Steel")
        g.add_cyl_v(0.34, pv_w + 0.035, pv_w + 0.09, z_fl + 1.12, 0.055, 0.055, 12, "Mat_Stainless_Steel")
        g.add_box(0.32, 0.36, pv_w + 0.035, pv_w + 0.24, z_fl + 2.08, z_fl + 2.12, "Mat_Stainless_Steel")
        g.add_cyl(0.34, pv_w + 0.22, z_fl + 2.01, z_fl + 2.08, 0.085, 0.038, 14, "Mat_Stainless_Steel")
        g.add_box(0.56, 0.92, pv_w, pv_w + 0.12, z_fl + 1.24, z_fl + 1.27, "Mat_Marble_Carrara")

    _add_flush_light(g_light, 2.85, 20.30, z_cl, power=145.0, name=f"L{lvl}_Bath")


# =============================================================================
# 7. COMPLETE 4-LEVEL ROOM FURNISHING & LIGHTING PROGRAM
# =============================================================================


def build_interiors(
    g_furn: GeomBuilder,
    g_art: GeomBuilder,
    g_light: GeomBuilder,
) -> None:
    """Furnish & light EVERY single room, corridor, stairwell & alcove across all 4 levels (0 dead voids!)."""

    # ------------------------------------------------------------------
    # LEVEL 1 (Z1_FL = 0.08 .. Z1_CL = 3.18)
    # ------------------------------------------------------------------
    zfl, zcl = Z1_FL, Z1_CL

    # 1A. FORMAL CHAPTER DINING HALL (U=6.90..23.60, V=24.50..30.50)
    # 6 dressed white/bordeaux banquet tables + 36 spindle-back chairs + full porcelain place settings & floral centerpieces!
    for row_v in (26.25, 28.80):
        for col_u in (10.20, 15.20, 20.20):
            _add_table(g_furn, col_u, row_v, zfl, 2.70, 1.04, 0.76, "Mat_Cream_Velvet", "Mat_Walnut_Dark", runner_mat="Mat_Bordeaux_Velvet")
            _add_dining_place_settings(g_furn, col_u, row_v, zfl + 0.76)
            for su in (-0.84, 0.0, 0.84):
                _add_chair(g_furn, col_u + su, row_v - 0.78, zfl, "+V", "Mat_Walnut_Dark", "Mat_Bordeaux_Velvet")
                _add_chair(g_furn, col_u + su, row_v + 0.78, zfl, "-V", "Mat_Walnut_Dark", "Mat_Bordeaux_Velvet")
    # Walnut buffet credenza along west wall (U=7.02..7.56, V=28.20..30.10) w/ serving trays & brass lamp
    g_furn.add_box(7.02, 7.56, 28.20, 30.10, zfl, zfl + 0.88, "Mat_Walnut_Dark")
    g_furn.add_box(7.00, 7.58, 28.18, 30.12, zfl + 0.88, zfl + 0.92, "Mat_Marble_Carrara")
    for tu in (28.55, 29.15, 29.75):
        g_furn.add_cyl(7.29, tu, zfl + 0.92, zfl + 0.95, 0.16, 0.17, 14, "Mat_Stainless_Steel")
    for cu in (10.20, 15.20, 20.20):
        _add_chandelier(g_light, cu, 27.52, zcl, drop=0.66, r=0.40, power=160.0, name=f"L1_Din_{int(cu)}")
    _add_framed_art(g_art, 14.20, 24.472, zfl + 1.68, 1.45, 1.05, "+V", "Mat_Art_Elevation")
    _add_framed_art(g_art, 23.928, 27.50, zfl + 1.68, 1.35, 1.00, "-U", "Mat_Art_Crest")

    # 1B. MUSEUM-GRADE COMMERCIAL CHAPTER KITCHEN & SERVING PANTRY (R01-F06!)
    # Open commercial stainless prep island w/ tubular steel legs, undershelf + sheet pan stack, butcher block + knife, & detailed stockpot!
    for lu in (2.48, 4.32):
        for lv in (20.18, 21.02):
            g_furn.add_cyl(lu, lv, zfl, zfl + 0.22, 0.028, 0.028, 10, "Mat_Stainless_Steel")
            g_furn.add_cyl(lu, lv, zfl + 0.26, zfl + 0.84, 0.028, 0.028, 10, "Mat_Stainless_Steel")
    g_furn.add_box(2.42, 4.38, 20.12, 21.08, zfl + 0.22, zfl + 0.26, "Mat_Stainless_Steel")
    # Stack of 4 commercial stainless sheet pans + mixing bowls on lower shelf
    for sp_i in range(4):
        g_furn.add_box(2.65, 3.25, 20.28, 20.92, zfl + 0.26 + sp_i * 0.026, zfl + 0.282 + sp_i * 0.026, "Mat_Brushed_Aluminum")
    g_furn.add_cyl(3.84, 20.60, zfl + 0.26, zfl + 0.42, 0.14, 0.19, 14, "Mat_Stainless_Steel")
    g_furn.add_box(2.40, 4.40, 20.10, 21.10, zfl + 0.84, zfl + 0.90, "Mat_Stainless_Steel")
    # Heavy end-grain oak butcher block + chef's knife + stainless mixing bowl
    g_furn.add_box(2.58, 3.26, 20.28, 20.92, zfl + 0.90, zfl + 0.955, "Mat_Oak_Honey")
    g_furn.add_box(2.84, 2.96, 20.52, 20.555, zfl + 0.955, zfl + 0.980, "Mat_Walnut_Dark")
    g_furn.add_box(2.96, 3.16, 20.525, 20.550, zfl + 0.955, zfl + 0.964, "Mat_Stainless_Steel")
    g_furn.add_cyl(3.48, 20.42, zfl + 0.90, zfl + 1.03, 0.10, 0.15, 14, "Mat_Stainless_Steel")
    # Detailed Commercial Stockpot (rolled rim, twin looped side handles, domed lid + top loop handle!)
    g_furn.add_cyl(3.96, 20.62, zfl + 0.90, zfl + 1.15, 0.165, 0.165, 18, "Mat_Stainless_Steel")
    g_furn.add_cyl(3.96, 20.62, zfl + 1.15, zfl + 1.175, 0.180, 0.180, 18, "Mat_Brushed_Aluminum")
    g_furn.add_cyl(3.96, 20.62, zfl + 1.175, zfl + 1.21, 0.172, 0.08, 16, "Mat_Stainless_Steel")
    g_furn.add_box(3.92, 4.00, 20.605, 20.635, zfl + 1.21, zfl + 1.245, "Mat_Bronze_Aluminum")
    for hs in (-1.0, 1.0):
        g_furn.add_box(3.96 + hs * 0.165, 3.96 + hs * 0.215, 20.58, 20.66, zfl + 1.06, zfl + 1.095, "Mat_Brushed_Aluminum")

    # West Commercial Stainless Double-Basin Sink Table (TRUE HOLLOW RECESSED BASINS + tubular legs + pre-rinse sprayer!)
    for lu in (0.12, 0.72):
        for lv in (18.48, 19.65, 21.05, 22.25):
            g_furn.add_cyl(lu, lv, zfl, zfl + 0.20, 0.025, 0.025, 10, "Mat_Stainless_Steel")
            g_furn.add_cyl(lu, lv, zfl + 0.24, zfl + 0.84, 0.025, 0.025, 10, "Mat_Stainless_Steel")
    g_furn.add_box(0.08, 0.76, 18.44, 22.30, zfl + 0.20, zfl + 0.24, "Mat_Stainless_Steel")
    # Counter deck (zfl+0.84..0.90) with 2 TRUE hollow sink basin cutouts (19.65..20.25 & 20.45..21.05)!
    k_sinks = [(0.16, 0.70, 19.65, 20.25), (0.16, 0.70, 20.45, 21.05)]
    for ru0, ru1, rv0, rv1 in subtract_holes([(0.04, 0.80, 18.40, 22.35)], k_sinks):
        g_furn.add_box(ru0, ru1, rv0, rv1, zfl + 0.84, zfl + 0.90, "Mat_Stainless_Steel")
    # Stainless backsplash lip along west wall (strictly below NW window sill Z1_FL+0.52? Window is 0.52..2.90, counter is 0.90; keep backsplash 0.90..1.02 only outside window V=19.15..21.65 or keep low 4 cm curb!)
    g_furn.add_box(0.04, 0.08, 18.40, 19.12, zfl + 0.90, zfl + 1.06, "Mat_Stainless_Steel")
    g_furn.add_box(0.04, 0.08, 21.68, 22.35, zfl + 0.90, zfl + 1.06, "Mat_Stainless_Steel")
    # 2 TRUE HOLLOW RECESSED STAINLESS SINK BASINS (depth 26 cm, zfl+0.58..0.84) + drain strainers!
    for _, _, sv0, sv1 in k_sinks:
        g_furn.add_box(0.16, 0.70, sv0, sv1, zfl + 0.58, zfl + 0.61, "Mat_Stainless_Steel")
        g_furn.add_box(0.16, 0.19, sv0, sv1, zfl + 0.61, zfl + 0.84, "Mat_Stainless_Steel")
        g_furn.add_box(0.67, 0.70, sv0, sv1, zfl + 0.61, zfl + 0.84, "Mat_Stainless_Steel")
        g_furn.add_box(0.19, 0.67, sv0, sv0 + 0.03, zfl + 0.61, zfl + 0.84, "Mat_Stainless_Steel")
        g_furn.add_box(0.19, 0.67, sv1 - 0.03, sv1, zfl + 0.61, zfl + 0.84, "Mat_Stainless_Steel")
        g_furn.add_cyl(0.43, 0.5 * (sv0 + sv1), zfl + 0.61, zfl + 0.62, 0.045, 0.045, 12, "Mat_Bronze_Aluminum")
    # Tall commercial coiled pre-rinse gooseneck faucet + hot/cold wrist-blade levers between the two basins!
    g_furn.add_cyl(0.10, 20.35, zfl + 0.90, zfl + 1.46, 0.018, 0.016, 10, "Mat_Stainless_Steel")
    for sp_z in range(6):
        g_furn.add_cyl(0.10, 20.35, zfl + 1.12 + sp_z * 0.045, zfl + 1.145 + sp_z * 0.045, 0.028, 0.028, 10, "Mat_Brushed_Aluminum")
    g_furn.add_cyl_u(0.10, 0.38, 20.35, zfl + 1.46, 0.014, 0.014, 10, "Mat_Stainless_Steel")
    g_furn.add_cyl(0.38, 20.35, zfl + 1.24, zfl + 1.46, 0.022, 0.014, 10, "Mat_Bronze_Aluminum")
    for hs in (-0.09, 0.09):
        g_furn.add_cyl(0.10, 20.35 + hs, zfl + 0.90, zfl + 0.96, 0.015, 0.015, 8, "Mat_Stainless_Steel")
        g_furn.add_box(0.10, 0.17, 20.35 + hs - 0.01, 20.35 + hs + 0.01, zfl + 0.945, zfl + 0.96, "Mat_Stainless_Steel")

    # Museum-Grade Commercial 6-Burner Wolf-Style Range + Backsplash High-Shelf + Recessed Baffle-Filter Exhaust Hood!
    # Seated flush against south partition face V=17.95 (0 floating!)
    for lu in (1.68, 2.60, 3.52):
        for lv in (18.02, 18.70):
            g_furn.add_cyl(lu, lv, zfl, zfl + 0.14, 0.028, 0.028, 10, "Mat_Stainless_Steel")
    # Main insulated range chassis (split cleanly along oven/manifold seams -> 0 floating!)
    g_furn.add_box_z_split(1.60, 3.60, 17.95, 18.72, zfl + 0.14, zfl + 0.90, (zfl + 0.42, zfl + 0.60, zfl + 0.785), "Mat_Stainless_Steel")
    # Dual Recessed Stainless Oven Doors (1.66..2.54 & 2.66..3.54) + heavy tubular bar handles + standoffs!
    for od0, od1 in [(1.66, 2.54), (2.66, 3.54)]:
        g_furn.add_box_z_split(od0, od1, 18.72, 18.76, zfl + 0.18, zfl + 0.66, (zfl + 0.60,), "Mat_Brushed_Aluminum")
        g_furn.add_cyl_u(od0 + 0.08, od1 - 0.08, 18.81, zfl + 0.60, 0.015, 0.015, 10, "Mat_Stainless_Steel")
        for hu in (od0 + 0.12, od1 - 0.12):
            g_furn.add_cyl_v(hu, 18.76, 18.81, zfl + 0.60, 0.011, 0.011, 8, "Mat_Stainless_Steel")
    # Recessed dark stainless control fascia + 6 signature red commercial burner knobs + 2 chrome oven thermostat dials!
    g_furn.add_box_z_split(1.62, 3.58, 18.72, 18.75, zfl + 0.70, zfl + 0.87, (zfl + 0.785,), "Mat_Bronze_Aluminum")
    for k_i in range(6):
        ku = 1.78 + k_i * 0.28
        g_furn.add_cyl_v(ku, 18.75, 18.795, zfl + 0.785, 0.032, 0.028, 12, "Mat_Red_Knob")
    for du in (3.30, 3.46):
        g_furn.add_cyl_v(du, 18.75, 18.79, zfl + 0.785, 0.026, 0.024, 12, "Mat_Stainless_Steel")
    # 6 Open-Grid Cast-Iron Spider Grates + Central Brass Burner Caps resting on dark drip pan!
    g_furn.add_box(1.64, 3.56, 18.02, 18.70, zfl + 0.90, zfl + 0.915, "Mat_Bronze_Aluminum")
    for bu in (1.95, 2.60, 3.25):
        for bv in (18.20, 18.52):
            # Open-frame spider grate (outer rim + crossed iron ribs + brass burner cap — NOT solid blocks!)
            g_furn.add_box(bu - 0.22, bu + 0.22, bv - 0.13, bv - 0.105, zfl + 0.915, zfl + 0.945, "Mat_Wrought_Iron")
            g_furn.add_box(bu - 0.22, bu + 0.22, bv + 0.105, bv + 0.13, zfl + 0.915, zfl + 0.945, "Mat_Wrought_Iron")
            g_furn.add_box(bu - 0.22, bu - 0.195, bv - 0.105, bv + 0.105, zfl + 0.915, zfl + 0.945, "Mat_Wrought_Iron")
            g_furn.add_box(bu + 0.195, bu + 0.22, bv - 0.105, bv + 0.105, zfl + 0.915, zfl + 0.945, "Mat_Wrought_Iron")
            g_furn.add_box(bu - 0.195, bu + 0.195, bv - 0.012, bv + 0.012, zfl + 0.922, zfl + 0.945, "Mat_Wrought_Iron")
            g_furn.add_box(bu - 0.012, bu + 0.012, bv - 0.105, bv + 0.105, zfl + 0.922, zfl + 0.945, "Mat_Wrought_Iron")
            g_furn.add_cyl(bu, bv, zfl + 0.915, zfl + 0.938, 0.055, 0.055, 12, "Mat_Brass_Warm")
    # Full stainless backsplash + projecting commercial high warming shelf (connects range cleanly up to hood -> 0 floating!)
    g_furn.add_box(1.56, 3.64, 17.95, 17.99, zfl + 0.90, zfl + 2.05, "Mat_Stainless_Steel")
    g_furn.add_box(1.60, 3.60, 17.99, 18.28, zfl + 1.48, zfl + 1.52, "Mat_Stainless_Steel")
    for bu in (1.72, 2.60, 3.48):
        g_furn.add_box(bu - 0.018, bu + 0.018, 17.99, 18.24, zfl + 1.38, zfl + 1.48, "Mat_Brushed_Aluminum")
    # Recessed Hollow Commercial Stainless Exhaust Hood w/ 6 Angled Baffle Grease Filters & 2 Work Lights!
    g_furn.add_box(1.48, 3.72, 17.95, 18.88, zfl + 2.38, zfl + 2.52, "Mat_Stainless_Steel")  # top plenum
    g_furn.add_box(1.48, 3.72, 18.82, 18.88, zfl + 2.05, zfl + 2.38, "Mat_Stainless_Steel")  # front skirt
    g_furn.add_box(1.48, 1.54, 17.95, 18.82, zfl + 2.05, zfl + 2.38, "Mat_Stainless_Steel")  # left skirt
    g_furn.add_box(3.66, 3.72, 17.95, 18.82, zfl + 2.05, zfl + 2.38, "Mat_Stainless_Steel")  # right skirt
    g_furn.add_box(1.54, 3.66, 17.95, 18.02, zfl + 2.05, zfl + 2.38, "Mat_Stainless_Steel")  # back skirt
    # 6 Angled Stainless Baffle Grease Filters + 2 Glowing Hood Work Lights recessed inside hood canopy!
    for bf_i in range(6):
        bu0 = 1.60 + bf_i * 0.34
        g_furn.add_sloped_beam_v(bu0, bu0 + 0.30, 18.02, zfl + 2.07, 18.38, zfl + 2.34, 0.035, "Mat_Brushed_Aluminum")
    for lu in (2.10, 3.10):
        g_furn.add_cyl(lu, 18.62, zfl + 2.35, zfl + 2.38, 0.075, 0.075, 12, "Mat_Lamp_Emissive")
    # Exhaust duct flue seated cleanly clear of south wall crown molding (V=17.992..18.56) up to ceiling zcl
    g_furn.add_box(2.15, 3.05, 17.992, 18.56, zfl + 2.52, zcl, "Mat_Stainless_Steel")

    # Twin Commercial Stainless Reach-In Coolers w/ compressor grilles, gasketed doors, handles & digital readouts!
    for ru0, ru1 in [(0.30, 1.48), (1.60, 2.78)]:
        g_furn.add_box_z_split(ru0, ru1, 22.74, 23.48, zfl, zfl + 2.14, (zfl + 1.20, zfl + 2.02), "Mat_Stainless_Steel")
        # Lower louvered compressor grille
        g_furn.add_box(ru0 + 0.04, ru1 - 0.04, 22.71, 22.74, zfl + 0.06, zfl + 0.28, "Mat_Bronze_Aluminum")
        # Twin distinct stainless doors with black perimeter gasket frames + vertical brushed handles + digital temp display
        rmid = 0.5 * (ru0 + ru1)
        for da, db in [(ru0 + 0.03, rmid - 0.015), (rmid + 0.015, ru1 - 0.03)]:
            g_furn.add_box_z_split(da, db, 22.71, 22.74, zfl + 0.32, zfl + 1.94, (zfl + 0.98, zfl + 1.20, zfl + 1.42), "Mat_Brushed_Aluminum")
        for hs in (-0.08, 0.08):
            g_furn.add_cyl(rmid + hs, 22.68, zfl + 0.92, zfl + 1.48, 0.014, 0.014, 10, "Mat_Stainless_Steel")
            for hz in (0.98, 1.42):
                g_furn.add_box(rmid + hs - 0.012, rmid + hs + 0.012, 22.68, 22.71, zfl + hz - 0.012, zfl + hz + 0.012, "Mat_Stainless_Steel")
        g_furn.add_box_z_split(rmid - 0.09, rmid + 0.09, 22.72, 22.74, zfl + 1.99, zfl + 2.06, (zfl + 2.025,), "Mat_Bronze_Aluminum")
        g_furn.add_box(rmid - 0.05, rmid + 0.05, 22.71, 22.72, zfl + 2.005, zfl + 2.045, "Mat_Lamp_Emissive")

    # Serving pantry counter + commercial wall pot/plate shelf above (U=4.64..5.48, V=25.00..29.80)
    g_furn.add_box(4.74, 5.48, 25.00, 29.80, zfl, zfl + 0.90, "Mat_Stainless_Steel")
    g_furn.add_box(4.64, 5.08, 25.80, 29.20, zfl + 1.56, zfl + 1.60, "Mat_Stainless_Steel")
    for bv in (26.05, 27.50, 28.95):
        g_furn.add_box(4.64, 5.04, bv - 0.016, bv + 0.016, zfl + 1.46, zfl + 1.56, "Mat_Brushed_Aluminum")
    for pv in (26.35, 26.85, 27.35, 28.15, 28.65):
        g_furn.add_cyl(4.86, pv, zfl + 1.60, zfl + 1.72, 0.13, 0.13, 14, "Mat_Porcelain_White")
    _add_flush_light(g_light, 3.20, 20.80, zcl, power=145.0, name="L1_Kitchen")
    _add_flush_light(g_light, 5.75, 27.40, zcl, power=110.0, name="L1_Pantry")

    # 1C. CHAPTER ROOM / CASUAL RECREATION LOUNGE (U=0.05..11.95, V=4.36..12.70)
    _add_rug(g_furn, 1.60, 10.40, 5.40, 11.40, zfl, "Mat_Carpet_Cream")
    zr = zfl + RUG_T
    _add_sofa(g_furn, 6.00, 9.80, zr, "-V", length=2.80, depth=0.90, mat_uphol="Mat_Charcoal_Fabric", mat_pillow="Mat_Bordeaux_Velvet")
    _add_sofa(g_furn, 2.50, 7.60, zr, "+U", length=2.40, depth=0.90, mat_uphol="Mat_Charcoal_Fabric", mat_pillow="Mat_Silver_Linen")
    _add_sofa(g_furn, 9.50, 7.60, zr, "-U", length=2.40, depth=0.90, mat_uphol="Mat_Charcoal_Fabric", mat_pillow="Mat_Bordeaux_Velvet")
    _add_table(g_furn, 6.00, 7.60, zr, 1.90, 0.96, 0.44, "Mat_Oak_Honey", "Mat_Wrought_Iron")
    # Walnut media console & podium cleanly placed on SOLID weathered brick spans (ZERO doorway blockage!)
    g_furn.add_box(1.80, 4.40, 4.46, 5.00, zfl, zfl + 0.72, "Mat_Walnut_Dark")
    g_furn.add_box(7.10, 7.75, 4.66, 5.20, zfl, zfl + 1.14, "Mat_Oak_Honey")
    # Heritage Composites & Bordeaux Monogram mounted 2 mm FLUSH on SOLID brick wall bays!
    _add_framed_art(g_art, 3.10, 4.332, zfl + 1.72, 1.40, 1.00, "+V", "Mat_Art_Monogram", "Mat_Brass_Warm")
    _add_framed_art(g_art, 7.45, 4.332, zfl + 1.72, 1.32, 0.96, "+V", "Mat_Art_Comp1966", "Mat_Walnut_Dark")
    _add_framed_art(g_art, 3.10, 12.728, zfl + 1.72, 1.32, 0.96, "-V", "Mat_Art_Comp2026", "Mat_Walnut_Dark")
    _add_flush_light(g_light, 3.20, 8.50, zcl, power=135.0, name="L1_Chap_W")
    _add_flush_light(g_light, 8.80, 8.50, zcl, power=135.0, name="L1_Chap_E")

    # 1D. LAUNDRY ROOM (U=0.05..5.00, V=12.90..17.78) & 1F RESTROOM / EXEC WORKROOM (U=7.10..11.95, V=12.90..17.78)
    for k in range(4):
        lv = 13.45 + k * 0.94
        g_furn.add_box_z_split(0.08, 0.84, lv - 0.38, lv + 0.38, zfl, zfl + 1.84, (zfl + 0.53, zfl + 0.92, zfl + 1.41), "Mat_HVAC_White")
        g_furn.add_box(0.84, 0.87, lv - 0.24, lv + 0.24, zfl + 0.30, zfl + 0.76, "Mat_Glass_Arch")
        g_furn.add_box(0.84, 0.87, lv - 0.24, lv + 0.24, zfl + 1.18, zfl + 1.64, "Mat_Glass_Arch")
    _add_table(g_furn, 3.10, 15.40, zfl, 1.40, 0.82, 0.86, "Mat_Marble_Carrara", "Mat_Millwork_White")
    _add_flush_light(g_light, 2.60, 15.35, zcl, power=110.0, name="L1_Laundry")
    # 1F Workroom / Restroom
    _add_desk_set(g_furn, 9.60, 14.00, zfl, "+V")
    g_furn.add_box(7.30, 9.20, 17.16, 17.72, zfl, zfl + 0.86, "Mat_Millwork_White")
    g_furn.add_box(7.28, 9.22, 17.14, 17.74, zfl + 0.86, zfl + 0.90, "Mat_Marble_Carrara")
    _add_flush_light(g_light, 9.60, 15.40, zcl, power=110.0, name="L1_Work")

    # 1E. MAIN SE GROUND ENTRY VESTIBULE & L1 LOBBY (U=16.60..27.70, V=18.95..24.30)
    # Dressed marble welcome console (brass lamp, floral urn vase & guestbook) + flush Alpha Phi Crest!
    _add_rug(g_furn, 24.40, 27.30, 20.60, 23.60, zfl, "Mat_Carpet_Bordeaux")
    _add_table(g_furn, 26.55, 24.08, zfl, 1.48, 0.44, 0.82, "Mat_Marble_Carrara", "Mat_Brass_Warm")
    # Dressed console accessories: brass lamp (left), ceramic/brass floral urn (center), leather guestbook (right)
    g_furn.add_cyl(26.02, 24.08, zfl + 0.82, zfl + 0.85, 0.085, 0.080, 12, "Mat_Brass_Warm")
    g_furn.add_cyl(26.02, 24.08, zfl + 0.85, zfl + 1.12, 0.022, 0.018, 10, "Mat_Brass_Warm")
    g_furn.add_cyl(26.02, 24.08, zfl + 1.12, zfl + 1.32, 0.14, 0.10, 14, "Mat_Lamp_Emissive")
    g_furn.add_cyl(26.55, 24.08, zfl + 0.82, zfl + 1.04, 0.075, 0.105, 14, "Mat_Porcelain_White")
    g_furn.add_sphere(26.55, 24.08, zfl + 1.10, 0.14, 0.12, 0.09, 10, 6, "Mat_Shrub_Foliage")
    for fi in (-0.06, 0.0, 0.06):
        g_furn.add_sphere(26.55 + fi, 24.08 + (0.03 if fi == 0 else -0.02), zfl + 1.16, 0.048, 0.045, 0.042, 8, 6, "Mat_Hydrangea_Blossom")
    g_furn.add_box(26.86, 27.16, 23.96, 24.18, zfl + 0.82, zfl + 0.855, "Mat_Bordeaux_Velvet")
    _add_framed_art(g_art, 26.55, 24.478, zfl + 1.68, 1.24, 0.92, "-V", "Mat_Art_Crest", "Mat_Brass_Warm")
    _add_chandelier(g_light, 25.90, 21.80, zcl, drop=0.58, r=0.36, power=145.0, name="L1_SE_Entry")
    # Lobby seating & corridor lighting
    _add_sofa(g_furn, 20.20, 19.30, zfl, "+V", length=2.20, depth=0.84, mat_uphol="Mat_Cream_Velvet", mat_pillow="Mat_Bordeaux_Velvet")
    _add_table(g_furn, 20.20, 20.55, zfl, 1.20, 0.62, 0.44, "Mat_Marble_Carrara", "Mat_Brass_Warm")
    _add_flush_light(g_light, 20.20, 21.50, zcl, power=135.0, name="L1_Lobby_E")
    _add_flush_light(g_light, 9.50, 21.50, zcl, power=120.0, name="L1_Lobby_W")
    _add_flush_light(g_light, 6.05, 15.40, zcl, power=95.0, name="L1_Corr_SW")
    # SW Storage / Linen Nook (U=5.20..10.40, V=0.45..4.15) — lit & furnished so ZERO dark voids!
    _add_bookcase(g_furn, 7.80, 0.64, zfl, 2.80, 0.42, "+V")
    _add_flush_light(g_light, 7.80, 2.25, zcl, power=95.0, name="L1_SW_Nook")
    add_area_light("L1_SW_Stair", 2.70, 2.10, zcl - 0.15, 1.2, 1.2, 110.0)
    add_area_light("L1_SE_Stair", 26.00, 26.80, zcl - 0.15, 1.2, 1.2, 110.0)

    # ------------------------------------------------------------------
    # LEVEL 2 (Z2_FL = 3.48 .. Z2_CL = 6.68) — GRAND FORMAL PUBLIC LEVEL
    # ------------------------------------------------------------------
    zfl, zcl = Z2_FL, Z2_CL

    # 2A. FORMAL LIVING PARLOR & SUNROOM (U=6.90..23.60, V=24.50..30.50)
    # R01-F08: Multi-fold pleated charcoal & sheer draperies on brushed-brass rods + carved marble firebox + curved baby grand piano!
    _add_pleated_drapes(g_furn, [5.95, 10.90, 15.70, 19.90, 23.36], 30.54, zfl, zcl - 0.14)

    # West Bay: Carved Veined Carrara Marble Fireplace w/ True Deep Dark Firebox + Curved Gloss-Ebony Baby Grand Piano!
    _add_marble_fireplace(g_furn, 6.890, 29.00, zfl)
    _add_framed_art(g_art, 6.872, 29.00, zfl + 1.98, 1.30, 0.94, "+U", "Mat_Art_BellTower", "Mat_Brass_Warm")
    _add_baby_grand_piano(g_furn, g_art, 9.45, 28.40, zfl)

    # Center & East Conversation Groups: Contoured Cream Velvet & Bordeaux sofas + marble coffee tables on plush rugs!
    zr = zfl + RUG_T
    _add_rug(g_furn, 12.20, 17.60, 25.30, 29.70, zfl, "Mat_Carpet_Cream")
    _add_sofa(g_furn, 14.90, 25.95, zr, "+V", length=2.40, depth=0.88, mat_uphol="Mat_Cream_Velvet", mat_pillow="Mat_Bordeaux_Velvet")
    _add_sofa(g_furn, 14.90, 29.05, zr, "-V", length=2.40, depth=0.88, mat_uphol="Mat_Cream_Velvet", mat_pillow="Mat_Silver_Linen")
    _add_table(g_furn, 14.90, 27.50, zr, 1.50, 0.84, 0.44, "Mat_Marble_Carrara", "Mat_Brass_Warm")
    # Decorative tray & floral bowl on center marble coffee table
    g_furn.add_cyl(14.90, 27.50, zr + 0.44, zr + 0.54, 0.12, 0.16, 14, "Mat_Porcelain_White")
    g_furn.add_sphere(14.90, 27.50, zr + 0.58, 0.16, 0.14, 0.08, 10, 6, "Mat_Hydrangea_Blossom")

    _add_rug(g_furn, 18.40, 23.00, 25.30, 29.70, zfl, "Mat_Carpet_Bordeaux")
    _add_sofa(g_furn, 20.70, 25.95, zr, "+V", length=2.20, depth=0.88, mat_uphol="Mat_Bordeaux_Velvet", mat_pillow="Mat_Cream_Velvet")
    _add_sofa(g_furn, 20.70, 29.05, zr, "-V", length=2.20, depth=0.88, mat_uphol="Mat_Cream_Velvet", mat_pillow="Mat_Bordeaux_Velvet")
    _add_table(g_furn, 20.70, 27.50, zr, 1.35, 0.78, 0.44, "Mat_Oak_Honey", "Mat_Brass_Warm")

    for cu in (9.80, 14.90, 20.70):
        _add_chandelier(g_light, cu, 27.50, zcl - 0.14, drop=0.68, r=0.44, power=180.0, name=f"L2_Sun_{int(cu)}")
    _add_framed_art(g_art, 14.90, 24.472, zfl + 1.72, 1.48, 1.06, "+V", "Mat_Art_Botanical", "Mat_Brass_Warm")
    _add_framed_art(g_art, 23.928, 27.50, zfl + 1.72, 1.38, 1.00, "-U", "Mat_Art_Fairway", "Mat_Brass_Warm")
    # NW Tea / Coat Pantry (U=4.70..6.70, V=24.55..30.40) — wall behind counter cleanly drywall-furred!
    g_furn.add_box(4.74, 5.34, 25.20, 29.60, zfl, zfl + 0.90, "Mat_Millwork_White")
    g_furn.add_box(4.72, 5.36, 25.18, 29.62, zfl + 0.90, zfl + 0.94, "Mat_Marble_Carrara")
    _add_flush_light(g_light, 5.75, 27.40, zcl, power=100.0, name="L2_TeaPantry")

    # 2B. GRAND FOYER & FLOATING STAIR ATRIUM (U=7.10..17.40, V=18.55..24.30)
    _add_rug(g_furn, 8.20, 11.80, 19.60, 23.40, zfl, "Mat_Carpet_Bordeaux")
    _add_table(g_furn, 10.00, 23.95, zfl, 1.60, 0.44, 0.82, "Mat_Marble_Carrara", "Mat_Brass_Warm")
    g_furn.add_cyl(9.45, 23.95, zfl + 0.82, zfl + 0.85, 0.08, 0.08, 12, "Mat_Brass_Warm")
    g_furn.add_cyl(9.45, 23.95, zfl + 0.85, zfl + 1.12, 0.02, 0.018, 10, "Mat_Brass_Warm")
    g_furn.add_cyl(9.45, 23.95, zfl + 1.12, zfl + 1.30, 0.13, 0.09, 14, "Mat_Lamp_Emissive")
    g_furn.add_cyl(10.00, 23.95, zfl + 0.82, zfl + 1.04, 0.075, 0.10, 14, "Mat_Brass_Warm")
    g_furn.add_sphere(10.00, 23.95, zfl + 1.10, 0.13, 0.11, 0.08, 10, 6, "Mat_Hydrangea_Blossom")
    _add_framed_art(g_art, 10.00, 24.328, zfl + 1.72, 1.36, 0.98, "-V", "Mat_Art_Crest", "Mat_Brass_Warm")
    _add_chandelier(g_light, 10.00, 21.40, zcl, drop=0.68, r=0.42, power=165.0, name="L2_Foyer")
    _add_flush_light(g_light, 14.40, 23.40, zcl, power=140.0, name="L2_StairAtrium")

    # 2C. EXECUTIVE LIBRARY & STUDY PARLOR (U=17.60..23.90, V=18.55..24.30) — bookcases 65 cm clear of doorways!
    _add_rug(g_furn, 18.40, 23.10, 19.60, 23.30, zfl, "Mat_Carpet_Cream")
    _add_bookcase(g_furn, 17.84, 19.95, zfl, 1.90, 0.40, "+U")
    _add_bookcase(g_furn, 23.68, 19.95, zfl, 1.90, 0.40, "-U")
    _add_table(g_furn, 20.75, 21.45, zr, 2.60, 1.10, 0.76, "Mat_Walnut_Dark", "Mat_Walnut_Dark", runner_mat="Mat_Bordeaux_Velvet")
    for su in (-0.82, 0.0, 0.82):
        _add_chair(g_furn, 20.75 + su, 20.62, zr, "+V", "Mat_Walnut_Dark", "Mat_Leather_Cognac")
        _add_chair(g_furn, 20.75 + su, 22.28, zr, "-V", "Mat_Walnut_Dark", "Mat_Leather_Cognac")
    _add_chandelier(g_light, 20.75, 21.45, zcl, drop=0.64, r=0.38, power=155.0, name="L2_Library")

    # 2D. EXECUTIVE BOARDROOM / GOLF-COURSE STUDY (U=0.05..5.00, V=14.12..23.45)
    _add_rug(g_furn, 0.90, 4.20, 15.80, 21.80, zfl, "Mat_Carpet_Cream")
    _add_table(g_furn, 2.55, 18.80, zr, 1.30, 3.60, 0.76, "Mat_Oak_Honey", "Mat_Walnut_Dark")
    for sv in (-1.20, -0.40, 0.40, 1.20):
        _add_chair(g_furn, 1.62, 18.80 + sv, zr, "+U", "Mat_Walnut_Dark", "Mat_Cream_Velvet")
        _add_chair(g_furn, 3.48, 18.80 + sv, zr, "-U", "Mat_Walnut_Dark", "Mat_Cream_Velvet")
    _add_framed_art(g_art, 5.028, 18.60, zfl + 1.68, 1.40, 1.00, "-U", "Mat_Art_Abstract", "Mat_Brass_Warm")
    _add_flush_light(g_light, 2.55, 17.20, zcl, power=125.0, name="L2_Board_S")
    _add_flush_light(g_light, 2.55, 20.60, zcl, power=125.0, name="L2_Board_N")

    # 2E. HOUSE DIRECTOR'S PRIVATE SUITE (Sitting Room + Queen Bedroom + Private Bath)
    _add_rug(g_furn, 1.40, 5.40, 10.00, 13.45, zfl, "Mat_Carpet_Cream")
    _add_sofa(g_furn, 3.40, 12.80, zr, "-V", length=2.10, depth=0.86, mat_uphol="Mat_Cream_Velvet", mat_pillow="Mat_Blush_Linen")
    _add_table(g_furn, 3.40, 11.40, zr, 1.20, 0.65, 0.44, "Mat_Oak_Honey", "Mat_Oak_Honey")
    _add_desk_set(g_furn, 9.60, 12.80, zfl, "-V")
    _add_flush_light(g_light, 3.40, 11.60, zcl, power=125.0, name="L2_HD_SitW")
    _add_flush_light(g_light, 9.20, 11.60, zcl, power=115.0, name="L2_HD_SitE")
    # Queen Bedroom (U=0.05..7.40, V=4.38..9.10)
    _add_bed(g_furn, 3.60, 5.55, zfl, "-V", width=1.65, length=2.06, mat_duvet="Mat_Bordeaux_Velvet")
    _add_wardrobe(g_furn, 6.95, 7.60, zfl, 0.62, 1.50, facing="-U")
    _add_flush_light(g_light, 3.60, 6.80, zcl, power=120.0, name="L2_HD_Bed")
    # En-Suite Bath (U=7.60..11.95, V=4.56..9.10)
    g_furn.add_box(7.65, 10.40, 4.40, 4.98, zfl, zfl + 0.86, "Mat_Millwork_White")
    g_furn.add_box(7.63, 10.42, 4.38, 5.00, zfl + 0.86, zfl + 0.90, "Mat_Marble_Carrara")
    g_furn.add_box(10.80, 11.90, 4.58, 6.32, zfl, zfl + 0.56, "Mat_Tile_Bathroom")
    _add_flush_light(g_light, 9.80, 6.80, zcl, power=110.0, name="L2_HD_Bath")

    # 2F. 2F POWDER ROOM, SE 2F STUDY ALCOVE, SW NOOK & STAIRWELL LIGHTS
    g_furn.add_box(7.20, 9.40, 14.18, 14.74, zfl, zfl + 0.86, "Mat_Millwork_White")
    g_furn.add_box(7.18, 9.42, 14.16, 14.76, zfl + 0.86, zfl + 0.90, "Mat_Marble_Carrara")
    _add_flush_light(g_light, 9.40, 16.00, zcl, power=105.0, name="L2_Powder")
    # SE 2F Window Study Alcove (U=24.15..27.70, V=18.98..24.42)
    _add_rug(g_furn, 24.40, 25.80, 19.60, 23.40, zfl, "Mat_Carpet_Cream")
    _add_desk_set(g_furn, 26.80, 21.60, zfl, "-U")
    _add_bookcase(g_furn, 25.90, 24.20, zfl, 2.00, 0.38, "-V")
    _add_flush_light(g_light, 25.90, 21.60, zcl, power=115.0, name="L2_SE_Study")
    _add_bookcase(g_furn, 7.80, 0.64, zfl, 2.80, 0.42, "+V")
    _add_flush_light(g_light, 7.80, 2.25, zcl, power=95.0, name="L2_SW_Nook")
    _add_flush_light(g_light, 6.05, 16.20, zcl, power=95.0, name="L2_Corr_SW")
    add_area_light("L2_SW_Stair", 2.70, 2.10, zcl - 0.15, 1.2, 1.2, 110.0)
    add_area_light("L2_SE_Stair", 26.00, 26.80, zcl - 0.15, 1.2, 1.2, 110.0)

    # ------------------------------------------------------------------
    # LEVELS 3 & 4 (RESIDENTIAL FLOORS — 10 FURNISHED BEDROOMS + BATH + STUDY EACH!)
    # ------------------------------------------------------------------
    art_cycle = [
        "Mat_Art_Botanical", "Mat_Art_Monogram", "Mat_Art_Abstract",
        "Mat_Art_BellTower", "Mat_Art_Fairway", "Mat_Art_Crest",
        "Mat_Art_Elevation", "Mat_Art_Comp2026", "Mat_Art_Botanical", "Mat_Art_Abstract",
    ]
    duvet_cycle = ["Mat_Bordeaux_Velvet", "Mat_Blush_Linen", "Mat_Silver_Linen"]

    for lvl, zfl, zcl in [(3, Z3_FL, Z3_CL), (4, Z4_FL, Z4_CL)]:
        p_base = 0 if lvl == 3 else 8  # atlas row offset: 301..308 vs 401..408
        # Continuous L-Corridor Bordeaux Runner Rugs + Warm Ceiling Lights + Brass Corridor Sconces + Focal Art!
        _add_rug(g_furn, 5.42, 6.68, 4.60, 23.60, zfl, "Mat_Carpet_Bordeaux")
        _add_rug(g_furn, 6.68, 23.80, 23.08, 24.12, zfl, "Mat_Carpet_Bordeaux")
        for cv in (7.50, 13.50, 19.50):
            _add_flush_light(g_light, 6.05, cv, zcl, power=95.0, name=f"L{lvl}_CorrV_{int(cv)}")
        for cu in (10.50, 17.50, 22.20):
            _add_flush_light(g_light, cu, 23.60, zcl, power=95.0, name=f"L{lvl}_CorrU_{int(cu)}")
        # Warm brass corridor wall sconces & focal artwork along L3/L4 corridors (R01-F09!)
        for sv in (9.60, 16.40):
            _add_wall_sconce(g_light, 5.172, sv, zfl + 1.88, "+U")
            _add_wall_sconce(g_light, 6.928, sv, zfl + 1.88, "-U")
        for su in (10.10, 12.30, 17.00, 22.80):
            _add_wall_sconce(g_light, su, 24.328, zfl + 1.88, "-V")
        _add_framed_art(g_art, 11.20, 24.328, zfl + 1.62, 1.05, 0.76, "-V", "Mat_Art_Elevation", "Mat_Brass_Warm")
        _add_framed_art(g_art, 6.05, 24.328, zfl + 1.62, 0.96, 0.72, "-V", "Mat_Art_Crest", "Mat_Brass_Warm")

        # Brushed-bronze numbered room plaques (301..308 on L3, 401..408 on L4) mounted 2 mm flush beside bedroom casings!
        _add_room_plaque(g_art, 8.88, 24.328, zfl + 1.56, "-V", p_base + 0)   # 301/401 (NE-1)
        _add_room_plaque(g_art, 15.68, 24.328, zfl + 1.56, "-V", p_base + 1)  # 302/402 (NE-2)
        _add_room_plaque(g_art, 21.68, 24.328, zfl + 1.56, "-V", p_base + 2)  # 303/403 (NE-3)
        _add_room_plaque(g_art, 19.08, 22.872, zfl + 1.56, "+V", p_base + 3)  # 304/404 (CS-1)
        _add_room_plaque(g_art, 22.78, 22.872, zfl + 1.56, "+V", p_base + 4)  # 305/405 (CS-2)
        _add_room_plaque(g_art, 6.928, 8.08, zfl + 1.56, "-U", p_base + 5)    # 306/406 (CW-1)
        _add_room_plaque(g_art, 6.928, 14.68, zfl + 1.56, "-U", p_base + 6)   # 307/407 (CW-2)
        _add_room_plaque(g_art, 5.172, 8.48, zfl + 1.56, "+U", p_base + 7)    # 308/408 (NW-1)

        # 1-3: Three NE Terrace-View Bedrooms (V=24.55..30.45) — beds, nightstands w/ lamps, desks, paneled wardrobes & flush art!
        ne_rooms = [(4.64, 11.13), (11.27, 18.53), (18.67, 23.93)]
        for r_i, (ru0, ru1) in enumerate(ne_rooms):
            rcu = 0.5 * (ru0 + ru1)
            duv = duvet_cycle[(r_i + lvl) % 3]
            _add_rug(g_furn, ru0 + 2.25, ru1 - 2.25, 25.50, 28.90, zfl, "Mat_Carpet_Cream")
            _add_bed(g_furn, ru0 + 1.15, 27.60, zfl, "-U", width=1.08, length=2.00, mat_duvet=duv)
            _add_bed(g_furn, ru1 - 1.15, 27.60, zfl, "+U", width=1.08, length=2.00, mat_duvet=duv)
            # Warm oak nightstand + glowing brass bedside lamp beside right bed
            g_furn.add_box(ru1 - 0.58, ru1 - 0.08, 28.36, 28.86, zfl, zfl + 0.56, "Mat_Oak_Honey")
            g_furn.add_cyl(ru1 - 0.33, 28.61, zfl + 0.56, zfl + 0.59, 0.07, 0.07, 12, "Mat_Brass_Warm")
            g_furn.add_cyl(ru1 - 0.33, 28.61, zfl + 0.59, zfl + 0.78, 0.016, 0.016, 10, "Mat_Brass_Warm")
            g_furn.add_cyl(ru1 - 0.33, 28.61, zfl + 0.78, zfl + 0.94, 0.11, 0.07, 14, "Mat_Lamp_Emissive")
            _add_desk_set(g_furn, rcu, 29.96, zfl, "-V")
            wu = ru0 + 0.80 if r_i != 0 else ru1 - 0.80
            _add_wardrobe(g_furn, wu, 24.84, zfl, 1.10, 0.56, facing="+V")
            _add_framed_art(g_art, ru0 + 0.002, 27.60, zfl + 1.66, 1.05, 0.78, "+U", art_cycle[r_i], "Mat_Brass_Warm")
            _add_framed_art(g_art, ru1 - 0.002, 27.60, zfl + 1.66, 1.05, 0.78, "-U", art_cycle[(r_i + 3) % len(art_cycle)], "Mat_Brass_Warm")
            _add_flush_light(g_light, rcu, 27.50, zcl, power=125.0, name=f"L{lvl}_BedNE_{r_i}")

        # 4-5: Two SE Courtyard Bedrooms (V=18.58..22.70)
        cs_rooms = [(16.57, 20.13), (20.27, 23.93)]
        for r_i, (ru0, ru1) in enumerate(cs_rooms):
            rcu = 0.5 * (ru0 + ru1)
            duv = duvet_cycle[(r_i + 1 + lvl) % 3]
            _add_rug(g_furn, ru0 + 0.55, ru0 + 1.95, 21.30, 22.30, zfl, "Mat_Carpet_Cream")
            _add_bed(g_furn, ru0 + 1.12, 20.55, zfl, "-U", width=1.08, length=1.98, mat_duvet=duv)
            _add_desk_set(g_furn, ru1 - 0.52, 19.65, zfl, "-U")
            _add_wardrobe(g_furn, ru1 - 0.56, 21.80, zfl, 0.86, 0.54, facing="-U")
            _add_framed_art(g_art, ru0 + 0.002, 20.55, zfl + 1.66, 0.98, 0.72, "+U", art_cycle[3 + r_i], "Mat_Brass_Warm")
            _add_flush_light(g_light, rcu, 20.65, zcl, power=115.0, name=f"L{lvl}_BedCS_{r_i}")

        # 6-7: Two SW Courtyard Bedrooms (U=7.10..11.94) — CW-2 cleanly enclosed south of new V=18.08 partition (R01-F02!)
        cw_rooms = [(4.33, 10.43), (10.57, 17.98)]
        for r_i, (rv0, rv1) in enumerate(cw_rooms):
            rcv = 0.5 * (rv0 + rv1)
            duv = duvet_cycle[(r_i + 2 + lvl) % 3]
            _add_rug(g_furn, 8.10, 10.50, rv0 + 2.25, rv1 - 2.25, zfl, "Mat_Carpet_Cream")
            _add_bed(g_furn, 9.60, rv0 + 1.14, zfl, "-V", width=1.08, length=2.00, mat_duvet=duv)
            _add_bed(g_furn, 9.60, rv1 - 1.14, zfl, "+V", width=1.08, length=2.00, mat_duvet=duv)
            _add_desk_set(g_furn, 11.52, rcv, zfl, "-U")
            _add_wardrobe(g_furn, 7.45, rv0 + 0.75, zfl, 0.56, 1.10, facing="+U")
            _add_framed_art(g_art, 9.60, rv0 + 0.002, zfl + 1.66, 1.05, 0.78, "+V", art_cycle[5 + r_i], "Mat_Brass_Warm")
            _add_flush_light(g_light, 9.55, rcv, zcl, power=125.0, name=f"L{lvl}_BedCW_{r_i}")

        # 8-9: Two NW Golf-Course Bedrooms (U=0.05..5.00)
        nw_rooms = [(4.33, 10.93), (11.07, 17.43)]
        for r_i, (rv0, rv1) in enumerate(nw_rooms):
            rcv = 0.5 * (rv0 + rv1)
            duv = duvet_cycle[(r_i + lvl) % 3]
            _add_rug(g_furn, 1.45, 4.10, rv0 + 2.25, rv1 - 2.25, zfl, "Mat_Carpet_Cream")
            _add_bed(g_furn, 2.50, rv0 + 1.14, zfl, "-V", width=1.08, length=2.00, mat_duvet=duv)
            _add_bed(g_furn, 2.50, rv1 - 1.14, zfl, "+V", width=1.08, length=2.00, mat_duvet=duv)
            _add_desk_set(g_furn, 0.46, rcv, zfl, "+U")
            _add_wardrobe(g_furn, 4.62, rv0 + 0.75, zfl, 0.56, 1.10, facing="-U")
            _add_framed_art(g_art, 2.50, rv0 + 0.002, zfl + 1.66, 1.05, 0.78, "+V", art_cycle[7 + r_i], "Mat_Brass_Warm")
            _add_flush_light(g_light, 2.55, rcv, zcl, power=125.0, name=f"L{lvl}_BedNW_{r_i}")

        # 10: SE Corner Senior Suite (U=24.15..27.70, V=18.98..22.70, door into SE corridor vestibule!)
        _add_rug(g_furn, 24.95, 25.55, 19.30, 20.60, zfl, "Mat_Carpet_Cream")
        _add_bed(g_furn, 26.65, 20.55, zfl, "+U", width=1.35, length=2.00, mat_duvet="Mat_Bordeaux_Velvet")
        _add_desk_set(g_furn, 24.62, 21.85, zfl, "+U")
        _add_wardrobe(g_furn, 24.52, 19.80, zfl, 0.56, 1.10, facing="+U")
        _add_framed_art(g_art, 27.788, 20.55, zfl + 1.66, 1.10, 0.82, "-U", art_cycle[9], "Mat_Brass_Warm")
        _add_flush_light(g_light, 25.90, 20.90, zcl, power=120.0, name=f"L{lvl}_BedSE")
        _add_flush_light(g_light, 25.80, 23.65, zcl, power=95.0, name=f"L{lvl}_CorrSE_Vest")

        # Communal Sorority Bathroom (NW Corner U=0.05..4.98, V=17.62..23.48)
        _add_communal_bathroom(g_furn, g_light, zfl, zcl, lvl)

        # Central Study Lounge (cleanly separated from SW Bedroom by new V=18.08 partition!) & SW Quiet Study Nook
        zr = zfl + RUG_T
        _add_rug(g_furn, 7.80, 11.40, 18.85, 21.80, zfl, "Mat_Carpet_Cream")
        _add_sofa(g_furn, 9.60, 19.35, zr, "+V", length=2.20, depth=0.84, mat_uphol="Mat_Cream_Velvet", mat_pillow="Mat_Bordeaux_Velvet")
        _add_table(g_furn, 9.60, 20.65, zr, 1.30, 0.68, 0.44, "Mat_Oak_Honey", "Mat_Oak_Honey")
        _add_framed_art(g_art, 9.60, 18.152, zfl + 1.68, 1.32, 0.94, "+V", "Mat_Art_Fairway", "Mat_Brass_Warm")
        _add_flush_light(g_light, 9.60, 20.60, zcl, power=125.0, name=f"L{lvl}_LandingLounge")
        _add_bookcase(g_furn, 7.80, 0.64, zfl, 2.80, 0.42, "+V")
        _add_desk_set(g_furn, 8.80, 2.60, zfl, "-V")
        _add_flush_light(g_light, 7.80, 2.25, zcl, power=100.0, name=f"L{lvl}_SW_Study")
        if lvl == 4:
            _add_flush_light(g_light, 2.70, 2.10, zcl, power=110.0, name="L4_SW_Stair")
            _add_flush_light(g_light, 26.00, 26.80, zcl, power=110.0, name="L4_SE_Stair")
        else:
            add_area_light(f"L{lvl}_SW_Stair", 2.70, 2.10, zcl - 0.15, 1.2, 1.2, 110.0)
            add_area_light(f"L{lvl}_SE_Stair", 26.00, 26.80, zcl - 0.15, 1.2, 1.2, 110.0)


# =============================================================================
# 8. MAIN SCENE ASSEMBLY & CONTRACT-EXACT SAVE
# =============================================================================


def build_asset() -> None:
    # Start from clean empty Blender file
    bpy.ops.wm.read_factory_settings(use_empty=True)
    LIGHTS_SPEC.clear()

    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)

    col = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 1.0
    col.objects.link(root)

    mats = build_materials()

    # Organized modular sub-meshes
    g_wall = GeomBuilder("Ext_Walls_Masonry", mats)
    g_trim = GeomBuilder("Ext_Waffle_Trim", mats)
    g_roof = GeomBuilder("Ext_Roof_Membrane", mats)
    g_hvac = GeomBuilder("Ext_Roof_HVAC", mats)
    g_fr = GeomBuilder("Ext_Glazing_Frames", mats)
    g_gl = GeomBuilder("Ext_Glazing_Glass", mats)
    g_terrace = GeomBuilder("Ext_Terrace_Canopy", mats)
    g_site = GeomBuilder("Ext_Site_Patio_Stairs", mats)
    g_sign = GeomBuilder("Ext_Signage", mats)

    g_slab = GeomBuilder("Int_Slabs_Ceilings", mats)
    g_part = GeomBuilder("Int_Partitions", mats)
    g_mill = GeomBuilder("Int_Millwork_Doors", mats)
    g_stair = GeomBuilder("Int_Stairs_Railings", mats)
    g_light = GeomBuilder("Int_Lighting_Fixtures", mats)
    g_furn = GeomBuilder("Int_Furnishings", mats)
    g_art = GeomBuilder("Int_Artwork", mats)

    ext_opens = build_exterior(g_wall, g_trim, g_roof, g_hvac, g_fr, g_gl, g_terrace, g_site, g_sign)
    build_slabs_and_ceilings(g_slab, g_mill)
    build_partitions(g_part, g_mill, ext_opens)
    build_staircases(g_stair, g_light)
    build_interiors(g_furn, g_art, g_light)

    builders = [
        g_wall, g_trim, g_roof, g_hvac, g_fr, g_gl, g_terrace, g_site, g_sign,
        g_slab, g_part, g_mill, g_stair, g_light, g_furn, g_art,
    ]
    objs = [b.finalize(col, root) for b in builders]

    # Link native invisible Cycles AREA lights cleanly under AssetRoot
    for lname, (lu, lv, lz), (su, sv), lpower, lcol in LIGHTS_SPEC:
        ld = bpy.data.lights.new(lname, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = su
        ld.size_y = sv
        ld.energy = lpower
        ld.color = lcol
        lo = bpy.data.objects.new(lname, ld)
        lo.location = uvz_to_world(lu, lv, lz)
        lo.rotation_euler = Euler((0.0, 0.0, math.atan2(UY, UX)), "XYZ")
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        col.objects.link(lo)
        lo.parent = root

    # Ensure 100% of external images are packed
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

    # Print build summary & bounds
    all_v = [ob.matrix_world @ v.co for ob in objs for v in ob.data.vertices]
    xs = [p.x for p in all_v]
    ys = [p.y for p in all_v]
    zs = [p.z for p in all_v]
    print("=" * 72)
    print(f"SAVED: {OUT_BLEND}")
    print(f"  Scene     : {scene.name}")
    print(f"  Collection: {col.name} | Root: {root.name}")
    print(f"  Meshes    : {len(objs)} | Total Verts: {len(all_v)} | AREA Lights: {len(LIGHTS_SPEC)} | Mats: {len(bpy.data.materials)}")
    print(f"  Images    : {len(bpy.data.images)} (packed: {sum(1 for im in bpy.data.images if im.packed_file)})")
    print(f"  World BBox: X=[{min(xs):.4f}, {max(xs):.4f}] Y=[{min(ys):.4f}, {max(ys):.4f}] Z=[{min(zs):.4f}, {max(zs):.4f}]")
    print("=" * 72)


if __name__ == "__main__":
    build_asset()
