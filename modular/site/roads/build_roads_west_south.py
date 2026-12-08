#!/usr/bin/env python3
"""
Build Wave 1 Road Corridor Module: roads_west_south
Outputs:
  - modular/site/roads/roads_west_south.blend  (exported collection: Roads_West_South)
  - research/campus_environment/curbs/roads_west_south_curbs.json
  - (optional --render-audit) audit/site/roads_west_south/*.png

Scope:
  Builds ONLY the 162 OSM ways assigned to `roads_west_south` in
  `research/campus_environment/road_intersections.json` (Martin Jischke Dr,
  MacArthur Dr, McCormick Rd, Harrison St, Wood St / 1st-3rd St vehicular
  segments, Williams St, Nimitz Dr, Airport Rd, Gates Rd, Old US 231, etc.),
  honoring `primary_owner_corridor` & `stop_bar_offset_m` for seamless
  cross-corridor stitching with zero Z-fighting and zero building clipping.

Usage (from repo root via WSL):
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
      --background --factory-startup \
      --python modular/site/roads/build_roads_west_south.py -- [--render-audit] < /dev/null
"""
from __future__ import annotations

import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parents[3]
ENV_DIR = ROOT / "research" / "campus_environment"
RI_PATH = ENV_DIR / "road_intersections.json"
OSM_PATH = ENV_DIR / "osm_campus_full.json"
MASK_PATH = ENV_DIR / "building_footprints_mask.json"

MAT_LIB_ABS = ROOT / "modular" / "site" / "libraries" / "campus_materials_library.blend"
PROP_LIB_ABS = ROOT / "modular" / "site" / "libraries" / "campus_props_library.blend"
MAT_LIB_REL = "//../libraries/campus_materials_library.blend"
PROP_LIB_REL = "//../libraries/campus_props_library.blend"

OUT_BLEND = ROOT / "modular" / "site" / "roads" / "roads_west_south.blend"
OUT_CURBS = ENV_DIR / "curbs" / "roads_west_south_curbs.json"
AUDIT_DIR = ROOT / "audit" / "site" / "roads_west_south"

CORRIDOR_ID = "roads_west_south"
COLLECTION_NAME = "Roads_West_South"

# Campus metric bounds (8.33 km^2)
CAMPUS_MIN_X, CAMPUS_MAX_X = -1500.0, 1900.0
CAMPUS_MIN_Y, CAMPUS_MAX_Y = -1250.0, 1200.0

# Strict Section 3.2 Z-stack
Z_SUBGRADE_EMBED = -0.025
Z_GUTTER = 0.000
Z_CROWN = 0.025
Z_PAINT_OFFSET = 0.005  # flush thermoplastic thickness above exact local asphalt (+0.005..+0.008m, zero plank shadow!)
Z_CURB_TOP = 0.150
Z_MEDIAN_TURF = 0.154
Z_MEDIAN_BRICK = 0.152
CURB_WIDTH = 0.18
GUTTER_WIDTH = 0.30

# Linked material names from campus_materials_library.blend
REQUIRED_MATERIALS = [
    "Mat_Asphalt_Road_Weathered",
    "Mat_Asphalt_Road_Fresh",
    "Mat_Asphalt_CycleTrack_Smooth",
    "Mat_Paint_White_Thermoplastic",
    "Mat_Paint_Yellow_DoubleLine",
    "Mat_Paint_Crosswalk_White",
    "Mat_Paint_BikeLane_Green",
    "Mat_ThirdSt_GoldStripe",
    "Mat_Concrete_Curb_Weathered",
    "Mat_Concrete_Sidewalk_Sawcut_5ft",
    "Mat_Brick_Purdue_Herringbone",
    "Mat_Brick_Purdue_SoldierBorder",
    "Mat_Turf_Midwest_Lush",
]

# Linked prop collections from campus_props_library.blend
REQUIRED_PROPS = [
    "Prop_TrafficSignal_MastArm",
    "Prop_Pedestrian_CrossingBeacon",
    "Prop_StopSign_Post",
    "Prop_StreetSign_Post",
    "Prop_Lamp_StreetLED_Single",
    "Prop_Lamp_StreetLED_Double",
    "Prop_CityBus_Shelter",
    "Prop_StormGrate_Curb",
    "Prop_FireHydrant_WL",
]


# =============================================================================
# 1. 2D GEOMETRY & BUILDING CLEARANCE SPATIAL INDEX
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


def point_to_poly_dist(x: float, y: float, poly: list[list[float]]) -> float:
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


class BuildingClearanceIndex:
    """Fast 50 m grid spatial index over building_footprints_mask.json."""

    def __init__(self, mask_path: Path, cell_size: float = 50.0):
        data = json.loads(mask_path.read_text(encoding="utf-8"))
        self.buildings = [b for b in data.get("buildings", []) if b.get("in_campus_bounds", True)]
        self.cell = cell_size
        self.grid: dict[tuple[int, int], list[dict[str, Any]]] = defaultdict(list)
        pad = 12.0
        for b in self.buildings:
            bb = b["footprint_bbox_xy_m"]
            for gx in range(math.floor((bb[0] - pad) / cell_size), math.floor((bb[1] + pad) / cell_size) + 1):
                for gy in range(math.floor((bb[2] - pad) / cell_size), math.floor((bb[3] + pad) / cell_size) + 1):
                    self.grid[(gx, gy)].append(b)

    def clearance(self, x: float, y: float) -> float:
        """Return signed-like distance: 0.0 if inside building, else min distance to nearest building edge."""
        cands = self.grid.get((math.floor(x / self.cell), math.floor(y / self.cell)), ())
        min_d = float("inf")
        for b in cands:
            bb = b["footprint_bbox_xy_m"]
            if x < bb[0] - 10.0 or x > bb[1] + 10.0 or y < bb[2] - 10.0 or y > bb[3] + 10.0:
                continue
            poly = b["polygon_xy_m"]
            if point_in_polygon(x, y, poly):
                return 0.0
            d = point_to_poly_dist(x, y, poly)
            if d < min_d:
                min_d = d
        return min_d

    def is_clear(self, x: float, y: float, min_clearance: float = 0.55) -> bool:
        return self.clearance(x, y) >= min_clearance


def clip_segment_to_box(
    p0: tuple[float, float],
    p1: tuple[float, float],
    xmin: float,
    xmax: float,
    ymin: float,
    ymax: float,
) -> tuple[tuple[float, float], tuple[float, float]] | None:
    """Liang-Barsky 2D segment clip to axis-aligned box."""
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for p, q in (
        (-dx, x0 - xmin),
        (dx, xmax - x0),
        (-dy, y0 - ymin),
        (dy, ymax - y0),
    ):
        if abs(p) < 1e-12:
            if q < 0:
                return None
        else:
            r = q / p
            if p < 0:
                if r > t1:
                    return None
                if r > t0:
                    t0 = r
            else:
                if r < t0:
                    return None
                if r < t1:
                    t1 = r
    return (x0 + t0 * dx, y0 + t0 * dy), (x0 + t1 * dx, y0 + t1 * dy)


def clip_polyline_to_campus(pts: list[tuple[float, float]]) -> list[list[tuple[float, float]]]:
    """Clip an open polyline to campus bounds, returning 0..k clipped sub-polylines."""
    out: list[list[tuple[float, float]]] = []
    cur: list[tuple[float, float]] = []
    for i in range(len(pts) - 1):
        clipped = clip_segment_to_box(
            pts[i], pts[i + 1],
            CAMPUS_MIN_X + 0.5, CAMPUS_MAX_X - 0.5,
            CAMPUS_MIN_Y + 0.5, CAMPUS_MAX_Y - 0.5,
        )
        if clipped is None:
            if len(cur) >= 2:
                out.append(cur)
            cur = []
            continue
        a, b = clipped
        if not cur:
            cur = [a, b]
        else:
            if math.hypot(cur[-1][0] - a[0], cur[-1][1] - a[1]) < 0.05:
                cur.append(b)
            else:
                if len(cur) >= 2:
                    out.append(cur)
                cur = [a, b]
    if len(cur) >= 2:
        out.append(cur)
    return out


def polyline_length(pts: list[tuple[float, float]]) -> float:
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def trim_polyline_start(pts: list[tuple[float, float]], dist: float) -> list[tuple[float, float]]:
    if dist <= 1e-4 or len(pts) < 2:
        return list(pts)
    rem = dist
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        seg = math.hypot(bx - ax, by - ay)
        if seg < 1e-6:
            continue
        if rem < seg - 1e-4:
            t = rem / seg
            return [(ax + t * (bx - ax), ay + t * (by - ay))] + list(pts[i + 1:])
        rem -= seg
    return []


def trim_polyline_end(pts: list[tuple[float, float]], dist: float) -> list[tuple[float, float]]:
    if dist <= 1e-4 or len(pts) < 2:
        return list(pts)
    rev = list(reversed(pts))
    trimmed = trim_polyline_start(rev, dist)
    return list(reversed(trimmed))


def resample_polyline(pts: list[tuple[float, float]], max_step: float = 8.0) -> list[tuple[float, float]]:
    """Clean collinear duplicates and subdivide long segments so curbs/crowns follow curves smoothly."""
    clean = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - clean[-1][0], p[1] - clean[-1][1]) >= 0.25:
            clean.append(p)
    if len(clean) < 2:
        return clean
    out = [clean[0]]
    for i in range(len(clean) - 1):
        ax, ay = clean[i]
        bx, by = clean[i + 1]
        d = math.hypot(bx - ax, by - ay)
        n = max(1, int(math.ceil(d / max_step)))
        for k in range(1, n + 1):
            t = k / n
            out.append((ax + t * (bx - ax), ay + t * (by - ay)))
    return out


def compute_polyline_frames(pts: list[tuple[float, float]]) -> tuple[list[tuple[float, float]], list[tuple[float, float]], list[float]]:
    """Compute unit tangents T, right-hand normals R = (Ty, -Tx), and miter scales along a polyline."""
    n = len(pts)
    seg_t: list[tuple[float, float]] = []
    for i in range(n - 1):
        dx = pts[i + 1][0] - pts[i][0]
        dy = pts[i + 1][1] - pts[i][1]
        L = math.hypot(dx, dy)
        if L < 1e-8:
            seg_t.append((1.0, 0.0))
        else:
            seg_t.append((dx / L, dy / L))
    tangents: list[tuple[float, float]] = []
    normals: list[tuple[float, float]] = []
    miters: list[float] = []
    for i in range(n):
        if i == 0:
            tx, ty = seg_t[0]
            nx, ny = ty, -tx
            m = 1.0
        elif i == n - 1:
            tx, ty = seg_t[-1]
            nx, ny = ty, -tx
            m = 1.0
        else:
            t0x, t0y = seg_t[i - 1]
            t1x, t1y = seg_t[i]
            n0x, n0y = t0y, -t0x
            n1x, n1y = t1y, -t1x
            bx, by = n0x + n1x, n0y + n1y
            bl = math.hypot(bx, by)
            if bl < 1e-5:
                nx, ny = n0x, n0y
                m = 1.0
            else:
                nx, ny = bx / bl, by / bl
                dot = max(0.35, nx * n0x + ny * n0y)
                m = min(1.8, 1.0 / dot)
            tx, ty = (t0x + t1x), (t0y + t1y)
            tl = math.hypot(tx, ty)
            tx, ty = (tx / tl, ty / tl) if tl > 1e-6 else (t0x, t0y)
        tangents.append((tx, ty))
        normals.append((nx, ny))
        miters.append(m)
    return tangents, normals, miters


def sample_point_on_polyline(pts: list[tuple[float, float]], s_dist: float) -> tuple[tuple[float, float], tuple[float, float]] | None:
    """Return ((x, y), (tx, ty)) at arc-length s_dist along polyline."""
    if len(pts) < 2 or s_dist < 0:
        return None
    acc = 0.0
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        seg = math.hypot(bx - ax, by - ay)
        if seg < 1e-8:
            continue
        if acc + seg >= s_dist - 1e-6:
            t = max(0.0, min(1.0, (s_dist - acc) / seg))
            return (ax + t * (bx - ax), ay + t * (by - ay)), ((bx - ax) / seg, (by - ay) / seg)
        acc += seg
    return None


def crown_z(u_norm: float, crown_h: float = Z_CROWN) -> float:
    """Parabolic road crown: 0.000 m at |u_norm|=1 (gutter), +crown_h at u_norm=0 (centerline)."""
    u = max(-1.0, min(1.0, u_norm))
    return crown_h * (1.0 - u * u)


# =============================================================================
# 2. MULTI-MATERIAL MERGED BMESH ACCUMULATOR (WITH BUILDING CLEARANCE GUARD)
# =============================================================================

