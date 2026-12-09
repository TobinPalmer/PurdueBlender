#!/usr/bin/env python3
"""Build Wave 1 Layer B road corridor module: `roads_mitch_daniels_state` (r02).

Outputs:
  - modular/site/roads/roads_mitch_daniels_state.blend (collection: Roads_Mitch_Daniels_State)
  - research/campus_environment/curbs/roads_mitch_daniels_state_curbs.json
  - audit/site/roads_mitch_daniels_state/build_summary.json

Scope (README Section 3.1 Layer B & 3.2):
  - Builds ONLY the exact 224 OSM road ways & 323 owned intersections assigned to
    `roads_mitch_daniels_state` in `research/campus_environment/road_intersections.json`.
  - r02 geometric precision:
    1. Stop bars strictly on approaching right-hand lane (+n of outward leg; inbound
       one-way legs only; clipped clear of green bike lanes & center medians).
    2. Exact intersection hub perimeter built directly from straight apron ends + true
       tangent-arc corner curb fillets (curb_r = 3.5..6.5m) -> ZERO asphalt behind curbs,
       unified leg/way half-widths, and exact zero-overlap mid-block curb joins.
    3. Continuous curbs & south protected cycle track carried across straight T-junction
       through-sides (145 < ang_diff <= 215 deg), with CityBus boarding pads cleanly clear.
    4. Dual-carriageway asphalt-overlap spatial guard: south protected cycle track attached
       ONLY to undivided or southernmost eastbound (dx > 0) carriageways; true north_sign
       lighting placement keeping all poles/hydrants strictly off asphalt & cycle tracks.
    5. Clean cross-corridor stitching (Grant & State, University, Jischke), grounded solid
       3D poured-concrete pedestals (Z=-0.025..+0.150m) under every curbside prop, crosswalk
       spacing guard at closely-spaced Chauncey micro-nodes, and POSIX forward-slash relative
       links (`relative_remap=False`).

Usage:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
      --background --factory-startup \
      --python modular/site/roads/build_roads_mitch_daniels_state.py < /dev/null
"""
from __future__ import annotations

import json
import math
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import bmesh
import bpy
from mathutils import Vector

t0 = time.time()


def log(msg: str) -> None:
    print(f"[{time.time() - t0:6.2f}s] {msg}", flush=True)


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA_DIR = ROOT / "research" / "campus_environment"
RI_PATH = DATA_DIR / "road_intersections.json"
OSM_PATH = DATA_DIR / "osm_campus_full.json"
MASK_PATH = DATA_DIR / "building_footprints_mask.json"

MAT_LIB_ABS = ROOT / "modular" / "site" / "libraries" / "campus_materials_library.blend"
PROP_LIB_ABS = ROOT / "modular" / "site" / "libraries" / "campus_props_library.blend"
MAT_LIB_REL = "//../libraries/campus_materials_library.blend"
PROP_LIB_REL = "//../libraries/campus_props_library.blend"

OUT_BLEND = HERE / "roads_mitch_daniels_state.blend"
OUT_CURBS = DATA_DIR / "curbs" / "roads_mitch_daniels_state_curbs.json"
AUDIT_DIR = ROOT / "audit" / "site" / "roads_mitch_daniels_state"

CORRIDOR_ID = "roads_mitch_daniels_state"
COLLECTION_NAME = "Roads_Mitch_Daniels_State"
CAMPUS_BBOX = (-1500.0, 1900.0, -1250.0, 1200.0)

# Section 3.2 Z-stack constants
Z_GUTTER = 0.000
Z_CROWN = 0.025
Z_HUB_GUTTER = 0.001
Z_HUB_CROWN = 0.026
Z_PAINT_OFFSET = 0.008
Z_CURB_TOP = 0.150
CURB_WIDTH = 0.22

MITCH_DANIELS_NAMES = {"Mitch Daniels Boulevard"}
CHAUNCEY_FRESH_NAMES = {"Mitch Daniels Boulevard", "West State Street", "Wiggins Street", "Fowler Avenue"}
BIKE_LANE_NAMES = {"West State Street", "East State Street", "Wiggins Street", "Fowler Avenue"}
MAJOR_ARTERIAL_NAMES = {
    "Mitch Daniels Boulevard", "West State Street", "East State Street",
    "Wiggins Street", "Fowler Avenue", "North River Road", "South River Road",
    "Tapawingo Drive", "Columbia Street", "South Street",
}


# =============================================================================
# 1. GEOMETRY, BUILDING CLEARANCE & ASPHALT SPATIAL INDEXES
# =============================================================================

def clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def point_in_polygon(x: float, y: float, poly: list) -> bool:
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


def dist_pt_seg(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    vx, vy = bx - ax, by - ay
    l2 = vx * vx + vy * vy
    if l2 < 1e-12:
        return math.hypot(px - ax, py - ay)
    t = clamp(((px - ax) * vx + (py - ay) * vy) / l2, 0.0, 1.0)
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def point_to_poly_dist(x: float, y: float, poly: list) -> float:
    if point_in_polygon(x, y, poly):
        return 0.0
    best = float("inf")
    ax, ay = poly[-1]
    for bx, by in poly:
        d = dist_pt_seg(x, y, ax, ay, bx, by)
        if d < best:
            best = d
        ax, ay = bx, by
    return best


class BuildingClearanceIndex:
    def __init__(self, mask_path: Path, cell_size: float = 50.0):
        data = json.loads(mask_path.read_text(encoding="utf-8"))
        self.bldgs = [b for b in data.get("buildings", []) if b.get("in_campus_bounds", True)]
        self.cell = cell_size
        self.grid: dict[tuple[int, int], list[dict[str, Any]]] = {}
        pad = 15.0
        for b in self.bldgs:
            bb = b["footprint_bbox_xy_m"]
            for gx in range(math.floor((bb[0] - pad) / cell_size), math.floor((bb[1] + pad) / cell_size) + 1):
                for gy in range(math.floor((bb[2] - pad) / cell_size), math.floor((bb[3] + pad) / cell_size) + 1):
                    self.grid.setdefault((gx, gy), []).append(b)

    def min_dist(self, x: float, y: float, max_pad: float = 12.0) -> float:
        cands = self.grid.get((math.floor(x / self.cell), math.floor(y / self.cell)))
        if not cands:
            return 999.0
        best = 999.0
        for b in cands:
            bb = b["footprint_bbox_xy_m"]
            if x < bb[0] - max_pad or x > bb[1] + max_pad or y < bb[2] - max_pad or y > bb[3] + max_pad:
                continue
            d = point_to_poly_dist(x, y, b["polygon_xy_m"])
            if d == 0.0:
                return 0.0
            if d < best:
                best = d
        return best

    def is_inside(self, x: float, y: float) -> bool:
        return self.min_dist(x, y, max_pad=2.0) == 0.0

    def safe_lateral_extent(
        self, x: float, y: float, nx: float, ny: float, desired: float, margin: float = 0.65
    ) -> float:
        d_center = self.min_dist(x, y, max_pad=desired + margin + 2.0)
        if d_center > desired + margin:
            return desired
        if d_center <= margin * 0.5:
            return 0.0
        lo, hi = 0.0, desired
        for _ in range(8):
            mid = 0.5 * (lo + hi)
            if self.min_dist(x + nx * mid, y + ny * mid, max_pad=margin + 2.0) >= margin:
                lo = mid
            else:
                hi = mid
        return lo


class RoadSpatialGrid:
    """Fast spatial index of all road segments & cycle-track segments to prevent prop/cycletrack overlaps."""
    def __init__(self, cell_size: float = 25.0):
        self.cell = cell_size
        self.segs: dict[tuple[int, int], list[tuple[float, float, float, float, float, int]]] = {}

    def add_segment(self, ax: float, ay: float, bx: float, by: float, half_w: float, owner_id: int) -> None:
        pad = half_w + 1.0
        x0, x1 = min(ax, bx) - pad, max(ax, bx) + pad
        y0, y1 = min(ay, by) - pad, max(ay, by) + pad
        rec = (ax, ay, bx, by, half_w, owner_id)
        for gx in range(math.floor(x0 / self.cell), math.floor(x1 / self.cell) + 1):
            for gy in range(math.floor(y0 / self.cell), math.floor(y1 / self.cell) + 1):
                self.segs.setdefault((gx, gy), []).append(rec)

    def overlaps_road(self, x: float, y: float, margin: float = 0.0, ignore_owner: int = -1) -> bool:
        cands = self.segs.get((math.floor(x / self.cell), math.floor(y / self.cell)))
        if not cands:
            return False
        for ax, ay, bx, by, hw, oid in cands:
            if oid == ignore_owner:
                continue
            if dist_pt_seg(x, y, ax, ay, bx, by) < hw + margin:
                return True
        return False


class PropOccupancyGrid:
    def __init__(self, cell_size: float = 10.0):
        self.cell = cell_size
        self.pts: dict[tuple[int, int], list[tuple[float, float, str]]] = {}

    def can_place(self, x: float, y: float, min_dist: float, kind: str = "generic") -> bool:
        gx, gy = math.floor(x / self.cell), math.floor(y / self.cell)
        for ix in range(gx - 1, gx + 2):
            for iy in range(gy - 1, gy + 2):
                for ox, oy, okind in self.pts.get((ix, iy), ()):
                    req = min_dist * (0.65 if (kind == "grate" or okind == "grate") else 1.0)
                    if math.hypot(x - ox, y - oy) < req:
                        return False
        return True

    def add(self, x: float, y: float, kind: str = "generic") -> None:
        key = (math.floor(x / self.cell), math.floor(y / self.cell))
        self.pts.setdefault(key, []).append((x, y, kind))


def clip_segment_bbox(a: tuple[float, float], b: tuple[float, float], bbox=CAMPUS_BBOX):
    x0, y0 = a
    x1, y1 = b
    dx, dy = x1 - x0, y1 - y0
    p = (-dx, dx, -dy, dy)
    q = (x0 - bbox[0], bbox[1] - x0, y0 - bbox[2], bbox[3] - y0)
    u0, u1 = 0.0, 1.0
    for pi, qi in zip(p, q):
        if abs(pi) < 1e-12:
            if qi < 0.0:
                return None
            continue
        t = qi / pi
        if pi < 0.0:
            u0 = max(u0, t)
        else:
            u1 = min(u1, t)
        if u0 > u1:
            return None
    return ((x0 + u0 * dx, y0 + u0 * dy), (x0 + u1 * dx, y0 + u1 * dy))


def clip_polyline_to_bbox(pts: list[tuple[float, float]], bbox=CAMPUS_BBOX) -> list[list[tuple[float, float]]]:
    runs: list[list[tuple[float, float]]] = []
    cur: list[tuple[float, float]] = []
    for a, b in zip(pts, pts[1:]):
        cl = clip_segment_bbox(a, b, bbox)
        if cl is None:
            if len(cur) >= 2:
                runs.append(cur)
            cur = []
            continue
        ca, cb = cl
        if not cur or math.hypot(cur[-1][0] - ca[0], cur[-1][1] - ca[1]) > 0.05:
            if len(cur) >= 2:
                runs.append(cur)
            cur = [ca]
        if math.hypot(cur[-1][0] - cb[0], cur[-1][1] - cb[1]) > 0.05:
            cur.append(cb)
    if len(cur) >= 2:
        runs.append(cur)
    return runs


def polyline_length(pts: list[tuple[float, float]]) -> float:
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def trim_polyline_ends(pts: list[tuple[float, float]], trim_start: float, trim_end: float) -> list[tuple[float, float]]:
    total = polyline_length(pts)
    if total <= trim_start + trim_end + 0.4:
        return []

    def slice_from_start(line: list[tuple[float, float]], dist: float) -> list[tuple[float, float]]:
        if dist <= 1e-4:
            return list(line)
        acc = 0.0
        for i in range(len(line) - 1):
            a, b = line[i], line[i + 1]
            seg = math.hypot(b[0] - a[0], b[1] - a[1])
            if acc + seg >= dist:
                t = (dist - acc) / max(seg, 1e-9)
                return [(a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))] + list(line[i + 1:])
            acc += seg
        return []

    cut1 = slice_from_start(pts, trim_start)
    if len(cut1) < 2:
        return []
    cut2 = slice_from_start(list(reversed(cut1)), trim_end)
    if len(cut2) < 2:
        return []
    return list(reversed(cut2))


