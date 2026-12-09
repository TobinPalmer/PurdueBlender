#!/usr/bin/env python3
"""Build Wave 3 Precinct #4: modular/site/precincts/precinct_west_res_corec.blend

Exact non-overlapping bounds: X in [-1500.0, -700.0), Y in [-370.0, 380.0)
Exported collection: Precinct_West_Res_CoRec

Ground-truth Purdue West Residence Halls, Co-Rec & Intramural Fields program:
  1. France A. Cordova Co-Rec & Boilermaker Aquatic Center Plazas:
     - Broad 5x5 ft sawcut concrete & exposed-aggregate concourses with Purdue red clay
       herringbone brick accents & soldier borders along 3rd St, Martin Jischke Dr & Aquatic entry
     - Tiered Indiana Bedford limestone seatwalls (+0.51m coping) with 1.0m flush concrete
       collar aprons (zero green slivers!) enclosing sunken planted rain gardens
     - High-density Wave5 & U-shape bike rack banks, granite bollards, Wayfinding Monolith,
       Code Blue emergency towers & historic Purdue acorn / LED pedestrian lighting
  2. West Intramural Fields, Hull Field, TREC Courts & Rankin Track:
     - Purdue Gold Intramural Fields (4 striped athletic turf playing fields with crisp white
       sidelines, midfield & yard markings on Mat_Turf_Athletic_Striped)
     - Hull Field (All-American Marching Band smooth asphalt practice field + crisp white 5/10-yd grid)
     - 6 outdoor green acrylic tennis courts + 2 asphalt basketball courts + 4 sand volleyball courts
     - Rankin Track & Field Complex south portion (strictly clipped at Y < 380.0!)
  3. West Residence Hall Quads (Earhart, Shreve, Meredith, First Street Towers E/C/W,
     Hillenbrand, McCutcheon, Harrison, South Hall):
     - Interconnected brick-bordered concrete pedestrian malls, lush Midwest turf courtyards,
       Amelia Earhart / First Street Towers brick plaza medallion & ceremonial monument plinth,
       Hillenbrand/Harrison/McCutcheon Residential Mall plaza, dark-mulch foundation beds,
       acorn lampposts, teak-limestone & steel-slat benches, and bike racks at every hall
  4. Surveyed OSM Walkways, Cycleways & Steps (581 ways) & 265 Arboretum Mass-Planting Beds
     strictly clipped inside X[-1500.0, -700.0) x Y[-370.0, 380.0) with ZERO boundary overhang
     and strictly cleared of all 42 buildings, Wave 1 roads, and Wave 1 surface parking lots
  5. 100% Linked Multi-LOD Purdue Arboretum Vegetation (1,555 plants: LOD0 hero specimens at
     Co-Rec/Aquatic/First St/Earhart/Shreve, LOD1 active residential campus, LOD2 far-west
     McCormick Rd edge X < -1280; >=1.85m building clearance; cast-iron grates only where fully
     paved; mulch rings in turf; zero orphan shrubs on bare paving; >=4.6m monolith sightlines)

Strictly zero local duplicated materials or foliage/prop meshes; 100% portable forward-slash
//../libraries/... links saved with relative_remap=False.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import bmesh
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

t0 = time.time()


def log(msg: str) -> None:
    print(f"[{time.time() - t0:6.2f}s] {msg}", flush=True)


ROOT = Path(__file__).resolve().parents[3]
MODULAR = ROOT / "modular"
ENV_DIR = ROOT / "research" / "campus_environment"
CURBS_DIR = ENV_DIR / "curbs"
OSM_PATH = ENV_DIR / "osm_campus_full.json"
ARB_PATH = ENV_DIR / "arboretum_plants_full.json"
MASK_PATH = ENV_DIR / "building_footprints_mask.json"

MAT_LIB_ABS = MODULAR / "site" / "libraries" / "campus_materials_library.blend"
FOL_LIB_ABS = MODULAR / "site" / "libraries" / "campus_foliage_library.blend"
PRP_LIB_ABS = MODULAR / "site" / "libraries" / "campus_props_library.blend"

MAT_LIB_REL = "//../libraries/campus_materials_library.blend"
FOL_LIB_REL = "//../libraries/campus_foliage_library.blend"
PRP_LIB_REL = "//../libraries/campus_props_library.blend"

OUT_BLEND = MODULAR / "site" / "precincts" / "precinct_west_res_corec.blend"
AUDIT_DIR = ROOT / "audit" / "site" / "precinct_west_res_corec"

PRECINCT_ID = "precinct_west_res_corec"
COLLECTION_NAME = "Precinct_West_Res_CoRec"

# Exact half-open precinct bounds (README Section 3.1)
X0, X1 = -1500.0, -700.0
Y0, Y1 = -370.0, 380.0
EPS_CLIP = 0.005

# Z-stack invariants (README Section 3.2)
Z_SUB = -0.025
Z_BIOSWALE_BED = 0.006
Z_LAWN = 0.015
Z_FIELD_TURF = 0.017
Z_FIELD_PAINT = 0.021
Z_MULCH_BED = 0.022
Z_COURT = 0.025
Z_COURT_PAINT = 0.030
Z_CYCLEWAY = 0.026
Z_PLAZA_BASE = 0.030
Z_WALK = 0.031
Z_PLAZA_INLAY = 0.033
Z_SEATWALL_TOP = 0.510


# =============================================================================
# 1. 2D GEOMETRY & STRICT BOUNDARY CLIPPING UTILITIES
# =============================================================================

def clamp_xy(x: float, y: float) -> tuple[float, float]:
    return (
        max(X0, min(X1 - EPS_CLIP, x)),
        max(Y0, min(Y1 - EPS_CLIP, y)),
    )


def point_in_poly(x: float, y: float, poly: list[Any]) -> bool:
    inside = False
    n = len(poly)
    if n < 3:
        return False
    x0, y0 = poly[-1][0], poly[-1][1]
    for i in range(n):
        x1, y1 = poly[i][0], poly[i][1]
        if (y0 > y) != (y1 > y):
            xi = (x1 - x0) * (y - y0) / (y1 - y0) + x0
            if x < xi:
                inside = not inside
        x0, y0 = x1, y1
    return inside


def point_to_poly_dist(x: float, y: float, poly: list[Any]) -> float:
    best_sq = float("inf")
    n = len(poly)
    if n < 2:
        return best_sq
    ax, ay = poly[-1][0], poly[-1][1]
    for i in range(n):
        bx, by = poly[i][0], poly[i][1]
        dx, dy = bx - ax, by - ay
        denom = dx * dx + dy * dy
        t = 0.0 if denom < 1e-12 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / denom))
        dsq = (x - (ax + t * dx)) ** 2 + (y - (ay + t * dy)) ** 2
        if dsq < best_sq:
            best_sq = dsq
        ax, ay = bx, by
    return math.sqrt(best_sq)


def point_to_polyline_dist(x: float, y: float, pts: list[Any]) -> float:
    best_sq = float("inf")
    for i in range(len(pts) - 1):
        ax, ay = pts[i][0], pts[i][1]
        bx, by = pts[i + 1][0], pts[i + 1][1]
        dx, dy = bx - ax, by - ay
        denom = dx * dx + dy * dy
        t = 0.0 if denom < 1e-12 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / denom))
        dsq = (x - (ax + t * dx)) ** 2 + (y - (ay + t * dy)) ** 2
        if dsq < best_sq:
            best_sq = dsq
    return math.sqrt(best_sq)


def poly_signed_area(pts: list[tuple[float, float]]) -> float:
    n = len(pts)
    if n < 3:
        return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return 0.5 * s


def ensure_ccw(pts: list[tuple[float, float]]) -> list[tuple[float, float]]:
    return list(reversed(pts)) if poly_signed_area(pts) < 0.0 else list(pts)


def clean_ring(raw: list[Any], eps: float = 0.08) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for p in raw:
        x, y = float(p[0]), float(p[1])
        if not pts or math.hypot(x - pts[-1][0], y - pts[-1][1]) > eps:
            pts.append((x, y))
    if len(pts) >= 2 and math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) <= eps:
        pts.pop()
    return pts


def poly_bbox(pts: list[Any]) -> tuple[float, float, float, float]:
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


def clip_polygon_box(poly: list[Any], bx0: float, bx1: float, by0: float, by1: float) -> list[tuple[float, float]]:
    out = [(float(p[0]), float(p[1])) for p in poly]
    for axis, bound, greater in ((0, bx0, True), (0, bx1, False), (1, by0, True), (1, by1, False)):
        src = out
        out = []
        if not src:
            break
        prev = src[-1]
        prev_ok = (prev[axis] >= bound) if greater else (prev[axis] <= bound)
        for cur in src:
            cur_ok = (cur[axis] >= bound) if greater else (cur[axis] <= bound)
            if cur_ok != prev_ok:
                den = cur[axis] - prev[axis]
                t = 0.0 if abs(den) < 1e-12 else (bound - prev[axis]) / den
                out.append((prev[0] + t * (cur[0] - prev[0]), prev[1] + t * (cur[1] - prev[1])))
            if cur_ok:
                out.append(cur)
            prev, prev_ok = cur, cur_ok
    return out


def clip_segment_box(a: tuple[float, float], b: tuple[float, float], bx0: float, bx1: float, by0: float, by1: float):
    x0, y0 = a
    x1, y1 = b
    dx, dy = x1 - x0, y1 - y0
    u0, u1 = 0.0, 1.0
    for pi, qi in ((-dx, x0 - bx0), (dx, bx1 - x0), (-dy, y0 - by0), (dy, by1 - y0)):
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


def in_precinct(x: float, y: float, margin: float = 0.0) -> bool:
    return (X0 + margin) <= x < (X1 - margin) and (Y0 + margin) <= y < (Y1 - margin)


def det_hash(val: str) -> float:
    h = hashlib.md5(val.encode("utf-8")).digest()
    return int.from_bytes(h[:4], "little") / 4294967295.0


# =============================================================================
# 2. SPATIAL EXCLUSION MASKS (45m HASH GRIDS FOR O(1) QUERIES)
# =============================================================================

class SpatialMasks:
    def __init__(self, mask_data: dict[str, Any], osm_data: dict[str, Any]):
        self.cell = 45.0

        # 1. Active buildings overlapping precinct (+15m margin)
        self.buildings: list[dict[str, Any]] = []
        self.bldg_grid: dict[tuple[int, int], list[dict[str, Any]]] = defaultdict(list)
        for b in mask_data.get("buildings", []):
            if not b.get("in_campus_bounds", True):
                continue
            bb = b["footprint_bbox_xy_m"]
            if bb[1] < X0 - 15 or bb[0] > X1 + 15 or bb[3] < Y0 - 15 or bb[2] > Y1 + 15:
                continue
            self.buildings.append(b)
            for gx in range(math.floor((bb[0] - 5) / self.cell), math.floor((bb[1] + 5) / self.cell) + 1):
                for gy in range(math.floor((bb[2] - 5) / self.cell), math.floor((bb[3] + 5) / self.cell) + 1):
                    self.bldg_grid[(gx, gy)].append(b)

        # 2. Wave 1 Road Corridors (OSM roads inside precinct)
        self.road_grid: dict[tuple[int, int], list[tuple[tuple[float, float, float, float], list[Any], float]]] = defaultdict(list)
        road_count = 0
        for r in osm_data["features"]["roads"]:
            bb = r["bbox_xy_m"]
            if bb[1] < X0 - 15 or bb[0] > X1 + 15 or bb[3] < Y0 - 15 or bb[2] > Y1 + 15:
                continue
            hw = r["tags"].get("highway", "service")
            name = (r["tags"].get("name") or "").lower()
            if "mitch daniels" in name or "state" in name:
                half_w = 7.4
            elif "jischke" in name:
                half_w = 6.2
            elif hw in ("primary", "secondary"):
                half_w = 7.2
            elif hw == "tertiary":
                half_w = 5.4
            elif hw in ("residential", "unclassified"):
                half_w = 4.9
            else:
                half_w = 2.8
            r_item = ((bb[0], bb[1], bb[2], bb[3]), r["xy_m"], half_w)
            road_count += 1
            for gx in range(math.floor((bb[0] - half_w - 2) / self.cell), math.floor((bb[1] + half_w + 2) / self.cell) + 1):
                for gy in range(math.floor((bb[2] - half_w - 2) / self.cell), math.floor((bb[3] + half_w + 2) / self.cell) + 1):
                    self.road_grid[(gx, gy)].append(r_item)

        # 3. Wave 1 Surface Parking Lots (from roads_parking_service_curbs.json)
        self.parking_polys: list[tuple[tuple[float, float, float, float], list[tuple[float, float]]]] = []
        p_curbs_path = CURBS_DIR / "roads_parking_service_curbs.json"
        if p_curbs_path.is_file():
            pd = json.loads(p_curbs_path.read_text(encoding="utf-8"))
            for item in pd.get("lot_curb_rings", []):
                ring = clean_ring(item.get("outer_ring_xy_m", []))
                if len(ring) < 3:
                    continue
                bb = poly_bbox(ring)
                if bb[1] >= X0 - 10 and bb[0] <= X1 + 10 and bb[3] >= Y0 - 10 and bb[2] <= Y1 + 10:
                    self.parking_polys.append((bb, ring))

        # 4. Outdoor Sports Pitches & Intramural Fields (keep trees/shrubs/walks off playing surfaces!)
        self.sports_polys: list[tuple[int, str, str, tuple[float, float, float, float], list[tuple[float, float]]]] = []
        for w in osm_data["features"]["landcover"]:
            bb = w["bbox_xy_m"]
            if bb[1] < X0 or bb[0] >= X1 or bb[3] < Y0 or bb[2] >= Y1:
                continue
            t = w.get("tags", {})
            if t.get("building"):
                continue
            wid = w["id"]
            sport = t.get("sport", "")
            if wid in (249303043, 1010001521) or t.get("leisure") == "pitch":
                ring = ensure_ccw(clean_ring(clip_polygon_box(w["xy_m"], X0, X1 - EPS_CLIP, Y0, Y1 - EPS_CLIP)))
                if len(ring) >= 3 and abs(poly_signed_area(ring)) >= 40.0:
                    self.sports_polys.append((wid, sport, t.get("surface", ""), poly_bbox(ring), ring))

        # 5. Paved plazas, rain gardens, seatwalls, monolith sightlines & walkway hash grid
        self.paved_rects: list[tuple[float, float, float, float]] = []
        self.rain_garden_rects: list[tuple[float, float, float, float]] = []
        self.seatwall_rects: list[tuple[float, float, float, float]] = []
        self.monolith_pts: list[tuple[float, float]] = []
        self.walk_grid: dict[tuple[int, int], list[tuple[tuple[float, float], tuple[float, float], float]]] = defaultdict(list)

        log(
            f"SpatialMasks loaded: {len(self.buildings)} buildings, {road_count} roads, "
            f"{len(self.parking_polys)} Wave-1 parking lots, {len(self.sports_polys)} sports/intramural features."
        )

    def building_query(self, x: float, y: float, max_r: float = 4.0) -> tuple[bool, float]:
        cands = self.bldg_grid.get((math.floor(x / self.cell), math.floor(y / self.cell)))
        if not cands:
            return False, 999.0
        min_d = 999.0
        for b in cands:
            bb = b["footprint_bbox_xy_m"]
            if x < bb[0] - max_r or x > bb[1] + max_r or y < bb[2] - max_r or y > bb[3] + max_r:
                continue
            poly = b["polygon_xy_m"]
            if point_in_poly(x, y, poly):
                return True, 0.0
            d = point_to_poly_dist(x, y, poly)
            if d < min_d:
                min_d = d
        return False, min_d

    def bldg_clear(self, x: float, y: float, min_d: float) -> bool:
        inside, d = self.building_query(x, y, max_r=max(min_d + 0.5, 2.5))
        return (not inside) and (d >= min_d)

    def on_road(self, x: float, y: float, pad: float = 0.0) -> bool:
        cands = self.road_grid.get((math.floor(x / self.cell), math.floor(y / self.cell)))
        if not cands:
            return False
        for bb, pts, hw in cands:
            r = hw + pad
            if x < bb[0] - r or x > bb[1] + r or y < bb[2] - r or y > bb[3] + r:
                continue
            if point_to_polyline_dist(x, y, pts) <= r:
                return True
        return False

    def on_parking(self, x: float, y: float, pad: float = 0.0) -> bool:
        for bb, ring in self.parking_polys:
            if x < bb[0] - pad or x > bb[1] + pad or y < bb[2] - pad or y > bb[3] + pad:
                continue
            if point_in_poly(x, y, ring):
                return True
            if pad > 0.0 and point_to_poly_dist(x, y, ring) <= pad:
                return True
        return False

    def on_sports(self, x: float, y: float, pad: float = 0.0) -> bool:
        for _, _, _, bb, ring in self.sports_polys:
            if x < bb[0] - pad or x > bb[1] + pad or y < bb[2] - pad or y > bb[3] + pad:
                continue
            if point_in_poly(x, y, ring):
                return True
            if pad > 0.0 and point_to_poly_dist(x, y, ring) <= pad:
                return True
        return False

    def in_rain_garden(self, x: float, y: float, pad: float = 0.0) -> bool:
        for rx0, rx1, ry0, ry1 in self.rain_garden_rects:
            if rx0 - pad <= x <= rx1 + pad and ry0 - pad <= y <= ry1 + pad:
                return True
        return False

    def near_seatwall(self, x: float, y: float, pad: float = 0.65) -> bool:
        for sx0, sx1, sy0, sy1 in self.seatwall_rects:
            if sx0 - pad <= x <= sx1 + pad and sy0 - pad <= y <= sy1 + pad:
                return True
        return False

    def add_walk_segment(self, p0: tuple[float, float], p1: tuple[float, float], hw: float) -> None:
        item = (p0, p1, hw)
        for gx in range(math.floor((min(p0[0], p1[0]) - hw - 1) / self.cell), math.floor((max(p0[0], p1[0]) + hw + 1) / self.cell) + 1):
            for gy in range(math.floor((min(p0[1], p1[1]) - hw - 1) / self.cell), math.floor((max(p0[1], p1[1]) + hw + 1) / self.cell) + 1):
                self.walk_grid[(gx, gy)].append(item)

    def on_paved(self, x: float, y: float) -> bool:
        if self.in_rain_garden(x, y, pad=0.15):
            return False
        for rx0, rx1, ry0, ry1 in self.paved_rects:
            if rx0 <= x <= rx1 and ry0 <= y <= ry1:
                return True
        cands = self.walk_grid.get((math.floor(x / self.cell), math.floor(y / self.cell)))
        if cands:
            for a, b, hw in cands:
                if point_to_polyline_dist(x, y, (a, b)) <= hw:
                    return True
        return False

    def all_four_grate_corners_paved(self, x: float, y: float, half: float = 0.78) -> bool:
        for dx, dy in ((-half, -half), (half, -half), (half, half), (-half, half)):
            if not self.on_paved(x + dx, y + dy):
                return False
        return True

    def near_monolith(self, x: float, y: float, min_r: float = 4.6) -> bool:
        r2 = min_r * min_r
        for mx, my in self.monolith_pts:
            if (x - mx) ** 2 + (y - my) ** 2 < r2:
                return True
        return False


# =============================================================================
# 3. MERGED MESH BUCKET (STRICT ZERO-OVERHANG BOUNDARY CLAMPING)
# =============================================================================

class MeshBucket:
    def __init__(self, name: str, mat_name: str):
        self.name = name
        self.mat_name = mat_name
        self.verts: list[tuple[float, float, float]] = []
        self.faces: list[tuple[int, ...]] = []

    def face_count(self) -> int:
        return len(self.faces)

    def _cl(self, p: tuple[float, float, float]) -> tuple[float, float, float]:
        cx, cy = clamp_xy(p[0], p[1])
        return (cx, cy, p[2])

    def add_tri(self, p0, p1, p2) -> None:
        i = len(self.verts)
        self.verts.extend((self._cl(p0), self._cl(p1), self._cl(p2)))
        self.faces.append((i, i + 1, i + 2))

    def add_quad(self, p0, p1, p2, p3) -> None:
        i = len(self.verts)
        self.verts.extend((self._cl(p0), self._cl(p1), self._cl(p2), self._cl(p3)))
        self.faces.append((i, i + 1, i + 2, i + 3))

    def add_box(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:
        x0, y0 = clamp_xy(x0, y0)
        x1, y1 = clamp_xy(x1, y1)
        if x1 <= x0 + 0.01 or y1 <= y0 + 0.01:
            return
        b0 = (x0, y0, z0); b1 = (x1, y0, z0); b2 = (x1, y1, z0); b3 = (x0, y1, z0)
        t0 = (x0, y0, z1); t1 = (x1, y0, z1); t2 = (x1, y1, z1); t3 = (x0, y1, z1)
        self.add_quad(t0, t1, t2, t3)
        self.add_quad(b0, b1, t1, t0)
        self.add_quad(b1, b2, t2, t1)
        self.add_quad(b2, b3, t3, t2)
        self.add_quad(b3, b0, t0, t3)

    def add_slab_rect(self, x0: float, x1: float, y0: float, y1: float, z: float) -> None:
        x0, y0 = clamp_xy(x0, y0)
        x1, y1 = clamp_xy(x1, y1)
        if x1 <= x0 + 0.01 or y1 <= y0 + 0.01:
            return
        self.add_quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))

    def build_object(self, col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> bpy.types.Object | None:
        if not self.faces:
            return None
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts, [], self.faces)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        mat = mats.get(self.mat_name)
        if mat is not None:
            mesh.materials.append(mat)
        obj = bpy.data.objects.new(self.name, mesh)
        col.objects.link(obj)
        return obj


def emit_clipped_grid_rect(
    bucket: MeshBucket,
    rx0: float,
    rx1: float,
    ry0: float,
    ry1: float,
    z: float,
    step: float,
    masks: SpatialMasks,
    avoid_roads: bool = True,
    avoid_parking: bool = True,
    avoid_rain_gardens: bool = True,
    bldg_pad: float = 0.22,
) -> int:
    gx0 = max(X0, rx0)
    gx1 = min(X1 - EPS_CLIP, rx1)
    gy0 = max(Y0, ry0)
    gy1 = min(Y1 - EPS_CLIP, ry1)
    if gx1 <= gx0 or gy1 <= gy0:
        return 0
    nx = max(1, int(math.ceil((gx1 - gx0) / step)))
    ny = max(1, int(math.ceil((gy1 - gy0) / step)))
    dx = (gx1 - gx0) / nx
    dy = (gy1 - gy0) / ny
    added = 0
    for ix in range(nx):
        cx0 = gx0 + ix * dx
        cx1 = cx0 + dx
        mx = 0.5 * (cx0 + cx1)
        for iy in range(ny):
            cy0 = gy0 + iy * dy
            cy1 = cy0 + dy
            my = 0.5 * (cy0 + cy1)
            pts5 = ((mx, my), (cx0, cy0), (cx1, cy0), (cx1, cy1), (cx0, cy1))
            if not all(masks.bldg_clear(px, py, bldg_pad) for px, py in pts5):
                continue
            if avoid_roads and any(masks.on_road(px, py, pad=0.35) for px, py in pts5):
                continue
            if avoid_parking and any(masks.on_parking(px, py, pad=0.35) for px, py in pts5):
                continue
            if avoid_rain_gardens and any(masks.in_rain_garden(px, py, pad=0.0) for px, py in pts5):
                continue
            bucket.add_slab_rect(cx0, cx1, cy0, cy1, z)
            added += 1
    return added


def emit_clipped_polygon_tris(
    bucket: MeshBucket,
    raw_ring: list[Any],
    z: float,
    masks: SpatialMasks,
    avoid_roads: bool = True,
    avoid_parking: bool = True,
    avoid_paved: bool = False,
    bldg_pad: float = 0.22,
    max_sub_depth: int = 3,
) -> int:
    clipped = ensure_ccw(clean_ring(clip_polygon_box(raw_ring, X0, X1 - EPS_CLIP, Y0, Y1 - EPS_CLIP)))
    if len(clipped) < 3 or abs(poly_signed_area(clipped)) < 2.0:
        return 0
    vecs = [Vector((p[0], p[1], 0.0)) for p in clipped]
    tris = tessellate_polygon([vecs])
    added = 0

    def blocked(x: float, y: float) -> bool:
        if not masks.bldg_clear(x, y, bldg_pad):
            return True
        if avoid_roads and masks.on_road(x, y, pad=0.15):
            return True
        if avoid_parking and masks.on_parking(x, y, pad=0.15):
            return True
        if avoid_paved and masks.on_paved(x, y):
            return True
        return False

    def emit_tri(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float], depth: int) -> None:
        nonlocal added
        cx = (a[0] + b[0] + c[0]) / 3.0
        cy = (a[1] + b[1] + c[1]) / 3.0
        mab = (0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1]))
        mbc = (0.5 * (b[0] + c[0]), 0.5 * (b[1] + c[1]))
        mca = (0.5 * (c[0] + a[0]), 0.5 * (c[1] + a[1]))
        ba, bb_, bc, bm = blocked(*a), blocked(*b), blocked(*c), blocked(cx, cy)
        be = blocked(*mab) or blocked(*mbc) or blocked(*mca)
        max_e = max(
            math.hypot(b[0] - a[0], b[1] - a[1]),
            math.hypot(c[0] - b[0], c[1] - b[1]),
            math.hypot(a[0] - c[0], a[1] - c[1]),
        )
        if not (ba or bb_ or bc or bm or be):
            bucket.add_tri((a[0], a[1], z), (b[0], b[1], z), (c[0], c[1], z))
            added += 1
            return
        if ba and bb_ and bc and bm and max_e < 7.0:
            return
        if depth <= 0 or max_e < 2.2:
            if not bm and masks.bldg_clear(cx, cy, 0.15):
                ia, _ = masks.building_query(a[0], a[1], 0.5)
                ib, _ = masks.building_query(b[0], b[1], 0.5)
                ic, _ = masks.building_query(c[0], c[1], 0.5)
                if not (ia or ib or ic):
                    bucket.add_tri((a[0], a[1], z), (b[0], b[1], z), (c[0], c[1], z))
                    added += 1
            return
        emit_tri(a, mab, mca, depth - 1)
        emit_tri(mab, b, mbc, depth - 1)
        emit_tri(mca, mbc, c, depth - 1)
        emit_tri(mab, mbc, mca, depth - 1)

    for i0, i1, i2 in tris:
        emit_tri(clipped[i0], clipped[i1], clipped[i2], max_sub_depth)
    return added


# =============================================================================
# 4. LINKED LIBRARIES (STRICT //../libraries/... FORWARD-SLASH LINKS)
# =============================================================================

REQUIRED_MATS = [
    "Mat_Concrete_Sidewalk_Sawcut_5ft",
    "Mat_Concrete_Plaza_ExposedAgg",
    "Mat_Concrete_Curb_Weathered",
    "Mat_Brick_Purdue_Herringbone",
    "Mat_Brick_Purdue_FlemishBond",
    "Mat_Brick_Purdue_SoldierBorder",
    "Mat_Limestone_Bedford_Dressed",
    "Mat_Limestone_Bedford_SplitFace",
    "Mat_Granite_Plaza_Dark",
    "Mat_Metal_Bronze_Plaque",
    "Mat_Turf_Midwest_Lush",
    "Mat_Turf_Athletic_Striped",
    "Mat_Mulch_Hardwood_Dark",
    "Mat_Gravel_RiverStone_Bioswale",
    "Mat_Asphalt_CycleTrack_Smooth",
    "Mat_Paint_White_Thermoplastic",
    "Mat_Paint_BikeLane_Green",
]

REQUIRED_PROPS = [
    "Prop_Lamp_PurdueAcorn_Single",
    "Prop_Lamp_PurdueAcorn_Double",
    "Prop_Lamp_Pedestrian_Bollard",
    "Prop_Bench_Purdue_SteelSlat",
    "Prop_Bench_Purdue_TeakLimestone",
    "Prop_Bollard_Granite",
    "Prop_Bollard_BlackSteel",
    "Prop_BlueLight_EmergencyPhone",
    "Prop_TrashRecycling_Station",
    "Prop_BikeRack_UShape",
    "Prop_BikeRack_Wave5",
    "Prop_Wayfinding_Monolith",
]

REQUIRED_FOLIAGE = [
    "Tree_Oak_Red_A_LOD0", "Tree_Oak_Red_A_LOD1", "Tree_Oak_Red_A_LOD2",
    "Tree_Oak_Red_B_LOD0", "Tree_Oak_Red_B_LOD1", "Tree_Oak_Red_B_LOD2",
    "Tree_Maple_Sugar_A_LOD0", "Tree_Maple_Sugar_A_LOD1", "Tree_Maple_Sugar_A_LOD2",
    "Tree_Maple_Sugar_B_LOD0", "Tree_Maple_Sugar_B_LOD1", "Tree_Maple_Sugar_B_LOD2",
    "Tree_Sycamore_LOD0", "Tree_Sycamore_LOD1", "Tree_Sycamore_LOD2",
    "Tree_Elm_LOD0", "Tree_Elm_LOD1", "Tree_Elm_LOD2",
    "Tree_HoneyLocust_A_LOD0", "Tree_HoneyLocust_A_LOD1", "Tree_HoneyLocust_A_LOD2",
    "Tree_HoneyLocust_B_LOD0", "Tree_HoneyLocust_B_LOD1", "Tree_HoneyLocust_B_LOD2",
    "Tree_Ginkgo_LOD0", "Tree_Ginkgo_LOD1", "Tree_Ginkgo_LOD2",
    "Tree_Crabapple_LOD0", "Tree_Crabapple_LOD1", "Tree_Crabapple_LOD2",
    "Tree_Redbud_LOD0", "Tree_Redbud_LOD1", "Tree_Redbud_LOD2",
    "Tree_Serviceberry_LOD0", "Tree_Serviceberry_LOD1", "Tree_Serviceberry_LOD2",
    "Tree_Pine_White_LOD0", "Tree_Pine_White_LOD1", "Tree_Pine_White_LOD2",
    "Tree_Spruce_Norway_LOD0", "Tree_Spruce_Norway_LOD1", "Tree_Spruce_Norway_LOD2",
    "Tree_Arborvitae_LOD0", "Tree_Arborvitae_LOD1", "Tree_Arborvitae_LOD2",
    "Shrub_Boxwood_Hedge",
    "Shrub_Deciduous_A", "Shrub_Deciduous_B", "Shrub_Deciduous_C",
    "Shrub_Evergreen_A", "Shrub_Evergreen_B",
    "Bioswale_OrnamentalGrass_A", "Bioswale_OrnamentalGrass_B", "Bioswale_OrnamentalGrass_C",
    "Bioswale_Perennial_A", "Bioswale_Perennial_B",
    "Fern_Cluster",
    "Tree_MulchRing", "Tree_Grate_CastIron",
]


def link_libraries():
    with bpy.data.libraries.load(str(MAT_LIB_ABS), link=True, relative=False) as (src, dst):
        dst.materials = [m for m in REQUIRED_MATS if m in src.materials]
    mats = {m: bpy.data.materials[m] for m in REQUIRED_MATS if m in bpy.data.materials}

    with bpy.data.libraries.load(str(FOL_LIB_ABS), link=True, relative=False) as (src, dst):
        dst.collections = [c for c in REQUIRED_FOLIAGE if c in src.collections]
    fol = {c: bpy.data.collections[c] for c in REQUIRED_FOLIAGE if c in bpy.data.collections}

    with bpy.data.libraries.load(str(PRP_LIB_ABS), link=True, relative=False) as (src, dst):
        dst.collections = [c for c in REQUIRED_PROPS if c in src.collections]
    props = {c: bpy.data.collections[c] for c in REQUIRED_PROPS if c in bpy.data.collections}
    return mats, fol, props


def enforce_relative_links() -> None:
    for lib in bpy.data.libraries:
        low = Path(lib.filepath).name.lower()
        if "materials" in low:
            lib.filepath = MAT_LIB_REL
        elif "foliage" in low:
            lib.filepath = FOL_LIB_REL
        elif "props" in low:
            lib.filepath = PRP_LIB_REL
        else:
            raise RuntimeError(f"Unexpected linked library: {lib.filepath}")


# =============================================================================
# 5. INSTANCE PLACER
# =============================================================================

class InstancePlacer:
    def __init__(self, parent_col: bpy.types.Collection, col_map: dict[str, bpy.types.Collection], masks: SpatialMasks, sub_name: str):
        self.col = bpy.data.collections.new(sub_name)
        parent_col.children.link(self.col)
        self.col_map = col_map
        self.masks = masks
        self.placed: dict[str, list[tuple[float, float]]] = defaultdict(list)
        self.all_pts: list[tuple[float, float]] = []
        self.counts: dict[str, int] = defaultdict(int)

    def try_place(
        self,
        asset_name: str,
        x: float,
        y: float,
        z: float,
        rot_z: float = 0.0,
        scale: tuple[float, float, float] = (1.0, 1.0, 1.0),
        bldg_clear: float = 0.72,
        min_same: float = 1.4,
        min_any: float = 0.75,
        check_road: bool = True,
        check_parking: bool = True,
        check_sports: bool = True,
        prefix: str = "WR",
    ) -> bool:
        if asset_name not in self.col_map:
            return False
        if not in_precinct(x, y, margin=0.8):
            return False
        if not self.masks.bldg_clear(x, y, bldg_clear):
            return False
        if check_road and self.masks.on_road(x, y, pad=0.45):
            return False
        if check_parking and self.masks.on_parking(x, y, pad=0.45):
            return False
        if check_sports and self.masks.on_sports(x, y, pad=0.80):
            return False
        if min_same > 0.0:
            ms2 = min_same * min_same
            for px, py in self.placed[asset_name]:
                if (x - px) ** 2 + (y - py) ** 2 < ms2:
                    return False
        if min_any > 0.0:
            ma2 = min_any * min_any
            for px, py in self.all_pts:
                if (x - px) ** 2 + (y - py) ** 2 < ma2:
                    return False

        self.counts[asset_name] += 1
        obj = bpy.data.objects.new(f"{prefix}_{asset_name}_{self.counts[asset_name]:04d}", None)
        obj.instance_type = "COLLECTION"
        obj.instance_collection = self.col_map[asset_name]
        obj.location = (x, y, z)
        obj.rotation_euler = (0.0, 0.0, rot_z)
        obj.scale = scale
        self.col.objects.link(obj)
        self.placed[asset_name].append((x, y))
        self.all_pts.append((x, y))
        return True


# =============================================================================
# 6. HERO PLAZAS, LIMESTONE SEATWALLS, MONUMENT PLINTHS & RESIDENCE HALL QUADS
# =============================================================================

def add_limestone_seatwall_rain_garden(
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    buckets: dict[str, MeshBucket],
    masks: SpatialMasks,
    fol_placer: InstancePlacer,
) -> bool:
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    if not (in_precinct(x0, y0, 1.5) and in_precinct(x1, y1, 1.5)):
        return False
    # Check dense 1.5m grid across entire seatwall footprint so no small building/kiosk can ever clip!
    nx_chk = max(2, int(math.ceil((x1 - x0) / 1.5)))
    ny_chk = max(2, int(math.ceil((y1 - y0) / 1.5)))
    for ix in range(nx_chk + 1):
        px = x0 + (x1 - x0) * (ix / nx_chk)
        for iy in range(ny_chk + 1):
            py = y0 + (y1 - y0) * (iy / ny_chk)
            if not masks.bldg_clear(px, py, 1.1) or masks.on_road(px, py, 0.6) or masks.on_parking(px, py, 0.6):
                return False

    # Flush 1.0m concrete collar apron underneath & around seatwall (zero green subgrade slivers!)
    emit_clipped_grid_rect(
        buckets["concrete_walk"], x0 - 1.0, x1 + 1.0, y0 - 1.0, y1 + 1.0,
        Z_PLAZA_BASE, step=1.8, masks=masks, avoid_rain_gardens=False, bldg_pad=0.25,
    )
    masks.paved_rects.append((x0 - 1.0, x1 + 1.0, y0 - 1.0, y1 + 1.0))

    wt = 0.46
    cop_over = 0.03
    for wx0, wx1, wy0, wy1 in (
        (x0, x1, y0, y0 + wt),
        (x0, x1, y1 - wt, y1),
        (x0, x0 + wt, y0 + wt, y1 - wt),
        (x1 - wt, x1, y0 + wt, y1 - wt),
    ):
        buckets["limestone_veneer"].add_box(wx0, wx1, wy0, wy1, Z_SUB, Z_SEATWALL_TOP - 0.075)
        buckets["limestone_coping"].add_box(
            wx0 - cop_over, wx1 + cop_over, wy0 - cop_over, wy1 + cop_over,
            Z_SEATWALL_TOP - 0.075, Z_SEATWALL_TOP,
        )
    masks.seatwall_rects.append((x0, x1, y0, y1))

    ix0, ix1 = x0 + wt, x1 - wt
    iy0, iy1 = y0 + wt, y1 - wt
    masks.rain_garden_rects.append((ix0, ix1, iy0, iy1))
    # Raised interior planting basin cleanly above surrounding plaza concrete/brick (0.030-0.034 m)
    # while still deeply recessed 41.5 cm below the +0.510 m limestone seatwall coping
    z_basin_mulch = 0.095
    z_basin_gravel = 0.102
    buckets["mulch"].add_slab_rect(ix0, ix1, iy0, iy1, z_basin_mulch)
    sw_w = min(1.3, 0.28 * min(ix1 - ix0, iy1 - iy0))
    if (ix1 - ix0) >= (iy1 - iy0):
        buckets["gravel"].add_slab_rect(ix0 + 0.4, ix1 - 0.4, cy - 0.5 * sw_w, cy + 0.5 * sw_w, z_basin_gravel)
    else:
        buckets["gravel"].add_slab_rect(cx - 0.5 * sw_w, cx + 0.5 * sw_w, iy0 + 0.4, iy1 - 0.4, z_basin_gravel)

    px0, px1 = ix0 + 0.72, ix1 - 0.72
    py0, py1 = iy0 + 0.72, iy1 - 0.72
    if px1 > px0 and py1 > py0:
        bios_assets = [
            "Bioswale_OrnamentalGrass_A",
            "Bioswale_OrnamentalGrass_B",
            "Bioswale_OrnamentalGrass_C",
            "Bioswale_Perennial_A",
            "Bioswale_Perennial_B",
            "Fern_Cluster",
        ]
        nx = max(1, int((px1 - px0) / 1.45) + 1)
        ny = max(1, int((py1 - py0) / 1.45) + 1)
        for ix in range(nx):
            for iy in range(ny):
                tx = px0 + (px1 - px0) * (ix + 0.5) / nx
                ty = py0 + (py1 - py0) * (iy + 0.5) / ny
                h = det_hash(f"wrg_{tx:.2f}_{ty:.2f}")
                asset = bios_assets[int(h * len(bios_assets)) % len(bios_assets)]
                sc = 0.85 + 0.30 * det_hash(f"wrgs_{tx:.2f}_{ty:.2f}")
                fol_placer.try_place(
                    asset, tx, ty, z_basin_mulch,
                    rot_z=h * 6.28, scale=(sc, sc, sc),
                    bldg_clear=0.80, min_same=0.85, min_any=0.65,
                    check_road=False, check_parking=False, check_sports=False, prefix="WR_Bios",
                )
    return True


def add_ceremonial_plinth(cx: float, cy: float, buckets: dict[str, MeshBucket], masks: SpatialMasks) -> bool:
    if not masks.bldg_clear(cx, cy, 2.2) or masks.on_road(cx, cy, 1.2) or masks.on_parking(cx, cy, 1.2):
        return False
    buckets["granite"].add_box(cx - 1.6, cx + 1.6, cy - 1.6, cy + 1.6, Z_SUB, 0.24)
    buckets["limestone_coping"].add_box(cx - 1.0, cx + 1.0, cy - 1.0, cy + 1.0, 0.24, 0.94)
    buckets["granite"].add_box(cx - 1.1, cx + 1.1, cy - 1.1, cy + 1.1, 0.94, 1.06)
    buckets["bronze"].add_box(cx - 0.60, cx + 0.60, cy - 1.04, cy - 0.98, 0.40, 0.82)
    buckets["bronze"].add_box(cx - 0.45, cx + 0.45, cy - 0.45, cy + 0.45, 1.06, 1.16)
    masks.seatwall_rects.append((cx - 1.8, cx + 1.8, cy - 1.8, cy + 1.8))
    return True


def build_hero_plazas_and_res_quads(
    buckets: dict[str, MeshBucket],
    masks: SpatialMasks,
    fol_placer: InstancePlacer,
    prop_placer: InstancePlacer,
) -> None:
    # -------------------------------------------------------------------------
    # A. CO-REC & BOILERMAKER AQUATIC CENTER ENTRANCE PLAZAS
    # Co-Rec: [-792.7, -692.3] x [17.5, 210.1]; Aquatic: [-838.8, -778.6] x [29.1, 131.6]
    # -------------------------------------------------------------------------
    # 1. Co-Rec South / 3rd St Entry Concourse (X[-845, -700) x Y[-20, 30]) — crisp 1.8m cells flush to curb!
    emit_clipped_grid_rect(buckets["concrete_walk"], -845.0, -700.0, -20.0, 30.0, Z_PLAZA_BASE, 1.8, masks)
    emit_clipped_grid_rect(buckets["concrete_plaza"], -835.0, -730.0, -14.0, 24.0, Z_PLAZA_INLAY - 0.001, 1.8, masks)
    emit_clipped_grid_rect(buckets["brick_herring"], -816.0, -756.0, -6.0, 18.0, Z_PLAZA_INLAY, 1.8, masks)
    emit_clipped_grid_rect(buckets["brick_soldier"], -818.0, -754.0, -6.8, -6.0, Z_PLAZA_INLAY + 0.001, 1.8, masks)
    emit_clipped_grid_rect(buckets["brick_soldier"], -818.0, -754.0, 18.0, 18.8, Z_PLAZA_INLAY + 0.001, 1.8, masks)
    masks.paved_rects.append((-845.0, -700.0, -20.0, 30.0))

    # 2. Boilermaker Aquatic Center & Co-Rec West Entry Promenade (X[-878, -836] x Y[55, 135])
    emit_clipped_grid_rect(buckets["concrete_walk"], -878.0, -836.0, 55.0, 135.0, Z_PLAZA_BASE, 1.8, masks)
    emit_clipped_grid_rect(buckets["brick_herring"], -872.0, -844.0, 72.0, 118.0, Z_PLAZA_INLAY, 1.8, masks)
    emit_clipped_grid_rect(buckets["brick_soldier"], -873.0, -843.0, 71.2, 72.0, Z_PLAZA_INLAY + 0.001, 1.8, masks)
    emit_clipped_grid_rect(buckets["brick_soldier"], -873.0, -843.0, 118.0, 118.8, Z_PLAZA_INLAY + 0.001, 1.8, masks)
    masks.paved_rects.append((-878.0, -836.0, 55.0, 135.0))

    # Tiered Bedford Limestone Seatwall Rain Gardens at Aquatic/Co-Rec West Promenade (verified wide-open!)
    add_limestone_seatwall_rain_garden(-870.0, -858.0, 74.0, 88.0, buckets, masks, fol_placer)
    add_limestone_seatwall_rain_garden(-870.0, -858.0, 102.0, 114.0, buckets, masks, fol_placer)
    add_ceremonial_plinth(-852.0, 95.0, buckets, masks)     # Co-Rec / Boilermaker Aquatic Plaza Plinth

    # -------------------------------------------------------------------------
    # B. FIRST STREET TOWERS & EARHART / SHREVE / MEREDITH RESIDENTIAL QUADS
    # -------------------------------------------------------------------------
    # 1. First Street Towers North & South Promenade Framing First St (crisp 1.8m cells flush to curb!)
    emit_clipped_grid_rect(buckets["concrete_walk"], -968.0, -876.0, -246.0, -212.0, Z_PLAZA_BASE, 1.8, masks)
    emit_clipped_grid_rect(buckets["brick_flemish"], -956.0, -888.0, -226.0, -214.0, Z_PLAZA_INLAY, 1.8, masks)
    emit_clipped_grid_rect(buckets["brick_flemish"], -956.0, -888.0, -244.0, -236.0, Z_PLAZA_INLAY, 1.8, masks)
    masks.paved_rects.append((-968.0, -876.0, -246.0, -212.0))

    add_ceremonial_plinth(-788.0, 10.0, buckets, masks)     # Co-Rec / 3rd St Entry Plinth
    add_ceremonial_plinth(-1110.0, -198.0, buckets, masks)  # Hillenbrand / Harrison Mall Plinth

    # 2. Earhart / Shreve / Meredith Connecting Residential Mall (X[-998, -775] x Y[-139, -105] & Meredith Quad)
    emit_clipped_grid_rect(buckets["turf_lush"], -1000.0, -868.0, -139.0, -105.0, Z_LAWN, 3.0, masks)
    emit_clipped_grid_rect(buckets["concrete_walk"], -996.0, -868.0, -124.0, -119.5, Z_WALK, 2.5, masks)
    emit_clipped_grid_rect(buckets["brick_soldier"], -996.0, -868.0, -124.6, -124.0, Z_WALK - 0.002, 2.5, masks)
    emit_clipped_grid_rect(buckets["brick_soldier"], -996.0, -868.0, -119.5, -118.9, Z_WALK - 0.002, 2.5, masks)
    emit_clipped_grid_rect(buckets["brick_herring"], -965.0, -940.0, -132.0, -112.0, Z_PLAZA_INLAY, 2.2, masks)
    masks.paved_rects.extend([
        (-996.0, -868.0, -124.8, -118.8),
        (-965.0, -940.0, -132.0, -112.0),
    ])

    # Meredith South / North Quad Lawn & Brick Walk
    emit_clipped_grid_rect(buckets["concrete_walk"], -868.0, -770.0, -184.0, -172.0, Z_PLAZA_BASE, 2.8, masks)
    emit_clipped_grid_rect(buckets["brick_herring"], -840.0, -800.0, -182.0, -174.0, Z_PLAZA_INLAY, 2.4, masks)
    masks.paved_rects.append((-868.0, -770.0, -184.0, -172.0))

    # -------------------------------------------------------------------------
    # C. HILLENBRAND / HARRISON / McCUTCHEON RESIDENTIAL MALL
    # Harrison: [-1144,-1074]x[-303,-217]; McCutcheon: [-1253,-1183]x[-304,-217]; Hillenbrand: [-1161,-1044]x[-137,-20]
    # -------------------------------------------------------------------------
    # Hillenbrand South / South Hall / Harrison Residential Promenade (crisp 1.8m cells!)
    emit_clipped_grid_rect(buckets["concrete_walk"], -1156.0, -1060.0, -206.0, -184.0, Z_PLAZA_BASE, 1.8, masks)
    emit_clipped_grid_rect(buckets["brick_herring"], -1136.0, -1084.0, -203.0, -189.0, Z_PLAZA_INLAY, 1.8, masks)
    emit_clipped_grid_rect(buckets["brick_soldier"], -1137.0, -1083.0, -203.8, -203.0, Z_PLAZA_INLAY + 0.001, 1.8, masks)
    emit_clipped_grid_rect(buckets["brick_soldier"], -1137.0, -1083.0, -189.0, -188.2, Z_PLAZA_INLAY + 0.001, 1.8, masks)
    masks.paved_rects.append((-1156.0, -1060.0, -206.0, -184.0))

    add_limestone_seatwall_rain_garden(-1152.0, -1138.0, -202.0, -191.0, buckets, masks, fol_placer)
    add_limestone_seatwall_rain_garden(-1082.0, -1068.0, -202.0, -191.0, buckets, masks, fol_placer)

    # -------------------------------------------------------------------------
    # D. STREET FURNITURE: WAYFINDING, BIKE BANKS, ACORN LAMPS, BENCHES, BOLLARDS
    # -------------------------------------------------------------------------
    # 1. Wayfinding Monoliths (strict >=4.6m tree-clear sightlines!)
    for mx, my, mrot in (
        (-788.0, 2.0, math.pi),        # Co-Rec South 3rd St Entry
        (-864.0, 102.0, 0.5 * math.pi),# Aquatic Center West Promenade
        (-925.0, -218.0, 0.0),         # First Street Towers Courtyard
        (-1110.0, -196.0, 0.0),        # Hillenbrand / Harrison Residential Mall
    ):
        if prop_placer.try_place("Prop_Wayfinding_Monolith", mx, my, Z_PLAZA_BASE, rot_z=mrot, bldg_clear=1.8, min_same=20.0):
            masks.monolith_pts.append((mx, my))

    # 2. Granite Bollards guarding Co-Rec, Aquatic Center & First St Plazas
    for bx in range(-816, -756, 4):
        prop_placer.try_place("Prop_Bollard_Granite", float(bx), -8.0, Z_PLAZA_BASE, bldg_clear=1.2, min_same=2.5, min_any=1.0)
    for by in range(74, 114, 5):
        prop_placer.try_place("Prop_Bollard_Granite", -873.0, float(by), Z_PLAZA_BASE, bldg_clear=1.2, min_same=2.5, min_any=1.0)
    for bx in range(-944, -906, 5):
        prop_placer.try_place("Prop_Bollard_Granite", float(bx), -217.5, Z_PLAZA_BASE, bldg_clear=1.2, min_same=2.5, min_any=1.0)

    # 3. Historic Purdue Acorn Lampposts & Pedestrian Bollard Lamps
    acorn_locs = [
        # Co-Rec South & Aquatic West
        ("Prop_Lamp_PurdueAcorn_Double", -812.0, 8.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -760.0, 8.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -812.0, -4.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -760.0, -4.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -856.0, 108.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -856.0, 80.0, 0.0),
        # First Street Towers Courtyard
        ("Prop_Lamp_PurdueAcorn_Double", -948.0, -222.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -902.0, -222.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -948.0, -238.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -902.0, -238.0, 0.0),
        # Earhart / Shreve / Meredith Quad
        ("Prop_Lamp_PurdueAcorn_Single", -984.0, -118.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Single", -952.0, -118.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Single", -920.0, -118.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Single", -888.0, -118.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Single", -838.0, -178.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Single", -802.0, -178.0, 0.0),
        # Hillenbrand / Harrison / McCutcheon Residential Mall
        ("Prop_Lamp_PurdueAcorn_Double", -1163.5, -280.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -1163.5, -256.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -1163.5, -232.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -1130.0, -196.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -1090.0, -196.0, 0.0),
    ]
    for asset, lx, ly, lrot in acorn_locs:
        z_l = Z_PLAZA_BASE if masks.on_paved(lx, ly) else Z_LAWN
        prop_placer.try_place(asset, lx, ly, z_l, rot_z=lrot, bldg_clear=1.8, min_same=6.0, min_any=1.2)

    # 4. Benches (Teak/Limestone in courtyards + Steel-Slat along walks & Co-Rec)
    benches = [
        ("Prop_Bench_Purdue_TeakLimestone", -802.0, 14.0, 0.0),
        ("Prop_Bench_Purdue_TeakLimestone", -774.0, 14.0, 0.0),
        ("Prop_Bench_Purdue_SteelSlat", -802.0, -2.0, math.pi),
        ("Prop_Bench_Purdue_SteelSlat", -774.0, -2.0, math.pi),
        ("Prop_Bench_Purdue_TeakLimestone", -936.0, -222.0, 0.0),
        ("Prop_Bench_Purdue_TeakLimestone", -914.0, -222.0, 0.0),
        ("Prop_Bench_Purdue_TeakLimestone", -936.0, -236.0, math.pi),
        ("Prop_Bench_Purdue_TeakLimestone", -914.0, -236.0, math.pi),
        ("Prop_Bench_Purdue_SteelSlat", -958.0, -127.0, 0.0),
        ("Prop_Bench_Purdue_SteelSlat", -946.0, -127.0, 0.0),
        ("Prop_Bench_Purdue_TeakLimestone", -1168.0, -268.0, 0.5 * math.pi),
        ("Prop_Bench_Purdue_TeakLimestone", -1159.0, -268.0, -0.5 * math.pi),
        ("Prop_Bench_Purdue_TeakLimestone", -1168.0, -248.0, 0.5 * math.pi),
        ("Prop_Bench_Purdue_TeakLimestone", -1159.0, -248.0, -0.5 * math.pi),
        ("Prop_Bench_Purdue_SteelSlat", -1120.0, -200.0, 0.0),
        ("Prop_Bench_Purdue_SteelSlat", -1100.0, -200.0, 0.0),
    ]
    for asset, bx, by, brot in benches:
        z_b = Z_PLAZA_INLAY if masks.on_paved(bx, by) else Z_LAWN
        prop_placer.try_place(asset, bx, by, z_b, rot_z=brot, bldg_clear=1.2, min_same=3.0, min_any=1.2)

    # 5. High-Density Purdue Bike Rack Banks at EVERY Residence Hall & Co-Rec Entry!
    bike_banks = [
        # Co-Rec South & Aquatic West (high density!)
        (-836.0, 6.0, 0.0), (-832.0, 6.0, 0.0), (-828.0, 6.0, 0.0),
        (-750.0, 6.0, 0.0), (-746.0, 6.0, 0.0),
        (-850.0, 120.0, 0.5 * math.pi), (-850.0, 124.0, 0.5 * math.pi),
        # First Street Towers E/C/W
        (-960.0, -244.0, 0.0), (-956.0, -244.0, 0.0),
        (-892.0, -244.0, 0.0), (-888.0, -244.0, 0.0),
        # Earhart & Shreve
        (-982.0, -132.0, 0.0), (-978.0, -132.0, 0.0),
        (-926.0, -110.0, 0.0), (-922.0, -110.0, 0.0),
        # Meredith
        (-852.0, -178.0, 0.0), (-848.0, -178.0, 0.0),
        # Harrison, McCutcheon & Hillenbrand
        (-1148.0, -260.0, 0.5 * math.pi), (-1148.0, -256.0, 0.5 * math.pi),
        (-1178.0, -260.0, 0.5 * math.pi), (-1178.0, -256.0, 0.5 * math.pi),
        (-1136.0, -186.0, 0.0), (-1132.0, -186.0, 0.0),
    ]
    for rx, ry, rrot in bike_banks:
        z_p = Z_PLAZA_BASE if masks.on_paved(rx, ry) else Z_LAWN
        prop_placer.try_place("Prop_BikeRack_Wave5", rx, ry, z_p, rot_z=rrot, bldg_clear=1.2, min_same=2.4, min_any=1.0)

    # 6. Code Blue Emergency Phones & Waste/Recycling Stations
    for bx, by in ((-754.0, -6.0), (-866.0, 124.0), (-904.0, -216.0), (-990.0, -124.0), (-1160.0, -220.0)):
        z_p = Z_PLAZA_BASE if masks.on_paved(bx, by) else Z_LAWN
        prop_placer.try_place("Prop_BlueLight_EmergencyPhone", bx, by, z_p, bldg_clear=1.5, min_same=45.0, min_any=1.5)

    for tx, ty, trot in (
        (-810.0, 0.0, 0.0), (-762.0, 0.0, 0.0),
        (-864.0, 96.0, 0.5 * math.pi),
        (-942.0, -229.0, 0.0), (-908.0, -229.0, 0.0),
        (-1163.5, -240.0, 0.0), (-1110.0, -190.0, 0.0),
    ):
        z_p = Z_PLAZA_BASE if masks.on_paved(tx, ty) else Z_LAWN
        prop_placer.try_place("Prop_TrashRecycling_Station", tx, ty, z_p, rot_z=trot, bldg_clear=1.2, min_same=10.0, min_any=1.2)


# =============================================================================
# 7. WEST INTRAMURAL FIELDS, HULL FIELD, TENNIS/BASKETBALL/VOLLEYBALL & RANKIN TRACK
# =============================================================================

def add_striped_field_lines(
    buckets: dict[str, MeshBucket],
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z: float,
    ring: list[tuple[float, float]],
    masks: SpatialMasks,
    is_football: bool = True,
) -> None:
    """Paint crisp white football/soccer field boundary & 10-yd lines strictly inside ring."""
    w = x1 - x0
    h = y1 - y0
    if w < 20.0 or h < 20.0:
        return
    lw = 0.22

    def emit_r(xa, xb, ya, yb):
        pts = ((xa, ya), (xb, ya), (xb, yb), (xa, yb))
        if not all(point_in_poly(p[0], p[1], ring) for p in pts):
            return
        mx, my = 0.5 * (xa + xb), 0.5 * (ya + yb)
        if in_precinct(mx, my, 0.2) and masks.bldg_clear(mx, my, 0.5) and not masks.on_road(mx, my, 0.2):
            buckets["field_paint"].add_slab_rect(xa, xb, ya, yb, z)

    # Outer boundary
    emit_r(x0, x1, y0, y0 + lw)
    emit_r(x0, x1, y1 - lw, y1)
    emit_r(x0, x0 + lw, y0, y1)
    emit_r(x1 - lw, x1, y0, y1)

    if is_football:
        # Transverse lines along longer axis
        if w >= h:
            ez = min(9.14, 0.09 * w)
            play = w - 2.0 * ez
            for k in range(11):
                xk = x0 + ez + play * (k / 10.0)
                emit_r(xk - 0.5 * lw, xk + 0.5 * lw, y0, y1)
        else:
            ez = min(9.14, 0.09 * h)
            play = h - 2.0 * ez
            for k in range(11):
                yk = y0 + ez + play * (k / 10.0)
                emit_r(x0, x1, yk - 0.5 * lw, yk + 0.5 * lw)
    else:
        # Intramural soccer / multi-sport midfield + penalty boxes
        ym = 0.5 * (y0 + y1)
        xm = 0.5 * (x0 + x1)
        if w >= h:
            emit_r(xm - 0.5 * lw, xm + 0.5 * lw, y0, y1)
            # Penalty boxes at ends
            pb_d, pb_w = min(14.0, 0.16 * w), min(32.0, 0.55 * h)
            for end_x0, end_x1 in ((x0, x0 + pb_d), (x1 - pb_d, x1)):
                emit_r(end_x0, end_x1, ym - 0.5 * pb_w, ym - 0.5 * pb_w + lw)
                emit_r(end_x0, end_x1, ym + 0.5 * pb_w - lw, ym + 0.5 * pb_w)
                ex = end_x1 if end_x0 == x0 else end_x0
                emit_r(ex - 0.5 * lw, ex + 0.5 * lw, ym - 0.5 * pb_w, ym + 0.5 * pb_w)
        else:
            emit_r(x0, x1, ym - 0.5 * lw, ym + 0.5 * lw)


def build_sports_and_intramural_fields(buckets: dict[str, MeshBucket], masks: SpatialMasks) -> dict[str, int]:
    stats = {"intramural": 0, "hull_field": 0, "tennis": 0, "basketball": 0, "volleyball": 0, "rankin": 0}

    for wid, sport, surface, bb, ring in masks.sports_polys:
        # 1. Purdue Gold Intramural Fields (id=249303043): huge striped turf complex + 4 striped fields!
        if wid == 249303043:
            emit_clipped_polygon_tris(
                buckets["turf_athletic"], ring, Z_FIELD_TURF, masks,
                avoid_roads=True, avoid_parking=True, avoid_paved=False, bldg_pad=0.35, max_sub_depth=2,
            )
            # 4 crisp full-size intramural fields neatly arranged inside [-1365, -1060] x [38, 322]
            field_boxes = [
                (-1345.0, -1240.0, 52.0, 120.0, True),
                (-1215.0, -1110.0, 52.0, 120.0, True),
                (-1345.0, -1240.0, 150.0, 218.0, False),
                (-1215.0, -1110.0, 150.0, 218.0, False),
                (-1345.0, -1240.0, 245.0, 310.0, True),
            ]
            for fx0, fx1, fy0, fy1, is_fb in field_boxes:
                add_striped_field_lines(buckets, fx0, fx1, fy0, fy1, Z_FIELD_PAINT, ring, masks, is_football=is_fb)
                stats["intramural"] += 1

        # 2. Hull Field (All-American Marching Band asphalt practice field, id=301911804)
        elif wid == 301911804:
            emit_clipped_polygon_tris(
                buckets["cycleway"], ring, Z_COURT, masks,
                avoid_roads=True, avoid_parking=True, avoid_paved=False, bldg_pad=0.30, max_sub_depth=2,
            )
            add_striped_field_lines(
                buckets, bb[0] + 4.0, bb[1] - 4.0, bb[2] + 3.0, bb[3] - 3.0,
                Z_COURT_PAINT, ring, masks, is_football=True,
            )
            stats["hull_field"] += 1

        # 3. 6 Outdoor Green Acrylic Tennis Courts near TREC
        elif sport == "tennis":
            emit_clipped_polygon_tris(
                buckets["court_green"], ring, Z_COURT, masks,
                avoid_roads=True, avoid_parking=True, avoid_paved=False, bldg_pad=0.25, max_sub_depth=1,
            )
            # Crisp white tennis court singles/doubles boundary + net & service lines
            tx0, tx1 = bb[0] + 0.6, bb[1] - 0.6
            ty0, ty1 = bb[2] + 0.6, bb[3] - 0.6
            if tx1 - tx0 >= 6.0 and ty1 - ty0 >= 12.0:
                lw = 0.09
                xm, ym = 0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1)
                for rx0, rx1, ry0, ry1 in (
                    (tx0, tx1, ty0, ty0 + lw),
                    (tx0, tx1, ty1 - lw, ty1),
                    (tx0, tx0 + lw, ty0, ty1),
                    (tx1 - lw, tx1, ty0, ty1),
                    (tx0, tx1, ym - lw, ym + lw),  # net line
                    (tx0 + 1.2, tx1 - 1.2, ym - 6.4, ym - 6.4 + lw),
                    (tx0 + 1.2, tx1 - 1.2, ym + 6.4 - lw, ym + 6.4),
                    (xm - 0.5 * lw, xm + 0.5 * lw, ym - 6.4, ym + 6.4),
                ):
                    buckets["field_paint"].add_slab_rect(rx0, rx1, ry0, ry1, Z_COURT_PAINT)
            stats["tennis"] += 1

        # 4. 2 Outdoor Asphalt Basketball Courts north of TREC
        elif sport == "basketball":
            emit_clipped_polygon_tris(
                buckets["cycleway"], ring, Z_COURT, masks,
                avoid_roads=True, avoid_parking=True, avoid_paved=False, bldg_pad=0.25, max_sub_depth=1,
            )
            bx0, bx1 = bb[0] + 0.8, bb[1] - 0.8
            by0, by1 = bb[2] + 0.8, bb[3] - 0.8
            if bx1 - bx0 >= 12.0 and by1 - by0 >= 8.0:
                lw = 0.10
                xm = 0.5 * (bx0 + bx1)
                for rx0, rx1, ry0, ry1 in (
                    (bx0, bx1, by0, by0 + lw),
                    (bx0, bx1, by1 - lw, by1),
                    (bx0, bx0 + lw, by0, by1),
                    (bx1 - lw, bx1, by0, by1),
                    (xm - 0.5 * lw, xm + 0.5 * lw, by0, by1),
                ):
                    buckets["field_paint"].add_slab_rect(rx0, rx1, ry0, ry1, Z_COURT_PAINT)
            stats["basketball"] += 1

        # 5. Beach/Sand Volleyball Courts
        elif "volleyball" in sport:
            emit_clipped_polygon_tris(
                buckets["gravel"], ring, Z_COURT - 0.004, masks,
                avoid_roads=True, avoid_parking=True, avoid_paved=False, bldg_pad=0.25, max_sub_depth=1,
            )
            stats["volleyball"] += 1

        # 6. Rankin Track & Field Complex (clipped cleanly at Y < 380!)
        elif wid == 1010001521:
            emit_clipped_polygon_tris(
                buckets["turf_athletic"], ring, Z_FIELD_TURF, masks,
                avoid_roads=True, avoid_parking=True, avoid_paved=False, bldg_pad=0.35, max_sub_depth=2,
            )
            # Red running-track south straightaway & infield stripe inside [-805, -725] x [240, 378]
            emit_clipped_grid_rect(buckets["brick_soldier"], -812.0, -798.0, 250.0, 379.0, Z_COURT, 4.0, masks)
            emit_clipped_grid_rect(buckets["brick_soldier"], -734.0, -720.0, 250.0, 379.0, Z_COURT, 4.0, masks)
            emit_clipped_grid_rect(buckets["brick_soldier"], -804.0, -728.0, 236.0, 250.0, Z_COURT, 4.0, masks)
            stats["rankin"] += 1

        # 7. Baseball / Other Turf Pitches
        else:
            emit_clipped_polygon_tris(
                buckets["turf_athletic"], ring, Z_FIELD_TURF, masks,
                avoid_roads=True, avoid_parking=True, avoid_paved=False, bldg_pad=0.35, max_sub_depth=2,
            )
            stats["intramural"] += 1

    return stats


# =============================================================================
# 8. SURVEYED OSM WALKWAYS, LANDCOVER TURF & ARBORETUM MULCH BEDS
# =============================================================================

def build_osm_walkways(osm_data: dict[str, Any], buckets: dict[str, MeshBucket], masks: SpatialMasks) -> int:
    """Build all 581 OSM walkways/cycleways/steps strictly clamped inside [X0, X1) x [Y0, Y1) (0 overhang!)."""
    count = 0
    for w in osm_data["features"]["walkways"]:
        bb = w["bbox_xy_m"]
        if bb[1] < X0 or bb[0] >= X1 or bb[3] < Y0 or bb[2] >= Y1:
            continue
        tags = w.get("tags", {})
        hw = tags.get("highway", "footway")
        if tags.get("footway") == "crossing":
            continue
        pts = w["xy_m"]
        if len(pts) < 2:
            continue

        if hw == "cycleway":
            half_w, b_key, z = 1.50, "cycleway", Z_CYCLEWAY
        elif hw == "steps":
            half_w, b_key, z = 1.35, "curb_steps", Z_WALK + 0.002
        elif hw == "path":
            half_w, b_key, z = 1.00, "concrete_plaza", Z_WALK - 0.002
        else:
            half_w, b_key, z = 1.45, "concrete_walk", Z_WALK

        for i in range(len(pts) - 1):
            clipped = clip_segment_box(
                (pts[i][0], pts[i][1]), (pts[i + 1][0], pts[i + 1][1]),
                X0 + half_w + 0.05, X1 - half_w - 0.05, Y0 + half_w + 0.05, Y1 - half_w - 0.05,
            )
            if clipped is None:
                continue
            a, b = clipped
            seg_l = math.hypot(b[0] - a[0], b[1] - a[1])
            if seg_l < 0.35:
                continue
            steps = max(1, int(math.ceil(seg_l / 6.0)))
            dx, dy = b[0] - a[0], b[1] - a[1]
            nx, ny = -dy / seg_l, dx / seg_l
            for s in range(steps):
                t0_s = s / steps
                t1_s = (s + 1) / steps
                p0 = (a[0] + dx * t0_s, a[1] + dy * t0_s)
                p1 = (a[0] + dx * t1_s, a[1] + dy * t1_s)
                mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
                if not masks.bldg_clear(mx, my, 0.22):
                    continue
                if masks.on_road(mx, my, pad=0.25) or masks.on_parking(mx, my, pad=0.20):
                    continue
                if masks.on_sports(mx, my, pad=0.15) or masks.in_rain_garden(mx, my, pad=0.25):
                    continue
                q0 = (p0[0] + nx * half_w, p0[1] + ny * half_w)
                q1 = (p0[0] - nx * half_w, p0[1] - ny * half_w)
                q2 = (p1[0] - nx * half_w, p1[1] - ny * half_w)
                q3 = (p1[0] + nx * half_w, p1[1] + ny * half_w)
                if not all(in_precinct(qx, qy, 0.01) and masks.bldg_clear(qx, qy, 0.15) for qx, qy in (q0, q1, q2, q3)):
                    continue
                buckets[b_key].add_quad((q0[0], q0[1], z), (q1[0], q1[1], z), (q2[0], q2[1], z), (q3[0], q3[1], z))
                masks.add_walk_segment(p0, p1, half_w + 0.15)
                count += 1
    return count


def build_osm_landcover_and_mulch_beds(
    osm_data: dict[str, Any],
    arb_data: dict[str, Any],
    buckets: dict[str, MeshBucket],
    masks: SpatialMasks,
    fol_placer: InstancePlacer,
) -> tuple[int, int]:
    lc_count = 0
    skip_ids = {wid for wid, _, _, _, _ in masks.sports_polys}
    for w in osm_data["features"]["landcover"]:
        if w["id"] in skip_ids:
            continue
        bb = w["bbox_xy_m"]
        if bb[1] < X0 or bb[0] >= X1 or bb[3] < Y0 or bb[2] >= Y1:
            continue
        t = w.get("tags", {})
        if t.get("building") or t.get("leisure") in ("pitch", "sports_centre"):
            continue
        kind = t.get("landuse") or t.get("leisure") or t.get("natural") or ""
        if kind not in ("grass", "park", "garden", "meadow", "grassland", "scrub", "wood"):
            continue
        b_key = "mulch" if kind == "garden" else "turf_lush"
        z = Z_MULCH_BED if kind == "garden" else Z_LAWN
        if emit_clipped_polygon_tris(
            buckets[b_key], w["xy_m"], z, masks,
            avoid_roads=True, avoid_parking=True, avoid_paved=False, bldg_pad=0.25, max_sub_depth=3,
        ) > 0:
            lc_count += 1

    bed_count = 0
    shrub_pool = ["Shrub_Deciduous_A", "Shrub_Deciduous_B", "Shrub_Deciduous_C", "Shrub_Evergreen_A", "Shrub_Evergreen_B", "Shrub_Boxwood_Hedge"]
    grass_pool = ["Bioswale_OrnamentalGrass_A", "Bioswale_OrnamentalGrass_B", "Bioswale_Perennial_A", "Bioswale_Perennial_B", "Fern_Cluster"]
    for m in arb_data.get("mass_plantings", []):
        bb = m["bbox_xy_m"]
        if bb[1] < X0 or bb[0] >= X1 or bb[3] < Y0 or bb[2] >= Y1:
            continue
        rings = m.get("rings_xy_m") or []
        if not rings:
            continue
        ring = rings[0]
        cx, cy = m["centroid_xy_m"]
        if not in_precinct(cx, cy, 0.8):
            continue
        if masks.on_paved(cx, cy) or masks.on_road(cx, cy, 0.4) or masks.on_parking(cx, cy, 0.4) or masks.on_sports(cx, cy, 0.5):
            continue
        n_t = emit_clipped_polygon_tris(
            buckets["mulch"], ring, Z_MULCH_BED, masks,
            avoid_roads=True, avoid_parking=True, avoid_paved=True, bldg_pad=0.30, max_sub_depth=2,
        )
        if n_t == 0:
            continue
        bed_count += 1
        fam = (m.get("foliage_family") or "").lower()
        pool = grass_pool if ("herb" in fam or "grass" in fam) else shrub_pool
        area_m2 = float(m.get("area_sqft", 80.0)) * 0.0929
        n_plants = min(4, max(1, int(area_m2 / 14.0)))
        for k in range(n_plants):
            h = det_hash(f"wbed_{m['objectid']}_{k}")
            ang = h * 6.283185
            rad = 0.0 if k == 0 else min(2.2, 0.45 * math.sqrt(area_m2)) * det_hash(f"wbedr_{m['objectid']}_{k}")
            px = cx + rad * math.cos(ang)
            py = cy + rad * math.sin(ang)
            if not point_in_poly(px, py, ring):
                px, py = cx, cy
            if masks.on_paved(px, py) or masks.near_seatwall(px, py, 0.70):
                continue
            asset = pool[int(h * len(pool)) % len(pool)]
            sc = 0.78 + 0.34 * det_hash(f"wbeds_{m['objectid']}_{k}")
            fol_placer.try_place(
                asset, px, py, Z_MULCH_BED,
                rot_z=h * 6.28, scale=(sc, sc, sc),
                bldg_clear=0.80, min_same=1.5, min_any=1.1, prefix="WR_BedPlant",
            )
    return lc_count, bed_count


# =============================================================================
# 9. MULTI-LOD PURDUE ARBORETUM VEGETATION & OSM PROPS
# =============================================================================

def choose_tree_asset(plant: dict[str, Any], lod: str) -> str:
    genus = (plant.get("genus") or "").lower()
    fam = (plant.get("foliage_family") or "").lower()
    oid = int(plant.get("objectid") or 0)
    var = "A" if (oid % 2 == 0) else "B"

    if "platanus" in genus:
        base = "Tree_Sycamore"
    elif "ulmus" in genus:
        base = "Tree_Elm"
    elif "quercus" in genus:
        base = f"Tree_Oak_Red_{var}"
    elif "acer" in genus:
        base = f"Tree_Maple_Sugar_{var}"
    elif "gleditsia" in genus:
        base = f"Tree_HoneyLocust_{var}"
    elif "ginkgo" in genus:
        base = "Tree_Ginkgo"
    elif "malus" in genus:
        base = "Tree_Crabapple"
    elif "cercis" in genus:
        base = "Tree_Redbud"
    elif "amelanchier" in genus or "cornus" in genus:
        base = "Tree_Serviceberry"
    elif "pinus" in genus:
        base = "Tree_Pine_White"
    elif "picea" in genus:
        base = "Tree_Spruce_Norway"
    elif "thuja" in genus or "juniperus" in genus:
        base = "Tree_Arborvitae"
    elif "conifer" in fam:
        base = ("Tree_Pine_White", "Tree_Spruce_Norway", "Tree_Arborvitae")[oid % 3]
    elif "ornamental" in fam:
        base = ("Tree_Crabapple", "Tree_Redbud", "Tree_Serviceberry")[oid % 3]
    elif "feather" in fam:
        base = (f"Tree_HoneyLocust_{var}", "Tree_Ginkgo")[oid % 2]
    else:
        base = (f"Tree_Oak_Red_{var}", f"Tree_Maple_Sugar_{var}", "Tree_Sycamore", "Tree_Elm")[oid % 4]
    return f"{base}_{lod}"


def populate_arboretum_plants(arb_data: dict[str, Any], masks: SpatialMasks, fol_placer: InstancePlacer) -> dict[str, int]:
    stats = {"LOD0": 0, "LOD1": 0, "LOD2": 0, "shrubs": 0, "grates": 0, "mulch_rings": 0}
    shrub_pool = ["Shrub_Deciduous_A", "Shrub_Deciduous_B", "Shrub_Deciduous_C", "Shrub_Evergreen_A", "Shrub_Evergreen_B"]

    for p in arb_data.get("plants", []):
        x, y = float(p["xy_m"][0]), float(p["xy_m"][1])
        if not in_precinct(x, y, margin=0.9):
            continue
        if masks.near_seatwall(x, y, 0.75) or masks.near_monolith(x, y, 4.6):
            continue
        # Keep First St Towers medallion & Co-Rec main brick entry crisp and clear
        if -946.0 <= x <= -904.0 and -240.0 <= y <= -218.0:
            continue
        if -806.0 <= x <= -766.0 and -4.0 <= y <= 18.0:
            continue

        habit = (p.get("habit") or "Tree").lower()
        fam = (p.get("foliage_family") or "").lower()
        h_hash = det_hash(f"warb_{p['objectid']}")
        rot_z = h_hash * 6.283185

        if ("shrub" in habit and "tree" not in habit) or "shrub" in fam:
            if masks.on_paved(x, y):
                continue
            asset = shrub_pool[int(p["objectid"]) % len(shrub_pool)]
            sc = 0.80 + 0.35 * det_hash(f"warbs_{p['objectid']}")
            if fol_placer.try_place(
                asset, x, y, Z_LAWN, rot_z=rot_z, scale=(sc, sc, sc),
                bldg_clear=0.85, min_same=1.4, min_any=1.0, prefix="WR_ArbShrub",
            ):
                stats["shrubs"] += 1
            continue

        # 3-Tier LOD per brief:
        # LOD0: Co-Rec / Aquatic / First St Towers / Earhart / Shreve hero plazas
        # LOD2: far-west McCormick Rd edge (X < -1280)
        # LOD1: active residential campus
        if x < -1280.0:
            lod = "LOD2"
        elif (-1010.0 <= x <= -700.0 and -270.0 <= y <= 160.0):
            lod = "LOD0"
        else:
            lod = "LOD1"

        asset = choose_tree_asset(p, lod)
        h_m = float(p.get("height_m") or 0.0)
        nom_h = 7.0 if ("Crabapple" in asset or "Redbud" in asset or "Serviceberry" in asset or "Arborvitae" in asset) else 15.0
        sc = max(0.62, min(1.25, h_m / nom_h)) if h_m > 2.5 else (0.78 + 0.34 * det_hash(f"warbt_{p['objectid']}"))

        is_fully_paved = masks.all_four_grate_corners_paved(x, y, half=0.78)
        z_tree = Z_PLAZA_BASE if is_fully_paved else Z_LAWN

        if fol_placer.try_place(
            asset, x, y, z_tree, rot_z=rot_z, scale=(sc, sc, sc),
            bldg_clear=1.85, min_same=2.4, min_any=2.0, prefix="WR_Tree",
        ):
            stats[lod] += 1
            if is_fully_paved:
                if fol_placer.try_place(
                    "Tree_Grate_CastIron", x, y, Z_PLAZA_BASE + 0.002,
                    rot_z=0.0, bldg_clear=1.60, min_same=1.5, min_any=0.0,
                    check_road=False, check_parking=False, check_sports=False, prefix="WR_Base",
                ):
                    stats["grates"] += 1
            elif not masks.on_paved(x, y):
                if fol_placer.try_place(
                    "Tree_MulchRing", x, y, Z_LAWN + 0.002,
                    rot_z=rot_z, bldg_clear=1.60, min_same=1.5, min_any=0.0,
                    check_road=False, check_parking=False, check_sports=False, prefix="WR_Base",
                ):
                    stats["mulch_rings"] += 1
    return stats


def populate_osm_props(osm_data: dict[str, Any], masks: SpatialMasks, prop_placer: InstancePlacer) -> int:
    placed = 0
    for pt in osm_data["features"].get("points", []):
        x, y = float(pt["xy_m"][0]), float(pt["xy_m"][1])
        if not in_precinct(x, y, 0.9):
            continue
        t = pt.get("tags", {})
        z_p = Z_PLAZA_BASE if masks.on_paved(x, y) else Z_LAWN
        if t.get("amenity") == "bench":
            if prop_placer.try_place("Prop_Bench_Purdue_SteelSlat", x, y, z_p, bldg_clear=1.0, min_same=3.5, min_any=1.2):
                placed += 1
        elif t.get("amenity") == "bicycle_parking":
            if prop_placer.try_place("Prop_BikeRack_UShape", x, y, z_p, bldg_clear=1.0, min_same=2.5, min_any=1.0):
                placed += 1
        elif t.get("amenity") in ("waste_basket", "recycling"):
            if prop_placer.try_place("Prop_TrashRecycling_Station", x, y, z_p, bldg_clear=1.0, min_same=8.0, min_any=1.2):
                placed += 1
        elif t.get("barrier") == "bollard":
            if prop_placer.try_place("Prop_Bollard_BlackSteel", x, y, z_p, bldg_clear=0.85, min_same=1.4, min_any=0.8):
                placed += 1
        elif t.get("highway") == "street_lamp" and masks.on_paved(x, y):
            if prop_placer.try_place("Prop_Lamp_Pedestrian_Bollard", x, y, z_p, bldg_clear=1.2, min_same=8.0, min_any=1.2):
                placed += 1
    return placed


# =============================================================================
# 10. MAIN BUILD PIPELINE
# =============================================================================

def main() -> None:
    log("Starting Wave 3 Precinct #4 build: precinct_west_res_corec")
    osm = json.loads(OSM_PATH.read_text(encoding="utf-8"))
    arb = json.loads(ARB_PATH.read_text(encoding="utf-8"))
    mask = json.loads(MASK_PATH.read_text(encoding="utf-8"))

    masks = SpatialMasks(mask, osm)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    mats, fol, props = link_libraries()
    log(f"Linked {len(mats)} materials, {len(fol)} foliage assets, {len(props)} prop collections.")

    root_col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(root_col)

    fol_placer = InstancePlacer(root_col, fol, masks, "WR_Foliage_Instances")
    prop_placer = InstancePlacer(root_col, props, masks, "WR_Props_Instances")

    buckets: dict[str, MeshBucket] = {
        "concrete_walk": MeshBucket("WR_Concrete_Promenades_Walks", "Mat_Concrete_Sidewalk_Sawcut_5ft"),
        "concrete_plaza": MeshBucket("WR_Concrete_Plazas_ExposedAgg", "Mat_Concrete_Plaza_ExposedAgg"),
        "curb_steps": MeshBucket("WR_Concrete_Steps_Curbs", "Mat_Concrete_Curb_Weathered"),
        "brick_herring": MeshBucket("WR_Brick_Plazas_Herringbone", "Mat_Brick_Purdue_Herringbone"),
        "brick_flemish": MeshBucket("WR_Brick_Courtyard_Flemish", "Mat_Brick_Purdue_FlemishBond"),
        "brick_soldier": MeshBucket("WR_Brick_Soldier_Borders", "Mat_Brick_Purdue_SoldierBorder"),
        "limestone_veneer": MeshBucket("WR_Seatwalls_Limestone_Veneer", "Mat_Limestone_Bedford_SplitFace"),
        "limestone_coping": MeshBucket("WR_Seatwalls_Limestone_Coping", "Mat_Limestone_Bedford_Dressed"),
        "granite": MeshBucket("WR_Granite_Plinths_Borders", "Mat_Granite_Plaza_Dark"),
        "bronze": MeshBucket("WR_Bronze_Plaza_Plaques", "Mat_Metal_Bronze_Plaque"),
        "turf_lush": MeshBucket("WR_Turf_Residential_Quads", "Mat_Turf_Midwest_Lush"),
        "turf_athletic": MeshBucket("WR_Turf_Intramural_Fields", "Mat_Turf_Athletic_Striped"),
        "field_paint": MeshBucket("WR_Intramural_Court_Markings", "Mat_Paint_White_Thermoplastic"),
        "court_green": MeshBucket("WR_Tennis_Courts_Acrylic", "Mat_Paint_BikeLane_Green"),
        "mulch": MeshBucket("WR_Mulch_Foundation_Beds", "Mat_Mulch_Hardwood_Dark"),
        "gravel": MeshBucket("WR_Bioswale_Sand_Gravel", "Mat_Gravel_RiverStone_Bioswale"),
        "cycleway": MeshBucket("WR_Asphalt_Cycleways_Courts", "Mat_Asphalt_CycleTrack_Smooth"),
    }

    build_hero_plazas_and_res_quads(buckets, masks, fol_placer, prop_placer)
    sports_stats = build_sports_and_intramural_fields(buckets, masks)
    n_walk_segs = build_osm_walkways(osm, buckets, masks)
    n_lc, n_beds = build_osm_landcover_and_mulch_beds(osm, arb, buckets, masks, fol_placer)
    arb_stats = populate_arboretum_plants(arb, masks, fol_placer)
    n_osm_props = populate_osm_props(osm, masks, prop_placer)

    log(f"Sports built: {sports_stats} | walks={n_walk_segs}, turf={n_lc}, mulch_beds={n_beds}, osm_props={n_osm_props}")
    log(f"Arboretum stats: {arb_stats}")

    total_faces = 0
    for b in buckets.values():
        b.build_object(root_col, mats)
        fc = b.face_count()
        total_faces += fc
        log(f"  Mesh {b.name:<34s}: {fc:7,d} faces ({b.mat_name})")

    tot_fol = sum(fol_placer.counts.values())
    tot_prp = sum(prop_placer.counts.values())
    log(f"TOTAL STATIC FACES: {total_faces:,d} (budget <= 150,000) | FOLIAGE INSTANCES: {tot_fol:,d} | PROP INSTANCES: {tot_prp:,d}")

    enforce_relative_links()
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True, relative_remap=False)
    log(f"Saved: {OUT_BLEND} ({OUT_BLEND.stat().st_size:,d} bytes)")


# =============================================================================
# 11. 8-VIEW CYCLES OPTIX CONTEXTUAL AUDIT RENDERER (PREVIEW-ONLY)
# =============================================================================

def _link_preview_collection(scene: bpy.types.Scene, blend_path: Path, col_name: str, inst_name: str, loc=(0.0, 0.0, 0.0)) -> bool:
    if not blend_path.is_file():
        return False
    with bpy.data.libraries.load(str(blend_path), link=True) as (src, dst):
        if col_name not in src.collections:
            return False
        dst.collections = [col_name]
    if dst.collections and dst.collections[0]:
        ob = bpy.data.objects.new(inst_name, None)
        ob.instance_type = "COLLECTION"
        ob.instance_collection = dst.collections[0]
        ob.location = loc
        scene.collection.objects.link(ob)
        return True
    return False


def render_audit() -> None:
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    log("Building preview-only contextual scene for 8 Cycles OPTIX renders...")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons.get("cycles")
    use_gpu = False
    if prefs:
        cp = prefs.preferences
        for dt in ("OPTIX", "CUDA"):
            try:
                cp.compute_device_type = dt
                cp.get_devices()
                devs = [d for d in cp.devices if d.type == dt]
                if devs:
                    for d in cp.devices:
                        d.use = (d.type == dt)
                    use_gpu = True
                    log(f"Cycles GPU enabled: {dt}")
                    break
            except Exception:
                pass
    scene.cycles.device = "GPU" if use_gpu else "CPU"
    scene.cycles.samples = 56
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transparent_max_bounces = 24
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 960
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -1.65

    world = bpy.data.worlds.new("WestResCoRec_Sky")
    nt = world.node_tree
    nt.nodes.clear()
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(146.0)
    sky.altitude = 188.0
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.32
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = world

    # Link exact saved precinct + terrain + Wave 1 roads & parking
    _link_preview_collection(scene, OUT_BLEND, COLLECTION_NAME, "Preview_Precinct_West_Res_CoRec")
    _link_preview_collection(scene, MODULAR / "site" / "terrain" / "campus_terrain.blend", "Terrain_Campus_Wabash", "Preview_Terrain")
    _link_preview_collection(scene, MODULAR / "site" / "roads" / "roads_west_south.blend", "Roads_West_South", "Preview_Roads_West")
    _link_preview_collection(scene, MODULAR / "site" / "roads" / "roads_mitch_daniels_state.blend", "Roads_Mitch_Daniels_State", "Preview_Roads_State")
    _link_preview_collection(scene, MODULAR / "site" / "roads" / "roads_stadium_northwestern.blend", "Roads_Stadium_Northwestern", "Preview_Roads_Stadium")
    _link_preview_collection(scene, MODULAR / "site" / "roads" / "roads_parking_service.blend", "Roads_Parking_Service", "Preview_Roads_Parking")

    # Link real 3D Purdue West Res & Co-Rec buildings
    mask = json.loads(MASK_PATH.read_text(encoding="utf-8"))
    hero_ids = {
        "massing_france_a_c_rdova_recreational_sports_center_ae69df0",
        "morgan_j_burke_boilermaker_aquatic_center",
        "massing_turf_recreation_exercise_center_9622f45",
        "massing_earhart_hall_0f14209",
        "massing_shreve_hall_06d270a",
        "massing_meredith_hall_4bb4188",
        "massing_meredith_hall_south_ffbc444",
        "massing_first_street_towers_east_fste_c9b22d3",
        "massing_first_street_towers_central_fstc_929924d",
        "massing_first_street_towers_west_fstw_b6c3bbe",
        "massing_hillenbrand_hall_a71e418",
        "benjamin_harrison_hall",
        "mccutcheon_hall",
        "south_hall",
    }
    linked_bldgs = 0
    for b in mask.get("buildings", []):
        if b["id"] not in hero_ids:
            continue
        f_rel = b.get("file")
        col_n = b.get("collection")
        if not f_rel or not col_n:
            continue
        orig = b.get("placement_origin_xy_m")
        loc = (float(orig[0]), float(orig[1]), 0.0) if orig else (0.0, 0.0, 0.0)
        if _link_preview_collection(scene, MODULAR / f_rel, col_n, f"Preview_Bldg_{b['id']}", loc=loc):
            linked_bldgs += 1
    log(f"Linked {linked_bldgs} real 3D West Res & Co-Rec buildings into preview scene.")

    cam_d = bpy.data.cameras.new("_AuditCam")
    cam_o = bpy.data.objects.new("_AuditCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    def shot(fname: str, loc, target, lens=30.0, ortho_scale=None, res=(1600, 960), samples=56):
        scene.render.resolution_x, scene.render.resolution_y = res
        scene.cycles.samples = samples
        cam_o.location = Vector(loc)
        cam_o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        if ortho_scale is not None:
            cam_o.data.type = "ORTHO"
            cam_o.data.ortho_scale = ortho_scale
            cam_o.data.clip_end = 4000.0
        else:
            cam_o.data.type = "PERSP"
            cam_o.data.lens = lens
            cam_o.data.clip_start = 0.1
            cam_o.data.clip_end = 3000.0
        out_p = AUDIT_DIR / fname
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        log(f"Rendered: {fname}")

    # 1. Top-down precinct orthophoto (exact X[-1500, -700), Y[-370, 380))
    shot(
        "01_topdown_west_res_corec_ortho.png",
        loc=(-1100.0, 5.0, 1100.0),
        target=(-1100.0, 5.0, 0.0),
        ortho_scale=880.0,
        res=(1920, 1680),
        samples=36,
    )

    # 2. Eye-level: Co-Rec & Boilermaker Aquatic Center West Brick Concourse (limestone seatwalls, plinth, bike racks, Aquatic & Co-Rec backdrop)
    shot(
        "02_eyelevel_corec_aquatic_plaza.png",
        loc=(-852.0, 56.0, 3.2),
        target=(-856.0, 108.0, 3.6),
        lens=26.0,
    )

    # 3. Eye-level: First Street Towers & Earhart Promenade (brick walk, Wayfinding Monolith, granite bollards, RRFB crosswalk)
    shot(
        "03_eyelevel_first_street_towers_quad.png",
        loc=(-916.0, -208.0, 2.8),
        target=(-928.0, -245.0, 4.0),
        lens=28.0,
    )

    # 4. Eye-level: Hillenbrand / South Hall / Harrison Residential Mall (brick promenade, twin limestone rain gardens, plinth, acorn lamps, benches)
    shot(
        "04_eyelevel_hillenbrand_harrison_mall.png",
        loc=(-1158.0, -196.0, 2.8),
        target=(-1095.0, -196.0, 3.2),
        lens=28.0,
    )

    # 5. Elevated Oblique: West Intramural Turf Fields, Hull Field, 6 Green Tennis Courts & TREC / Co-Rec backdrop
    shot(
        "05_oblique_intramural_fields_trec_courts.png",
        loc=(-1070.0, 190.0, 38.0),
        target=(-960.0, 95.0, 0.0),
        lens=26.0,
    )

    # 6. Elevated Oblique: Purdue Gold Intramural Striped Turf Fields (5 full-size striped fields & west campus tree edge)
    shot(
        "06_oblique_gold_intramural_fields.png",
        loc=(-1395.0, 185.0, 46.0),
        target=(-1200.0, 130.0, 0.0),
        lens=26.0,
    )

    # 7. Close-up: Boilermaker Aquatic / Co-Rec Bedford limestone seatwall rain garden, monument plinth, brick/concrete joint & bike racks
    shot(
        "07_closeup_corec_seatwall_bikeracks.png",
        loc=(-846.0, 74.0, 2.2),
        target=(-862.0, 88.0, 1.0),
        lens=32.0,
        samples=64,
    )

    # 8. Close-up: First Street Towers brick promenade, granite bollards, teak-limestone bench & RRFB crosswalk
    shot(
        "08_closeup_res_quad_medallion_acorn_bench.png",
        loc=(-944.0, -215.0, 2.1),
        target=(-925.0, -230.0, 1.2),
        lens=34.0,
        samples=64,
    )

    log("All 8 precinct_west_res_corec audit renders complete.")


if __name__ == "__main__":
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render-only" not in extra:
        main()
    if "--render-audit" in extra or "--render-only" in extra:
        render_audit()
