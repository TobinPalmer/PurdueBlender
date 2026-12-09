#!/usr/bin/env python3
"""
Wave 1 Arterial Road Corridor Builder: roads_stadium_northwestern
Generates:
  - modular/site/roads/roads_stadium_northwestern.blend
  - research/campus_environment/curbs/roads_stadium_northwestern_curbs.json
  - audit/site/roads_stadium_northwestern/ (when --render-audit is passed)

Corridor scope (89 mutually exclusive OSM ways, 182 owned intersections, Roundabout 01):
  Northwestern Ave, W/E Stadium Ave, Stadium Mall Dr, N Steven Beering Dr,
  Tower Dr, John R. Wooden Dr, David Ross Rd, Vine St, Waldron St, Allen St, etc.

Strict invariants:
  - Links materials ONLY via relative //../libraries/campus_materials_library.blend
  - Links street props ONLY as collection instances via //../libraries/campus_props_library.blend
  - Strict Z-stack: gutter 0.000 m, crown +0.020..0.025 m, paint +0.008 m above local asphalt,
    6-inch curbs & raised medians/aprons +0.150 m, ADA curb ramps sloping smoothly to gutter
  - Zero building clipping (>= 0.55 m curb/prop clearance from building_footprints_mask.json)
  - Honors primary_owner_corridor & stop_bar_offset_m for seamless cross-corridor stitching
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "research" / "campus_environment"
LIB_DIR = ROOT / "modular" / "site" / "libraries"
OUT_BLEND = ROOT / "modular" / "site" / "roads" / "roads_stadium_northwestern.blend"
OUT_CURBS_JSON = DATA_DIR / "curbs" / "roads_stadium_northwestern_curbs.json"
AUDIT_DIR = ROOT / "audit" / "site" / "roads_stadium_northwestern"

CORRIDOR_ID = "roads_stadium_northwestern"
COLLECTION_NAME = "Roads_Stadium_Northwestern"

REL_MAT_LIB = "//../libraries/campus_materials_library.blend"
REL_PROP_LIB = "//../libraries/campus_props_library.blend"


# =============================================================================
# 1. SPATIAL BUILDING CLEARANCE MASK (MATCHES verify_site_module.py EXACTLY)
# =============================================================================

def point_in_polygon(x: float, y: float, poly: list[list[float]]) -> bool:
    inside = False
    n = len(poly)
    if n < 3:
        return False
    x0, y0 = poly[-1]
    for i in range(n):
        x1, y1 = poly[i]
        if (y0 > y) != (y1 > y):
            xi = (x1 - x0) * (y - y0) / (y1 - y0) + x0
            if x < xi:
                inside = not inside
        x0, y0 = x1, y1
    return inside


def point_to_polygon_edge_dist(x: float, y: float, poly: list[list[float]]) -> float:
    best_sq = float("inf")
    n = len(poly)
    if n < 2:
        return best_sq
    ax, ay = poly[-1]
    for i in range(n):
        bx, by = poly[i]
        dx, dy = bx - ax, by - ay
        denom = dx * dx + dy * dy
        t = 0.0 if denom < 1e-12 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / denom))
        px, py = ax + t * dx, ay + t * dy
        dsq = (x - px) ** 2 + (y - py) ** 2
        if dsq < best_sq:
            best_sq = dsq
        ax, ay = bx, by
    return math.sqrt(best_sq)


class BuildingClearanceGrid:
    def __init__(self, mask_path: Path, cell_size: float = 40.0):
        data = json.loads(mask_path.read_text(encoding="utf-8"))
        self.buildings = [b for b in data.get("buildings", []) if b.get("in_campus_bounds", True)]
        self.cell_size = cell_size
        self.grid: dict[tuple[int, int], list[dict[str, Any]]] = {}
        pad = 20.0
        for b in self.buildings:
            bb = b["footprint_bbox_xy_m"]
            gx0 = math.floor((bb[0] - pad) / cell_size)
            gx1 = math.floor((bb[1] + pad) / cell_size)
            gy0 = math.floor((bb[2] - pad) / cell_size)
            gy1 = math.floor((bb[3] + pad) / cell_size)
            for gx in range(gx0, gx1 + 1):
                for gy in range(gy0, gy1 + 1):
                    self.grid.setdefault((gx, gy), []).append(b)

    def query(self, x: float, y: float, max_check: float = 18.0) -> tuple[bool, float]:
        """Returns (is_inside_building, min_distance_to_any_building_edge)."""
        cands = self.grid.get((math.floor(x / self.cell_size), math.floor(y / self.cell_size)), ())
        min_d = float("inf")
        for b in cands:
            bb = b["footprint_bbox_xy_m"]
            if x < bb[0] - max_check or x > bb[1] + max_check or y < bb[2] - max_check or y > bb[3] + max_check:
                continue
            poly = b["polygon_xy_m"]
            if point_in_polygon(x, y, poly):
                return True, 0.0
            d = point_to_polygon_edge_dist(x, y, poly)
            if d < min_d:
                min_d = d
        return False, min_d

    def is_clear(self, x: float, y: float, margin: float = 0.65) -> bool:
        inside, d = self.query(x, y, max_check=margin + 2.0)
        return (not inside) and (d >= margin)


# =============================================================================
# 2. 2D GEOMETRY & POLYLINE UTILITIES
# =============================================================================

def v2_sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def v2_add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def v2_scale(a, s):
    return (a[0] * s, a[1] * s)


def v2_len(a):
    return math.hypot(a[0], a[1])


def v2_norm(a):
    l = math.hypot(a[0], a[1])
    return (a[0] / l, a[1] / l) if l > 1e-9 else (1.0, 0.0)


def v2_perp_left(t):
    return (-t[1], t[0])


def v2_perp_right(t):
    return (t[1], -t[0])


def polyline_length(pts: list[tuple[float, float]]) -> float:
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def clean_polyline(pts: list[list[float]], min_seg: float = 0.25) -> list[tuple[float, float]]:
    if not pts:
        return []
    out = [(float(pts[0][0]), float(pts[0][1]))]
    for p in pts[1:]:
        q = (float(p[0]), float(p[1]))
        if math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) >= min_seg:
            out.append(q)
    if len(out) == 1 and len(pts) >= 2:
        out.append((float(pts[-1][0]), float(pts[-1][1])))
    return out


def resample_polyline(pts: list[tuple[float, float]], max_step: float = 6.0) -> list[tuple[float, float]]:
    """Subdivide long segments so road widths/curbs/stripes adapt smoothly around curves & buildings."""
    if len(pts) < 2:
        return list(pts)
    out = [pts[0]]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(math.ceil(d / max_step)))
        for k in range(1, n + 1):
            t = k / n
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def trim_polyline_ends(pts: list[tuple[float, float]], trim_start: float, trim_end: float) -> list[tuple[float, float]]:
    """Trim exact arc-length distances from start and end of a polyline."""
    if len(pts) < 2:
        return []
    total = polyline_length(pts)
    if total <= trim_start + trim_end + 0.5:
        return []

    def sample_at(target_s: float) -> tuple[tuple[float, float], int]:
        acc = 0.0
        for i in range(len(pts) - 1):
            seg = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
            if acc + seg >= target_s - 1e-9:
                t = 0.0 if seg < 1e-9 else max(0.0, min(1.0, (target_s - acc) / seg))
                return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t,
                        pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t), i
            acc += seg
        return pts[-1], len(pts) - 2

    s0 = max(0.0, trim_start)
    s1 = max(s0 + 0.1, total - max(0.0, trim_end))
    p0, i0 = sample_at(s0)
    p1, i1 = sample_at(s1)

    res = [p0]
    acc = 0.0
    for i in range(len(pts) - 1):
        seg = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
        acc += seg
        if s0 + 0.05 < acc < s1 - 0.05:
            res.append(pts[i + 1])
    if math.hypot(p1[0] - res[-1][0], p1[1] - res[-1][1]) > 0.05:
        res.append(p1)
    return res if len(res) >= 2 else []


def compute_polyline_frames(pts: list[tuple[float, float]]):
    """Returns per-vertex (tangent, left_normal, miter_scale) clamped safely for sharp bends."""
    n = len(pts)
    tangents = []
    normals = []
    miters = []
    for i in range(n):
        if i == 0:
            t = v2_norm(v2_sub(pts[1], pts[0]))
            n_l = v2_perp_left(t)
            m = 1.0
        elif i == n - 1:
            t = v2_norm(v2_sub(pts[-1], pts[-2]))
            n_l = v2_perp_left(t)
            m = 1.0
        else:
            t0 = v2_norm(v2_sub(pts[i], pts[i - 1]))
            t1 = v2_norm(v2_sub(pts[i + 1], pts[i]))
            n0 = v2_perp_left(t0)
            n1 = v2_perp_left(t1)
            avg = v2_add(n0, n1)
            if v2_len(avg) < 1e-4:
                n_l = n0
                m = 1.0
            else:
                n_l = v2_norm(avg)
                denom = max(0.45, n_l[0] * n0[0] + n_l[1] * n0[1])
                m = min(1.55, 1.0 / denom)
            t_avg = v2_add(t0, t1)
            t = v2_norm(t_avg) if v2_len(t_avg) > 1e-4 else t1
        tangents.append(t)
        normals.append(n_l)
        miters.append(m)
    return tangents, normals, miters


def sample_polyline_at(pts: list[tuple[float, float]], s: float):
    """Return (pos_xy, tangent_xy) at arc-length s along polyline."""
    acc = 0.0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        if acc + seg >= s - 1e-9 or i == len(pts) - 2:
            t = 0.0 if seg < 1e-9 else max(0.0, min(1.0, (s - acc) / seg))
            pos = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            return pos, v2_norm(v2_sub(b, a))
        acc += seg
    return pts[-1], (1.0, 0.0)


# =============================================================================
# 3. LINKED WAVE 0 MATERIALS & PROPS HELPERS
# =============================================================================

def link_wave0_materials() -> dict[str, bpy.types.Material]:
    wanted = [
        "Mat_Asphalt_Road_Fresh",
        "Mat_Asphalt_Road_Weathered",
        "Mat_Paint_White_Thermoplastic",
        "Mat_Paint_Yellow_DoubleLine",
        "Mat_Paint_BikeLane_Green",
        "Mat_Paint_Crosswalk_White",
        "Mat_Concrete_Curb_Weathered",
        "Mat_Concrete_Sidewalk_Sawcut_5ft",
        "Mat_Brick_Purdue_Herringbone",
        "Mat_Brick_Purdue_SoldierBorder",
        "Mat_Turf_Midwest_Lush",
    ]
    abs_path = str((LIB_DIR / "campus_materials_library.blend").resolve())
    with bpy.data.libraries.load(abs_path, link=True) as (src, dst):
        dst.materials = [m for m in wanted if m in src.materials]
    mats = {m.name: m for m in dst.materials if m is not None}
    for lib in bpy.data.libraries:
        if "campus_materials_library.blend" in lib.filepath:
            lib.filepath = REL_MAT_LIB
    missing = [w for w in wanted if w not in mats]
    if missing:
        raise RuntimeError(f"Missing materials in campus_materials_library.blend: {missing}")
    return mats


def link_wave0_props() -> dict[str, bpy.types.Collection]:
    wanted = [
        "Prop_TrafficSignal_MastArm",
        "Prop_Lamp_StreetLED_Single",
        "Prop_Lamp_StreetLED_Double",
        "Prop_Pedestrian_CrossingBeacon",
        "Prop_CityBus_Shelter",
        "Prop_StopSign_Post",
        "Prop_StreetSign_Post",
        "Prop_StormGrate_Curb",
        "Prop_FireHydrant_WL",
    ]
    abs_path = str((LIB_DIR / "campus_props_library.blend").resolve())
    with bpy.data.libraries.load(abs_path, link=True) as (src, dst):
        dst.collections = [c for c in wanted if c in src.collections]
    cols = {c.name: c for c in dst.collections if c is not None}
    for lib in bpy.data.libraries:
        if "campus_props_library.blend" in lib.filepath:
            lib.filepath = REL_PROP_LIB
    missing = [w for w in wanted if w not in cols]
    if missing:
        raise RuntimeError(f"Missing prop collections in campus_props_library.blend: {missing}")
    return cols


# =============================================================================
# 4. BMESH LAYER ACCUMULATOR WITH BUILT-IN BUILDING-CLIPPING GUARD
# =============================================================================

class AsphaltSpatialGrid:
    """Fast 2D spatial grid storing emitted asphalt polygons so curbs & ADA ramps never intrude into asphalt."""

    def __init__(self, cell_size: float = 25.0):
        self.cell_size = cell_size
        self.grid: dict[tuple[int, int], list[tuple[tuple[float, float, float, float], list[tuple[float, float]], str]]] = {}

    def add_poly(self, pts_2d: list[tuple[float, float]], owner_tag: str):
        if len(pts_2d) < 3:
            return
        xs = [p[0] for p in pts_2d]
        ys = [p[1] for p in pts_2d]
        bb = (min(xs), max(xs), min(ys), max(ys))
        entry = (bb, pts_2d, owner_tag)
        gx0 = math.floor(bb[0] / self.cell_size)
        gx1 = math.floor(bb[1] / self.cell_size)
        gy0 = math.floor(bb[2] / self.cell_size)
        gy1 = math.floor(bb[3] / self.cell_size)
        for gx in range(gx0, gx1 + 1):
            for gy in range(gy0, gy1 + 1):
                self.grid.setdefault((gx, gy), []).append(entry)

    def inside_asphalt(self, x: float, y: float, ignore_owner: str | None = None) -> bool:
        cands = self.grid.get((math.floor(x / self.cell_size), math.floor(y / self.cell_size)), ())
        for bb, poly, owner in cands:
            if ignore_owner is not None and owner == ignore_owner:
                continue
            if x < bb[0] or x > bb[1] or y < bb[2] or y > bb[3]:
                continue
            if point_in_polygon(x, y, poly):
                return True
        return False


class RoadMeshAccumulator:
    """Collects clean flat/crowned road, curb, paint & median geometry grouped by material."""

    def __init__(self, bgrid: BuildingClearanceGrid):
        self.bgrid = bgrid
        self.bms: dict[str, bmesh.types.BMesh] = {}
        self.mat_map: dict[str, str] = {}
        self.asphalt_grid = AsphaltSpatialGrid(cell_size=25.0)
        self.crosswalk_bars: list[tuple[float, float, str]] = []

    def add_curb_strip_solid(self, bucket: str, mat_name: str, inner_pts: list[tuple[float, float]],
                             outer_pts: list[tuple[float, float]], z_bot: float = -0.025, z_top: float = 0.150,
                             flip_side: bool = False):
        """Closed solid 3D 6-inch concrete curb strip grounded to -0.025 m with vertical start & end caps."""
        if len(inner_pts) < 2 or len(inner_pts) != len(outer_pts):
            return
        n = len(inner_pts)
        for i in range(n - 1):
            in0, in1 = inner_pts[i], inner_pts[i + 1]
            out0, out1 = outer_pts[i], outer_pts[i + 1]
            lip0 = (in0[0] + 0.14 * (out0[0] - in0[0]), in0[1] + 0.14 * (out0[1] - in0[1]))
            lip1 = (in1[0] + 0.14 * (out1[0] - in1[0]), in1[1] + 0.14 * (out1[1] - in1[1]))
            if not flip_side:
                self.add_quad_safe(bucket, mat_name, (in0[0], in0[1], 0.0), (in1[0], in1[1], 0.0),
                                   (lip1[0], lip1[1], z_top), (lip0[0], lip0[1], z_top), False)
                self.add_quad_safe(bucket, mat_name, (lip0[0], lip0[1], z_top), (lip1[0], lip1[1], z_top),
                                   (out1[0], out1[1], z_top), (out0[0], out0[1], z_top), False)
                self.add_quad_safe(bucket, mat_name, (out0[0], out0[1], z_top), (out1[0], out1[1], z_top),
                                   (out1[0], out1[1], z_bot), (out0[0], out0[1], z_bot), False)
            else:
                self.add_quad_safe(bucket, mat_name, (in1[0], in1[1], 0.0), (in0[0], in0[1], 0.0),
                                   (lip0[0], lip0[1], z_top), (lip1[0], lip1[1], z_top), False)
                self.add_quad_safe(bucket, mat_name, (lip1[0], lip1[1], z_top), (lip0[0], lip0[1], z_top),
                                   (out0[0], out0[1], z_top), (out1[0], out1[1], z_top), False)
                self.add_quad_safe(bucket, mat_name, (out1[0], out1[1], z_top), (out0[0], out0[1], z_top),
                                   (out0[0], out0[1], z_bot), (out1[0], out1[1], z_bot), False)
        for idx_end in (0, n - 1):
            in_e, out_e = inner_pts[idx_end], outer_pts[idx_end]
            lip_e = (in_e[0] + 0.14 * (out_e[0] - in_e[0]), in_e[1] + 0.14 * (out_e[1] - in_e[1]))
            self.add_poly_safe(bucket, mat_name, [
                (in_e[0], in_e[1], 0.0), (out_e[0], out_e[1], z_bot),
                (out_e[0], out_e[1], z_top), (lip_e[0], lip_e[1], z_top),
            ], False)

    def add_concrete_pedestal(self, center_xy, rot_z: float, width_x: float, depth_y: float,
                              z_bot: float = -0.025, z_top: float = 0.150):
        """Solid poured concrete foundation pedestal / CityBus boarding pad grounded Z=-0.025..+0.150 m."""
        t = (math.cos(rot_z), math.sin(rot_z))
        l = (-t[1], t[0])
        hw, hd = width_x * 0.5, depth_y * 0.5
        cx, cy = center_xy
        if self.bgrid.query(cx, cy, max_check=0.6)[0]:
            return
        corners = [
            (cx - t[0] * hw - l[0] * hd, cy - t[1] * hw - l[1] * hd),
            (cx + t[0] * hw - l[0] * hd, cy + t[1] * hw - l[1] * hd),
            (cx + t[0] * hw + l[0] * hd, cy + t[1] * hw + l[1] * hd),
            (cx - t[0] * hw + l[0] * hd, cy - t[1] * hw + l[1] * hd),
        ]
        self.add_quad_safe("Road_Concrete_Pedestals", "Mat_Concrete_Sidewalk_Sawcut_5ft",
                           (corners[0][0], corners[0][1], z_top),
                           (corners[1][0], corners[1][1], z_top),
                           (corners[2][0], corners[2][1], z_top),
                           (corners[3][0], corners[3][1], z_top), False)
        for i in range(4):
            j = (i + 1) % 4
            self.add_quad_safe("Road_Concrete_Pedestal_Skirts", "Mat_Concrete_Curb_Weathered",
                               (corners[i][0], corners[i][1], z_bot),
                               (corners[j][0], corners[j][1], z_bot),
                               (corners[j][0], corners[j][1], z_top),
                               (corners[i][0], corners[i][1], z_top), False)

    def get_bm(self, bucket: str, mat_name: str) -> bmesh.types.BMesh:
        if bucket not in self.bms:
            self.bms[bucket] = bmesh.new()
            self.mat_map[bucket] = mat_name
        return self.bms[bucket]

    def add_quad_safe(self, bucket: str, mat_name: str, p0, p1, p2, p3, allow_building_check=True):
        if allow_building_check:
            cx = 0.25 * (p0[0] + p1[0] + p2[0] + p3[0])
            cy = 0.25 * (p0[1] + p1[1] + p2[1] + p3[1])
            inside, _ = self.bgrid.query(cx, cy, max_check=1.0)
            if inside:
                return None
        bm = self.get_bm(bucket, mat_name)
        try:
            vs = [bm.verts.new(p0), bm.verts.new(p1), bm.verts.new(p2), bm.verts.new(p3)]
            return bm.faces.new(vs)
        except ValueError:
            return None

    def add_poly_safe(self, bucket: str, mat_name: str, pts_3d, allow_building_check=True):
        if len(pts_3d) < 3:
            return None
        if allow_building_check:
            cx = sum(p[0] for p in pts_3d) / len(pts_3d)
            cy = sum(p[1] for p in pts_3d) / len(pts_3d)
            inside, _ = self.bgrid.query(cx, cy, max_check=1.0)
            if inside:
                return None
        bm = self.get_bm(bucket, mat_name)
        try:
            vs = [bm.verts.new(p) for p in pts_3d]
            return bm.faces.new(vs)
        except ValueError:
            return None

    def add_box_oriented(self, bucket: str, mat_name: str, center_xy, tangent_xy,
                         length: float, width: float, z0: float, z1: float):
        """Add an oriented rectangular prism (for stop bars, crosswalk bars, ADA ramps, median curbs)."""
        t = v2_norm(tangent_xy)
        l = v2_perp_left(t)
        hl, hw = length * 0.5, width * 0.5
        cx, cy = center_xy
        # Check building clearance at box center
        inside, _ = self.bgrid.query(cx, cy, max_check=1.0)
        if inside:
            return
        corners_2d = [
            (cx - t[0] * hl - l[0] * hw, cy - t[1] * hl - l[1] * hw),
            (cx + t[0] * hl - l[0] * hw, cy + t[1] * hl - l[1] * hw),
            (cx + t[0] * hl + l[0] * hw, cy + t[1] * hl + l[1] * hw),
            (cx - t[0] * hl + l[0] * hw, cy - t[1] * hl + l[1] * hw),
        ]
        if abs(z1 - z0) < 1e-4:
            self.add_quad_safe(bucket, mat_name,
                               (corners_2d[0][0], corners_2d[0][1], z1),
                               (corners_2d[1][0], corners_2d[1][1], z1),
                               (corners_2d[2][0], corners_2d[2][1], z1),
                               (corners_2d[3][0], corners_2d[3][1], z1),
                               allow_building_check=False)
            return
        bm = self.get_bm(bucket, mat_name)
        bot = [bm.verts.new((p[0], p[1], z0)) for p in corners_2d]
        top = [bm.verts.new((p[0], p[1], z1)) for p in corners_2d]
        try:
            bm.faces.new(top)
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new((bot[i], bot[j], top[j], top[i]))
        except ValueError:
            pass

    def finalize_into_collection(self, parent_col: bpy.types.Collection, mats: dict[str, bpy.types.Material]):
        created_objs = []
        for bucket, bm in self.bms.items():
            if len(bm.faces) == 0:
                bm.free()
                continue
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.004)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            # Clean planar XY UV fallback (Object-space materials don't depend on UVs, but UVs stay valid)
            uv_layer = bm.loops.layers.uv.verify()
            for f in bm.faces:
                f.smooth = False
                for loop in f.loops:
                    loop[uv_layer].uv = (loop.vert.co.x * 0.2, loop.vert.co.y * 0.2)
            mesh = bpy.data.meshes.new(f"Mesh_{bucket}")
            bm.to_mesh(mesh)
            bm.free()
            mesh.materials.append(mats[self.mat_map[bucket]])
            obj = bpy.data.objects.new(bucket, mesh)
            parent_col.objects.link(obj)
            created_objs.append((bucket, len(mesh.polygons)))
        return created_objs


# =============================================================================
# 5. WAY CLASSIFICATION & ROAD / INTERSECTION / ROUNDABOUT GEOMETRY BUILDERS
# =============================================================================

def classify_way_spec(way: dict[str, Any]) -> dict[str, Any]:
    tags = way.get("tags", {})
    name = tags.get("name", "")
    low = name.lower()
    hw = tags.get("highway", "residential")
    oneway = tags.get("oneway") in ("yes", "1", "true")
    is_roundabout = tags.get("junction") == "roundabout"
    lanes_tag = tags.get("lanes")
    lanes = None
    if lanes_tag is not None:
        try:
            lanes = int(str(lanes_tag).split(";")[0])
        except ValueError:
            lanes = None

    if is_roundabout:
        return {
            "profile": "roundabout",
            "width_m": 5.5,
            "lanes": 1,
            "oneway": True,
            "bike_lanes": False,
            "bike_width_m": 0.0,
            "z_crown": 0.020,
            "asphalt_mat": "Mat_Asphalt_Road_Fresh",
            "arterial": True,
        }

    if "northwestern" in low:
        if oneway:
            n_lanes = lanes if (lanes and 1 <= lanes <= 4) else 2
            w = max(6.4, min(11.0, n_lanes * 3.35 + 0.7))
            return {
                "profile": "northwestern_oneway",
                "width_m": w,
                "lanes": n_lanes,
                "oneway": True,
                "bike_lanes": False,
                "bike_width_m": 0.0,
                "z_crown": 0.025,
                "asphalt_mat": "Mat_Asphalt_Road_Fresh",
                "arterial": True,
            }
        n_lanes = lanes if (lanes and 2 <= lanes <= 5) else 4
        w = 14.0 if n_lanes >= 4 else (10.6 if n_lanes == 3 else 9.6)
        return {
            "profile": "northwestern_ave_arterial",
            "width_m": w,
            "lanes": n_lanes,
            "oneway": False,
            "bike_lanes": False,
            "bike_width_m": 0.0,
            "z_crown": 0.025,
            "asphalt_mat": "Mat_Asphalt_Road_Fresh",
            "arterial": True,
        }

    if "stadium" in low and "mall" not in low:
        if oneway:
            n_lanes = lanes if (lanes and 1 <= lanes <= 3) else 1
            w = max(5.2, n_lanes * 3.35 + 1.5)
            return {
                "profile": "w_stadium_oneway",
                "width_m": w,
                "lanes": n_lanes,
                "oneway": True,
                "bike_lanes": True,
                "bike_width_m": 1.4,
                "z_crown": 0.022,
                "asphalt_mat": "Mat_Asphalt_Road_Weathered",
                "arterial": True,
            }
        return {
            "profile": "w_stadium_ave_collector",
            "width_m": 10.2,
            "lanes": lanes if (lanes and 2 <= lanes <= 4) else 2,
            "oneway": False,
            "bike_lanes": True,
            "bike_width_m": 1.45,
            "z_crown": 0.022,
            "asphalt_mat": "Mat_Asphalt_Road_Weathered",
            "arterial": True,
        }

    if "stadium mall" in low or "beering" in low or "wooden" in low or "david ross" in low or "tower" in low or "cary" in low:
        if oneway:
            w = max(4.8, (lanes or 1) * 3.3 + 0.8)
        else:
            w = 8.4 if hw in ("tertiary", "secondary") else 7.6
        return {
            "profile": "stadium_mall_drive",
            "width_m": w,
            "lanes": lanes or (1 if oneway else 2),
            "oneway": oneway,
            "bike_lanes": "beering" in low,
            "bike_width_m": 1.25 if "beering" in low else 0.0,
            "z_crown": 0.020,
            "asphalt_mat": "Mat_Asphalt_Road_Weathered",
            "arterial": hw in ("primary", "secondary", "tertiary"),
        }

    # Residential / local side streets assigned to corridor (Vine, Waldron, Allen, Evergreen, Hilltop, etc.)
    w = 5.4 if oneway else (8.8 if hw in ("primary", "secondary", "tertiary") else 7.4)
    return {
        "profile": "local_street",
        "width_m": w,
        "lanes": lanes or (1 if oneway else 2),
        "oneway": oneway,
        "bike_lanes": False,
        "bike_width_m": 0.0,
        "z_crown": 0.020,
        "asphalt_mat": "Mat_Asphalt_Road_Weathered",
        "arterial": hw in ("primary", "secondary", "tertiary"),
    }


def _crown_z(u_frac: float, z_crown: float, end_blend: float = 1.0) -> float:
    """Parabolic transverse crown: 0.000 m at gutter (|u|=1), z_crown at centerline (u=0)."""
    zc = z_crown * end_blend + 0.012 * (1.0 - end_blend)
    return max(0.0, zc * (1.0 - u_frac * u_frac))


def build_road_ribbon(
    acc: RoadMeshAccumulator,
    bgrid: BuildingClearanceGrid,
    way: dict[str, Any],
    spec: dict[str, Any],
    pts: list[tuple[float, float]],
    curb_export_list: list[dict[str, Any]],
    gap_zones: list[tuple[float, float, float]],
    start_is_major_ix: bool,
    end_is_major_ix: bool,
    seg_tag: str = "",
    phase: str = "all",
    rb_start: bool = False,
    rb_end: bool = False,
    force_fresh_asphalt: bool = False,
    start_has_cw: bool = False,
    end_has_cw: bool = False,
):
    """Build crowned asphalt (phase='asphalt') and solid curbs/markings/medians (phase='details')."""
    if len(pts) < 2:
        return
    pts = resample_polyline(pts, max_step=(2.5 if (rb_start or rb_end) else 5.0))
    total_len = polyline_length(pts)
    if total_len < 0.8:
        return

    tangents, normals, miters = compute_polyline_frames(pts)
    n = len(pts)
    base_hw = spec["width_m"] * 0.5
    z_crown = spec["z_crown"]
    asphalt_mat = "Mat_Asphalt_Road_Fresh" if force_fresh_asphalt else spec["asphalt_mat"]
    asphalt_bucket = "Road_Asphalt_Arterial" if asphalt_mat == "Mat_Asphalt_Road_Fresh" else "Road_Asphalt_Collector"

    # Compute per-vertex safe left/right half-widths keeping curbs >= 0.60 m clear of any building
    hw_left = []
    hw_right = []
    arc_s = [0.0]
    for i in range(1, n):
        arc_s.append(arc_s[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))

    for i in range(n):
        p = pts[i]
        nl = normals[i]
        m = miters[i]
        hl = base_hw
        hr = base_hw
        for side_sign, cur_h in ((1.0, hl), (-1.0, hr)):
            test_h = cur_h
            for _ in range(5):
                ox = p[0] + nl[0] * side_sign * (test_h + 0.20) * m
                oy = p[1] + nl[1] * side_sign * (test_h + 0.20) * m
                if bgrid.is_clear(ox, oy, margin=0.60):
                    break
                test_h = max(2.2, test_h - 0.8)
            if side_sign > 0:
                hl = test_h
            else:
                hr = test_h
        hw_left.append(hl)
        hw_right.append(hr)

    for _ in range(2):
        hl2 = list(hw_left)
        hr2 = list(hw_right)
        for i in range(1, n - 1):
            hl2[i] = 0.25 * hw_left[i - 1] + 0.5 * hw_left[i] + 0.25 * hw_left[i + 1]
            hr2[i] = 0.25 * hw_right[i - 1] + 0.5 * hw_right[i] + 0.25 * hw_right[i + 1]
        hw_left, hw_right = hl2, hr2

    # 1. Crowned 5-strip transverse asphalt ribbon
    if phase in ("all", "asphalt"):
        u_samples = (-1.0, -0.5, 0.0, 0.5, 1.0)
        rows_3d = []
        for i in range(n):
            p = pts[i]
            nl = normals[i]
            m = miters[i]
            s = arc_s[i]
            blend = min(1.0, min(s, total_len - s) / 3.0) if total_len > 6.0 else 0.5
            row = []
            for u in u_samples:
                lat = (u * hw_left[i] if u >= 0.0 else u * hw_right[i]) * m
                z = _crown_z(u, z_crown, end_blend=blend)
                row.append((p[0] + nl[0] * lat, p[1] + nl[1] * lat, z))
            rows_3d.append(row)

        for i in range(n - 1):
            r0, r1 = rows_3d[i], rows_3d[i + 1]
            for k in range(len(u_samples) - 1):
                acc.add_quad_safe(asphalt_bucket, asphalt_mat, r0[k], r0[k + 1], r1[k + 1], r1[k])
            # Register full cross-section asphalt footprint into AsphaltSpatialGrid
            acc.asphalt_grid.add_poly([
                (r0[0][0], r0[0][1]), (r0[-1][0], r0[-1][1]),
                (r1[-1][0], r1[-1][1]), (r1[0][0], r1[0][1]),
            ], seg_tag)

        if phase == "asphalt":
            return

    def surf_pt(i: int, off_m: float, z_extra: float = 0.0):
        p = pts[i]
        nl = normals[i]
        m = miters[i]
        s = arc_s[i]
        blend = min(1.0, min(s, total_len - s) / 3.0) if total_len > 6.0 else 0.5
        hw = hw_left[i] if off_m >= 0.0 else hw_right[i]
        u = max(-1.0, min(1.0, off_m / max(hw, 0.5)))
        z = _crown_z(u, z_crown, end_blend=blend) + z_extra
        return (p[0] + nl[0] * off_m * m, p[1] + nl[1] * off_m * m, z)

    # 2. Raised 6-inch Solid Closed Concrete Curbs (strictly clear of OTHER roads' asphalt & buildings!)
    curb_w = 0.18
    curb_h = 0.150
    street_name = way.get("tags", {}).get("name", f"way_{way['id']}")
    curb_s0 = 2.65 if rb_start else 0.0
    curb_s1 = (total_len - 2.65) if rb_end else total_len

    for side_label, side_sign in (("left", 1.0), ("right", -1.0)):
        cur_in: list[tuple[float, float]] = []
        cur_out: list[tuple[float, float]] = []

        def flush_curb():
            nonlocal cur_in, cur_out
            if len(cur_in) >= 2:
                acc.add_curb_strip_solid("Road_Curbs_6in", "Mat_Concrete_Curb_Weathered",
                                         cur_in, cur_out, z_bot=-0.025, z_top=curb_h,
                                         flip_side=(side_sign < 0))
                curb_export_list.append({
                    "corridor": CORRIDOR_ID,
                    "way_id": way["id"],
                    "street_name": street_name,
                    "side": side_label,
                    "curb_height_m": curb_h,
                    "xy_m": [[round(p[0], 3), round(p[1], 3)] for p in cur_out],
                })
            cur_in, cur_out = [], []

        for i in range(n - 1):
            sa, sb = arc_s[i], arc_s[i + 1]
            if sb <= curb_s0 + 1e-4 or sa >= curb_s1 - 1e-4:
                flush_curb()
                continue
            ds = max(sb - sa, 1e-6)
            t0 = max(0.0, (curb_s0 - sa) / ds)
            t1 = min(1.0, (curb_s1 - sa) / ds)
            if t1 <= t0 + 1e-4:
                flush_curb()
                continue

            lat0 = side_sign * (hw_left[i] if side_sign > 0 else hw_right[i]) * miters[i]
            lat1 = side_sign * (hw_left[i + 1] if side_sign > 0 else hw_right[i + 1]) * miters[i + 1]
            raw_in0 = (pts[i][0] + normals[i][0] * lat0, pts[i][1] + normals[i][1] * lat0)
            raw_in1 = (pts[i + 1][0] + normals[i + 1][0] * lat1, pts[i + 1][1] + normals[i + 1][1] * lat1)
            raw_out0 = (raw_in0[0] + normals[i][0] * side_sign * curb_w, raw_in0[1] + normals[i][1] * side_sign * curb_w)
            raw_out1 = (raw_in1[0] + normals[i + 1][0] * side_sign * curb_w, raw_in1[1] + normals[i + 1][1] * side_sign * curb_w)

            in0 = (raw_in0[0] + (raw_in1[0] - raw_in0[0]) * t0, raw_in0[1] + (raw_in1[1] - raw_in0[1]) * t0)
            in1 = (raw_in0[0] + (raw_in1[0] - raw_in0[0]) * t1, raw_in0[1] + (raw_in1[1] - raw_in0[1]) * t1)
            out0 = (raw_out0[0] + (raw_out1[0] - raw_out0[0]) * t0, raw_out0[1] + (raw_out1[1] - raw_out0[1]) * t0)
            out1 = (raw_out0[0] + (raw_out1[0] - raw_out0[0]) * t1, raw_out0[1] + (raw_out1[1] - raw_out0[1]) * t1)
            mid_out = (0.5 * (out0[0] + out1[0]), 0.5 * (out0[1] + out1[1]))
            q1_out = (0.75 * out0[0] + 0.25 * out1[0], 0.75 * out0[1] + 0.25 * out1[1])
            q3_out = (0.25 * out0[0] + 0.75 * out1[0], 0.25 * out0[1] + 0.75 * out1[1])

            # Guard against buildings, gap zones, AND any OTHER road's asphalt or intersection pad!
            blocked = (not bgrid.is_clear(mid_out[0], mid_out[1], margin=0.52))
            if not blocked:
                if (acc.asphalt_grid.inside_asphalt(mid_out[0], mid_out[1], ignore_owner=seg_tag)
                        or acc.asphalt_grid.inside_asphalt(q1_out[0], q1_out[1], ignore_owner=seg_tag)
                        or acc.asphalt_grid.inside_asphalt(q3_out[0], q3_out[1], ignore_owner=seg_tag)):
                    blocked = True
            if not blocked:
                for gx, gy, gr in gap_zones:
                    if (mid_out[0] - gx) ** 2 + (mid_out[1] - gy) ** 2 < gr * gr:
                        blocked = True
                        break
            if blocked:
                flush_curb()
                continue

            if not cur_in:
                cur_in.append(in0)
                cur_out.append(out0)
            cur_in.append(in1)
            cur_out.append(out1)

        flush_curb()

    # 3. Thermoplastic Pavement Markings (strictly +0.008 m above local asphalt; exact segment-clipped before crosswalks & Roundabout 01!)
    z_paint = 0.008
    mark_s0 = 2.15 if rb_start else (3.45 if start_has_cw else 0.0)
    mark_s1 = (total_len - 2.15) if rb_end else ((total_len - 3.45) if end_has_cw else total_len)

    def add_continuous_stripe(bucket: str, mat_name: str, off_center: float, stripe_w: float,
                              s_min: float = 0.0, s_max: float = 1e9, use_mark_bounds: bool = True):
        hw_s = stripe_w * 0.5
        lo_s = max(s_min, mark_s0) if use_mark_bounds else s_min
        hi_s = min(s_max, mark_s1) if use_mark_bounds else s_max
        if hi_s <= lo_s + 0.05:
            return
        for i in range(n - 1):
            sa, sb = arc_s[i], arc_s[i + 1]
            if sb <= lo_s or sa >= hi_s:
                continue
            ds = max(sb - sa, 1e-6)
            t0 = max(0.0, (lo_s - sa) / ds)
            t1 = min(1.0, (hi_s - sa) / ds)
            if t1 <= t0 + 1e-4:
                continue
            aL = surf_pt(i, off_center - hw_s, z_paint)
            aR = surf_pt(i, off_center + hw_s, z_paint)
            bL = surf_pt(i + 1, off_center - hw_s, z_paint)
            bR = surf_pt(i + 1, off_center + hw_s, z_paint)
            p00 = (aL[0] + (bL[0] - aL[0]) * t0, aL[1] + (bL[1] - aL[1]) * t0, aL[2] + (bL[2] - aL[2]) * t0)
            p01 = (aR[0] + (bR[0] - aR[0]) * t0, aR[1] + (bR[1] - aR[1]) * t0, aR[2] + (bR[2] - aR[2]) * t0)
            p11 = (aR[0] + (bR[0] - aR[0]) * t1, aR[1] + (bR[1] - aR[1]) * t1, aR[2] + (bR[2] - aR[2]) * t1)
            p10 = (aL[0] + (bL[0] - aL[0]) * t1, aL[1] + (bL[1] - aL[1]) * t1, aL[2] + (bL[2] - aL[2]) * t1)
            acc.add_quad_safe(bucket, mat_name, p00, p01, p11, p10)

    def add_dashed_stripe(bucket: str, mat_name: str, off_center: float, stripe_w: float,
                          dash_len: float = 3.0, gap_len: float = 5.5):
        period = dash_len + gap_len
        s = max(1.5, mark_s0)
        while s + dash_len < min(total_len - 1.5, mark_s1):
            p_a, t_a = sample_polyline_at(pts, s)
            p_b, _ = sample_polyline_at(pts, s + dash_len)
            mid = (0.5 * (p_a[0] + p_b[0]), 0.5 * (p_a[1] + p_b[1]))
            nl = v2_perp_left(t_a)
            cx = mid[0] + nl[0] * off_center
            cy = mid[1] + nl[1] * off_center
            u_est = max(-1.0, min(1.0, off_center / max(base_hw, 1.0)))
            z = _crown_z(u_est, z_crown, 1.0) + z_paint
            acc.add_box_oriented(bucket, mat_name, (cx, cy), t_a, dash_len, stripe_w, z, z)
            s += period

    if total_len >= 4.0 and mark_s1 > mark_s0 + 1.0:
        if not spec["oneway"]:
            add_continuous_stripe("Road_Paint_Centerlines", "Mat_Paint_Yellow_DoubleLine", -0.11, 0.11)
            add_continuous_stripe("Road_Paint_Centerlines", "Mat_Paint_Yellow_DoubleLine", +0.11, 0.11)
            if spec["lanes"] >= 4 and base_hw >= 6.2:
                add_dashed_stripe("Road_Paint_LaneStripes", "Mat_Paint_White_Thermoplastic", -3.45, 0.12)
                add_dashed_stripe("Road_Paint_LaneStripes", "Mat_Paint_White_Thermoplastic", +3.45, 0.12)
                if "northwestern" in street_name.lower() and total_len >= 65.0:
                    m_s0 = 18.0
                    m_s1 = total_len - 18.0
                    m_pts = trim_polyline_ends(pts, m_s0, total_len - m_s1)
                    if len(m_pts) >= 2 and polyline_length(m_pts) >= 18.0:
                        m_pts = resample_polyline(m_pts, 4.0)
                        _, m_norms, m_mit = compute_polyline_frames(m_pts)
                        mw = 0.65
                        for k in range(len(m_pts) - 1):
                            f0 = 0.35 if k == 0 else 1.0
                            f1 = 0.35 if k == len(m_pts) - 2 else 1.0
                            p0L = (m_pts[k][0] + m_norms[k][0] * mw * f0 * m_mit[k],
                                   m_pts[k][1] + m_norms[k][1] * mw * f0 * m_mit[k])
                            p0R = (m_pts[k][0] - m_norms[k][0] * mw * f0 * m_mit[k],
                                   m_pts[k][1] - m_norms[k][1] * mw * f0 * m_mit[k])
                            p1L = (m_pts[k + 1][0] + m_norms[k + 1][0] * mw * f1 * m_mit[k + 1],
                                   m_pts[k + 1][1] + m_norms[k + 1][1] * mw * f1 * m_mit[k + 1])
                            p1R = (m_pts[k + 1][0] - m_norms[k + 1][0] * mw * f1 * m_mit[k + 1],
                                   m_pts[k + 1][1] - m_norms[k + 1][1] * mw * f1 * m_mit[k + 1])
                            cap_mat = "Mat_Brick_Purdue_Herringbone" if (k < 2 or k >= len(m_pts) - 3) else "Mat_Turf_Midwest_Lush"
                            cap_bkt = "Road_Medians_Brick" if cap_mat.startswith("Mat_Brick") else "Road_Medians_Turf"
                            acc.add_quad_safe(cap_bkt, cap_mat,
                                              (p0R[0], p0R[1], 0.150), (p0L[0], p0L[1], 0.150),
                                              (p1L[0], p1L[1], 0.150), (p1R[0], p1R[1], 0.150))
                            acc.add_quad_safe("Road_Medians_Curbs", "Mat_Concrete_Curb_Weathered",
                                              (p0L[0], p0L[1], 0.02), (p1L[0], p1L[1], 0.02),
                                              (p1L[0], p1L[1], 0.150), (p0L[0], p0L[1], 0.150))
                            acc.add_quad_safe("Road_Medians_Curbs", "Mat_Concrete_Curb_Weathered",
                                              (p1R[0], p1R[1], 0.02), (p0R[0], p0R[1], 0.02),
                                              (p0R[0], p0R[1], 0.150), (p1R[0], p1R[1], 0.150))
                        # Close median nose end-caps
                        for ke, fe in ((0, 0.35), (len(m_pts) - 1, 0.35)):
                            peL = (m_pts[ke][0] + m_norms[ke][0] * mw * fe * m_mit[ke],
                                   m_pts[ke][1] + m_norms[ke][1] * mw * fe * m_mit[ke])
                            peR = (m_pts[ke][0] - m_norms[ke][0] * mw * fe * m_mit[ke],
                                   m_pts[ke][1] - m_norms[ke][1] * mw * fe * m_mit[ke])
                            acc.add_quad_safe("Road_Medians_Curbs", "Mat_Concrete_Curb_Weathered",
                                              (peR[0], peR[1], 0.02), (peL[0], peL[1], 0.02),
                                              (peL[0], peL[1], 0.150), (peR[0], peR[1], 0.150))
        else:
            add_continuous_stripe("Road_Paint_Centerlines", "Mat_Paint_Yellow_DoubleLine", base_hw - 0.35, 0.12)
            if spec["lanes"] >= 2 and base_hw >= 3.2:
                add_dashed_stripe("Road_Paint_LaneStripes", "Mat_Paint_White_Thermoplastic", 0.0, 0.12)

        if spec["bike_lanes"] and base_hw >= 4.2:
            bw = spec["bike_width_m"]
            sides = (-1.0, 1.0) if not spec["oneway"] else (-1.0,)
            for sgn in sides:
                line_off = sgn * (base_hw - bw)
                add_continuous_stripe("Road_Paint_LaneStripes", "Mat_Paint_White_Thermoplastic", line_off, 0.13)
                bike_center = sgn * (base_hw - bw * 0.52)
                if start_is_major_ix:
                    add_continuous_stripe("Road_Paint_BikeLanes", "Mat_Paint_BikeLane_Green",
                                          bike_center, bw - 0.22,
                                          s_min=(2.48 if start_has_cw else 0.0),
                                          s_max=min(18.0, total_len * 0.45),
                                          use_mark_bounds=False)
                if end_is_major_ix:
                    add_continuous_stripe("Road_Paint_BikeLanes", "Mat_Paint_BikeLane_Green",
                                          bike_center, bw - 0.22,
                                          s_min=max(0.0, total_len - 18.0),
                                          s_max=(total_len - (2.48 if end_has_cw else 0.0)),
                                          use_mark_bounds=False)
        else:
            if spec["arterial"] and base_hw >= 4.0:
                add_continuous_stripe("Road_Paint_LaneStripes", "Mat_Paint_White_Thermoplastic", -(base_hw - 0.30), 0.11)
                if not spec["oneway"]:
                    add_continuous_stripe("Road_Paint_LaneStripes", "Mat_Paint_White_Thermoplastic", +(base_hw - 0.30), 0.11)


def build_owned_intersection(
    acc: RoadMeshAccumulator,
    bgrid: BuildingClearanceGrid,
    ix: dict[str, Any],
    leg_infos: list[dict[str, Any]],
    curb_export_list: list[dict[str, Any]],
    phase: str = "all",
):
    """
    Build unified intersection pad (phase='asphalt') and asphalt-guarded corner curb fillets,
    solid 3D ADA ramps, throat-aligned non-overlapping crosswalks & bike-lane-clipped stop bars (phase='details').
    """
    if len(leg_infos) < 2:
        return
    ax, ay = float(ix["anchor_xy_m"][0]), float(ix["anchor_xy_m"][1])
    ix_tag = f"ix_{ix['id']}"
    is_major = (
        ix.get("control_type") in ("traffic_signals", "stop")
        or ix.get("nearby_osm_crossings", 0) > 0
        or len(leg_infos) >= 3
    )

    legs = sorted(leg_infos, key=lambda d: math.atan2(d["dir"][1], d["dir"][0]))
    perimeter_pts = []
    corner_fillets = []
    n_legs = len(legs)

    for i in range(n_legs):
        L0 = legs[i]
        L1 = legs[(i + 1) % n_legs]
        d0 = L0["dir"]
        d1 = L1["dir"]
        ang0 = math.atan2(d0[1], d0[0])
        ang1 = math.atan2(d1[1], d1[0])
        ang_sweep = (ang1 - ang0) % (2.0 * math.pi)

        l0_left = v2_perp_left(d0)
        l1_right = v2_perp_right(d1)

        p_start = (ax + d0[0] * L0["trim"] + l0_left[0] * L0["hw"],
                   ay + d0[1] * L0["trim"] + l0_left[1] * L0["hw"])
        p_end = (ax + d1[0] * L1["trim"] + l1_right[0] * L1["hw"],
                 ay + d1[1] * L1["trim"] + l1_right[1] * L1["hw"])

        p0_right = (ax + d0[0] * L0["trim"] - l0_left[0] * L0["hw"],
                    ay + d0[1] * L0["trim"] - l0_left[1] * L0["hw"])
        perimeter_pts.append((p0_right, "road_end"))
        perimeter_pts.append((p_start, "curb_start"))

        # Clamped quadratic Bezier corner control point (never overshoots inward or creates acute spikes)
        det = (-d0[0]) * (-d1[1]) - (-d0[1]) * (-d1[0])
        mid_chord = (0.5 * (p_start[0] + p_end[0]), 0.5 * (p_start[1] + p_end[1]))
        ctrl = mid_chord
        if abs(det) > 0.25 and math.radians(55.0) <= ang_sweep <= math.radians(155.0):
            rhs = v2_sub(p_end, p_start)
            t_hit = (rhs[0] * (-d1[1]) - rhs[1] * (-d1[0])) / det
            if 0.0 < t_hit < 12.0:
                cand = (p_start[0] - d0[0] * t_hit, p_start[1] - d0[1] * t_hit)
                d_cand = math.hypot(cand[0] - ax, cand[1] - ay)
                if 2.0 < d_cand < max(L0["trim"], L1["trim"]) + 4.5:
                    ctrl = cand

        fillet_pts = []
        n_fil = 5
        for k in range(n_fil + 1):
            t = k / n_fil
            omt = 1.0 - t
            fx = omt * omt * p_start[0] + 2.0 * omt * t * ctrl[0] + t * t * p_end[0]
            fy = omt * omt * p_start[1] + 2.0 * omt * t * ctrl[1] + t * t * p_end[1]
            fillet_pts.append((fx, fy))
            if 0 < k < n_fil:
                perimeter_pts.append(((fx, fy), "fillet"))
        corner_fillets.append((i, fillet_pts, ang_sweep))

    ring_2d = [pt for pt, _ in perimeter_pts]

    # PHASE 1: Unified star-triangulated asphalt pad + AsphaltSpatialGrid registration
    if phase in ("all", "asphalt"):
        if len(ring_2d) >= 3:
            center_3d = (ax, ay, 0.012)
            asphalt_mat = "Mat_Asphalt_Road_Fresh" if any("northwestern" in s.lower() for s in ix.get("streets", [])) else "Mat_Asphalt_Road_Weathered"
            bkt = "Road_Intersection_Pads_Fresh" if asphalt_mat == "Mat_Asphalt_Road_Fresh" else "Road_Intersection_Pads_Weath"
            n_r = len(ring_2d)
            for i in range(n_r):
                a2 = ring_2d[i]
                b2 = ring_2d[(i + 1) % n_r]
                if math.hypot(b2[0] - a2[0], b2[1] - a2[1]) < 0.05:
                    continue
                acc.add_poly_safe(bkt, asphalt_mat, [center_3d, (a2[0], a2[1], 0.000), (b2[0], b2[1], 0.000)])
            acc.asphalt_grid.add_poly(ring_2d, ix_tag)
        if phase == "asphalt":
            return

    # PHASE 2: Throat-aligned crosswalks & stop bars FIRST (so corner curbs strictly avoid crosswalks!),
    # followed by asphalt-guarded corner curb fillets and solid 3D ADA ramps!
    if is_major and len(legs) >= 3:
        for li, L in enumerate(legs):
            if L["hw"] < 2.6:
                continue
            d = L["dir"]
            n_l = v2_perp_left(d)
            leg_cw_tag = f"{ix['id']}_leg{li}"
            # Place crosswalk cleanly at the leg's throat (outside the central intersection box!)
            cw_dist = L["trim"] + 1.25 if L["corridor"] == CORRIDOR_ID else max(3.6, L["trim"] - 1.25)
            z_cw = 0.028 if L["corridor"] == CORRIDOR_ID else 0.020
            n_bars = max(3, int((2.0 * L["hw"] - 0.9) / 1.05))
            span = (n_bars - 1) * 1.05
            placed_bars = 0
            for b_i in range(n_bars):
                lat = -0.5 * span + b_i * 1.05
                bx = ax + d[0] * cw_dist + n_l[0] * lat
                by = ay + d[1] * cw_dist + n_l[1] * lat
                # Skip if overlapping ANY other leg's crosswalk bar (eliminates X-crossings on skewed junctions!)
                if any(t != leg_cw_tag and (bx - ox) ** 2 + (by - oy) ** 2 < 2.25 for ox, oy, t in acc.crosswalk_bars):
                    continue
                acc.add_box_oriented("Road_Paint_Crosswalks", "Mat_Paint_Crosswalk_White",
                                     (bx, by), d, 2.25, 0.50, z_cw, z_cw)
                acc.crosswalk_bars.append((bx, by, leg_cw_tag))
                placed_bars += 1

            # Solid white stop bar 1.95 m behind crosswalk on incoming right-hand lane (+n_l side)
            # Clipped cleanly BEFORE the bike lane line so it NEVER cuts across green bike lanes!
            if placed_bars >= 2 and L["corridor"] == CORRIDOR_ID:
                sb_dist = cw_dist + 1.95
                bw_clip = float(L.get("bike_width_m", 0.0)) if L.get("bike_lanes", False) else 0.0
                if not L.get("oneway", False):
                    inner_edge = 0.28
                    outer_edge = max(inner_edge + 1.4, L["hw"] - bw_clip - 0.16)
                    sb_lat = 0.5 * (inner_edge + outer_edge)
                    sb_w = outer_edge - inner_edge
                else:
                    left_edge = -(L["hw"] - bw_clip - 0.20)
                    right_edge = L["hw"] - 0.25
                    sb_lat = 0.5 * (left_edge + right_edge)
                    sb_w = max(1.6, right_edge - left_edge)
                sx = ax + d[0] * sb_dist + n_l[0] * sb_lat
                sy = ay + d[1] * sb_dist + n_l[1] * sb_lat
                # Ensure stop bar stays on asphalt and doesn't overlap another crosswalk
                if not any(t != leg_cw_tag and (sx - ox) ** 2 + (sy - oy) ** 2 < 1.8 for ox, oy, t in acc.crosswalk_bars):
                    acc.add_box_oriented("Road_Paint_Crosswalks", "Mat_Paint_White_Thermoplastic",
                                         (sx, sy), d, 0.46, sb_w, z_cw + 0.004, z_cw + 0.004)

    curb_w = 0.18
    curb_h = 0.150
    for i, fillet_pts, ang_sweep in corner_fillets:
        cur_in: list[tuple[float, float]] = []
        cur_out: list[tuple[float, float]] = []

        def flush_fillet():
            nonlocal cur_in, cur_out
            if len(cur_in) >= 2:
                acc.add_curb_strip_solid("Road_Curbs_6in", "Mat_Concrete_Curb_Weathered",
                                         cur_in, cur_out, z_bot=-0.025, z_top=curb_h, flip_side=False)
                curb_export_list.append({
                    "corridor": CORRIDOR_ID,
                    "intersection_id": ix["id"],
                    "street_name": " / ".join(ix.get("streets", [])),
                    "side": f"corner_{i}",
                    "curb_height_m": curb_h,
                    "xy_m": [[round(p[0], 3), round(p[1], 3)] for p in cur_out],
                })
            cur_in, cur_out = [], []

        for k in range(len(fillet_pts) - 1):
            a_pt, b_pt = fillet_pts[k], fillet_pts[k + 1]
            seg_t = v2_norm(v2_sub(b_pt, a_pt))
            out_n = v2_perp_right(seg_t)
            oa = (a_pt[0] + out_n[0] * curb_w, a_pt[1] + out_n[1] * curb_w)
            ob = (b_pt[0] + out_n[0] * curb_w, b_pt[1] + out_n[1] * curb_w)
            mo = (0.5 * (oa[0] + ob[0]), 0.5 * (oa[1] + ob[1]))
            mid_in = (0.5 * (a_pt[0] + b_pt[0]), 0.5 * (a_pt[1] + b_pt[1]))
            mo_far = (mo[0] + out_n[0] * 0.25, mo[1] + out_n[1] * 0.25)
            # Skip any fillet segment whose face intrudes into ANY asphalt polygon or crosswalk bar!
            hits_asphalt = (
                acc.asphalt_grid.inside_asphalt(mo[0], mo[1], ignore_owner=None)
                or acc.asphalt_grid.inside_asphalt(mo_far[0], mo_far[1], ignore_owner=None)
                or acc.asphalt_grid.inside_asphalt(mid_in[0], mid_in[1], ignore_owner=ix_tag)
            )
            hits_cw = any(
                (mid_in[0] - ox) ** 2 + (mid_in[1] - oy) ** 2 < 1.82
                or (mo[0] - ox) ** 2 + (mo[1] - oy) ** 2 < 1.82
                for ox, oy, _ in acc.crosswalk_bars
            )
            if (not bgrid.is_clear(mo[0], mo[1], margin=0.52)) or hits_asphalt or hits_cw:
                flush_fillet()
                continue
            if not cur_in:
                cur_in.append(a_pt)
                cur_out.append(oa)
            cur_in.append(b_pt)
            cur_out.append(ob)
        flush_fillet()

        # Solid 3D sloped ADA curb ramp — ONLY on open corners (ang_sweep >= 65 deg) strictly outside ALL asphalt!
        if is_major and len(fillet_pts) >= 4 and ang_sweep >= math.radians(65.0):
            ramp_pt = fillet_pts[len(fillet_pts) // 2]
            out_dir = v2_norm(v2_sub(ramp_pt, (ax, ay)))
            side_dir = v2_perp_left(out_dir)
            rw = 0.68
            fw = rw + 0.45
            z_bot = -0.025
            gL = (ramp_pt[0] + out_dir[0] * 0.14 + side_dir[0] * rw, ramp_pt[1] + out_dir[1] * 0.14 + side_dir[1] * rw)
            gR = (ramp_pt[0] + out_dir[0] * 0.14 - side_dir[0] * rw, ramp_pt[1] + out_dir[1] * 0.14 - side_dir[1] * rw)
            tL = (ramp_pt[0] + out_dir[0] * 1.40 + side_dir[0] * rw, ramp_pt[1] + out_dir[1] * 1.40 + side_dir[1] * rw)
            tR = (ramp_pt[0] + out_dir[0] * 1.40 - side_dir[0] * rw, ramp_pt[1] + out_dir[1] * 1.40 - side_dir[1] * rw)
            wL = (ramp_pt[0] + out_dir[0] * 1.40 + side_dir[0] * fw, ramp_pt[1] + out_dir[1] * 1.40 + side_dir[1] * fw)
            wR = (ramp_pt[0] + out_dir[0] * 1.40 - side_dir[0] * fw, ramp_pt[1] + out_dir[1] * 1.40 - side_dir[1] * fw)
            bL = (wL[0] + out_dir[0] * 0.70, wL[1] + out_dir[1] * 0.70)
            bR = (wR[0] + out_dir[0] * 0.70, wR[1] + out_dir[1] * 0.70)
            r_center = (ramp_pt[0] + out_dir[0] * 1.05, ramp_pt[1] + out_dir[1] * 1.05)

            probe_pts = [r_center, tL, tR, wL, wR, bL, bR]
            ramp_ok = all(
                bgrid.is_clear(p[0], p[1], margin=0.65) and (not acc.asphalt_grid.inside_asphalt(p[0], p[1]))
                for p in probe_pts
            )
            if ramp_ok:
                acc.add_quad_safe("Road_ADA_Ramps", "Mat_Concrete_Sidewalk_Sawcut_5ft",
                                  (gR[0], gR[1], 0.010), (gL[0], gL[1], 0.010),
                                  (tL[0], tL[1], 0.150), (tR[0], tR[1], 0.150))
                acc.add_poly_safe("Road_ADA_Ramps", "Mat_Concrete_Sidewalk_Sawcut_5ft",
                                  [(gL[0], gL[1], 0.010), (wL[0], wL[1], 0.150), (tL[0], tL[1], 0.150)])
                acc.add_poly_safe("Road_ADA_Ramps", "Mat_Concrete_Sidewalk_Sawcut_5ft",
                                  [(gR[0], gR[1], 0.010), (tR[0], tR[1], 0.150), (wR[0], wR[1], 0.150)])
                acc.add_quad_safe("Road_ADA_Ramps", "Mat_Concrete_Sidewalk_Sawcut_5ft",
                                  (wR[0], wR[1], 0.150), (wL[0], wL[1], 0.150),
                                  (bL[0], bL[1], 0.150), (bR[0], bR[1], 0.150))
                for a2, za, b2, zb in [
                    (gL, 0.010, wL, 0.150),
                    (wL, 0.150, bL, 0.150),
                    (bL, 0.150, bR, 0.150),
                    (bR, 0.150, wR, 0.150),
                    (wR, 0.150, gR, 0.010),
                ]:
                    acc.add_quad_safe("Road_ADA_Ramps", "Mat_Concrete_Curb_Weathered",
                                      (a2[0], a2[1], z_bot), (b2[0], b2[1], z_bot),
                                      (b2[0], b2[1], zb), (a2[0], a2[1], za))
                d0_L = (ramp_pt[0] + out_dir[0] * 0.28 + side_dir[0] * 0.60,
                        ramp_pt[1] + out_dir[1] * 0.28 + side_dir[1] * 0.60, 0.036)
                d0_R = (ramp_pt[0] + out_dir[0] * 0.28 - side_dir[0] * 0.60,
                        ramp_pt[1] + out_dir[1] * 0.28 - side_dir[1] * 0.60, 0.036)
                d1_L = (ramp_pt[0] + out_dir[0] * 0.76 + side_dir[0] * 0.60,
                        ramp_pt[1] + out_dir[1] * 0.76 + side_dir[1] * 0.60, 0.088)
                d1_R = (ramp_pt[0] + out_dir[0] * 0.76 - side_dir[0] * 0.60,
                        ramp_pt[1] + out_dir[1] * 0.76 - side_dir[1] * 0.60, 0.088)
                acc.add_quad_safe("Road_ADA_Tactile", "Mat_Paint_Yellow_DoubleLine", d0_R, d0_L, d1_L, d1_R)


def build_roundabout_01(
    acc: RoadMeshAccumulator,
    bgrid: BuildingClearanceGrid,
    rb: dict[str, Any],
    approach_infos: list[dict[str, Any]],
    curb_export_list: list[dict[str, Any]],
    phase: str = "all",
):
    """Build Roundabout 01: crowned asphalt ring (phase='asphalt'), brick apron, turf island, smooth flared outer curbs & yield markings (phase='details')."""
    cx, cy = float(rb["center_xy_m"][0]), float(rb["center_xy_m"][1])
    r_outer = float(rb["inscribed_radius_m"])  # 12.6 m
    r_inner = float(rb["island_radius_m"])     # 7.1 m
    r_apron_in = max(3.5, r_inner - 1.85)      # 5.25 m
    r_turf = r_apron_in - 0.18                 # 5.07 m
    n_seg = 64
    rb_tag = f"rb_{rb['id']}"

    if phase in ("all", "asphalt"):
        r_mid = 0.5 * (r_inner + r_outer)
        outer_ring_2d = []
        for i in range(n_seg):
            a0 = 2.0 * math.pi * i / n_seg
            a1 = 2.0 * math.pi * (i + 1) / n_seg
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)
            outer_ring_2d.append((cx + r_outer * c0, cy + r_outer * s0))
            acc.add_quad_safe("Road_Asphalt_Arterial", "Mat_Asphalt_Road_Fresh",
                              (cx + r_inner * c0, cy + r_inner * s0, 0.000),
                              (cx + r_mid * c0,   cy + r_mid * s0,   0.022),
                              (cx + r_mid * c1,   cy + r_mid * s1,   0.022),
                              (cx + r_inner * c1, cy + r_inner * s1, 0.000))
            acc.add_quad_safe("Road_Asphalt_Arterial", "Mat_Asphalt_Road_Fresh",
                              (cx + r_mid * c0,   cy + r_mid * s0,   0.022),
                              (cx + r_outer * c0, cy + r_outer * s0, 0.000),
                              (cx + r_outer * c1, cy + r_outer * s1, 0.000),
                              (cx + r_mid * c1,   cy + r_mid * s1,   0.022))
        acc.asphalt_grid.add_poly(outer_ring_2d, rb_tag)
        if phase == "asphalt":
            return

    # 1. Inner markings, Mountable Purdue Red-Brick Herringbone Truck Apron, Inner Curb & Mounded Turf Island
    for i in range(n_seg):
        a0 = 2.0 * math.pi * i / n_seg
        a1 = 2.0 * math.pi * (i + 1) / n_seg
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)

        ri_y0, ri_y1 = r_inner + 0.25, r_inner + 0.37
        acc.add_quad_safe("Road_Paint_Centerlines", "Mat_Paint_Yellow_DoubleLine",
                          (cx + ri_y0 * c0, cy + ri_y0 * s0, 0.012),
                          (cx + ri_y1 * c0, cy + ri_y1 * s0, 0.012),
                          (cx + ri_y1 * c1, cy + ri_y1 * s1, 0.012),
                          (cx + ri_y0 * c1, cy + ri_y0 * s1, 0.012))

        r_lip = r_inner - 0.14
        acc.add_quad_safe("Road_Curbs_6in", "Mat_Concrete_Curb_Weathered",
                          (cx + r_lip * c0,   cy + r_lip * s0,   0.048),
                          (cx + r_inner * c0, cy + r_inner * s0, 0.000),
                          (cx + r_inner * c1, cy + r_inner * s1, 0.000),
                          (cx + r_lip * c1,   cy + r_lip * s1,   0.048))
        acc.add_quad_safe("Road_Roundabout_TruckApron", "Mat_Brick_Purdue_Herringbone",
                          (cx + r_apron_in * c0, cy + r_apron_in * s0, 0.140),
                          (cx + r_lip * c0,      cy + r_lip * s0,      0.048),
                          (cx + r_lip * c1,      cy + r_lip * s1,      0.048),
                          (cx + r_apron_in * c1, cy + r_apron_in * s1, 0.140))

        acc.add_quad_safe("Road_Curbs_6in", "Mat_Concrete_Curb_Weathered",
                          (cx + r_apron_in * c0, cy + r_apron_in * s0, 0.22),
                          (cx + r_apron_in * c0, cy + r_apron_in * s0, 0.14),
                          (cx + r_apron_in * c1, cy + r_apron_in * s1, 0.14),
                          (cx + r_apron_in * c1, cy + r_apron_in * s1, 0.22))
        acc.add_quad_safe("Road_Curbs_6in", "Mat_Concrete_Curb_Weathered",
                          (cx + r_turf * c0,     cy + r_turf * s0,     0.22),
                          (cx + r_apron_in * c0, cy + r_apron_in * s0, 0.22),
                          (cx + r_apron_in * c1, cy + r_apron_in * s1, 0.22),
                          (cx + r_turf * c1,     cy + r_turf * s1,     0.22))

        r_mid_t = r_turf * 0.52
        acc.add_quad_safe("Road_Roundabout_Island_Turf", "Mat_Turf_Midwest_Lush",
                          (cx + r_mid_t * c0, cy + r_mid_t * s0, 0.46),
                          (cx + r_turf * c0,  cy + r_turf * s0,  0.22),
                          (cx + r_turf * c1,  cy + r_turf * s1,  0.22),
                          (cx + r_mid_t * c1, cy + r_mid_t * s1, 0.46))
        acc.add_poly_safe("Road_Roundabout_Island_Turf", "Mat_Turf_Midwest_Lush",
                          [(cx, cy, 0.56),
                           (cx + r_mid_t * c0, cy + r_mid_t * s0, 0.46),
                           (cx + r_mid_t * c1, cy + r_mid_t * s1, 0.46)])

    # 2. Exact Endpoint-Matched Outer 6-inch Closed Solid Concrete Roundabout Curb & Seamless Flare Fillets
    flare_ang_pad = 0.12
    r_cb = r_outer + 0.18
    sorted_apps = sorted(approach_infos, key=lambda a: a["ang"])
    # Compute exact outer-ring throat span [ang_lo, ang_hi] for each approach from its actual curb endpoints
    app_spans = []
    for app in sorted_apps:
        ang = app["ang"]
        p_l = app.get("p_left_in")
        p_r = app.get("p_right_in")
        if p_l and p_r:
            a_l = math.atan2(p_l[1] - cy, p_l[0] - cx)
            a_r = math.atan2(p_r[1] - cy, p_r[0] - cx)
            d_l = ((a_l - ang + math.pi) % (2.0 * math.pi)) - math.pi
            d_r = ((a_r - ang + math.pi) % (2.0 * math.pi)) - math.pi
            ang_lo = ang + min(d_r, -app["half_ang"]) - flare_ang_pad
            ang_hi = ang + max(d_l, +app["half_ang"]) + flare_ang_pad
        else:
            ang_lo = ang - app["half_ang"] - flare_ang_pad
            ang_hi = ang + app["half_ang"] + flare_ang_pad
        app_spans.append((app, ang_lo, ang_hi))

    # Draw uninterrupted circular outer curb arcs directly between consecutive approach flare endpoints
    n_apps = len(app_spans)
    for j in range(n_apps):
        _, _, a_start = app_spans[j]
        _, a_end, _ = app_spans[(j + 1) % n_apps]
        sweep = (a_end - a_start) % (2.0 * math.pi)
        if sweep < 0.04 or sweep > 2.0 * math.pi - 0.04:
            continue
        steps = max(4, int(math.ceil(sweep * r_outer / 1.1)))
        arc_in = []
        arc_out = []
        for s_i in range(steps + 1):
            ang_s = a_start + sweep * (s_i / steps)
            cs, sn = math.cos(ang_s), math.sin(ang_s)
            arc_in.append((cx + r_outer * cs, cy + r_outer * sn))
            arc_out.append((cx + r_cb * cs, cy + r_cb * sn))
        acc.add_curb_strip_solid("Road_Curbs_6in", "Mat_Concrete_Curb_Weathered",
                                 arc_in, arc_out, z_bot=-0.025, z_top=0.150, flip_side=False)

    # 3. Seamless G1-Tangent Curved Concrete Curb Flare Fillets + Flush Asphalt Apron Wedges + Yield Shark's Teeth
    for app, ang_lo, ang_hi in app_spans:
        ang = app["ang"]
        hw = app["hw"]
        d = app.get("tang_out", (math.cos(ang), math.sin(ang)))
        n_l = v2_perp_left(d)
        for side_sgn in (-1.0, 1.0):
            # Exact straight approach curb endpoint (matched 0.000 m to build_road_ribbon's curb_s0/curb_s1 = 2.65 m!)
            if side_sgn > 0 and "p_left_in" in app:
                p_app = app["p_left_in"]
            elif side_sgn < 0 and "p_right_in" in app:
                p_app = app["p_right_in"]
            else:
                p_app = (cx + d[0] * (r_outer + 2.55) + n_l[0] * side_sgn * hw,
                         cy + d[1] * (r_outer + 2.55) + n_l[1] * side_sgn * hw)
            ang_rb = ang_hi if side_sgn > 0 else ang_lo
            p_rb = (cx + r_outer * math.cos(ang_rb), cy + r_outer * math.sin(ang_rb))

            # Tangent-intersected control point between straight curb (-d) and circle tangent at p_rb
            t_rb = (side_sgn * math.sin(ang_rb), -side_sgn * math.cos(ang_rb))
            det = (-d[0]) * t_rb[1] - (-d[1]) * t_rb[0]
            p_ctrl = (p_app[0] - d[0] * 1.35, p_app[1] - d[1] * 1.35)
            if abs(det) > 0.18:
                rhs = v2_sub(p_rb, p_app)
                t_hit = (rhs[0] * t_rb[1] - rhs[1] * t_rb[0]) / det
                if 0.55 < t_hit < 3.20:
                    p_ctrl = (p_app[0] - d[0] * t_hit, p_app[1] - d[1] * t_hit)

            # Slight 0.02 m weld into straight curb end so zero micro-slit ever appears
            p_app_weld = (p_app[0] + d[0] * 0.02, p_app[1] + d[1] * 0.02)
            fl_in = []
            fl_out = []
            for k in range(7):
                t = k / 6.0
                omt = 1.0 - t
                fx = omt * omt * p_app_weld[0] + 2.0 * omt * t * p_ctrl[0] + t * t * p_rb[0]
                fy = omt * omt * p_app_weld[1] + 2.0 * omt * t * p_ctrl[1] + t * t * p_rb[1]
                fl_in.append((fx, fy))
            # Fill flush fresh-asphalt wedge under flare curve so zero grass slivers peek between approach & roundabout
            p_throat_mid = (cx + d[0] * (r_outer - 0.15), cy + d[1] * (r_outer - 0.15), 0.008)
            for k in range(len(fl_in) - 1):
                acc.add_poly_safe("Road_Asphalt_Arterial", "Mat_Asphalt_Road_Fresh",
                                  [p_throat_mid, (fl_in[k][0], fl_in[k][1], 0.000), (fl_in[k + 1][0], fl_in[k + 1][1], 0.000)])
            # Build closed solid curb flare with exact endpoint normals matching straight curb & circular arc!
            for k in range(len(fl_in)):
                if k == 0:
                    out_n = (n_l[0] * side_sgn, n_l[1] * side_sgn)
                elif k == len(fl_in) - 1:
                    out_n = (math.cos(ang_rb), math.sin(ang_rb))
                else:
                    st = v2_norm(v2_sub(fl_in[k + 1], fl_in[k - 1]))
                    out_n = v2_perp_left(st) if side_sgn < 0 else v2_perp_right(st)
                    if out_n[0] * (fl_in[k][0] - cx) + out_n[1] * (fl_in[k][1] - cy) < 0:
                        out_n = (-out_n[0], -out_n[1])
                fl_out.append((fl_in[k][0] + out_n[0] * 0.18, fl_in[k][1] + out_n[1] * 0.18))
            acc.add_curb_strip_solid("Road_Curbs_6in", "Mat_Concrete_Curb_Weathered",
                                     fl_in, fl_out, z_bot=-0.025, z_top=0.150, flip_side=(side_sgn > 0))

        # Yield shark's-teeth triangles cleanly positioned in front of terminated double-yellow line
        r_yield = r_outer + 0.55
        for k in range(-2, 3):
            lat = k * 0.72
            px = cx + d[0] * r_yield + n_l[0] * lat
            py = cy + d[1] * r_yield + n_l[1] * lat
            p_tip = (px - d[0] * 0.55, py - d[1] * 0.55, 0.016)
            p_bl = (px + d[0] * 0.25 + n_l[0] * 0.26, py + d[1] * 0.25 + n_l[1] * 0.26, 0.016)
            p_br = (px + d[0] * 0.25 - n_l[0] * 0.26, py + d[1] * 0.25 - n_l[1] * 0.26, 0.016)
            acc.add_poly_safe("Road_Paint_Crosswalks", "Mat_Paint_White_Thermoplastic", [p_tip, p_bl, p_br])

    ring_xy = [
        [round(cx + (r_outer + 0.18) * math.cos(2.0 * math.pi * i / n_seg), 3),
         round(cy + (r_outer + 0.18) * math.sin(2.0 * math.pi * i / n_seg), 3)]
        for i in range(n_seg + 1)
    ]
    curb_export_list.append({
        "corridor": CORRIDOR_ID,
        "roundabout_id": rb["id"],
        "street_name": "North Athletics Roundabout",
        "side": "outer_ring",
        "curb_height_m": 0.150,
        "xy_m": ring_xy,
    })


# =============================================================================
# 6. STREET-FURNITURE COLLECTION-INSTANCE PLACEMENT
# =============================================================================

class SpatialDedup:
    def __init__(self):
        self.pts: list[tuple[float, float, str]] = []

    def can_place(self, x: float, y: float, min_dist: float, tag: str | None = None) -> bool:
        md2 = min_dist * min_dist
        for px, py, pt in self.pts:
            if tag is not None and pt != tag:
                continue
            if (x - px) ** 2 + (y - py) ** 2 < md2:
                return False
        return True

    def add(self, x: float, y: float, tag: str):
        self.pts.append((x, y, tag))


def _place_prop(parent_col, prop_col, name: str, loc_xyz, rot_z_rad: float):
    emp = bpy.data.objects.new(name, None)
    emp.instance_type = "COLLECTION"
    emp.instance_collection = prop_col
    emp.empty_display_type = "PLAIN_AXES"
    emp.empty_display_size = 0.35
    emp.location = loc_xyz
    emp.rotation_euler = (0.0, 0.0, rot_z_rad)
    parent_col.objects.link(emp)
    return emp


def _angle_from_vec(vx: float, vy: float) -> float:
    return math.atan2(vy, vx)


def place_corridor_props(
    acc: RoadMeshAccumulator,
    props_parent_col: bpy.types.Collection,
    prop_cols: dict[str, bpy.types.Collection],
    bgrid: BuildingClearanceGrid,
    corridor_ways: list[dict[str, Any]],
    way_specs: dict[int, dict[str, Any]],
    way_trimmed_pts: dict[int, list[tuple[float, float]]],
    owned_ixs: list[dict[str, Any]],
    ix_leg_map: dict[str, list[dict[str, Any]]],
    osm_points: list[dict[str, Any]],
    roundabout_01: dict[str, Any] | None,
    rb_approach_infos: list[dict[str, Any]],
) -> dict[str, int]:
    """Place linked Wave 0 collection instances grounded on solid poured concrete pedestals (zero floating props!)."""
    dedup = SpatialDedup()
    counts = {k: 0 for k in prop_cols}
    idx = 0

    # Pedestal footprint sizes (width_x, depth_y in prop local frame) for every +0.150 m curbside prop
    PEDESTAL_SIZES = {
        "Prop_CityBus_Shelter":          (4.40, 2.50),
        "Prop_TrafficSignal_MastArm":    (1.05, 1.05),
        "Prop_Lamp_StreetLED_Single":    (0.72, 0.72),
        "Prop_Lamp_StreetLED_Double":    (0.72, 0.72),
        "Prop_Pedestrian_CrossingBeacon": (0.60, 0.60),
        "Prop_StopSign_Post":            (0.56, 0.56),
        "Prop_StreetSign_Post":          (0.58, 0.58),
        "Prop_FireHydrant_WL":           (0.64, 0.64),
    }

    cor_segs = []
    for way in corridor_ways:
        wid = way["id"]
        spec = way_specs[wid]
        pts = way_trimmed_pts.get(wid, [])
        for i in range(len(pts) - 1):
            cor_segs.append((pts[i], pts[i + 1], spec["width_m"] * 0.5))

    ix_asphalt_zones = []
    for ix in owned_ixs:
        legs = ix_leg_map.get(ix["id"], [])
        if len(legs) >= 2:
            ax0, ay0 = float(ix["anchor_xy_m"][0]), float(ix["anchor_xy_m"][1])
            r_box = max(3.5, min(L["trim"] for L in legs) + 0.5)
            ix_asphalt_zones.append((ax0, ay0, r_box))

    def is_on_asphalt(qx: float, qy: float, pad: float = 0.45) -> bool:
        if acc.asphalt_grid.inside_asphalt(qx, qy):
            return True
        for a, b, hw in cor_segs:
            dx, dy = b[0] - a[0], b[1] - a[1]
            denom = dx * dx + dy * dy
            if denom < 1e-6:
                continue
            t = max(0.0, min(1.0, ((qx - a[0]) * dx + (qy - a[1]) * dy) / denom))
            px, py = a[0] + t * dx, a[1] + t * dy
            if (qx - px) ** 2 + (qy - py) ** 2 < (hw + pad) ** 2:
                return True
        for ix_x, ix_y, r_b in ix_asphalt_zones:
            if (qx - ix_x) ** 2 + (qy - ix_y) ** 2 < (r_b + pad) ** 2:
                return True
        return False

    def try_place(prop_key: str, x: float, y: float, z: float, rot_z: float,
                  min_same: float = 4.0, min_any: float = 1.6, margin_bldg: float = 0.85,
                  allow_on_asphalt: bool = False) -> bool:
        nonlocal idx
        if not bgrid.is_clear(x, y, margin=margin_bldg):
            return False
        if (not allow_on_asphalt) and is_on_asphalt(x, y, pad=0.40):
            return False
        if not dedup.can_place(x, y, min_same, prop_key):
            return False
        if not dedup.can_place(x, y, min_any, None):
            return False
        idx += 1
        _place_prop(props_parent_col, prop_cols[prop_key], f"Inst_{prop_key}_{idx:04d}", (x, y, z), rot_z)
        # Pour solid concrete foundation pedestal / boarding pad under EVERY elevated (+0.150 m) prop!
        if z > 0.05 and prop_key in PEDESTAL_SIZES:
            pw, pd = PEDESTAL_SIZES[prop_key]
            acc.add_concrete_pedestal((x, y), rot_z, pw, pd, z_bot=-0.025, z_top=z)
        dedup.add(x, y, prop_key)
        counts[prop_key] += 1
        return True

    # 1. Owned Intersections: Mast-Arm Signals, Stop Signs, Street Signs, Storm Grates & Corner Hydrants
    for ix in owned_ixs:
        legs = ix_leg_map.get(ix["id"], [])
        if len(legs) < 2:
            continue
        ax, ay = float(ix["anchor_xy_m"][0]), float(ix["anchor_xy_m"][1])
        ctrl = ix.get("control_type", "uncontrolled")
        streets = ix.get("streets", [])
        sorted_legs = sorted(legs, key=lambda d: math.atan2(d["dir"][1], d["dir"][0]))
        sig_placed_here = 0

        # Compute corner anchor points behind outer curbs
        for ci, L in enumerate(sorted_legs):
            d = L["dir"]  # pointing outward away from intersection
            n_l = v2_perp_left(d)  # right-hand side for incoming traffic traveling along -d!
            # Incoming right corner sits at: anchor + d*(trim + 1.2) + n_l*(hw + 0.85)
            corner_dist = L["trim"] + 1.25
            cx = ax + d[0] * corner_dist + n_l[0] * (L["hw"] + 0.90)
            cy = ay + d[1] * corner_dist + n_l[1] * (L["hw"] + 0.90)

            # A. Mast-arm traffic signals at signalized intersections (strictly behind outer corner curb, never on asphalt!)
            if ctrl == "traffic_signals" and L["hw"] >= 3.4 and sig_placed_here < 2:
                # Try far-left corner first (US MUTCD far-side mounting), then near-left corner fallback,
                # strictly vetted by is_on_asphalt() so ZERO poles ever land inside a lane or crosswalk!
                candidates = [
                    (ax - d[0] * (L["trim"] + 1.8) - n_l[0] * (L["hw"] + 1.35),
                     ay - d[1] * (L["trim"] + 1.8) - n_l[1] * (L["hw"] + 1.35),
                     math.atan2(n_l[1], n_l[0])),
                    (ax + d[0] * (L["trim"] + 1.8) + n_l[0] * (L["hw"] + 1.35),
                     ay + d[1] * (L["trim"] + 1.8) + n_l[1] * (L["hw"] + 1.35),
                     math.atan2(-n_l[1], -n_l[0])),
                ]
                for px, py, rz_sig in candidates:
                    if try_place("Prop_TrafficSignal_MastArm", px, py, 0.150, rz_sig,
                                 min_same=18.0, min_any=2.5, margin_bldg=1.1):
                        sig_placed_here += 1
                        break

            # B. Stop sign at stop-controlled intersections on incoming right-hand corner
            elif ctrl == "stop" and L["corridor"] == CORRIDOR_ID:
                rz_face = math.atan2(d[0], -d[1])
                try_place("Prop_StopSign_Post", cx, cy, 0.150, rz_face, min_same=9.0, min_any=1.8, margin_bldg=0.75)

            # C. Street-name sign post at named multi-street intersections (one per intersection, 35 m dedup)
            if ci == 0 and len(streets) >= 2:
                sx = ax + d[0] * (L["trim"] + 0.8) - n_l[0] * (L["hw"] + 0.85)
                sy = ay + d[1] * (L["trim"] + 0.8) - n_l[1] * (L["hw"] + 0.85)
                try_place("Prop_StreetSign_Post", sx, sy, 0.150, _angle_from_vec(d[0], d[1]),
                          min_same=35.0, min_any=2.0, margin_bldg=0.75)

            # D. Curb-inlet storm grate tucked flush at Z=0.000 m in road gutter just back from crosswalk!
            if L["corridor"] == CORRIDOR_ID and L["hw"] >= 3.0 and (ci % 2 == 0):
                # Prop_StormGrate_Curb: +Y points into curb (away from road), Z=0.000 at gutter!
                # Curb on +n_l side: +Y = +n_l => rot_z = atan2(n_l.y, n_l.x) - pi/2
                gx = ax + d[0] * (L["trim"] + 3.2) + n_l[0] * (L["hw"] - 0.14)
                gy = ay + d[1] * (L["trim"] + 3.2) + n_l[1] * (L["hw"] - 0.14)
                rz_grate = math.atan2(n_l[1], n_l[0]) - math.pi * 0.5
                try_place("Prop_StormGrate_Curb", gx, gy, 0.000, rz_grate, min_same=18.0, min_any=1.8, margin_bldg=0.70, allow_on_asphalt=True)

            # E. West Lafayette Fire Hydrant periodically behind corner curb verge
            if ci == 1 and len(streets) >= 2:
                hx = ax + d[0] * (L["trim"] + 4.8) + n_l[0] * (L["hw"] + 1.15)
                hy = ay + d[1] * (L["trim"] + 4.8) + n_l[1] * (L["hw"] + 1.15)
                rz_hyd = math.atan2(-n_l[0], n_l[1])  # steamer nozzle (-Y) facing road (-n_l)
                try_place("Prop_FireHydrant_WL", hx, hy, 0.150, rz_hyd, min_same=85.0, min_any=2.2, margin_bldg=0.80)

    # 2. Arterial & Collector Street LED Lighting along Corridor Ways (staggered ~38 m spacing)
    for way in corridor_ways:
        wid = way["id"]
        spec = way_specs[wid]
        pts = way_trimmed_pts.get(wid, [])
        if len(pts) < 2:
            continue
        length = polyline_length(pts)
        if length < 16.0:
            continue
        spacing = 36.0 if spec["arterial"] else 48.0
        hw = spec["width_m"] * 0.5
        s = 12.0
        flip = 0
        while s < length - 10.0:
            pos, tang = sample_polyline_at(pts, s)
            nl = v2_perp_left(tang)
            side = 1.0 if (flip % 2 == 0) else -1.0
            flip += 1
            lx = pos[0] + nl[0] * side * (hw + 0.72)
            ly = pos[1] + nl[1] * side * (hw + 0.72)
            # Prop_Lamp_StreetLED_Single: mast arm extends along +X -> point inward (-side * nl)!
            in_x, in_y = -nl[0] * side, -nl[1] * side
            rz_lamp = math.atan2(in_y, in_x)
            try_place("Prop_Lamp_StreetLED_Single", lx, ly, 0.150, rz_lamp,
                      min_same=26.0, min_any=3.0, margin_bldg=0.95)
            s += spacing

    # 2b. Twin-arm Median Street LED Poles along wide 4-lane Northwestern Ave raised medians
    for way in corridor_ways:
        wid = way["id"]
        spec = way_specs[wid]
        sname = way.get("tags", {}).get("name", "").lower()
        pts = way_trimmed_pts.get(wid, [])
        if "northwestern" in sname and not spec["oneway"] and spec["lanes"] >= 4 and polyline_length(pts) >= 65.0:
            length = polyline_length(pts)
            s = 32.0
            while s < length - 28.0:
                pos, tang = sample_polyline_at(pts, s)
                nl = v2_perp_left(tang)
                rz_dbl = math.atan2(nl[1], nl[0])  # twin +/-X arms span perpendicular across both carriageways
                try_place("Prop_Lamp_StreetLED_Double", pos[0], pos[1], 0.150, rz_dbl,
                          min_same=38.0, min_any=3.0, margin_bldg=2.0, allow_on_asphalt=True)
                s += 44.0

    # 3. Roundabout 01 Perimeter Street LED Lighting (strictly clear of all incoming road throats!)
    if roundabout_01 is not None:
        rcx, rcy = float(roundabout_01["center_xy_m"][0]), float(roundabout_01["center_xy_m"][1])
        rr = float(roundabout_01["inscribed_radius_m"]) + 1.15
        for k in range(6):
            ang = math.radians(25.0 + k * 60.0)
            # Ensure pole is at least 0.38 rad (~22 deg) away from every approach throat
            too_close_throat = False
            for app in rb_approach_infos:
                diff = abs((ang - app["ang"] + math.pi) % (2.0 * math.pi) - math.pi)
                if diff < app["half_ang"] + 0.42:
                    too_close_throat = True
                    break
            if too_close_throat:
                continue
            lx = rcx + rr * math.cos(ang)
            ly = rcy + rr * math.sin(ang)
            rz_in = ang + math.pi  # +X arm points inward toward roundabout center
            try_place("Prop_Lamp_StreetLED_Single", lx, ly, 0.150, rz_in,
                      min_same=15.0, min_any=2.5, margin_bldg=0.95)

    # 4. OSM Bus Stops -> CityBus Shelters, and OSM Unsignalized Crossings -> RRFB Beacons
    def nearest_corridor_road(qx: float, qy: float):
        best_d2 = float("inf")
        best_info = None
        for a, b, hw in cor_segs:
            dx, dy = b[0] - a[0], b[1] - a[1]
            denom = dx * dx + dy * dy
            if denom < 1e-6:
                continue
            t = max(0.0, min(1.0, ((qx - a[0]) * dx + (qy - a[1]) * dy) / denom))
            px, py = a[0] + t * dx, a[1] + t * dy
            d2 = (qx - px) ** 2 + (qy - py) ** 2
            if d2 < best_d2:
                best_d2 = d2
                best_info = (px, py, v2_norm((dx, dy)), hw)
        return math.sqrt(best_d2) if best_info else 1e9, best_info

    for pt in osm_points:
        tags = pt.get("tags", {})
        hw_tag = tags.get("highway", "")
        if hw_tag not in ("bus_stop", "crossing"):
            continue
        px, py = float(pt["xy_m"][0]), float(pt["xy_m"][1])
        dist, info = nearest_corridor_road(px, py)
        if info is None:
            continue
        rx, ry, tang, hw = info
        if hw_tag == "bus_stop" and dist <= hw + 10.0:
            # Place CityBus Shelter neatly behind outer curb on the bus_stop's side of the road!
            nl = v2_perp_left(tang)
            side = 1.0 if ((px - rx) * nl[0] + (py - ry) * nl[1]) >= 0.0 else -1.0
            sx = rx + nl[0] * side * (hw + 1.85)
            sy = ry + nl[1] * side * (hw + 1.85)
            # Shelter open front (-Y) faces road (-side * nl): sin rz = to_road.x, -cos rz = to_road.y
            to_x, to_y = -nl[0] * side, -nl[1] * side
            rz_bus = math.atan2(to_x, -to_y)
            try_place("Prop_CityBus_Shelter", sx, sy, 0.150, rz_bus,
                      min_same=45.0, min_any=2.5, margin_bldg=1.60)
        elif hw_tag == "crossing" and dist <= hw + 3.0:
            # Place RRFB pedestrian crossing beacon on both sides of mid-block / unsignalized crossings
            # Skip if already within 16 m of a mast-arm signal
            if not dedup.can_place(rx, ry, 18.0, "Prop_TrafficSignal_MastArm"):
                continue
            nl = v2_perp_left(tang)
            for side in (-1.0, 1.0):
                bx = rx + nl[0] * side * (hw + 0.85)
                by = ry + nl[1] * side * (hw + 0.85)
                # Sign face (-Y) faces oncoming traffic along that side
                face_x = -tang[0] if side > 0 else tang[0]
                face_y = -tang[1] if side > 0 else tang[1]
                rz_rrfb = math.atan2(face_x, -face_y)
                try_place("Prop_Pedestrian_CrossingBeacon", bx, by, 0.150, rz_rrfb,
                          min_same=22.0, min_any=2.0, margin_bldg=0.80)

    return counts


# =============================================================================
# 7. MAIN CORRIDOR ASSEMBLY & CURB EXPORT
# =============================================================================

def build_corridor():
    ri = json.loads((DATA_DIR / "road_intersections.json").read_text(encoding="utf-8"))
    osm = json.loads((DATA_DIR / "osm_campus_full.json").read_text(encoding="utf-8"))
    bgrid = BuildingClearanceGrid(DATA_DIR / "building_footprints_mask.json")

    cor_meta = ri["corridors"][CORRIDOR_ID]
    assigned_way_ids = set(cor_meta["way_ids"])

    # Index OSM road ways
    all_osm_roads = {w["id"]: w for w in osm["features"]["roads"]}
    corridor_ways = [all_osm_roads[wid] for wid in cor_meta["way_ids"] if wid in all_osm_roads]
    way_specs = {w["id"]: classify_way_spec(w) for w in corridor_ways}

    # Locate Roundabout 01
    roundabout_01 = None
    rb_way_ids = set()
    for rb in ri.get("roundabouts", []):
        if rb.get("primary_owner_corridor") == CORRIDOR_ID:
            roundabout_01 = rb
            rb_way_ids.update(rb.get("way_ids", []))

    # Index intersections touching our corridor by OSM node_id
    all_ixs = ri.get("intersections", [])
    ix_by_node: dict[int, dict[str, Any]] = {}
    owned_ixs: list[dict[str, Any]] = []
    for ix in all_ixs:
        if CORRIDOR_ID in ix.get("corridors", []):
            ix_by_node[ix["osm_node_id"]] = ix
            if ix.get("primary_owner_corridor") == CORRIDOR_ID:
                owned_ixs.append(ix)

    # Start clean Blender scene
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    mats = link_wave0_materials()
    prop_cols = link_wave0_props()

    root_col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(root_col)
    props_col = bpy.data.collections.new("Roads_Stadium_Northwestern_Props")
    root_col.children.link(props_col)

    acc = RoadMeshAccumulator(bgrid)
    curb_export_list: list[dict[str, Any]] = []

    # Step A: Determine exact end-trims for each way at start & end intersections,
    #         plus split ways at any intermediate owned major intersections!
    # Wait: OSM ways often pass THROUGH intermediate intersections (sharing an internal node_id!).
    # Splitting every corridor way cleanly at every intersection node_id it passes through gives
    # exact edge-to-edge segments with ZERO overlap through intersections!
    sub_segments: list[dict[str, Any]] = []
    ix_leg_map: dict[str, list[dict[str, Any]]] = {}
    rb_approach_infos: list[dict[str, Any]] = []

    rb_cx, rb_cy, rb_r = (0.0, 0.0, 0.0)
    if roundabout_01 is not None:
        rb_cx = float(roundabout_01["center_xy_m"][0])
        rb_cy = float(roundabout_01["center_xy_m"][1])
        rb_r = float(roundabout_01["inscribed_radius_m"])

    # Helper to compute clean trim distance at an intersection node
    def compute_trim_for_ix(ix: dict[str, Any], way_hw: float) -> float:
        owner = ix.get("primary_owner_corridor")
        stop_off = float(ix.get("stop_bar_offset_m", 9.0))
        if owner != CORRIDOR_ID:
            # Non-owned cross-corridor seam: honor stop_bar_offset_m strictly!
            return stop_off
        # Owned intersection: trim back to box edge (half cross width + curb_r * 0.55)
        max_w = float(ix.get("max_approach_width_m", 10.0))
        cr = float(ix.get("curb_radius_m", 4.5))
        return min(stop_off, max(4.2, max_w * 0.5 + cr * 0.50))

    # Split each non-roundabout corridor way at internal intersection nodes
    for way in corridor_ways:
        wid = way["id"]
        if wid in rb_way_ids:
            continue
        raw_xy = way.get("xy_m", [])
        node_ids = way.get("node_ids", [])
        if len(raw_xy) < 2:
            continue
        spec = way_specs[wid]
        hw = spec["width_m"] * 0.5

        # Find split indices along node_ids where an intersection exists (excluding endpoints)
        split_idxs = [0]
        if len(node_ids) == len(raw_xy):
            for k in range(1, len(node_ids) - 1):
                nid = node_ids[k]
                ix = ix_by_node.get(nid)
                if ix is not None:
                    # Split at every owned 3+ way intersection or non-owned seam intersection
                    if ix.get("primary_owner_corridor") != CORRIDOR_ID or len(ix.get("approaches", [])) >= 3:
                        split_idxs.append(k)
        split_idxs.append(len(raw_xy) - 1)

        for si in range(len(split_idxs) - 1):
            a_i, b_i = split_idxs[si], split_idxs[si + 1]
            seg_pts = clean_polyline(raw_xy[a_i:b_i + 1], min_seg=0.15)
            if len(seg_pts) < 2:
                continue
            seg_len = polyline_length(seg_pts)
            if seg_len < 0.8:
                continue

            nid_start = node_ids[a_i] if len(node_ids) == len(raw_xy) else None
            nid_end = node_ids[b_i] if len(node_ids) == len(raw_xy) else None
            ix_s = ix_by_node.get(nid_start) if nid_start is not None else None
            ix_e = ix_by_node.get(nid_end) if nid_end is not None else None

            t_start = 0.0
            t_end = 0.0
            if ix_s is not None and (ix_s.get("primary_owner_corridor") != CORRIDOR_ID or len(ix_s.get("approaches", [])) >= 3):
                t_start = compute_trim_for_ix(ix_s, hw)
            if ix_e is not None and (ix_e.get("primary_owner_corridor") != CORRIDOR_ID or len(ix_e.get("approaches", [])) >= 3):
                t_end = compute_trim_for_ix(ix_e, hw)

            # Check if start or end connects into Roundabout 01!
            rb_start = False
            rb_end = False
            if roundabout_01 is not None:
                if math.hypot(seg_pts[0][0] - rb_cx, seg_pts[0][1] - rb_cy) < rb_r + 3.0:
                    d0 = math.hypot(seg_pts[0][0] - rb_cx, seg_pts[0][1] - rb_cy)
                    t_start = max(t_start, max(0.0, rb_r - d0 + 2.35))
                    rb_start = True
                if math.hypot(seg_pts[-1][0] - rb_cx, seg_pts[-1][1] - rb_cy) < rb_r + 3.0:
                    d1 = math.hypot(seg_pts[-1][0] - rb_cx, seg_pts[-1][1] - rb_cy)
                    t_end = max(t_end, max(0.0, rb_r - d1 + 2.35))
                    rb_end = True

            # Clamp trims on short segments so we never invert
            if t_start + t_end > seg_len - 1.0:
                scale = max(0.0, (seg_len - 1.0) / max(t_start + t_end, 1e-5))
                t_start *= scale
                t_end *= scale

            # Register exact outgoing leg vectors at owned intersections (including bike-lane info for stop-bar clipping!)
            start_has_cw = False
            end_has_cw = False
            if ix_s is not None and ix_s.get("primary_owner_corridor") == CORRIDOR_ID and len(ix_s.get("approaches", [])) >= 3:
                dir_out = v2_norm(v2_sub(seg_pts[1], seg_pts[0]))
                ix_leg_map.setdefault(ix_s["id"], []).append({
                    "dir": dir_out, "hw": hw, "trim": max(2.5, t_start),
                    "corridor": CORRIDOR_ID, "oneway": spec["oneway"],
                    "bike_lanes": spec["bike_lanes"], "bike_width_m": spec["bike_width_m"],
                })
                start_has_cw = True
            if ix_e is not None and ix_e.get("primary_owner_corridor") == CORRIDOR_ID and len(ix_e.get("approaches", [])) >= 3:
                dir_out = v2_norm(v2_sub(seg_pts[-2], seg_pts[-1]))
                ix_leg_map.setdefault(ix_e["id"], []).append({
                    "dir": dir_out, "hw": hw, "trim": max(2.5, t_end),
                    "corridor": CORRIDOR_ID, "oneway": spec["oneway"],
                    "bike_lanes": spec["bike_lanes"], "bike_width_m": spec["bike_width_m"],
                })
                end_has_cw = True

            # For Roundabout 01 approach ribbons, keep asphalt extending smoothly to r_outer while curbs stop cleanly at s=2.65 m!
            trimmed = trim_polyline_ends(seg_pts, max(0.0, t_start - (2.45 if rb_start else 0.0)),
                                         max(0.0, t_end - (2.45 if rb_end else 0.0)))
            if len(trimmed) >= 2:
                # Record exact curb endpoint coordinates at s=2.65 m for seamless Roundabout 01 flare stitching!
                if roundabout_01 is not None and (rb_start or rb_end):
                    tr_res = resample_polyline(trimmed, max_step=2.5)
                    tr_len = polyline_length(tr_res)
                    if rb_start and tr_len > 2.8:
                        p_j, t_j = sample_polyline_at(tr_res, 2.65)
                        n_j = v2_perp_left(t_j)
                        rb_approach_infos.append({
                            "ang": math.atan2(p_j[1] - rb_cy, p_j[0] - rb_cx),
                            "half_ang": math.atan2(hw + 0.35, rb_r),
                            "hw": hw,
                            "tang_out": t_j,
                            "p_left_in": (p_j[0] + n_j[0] * hw, p_j[1] + n_j[1] * hw),
                            "p_right_in": (p_j[0] - n_j[0] * hw, p_j[1] - n_j[1] * hw),
                        })
                    if rb_end and tr_len > 2.8:
                        p_j, t_j = sample_polyline_at(tr_res, tr_len - 2.65)
                        t_out = (-t_j[0], -t_j[1])
                        n_j = v2_perp_left(t_out)
                        rb_approach_infos.append({
                            "ang": math.atan2(p_j[1] - rb_cy, p_j[0] - rb_cx),
                            "half_ang": math.atan2(hw + 0.35, rb_r),
                            "hw": hw,
                            "tang_out": t_out,
                            "p_left_in": (p_j[0] + n_j[0] * hw, p_j[1] + n_j[1] * hw),
                            "p_right_in": (p_j[0] - n_j[0] * hw, p_j[1] - n_j[1] * hw),
                        })
                sub_segments.append({
                    "way": way,
                    "spec": spec,
                    "pts": trimmed,
                    "start_major": bool(ix_s and ix_s.get("control_type") in ("traffic_signals", "stop")),
                    "end_major": bool(ix_e and ix_e.get("control_type") in ("traffic_signals", "stop")),
                    "start_has_cw": start_has_cw,
                    "end_has_cw": end_has_cw,
                    "rb_start": rb_start,
                    "rb_end": rb_end,
                })

    # Also register incoming legs from OTHER (lower-priority) corridors at our owned intersections
    # so our intersection box pads & corner curb fillets stitch seamlessly to roads_central_ns / roads_west_south / roads_parking_service!
    for ix in owned_ixs:
        if len(ix.get("approaches", [])) < 3:
            continue
        existing = ix_leg_map.get(ix["id"], [])
        max_w = float(ix.get("max_approach_width_m", 10.0))
        cr = float(ix.get("curb_radius_m", 4.0))
        for app in ix.get("approaches", []):
            if app.get("corridor") == CORRIDOR_ID:
                continue
            # bearing_deg in road_intersections.json is standard math angle atan2(dy, dx) (0=+X, 90=+Y)!
            b_rad = math.radians(float(app["bearing_deg"]))
            d_out = (math.cos(b_rad), math.sin(b_rad))
            # Avoid duplicate nearly-collinear legs
            if any(d_out[0] * e["dir"][0] + d_out[1] * e["dir"][1] > 0.94 for e in existing):
                continue
            app_hw = max(2.4, float(app.get("width_m", 7.4)) * 0.5)
            # Match crossing arterial's full half-width + curb radius so side-street corners NEVER intrude inside arterial lanes!
            trim_d = min(float(ix.get("stop_bar_offset_m", 9.0)), max(4.5, max_w * 0.5 + cr * 0.50))
            existing.append({
                "dir": d_out, "hw": app_hw, "trim": trim_d,
                "corridor": app.get("corridor", "other"), "oneway": bool(app.get("oneway")),
            })
        ix_leg_map[ix["id"]] = existing

    # PASS 1 (ALL ASPHALT FIRST -> populates AsphaltSpatialGrid completely so curbs/ADA ramps NEVER intrude!)
    way_trimmed_longest: dict[int, list[tuple[float, float]]] = {}
    for s_idx, seg in enumerate(sub_segments):
        seg_tag = f"seg_{s_idx}"
        is_rb_approach = seg["rb_start"] or seg["rb_end"]
        build_road_ribbon(
            acc, bgrid, seg["way"], seg["spec"], seg["pts"],
            curb_export_list, gap_zones=[],
            start_is_major_ix=seg["start_major"], end_is_major_ix=seg["end_major"],
            seg_tag=seg_tag, phase="asphalt",
            rb_start=seg["rb_start"], rb_end=seg["rb_end"],
            force_fresh_asphalt=is_rb_approach,
            start_has_cw=seg["start_has_cw"], end_has_cw=seg["end_has_cw"],
        )
        wid = seg["way"]["id"]
        if wid not in way_trimmed_longest or polyline_length(seg["pts"]) > polyline_length(way_trimmed_longest[wid]):
            way_trimmed_longest[wid] = seg["pts"]

    built_ix_count = 0
    for ix in owned_ixs:
        legs = ix_leg_map.get(ix["id"], [])
        if len(legs) >= 2:
            build_owned_intersection(acc, bgrid, ix, legs, curb_export_list, phase="asphalt")
            built_ix_count += 1

    if roundabout_01 is not None:
        build_roundabout_01(acc, bgrid, roundabout_01, rb_approach_infos, curb_export_list, phase="asphalt")

    # PASS 2 (CURBS, SOLID 3D ADA RAMPS, MEDIANS & MARKINGS — strictly guarded by AsphaltSpatialGrid!)
    for s_idx, seg in enumerate(sub_segments):
        seg_tag = f"seg_{s_idx}"
        is_rb_approach = seg["rb_start"] or seg["rb_end"]
        build_road_ribbon(
            acc, bgrid, seg["way"], seg["spec"], seg["pts"],
            curb_export_list, gap_zones=[],
            start_is_major_ix=seg["start_major"], end_is_major_ix=seg["end_major"],
            seg_tag=seg_tag, phase="details",
            rb_start=seg["rb_start"], rb_end=seg["rb_end"],
            force_fresh_asphalt=is_rb_approach,
            start_has_cw=seg["start_has_cw"], end_has_cw=seg["end_has_cw"],
        )

    for ix in owned_ixs:
        legs = ix_leg_map.get(ix["id"], [])
        if len(legs) >= 2:
            build_owned_intersection(acc, bgrid, ix, legs, curb_export_list, phase="details")

    if roundabout_01 is not None:
        build_roundabout_01(acc, bgrid, roundabout_01, rb_approach_infos, curb_export_list, phase="details")

    # PASS 3: Place linked Wave 0 street-furniture collection instances + pour solid concrete pedestals under EVERY +0.150m prop!
    prop_counts = place_corridor_props(
        acc, props_col, prop_cols, bgrid, corridor_ways, way_specs,
        way_trimmed_longest, owned_ixs, ix_leg_map,
        osm["features"].get("points", []), roundabout_01, rb_approach_infos,
    )

    # PASS 4: Finalize all static road/curb/ramp/pedestal/paint meshes into Roads_Stadium_Northwestern
    mesh_summary = acc.finalize_into_collection(root_col, mats)

    # Enforce cross-platform forward-slash relative library paths explicitly & preserve with relative_remap=False!
    for lib in bpy.data.libraries:
        if "campus_materials_library.blend" in lib.filepath:
            lib.filepath = REL_MAT_LIB
        elif "campus_props_library.blend" in lib.filepath:
            lib.filepath = REL_PROP_LIB

    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    OUT_CURBS_JSON.parent.mkdir(parents=True, exist_ok=True)
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True, relative_remap=False)

    # Export outer curb rings JSON for Wave 2/3 precinct consumption
    curb_doc = {
        "schema_version": "1.0.0",
        "corridor": CORRIDOR_ID,
        "crs": ri["crs"],
        "curb_segment_count": len(curb_export_list),
        "curbs": curb_export_list,
    }
    OUT_CURBS_JSON.write_text(json.dumps(curb_doc, indent=2), encoding="utf-8")

    total_faces = sum(fc for _, fc in mesh_summary)
    total_props = sum(prop_counts.values())
    summary = {
        "blend": str(OUT_BLEND.relative_to(ROOT)).replace("\\", "/"),
        "curbs_json": str(OUT_CURBS_JSON.relative_to(ROOT)).replace("\\", "/"),
        "ways_processed": len(corridor_ways),
        "sub_segments": len(sub_segments),
        "owned_intersections_built": built_ix_count,
        "roundabout_built": roundabout_01["id"] if roundabout_01 else None,
        "static_meshes": dict(mesh_summary),
        "static_total_faces": total_faces,
        "prop_instances": prop_counts,
        "prop_total_instances": total_props,
        "curb_rings_exported": len(curb_export_list),
    }
    (AUDIT_DIR / "build_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("\n=== ROADS_STADIUM_NORTHWESTERN BUILD SUMMARY ===")
    print(json.dumps(summary, indent=2))
    return summary


# =============================================================================
# 8. MULTI-ANGLE CYCLES GPU AUDIT RENDERER (REOPENS EXACT SAVED .BLEND)
# =============================================================================

def _setup_cycles_gpu(scene, samples=48, res_x=1920, res_y=1080):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.max_bounces = 6
    prefs = bpy.context.preferences.addons["cycles"].preferences
    gpu_ok = False
    for dt in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dt
            prefs.get_devices()
            found = False
            for d in prefs.devices:
                if d.type == dt:
                    d.use = True
                    found = True
                else:
                    d.use = False
            if found:
                scene.cycles.device = "GPU"
                gpu_ok = True
                break
        except Exception:
            pass
    if not gpu_ok:
        scene.cycles.device = "CPU"
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass


def _find_intersection_xy(ri: dict[str, Any], kw1: str, kw2: str, fallback: tuple[float, float]):
    k1, k2 = kw1.lower(), kw2.lower()
    for ix in ri.get("intersections", []):
        if ix.get("primary_owner_corridor") != CORRIDOR_ID:
            continue
        sts = " | ".join(ix.get("streets", [])).lower()
        if k1 in sts and k2 in sts:
            return (float(ix["anchor_xy_m"][0]), float(ix["anchor_xy_m"][1])), ix
    return fallback, None


def render_audit_views():
    """Reopen exact saved roads_stadium_northwestern.blend and render top-down + eye-level + close-up audit views."""
    ri = json.loads((DATA_DIR / "road_intersections.json").read_text(encoding="utf-8"))
    bm_data = json.loads((DATA_DIR / "building_footprints_mask.json").read_text(encoding="utf-8"))

    bpy.ops.wm.open_mainfile(filepath=str(OUT_BLEND))
    scene = bpy.context.scene
    _setup_cycles_gpu(scene, samples=48, res_x=1920, res_y=1080)

    # Temporary unsaved render-preview lighting, subtle ground underlay & footprint volume context
    preview_col = bpy.data.collections.new("_Audit_Preview_Only")
    scene.collection.children.link(preview_col)

    # Clear Midwest daylight sky
    world = bpy.data.worlds.new("Audit_Daylight_World")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.48, 0.64, 0.88, 1.0)
    bg.inputs["Strength"].default_value = 0.75
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Warm Midwest afternoon sunlight
    sun_d = bpy.data.lights.new("Audit_Sun", type="SUN")
    sun_d.energy = 4.2
    sun_d.color = (1.0, 0.96, 0.88)
    sun_d.angle = math.radians(1.2)
    sun_o = bpy.data.objects.new("Audit_Sun", sun_d)
    sun_o.rotation_euler = (math.radians(46.0), 0.0, math.radians(-38.0))
    preview_col.objects.link(sun_o)

    # Continuous Z = -0.020 m neutral campus turf underlay so zero sky bleed shows between streets
    turf_mat = bpy.data.materials.get("Mat_Turf_Midwest_Lush")
    bm_g = bmesh.new()
    bmesh.ops.create_grid(bm_g, x_segments=2, y_segments=2, size=2400.0)
    for v in bm_g.verts:
        v.co.z = -0.022
    me_g = bpy.data.meshes.new("_Preview_Ground_Mesh")
    bm_g.to_mesh(me_g)
    bm_g.free()
    if turf_mat:
        me_g.materials.append(turf_mat)
    g_obj = bpy.data.objects.new("_Preview_Ground", me_g)
    preview_col.objects.link(g_obj)

    # Subtle translucent/neutral architectural massing silhouettes of real campus building footprints
    # (from building_footprints_mask.json) ONLY in preview renders so zero building clipping is visually provable!
    bldg_mat = bpy.data.materials.new("_Preview_Building_Context")
    if bldg_mat.node_tree is None:
        bldg_mat.use_nodes = True
    bsdf = bldg_mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.58, 0.52, 0.46, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85

    bm_b = bmesh.new()
    for b in bm_data.get("buildings", []):
        if not b.get("in_campus_bounds", True):
            continue
        bb = b["footprint_bbox_xy_m"]
        # Only include buildings near the Stadium/Northwestern corridor (Y > -200)
        if bb[3] < -200.0:
            continue
        poly = b.get("polygon_xy_m", [])
        if len(poly) < 3:
            continue
        zb = b.get("z_bounds_m", [0.0, 12.0])
        h = max(4.5, min(28.0, float(zb[1]) if len(zb) >= 2 else 11.0))
        bot = [bm_b.verts.new((p[0], p[1], 0.0)) for p in poly]
        top = [bm_b.verts.new((p[0], p[1], h)) for p in poly]
        try:
            bm_b.faces.new(top)
            for i in range(len(poly)):
                j = (i + 1) % len(poly)
                bm_b.faces.new((bot[i], bot[j], top[j], top[i]))
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
    me_b = bpy.data.meshes.new("_Preview_Buildings_Mesh")
    bm_b.to_mesh(me_b)
    bm_b.free()
    me_b.materials.append(bldg_mat)
    b_obj = bpy.data.objects.new("_Preview_Buildings", me_b)
    preview_col.objects.link(b_obj)

    cam_d = bpy.data.cameras.new("Audit_Camera")
    cam_o = bpy.data.objects.new("Audit_Camera", cam_d)
    preview_col.objects.link(cam_o)
    scene.camera = cam_o

    def render_persp(fname: str, loc, target, lens=35.0, res=(1920, 1080), samples=48):
        cam_d.type = "PERSP"
        cam_d.lens = lens
        cam_d.clip_start = 0.1
        cam_d.clip_end = 4000.0
        cam_o.location = Vector(loc)
        cam_o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.render.resolution_x, scene.render.resolution_y = res
        scene.cycles.samples = samples
        out_p = AUDIT_DIR / fname
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered: {out_p}")

    # 1. Full Top-Down Orthographic Corridor Overview
    # Compute bounding box of our corridor static geometry
    xs, ys = [], []
    for o in bpy.data.collections[COLLECTION_NAME].objects:
        if o.type == "MESH" and o.data and len(o.data.vertices) > 0:
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                xs.append(w.x)
                ys.append(w.y)
    cx = 0.5 * (min(xs) + max(xs))
    cy = 0.5 * (min(ys) + max(ys))
    span_x = max(xs) - min(xs)
    span_y = max(ys) - min(ys)
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = max(span_x * 1.06, span_y * 1.55)
    cam_d.clip_start = 1.0
    cam_d.clip_end = 4000.0
    cam_o.location = Vector((cx, cy, 1200.0))
    cam_o.rotation_euler = (0.0, 0.0, 0.0)
    scene.render.resolution_x, scene.render.resolution_y = (2048, 1360)
    scene.cycles.samples = 40
    out_top = AUDIT_DIR / "01_topdown_corridor_overview.png"
    scene.render.filepath = str(out_top)
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {out_top}")

    # Locate hero intersections dynamically from road_intersections.json
    p_stad_nw, _ = _find_intersection_xy(ri, "stadium", "northwestern", (245.0, 392.0))
    p_stad_univ, _ = _find_intersection_xy(ri, "stadium", "university", (-162.0, 392.0))
    p_nw_grant, _ = _find_intersection_xy(ri, "northwestern", "grant", (285.0, 145.0))
    p_stad_jischke, _ = _find_intersection_xy(ri, "stadium", "jischke", (-705.0, 392.0))
    p_rb = (15.63, 814.55)
    print(f"Hero camera anchors: Stad&NW={p_stad_nw}, Stad&Univ={p_stad_univ}, NW&Grant={p_nw_grant}, Stad&Jischke={p_stad_jischke}, RB01={p_rb}")

    # 2. Eye-level: W Stadium Ave & Northwestern Ave (major signalized arterial junction)
    render_persp("02_eye_stadium_northwestern.png",
                 (p_stad_nw[0] - 42.0, p_stad_nw[1] - 18.0, 3.6),
                 (p_stad_nw[0] + 4.0, p_stad_nw[1] + 4.0, 1.8),
                 lens=30.0, samples=56)

    # 3. Eye-level: W Stadium Ave & University St (Armstrong / Mackey / Cary Quad corridor + bike lanes)
    render_persp("03_eye_stadium_university_armstrong.png",
                 (p_stad_univ[0] + 42.0, p_stad_univ[1] - 14.0, 3.2),
                 (p_stad_univ[0] - 6.0, p_stad_univ[1] + 2.0, 1.6),
                 lens=32.0, samples=56)

    # 4. Eye-level: Northwestern Ave & N Grant St (4-lane arterial corridor looking NW past Grant & medians)
    render_persp("04_eye_northwestern_grant.png",
                 (p_nw_grant[0] + 18.0, p_nw_grant[1] - 28.0, 4.2),
                 (p_nw_grant[0] - 22.0, p_nw_grant[1] + 28.0, 2.0),
                 lens=30.0, samples=56)

    # 5. Eye-level oblique: Roundabout 01 (North Athletics / Ross-Ade — brick truck apron + lush turf island)
    render_persp("05_eye_roundabout_north_athletics.png",
                 (p_rb[0] - 28.0, p_rb[1] - 26.0, 8.5),
                 (p_rb[0], p_rb[1], 0.5),
                 lens=34.0, samples=56)

    # 6. Eye-level: W Stadium Ave & Martin Jischke Dr (west campus collector junction)
    render_persp("06_eye_stadium_jischke.png",
                 (p_stad_jischke[0] + 38.0, p_stad_jischke[1] - 16.0, 3.2),
                 (p_stad_jischke[0] - 4.0, p_stad_jischke[1] + 2.0, 1.6),
                 lens=32.0, samples=56)

    # 7. Close-up 1: Signalized Corner — 6" Curb Fillet, Sloped ADA Ramp, Crosswalk, Storm Grate & Mast-Arm Signal
    render_persp("07_closeup_curb_ada_signal_grate.png",
                 (p_stad_nw[0] - 18.5, p_stad_nw[1] - 14.5, 2.2),
                 (p_stad_nw[0] - 4.0, p_stad_nw[1] + 4.0, 1.1),
                 lens=42.0, samples=64)

    # 8. Close-up 2: W Stadium Ave Green Acrylic Bike Lane, Crosswalk, Street LED & Corridor Detail
    render_persp("08_closeup_bikelane_crosswalk_detail.png",
                 (p_stad_univ[0] + 24.0, p_stad_univ[1] - 7.5, 2.0),
                 (p_stad_univ[0] + 4.0, p_stad_univ[1] + 1.0, 0.8),
                 lens=42.0, samples=64)


if __name__ == "__main__":
    argv = sys.argv
    extra = argv[argv.index("--") + 1:] if "--" in argv else []
    build_corridor()
    if "--render-audit" in extra:
        render_audit_views()