def split_polyline_at_points(
    pts: list[tuple[float, float]],
    split_pts: list[tuple[float, float, float]],
    tol: float = 1.8,
) -> list[list[tuple[float, float]]]:
    if not split_pts or len(pts) < 2:
        return [pts]
    total = polyline_length(pts)
    cut_dists = []
    acc = 0.0
    for a, b in zip(pts, pts[1:]):
        vx, vy = b[0] - a[0], b[1] - a[1]
        seg = math.hypot(vx, vy)
        if seg < 1e-6:
            continue
        l2 = seg * seg
        for sx, sy, _td in split_pts:
            t = clamp(((sx - a[0]) * vx + (sy - a[1]) * vy) / l2, 0.0, 1.0)
            px, py = a[0] + t * vx, a[1] + t * vy
            if math.hypot(sx - px, sy - py) <= tol:
                d_along = acc + t * seg
                if 2.0 < d_along < total - 2.0:
                    cut_dists.append(d_along)
        acc += seg
    if not cut_dists:
        return [pts]
    cut_dists.sort()
    dedup = [cut_dists[0]]
    for d in cut_dists[1:]:
        if d - dedup[-1] > 2.0:
            dedup.append(d)
    bounds = [0.0] + dedup + [total]
    sub_runs = []
    for d0, d1 in zip(bounds, bounds[1:]):
        if d1 - d0 < 1.0:
            continue
        sub = trim_polyline_ends(pts, d0, max(0.0, total - d1))
        if len(sub) >= 2:
            sub_runs.append(sub)
    return sub_runs if sub_runs else [pts]


def resample_polyline(pts: list[tuple[float, float]], max_seg: float = 12.0) -> list[tuple[float, float]]:
    if len(pts) < 2:
        return list(pts)
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        if d > max_seg:
            n = int(math.ceil(d / max_seg))
            for k in range(1, n + 1):
                t = k / n
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        elif d > 0.08:
            out.append(b)
    return out


def sample_polyline_at(pts: list[tuple[float, float]], dist: float) -> tuple[float, float, float, float] | None:
    acc = 0.0
    for a, b in zip(pts, pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        seg = math.hypot(dx, dy)
        if seg < 1e-6:
            continue
        if acc + seg >= dist:
            t = clamp((dist - acc) / seg, 0.0, 1.0)
            return (a[0] + t * dx, a[1] + t * dy, dx / seg, dy / seg)
        acc += seg
    return None


def compute_miter_normals(pts: list[tuple[float, float]]) -> list[tuple[float, float, float]]:
    n = len(pts)
    res = []
    for i in range(n):
        if i == 0:
            dx, dy = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
            d = max(math.hypot(dx, dy), 1e-9)
            res.append((-dy / d, dx / d, 1.0))
        elif i == n - 1:
            dx, dy = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
            d = max(math.hypot(dx, dy), 1e-9)
            res.append((-dy / d, dx / d, 1.0))
        else:
            dx1, dy1 = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]
            dx2, dy2 = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
            d1 = max(math.hypot(dx1, dy1), 1e-9)
            d2 = max(math.hypot(dx2, dy2), 1e-9)
            n1x, n1y = -dy1 / d1, dx1 / d1
            n2x, n2y = -dy2 / d2, dx2 / d2
            mx, my = n1x + n2x, n1y + n2y
            ml = math.hypot(mx, my)
            if ml < 1e-4:
                res.append((n1x, n1y, 1.0))
            else:
                mx /= ml
                my /= ml
                dot = mx * n1x + my * n1y
                scale = clamp(1.0 / max(dot, 0.45), 1.0, 1.85)
                res.append((mx, my, scale))
    return res


def crown_z(u_norm: float, z_gutter: float = Z_GUTTER, z_crown: float = Z_CROWN) -> float:
    u = clamp(abs(u_norm), 0.0, 1.0)
    return z_gutter + (z_crown - z_gutter) * (1.0 - u * u)


# =============================================================================
# 2. BMESH BUILDER BUCKETS
# =============================================================================

class MeshBucket:
    def __init__(self, name: str, material_name: str):
        self.name = name
        self.material_name = material_name
        self.bm = bmesh.new()
        self.face_count = 0

    def add_quad_safe(
        self,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        p2: tuple[float, float, float],
        p3: tuple[float, float, float],
        bldg_idx: BuildingClearanceIndex | None = None,
    ) -> bool:
        if bldg_idx is not None:
            cx = 0.25 * (p0[0] + p1[0] + p2[0] + p3[0])
            cy = 0.25 * (p0[1] + p1[1] + p2[1] + p3[1])
            cz = 0.25 * (p0[2] + p1[2] + p2[2] + p3[2])
            if cz > 0.004 and bldg_idx.is_inside(cx, cy):
                return False
        try:
            v0 = self.bm.verts.new(p0)
            v1 = self.bm.verts.new(p1)
            v2 = self.bm.verts.new(p2)
            v3 = self.bm.verts.new(p3)
            self.bm.faces.new((v0, v1, v2, v3))
            self.face_count += 1
            return True
        except ValueError:
            return False

    def add_tri_safe(
        self,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        p2: tuple[float, float, float],
        bldg_idx: BuildingClearanceIndex | None = None,
    ) -> bool:
        if bldg_idx is not None:
            cx = (p0[0] + p1[0] + p2[0]) / 3.0
            cy = (p0[1] + p1[1] + p2[1]) / 3.0
            cz = (p0[2] + p1[2] + p2[2]) / 3.0
            if cz > 0.004 and bldg_idx.is_inside(cx, cy):
                return False
        try:
            v0 = self.bm.verts.new(p0)
            v1 = self.bm.verts.new(p1)
            v2 = self.bm.verts.new(p2)
            self.bm.faces.new((v0, v1, v2))
            self.face_count += 1
            return True
        except ValueError:
            return False

    def add_oriented_strip(
        self,
        cx: float, cy: float, z: float,
        tx: float, ty: float,
        length: float, width: float,
        bldg_idx: BuildingClearanceIndex | None = None,
    ) -> None:
        nx, ny = -ty, tx
        hl, hw = length * 0.5, width * 0.5
        p0 = (cx - tx * hl - nx * hw, cy - ty * hl - ny * hw, z)
        p1 = (cx + tx * hl - nx * hw, cy + ty * hl - ny * hw, z)
        p2 = (cx + tx * hl + nx * hw, cy + ty * hl + ny * hw, z)
        p3 = (cx - tx * hl + nx * hw, cy - ty * hl + ny * hw, z)
        self.add_quad_safe(p0, p1, p2, p3, bldg_idx)

    def add_solid_box_oriented(
        self,
        cx: float, cy: float,
        z_bot: float, z_top: float,
        tx: float, ty: float,
        length: float, width: float,
        bldg_idx: BuildingClearanceIndex | None = None,
    ) -> None:
        nx, ny = -ty, tx
        hl, hw = length * 0.5, width * 0.5
        c_xy = [
            (cx - tx * hl - nx * hw, cy - ty * hl - ny * hw),
            (cx + tx * hl - nx * hw, cy + ty * hl - ny * hw),
            (cx + tx * hl + nx * hw, cy + ty * hl + ny * hw),
            (cx - tx * hl + nx * hw, cy - ty * hl + ny * hw),
        ]
        if bldg_idx is not None and bldg_idx.is_inside(cx, cy):
            return
        b = [(x, y, z_bot) for x, y in c_xy]
        t = [(x, y, z_top) for x, y in c_xy]
        self.add_quad_safe(t[0], t[1], t[2], t[3], bldg_idx)
        for i in range(4):
            j = (i + 1) % 4
            self.add_quad_safe(b[i], b[j], t[j], t[i], bldg_idx)

    def add_curb_ribbon(
        self,
        pts_inner: list[tuple[float, float]],
        pts_outer: list[tuple[float, float]],
        z_bot: float = -0.025,
        z_top: float = Z_CURB_TOP,
        bldg_idx: BuildingClearanceIndex | None = None,
        closed: bool = False,
    ) -> None:
        n = len(pts_inner)
        if n < 2 or len(pts_outer) != n:
            return
        seg_count = n if closed else n - 1
        for i in range(seg_count):
            j = (i + 1) % n
            ix0, iy0 = pts_inner[i]
            ix1, iy1 = pts_inner[j]
            ox0, oy0 = pts_outer[i]
            ox1, oy1 = pts_outer[j]
            if math.hypot(ix1 - ix0, iy1 - iy0) < 0.02 and math.hypot(ox1 - ox0, oy1 - oy0) < 0.02:
                continue
            if bldg_idx is not None:
                mx = 0.25 * (ix0 + ix1 + ox0 + ox1)
                my = 0.25 * (iy0 + iy1 + oy0 + oy1)
                if bldg_idx.min_dist(mx, my, max_pad=1.5) < 0.20:
                    continue
            self.add_quad_safe((ix0, iy0, z_top), (ix1, iy1, z_top), (ox1, oy1, z_top), (ox0, oy0, z_top), bldg_idx)
            self.add_quad_safe((ix0, iy0, z_bot), (ix1, iy1, z_bot), (ix1, iy1, z_top), (ix0, iy0, z_top), bldg_idx)
            self.add_quad_safe((ox1, oy1, z_bot), (ox0, oy0, z_bot), (ox0, oy0, z_top), (ox1, oy1, z_top), bldg_idx)
        if not closed:
            ix0, iy0 = pts_inner[0]
            ox0, oy0 = pts_outer[0]
            self.add_quad_safe((ox0, oy0, z_bot), (ix0, iy0, z_bot), (ix0, iy0, z_top), (ox0, oy0, z_top), bldg_idx)
            ix1, iy1 = pts_inner[-1]
            ox1, oy1 = pts_outer[-1]
            self.add_quad_safe((ix1, iy1, z_bot), (ox1, oy1, z_bot), (ox1, oy1, z_top), (ix1, iy1, z_top), bldg_idx)

    def to_blender_object(self, collection, materials_map: dict[str, Any]):
        if self.face_count == 0:
            self.bm.free()
            return None
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=0.002)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(self.name + "_Mesh")
        self.bm.to_mesh(mesh)
        self.bm.free()
        mat = materials_map.get(self.material_name)
        if mat is not None:
            mesh.materials.append(mat)
        obj = bpy.data.objects.new(self.name, mesh)
        collection.objects.link(obj)
        return obj


# =============================================================================
# 3. UNIFIED WIDTH & ROADWAY / MEDIAN / CYCLE-TRACK / INTERSECTION GENERATORS
# =============================================================================

def estimate_way_width(way: dict[str, Any]) -> tuple[float, int, bool]:
    """Unified width estimator shared identically by both mid-block ribbons & intersection hubs!"""
    tags = way["tags"]
    name = tags.get("name") or ""
    oneway = tags.get("oneway") == "yes"
    lanes_raw = tags.get("lanes")
    n_lanes = 2
    if lanes_raw:
        try:
            n_lanes = max(1, int(str(lanes_raw).split(";")[0]))
        except Exception:
            n_lanes = 2
    elif oneway:
        n_lanes = 2 if name in MAJOR_ARTERIAL_NAMES else 1

    w_tag = tags.get("width")
    if w_tag:
        try:
            w = float(str(w_tag).split()[0])
            if 3.2 <= w <= 22.0:
                return w, n_lanes, oneway
        except Exception:
            pass

    if name in MITCH_DANIELS_NAMES:
        if oneway:
            return (max(5.8, n_lanes * 3.35 + 0.8), n_lanes, True)
        return (max(10.6, n_lanes * 3.4 + 2.6), n_lanes, False)
    if name in MAJOR_ARTERIAL_NAMES:
        if oneway:
            return (max(4.8, min(14.5, n_lanes * 3.35 + 1.0)), n_lanes, True)
        return (max(9.6, min(16.0, n_lanes * 3.35 + 1.6)), n_lanes, False)
    hw = tags.get("highway") or ""
    if hw in ("primary", "primary_link", "secondary", "secondary_link"):
        return (5.4 if oneway else 9.2, n_lanes, oneway)
    return (4.6 if oneway else 7.6, n_lanes, oneway)


def build_crowned_ribbon(
    bucket: MeshBucket,
    pts: list[tuple[float, float]],
    hw_lefts: list[float],
    hw_rights: list[float],
    z_gutter: float,
    z_crown: float,
    bldg_idx: BuildingClearanceIndex,
) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    normals = compute_miter_normals(pts)
    us = (-1.0, -0.45, 0.0, 0.45, 1.0)
    rings = []
    left_edge = []
    right_edge = []
    for i, (px, py) in enumerate(pts):
        nx, ny, ms = normals[i]
        hl = hw_lefts[i] * ms
        hr = hw_rights[i] * ms
        row = []
        for u in us:
            off = (u * hl) if u >= 0.0 else (u * hr)
            z = crown_z(u, z_gutter, z_crown)
            row.append((px + nx * off, py + ny * off, z))
        rings.append(row)
        left_edge.append((row[-1][0], row[-1][1]))
        right_edge.append((row[0][0], row[0][1]))

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(len(us) - 1):
            bucket.add_quad_safe(r0[s], r1[s], r1[s + 1], r0[s + 1], bldg_idx)
    return left_edge, right_edge


