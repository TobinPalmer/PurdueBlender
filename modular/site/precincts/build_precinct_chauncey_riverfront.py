#!/usr/bin/env python3
"""Build Wave 3 Precinct #7:
   modular/site/precincts/precinct_chauncey_riverfront.blend

Exact non-overlapping bounds: X in [280.0, 1900.0), Y in [-1250.0, 1200.0)
Exported collection: Precinct_Chauncey_Riverfront

Ground-truth Chauncey Village, State Street Hill & Wabash Riverfront program:
  1. Exact Topography Draping (BVH raycast against Campus_Terrain_Subgrade):
     - Flat campus plateau west of Chauncey (X <= 650, Z_datum = 0.000 m)
     - Smooth State Street Hill bluff descent into the Wabash Valley floodplain (Z ~ -13.8..-14.8 m)
     - Strict exclusion of Wabash River channel (OSM rel 1603405, Z = -17.5 m) & all 3 bridges
     - Strict 0.000 m boundary clipping on X=280.0, X=1900.0, Y=-1250.0, Y=1200.0 via bisect_plane
  2. Chauncey Village, Rawls Hall & East Campus Commercial Edge (X[280, 680]):
     - Rawls Hall north/east/south brick-and-concrete plazas, Bedford limestone seatwall planter on
       flush concrete collar apron (zero green slivers!), exterior-only brick borders (Z_WALK - 0.002)
     - Chauncey Square pedestrian plaza fronting W State St & University Book Store
     - Urban streetscape tree grates, Purdue acorn lamps, benches, bike racks, waste/recycling,
       Code Blue towers & unobstructed Wayfinding Monoliths meeting Wave 1 curbs seamlessly
  3. Tapawingo Park, Wabash Heritage Trail & John T. Myers Pedestrian Bridge Overlook (X > 680):
     - Grounded riverfront overlook plaza & limestone seatwall garden bed beside the Myers
       Pedestrian Bridge west landing (1231.2, -812.5) with deep concrete retaining skirt
     - All surveyed OSM Wabash Heritage Trail cycleway & footway ribbons draped vertex-by-vertex
       onto exact terrain elevation along both riverbanks
     - Lush Tapawingo Park, Happy Hollow, Lincoln, Mascouten & Tommy Johnston park lawns
  4. Multi-LOD Foliage & Riparian Woodlands (100% linked from //../libraries/campus_foliage_library.blend):
     - All 103 Arboretum plants + 41 mass-planting beds + 704 OSM trees + natural Midwest riparian
       woodland canopy (Sycamore, Elm, Red Oak, Sugar Maple, White Pine, Redbud LOD2) populating
       OSM wood/forest/scrub parcels & riverbanks strictly outside river water, roads & bridges
  5. Complete Purdue Street Furniture Kit (100% linked from //../libraries/campus_props_library.blend)

Usage:
  blender.exe --background --factory-startup --python modular/site/precincts/build_precinct_chauncey_riverfront.py
  blender.exe --background --factory-startup --python modular/site/precincts/build_precinct_chauncey_riverfront.py -- --render-audit
  blender.exe --background --factory-startup --python modular/site/precincts/build_precinct_chauncey_riverfront.py -- --render-only
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

t0 = time.time()


def log(msg: str) -> None:
    print(f"[{time.time() - t0:6.2f}s] {msg}", flush=True)


ROOT = Path(__file__).resolve().parents[3]
MODULAR = ROOT / "modular"
ENV_DIR = ROOT / "research" / "campus_environment"
CURBS_DIR = ENV_DIR / "curbs"
MAT_LIB = MODULAR / "site" / "libraries" / "campus_materials_library.blend"
FOLIAGE_LIB = MODULAR / "site" / "libraries" / "campus_foliage_library.blend"
PROPS_LIB = MODULAR / "site" / "libraries" / "campus_props_library.blend"
TERRAIN_BLEND = MODULAR / "site" / "terrain" / "campus_terrain.blend"
ROADS_DIR = MODULAR / "site" / "roads"
OUT_BLEND = MODULAR / "site" / "precincts" / "precinct_chauncey_riverfront.blend"
AUDIT_DIR = ROOT / "audit" / "site" / "precinct_chauncey_riverfront"

PRECINCT_ID = "precinct_chauncey_riverfront"
COLLECTION_NAME = "Precinct_Chauncey_Riverfront"
X0, X1, Y0, Y1 = 280.0, 1900.0, -1250.0, 1200.0

# Relative Z offsets above local terrain datum (z_datum = z_terrain + 0.020 -> 0.000 m on flat campus pads!)
DZ_LAWN = 0.015
DZ_MULCH_BED = 0.022
DZ_BORDER = 0.028      # exterior-only brick soldier border cleanly under crossing concrete walks!
DZ_PLAZA_BASE = 0.030
DZ_WALK = 0.030
DZ_PLAZA_INLAY = 0.033
DZ_TRAIL_VALLEY = 0.055  # slightly higher clearance over coarse valley terrain triangles
DZ_CURB = 0.150
DZ_SEATWALL_TOP = 0.510


# ==============================================================================
# 2D GEOMETRY UTILITIES
# ==============================================================================
def point_in_poly(x: float, y: float, poly: list[list[float]]) -> bool:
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
        dsq = (x - (ax + t * dx)) ** 2 + (y - (ay + t * dy)) ** 2
        if dsq < best_sq:
            best_sq = dsq
        ax, ay = bx, by
    return math.sqrt(best_sq)


def point_to_polyline_dist(x: float, y: float, pts: list[list[float]]) -> float:
    best_sq = float("inf")
    for a, b in zip(pts, pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        denom = dx * dx + dy * dy
        t = 0.0 if denom < 1e-12 else max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / denom))
        dsq = (x - (a[0] + t * dx)) ** 2 + (y - (a[1] + t * dy)) ** 2
        if dsq < best_sq:
            best_sq = dsq
    return math.sqrt(best_sq)


def clip_segment_box(
    a: tuple[float, float], b: tuple[float, float], bx0: float, bx1: float, by0: float, by1: float
):
    x0, y0 = a
    x1, y1 = b
    dx, dy = x1 - x0, y1 - y0
    p = (-dx, dx, -dy, dy)
    q = (x0 - bx0, bx1 - x0, y0 - by0, by1 - y0)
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


def clip_polygon_box(
    poly: list[list[float]], bx0: float, bx1: float, by0: float, by1: float
) -> list[tuple[float, float]]:
    out = [(p[0], p[1]) for p in poly]
    bounds = [(0, bx0, True), (0, bx1, False), (1, by0, True), (1, by1, False)]
    for axis, bound, greater in bounds:
        src = out
        out = []
        if not src:
            break

        def ok(pt):
            return pt[axis] >= bound if greater else pt[axis] <= bound

        prev = src[-1]
        prev_ok = ok(prev)
        for cur in src:
            cur_ok = ok(cur)
            if cur_ok != prev_ok:
                den = cur[axis] - prev[axis]
                t = 0.0 if abs(den) < 1e-12 else (bound - prev[axis]) / den
                out.append((prev[0] + t * (cur[0] - prev[0]), prev[1] + t * (cur[1] - prev[1])))
            if cur_ok:
                out.append(cur)
            prev, prev_ok = cur, cur_ok
    return out


def in_precinct(x: float, y: float, margin: float = 0.0) -> bool:
    return (X0 + margin) <= x < (X1 - margin) and (Y0 + margin) <= y < (Y1 - margin)


# ==============================================================================
# EXACT TERRAIN BVH SAMPLER + WABASH RIVER CHANNEL PROFILES
# ==============================================================================
class TerrainBVHSampler:
    """Samples exact Z surface elevation directly from Campus_Terrain_Subgrade BVH
    and tracks surveyed Wabash River west/east bank profiles (OSM rel 1603405).
    """

    def __init__(self, osm_data: dict[str, Any]):
        # 1. Load Campus_Terrain_Subgrade temporarily to build exact BVH, then purge completely!
        bpy.ops.wm.read_factory_settings(use_empty=True)
        with bpy.data.libraries.load(str(TERRAIN_BLEND), link=False) as (src, dst):
            if "Campus_Terrain_Subgrade" not in src.objects:
                raise RuntimeError("Campus_Terrain_Subgrade not found in campus_terrain.blend")
            dst.objects = ["Campus_Terrain_Subgrade"]
        t_obj = dst.objects[0]
        me = t_obj.data
        bm_t = bmesh.new()
        bm_t.from_mesh(me)
        bmesh.ops.triangulate(bm_t, faces=bm_t.faces)
        mw = t_obj.matrix_world
        verts = [mw @ v.co for v in bm_t.verts]
        bm_t.verts.index_update()
        polys = [tuple(v.index for v in f.verts) for f in bm_t.faces]
        bm_t.free()
        self.bvh = BVHTree.FromPolygons(verts, polys)
        self._cache: dict[tuple[int, int], float] = {}
        log(f"Built exact triangulated Terrain BVH from Campus_Terrain_Subgrade ({len(verts):,} verts, {len(polys):,} tris).")

        # 2. Extract surveyed Wabash River west/east bank X profiles (matching build_campus_terrain.py)
        mp = next(m for m in osm_data["features"]["multipolygons"] if m["id"] == 1603405)
        ring = mp["outer_rings_xy_m"][0]
        segs = [(ring[i], ring[(i + 1) % len(ring)]) for i in range(len(ring))]
        self.ys: list[float] = []
        west_xs: list[float] = []
        east_xs: list[float] = []
        y = Y0 - 50.0
        last_w, last_e = 1150.0, 1300.0
        while y <= Y1 + 50.01:
            crossings = []
            for a, b in segs:
                if (a[1] > y) != (b[1] > y):
                    xi = (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]
                    if 600.0 <= xi <= 2200.0:
                        crossings.append(xi)
            crossings.sort()
            chosen = None
            if len(crossings) >= 2:
                best_w = -1.0
                for idx in range(0, len(crossings) - 1, 2):
                    xw, xe = crossings[idx], crossings[idx + 1]
                    w = xe - xw
                    if 45.0 <= w <= 320.0 and w > best_w:
                        best_w = w
                        chosen = (xw, xe)
                if chosen is None:
                    chosen = (crossings[0], crossings[-1])
            if chosen is not None:
                last_w, last_e = chosen
            self.ys.append(y)
            west_xs.append(last_w)
            east_xs.append(last_e)
            y += 10.0

        def smooth_bank(arr: list[float]) -> list[float]:
            n = len(arr)
            med = [sorted(arr[max(0, i - 2) : min(n, i + 3)])[len(arr[max(0, i - 2) : min(n, i + 3)]) // 2] for i in range(n)]
            out = list(med)
            for i in range(1, n - 1):
                out[i] = 0.25 * med[i - 1] + 0.50 * med[i] + 0.25 * med[i + 1]
            return out

        self.west_xs = smooth_bank(west_xs)
        self.east_xs = smooth_bank(east_xs)

    def z_raw(self, x: float, y: float) -> float:
        """Exact Campus_Terrain_Subgrade mesh Z at (x, y) via triangulated BVH downward raycast."""
        key = (int(round(x * 50.0)), int(round(y * 50.0)))
        val = self._cache.get(key)
        if val is not None:
            return val
        hit, _, _, _ = self.bvh.ray_cast(Vector((x, y, 120.0)), Vector((0.0, 0.0, -1.0)), 250.0)
        z = float(hit.z) if hit is not None else -0.020
        self._cache[key] = z
        return z

    def z_datum(self, x: float, y: float) -> float:
        """Continuous datum: exact 0.000 m on flat campus plateau (-0.020 m subgrade),
        smoothly tracking z_raw + 0.020 m down State Street Hill & Wabash Valley!
        """
        return self.z_raw(x, y) + 0.020

    def z_ground_prop(self, x: float, y: float) -> float:
        """Exact ground contact Z for trees/props (0.000 m on flat plateau, exact z_raw on slopes)."""
        zr = self.z_raw(x, y)
        return 0.0 if abs(zr - (-0.020)) < 0.015 else zr

    def bank_xs(self, y: float) -> tuple[float, float]:
        if y <= self.ys[0]:
            return self.west_xs[0], self.east_xs[0]
        if y >= self.ys[-1]:
            return self.west_xs[-1], self.east_xs[-1]
        f = (y - self.ys[0]) / 10.0
        i = int(f)
        if i >= len(self.ys) - 1:
            return self.west_xs[-1], self.east_xs[-1]
        t = f - i
        return (
            self.west_xs[i] + t * (self.west_xs[i + 1] - self.west_xs[i]),
            self.east_xs[i] + t * (self.east_xs[i + 1] - self.east_xs[i]),
        )

    def in_river_or_steep_bank(self, x: float, y: float, pad_m: float = 8.0) -> bool:
        xw, xe = self.bank_xs(y)
        if (xw - pad_m) <= x <= (xe + pad_m):
            return True
        if self.z_raw(x, y) <= -15.40:
            return True
        return False


# ==============================================================================
# SPATIAL MASKS (BUILDINGS + ROADS + PARKING + BRIDGES + WABASH RIVER)
# ==============================================================================
class SpatialMasks:
    """Fast spatial-grid clearance for buildings, roads, parking decks, bridges & Wabash River."""

    def __init__(self, mask_data: dict[str, Any], osm_data: dict[str, Any], terrain: TerrainBVHSampler):
        self.terrain = terrain
        self.cell = 55.0
        self.b_grid: dict[tuple[int, int], list[dict[str, Any]]] = {}
        self.buildings: list[dict[str, Any]] = []
        for b in mask_data["buildings"]:
            bb = b["footprint_bbox_xy_m"]
            if bb[1] >= X0 - 25 and bb[0] <= X1 + 25 and bb[3] >= Y0 - 25 and bb[2] <= Y1 + 25:
                self.buildings.append(b)
                pad = 10.0
                for gx in range(math.floor((bb[0] - pad) / self.cell), math.floor((bb[1] + pad) / self.cell) + 1):
                    for gy in range(math.floor((bb[2] - pad) / self.cell), math.floor((bb[3] + pad) / self.cell) + 1):
                        self.b_grid.setdefault((gx, gy), []).append(b)

        # Roads from OSM
        self.r_grid: dict[tuple[int, int], list[tuple[list[list[float]], float, list[float]]]] = {}
        self.road_count = 0
        for r in osm_data["features"]["roads"]:
            bb = r["bbox_xy_m"]
            if bb[1] < X0 - 25 or bb[0] > X1 + 25 or bb[3] < Y0 - 25 or bb[2] > Y1 + 25:
                continue
            hw_tag = r["tags"].get("highway", "service")
            name = (r["tags"].get("name") or "").lower()
            if any(k in name for k in ("state street", "mitch daniels", "wiggins", "fowler", "river road", "columbia", "south street")):
                half_w = 8.8
            elif "northwestern" in name or "harrison" in name or "williams" in name:
                half_w = 7.4
            elif hw_tag in ("primary", "primary_link"):
                half_w = 8.2
            elif hw_tag in ("secondary", "secondary_link"):
                half_w = 6.8
            elif any(k in name for k in ("grant", "chauncey", "salisbury", "tapawingo", "wood")):
                half_w = 5.4
            elif hw_tag in ("tertiary", "residential", "unclassified"):
                half_w = 4.6
            else:
                half_w = 2.8
            entry = (r["xy_m"], half_w, bb)
            pad = half_w + 3.0
            for gx in range(math.floor((bb[0] - pad) / self.cell), math.floor((bb[1] + pad) / self.cell) + 1):
                for gy in range(math.floor((bb[2] - pad) / self.cell), math.floor((bb[3] + pad) / self.cell) + 1):
                    self.r_grid.setdefault((gx, gy), []).append(entry)
            self.road_count += 1

        # Bridges from OSM (never drape precinct trails/trees across bridge decks or abutments!)
        self.bridge_lines: list[tuple[list[list[float]], float, list[float]]] = []
        for br in osm_data["features"]["bridges"]:
            bb = br["bbox_xy_m"]
            if bb[1] < X0 - 15 or bb[0] > X1 + 15 or bb[3] < Y0 - 15 or bb[2] > Y1 + 15:
                continue
            hw = br["tags"].get("highway", "")
            bw = 9.5 if hw in ("primary", "secondary") else 5.5
            self.bridge_lines.append((br["xy_m"], bw, bb))

        # Parking polygons (OSM + Wave 1 roads_parking_service_curbs.json)
        self.p_grid: dict[tuple[int, int], list[tuple[list[list[float]], list[float]]]] = {}
        self.parking_polys: list[tuple[list[list[float]], list[float]]] = []
        for pk in osm_data["features"]["parking"]:
            bb = pk["bbox_xy_m"]
            if bb[1] < X0 - 10 or bb[0] > X1 + 10 or bb[3] < Y0 - 10 or bb[2] > Y1 + 10:
                continue
            if pk["tags"].get("parking") == "multi-storey":
                continue
            pts = pk.get("xy_m") or []
            if len(pts) >= 4:
                self._add_parking_poly(pts, bb)

        self.curb_count = 0
        for fname in (
            "roads_mitch_daniels_state_curbs.json",
            "roads_central_ns_curbs.json",
            "roads_stadium_northwestern_curbs.json",
            "roads_parking_service_curbs.json",
            "roads_west_south_curbs.json",
        ):
            p = CURBS_DIR / fname
            if not p.is_file():
                continue
            cd = json.loads(p.read_text(encoding="utf-8"))
            if "lot_curb_rings" in cd:
                for ring in cd["lot_curb_rings"]:
                    pts = (ring.get("xy_m") or ring.get("ring_xy_m") or []) if isinstance(ring, dict) else ring
                    if not isinstance(pts, list) or len(pts) < 4:
                        continue
                    xs = [pt[0] for pt in pts]
                    ys = [pt[1] for pt in pts]
                    bb = [min(xs), max(xs), min(ys), max(ys)]
                    if bb[1] >= X0 - 10 and bb[0] <= X1 + 10 and bb[3] >= Y0 - 10 and bb[2] <= Y1 + 10:
                        self._add_parking_poly(pts, bb)
                        self.curb_count += 1
            for key in ("curb_segments", "curbs", "service_drive_curbs"):
                for s in cd.get(key, []):
                    pts = (s.get("xy_m") or []) if isinstance(s, dict) else s
                    if not isinstance(pts, list) or len(pts) < 2:
                        continue
                    xs = [pt[0] for pt in pts]
                    ys = [pt[1] for pt in pts]
                    if max(xs) >= X0 - 10 and min(xs) <= X1 + 10 and max(ys) >= Y0 - 10 and min(ys) <= Y1 + 10:
                        self.curb_count += 1

        log(
            f"SpatialMasks loaded: {len(self.buildings)} local buildings, {self.road_count} roads, "
            f"{len(self.bridge_lines)} bridges, {len(self.parking_polys)} parking decks, {self.curb_count} Wave-1 curbs."
        )

    def _add_parking_poly(self, pts: list[list[float]], bb: list[float]) -> None:
        ring = pts[:-1] if (len(pts) >= 4 and pts[0] == pts[-1]) else pts
        entry = (ring, bb)
        self.parking_polys.append(entry)
        pad = 2.0
        for gx in range(math.floor((bb[0] - pad) / self.cell), math.floor((bb[1] + pad) / self.cell) + 1):
            for gy in range(math.floor((bb[2] - pad) / self.cell), math.floor((bb[3] + pad) / self.cell) + 1):
                self.p_grid.setdefault((gx, gy), []).append(entry)

    def building_dist(self, x: float, y: float) -> tuple[bool, float, str | None]:
        cands = self.b_grid.get((math.floor(x / self.cell), math.floor(y / self.cell)), ())
        min_d = 999.0
        nearest = None
        for b in cands:
            bb = b["footprint_bbox_xy_m"]
            if x < bb[0] - 8.0 or x > bb[1] + 8.0 or y < bb[2] - 8.0 or y > bb[3] + 8.0:
                continue
            poly = b["polygon_xy_m"]
            if point_in_poly(x, y, poly):
                return True, 0.0, b["id"]
            d = point_to_poly_dist(x, y, poly)
            if d < min_d:
                min_d = d
                nearest = b["id"]
        return False, min_d, nearest

    def point_in_any_building(self, x: float, y: float, pad: float = 0.0) -> bool:
        inside, d, _ = self.building_dist(x, y)
        return inside or d < pad

    def point_in_road(self, x: float, y: float, extra_pad: float = 0.35) -> bool:
        cands = self.r_grid.get((math.floor(x / self.cell), math.floor(y / self.cell)), ())
        for pts, hw, bb in cands:
            pad = hw + extra_pad
            if x < bb[0] - pad or x > bb[1] + pad or y < bb[2] - pad or y > bb[3] + pad:
                continue
            if point_to_polyline_dist(x, y, pts) <= pad:
                return True
        return False

    def point_in_bridge(self, x: float, y: float, extra_pad: float = 2.0) -> bool:
        for pts, bw, bb in self.bridge_lines:
            pad = bw + extra_pad
            if x < bb[0] - pad or x > bb[1] + pad or y < bb[2] - pad or y > bb[3] + pad:
                continue
            if point_to_polyline_dist(x, y, pts) <= pad:
                return True
        return False

    def point_in_parking(self, x: float, y: float, pad: float = 0.20) -> bool:
        cands = self.p_grid.get((math.floor(x / self.cell), math.floor(y / self.cell)), ())
        for ring, bb in cands:
            if x < bb[0] - pad or x > bb[1] + pad or y < bb[2] - pad or y > bb[3] + pad:
                continue
            if point_in_poly(x, y, ring):
                return True
            if pad > 0.0 and point_to_poly_dist(x, y, ring) < pad:
                return True
        return False

    def point_blocked_surface(self, x: float, y: float, b_pad: float = 0.08, r_pad: float = 0.30, p_pad: float = 0.20, river_pad: float = 7.0) -> bool:
        return (
            self.terrain.in_river_or_steep_bank(x, y, pad_m=river_pad)
            or self.point_in_any_building(x, y, pad=b_pad)
            or self.point_in_road(x, y, extra_pad=r_pad)
            or self.point_in_parking(x, y, pad=p_pad)
            or self.point_in_bridge(x, y, extra_pad=1.5)
        )

    def nudge_clear_of_buildings(self, x: float, y: float, req_clearance: float) -> tuple[float, float] | None:
        inside, d, bid = self.building_dist(x, y)
        if not inside and d >= req_clearance:
            return (x, y)
        target_b = next((b for b in self.buildings if b["id"] == bid), None)
        if target_b is None:
            return None
        cx, cy = target_b["centroid_xy_m"]
        dx, dy = x - cx, y - cy
        norm = math.hypot(dx, dy)
        if norm < 1e-4:
            return None
        ux, uy = dx / norm, dy / norm
        for step in (0.4, 0.8, 1.2, 1.6, 2.0, 2.5, 3.0, 3.6):
            nx, ny = x + ux * step, y + uy * step
            if not in_precinct(nx, ny, margin=1.0):
                continue
            ins2, d2, _ = self.building_dist(nx, ny)
            if (
                not ins2
                and d2 >= req_clearance
                and not self.point_in_road(nx, ny, 0.5)
                and not self.point_in_parking(nx, ny, 0.4)
                and not self.terrain.in_river_or_steep_bank(nx, ny, 8.0)
                and not self.point_in_bridge(nx, ny, 2.5)
            ):
                return (nx, ny)
        return None


# ==============================================================================
# LIBRARY LINKING & STRICT 0.000m BOUNDARY BISECT FINALIZER
# ==============================================================================
def link_libraries() -> tuple[dict[str, bpy.types.Material], dict[str, bpy.types.Collection], dict[str, bpy.types.Collection]]:
    req_mats = [
        "Mat_Concrete_Sidewalk_Sawcut_5ft",
        "Mat_Concrete_Plaza_ExposedAgg",
        "Mat_Concrete_Curb_Weathered",
        "Mat_Brick_Purdue_Herringbone",
        "Mat_Brick_Purdue_FlemishBond",
        "Mat_Brick_Purdue_SoldierBorder",
        "Mat_Limestone_Bedford_Dressed",
        "Mat_Limestone_Bedford_SplitFace",
        "Mat_Granite_Plaza_Dark",
        "Mat_Turf_Midwest_Lush",
        "Mat_Mulch_Hardwood_Dark",
        "Mat_Soil_Bioswale_Damp",
        "Mat_Gravel_RiverStone_Bioswale",
        "Mat_Asphalt_CycleTrack_Smooth",
    ]
    with bpy.data.libraries.load(str(MAT_LIB), link=True, relative=True) as (src, dst):
        missing = [m for m in req_mats if m not in src.materials]
        if missing:
            raise RuntimeError(f"Missing materials: {missing}")
        dst.materials = req_mats
    mats = {m.name: m for m in dst.materials}

    tree_bases = [
        "Tree_Oak_Red_A", "Tree_Oak_Red_B",
        "Tree_Maple_Sugar_A", "Tree_Maple_Sugar_B",
        "Tree_Sycamore", "Tree_Elm",
        "Tree_HoneyLocust_A", "Tree_HoneyLocust_B",
        "Tree_Ginkgo", "Tree_Crabapple", "Tree_Redbud", "Tree_Serviceberry",
        "Tree_Pine_White", "Tree_Spruce_Norway", "Tree_Arborvitae",
    ]
    req_foliage = [f"{tb}_{lod}" for tb in tree_bases for lod in ("LOD0", "LOD1", "LOD2")]
    req_foliage.extend([
        "Shrub_Boxwood_Hedge", "Shrub_Deciduous_A", "Shrub_Deciduous_B", "Shrub_Deciduous_C",
        "Shrub_Evergreen_A", "Shrub_Evergreen_B",
        "Bioswale_OrnamentalGrass_A", "Bioswale_OrnamentalGrass_B", "Bioswale_OrnamentalGrass_C",
        "Bioswale_Perennial_A", "Bioswale_Perennial_B", "Fern_Cluster",
        "Tree_MulchRing", "Tree_Grate_CastIron",
    ])
    with bpy.data.libraries.load(str(FOLIAGE_LIB), link=True, relative=True) as (src, dst):
        missing = [c for c in req_foliage if c not in src.collections]
        if missing:
            raise RuntimeError(f"Missing foliage collections: {missing}")
        dst.collections = req_foliage
    foliage = {c.name: c for c in dst.collections}

    req_props = [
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
    with bpy.data.libraries.load(str(PROPS_LIB), link=True, relative=True) as (src, dst):
        missing = [c for c in req_props if c not in src.collections]
        if missing:
            raise RuntimeError(f"Missing prop collections: {missing}")
        dst.collections = req_props
    props = {c.name: c for c in dst.collections}

    for lib in bpy.data.libraries:
        rp = Path(bpy.path.abspath(lib.filepath)).resolve()
        if rp == MAT_LIB.resolve():
            lib.filepath = "//../libraries/campus_materials_library.blend"
        elif rp == FOLIAGE_LIB.resolve():
            lib.filepath = "//../libraries/campus_foliage_library.blend"
        elif rp == PROPS_LIB.resolve():
            lib.filepath = "//../libraries/campus_props_library.blend"

    return mats, foliage, props


def finalize_clipped_mesh(
    name: str,
    bm: bmesh.types.BMesh,
    mat_list: list[bpy.types.Material],
    col: bpy.types.Collection,
    source_note: str,
) -> bpy.types.Object:
    """Strictly bisect mesh geometry to exact precinct bounds [X0, X1] x [Y0, Y1] (0.000 m overshoot!)."""
    if len(bm.faces) > 0:
        for plane_co, plane_no in (
            (Vector((X0, 0.0, 0.0)), Vector((-1.0, 0.0, 0.0))),
            (Vector((X1, 0.0, 0.0)), Vector((1.0, 0.0, 0.0))),
            (Vector((0.0, Y0, 0.0)), Vector((0.0, -1.0, 0.0))),
            (Vector((0.0, Y1, 0.0)), Vector((0.0, 1.0, 0.0))),
        ):
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            if geom:
                bmesh.ops.bisect_plane(
                    bm, geom=geom, plane_co=plane_co, plane_no=plane_no, clear_outer=True, clear_inner=False
                )
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    me = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(me)
    bm.free()
    for m in mat_list:
        me.materials.append(m)
    me.update()
    ob = bpy.data.objects.new(name, me)
    ob["source"] = source_note
    col.objects.link(ob)
    return ob


# ==============================================================================
# HARDSCAPE, CHAUNCEY PLAZAS & TAPAWINGO RIVERFRONT OVERLOOK BUILDERS
# ==============================================================================
def add_rect_quad_z(bm: bmesh.types.BMesh, x0: float, x1: float, y0: float, y1: float, z: float, mat_idx: int) -> None:
    if x1 <= x0 + 0.02 or y1 <= y0 + 0.02:
        return
    vs = [bm.verts.new((x0, y0, z)), bm.verts.new((x1, y0, z)), bm.verts.new((x1, y1, z)), bm.verts.new((x0, y1, z))]
    try:
        f = bm.faces.new(vs)
        f.material_index = mat_idx
    except ValueError:
        pass


def add_box(
    bm: bmesh.types.BMesh, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float,
    mat_side: int, mat_top: int | None = None
) -> None:
    if x1 <= x0 + 0.01 or y1 <= y0 + 0.01 or z1 <= z0 + 0.005:
        return
    if mat_top is None:
        mat_top = mat_side
    b = [bm.verts.new((x0, y0, z0)), bm.verts.new((x1, y0, z0)), bm.verts.new((x1, y1, z0)), bm.verts.new((x0, y1, z0))]
    t = [bm.verts.new((x0, y0, z1)), bm.verts.new((x1, y0, z1)), bm.verts.new((x1, y1, z1)), bm.verts.new((x0, y1, z1))]
    for verts, midx in (
        ((t[0], t[1], t[2], t[3]), mat_top),
        ((b[0], b[1], t[1], t[0]), mat_side),
        ((b[1], b[2], t[2], t[1]), mat_side),
        ((b[2], b[3], t[3], t[2]), mat_side),
        ((b[3], b[0], t[0], t[3]), mat_side),
    ):
        try:
            f = bm.faces.new(verts)
            f.material_index = midx
        except ValueError:
            pass


def add_clipped_grid_patch(
    bm: bmesh.types.BMesh,
    gx0: float, gx1: float, gy0: float, gy1: float,
    cell: float, dz: float, mat_idx: int,
    masks: SpatialMasks,
    terrain: TerrainBVHSampler,
    exclude_rects: list[tuple[float, float, float, float]] | None = None,
    building_pad: float = 0.08,
    fixed_z: float | None = None,
) -> None:
    gx0 = max(X0, gx0)
    gx1 = min(X1 - 0.02, gx1)
    gy0 = max(Y0, gy0)
    gy1 = min(Y1 - 0.02, gy1)
    if gx1 <= gx0 or gy1 <= gy0:
        return
    nx = max(1, int(math.ceil((gx1 - gx0) / cell)))
    ny = max(1, int(math.ceil((gy1 - gy0) / cell)))
    dx = (gx1 - gx0) / nx
    dy = (gy1 - gy0) / ny
    ex = exclude_rects or []
    for i in range(nx):
        cx0 = gx0 + i * dx
        cx1 = cx0 + dx
        mx = 0.5 * (cx0 + cx1)
        for j in range(ny):
            cy0 = gy0 + j * dy
            cy1 = cy0 + dy
            my = 0.5 * (cy0 + cy1)
            if masks.point_blocked_surface(mx, my, b_pad=building_pad, r_pad=0.30, p_pad=0.25):
                continue
            if any(rx0 <= mx <= rx1 and ry0 <= my <= ry1 for rx0, rx1, ry0, ry1 in ex):
                continue
            bad_corner = False
            for px, py in (
                (cx0 + 0.05, cy0 + 0.05),
                (cx1 - 0.05, cy0 + 0.05),
                (cx1 - 0.05, cy1 - 0.05),
                (cx0 + 0.05, cy1 - 0.05),
            ):
                if masks.point_in_any_building(px, py, pad=0.0):
                    bad_corner = True
                    break
            if bad_corner:
                continue
            if fixed_z is not None:
                add_rect_quad_z(bm, cx0, cx1, cy0, cy1, fixed_z, mat_idx)
            else:
                vs = [
                    bm.verts.new((cx0, cy0, terrain.z_datum(cx0, cy0) + dz)),
                    bm.verts.new((cx1, cy0, terrain.z_datum(cx1, cy0) + dz)),
                    bm.verts.new((cx1, cy1, terrain.z_datum(cx1, cy1) + dz)),
                    bm.verts.new((cx0, cy1, terrain.z_datum(cx0, cy1) + dz)),
                ]
                try:
                    f = bm.faces.new(vs)
                    f.material_index = mat_idx
                except ValueError:
                    pass


def build_limestone_seatwall_planter(
    bm: bmesh.types.BMesh,
    rx0: float, rx1: float, ry0: float, ry1: float,
    z_base_datum: float,
    wall_w: float,
    mat_veneer: int, mat_coping: int, mat_mulch: int,
    mat_gravel: int, mat_curb: int,
    mat_collar: int = 0,
    open_sides: set[str] | None = None,
    deep_skirt: float = 0.04,
) -> None:
    """Tiered 0.51 m Indiana Bedford limestone seatwall enclosing a raised dark-mulch
    planting bed (+0.125 m above local datum) with flush 0.95 m concrete collar apron.
    """
    opens = open_sides or set()
    ix0, ix1 = rx0 + wall_w, rx1 - wall_w
    iy0, iy1 = ry0 + wall_w, ry1 - wall_w
    z_bed = z_base_datum + 0.125
    add_rect_quad_z(bm, ix0 - 0.05, ix1 + 0.05, iy0 - 0.05, iy1 + 0.05, z_bed, mat_mulch)
    gx0, gx1 = ix0 + 0.75, ix1 - 0.75
    gy0, gy1 = iy0 + 0.75, iy1 - 0.75
    if gx1 > gx0 + 0.5 and gy1 > gy0 + 0.5:
        add_rect_quad_z(bm, gx0, gx1, gy0, gy1, z_bed + 0.004, mat_gravel)

    # Low concrete inner curb (+0.165 m) embedded down by deep_skirt
    c_w = 0.18
    z_bot = z_base_datum - deep_skirt
    add_box(bm, rx0, rx1, ry0, ry0 + c_w, z_bot, z_base_datum + DZ_CURB + 0.015, mat_curb)
    add_box(bm, rx0, rx1, ry1 - c_w, ry1, z_bot, z_base_datum + DZ_CURB + 0.015, mat_curb)
    add_box(bm, rx0, rx0 + c_w, ry0 + c_w, ry1 - c_w, z_bot, z_base_datum + DZ_CURB + 0.015, mat_curb)
    add_box(bm, rx1 - c_w, rx1, ry0 + c_w, ry1 - c_w, z_bot, z_base_datum + DZ_CURB + 0.015, mat_curb)

    # Flush outer collar apron (0.95 m wide, ZERO green grass slivers!)
    ap = 0.95
    z_col = z_base_datum + DZ_PLAZA_BASE - 0.001
    add_rect_quad_z(bm, rx0 - ap, rx1 + ap, ry0 - ap, ry0 + 0.15, z_col, mat_collar)
    add_rect_quad_z(bm, rx0 - ap, rx1 + ap, ry1 - 0.15, ry1 + ap, z_col, mat_collar)
    add_rect_quad_z(bm, rx0 - ap, rx0 + 0.15, ry0, ry1, z_col, mat_collar)
    add_rect_quad_z(bm, rx1 - 0.15, rx1 + ap, ry0, ry1, z_col, mat_collar)

    # Tiered split-face limestone veneer + overhanging dressed coping (+0.51 m)
    z_vtop = z_base_datum + 0.415
    z_ctop = z_base_datum + DZ_SEATWALL_TOP
    ov = 0.035

    def wall_seg(ax0: float, ax1: float, ay0: float, ay1: float) -> None:
        add_box(bm, ax0, ax1, ay0, ay1, z_bot, z_vtop, mat_veneer)
        add_box(bm, ax0 - ov, ax1 + ov, ay0 - ov, ay1 + ov, z_vtop, z_ctop, mat_coping, mat_coping)

    if "S" not in opens:
        wall_seg(rx0, rx1, ry0, ry0 + wall_w)
    if "N" not in opens:
        wall_seg(rx0, rx1, ry1 - wall_w, ry1)
    if "W" not in opens:
        wall_seg(rx0, rx0 + wall_w, ry0 + wall_w, ry1 - wall_w)
    if "E" not in opens:
        wall_seg(rx1 - wall_w, rx1, ry0 + wall_w, ry1 - wall_w)


def build_hero_plazas_and_overlook(
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
    masks: SpatialMasks,
    terrain: TerrainBVHSampler,
) -> tuple[list[tuple[float, float, float, float, float]], list[tuple[float, float, float, float]], float]:
    """Build Rawls Hall Plazas, Chauncey Square Urban Plaza, and Tapawingo Park / Myers Bridge
    West Riverfront Overlook Terrace.
    Returns (planter_specs_with_z, hero_paved_rects, overlook_z).
    """
    mat_list = [
        mats["Mat_Concrete_Sidewalk_Sawcut_5ft"],  # 0
        mats["Mat_Concrete_Plaza_ExposedAgg"],     # 1
        mats["Mat_Brick_Purdue_Herringbone"],      # 2
        mats["Mat_Brick_Purdue_FlemishBond"],      # 3
        mats["Mat_Brick_Purdue_SoldierBorder"],    # 4
        mats["Mat_Limestone_Bedford_Dressed"],     # 5
        mats["Mat_Limestone_Bedford_SplitFace"],   # 6
        mats["Mat_Granite_Plaza_Dark"],            # 7
        mats["Mat_Concrete_Curb_Weathered"],       # 8
        mats["Mat_Mulch_Hardwood_Dark"],           # 9
        mats["Mat_Soil_Bioswale_Damp"],            # 10
        mats["Mat_Gravel_RiverStone_Bioswale"],    # 11
    ]
    bm = bmesh.new()

    # Exact level elevation for Tapawingo / Myers Bridge West Overlook Plaza
    # (sample highest corner of [1202, 1230] x [-826, -798] + 0.14 m so the concrete terrace
    # sits level and proud with a deep retaining skirt embedded 1.4 m into the floodplain slope!)
    ov_x0, ov_x1, ov_y0, ov_y1 = 1202.0, 1230.0, -826.0, -798.0
    ov_samples = [
        terrain.z_raw(px, py)
        for px in (ov_x0, 0.5 * (ov_x0 + ov_x1), ov_x1)
        for py in (ov_y0, 0.5 * (ov_y0 + ov_y1), ov_y1)
    ]
    overlook_z = max(ov_samples) + 0.14
    log(f"Tapawingo / Myers Bridge Overlook Terrace level Z = {overlook_z:.2f} m (terrain range {min(ov_samples):.2f}..{max(ov_samples):.2f} m)")

    # 1. Tiered Bedford Limestone Seatwall Planters (log each accepted/skipped for 100% visibility)
    planter_candidates = [
        # Rawls Hall East Courtyard & South Entry Terrace limestone seatwalls (Z=0.000 flat campus)
        ("Rawls_E", 376.5, 384.5, -428.0, -400.0, 0.0, {"E"}, 0.05),
        ("Rawls_S", 344.0, 372.0, -448.0, -440.5, 0.0, {"S"}, 0.05),
        # Chauncey Square Urban Plaza (between University Book Store & Chauncey Village on W State St!)
        ("Chauncey_N", 340.0, 366.0, -356.0, -347.0, 0.0, {"N"}, 0.05),
        ("Chauncey_E", 372.0, 382.0, -366.0, -342.0, 0.0, {"E"}, 0.05),
        # Tapawingo Park / Myers Pedestrian Bridge Overlook limestone garden bed!
        ("Tapawingo_W", 1204.5, 1213.5, -823.5, -800.5, overlook_z, {"W"}, 1.40),
    ]
    valid_planters: list[tuple[float, float, float, float, float]] = []
    for pname, rx0, rx1, ry0, ry1, z_dat, opens, skirt in planter_candidates:
        ok = True
        for sx in (rx0 - 0.5, 0.5 * (rx0 + rx1), rx1 + 0.5):
            for sy in (ry0 - 0.5, 0.5 * (ry0 + ry1), ry1 + 0.5):
                if masks.point_in_any_building(sx, sy, pad=0.9) or masks.point_in_road(sx, sy, extra_pad=0.6) or terrain.in_river_or_steep_bank(sx, sy, pad_m=7.0):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            valid_planters.append((rx0, rx1, ry0, ry1, z_dat))
            build_limestone_seatwall_planter(
                bm, rx0, rx1, ry0, ry1, z_base_datum=z_dat, wall_w=0.48,
                mat_veneer=6, mat_coping=5, mat_mulch=9, mat_gravel=11, mat_curb=8,
                mat_collar=0, open_sides=opens, deep_skirt=skirt,
            )
            log(f"  Planter OK: {pname}")
        else:
            log(f"  Planter skipped: {pname}")

    ex_2d = [(p[0], p[1], p[2], p[3]) for p in valid_planters]

    # 2. Chauncey Village & Rawls Hall Flat Campus Plazas (Z = +0.030 m)
    hero_zones = [
        # Rawls Hall surrounding concrete plazas (North W State frontage, East courtyard, South plaza)
        (288.0, 389.5, -452.0, -384.0, 2.0, 0),
        # Chauncey Square pedestrian plaza north of W State St (between Book Store & Chauncey Row)
        (325.0, 392.0, -374.0, -328.0, 2.2, 0),
        # W State St / Chauncey Village broad commercial sidewalks (X=388..570, Y=-420..-366)
        (388.0, 568.0, -420.0, -364.0, 2.4, 0),
    ]
    hero_paved_rects: list[tuple[float, float, float, float]] = []
    for gx0, gx1, gy0, gy1, cell, midx in hero_zones:
        hero_paved_rects.append((gx0, gx1, gy0, gy1))
        add_clipped_grid_patch(bm, gx0, gx1, gy0, gy1, cell, DZ_PLAZA_BASE, midx, masks, terrain, exclude_rects=ex_2d, building_pad=0.08, fixed_z=DZ_PLAZA_BASE)

    # Flush Z=+0.003 m drip-line concrete sub-aprons under Rawls Hall & Book Store (zero wall-edge green slivers!)
    add_rect_quad_z(bm, 293.0, 373.2, -435.0, -387.8, 0.003, 0)
    add_rect_quad_z(bm, 291.5, 327.5, -369.5, -329.0, 0.003, 0)

    # 3. Purdue Red Brick Herringbone Carpets & Exterior Soldier Borders (Z = +0.033 m)
    brick_inlays = [
        # Rawls Hall East & South brick entry carpets + W State St north promenade brick runner
        (372.5, 376.0, -432.0, -390.0, 2),
        (336.0, 384.0, -440.5, -434.2, 2),
        (294.0, 374.0, -388.5, -385.5, 4),
        # Chauncey Square central Flemish-bond red brick plaza panel + exposed-agg trim
        (338.0, 372.0, -369.0, -338.0, 3),
        (328.0, 338.0, -369.0, -338.0, 1),
    ]
    for bx0, bx1, by0, by1, midx in brick_inlays:
        add_clipped_grid_patch(bm, bx0, bx1, by0, by1, 1.8, DZ_PLAZA_INLAY, midx, masks, terrain, exclude_rects=ex_2d, building_pad=0.14, fixed_z=DZ_PLAZA_INLAY)

    # 4. Tapawingo Park / John T. Myers Pedestrian Bridge West Overlook Terrace (Solid Grounded Slab + Brick Inlay!)
    hero_paved_rects.append((ov_x0, ov_x1, ov_y0, ov_y1))
    # Solid retaining concrete deck embedded 1.4 m below overlook_z so ZERO floating edges occur on floodplain slope!
    add_box(bm, ov_x0, ov_x1, ov_y0, ov_y1, overlook_z - 1.40, overlook_z + DZ_PLAZA_BASE, 8, 0)
    # Central Purdue red herringbone brick overlook promenade carpet facing Myers Pedestrian Bridge!
    add_rect_quad_z(bm, 1214.0, 1228.5, -823.0, -801.0, overlook_z + DZ_PLAZA_INLAY, 2)
    # Dark granite riverfront coping rim along east overlook edge facing the Wabash River
    add_box(bm, 1228.5, 1230.2, ov_y0, ov_y1, overlook_z - 1.40, overlook_z + DZ_PLAZA_INLAY + 0.012, 7, 7)

    ob = finalize_clipped_mesh(
        "ChaunceyRiverfront_Hero_Plazas_And_Overlook",
        bm, mat_list, col,
        "Rawls Hall + Chauncey Village + Tapawingo Park Myers Bridge Overlook",
    )
    log(f"Built {ob.name}: {len(ob.data.polygons):,} faces, {len(valid_planters)} limestone seatwall planters")
    return valid_planters, hero_paved_rects, overlook_z


def build_draped_walks_turf_and_beds(
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
    osm_data: dict[str, Any],
    arb_data: dict[str, Any],
    masks: SpatialMasks,
    terrain: TerrainBVHSampler,
    hero_paved_rects: list[tuple[float, float, float, float]],
    planter_rects: list[tuple[float, float, float, float, float]],
) -> list[list[list[float]]]:
    """Build all terrain-draped OSM walkways & Wabash Heritage Trail, park/turf parcels,
    and Arboretum mass-planting mulch beds — strictly bisected to exact precinct bounds!
    Returns list of OSM wood/forest/scrub rings for natural riparian woodland instancing.
    """
    # ------------------------------------------------------------------
    # 1. Terrain-Draped OSM Walkways & Wabash Heritage Trail (1,358 ways)
    # ------------------------------------------------------------------
    w_mats = [
        mats["Mat_Concrete_Sidewalk_Sawcut_5ft"],  # 0 concrete sidewalk / footway
        mats["Mat_Brick_Purdue_Herringbone"],      # 1 brick / paving_stones
        mats["Mat_Asphalt_CycleTrack_Smooth"],     # 2 Wabash Heritage Trail / cycleway
        mats["Mat_Concrete_Curb_Weathered"],       # 3 steps
        mats["Mat_Brick_Purdue_SoldierBorder"],    # 4 exterior-only border (at Z_WALK - 0.002)
    ]
    bm_w = bmesh.new()
    walk_ways_built = 0

    for w in osm_data["features"]["walkways"]:
        bb = w["bbox_xy_m"]
        if bb[1] < X0 or bb[0] >= X1 or bb[3] < Y0 or bb[2] >= Y1:
            continue
        tags = w["tags"]
        # Skip bridge decks (already built architecturally in campus_terrain.blend!)
        if tags.get("bridge") in ("yes", "viaduct", "footbridge") or w["id"] in (74495157, 907151248):
            continue
        pts = w["xy_m"]
        if len(pts) < 2:
            continue
        hw = tags.get("highway", "footway")
        name_low = (tags.get("name") or "").lower()
        surf = (tags.get("surface") or "").lower()
        is_heritage = "wabash heritage" in name_low

        if hw == "steps":
            midx, width = 3, 2.4
        elif is_heritage or hw == "cycleway" or surf == "asphalt":
            midx, width = 2, (3.4 if is_heritage else 3.0)
        elif surf in ("paving_stones", "brick", "cobblestone"):
            midx, width = 1, 3.0
        else:
            midx, width = 0, (3.0 if hw == "pedestrian" else 2.4)

        seg_added = False
        for a_pt, b_pt in zip(pts, pts[1:]):
            clipped = clip_segment_box((a_pt[0], a_pt[1]), (b_pt[0], b_pt[1]), X0, X1 - 0.02, Y0, Y1 - 0.02)
            if clipped is None:
                continue
            ca, cb = clipped
            seg_len = math.hypot(cb[0] - ca[0], cb[1] - ca[1])
            if seg_len < 0.25:
                continue
            # Subdivide to 4-6 m along slopes so trail drapes smoothly onto State St Hill & valley!
            step_m = 4.5 if (ca[0] > 620.0 or cb[0] > 620.0) else 6.0
            n_sub = max(1, int(math.ceil(seg_len / step_m)))
            ux, uy = (cb[0] - ca[0]) / seg_len, (cb[1] - ca[1]) / seg_len
            nx, ny = -uy * (width * 0.5), ux * (width * 0.5)
            for s in range(n_sub):
                t0_s, t1_s = s / n_sub, (s + 1) / n_sub
                p0x, p0y = ca[0] + (cb[0] - ca[0]) * t0_s, ca[1] + (cb[1] - ca[1]) * t0_s
                p1x, p1y = ca[0] + (cb[0] - ca[0]) * t1_s, ca[1] + (cb[1] - ca[1]) * t1_s
                mx, my = 0.5 * (p0x + p1x), 0.5 * (p0y + p1y)
                if masks.point_blocked_surface(mx, my, b_pad=0.10, r_pad=0.35, p_pad=0.25, river_pad=5.5):
                    continue
                if any(rx0 <= mx <= rx1 and ry0 <= my <= ry1 for rx0, rx1, ry0, ry1, _ in planter_rects):
                    continue
                # Suppress duplicate/diagonal concrete/asphalt walks overlapping Tapawingo Overlook solid deck perimeter
                if 1197.0 <= mx <= 1234.0 and -829.0 <= my <= -795.0:
                    continue
                in_valley = mx > 660.0
                dz = DZ_TRAIL_VALLEY if in_valley else (DZ_WALK + (0.001 if midx == 2 else 0.0))
                corners = [
                    (p0x + nx, p0y + ny),
                    (p0x - nx, p0y - ny),
                    (p1x - nx, p1y - ny),
                    (p1x + nx, p1y + ny),
                ]
                vs = [bm_w.verts.new((cx, cy, terrain.z_datum(cx, cy) + dz)) for cx, cy in corners]
                try:
                    f = bm_w.faces.new(vs)
                    f.material_index = midx
                    seg_added = True
                except ValueError:
                    pass
                # Add exterior-only red-brick soldier borders at Z_WALK - 0.002 along flat Chauncey walks (X < 580)
                if (not in_valley) and midx == 0 and mx < 580.0 and width >= 2.4:
                    bw = 0.32
                    for sgn in (-1.0, 1.0):
                        ox0 = p0x + sgn * (nx + (-uy) * (bw if sgn > 0 else 0.0))
                        # Simpler: extend outward from walk edge by bw with 0.02 m tuck under concrete walk!
                        ex_a0 = (p0x + sgn * nx * 0.98, p0y + sgn * ny * 0.98)
                        ex_b0 = (p0x + sgn * (nx + (-uy) * bw), p0y + sgn * (ny + ux * bw))
                        ex_b1 = (p1x + sgn * (nx + (-uy) * bw), p1y + sgn * (ny + ux * bw))
                        ex_a1 = (p1x + sgn * nx * 0.98, p1y + sgn * ny * 0.98)
                        bmx = 0.5 * (ex_b0[0] + ex_b1[0])
                        bmy = 0.5 * (ex_b0[1] + ex_b1[1])
                        if masks.point_blocked_surface(bmx, bmy, b_pad=0.08, r_pad=0.30, p_pad=0.20):
                            continue
                        bvs = [bm_w.verts.new((px, py, DZ_BORDER)) for px, py in (ex_a0, ex_b0, ex_b1, ex_a1)]
                        try:
                            fb = bm_w.faces.new(bvs)
                            fb.material_index = 4
                        except ValueError:
                            pass
        if seg_added:
            walk_ways_built += 1

    ob_w = finalize_clipped_mesh(
        "ChaunceyRiverfront_Walkways_And_HeritageTrail",
        bm_w, w_mats, col,
        "OSM Walkways & Wabash Heritage Trail draped to Campus_Terrain_Subgrade",
    )
    log(f"Built {ob_w.name}: {len(ob_w.data.polygons):,} faces from {walk_ways_built} walkways/trails")

    # ------------------------------------------------------------------
    # 2. Terrain-Draped OSM Park & Lawn Parcels (Tapawingo, Tommy Johnston, Lincoln, etc.)
    #    + Collect Wood / Forest / Scrub Rings for Riparian Woodland Canopy!
    # ------------------------------------------------------------------
    bm_g = bmesh.new()
    grass_built = 0
    wood_rings: list[list[list[float]]] = []

    for lc in osm_data["features"]["landcover"]:
        bb = lc["bbox_xy_m"]
        if bb[1] < X0 or bb[0] >= X1 or bb[3] < Y0 or bb[2] >= Y1:
            continue
        if not lc["is_closed"] or len(lc["xy_m"]) < 4:
            continue
        tags = lc["tags"]
        if tags.get("natural") in ("wood", "scrub") or tags.get("landuse") == "forest":
            wood_rings.append(lc["xy_m"][:-1])
            continue
        if tags.get("landuse") not in ("grass", "meadow", "recreation_ground") and tags.get("leisure") not in ("park", "garden"):
            continue
        ring = clip_polygon_box(lc["xy_m"][:-1], X0, X1 - 0.02, Y0, Y1 - 0.02)
        if len(ring) < 3:
            continue
        # For large valley parks (like Tapawingo Park 283273621), drape on a clean 10m clipped grid
        # so turf follows State St Hill / floodplain contours smoothly with ZERO floating triangles!
        xs_r = [p[0] for p in ring]
        ys_r = [p[1] for p in ring]
        if max(xs_r) > 650.0 and (max(xs_r) - min(xs_r) > 40.0 or max(ys_r) - min(ys_r) > 40.0):
            poly_list = [[p[0], p[1]] for p in ring]
            step = 12.0
            nx = max(1, int(math.ceil((max(xs_r) - min(xs_r)) / step)))
            ny = max(1, int(math.ceil((max(ys_r) - min(ys_r)) / step)))
            dx = (max(xs_r) - min(xs_r)) / nx
            dy = (max(ys_r) - min(ys_r)) / ny
            added_any = False
            for i in range(nx):
                cx0 = min(xs_r) + i * dx
                cx1 = cx0 + dx
                mx = 0.5 * (cx0 + cx1)
                for j in range(ny):
                    cy0 = min(ys_r) + j * dy
                    cy1 = cy0 + dy
                    my = 0.5 * (cy0 + cy1)
                    if not point_in_poly(mx, my, poly_list):
                        continue
                    if masks.point_blocked_surface(mx, my, b_pad=0.10, r_pad=0.40, p_pad=0.30, river_pad=8.5):
                        continue
                    if 1200.0 <= mx <= 1232.0 and -828.0 <= my <= -796.0:
                        continue
                    vs = [
                        bm_g.verts.new((px, py, terrain.z_datum(px, py) + 0.032))
                        for px, py in ((cx0, cy0), (cx1, cy0), (cx1, cy1), (cx0, cy1))
                    ]
                    try:
                        bm_g.faces.new(vs)
                        added_any = True
                    except ValueError:
                        pass
            if added_any:
                grass_built += 1
            continue

        tris = tessellate_polygon([[Vector((p[0], p[1], 0.0)) for p in ring]])
        if not tris:
            continue
        added_any = False
        for t in tris:
            pts_tri = [ring[idx] for idx in t]
            tcx = (pts_tri[0][0] + pts_tri[1][0] + pts_tri[2][0]) / 3.0
            tcy = (pts_tri[0][1] + pts_tri[1][1] + pts_tri[2][1]) / 3.0
            if masks.point_blocked_surface(tcx, tcy, b_pad=0.06, r_pad=0.30, p_pad=0.25, river_pad=8.0):
                continue
            if any(rx0 - 0.10 <= tcx <= rx1 + 0.10 and ry0 - 0.10 <= tcy <= ry1 + 0.10 for rx0, rx1, ry0, ry1, _ in planter_rects):
                continue
            dz = 0.032 if tcx > 650.0 else DZ_LAWN
            vs = [bm_g.verts.new((p[0], p[1], terrain.z_datum(p[0], p[1]) + dz)) for p in pts_tri]
            try:
                bm_g.faces.new(vs)
                added_any = True
            except ValueError:
                pass
        if added_any:
            grass_built += 1

    ob_g = finalize_clipped_mesh(
        "ChaunceyRiverfront_Parks_And_Turf",
        bm_g, [mats["Mat_Turf_Midwest_Lush"]], col,
        "OSM Parks & Lawns draped to Campus_Terrain_Subgrade",
    )
    log(f"Built {ob_g.name}: {len(ob_g.data.polygons):,} faces from {grass_built} parks/parcels; collected {len(wood_rings)} wood polygons")

    # ------------------------------------------------------------------
    # 3. Purdue Arboretum Mass-Planting Mulch Beds (41 beds on east campus edge)
    # ------------------------------------------------------------------
    bm_m = bmesh.new()
    beds_built = 0
    for mp in arb_data["mass_plantings"]:
        if mp["precinct"] != PRECINCT_ID or not mp.get("rings_xy_m"):
            continue
        raw_ring = mp["rings_xy_m"][0]
        if len(raw_ring) < 4:
            continue
        ring = clip_polygon_box(raw_ring[:-1], X0, X1 - 0.05, Y0, Y1 - 0.05)
        if len(ring) < 3:
            continue
        tris = tessellate_polygon([[Vector((p[0], p[1], 0.0)) for p in ring]])
        if not tris:
            continue
        added = False
        for t in tris:
            pts_tri = [ring[idx] for idx in t]
            tcx = (pts_tri[0][0] + pts_tri[1][0] + pts_tri[2][0]) / 3.0
            tcy = (pts_tri[0][1] + pts_tri[1][1] + pts_tri[2][1]) / 3.0
            if masks.point_blocked_surface(tcx, tcy, b_pad=0.10, r_pad=0.40, p_pad=0.35):
                continue
            vs = [bm_m.verts.new((p[0], p[1], terrain.z_datum(p[0], p[1]) + DZ_MULCH_BED)) for p in pts_tri]
            try:
                bm_m.faces.new(vs)
                added = True
            except ValueError:
                pass
        if added:
            beds_built += 1

    ob_m = finalize_clipped_mesh(
        "ChaunceyRiverfront_Arboretum_MulchBeds",
        bm_m, [mats["Mat_Mulch_Hardwood_Dark"]], col,
        "Purdue Arboretum Mass Plantings in Chauncey/East Campus",
    )
    log(f"Built {ob_m.name}: {len(ob_m.data.polygons):,} faces from {beds_built} Arboretum beds")
    return wood_rings


# ==============================================================================
# MULTI-LOD FOLIAGE & RIPARIAN WOODLAND INSTANCING (100% LINKED INSTANCES)
# ==============================================================================
def select_tree_collection(
    text: str, habit: str, oid: int, foliage: dict[str, bpy.types.Collection], lod: str
) -> tuple[bpy.types.Collection, bool]:
    if "shrub" in habit and "tree" not in habit:
        if any(k in text for k in ("boxwood", "buxus", "yew", "taxus", "holly", "ilex")):
            return foliage["Shrub_Boxwood_Hedge"], True
        if any(k in text for k in ("juniper", "arborvitae", "spruce", "pine", "evergreen")):
            return foliage["Shrub_Evergreen_A" if oid % 2 == 0 else "Shrub_Evergreen_B"], True
        return foliage[["Shrub_Deciduous_A", "Shrub_Deciduous_B", "Shrub_Deciduous_C"][oid % 3]], True

    if any(k in text for k in ("sycamore", "planetree", "platanus")):
        key = f"Tree_Sycamore_{lod}"
    elif any(k in text for k in ("honeylocust", "honey locust", "gleditsia", "coffeetree", "yellowwood")):
        key = f"Tree_HoneyLocust_{'A' if oid % 2 == 0 else 'B'}_{lod}"
    elif any(k in text for k in ("ginkgo", "baldcypress", "taxodium")):
        key = f"Tree_Ginkgo_{lod}"
    elif any(k in text for k in ("oak", "quercus")):
        key = f"Tree_Oak_Red_{'A' if oid % 2 == 0 else 'B'}_{lod}"
    elif any(k in text for k in ("maple", "acer", "sweetgum", "tuliptree", "black gum")):
        key = f"Tree_Maple_Sugar_{'A' if oid % 2 == 0 else 'B'}_{lod}"
    elif any(k in text for k in ("elm", "ulmus", "zelkova", "hackberry", "beech", "hornbeam")):
        key = f"Tree_Elm_{lod}"
    elif any(k in text for k in ("redbud", "cercis")):
        key = f"Tree_Redbud_{lod}"
    elif any(k in text for k in ("serviceberry", "amelanchier", "dogwood", "cornus")):
        key = f"Tree_Serviceberry_{lod}"
    elif any(k in text for k in ("crabapple", "malus", "hawthorn", "magnolia", "cherry", "plum", "pear", "lilac")):
        key = f"Tree_Crabapple_{lod}"
    elif any(k in text for k in ("arborvitae", "thuja", "juniper", "cedar")):
        key = f"Tree_Arborvitae_{lod}"
    elif any(k in text for k in ("spruce", "picea", "fir", "hemlock")):
        key = f"Tree_Spruce_Norway_{lod}"
    elif any(k in text for k in ("pine", "pinus")):
        key = f"Tree_Pine_White_{lod}"
    else:
        key = f"Tree_Oak_Red_{'A' if oid % 2 == 0 else 'B'}_{lod}"
    return foliage[key], False


def place_collection_instance(
    col: bpy.types.Collection,
    name: str,
    asset_col: bpy.types.Collection,
    loc: tuple[float, float, float],
    rot_z: float = 0.0,
    scale: tuple[float, float, float] = (1.0, 1.0, 1.0),
    meta: dict[str, Any] | None = None,
) -> bpy.types.Object:
    ob = bpy.data.objects.new(name, None)
    ob.instance_type = "COLLECTION"
    ob.instance_collection = asset_col
    ob.location = loc
    ob.rotation_euler = (0.0, 0.0, rot_z)
    ob.scale = scale
    if meta:
        for k, v in meta.items():
            if v is not None:
                ob[k] = v
    col.objects.link(ob)
    return ob


def place_all_vegetation(
    col: bpy.types.Collection,
    foliage: dict[str, bpy.types.Collection],
    arb_data: dict[str, Any],
    osm_data: dict[str, Any],
    foliage_manifest: dict[str, Any],
    masks: SpatialMasks,
    terrain: TerrainBVHSampler,
    planter_rects: list[tuple[float, float, float, float, float]],
    hero_paved_rects: list[tuple[float, float, float, float]],
    wood_rings: list[list[list[float]]],
    monolith_anchors: list[tuple[float, float]],
) -> tuple[dict[str, int], list[tuple[float, float]]]:
    bounds_by_col = {a["collection"]: a["bounds_xyz_m"] for a in foliage_manifest["assets"]}
    stats = {
        "trees_lod0": 0, "trees_lod1": 0, "trees_lod2": 0,
        "osm_trees": 0, "riparian_woodland": 0,
        "shrubs": 0, "grates": 0, "mulch_rings": 0, "planter_plants": 0, "bed_shrubs": 0, "skipped_blocked": 0,
    }
    placed_tree_xy: list[tuple[float, float]] = []
    tree_grid: dict[tuple[int, int], list[tuple[float, float]]] = {}

    def register_tree(tx: float, ty: float) -> None:
        placed_tree_xy.append((tx, ty))
        tree_grid.setdefault((int(tx // 12), int(ty // 12)), []).append((tx, ty))

    def has_nearby_tree(x: float, y: float, min_d: float) -> bool:
        md2 = min_d * min_d
        gx, gy = int(x // 12), int(y // 12)
        for ix in (gx - 1, gx, gx + 1):
            for iy in (gy - 1, gy, gy + 1):
                for tx, ty in tree_grid.get((ix, iy), ()):
                    if (x - tx) ** 2 + (y - ty) ** 2 < md2:
                        return True
        return False

    def in_protected_corridor(x: float, y: float) -> bool:
        # Keep Myers Bridge overlook deck central brick promenade & Rawls/Chauncey monolith halos clear!
        if 1213.0 <= x <= 1231.0 and -825.0 <= y <= -799.0:
            return True
        if any(math.hypot(x - mx, y - my) < 4.5 for mx, my in monolith_anchors):
            return True
        return False

    def all_four_grate_corners_paved(px: float, py: float) -> bool:
        if px > 650.0:
            return False
        for dx, dy in ((-0.75, -0.75), (0.75, -0.75), (0.75, 0.75), (-0.75, 0.75)):
            qx, qy = px + dx, py + dy
            if not any(hx0 <= qx <= hx1 and hy0 <= qy <= hy1 for hx0, hx1, hy0, hy1 in hero_paved_rects):
                return False
        return True

    # 1. All 103 Purdue Arboretum Plants in Chauncey / East Campus Edge
    for p in arb_data["plants"]:
        if p["precinct"] != PRECINCT_ID:
            continue
        x, y = p["xy_m"]
        if not in_precinct(x, y, margin=1.2):
            continue
        in_hero_lod0 = (280.0 <= x <= 420.0 and -455.0 <= y <= -325.0)
        lod = "LOD0" if in_hero_lod0 else ("LOD1" if x < 700.0 else "LOD2")
        text = f"{(p.get('common_name') or '').lower()} {(p.get('genus') or '').lower()}"
        habit = (p.get("habit") or "").lower()
        oid = int(p["objectid"])
        asset_col, is_shrub = select_tree_collection(text, habit, oid, foliage, lod=lod)
        cleared = masks.nudge_clear_of_buildings(x, y, 0.80 if is_shrub else 1.80)
        if cleared is None:
            stats["skipped_blocked"] += 1
            continue
        px, py = cleared
        if (
            masks.point_in_road(px, py, 0.90)
            or masks.point_in_parking(px, py, 0.70)
            or masks.point_in_bridge(px, py, 3.0)
            or terrain.in_river_or_steep_bank(px, py, 8.5)
            or in_protected_corridor(px, py)
        ):
            stats["skipped_blocked"] += 1
            continue
        if any(rx0 - 0.85 <= px <= rx1 + 0.85 and ry0 - 0.85 <= py <= ry1 + 0.85 for rx0, rx1, ry0, ry1, _ in planter_rects):
            stats["skipped_blocked"] += 1
            continue
        in_paved = all_four_grate_corners_paved(px, py)
        if is_shrub and in_paved:
            stats["skipped_blocked"] += 1
            continue

        z_g = terrain.z_ground_prop(px, py)
        z_base = (z_g + DZ_PLAZA_BASE) if in_paved else (z_g + DZ_LAWN if px < 650.0 else z_g)
        nat_b = bounds_by_col.get(asset_col.name, [10.0, 10.0, 12.0])
        var_xy = 0.92 + ((oid * 31) % 17) / 100.0
        var_z = 0.93 + ((oid * 19) % 15) / 100.0
        if is_shrub:
            sx = max(0.55, min(1.25, (max(1.1, min(2.6, float(p["canopy_diameter_m"]))) / max(nat_b[0], 0.5)) * var_xy))
            sz = max(0.55, min(1.25, (max(0.7, min(2.1, float(p["height_m"]))) / max(nat_b[2], 0.5)) * var_z))
            stats["shrubs"] += 1
        else:
            sx = max(0.42, min(1.12, (max(4.2, min(14.5, float(p["canopy_diameter_m"]))) / max(nat_b[0], 1.0)) * var_xy))
            sz = max(0.45, min(1.15, (max(4.5, min(18.0, float(p["height_m"]))) / max(nat_b[2], 1.0)) * var_z))
            stats[f"trees_{lod.lower()}"] += 1
            register_tree(px, py)

        rot_z = ((oid * 137) % 360) * math.pi / 180.0
        place_collection_instance(
            col, f"Plant_Arb_{oid}", asset_col,
            loc=(round(px, 3), round(py, 3), round(z_base, 3)),
            rot_z=rot_z, scale=(round(sx, 3), round(sx, 3), round(sz, 3)),
        )
        is_conifer = any(k in asset_col.name.lower() for k in ("arborvitae", "spruce", "pine"))
        if not is_shrub:
            if in_paved and not is_conifer:
                place_collection_instance(col, f"TreeGrate_Arb_{oid}", foliage["Tree_Grate_CastIron"], loc=(round(px, 3), round(py, 3), round(z_g + DZ_PLAZA_INLAY + 0.002, 3)))
                stats["grates"] += 1
            elif px < 650.0 and not in_paved:
                place_collection_instance(col, f"TreeMulch_Arb_{oid}", foliage["Tree_MulchRing"], loc=(round(px, 3), round(py, 3), round(z_g + DZ_LAWN + 0.002, 3)), rot_z=rot_z)
                stats["mulch_rings"] += 1

    # 2. All Surveyed OSM Trees inside Chauncey Village, East Campus & Wabash Riverfront (704 trees!)
    osm_species_pool_lod0 = ["Tree_HoneyLocust_A_LOD0", "Tree_Oak_Red_A_LOD0", "Tree_Maple_Sugar_A_LOD0", "Tree_Sycamore_LOD0", "Tree_Elm_LOD0"]
    osm_species_pool_lod1 = ["Tree_Oak_Red_A_LOD1", "Tree_Maple_Sugar_A_LOD1", "Tree_Sycamore_LOD1", "Tree_Elm_LOD1", "Tree_HoneyLocust_B_LOD1", "Tree_Crabapple_LOD1"]
    osm_species_pool_lod2 = ["Tree_Sycamore_LOD2", "Tree_Elm_LOD2", "Tree_Oak_Red_A_LOD2", "Tree_Maple_Sugar_B_LOD2", "Tree_Pine_White_LOD2", "Tree_Redbud_LOD2"]

    for idx_t, pt in enumerate(osm_data["features"]["points"]):
        if pt.get("tags", {}).get("natural") != "tree":
            continue
        x, y = pt["xy_m"]
        if not in_precinct(x, y, margin=1.5):
            continue
        if has_nearby_tree(x, y, 4.0):
            continue
        cleared = masks.nudge_clear_of_buildings(x, y, 1.85)
        if cleared is None:
            continue
        px, py = cleared
        if (
            masks.point_in_road(px, py, 1.0)
            or masks.point_in_parking(px, py, 0.8)
            or masks.point_in_bridge(px, py, 3.5)
            or terrain.in_river_or_steep_bank(px, py, 8.5)
            or in_protected_corridor(px, py)
        ):
            continue
        if any(rx0 - 0.9 <= px <= rx1 + 0.9 and ry0 - 0.9 <= py <= ry1 + 0.9 for rx0, rx1, ry0, ry1, _ in planter_rects):
            continue
        in_hero = (280.0 <= px <= 420.0 and -455.0 <= py <= -325.0) or (1185.0 <= px <= 1255.0 and -845.0 <= py <= -780.0)
        if in_hero:
            ac = foliage[osm_species_pool_lod0[idx_t % len(osm_species_pool_lod0)]]
            stats["trees_lod0"] += 1
        elif px < 700.0:
            ac = foliage[osm_species_pool_lod1[idx_t % len(osm_species_pool_lod1)]]
            stats["trees_lod1"] += 1
        else:
            ac = foliage[osm_species_pool_lod2[idx_t % len(osm_species_pool_lod2)]]
            stats["trees_lod2"] += 1

        in_paved = all_four_grate_corners_paved(px, py)
        z_g = terrain.z_ground_prop(px, py)
        z_base = (z_g + DZ_PLAZA_BASE) if in_paved else z_g
        sc = 0.65 + ((idx_t * 29) % 36) / 100.0
        rot_z = ((idx_t * 131) % 360) * math.pi / 180.0
        place_collection_instance(
            col, f"Plant_OSMTree_{idx_t:04d}", ac,
            loc=(round(px, 3), round(py, 3), round(z_base, 3)),
            rot_z=rot_z, scale=(round(sc, 3), round(sc, 3), round(sc * 1.02, 3)),
        )
        register_tree(px, py)
        stats["osm_trees"] += 1
        if in_paved:
            place_collection_instance(col, f"TreeGrate_OSM_{idx_t:04d}", foliage["Tree_Grate_CastIron"], loc=(round(px, 3), round(py, 3), round(z_g + DZ_PLAZA_INLAY + 0.002, 3)))
            stats["grates"] += 1

    # 3. Curated Chauncey Streetscape Trees in Cast-Iron Grates (Rawls Hall, W State St, Chauncey Sq)
    #    & Specimen Hero Trees Framing Tapawingo / Myers Bridge Overlook!
    curated_hero_trees = [
        (332.0, -365.0, "Tree_HoneyLocust_A_LOD0", 0.72),
        (332.0, -345.0, "Tree_Oak_Red_A_LOD0", 0.70),
        (376.0, -335.0, "Tree_Maple_Sugar_A_LOD0", 0.68),
        (380.0, -392.0, "Tree_HoneyLocust_B_LOD0", 0.68),
        (340.0, -445.0, "Tree_Redbud_LOD0", 0.75),
        # Tapawingo Park / Myers Bridge Trailhead heroic riverside Sycamores & Oaks!
        (1196.0, -802.0, "Tree_Sycamore_LOD0", 0.88),
        (1195.0, -824.0, "Tree_Oak_Red_A_LOD0", 0.84),
        (1224.0, -786.0, "Tree_Sycamore_LOD0", 0.90),
        (1246.0, -775.0, "Tree_Maple_Sugar_A_LOD0", 0.82),
        (1214.0, -842.0, "Tree_Elm_LOD0", 0.80),
        (1262.0, -720.0, "Tree_Sycamore_LOD0", 0.92),
    ]
    for ci, (tx, ty, cname, sc) in enumerate(curated_hero_trees):
        if has_nearby_tree(tx, ty, 3.8):
            continue
        if (
            masks.point_blocked_surface(tx, ty, b_pad=2.0, r_pad=1.2, p_pad=1.0, river_pad=9.0)
            or in_protected_corridor(tx, ty)
        ):
            continue
        in_paved = all_four_grate_corners_paved(tx, ty)
        z_g = terrain.z_ground_prop(tx, ty)
        z_base = (z_g + DZ_PLAZA_BASE) if in_paved else z_g
        place_collection_instance(
            col, f"Plant_HeroTree_{ci:02d}", foliage[cname],
            loc=(round(tx, 3), round(ty, 3), round(z_base, 3)),
            rot_z=((ci * 77) % 360) * math.pi / 180.0,
            scale=(sc, sc, sc * 1.03),
        )
        register_tree(tx, ty)
        stats["trees_lod0"] += 1
        if in_paved:
            place_collection_instance(col, f"TreeGrate_Hero_{ci:02d}", foliage["Tree_Grate_CastIron"], loc=(round(tx, 3), round(ty, 3), round(z_g + DZ_PLAZA_INLAY + 0.002, 3)))
            stats["grates"] += 1

    # 4. Natural Midwest Wabash Riparian Woodlands (LOD2 Trees Populating OSM Woods & Both Riverbanks!)
    rip_pool = [
        foliage["Tree_Sycamore_LOD2"],
        foliage["Tree_Elm_LOD2"],
        foliage["Tree_Oak_Red_A_LOD2"],
        foliage["Tree_Oak_Red_B_LOD2"],
        foliage["Tree_Maple_Sugar_A_LOD2"],
        foliage["Tree_Maple_Sugar_B_LOD2"],
        foliage["Tree_Pine_White_LOD2"],
        foliage["Tree_Redbud_LOD2"],
    ]
    rip_idx = 0
    # A. Sample inside all 18 OSM wood/forest/scrub polygons (22m jittered natural woodland grid)
    for wi, ring in enumerate(wood_rings):
        xs = [p[0] for p in ring]
        ys = [p[1] for p in ring]
        x_lo, x_hi = max(X0 + 4.0, min(xs)), min(X1 - 4.0, max(xs))
        y_lo, y_hi = max(Y0 + 4.0, min(ys)), min(Y1 - 4.0, max(ys))
        if x_hi <= x_lo or y_hi <= y_lo:
            continue
        step = 22.0
        x = x_lo + 8.0
        while x < x_hi:
            y = y_lo + 8.0
            while y < y_hi:
                h = (wi * 997 + int(x) * 31 + int(y) * 17) & 0xFFFF
                jx = ((h % 100) - 50) / 50.0 * 6.5
                jy = (((h // 100) % 100) - 50) / 50.0 * 6.5
                px, py = x + jx, y + jy
                if (
                    in_precinct(px, py, margin=3.0)
                    and point_in_poly(px, py, ring)
                    and not has_nearby_tree(px, py, 9.5)
                    and not masks.point_blocked_surface(px, py, b_pad=2.5, r_pad=3.0, p_pad=2.0, river_pad=9.5)
                    and not in_protected_corridor(px, py)
                ):
                    z_g = terrain.z_ground_prop(px, py)
                    if z_g > -15.30:
                        sc = 0.72 + (h % 35) / 100.0
                        place_collection_instance(
                            col, f"Plant_RiparianWood_{rip_idx:04d}", rip_pool[h % len(rip_pool)],
                            loc=(round(px, 3), round(py, 3), round(z_g, 3)),
                            rot_z=((h * 53) % 360) * math.pi / 180.0,
                            scale=(round(sc, 3), round(sc, 3), round(sc * 1.05, 3)),
                        )
                        register_tree(px, py)
                        rip_idx += 1
                        stats["riparian_woodland"] += 1
                        stats["trees_lod2"] += 1
                y += step
            x += step

    # B. Continuous natural riparian treeline along both West & East Wabash riverbanks!
    for y_step in range(int(Y0 + 25), int(Y1 - 25), 24):
        xw, xe = terrain.bank_xs(float(y_step))
        for side_i, base_x in enumerate((xw - 18.0, xw - 34.0, xe + 16.0, xe + 34.0)):
            h = (abs(y_step) * 43 + side_i * 193) & 0xFFFF
            px = base_x + ((h % 100) - 50) / 50.0 * 5.0
            py = float(y_step) + (((h // 100) % 100) - 50) / 50.0 * 6.0
            if not in_precinct(px, py, margin=4.0):
                continue
            if has_nearby_tree(px, py, 11.0):
                continue
            if (
                masks.point_blocked_surface(px, py, b_pad=2.5, r_pad=4.0, p_pad=2.5, river_pad=10.5)
                or in_protected_corridor(px, py)
            ):
                continue
            # Keep open river overlook sightline directly east of Tapawingo Plaza [1200..1260, -830..-795]
            if 1195.0 <= px <= 1265.0 and -835.0 <= py <= -792.0:
                continue
            z_g = terrain.z_ground_prop(px, py)
            if z_g <= -15.30:
                continue
            sc = 0.76 + (h % 32) / 100.0
            place_collection_instance(
                col, f"Plant_Riverbank_{rip_idx:04d}", rip_pool[h % len(rip_pool)],
                loc=(round(px, 3), round(py, 3), round(z_g, 3)),
                rot_z=((h * 67) % 360) * math.pi / 180.0,
                scale=(round(sc, 3), round(sc, 3), round(sc * 1.04, 3)),
            )
            register_tree(px, py)
            rip_idx += 1
            stats["riparian_woodland"] += 1
            stats["trees_lod2"] += 1

    # 5. Layered Native Perennials & Ornamental Grasses Inside Every Limestone Seatwall Planter
    bio_cols = [
        foliage["Bioswale_OrnamentalGrass_A"],
        foliage["Bioswale_OrnamentalGrass_B"],
        foliage["Bioswale_OrnamentalGrass_C"],
        foliage["Bioswale_Perennial_A"],
        foliage["Bioswale_Perennial_B"],
        foliage["Fern_Cluster"],
    ]
    specimen_pool = [foliage["Tree_Crabapple_LOD0"], foliage["Tree_Redbud_LOD0"], foliage["Tree_Serviceberry_LOD0"]]

    for pi, (rx0, rx1, ry0, ry1, z_dat) in enumerate(planter_rects):
        ix0, ix1 = rx0 + 1.15, rx1 - 1.15
        iy0, iy1 = ry0 + 1.15, ry1 - 1.15
        w, h = ix1 - ix0, iy1 - iy0
        if w <= 0.4 or h <= 0.4:
            continue
        nx = max(2, int(w / 1.55))
        ny = max(2, int(h / 1.55))
        z_top = z_dat + 0.130
        for i in range(nx):
            for j in range(ny):
                idx = pi * 100 + i * 17 + j * 31
                jx = ((idx * 23) % 100 - 50) / 100.0 * 0.28
                jy = ((idx * 41) % 100 - 50) / 100.0 * 0.28
                px = max(ix0, min(ix1, ix0 + (i + 0.5) * (w / nx) + jx))
                py = max(iy0, min(iy1, iy0 + (j + 0.5) * (h / ny) + jy))
                if masks.point_in_any_building(px, py, pad=0.8):
                    continue
                ac = bio_cols[idx % len(bio_cols)]
                sc = 0.78 + (idx % 28) / 100.0
                place_collection_instance(
                    col, f"BioswalePlant_{pi}_{i}_{j}", ac,
                    loc=(round(px, 3), round(py, 3), round(z_top, 3)),
                    rot_z=((idx * 73) % 360) * math.pi / 180.0,
                    scale=(round(sc, 3), round(sc, 3), round(sc * 0.92, 3)),
                )
                stats["planter_plants"] += 1
        if max(w, h) >= 8.0 and min(w, h) >= 3.6:
            cx, cy = 0.5 * (ix0 + ix1), 0.5 * (iy0 + iy1)
            if not masks.point_in_any_building(cx, cy, pad=2.0) and not in_protected_corridor(cx, cy):
                place_collection_instance(
                    col, f"Plant_Planter_Specimen_{pi}", specimen_pool[pi % len(specimen_pool)],
                    loc=(round(cx, 3), round(cy, 3), round(z_top, 3)),
                    rot_z=((pi * 97) % 360) * math.pi / 180.0,
                    scale=(0.60, 0.60, 0.64),
                )
                stats["trees_lod0"] += 1

    # 6. Populate Arboretum Mass-Planting Beds (strictly outside bare paved plazas!)
    bed_cols = [
        foliage["Shrub_Boxwood_Hedge"], foliage["Shrub_Deciduous_A"],
        foliage["Shrub_Deciduous_C"], foliage["Shrub_Evergreen_B"],
        foliage["Bioswale_Perennial_A"], foliage["Fern_Cluster"],
    ]
    for mp in arb_data["mass_plantings"]:
        if mp["precinct"] != PRECINCT_ID:
            continue
        cx, cy = mp["centroid_xy_m"]
        if not in_precinct(cx, cy, margin=1.2):
            continue
        if masks.point_blocked_surface(cx, cy, b_pad=0.80, r_pad=0.80, p_pad=0.70) or all_four_grate_corners_paved(cx, cy):
            continue
        if any(rx0 - 1.0 <= cx <= rx1 + 1.0 and ry0 - 1.0 <= cy <= ry1 + 1.0 for rx0, rx1, ry0, ry1, _ in planter_rects):
            continue
        oid = int(mp["objectid"])
        sc = 0.74 + (oid % 24) / 100.0
        place_collection_instance(
            col, f"Plant_MassBed_{oid}", bed_cols[oid % len(bed_cols)],
            loc=(round(cx, 3), round(cy, 3), round(terrain.z_datum(cx, cy) + DZ_MULCH_BED, 3)),
            rot_z=((oid * 89) % 360) * math.pi / 180.0,
            scale=(round(sc, 3), round(sc, 3), round(sc * 0.88, 3)),
        )
        stats["bed_shrubs"] += 1

    return stats, placed_tree_xy


# ==============================================================================
# PURDUE STREET FURNITURE & RIVERFRONT TRAILHEAD PROPS (100% LINKED)
# ==============================================================================
def place_street_furniture(
    col: bpy.types.Collection,
    props: dict[str, bpy.types.Collection],
    osm_data: dict[str, Any],
    masks: SpatialMasks,
    terrain: TerrainBVHSampler,
    planter_rects: list[tuple[float, float, float, float, float]],
    hero_paved_rects: list[tuple[float, float, float, float]],
    monolith_specs: list[tuple[float, float, float, float | None]],
    placed_tree_xy: list[tuple[float, float]],
    overlook_z: float,
) -> dict[str, int]:
    counts: dict[str, int] = {}
    placed_xy: list[tuple[float, float]] = []

    def try_place(
        prefix: str, prop_name: str, x: float, y: float,
        rot_z: float = 0.0, min_spacing: float = 1.6, z_override: float | None = None
    ) -> bool:
        if not in_precinct(x, y, margin=1.5):
            return False
        if masks.point_blocked_surface(x, y, b_pad=0.80, r_pad=0.90, p_pad=0.80, river_pad=8.5):
            return False
        if any(rx0 - 0.35 <= x <= rx1 + 0.35 and ry0 - 0.35 <= y <= ry1 + 0.35 for rx0, rx1, ry0, ry1, _ in planter_rects):
            return False
        if any((x - tx) ** 2 + (y - ty) ** 2 < 1.85 * 1.85 for tx, ty in placed_tree_xy):
            return False
        if any(math.hypot(x - ox, y - oy) < min_spacing for ox, oy in placed_xy):
            return False
        if z_override is not None:
            z = z_override
        elif 1202.0 <= x <= 1230.0 and -826.0 <= y <= -798.0:
            z = overlook_z + DZ_PLAZA_BASE
        elif any(hx0 <= x <= hx1 and hy0 <= y <= hy1 for hx0, hx1, hy0, hy1 in hero_paved_rects):
            z = DZ_PLAZA_BASE
        else:
            z = terrain.z_ground_prop(x, y) + (DZ_WALK if x < 650.0 else 0.0)
        idx = counts.get(prop_name, 0) + 1
        counts[prop_name] = idx
        placed_xy.append((x, y))
        place_collection_instance(
            col, f"{prefix}_{idx:03d}", props[prop_name],
            loc=(round(x, 3), round(y, 3), round(z, 3)),
            rot_z=rot_z,
        )
        return True

    # 1. Wayfinding Monoliths (Rawls Hall, Chauncey Square, Tapawingo / Myers Bridge Overlook!)
    for bx, by, rot, zov in monolith_specs:
        try_place("Prop_Wayfinding", "Prop_Wayfinding_Monolith", bx, by, rot_z=rot, min_spacing=2.5, z_override=zov)

    # 2. Historic Purdue Acorn Double & Single Lampposts (Rawls, Chauncey Village, Tapawingo Overlook & Trail!)
    for lx in (296.0, 322.0, 350.0, 376.0, 410.0, 444.0):
        try_place("Prop_Lamp_StateS", "Prop_Lamp_PurdueAcorn_Double", lx, -386.5, rot_z=math.pi * 0.5, min_spacing=8.0)
    for lx in (306.0, 336.0, 366.0, 404.0, 442.0):
        try_place("Prop_Lamp_StateN", "Prop_Lamp_PurdueAcorn_Double", lx, -371.0, rot_z=math.pi * 0.5, min_spacing=8.0)
    for ly in (-432.0, -412.0, -394.0):
        try_place("Prop_Lamp_RawlsE", "Prop_Lamp_PurdueAcorn_Single", 374.5, ly, rot_z=0.0, min_spacing=6.0)
    for lx in (342.0, 364.0):
        try_place("Prop_Lamp_RawlsS", "Prop_Lamp_PurdueAcorn_Single", lx, -437.5, rot_z=math.pi * 0.5, min_spacing=6.0)
    for lx, ly in [(342.0, -364.0), (366.0, -364.0), (342.0, -340.0), (366.0, -340.0)]:
        try_place("Prop_Lamp_ChaunceySq", "Prop_Lamp_PurdueAcorn_Single", lx, ly, rot_z=0.0, min_spacing=6.0)

    # Tapawingo Park / Myers Bridge Overlook scenic lampposts & illuminated bollards
    ov_top = overlook_z + DZ_PLAZA_BASE
    for lx, ly in [(1216.0, -823.0), (1216.0, -801.0), (1227.5, -823.0), (1227.5, -801.0)]:
        try_place("Prop_Lamp_Overlook", "Prop_Lamp_PurdueAcorn_Double", lx, ly, rot_z=0.0, min_spacing=5.0, z_override=ov_top)
    for lx, ly in [
        (1227.5, -816.0), (1227.5, -808.0), (1214.5, -818.0), (1214.5, -806.0),
        (375.0, -424.0), (375.0, -404.0), (346.0, -439.5), (370.0, -439.5),
    ]:
        zov = ov_top if lx > 1000.0 else DZ_PLAZA_BASE
        try_place("Prop_LightBollard", "Prop_Lamp_Pedestrian_Bollard", lx, ly, min_spacing=1.8, z_override=zov)

    # Periodic acorn lamps along Wabash Heritage Trail north from Tapawingo Park
    for lx, ly in [
        (1253.0, -782.0), (1260.0, -735.0), (1268.0, -685.0), (1276.0, -630.0),
        (1284.0, -560.0), (1292.0, -480.0), (1297.0, -410.0),
    ]:
        try_place("Prop_Lamp_Trail", "Prop_Lamp_PurdueAcorn_Single", lx, ly, rot_z=0.0, min_spacing=12.0)

    # 3. Curated Teak/Limestone & Steel-Slat Benches (Rawls, Chauncey Sq, Myers Bridge Overlook & Trail!)
    for bx, by, rot, zov in [
        # Rawls Hall East & South plazas
        (374.5, -420.0, math.pi * 0.5, DZ_PLAZA_BASE),
        (374.5, -408.0, math.pi * 0.5, DZ_PLAZA_BASE),
        (354.0, -438.5, 0.0, DZ_PLAZA_BASE),
        (366.0, -438.5, 0.0, DZ_PLAZA_BASE),
        # Chauncey Square plaza
        (348.0, -358.5, 0.0, DZ_PLAZA_BASE),
        (358.0, -358.5, 0.0, DZ_PLAZA_BASE),
        (368.5, -350.0, -math.pi * 0.5, DZ_PLAZA_BASE),
        # Tapawingo / Myers Bridge Overlook facing east over the Wabash River & Myers Bridge (strictly clear of bridge wingwalls!)
        (1224.0, -820.5, -math.pi * 0.5, ov_top),
        (1216.0, -812.0, math.pi * 0.5, ov_top),
        (1216.0, -818.5, math.pi * 0.5, ov_top),
    ]:
        try_place("Prop_Bench_Teak", "Prop_Bench_Purdue_TeakLimestone", bx, by, rot_z=rot, min_spacing=2.2, z_override=zov)

    for bx, by, rot in [
        # Wabash Heritage Trail scenic benches overlooking the Wabash River
        (1254.0, -760.0, -math.pi * 0.5),
        (1265.0, -700.0, -math.pi * 0.5),
        (1278.0, -610.0, -math.pi * 0.5),
        (1290.0, -500.0, -math.pi * 0.5),
    ]:
        try_place("Prop_Bench_Trail", "Prop_Bench_Purdue_SteelSlat", bx, by, rot_z=rot, min_spacing=3.0)

    # 4. Surveyed OSM Benches, Bike Racks & Waste Baskets (draped flush onto terrain!)
    for p in osm_data["features"]["points"]:
        px, py = p["xy_m"]
        if not in_precinct(px, py, margin=2.0):
            continue
        tags = p.get("tags", {})
        if tags.get("amenity") == "bench":
            try_place("Prop_Bench_OSM", "Prop_Bench_Purdue_SteelSlat", px, py, rot_z=0.0, min_spacing=2.8)
        elif tags.get("amenity") == "bicycle_parking":
            try_place("Prop_BikeRack_OSM", "Prop_BikeRack_Wave5", px, py, rot_z=0.0, min_spacing=2.6)
        elif tags.get("amenity") == "waste_basket":
            try_place("Prop_Trash_OSM", "Prop_TrashRecycling_Station", px, py, rot_z=0.0, min_spacing=4.0)

    # 5. Blue-Light Emergency Phones, Waste/Recycling Stations, Bike Racks & Bollards
    for bx, by, zov in [
        (336.0, -370.0, DZ_PLAZA_BASE),
        (374.5, -438.0, DZ_PLAZA_BASE),
        (1215.5, -804.0, ov_top),
    ]:
        try_place("Prop_BlueLight", "Prop_BlueLight_EmergencyPhone", bx, by, min_spacing=3.0, z_override=zov)

    for bx, by, rot, zov in [
        (374.5, -398.0, math.pi * 0.5, DZ_PLAZA_BASE),
        (344.0, -366.0, 0.0, DZ_PLAZA_BASE),
        (1224.0, -823.5, 0.0, ov_top),
    ]:
        try_place("Prop_TrashStation", "Prop_TrashRecycling_Station", bx, by, rot_z=rot, min_spacing=2.5, z_override=zov)

    for bx, by, rot, ptype, zov in [
        (338.0, -437.0, 0.0, "Prop_BikeRack_Wave5", DZ_PLAZA_BASE),
        (341.5, -437.0, 0.0, "Prop_BikeRack_Wave5", DZ_PLAZA_BASE),
        (334.0, -360.0, 0.0, "Prop_BikeRack_UShape", DZ_PLAZA_BASE),
        (336.0, -360.0, 0.0, "Prop_BikeRack_UShape", DZ_PLAZA_BASE),
        (1217.5, -823.5, 0.0, "Prop_BikeRack_Wave5", ov_top),
        (1221.0, -823.5, 0.0, "Prop_BikeRack_Wave5", ov_top),
    ]:
        try_place("Prop_BikeRack", ptype, bx, by, rot_z=rot, min_spacing=1.5, z_override=zov)

    for bx, by, ptype, zov in [
        (348.0, -371.5, "Prop_Bollard_Granite", DZ_PLAZA_BASE),
        (352.0, -371.5, "Prop_Bollard_Granite", DZ_PLAZA_BASE),
        (356.0, -371.5, "Prop_Bollard_Granite", DZ_PLAZA_BASE),
        (1229.0, -814.0, "Prop_Bollard_BlackSteel", ov_top),
        (1229.0, -810.0, "Prop_Bollard_BlackSteel", ov_top),
    ]:
        try_place("Prop_Bollard", ptype, bx, by, min_spacing=1.2, z_override=zov)

    return counts


# ==============================================================================
# MAIN BUILDER
# ==============================================================================
def build_precinct() -> None:
    log("Loading env_data_pack datasets & building exact Campus_Terrain_Subgrade BVH...")
    osm_data = json.loads((ENV_DIR / "osm_campus_full.json").read_text(encoding="utf-8"))
    arb_data = json.loads((ENV_DIR / "arboretum_plants_full.json").read_text(encoding="utf-8"))
    mask_data = json.loads((ENV_DIR / "building_footprints_mask.json").read_text(encoding="utf-8"))
    foliage_manifest = json.loads((ROOT / "audit" / "site" / "lib_foliage" / "library_manifest.json").read_text(encoding="utf-8"))

    terrain = TerrainBVHSampler(osm_data)
    masks = SpatialMasks(mask_data, osm_data, terrain)

    # Start completely fresh empty scene (purges temporary terrain BVH load cleanly!)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

    mats, foliage, props = link_libraries()
    log(f"Linked {len(mats)} materials, {len(foliage)} foliage collections, {len(props)} prop collections.")

    col = bpy.data.collections.new(COLLECTION_NAME)
    bpy.context.scene.collection.children.link(col)
    col["module_id"] = PRECINCT_ID
    col["bounds_xy_m"] = [X0, X1, Y0, Y1]
    col["coordinate_system"] = "Purdue Campus Local XY meters; exact Campus_Terrain_Subgrade draping"

    # 1. Hero Plazas (Rawls Hall, Chauncey Square) & Tapawingo / Myers Bridge Overlook
    planter_rects, hero_paved_rects, overlook_z = build_hero_plazas_and_overlook(col, mats, masks, terrain)

    monolith_specs: list[tuple[float, float, float, float | None]] = [
        (374.5, -432.5, -0.25, DZ_PLAZA_BASE),                  # Rawls Hall SE Plaza
        (356.0, -365.0, 0.0, DZ_PLAZA_BASE),                    # Chauncey Square / W State St
        (1218.5, -803.0, -0.35, overlook_z + DZ_PLAZA_BASE),    # Tapawingo / Myers Bridge Overlook!
    ]
    monolith_anchors = [(mx, my) for mx, my, _, _ in monolith_specs]

    # 2. Terrain-Draped Walkways, Wabash Heritage Trail, Parks & Mulch Beds
    wood_rings = build_draped_walks_turf_and_beds(
        col, mats, osm_data, arb_data, masks, terrain, hero_paved_rects, planter_rects
    )

    # 3. Multi-LOD Foliage, Street Trees & Wabash Riparian Woodlands (100% linked instances)
    veg_stats, placed_tree_xy = place_all_vegetation(
        col, foliage, arb_data, osm_data, foliage_manifest, masks, terrain,
        planter_rects, hero_paved_rects, wood_rings, monolith_anchors,
    )
    log(f"Placed foliage instances: {veg_stats}")

    # 4. Complete Purdue Street Furniture & Riverfront Trailhead Props (100% linked instances)
    prop_stats = place_street_furniture(
        col, props, osm_data, masks, terrain,
        planter_rects, hero_paved_rects, monolith_specs, placed_tree_xy, overlook_z,
    )
    log(f"Placed prop instances ({sum(prop_stats.values())} total): {prop_stats}")

    for lib in bpy.data.libraries:
        lib.filepath = lib.filepath.replace("\\", "/")
        assert lib.filepath.startswith("//"), f"Non-relative library path: {lib.filepath}"

    static_faces = sum(len(o.data.polygons) for o in col.objects if o.type == "MESH" and o.data)
    inst_count = sum(1 for o in col.objects if o.type == "EMPTY" and o.instance_type == "COLLECTION")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True, relative_remap=False)

    # Check exact static mesh bounds (prove 0.000 m overshoot!)
    mesh_bounds = {}
    for o in col.objects:
        if o.type == "MESH" and o.data and len(o.data.vertices) > 0:
            xs = [v.co.x for v in o.data.vertices]
            ys = [v.co.y for v in o.data.vertices]
            zs = [v.co.z for v in o.data.vertices]
            mesh_bounds[o.name] = {
                "faces": len(o.data.polygons),
                "x": [round(min(xs), 3), round(max(xs), 3)],
                "y": [round(min(ys), 3), round(max(ys), 3)],
                "z": [round(min(zs), 3), round(max(zs), 3)],
            }

    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    summary = {
        "module_id": PRECINCT_ID,
        "blend": str(OUT_BLEND.relative_to(ROOT)).replace("\\", "/"),
        "bounds_xy_m": [X0, X1, Y0, Y1],
        "overlook_terrace_z_m": round(overlook_z, 3),
        "static_total_faces": static_faces,
        "static_meshes": mesh_bounds,
        "total_instances": inst_count,
        "vegetation_stats": veg_stats,
        "prop_stats": prop_stats,
        "libraries": [l.filepath for l in bpy.data.libraries],
    }
    (AUDIT_DIR / "build_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    log(f"SAVED {OUT_BLEND} | static_faces={static_faces:,} | instances={inst_count:,}")


# ==============================================================================
# CYCLES OPTIX CONTEXTUAL AUDIT RENDERER (PREVIEW-ONLY SCENE; READ-ONLY LINKS)
# ==============================================================================
def _setup_cycles_gpu(scene: bpy.types.Scene, samples: int = 56, res=(1600, 1000)) -> None:
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    device_set = False
    for dtype in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dtype
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == dtype]
            if gpus:
                for d in prefs.devices:
                    d.use = d.type == dtype
                scene.cycles.device = "GPU"
                device_set = True
                log(f"Cycles GPU enabled: {dtype}")
                break
        except Exception:
            pass
    if not device_set:
        scene.cycles.device = "CPU"

    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transparent_max_bounces = 24
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -1.70


def _setup_sky(scene: bpy.types.Scene) -> None:
    world = bpy.data.worlds.new("Purdue_ChaunceyRiverfront_Sky")
    nt = world.node_tree
    nt.nodes.clear()
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(140.0)
    sky.air_density = 1.1
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.34
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = world


def _link_col_inst(scene: bpy.types.Scene, blend_path: Path, col_name: str, inst_name: str, loc=(0.0, 0.0, 0.0)) -> None:
    if not blend_path.is_file():
        return
    with bpy.data.libraries.load(str(blend_path), link=True) as (src, dst):
        if col_name not in src.collections:
            return
        dst.collections = [col_name]
    if dst.collections and dst.collections[0]:
        ob = bpy.data.objects.new(inst_name, None)
        ob.instance_type = "COLLECTION"
        ob.instance_collection = dst.collections[0]
        ob.location = loc
        scene.collection.objects.link(ob)


def _link_context_buildings(scene: bpy.types.Scene) -> None:
    mask_data = json.loads((ENV_DIR / "building_footprints_mask.json").read_text(encoding="utf-8"))
    manifest = json.loads((MODULAR / "manifest.json").read_text(encoding="utf-8"))
    man_by_id = {a["id"]: a for a in manifest["assets"]}

    linked = 0
    seen = set()
    for b in mask_data["buildings"]:
        bb = b["footprint_bbox_xy_m"]
        # Link all Chauncey/East Campus buildings + immediate west-edge Purdue Union/Krannert context!
        if bb[1] < X0 - 110 or bb[0] > X1 + 40 or bb[3] < Y0 - 40 or bb[2] > Y1 + 40:
            continue
        bid = b["id"]
        if bid in seen:
            continue
        seen.add(bid)
        rec = man_by_id.get(bid)
        if not rec:
            continue
        fpath = (MODULAR / rec["file"]).resolve()
        if not fpath.is_file():
            continue
        with bpy.data.libraries.load(str(fpath), link=True) as (src, dst):
            if rec["collection"] in src.collections:
                dst.collections = [rec["collection"]]
        if not dst.collections or dst.collections[0] is None:
            continue
        col = dst.collections[0]
        if rec.get("kind") == "detailed" and rec.get("placement_origin_xy_m"):
            ob = bpy.data.objects.new(f"Ctx_{bid}", None)
            ob.instance_type = "COLLECTION"
            ob.instance_collection = col
            xy = rec["placement_origin_xy_m"]
            ob.location = (xy[0], xy[1], 0.0)
            scene.collection.objects.link(ob)
        else:
            scene.collection.children.link(col)
        linked += 1
    log(f"Linked {linked} real Chauncey/East Campus context buildings for preview audit.")


def render_audit_views(only_prefixes: list[str] | None = None) -> None:
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    summary = json.loads((AUDIT_DIR / "build_summary.json").read_text(encoding="utf-8"))
    ov_z = float(summary.get("overlook_terrace_z_m", -14.1))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    _setup_cycles_gpu(scene, samples=56, res=(1600, 1000))
    _setup_sky(scene)

    _link_col_inst(scene, TERRAIN_BLEND, "Terrain_Campus_Wabash", "Preview_Terrain")
    road_preview_objs = []
    for r_blend, r_col, r_inst in (
        (ROADS_DIR / "roads_mitch_daniels_state.blend", "Roads_Mitch_Daniels_State", "Preview_Roads_MD"),
        (ROADS_DIR / "roads_central_ns.blend", "Roads_Central_NS", "Preview_Roads_CNS"),
        (ROADS_DIR / "roads_stadium_northwestern.blend", "Roads_Stadium_Northwestern", "Preview_Roads_SN"),
        (ROADS_DIR / "roads_parking_service.blend", "Roads_Parking_Service", "Preview_Roads_PS"),
    ):
        _link_col_inst(scene, r_blend, r_col, r_inst)
        ro = bpy.data.objects.get(r_inst)
        if ro is not None:
            road_preview_objs.append(ro)
    _link_col_inst(scene, OUT_BLEND, COLLECTION_NAME, "Preview_Precinct_ChaunceyRiverfront")
    _link_context_buildings(scene)

    cam_data = bpy.data.cameras.new("AuditCam")
    cam_obj = bpy.data.objects.new("AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    def render_cam(filename: str, loc, target, lens=28.0, ortho_scale=None, res=(1600, 1000), hide_flat_roads=False):
        for ro in road_preview_objs:
            ro.hide_render = hide_flat_roads
        cam_obj.location = Vector(loc)
        cam_obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        if ortho_scale is not None:
            cam_data.type = "ORTHO"
            cam_data.ortho_scale = ortho_scale
        else:
            cam_data.type = "PERSP"
            cam_data.lens = lens
        cam_data.clip_start = 0.2
        cam_data.clip_end = 6000.0
        scene.render.resolution_x, scene.render.resolution_y = res
        scene.render.filepath = str(AUDIT_DIR / filename)
        bpy.ops.render.render(write_still=True)
        log(f"Rendered {filename}")

    views = [
        # 1. Full precinct top-down orthophoto (Chauncey Village -> State St Hill -> Wabash River & 3 Bridges)
        ("01_topdown_precinct_ortho.png", (1090.0, -25.0, 2100.0), (1090.0, -25.0, -10.0), 35.0, 2520.0, (1600, 2000), False),
        # 2. Eye-level: Rawls Hall & Grant/State Chauncey Gateway looking SE across Rawls plaza & brick walks
        ("02_eyelevel_rawls_chauncey_gateway.png", (386.0, -456.0, 2.3), (348.0, -422.0, 6.5), 24.0, None, (1600, 1000), False),
        # 3. Eye-level: Chauncey Village W State St Streetscape & Chauncey Square looking NE
        ("03_eyelevel_chauncey_village_state_st.png", (332.0, -372.5, 2.2), (376.0, -342.0, 5.0), 24.0, None, (1600, 1000), False),
        # 4. Eye-level: Tapawingo Park & John T. Myers Pedestrian Bridge West Trailhead Overlook looking SE across Wabash River!
        ("04_eyelevel_tapawingo_myers_bridge_trailhead.png", (1210.0, -796.0, ov_z + 2.6), (1285.0, -838.0, ov_z + 1.5), 24.0, None, (1600, 1000), True),
        # 5. Eye-level: Wabash Heritage Trail & Riparian Woodlands winding along the Wabash River looking north
        ("05_eyelevel_wabash_heritage_trail_riparian.png", (1245.0, -782.0, ov_z + 2.4), (1278.0, -640.0, ov_z + 2.0), 26.0, None, (1600, 1000), True),
        # 6. Oblique Scenic: State Street Hill descent -> Tapawingo Park -> Wabash River -> Myers & State St Bridges
        ("06_oblique_state_hill_wabash_valley.png", (980.0, -740.0, 52.0), (1310.0, -860.0, -14.0), 30.0, None, (1600, 1000), True),
        # 7. Close-up 1: Rawls Hall South Terrace — Bedford limestone seatwall planter, brick carpet, acorn lamp & bench
        ("07_closeup_rawls_seatwall_brick_lamp.png", (340.0, -435.5, 1.65), (362.0, -445.0, 0.75), 30.0, None, (1600, 1000), False),
        # 8. Close-up 2: Wabash Heritage Trail Overlook — limestone bed, benches, monolith, acorn lamps & Myers Bridge
        ("08_closeup_tapawingo_overlook_bench_bridge.png", (1212.5, -824.0, ov_z + 1.75), (1228.0, -808.0, ov_z + 1.25), 26.0, None, (1600, 1000), True),
    ]

    for fname, loc, tgt, lens, ortho, res, hide_r in views:
        if only_prefixes and not any(fname.startswith(p) for p in only_prefixes):
            continue
        render_cam(fname, loc, tgt, lens=lens, ortho_scale=ortho, res=res, hide_flat_roads=hide_r)

    log("Chauncey & Riverfront audit renders completed.")


if __name__ == "__main__":
    argv = sys.argv
    extra = argv[argv.index("--") + 1:] if "--" in argv else []
    render_only = "--render-only" in extra
    render_audit = "--render-audit" in extra or render_only
    prefixes = [a for a in extra if not a.startswith("--")]
    if not render_only:
        build_precinct()
    if render_audit:
        render_audit_views(prefixes or None)