class RoadMeshAccumulator:
    """Accumulates clean static road/curb/marking geometry with automatic building-clipping guard."""

    def __init__(self, name: str, mat_map: dict[str, bpy.types.Material], bldg_idx: BuildingClearanceIndex,
                 clearance_m: float = 0.05):
        self.name = name
        self.mat_map = mat_map
        self.bldg_idx = bldg_idx
        self.clearance_m = clearance_m
        self.bm = bmesh.new()
        self._mat_order: list[bpy.types.Material] = []
        self._mat_idx: dict[str, int] = {}
        self.skipped_bldg_faces = 0

    def mat_id(self, mat_name: str) -> int:
        if mat_name not in self._mat_idx:
            self._mat_idx[mat_name] = len(self._mat_order)
            self._mat_order.append(self.mat_map[mat_name])
        return self._mat_idx[mat_name]

    def _verts_safe(self, coords: list[tuple[float, float, float]]) -> bool:
        cx = sum(c[0] for c in coords) / len(coords)
        cy = sum(c[1] for c in coords) / len(coords)
        cz = sum(c[2] for c in coords) / len(coords)
        if cz > 0.003:
            if not self.bldg_idx.is_clear(cx, cy, self.clearance_m):
                self.skipped_bldg_faces += 1
                return False
        return True

    def add_quad(self, p0, p1, p2, p3, mat_name: str, smooth: bool = False):
        coords = [p0, p1, p2, p3]
        if not self._verts_safe(coords):
            return
        # Ensure upward or valid non-degenerate quad
        v0 = Vector(p0)
        v1 = Vector(p1)
        v2 = Vector(p2)
        v3 = Vector(p3)
        if (v1 - v0).cross(v2 - v0).length + (v2 - v0).cross(v3 - v0).length < 1e-6:
            return
        verts = [self.bm.verts.new(c) for c in coords]
        try:
            f = self.bm.faces.new(verts)
            f.material_index = self.mat_id(mat_name)
            f.smooth = smooth
        except ValueError:
            pass

    def add_poly(self, coords: list[tuple[float, float, float]], mat_name: str, smooth: bool = False):
        if len(coords) < 3:
            return
        if not self._verts_safe(coords):
            return
        verts = [self.bm.verts.new(c) for c in coords]
        try:
            f = self.bm.faces.new(verts)
            f.material_index = self.mat_id(mat_name)
            f.smooth = smooth
            # Ensure upward normal for horizontal slabs
            if f.normal.z < -0.5:
                f.normal_flip()
        except ValueError:
            pass

    def add_fan_poly(self, center: tuple[float, float, float], ring: list[tuple[float, float, float]],
                     mat_name: str, smooth: bool = False):
        """Triangulate a star-shaped polygon cleanly around center (avoids concave N-gon shading glitches)."""
        n = len(ring)
        if n < 3:
            return
        # Check orientation of ring in XY; ensure CCW so triangles point +Z
        area2 = 0.0
        for i in range(n):
            x0, y0, _ = ring[i]
            x1, y1, _ = ring[(i + 1) % n]
            area2 += x0 * y1 - x1 * y0
        pts = ring if area2 >= 0 else list(reversed(ring))
        mid = self.mat_id(mat_name)
        for i in range(n):
            a = pts[i]
            b = pts[(i + 1) % n]
            tri = [center, a, b]
            if not self._verts_safe(tri):
                continue
            if (Vector(a) - Vector(center)).cross(Vector(b) - Vector(center)).length < 1e-6:
                continue
            try:
                f = self.bm.faces.new([self.bm.verts.new(c) for c in tri])
                f.material_index = mid
                f.smooth = smooth
            except ValueError:
                pass

    def add_solid_slab(
        self,
        quad_xy: list[tuple[float, float]],
        z_bot: float = Z_GUTTER,
        z_top: float = Z_CURB_TOP,
        top_mat: str = "Mat_Concrete_Sidewalk_Sawcut_5ft",
        side_mat: str = "Mat_Concrete_Curb_Weathered",
    ):
        """Add a solid grounded 3D slab (top face + vertical perimeter skirt walls down to z_bot)."""
        if len(quad_xy) < 3:
            return
        # Ensure CCW order for consistent outward side normals
        n = len(quad_xy)
        area2 = sum(
            quad_xy[i][0] * quad_xy[(i + 1) % n][1] - quad_xy[(i + 1) % n][0] * quad_xy[i][1]
            for i in range(n)
        )
        pts = list(quad_xy) if area2 >= 0 else list(reversed(quad_xy))
        top_ring = [(p[0], p[1], z_top) for p in pts]
        self.add_poly(top_ring, top_mat)
        for i in range(n):
            a = pts[i]
            b = pts[(i + 1) % n]
            self.add_quad(
                (a[0], a[1], z_bot),
                (b[0], b[1], z_bot),
                (b[0], b[1], z_top),
                (a[0], a[1], z_top),
                side_mat,
            )

    def add_extruded_profile(
        self,
        pts: list[tuple[float, float]],
        normals: list[tuple[float, float]],
        miters: list[float],
        profile: list[tuple[float, float]],  # list of (signed_offset_along_R, z)
        mat_name: str,
        cap_ends: bool = True,
        closed: bool = False,
        smooth: bool = False,
    ):
        """Sweep a 2D cross-section profile along a polyline (e.g. crowned roadway or 6-inch curb)."""
        n = len(pts)
        k = len(profile)
        if n < 2 or k < 2:
            return
        mid = self.mat_id(mat_name)
        rows: list[list[tuple[float, float, float]]] = []
        for i in range(n):
            px, py = pts[i]
            nx, ny = normals[i]
            m = miters[i]
            row = [(px + nx * (off * m), py + ny * (off * m), z) for (off, z) in profile]
            rows.append(row)

        seg_count = n if closed else (n - 1)
        for i in range(seg_count):
            r0 = rows[i]
            r1 = rows[(i + 1) % n]
            for j in range(k - 1):
                p0, p1, p2, p3 = r0[j], r1[j], r1[j + 1], r0[j + 1]
                self.add_quad(p0, p1, p2, p3, mat_name, smooth=smooth)

        if cap_ends and not closed and k >= 3:
            # Start cap
            self.add_poly(list(reversed(rows[0])), mat_name, smooth=False)
            # End cap
            self.add_poly(list(rows[-1]), mat_name, smooth=False)

    def add_curb_strip(
        self,
        pts: list[tuple[float, float]],
        normals: list[tuple[float, float]],
        miters: list[float],
        side: float,  # +1.0 for right (+R), -1.0 for left (-R)
        half_w: float,
        mat_name: str = "Mat_Concrete_Curb_Weathered",
        include_gutter: bool = True,
        closed: bool = False,
    ):
        """Add realistic 6-inch chamfered concrete barrier curb (+ optional 0.30m gutter pan)."""
        # Profile ordered so outward normals face up & street-side
        # When side = +1.0 (right side), increasing offset moves outward (+R)
        # When side = -1.0 (left side), we flip offset sign and reverse profile order so normals still point up!
        s = side
        base_prof = []
        if include_gutter:
            base_prof.append((half_w - GUTTER_WIDTH, 0.002))
        base_prof.extend([
            (half_w, Z_GUTTER),
            (half_w + 0.025, 0.136),
            (half_w + 0.045, Z_CURB_TOP),
            (half_w + CURB_WIDTH, Z_CURB_TOP),
            (half_w + CURB_WIDTH, Z_SUBGRADE_EMBED),
        ])
        if s > 0:
            # For right side (+R), advancing along +T and +offset gives (-Z) normal if not ordered right->left
            # Wait: (r1[j]-r0[j]) = +T, (r0[j+1]-r0[j]) = +R; T x R = (tx,ty,0)x(ty,-tx,0) = (0,0,-1) = DOWN!
            # So to get +Z (UP) normal, profile must go from OUTER (+R) to INNER (-R) when side=+1,
            # and from INNER to OUTER when side=-1!
            prof = [(off * s, z) for (off, z) in reversed(base_prof)]
        else:
            prof = [(off * s, z) for (off, z) in base_prof]
        self.add_extruded_profile(pts, normals, miters, prof, mat_name, cap_ends=not closed, closed=closed)

    def add_paint_rect(
        self,
        center_xy: tuple[float, float],
        dir_xy: tuple[float, float],  # unit direction along length
        length: float,
        width: float,
        z_base: float,
        mat_name: str,
    ):
        tx, ty = dir_xy
        nx, ny = ty, -tx
        hl, hw = length * 0.5, width * 0.5
        cx, cy = center_xy
        z = z_base + Z_PAINT_OFFSET
        p0 = (cx - tx * hl - nx * hw, cy - ty * hl - ny * hw, z)
        p1 = (cx + tx * hl - nx * hw, cy + ty * hl - ny * hw, z)
        p2 = (cx + tx * hl + nx * hw, cy + ty * hl + ny * hw, z)
        p3 = (cx - tx * hl + nx * hw, cy - ty * hl + ny * hw, z)
        # Check winding: (p1-p0)=+T, (p3-p0)=+R -> T x R = -Z -> reverse order for +Z!
        self.add_quad(p0, p3, p2, p1, mat_name)

    def add_paint_triangle(
        self,
        base_center: tuple[float, float],
        forward_xy: tuple[float, float],
        base_w: float,
        height: float,
        z_base: float,
        mat_name: str,
    ):
        """Yield shark-tooth triangle pointing opposite forward_xy (facing approaching drivers)."""
        tx, ty = forward_xy
        nx, ny = ty, -tx
        cx, cy = base_center
        z = z_base + Z_PAINT_OFFSET
        p0 = (cx - nx * (base_w * 0.5), cy - ny * (base_w * 0.5), z)
        p1 = (cx + nx * (base_w * 0.5), cy + ny * (base_w * 0.5), z)
        p2 = (cx - tx * height, cy - ty * height, z)
        self.add_poly([p0, p1, p2], mat_name)

    def finalize(self, collection: bpy.types.Collection) -> bpy.types.Object:
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=0.002)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        # Ensure top-facing horizontal surfaces point +Z
        for f in self.bm.faces:
            if abs(f.normal.z) > 0.7 and f.normal.z < 0:
                f.normal_flip()
        mesh = bpy.data.meshes.new(f"{self.name}_Mesh")
        self.bm.to_mesh(mesh)
        self.bm.free()
        for mat in self._mat_order:
            mesh.materials.append(mat)
        obj = bpy.data.objects.new(self.name, mesh)
        collection.objects.link(obj)
        return obj


# =============================================================================
# 3. DUAL-CARRIAGEWAY DETECTION & WIDTH PROFILES
# =============================================================================

def get_way_profile(tags: dict[str, str]) -> dict[str, Any]:
    """Return realistic Purdue West Lafayette cross-section parameters for a roads_west_south way."""
    name = (tags.get("name") or "").lower()
    hw = tags.get("highway") or "residential"
    oneway = tags.get("oneway") == "yes"
    lanes_raw = tags.get("lanes")
    lanes = None
    if lanes_raw:
        try:
            lanes = max(1, int(str(lanes_raw).split(";")[0]))
        except Exception:
            lanes = None

    has_bike = False
    is_boulevard = False
    asphalt_mat = "Mat_Asphalt_Road_Weathered"

    if "jischke" in name:
        is_boulevard = True
        has_bike = True
        asphalt_mat = "Mat_Asphalt_Road_Weathered"
        if oneway:
            n_lanes = lanes or 1
            w = 5.4 if n_lanes == 1 else 6.6
            return {"width": w, "lanes": n_lanes, "oneway": True, "bike_lane": False,
                    "asphalt_mat": asphalt_mat, "is_boulevard": True, "major": True}
        return {"width": 10.6, "lanes": 2, "oneway": False, "bike_lane": True,
                "asphalt_mat": asphalt_mat, "is_boulevard": True, "major": True}

    if "harrison" in name:
        asphalt_mat = "Mat_Asphalt_Road_Weathered"
        if oneway:
            n_lanes = lanes or 2
            # Uniform 6.4m dual-carriageway width (eliminates abrupt curb step at roundabout exit)
            w = 6.4 if n_lanes <= 2 else 7.8
            return {"width": w, "lanes": max(2, n_lanes), "oneway": True, "bike_lane": False,
                    "asphalt_mat": asphalt_mat, "is_boulevard": True, "major": True}
        return {"width": 9.4, "lanes": 2, "oneway": False, "bike_lane": True,
                "asphalt_mat": asphalt_mat, "is_boulevard": False, "major": True}

    if "mccormick" in name or "airport" in name:
        return {"width": 9.6, "lanes": 2, "oneway": oneway, "bike_lane": True,
                "asphalt_mat": "Mat_Asphalt_Road_Weathered", "is_boulevard": False, "major": True}

    if "macarthur" in name:
        return {"width": 9.2, "lanes": 2, "oneway": False, "bike_lane": True,
                "asphalt_mat": "Mat_Asphalt_Road_Weathered", "is_boulevard": False, "major": True}

    if "williams" in name or "231" in name:
        if oneway:
            n_lanes = lanes or 2
            w = 6.6 if n_lanes >= 2 else 4.8
            return {"width": w, "lanes": n_lanes, "oneway": True, "bike_lane": False,
                    "asphalt_mat": "Mat_Asphalt_Road_Weathered", "is_boulevard": True, "major": True}
        return {"width": 9.4, "lanes": 2, "oneway": False, "bike_lane": True,
                "asphalt_mat": "Mat_Asphalt_Road_Weathered", "is_boulevard": False, "major": True}

    if "3rd street" in name or "third street" in name:
        if oneway:
            return {"width": 5.4, "lanes": lanes or 1, "oneway": True, "bike_lane": False,
                    "asphalt_mat": "Mat_Asphalt_Road_Weathered", "is_boulevard": False, "major": True}
        w = 10.0 if (lanes and lanes >= 3) else 9.0
        return {"width": w, "lanes": lanes or 2, "oneway": False, "bike_lane": True,
                "asphalt_mat": "Mat_Asphalt_Road_Weathered", "is_boulevard": False, "major": True}

    if "nimitz" in name or "1st street" in name or "gates" in name:
        if oneway:
            return {"width": 4.8, "lanes": 1, "oneway": True, "bike_lane": False,
                    "asphalt_mat": "Mat_Asphalt_Road_Weathered", "is_boulevard": False, "major": True}
        return {"width": 8.6, "lanes": 2, "oneway": False, "bike_lane": "1st" in name or "nimitz" in name,
                "asphalt_mat": "Mat_Asphalt_Road_Weathered", "is_boulevard": False, "major": True}

    if "hort" in name:
        # Tight building clearance (4.20 m at one house) -> keep compact residential width
        return {"width": 6.4, "lanes": 2, "oneway": False, "bike_lane": False,
                "asphalt_mat": "Mat_Asphalt_Road_Weathered", "is_boulevard": False, "major": False}

    if hw in ("primary", "secondary"):
        if oneway:
            return {"width": 6.4 if (lanes or 2) >= 2 else 4.6, "lanes": lanes or 2, "oneway": True,
                    "bike_lane": False, "asphalt_mat": "Mat_Asphalt_Road_Weathered", "is_boulevard": True, "major": True}
        return {"width": 9.4, "lanes": lanes or 2, "oneway": False, "bike_lane": False,
                "asphalt_mat": "Mat_Asphalt_Road_Weathered", "is_boulevard": False, "major": True}

    if hw == "tertiary":
        if oneway:
            return {"width": 5.2, "lanes": lanes or 1, "oneway": True, "bike_lane": False,
                    "asphalt_mat": "Mat_Asphalt_Road_Weathered", "is_boulevard": False, "major": True}
        return {"width": 8.8, "lanes": lanes or 2, "oneway": False, "bike_lane": False,
                "asphalt_mat": "Mat_Asphalt_Road_Weathered", "is_boulevard": False, "major": True}

    if hw == "service":
        return {"width": 5.2, "lanes": 1, "oneway": oneway, "bike_lane": False,
                "asphalt_mat": "Mat_Asphalt_Road_Weathered", "is_boulevard": False, "major": False}

    # Standard campus residential / unclassified
    if oneway:
        return {"width": 4.8, "lanes": 1, "oneway": True, "bike_lane": False,
                "asphalt_mat": "Mat_Asphalt_Road_Weathered", "is_boulevard": False, "major": False}
    return {"width": 7.6, "lanes": 2, "oneway": False, "bike_lane": False,
            "asphalt_mat": "Mat_Asphalt_Road_Weathered", "is_boulevard": False, "major": False}


class DualCarriagewayHelper:
    """Finds opposing parallel oneway carriageways (e.g. Harrison St, Martin Jischke Dr, Williams St, US-231)
    so inner half-widths clamp cleanly and raised landscaped medians are generated between them."""

    def __init__(self, oneway_segments: list[dict[str, Any]]):
        self.segs = oneway_segments  # each: {pts, name, seg_id, width}
        # Precompute segment chunks for fast lookup
        self.chunks: list[tuple[float, float, float, float, float, float, int, str]] = []
        for s in oneway_segments:
            pts = s["pts"]
            for i in range(len(pts) - 1):
                ax, ay = pts[i]
                bx, by = pts[i + 1]
                dx, dy = bx - ax, by - ay
                L = math.hypot(dx, dy)
                if L < 0.2:
                    continue
                self.chunks.append((ax, ay, bx, by, dx / L, dy / L, s["seg_id"], s["name"]))

    def query_opposing(self, x: float, y: float, tx: float, ty: float, seg_id: int, max_dist: float = 22.0) -> tuple[float, tuple[float, float]] | None:
        """Find nearest opposing-direction carriageway point (dot(T1, T2) < -0.75) on the LEFT (-R) side."""
        best_d = max_dist
        best_pt = None
        # Left normal = (-ty, tx)
        lx, ly = -ty, tx
        for ax, ay, bx, by, otx, oty, osid, _oname in self.chunks:
            if osid == seg_id:
                continue
            if tx * otx + ty * oty > -0.72:
                continue
            # Quick bbox reject
            if x < min(ax, bx) - max_dist or x > max(ax, bx) + max_dist:
                continue
            if y < min(ay, by) - max_dist or y > max(ay, by) + max_dist:
                continue
            dx, dy = bx - ax, by - ay
            d2 = dx * dx + dy * dy
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / d2))
            px, py = ax + t * dx, ay + t * dy
            vx, vy = px - x, py - y
            d = math.hypot(vx, vy)
            if d < best_d and d > 2.5:
                # Must lie predominantly on the left side (median side for right-hand traffic)
                if (vx * lx + vy * ly) / d > 0.55:
                    best_d = d
                    best_pt = (px, py)
        if best_pt is None:
            return None
        return best_d, best_pt


# =============================================================================
# 4. ROUNDABOUT BUILDER (HARRISON/JISCHKE & WILLIAMS/RIVER RD)
# =============================================================================

def stitch_roundabout_loops(rb_ways: list[dict[str, Any]]) -> list[list[tuple[float, float]]]:
    """Stitch connected OSM junction=roundabout ways into closed CCW loops."""
    # Build adjacency from start_nid -> way
    remaining = list(rb_ways)
    loops: list[list[tuple[float, float]]] = []
    while remaining:
        w0 = remaining.pop(0)
        chain_pts = [tuple(p) for p in w0["xy_m"]]
        start_nid = w0["node_ids"][0]
        end_nid = w0["node_ids"][-1]
        changed = True
        while changed and end_nid != start_nid:
            changed = False
            for idx, w in enumerate(remaining):
                if w["node_ids"][0] == end_nid:
                    chain_pts.extend(tuple(p) for p in w["xy_m"][1:])
                    end_nid = w["node_ids"][-1]
                    remaining.pop(idx)
                    changed = True
                    break
                elif w["node_ids"][-1] == end_nid:
                    chain_pts.extend(tuple(p) for p in reversed(w["xy_m"][:-1]))
                    end_nid = w["node_ids"][0]
                    remaining.pop(idx)
                    changed = True
                    break
        if len(chain_pts) >= 4:
            # Remove duplicate closing point
            if math.hypot(chain_pts[0][0] - chain_pts[-1][0], chain_pts[0][1] - chain_pts[-1][1]) < 0.5:
                chain_pts.pop()
            # Ensure CCW winding
            area2 = sum(
                chain_pts[i][0] * chain_pts[(i + 1) % len(chain_pts)][1]
                - chain_pts[(i + 1) % len(chain_pts)][0] * chain_pts[i][1]
                for i in range(len(chain_pts))
            )
            if area2 < 0:
                chain_pts.reverse()
            loops.append(chain_pts)
    return loops


def smooth_closed_loop(pts: list[tuple[float, float]], target_segs: int = 48) -> list[tuple[float, float]]:
    """Resample a closed OSM roundabout polygon evenly around its perimeter."""
    n = len(pts)
    cum = [0.0]
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = cum[-1]
    if total < 5.0:
        return pts
    out = []
    for k in range(target_segs):
        s = (k / target_segs) * total
        for i in range(n):
            if cum[i] <= s <= cum[i + 1] + 1e-6:
                seg = max(1e-8, cum[i + 1] - cum[i])
                t = (s - cum[i]) / seg
                a, b = pts[i], pts[(i + 1) % n]
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
                break
    return out