def build_paint_ribbon(
    bucket: MeshBucket,
    pts: list[tuple[float, float]],
    offset_center: float,
    stripe_w: float,
    hw_ref: float,
    z_gutter: float,
    z_crown: float,
    bldg_idx: BuildingClearanceIndex,
    dashed: bool = False,
    dash_len: float = 3.0,
    gap_len: float = 6.0,
) -> None:
    if len(pts) < 2:
        return
    u_norm = clamp(offset_center / max(hw_ref, 1.0), -1.0, 1.0)
    z_p = crown_z(u_norm, z_gutter, z_crown) + Z_PAINT_OFFSET

    if not dashed:
        normals = compute_miter_normals(pts)
        o0 = offset_center - stripe_w * 0.5
        o1 = offset_center + stripe_w * 0.5
        for i in range(len(pts) - 1):
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            nax, nay, ma = normals[i]
            nbx, nby, mb = normals[i + 1]
            p0 = (ax + nax * o0 * ma, ay + nay * o0 * ma, z_p)
            p1 = (bx + nbx * o0 * mb, by + nby * o0 * mb, z_p)
            p2 = (bx + nbx * o1 * mb, by + nby * o1 * mb, z_p)
            p3 = (ax + nax * o1 * ma, ay + nay * o1 * ma, z_p)
            bucket.add_quad_safe(p0, p1, p2, p3, bldg_idx)
        return

    total = polyline_length(pts)
    pos = 1.5
    period = dash_len + gap_len
    while pos + dash_len <= total - 1.0:
        s0 = sample_polyline_at(pts, pos)
        s1 = sample_polyline_at(pts, pos + dash_len)
        if s0 and s1:
            ax, ay, tax, tay = s0
            bx, by, tbx, tby = s1
            nax, nay = -tay, tax
            nbx, nby = -tby, tbx
            o0 = offset_center - stripe_w * 0.5
            o1 = offset_center + stripe_w * 0.5
            bucket.add_quad_safe(
                (ax + nax * o0, ay + nay * o0, z_p),
                (bx + nbx * o0, by + nby * o0, z_p),
                (bx + nbx * o1, by + nby * o1, z_p),
                (ax + nax * o1, ay + nay * o1, z_p),
                bldg_idx,
            )
        pos += period


def add_turn_arrow(
    bucket: MeshBucket,
    cx: float, cy: float,
    tx: float, ty: float,
    z: float,
    direction: str,
    bldg_idx: BuildingClearanceIndex,
) -> None:
    nx, ny = -ty, tx
    bucket.add_oriented_strip(cx, cy, z, tx, ty, length=2.4, width=0.22, bldg_idx=bldg_idx)
    tip = (cx + tx * 1.95, cy + ty * 1.95, z)
    bl = (cx + tx * 1.05 + nx * 0.42, cy + ty * 1.05 + ny * 0.42, z)
    br = (cx + tx * 1.05 - nx * 0.42, cy + ty * 1.05 - ny * 0.42, z)
    bucket.add_tri_safe(bl, br, tip, bldg_idx)


def build_raised_boulevard_median(
    pts: list[tuple[float, float]],
    median_w: float,
    buckets: dict[str, MeshBucket],
    bldg_idx: BuildingClearanceIndex,
    island_rings_out: list[dict[str, Any]],
    street_name: str,
    way_id: int,
) -> list[tuple[float, float, float, float]]:
    total = polyline_length(pts)
    if total < 22.0:
        return []
    m_pts = trim_polyline_ends(pts, 4.5, 4.5)
    if len(m_pts) < 2 or polyline_length(m_pts) < 12.0:
        return []

    hw = median_w * 0.5
    cw = 0.18
    normals = compute_miter_normals(m_pts)

    for x, y in m_pts:
        if bldg_idx.min_dist(x, y, max_pad=hw + 4.0) < hw + 1.2:
            return []

    outer_ring: list[tuple[float, float]] = []
    inner_ring: list[tuple[float, float]] = []

    for i, (px, py) in enumerate(m_pts):
        nx, ny, ms = normals[i]
        outer_ring.append((px + nx * hw * ms, py + ny * hw * ms))
        inner_ring.append((px + nx * max(0.15, hw - cw) * ms, py + ny * max(0.15, hw - cw) * ms))

    ex, ey = m_pts[-1]
    edx, edy = m_pts[-1][0] - m_pts[-2][0], m_pts[-1][1] - m_pts[-2][1]
    ed = max(math.hypot(edx, edy), 1e-9)
    etx, ety = edx / ed, edy / ed
    enx, eny = -ety, etx
    for k in range(1, 5):
        ang = math.pi * (0.5 - k / 5.0)
        ca, sa = math.cos(ang), math.sin(ang)
        outer_ring.append((ex + etx * hw * ca + enx * hw * sa, ey + ety * hw * ca + eny * hw * sa))
        ihw = max(0.15, hw - cw)
        inner_ring.append((ex + etx * ihw * ca + enx * ihw * sa, ey + ety * ihw * ca + eny * ihw * sa))

    for i in range(len(m_pts) - 1, -1, -1):
        px, py = m_pts[i]
        nx, ny, ms = normals[i]
        outer_ring.append((px - nx * hw * ms, py - ny * hw * ms))
        inner_ring.append((px - nx * max(0.15, hw - cw) * ms, py - ny * max(0.15, hw - cw) * ms))

    sx, sy = m_pts[0]
    sdx, sdy = m_pts[1][0] - m_pts[0][0], m_pts[1][1] - m_pts[0][1]
    sd = max(math.hypot(sdx, sdy), 1e-9)
    stx, sty = sdx / sd, sdy / sd
    snx, sny = -sty, stx
    for k in range(1, 5):
        ang = math.pi * (-0.5 - k / 5.0)
        ca, sa = math.cos(ang), math.sin(ang)
        outer_ring.append((sx + stx * hw * ca + snx * hw * sa, sy + sty * hw * ca + sny * hw * sa))
        ihw = max(0.15, hw - cw)
        inner_ring.append((sx + stx * ihw * ca + snx * ihw * sa, sy + sty * ihw * ca + sny * ihw * sa))

    buckets["curb"].add_curb_ribbon(outer_ring, inner_ring, z_bot=-0.025, z_top=Z_CURB_TOP, bldg_idx=bldg_idx, closed=True)

    m_len = polyline_length(m_pts)
    ihw = max(0.20, hw - cw)
    nose_len = min(2.4, m_len * 0.22)
    n_seg = max(4, int(math.ceil(m_len / 5.0)))
    samples = [sample_polyline_at(m_pts, m_len * (k / n_seg)) for k in range(n_seg + 1)]
    samples = [s for s in samples if s is not None]
    for i in range(len(samples) - 1):
        ax, ay, tax, tay = samples[i]
        bx, by, tbx, tby = samples[i + 1]
        nax, nay = -tay, tax
        nbx, nby = -tby, tbx
        arc_mid = m_len * ((i + 0.5) / max(1, len(samples) - 1))
        if arc_mid < nose_len or arc_mid > m_len - nose_len:
            z_fill = Z_CURB_TOP - 0.005
            buckets["median_brick"].add_quad_safe(
                (ax - nax * ihw, ay - nay * ihw, z_fill),
                (bx - nbx * ihw, by - nby * ihw, z_fill),
                (bx + nbx * ihw, by + nby * ihw, z_fill),
                (ax + nax * ihw, ay + nay * ihw, z_fill),
                bldg_idx,
            )
        else:
            turf_hw = ihw * 0.68
            z_mulch = Z_CURB_TOP - 0.018
            z_turf = Z_CURB_TOP - 0.008
            buckets["median_turf"].add_quad_safe(
                (ax - nax * turf_hw, ay - nay * turf_hw, z_turf),
                (bx - nbx * turf_hw, by - nby * turf_hw, z_turf),
                (bx + nbx * turf_hw, by + nby * turf_hw, z_turf),
                (ax + nax * turf_hw, ay + nay * turf_hw, z_turf),
                bldg_idx,
            )
            for sgn in (-1.0, 1.0):
                a_in = (ax + nax * (sgn * turf_hw), ay + nay * (sgn * turf_hw), z_mulch)
                b_in = (bx + nbx * (sgn * turf_hw), by + nby * (sgn * turf_hw), z_mulch)
                b_out = (bx + nbx * (sgn * ihw), by + nby * (sgn * ihw), z_mulch)
                a_out = (ax + nax * (sgn * ihw), ay + nay * (sgn * ihw), z_mulch)
                if sgn > 0:
                    buckets["median_mulch"].add_quad_safe(a_in, b_in, b_out, a_out, bldg_idx)
                else:
                    buckets["median_mulch"].add_quad_safe(a_out, b_out, b_in, a_in, bldg_idx)

    for cx, cy, tx, ty in ((ex, ey, etx, ety), (sx, sy, -stx, -sty)):
        nx, ny = -ty, tx
        c_pt = (cx, cy, Z_CURB_TOP - 0.005)
        arc_pts = []
        for k in range(6):
            ang = math.pi * (-0.5 + k / 5.0)
            arc_pts.append((cx + tx * ihw * math.cos(ang) + nx * ihw * math.sin(ang),
                            cy + ty * ihw * math.cos(ang) + ny * ihw * math.sin(ang),
                            Z_CURB_TOP - 0.005))
        for p0, p1 in zip(arc_pts, arc_pts[1:]):
            buckets["median_brick"].add_tri_safe(c_pt, p0, p1, bldg_idx)

    island_rings_out.append({
        "way_id": way_id,
        "street_name": street_name,
        "kind": "boulevard_raised_median",
        "z_curb_top_m": Z_CURB_TOP,
        "xy_m": [[round(p[0], 3), round(p[1], 3)] for p in outer_ring],
    })

    lamp_pts = []
    if m_len >= 18.0:
        n_lamps = max(1, int(round(m_len / 36.0)))
        for k in range(n_lamps):
            s = sample_polyline_at(m_pts, m_len * ((k + 0.5) / n_lamps))
            if s:
                lamp_pts.append(s)
    return lamp_pts


def emit_cycletrack_strip(
    buf_in: list[tuple[float, float]],
    buf_out: list[tuple[float, float]],
    ct_out: list[tuple[float, float]],
    outer_curb: list[tuple[float, float]],
    ct_mid: list[tuple[float, float]],
    flip_winding: bool,
    green_ends: bool,
    buckets: dict[str, MeshBucket],
    bldg_idx: BuildingClearanceIndex,
    road_grid: RoadSpatialGrid,
    curb_segments_out: list[dict[str, Any]],
    way_id: int,
    ct_w: float = 2.60,
) -> None:
    if flip_winding:
        buckets["curb"].add_curb_ribbon(buf_out, buf_in, -0.025, Z_CURB_TOP, bldg_idx)
        buckets["curb"].add_curb_ribbon(outer_curb, ct_out, -0.025, Z_CURB_TOP, bldg_idx)
    else:
        buckets["curb"].add_curb_ribbon(buf_in, buf_out, -0.025, Z_CURB_TOP, bldg_idx)
        buckets["curb"].add_curb_ribbon(ct_out, outer_curb, -0.025, Z_CURB_TOP, bldg_idx)

    z_ct = 0.018
    n_p = len(buf_out)
    for i in range(n_p - 1):
        bkt = buckets["paint_green"] if (green_ends and (i == 0 or i == n_p - 2)) else buckets["cycletrack"]
        z_surf = z_ct + (0.003 if bkt is buckets["paint_green"] else 0.0)
        p0 = (buf_out[i][0], buf_out[i][1], z_surf)
        p1 = (buf_out[i + 1][0], buf_out[i + 1][1], z_surf)
        p2 = (ct_out[i + 1][0], ct_out[i + 1][1], z_surf)
        p3 = (ct_out[i][0], ct_out[i][1], z_surf)
        if flip_winding:
            bkt.add_quad_safe(p0, p3, p2, p1, bldg_idx)
        else:
            bkt.add_quad_safe(p0, p1, p2, p3, bldg_idx)
        # Register cycle track in spatial grid so no poles/hydrants land inside it!
        road_grid.add_segment(ct_mid[i][0], ct_mid[i][1], ct_mid[i + 1][0], ct_mid[i + 1][1], ct_w * 0.5 + 0.85, owner_id=-999)

    build_paint_ribbon(buckets["paint_yellow"], ct_mid, 0.0, 0.10, ct_w * 0.5, z_ct, z_ct, bldg_idx, dashed=True, dash_len=1.8, gap_len=2.6)
    build_paint_ribbon(buckets["paint_white"], ct_mid, -ct_w * 0.44, 0.09, ct_w * 0.5, z_ct, z_ct, bldg_idx, dashed=False)
    build_paint_ribbon(buckets["paint_white"], ct_mid, ct_w * 0.44, 0.09, ct_w * 0.5, z_ct, z_ct, bldg_idx, dashed=False)

    curb_segments_out.append({
        "way_id": way_id,
        "street_name": "Mitch Daniels Boulevard (South Protected Cycle Track Outer Curb)",
        "side": "south_cycletrack",
        "z_curb_top_m": Z_CURB_TOP,
        "xy_m": [[round(p[0], 3), round(p[1], 3)] for p in outer_curb],
    })


