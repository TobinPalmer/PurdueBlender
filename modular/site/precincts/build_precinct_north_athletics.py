#!/usr/bin/env python3
"""Build Wave 3 Precinct #1: modular/site/precincts/precinct_north_athletics.blend

Exact non-overlapping bounds: X in [-700.0, 280.0), Y in [380.0, 1200.0)
Exported collection: Precinct_North_Athletics

Ground-truth Purdue North Athletics & Cary Quadrangle landscape program:
  1. Ross-Ade Stadium, Mackey Arena, Lambert Fieldhouse & Brees Center Plazas:
     - Broad game-day broom-finished concrete concourses & exposed-aggregate plazas
       framed by Purdue red clay herringbone brick carpets & soldier-course borders
     - John Wooden Plaza (Mackey North) & Ross-Ade South Concourse with tiered 18-24"
       Indiana Bedford limestone seatwalls (+0.51m coping), flush concrete collar aprons
       (zero green slivers!), sunken planted rain-garden beds, ceremonial athletic
       monument plinths, and rhythmic granite crowd-control bollards
  2. Cary Quadrangle Historic Courtyards (Spitzer Court):
     - Manicured Midwest turf quadrangle, formal brick-bordered concrete cross-walks,
       central octagonal brick/limestone plaza medallion, dark-mulch foundation beds,
       historic Purdue acorn lampposts, and teak/limestone benches
  3. Outdoor Football Practice Fields & Tailgating Lawns:
     - All 3 outdoor OSM leisure=pitch fields striped with Mat_Turf_Athletic_Striped
       + crisp white 10-yard-line / sideline / endzone football markings
     - Full surveyed OSM grass/park/tailgating parcels strictly cleared of buildings,
       Wave 1 roads, and Wave 1 surface parking lots (roads_parking_service_curbs.json)
  4. Surveyed OSM Walkways, Cycleways & Steps (641 ways clipped to exact bounds)
  5. 100% Linked Multi-LOD Purdue Arboretum Vegetation (campus_foliage_library.blend):
     - LOD0 hero specimens around Mackey/Ross-Ade/Lambert/Cary Quad, LOD1 active core,
       LOD2 far-north residential edge (Y > 950 / X > 50); >=1.80m building clearance;
       cast-iron grates only where fully paved, mulch rings in turf; zero orphan shrubs
       on bare concrete/brick; >=4.5m tree-clear sightlines around wayfinding monoliths
  6. 100% Linked Purdue Street Furniture (campus_props_library.blend):
     - Acorn single/double lampposts, pedestrian light bollards, teak/limestone &
       steel-slat benches, bike racks, Code Blue towers, waste/recycling stations,
       granite & black-steel crowd-control bollards, wayfinding monoliths

All materials, foliage & props strictly linked via forward-slash //../libraries/...
with relative_remap=False and zero local duplicates.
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

OUT_BLEND = MODULAR / "site" / "precincts" / "precinct_north_athletics.blend"
AUDIT_DIR = ROOT / "audit" / "site" / "precinct_north_athletics"

PRECINCT_ID = "precinct_north_athletics"
COLLECTION_NAME = "Precinct_North_Athletics"

# Exact half-open precinct bounds (README Section 3.1)
X0, X1 = -700.0, 280.0
Y0, Y1 = 380.0, 1200.0

# Z-stack invariants (README Section 3.2, flush above Z=-0.020m terrain subgrade)
Z_SUB = -0.025
Z_BIOSWALE_BED = 0.006
Z_LAWN = 0.015
Z_FIELD_PAINT = 0.021
Z_MULCH_BED = 0.022
Z_CYCLEWAY = 0.026
Z_PLAZA_BASE = 0.030
Z_WALK = 0.031
Z_PLAZA_INLAY = 0.033
Z_CURB = 0.150
Z_SEATWALL_TOP = 0.510


# =============================================================================
# 1. 2D GEOMETRY & CLIPPING UTILITIES
# =============================================================================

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


def bboxes_overlap(a: tuple[float, float, float, float], b: tuple[float, float, float, float], pad: float = 0.0) -> bool:
    return not (a[1] + pad < b[0] or a[0] - pad > b[1] or a[3] + pad < b[2] or a[2] - pad > b[3])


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
# 2. SPATIAL EXCLUSION MASKS (BUILDINGS, WAVE 1 ROADS, WAVE 1 PARKING LOTS, PITCHES)
# =============================================================================

class SpatialMasks:
    """Fast spatial masks for buildings, Wave 1 roads, Wave 1 surface parking lots, and pitches."""

    def __init__(self, mask_data: dict[str, Any], osm_data: dict[str, Any]):
        self.cell = 45.0
        # 1. Buildings overlapping precinct (+15m margin)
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

        # 2. Road exclusion polylines (OSM roads + Roundabout 01 at (15.63, 814.55))
        self.road_grid: dict[tuple[int, int], list[tuple[tuple[float, float, float, float], list[Any], float]]] = defaultdict(list)
        road_count = 0
        for r in osm_data["features"]["roads"]:
            bb = r["bbox_xy_m"]
            if bb[1] < X0 - 15 or bb[0] > X1 + 15 or bb[3] < Y0 - 15 or bb[2] > Y1 + 15:
                continue
            hw = r["tags"].get("highway", "service")
            name = (r["tags"].get("name") or "").lower()
            if "northwestern" in name:
                half_w = 8.4
            elif "stadium" in name and "mall" not in name:
                half_w = 6.2
            elif hw in ("primary", "secondary"):
                half_w = 7.4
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

        # 3. Wave 1 Surface Parking Lots (from roads_parking_service_curbs.json + OSM fallback)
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
        else:
            for p in osm_data["features"]["parking"]:
                if p["tags"].get("building") or p["tags"].get("parking") in ("multi-storey", "underground", "rooftop"):
                    continue
                ring = clean_ring(p["xy_m"])
                if len(ring) < 3:
                    continue
                bb = poly_bbox(ring)
                if bb[1] >= X0 - 10 and bb[0] <= X1 + 10 and bb[3] >= Y0 - 10 and bb[2] <= Y1 + 10:
                    self.parking_polys.append((bb, ring))

        # 4. Athletic Practice Fields (outdoor pitches — keep trees/shrubs/walks off playing turf!)
        self.pitch_polys: list[tuple[int, tuple[float, float, float, float], list[tuple[float, float]]]] = []
        for w in osm_data["features"]["landcover"]:
            if w["id"] in (195521214, 195521219, 264504229):
                ring = ensure_ccw(clean_ring(w["xy_m"]))
                if len(ring) >= 3:
                    self.pitch_polys.append((w["id"], poly_bbox(ring), ring))

        # 5. Track hero paved plazas, rain gardens, and wayfinding sightline zones populated during build
        self.paved_rects: list[tuple[float, float, float, float]] = []
        self.paved_polys: list[tuple[tuple[float, float, float, float], list[tuple[float, float]]]] = []
        self.rain_garden_rects: list[tuple[float, float, float, float]] = []
        self.seatwall_rects: list[tuple[float, float, float, float]] = []
        self.monolith_pts: list[tuple[float, float]] = []
        self.walk_grid: dict[tuple[int, int], list[tuple[tuple[float, float], tuple[float, float], float]]] = defaultdict(list)

        log(
            f"SpatialMasks loaded: {len(self.buildings)} buildings, {road_count} roads, "
            f"{len(self.parking_polys)} Wave-1 parking lots, {len(self.pitch_polys)} outdoor pitches."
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
        # Roundabout 01 at (15.63, 814.55) inscribed radius ~13.0m
        if (x - 15.63) ** 2 + (y - 814.55) ** 2 <= (13.6 + pad) ** 2:
            return True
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

    def on_pitch(self, x: float, y: float, pad: float = 0.0) -> bool:
        for _, bb, ring in self.pitch_polys:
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
        x_lo = min(p0[0], p1[0]) - hw - 1.0
        x_hi = max(p0[0], p1[0]) + hw + 1.0
        y_lo = min(p0[1], p1[1]) - hw - 1.0
        y_hi = max(p0[1], p1[1]) + hw + 1.0
        for gx in range(math.floor(x_lo / self.cell), math.floor(x_hi / self.cell) + 1):
            for gy in range(math.floor(y_lo / self.cell), math.floor(y_hi / self.cell) + 1):
                self.walk_grid[(gx, gy)].append(item)

    def on_paved(self, x: float, y: float) -> bool:
        if self.in_rain_garden(x, y, pad=0.15):
            return False
        for rx0, rx1, ry0, ry1 in self.paved_rects:
            if rx0 <= x <= rx1 and ry0 <= y <= ry1:
                return True
        for bb, ring in self.paved_polys:
            if bb[0] <= x <= bb[1] and bb[2] <= y <= bb[3] and point_in_poly(x, y, ring):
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
# 3. MERGED MESH BUCKET & SOLID HARDSCAPE PRIMITIVES
# =============================================================================

class MeshBucket:
    def __init__(self, name: str, mat_name: str):
        self.name = name
        self.mat_name = mat_name
        self.verts: list[tuple[float, float, float]] = []
        self.faces: list[tuple[int, ...]] = []

    def face_count(self) -> int:
        return len(self.faces)

    def add_tri(self, p0, p1, p2) -> None:
        i = len(self.verts)
        self.verts.extend((p0, p1, p2))
        self.faces.append((i, i + 1, i + 2))

    def add_quad(self, p0, p1, p2, p3) -> None:
        i = len(self.verts)
        self.verts.extend((p0, p1, p2, p3))
        self.faces.append((i, i + 1, i + 2, i + 3))

    def add_box(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:
        """Watertight solid rectangular prism (5 visible faces; top + 4 sides)."""
        b0 = (x0, y0, z0); b1 = (x1, y0, z0); b2 = (x1, y1, z0); b3 = (x0, y1, z0)
        t0 = (x0, y0, z1); t1 = (x1, y0, z1); t2 = (x1, y1, z1); t3 = (x0, y1, z1)
        self.add_quad(t0, t1, t2, t3)
        self.add_quad(b0, b1, t1, t0)
        self.add_quad(b1, b2, t2, t1)
        self.add_quad(b2, b3, t3, t2)
        self.add_quad(b3, b0, t0, t3)

    def add_slab_rect(self, x0: float, x1: float, y0: float, y1: float, z: float) -> None:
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
    bldg_pad: float = 0.20,
) -> int:
    """Emit crisp grid cells inside [rx0, rx1] x [ry0, ry1] strictly clipped to precinct & clear of exclusions."""
    gx0 = max(X0, rx0)
    gx1 = min(X1 - 0.01, rx1)
    gy0 = max(Y0, ry0)
    gy1 = min(Y1 - 0.01, ry1)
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
            if not masks.bldg_clear(mx, my, bldg_pad):
                continue
            if avoid_roads and masks.on_road(mx, my, pad=0.10):
                continue
            if avoid_parking and masks.on_parking(mx, my, pad=0.10):
                continue
            if avoid_rain_gardens and masks.in_rain_garden(mx, my, pad=0.0):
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
    bldg_pad: float = 0.20,
    max_sub_depth: int = 3,
) -> int:
    """Clip polygon to precinct box, tessellate, and recursively exclude buildings/roads/parking/paved."""
    clipped = ensure_ccw(clean_ring(clip_polygon_box(raw_ring, X0, X1 - 0.01, Y0, Y1 - 0.01)))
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
# 4. LINKED LIBRARIES (STRICT //../libraries/... RELATIVE LINKS)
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
    "Mat_Soil_Bioswale_Damp",
    "Mat_Gravel_RiverStone_Bioswale",
    "Mat_Asphalt_CycleTrack_Smooth",
    "Mat_Paint_White_Thermoplastic",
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
# 5. INSTANCE PLACER (STRICT BOUNDS, CLEARANCE & DEDUPLICATION)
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
        check_pitch: bool = True,
        prefix: str = "NA",
    ) -> bool:
        if asset_name not in self.col_map:
            return False
        if not in_precinct(x, y, margin=0.6):
            return False
        if not self.masks.bldg_clear(x, y, bldg_clear):
            return False
        if check_road and self.masks.on_road(x, y, pad=0.45):
            return False
        if check_parking and self.masks.on_parking(x, y, pad=0.45):
            return False
        if check_pitch and self.masks.on_pitch(x, y, pad=0.80):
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
# 6. HERO ATHLETIC PLAZAS, LIMESTONE SEATWALLS, MONUMENT PLINTHS & CARY QUAD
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
    """Build a tiered Indiana Bedford limestone seatwall (+0.51m coping) enclosing a sunken planted rain garden,
    framed by a flush 1.0m concrete collar apron so ZERO green subgrade slivers appear!
    """
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    if not (in_precinct(x0, y0, 1.5) and in_precinct(x1, y1, 1.5)):
        return False
    # Check outer perimeter clear of buildings, roads, parking
    for px, py in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (cx, cy)):
        if not masks.bldg_clear(px, py, 1.2) or masks.on_road(px, py, 0.6) or masks.on_parking(px, py, 0.6):
            return False

    # 1. Flush concrete collar apron extending 1.0m around outer perimeter (eliminates any green slivers!)
    emit_clipped_grid_rect(
        buckets["concrete_walk"], x0 - 1.0, x1 + 1.0, y0 - 1.0, y1 + 1.0,
        Z_PLAZA_BASE, step=1.8, masks=masks, avoid_rain_gardens=False, bldg_pad=0.25,
    )
    masks.paved_rects.append((x0 - 1.0, x1 + 1.0, y0 - 1.0, y1 + 1.0))

    # 2. 4-sided tiered Indiana Bedford limestone seatwall (wall thickness 0.46m, veneer Z=-0.025..0.44m, coping 0.44..0.51m)
    wt = 0.46
    cop_over = 0.03
    walls = [
        (x0, x1, y0, y0 + wt),  # south
        (x0, x1, y1 - wt, y1),  # north
        (x0, x0 + wt, y0 + wt, y1 - wt),  # west
        (x1 - wt, x1, y0 + wt, y1 - wt),  # east
    ]
    for wx0, wx1, wy0, wy1 in walls:
        buckets["limestone_veneer"].add_box(wx0, wx1, wy0, wy1, Z_SUB, Z_SEATWALL_TOP - 0.075)
        buckets["limestone_coping"].add_box(
            wx0 - cop_over, wx1 + cop_over, wy0 - cop_over, wy1 + cop_over,
            Z_SEATWALL_TOP - 0.075, Z_SEATWALL_TOP,
        )
    masks.seatwall_rects.append((x0, x1, y0, y1))

    # 3. Recessed rain-garden interior (mulch + damp soil + central river-stone infiltration swale)
    ix0, ix1 = x0 + wt, x1 - wt
    iy0, iy1 = y0 + wt, y1 - wt
    masks.rain_garden_rects.append((ix0, ix1, iy0, iy1))
    buckets["mulch"].add_slab_rect(ix0, ix1, iy0, iy1, Z_BIOSWALE_BED + 0.012)
    # Central river-stone strip
    sw_w = min(1.4, 0.28 * min(ix1 - ix0, iy1 - iy0))
    if (ix1 - ix0) >= (iy1 - iy0):
        buckets["gravel"].add_slab_rect(ix0 + 0.4, ix1 - 0.4, cy - 0.5 * sw_w, cy + 0.5 * sw_w, Z_BIOSWALE_BED + 0.016)
    else:
        buckets["gravel"].add_slab_rect(cx - 0.5 * sw_w, cx + 0.5 * sw_w, iy0 + 0.4, iy1 - 0.4, Z_BIOSWALE_BED + 0.016)

    # 4. Plant lush native rain-garden grasses, perennials & ferns STRICTLY >= 0.70m inside inner wall face!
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
                h = det_hash(f"rg_{tx:.2f}_{ty:.2f}")
                asset = bios_assets[int(h * len(bios_assets)) % len(bios_assets)]
                sc = 0.85 + 0.30 * det_hash(f"rgs_{tx:.2f}_{ty:.2f}")
                fol_placer.try_place(
                    asset, tx, ty, Z_BIOSWALE_BED + 0.012,
                    rot_z=h * 2.0 * math.pi, scale=(sc, sc, sc),
                    bldg_clear=0.80, min_same=0.85, min_any=0.65,
                    check_road=False, check_parking=False, check_pitch=False, prefix="NA_Bios",
                )
    return True


def add_athletic_monument_plinth(
    cx: float,
    cy: float,
    buckets: dict[str, MeshBucket],
    masks: SpatialMasks,
) -> bool:
    """Ceremonial Purdue Athletic Plaza monument plinth (tiered dark granite & Bedford limestone + bronze plaque)."""
    if not masks.bldg_clear(cx, cy, 2.5) or masks.on_road(cx, cy, 1.5) or masks.on_parking(cx, cy, 1.5):
        return False
    # Tier 1: Wide dark granite base plinth (3.4m x 3.4m, Z=-0.025..+0.26m)
    buckets["granite"].add_box(cx - 1.7, cx + 1.7, cy - 1.7, cy + 1.7, Z_SUB, 0.26)
    # Tier 2: Dressed Indiana Bedford limestone pedestal (2.1m x 2.1m, Z=0.26..+0.96m)
    buckets["limestone_coping"].add_box(cx - 1.05, cx + 1.05, cy - 1.05, cy + 1.05, 0.26, 0.96)
    # Tier 3: Dark granite cap + bronze commemorative tablet on top/front
    buckets["granite"].add_box(cx - 1.15, cx + 1.15, cy - 1.15, cy + 1.15, 0.96, 1.08)
    buckets["bronze"].add_box(cx - 0.65, cx + 0.65, cy - 1.09, cy - 1.02, 0.42, 0.84)
    buckets["bronze"].add_box(cx - 0.48, cx + 0.48, cy - 0.48, cy + 0.48, 1.08, 1.18)
    masks.seatwall_rects.append((cx - 1.9, cx + 1.9, cy - 1.9, cy + 1.9))
    return True


def build_hero_plazas_and_cary_quad(
    buckets: dict[str, MeshBucket],
    masks: SpatialMasks,
    fol_placer: InstancePlacer,
    prop_placer: InstancePlacer,
) -> None:
    """Build Ross-Ade, Mackey Arena / John Wooden Plaza, Lambert Fieldhouse concourses & Cary Quad courtyard."""
    # -------------------------------------------------------------------------
    # A. MACKEY ARENA CONCOURSE, JOHN WOODEN NORTH PLAZA & LAMBERT STADIUM PLAZA
    # -------------------------------------------------------------------------
    # 1. Mackey North / Brees Game-Day Plaza (John Wooden North Concourse: X[-285, -175] x Y[790, 838])
    emit_clipped_grid_rect(buckets["concrete_walk"], -285.0, -170.0, 785.0, 838.0, Z_PLAZA_BASE, 3.5, masks)
    emit_clipped_grid_rect(buckets["brick_herring"], -266.0, -206.0, 798.0, 828.0, Z_PLAZA_INLAY, 2.5, masks)
    emit_clipped_grid_rect(buckets["brick_soldier"], -268.0, -204.0, 797.0, 798.0, Z_PLAZA_INLAY + 0.001, 2.5, masks)
    emit_clipped_grid_rect(buckets["brick_soldier"], -268.0, -204.0, 828.0, 829.0, Z_PLAZA_INLAY + 0.001, 2.5, masks)
    masks.paved_rects.append((-285.0, -170.0, 785.0, 838.0))

    # 2. Mackey East Northwestern Ave Entry Apron (X[-156, -134] x Y[635, 680]) & West Wooden Promenade
    emit_clipped_grid_rect(buckets["concrete_walk"], -162.0, -134.0, 625.0, 685.0, Z_PLAZA_BASE, 3.0, masks)
    emit_clipped_grid_rect(buckets["brick_herring"], -152.0, -137.0, 644.0, 672.0, Z_PLAZA_INLAY, 2.5, masks)
    emit_clipped_grid_rect(buckets["concrete_walk"], -304.0, -262.0, 686.0, 730.0, Z_PLAZA_BASE, 3.0, masks)
    emit_clipped_grid_rect(buckets["brick_herring"], -299.0, -282.0, 696.0, 718.0, Z_PLAZA_INLAY, 2.5, masks)
    masks.paved_rects.extend([(-162.0, -134.0, 625.0, 685.0), (-304.0, -262.0, 686.0, 730.0)])

    # 3. Mackey South / Lambert North Connecting Promenade
    emit_clipped_grid_rect(buckets["concrete_plaza"], -256.0, -142.0, 578.0, 608.0, Z_PLAZA_BASE + 0.001, 3.0, masks)
    emit_clipped_grid_rect(buckets["brick_herring"], -234.0, -160.0, 586.0, 600.0, Z_PLAZA_INLAY, 2.5, masks)
    masks.paved_rects.append((-256.0, -142.0, 578.0, 608.0))

    # 4. Lambert Fieldhouse South Stadium Ave Grand Game-Day Plaza (X[-248, -136] x Y[450, 485])
    emit_clipped_grid_rect(buckets["concrete_walk"], -248.0, -136.0, 450.0, 485.0, Z_PLAZA_BASE, 3.0, masks)
    emit_clipped_grid_rect(buckets["concrete_plaza"], -236.0, -148.0, 458.0, 482.0, Z_PLAZA_INLAY - 0.001, 2.8, masks)
    emit_clipped_grid_rect(buckets["brick_herring"], -214.0, -166.0, 460.0, 480.0, Z_PLAZA_INLAY, 2.5, masks)
    emit_clipped_grid_rect(buckets["brick_soldier"], -216.0, -164.0, 459.0, 460.0, Z_PLAZA_INLAY + 0.001, 2.5, masks)
    emit_clipped_grid_rect(buckets["brick_soldier"], -216.0, -164.0, 480.0, 481.0, Z_PLAZA_INLAY + 0.001, 2.5, masks)
    masks.paved_rects.append((-248.0, -136.0, 450.0, 485.0))

    # Tiered Indiana Bedford Limestone Seatwall Rain Gardens on verified open plaza spaces!
    # Mackey North John Wooden Plaza (pair flanking brick carpet)
    add_limestone_seatwall_rain_garden(-268.0, -254.0, 804.0, 814.0, buckets, masks, fol_placer)
    add_limestone_seatwall_rain_garden(-224.0, -210.0, 804.0, 814.0, buckets, masks, fol_placer)
    # Lambert Fieldhouse South Stadium Ave Plaza (pair flanking central brick carpet)
    add_limestone_seatwall_rain_garden(-236.0, -220.0, 464.0, 474.0, buckets, masks, fol_placer)
    add_limestone_seatwall_rain_garden(-160.0, -144.0, 464.0, 474.0, buckets, masks, fol_placer)
    # Mackey West John Wooden Promenade rain garden
    add_limestone_seatwall_rain_garden(-298.0, -288.0, 700.0, 712.0, buckets, masks, fol_placer)

    # Ceremonial Athletic Monument Plinths (John Wooden Plaza, Lambert Stadium Plaza, Ross-Ade South)
    add_athletic_monument_plinth(-239.0, 812.0, buckets, masks)   # John Wooden / Brees North Plaza
    add_athletic_monument_plinth(-190.0, 470.0, buckets, masks)   # Lambert / Mackey Stadium Gateway

    # -------------------------------------------------------------------------
    # B. ROSS-ADE STADIUM SOUTH & NORTH GAME-DAY CONCOURSES
    # -------------------------------------------------------------------------
    emit_clipped_grid_rect(buckets["concrete_walk"], -445.0, -345.0, 646.0, 682.0, Z_PLAZA_BASE, 3.0, masks)
    emit_clipped_grid_rect(buckets["brick_herring"], -412.0, -378.0, 666.0, 678.0, Z_PLAZA_INLAY, 2.5, masks)
    masks.paved_rects.append((-445.0, -345.0, 646.0, 682.0))

    # Ross-Ade North Tailgating & Stadium Gateway Plaza (X[-465, -405] x Y[920, 956])
    emit_clipped_grid_rect(buckets["concrete_walk"], -465.0, -405.0, 920.0, 956.0, Z_PLAZA_BASE, 3.5, masks)
    emit_clipped_grid_rect(buckets["brick_herring"], -452.0, -420.0, 926.0, 944.0, Z_PLAZA_INLAY, 2.5, masks)
    masks.paved_rects.append((-465.0, -405.0, 920.0, 956.0))

    # Ross-Ade South & North Seatwall Rain Gardens + Joe Tiller / Boilermaker Stadium Plinth
    add_limestone_seatwall_rain_garden(-406.0, -396.0, 668.0, 675.0, buckets, masks, fol_placer)
    add_limestone_seatwall_rain_garden(-458.0, -444.0, 924.0, 934.0, buckets, masks, fol_placer)
    add_athletic_monument_plinth(-391.0, 672.0, buckets, masks)   # Ross-Ade South Gateway Plinth

    # -------------------------------------------------------------------------
    # C. CARY QUADRANGLE HISTORIC COURTYARD (SPITZER COURT)
    # Spitzer Court: X[-436.7, -288.1] x Y[526.1, 582.5]
    # -------------------------------------------------------------------------
    # Lush manicured central turf courtyard
    emit_clipped_grid_rect(buckets["turf_lush"], -440.0, -284.0, 524.0, 584.0, Z_LAWN, 3.5, masks, bldg_pad=0.25)

    # Formal axial brick-bordered concrete cross-walks inside Cary Quad
    # E-W main axis (Y = 552.0..555.6) & N-S main axis (X = -364.0..-360.4)
    emit_clipped_grid_rect(buckets["concrete_walk"], -436.0, -288.0, 552.2, 555.4, Z_WALK, 2.5, masks)
    emit_clipped_grid_rect(buckets["brick_soldier"], -436.0, -288.0, 551.7, 552.2, Z_PLAZA_INLAY, 2.5, masks)
    emit_clipped_grid_rect(buckets["brick_soldier"], -436.0, -288.0, 555.4, 555.9, Z_PLAZA_INLAY, 2.5, masks)

    emit_clipped_grid_rect(buckets["concrete_walk"], -363.8, -360.6, 526.0, 583.0, Z_WALK, 2.5, masks)
    emit_clipped_grid_rect(buckets["brick_soldier"], -364.3, -363.8, 526.0, 583.0, Z_PLAZA_INLAY, 2.5, masks)
    emit_clipped_grid_rect(buckets["brick_soldier"], -360.6, -360.1, 526.0, 583.0, Z_PLAZA_INLAY, 2.5, masks)

    # Cary Quad Central Flemish-Bond Brick Courtyard Medallion (-362.2, 553.8, 12.6m x 12.6m)
    # Exact 4-sided flush dark-granite frame with ZERO overhang onto turf!
    mx0, mx1, my0, my1 = -368.5, -355.9, 547.5, 560.1
    gb = 0.45
    emit_clipped_grid_rect(buckets["brick_flemish"], mx0, mx1, my0, my1, Z_PLAZA_INLAY + 0.001, 2.1, masks)
    buckets["granite"].add_slab_rect(mx0 - gb, mx1 + gb, my0 - gb, my0, Z_PLAZA_INLAY + 0.002)
    buckets["granite"].add_slab_rect(mx0 - gb, mx1 + gb, my1, my1 + gb, Z_PLAZA_INLAY + 0.002)
    buckets["granite"].add_slab_rect(mx0 - gb, mx0, my0, my1, Z_PLAZA_INLAY + 0.002)
    buckets["granite"].add_slab_rect(mx1, mx1 + gb, my0, my1, Z_PLAZA_INLAY + 0.002)
    masks.paved_rects.extend([
        (-436.0, -288.0, 551.5, 556.0),
        (-364.5, -360.0, 526.0, 583.0),
        (mx0 - gb, mx1 + gb, my0 - gb, my1 + gb),
    ])

    # Cary Quad perimeter dark-mulch foundation beds along South & West courtyard edges (clear of walls!)
    for bx0, bx1, by0, by1 in (
        (-432.0, -372.0, 527.0, 531.0),
        (-352.0, -292.0, 527.0, 531.0),
        (-432.0, -372.0, 576.0, 580.0),
        (-352.0, -292.0, 576.0, 580.0),
    ):
        emit_clipped_grid_rect(buckets["mulch"], bx0, bx1, by0, by1, Z_MULCH_BED, 2.0, masks, bldg_pad=0.60)
        # Plant neat boxwood/deciduous foundation shrubs strictly inside mulch beds
        for sx in range(int(bx0) + 2, int(bx1) - 1, 5):
            sy = 0.5 * (by0 + by1)
            asset = "Shrub_Boxwood_Hedge" if (sx % 2 == 0) else "Shrub_Deciduous_A"
            fol_placer.try_place(
                asset, float(sx), sy, Z_MULCH_BED,
                rot_z=det_hash(f"cq_{sx}_{sy}") * 6.28, scale=(0.9, 0.9, 0.9),
                bldg_clear=1.1, min_same=1.5, min_any=1.0, prefix="NA_CQShrub",
            )

    # -------------------------------------------------------------------------
    # D. HERO PLAZA FURNITURE: WAYFINDING, BOLLARDS, ACORN LAMPS, BENCHES, CODE BLUE
    # -------------------------------------------------------------------------
    # 1. Wayfinding Monoliths (recorded in masks.monolith_pts so trees stay >=4.6m clear!)
    monoliths = [
        (-239.0, 825.0, 0.0),          # Mackey North John Wooden Plaza
        (-190.0, 456.0, math.pi),      # Lambert Stadium Ave Gateway
        (-382.0, 670.0, math.pi),      # Ross-Ade South Plaza gateway
        (-354.0, 550.0, -0.5 * math.pi),  # Cary Quad Spitzer Court
    ]
    for mx, my, mrot in monoliths:
        if prop_placer.try_place("Prop_Wayfinding_Monolith", mx, my, Z_PLAZA_BASE, rot_z=mrot, bldg_clear=1.8, min_same=15.0):
            masks.monolith_pts.append((mx, my))

    # 2. Crowd-control Granite Bollard lines guarding Mackey, Lambert & Ross-Ade game-day plazas
    for bx in range(-266, -206, 4):
        prop_placer.try_place("Prop_Bollard_Granite", float(bx), 829.5, Z_PLAZA_BASE, bldg_clear=1.2, min_same=2.5, min_any=1.0)
    for bx in range(-218, -162, 4):
        prop_placer.try_place("Prop_Bollard_Granite", float(bx), 458.0, Z_PLAZA_BASE, bldg_clear=1.2, min_same=2.5, min_any=1.0)
    for bx in range(-412, -378, 4):
        prop_placer.try_place("Prop_Bollard_Granite", float(bx), 665.5, Z_PLAZA_BASE, bldg_clear=1.2, min_same=2.5, min_any=1.0)
    for by in range(644, 674, 4):
        prop_placer.try_place("Prop_Bollard_Granite", -138.0, float(by), Z_PLAZA_BASE, bldg_clear=1.2, min_same=2.5, min_any=1.0)

    # 3. Historic Purdue Acorn Lampposts framing Mackey, Ross-Ade, Lambert & Cary Quad
    acorn_locs = [
        # Mackey North John Wooden Plaza (double acorn)
        ("Prop_Lamp_PurdueAcorn_Double", -262.0, 822.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -216.0, 822.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -262.0, 796.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -216.0, 796.0, 0.0),
        # Lambert Fieldhouse South Stadium Ave Grand Plaza (double & single acorn)
        ("Prop_Lamp_PurdueAcorn_Double", -216.0, 479.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -164.0, 479.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -216.0, 461.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -164.0, 461.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Single", -240.0, 470.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Single", -140.0, 470.0, 0.0),
        # Ross-Ade South & North Plaza (double acorn)
        ("Prop_Lamp_PurdueAcorn_Double", -410.0, 675.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -380.0, 675.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -442.0, 938.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -418.0, 938.0, 0.0),
        # Mackey East Northwestern Entry
        ("Prop_Lamp_PurdueAcorn_Single", -144.0, 668.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Single", -144.0, 648.0, 0.0),
        # Cary Quad Spitzer Court formal perimeter & medallion lamps
        ("Prop_Lamp_PurdueAcorn_Double", -371.0, 562.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -353.0, 562.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -371.0, 545.5, 0.0),
        ("Prop_Lamp_PurdueAcorn_Double", -353.0, 545.5, 0.0),
        ("Prop_Lamp_PurdueAcorn_Single", -416.0, 557.5, 0.0),
        ("Prop_Lamp_PurdueAcorn_Single", -392.0, 557.5, 0.0),
        ("Prop_Lamp_PurdueAcorn_Single", -332.0, 557.5, 0.0),
        ("Prop_Lamp_PurdueAcorn_Single", -306.0, 557.5, 0.0),
        ("Prop_Lamp_PurdueAcorn_Single", -416.0, 550.0, 0.0),
        ("Prop_Lamp_PurdueAcorn_Single", -306.0, 550.0, 0.0),
    ]
    for asset, lx, ly, lrot in acorn_locs:
        z_l = Z_PLAZA_BASE if masks.on_paved(lx, ly) else Z_LAWN
        prop_placer.try_place(asset, lx, ly, z_l, rot_z=lrot, bldg_clear=1.8, min_same=6.0, min_any=1.2)

    # 4. Benches (Teak/Limestone in plazas & Cary Quad; Steel-Slat along athletic walks)
    benches = [
        ("Prop_Bench_Purdue_TeakLimestone", -367.0, 559.0, 0.0),
        ("Prop_Bench_Purdue_TeakLimestone", -357.0, 559.0, 0.0),
        ("Prop_Bench_Purdue_TeakLimestone", -367.0, 548.5, math.pi),
        ("Prop_Bench_Purdue_TeakLimestone", -357.0, 548.5, math.pi),
        ("Prop_Bench_Purdue_TeakLimestone", -249.0, 820.0, 0.0),
        ("Prop_Bench_Purdue_TeakLimestone", -229.0, 820.0, 0.0),
        ("Prop_Bench_Purdue_TeakLimestone", -202.0, 476.0, 0.0),
        ("Prop_Bench_Purdue_TeakLimestone", -178.0, 476.0, 0.0),
        ("Prop_Bench_Purdue_SteelSlat", -202.0, 464.0, math.pi),
        ("Prop_Bench_Purdue_SteelSlat", -178.0, 464.0, math.pi),
        ("Prop_Bench_Purdue_SteelSlat", -399.0, 678.0, 0.0),
        ("Prop_Bench_Purdue_SteelSlat", -436.0, 932.0, 0.0),
    ]
    for asset, bx, by, brot in benches:
        z_b = Z_PLAZA_INLAY if masks.on_paved(bx, by) else Z_LAWN
        prop_placer.try_place(asset, bx, by, z_b, rot_z=brot, bldg_clear=1.2, min_same=3.0, min_any=1.2)

    # 5. Code Blue Emergency Phones, Waste/Recycling Stations & Bike Racks
    for bx, by in ((-208.0, 822.0), (-378.0, 668.0), (-356.0, 535.0), (-470.0, 520.0), (-226.0, 460.0)):
        z_p = Z_PLAZA_BASE if masks.on_paved(bx, by) else Z_LAWN
        prop_placer.try_place("Prop_BlueLight_EmergencyPhone", bx, by, z_p, bldg_clear=1.5, min_same=45.0, min_any=1.5)

    for tx, ty, trot in (
        (-252.0, 826.0, 0.0), (-226.0, 826.0, 0.0),
        (-206.0, 460.0, 0.0), (-174.0, 460.0, 0.0),
        (-369.0, 553.8, 0.5 * math.pi), (-355.5, 553.8, -0.5 * math.pi),
        (-386.0, 667.0, 0.0), (-430.0, 938.0, 0.0),
    ):
        z_p = Z_PLAZA_BASE if masks.on_paved(tx, ty) else Z_LAWN
        prop_placer.try_place("Prop_TrashRecycling_Station", tx, ty, z_p, rot_z=trot, bldg_clear=1.2, min_same=10.0, min_any=1.2)

    for rx, ry, rrot in (
        (-256.0, 592.0, 0.0), (-252.0, 592.0, 0.0),  # Mackey/Lambert west bike bank
        (-435.0, 540.0, 0.5 * math.pi), (-435.0, 544.0, 0.5 * math.pi),  # Cary West
        (-290.0, 540.0, 0.5 * math.pi), (-290.0, 544.0, 0.5 * math.pi),  # Cary East
        (-478.0, 524.0, 0.0), (-474.0, 524.0, 0.0),  # Ford Dining Court
        (-232.0, 478.0, 0.0),  # Lambert
    ):
        z_p = Z_PLAZA_BASE if masks.on_paved(rx, ry) else Z_LAWN
        prop_placer.try_place("Prop_BikeRack_Wave5", rx, ry, z_p, rot_z=rrot, bldg_clear=1.2, min_same=2.6, min_any=1.0)


# =============================================================================
# 7. ATHLETIC PRACTICE FIELDS (STRIPED TURF + CRISP WHITE FOOTBALL MARKINGS)
# =============================================================================

def build_athletic_fields(buckets: dict[str, MeshBucket], masks: SpatialMasks) -> int:
    """Build all 3 outdoor OSM leisure=pitch athletic fields with striped turf & white football yard lines."""
    built = 0
    for pid, bb, ring in masks.pitch_polys:
        n_tris = emit_clipped_polygon_tris(
            buckets["turf_athletic"], ring, Z_LAWN + 0.002, masks,
            avoid_roads=True, avoid_parking=True, avoid_paved=False, bldg_pad=0.30, max_sub_depth=2,
        )
        if n_tris == 0:
            continue
        built += 1

        # Determine exact long axis of field from longest polygon edge
        best_l = 0.0
        best_ang = 0.0
        for i in range(len(ring)):
            ax, ay = ring[i]
            bx, by = ring[(i + 1) % len(ring)]
            l = math.hypot(bx - ax, by - ay)
            if l > best_l:
                best_l = l
                best_ang = math.atan2(by - ay, bx - ax)
        ux, uy = math.cos(best_ang), math.sin(best_ang)
        vx, vy = -uy, ux
        cx = sum(p[0] for p in ring) / len(ring)
        cy = sum(p[1] for p in ring) / len(ring)
        us = [(p[0] - cx) * ux + (p[1] - cy) * uy for p in ring]
        vs = [(p[0] - cx) * vx + (p[1] - cy) * vy for p in ring]
        u0, u1 = min(us) + 4.5, max(us) - 4.5
        v0, v1 = min(vs) + 3.5, max(vs) - 3.5
        if (u1 - u0) < 35.0 or (v1 - v0) < 18.0:
            continue

        def add_field_rect(ua, ub, va, vb):
            p0 = (cx + ua * ux + va * vx, cy + ua * uy + va * vy, Z_FIELD_PAINT)
            p1 = (cx + ub * ux + va * vx, cy + ub * uy + va * vy, Z_FIELD_PAINT)
            p2 = (cx + ub * ux + vb * vx, cy + ub * uy + vb * vy, Z_FIELD_PAINT)
            p3 = (cx + ua * ux + vb * vx, cy + ua * uy + vb * vy, Z_FIELD_PAINT)
            if not all(point_in_poly(p[0], p[1], ring) for p in (p0, p1, p2, p3)):
                return
            mx = 0.25 * (p0[0] + p1[0] + p2[0] + p3[0])
            my = 0.25 * (p0[1] + p1[1] + p2[1] + p3[1])
            if in_precinct(mx, my, 0.2) and masks.bldg_clear(mx, my, 0.5) and not masks.on_road(mx, my, 0.2):
                buckets["field_paint"].add_quad(p0, p1, p2, p3)

        lw = 0.22
        # Sidelines & endlines
        add_field_rect(u0, u1, v0, v0 + lw)
        add_field_rect(u0, u1, v1 - lw, v1)
        add_field_rect(u0, u0 + lw, v0, v1)
        add_field_rect(u1 - lw, u1, v0, v1)
        # Goal lines + 10-yard lines (11 transverse lines inside endzones)
        ez = min(9.14, 0.09 * (u1 - u0))
        play_len = (u1 - u0) - 2.0 * ez
        for k in range(11):
            uk = u0 + ez + play_len * (k / 10.0)
            add_field_rect(uk - 0.5 * lw, uk + 0.5 * lw, v0, v1)
        # Hash marks every 5 yards
        for k in range(20):
            uk = u0 + ez + play_len * ((k + 0.5) / 20.0)
            vm = 0.5 * (v0 + v1)
            add_field_rect(uk - 0.08, uk + 0.08, vm - 4.5, vm - 3.6)
            add_field_rect(uk - 0.08, uk + 0.08, vm + 3.6, vm + 4.5)

    return built


# =============================================================================
# 8. SURVEYED OSM WALKWAYS, CYCLEWAYS, STEPS & LANDCOVER TURF
# =============================================================================

def build_osm_walkways(osm_data: dict[str, Any], buckets: dict[str, MeshBucket], masks: SpatialMasks) -> int:
    """Build all 641 OSM walkways/cycleways/steps strictly clipped to [X0, X1) x [Y0, Y1)."""
    count = 0
    for w in osm_data["features"]["walkways"]:
        bb = w["bbox_xy_m"]
        if bb[1] < X0 or bb[0] >= X1 or bb[3] < Y0 or bb[2] >= Y1:
            continue
        tags = w.get("tags", {})
        hw = tags.get("highway", "footway")
        pts = w["xy_m"]
        if len(pts) < 2:
            continue

        if hw == "cycleway":
            half_w = 1.50
            b_key = "cycleway"
            z = Z_CYCLEWAY
        elif hw == "steps":
            half_w = 1.35
            b_key = "curb_steps"
            z = Z_WALK + 0.002
        elif hw == "path":
            half_w = 1.00
            b_key = "concrete_plaza"
            z = Z_WALK - 0.002
        else:
            half_w = 1.45 if tags.get("footway") != "crossing" else 1.25
            b_key = "concrete_walk"
            z = Z_WALK

        if tags.get("footway") == "crossing":
            continue  # Road crosswalks are owned by Wave 1 road corridors!

        for i in range(len(pts) - 1):
            clipped = clip_segment_box((pts[i][0], pts[i][1]), (pts[i + 1][0], pts[i + 1][1]), X0, X1 - 0.01, Y0, Y1 - 0.01)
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
                if masks.on_pitch(mx, my, pad=0.20) or masks.in_rain_garden(mx, my, pad=0.25):
                    continue
                # Verify corners clear of buildings
                q0 = (p0[0] + nx * half_w, p0[1] + ny * half_w)
                q1 = (p0[0] - nx * half_w, p0[1] - ny * half_w)
                q2 = (p1[0] - nx * half_w, p1[1] - ny * half_w)
                q3 = (p1[0] + nx * half_w, p1[1] + ny * half_w)
                if not all(masks.bldg_clear(qx, qy, 0.15) for qx, qy in (q0, q1, q2, q3)):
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
    """Build surveyed OSM grass/park/tailgating lawns & Arboretum mass-planting mulch beds."""
    lc_count = 0
    for w in osm_data["features"]["landcover"]:
        bb = w["bbox_xy_m"]
        if bb[1] < X0 or bb[0] >= X1 or bb[3] < Y0 or bb[2] >= Y1:
            continue
        t = w.get("tags", {})
        if t.get("building") or w["id"] in (74144840, 195521214, 195521219, 264504229, 74144839, 128488700, 614516704):
            continue
        kind = t.get("landuse") or t.get("leisure") or t.get("natural") or ""
        if kind not in ("grass", "park", "garden", "meadow", "grassland", "scrub", "golf_course"):
            continue
        b_key = "mulch" if kind == "garden" else "turf_lush"
        z = Z_MULCH_BED if kind == "garden" else Z_LAWN
        if emit_clipped_polygon_tris(
            buckets[b_key], w["xy_m"], z, masks,
            avoid_roads=True, avoid_parking=True, avoid_paved=False, bldg_pad=0.25, max_sub_depth=3,
        ) > 0:
            lc_count += 1

    # Arboretum mass-planting shrub/mulch beds (287 beds inside precinct)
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
        if not in_precinct(cx, cy, 0.5):
            continue
        # Never place mulch beds on hero plazas, roads, parking lots, or practice fields
        if masks.on_paved(cx, cy) or masks.on_road(cx, cy, 0.4) or masks.on_parking(cx, cy, 0.4) or masks.on_pitch(cx, cy, 0.5):
            continue
        n_t = emit_clipped_polygon_tris(
            buckets["mulch"], ring, Z_MULCH_BED, masks,
            avoid_roads=True, avoid_parking=True, avoid_paved=True, bldg_pad=0.30, max_sub_depth=2,
        )
        if n_t == 0:
            continue
        bed_count += 1
        # Populate 1-3 linked shrubs/ornamental grasses strictly inside this mulch bed (zero bare-paving orphans!)
        fam = (m.get("foliage_family") or "").lower()
        pool = grass_pool if ("herb" in fam or "grass" in fam) else shrub_pool
        area_m2 = float(m.get("area_sqft", 80.0)) * 0.0929
        n_plants = min(4, max(1, int(area_m2 / 14.0)))
        for k in range(n_plants):
            h = det_hash(f"bed_{m['objectid']}_{k}")
            ang = h * 2.0 * math.pi
            rad = 0.0 if k == 0 else min(2.2, 0.45 * math.sqrt(area_m2)) * det_hash(f"bedr_{m['objectid']}_{k}")
            px = cx + rad * math.cos(ang)
            py = cy + rad * math.sin(ang)
            if not point_in_poly(px, py, ring):
                px, py = cx, cy
            if masks.on_paved(px, py) or masks.near_seatwall(px, py, 0.70):
                continue
            asset = pool[int(h * len(pool)) % len(pool)]
            sc = 0.78 + 0.34 * det_hash(f"beds_{m['objectid']}_{k}")
            fol_placer.try_place(
                asset, px, py, Z_MULCH_BED,
                rot_z=h * 6.28, scale=(sc, sc, sc),
                bldg_clear=0.80, min_same=1.5, min_any=1.1, prefix="NA_BedPlant",
            )

    return lc_count, bed_count


# =============================================================================
# 9. PURDUE ARBORETUM MULTI-LOD VEGETATION & OSM STREET FURNITURE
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


def populate_arboretum_plants(
    arb_data: dict[str, Any],
    masks: SpatialMasks,
    fol_placer: InstancePlacer,
) -> dict[str, int]:
    """Place all georeferenced Purdue Arboretum trees & shrubs strictly inside precinct bounds."""
    stats = {"LOD0": 0, "LOD1": 0, "LOD2": 0, "shrubs": 0, "grates": 0, "mulch_rings": 0}
    shrub_pool = ["Shrub_Deciduous_A", "Shrub_Deciduous_B", "Shrub_Deciduous_C", "Shrub_Evergreen_A", "Shrub_Evergreen_B"]

    for p in arb_data.get("plants", []):
        x, y = float(p["xy_m"][0]), float(p["xy_m"][1])
        if not in_precinct(x, y, margin=0.8):
            continue
        if masks.near_seatwall(x, y, 0.75) or masks.near_monolith(x, y, 4.6):
            continue
        # Keep Lambert Fieldhouse main Art-Deco south entrance doorway & Cary medallion rim unobstructed!
        if -200.0 <= x <= -180.0 and 476.0 <= y <= 488.0:
            continue
        if -371.5 <= x <= -353.0 and 545.0 <= y <= 562.5:
            continue

        habit = (p.get("habit") or "Tree").lower()
        fam = (p.get("foliage_family") or "").lower()
        h_hash = det_hash(f"arb_{p['objectid']}")
        rot_z = h_hash * 2.0 * math.pi

        if "shrub" in habit and "tree" not in habit or "shrub" in fam:
            # #46 polish: NEVER place orphan shrubs on bare concrete/brick plazas!
            if masks.on_paved(x, y):
                continue
            asset = shrub_pool[int(p["objectid"]) % len(shrub_pool)]
            sc = 0.80 + 0.35 * det_hash(f"arbs_{p['objectid']}")
            if fol_placer.try_place(
                asset, x, y, Z_LAWN, rot_z=rot_z, scale=(sc, sc, sc),
                bldg_clear=0.85, min_same=1.4, min_any=1.0, prefix="NA_ArbShrub",
            ):
                stats["shrubs"] += 1
            continue

        # Tree LOD tiering per brief:
        # LOD0: hero plazas & Cary Quad (Mackey / Ross-Ade / Lambert / Cary)
        # LOD2: far-north residential edge (Y > 950) or east residential edge (X > 50)
        # LOD1: active campus core
        if -520.0 <= x <= -110.0 and 430.0 <= y <= 860.0:
            lod = "LOD0"
        elif y > 950.0 or x > 50.0:
            lod = "LOD2"
        else:
            lod = "LOD1"

        asset = choose_tree_asset(p, lod)
        # Calibrate natural scale from Arboretum measured height_m (default ~12-15m for broadleaf)
        h_m = float(p.get("height_m") or 0.0)
        nom_h = 7.0 if ("Crabapple" in asset or "Redbud" in asset or "Serviceberry" in asset or "Arborvitae" in asset) else 15.0
        if h_m > 2.5:
            sc_raw = h_m / nom_h
            sc = max(0.62, min(1.25, sc_raw))
        else:
            sc = 0.78 + 0.34 * det_hash(f"arbt_{p['objectid']}")

        is_fully_paved = masks.all_four_grate_corners_paved(x, y, half=0.78)
        z_tree = Z_PLAZA_BASE if is_fully_paved else Z_LAWN

        if fol_placer.try_place(
            asset, x, y, z_tree, rot_z=rot_z, scale=(sc, sc, sc),
            bldg_clear=1.85, min_same=2.4, min_any=2.0, prefix="NA_Tree",
        ):
            stats[lod] += 1
            if is_fully_paved:
                if fol_placer.try_place(
                    "Tree_Grate_CastIron", x, y, Z_PLAZA_BASE + 0.002,
                    rot_z=0.0, bldg_clear=1.60, min_same=1.5, min_any=0.0,
                    check_road=False, check_parking=False, check_pitch=False, prefix="NA_Base",
                ):
                    stats["grates"] += 1
            elif not masks.on_paved(x, y):
                if fol_placer.try_place(
                    "Tree_MulchRing", x, y, Z_LAWN + 0.002,
                    rot_z=rot_z, bldg_clear=1.60, min_same=1.5, min_any=0.0,
                    check_road=False, check_parking=False, check_pitch=False, prefix="NA_Base",
                ):
                    stats["mulch_rings"] += 1

    return stats


def populate_osm_props(osm_data: dict[str, Any], masks: SpatialMasks, prop_placer: InstancePlacer) -> int:
    """Place additional OSM-mapped benches, bollards, bike racks, pedestrian lamps & waste stations."""
    placed = 0
    for pt in osm_data["features"].get("points", []):
        x, y = float(pt["xy_m"][0]), float(pt["xy_m"][1])
        if not in_precinct(x, y, 0.8):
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
    log("Starting Wave 3 Precinct #1 build: precinct_north_athletics")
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

    fol_placer = InstancePlacer(root_col, fol, masks, "NA_Foliage_Instances")
    prop_placer = InstancePlacer(root_col, props, masks, "NA_Props_Instances")

    # Static mesh buckets (ZERO PROP_KEYWORDS or FOLIAGE_KEYWORDS in object names!)
    buckets: dict[str, MeshBucket] = {
        "concrete_walk": MeshBucket("NA_Concrete_Promenades_Walks", "Mat_Concrete_Sidewalk_Sawcut_5ft"),
        "concrete_plaza": MeshBucket("NA_Concrete_Plazas_ExposedAgg", "Mat_Concrete_Plaza_ExposedAgg"),
        "curb_steps": MeshBucket("NA_Concrete_Steps_Curbs", "Mat_Concrete_Curb_Weathered"),
        "brick_herring": MeshBucket("NA_Brick_Plazas_Herringbone", "Mat_Brick_Purdue_Herringbone"),
        "brick_flemish": MeshBucket("NA_Brick_CaryQuad_Flemish", "Mat_Brick_Purdue_FlemishBond"),
        "brick_soldier": MeshBucket("NA_Brick_Soldier_Borders", "Mat_Brick_Purdue_SoldierBorder"),
        "limestone_veneer": MeshBucket("NA_Seatwalls_Limestone_Veneer", "Mat_Limestone_Bedford_SplitFace"),
        "limestone_coping": MeshBucket("NA_Seatwalls_Limestone_Coping", "Mat_Limestone_Bedford_Dressed"),
        "granite": MeshBucket("NA_Granite_Plinths_Borders", "Mat_Granite_Plaza_Dark"),
        "bronze": MeshBucket("NA_Bronze_Athletic_Plaques", "Mat_Metal_Bronze_Plaque"),
        "turf_lush": MeshBucket("NA_Turf_Quads_Tailgating", "Mat_Turf_Midwest_Lush"),
        "turf_athletic": MeshBucket("NA_Turf_Practice_Fields", "Mat_Turf_Athletic_Striped"),
        "field_paint": MeshBucket("NA_Practice_Field_YardLines", "Mat_Paint_White_Thermoplastic"),
        "mulch": MeshBucket("NA_Mulch_Foundation_Beds", "Mat_Mulch_Hardwood_Dark"),
        "gravel": MeshBucket("NA_RainGarden_RiverStone", "Mat_Gravel_RiverStone_Bioswale"),
        "cycleway": MeshBucket("NA_Asphalt_Cycleways", "Mat_Asphalt_CycleTrack_Smooth"),
    }

    # Order matters: hero plazas & seatwalls first, then athletic fields, OSM walks, lawns/mulch beds, trees & OSM props!
    build_hero_plazas_and_cary_quad(buckets, masks, fol_placer, prop_placer)
    n_fields = build_athletic_fields(buckets, masks)
    n_walk_segs = build_osm_walkways(osm, buckets, masks)
    n_lc, n_beds = build_osm_landcover_and_mulch_beds(osm, arb, buckets, masks, fol_placer)
    arb_stats = populate_arboretum_plants(arb, masks, fol_placer)
    n_osm_props = populate_osm_props(osm, masks, prop_placer)

    log(
        f"Features built: practice_fields={n_fields}, walk_segs={n_walk_segs}, turf_parcels={n_lc}, "
        f"mulch_beds={n_beds}, osm_props={n_osm_props}"
    )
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
    """Link exact saved precinct_north_athletics.blend + campus_terrain + Wave 1 roads + real North Athletics buildings
    into a clean preview-only scene and render 8 Cycles OPTIX audit shots!
    """
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    log("Building preview-only contextual scene for 8 Cycles OPTIX renders...")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    # Setup Cycles OPTIX + calibrated golden daylight sky (matching #38 verified preset!)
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
    scene.cycles.transparent_max_bounces = 16
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 960
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -1.65

    world = bpy.data.worlds.new("NorthAthletics_Sky")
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

    # Link our exact saved precinct + Wave 1 terrain & adjacent road modules!
    _link_preview_collection(scene, OUT_BLEND, COLLECTION_NAME, "Preview_Precinct_North_Athletics")
    _link_preview_collection(scene, MODULAR / "site" / "terrain" / "campus_terrain.blend", "Terrain_Campus_Wabash", "Preview_Terrain")
    _link_preview_collection(scene, MODULAR / "site" / "roads" / "roads_stadium_northwestern.blend", "Roads_Stadium_Northwestern", "Preview_Roads_Stadium")
    _link_preview_collection(scene, MODULAR / "site" / "roads" / "roads_central_ns.blend", "Roads_Central_NS", "Preview_Roads_Central")
    _link_preview_collection(scene, MODULAR / "site" / "roads" / "roads_parking_service.blend", "Roads_Parking_Service", "Preview_Roads_Parking")

    # Link real 3D Purdue North Athletics & Cary Quad buildings from manifest / building_footprints_mask.json
    mask = json.loads(MASK_PATH.read_text(encoding="utf-8"))
    hero_ids = {
        "ross_ade",
        "mackey_arena",
        "lambert_fieldhouse",
        "brees_student_athletic_academic_center",
        "ford_dining_court",
        "owen_hall",
        "neil_armstrong_hall",
        "massing_cary_quadrangle_south_cqs_7ee2283",
        "massing_cary_quadrangle_east_cqe_230c813",
        "massing_cary_quadrangle_west_cqw_3d47a7d",
        "massing_cary_quadrangle_northeast_cqne_0a76fca",
        "massing_cary_quadrangle_northwest_cqnw_e8a861e",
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
    log(f"Linked {linked_bldgs} real 3D North Athletics buildings into preview scene.")

    cam_d = bpy.data.cameras.new("_AuditCam")
    cam_o = bpy.data.objects.new("_AuditCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    def shot(fname: str, loc, target, lens=32.0, ortho_scale=None, res=(1600, 960), samples=56):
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

    # 1. Top-down precinct orthophoto (exact X[-700, 280), Y[380, 1200))
    shot(
        "01_topdown_north_athletics_ortho.png",
        loc=(-210.0, 790.0, 1100.0),
        target=(-210.0, 790.0, 0.0),
        ortho_scale=1060.0,
        res=(1920, 1440),
        samples=36,
    )

    # 2. Eye-level: Mackey North / John Wooden Concourse (brick carpet, limestone seatwalls, plinth, bollards, acorn lamps, Mackey/Brees backdrop)
    shot(
        "02_eyelevel_mackey_john_wooden_plaza.png",
        loc=(-238.0, 840.0, 3.6),
        target=(-238.0, 795.0, 3.5),
        lens=28.0,
    )

    # 3. Eye-level: Ross-Ade Stadium South Concourse & Game-Day Plaza
    shot(
        "03_eyelevel_ross_ade_south_plaza.png",
        loc=(-426.0, 648.0, 3.4),
        target=(-395.0, 710.0, 6.0),
        lens=28.0,
    )

    # 4. Eye-level: Cary Quadrangle Historic Courtyard (Spitzer Court turf, brick-bordered walks, medallion, acorn lamps)
    shot(
        "04_eyelevel_cary_quad_courtyard.png",
        loc=(-404.0, 540.0, 2.6),
        target=(-348.0, 558.0, 2.8),
        lens=28.0,
    )

    # 5. Eye-level: Lambert Fieldhouse / Stadium Ave Grand Game-Day Plaza (brick carpet, limestone seatwalls, plinth, Stadium Ave curb interface)
    shot(
        "05_eyelevel_lambert_stadium_plaza.png",
        loc=(-212.0, 444.0, 3.2),
        target=(-188.0, 488.0, 4.2),
        lens=28.0,
    )

    # 6. Elevated Oblique: Purdue Football Practice Fields (striped athletic turf + white 10-yard lines + Ross-Ade north)
    shot(
        "06_oblique_practice_fields_athletics.png",
        loc=(-380.0, 1165.0, 28.0),
        target=(-305.0, 1055.0, 0.0),
        lens=30.0,
    )

    # 7. Close-up: Lambert / Mackey Stadium Plaza brick/concrete joint, Bedford limestone seatwall rain garden, monument plinth & granite bollards
    shot(
        "07_closeup_athletic_plaza_seatwall_bollards.png",
        loc=(-204.0, 452.0, 2.1),
        target=(-215.0, 470.0, 0.9),
        lens=34.0,
        samples=64,
    )

    # 8. Close-up: Cary Quad historic brick courtyard medallion, flush granite border, acorn lamp, teak-limestone benches & unobstructed Wayfinding Monolith
    shot(
        "08_closeup_cary_quad_acorn_bench_medallion.png",
        loc=(-369.5, 544.0, 2.05),
        target=(-359.5, 555.0, 1.35),
        lens=32.0,
        samples=64,
    )

    log("All 8 precinct_north_athletics audit renders complete.")


if __name__ == "__main__":
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render-only" not in extra:
        main()
    if "--render-audit" in extra or "--render-only" in extra:
        render_audit()