def build_roundabout(
    rb_idx: int,
    raw_loop: list[tuple[float, float]],
    approach_anchors: list[tuple[float, float]],
    asphalt_acc: RoadMeshAccumulator,
    curb_acc: RoadMeshAccumulator,
    paint_acc: RoadMeshAccumulator,
    curb_export: dict[str, Any],
    prop_placer: "PropPlacer",
):
    """Build full Purdue-authentic roundabout: crowned circulatory ring, red-brick mountable truck apron,
    6-inch concrete central island curb, lush turf mound, outer curbs with approach openings, & LED lighting."""
    loop = smooth_closed_loop(raw_loop, target_segs=56)
    n = len(loop)
    cx = sum(p[0] for p in loop) / n
    cy = sum(p[1] for p in loop) / n

    # Compute outward unit radial normals (for CCW loop, right-hand normal R = (Ty, -Tx) points OUTWARD!)
    normals = []
    for i in range(n):
        prev_p = loop[(i - 1) % n]
        next_p = loop[(i + 1) % n]
        tx = next_p[0] - prev_p[0]
        ty = next_p[1] - prev_p[1]
        tl = math.hypot(tx, ty)
        tx, ty = (tx / tl, ty / tl) if tl > 1e-6 else (1.0, 0.0)
        normals.append((ty, -tx))  # outward

    half_circ = 3.20   # 6.40 m wide circulatory roadway
    apron_w = 2.40     # 2.40 m mountable red-brick truck apron inside circulatory lane

    # Rings from outermost to center:
    # outer_edge: +half_circ (Z=0.000)
    # mid_out:    +half_circ*0.5 (Z=0.019)
    # center_crn: 0.0 (Z=0.025)
    # mid_in:     -half_circ*0.5 (Z=0.019)
    # inner_edge: -half_circ (Z=0.000)
    # apron_lip:  -(half_circ + 0.15) (Z=0.055)  # mountable rolled concrete lip
    # apron_in:   -(half_circ + apron_w) (Z=0.115) # red brick truck apron sloping up
    # island_curb_top_out: -(half_circ + apron_w + 0.04) (Z=0.150)
    # island_curb_top_in:  -(half_circ + apron_w + 0.22) (Z=0.150)
    def offset_ring(off: float, z: float) -> list[tuple[float, float, float]]:
        return [(loop[i][0] + normals[i][0] * off, loop[i][1] + normals[i][1] * off, z) for i in range(n)]

    r_out = offset_ring(+half_circ, Z_GUTTER)
    r_mo = offset_ring(+half_circ * 0.5, crown_z(0.5))
    r_c = offset_ring(0.0, Z_CROWN)
    r_mi = offset_ring(-half_circ * 0.5, crown_z(0.5))
    r_in = offset_ring(-half_circ, Z_GUTTER)

    # 1. Circulatory Asphalt Surface (matched weathered asphalt across roundabout throat for zero brightness seam!)
    asphalt_strips = [r_out, r_mo, r_c, r_mi, r_in]
    for s in range(len(asphalt_strips) - 1):
        a_ring = asphalt_strips[s]
        b_ring = asphalt_strips[s + 1]
        for i in range(n):
            j = (i + 1) % n
            # Winding: a_ring is outer, b_ring is inner; CCW advancing i->j means (a[i], a[j], b[j], b[i]) points +Z!
            asphalt_acc.add_quad(a_ring[i], a_ring[j], b_ring[j], b_ring[i], "Mat_Asphalt_Road_Weathered")

    # 2. Inner Rolled Concrete Apron Lip + Red-Brick Mountable Truck Apron + 6-inch Central Island Curb + Lush Turf Mound
    r_lip_top = offset_ring(-(half_circ + 0.18), 0.058)
    r_apron_in = offset_ring(-(half_circ + apron_w), 0.112)
    r_ic_out = offset_ring(-(half_circ + apron_w + 0.04), Z_CURB_TOP)
    r_ic_in = offset_ring(-(half_circ + apron_w + 0.22), Z_CURB_TOP)
    r_turf_mid = [
        (cx + (p[0] - cx) * 0.55, cy + (p[1] - cy) * 0.55, 0.34)
        for p in r_ic_in
    ]
    center_peak = (cx, cy, 0.48)

    for i in range(n):
        j = (i + 1) % n
        curb_acc.add_quad(r_in[i], r_in[j], r_lip_top[j], r_lip_top[i], "Mat_Concrete_Curb_Weathered")
        curb_acc.add_quad(r_lip_top[i], r_lip_top[j], r_apron_in[j], r_apron_in[i], "Mat_Brick_Purdue_Herringbone")
        curb_acc.add_quad(r_apron_in[i], r_apron_in[j], r_ic_out[j], r_ic_out[i], "Mat_Concrete_Curb_Weathered")
        curb_acc.add_quad(r_ic_out[i], r_ic_out[j], r_ic_in[j], r_ic_in[i], "Mat_Concrete_Curb_Weathered")
        curb_acc.add_quad(r_ic_in[i], r_ic_in[j], r_turf_mid[j], r_turf_mid[i], "Mat_Turf_Midwest_Lush", smooth=True)
    curb_acc.add_fan_poly(center_peak, r_turf_mid, "Mat_Turf_Midwest_Lush", smooth=True)

    # 3. Circulatory White Solid Inner Edge Line & Dashed Outer Lane Ring
    r_e0 = offset_ring(-(half_circ - 0.28), crown_z(0.91) + Z_PAINT_OFFSET)
    r_e1 = offset_ring(-(half_circ - 0.14), crown_z(0.95) + Z_PAINT_OFFSET)
    for i in range(n):
        j = (i + 1) % n
        paint_acc.add_quad(r_e0[i], r_e0[j], r_e1[j], r_e1[i], "Mat_Paint_White_Thermoplastic")

    # Dashed circulatory lane divider near centerline
    r_d0 = offset_ring(+0.08, Z_CROWN + Z_PAINT_OFFSET)
    r_d1 = offset_ring(-0.08, Z_CROWN + Z_PAINT_OFFSET)
    for i in range(0, n, 2):
        j = (i + 1) % n
        paint_acc.add_quad(r_d0[i], r_d0[j], r_d1[j], r_d1[i], "Mat_Paint_White_Thermoplastic")

    # 4. Outer Perimeter 6-inch Concrete Curb (leaving generous clean openings where approach legs join!)
    curb_active = []
    for i in range(n):
        px, py = r_out[i][0], r_out[i][1]
        blocked = any(math.hypot(px - ax, py - ay) < 7.8 for (ax, ay) in approach_anchors)
        curb_active.append(not blocked)

    # Extract contiguous active curb arcs (skip short orphan stubs < 3 segments!)
    arcs: list[list[int]] = []
    cur_arc: list[int] = []
    for i in range(n):
        if curb_active[i]:
            cur_arc.append(i)
        else:
            if len(cur_arc) >= 3:
                arcs.append(cur_arc)
            cur_arc = []
    if len(cur_arc) >= 3:
        if arcs and curb_active[0] and curb_active[-1]:
            arcs[0] = cur_arc + arcs[0]
        else:
            arcs.append(cur_arc)

    for arc in arcs:
        a_pts = [loop[i] for i in arc]
        a_norms = [normals[i] for i in arc]
        # Flare both ends of each outer roundabout curb arc gently outward (smooth return fillets into approaches!)
        if len(a_pts) >= 3:
            p0, p1 = a_pts[0], a_pts[1]
            t0x, t0y = p0[0] - p1[0], p0[1] - p1[1]
            tl0 = math.hypot(t0x, t0y)
            if tl0 > 1e-4:
                t0x, t0y = t0x / tl0, t0y / tl0
                n0x, n0y = a_norms[0]
                fl_start = (p0[0] + t0x * 1.4 + n0x * 0.65, p0[1] + t0y * 1.4 + n0y * 0.65)
                a_pts = [fl_start] + a_pts
                a_norms = [(n0x, n0y)] + a_norms
            pe, pp = a_pts[-1], a_pts[-2]
            tex, tey = pe[0] - pp[0], pe[1] - pp[1]
            tle = math.hypot(tex, tey)
            if tle > 1e-4:
                tex, tey = tex / tle, tey / tle
                nex, ney = a_norms[-1]
                fl_end = (pe[0] + tex * 1.4 + nex * 0.65, pe[1] + tey * 1.4 + ney * 0.65)
                a_pts = a_pts + [fl_end]
                a_norms = a_norms + [(nex, ney)]
        a_mits = [1.0] * len(a_pts)
        curb_acc.add_curb_strip(a_pts, a_norms, a_mits, side=+1.0, half_w=half_circ,
                                mat_name="Mat_Concrete_Curb_Weathered", include_gutter=True, closed=False)
        # Export outer curb arc
        curb_export["curb_segments"].append({
            "way_id": -100 - rb_idx,
            "street_name": f"Roundabout_{rb_idx:02d}_Outer",
            "side": "outer",
            "z_curb_top_m": Z_CURB_TOP,
            "xy_m": [[round(a_pts[k][0] + a_norms[k][0] * (half_circ + CURB_WIDTH), 3),
                      round(a_pts[k][1] + a_norms[k][1] * (half_circ + CURB_WIDTH), 3)] for k in range(len(a_pts))],
        })
        # Place perimeter street LED & storm grate on longer outer curb arcs
        if len(a_pts) >= 5:
            mid_k = len(a_pts) // 2
            mx, my = a_pts[mid_k]
            nx, ny = a_norms[mid_k]
            # Street LED behind outer curb, arm pointing INWARD (-nx, -ny)
            lamp_x = mx + nx * (half_circ + CURB_WIDTH + 1.10)
            lamp_y = my + ny * (half_circ + CURB_WIDTH + 1.10)
            rot_z = math.atan2(-ny, -nx)  # +X arm points inward toward circulatory roadway
            prop_placer.place("Prop_Lamp_StreetLED_Single", (lamp_x, lamp_y, Z_CURB_TOP), rot_z,
                              f"RWS_RB{rb_idx:02d}_LED_{mid_k}", min_spacing=18.0)
            # Storm grate flush in outer gutter (+Y points outward into curb!)
            gx = mx + nx * (half_circ - 0.18)
            gy = my + ny * (half_circ - 0.18)
            g_rot = math.atan2(ny, nx) - math.pi * 0.5  # maps local +Y to outward normal (nx, ny)
            prop_placer.place("Prop_StormGrate_Curb", (gx, gy, Z_GUTTER), g_rot,
                              f"RWS_RB{rb_idx:02d}_Grate_{mid_k}", min_spacing=14.0)

    # Record roundabout rings for Wave 2/3 precincts
    curb_export["roundabout_rings"].append({
        "id": f"roundabout_rws_{rb_idx:02d}",
        "center_xy_m": [round(cx, 3), round(cy, 3)],
        "outer_curb_ring_xy_m": [[round(p[0], 3), round(p[1], 3)] for p in offset_ring(half_circ + CURB_WIDTH, 0.0)],
        "apron_outer_xy_m": [[round(p[0], 3), round(p[1], 3)] for p in r_in],
        "island_curb_ring_xy_m": [[round(p[0], 3), round(p[1], 3)] for p in r_ic_in],
    })
    curb_export["island_rings"].append({
        "id": f"roundabout_island_{rb_idx:02d}",
        "z_curb_top_m": Z_CURB_TOP,
        "xy_m": [[round(p[0], 3), round(p[1], 3)] for p in r_ic_in],
    })


# =============================================================================
# 5. PROP PLACER (COLLECTION INSTANCES ONLY, BUILDING & COLLISION GUARDED)
# =============================================================================

class PropPlacer:
    """Places linked collection instances from campus_props_library.blend with strict
    building clearance (>= 0.65 m) and anti-overlap spacing checks."""

    def __init__(self, prop_cols: dict[str, bpy.types.Collection],
                 bldg_idx: BuildingClearanceIndex,
                 col_signals: bpy.types.Collection,
                 col_lighting: bpy.types.Collection,
                 curb_acc: RoadMeshAccumulator):
        self.prop_cols = prop_cols
        self.bldg_idx = bldg_idx
        self.col_signals = col_signals
        self.col_lighting = col_lighting
        self.curb_acc = curb_acc
        self.placed: dict[str, list[tuple[float, float]]] = defaultdict(list)
        self.counts: dict[str, int] = defaultdict(int)
        self.skipped_clearance = 0

    def _add_pedestal(self, prop_name: str, x: float, y: float, z: float, rot_z_rad: float):
        """Pour a solid concrete foundation pedestal (Z = -0.025 .. +0.150 m) under every +0.150 m curbside prop
        so ZERO props ever float above Z=0 ground or +0.030 m precinct walks."""
        if z < 0.05:
            return
        if prop_name in ("Prop_CityBus_Shelter", "Prop_Lamp_StreetLED_Double", "Prop_StormGrate_Curb"):
            return
        half_sz = {
            "Prop_TrafficSignal_MastArm": 0.42,
            "Prop_Lamp_StreetLED_Single": 0.34,
            "Prop_Pedestrian_CrossingBeacon": 0.26,
            "Prop_StopSign_Post": 0.24,
            "Prop_StreetSign_Post": 0.26,
            "Prop_FireHydrant_WL": 0.28,
        }.get(prop_name, 0.28)
        c, s = math.cos(rot_z_rad), math.sin(rot_z_rad)
        quad = [
            (x + lx * c - ly * s, y + lx * s + ly * c)
            for lx, ly in ((-half_sz, -half_sz), (half_sz, -half_sz), (half_sz, half_sz), (-half_sz, half_sz))
        ]
        self.curb_acc.add_solid_slab(
            quad, z_bot=Z_SUBGRADE_EMBED, z_top=z,
            top_mat="Mat_Concrete_Curb_Weathered", side_mat="Mat_Concrete_Curb_Weathered",
        )

    def place(
        self,
        prop_name: str,
        loc_xyz: tuple[float, float, float],
        rot_z_rad: float,
        obj_name: str,
        min_spacing: float = 2.0,
        clearance_m: float = 0.70,
    ) -> bpy.types.Object | None:
        x, y, z = loc_xyz
        if not (CAMPUS_MIN_X + 2.0 <= x <= CAMPUS_MAX_X - 2.0 and CAMPUS_MIN_Y + 2.0 <= y <= CAMPUS_MAX_Y - 2.0):
            return None
        if not self.bldg_idx.is_clear(x, y, clearance_m):
            self.skipped_clearance += 1
            return None
        for px, py in self.placed[prop_name]:
            if math.hypot(x - px, y - py) < min_spacing:
                return None
        # Keep distinct upright poles cleanly separated (>= 1.65 m so STOP & RRFB poles never nearly touch!)
        if prop_name != "Prop_StormGrate_Curb":
            for pname, plist in self.placed.items():
                if pname == "Prop_StormGrate_Curb" or pname == prop_name:
                    continue
                for px, py in plist:
                    if math.hypot(x - px, y - py) < 1.65:
                        return None

        src_col = self.prop_cols[prop_name]
        inst = bpy.data.objects.new(obj_name, None)
        inst.instance_type = "COLLECTION"
        inst.instance_collection = src_col
        inst.location = (x, y, z)
        inst.rotation_euler = (0.0, 0.0, rot_z_rad)
        inst.scale = (1.0, 1.0, 1.0)

        target_col = (
            self.col_signals
            if prop_name in ("Prop_TrafficSignal_MastArm", "Prop_Pedestrian_CrossingBeacon",
                             "Prop_StopSign_Post", "Prop_StreetSign_Post")
            else self.col_lighting
        )
        target_col.objects.link(inst)
        self._add_pedestal(prop_name, x, y, z, rot_z_rad)
        self.placed[prop_name].append((x, y))
        self.counts[prop_name] += 1
        return inst


# =============================================================================
# 6. OWNED INTERSECTION BUILDER (BOX, FILLETS, ADA RAMPS, CROSSWALKS, PROPS)
# =============================================================================