def build_protected_cycle_track_along_way(
    pts: list[tuple[float, float]],
    hw_south_road: list[float],
    south_is_right: bool,
    buckets: dict[str, MeshBucket],
    bldg_idx: BuildingClearanceIndex,
    road_grid: RoadSpatialGrid,
    curb_segments_out: list[dict[str, Any]],
    way_id: int,
) -> bool:
    normals = compute_miter_normals(pts)
    sgn = -1.0 if south_is_right else 1.0
    buf_w = 0.70
    ct_w = 2.60

    buf_in, buf_out, ct_mid, ct_out, outer_curb = [], [], [], [], []
    for i, (px, py) in enumerate(pts):
        nx, ny, ms = normals[i]
        sx, sy = nx * sgn, ny * sgn
        base_off = hw_south_road[i] * ms
        total_need = base_off + buf_w + ct_w + CURB_WIDTH
        cx_mid = px + sx * (base_off + buf_w + ct_w * 0.5)
        cy_mid = py + sy * (base_off + buf_w + ct_w * 0.5)
        # Building clearance AND zero overlap with any other road/carriageway (Fix #4!)
        if bldg_idx.min_dist(px + sx * total_need, py + sy * total_need, max_pad=2.0) < 0.70:
            return False
        if bldg_idx.min_dist(cx_mid, cy_mid, max_pad=2.0) < 0.70:
            return False
        if road_grid.overlaps_road(cx_mid, cy_mid, margin=ct_w * 0.5 + 0.25, ignore_owner=way_id):
            return False
        buf_in.append((px + sx * base_off, py + sy * base_off))
        buf_out.append((px + sx * (base_off + buf_w), py + sy * (base_off + buf_w)))
        ct_mid.append((cx_mid, cy_mid))
        ct_out.append((px + sx * (base_off + buf_w + ct_w), py + sy * (base_off + buf_w + ct_w)))
        outer_curb.append((px + sx * (base_off + buf_w + ct_w + CURB_WIDTH), py + sy * (base_off + buf_w + ct_w + CURB_WIDTH)))

    emit_cycletrack_strip(
        buf_in, buf_out, ct_out, outer_curb, ct_mid,
        flip_winding=south_is_right, green_ends=True,
        buckets=buckets, bldg_idx=bldg_idx, road_grid=road_grid,
        curb_segments_out=curb_segments_out, way_id=way_id, ct_w=ct_w,
    )
    return True


def build_intersection_hub(
    ix: dict[str, Any],
    ways_by_id: dict[int, dict[str, Any]],
    buckets: dict[str, MeshBucket],
    bldg_idx: BuildingClearanceIndex,
    road_grid: RoadSpatialGrid,
    fillets_out: list[dict[str, Any]],
    curb_segments_out: list[dict[str, Any]],
    props_queue: list[dict[str, Any]],
    prop_grid: PropOccupancyGrid,
    all_ix_anchors: list[tuple[int, float, float]],
    xwalk_centers: list[tuple[float, float]],
) -> dict[tuple[int, float], float]:
    """
    Build one owned intersection hub (r02 exact perimeter + tangent-arc fillets):
      - Hub asphalt perimeter built STRICTLY from leg apron ends + Bezier fillet_in +
        straight T-junction curbs -> ZERO asphalt protruding behind any corner curb!
      - True tangent-arc corner curb fillets (curb_r = 3.5..6.5m) with straight apron
        curbs meeting mid-block ways at exact zero-overlap trim distance!
      - Stop bars strictly on approaching right-hand lane (+n of outward leg; inbound
        one-way legs only; clipped clear of bike lanes & medians).
      - Continuous curbs + south protected cycle track across straight T-junction sides.
      - Every signal pole grounded strictly behind its corner curb on a solid concrete pad.
    """
    ax, ay = float(ix["anchor_xy_m"][0]), float(ix["anchor_xy_m"][1])
    if not (CAMPUS_BBOX[0] <= ax <= CAMPUS_BBOX[1] and CAMPUS_BBOX[2] <= ay <= CAMPUS_BBOX[3]):
        return {}
    if bldg_idx.is_inside(ax, ay):
        return {}

    ctrl = ix["control_type"]
    curb_r = clamp(float(ix.get("curb_radius_m", 5.5)), 3.2, 6.8)
    stop_off = float(ix.get("stop_bar_offset_m", 12.0))
    streets = ix.get("streets", [])
    is_campus_core = (-1450.0 <= ax <= 680.0 and -650.0 <= ay <= 250.0)
    asphalt_bkt = buckets["asphalt_fresh"] if is_campus_core else buckets["asphalt_weathered"]
    is_mitch_daniels = any("mitch daniels" in s.lower() or "west state" in s.lower() for s in streets)

    # Deduplicate overlapping approaches with nearly identical bearings (< 18 deg)
    raw_legs = sorted(ix["approaches"], key=lambda l: float(l["bearing_deg"]))
    legs: list[dict[str, Any]] = []
    for l in raw_legs:
        b = float(l["bearing_deg"]) % 360.0
        wid = l["way_id"]
        # Use unified estimate_way_width for OUR corridor ways; keep road_intersections.json width for secondary corridors!
        if l["corridor"] == CORRIDOR_ID and wid in ways_by_id:
            w_m, n_lanes, oneway = estimate_way_width(ways_by_id[wid])
            # Determine if one-way leg is inbound toward (ax, ay)
            w_pts = ways_by_id[wid]["xy_m"]
            d_end = math.hypot(w_pts[-1][0] - ax, w_pts[-1][1] - ay)
            d_start = math.hypot(w_pts[0][0] - ax, w_pts[0][1] - ay)
            # Check local travel tangent relative to outward bearing
            rad_b = math.radians(b)
            ox_b, oy_b = math.cos(rad_b), math.sin(rad_b)
            is_inbound_oneway = False
            if oneway:
                # Find nearest vertex on way to (ax, ay) and check direction of way
                best_vi = min(range(len(w_pts)), key=lambda k: math.hypot(w_pts[k][0] - ax, w_pts[k][1] - ay))
                if best_vi > 0:
                    # Segment arriving into best_vi goes from best_vi-1 -> best_vi; outward is best_vi -> best_vi-1
                    vx = w_pts[best_vi - 1][0] - w_pts[best_vi][0]
                    vy = w_pts[best_vi - 1][1] - w_pts[best_vi][1]
                    vl = max(math.hypot(vx, vy), 1e-6)
                    if (vx / vl) * ox_b + (vy / vl) * oy_b > 0.5:
                        is_inbound_oneway = True
        else:
            w_m = clamp(float(l["width_m"]), 4.5, 16.5)
            oneway = l.get("oneway") == "yes"
            is_inbound_oneway = oneway  # conservative fallback for secondary 1-way

        merged = False
        for prev in legs:
            diff = abs((b - prev["bearing_deg"] + 180.0) % 360.0 - 180.0)
            if diff < 18.0:
                if w_m > prev["width_m"]:
                    prev["width_m"] = w_m
                if l["corridor"] == CORRIDOR_ID:
                    prev["corridor"] = CORRIDOR_ID
                    prev["way_id"] = wid
                merged = True
                break
        if not merged:
            legs.append({
                "way_id": wid,
                "street_name": l["street_name"],
                "highway": l["highway"],
                "corridor": l["corridor"],
                "width_m": w_m,
                "oneway": oneway,
                "is_inbound_oneway": is_inbound_oneway,
                "bearing_deg": b,
            })

    if len(legs) < 2:
        return {}

    max_w = max(l["width_m"] for l in legs)
    is_major = ctrl in ("traffic_signals", "stop") or ix["is_cross_corridor_seam"] or max_w >= 9.0
    if not is_major and len(legs) <= 2:
        return {}

    # Compute safe apron length & unified half-widths per leg
    trim_map: dict[tuple[int, float], float] = {}
    leg_geom = []
    my_nid = ix["osm_node_id"]
    for l in legs:
        rad = math.radians(l["bearing_deg"])
        tx, ty = math.cos(rad), math.sin(rad)
        nx, ny = -ty, tx
        hw = l["width_m"] * 0.5

        if l["corridor"] != CORRIDOR_ID and ix["is_cross_corridor_seam"]:
            apron_len = min(stop_off + 0.25, 18.5)
        else:
            apron_len = min(stop_off if is_major else (hw + curb_r * 0.65), 16.0)

        # Neighboring intersection distance guard
        for onid, ox, oy in all_ix_anchors:
            if onid == my_nid:
                continue
            dx_o, dy_o = ox - ax, oy - ay
            dist_o = math.hypot(dx_o, dy_o)
            if 0.5 < dist_o < apron_len * 2.3:
                proj = dx_o * tx + dy_o * ty
                perp = abs(-dx_o * ty + dy_o * tx)
                if proj > 0.0 and perp < max(hw + 4.5, 9.0):
                    apron_len = min(apron_len, max(hw + 1.0, proj * 0.46))

        safe_len = apron_len
        for step_d in (apron_len, apron_len * 0.75, apron_len * 0.5):
            if bldg_idx.min_dist(ax + tx * step_d, ay + ty * step_d, max_pad=hw + 1.5) >= 0.65:
                safe_len = step_d
                break
            safe_len = step_d * 0.6
        safe_len = max(hw + 0.8, safe_len)

        hl = max(2.0, bldg_idx.safe_lateral_extent(ax + tx * safe_len, ay + ty * safe_len, nx, ny, hw, margin=0.60))
        hr = max(2.0, bldg_idx.safe_lateral_extent(ax + tx * safe_len, ay + ty * safe_len, -nx, -ny, hw, margin=0.60))

        leg_geom.append({
            "leg": l, "tx": tx, "ty": ty, "nx": nx, "ny": ny,
            "hl": hl, "hr": hr, "apron_len": safe_len,
            "fillet_back_l": 0.0, "fillet_back_r": 0.0,
        })
        # Exact zero-overlap trim distance (removes the 0.30m curb stub artifact!)
        if l["corridor"] == CORRIDOR_ID:
            trim_map[(l["way_id"], round(l["bearing_deg"], 1))] = safe_len

    # 1. Compute exact tangent-arc corner curb fillets & straight T-junction edges FIRST
    #    so the hub asphalt perimeter conforms 100% EXACTLY to inner curb edges (ZERO overhang!)
    n_legs = len(leg_geom)
    corner_arcs: list[dict[str, Any]] = []
    for i in range(n_legs):
        lg = leg_geom[i]
        lg_next = leg_geom[(i + 1) % n_legs]
        l = lg["leg"]
        tx, ty, nx, ny = lg["tx"], lg["ty"], lg["nx"], lg["ny"]
        al, hl = lg["apron_len"], lg["hl"]
        ntx, nty, nnx, nny = lg_next["tx"], lg_next["ty"], lg_next["nx"], lg_next["ny"]
        nal, nhr = lg_next["apron_len"], lg_next["hr"]

        pl = (ax + tx * al + nx * hl, ay + ty * al + ny * hl)
        p_next_r = (ax + ntx * nal - nnx * nhr, ay + nty * nal - nny * nhr)
        ang_diff = (lg_next["leg"]["bearing_deg"] - l["bearing_deg"]) % 360.0

        if 40.0 <= ang_diff <= 145.0:
            # Solve exact line-line intersection p_corner of the two inner curb lines:
            # L1: (ax + nx*hl, ay + ny*hl) + s*(tx, ty)
            # L2: (ax - nnx*nhr, ay - nny*nhr) + u*(ntx, nty)
            p10 = (ax + nx * hl, ay + ny * hl)
            p20 = (ax - nnx * nhr, ay - nny * nhr)
            det = tx * (-nty) - ty * (-ntx)  # ntx*ty - nty*tx
            rx, ry = p20[0] - p10[0], p20[1] - p10[1]
            if abs(det) > 0.15:
                s_c = (rx * (-nty) - ry * (-ntx)) / det
                u_c = (tx * ry - ty * rx) / det
                s_c = clamp(s_c, 0.5, al - 1.0)
                u_c = clamp(u_c, 0.5, nal - 1.0)
                p_corner = (p10[0] + tx * s_c, p10[1] + ty * s_c)
            else:
                s_c = min(hl, al * 0.4)
                u_c = min(nhr, nal * 0.4)
                p_corner = (0.5 * (pl[0] + p_next_r[0]), 0.5 * (pl[1] + p_next_r[1]))

            # Local circular fillet tangent distance (3.2..6.5m, never consuming whole apron!)
            turn_rad = math.radians(180.0 - ang_diff)
            t_fillet = curb_r * math.tan(clamp(turn_rad * 0.5, 0.25, 1.25))
            t_fillet = clamp(t_fillet, 1.8, min(al - s_c - 0.4, nal - u_c - 0.4, 6.8))
            t_fillet = max(0.8, t_fillet)

            s_arc = min(al - 0.15, s_c + t_fillet)
            u_arc = min(nal - 0.15, u_c + t_fillet)
            lg["fillet_back_l"] = max(lg["fillet_back_l"], s_arc)
            lg_next["fillet_back_r"] = max(lg_next["fillet_back_r"], u_arc)

            p_arc_start = (p10[0] + tx * s_arc, p10[1] + ty * s_arc)
            p_arc_end = (p20[0] + ntx * u_arc, p20[1] + nty * u_arc)

            # Build full inner curb path: pl -> p_arc_start -> Bezier(7pts) -> p_arc_end -> p_next_r
            arc_in = []
            arc_out = []
            for k in range(7):
                t = k / 6.0
                mt = 1.0 - t
                fx = mt * mt * p_arc_start[0] + 2 * mt * t * p_corner[0] + t * t * p_arc_end[0]
                fy = mt * mt * p_arc_start[1] + 2 * mt * t * p_corner[1] + t * t * p_arc_end[1]
                ftx = 2 * mt * (p_corner[0] - p_arc_start[0]) + 2 * t * (p_arc_end[0] - p_corner[0])
                fty = 2 * mt * (p_corner[1] - p_arc_start[1]) + 2 * t * (p_arc_end[1] - p_corner[1])
                fl = max(math.hypot(ftx, fty), 1e-6)
                ox, oy = fty / fl, -ftx / fl
                if ox * (fx - ax) + oy * (fy - ay) < 0.0:
                    ox, oy = -ox, -oy
                arc_in.append((fx, fy))
                arc_out.append((fx + ox * CURB_WIDTH, fy + oy * CURB_WIDTH))

            # Straight apron curb segments leading seamlessly into the arc!
            pre_in = [pl, p_arc_start] if math.hypot(pl[0] - p_arc_start[0], pl[1] - p_arc_start[1]) > 0.20 else []
            pre_out = [(pl[0] + nx * CURB_WIDTH, pl[1] + ny * CURB_WIDTH), arc_out[0]] if pre_in else []
            post_in = [p_arc_end, p_next_r] if math.hypot(p_arc_end[0] - p_next_r[0], p_arc_end[1] - p_next_r[1]) > 0.20 else []
            post_out = [arc_out[-1], (p_next_r[0] - nnx * CURB_WIDTH, p_next_r[1] - nny * CURB_WIDTH)] if post_in else []

            corner_arcs.append({
                "kind": "fillet",
                "pre_in": pre_in, "pre_out": pre_out,
                "arc_in": arc_in, "arc_out": arc_out,
                "post_in": post_in, "post_out": post_out,
                "lg": lg, "lg_next": lg_next,
            })
        elif 145.0 < ang_diff <= 215.0:
            # Straight through-side of T-junction! Continuous curb & optional south cycle track (Fix #3!)
            dx_s, dy_s = p_next_r[0] - pl[0], p_next_r[1] - pl[1]
            dl_s = max(math.hypot(dx_s, dy_s), 1e-6)
            # Outward normal points away from intersection center (ax, ay)
            ox, oy = dy_s / dl_s, -dx_s / dl_s
            mx, my = 0.5 * (pl[0] + p_next_r[0]), 0.5 * (pl[1] + p_next_r[1])
            if ox * (mx - ax) + oy * (my - ay) < 0.0:
                ox, oy = -ox, -oy
            str_in = [pl, (mx, my), p_next_r]
            str_out = [(p[0] + ox * CURB_WIDTH, p[1] + oy * CURB_WIDTH) for p in str_in]
            corner_arcs.append({
                "kind": "straight_through",
                "arc_in": str_in, "arc_out": str_out,
                "out_normal": (ox, oy),
                "lg": lg, "lg_next": lg_next,
            })
        else:
            corner_arcs.append({"kind": "none", "arc_in": [], "arc_out": [], "lg": lg, "lg_next": lg_next})

    # 2. Build EXACT Hub Asphalt Perimeter strictly inside the curbs (ZERO overhang behind fillets!)
    center_v = (ax, ay, Z_HUB_CROWN)
    perim_pts: list[tuple[float, float, float]] = []
    for i, lg in enumerate(leg_geom):
        tx, ty, nx, ny = lg["tx"], lg["ty"], lg["nx"], lg["ny"]
        al, hl, hr = lg["apron_len"], lg["hl"], lg["hr"]
        pr = (ax + tx * al - nx * hr, ay + ty * al - ny * hr, Z_HUB_GUTTER)
        pc = (ax + tx * al, ay + ty * al, Z_HUB_CROWN)
        pl = (ax + tx * al + nx * hl, ay + ty * al + ny * hl, Z_HUB_GUTTER)
        perim_pts.extend([pr, pc, pl])
        ca = corner_arcs[i]
        if ca["kind"] == "fillet":
            for p in ca["arc_in"]:
                perim_pts.append((p[0], p[1], Z_HUB_GUTTER))
        elif ca["kind"] == "straight_through":
            for p in ca["arc_in"][1:-1]:
                perim_pts.append((p[0], p[1], Z_HUB_GUTTER))

    n_p = len(perim_pts)
    for i in range(n_p):
        p0 = perim_pts[i]
        p1 = perim_pts[(i + 1) % n_p]
        if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) > 0.03:
            asphalt_bkt.add_tri_safe(center_v, p0, p1, bldg_idx)

    # 3. Emit Crosswalks, Correctly-Oriented Stop Bars, Curbs, Solid 3D ADA Ramps & Signals
    for i, lg in enumerate(leg_geom):
        l = lg["leg"]
        tx, ty, nx, ny = lg["tx"], lg["ty"], lg["nx"], lg["ny"]
        al, hl, hr = lg["apron_len"], lg["hl"], lg["hr"]
        ca = corner_arcs[i]

        # Crosswalk + approaching-lane stop bar positioned cleanly at throat of intersection!
        want_xwalk = (ctrl == "traffic_signals") or (ctrl == "stop" and l["highway"] != "service") or (
            is_major and ix.get("nearby_osm_crossings", 0) > 0 and l["highway"] != "service"
        )
        fillet_clear = max(lg["fillet_back_l"], lg["fillet_back_r"], hl + 1.2)
        xw_dist = min(al - 3.3, max(hl + 1.8, fillet_clear - 0.6))
        sb_dist = min(al - 0.55, xw_dist + 2.15)
        has_xwalk = False
        if want_xwalk and al >= 6.5 and xw_dist >= hl + 0.9 and sb_dist > xw_dist + 1.4:
            xw_cx, xw_cy = ax + tx * xw_dist, ay + ty * xw_dist
            # Spacing guard: never double-carpet closely spaced micro-nodes
            too_close = any(math.hypot(xw_cx - ox, xw_cy - oy) < (9.0 if ctrl == "traffic_signals" else 16.0) for ox, oy in xwalk_centers)
            if not too_close:
                has_xwalk = True
                xwalk_centers.append((xw_cx, xw_cy))
                bar_w = 0.50
                bar_len = 2.45
                bar_pitch = 1.15
                span_l = hl - 0.45
                span_r = hr - 0.45
                s_cur = -span_r + bar_w * 0.5
                while s_cur <= span_l - bar_w * 0.5:
                    u_n = s_cur / max(hl, hr, 1.0)
                    z_bar = crown_z(u_n, Z_HUB_GUTTER, Z_HUB_CROWN) + Z_PAINT_OFFSET + 0.001
                    buckets["paint_crosswalk"].add_oriented_strip(
                        xw_cx + nx * s_cur, xw_cy + ny * s_cur, z_bar,
                        tx, ty, length=bar_len, width=bar_w, bldg_idx=bldg_idx,
                    )
                    s_cur += bar_pitch

                # FIX #1: Stop bar strictly on APPROACHING RIGHT-HAND LANE (+n side of outward leg)!
                # Clip clear of green bike lanes where present!
                has_bl = (l["street_name"] in BIKE_LANE_NAMES) and (min(hl, hr) >= 4.6) and (ax <= 900.0)
                bike_inset = 1.48 if has_bl else 0.0
                if not l["oneway"]:
                    # Two-way: approaching traffic drives on +n side [center_gap .. hl - bike_inset - 0.35]
                    sb_lo = 0.25
                    sb_hi = hl - bike_inset - 0.35
                elif l["is_inbound_oneway"]:
                    # Inbound one-way: full width clipped clear of bike lane
                    sb_lo = -(hr - bike_inset - 0.35)
                    sb_hi = hl - 0.35
                else:
                    # Outbound one-way: NO stop bar!
                    sb_lo, sb_hi = 0.0, 0.0

                sb_span = sb_hi - sb_lo
                if sb_span > 1.6:
                    sb_mid = 0.5 * (sb_lo + sb_hi)
                    u_sb = sb_mid / max(hl, hr, 1.0)
                    z_sb = crown_z(u_sb, Z_HUB_GUTTER, Z_HUB_CROWN) + Z_PAINT_OFFSET + 0.001
                    buckets["paint_white"].add_oriented_strip(
                        ax + tx * sb_dist + nx * sb_mid,
                        ay + ty * sb_dist + ny * sb_mid,
                        z_sb, nx, ny, length=sb_span, width=0.45, bldg_idx=bldg_idx,
                    )

                # Green cycle-track conflict crossing zone on south leg of Mitch Daniels Blvd intersections
                if is_mitch_daniels and -1440.0 <= ax <= 290.0 and ty < -0.55 and (xw_dist + 2.6) <= al:
                    z_grn = Z_HUB_GUTTER + Z_PAINT_OFFSET + 0.0015
                    buckets["paint_green"].add_oriented_strip(
                        ax + tx * (xw_dist + 2.6), ay + ty * (xw_dist + 2.6),
                        z_grn, nx, ny, length=hl + hr - 0.5, width=2.4, bldg_idx=bldg_idx,
                    )

        # Emit Corner Curb Fillet + Straight Apron Curbs + Solid 3D ADA Ramp + Grounded Signal Pole
        if ca["kind"] == "fillet":
            if ca["pre_in"]:
                buckets["curb"].add_curb_ribbon(ca["pre_in"], ca["pre_out"], -0.025, Z_CURB_TOP, bldg_idx)
            if ca["post_in"]:
                buckets["curb"].add_curb_ribbon(ca["post_in"], ca["post_out"], -0.025, Z_CURB_TOP, bldg_idx)

            arc_in, arc_out = ca["arc_in"], ca["arc_out"]
            if has_xwalk:
                buckets["curb"].add_curb_ribbon(arc_in[:3], arc_out[:3], -0.025, Z_CURB_TOP, bldg_idx)
                buckets["curb"].add_curb_ribbon(arc_in[4:], arc_out[4:], -0.025, Z_CURB_TOP, bldg_idx)
                rx0, ry0 = arc_in[2]
                rx1, ry1 = arc_in[4]
                ox, oy = arc_out[3][0] - arc_in[3][0], arc_out[3][1] - arc_in[3][1]
                ol = max(math.hypot(ox, oy), 1e-6)
                ox /= ol
                oy /= ol
                ramp_d = 1.45
                b0, b1 = (rx0, ry0, -0.025), (rx1, ry1, -0.025)
                b2, b3 = (rx1 + ox * ramp_d, ry1 + oy * ramp_d, -0.025), (rx0 + ox * ramp_d, ry0 + oy * ramp_d, -0.025)
                t0, t1 = (rx0, ry0, 0.015), (rx1, ry1, 0.015)
                t2, t3 = (rx1 + ox * ramp_d, ry1 + oy * ramp_d, Z_CURB_TOP), (rx0 + ox * ramp_d, ry0 + oy * ramp_d, Z_CURB_TOP)
                buckets["ada_ramp"].add_quad_safe(t0, t1, t2, t3, bldg_idx)
                buckets["ada_ramp"].add_quad_safe(b1, b2, t2, t1, bldg_idx)
                buckets["ada_ramp"].add_quad_safe(b2, b3, t3, t2, bldg_idx)
                buckets["ada_ramp"].add_quad_safe(b3, b0, t0, t3, bldg_idx)
                buckets["ada_ramp"].add_quad_safe(b0, b1, t1, t0, bldg_idx)
            else:
                buckets["curb"].add_curb_ribbon(arc_in, arc_out, -0.025, Z_CURB_TOP, bldg_idx)

            full_out = ([] if not ca["pre_out"] else [ca["pre_out"][0]]) + arc_out + ([] if not ca["post_out"] else [ca["post_out"][-1]])
            fillets_out.append({
                "intersection_id": ix["id"],
                "streets": streets,
                "z_curb_top_m": Z_CURB_TOP,
                "has_ada_ramp": bool(has_xwalk),
                "xy_m": [[round(p[0], 3), round(p[1], 3)] for p in full_out],
            })

            # Place intersection props STRICTLY behind corner curb & OFF all road asphalt (Fix #5 SE corner!)
            mid_in = arc_in[3]
            ox, oy = arc_out[3][0] - mid_in[0], arc_out[3][1] - mid_in[1]
            ol = max(math.hypot(ox, oy), 1e-6)
            ox /= ol
            oy /= ol
            px_pole = mid_in[0] + ox * 1.25
            py_pole = mid_in[1] + oy * 1.25

            if (
                bldg_idx.min_dist(px_pole, py_pole, max_pad=3.0) >= 0.90
                and not road_grid.overlaps_road(px_pole, py_pole, margin=0.35)
            ):
                if ctrl == "traffic_signals" and i < 4 and prop_grid.can_place(px_pole, py_pole, 6.0, "signal"):
                    theta_out = math.atan2(ty, tx)
                    props_queue.append({
                        "collection": "Prop_TrafficSignal_MastArm",
                        "name": f"Prop_Signal_{my_nid}_{i}",
                        "loc": (px_pole, py_pole, Z_CURB_TOP),
                        "rot_z": theta_out - math.pi * 0.5,
                    })
                    prop_grid.add(px_pole, py_pole, "signal")
                elif ctrl == "stop" and i < 2 and prop_grid.can_place(px_pole, py_pole, 4.5, "sign"):
                    theta_in = math.atan2(-ty, -tx)
                    props_queue.append({
                        "collection": "Prop_StopSign_Post",
                        "name": f"Prop_StopSign_{my_nid}_{i}",
                        "loc": (px_pole, py_pole, Z_CURB_TOP),
                        "rot_z": theta_in - math.pi * 0.5,
                    })
                    prop_grid.add(px_pole, py_pole, "sign")
                elif is_major and i == 0 and prop_grid.can_place(px_pole, py_pole, 5.0, "sign"):
                    props_queue.append({
                        "collection": "Prop_StreetSign_Post",
                        "name": f"Prop_StreetSign_{my_nid}",
                        "loc": (px_pole, py_pole, Z_CURB_TOP),
                        "rot_z": math.radians(l["bearing_deg"]),
                    })
                    prop_grid.add(px_pole, py_pole, "sign")

            # Curb-gutter storm grate seated cleanly along OUR corridor's paved apron curb
            if is_major and l["corridor"] == CORRIDOR_ID and ca["pre_in"]:
                pl_pt = ca["pre_in"][0]
                gx = pl_pt[0] - tx * 0.65 - nx * 0.14
                gy = pl_pt[1] - ty * 0.65 - ny * 0.14
                if bldg_idx.min_dist(gx, gy, max_pad=2.0) >= 0.90 and prop_grid.can_place(gx, gy, 5.5, "grate"):
                    rot_g = math.atan2(ny, nx) - math.pi * 0.5
                    props_queue.append({
                        "collection": "Prop_StormGrate_Curb",
                        "name": f"Prop_StormGrate_{my_nid}_{i}",
                        "loc": (gx, gy, Z_GUTTER),
                        "rot_z": rot_g,
                    })
                    prop_grid.add(gx, gy, "grate")

        elif ca["kind"] == "straight_through":
            # FIX #3: Emit continuous curb on straight through-side of T-junctions!
            str_in, str_out = ca["arc_in"], ca["arc_out"]
            ox, oy = ca["out_normal"]
            # Check if this straight through-side is the SOUTH side of Mitch Daniels Blvd -> carry cycle track seamlessly!
            carried_ct = False
            if is_mitch_daniels and -1450.0 <= ax <= 285.0 and oy < -0.65:
                buf_w, ct_w = 0.70, 2.60
                ct_mid = [(p[0] + ox * (buf_w + ct_w * 0.5), p[1] + oy * (buf_w + ct_w * 0.5)) for p in str_in]
                ct_ok = all(
                    bldg_idx.min_dist(p[0] + ox * (buf_w + ct_w + CURB_WIDTH), p[1] + oy * (buf_w + ct_w + CURB_WIDTH), max_pad=2.0) >= 0.70
                    and not road_grid.overlaps_road(cm[0], cm[1], margin=ct_w * 0.5 + 0.15)
                    for p, cm in zip(str_in, ct_mid)
                )
                if ct_ok:
                    buf_out = [(p[0] + ox * buf_w, p[1] + oy * buf_w) for p in str_in]
                    ct_out = [(p[0] + ox * (buf_w + ct_w), p[1] + oy * (buf_w + ct_w)) for p in str_in]
                    outer_c = [(p[0] + ox * (buf_w + ct_w + CURB_WIDTH), p[1] + oy * (buf_w + ct_w + CURB_WIDTH)) for p in str_in]
                    # Determine winding of str_in -> buf_out
                    vx, vy = str_in[-1][0] - str_in[0][0], str_in[-1][1] - str_in[0][1]
                    cross = vx * oy - vy * ox
                    emit_cycletrack_strip(
                        str_in, buf_out, ct_out, outer_c, ct_mid,
                        flip_winding=(cross < 0.0), green_ends=False,
                        buckets=buckets, bldg_idx=bldg_idx, road_grid=road_grid,
                        curb_segments_out=curb_segments_out, way_id=l["way_id"], ct_w=ct_w,
                    )
                    carried_ct = True

            if not carried_ct:
                buckets["curb"].add_curb_ribbon(str_in, str_out, -0.025, Z_CURB_TOP, bldg_idx)
                fillets_out.append({
                    "intersection_id": ix["id"],
                    "streets": streets,
                    "z_curb_top_m": Z_CURB_TOP,
                    "has_ada_ramp": False,
                    "xy_m": [[round(p[0], 3), round(p[1], 3)] for p in str_out],
                })

    return trim_map