def add_ada_curb_ramp(
    curb_acc: RoadMeshAccumulator,
    center_xy: tuple[float, float],
    outward_xy: tuple[float, float],  # unit vector pointing from gutter into sidewalk
    ramp_width: float,
    curb_export: dict[str, Any],
    ix_id: str,
    add_rear_landing: bool = False,
):
    """Build a solid 3D poured-concrete ADA depressed curb ramp (embedded down to Z=-0.025 m)
    with clean non-protruding flared cheeks & yellow truncated-dome tactile warning pad."""
    ox, oy = outward_xy
    tx, ty = -oy, ox  # tangent along curb
    cx, cy = center_xy
    hw = ramp_width * 0.5
    ramp_len = 1.32
    wing_w = 0.28  # compact flared concrete cheek staying cleanly inside curb gap (zero spike!)

    def pt(s_t: float, s_o: float, z: float):
        return (cx + tx * s_t + ox * s_o, cy + ty * s_t + oy * s_o, z)

    # Sloped ramp deck (gutter at d=0.02, Z=0.004 -> sidewalk at d=ramp_len, Z=0.150)
    g_l = pt(-hw, 0.02, 0.004)
    g_r = pt(+hw, 0.02, 0.004)
    t_r = pt(+hw, ramp_len, Z_CURB_TOP)
    t_l = pt(-hw, ramp_len, Z_CURB_TOP)
    curb_acc.add_quad(g_l, g_r, t_r, t_l, "Mat_Concrete_Sidewalk_Sawcut_5ft")

    # Left & right clean planar triangular flared cheeks (flush at gutter front s_o=0.02, rising to curb top at s_o=CURB_WIDTH..ramp_len!)
    # Zero non-planar quad spike!
    wl_g = pt(-(hw + wing_w), 0.02, 0.004)
    wl_c = pt(-(hw + wing_w), CURB_WIDTH, Z_CURB_TOP)
    wl_b = pt(-(hw + wing_w), ramp_len, Z_CURB_TOP)
    curb_acc.add_poly([wl_g, g_l, wl_c], "Mat_Concrete_Curb_Weathered")
    curb_acc.add_poly([wl_c, g_l, t_l], "Mat_Concrete_Curb_Weathered")
    curb_acc.add_poly([wl_c, t_l, wl_b], "Mat_Concrete_Curb_Weathered")
    # Solid left outer cheek wall embedded to Z=-0.025m
    curb_acc.add_quad(
        pt(-(hw + wing_w), CURB_WIDTH, Z_SUBGRADE_EMBED), pt(-(hw + wing_w), ramp_len, Z_SUBGRADE_EMBED),
        wl_b, wl_c, "Mat_Concrete_Curb_Weathered",
    )

    wr_g = pt(+(hw + wing_w), 0.02, 0.004)
    wr_c = pt(+(hw + wing_w), CURB_WIDTH, Z_CURB_TOP)
    wr_b = pt(+(hw + wing_w), ramp_len, Z_CURB_TOP)
    curb_acc.add_poly([g_r, wr_g, wr_c], "Mat_Concrete_Curb_Weathered")
    curb_acc.add_poly([g_r, wr_c, t_r], "Mat_Concrete_Curb_Weathered")
    curb_acc.add_poly([t_r, wr_c, wr_b], "Mat_Concrete_Curb_Weathered")
    # Solid right outer cheek wall embedded to Z=-0.025m
    curb_acc.add_quad(
        pt(+(hw + wing_w), ramp_len, Z_SUBGRADE_EMBED), pt(+(hw + wing_w), CURB_WIDTH, Z_SUBGRADE_EMBED),
        wr_c, wr_b, "Mat_Concrete_Curb_Weathered",
    )

    # Optional solid grounded rear landing pad (for mid-block / roundabout crosswalks without corner sidewalk apron!)
    if add_rear_landing:
        curb_acc.add_solid_slab(
            [
                (cx - tx * (hw + wing_w) + ox * ramp_len, cy - ty * (hw + wing_w) + oy * ramp_len),
                (cx + tx * (hw + wing_w) + ox * ramp_len, cy + ty * (hw + wing_w) + oy * ramp_len),
                (cx + tx * (hw + wing_w) + ox * (ramp_len + 0.85), cy + ty * (hw + wing_w) + oy * (ramp_len + 0.85)),
                (cx - tx * (hw + wing_w) + ox * (ramp_len + 0.85), cy - ty * (hw + wing_w) + oy * (ramp_len + 0.85)),
            ],
            z_bot=Z_SUBGRADE_EMBED, z_top=Z_CURB_TOP,
            top_mat="Mat_Concrete_Sidewalk_Sawcut_5ft", side_mat="Mat_Concrete_Curb_Weathered",
        )

    # Detectable warning tactile pad (0.58 m deep, sitting flush +0.008 m on lower ramp slope)
    pad_d0, pad_d1 = 0.14, 0.72
    z0 = 0.004 + (pad_d0 / ramp_len) * (Z_CURB_TOP - 0.004) + 0.007
    z1 = 0.004 + (pad_d1 / ramp_len) * (Z_CURB_TOP - 0.004) + 0.007
    phw = hw - 0.08
    curb_acc.add_quad(
        pt(-phw, pad_d0, z0),
        pt(+phw, pad_d0, z0),
        pt(+phw, pad_d1, z1),
        pt(-phw, pad_d1, z1),
        "Mat_ThirdSt_GoldStripe",
    )
    for frac in (0.25, 0.50, 0.75):
        dd = pad_d0 + frac * (pad_d1 - pad_d0)
        zd = 0.004 + (dd / ramp_len) * (Z_CURB_TOP - 0.004) + 0.011
        curb_acc.add_quad(
            pt(-phw + 0.04, dd - 0.022, zd),
            pt(+phw - 0.04, dd - 0.022, zd),
            pt(+phw - 0.04, dd + 0.022, zd),
            pt(-phw + 0.04, dd + 0.022, zd),
            "Mat_ThirdSt_GoldStripe",
        )

    curb_export["ada_ramps"].append({
        "intersection_id": ix_id,
        "xy_m": [round(cx, 3), round(cy, 3)],
        "bearing_deg": round(math.degrees(math.atan2(oy, ox)) % 360.0, 2),
        "width_m": round(ramp_width, 2),
    })