# =============================================================================
# 4. MAIN BUILD PIPELINE
# =============================================================================

def link_materials() -> dict[str, Any]:
    wanted = [
        "Mat_Asphalt_Road_Fresh",
        "Mat_Asphalt_Road_Weathered",
        "Mat_Asphalt_CycleTrack_Smooth",
        "Mat_Concrete_Bridge_Deck",
        "Mat_Concrete_Curb_Weathered",
        "Mat_Concrete_Sidewalk_Sawcut_5ft",
        "Mat_Brick_Purdue_Herringbone",
        "Mat_Turf_Midwest_Lush",
        "Mat_Mulch_Hardwood_Dark",
        "Mat_Paint_White_Thermoplastic",
        "Mat_Paint_Yellow_DoubleLine",
        "Mat_Paint_BikeLane_Green",
        "Mat_Paint_Crosswalk_White",
    ]
    with bpy.data.libraries.load(str(MAT_LIB_ABS), link=True, relative=False) as (src, dst):
        missing = [m for m in wanted if m not in src.materials]
        if missing:
            raise RuntimeError(f"Missing materials in library: {missing}")
        dst.materials = wanted
    return {m.name: m for m in dst.materials}


def link_props() -> dict[str, Any]:
    wanted = [
        "Prop_TrafficSignal_MastArm",
        "Prop_Lamp_StreetLED_Single",
        "Prop_Lamp_StreetLED_Double",
        "Prop_Lamp_PurdueAcorn_Single",
        "Prop_Pedestrian_CrossingBeacon",
        "Prop_CityBus_Shelter",
        "Prop_StopSign_Post",
        "Prop_StreetSign_Post",
        "Prop_StormGrate_Curb",
        "Prop_FireHydrant_WL",
    ]
    with bpy.data.libraries.load(str(PROP_LIB_ABS), link=True, relative=False) as (src, dst):
        missing = [c for c in wanted if c not in src.collections]
        if missing:
            raise RuntimeError(f"Missing prop collections in library: {missing}")
        dst.collections = wanted
    return {c.name: c for c in dst.collections}


def main() -> None:
    log("Starting build_roads_mitch_daniels_state.py (r02)")
    ri_data = json.loads(RI_PATH.read_text(encoding="utf-8"))
    osm_data = json.loads(OSM_PATH.read_text(encoding="utf-8"))
    bldg_idx = BuildingClearanceIndex(MASK_PATH)
    log(f"Loaded {len(bldg_idx.bldgs)} campus building clearance masks.")

    corr_info = ri_data["corridors"][CORRIDOR_ID]
    ways_by_id = {w["id"]: w for w in osm_data["features"]["roads"]}
    my_ways = [ways_by_id[wid] for wid in corr_info["way_ids"] if wid in ways_by_id]
    owned_ixs = [ix for ix in ri_data["intersections"] if ix["primary_owner_corridor"] == CORRIDOR_ID]
    log(f"Scope: {len(my_ways)} OSM ways, {len(owned_ixs)} owned intersections.")

    # Pre-populate RoadSpatialGrid with ALL corridor ways (prevents cycletrack & prop collisions!)
    road_grid = RoadSpatialGrid(cell_size=25.0)
    for w in my_ways:
        w_m, _, _ = estimate_way_width(w)
        hw = w_m * 0.5
        pts = w["xy_m"]
        for a, b in zip(pts, pts[1:]):
            if math.hypot(b[0] - a[0], b[1] - a[1]) > 0.2:
                road_grid.add_segment(float(a[0]), float(a[1]), float(b[0]), float(b[1]), hw, owner_id=w["id"])

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    mats = link_materials()
    prop_cols = link_props()
    main_col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(main_col)

    buckets = {
        "asphalt_fresh": MeshBucket("Road_Asphalt_Fresh", "Mat_Asphalt_Road_Fresh"),
        "asphalt_weathered": MeshBucket("Road_Asphalt_Weathered", "Mat_Asphalt_Road_Weathered"),
        "cycletrack": MeshBucket("Road_CycleTrack_Smooth", "Mat_Asphalt_CycleTrack_Smooth"),
        "bridge_deck": MeshBucket("Road_Bridge_Deck", "Mat_Concrete_Bridge_Deck"),
        "curb": MeshBucket("Road_Curbs_6in_Concrete", "Mat_Concrete_Curb_Weathered"),
        "ada_ramp": MeshBucket("Road_ADA_Curb_Ramps", "Mat_Concrete_Sidewalk_Sawcut_5ft"),
        "median_brick": MeshBucket("Road_Medians_Brick_Nose", "Mat_Brick_Purdue_Herringbone"),
        "median_turf": MeshBucket("Road_Medians_Turf", "Mat_Turf_Midwest_Lush"),
        "median_mulch": MeshBucket("Road_Medians_Mulch", "Mat_Mulch_Hardwood_Dark"),
        "paint_white": MeshBucket("Road_Paint_White_Thermoplastic", "Mat_Paint_White_Thermoplastic"),
        "paint_yellow": MeshBucket("Road_Paint_Yellow_DoubleLine", "Mat_Paint_Yellow_DoubleLine"),
        "paint_crosswalk": MeshBucket("Road_Paint_Crosswalks_White", "Mat_Paint_Crosswalk_White"),
        "paint_green": MeshBucket("Road_Paint_BikeLane_Green", "Mat_Paint_BikeLane_Green"),
    }

    curb_segments_out: list[dict[str, Any]] = []
    fillets_out: list[dict[str, Any]] = []
    island_rings_out: list[dict[str, Any]] = []
    props_queue: list[dict[str, Any]] = []
    prop_grid = PropOccupancyGrid(cell_size=10.0)
    xwalk_centers: list[tuple[float, float]] = []

    # -------------------------------------------------------------------------
    # A. Build all 323 owned intersections
    # -------------------------------------------------------------------------
    all_ix_anchors = [(ix["osm_node_id"], float(ix["anchor_xy_m"][0]), float(ix["anchor_xy_m"][1])) for ix in owned_ixs]
    way_trims: dict[int, list[tuple[float, float, float]]] = defaultdict(list)
    ix_built = 0
    for ix in owned_ixs:
        tmap = build_intersection_hub(
            ix, ways_by_id, buckets, bldg_idx, road_grid,
            fillets_out, curb_segments_out, props_queue, prop_grid,
            all_ix_anchors, xwalk_centers,
        )
        if tmap:
            ix_built += 1
            ax, ay = ix["anchor_xy_m"]
            for (wid, _b), td in tmap.items():
                way_trims[wid].append((ax, ay, td))
    log(f"Built {ix_built} exact-perimeter intersection hubs, {len(fillets_out)} corner curb fillets.")

    # -------------------------------------------------------------------------
    # B. Build all 224 corridor ways (split cleanly at interior T-junctions)
    # -------------------------------------------------------------------------
    ways_built = 0
    medians_built = 0
    cycletrack_segs = 0

    for w in my_ways:
        wid = w["id"]
        tags = w["tags"]
        sname = tags.get("name") or f"unnamed_{tags.get('highway', 'road')}"
        is_bridge = tags.get("bridge") in ("yes", "viaduct", "cantilever")
        raw_pts = [(float(p[0]), float(p[1])) for p in w["xy_m"]]
        clipped_runs = clip_polyline_to_bbox(raw_pts, CAMPUS_BBOX)
        if not clipped_runs:
            continue

        width_m, n_lanes, oneway = estimate_way_width(w)
        hw_nom = width_m * 0.5
        trims = way_trims.get(wid, [])

        split_runs = []
        for r_clip in clipped_runs:
            split_runs.extend(split_polyline_at_points(r_clip, trims, tol=1.8))

        for run in split_runs:
            t_start, t_end = 0.0, 0.0
            for ix_x, ix_y, td in trims:
                if math.hypot(run[0][0] - ix_x, run[0][1] - ix_y) < 3.5:
                    t_start = max(t_start, td)
                if math.hypot(run[-1][0] - ix_x, run[-1][1] - ix_y) < 3.5:
                    t_end = max(t_end, td)
            run_len = polyline_length(run)
            if run_len <= t_start + t_end + 0.6:
                continue
            trimmed = trim_polyline_ends(run, t_start, t_end)
            if len(trimmed) < 2:
                continue

            pts = resample_polyline(trimmed, max_seg=12.0)
            seg_len = polyline_length(pts)
            if seg_len < 0.8:
                continue

            mid_x = sum(p[0] for p in pts) / len(pts)
            if is_bridge:
                asph_bkt = buckets["bridge_deck"]
            elif sname in CHAUNCEY_FRESH_NAMES and mid_x <= 720.0:
                asph_bkt = buckets["asphalt_fresh"]
            else:
                asph_bkt = buckets["asphalt_weathered"]

            normals = compute_miter_normals(pts)
            hw_lefts = []
            hw_rights = []
            for i, (px, py) in enumerate(pts):
                nx, ny, _ = normals[i]
                hl = bldg_idx.safe_lateral_extent(px, py, nx, ny, hw_nom, margin=0.60)
                hr = bldg_idx.safe_lateral_extent(px, py, -nx, -ny, hw_nom, margin=0.60)
                hw_lefts.append(max(2.0, hl))
                hw_rights.append(max(2.0, hr))

            left_edge, right_edge = build_crowned_ribbon(
                asph_bkt, pts, hw_lefts, hw_rights, Z_GUTTER, Z_CROWN, bldg_idx
            )
            ways_built += 1

            # FIX #4: Attach south protected cycle track ONLY to undivided 2-way OR southernmost EB (dx > 0) one-way!
            dx_w = pts[-1][0] - pts[0][0]
            dy_w = pts[-1][1] - pts[0][1]
            has_south_ct = False
            eligible_ct = (not oneway) or (dx_w > 0.0)
            if sname in MITCH_DANIELS_NAMES and eligible_ct and not is_bridge and -1450.0 <= mid_x <= 285.0 and seg_len >= 8.0:
                if abs(dx_w) > abs(dy_w) * 0.5:
                    south_is_right = dx_w >= 0.0
                    hw_south = hw_rights if south_is_right else hw_lefts
                    has_south_ct = build_protected_cycle_track_along_way(
                        pts, hw_south, south_is_right, buckets, bldg_idx, road_grid, curb_segments_out, wid
                    )
                    if has_south_ct:
                        cycletrack_segs += 1

            outer_l = []
            outer_r = []
            for i in range(len(pts)):
                nx, ny, ms = normals[i]
                outer_l.append((left_edge[i][0] + nx * CURB_WIDTH * ms, left_edge[i][1] + ny * CURB_WIDTH * ms))
                outer_r.append((right_edge[i][0] - nx * CURB_WIDTH * ms, right_edge[i][1] - ny * CURB_WIDTH * ms))

            skip_right_curb = has_south_ct and (dx_w >= 0.0)
            skip_left_curb = has_south_ct and (dx_w < 0.0)

            if not skip_left_curb:
                buckets["curb"].add_curb_ribbon(left_edge, outer_l, -0.025, Z_CURB_TOP, bldg_idx)
                curb_segments_out.append({
                    "way_id": wid, "street_name": sname, "side": "left",
                    "z_curb_top_m": Z_CURB_TOP,
                    "xy_m": [[round(p[0], 3), round(p[1], 3)] for p in outer_l],
                })
            if not skip_right_curb:
                buckets["curb"].add_curb_ribbon(outer_r, right_edge, -0.025, Z_CURB_TOP, bldg_idx)
                curb_segments_out.append({
                    "way_id": wid, "street_name": sname, "side": "right",
                    "z_curb_top_m": Z_CURB_TOP,
                    "xy_m": [[round(p[0], 3), round(p[1], 3)] for p in outer_r],
                })

            has_median = False
            median_lamps: list[tuple[float, float, float, float]] = []
            min_hw = min(min(hw_lefts), min(hw_rights))
            if sname in MITCH_DANIELS_NAMES and not oneway and not is_bridge and min_hw >= 4.8 and seg_len >= 26.0 and -1450.0 <= mid_x <= 285.0:
                median_lamps = build_raised_boulevard_median(
                    pts, median_w=2.0, buckets=buckets, bldg_idx=bldg_idx,
                    island_rings_out=island_rings_out, street_name=sname, way_id=wid,
                )
                if median_lamps or len(island_rings_out) > medians_built:
                    has_median = True
                    medians_built = len(island_rings_out)

            # Pavement markings (+0.008m above local crowned asphalt)
            hw_eff = min(min_hw, hw_nom)
            if sname in MAJOR_ARTERIAL_NAMES or hw_eff >= 4.2:
                edge_off = max(1.6, hw_eff - 0.35)
                build_paint_ribbon(buckets["paint_white"], pts, edge_off, 0.13, hw_eff, Z_GUTTER, Z_CROWN, bldg_idx)
                build_paint_ribbon(buckets["paint_white"], pts, -edge_off, 0.13, hw_eff, Z_GUTTER, Z_CROWN, bldg_idx)

            if not oneway:
                if has_median:
                    build_paint_ribbon(buckets["paint_yellow"], pts, 1.18, 0.12, hw_eff, Z_GUTTER, Z_CROWN, bldg_idx)
                    build_paint_ribbon(buckets["paint_yellow"], pts, -1.18, 0.12, hw_eff, Z_GUTTER, Z_CROWN, bldg_idx)
                elif hw_eff >= 3.2:
                    build_paint_ribbon(buckets["paint_yellow"], pts, 0.12, 0.11, hw_eff, Z_GUTTER, Z_CROWN, bldg_idx)
                    build_paint_ribbon(buckets["paint_yellow"], pts, -0.12, 0.11, hw_eff, Z_GUTTER, Z_CROWN, bldg_idx)
                    if n_lanes >= 4 and hw_eff >= 6.4:
                        build_paint_ribbon(buckets["paint_white"], pts, 3.35, 0.12, hw_eff, Z_GUTTER, Z_CROWN, bldg_idx, dashed=True)
                        build_paint_ribbon(buckets["paint_white"], pts, -3.35, 0.12, hw_eff, Z_GUTTER, Z_CROWN, bldg_idx, dashed=True)
            else:
                if n_lanes >= 2 and hw_eff >= 3.4:
                    if n_lanes == 2:
                        build_paint_ribbon(buckets["paint_white"], pts, 0.0, 0.12, hw_eff, Z_GUTTER, Z_CROWN, bldg_idx, dashed=True)
                    elif n_lanes >= 3 and hw_eff >= 4.8:
                        build_paint_ribbon(buckets["paint_white"], pts, 1.65, 0.12, hw_eff, Z_GUTTER, Z_CROWN, bldg_idx, dashed=True)
                        build_paint_ribbon(buckets["paint_white"], pts, -1.65, 0.12, hw_eff, Z_GUTTER, Z_CROWN, bldg_idx, dashed=True)

            if sname in BIKE_LANE_NAMES and not is_bridge and hw_eff >= 4.6 and mid_x <= 900.0:
                bl_off = hw_eff - 1.05
                build_paint_ribbon(buckets["paint_green"], pts, -bl_off, 1.35, hw_eff, Z_GUTTER, Z_CROWN, bldg_idx)
                build_paint_ribbon(buckets["paint_white"], pts, -(bl_off - 0.72), 0.11, hw_eff, Z_GUTTER, Z_CROWN, bldg_idx)
                if not oneway:
                    build_paint_ribbon(buckets["paint_green"], pts, bl_off, 1.35, hw_eff, Z_GUTTER, Z_CROWN, bldg_idx)
                    build_paint_ribbon(buckets["paint_white"], pts, (bl_off - 0.72), 0.11, hw_eff, Z_GUTTER, Z_CROWN, bldg_idx)

            if sname in MAJOR_ARTERIAL_NAMES and seg_len >= 22.0 and hw_eff >= 4.4:
                for d_arr, rev in ((6.0, True), (seg_len - 6.0, False)):
                    s = sample_polyline_at(pts, d_arr)
                    if not s:
                        continue
                    ax_p, ay_p, tx_p, ty_p = s
                    if rev and not oneway:
                        tx_p, ty_p = -tx_p, -ty_p
                    nx_p, ny_p = -ty_p, tx_p
                    lane_off = -hw_eff * 0.48
                    z_arr = crown_z(lane_off / max(hw_eff, 1.0), Z_GUTTER, Z_CROWN) + Z_PAINT_OFFSET + 0.001
                    add_turn_arrow(
                        buckets["paint_white"],
                        ax_p + nx_p * lane_off, ay_p + ny_p * lane_off,
                        tx_p, ty_p, z_arr, "straight", bldg_idx,
                    )

            # Median twin-arm LEDs
            for lx, ly, ltx, lty in median_lamps:
                if bldg_idx.min_dist(lx, ly, max_pad=2.5) >= 1.2 and prop_grid.can_place(lx, ly, 16.0, "lamp"):
                    props_queue.append({
                        "collection": "Prop_Lamp_StreetLED_Double",
                        "name": f"Prop_MedianLED_{wid}_{len(props_queue)}",
                        "loc": (lx, ly, Z_CURB_TOP),
                        "rot_z": math.atan2(lty, ltx) + math.pi * 0.5,
                    })
                    prop_grid.add(lx, ly, "lamp")

            # FIX #4: True north_sign curb lighting & hydrants strictly outside all asphalt & cycle tracks!
            if sname in MAJOR_ARTERIAL_NAMES and not is_bridge and seg_len >= 18.0:
                spacing = 34.0 if mid_x <= 700.0 else 48.0
                d_cur = 12.0
                step_idx = 0
                while d_cur <= seg_len - 10.0:
                    s = sample_polyline_at(pts, d_cur)
                    if s:
                        px, py, tx, ty = s
                        nx, ny = -ty, tx
                        theta = math.atan2(ty, tx)
                        # True geometric North side: left normal (-ty, tx) points North (+Y) iff tx >= 0!
                        north_sign = 1.0 if tx >= 0.0 else -1.0
                        side_s = north_sign if has_south_ct else (north_sign if step_idx % 2 == 0 else -north_sign)
                        off = (hw_nom + CURB_WIDTH + 0.65) * side_s
                        lx, ly = px + nx * off, py + ny * off
                        if (
                            CAMPUS_BBOX[0] + 5 <= lx <= CAMPUS_BBOX[1] - 5
                            and CAMPUS_BBOX[2] + 5 <= ly <= CAMPUS_BBOX[3] - 5
                            and bldg_idx.min_dist(lx, ly, max_pad=2.5) >= 0.95
                            and not road_grid.overlaps_road(lx, ly, margin=0.35)
                            and prop_grid.can_place(lx, ly, 14.0, "lamp")
                        ):
                            use_acorn = (sname in MITCH_DANIELS_NAMES and -750.0 <= lx <= 580.0 and has_median)
                            col_name = "Prop_Lamp_PurdueAcorn_Single" if use_acorn else "Prop_Lamp_StreetLED_Single"
                            rot_l = (theta - math.pi * 0.5) if side_s > 0 else (theta + math.pi * 0.5)
                            props_queue.append({
                                "collection": col_name,
                                "name": f"Prop_Lamp_{wid}_{step_idx}",
                                "loc": (lx, ly, Z_CURB_TOP),
                                "rot_z": rot_l,
                            })
                            prop_grid.add(lx, ly, "lamp")

                        # Fire hydrants placed on north_sign (or non-cycletrack side) strictly off asphalt/cycletrack
                        if step_idx % 3 == 1:
                            h_side = north_sign if has_south_ct else -side_s
                            hx = px + nx * (hw_nom + CURB_WIDTH + 0.78) * h_side
                            hy = py + ny * (hw_nom + CURB_WIDTH + 0.78) * h_side
                            if (
                                bldg_idx.min_dist(hx, hy, max_pad=2.0) >= 0.95
                                and not road_grid.overlaps_road(hx, hy, margin=0.35)
                                and prop_grid.can_place(hx, hy, 25.0, "hydrant")
                            ):
                                props_queue.append({
                                    "collection": "Prop_FireHydrant_WL",
                                    "name": f"Prop_Hydrant_{wid}_{step_idx}",
                                    "loc": (hx, hy, Z_CURB_TOP),
                                    "rot_z": theta,
                                })
                                prop_grid.add(hx, hy, "hydrant")
                    d_cur += spacing
                    step_idx += 1

    log(f"Built {ways_built} roadway ribbons, {medians_built} landscaped medians, {cycletrack_segs} cycle-track segments.")

    # -------------------------------------------------------------------------
    # C. Place OSM CityBus Shelters & RRFB Crossing Beacons (strictly off cycle tracks!)
    # -------------------------------------------------------------------------
    corridor_segs: list[tuple[float, float, float, float, float, str]] = []
    for w in my_ways:
        sname = w["tags"].get("name") or ""
        w_m, _, _ = estimate_way_width(w)
        pts = w["xy_m"]
        for a, b in zip(pts, pts[1:]):
            if math.hypot(b[0] - a[0], b[1] - a[1]) > 0.5:
                corridor_segs.append((a[0], a[1], b[0], b[1], w_m * 0.5, sname))

    def nearest_corridor_seg(qx: float, qy: float):
        best_d = 1e9
        best = None
        for ax, ay, bx, by, hw, sname in corridor_segs:
            vx, vy = bx - ax, by - ay
            l2 = vx * vx + vy * vy
            t = clamp(((qx - ax) * vx + (qy - ay) * vy) / l2, 0.0, 1.0)
            px, py = ax + t * vx, ay + t * vy
            d = math.hypot(qx - px, qy - py)
            if d < best_d:
                best_d = d
                seg_l = math.sqrt(l2)
                best = (d, px, py, vx / seg_l, vy / seg_l, hw, sname)
        return best

    bus_placed = 0
    rrfb_placed = 0
    for pt in osm_data["features"]["points"]:
        cat = pt["category"]
        qx, qy = pt["xy_m"]
        if not (CAMPUS_BBOX[0] + 10 <= qx <= CAMPUS_BBOX[1] - 10 and CAMPUS_BBOX[2] + 10 <= qy <= CAMPUS_BBOX[3] - 10):
            continue
        if cat == "highway:bus_stop":
            hit = nearest_corridor_seg(qx, qy)
            if not hit or hit[0] > 22.0:
                continue
            d, px, py, tx, ty, hw, sname = hit
            nx, ny = -ty, tx
            side_dot = (qx - px) * nx + (qy - py) * ny
            sgn = 1.0 if side_dot >= 0.0 else -1.0
            out_y = ny * sgn
            # If on south side of Mitch Daniels Blvd where protected cycle track runs, place shelter cleanly behind cycle track outer curb!
            ct_extra = 3.55 if (sname in MITCH_DANIELS_NAMES and -1450.0 <= px <= 285.0 and out_y < -0.5) else 0.0
            sx = px + nx * sgn * (hw + CURB_WIDTH + ct_extra + 1.85)
            sy = py + ny * sgn * (hw + CURB_WIDTH + ct_extra + 1.85)
            if (
                bldg_idx.min_dist(sx, sy, max_pad=3.5) >= 1.35
                and not road_grid.overlaps_road(sx, sy, margin=0.60)
                and prop_grid.can_place(sx, sy, 8.0, "shelter")
            ):
                rot_sh = math.atan2(ny * sgn, nx * sgn) - math.pi * 0.5
                props_queue.append({
                    "collection": "Prop_CityBus_Shelter",
                    "name": f"Prop_CityBus_{bus_placed:02d}",
                    "loc": (sx, sy, Z_CURB_TOP),
                    "rot_z": rot_sh,
                })
                prop_grid.add(sx, sy, "shelter")
                # Solid 3D poured-concrete CityBus boarding pad extruded from Z=-0.025m to +0.150m
                buckets["ada_ramp"].add_solid_box_oriented(
                    px + nx * sgn * (hw + CURB_WIDTH + ct_extra + 1.50),
                    py + ny * sgn * (hw + CURB_WIDTH + ct_extra + 1.50),
                    -0.025, Z_CURB_TOP, tx, ty, length=5.4, width=3.1, bldg_idx=bldg_idx,
                )
                bus_placed += 1

        elif cat == "highway:crossing":
            if rrfb_placed >= 24:
                continue
            hit = nearest_corridor_seg(qx, qy)
            if not hit or hit[0] > 7.5:
                continue
            d, px, py, tx, ty, hw, sname = hit
            if sname not in MAJOR_ARTERIAL_NAMES:
                continue
            near_sig = any(
                ix["control_type"] == "traffic_signals"
                and math.hypot(px - ix["anchor_xy_m"][0], py - ix["anchor_xy_m"][1]) < 24.0
                for ix in owned_ixs
            )
            if near_sig:
                continue
            nx, ny = -ty, tx
            north_sign = 1.0 if tx >= 0.0 else -1.0
            theta = math.atan2(ty, tx)
            bx = px + nx * north_sign * (hw + CURB_WIDTH + 0.65)
            by = py + ny * north_sign * (hw + CURB_WIDTH + 0.65)
            if (
                bldg_idx.min_dist(bx, by, max_pad=2.5) >= 0.95
                and not road_grid.overlaps_road(bx, by, margin=0.35)
                and prop_grid.can_place(bx, by, 18.0, "rrfb")
            ):
                props_queue.append({
                    "collection": "Prop_Pedestrian_CrossingBeacon",
                    "name": f"Prop_RRFB_{rrfb_placed:02d}",
                    "loc": (bx, by, Z_CURB_TOP),
                    "rot_z": theta - math.pi * 0.5,
                })
                prop_grid.add(bx, by, "rrfb")
                rrfb_placed += 1

    log(f"Queued {len(props_queue)} street furniture instances ({bus_placed} CityBus shelters, {rrfb_placed} RRFB beacons).")

    # -------------------------------------------------------------------------
    # C2. Solid poured-concrete foundation pedestals (Z=-0.025..+0.150m) under ALL curbside props
    # -------------------------------------------------------------------------
    PEDESTAL_SIZES = {
        "Prop_TrafficSignal_MastArm": (1.10, 1.10),
        "Prop_Lamp_StreetLED_Single": (0.72, 0.72),
        "Prop_Lamp_PurdueAcorn_Single": (0.78, 0.78),
        "Prop_Pedestrian_CrossingBeacon": (0.72, 0.72),
        "Prop_StopSign_Post": (0.64, 0.64),
        "Prop_StreetSign_Post": (0.64, 0.64),
        "Prop_FireHydrant_WL": (0.70, 0.70),
    }
    pedestals_added = 0
    for item in props_queue:
        col_n = item["collection"]
        if col_n in PEDESTAL_SIZES and item["loc"][2] >= 0.10:
            pw, pl = PEDESTAL_SIZES[col_n]
            px, py, pz = item["loc"]
            ct, st = math.cos(item["rot_z"]), math.sin(item["rot_z"])
            buckets["ada_ramp"].add_solid_box_oriented(
                px, py, -0.025, pz, ct, st, length=pl, width=pw, bldg_idx=bldg_idx
            )
            pedestals_added += 1
    log(f"Added {pedestals_added} solid concrete foundation pedestals (Z=-0.025..+0.150m).")

    # -------------------------------------------------------------------------
    # D. Finalize Static Mesh Objects & Instantiate Linked Props
    # -------------------------------------------------------------------------
    static_stats = {}
    total_faces = 0
    for key, bkt in buckets.items():
        obj = bkt.to_blender_object(main_col, mats)
        if obj is not None:
            nf = len(obj.data.polygons)
            static_stats[obj.name] = nf
            total_faces += nf

    prop_counts: dict[str, int] = defaultdict(int)
    for item in props_queue:
        col_asset = prop_cols.get(item["collection"])
        if col_asset is None:
            continue
        empty = bpy.data.objects.new(item["name"], None)
        empty.instance_type = "COLLECTION"
        empty.instance_collection = col_asset
        empty.location = item["loc"]
        empty.rotation_euler = (0.0, 0.0, item["rot_z"])
        main_col.objects.link(empty)
        prop_counts[item["collection"]] += 1

    # FIX #6: Strictly preserve POSIX forward-slash relative library paths (`relative_remap=False`)!
    for lib in bpy.data.libraries:
        if "campus_materials_library.blend" in lib.filepath.replace("\\", "/"):
            lib.filepath = MAT_LIB_REL
        elif "campus_props_library.blend" in lib.filepath.replace("\\", "/"):
            lib.filepath = PROP_LIB_REL

    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True, relative_remap=False)
    log(f"Saved {OUT_BLEND} ({OUT_BLEND.stat().st_size / 1e6:.2f} MB, {total_faces:,} static faces, {sum(prop_counts.values())} prop instances)")

    OUT_CURBS.parent.mkdir(parents=True, exist_ok=True)
    curbs_payload = {
        "schema_version": "1.0.0",
        "corridor": CORRIDOR_ID,
        "crs": ri_data["crs"],
        "counts": {
            "curb_segments": len(curb_segments_out),
            "intersection_fillets": len(fillets_out),
            "island_rings": len(island_rings_out),
        },
        "curb_segments": curb_segments_out,
        "intersection_fillets": fillets_out,
        "island_rings": island_rings_out,
    }
    OUT_CURBS.write_text(json.dumps(curbs_payload, indent=2), encoding="utf-8")
    log(f"Exported {OUT_CURBS} ({OUT_CURBS.stat().st_size / 1e3:.1f} KB)")

    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    summary = {
        "module_id": CORRIDOR_ID,
        "revision": "r02",
        "collection": COLLECTION_NAME,
        "asset_path": "modular/site/roads/roads_mitch_daniels_state.blend",
        "curbs_path": "research/campus_environment/curbs/roads_mitch_daniels_state_curbs.json",
        "built_at_utc": datetime.now(timezone.utc).isoformat(),
        "blender_version": bpy.app.version_string,
        "ways_in_scope": len(my_ways),
        "ways_built": ways_built,
        "owned_intersections_in_scope": len(owned_ixs),
        "intersections_built": ix_built,
        "medians_built": medians_built,
        "cycletrack_segments_built": cycletrack_segs,
        "pedestals_added": pedestals_added,
        "static_total_faces": total_faces,
        "static_meshes": static_stats,
        "prop_instances_total": sum(prop_counts.values()),
        "prop_instances_by_type": dict(sorted(prop_counts.items())),
        "curbs_counts": curbs_payload["counts"],
        "libraries": [lib.filepath for lib in bpy.data.libraries],
    }
    (AUDIT_DIR / "build_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    log("BUILD_COMPLETE")


if __name__ == "__main__":
    main()