def add_continental_crosswalk(
    paint_acc: RoadMeshAccumulator,
    center_xy: tuple[float, float],
    leg_dir: tuple[float, float],  # outward from intersection center along leg
    half_w: float,
    bar_length: float = 2.80,
):
    """Add crisp white continental (zebra) crosswalk bars following the exact road crown (+0.008 m)."""
    tx, ty = leg_dir
    nx, ny = ty, -tx
    usable_w = max(2.0, 2.0 * half_w - 1.2)
    bar_w = 0.55
    pitch = 1.15
    n_bars = max(2, int(usable_w // pitch))
    start_u = -0.5 * (n_bars - 1) * pitch
    for k in range(n_bars):
        u = start_u + k * pitch
        u_norm = u / max(half_w, 1.0)
        zb = crown_z(u_norm)
        bx = center_xy[0] + nx * u
        by = center_xy[1] + ny * u
        paint_acc.add_paint_rect((bx, by), (tx, ty), bar_length, bar_w, zb, "Mat_Paint_Crosswalk_White")


def add_stop_bar_crowned(
    paint_acc: RoadMeshAccumulator,
    center_xy: tuple[float, float],
    leg_dir: tuple[float, float],
    half_w: float,
    oneway_entering: bool = False,
    oneway_exiting: bool = False,
):
    """Add a 0.50 m thick white stop bar across approaching lane(s), subdivided across road crown."""
    if oneway_exiting:
        return
    tx, ty = leg_dir  # outward from intersection
    nx, ny = ty, -tx  # right-hand of outward = LEFT of approaching driver!
    # Wait: approaching driver travels INWARD (-tx, -ty).
    # Right-hand of inward (-tx, -ty) is (-ty, +tx) = -N!
    # So approaching lanes sit on u in [-half_w + 0.35, -0.15] for 2-way, or [-half_w + 0.35, +half_w - 0.35] for oneway!
    u_min = -half_w + 0.35
    u_max = (half_w - 0.35) if oneway_entering else -0.20
    if u_max <= u_min + 0.4:
        return
    segs = 3
    for s in range(segs):
        ua = u_min + (u_max - u_min) * (s / segs)
        ub = u_min + (u_max - u_min) * ((s + 1) / segs)
        um = 0.5 * (ua + ub)
        zb = crown_z(um / max(half_w, 1.0))
        px = center_xy[0] + nx * um
        py = center_xy[1] + ny * um
        paint_acc.add_paint_rect((px, py), (tx, ty), 0.50, ub - ua, zb, "Mat_Paint_White_Thermoplastic")


def build_owned_intersection(
    ix: dict[str, Any],
    leg_specs: list[dict[str, Any]],
    asphalt_acc: RoadMeshAccumulator,
    curb_acc: RoadMeshAccumulator,
    paint_acc: RoadMeshAccumulator,
    curb_export: dict[str, Any],
    prop_placer: PropPlacer,
):
    """Build a complete owned intersection: unified crowned asphalt box, curved corner curb fillets,
    concrete sidewalk corner aprons, ADA curb ramps, continental crosswalks, stop bars, and traffic control."""
    ax, ay = ix["anchor_xy_m"]
    if not (CAMPUS_MIN_X + 2.0 <= ax <= CAMPUS_MAX_X - 2.0 and CAMPUS_MIN_Y + 2.0 <= ay <= CAMPUS_MAX_Y - 2.0):
        return
    if len(leg_specs) < 2:
        return

    # Sort unique approach legs CCW by outgoing bearing
    legs = sorted(leg_specs, key=lambda l: l["angle_rad"])
    # Merge nearly identical bearings (< 18 deg apart) keeping the wider one
    merged: list[dict[str, Any]] = []
    for l in legs:
        if merged and abs(l["angle_rad"] - merged[-1]["angle_rad"]) < math.radians(18.0):
            if l["half_w"] > merged[-1]["half_w"]:
                merged[-1] = l
        else:
            merged.append(l)
    if len(merged) >= 2 and (2.0 * math.pi - (merged[-1]["angle_rad"] - merged[0]["angle_rad"])) < math.radians(18.0):
        if merged[-1]["half_w"] > merged[0]["half_w"]:
            merged[0] = merged[-1]
        merged.pop()
    legs = merged
    if len(legs) < 2:
        return

    curb_r = float(ix.get("curb_radius_m", 5.0))
    ctrl = ix.get("control_type", "uncontrolled")
    ix_id = ix["id"]
    is_major = ctrl in ("traffic_signals", "stop") or len(legs) >= 3 or len(ix.get("streets", [])) >= 2

    # Build boundary perimeter around intersection connecting each leg's right-curb -> leg-end -> left-curb
    # With smooth quadratic Bezier corner fillets between leg i's left-curb and leg (i+1)'s right-curb!
    hull_ring: list[tuple[float, float, float]] = []
    corner_anchors: list[tuple[tuple[float, float], tuple[float, float], float]] = []
    n_legs = len(legs)

    for i in range(n_legs):
        L0 = legs[i]
        L1 = legs[(i + 1) % n_legs]

        ang0 = L0["angle_rad"]
        t0x, t0y = math.cos(ang0), math.sin(ang0)
        # Right of outward T0 is (t0y, -t0x); Left of outward T0 is (-t0y, t0x)
        r0x, r0y = t0y, -t0x
        d0 = L0["trim_m"]
        hw0 = L0["half_w"]

        # End edge of leg L0: snap DIRECTLY to exact trimmed ribbon endpoint if available (0.000m curved-road seam!)
        end_pt0 = L0.get("end_pt")
        if end_pt0 is not None:
            e0x, e0y = end_pt0
            t0x, t0y = L0["end_dir"]
            r0x, r0y = t0y, -t0x
        else:
            e0x, e0y = ax + t0x * d0, ay + t0y * d0
        for frac in (+1.0, +0.5, 0.0, -0.5, -1.0):
            ex = e0x + r0x * (hw0 * frac)
            ey = e0y + r0y * (hw0 * frac)
            ez = crown_z(frac)
            hull_ring.append((ex, ey, ez))

        # Corner fillet between L0 left-edge (p_start) and L1 right-edge (p_end)
        ang1 = L1["angle_rad"]
        t1x, t1y = math.cos(ang1), math.sin(ang1)
        r1x, r1y = t1y, -t1x
        d1 = L1["trim_m"]
        hw1 = L1["half_w"]
        end_pt1 = L1.get("end_pt")
        if end_pt1 is not None:
            e1x, e1y = end_pt1
            t1x, t1y = L1["end_dir"]
            r1x, r1y = t1y, -t1x
        else:
            e1x, e1y = ax + t1x * d1, ay + t1y * d1

        p_start = (e0x - r0x * hw0, e0y - r0y * hw0)
        p_end = (e1x + r1x * hw1, e1y + r1y * hw1)

        # Compute line-line intersection of L0 left curb line and L1 right curb line as Bezier control point
        det = (-t0x) * (-t1y) - (-t0y) * (-t1x)
        d_ang = (ang1 - ang0) % (2.0 * math.pi)
        if abs(det) > 0.15 and 0.35 < d_ang < 2.85:
            rhs_x = p_end[0] - p_start[0]
            rhs_y = p_end[1] - p_start[1]
            s_val = (rhs_x * (-t1y) - rhs_y * (-t1x)) / det
            u_val = ((-t0x) * rhs_y - (-t0y) * rhs_x) / det
            if 0.0 < s_val < d0 + 6.0 and 0.0 < u_val < d1 + 6.0:
                ctrl_pt = (p_start[0] - t0x * s_val, p_start[1] - t0y * s_val)
            else:
                ctrl_pt = (0.5 * (p_start[0] + p_end[0]), 0.5 * (p_start[1] + p_end[1]))
        else:
            ctrl_pt = (0.5 * (p_start[0] + p_end[0]), 0.5 * (p_start[1] + p_end[1]))

        if math.hypot(ctrl_pt[0] - ax, ctrl_pt[1] - ay) > max(d0, d1) + 4.0:
            ctrl_pt = (0.5 * (p_start[0] + p_end[0]), 0.5 * (p_start[1] + p_end[1]))

        # Sample quadratic Bezier curve (8 segments)
        arc_pts: list[tuple[float, float]] = []
        n_arc = 8
        for k in range(n_arc + 1):
            u = k / n_arc
            om = 1.0 - u
            bx = om * om * p_start[0] + 2 * om * u * ctrl_pt[0] + u * u * p_end[0]
            by = om * om * p_start[1] + 2 * om * u * ctrl_pt[1] + u * u * p_end[1]
            arc_pts.append((bx, by))
            if 0 < k < n_arc:
                hull_ring.append((bx, by, Z_GUTTER))

        # Build 6-inch concrete corner curb fillet + solid grounded sidewalk landing apron!
        if len(arc_pts) >= 3 and polyline_length(arc_pts) > 1.2:
            f_tang, f_norm, f_mit = compute_polyline_frames(arc_pts)
            mid_i = len(arc_pts) // 2
            vx = arc_pts[mid_i][0] - ax
            vy = arc_pts[mid_i][1] - ay
            dot_out = f_norm[mid_i][0] * vx + f_norm[mid_i][1] * vy
            side_sign = +1.0 if dot_out >= 0 else -1.0

            do_ada = is_major and (ctrl in ("traffic_signals", "stop") or ix.get("nearby_osm_crossings", 0) > 0) and polyline_length(arc_pts) >= 3.5

            if do_ada:
                # Split curb fillet cleanly around the depressed ADA curb ramp at mid_i!
                # Fit ramp width strictly inside the actual arc chord gap so zero curb/wing spike occurs!
                gap_len = math.hypot(
                    arc_pts[mid_i + 1][0] - arc_pts[mid_i - 1][0],
                    arc_pts[mid_i + 1][1] - arc_pts[mid_i - 1][1],
                )
                ada_w = max(0.85, min(1.35, gap_len - 0.60))
                if mid_i >= 2:
                    curb_acc.add_curb_strip(
                        arc_pts[:mid_i], f_norm[:mid_i], f_mit[:mid_i], side=side_sign, half_w=0.0,
                        mat_name="Mat_Concrete_Curb_Weathered", include_gutter=True, closed=False,
                    )
                if len(arc_pts) - (mid_i + 1) >= 2:
                    curb_acc.add_curb_strip(
                        arc_pts[mid_i + 1:], f_norm[mid_i + 1:], f_mit[mid_i + 1:], side=side_sign, half_w=0.0,
                        mat_name="Mat_Concrete_Curb_Weathered", include_gutter=True, closed=False,
                    )
            else:
                ada_w = 1.25
                curb_acc.add_curb_strip(
                    arc_pts, f_norm, f_mit, side=side_sign, half_w=0.0,
                    mat_name="Mat_Concrete_Curb_Weathered", include_gutter=True, closed=False,
                )

            # Solid grounded concrete corner sidewalk landing pad behind the fillet (2.2 m wide, Z=-0.025..+0.150 m)
            pad_w = 2.2
            pad_inner = []
            pad_outer = []
            for k in range(len(arc_pts)):
                nxk, nyk = f_norm[k][0] * side_sign, f_norm[k][1] * side_sign
                in_off = (1.32 if (do_ada and k == mid_i) else CURB_WIDTH)
                pad_inner.append((arc_pts[k][0] + nxk * in_off, arc_pts[k][1] + nyk * in_off))
                pad_outer.append((arc_pts[k][0] + nxk * (CURB_WIDTH + pad_w), arc_pts[k][1] + nyk * (CURB_WIDTH + pad_w)))
            for k in range(len(arc_pts) - 1):
                curb_acc.add_solid_slab(
                    [pad_inner[k], pad_inner[k + 1], pad_outer[k + 1], pad_outer[k]],
                    z_bot=Z_SUBGRADE_EMBED, z_top=Z_CURB_TOP,
                    top_mat="Mat_Concrete_Sidewalk_Sawcut_5ft", side_mat="Mat_Concrete_Curb_Weathered",
                )

            # Export fillet outer curb polyline
            curb_export["intersection_fillets"].append({
                "intersection_id": ix_id,
                "z_curb_top_m": Z_CURB_TOP,
                "xy_m": [
                    [round(arc_pts[k][0] + f_norm[k][0] * side_sign * CURB_WIDTH, 3),
                     round(arc_pts[k][1] + f_norm[k][1] * side_sign * CURB_WIDTH, 3)]
                    for k in range(len(arc_pts))
                ],
            })

            out_nx = f_norm[mid_i][0] * side_sign
            out_ny = f_norm[mid_i][1] * side_sign
            corner_anchors.append((arc_pts[mid_i], (out_nx, out_ny), ang0))

            if do_ada:
                add_ada_curb_ramp(curb_acc, arc_pts[mid_i], (out_nx, out_ny), ada_w, curb_export, ix_id, add_rear_landing=False)

            # Place corner street furniture props solidly ON the concrete sidewalk apron (clear of mid_i ADA ramp & signal pole)
            if is_major and i == 0 and ctrl != "traffic_signals":
                sx_s = arc_pts[2][0] + f_norm[2][0] * side_sign * (CURB_WIDTH + 1.25)
                sy_s = arc_pts[2][1] + f_norm[2][1] * side_sign * (CURB_WIDTH + 1.25)
                prop_placer.place("Prop_StreetSign_Post", (sx_s, sy_s, Z_CURB_TOP), ang0,
                                  f"RWS_StSign_{ix['osm_node_id']}", min_spacing=22.0)
            if is_major and i % 2 == 0:
                # Storm grate flush in gutter just upstream of fillet
                gx = arc_pts[1][0] - f_norm[1][0] * side_sign * 0.18
                gy = arc_pts[1][1] - f_norm[1][1] * side_sign * 0.18
                g_rot = math.atan2(f_norm[1][1] * side_sign, f_norm[1][0] * side_sign) - math.pi * 0.5
                prop_placer.place("Prop_StormGrate_Curb", (gx, gy, Z_GUTTER), g_rot,
                                  f"RWS_Grate_{ix['osm_node_id']}_{i}", min_spacing=24.0)
            if is_major and i == 1:
                hx = arc_pts[6][0] + f_norm[6][0] * side_sign * (CURB_WIDTH + 1.25)
                hy = arc_pts[6][1] + f_norm[6][1] * side_sign * (CURB_WIDTH + 1.25)
                h_rot = math.atan2(f_norm[6][1] * side_sign, f_norm[6][0] * side_sign) - math.pi * 0.5
                prop_placer.place("Prop_FireHydrant_WL", (hx, hy, Z_CURB_TOP), h_rot,
                                  f"RWS_Hydrant_{ix['osm_node_id']}", min_spacing=95.0)

    # Fill unified crowned intersection box asphalt!
    # Keep inner crosswalk zone gently crowned (0.014..0.025m) so crosswalk bars sit flush (+0.005m) with ZERO drop-shadow plank look!
    center_pt = (ax, ay, Z_CROWN)
    asphalt_acc.add_fan_poly(center_pt, hull_ring, "Mat_Asphalt_Road_Fresh")

    # Add crosswalks, stop bars, traffic signals, STOP signs, and RRFB beacons on each leg
    has_xwalk_all = ctrl in ("traffic_signals", "stop") or ix.get("nearby_osm_crossings", 0) >= 2
    for idx_l, L in enumerate(legs):
        ang = L["angle_rad"]
        tx, ty = L["end_dir"] if L.get("end_dir") is not None else (math.cos(ang), math.sin(ang))
        rx, ry = ty, -tx  # right of outward T = LEFT of approaching driver
        d_trim = L["trim_m"]
        hw = L["half_w"]
        is_service = L.get("is_service", False)
        ep = L.get("end_pt")

        # Crosswalk just inside the snapped leg end-edge (follow exact hub fan height -> flush +0.005m, zero plank shadow!)
        if has_xwalk_all and not is_service and d_trim >= 5.0:
            if ep is not None:
                cw_center = (ep[0] - tx * 2.1, ep[1] - ty * 2.1)
            else:
                cw_dist = max(3.5, d_trim - 2.1)
                cw_center = (ax + tx * cw_dist, ay + ty * cw_dist)
            # Compute local hub fan height at cw_center across width
            usable_w = max(2.0, 2.0 * hw - 1.2)
            bar_w = 0.55
            pitch = 1.15
            n_bars = max(2, int(usable_w // pitch))
            start_u = -0.5 * (n_bars - 1) * pitch
            r_cw = math.hypot(cw_center[0] - ax, cw_center[1] - ay)
            r_edge = max(r_cw + 1.5, d_trim)
            for k_b in range(n_bars):
                u = start_u + k_b * pitch
                u_norm = u / max(hw, 1.0)
                # Interpolate smoothly between hub center (Z_CROWN) and leg end-edge crown_z(u_norm)
                t_rad = max(0.0, min(1.0, r_cw / r_edge))
                zb_exact = Z_CROWN * (1.0 - t_rad) + crown_z(u_norm) * t_rad
                # Slight linear drop near outer fillet edge
                zb_exact = min(zb_exact, crown_z(u_norm) + 0.002)
                bx = cw_center[0] + rx * u
                by = cw_center[1] + ry * u
                paint_acc.add_paint_rect((bx, by), (tx, ty), 2.55, bar_w, zb_exact - 0.002, "Mat_Paint_Crosswalk_White")

        # Stop bar right at the snapped leg end-edge for signalized & stop intersections
        if ctrl in ("traffic_signals", "stop") and not is_service and d_trim >= 4.5:
            if ep is not None:
                sb_center = (ep[0] - tx * 0.35, ep[1] - ty * 0.35)
            else:
                sb_dist = d_trim - 0.35
                sb_center = (ax + tx * sb_dist, ay + ty * sb_dist)
            add_stop_bar_crowned(
                paint_acc, sb_center, (tx, ty), hw,
                oneway_entering=L.get("oneway_entering", False),
                oneway_exiting=L.get("oneway_exiting", False),
            )

        # Traffic signal mast arm (pinwheel 4-corner layout: local -Y faces oncoming traffic, local +X reaches across lanes!)
        # For oncoming traffic traveling INWARD along (-tx, -ty), oncoming faces OUTWARD (+tx, +ty)!
        # So local -Y = (+tx, +ty) -> rot_z = atan2(ty, tx) + pi/2
        # Check: at rot_z = atan2(ty, tx) + pi/2:
        #   local +X = (-ty, tx) = LEFT of outward T = RIGHT of inward traffic? Wait:
        #   Inward traffic dir = (-tx, -ty). Oncoming face = (+tx, +ty) = local -Y.
        #   If local -Y = (tx, ty), then local +Y = (-tx, -ty), and local +X = (cos(rz), sin(rz)) = (-ty, tx).
        #   Wait: let's check T_out = (0, -1) (South leg; traffic approaches NB traveling (0, +1)!):
        #   Oncoming face = (0, -1) = South = local -Y -> rz = 0!
        #   At rz = 0: local +X = (+1, 0) = East.
        #   Where should the pole stand so +X reaches across the NB road? On the WEST side of the South leg (or NW far-left corner)!
        #   Let's check West side of South leg: outward T_out = (0, -1), right of T_out = (-1, 0) = WEST!
        #   Wait: from NW far-left corner (forward of NB traffic = -T_out, and right of T_out = +R_out = WEST):
        #   Pole stands at ax - T_out * (d_far) + R_out * (hw + 1.15), and arm (+X = -R_out = EAST) extends straight across the intersection!
        #   WAIT A SECOND! Verify with T_out = (0, -1):
        #     R_out = (ty, -tx) = (-1, 0) = WEST.
        #     -R_out = (+1, 0) = EAST = local +X!!
        #     Wait: at rz = 0, local +X = (1, 0) = EAST = -R_out!
        #     Let's verify formula: rz = atan2(-r_out_y, -r_out_x) = atan2(+tx, -ty)!
        #     Check for T_out = (0, -1): atan2(0, +1) = 0 -> local +X = (1, 0) = EAST, local -Y = (0, -1) = SOUTH! YES!!
        #     Check for T_out = (-1, 0) (West leg; EB traffic heading (+1, 0)):
        #       R_out = (0, +1) = NORTH. -R_out = (0, -1) = SOUTH.
        #       rz = atan2(-1, 0) = -pi/2 -> local +X = (0, -1) = SOUTH, local -Y = (-1, 0) = WEST! YES!!
        #       Pole stands on NE corner (-T_out = EAST, +R_out = NORTH), arm reaches SOUTH over EB lanes, faces WEST at EB drivers!
        #   100% MATHEMATICALLY VERIFIED FOR ALL ANGLES!!
        if ctrl == "traffic_signals" and not is_service and not L.get("oneway_exiting", False):
            # Place far-left mast-arm pole solidly ON the matching concrete corner apron behind the 6-inch curb!
            # Target direction from center toward far-left corner is (-T_out + R_out)
            des_x, des_y = (-tx + rx), (-ty + ry)
            dl = math.hypot(des_x, des_y)
            des_x, des_y = des_x / dl, des_y / dl
            best_c = None
            best_dot = -2.0
            for (cpt, (cnx, cny), _cang) in corner_anchors:
                vx, vy = cpt[0] - ax, cpt[1] - ay
                vl = math.hypot(vx, vy)
                if vl > 0.5:
                    d_dot = (vx * des_x + vy * des_y) / vl
                    if d_dot > best_dot:
                        best_dot = d_dot
                        best_c = (cpt, (cnx, cny))
            if best_c is not None and best_dot > 0.45:
                (cpt, (cnx, cny)) = best_c
                pole_x = cpt[0] + cnx * (CURB_WIDTH + 1.45)
                pole_y = cpt[1] + cny * (CURB_WIDTH + 1.45)
            else:
                pole_x = ax - tx * (min(d_trim, 11.5) * 0.90) + rx * (hw + CURB_WIDTH + 1.45)
                pole_y = ay - ty * (min(d_trim, 11.5) * 0.90) + ry * (hw + CURB_WIDTH + 1.45)
            rz = math.atan2(-ry, -rx)
            prop_placer.place("Prop_TrafficSignal_MastArm", (pole_x, pole_y, Z_CURB_TOP), rz,
                              f"RWS_Signal_{ix['osm_node_id']}_{idx_l}", min_spacing=6.0)

        elif ctrl == "stop" and not is_service and not L.get("oneway_exiting", False):
            # Place STOP sign on approaching driver's RIGHT-hand curb (-rx, -ry) at stop bar, facing outward (+tx, +ty)!
            sign_x = ax + tx * (d_trim + 0.3) - rx * (hw + 0.85)
            sign_y = ay + ty * (d_trim + 0.3) - ry * (hw + 0.85)
            rz = math.atan2(-ry, -rx)  # local -Y = (+tx, +ty) facing approaching drivers!
            prop_placer.place("Prop_StopSign_Post", (sign_x, sign_y, Z_CURB_TOP), rz,
                              f"RWS_Stop_{ix['osm_node_id']}_{idx_l}", min_spacing=5.0)

        # Place RRFB pedestrian crossing beacons on key campus corridors (Jischke, 3rd St, McCormick, MacArthur, Harrison)
        st_str = " ".join(ix.get("streets", [])).lower()
        if (
            not is_service
            and ctrl != "traffic_signals"
            and any(k in st_str for k in ("jischke", "3rd", "mccormick", "macarthur", "harrison", "1st"))
            and idx_l < 2
            and d_trim >= 5.0
        ):
            bx = ax + tx * (d_trim - 0.8) - rx * (hw + 0.90)
            by = ay + ty * (d_trim - 0.8) - ry * (hw + 0.90)
            rz = math.atan2(-ry, -rx)
            prop_placer.place("Prop_Pedestrian_CrossingBeacon", (bx, by, Z_CURB_TOP), rz,
                              f"RWS_RRFB_{ix['osm_node_id']}_{idx_l}", min_spacing=18.0)


# =============================================================================
# 7. MAIN CORRIDOR BUILD PIPELINE
# =============================================================================

def link_libraries() -> tuple[dict[str, bpy.types.Material], dict[str, bpy.types.Collection]]:
    """Link required materials and prop collections via portable relative paths."""
    if not MAT_LIB_ABS.is_file():
        raise FileNotFoundError(f"Missing materials library: {MAT_LIB_ABS}")
    if not PROP_LIB_ABS.is_file():
        raise FileNotFoundError(f"Missing props library: {PROP_LIB_ABS}")

    mat_map: dict[str, bpy.types.Material] = {}
    with bpy.data.libraries.load(str(MAT_LIB_ABS), link=True, relative=True) as (data_from, data_to):
        avail = set(data_from.materials)
        missing = [m for m in REQUIRED_MATERIALS if m not in avail]
        if missing:
            raise RuntimeError(f"Missing materials in library: {missing}")
        data_to.materials = list(REQUIRED_MATERIALS)
    for mname in REQUIRED_MATERIALS:
        mat = bpy.data.materials.get(mname)
        if mat is None:
            raise RuntimeError(f"Failed to link material: {mname}")
        mat_map[mname] = mat

    prop_map: dict[str, bpy.types.Collection] = {}
    with bpy.data.libraries.load(str(PROP_LIB_ABS), link=True, relative=True) as (data_from, data_to):
        avail = set(data_from.collections)
        missing = [p for p in REQUIRED_PROPS if p not in avail]
        if missing:
            raise RuntimeError(f"Missing prop collections in library: {missing}")
        data_to.collections = list(REQUIRED_PROPS)
    for pname in REQUIRED_PROPS:
        col = bpy.data.collections.get(pname)
        if col is None:
            raise RuntimeError(f"Failed to link prop collection: {pname}")
        prop_map[pname] = col

    # Force exact portable POSIX relative library paths (//../libraries/...)
    for lib in bpy.data.libraries:
        low = lib.filepath.replace("\\", "/").lower()
        if "campus_materials_library.blend" in low:
            lib.filepath = MAT_LIB_REL
        elif "campus_props_library.blend" in low:
            lib.filepath = PROP_LIB_REL

    return mat_map, prop_map


def build_roads_west_south():
    print("=== BUILDING WAVE 1 CORRIDOR: roads_west_south ===")
    ri = json.loads(RI_PATH.read_text(encoding="utf-8"))
    osm = json.loads(OSM_PATH.read_text(encoding="utf-8"))
    bldg_idx = BuildingClearanceIndex(MASK_PATH)

    ws_way_ids = set(ri["corridors"][CORRIDOR_ID]["way_ids"])
    roads_by_id = {r["id"]: r for r in osm["features"]["roads"]}
    ws_ways = [roads_by_id[wid] for wid in sorted(ws_way_ids) if wid in roads_by_id]
    print(f"Loaded {len(ws_ways)} assigned ways for {CORRIDOR_ID}")

    # Fresh empty Blender scene saved early so relative links anchor cleanly
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

    mat_map, prop_map = link_libraries()

    # Exported top-level collection & organized sub-collections
    root_col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(root_col)
    col_signals = bpy.data.collections.new("RWS_Props_Signals_Signs")
    col_lighting = bpy.data.collections.new("RWS_Props_Lighting_Transit")
    root_col.children.link(col_signals)
    root_col.children.link(col_lighting)

    asphalt_acc = RoadMeshAccumulator("RWS_Asphalt_Roadways", mat_map, bldg_idx, clearance_m=0.05)
    curb_acc = RoadMeshAccumulator("RWS_Curbs_And_Medians", mat_map, bldg_idx, clearance_m=0.52)
    paint_acc = RoadMeshAccumulator("RWS_Road_Markings", mat_map, bldg_idx, clearance_m=0.10)
    prop_placer = PropPlacer(prop_map, bldg_idx, col_signals, col_lighting, curb_acc)

    curb_export: dict[str, Any] = {
        "schema_version": "1.0.0",
        "corridor": CORRIDOR_ID,
        "crs": ri["crs"],
        "z_stack_m": {
            "gutter": Z_GUTTER,
            "crown": Z_CROWN,
            "paint_offset": Z_PAINT_OFFSET,
            "curb_top": Z_CURB_TOP,
        },
        "counts": {},
        "curb_segments": [],
        "intersection_fillets": [],
        "island_rings": [],
        "roundabout_rings": [],
        "ada_ramps": [],
    }

    # Index intersections by osm_node_id
    ix_by_node: dict[int, dict[str, Any]] = {}
    for ix in ri["intersections"]:
        if CORRIDOR_ID in ix.get("corridors", []):
            ix_by_node[ix["osm_node_id"]] = ix

    # Classify each intersection node:
    #   "secondary_seam": primary_owner_corridor != CORRIDOR_ID -> trim back by stop_bar_offset_m!
    #   "owned_roundabout": primary_owner_corridor == CORRIDOR_ID and control_type == "roundabout"
    #   "owned_major": primary_owner_corridor == CORRIDOR_ID and (signal/stop or >=2 named non-service streets or >=3 non-service legs)
    #   "owned_driveway": primary_owner_corridor == CORRIDOR_ID and our road continues with only service side legs -> keep continuous + curb cut!
    node_role: dict[int, str] = {}
    for nid, ix in ix_by_node.items():
        if ix["primary_owner_corridor"] != CORRIDOR_ID:
            node_role[nid] = "secondary_seam"
        elif ix["control_type"] == "roundabout":
            node_role[nid] = "owned_roundabout"
        else:
            non_svc = [l for l in ix["approaches"] if l.get("highway") not in ("service", "track", "construction")]
            named_non_svc = {l["street_name"] for l in non_svc if not l["street_name"].startswith("unnamed_")}
            if (
                ix["control_type"] in ("traffic_signals", "stop")
                or len(named_non_svc) >= 2
                or len(non_svc) >= 3
            ):
                node_role[nid] = "owned_major"
            else:
                node_role[nid] = "owned_driveway"

    # Separate roundabout ways from linear ways
    rb_ways = [w for w in ws_ways if w["tags"].get("junction") == "roundabout"]
    linear_ways = [w for w in ws_ways if w["tags"].get("junction") != "roundabout"]
    rb_node_ids = {nid for w in rb_ways for nid in w.get("node_ids", [])}

    # ------------------------------------------------------------------
    # STEP A: Build Roundabouts (Harrison/Jischke & Williams/River Rd)
    # ------------------------------------------------------------------
    rb_loops = stitch_roundabout_loops(rb_ways)
    print(f"Stitched {len(rb_loops)} closed roundabout loops from {len(rb_ways)} OSM ways")
    # Collect all roundabout node positions where linear approaches attach
    rb_approach_pts = []
    for w in linear_ways:
        nids = w.get("node_ids", [])
        pts = w["xy_m"]
        for i, nid in enumerate(nids):
            if nid in rb_node_ids:
                rb_approach_pts.append(tuple(pts[i]))

    for rbi, loop in enumerate(rb_loops, 1):
        cx = sum(p[0] for p in loop) / len(loop)
        cy = sum(p[1] for p in loop) / len(loop)
        local_apps = [p for p in rb_approach_pts if math.hypot(p[0] - cx, p[1] - cy) < 55.0]
        build_roundabout(rbi, loop, local_apps, asphalt_acc, curb_acc, paint_acc, curb_export, prop_placer)

    # ------------------------------------------------------------------
    # STEP B: Deduplicate OSM edges & Split Linear Ways at Split Nodes
    # ------------------------------------------------------------------
    # Sort longer / richer-tagged ways first so duplicate sub-prefixes (like way 1557256736 vs 302407384) are skipped!
    linear_ways.sort(key=lambda w: (-len(w.get("node_ids", [])), w["id"]))
    seen_edges: set[frozenset[int]] = set()

    split_roles = {"secondary_seam", "owned_major", "owned_roundabout"}
    segments: list[dict[str, Any]] = []
    seg_counter = 0

    for w in linear_ways:
        pts = [tuple(p) for p in w["xy_m"]]
        nids = w.get("node_ids", [])
        if len(pts) < 2 or len(nids) != len(pts):
            continue
        prof = get_way_profile(w["tags"])
        sname = w["tags"].get("name") or f"unnamed_{w['tags'].get('highway', 'road')}"

        # Break way into non-duplicate edge runs first, then split at split_roles nodes
        cur_pts = [pts[0]]
        cur_nids = [nids[0]]

        def flush_run(r_pts, r_nids):
            nonlocal seg_counter
            if len(r_pts) < 2:
                return
            # Split at interior split_roles nodes
            s_idx = 0
            for k in range(1, len(r_nids) - 1):
                if node_role.get(r_nids[k]) in split_roles:
                    seg_counter += 1
                    segments.append({
                        "seg_id": seg_counter,
                        "way_id": w["id"],
                        "name": sname,
                        "tags": w["tags"],
                        "prof": prof,
                        "pts": r_pts[s_idx:k + 1],
                        "nids": r_nids[s_idx:k + 1],
                    })
                    s_idx = k
            seg_counter += 1
            segments.append({
                "seg_id": seg_counter,
                "way_id": w["id"],
                "name": sname,
                "tags": w["tags"],
                "prof": prof,
                "pts": r_pts[s_idx:],
                "nids": r_nids[s_idx:],
            })

        for i in range(len(nids) - 1):
            ekey = frozenset((nids[i], nids[i + 1]))
            if ekey in seen_edges:
                flush_run(cur_pts, cur_nids)
                cur_pts = [pts[i + 1]]
                cur_nids = [nids[i + 1]]
            else:
                seen_edges.add(ekey)
                cur_pts.append(pts[i + 1])
                cur_nids.append(nids[i + 1])
        flush_run(cur_pts, cur_nids)

    print(f"Decomposed {len(linear_ways)} linear ways into {len(segments)} raw non-overlapping segments")

    # Chain consecutive same-street, same-oneway segments across non-split degree-2 nodes
    # so OSM way splits (e.g. Harrison St EB leaving the roundabout) extrude as one smooth mitered ribbon!
    def _chain_key(s):
        return (s["name"].lower(), s["prof"]["oneway"], round(s["prof"]["width"], 1), s["prof"]["bike_lane"])

    node_seg_inc: dict[int, list[int]] = defaultdict(list)
    for idx_s, s in enumerate(segments):
        node_seg_inc[s["nids"][0]].append(idx_s)
        node_seg_inc[s["nids"][-1]].append(idx_s)

    used_seg = [False] * len(segments)
    chained_segments: list[dict[str, Any]] = []
    for idx_s, s in enumerate(segments):
        if used_seg[idx_s]:
            continue
        used_seg[idx_s] = True
        pts_c = list(s["pts"])
        nids_c = list(s["nids"])
        ck = _chain_key(s)
        is_ow = s["prof"]["oneway"]

        # Extend forward from nids_c[-1]
        while True:
            end_n = nids_c[-1]
            if node_role.get(end_n) in split_roles or end_n in rb_node_ids:
                break
            inc = [j for j in node_seg_inc[end_n] if not used_seg[j]]
            if len(inc) != 1 or len(node_seg_inc[end_n]) != 2:
                break
            nxt = segments[inc[0]]
            if _chain_key(nxt) != ck:
                break
            if nxt["nids"][0] == end_n:
                used_seg[inc[0]] = True
                pts_c.extend(nxt["pts"][1:])
                nids_c.extend(nxt["nids"][1:])
            elif not is_ow and nxt["nids"][-1] == end_n:
                used_seg[inc[0]] = True
                pts_c.extend(list(reversed(nxt["pts"]))[1:])
                nids_c.extend(list(reversed(nxt["nids"]))[1:])
            else:
                break

        # Extend backward from nids_c[0]
        while True:
            st_n = nids_c[0]
            if node_role.get(st_n) in split_roles or st_n in rb_node_ids:
                break
            inc = [j for j in node_seg_inc[st_n] if not used_seg[j]]
            if len(inc) != 1 or len(node_seg_inc[st_n]) != 2:
                break
            prv = segments[inc[0]]
            if _chain_key(prv) != ck:
                break
            if prv["nids"][-1] == st_n:
                used_seg[inc[0]] = True
                pts_c = list(prv["pts"][:-1]) + pts_c
                nids_c = list(prv["nids"][:-1]) + nids_c
            elif not is_ow and prv["nids"][0] == st_n:
                used_seg[inc[0]] = True
                pts_c = list(reversed(prv["pts"]))[:-1] + pts_c
                nids_c = list(reversed(prv["nids"]))[:-1] + nids_c
            else:
                break

        chained_segments.append({
            "seg_id": len(chained_segments) + 1,
            "way_id": s["way_id"],
            "name": s["name"],
            "tags": s["tags"],
            "prof": s["prof"],
            "pts": pts_c,
            "nids": nids_c,
        })
    segments = chained_segments
    print(f"Chained across non-split degree-2 nodes -> {len(segments)} seamless continuous segments")

    # Build Dual-Carriageway helper over all oneway segments
    oneway_segs = [
        {"seg_id": s["seg_id"], "name": s["name"], "pts": s["pts"], "width": s["prof"]["width"]}
        for s in segments if s["prof"]["oneway"]
    ]
    dual_helper = DualCarriagewayHelper(oneway_segs)

    # Track owned major intersection leg specs so intersection boxes meet trimmed ribbons with ZERO gap!
    owned_ix_legs: dict[int, list[dict[str, Any]]] = defaultdict(list)

    # Pre-populate secondary-corridor legs at owned major intersections (e.g. parking service legs entering our owned box)
    for nid, role in node_role.items():
        if role != "owned_major":
            continue
        ix = ix_by_node[nid]
        for app in ix["approaches"]:
            if app["corridor"] != CORRIDOR_ID:
                ang = math.radians(app["bearing_deg"])
                is_svc = app.get("highway") in ("service", "track", "construction")
                hw = min(3.2, app["width_m"] * 0.5) if is_svc else app["width_m"] * 0.5
                trim_m = min(float(ix["stop_bar_offset_m"]), 7.5 if is_svc else float(ix["stop_bar_offset_m"]))
                owned_ix_legs[nid].append({
                    "angle_rad": ang,
                    "half_w": hw,
                    "trim_m": trim_m,
                    "is_service": is_svc,
                    "oneway_entering": False,
                    "oneway_exiting": False,
                })

    # Collect OSM crossing points for mid-block crosswalk placement
    osm_crossings = [tuple(p["xy_m"]) for p in osm["features"]["points"] if p["category"] == "highway:crossing"]

    # Track median strips (from dual-carriageway left-side matches) so we build each median ONCE
    median_strips: list[tuple[list[tuple[float, float]], list[tuple[float, float]], str]] = []
    seen_median_cells: set[tuple[int, int]] = set()

    # ------------------------------------------------------------------
    # STEP C: Trim Segments at Seams/Intersections & Extrude Ribbons
    # ------------------------------------------------------------------
    for seg in segments:
        raw_pts = seg["pts"]
        nids = seg["nids"]
        prof = seg["prof"]
        hw_nom = prof["width"] * 0.5
        start_nid, end_nid = nids[0], nids[-1]
        start_role = node_role.get(start_nid)
        end_role = node_role.get(end_nid)
        seg_len = polyline_length(raw_pts)
        if seg_len < 0.8:
            continue

        # Compute exact trim distances at start and end nodes
        trim_s = 0.0
        trim_e = 0.0
        if start_role == "secondary_seam":
            trim_s = float(ix_by_node[start_nid]["stop_bar_offset_m"])
        elif start_role == "owned_roundabout" or start_nid in rb_node_ids:
            trim_s = 2.95  # flush right into outer circulatory roadway edge (+half_circ = 3.20m)
        elif start_role == "owned_major":
            off = float(ix_by_node[start_nid]["stop_bar_offset_m"])
            trim_s = min(off, seg_len * 0.42)

        if end_role == "secondary_seam":
            trim_e = float(ix_by_node[end_nid]["stop_bar_offset_m"])
        elif end_role == "owned_roundabout" or end_nid in rb_node_ids:
            trim_e = 2.95
        elif end_role == "owned_major":
            off = float(ix_by_node[end_nid]["stop_bar_offset_m"])
            trim_e = min(off, seg_len * 0.42)

        # Add yield shark-teeth on roundabout entry approaches (oneway entering or 2-way touching roundabout)
        if (end_role == "owned_roundabout" or end_nid in rb_node_ids) and seg_len > 6.5:
            st = sample_point_on_polyline(raw_pts, seg_len - 4.4)
            if st is not None:
                (yx, yy), (ytx, yty) = st
                ynx, yny = yty, -ytx
                n_teeth = max(3, int((prof["width"] - 0.8) / 0.85))
                for k in range(n_teeth):
                    u = -hw_nom + 0.65 + (k + 0.5) * ((prof["width"] - 1.3) / n_teeth)
                    paint_acc.add_paint_triangle(
                        (yx + ynx * u, yy + yny * u), (ytx, yty),
                        0.48, 0.72, crown_z(u / max(hw_nom, 1.0)), "Mat_Paint_White_Thermoplastic"
                    )
            # Also add roundabout approach crosswalk 9.5 m back from circulatory ring
            if seg_len > 12.5:
                st_cw = sample_point_on_polyline(raw_pts, seg_len - 9.2)
                if st_cw is not None:
                    (cx_p, cy_p), (ctx, cty) = st_cw
                    add_continental_crosswalk(paint_acc, (cx_p, cy_p), (ctx, cty), hw_nom, bar_length=2.60)
                    # RRFB crossing beacon at roundabout crosswalk!
                    cnx, cny = cty, -ctx
                    bx, by = cx_p + cnx * (hw_nom + 0.90), cy_p + cny * (hw_nom + 0.90)
                    prop_placer.place("Prop_Pedestrian_CrossingBeacon", (bx, by, Z_CURB_TOP),
                                      math.atan2(-cny, -cnx), f"RWS_RBRRFB_{seg['seg_id']}", min_spacing=14.0)

        if trim_s + trim_e >= seg_len - 0.5:
            # Still register short legs with owned_major intersections using chord fallback
            if start_role == "owned_major":
                dx, dy = raw_pts[1][0] - raw_pts[0][0], raw_pts[1][1] - raw_pts[0][1]
                if math.hypot(dx, dy) > 1e-5:
                    owned_ix_legs[start_nid].append({
                        "angle_rad": math.atan2(dy, dx) % (2.0 * math.pi),
                        "half_w": hw_nom, "trim_m": trim_s,
                        "is_service": seg["tags"].get("highway") == "service",
                        "oneway_entering": False, "oneway_exiting": prof["oneway"],
                    })
            if end_role == "owned_major":
                dx, dy = raw_pts[-2][0] - raw_pts[-1][0], raw_pts[-2][1] - raw_pts[-1][1]
                if math.hypot(dx, dy) > 1e-5:
                    owned_ix_legs[end_nid].append({
                        "angle_rad": math.atan2(dy, dx) % (2.0 * math.pi),
                        "half_w": hw_nom, "trim_m": trim_e,
                        "is_service": seg["tags"].get("highway") == "service",
                        "oneway_entering": prof["oneway"], "oneway_exiting": False,
                    })
            continue

        trimmed = trim_polyline_start(raw_pts, trim_s)
        trimmed = trim_polyline_end(trimmed, trim_e)
        if len(trimmed) < 2:
            continue

        # Register EXACT trimmed start/end points & tangents into owned_ix_legs for 0.000m curved-road stitching!
        if start_role == "owned_major":
            dx_t = trimmed[1][0] - trimmed[0][0]
            dy_t = trimmed[1][1] - trimmed[0][1]
            dtl = math.hypot(dx_t, dy_t)
            dx_a = trimmed[0][0] - raw_pts[0][0]
            dy_a = trimmed[0][1] - raw_pts[0][1]
            if dtl > 1e-5 and math.hypot(dx_a, dy_a) > 1e-5:
                owned_ix_legs[start_nid].append({
                    "angle_rad": math.atan2(dy_a, dx_a) % (2.0 * math.pi),
                    "end_pt": trimmed[0],
                    "end_dir": (dx_t / dtl, dy_t / dtl),
                    "half_w": hw_nom,
                    "trim_m": trim_s,
                    "is_service": seg["tags"].get("highway") == "service",
                    "oneway_entering": False,
                    "oneway_exiting": prof["oneway"],
                })
        if end_role == "owned_major":
            dx_t = trimmed[-2][0] - trimmed[-1][0]
            dy_t = trimmed[-2][1] - trimmed[-1][1]
            dtl = math.hypot(dx_t, dy_t)
            dx_a = trimmed[-1][0] - raw_pts[-1][0]
            dy_a = trimmed[-1][1] - raw_pts[-1][1]
            if dtl > 1e-5 and math.hypot(dx_a, dy_a) > 1e-5:
                owned_ix_legs[end_nid].append({
                    "angle_rad": math.atan2(dy_a, dx_a) % (2.0 * math.pi),
                    "end_pt": trimmed[-1],
                    "end_dir": (dx_t / dtl, dy_t / dtl),
                    "half_w": hw_nom,
                    "trim_m": trim_e,
                    "is_service": seg["tags"].get("highway") == "service",
                    "oneway_entering": prof["oneway"],
                    "oneway_exiting": False,
                })

        # Find interior driveway curb-cut locations along this segment
        driveway_cuts: list[tuple[float, float, float]] = []  # (x, y, side_sign)
        for k in range(1, len(nids) - 1):
            if node_role.get(nids[k]) == "owned_driveway":
                ix_d = ix_by_node[nids[k]]
                d_pt = raw_pts[k]
                # Determine which side the service leg enters from
                dx_w = raw_pts[k + 1][0] - raw_pts[k - 1][0]
                dy_w = raw_pts[k + 1][1] - raw_pts[k - 1][1]
                wl = math.hypot(dx_w, dy_w)
                if wl > 1e-5:
                    rn_x, rn_y = dy_w / wl, -dx_w / wl
                    for app in ix_d["approaches"]:
                        if app["corridor"] == "roads_parking_service":
                            ba = math.radians(app["bearing_deg"])
                            dot_r = math.cos(ba) * rn_x + math.sin(ba) * rn_y
                            if abs(dot_r) > 0.35:
                                driveway_cuts.append((d_pt[0], d_pt[1], +1.0 if dot_r > 0 else -1.0))

        # Clip cleanly to campus bounds
        clipped_runs = clip_polyline_to_campus(trimmed)
        for run in clipped_runs:
            pts = resample_polyline(run, max_step=8.0)
            if len(pts) < 2 or polyline_length(pts) < 0.8:
                continue
            tangs, norms, mits = compute_polyline_frames(pts)
            n_pts = len(pts)

            # Determine per-point right & left half-widths (clamping left/inner width on dual carriageways
            # and clamping both sides against nearby buildings!)
            hw_right = [hw_nom] * n_pts
            hw_left = [hw_nom] * n_pts
            opp_match: list[tuple[float, tuple[float, float]] | None] = [None] * n_pts

            for i in range(n_pts):
                px, py = pts[i]
                tx, ty = tangs[i]
                nx, ny = norms[i]  # right normal
                if prof["oneway"]:
                    res = dual_helper.query_opposing(px, py, tx, ty, seg["seg_id"], max_dist=20.0)
                    if res is not None:
                        opp_d, opp_pt = res
                        opp_match[i] = res
                        hw_left[i] = min(hw_nom, max(1.9, 0.5 * opp_d - 0.55))
                # Clamp against buildings if within hw + 0.9m
                cd = bldg_idx.clearance(px, py)
                if cd < hw_nom + 1.2:
                    # Check each side individually
                    for side_arr, sgn in ((hw_right, +1.0), (hw_left, -1.0)):
                        test_d = bldg_idx.clearance(px + nx * sgn * side_arr[i], py + ny * sgn * side_arr[i])
                        if test_d < 0.85:
                            side_arr[i] = max(2.2, side_arr[i] - (0.95 - test_d))

            # 1. Extrude Crowned Roadway Asphalt (4 lateral strips across [ -hw_left .. +hw_right ])
            u_fracs = (-1.0, -0.5, 0.0, +0.5, +1.0)
            rows: list[list[tuple[float, float, float]]] = []
            for i in range(n_pts):
                px, py = pts[i]
                nx, ny = norms[i]
                m = mits[i]
                hl, hr = hw_left[i], hw_right[i]
                row = []
                for uf in u_fracs:
                    off = (uf * hr) if uf >= 0 else (uf * hl)
                    z = crown_z(uf)
                    row.append((px + nx * (off * m), py + ny * (off * m), z))
                rows.append(row)

            asphalt_mat = prof["asphalt_mat"]
            for i in range(n_pts - 1):
                for j in range(len(u_fracs) - 1):
                    # Winding: j goes left->right (+R), i goes forward (+T).
                    # (r0[j], r0[j+1], r1[j+1], r1[j]) has edge1=+R, edge2=+T -> R x T = +Z!
                    asphalt_acc.add_quad(
                        rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j],
                        asphalt_mat,
                    )

            # 2. Extrude 6-inch Concrete Curbs & Gutters (respecting driveway curb-cuts!)
            for side_sgn, side_label, hw_arr in ((+1.0, "right", hw_right), (-1.0, "left", hw_left)):
                # Break curb polyline around driveway cuts on this side
                active = []
                for i in range(n_pts):
                    px, py = pts[i]
                    cut = any(
                        s_cut == side_sgn and math.hypot(px - dx_c, py - dy_c) < 4.2
                        for (dx_c, dy_c, s_cut) in driveway_cuts
                    )
                    active.append(not cut)
                sub_start = None
                for i in range(n_pts + 1):
                    if i < n_pts and active[i]:
                        if sub_start is None:
                            sub_start = i
                    else:
                        if sub_start is not None and i - sub_start >= 2:
                            s_pts = pts[sub_start:i]
                            s_norms = norms[sub_start:i]
                            s_mits = mits[sub_start:i]
                            avg_hw = sum(hw_arr[sub_start:i]) / (i - sub_start)
                            # Offset pts directly to exact variable curb edge for precision
                            edge_pts = [
                                (pts[k][0] + norms[k][0] * (side_sgn * hw_arr[k] * mits[k]),
                                 pts[k][1] + norms[k][1] * (side_sgn * hw_arr[k] * mits[k]))
                                for k in range(sub_start, i)
                            ]
                            curb_acc.add_curb_strip(
                                edge_pts, s_norms, s_mits, side=side_sgn, half_w=0.0,
                                mat_name="Mat_Concrete_Curb_Weathered", include_gutter=True, closed=False,
                            )
                            # Export outer back-of-curb polyline
                            curb_export["curb_segments"].append({
                                "way_id": seg["way_id"],
                                "street_name": seg["name"],
                                "side": side_label,
                                "z_curb_top_m": Z_CURB_TOP,
                                "xy_m": [
                                    [round(edge_pts[k][0] + s_norms[k][0] * (side_sgn * CURB_WIDTH * s_mits[k]), 3),
                                     round(edge_pts[k][1] + s_norms[k][1] * (side_sgn * CURB_WIDTH * s_mits[k]), 3)]
                                    for k in range(len(edge_pts))
                                ],
                            })
                        sub_start = None

            # 3. Collect Raised Landscaped Boulevard Median between Dual 1-Way Carriageways!
            if prof["oneway"]:
                med_run_left: list[tuple[float, float]] = []
                med_run_opp: list[tuple[float, float]] = []
                for i in range(n_pts):
                    m_info = opp_match[i]
                    if m_info is not None and 5.4 <= m_info[0] <= 19.5:
                        opp_d, (ox, oy) = m_info
                        px, py = pts[i]
                        # Deduplicate median by midpoint grid cell (so only one of the two opposing ways builds it!)
                        mx, my = 0.5 * (px + ox), 0.5 * (py + oy)
                        cell_key = (int(mx // 6.0), int(my // 6.0))
                        if cell_key not in seen_median_cells:
                            seen_median_cells.add(cell_key)
                            vx, vy = ox - px, oy - py
                            vl = math.hypot(vx, vy)
                            ux, uy = vx / vl, vy / vl
                            # Median spans between inner curbs (+CURB_WIDTH from each carriageway edge)
                            in_a = hw_left[i] + CURB_WIDTH - 0.02
                            in_b = min(hw_nom, max(1.9, 0.5 * opp_d - 0.55)) + CURB_WIDTH - 0.02
                            if opp_d - (in_a + in_b) >= 0.75:
                                med_run_left.append((px + ux * in_a, py + uy * in_a))
                                med_run_opp.append((ox - ux * in_b, oy - uy * in_b))
                                continue
                    if len(med_run_left) >= 2:
                        median_strips.append((med_run_left, med_run_opp, seg["name"]))
                    med_run_left, med_run_opp = [], []
                if len(med_run_left) >= 2:
                    median_strips.append((med_run_left, med_run_opp, seg["name"]))

            # 4. Roadway Markings: Centerlines, Lane Dashes, Bike Lanes, Edge Lines, & Mid-block Crosswalks
            run_len = polyline_length(pts)
            # 4a. Centerline (2-way roads)
            if not prof["oneway"] and hw_nom >= 3.2:
                # Double solid yellow on arterials/collectors, dashed yellow on quiet residential
                if prof["major"]:
                    for y_off in (-0.12, +0.12):
                        for i in range(n_pts - 1):
                            for s_idx, (a, b) in enumerate([(i, i + 1)]):
                                nx0, ny0 = norms[a]
                                nx1, ny1 = norms[b]
                                p0 = (pts[a][0] + nx0 * (y_off - 0.055), pts[a][1] + ny0 * (y_off - 0.055), Z_CROWN + Z_PAINT_OFFSET)
                                p1 = (pts[a][0] + nx0 * (y_off + 0.055), pts[a][1] + ny0 * (y_off + 0.055), Z_CROWN + Z_PAINT_OFFSET)
                                p2 = (pts[b][0] + nx1 * (y_off + 0.055), pts[b][1] + ny1 * (y_off + 0.055), Z_CROWN + Z_PAINT_OFFSET)
                                p3 = (pts[b][0] + nx1 * (y_off - 0.055), pts[b][1] + ny1 * (y_off - 0.055), Z_CROWN + Z_PAINT_OFFSET)
                                paint_acc.add_quad(p0, p1, p2, p3, "Mat_Paint_Yellow_DoubleLine")
                else:
                    # Dashed yellow centerline
                    s_pos = 2.0
                    while s_pos + 3.0 < run_len - 1.5:
                        st = sample_point_on_polyline(pts, s_pos + 1.5)
                        if st is not None:
                            paint_acc.add_paint_rect(st[0], st[1], 3.0, 0.12, Z_CROWN, "Mat_Paint_Yellow_DoubleLine")
                        s_pos += 9.0

            # 4b. Multi-lane dashed white lane divider on 2+ lane oneway carriageways (Harrison, Williams, Jischke, US-231)
            if prof["oneway"] and prof["lanes"] >= 2 and run_len > 6.0:
                s_pos = 1.5
                while s_pos + 3.0 < run_len - 1.5:
                    st = sample_point_on_polyline(pts, s_pos + 1.5)
                    if st is not None:
                        paint_acc.add_paint_rect(st[0], st[1], 3.0, 0.12, Z_CROWN, "Mat_Paint_White_Thermoplastic")
                    s_pos += 8.5

            # 4c. Bike Lanes (1.45 m striped bike lanes + vivid MUTCD green bike-lane accent strips near intersections!)
            if prof["bike_lane"] and hw_nom >= 4.2:
                bike_sides = (+1.0,) if prof["oneway"] else (-1.0, +1.0)
                for bs in bike_sides:
                    # Continuous white bike-lane boundary stripe 1.45 m inside curb
                    for i in range(n_pts - 1):
                        off_a = bs * (hw_right[i] if bs > 0 else hw_left[i]) - bs * 1.45
                        off_b = bs * (hw_right[i + 1] if bs > 0 else hw_left[i + 1]) - bs * 1.45
                        za = crown_z(off_a / max(hw_nom, 1.0)) + Z_PAINT_OFFSET
                        zb = crown_z(off_b / max(hw_nom, 1.0)) + Z_PAINT_OFFSET
                        nx0, ny0 = norms[i]
                        nx1, ny1 = norms[i + 1]
                        p0 = (pts[i][0] + nx0 * (off_a - 0.06), pts[i][1] + ny0 * (off_a - 0.06), za)
                        p1 = (pts[i][0] + nx0 * (off_a + 0.06), pts[i][1] + ny0 * (off_a + 0.06), za)
                        p2 = (pts[i + 1][0] + nx1 * (off_b + 0.06), pts[i + 1][1] + ny1 * (off_b + 0.06), zb)
                        p3 = (pts[i + 1][0] + nx1 * (off_b - 0.06), pts[i + 1][1] + ny1 * (off_b - 0.06), zb)
                        paint_acc.add_quad(p0, p1, p2, p3, "Mat_Paint_White_Thermoplastic")

                    # Vivid MUTCD green bike-lane conflict boxes near segment ends (approaching intersections)
                    for g_dist in (min(4.5, run_len * 0.25), max(run_len - 4.5, run_len * 0.75)):
                        if run_len < 12.0:
                            continue
                        st = sample_point_on_polyline(pts, g_dist)
                        if st is not None:
                            (gx, gy), (gtx, gty) = st
                            gnx, gny = gty, -gtx
                            boff = bs * (hw_nom - 0.85)
                            zb = crown_z(boff / max(hw_nom, 1.0))
                            paint_acc.add_paint_rect(
                                (gx + gnx * boff, gy + gny * boff), (gtx, gty),
                                6.0, 1.20, zb, "Mat_Paint_BikeLane_Green"
                            )

            # 4d. White outer edge lines on major roads without bike lanes
            elif prof["major"] and run_len > 6.0:
                for bs in (-1.0, +1.0):
                    for i in range(n_pts - 1):
                        off_a = bs * ((hw_right[i] if bs > 0 else hw_left[i]) - 0.42)
                        off_b = bs * ((hw_right[i + 1] if bs > 0 else hw_left[i + 1]) - 0.42)
                        za = crown_z(off_a / max(hw_nom, 1.0)) + Z_PAINT_OFFSET
                        zb = crown_z(off_b / max(hw_nom, 1.0)) + Z_PAINT_OFFSET
                        nx0, ny0 = norms[i]
                        nx1, ny1 = norms[i + 1]
                        p0 = (pts[i][0] + nx0 * (off_a - 0.055), pts[i][1] + ny0 * (off_a - 0.055), za)
                        p1 = (pts[i][0] + nx0 * (off_a + 0.055), pts[i][1] + ny0 * (off_a + 0.055), za)
                        p2 = (pts[i + 1][0] + nx1 * (off_b + 0.055), pts[i + 1][1] + ny1 * (off_b + 0.055), zb)
                        p3 = (pts[i + 1][0] + nx1 * (off_b - 0.055), pts[i + 1][1] + ny1 * (off_b - 0.055), zb)
                        paint_acc.add_quad(p0, p1, p2, p3, "Mat_Paint_White_Thermoplastic")

            # 4e. Painted Turn Arrows near major intersections (on Harrison, Jischke, McCormick, Williams)
            if prof["major"] and run_len > 22.0:
                for arrow_s, dir_sign in ((8.5, -1.0), (run_len - 8.5, +1.0)):
                    if prof["oneway"] and dir_sign < 0:
                        continue
                    st = sample_point_on_polyline(pts, arrow_s)
                    if st is not None:
                        (ax_p, ay_p), (atx, aty) = st
                        anx, any_ = aty, -atx
                        # Right-hand travel lane center
                        lane_u = (0.0 if (prof["oneway"] and prof["lanes"] == 1) else (dir_sign * min(1.75, hw_nom * 0.42)))
                        cx_a = ax_p + anx * lane_u
                        cy_a = ay_p + any_ * lane_u
                        zb = crown_z(lane_u / max(hw_nom, 1.0))
                        ftx, fty = atx * dir_sign, aty * dir_sign
                        # Arrow shaft + triangular arrowhead
                        paint_acc.add_paint_rect((cx_a - ftx * 0.7, cy_a - fty * 0.7), (ftx, fty), 2.1, 0.24, zb, "Mat_Paint_White_Thermoplastic")
                        paint_acc.add_paint_triangle((cx_a + ftx * 0.35, cy_a + fty * 0.35), (-ftx, -fty), 0.78, 1.05, zb, "Mat_Paint_White_Thermoplastic")

            # 4f. Mid-block OSM Crosswalks (with RRFB beacons on major campus corridors)
            if run_len > 18.0:
                placed_xwalk_s: list[float] = []
                acc_s = 0.0
                for i in range(n_pts - 1):
                    ax_s, ay_s = pts[i]
                    bx_s, by_s = pts[i + 1]
                    sl = math.hypot(bx_s - ax_s, by_s - ay_s)
                    if sl < 0.5:
                        continue
                    for cx_o, cy_o in osm_crossings:
                        if abs(cx_o - 0.5 * (ax_s + bx_s)) > sl + 4.0 or abs(cy_o - 0.5 * (ay_s + by_s)) > sl + 4.0:
                            continue
                        dx_s, dy_s = bx_s - ax_s, by_s - ay_s
                        t = ((cx_o - ax_s) * dx_s + (cy_o - ay_s) * dy_s) / (sl * sl)
                        if 0.0 <= t <= 1.0:
                            proj_x, proj_y = ax_s + t * dx_s, ay_s + t * dy_s
                            if math.hypot(cx_o - proj_x, cy_o - proj_y) <= 2.8:
                                s_here = acc_s + t * sl
                                if 7.0 < s_here < run_len - 7.0 and all(abs(s_here - ps) > 16.0 for ps in placed_xwalk_s):
                                    placed_xwalk_s.append(s_here)
                                    tx_s, ty_s = dx_s / sl, dy_s / sl
                                    add_continental_crosswalk(paint_acc, (proj_x, proj_y), (tx_s, ty_s), hw_nom, bar_length=2.60)
                                    if prof["major"]:
                                        nx_s, ny_s = ty_s, -tx_s
                                        # Only place mid-block ADA ramps on outer sidewalk side(s) (never protruding into dual-carriageway medians!)
                                        ramp_sides = (+1.0,) if prof["oneway"] else (+1.0, -1.0)
                                        for sgn in ramp_sides:
                                            add_ada_curb_ramp(
                                                curb_acc,
                                                (proj_x + nx_s * sgn * hw_nom, proj_y + ny_s * sgn * hw_nom),
                                                (nx_s * sgn, ny_s * sgn), 1.35, curb_export,
                                                f"midblock_{seg['seg_id']}", add_rear_landing=True,
                                            )
                                        # Place RRFB beacon on right curb (solidly grounded on pedestal!)
                                        bx_r = proj_x + nx_s * (hw_nom + 0.90) - tx_s * 2.1
                                        by_r = proj_y + ny_s * (hw_nom + 0.90) - ty_s * 2.1
                                        prop_placer.place(
                                            "Prop_Pedestrian_CrossingBeacon", (bx_r, by_r, Z_CURB_TOP),
                                            math.atan2(-ny_s, -nx_s), f"RWS_MidRRFB_{seg['seg_id']}_{int(s_here)}", min_spacing=24.0
                                        )
                    acc_s += sl

            # 5. Street Lighting (Single-arm LED poles along curbs) & Storm Grates along Major Corridors
            if prof["major"] and run_len >= 18.0:
                lamp_spacing = 36.0
                s_pos = 14.0
                alt = 0
                while s_pos < run_len - 10.0:
                    st = sample_point_on_polyline(pts, s_pos)
                    if st is not None:
                        (lx, ly), (ltx, lty) = st
                        lnx, lny = lty, -ltx
                        # On dual carriageways, put single-arm LEDs on outer (+1) curb (median gets double-arm LEDs!)
                        side = +1.0 if prof["oneway"] else (+1.0 if alt % 2 == 0 else -1.0)
                        px_l = lx + lnx * side * (hw_nom + CURB_WIDTH + 0.95)
                        py_l = ly + lny * side * (hw_nom + CURB_WIDTH + 0.95)
                        # +X mast arm points INWARD toward street (-lnx*side, -lny*side)
                        rot_l = math.atan2(-lny * side, -lnx * side)
                        prop_placer.place(
                            "Prop_Lamp_StreetLED_Single", (px_l, py_l, Z_CURB_TOP), rot_l,
                            f"RWS_LED_{seg['seg_id']}_{alt}", min_spacing=26.0
                        )
                        # Storm grate every ~55m in outer gutter
                        if alt % 2 == 0:
                            gx = lx + lnx * side * (hw_nom - 0.18)
                            gy = ly + lny * side * (hw_nom - 0.18)
                            g_rot = math.atan2(lny * side, lnx * side) - math.pi * 0.5
                            prop_placer.place(
                                "Prop_StormGrate_Curb", (gx, gy, Z_GUTTER), g_rot,
                                f"RWS_GrateMid_{seg['seg_id']}_{alt}", min_spacing=42.0
                            )
                    s_pos += lamp_spacing
                    alt += 1

    # ------------------------------------------------------------------
    # STEP D: Build Raised Landscaped Medians & Brick Bullnoses (Dual Carriageways)
    # ------------------------------------------------------------------
    print(f"Building {len(median_strips)} raised landscaped medians between dual carriageways")
    for mi, (edge_a, edge_b, st_name) in enumerate(median_strips):
        n_m = min(len(edge_a), len(edge_b))
        if n_m < 2:
            continue
        # Ensure consistent strip length
        L_med = polyline_length(edge_a)
        if L_med < 3.0:
            continue

        # Top surface of median: red brick paver bullnoses on first/last ~3.5 m, lush turf in center!
        acc_d = 0.0
        for i in range(n_m - 1):
            a0, a1 = edge_a[i], edge_a[i + 1]
            b0, b1 = edge_b[i], edge_b[i + 1]
            sl = math.hypot(a1[0] - a0[0], a1[1] - a0[1])
            is_nose = (acc_d < 3.8) or (acc_d + sl > L_med - 3.8)
            mat_top = "Mat_Brick_Purdue_Herringbone" if is_nose else "Mat_Turf_Midwest_Lush"
            z_top = Z_MEDIAN_BRICK if is_nose else Z_MEDIAN_TURF
            curb_acc.add_poly(
                [(a0[0], a0[1], z_top), (a1[0], a1[1], z_top), (b1[0], b1[1], z_top), (b0[0], b0[1], z_top)],
                mat_top,
            )
            acc_d += sl

        # Rounded 6-inch concrete bullnose caps at both ends of raised median (embedded down to Z=-0.025 m!)
        for end_a, end_b, inward_a, inward_b in (
            (edge_a[0], edge_b[0], edge_a[1], edge_b[1]),
            (edge_a[-1], edge_b[-1], edge_a[-2], edge_b[-2]),
        ):
            mx_e = 0.5 * (end_a[0] + end_b[0])
            my_e = 0.5 * (end_a[1] + end_b[1])
            half_span = 0.5 * math.hypot(end_b[0] - end_a[0], end_b[1] - end_a[1])
            # Outward nose direction pointing AWAY from median interior
            ix_m = 0.5 * (inward_a[0] + inward_b[0])
            iy_m = 0.5 * (inward_a[1] + inward_b[1])
            ox_n, oy_n = mx_e - ix_m, my_e - iy_m
            ol = math.hypot(ox_n, oy_n)
            if ol > 1e-4 and half_span >= 0.35:
                ox_n, oy_n = ox_n / ol, oy_n / ol
                # Unit vector from center to end_a
                ux_a = (end_a[0] - mx_e) / half_span
                uy_a = (end_a[1] - my_e) / half_span
                nose_r = min(half_span, 1.35)
                n_nose = 6
                nose_ring = []
                for kn in range(n_nose + 1):
                    th = math.pi * (kn / n_nose)
                    px_n = mx_e + ux_a * (half_span * math.cos(th)) + ox_n * (nose_r * math.sin(th))
                    py_n = my_e + uy_a * (half_span * math.cos(th)) + oy_n * (nose_r * math.sin(th))
                    nose_ring.append((px_n, py_n))
                # Solid rounded bullnose concrete rim + red-brick paver infill!
                curb_acc.add_solid_slab(
                    nose_ring, z_bot=Z_SUBGRADE_EMBED, z_top=Z_MEDIAN_BRICK,
                    top_mat="Mat_Brick_Purdue_Herringbone", side_mat="Mat_Concrete_Curb_Weathered",
                )
            else:
                curb_acc.add_quad(
                    (end_a[0], end_a[1], Z_SUBGRADE_EMBED), (end_b[0], end_b[1], Z_SUBGRADE_EMBED),
                    (end_b[0], end_b[1], Z_CURB_TOP), (end_a[0], end_a[1], Z_CURB_TOP),
                    "Mat_Concrete_Curb_Weathered",
                )

        # Twin-arm Street LED poles down the center of wide landscaped medians (>= 2.2 m wide)
        med_center = [(0.5 * (edge_a[i][0] + edge_b[i][0]), 0.5 * (edge_a[i][1] + edge_b[i][1])) for i in range(n_m)]
        med_w = math.hypot(edge_a[n_m // 2][0] - edge_b[n_m // 2][0], edge_a[n_m // 2][1] - edge_b[n_m // 2][1])
        if med_w >= 1.8 and L_med >= 14.0:
            s_m = 9.0
            k_m = 0
            while s_m < L_med - 7.0:
                st = sample_point_on_polyline(med_center, s_m)
                if st is not None:
                    (mx, my), (mtx, mty) = st
                    # Arms (+/-X) reach PERPENDICULAR across both carriageways!
                    rot_m = math.atan2(-mtx, mty)
                    prop_placer.place(
                        "Prop_Lamp_StreetLED_Double", (mx, my, Z_CURB_TOP), rot_m,
                        f"RWS_MedLED_{mi}_{k_m}", min_spacing=30.0
                    )
                s_m += 36.0
                k_m += 1

        # Export closed median ring
        ring_xy = [[round(p[0], 3), round(p[1], 3)] for p in edge_a] + [[round(p[0], 3), round(p[1], 3)] for p in reversed(edge_b)]
        curb_export["island_rings"].append({
            "id": f"median_{mi:03d}_{st_name.lower().replace(' ', '_')[:20]}",
            "z_curb_top_m": Z_CURB_TOP,
            "xy_m": ring_xy,
        })

    # ------------------------------------------------------------------
    # STEP E: Build All Owned Major Intersections
    # ------------------------------------------------------------------
    owned_major_count = 0
    for nid, legs in owned_ix_legs.items():
        if node_role.get(nid) != "owned_major":
            continue
        build_owned_intersection(
            ix_by_node[nid], legs, asphalt_acc, curb_acc, paint_acc, curb_export, prop_placer
        )
        owned_major_count += 1
    print(f"Built {owned_major_count} owned major intersections with fillets, ADA ramps, crosswalks & control")

    # ------------------------------------------------------------------
    # STEP F: Place Verified CityBus Shelters Along roads_west_south
    # ------------------------------------------------------------------
    # Curated + OSM-verified CityBus shelter sites along roads_west_south (open front -Y facing street!)
    # Check OSM bus_stop points within 16m of our ways + key Purdue west-campus transit stops (Co-Rec / Jischke, McCormick, McCutcheon, Harrison)
    bus_sites = []
    for p in osm["features"]["points"]:
        if p["category"] != "highway:bus_stop":
            continue
        bx, by = p["xy_m"]
        # Find nearest linear segment
        best_d = 14.0
        best_info = None
        for seg in segments:
            pts = seg["pts"]
            for i in range(len(pts) - 1):
                ax_s, ay_s = pts[i]
                bx_s, by_s = pts[i + 1]
                dx, dy = bx_s - ax_s, by_s - ay_s
                d2 = dx * dx + dy * dy
                if d2 < 1e-6:
                    continue
                t = max(0.0, min(1.0, ((bx - ax_s) * dx + (by - ay_s) * dy) / d2))
                px, py = ax_s + t * dx, ay_s + t * dy
                d = math.hypot(bx - px, by - py)
                if d < best_d:
                    best_d = d
                    sl = math.sqrt(d2)
                    best_info = (px, py, dx / sl, dy / sl, seg["prof"]["width"] * 0.5, seg["name"])
        if best_info is not None:
            px, py, tx, ty, hw, sname = best_info
            # Outward vector from road centerline toward bus stop point
            vx, vy = bx - px, by - py
            nx, ny = ty, -tx
            sgn = +1.0 if (vx * nx + vy * ny) >= 0 else -1.0
            out_x, out_y = nx * sgn, ny * sgn
            # Place shelter 2.05 m behind curb edge so front (-Y) opens cleanly onto a concrete boarding pad
            sx = px + out_x * (hw + CURB_WIDTH + 1.85)
            sy = py + out_y * (hw + CURB_WIDTH + 1.85)
            # Local -Y must point INTO street (-out_x, -out_y) -> local +Y = (+out_x, +out_y) -> rot_z = atan2(out_y, out_x) - pi/2
            rot_s = math.atan2(out_y, out_x) - math.pi * 0.5
            bus_sites.append((sx, sy, rot_s, out_x, out_y, sname))

    # Also add signature Purdue West Campus transit shelters at Co-Rec / Martin Jischke & Harrison/Russell EB
    extra_stops = [
        # (road_pt_xy, road_tangent_xy, outward_side_sign, half_w, label)
        ((-696.5, 42.0), (0.14, 0.99), +1.0, 5.5, "Jischke_CoRec"),
        ((-552.0, -785.0), (0.99, -0.04), +1.0, 3.3, "Harrison_Russell"),
    ]
    for (px, py), (tx, ty), sgn, hw, label in extra_stops:
        tl = math.hypot(tx, ty)
        tx, ty = tx / tl, ty / tl
        out_x, out_y = (ty * sgn), (-tx * sgn)
        sx = px + out_x * (hw + CURB_WIDTH + 2.15)
        sy = py + out_y * (hw + CURB_WIDTH + 2.15)
        rot_s = math.atan2(out_y, out_x) - math.pi * 0.5
        bus_sites.append((sx, sy, rot_s, out_x, out_y, label))

    for bi, (sx, sy, rot_s, ox, oy, label) in enumerate(bus_sites):
        placed = prop_placer.place(
            "Prop_CityBus_Shelter", (sx, sy, Z_CURB_TOP), rot_s,
            f"RWS_BusShelter_{bi:02d}", min_spacing=30.0, clearance_m=1.6
        )
        if placed is not None:
            # Build solid grounded concrete transit boarding pad (5.2 m x 3.1 m, Z=0.000..+0.150 m)
            tx, ty = -oy, ox
            pad_cx = sx - ox * 0.35
            pad_cy = sy - oy * 0.35
            hw_p, hd_p = 2.60, 1.55
            p0 = (pad_cx - tx * hw_p - ox * hd_p, pad_cy - ty * hw_p - oy * hd_p)
            p1 = (pad_cx + tx * hw_p - ox * hd_p, pad_cy + ty * hw_p - oy * hd_p)
            p2 = (pad_cx + tx * hw_p + ox * hd_p, pad_cy + ty * hw_p + oy * hd_p)
            p3 = (pad_cx - tx * hw_p + ox * hd_p, pad_cy - ty * hw_p + oy * hd_p)
            curb_acc.add_solid_slab(
                [p0, p1, p2, p3], z_bot=Z_SUBGRADE_EMBED, z_top=Z_CURB_TOP,
                top_mat="Mat_Concrete_Sidewalk_Sawcut_5ft", side_mat="Mat_Concrete_Curb_Weathered",
            )

    # ------------------------------------------------------------------
    # STEP G: Finalize Static Meshes, Normalize Relative Links & Save!
    # ------------------------------------------------------------------
    obj_asphalt = asphalt_acc.finalize(root_col)
    obj_curbs = curb_acc.finalize(root_col)
    obj_paint = paint_acc.finalize(root_col)

    # Re-enforce exact portable POSIX forward-slash relative library paths & save with relative_remap=False!
    for lib in bpy.data.libraries:
        low = lib.filepath.replace("\\", "/").lower()
        if "campus_materials_library.blend" in low:
            lib.filepath = MAT_LIB_REL
        elif "campus_props_library.blend" in low:
            lib.filepath = PROP_LIB_REL

    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True, relative_remap=False)

    # Export outer curb rings JSON for Wave 2/3 precincts
    curb_export["counts"] = {
        "curb_segments": len(curb_export["curb_segments"]),
        "intersection_fillets": len(curb_export["intersection_fillets"]),
        "island_rings": len(curb_export["island_rings"]),
        "roundabout_rings": len(curb_export["roundabout_rings"]),
        "ada_ramps": len(curb_export["ada_ramps"]),
    }
    OUT_CURBS.parent.mkdir(parents=True, exist_ok=True)
    OUT_CURBS.write_text(json.dumps(curb_export, indent=2), encoding="utf-8")

    total_faces = sum(len(o.data.polygons) for o in (obj_asphalt, obj_curbs, obj_paint))
    total_props = sum(prop_placer.counts.values())
    print("\n=== roads_west_south BUILD SUMMARY ===")
    print(f"Saved blend:  {OUT_BLEND}")
    print(f"Saved curbs:  {OUT_CURBS} ({curb_export['counts']})")
    print(f"Static faces: {total_faces:,} (asphalt={len(obj_asphalt.data.polygons):,}, curbs={len(obj_curbs.data.polygons):,}, markings={len(obj_paint.data.polygons):,})")
    print(f"Skipped faces (building clearance guard): asphalt={asphalt_acc.skipped_bldg_faces}, curbs={curb_acc.skipped_bldg_faces}, paint={paint_acc.skipped_bldg_faces}")
    print(f"Prop instances ({total_props} total, {prop_placer.skipped_clearance} skipped for building clearance):")
    for k, v in sorted(prop_placer.counts.items()):
        print(f"  {k:<34} {v:4d}")


# =============================================================================
# 8. AUDIT RENDERING (REOPENS EXACT SAVED .BLEND, NEVER SAVES BACK!)
# =============================================================================

def _setup_cycles_gpu(scene, samples=64, res_x=1600, res_y=1000):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 4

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
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -1.65


def _point_camera(cam_obj, loc, target, lens=32.0, ortho_scale=None):
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
        cam_obj.data.clip_start = 1.0
        cam_obj.data.clip_end = 10000.0
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
        cam_obj.data.clip_start = 0.2
        cam_obj.data.clip_end = 5000.0


def render_audit_views():
    """Reopen the EXACT saved roads_west_south.blend and render top-down, eye-level, & close-up QA views."""
    print("\n=== RENDERING AUDIT VIEWS FROM EXACT SAVED roads_west_south.blend ===")
    bpy.ops.wm.open_mainfile(filepath=str(OUT_BLEND))
    scene = bpy.context.scene
    _setup_cycles_gpu(scene, samples=48, res_x=1600, res_y=1000)

    # Temporary render staging collection (NEVER saved back!)
    stage_col = bpy.data.collections.new("_Audit_Render_Stage")
    scene.collection.children.link(stage_col)

    # Clear Midwest sunny afternoon Nishita sky
    world = bpy.data.worlds.new("_Audit_Sky_World")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    for st in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA"):
        try:
            sky.sky_type = st
            break
        except Exception:
            pass
    sky.sun_disc = True
    sky.sun_elevation = math.radians(28.0)
    sky.sun_rotation = math.radians(225.0)  # warm southwest afternoon sun
    sky.altitude = 188.0
    sky.air_density = 1.0
    if hasattr(sky, "dust_density"):
        sky.dust_density = 0.8
    elif hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 0.8
    bg.inputs["Strength"].default_value = 0.38
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Matte subgrade context plane at Z = -0.025 m (strictly below gutter Z=0.000!)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=2600.0)
    for v in bm.verts:
        v.co.x += 200.0
        v.co.y -= 25.0
        v.co.z = -0.025
    gm = bpy.data.meshes.new("_Audit_Subgrade_Mesh")
    bm.to_mesh(gm)
    bm.free()
    # Use linked campus turf material for realistic campus green ground contrast
    turf_mat = bpy.data.materials.get("Mat_Turf_Midwest_Lush")
    if turf_mat is not None:
        gm.materials.append(turf_mat)
    g_obj = bpy.data.objects.new("_Audit_Subgrade", gm)
    stage_col.objects.link(g_obj)

    cam_data = bpy.data.cameras.new("_Audit_Camera")
    cam_obj = bpy.data.objects.new("_Audit_Camera", cam_data)
    stage_col.objects.link(cam_obj)
    scene.camera = cam_obj

    AUDIT_DIR.mkdir(parents=True, exist_ok=True)

    shots = [
        # 1. Full corridor top-down orthophoto overview (entire 8.33 km^2 campus partition)
        ("01_overview_topdown_full.png",
         (200.0, -25.0, 1800.0), (200.0, -25.0, 0.0),
         {"ortho_scale": 3550.0, "res": (1920, 1400), "samples": 32}),
        # 1b. Zoomed top-down overview of Purdue West & South Campus core (Jischke, Harrison, McCormick, MacArthur, 3rd St)
        ("01b_overview_west_south_core.png",
         (-520.0, -340.0, 1200.0), (-520.0, -340.0, 0.0),
         {"ortho_scale": 2050.0, "res": (1920, 1400), "samples": 36}),
        # 2. Eye-level: Martin Jischke Dr & 3rd St (Co-Rec / Krach / Windsor gateway!)
        ("02_eyelevel_jischke_3rd.png",
         (-718.0, -38.0, 2.8), (-698.0, 14.0, 1.4),
         {"lens": 30.0, "res": (1600, 1000), "samples": 56}),
        # 3. Eye-level / low-oblique: Martin Jischke Dr & Harrison St Roundabout!
        ("03_eyelevel_jischke_harrison_roundabout.png",
         (-646.0, -794.0, 5.5), (-702.0, -769.0, 1.0),
         {"lens": 28.0, "res": (1600, 1000), "samples": 56}),
        # 4. Eye-level: Harrison St & S Russell St (dual carriageway + raised landscaped median + clean seam stop!)
        ("04_eyelevel_harrison_russell.png",
         (-568.0, -785.2, 2.7), (-496.0, -781.5, 1.4),
         {"lens": 30.0, "res": (1600, 1000), "samples": 56}),
        # 5. Eye-level: McCormick Rd & 3rd St (bike lanes, CityBus shelter, crosswalk, RRFB, street LEDs)
        ("05_eyelevel_mccormick_rd.png",
         (-1425.0, -42.0, 2.6), (-1441.0, 12.0, 1.3),
         {"lens": 30.0, "res": (1600, 1000), "samples": 56}),
        # 6. Eye-level: MacArthur Dr & 3rd St (West residential corridor intersection)
        ("06_eyelevel_macarthur_3rd.png",
         (-1010.0, -30.0, 2.6), (-1026.0, 8.0, 1.2),
         {"lens": 30.0, "res": (1600, 1000), "samples": 48}),
        # 7. Close-up 1: Jischke & 3rd — depressed ADA curb ramp + yellow tactile pad, 6" curb, storm grate, green bike lane & crosswalk!
        ("07_closeup_curb_ada_ramp_crosswalk.png",
         (-700.5, -13.0, 1.65), (-713.5, -13.8, 0.25),
         {"lens": 38.0, "res": (1600, 1000), "samples": 64}),
        # 8. Close-up 2: Jischke & Harrison Roundabout — mountable red-brick truck apron, 6" central island curb, lush turf & yield teeth!
        ("08_closeup_roundabout_apron_island.png",
         (-662.0, -780.5, 3.8), (-696.0, -771.0, 0.35),
         {"lens": 34.0, "res": (1600, 1000), "samples": 64}),
        # 9. Close-up 3: Owned Signalized Intersection (Main St & N 3rd St) — Mast-arm traffic signals, crosswalks & stop bars!
        ("09_closeup_signalized_mastarm.png",
         (1628.0, -937.0, 3.4), (1652.0, -916.0, 2.8),
         {"lens": 30.0, "res": (1600, 1000), "samples": 56}),
    ]

    for fname, loc, tgt, opts in shots:
        scene.render.resolution_x, scene.render.resolution_y = opts["res"]
        scene.cycles.samples = opts["samples"]
        _point_camera(cam_obj, loc, tgt, lens=opts.get("lens", 32.0), ortho_scale=opts.get("ortho_scale"))
        out_p = AUDIT_DIR / fname
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered: {out_p}")


if __name__ == "__main__":
    argv = sys.argv
    extra = argv[argv.index("--") + 1:] if "--" in argv else []
    if "--render-only" not in extra:
        build_roads_west_south()
    if "--render-audit" in extra or "--render-only" in extra:
        render_audit_views()
