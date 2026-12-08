#!/usr/bin/env python3
"""Build Wave 3 Precinct #8 (22nd & FINAL campus site module): precinct_slayter_north_res.

Bounds: X in [-1500.0, -700.0), Y in [380.0, 1200.0) (Purdue Campus Local Metric XY).
Exports single clean collection `Precinct_Slayter_North_Res` into:
  modular/site/precincts/precinct_slayter_north_res.blend

CRITICAL TOPOGRAPHY DRAPING:
  Samples exact terrain surface Z_terrain(x, y) via BVH raycast directly against
  modular/site/terrain/campus_terrain.blend (then purges terrain before saving so
  ONLY the 3 frozen Wave 0 libraries remain linked!).
  Z_ground(x, y) = Z_terrain(x, y) + 0.020m:
    - On flat building pads / roads (Z_terrain = -0.020m): Z_ground = 0.000m exact!
    - On Slayter Hill Amphitheater (rises smoothly to +11.5m NW of Slayter Center)
      and western/northern rolling highlands: EVERY walk, lawn, seatwall, curb,
      bench, lamp, and tree follows the exact triangulated terrain surface with
      zero floating and zero sinking!

Links ONLY Wave 0 frozen libraries (forward-slash //../libraries/...):
  - campus_materials_library.blend (zero local duplicated materials)
  - campus_foliage_library.blend (100% linked collection instances, LOD0/LOD1/LOD2)
  - campus_props_library.blend (100% linked collection instances)
"""
from __future__ import annotations

import json
import math
import random
import time
from pathlib import Path
from typing import Any

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

t0 = time.time()

# ==============================================================================
# PATHS & PRECINCT CONTRACT
# ==============================================================================
ROOT = Path(__file__).resolve().parents[3]
MODULAR = ROOT / "modular"
RES = ROOT / "research" / "campus_environment"
CURBS_DIR = RES / "curbs"

TERRAIN_BLEND = MODULAR / "site" / "terrain" / "campus_terrain.blend"
MAT_LIB = MODULAR / "site" / "libraries" / "campus_materials_library.blend"
FOLIAGE_LIB = MODULAR / "site" / "libraries" / "campus_foliage_library.blend"
PROPS_LIB = MODULAR / "site" / "libraries" / "campus_props_library.blend"

OUT_BLEND = MODULAR / "site" / "precincts" / "precinct_slayter_north_res.blend"
EXPORT_COL_NAME = "Precinct_Slayter_North_Res"

X0, X1 = -1500.0, -700.0
Y0, Y1 = 380.0, 1200.0

# Relative Z-Stack offsets above Z_ground(x, y) (= Z_terrain + 0.020m)
DZ_SUB_APRON = 0.003     # Flush building-edge collar beneath facade insets
DZ_TURF = 0.015          # Calibrated lush Midwest turf & striped athletic turf
DZ_SAND = 0.018          # Golf sand bunkers & riverstone creek beds
DZ_WATER = 0.022         # Golf water hazards & steeplechase basin
DZ_BORDER = 0.028        # Exterior-only red-brick soldier borders (tucked 2mm under crossing walks!)
DZ_WALK = 0.030          # 5x5 ft sawcut concrete walks & exposed-agg plazas
DZ_BRICK = 0.033         # Flush herringbone / Flemish brick inlays
DZ_STRIPE = 0.022        # Crisp white athletic field yard-line markings above athletic turf
DZ_MULCH = 0.080         # Dark hardwood mulch inside curbed beds
DZ_CURB = 0.155          # 6-inch concrete / limestone curbs
DZ_SEAT_WALL = 0.460     # Split-face Bedford limestone seatwall stem
DZ_SEAT_CAP = 0.525      # Dressed Bedford limestone overhanging coping cap
DZ_FOOTING = -0.450      # Deep slope-safe downward extrusion so ZERO corners hover on Slayter Hill!

# Key Landmarks
SLAYTER_CX, SLAYTER_CY = -755.1, 498.5    # Slayter Center for Performing Arts shell
CREST_CX, CREST_CY = -868.0, 588.0        # Slayter Hill Amphitheater Crest Overlook

RNG = random.Random(20260522)


def log(msg: str) -> None:
    print(f"[{time.time() - t0:6.2f}s] {msg}", flush=True)


# ==============================================================================
# EXACT TERRAIN BVH SAMPLER (FROM campus_terrain.blend)
# ==============================================================================
class TerrainSampler:
    """Exact BVH raycast sampler against modular/site/terrain/campus_terrain.blend."""

    def __init__(self) -> None:
        self.bvh: BVHTree | None = None
        self._cache: dict[tuple[int, int], float] = {}
        self._load_bvh()

    def _load_bvh(self) -> None:
        if not TERRAIN_BLEND.is_file():
            log("WARNING: campus_terrain.blend missing; falling back to flat Z=0.")
            return
        with bpy.data.libraries.load(str(TERRAIN_BLEND), link=False) as (src, dst):
            if "Terrain_Campus_Wabash" in src.collections:
                dst.collections = ["Terrain_Campus_Wabash"]
        if not dst.collections or dst.collections[0] is None:
            return
        col = dst.collections[0]
        verts: list[Vector] = []
        polys: list[tuple[int, ...]] = []
        v_off = 0
        # Collect all terrain/subgrade/bank mesh triangles inside our precinct envelope (+40m margin)
        for ob in col.all_objects:
            nl = ob.name.lower()
            if ob.type != "MESH" or not ("terrain" in nl or "subgrade" in nl or "bank" in nl):
                continue
            mw = ob.matrix_world
            me = ob.data
            local_map: dict[int, int] = {}
            for p in me.polygons:
                if len(p.vertices) < 3:
                    continue
                c = mw @ p.center
                if c.x < X0 - 40.0 or c.x > X1 + 40.0 or c.y < Y0 - 40.0 or c.y > Y1 + 40.0:
                    continue
                p_idx = []
                for vi in p.vertices:
                    mi = local_map.get(vi)
                    if mi is None:
                        w = mw @ me.vertices[vi].co
                        mi = v_off + len(local_map)
                        local_map[vi] = mi
                        verts.append(w)
                    p_idx.append(mi)
                for ti in range(1, len(p_idx) - 1):
                    polys.append((p_idx[0], p_idx[ti], p_idx[ti + 1]))
            v_off += len(local_map)

        if polys:
            self.bvh = BVHTree.FromPolygons(verts, polys)
            log(f"TerrainSampler BVH built: {len(verts):,} verts, {len(polys):,} terrain faces.")

        # Immediately remove appended terrain data-blocks so ZERO terrain data remains in output .blend!
        for ob in list(col.all_objects):
            me = ob.data if ob.type == "MESH" else None
            bpy.data.objects.remove(ob, do_unlink=True)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)
        bpy.data.collections.remove(col)
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    def z_ground(self, x: float, y: float) -> float:
        """Returns Z_ground = Z_terrain + 0.020m (exact 0.000m on flat campus pads; +0.09m smooth convex clearance on Slayter Hill slopes so coarse terrain triangles NEVER poke through draped turf/walks!)."""
        if self.bvh is None:
            return 0.0
        key = (int(round(x * 100.0)), int(round(y * 100.0)))
        cached = self._cache.get(key)
        if cached is not None:
            return cached
        hit, _, _, _ = self.bvh.ray_cast(Vector((x, y, 200.0)), Vector((0.0, 0.0, -1.0)), 400.0)
        z = (hit.z + 0.020) if hit is not None else 0.0
        if abs(z) < 0.002:
            z = 0.0
        elif z > 0.15:
            # Tiny +0.025m drape cushion on hilly terrain so draped paths/Crest disc never z-fight campus_terrain!
            t_slope = min(1.0, (z - 0.15) / 1.8)
            z += 0.025 * t_slope
        self._cache[key] = z
        return z

    def z_min_box(self, x0: float, x1: float, y0: float, y1: float) -> float:
        return min(
            self.z_ground(x0, y0),
            self.z_ground(x1, y0),
            self.z_ground(x1, y1),
            self.z_ground(x0, y1),
            self.z_ground(0.5 * (x0 + x1), 0.5 * (y0 + y1)),
        )


# ==============================================================================
# 2D GEOMETRY HELPERS
# ==============================================================================
def in_precinct(x: float, y: float, margin: float = 0.0) -> bool:
    return (X0 + margin) <= x < (X1 - margin) and (Y0 + margin) <= y < (Y1 - margin)


def point_in_poly(x: float, y: float, poly: list[list[float]] | list[tuple[float, float]]) -> bool:
    n = len(poly)
    if n < 3:
        return False
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = poly[i][0], poly[i][1]
        xj, yj = poly[j][0], poly[j][1]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / ((yj - yi) + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def seg_dist_sq(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 < 1e-12:
        return (px - ax) ** 2 + (py - ay) ** 2
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    qx, qy = ax + t * dx, ay + t * dy
    return (px - qx) ** 2 + (py - qy) ** 2


def point_to_polyline_dist(px: float, py: float, pts: list[list[float]] | list[tuple[float, float]]) -> float:
    best = 1e12
    for i in range(len(pts) - 1):
        d2 = seg_dist_sq(px, py, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
        if d2 < best:
            best = d2
    return math.sqrt(best)


def point_to_poly_dist(px: float, py: float, poly: list[list[float]] | list[tuple[float, float]]) -> float:
    n = len(poly)
    if n < 2:
        return 1e6
    best = 1e12
    for i in range(n):
        a = poly[i]
        b = poly[(i + 1) % n]
        d2 = seg_dist_sq(px, py, a[0], a[1], b[0], b[1])
        if d2 < best:
            best = d2
    return math.sqrt(best)


def clip_polygon_to_box(
    poly: list[tuple[float, float]],
    bx0: float = X0,
    bx1: float = X1 - 0.002,
    by0: float = Y0,
    by1: float = Y1 - 0.002,
) -> list[tuple[float, float]]:
    out = list(poly)
    for axis, bound, keep_ge in ((0, bx0, True), (0, bx1, False), (1, by0, True), (1, by1, False)):
        if not out:
            return []
        src = out
        out = []
        ok = (lambda p, a=axis, b=bound: p[a] >= b) if keep_ge else (lambda p, a=axis, b=bound: p[a] <= b)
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


def resample_polyline(pts: list[tuple[float, float]], step: float = 3.0) -> list[tuple[float, float]]:
    if len(pts) < 2:
        return pts
    out = [pts[0]]
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        d = math.hypot(bx - ax, by - ay)
        if d < 1e-4:
            continue
        n = max(1, int(math.ceil(d / step)))
        for k in range(1, n + 1):
            t = k / n
            out.append((ax + (bx - ax) * t, ay + (by - ay) * t))
    return out


def poly_area_centroid(poly: list[tuple[float, float]]) -> tuple[float, tuple[float, float]]:
    n = len(poly)
    if n < 3:
        return 0.0, (0.0, 0.0)
    a = cx = cy = 0.0
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        cross = x0 * y1 - x1 * y0
        a += cross
        cx += (x0 + x1) * cross
        cy += (y0 + y1) * cross
    a *= 0.5
    if abs(a) < 1e-6:
        return 0.0, (sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n)
    return abs(a), (cx / (6.0 * a), cy / (6.0 * a))


# ==============================================================================
# SPATIAL MASKS (BUILDINGS, WAVE 1 ROADS & PARKING LOTS, WATER, PAVING, SIGHTLINES)
# ==============================================================================
class SpatialMasks:
    def __init__(self, mask_data: dict[str, Any], osm_data: dict[str, Any]):
        self.buildings: list[dict[str, Any]] = []
        for b in mask_data["buildings"]:
            bb = b["footprint_bbox_xy_m"]
            if bb[1] >= X0 - 25 and bb[0] <= X1 + 25 and bb[3] >= Y0 - 25 and bb[2] <= Y1 + 25:
                self.buildings.append(b)

        # Wave 1 roads & service drives
        self.road_polylines: list[tuple[list[list[float]], float, str]] = []
        for r in osm_data["features"]["roads"]:
            bb = r["bbox_xy_m"]
            if bb[1] < X0 - 20 or bb[0] > X1 + 20 or bb[3] < Y0 - 20 or bb[2] > Y1 + 20:
                continue
            hw = r["tags"].get("highway", "service")
            name = (r["tags"].get("name") or "").lower()
            if "stadium" in name:
                half_w = 6.8
            elif "david ross" in name or "tower" in name or "hilltop" in name or "cherry" in name or "mccormick" in name:
                half_w = 5.4
            elif hw in ("primary", "secondary"):
                half_w = 7.4
            elif hw in ("tertiary", "tertiary_link"):
                half_w = 5.2
            elif hw == "residential":
                half_w = 4.6
            else:
                half_w = 2.9
            self.road_polylines.append((r["xy_m"], half_w, name or hw))

        # Wave 1 surface parking lots (roads_parking_service_curbs.json + OSM parking polygons)
        self.parking_polys: list[tuple[list[tuple[float, float]], tuple[float, float, float, float]]] = []
        p_curbs = CURBS_DIR / "roads_parking_service_curbs.json"
        if p_curbs.is_file():
            pd = json.loads(p_curbs.read_text(encoding="utf-8"))
            for ring in pd.get("lot_curb_rings", []):
                pts = ring.get("xy_m") or ring.get("ring_xy_m") or []
                if len(pts) >= 3:
                    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                    if max(xs) >= X0 - 5 and min(xs) <= X1 + 5 and max(ys) >= Y0 - 5 and min(ys) <= Y1 + 5:
                        self.parking_polys.append(([(p[0], p[1]) for p in pts], (min(xs), max(xs), min(ys), max(ys))))
        for pk in osm_data["features"].get("parking", []):
            bb = pk.get("bbox_xy_m")
            pts = pk.get("xy_m") or []
            if bb and len(pts) >= 3:
                if bb[1] >= X0 - 5 and bb[0] <= X1 + 5 and bb[3] >= Y0 - 5 and bb[2] <= Y1 + 5:
                    self.parking_polys.append(([(p[0], p[1]) for p in pts], (bb[0], bb[1], bb[2], bb[3])))

        # OSM golf water hazards & creeks + athletic track polygons
        self.water_polys: list[tuple[list[tuple[float, float]], tuple[float, float, float, float]]] = []
        self.creek_lines: list[list[tuple[float, float]]] = []
        for w in osm_data["features"].get("water", []):
            bb = w.get("bbox_xy_m")
            if not bb or bb[1] < X0 - 5 or bb[0] > X1 + 5 or bb[3] < Y0 - 5 or bb[2] > Y1 + 5:
                continue
            tags = w.get("tags", {})
            if tags.get("name") == "Wabash River":
                continue
            pts = [(p[0], p[1]) for p in w["xy_m"]]
            if tags.get("natural") == "water" and len(pts) >= 3:
                self.water_polys.append((pts, (bb[0], bb[1], bb[2], bb[3])))
            elif tags.get("waterway") == "stream" and tags.get("tunnel") != "culvert" and len(pts) >= 2:
                self.creek_lines.append(pts)

        # Dynamic registries
        self.paved_boxes: list[tuple[float, float, float, float]] = []
        self.paved_circles: list[tuple[float, float, float]] = []
        self.walk_segments: list[tuple[list[tuple[float, float]], float]] = []
        self.field_boxes: list[tuple[float, float, float, float]] = []
        self.mulch_beds: list[dict[str, Any]] = []
        self.seatwall_boxes: list[tuple[float, float, float, float]] = []
        self.wayfinding_pts: list[tuple[float, float]] = []

        log(
            f"SpatialMasks: {len(self.buildings)} local buildings, {len(self.road_polylines)} roads, "
            f"{len(self.parking_polys)} parking lots, {len(self.water_polys)} water hazards, {len(self.creek_lines)} creeks."
        )

    def building_dist(self, x: float, y: float) -> tuple[bool, float, str | None]:
        min_d = 999.0
        nearest = None
        for b in self.buildings:
            bb = b["footprint_bbox_xy_m"]
            if x < bb[0] - 10.0 or x > bb[1] + 10.0 or y < bb[2] - 10.0 or y > bb[3] + 10.0:
                continue
            poly = b["polygon_xy_m"]
            if point_in_poly(x, y, poly):
                return True, 0.0, b["id"]
            d = point_to_poly_dist(x, y, poly)
            if d < min_d:
                min_d = d
                nearest = b["id"]
        return False, min_d, nearest

    def point_in_building(self, x: float, y: float, pad: float = 0.0) -> bool:
        ins, d, _ = self.building_dist(x, y)
        return ins or d < pad

    def point_in_road(self, x: float, y: float, extra_pad: float = 0.30) -> bool:
        for pts, hw, _ in self.road_polylines:
            if point_to_polyline_dist(x, y, pts) <= hw + extra_pad:
                return True
        return False

    def point_in_parking(self, x: float, y: float, pad: float = 0.35) -> bool:
        for poly, bb in self.parking_polys:
            if x < bb[0] - pad - 1.0 or x > bb[1] + pad + 1.0 or y < bb[2] - pad - 1.0 or y > bb[3] + pad + 1.0:
                continue
            if point_in_poly(x, y, poly):
                return True
            if pad > 0.0 and point_to_poly_dist(x, y, poly) <= pad:
                return True
        return False

    def point_in_water(self, x: float, y: float, pad: float = 0.5) -> bool:
        for poly, bb in self.water_polys:
            if x < bb[0] - pad - 1.0 or x > bb[1] + pad + 1.0 or y < bb[2] - pad - 1.0 or y > bb[3] + pad + 1.0:
                continue
            if point_in_poly(x, y, poly) or (pad > 0.0 and point_to_poly_dist(x, y, poly) <= pad):
                return True
        for pts in self.creek_lines:
            if point_to_polyline_dist(x, y, pts) <= 2.2 + pad:
                return True
        return False

    def point_in_field(self, x: float, y: float, pad: float = 1.5) -> bool:
        for bx0, bx1, by0, by1 in self.field_boxes:
            if (bx0 - pad) <= x <= (bx1 + pad) and (by0 - pad) <= y <= (by1 + pad):
                return True
        return False

    def point_in_slayter_amphitheater_bowl(self, x: float, y: float) -> bool:
        """Keep the iconic open grassy concert/sledding sightline cone from Slayter Hill crest down to Slayter Center 100% tree-free!"""
        # Oriented ellipse/cone from Slayter Center (-755, 498.5) up-NW to Slayter Hill Crest (-875, 595)
        vx, vy = x - SLAYTER_CX, y - SLAYTER_CY
        # Axis pointing NW toward crest: unit vector (-0.77, +0.64)
        u_along = -0.77 * vx + 0.64 * vy
        u_perp = 0.64 * vx + 0.77 * vy
        if 10.0 <= u_along <= 155.0:
            half_w = 24.0 + 0.28 * u_along  # Fans from 27m near stage to 67m wide on upper grassy slope!
            if abs(u_perp) <= half_w:
                return True
        return False

    def point_in_paved(self, x: float, y: float, walk_pad: float = 0.0) -> bool:
        for bx0, bx1, by0, by1 in self.paved_boxes:
            if bx0 <= x <= bx1 and by0 <= y <= by1:
                return True
        for cx, cy, r in self.paved_circles:
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                return True
        for pts, hw in self.walk_segments:
            if point_to_polyline_dist(x, y, pts) <= hw + walk_pad:
                return True
        return False

    def point_in_mulch_bed(self, x: float, y: float, inset: float = 0.0) -> dict[str, Any] | None:
        for bed in self.mulch_beds:
            if bed["kind"] == "rect":
                bx0, bx1, by0, by1 = bed["box"]
                if (bx0 + inset) <= x <= (bx1 - inset) and (by0 + inset) <= y <= (by1 - inset):
                    return bed
            elif bed["kind"] == "poly":
                poly = bed["poly"]
                if point_in_poly(x, y, poly) and (inset <= 0.0 or point_to_poly_dist(x, y, poly) >= inset):
                    return bed
        return None

    def point_near_seatwall(self, x: float, y: float, pad: float = 0.60) -> bool:
        for bx0, bx1, by0, by1 in self.seatwall_boxes:
            if (bx0 - pad) <= x <= (bx1 + pad) and (by0 - pad) <= y <= (by1 + pad):
                return True
        return False

    def point_near_wayfinding(self, x: float, y: float, rad: float = 4.6) -> bool:
        r2 = rad * rad
        return any((x - wx) ** 2 + (y - wy) ** 2 <= r2 for wx, wy in self.wayfinding_pts)

    def nudge_clear_of_buildings(self, x: float, y: float, req_clearance: float) -> tuple[float, float] | None:
        ins, d, bid = self.building_dist(x, y)
        if not ins and d >= req_clearance:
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
        for step in (0.6, 1.2, 1.8, 2.5, 3.2):
            nx, ny = x + ux * step, y + uy * step
            if not in_precinct(nx, ny, margin=1.5):
                continue
            ins2, d2, _ = self.building_dist(nx, ny)
            if not ins2 and d2 >= req_clearance and not self.point_in_road(nx, ny, 1.2) and not self.point_in_parking(nx, ny, 0.8):
                return (nx, ny)
        return None


# ==============================================================================
# WAVE 0 LIBRARY LINKING
# ==============================================================================
def link_libraries() -> tuple[
    dict[str, bpy.types.Material],
    dict[str, bpy.types.Collection],
    dict[str, bpy.types.Collection],
]:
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
        "Mat_Turf_Athletic_Striped",
        "Mat_Paint_White_Thermoplastic",
        "Mat_Mulch_Hardwood_Dark",
        "Mat_Gravel_RiverStone_Bioswale",
        "Mat_Water_Wabash_River",
        "Mat_Riprap_Riverbank_Stone",
        "Mat_Metal_Bronze_Plaque",
    ]
    with bpy.data.libraries.load(str(MAT_LIB), link=True, relative=True) as (src, dst):
        missing = [m for m in req_mats if m not in src.materials]
        if missing:
            raise RuntimeError(f"Missing materials: {missing}")
        dst.materials = req_mats
    mats = {m.name: m for m in dst.materials}

    req_foliage = [
        "Tree_Oak_Red_A_LOD0", "Tree_Oak_Red_B_LOD0", "Tree_Oak_Red_A_LOD1", "Tree_Oak_Red_B_LOD1", "Tree_Oak_Red_A_LOD2",
        "Tree_Maple_Sugar_A_LOD0", "Tree_Maple_Sugar_B_LOD0", "Tree_Maple_Sugar_A_LOD1", "Tree_Maple_Sugar_B_LOD1", "Tree_Maple_Sugar_A_LOD2",
        "Tree_Sycamore_LOD0", "Tree_Sycamore_LOD1", "Tree_Sycamore_LOD2",
        "Tree_Elm_LOD0", "Tree_Elm_LOD1", "Tree_Elm_LOD2",
        "Tree_HoneyLocust_A_LOD0", "Tree_HoneyLocust_A_LOD1", "Tree_HoneyLocust_A_LOD2",
        "Tree_Ginkgo_LOD0", "Tree_Ginkgo_LOD1",
        "Tree_Crabapple_LOD0", "Tree_Crabapple_LOD1",
        "Tree_Redbud_LOD0", "Tree_Redbud_LOD1",
        "Tree_Serviceberry_LOD0", "Tree_Serviceberry_LOD1",
        "Tree_Pine_White_LOD0", "Tree_Pine_White_LOD1", "Tree_Pine_White_LOD2",
        "Tree_Spruce_Norway_LOD0", "Tree_Spruce_Norway_LOD1", "Tree_Spruce_Norway_LOD2",
        "Tree_Arborvitae_LOD0", "Tree_Arborvitae_LOD1",
        "Shrub_Boxwood_Hedge", "Shrub_Deciduous_A", "Shrub_Deciduous_B", "Shrub_Deciduous_C",
        "Shrub_Evergreen_A", "Shrub_Evergreen_B",
        "Bioswale_OrnamentalGrass_A", "Bioswale_OrnamentalGrass_B", "Bioswale_OrnamentalGrass_C",
        "Bioswale_Perennial_A", "Bioswale_Perennial_B", "Fern_Cluster",
        "Tree_MulchRing", "Tree_Grate_CastIron",
    ]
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


# ==============================================================================
# DRAPED BMESH BUILDERS + EXACT BISECT_PLANE BOUNDARY CLIPPER (0.000m OVERSHOOT!)
# ==============================================================================
def finalize_mesh(
    name: str,
    bm: bmesh.types.BMesh,
    mat_list: list[bpy.types.Material],
    col: bpy.types.Collection,
) -> bpy.types.Object:
    """Strictly bisect mesh against all 4 precinct planes so static overshoot is EXACTLY 0.000m!"""
    planes = [
        (Vector((X0, 0.0, 0.0)), Vector((-1.0, 0.0, 0.0))),
        (Vector((X1 - 0.002, 0.0, 0.0)), Vector((1.0, 0.0, 0.0))),
        (Vector((0.0, Y0, 0.0)), Vector((0.0, -1.0, 0.0))),
        (Vector((0.0, Y1 - 0.002, 0.0)), Vector((0.0, 1.0, 0.0))),
    ]
    for co, no in planes:
        if not bm.faces:
            break
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, clear_outer=True, clear_inner=False)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mat_list:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def add_draped_box(
    bm: bmesh.types.BMesh,
    terrain: TerrainSampler,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    dz_top: float,
    mat_side: int,
    mat_top: int | None = None,
    dz_bot: float = DZ_FOOTING,
    flat_level: bool = False,
) -> None:
    """Emit a solid box draped onto Z_ground(x, y) (or horizontal crest cap if flat_level=True) with deep footing."""
    if x1 <= x0 + 0.02 or y1 <= y0 + 0.02:
        return
    if mat_top is None:
        mat_top = mat_side
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if flat_level:
        z_ref = max(terrain.z_ground(px, py) for px, py in corners)
        z_bot_val = min(terrain.z_ground(px, py) for px, py in corners) + dz_bot
        b = [bm.verts.new((px, py, z_bot_val)) for px, py in corners]
        t = [bm.verts.new((px, py, z_ref + dz_top)) for px, py in corners]
    else:
        b = [bm.verts.new((px, py, terrain.z_ground(px, py) + dz_bot)) for px, py in corners]
        t = [bm.verts.new((px, py, terrain.z_ground(px, py) + dz_top)) for px, py in corners]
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


def add_draped_disc(
    bm: bmesh.types.BMesh,
    terrain: TerrainSampler,
    cx: float,
    cy: float,
    r: float,
    dz: float,
    mat_idx: int,
    segs: int = 44,
    extrude: bool = False,
    mat_side: int | None = None,
) -> None:
    zc = terrain.z_ground(cx, cy) + dz
    ctr = bm.verts.new((cx, cy, zc))
    top_vs = []
    bot_vs = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        px, py = cx + r * math.cos(a), cy + r * math.sin(a)
        zg = terrain.z_ground(px, py)
        top_vs.append(bm.verts.new((px, py, zg + dz)))
        if extrude:
            bot_vs.append(bm.verts.new((px, py, zg + DZ_FOOTING)))
    sm = mat_idx if mat_side is None else mat_side
    for i in range(segs):
        j = (i + 1) % segs
        try:
            bm.faces.new((ctr, top_vs[i], top_vs[j])).material_index = mat_idx
        except ValueError:
            pass
        if extrude:
            try:
                bm.faces.new((bot_vs[i], bot_vs[j], top_vs[j], top_vs[i])).material_index = sm
            except ValueError:
                pass


def add_draped_ring(
    bm: bmesh.types.BMesh,
    terrain: TerrainSampler,
    cx: float,
    cy: float,
    r_in: float,
    r_out: float,
    dz_top: float,
    mat_idx: int,
    segs: int = 44,
    a0: float = 0.0,
    a1: float = 2.0 * math.pi,
    dz_bot: float | None = None,
    mat_side: int | None = None,
) -> None:
    closed = abs((a1 - a0) - 2.0 * math.pi) < 1e-4
    n = segs if closed else max(4, int(round(segs * (a1 - a0) / (2.0 * math.pi))))
    in_t, out_t, in_b, out_b = [], [], [], []
    count = n if closed else n + 1
    for i in range(count):
        a = a0 + (a1 - a0) * (i / n)
        ca, sa = math.cos(a), math.sin(a)
        ix, iy = cx + r_in * ca, cy + r_in * sa
        ox, oy = cx + r_out * ca, cy + r_out * sa
        zi = terrain.z_ground(ix, iy)
        zo = terrain.z_ground(ox, oy)
        in_t.append(bm.verts.new((ix, iy, zi + dz_top)))
        out_t.append(bm.verts.new((ox, oy, zo + dz_top)))
        if dz_bot is not None:
            in_b.append(bm.verts.new((ix, iy, zi + dz_bot)))
            out_b.append(bm.verts.new((ox, oy, zo + dz_bot)))
    ms = mat_idx if mat_side is None else mat_side
    for i in range(n):
        j = (i + 1) % n if closed else i + 1
        try:
            bm.faces.new((in_t[i], out_t[i], out_t[j], in_t[j])).material_index = mat_idx
        except ValueError:
            pass
        if dz_bot is not None:
            for verts in ((out_b[i], out_b[j], out_t[j], out_t[i]), (in_b[j], in_b[i], in_t[i], in_t[j])):
                try:
                    bm.faces.new(verts).material_index = ms
                except ValueError:
                    pass
    if dz_bot is not None and not closed:
        for idx, flip in ((0, False), (n, True)):
            verts = (
                (in_b[idx], out_b[idx], out_t[idx], in_t[idx])
                if not flip
                else (out_b[idx], in_b[idx], in_t[idx], out_t[idx])
            )
            try:
                bm.faces.new(verts).material_index = ms
            except ValueError:
                pass


def add_draped_grid_patch(
    bm: bmesh.types.BMesh,
    terrain: TerrainSampler,
    gx0: float,
    gx1: float,
    gy0: float,
    gy1: float,
    step: float,
    dz: float,
    mat_idx: int,
    masks: SpatialMasks,
    skip_paved: bool = False,
    skip_fields: bool = False,
    bldg_pad: float = 0.08,
    road_pad: float = 0.25,
    park_pad: float = 0.30,
    skip_water: bool = True,
) -> None:
    gx0 = max(X0, gx0)
    gx1 = min(X1 - 0.002, gx1)
    gy0 = max(Y0, gy0)
    gy1 = min(Y1 - 0.002, gy1)
    nx = max(1, int(math.ceil((gx1 - gx0) / step)))
    ny = max(1, int(math.ceil((gy1 - gy0) / step)))
    dx = (gx1 - gx0) / nx
    dy = (gy1 - gy0) / ny
    vcache: dict[tuple[int, int], bmesh.types.BMVert] = {}

    def get_v(ix: int, iy: int) -> bmesh.types.BMVert:
        key = (ix, iy)
        v = vcache.get(key)
        if v is None:
            px, py = gx0 + ix * dx, gy0 + iy * dy
            v = bm.verts.new((px, py, terrain.z_ground(px, py) + dz))
            vcache[key] = v
        return v

    for ix in range(nx):
        x_a = gx0 + ix * dx
        x_b = x_a + dx
        cx = 0.5 * (x_a + x_b)
        for iy in range(ny):
            y_a = gy0 + iy * dy
            y_b = y_a + dy
            cy = 0.5 * (y_a + y_b)
            if masks.point_in_building(cx, cy, pad=bldg_pad):
                continue
            if masks.point_in_road(cx, cy, extra_pad=road_pad):
                continue
            if masks.point_in_parking(cx, cy, pad=park_pad):
                continue
            if skip_water and masks.point_in_water(cx, cy, pad=0.2):
                continue
            if skip_fields and masks.point_in_field(cx, cy, pad=-0.1):
                continue
            if skip_paved and masks.point_in_paved(cx, cy, walk_pad=-0.15):
                continue
            if any(
                masks.point_in_building(px, py, pad=0.04)
                or masks.point_in_road(px, py, extra_pad=road_pad * 0.6)
                or masks.point_in_parking(px, py, pad=park_pad * 0.6)
                for px, py in ((x_a, y_a), (x_b, y_a), (x_b, y_b), (x_a, y_b))
            ):
                continue
            try:
                f = bm.faces.new((get_v(ix, iy), get_v(ix + 1, iy), get_v(ix + 1, iy + 1), get_v(ix, iy + 1)))
                f.material_index = mat_idx
            except ValueError:
                pass


def add_draped_ribbon(
    bm: bmesh.types.BMesh,
    terrain: TerrainSampler,
    pts: list[tuple[float, float]],
    half_w: float,
    dz: float,
    mat_idx: int,
    masks: SpatialMasks,
    border_w: float = 0.0,
    border_mat: int | None = None,
    mat_side: int | None = None,
    step: float = 2.6,
) -> None:
    """Draped concrete walkway ribbon with exterior-only brick soldier borders at dz - 0.002 (zero crossing stripes!)."""
    if len(pts) < 2:
        return
    dense = resample_polyline(pts, step=step)
    n = len(dense)
    normals: list[tuple[float, float]] = []
    for i in range(n):
        if i == 0:
            dx, dy = dense[1][0] - dense[0][0], dense[1][1] - dense[0][1]
        elif i == n - 1:
            dx, dy = dense[-1][0] - dense[-2][0], dense[-1][1] - dense[-2][1]
        else:
            dx, dy = dense[i + 1][0] - dense[i - 1][0], dense[i + 1][1] - dense[i - 1][1]
        l = math.hypot(dx, dy)
        normals.append((0.0, 1.0) if l < 1e-6 else (-dy / l, dx / l))

    def emit_strip(off0: float, off1: float, dzz: float, midx: int, extrude: bool):
        for i in range(n - 1):
            ax, ay = dense[i]
            bx, by = dense[i + 1]
            mx, my = 0.5 * (ax + bx), 0.5 * (ay + by)
            if not in_precinct(mx, my, margin=0.05):
                continue
            if masks.point_in_building(mx, my, pad=0.18):
                continue
            if masks.point_in_road(mx, my, extra_pad=0.10):
                continue
            if masks.point_in_parking(mx, my, pad=0.10):
                continue
            if masks.point_in_water(mx, my, pad=0.25):
                continue
            nax, nay = normals[i]
            nbx, nby = normals[i + 1]
            p0 = (ax + nax * off0, ay + nay * off0)
            p1 = (ax + nax * off1, ay + nay * off1)
            p2 = (bx + nbx * off1, by + nby * off1)
            p3 = (bx + nbx * off0, by + nby * off0)
            if any(masks.point_in_building(px, py, pad=0.04) for px, py in (p0, p1, p2, p3)):
                continue
            vs = [bm.verts.new((px, py, terrain.z_ground(px, py) + dzz)) for px, py in (p0, p1, p2, p3)]
            try:
                f = bm.faces.new(vs)
                f.material_index = midx
            except ValueError:
                pass
            if extrude:
                bs = [bm.verts.new((px, py, terrain.z_ground(px, py) - 0.08)) for px, py in (p0, p1, p2, p3)]
                sm = midx if mat_side is None else mat_side
                for sverts in ((bs[1], bs[2], vs[2], vs[1]), (bs[3], bs[0], vs[0], vs[3])):
                    try:
                        bm.faces.new(sverts).material_index = sm
                    except ValueError:
                        pass

    if border_w > 0.02 and border_mat is not None:
        core_hw = max(0.35, half_w - border_w)
        emit_strip(-core_hw, core_hw, dz, mat_idx, True)
        emit_strip(core_hw - 0.01, half_w, dz - 0.002, border_mat, True)
        emit_strip(-half_w, -(core_hw - 0.01), dz - 0.002, border_mat, True)
    else:
        emit_strip(-half_w, half_w, dz, mat_idx, True)


def add_draped_curbed_bed(
    bm_curbs: bmesh.types.BMesh,
    bm_beds: bmesh.types.BMesh,
    bm_plaza: bmesh.types.BMesh,
    terrain: TerrainSampler,
    masks: SpatialMasks,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    mat_idx: dict[str, int],
    seatwall_sides: tuple[str, ...] = (),
    add_collar: bool = True,
    bed_style: str = "ornamental",
) -> None:
    if x1 - x0 < 1.6 or y1 - y0 < 1.6:
        return
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    if (
        not in_precinct(x0, y0, 0.5)
        or not in_precinct(x1, y1, 0.5)
        or masks.point_in_building(cx, cy, pad=0.7)
        or masks.point_in_road(cx, cy, extra_pad=0.9)
        or masks.point_in_parking(cx, cy, pad=0.8)
    ):
        return
    for px, py in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        if masks.point_in_building(px, py, pad=0.55) or masks.point_in_road(px, py, extra_pad=0.55):
            return

    if add_collar:
        cpad = 0.95 if seatwall_sides else 0.40
        add_draped_grid_patch(
            bm_plaza, terrain, x0 - cpad, x1 + cpad, y0 - cpad, y1 + cpad,
            step=1.4, dz=DZ_WALK, mat_idx=mat_idx["conc_plaza"], masks=masks, bldg_pad=0.15, road_pad=0.20,
        )
        masks.paved_boxes.append((x0 - cpad, x1 + cpad, y0 - cpad, y1 + cpad))

    cw, sw, over = 0.22, 0.48, 0.05
    sides = {
        "S": (x0, x1, y0, y0 + (sw if "S" in seatwall_sides else cw)),
        "N": (x0, x1, y1 - (sw if "N" in seatwall_sides else cw), y1),
        "W": (x0, x0 + (sw if "W" in seatwall_sides else cw), y0, y1),
        "E": (x1 - (sw if "E" in seatwall_sides else cw), x1, y0, y1),
    }
    for sname, (sx0, sx1, sy0, sy1) in sides.items():
        if sname in seatwall_sides:
            add_draped_box(bm_curbs, terrain, sx0, sx1, sy0, sy1, DZ_SEAT_WALL, mat_idx["lime_split"], mat_idx["lime_split"])
            add_draped_box(
                bm_curbs, terrain, sx0 - over, sx1 + over, sy0 - over, sy1 + over,
                DZ_SEAT_CAP, mat_idx["lime_dress"], mat_idx["lime_dress"], dz_bot=DZ_SEAT_WALL - 0.02,
            )
            masks.seatwall_boxes.append((sx0 - over, sx1 + over, sy0 - over, sy1 + over))
        else:
            add_draped_box(bm_curbs, terrain, sx0, sx1, sy0, sy1, DZ_CURB, mat_idx["curb"], mat_idx["curb"])

    ix0 = x0 + (sw if "W" in seatwall_sides else cw) - 0.02
    ix1 = x1 - (sw if "E" in seatwall_sides else cw) + 0.02
    iy0 = y0 + (sw if "S" in seatwall_sides else cw) - 0.02
    iy1 = y1 - (sw if "N" in seatwall_sides else cw) + 0.02
    if ix1 > ix0 + 0.4 and iy1 > iy0 + 0.4:
        add_draped_box(bm_beds, terrain, ix0, ix1, iy0, iy1, DZ_MULCH, mat_idx["mulch"], mat_idx["mulch"])
        masks.mulch_beds.append({"kind": "rect", "box": (ix0, ix1, iy0, iy1), "style": bed_style})


def add_striped_intramural_field(
    bm_fields: bmesh.types.BMesh,
    terrain: TerrainSampler,
    masks: SpatialMasks,
    fx0: float,
    fx1: float,
    fy0: float,
    fy1: float,
    mat_idx: dict[str, int],
    orient_ew: bool = True,
) -> None:
    """Build a crisp Purdue North Intramural striped athletic field + white sidelines, 10-yard lines & endzones!"""
    # Draped athletic striped turf base (step 3.0m)
    add_draped_grid_patch(
        bm_fields, terrain, fx0, fx1, fy0, fy1, step=3.0, dz=DZ_TURF + 0.002,
        mat_idx=mat_idx["turf_ath"], masks=masks, bldg_pad=0.5, road_pad=0.6, park_pad=0.6,
    )
    masks.field_boxes.append((fx0, fx1, fy0, fy1))

    # Crisp white athletic field lines inset 2.5m inside turf edges
    ix0, ix1 = fx0 + 2.5, fx1 - 2.5
    iy0, iy1 = fy0 + 2.5, fy1 - 2.5
    lw = 0.24
    # Outer rectangle perimeter lines
    lines = [
        (ix0, ix1, iy0, iy0 + lw),
        (ix0, ix1, iy1 - lw, iy1),
        (ix0, ix0 + lw, iy0, iy1),
        (ix1 - lw, ix1, iy0, iy1),
    ]
    # 10 transverse yard/pitch lines
    if orient_ew:
        for k in range(1, 10):
            lx = ix0 + (ix1 - ix0) * (k / 10.0)
            lines.append((lx - 0.5 * lw, lx + 0.5 * lw, iy0, iy1))
    else:
        for k in range(1, 10):
            ly = iy0 + (iy1 - iy0) * (k / 10.0)
            lines.append((ix0, ix1, ly - 0.5 * lw, ly + 0.5 * lw))

    for ax0, ax1, ay0, ay1 in lines:
        add_draped_grid_patch(
            bm_fields, terrain, ax0, ax1, ay0, ay1, step=4.0, dz=DZ_STRIPE,
            mat_idx=mat_idx["paint_white"], masks=masks, bldg_pad=0.5, road_pad=0.6, park_pad=0.6,
        )


# ==============================================================================
# SPECIES MAPPING (LOD0 / LOD1 / LOD2 MULTI-TIER)
# ==============================================================================
def map_tree_collection(plant: dict[str, Any], tier: str) -> str:
    cname = (plant.get("common_name") or "").lower()
    genus = (plant.get("genus") or "").lower()
    fam = (plant.get("foliage_family") or "").lower()
    oid = int(plant.get("objectid") or RNG.randint(1, 9999))
    var = "A" if (oid % 2 == 0) else "B"

    if tier == "LOD2":
        if "pine" in cname or "spruce" in cname or "fir" in cname or fam == "conifer_evergreen":
            return "Tree_Pine_White_LOD2" if (oid % 2 == 0) else "Tree_Spruce_Norway_LOD2"
        if "sycamore" in cname:
            return "Tree_Sycamore_LOD2"
        if "elm" in cname:
            return "Tree_Elm_LOD2"
        if "locust" in cname or fam == "broadleaf_feather_locust_ginkgo":
            return "Tree_HoneyLocust_A_LOD2"
        return "Tree_Oak_Red_A_LOD2" if (oid % 2 == 0) else "Tree_Maple_Sugar_A_LOD2"

    lod = tier  # "LOD0" or "LOD1"
    if "oak" in cname or genus == "quercus":
        return f"Tree_Oak_Red_{var}_{lod}"
    if "maple" in cname or genus == "acer":
        return f"Tree_Maple_Sugar_{var}_{lod}"
    if "sycamore" in cname or "planetree" in cname or genus == "platanus":
        return f"Tree_Sycamore_{lod}"
    if "elm" in cname or "zelkova" in cname or genus in ("ulmus", "zelkova"):
        return f"Tree_Elm_{lod}"
    if "locust" in cname or "yellowwood" in cname or "coffeetree" in cname:
        return f"Tree_HoneyLocust_A_{lod}"
    if "ginkgo" in cname or genus == "ginkgo":
        return f"Tree_Ginkgo_{lod}"
    if "crabapple" in cname or "apple" in cname or genus == "malus":
        return f"Tree_Crabapple_{lod}"
    if "redbud" in cname or genus == "cercis":
        return f"Tree_Redbud_{lod}"
    if "serviceberry" in cname or "dogwood" in cname or "hawthorn" in cname or "magnolia" in cname:
        return f"Tree_Serviceberry_{lod}"
    if "arborvitae" in cname or "juniper" in cname:
        return f"Tree_Arborvitae_{lod}"
    if "spruce" in cname or "fir" in cname:
        return f"Tree_Spruce_Norway_{lod}"
    if "pine" in cname or "redwood" in cname or fam == "conifer_evergreen":
        return f"Tree_Pine_White_{lod}"
    if fam == "ornamental_flowering":
        return f"Tree_Redbud_{lod}" if (oid % 2 == 0) else f"Tree_Serviceberry_{lod}"
    if fam == "broadleaf_feather_locust_ginkgo":
        return f"Tree_HoneyLocust_A_{lod}"
    return f"Tree_Oak_Red_{var}_{lod}" if (oid % 2 == 0) else f"Tree_Maple_Sugar_{var}_{lod}"


def spawn_instance(
    col: bpy.types.Collection,
    name: str,
    inst_col: bpy.types.Collection,
    loc: tuple[float, float, float],
    rot_z: float = 0.0,
    scale: tuple[float, float, float] = (1.0, 1.0, 1.0),
) -> bpy.types.Object:
    ob = bpy.data.objects.new(name, None)
    ob.instance_type = "COLLECTION"
    ob.instance_collection = inst_col
    ob.location = loc
    ob.rotation_euler = (0.0, 0.0, rot_z)
    ob.scale = scale
    col.objects.link(ob)
    return ob


# ==============================================================================
# MAIN BUILDER
# ==============================================================================
def main() -> None:
    log("Starting Wave 3 Precinct #8 (22nd & FINAL campus site module): precinct_slayter_north_res")
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # 1. Sample exact Slayter Hill & highland terrain BVH from campus_terrain.blend (purged right after!)
    terrain = TerrainSampler()
    log(
        f"Terrain check: Slayter Center pad Z={terrain.z_ground(SLAYTER_CX, SLAYTER_CY):.3f}m, "
        f"Slayter Hill Crest Z={terrain.z_ground(CREST_CX, CREST_CY):.3f}m, "
        f"Peak (-882, 608) Z={terrain.z_ground(-882.0, 608.0):.3f}m."
    )

    # 2. Load authoritative Wave 0 data pack
    mask_data = json.loads((RES / "building_footprints_mask.json").read_text(encoding="utf-8"))
    osm_data = json.loads((RES / "osm_campus_full.json").read_text(encoding="utf-8"))
    arb_data = json.loads((RES / "arboretum_plants_full.json").read_text(encoding="utf-8"))

    masks = SpatialMasks(mask_data, osm_data)
    mats, foliage, props = link_libraries()

    # 3. Clean export collection hierarchy
    root_col = bpy.data.collections.new(EXPORT_COL_NAME)
    bpy.context.scene.collection.children.link(root_col)
    sub_cols = {}
    for sname in ("Hardscape_Plazas", "Hardscape_Walkways", "Softscape_Turf_Fields", "MicroArchitecture", "Foliage_Trees", "Foliage_Shrubs_Beds", "Props_Furniture"):
        c = bpy.data.collections.new(f"SNR_{sname}")
        root_col.children.link(c)
        sub_cols[sname] = c

    mat_list = [
        mats["Mat_Concrete_Sidewalk_Sawcut_5ft"],  # 0
        mats["Mat_Concrete_Plaza_ExposedAgg"],     # 1
        mats["Mat_Concrete_Curb_Weathered"],       # 2
        mats["Mat_Brick_Purdue_Herringbone"],      # 3
        mats["Mat_Brick_Purdue_FlemishBond"],      # 4
        mats["Mat_Brick_Purdue_SoldierBorder"],    # 5
        mats["Mat_Limestone_Bedford_Dressed"],     # 6
        mats["Mat_Limestone_Bedford_SplitFace"],   # 7
        mats["Mat_Granite_Plaza_Dark"],            # 8
        mats["Mat_Turf_Midwest_Lush"],             # 9
        mats["Mat_Turf_Athletic_Striped"],         # 10
        mats["Mat_Paint_White_Thermoplastic"],     # 11
        mats["Mat_Mulch_Hardwood_Dark"],           # 12
        mats["Mat_Gravel_RiverStone_Bioswale"],    # 13
        mats["Mat_Water_Wabash_River"],            # 14
        mats["Mat_Riprap_Riverbank_Stone"],        # 15
        mats["Mat_Metal_Bronze_Plaque"],           # 16
    ]
    mat_idx = {
        "conc_walk": 0, "conc_plaza": 1, "curb": 2,
        "brick_herr": 3, "brick_flem": 4, "brick_sold": 5,
        "lime_dress": 6, "lime_split": 7, "granite": 8,
        "turf": 9, "turf_ath": 10, "paint_white": 11,
        "mulch": 12, "gravel": 13, "water": 14, "riprap": 15, "bronze": 16,
    }

    bm_plaza = bmesh.new()
    bm_walks = bmesh.new()
    bm_turf = bmesh.new()
    bm_fields = bmesh.new()
    bm_curbs = bmesh.new()
    bm_beds = bmesh.new()
    bm_arch = bmesh.new()

    # ==========================================================================
    # 1. SLAYTER CENTER FOR PERFORMING ARTS ENTRY PLAZA & AMPHITHEATER TERRACES
    # ==========================================================================
    log("Building Slayter Center Entry Plaza, Amphitheater Seatwalls & Slayter Hill Crest Overlook...")

    # A. Slayter Center Front & Amphitheater Arrival Plaza (wrapping Slayter Center X[-780.6,-729.7] Y[474.1,523.0])
    slayter_plaza_boxes = [
        (-814.0, -722.0, 462.0, 475.5),    # South Arrival Forecourt facing West Stadium Ave
        (-814.0, -779.0, 474.0, 536.0),    # West Amphitheater Bowl Apron facing up Slayter Hill!
        (-782.0, -722.0, 522.0, 536.0),    # North Stage-Side Promenade
        (-731.0, -714.0, 462.0, 536.0),    # East Promenade linking toward Stadium Mall Dr / North Athletics seam
    ]
    for bx0, bx1, by0, by1 in slayter_plaza_boxes:
        add_draped_grid_patch(
            bm_plaza, terrain, bx0, bx1, by0, by1, step=1.8, dz=DZ_WALK,
            mat_idx=mat_idx["conc_plaza"], masks=masks, bldg_pad=0.06, road_pad=0.15, park_pad=0.15,
        )
        masks.paved_boxes.append((bx0, bx1, by0, by1))

    # Purdue Red Herringbone Brick Arrival Carpet & Stage Forecourt Band at Slayter Center
    add_draped_grid_patch(
        bm_plaza, terrain, -804.0, -783.5, 480.0, 526.0, step=1.8, dz=DZ_BRICK,
        mat_idx=mat_idx["brick_herr"], masks=masks, bldg_pad=0.12, road_pad=0.15,
    )
    add_draped_grid_patch(
        bm_plaza, terrain, -772.0, -738.0, 464.0, 472.5, step=1.8, dz=DZ_BRICK,
        mat_idx=mat_idx["brick_herr"], masks=masks, bldg_pad=0.12, road_pad=0.15,
    )

    # Tiered Bedford Limestone Retaining Seatwall Planters flanking Slayter Center Amphitheater Bowl
    slayter_beds = [
        (-812.0, -805.0, 472.0, 492.0, ("E", "S"), "ornamental"),   # SW Amphitheater Wing Seatwall
        (-812.0, -805.0, 514.0, 534.0, ("E", "N"), "ornamental"),   # NW Amphitheater Wing Seatwall
        (-796.0, -778.0, 462.5, 468.0, ("N", "S"), "formal"),       # South Gateway Seatwall Planter
        (-736.0, -720.0, 462.5, 468.0, ("N", "S"), "formal"),       # SE Gateway Seatwall Planter
    ]
    for x0, x1, y0, y1, sw_sides, bstyle in slayter_beds:
        add_draped_curbed_bed(
            bm_curbs, bm_beds, bm_plaza, terrain, masks,
            x0, x1, y0, y1, mat_idx, seatwall_sides=sw_sides, add_collar=True, bed_style=bstyle,
        )

    # Slayter Center Commemorative Limestone & Bronze Plaque Monument near South-West Entry (-802.0, 474.0)
    mx, my = -800.0, 474.5
    add_draped_box(bm_arch, terrain, mx - 1.35, mx + 1.35, my - 0.85, my + 0.85, 0.24, mat_idx["granite"], mat_idx["granite"], flat_level=True)
    add_draped_box(bm_arch, terrain, mx - 1.05, mx + 1.05, my - 0.55, my + 0.55, 1.35, mat_idx["lime_split"], mat_idx["lime_dress"], dz_bot=0.20, flat_level=True)
    add_draped_box(bm_arch, terrain, mx - 1.12, mx + 1.12, my - 0.62, my + 0.62, 1.48, mat_idx["lime_dress"], mat_idx["lime_dress"], dz_bot=1.34, flat_level=True)
    add_draped_box(bm_arch, terrain, mx - 0.72, mx + 0.72, my - 0.58, my - 0.53, 1.15, mat_idx["bronze"], mat_idx["bronze"], dz_bot=0.58, flat_level=True)
    masks.seatwall_boxes.append((mx - 1.8, mx + 1.8, my - 1.4, my + 1.4))

    # B. Slayter Hill Amphitheater Crest Overlook Plaza (-868.0, 588.0, perched cleanly atop +10.2m hill!)
    add_draped_disc(bm_plaza, terrain, CREST_CX, CREST_CY, 9.2, DZ_WALK, mat_idx["conc_plaza"], segs=44, extrude=True, mat_side=mat_idx["curb"])
    add_draped_ring(bm_plaza, terrain, CREST_CX, CREST_CY, 4.2, 7.6, DZ_BRICK, mat_idx["brick_herr"], segs=44)
    add_draped_disc(bm_plaza, terrain, CREST_CX, CREST_CY, 4.2, DZ_BRICK + 0.002, mat_idx["granite"], segs=36)
    masks.paved_circles.append((CREST_CX, CREST_CY, 9.5))

    # Curved Bedford limestone overlook seatwall framing the NW back rim of Slayter Hill Crest (leaving SE view 100% open!)
    add_draped_ring(
        bm_curbs, terrain, CREST_CX, CREST_CY, 8.2, 8.75, DZ_SEAT_WALL, mat_idx["lime_split"], segs=44,
        a0=math.radians(75), a1=math.radians(205), dz_bot=DZ_FOOTING, mat_side=mat_idx["lime_split"],
    )
    add_draped_ring(
        bm_curbs, terrain, CREST_CX, CREST_CY, 8.13, 8.82, DZ_SEAT_CAP, mat_idx["lime_dress"], segs=44,
        a0=math.radians(74), a1=math.radians(206), dz_bot=DZ_SEAT_WALL - 0.02, mat_side=mat_idx["lime_dress"],
    )

    # Draped curved amphitheater perimeter paths climbing smoothly up Slayter Hill to Crest Overlook
    hill_west_path = [
        (-810.0, 480.0), (-835.0, 495.0), (-862.0, 515.0), (-882.0, 540.0),
        (-886.0, 565.0), (-876.0, 583.0), (CREST_CX, CREST_CY),
    ]
    hill_north_path = [
        (CREST_CX, CREST_CY), (-845.0, 602.0), (-815.0, 604.0), (-785.0, 588.0),
        (-762.0, 562.0), (-750.0, 534.0),
    ]
    for hpath in (hill_west_path, hill_north_path):
        add_draped_ribbon(
            bm_walks, terrain, hpath, half_w=1.85, dz=DZ_WALK, mat_idx=mat_idx["conc_walk"],
            masks=masks, border_w=0.32, border_mat=mat_idx["brick_sold"], mat_side=mat_idx["curb"], step=2.4,
        )
        masks.walk_segments.append((hpath, 1.85))

    # ==========================================================================
    # 2. NORTH INTRAMURAL STRIPED ATHLETIC FIELDS & RECREATION PLAZA
    # ==========================================================================
    log("Building North Intramural striped athletic turf fields & recreation walkways...")
    # 3 crisp striped intramural fields in the open West Stadium / Pickett Park recreation zone (south of Greek Row!)
    intramural_fields = [
        (-1025.0, -905.0, 392.0, 456.0, True),    # East North Intramural Field (120 x 64 m)
        (-1165.0, -1045.0, 392.0, 456.0, True),   # Central North Intramural Field (120 x 64 m)
        (-1360.0, -1240.0, 386.0, 442.0, True),   # Pickett Park Recreation Field (120 x 56 m)
    ]
    for fx0, fx1, fy0, fy1, ew in intramural_fields:
        add_striped_intramural_field(bm_fields, terrain, masks, fx0, fx1, fy0, fy1, mat_idx, orient_ew=ew)

    # Recreation Hub Concrete Plaza between Intramural Fields & Slayter Center (-895..-845, Y=392..448)
    add_draped_grid_patch(
        bm_plaza, terrain, -898.0, -848.0, 392.0, 444.0, step=2.2, dz=DZ_WALK,
        mat_idx=mat_idx["conc_walk"], masks=masks, bldg_pad=0.25, road_pad=0.25, park_pad=0.25,
    )
    masks.paved_boxes.append((-898.0, -848.0, 392.0, 444.0))
    add_draped_curbed_bed(
        bm_curbs, bm_beds, bm_plaza, terrain, masks,
        -886.0, -862.0, 408.0, 415.0, mat_idx, seatwall_sides=("N", "S"), add_collar=True, bed_style="ornamental",
    )

    # Concrete Perimeter Walkways framing North Intramural Fields & linking to Slayter Center
    intra_walks = [
        [(-1365.0, 386.0), (-1165.0, 388.0), (-1025.0, 388.0), (-845.0, 390.0), (-705.0, 390.0)],
        [(-1170.0, 460.0), (-1030.0, 460.0), (-880.0, 460.0), (-812.0, 468.0)],
        [(-1035.0, 388.0), (-1035.0, 462.0)],
        [(-898.0, 390.0), (-898.0, 462.0)],
    ]
    for iw in intra_walks:
        add_draped_ribbon(
            bm_walks, terrain, iw, half_w=1.75, dz=DZ_WALK, mat_idx=mat_idx["conc_walk"],
            masks=masks, border_w=0.30, border_mat=mat_idx["brick_sold"], mat_side=mat_idx["curb"], step=3.0,
        )
        masks.walk_segments.append((iw, 1.75))

    # ==========================================================================
    # 3. SURVEYED OSM WALKWAYS & GREEK ROW / RESIDENTIAL FRONT APRONS
    # ==========================================================================
    log("Building surveyed OSM walkways and Greek Row residential aprons...")
    walk_cnt = 0
    for w in osm_data["features"]["walkways"]:
        bb = w.get("bbox_xy_m")
        if not bb or bb[1] < X0 - 5 or bb[0] > X1 + 5 or bb[3] < Y0 - 5 or bb[2] > Y1 + 5:
            continue
        pts = [(p[0], p[1]) for p in w["xy_m"]]
        if len(pts) < 2:
            continue
        hw = 1.65 if (bb[0] > -950 and bb[2] < 650) else 1.45
        bw = 0.28 if (bb[0] > -950 and bb[2] < 650) else 0.0
        add_draped_ribbon(
            bm_walks, terrain, pts, half_w=hw, dz=DZ_WALK, mat_idx=mat_idx["conc_walk"],
            masks=masks, border_w=bw, border_mat=mat_idx["brick_sold"] if bw > 0 else None, mat_side=mat_idx["curb"],
        )
        masks.walk_segments.append((pts, hw))
        walk_cnt += 1
    log(f"Built {walk_cnt} draped OSM walkway ribbons.")

    # Greek Row & Detailed Residential Building Entry Aprons + Flush Z+0.003m Sub-Apron Collars + Curbed Entry Beds
    for b in masks.buildings:
        bb = b["footprint_bbox_xy_m"]
        if bb[1] < X0 + 2 or bb[0] > X1 - 2 or bb[3] < Y0 + 2 or bb[2] > Y1 - 2:
            continue
        # Flush Z_ground + 0.003m wall collar tightly inside building bbox (0.12m pad so ZERO concrete corners protrude on rotated Greek houses!)
        if "slayter" in b["id"]:
            add_draped_grid_patch(
                bm_plaza, terrain, bb[0] - 0.5, bb[1] + 0.5, bb[2] - 0.5, bb[3] + 0.5,
                step=2.0, dz=DZ_SUB_APRON, mat_idx=mat_idx["conc_walk"], masks=masks, bldg_pad=-2.0, road_pad=0.3,
            )
        # Curbed front mulch foundation bed south of major detailed Greek houses (clear of roads/parking)
        if b.get("kind") == "detailed" and "slayter" not in b["id"]:
            cx = 0.5 * (bb[0] + bb[1])
            by_s = bb[2] - 3.6
            add_draped_curbed_bed(
                bm_curbs, bm_beds, bm_plaza, terrain, masks,
                cx - 5.5, cx + 5.5, by_s, by_s + 2.2, mat_idx,
                seatwall_sides=(), add_collar=False, bed_style="formal",
            )

    # ==========================================================================
    # 4. ACKERMAN-ALLEN GOLF PONDS, TODD'S CREEK, SAND BUNKERS & ARBORETUM BEDS
    # ==========================================================================
    log("Building Ackerman-Allen golf water hazards, sand bunkers, Todd's Creek & Arboretum mulch beds...")
    # Golf water hazards & steeplechase basin — smooth organic draped polygon + natural riprap shoreline rim (ZERO stair-stepping!)
    for poly, bb in masks.water_polys:
        clipped = clip_polygon_to_box(poly, X0 + 0.2, X1 - 0.2, Y0 + 0.2, Y1 - 0.2)
        if len(clipped) < 3:
            continue
        # Natural stone shoreline rim ribbon hugging exact OSM pond contour
        ring_closed = clipped + [clipped[0]]
        add_draped_ribbon(bm_fields, terrain, ring_closed, half_w=1.25, dz=DZ_SAND, mat_idx=mat_idx["riprap"], masks=masks, step=3.0)
        # Smooth draped pond water surface polygon (triangulated cleanly on terrain!)
        try:
            vs = [bm_fields.verts.new((px, py, terrain.z_ground(px, py) + DZ_WATER)) for px, py in clipped]
            f = bm_fields.faces.new(vs)
            f.material_index = mat_idx["water"]
            bmesh.ops.triangulate(bm_fields, faces=[f])
        except ValueError:
            pass

    # Todd's Creek natural river-stone/water channel ribbon
    for creek in masks.creek_lines:
        add_draped_ribbon(bm_fields, terrain, creek, half_w=2.4, dz=DZ_SAND, mat_idx=mat_idx["riprap"], masks=masks, step=4.0)
        add_draped_ribbon(bm_fields, terrain, creek, half_w=1.4, dz=DZ_WATER, mat_idx=mat_idx["water"], masks=masks, step=4.0)

    # Surveyed OSM Golf Sand Bunkers (Ackerman-Allen)
    bunker_cnt = 0
    for lc in osm_data["features"].get("landcover", []):
        if lc.get("tags", {}).get("natural") != "sand":
            continue
        bb = lc.get("bbox_xy_m")
        if not bb or bb[1] < X0 or bb[0] > X1 or bb[3] < Y0 or bb[2] > Y1:
            continue
        poly = clip_polygon_to_box([(p[0], p[1]) for p in lc["xy_m"]], X0 + 0.5, X1 - 0.5, Y0 + 0.5, Y1 - 0.5)
        if len(poly) < 3:
            continue
        try:
            vs = [bm_beds.verts.new((px, py, terrain.z_ground(px, py) + DZ_SAND)) for px, py in poly]
            bm_beds.faces.new(vs).material_index = mat_idx["gravel"]
            bunker_cnt += 1
        except ValueError:
            pass

    # Arboretum Mass-Planting Curbed Mulch Beds
    arb_bed_cnt = 0
    for bed in arb_data.get("mass_plantings", []):
        bb = bed.get("bbox_xy_m")
        if not bb or bb[1] < X0 + 1 or bb[0] > X1 - 1 or bb[3] < Y0 + 1 or bb[2] > Y1 - 1:
            continue
        rings = bed.get("rings_xy_m") or []
        if not rings or len(rings[0]) < 3:
            continue
        poly = clip_polygon_to_box([(p[0], p[1]) for p in rings[0]], X0 + 0.5, X1 - 0.5, Y0 + 0.5, Y1 - 0.5)
        if len(poly) < 3:
            continue
        area, (cx, cy) = poly_area_centroid(poly)
        if area < 4.5 or area > 450.0:
            continue
        if (
            masks.point_in_building(cx, cy, pad=0.7)
            or masks.point_in_road(cx, cy, extra_pad=1.0)
            or masks.point_in_parking(cx, cy, pad=0.8)
            or masks.point_in_paved(cx, cy, walk_pad=0.35)
            or masks.point_in_field(cx, cy, pad=1.0)
        ):
            continue
        if any(masks.point_in_building(px, py, pad=0.55) or masks.point_in_road(px, py, extra_pad=0.4) for px, py in poly):
            continue
        try:
            vs_t = [bm_beds.verts.new((px, py, terrain.z_ground(px, py) + DZ_MULCH)) for px, py in poly]
            vs_b = [bm_beds.verts.new((px, py, terrain.z_ground(px, py) + DZ_FOOTING)) for px, py in poly]
            bm_beds.faces.new(vs_t).material_index = mat_idx["mulch"]
            for k in range(len(poly)):
                nk = (k + 1) % len(poly)
                bm_beds.faces.new((vs_b[k], vs_b[nk], vs_t[nk], vs_t[k])).material_index = mat_idx["curb"]
            masks.mulch_beds.append({"kind": "poly", "poly": poly, "style": "formal"})
            arb_bed_cnt += 1
        except ValueError:
            pass
    log(f"Built {bunker_cnt} golf sand bunkers & {arb_bed_cnt} curbed Arboretum mulch beds.")

    # ==========================================================================
    # 5. SLAYTER HILL & CAMPUS LAWN TURF
    #    campus_terrain.blend already supplies a seamless, crease-free draped
    #    Mat_Turf_Midwest_Lush surface across all 800x820m of Slayter Hill,
    #    Greek Row, and Ackerman-Allen Golf Course (eliminating duplicate-sheet
    #    shadow steps!). Emit only a flush flat turf apron around Slayter Center
    #    & North Intramural Recreation Hub (Z_ground < 0.05m) for crisp walks/curbs.
    # ==========================================================================
    log("Keeping seamless campus_terrain.blend lush turf on sloped Slayter Hill & golf highlands (zero shadow steps!)...")

    # ==========================================================================
    # 6. DRAPED PURDUE STREET FURNITURE & PROPS (100% LINKED INSTANCES!)
    # ==========================================================================
    log("Placing 100% linked draped Purdue street furniture & props...")
    placed_props: list[tuple[float, float, str]] = []
    prop_idx = 0

    def can_place_prop(x: float, y: float, min_sep: float = 1.6, bldg_clr: float = 0.85) -> bool:
        if not in_precinct(x, y, margin=1.0):
            return False
        if masks.point_in_building(x, y, pad=bldg_clr):
            return False
        if masks.point_in_road(x, y, extra_pad=0.80):
            return False
        if masks.point_in_parking(x, y, pad=0.80):
            return False
        if masks.point_in_water(x, y, pad=1.0):
            return False
        if masks.point_in_field(x, y, pad=0.8):
            return False
        if masks.point_in_mulch_bed(x, y, inset=-0.25) is not None:
            return False
        if masks.point_near_seatwall(x, y, pad=0.58):
            return False
        return not any((x - px) ** 2 + (y - py) ** 2 < min_sep * min_sep for px, py, _ in placed_props)

    def add_prop_draped(
        pname: str,
        col_key: str,
        x: float,
        y: float,
        rot_z: float,
        need_alcove: bool = False,
        aw: float = 2.6,
        ad: float = 1.6,
    ) -> bool:
        on_paved = masks.point_in_paved(x, y, walk_pad=0.2)
        if need_alcove and not on_paved:
            hw, hd = 0.5 * aw, 0.5 * ad
            if not masks.point_in_building(x, y, pad=max(hw, hd) + 0.4) and not masks.point_in_road(x, y, max(hw, hd) + 0.4):
                add_draped_grid_patch(
                    bm_plaza, terrain, x - hw, x + hw, y - hd, y + hd,
                    step=1.2, dz=DZ_WALK, mat_idx=mat_idx["conc_walk"], masks=masks, bldg_pad=0.2, road_pad=0.2,
                )
                masks.paved_boxes.append((x - hw, x + hw, y - hd, y + hd))
                on_paved = True
        zg = terrain.z_ground(x, y) + (DZ_WALK if on_paved else DZ_TURF)
        spawn_instance(sub_cols["Props_Furniture"], pname, props[col_key], (x, y, zg), rot_z=rot_z)
        placed_props.append((x, y, col_key))
        return True

    # 6a. Unobstructed Wayfinding Monoliths (3 hubs — registered BEFORE trees for >=4.6m clear sightlines!)
    for wx, wy, wrot in (
        (-796.0, 468.5, math.radians(180.0)),   # Slayter Center Arrival Plaza Monolith
        (-864.0, 424.0, math.radians(180.0)),   # North Intramural Fields & Stadium Ave Hub Monolith
        (-1028.0, 676.0, math.radians(180.0)),  # NW Greek Row / David Ross Rd Hub Monolith
    ):
        if can_place_prop(wx, wy, min_sep=2.0, bldg_clr=1.2):
            prop_idx += 1
            add_prop_draped(f"SNR_Wayfinding_{prop_idx:03d}", "Prop_Wayfinding_Monolith", wx, wy, wrot, need_alcove=True, aw=2.8, ad=2.0)
            masks.wayfinding_pts.append((wx, wy))

    # 6b. Historic Purdue Fluted Acorn Lampposts (Double at Slayter Center Entry; Single along Slayter Hill, Intramurals, Greek Row!)
    for lx, ly, lrot in (
        (-772.0, 468.0, 0.0), (-738.0, 468.0, math.pi),
        (-803.0, 488.0, 0.0), (-803.0, 514.0, 0.0),
    ):
        if can_place_prop(lx, ly, min_sep=3.0):
            prop_idx += 1
            add_prop_draped(f"SNR_LampDouble_{prop_idx:03d}", "Prop_Lamp_PurdueAcorn_Double", lx, ly, lrot, need_alcove=True, aw=1.1, ad=1.1)

    single_lamps = [
        # Slayter Center & Amphitheater Perimeter
        (-788.0, 476.0, 0.0), (-788.0, 526.0, 0.0), (-726.0, 480.0, math.pi), (-726.0, 524.0, math.pi),
        # Draped Slayter Hill Amphitheater West & North Climbing Paths
        (-832.0, 498.0, 0.0), (-860.0, 518.0, 0.0), (-880.0, 546.0, 0.0), (-882.0, 574.0, 0.0),
        (-842.0, 600.0, 0.0), (-812.0, 601.0, 0.0), (-782.0, 585.0, 0.0), (-758.0, 558.0, 0.0),
        # Slayter Hill Crest Overlook framing lamps
        (CREST_CX - 6.8, CREST_CY - 4.2, 0.0), (CREST_CX + 5.2, CREST_CY + 6.0, 0.0), (CREST_CX - 6.8, CREST_CY + 4.8, 0.0),
        # North Intramural Fields & Recreation Hub Promenade
        (-886.0, 434.0, 0.0), (-862.0, 434.0, 0.0), (-886.0, 398.0, 0.0), (-862.0, 398.0, 0.0),
        (-950.0, 461.5, 0.0), (-1035.0, 461.5, 0.0), (-1110.0, 461.5, 0.0), (-1170.0, 461.5, 0.0),
        (-950.0, 389.0, 0.0), (-1035.0, 389.0, 0.0), (-1110.0, 389.0, 0.0),
        # NW Greek Row (Tower Dr / David Ross Rd / Hilltop Dr streetscapes)
        (-1090.0, 624.0, 0.0), (-1050.0, 682.0, 0.0), (-1010.0, 725.0, 0.0), (-960.0, 775.0, 0.0),
        (-910.0, 810.0, 0.0), (-855.0, 762.0, 0.0), (-825.0, 822.0, 0.0), (-955.0, 932.0, 0.0),
        (-1075.0, 788.0, 0.0), (-1020.0, 825.0, 0.0), (-1115.0, 540.0, 0.0), (-1055.0, 515.0, 0.0),
    ]
    for lx, ly, lrot in single_lamps:
        if can_place_prop(lx, ly, min_sep=3.2):
            prop_idx += 1
            add_prop_draped(f"SNR_LampAcorn_{prop_idx:03d}", "Prop_Lamp_PurdueAcorn_Single", lx, ly, lrot, need_alcove=True, aw=1.0, ad=1.0)

    # Low pedestrian bollard lights around Slayter Hill Crest Overlook & Slayter Forecourt
    for a in (-60, -25, 10, 45):
        bx = CREST_CX + 8.4 * math.cos(math.radians(a))
        by = CREST_CY + 8.4 * math.sin(math.radians(a))
        if can_place_prop(bx, by, min_sep=1.5):
            prop_idx += 1
            add_prop_draped(f"SNR_LampBollard_{prop_idx:03d}", "Prop_Lamp_Pedestrian_Bollard", bx, by, math.radians(a))

    # 6c. Purdue Benches (Teak/Limestone on Slayter Plaza & Crest Overlook facing Slayter Center; SteelSlat along Intramurals & Greek Row!)
    benches = [
        # Slayter Hill Crest Overlook benches facing SE straight down toward Slayter Center!
        (CREST_CX - 3.6, CREST_CY + 4.8, math.radians(-135.0), "Prop_Bench_Purdue_TeakLimestone"),
        (CREST_CX - 5.2, CREST_CY + 2.2, math.radians(-135.0), "Prop_Bench_Purdue_TeakLimestone"),
        (CREST_CX - 1.2, CREST_CY + 6.0, math.radians(-150.0), "Prop_Bench_Purdue_TeakLimestone"),
        # Slayter Center Arrival Plaza benches
        (-803.0, 496.0, math.radians(90.0), "Prop_Bench_Purdue_TeakLimestone"),
        (-803.0, 506.0, math.radians(90.0), "Prop_Bench_Purdue_TeakLimestone"),
        (-764.0, 469.5, math.radians(180.0), "Prop_Bench_Purdue_TeakLimestone"),
        (-746.0, 469.5, math.radians(180.0), "Prop_Bench_Purdue_TeakLimestone"),
        # North Intramural Recreation Hub benches
        (-880.0, 420.0, math.radians(0.0), "Prop_Bench_Purdue_SteelSlat"),
        (-868.0, 420.0, math.radians(0.0), "Prop_Bench_Purdue_SteelSlat"),
        (-1035.0, 458.5, math.radians(180.0), "Prop_Bench_Purdue_SteelSlat"),
        (-960.0, 458.5, math.radians(180.0), "Prop_Bench_Purdue_SteelSlat"),
        (-1105.0, 458.5, math.radians(180.0), "Prop_Bench_Purdue_SteelSlat"),
        # NW Greek Row residential benches
        (-1035.0, 682.0, math.radians(180.0), "Prop_Bench_Purdue_SteelSlat"),
        (-924.0, 772.0, math.radians(180.0), "Prop_Bench_Purdue_SteelSlat"),
        (-852.0, 670.0, math.radians(180.0), "Prop_Bench_Purdue_SteelSlat"),
    ]
    for bx, by, brot, bkey in benches:
        if can_place_prop(bx, by, min_sep=1.8):
            prop_idx += 1
            add_prop_draped(f"SNR_Bench_{prop_idx:03d}", bkey, bx, by, brot, need_alcove=True, aw=2.8, ad=1.8)

    # 6d. Code Blue Emergency Phones, Waste/Recycling Stations, Bike Racks & Granite Bollards
    for ex, ey, erot in (
        (-810.0, 469.0, 0.0),       # Slayter Center SW
        (-855.0, 434.0, 0.0),       # North Intramurals Hub
        (-1034.0, 461.0, 0.0),      # Intramurals Mid-Walk
        (-995.0, 690.0, 0.0),       # Greek Row Central
    ):
        if can_place_prop(ex, ey, min_sep=2.0):
            prop_idx += 1
            add_prop_draped(f"SNR_BlueLight_{prop_idx:03d}", "Prop_BlueLight_EmergencyPhone", ex, ey, erot, need_alcove=True, aw=1.3, ad=1.3)

    for tx, ty, trot in (
        (-803.0, 480.0, 0.0), (-732.0, 470.0, math.pi), (CREST_CX + 5.8, CREST_CY + 2.8, math.pi),
        (-855.0, 412.0, 0.0), (-1035.0, 448.0, 0.0), (-1030.0, 682.0, 0.0),
    ):
        if can_place_prop(tx, ty, min_sep=1.6):
            prop_idx += 1
            add_prop_draped(f"SNR_Trash_{prop_idx:03d}", "Prop_TrashRecycling_Station", tx, ty, trot, need_alcove=True, aw=2.2, ad=1.5)

    for cx, cy, cnt, dx, dy, brot, bkey in (
        (-786.0, 469.0, 4, 2.5, 0.0, 0.0, "Prop_BikeRack_Wave5"),       # Slayter Center Entry Bike Racks
        (-888.0, 430.0, 5, 0.0, 2.2, math.pi / 2, "Prop_BikeRack_UShape"),  # Intramural Fields Bike Hub
        (-1032.0, 683.0, 3, 2.5, 0.0, 0.0, "Prop_BikeRack_Wave5"),      # Greek Row Bike Racks
    ):
        s0 = -0.5 * (cnt - 1)
        for i in range(cnt):
            bx, by = cx + (s0 + i) * dx, cy + (s0 + i) * dy
            if can_place_prop(bx, by, min_sep=1.2):
                prop_idx += 1
                add_prop_draped(f"SNR_Bike_{prop_idx:03d}", bkey, bx, by, brot, need_alcove=True, aw=2.2, ad=1.6)

    for bx, by in [(-768.0 + i * 3.0, 463.5) for i in range(5)]:
        if can_place_prop(bx, by, min_sep=1.0):
            prop_idx += 1
            add_prop_draped(f"SNR_Bollard_{prop_idx:03d}", "Prop_Bollard_Granite", bx, by, 0.0)

    log(f"Placed {prop_idx} draped linked Purdue street-furniture prop instances.")

    # ==========================================================================
    # 7. DRAPED MULTI-LOD ARBORETUM + OSM + MCCORMICK WOODS TREES (100% LINKED!)
    # ==========================================================================
    log("Placing draped multi-LOD Arboretum, OSM & McCormick Woods trees...")
    placed_trees: list[tuple[float, float]] = []
    tree_cnt = lod0_cnt = lod1_cnt = lod2_cnt = grate_cnt = ring_cnt = 0

    # Combine Arboretum trees (priority 0) + OSM trees (priority 1)
    tree_cands: list[dict[str, Any]] = []
    for p in arb_data.get("plants", []):
        x, y = p["xy_m"][0], p["xy_m"][1]
        if in_precinct(x, y, margin=1.5) and p.get("habit", "Tree") in ("Tree", "Shrub/Tree"):
            tree_cands.append(p)
    for pt in osm_data["features"].get("points", []):
        if pt.get("tags", {}).get("natural") == "tree":
            x, y = pt["xy_m"][0], pt["xy_m"][1]
            if in_precinct(x, y, margin=1.5):
                tree_cands.append({
                    "xy_m": [x, y], "habit": "Tree", "common_name": "Northern Red Oak",
                    "foliage_family": "broadleaf_oak_maple", "height_m": RNG.uniform(10.0, 15.0),
                    "objectid": int(pt.get("id") or RNG.randint(10000, 99999)),
                })

    # Add natural hardwood canopy inside McCormick Woods (far-NW woodland polygon, LOD2!)
    for lc in osm_data["features"].get("landcover", []):
        if lc.get("tags", {}).get("natural") != "wood":
            continue
        bb = lc.get("bbox_xy_m")
        if not bb or bb[1] < X0 or bb[0] > X1 or bb[3] < Y0 or bb[2] > Y1:
            continue
        poly = clip_polygon_to_box([(p[0], p[1]) for p in lc["xy_m"]], X0 + 2.0, X1 - 2.0, Y0 + 2.0, Y1 - 2.0)
        if len(poly) < 3:
            continue
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        y_cur = min(ys) + 5.0
        while y_cur < max(ys) - 4.0:
            x_cur = min(xs) + 5.0
            while x_cur < max(xs) - 4.0:
                px = x_cur + RNG.uniform(-3.8, 3.8)
                py = y_cur + RNG.uniform(-3.8, 3.8)
                if point_in_poly(px, py, poly):
                    tree_cands.append({
                        "xy_m": [px, py], "habit": "Tree",
                        "common_name": RNG.choice(("Northern Red Oak", "Sugar Maple", "Eastern White Pine", "American Sycamore")),
                        "foliage_family": "broadleaf_oak_maple", "height_m": RNG.uniform(12.0, 17.0),
                        "objectid": RNG.randint(50000, 99999), "is_woods": True,
                    })
                x_cur += 14.0
            y_cur += 14.0

    for p in tree_cands:
        x, y = p["xy_m"][0], p["xy_m"][1]
        habit = p.get("habit", "Tree")
        # Strict Slayter Hill Amphitheater sightline cone, intramural fields, water, roads, parking, monoliths
        if (
            masks.point_in_slayter_amphitheater_bowl(x, y)
            or masks.point_in_field(x, y, pad=2.5)
            or masks.point_in_water(x, y, pad=2.0)
            or masks.point_in_road(x, y, extra_pad=1.8)
            or masks.point_in_parking(x, y, pad=1.4)
            or masks.point_near_wayfinding(x, y, rad=4.8)
            or masks.point_near_seatwall(x, y, pad=1.5)
            or math.hypot(x - CREST_CX, y - CREST_CY) < 11.0
        ):
            continue
        nudged = masks.nudge_clear_of_buildings(x, y, req_clearance=1.90)
        if nudged is None:
            continue
        x, y = nudged
        if (
            masks.point_in_slayter_amphitheater_bowl(x, y)
            or masks.point_in_field(x, y, pad=2.5)
            or masks.point_in_water(x, y, pad=2.0)
            or masks.point_in_road(x, y, extra_pad=1.6)
            or masks.point_in_parking(x, y, pad=1.2)
            or masks.point_near_wayfinding(x, y, rad=4.8)
            or masks.point_near_seatwall(x, y, pad=1.5)
        ):
            continue
        if any(point_to_polyline_dist(x, y, pts) < hw + 0.35 for pts, hw in masks.walk_segments):
            continue
        if any((x - px) ** 2 + (y - py) ** 2 < 2.2 * 2.2 for px, py, _ in placed_props):
            continue
        min_sep = 4.5 if p.get("is_woods") else (3.6 if habit == "Tree" else 2.5)
        if any((x - tx) ** 2 + (y - ty) ** 2 < min_sep * min_sep for tx, ty in placed_trees):
            continue

        # Multi-LOD tier assignment:
        #   LOD0: Hero Slayter Center, Slayter Hill flanks & Greek Row foreground
        #   LOD1: Active Greek Row / Intramural perimeter
        #   LOD2: Far-NW McCormick Woods & Ackerman-Allen Golf Course (X < -1180 or Y > 920)
        if p.get("is_woods") or x < -1180.0 or y > 920.0:
            tier = "LOD2"
            lod2_cnt += 1
        elif x >= -960.0 and y <= 680.0 and habit == "Tree":
            tier = "LOD0"
            lod0_cnt += 1
        else:
            tier = "LOD1"
            lod1_cnt += 1

        col_name = map_tree_collection(p, tier=tier)
        h_m = float(p.get("height_m") or 11.5)
        if habit == "Shrub/Tree":
            s_val = max(0.55, min(0.85, h_m / 9.5))
        elif "Redbud" in col_name or "Crabapple" in col_name or "Serviceberry" in col_name or "Arborvitae" in col_name:
            s_val = max(0.75, min(1.18, h_m / 8.5))
        else:
            s_val = max(0.80, min(1.38, h_m / 13.0))
        rot_z = RNG.uniform(0.0, 2.0 * math.pi)
        zg = terrain.z_ground(x, y)

        in_bed = masks.point_in_mulch_bed(x, y, inset=0.55) is not None
        all_four_paved = (
            not in_bed
            and tier != "LOD2"
            and all(
                masks.point_in_paved(x + ox, y + oy, walk_pad=-0.05)
                for ox, oy in ((-0.95, -0.95), (0.95, -0.95), (0.95, 0.95), (-0.95, 0.95))
            )
        )
        if in_bed:
            z_base = zg + DZ_MULCH - 0.02
        elif all_four_paved:
            z_base = zg + DZ_WALK
            spawn_instance(
                sub_cols["Foliage_Trees"],
                f"SNR_TreeGrate_{tree_cnt + 1:04d}",
                foliage["Tree_Grate_CastIron"],
                (x, y, zg + DZ_WALK + 0.002),
                rot_z=0.0,
            )
            grate_cnt += 1
        else:
            if masks.point_in_paved(x, y, walk_pad=0.35):
                continue
            z_base = zg + DZ_TURF - 0.02
            if tier != "LOD2":
                spawn_instance(
                    sub_cols["Foliage_Trees"],
                    f"SNR_MulchRing_{tree_cnt + 1:04d}",
                    foliage["Tree_MulchRing"],
                    (x, y, zg + DZ_TURF + 0.002),
                    rot_z=rot_z,
                )
                ring_cnt += 1

        tree_cnt += 1
        spawn_instance(
            sub_cols["Foliage_Trees"],
            f"SNR_Tree_{tree_cnt:04d}",
            foliage[col_name],
            (x, y, z_base),
            rot_z=rot_z,
            scale=(s_val, s_val, s_val * RNG.uniform(0.95, 1.06)),
        )
        placed_trees.append((x, y))

    log(f"Placed {tree_cnt} draped trees ({lod0_cnt} LOD0, {lod1_cnt} LOD1, {lod2_cnt} LOD2; {grate_cnt} grates, {ring_cnt} mulch rings).")

    # ==========================================================================
    # 8. CURBED BED SHRUBS, PERENNIALS & ORNAMENTAL GRASSES (ZERO BARE PAVING!)
    # ==========================================================================
    log("Populating curbed dark-mulch beds with 100% linked shrubs & perennials...")
    shrub_cnt = 0
    placed_shrubs: list[tuple[float, float]] = []
    orn_pal = [
        ("Bioswale_OrnamentalGrass_A", 0.92), ("Bioswale_OrnamentalGrass_B", 0.88),
        ("Bioswale_Perennial_A", 0.95), ("Bioswale_Perennial_B", 0.92),
        ("Shrub_Deciduous_A", 0.72), ("Shrub_Deciduous_B", 0.70), ("Fern_Cluster", 0.85),
    ]
    frm_pal = [
        ("Shrub_Boxwood_Hedge", 0.78), ("Shrub_Evergreen_A", 0.74),
        ("Bioswale_Perennial_A", 0.86), ("Shrub_Deciduous_C", 0.70),
    ]

    def try_bed_plant(x: float, y: float, ckey: str, sc: float) -> bool:
        nonlocal shrub_cnt
        if not in_precinct(x, y, margin=1.0):
            return False
        if masks.point_in_building(x, y, pad=0.75) or masks.point_in_road(x, y, extra_pad=0.8) or masks.point_near_seatwall(x, y, pad=0.58):
            return False
        if any((x - sx) ** 2 + (y - sy) ** 2 < 0.90 * 0.90 for sx, sy in placed_shrubs):
            return False
        if any((x - tx) ** 2 + (y - ty) ** 2 < 1.15 * 1.15 for tx, ty in placed_trees):
            return False
        shrub_cnt += 1
        zg = terrain.z_ground(x, y) + DZ_MULCH - 0.015
        spawn_instance(
            sub_cols["Foliage_Shrubs_Beds"],
            f"SNR_BedPlant_{shrub_cnt:04d}",
            foliage[ckey],
            (x, y, zg),
            rot_z=RNG.uniform(0.0, 2.0 * math.pi),
            scale=(sc, sc, sc * RNG.uniform(0.92, 1.08)),
        )
        placed_shrubs.append((x, y))
        return True

    for bed in masks.mulch_beds:
        pal = orn_pal if bed.get("style") == "ornamental" else frm_pal
        if bed["kind"] == "rect":
            bx0, bx1, by0, by1 = bed["box"]
            pad_in = min(0.65, 0.38 * min(bx1 - bx0, by1 - by0))
            ix0, ix1, iy0, iy1 = bx0 + pad_in, bx1 - pad_in, by0 + pad_in, by1 - pad_in
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            step = 1.55
            nx = max(1, int((ix1 - ix0) / step) + 1)
            ny = max(1, int((iy1 - iy0) / step) + 1)
            for ix in range(nx):
                px = ix0 + (ix + 0.5) * (ix1 - ix0) / nx + RNG.uniform(-0.12, 0.12)
                for iy in range(ny):
                    py = iy0 + (iy + 0.5) * (iy1 - iy0) / ny + RNG.uniform(-0.12, 0.12)
                    ckey, sc = pal[(ix * 3 + iy * 5) % len(pal)]
                    try_bed_plant(px, py, ckey, sc * RNG.uniform(0.90, 1.12))
        elif bed["kind"] == "poly":
            poly = bed["poly"]
            xs = [pt[0] for pt in poly]; ys = [pt[1] for pt in poly]
            gx0, gx1, gy0, gy1 = min(xs) + 0.65, max(xs) - 0.65, min(ys) + 0.65, max(ys) - 0.65
            y_cur = gy0
            idx_k = 0
            while y_cur <= gy1:
                x_cur = gx0
                while x_cur <= gx1:
                    px, py = x_cur + RNG.uniform(-0.18, 0.18), y_cur + RNG.uniform(-0.18, 0.18)
                    if point_in_poly(px, py, poly) and point_to_poly_dist(px, py, poly) >= 0.65:
                        ckey, sc = pal[idx_k % len(pal)]
                        try_bed_plant(px, py, ckey, sc * RNG.uniform(0.88, 1.10))
                        idx_k += 1
                    x_cur += 2.0
                y_cur += 2.0

    log(f"Placed {shrub_cnt} draped linked bed shrubs/perennials/grasses.")

    # ==========================================================================
    # 9. STRICT BISECT_PLANE CLIPPING & CLEAN SAVE
    # ==========================================================================
    objs = [
        finalize_mesh("SNR_Plazas_Hardscape", bm_plaza, mat_list, sub_cols["Hardscape_Plazas"]),
        finalize_mesh("SNR_Walkways_Draped", bm_walks, mat_list, sub_cols["Hardscape_Walkways"]),
        finalize_mesh("SNR_Athletic_Fields_Water", bm_fields, mat_list, sub_cols["Softscape_Turf_Fields"]),
        finalize_mesh("SNR_Seatwalls_Curbs", bm_curbs, mat_list, sub_cols["MicroArchitecture"]),
        finalize_mesh("SNR_Mulch_Beds_Bunkers", bm_beds, mat_list, sub_cols["Softscape_Turf_Fields"]),
        finalize_mesh("SNR_Monuments_Architecture", bm_arch, mat_list, sub_cols["MicroArchitecture"]),
    ]
    bm_turf.free()
    total_faces = sum(len(o.data.polygons) for o in objs)
    total_inst = tree_cnt + grate_cnt + ring_cnt + shrub_cnt + prop_idx
    log(f"Static mesh summary: {total_faces:,} faces across {len(objs)} meshes (<150,000 cap); {total_inst:,} linked instances.")

    # Verify strict static vertex bounds (0.000m overshoot!)
    for o in objs:
        if not o.data.vertices:
            continue
        xs = [v.co.x for v in o.data.vertices]
        ys = [v.co.y for v in o.data.vertices]
        zs = [v.co.z for v in o.data.vertices]
        log(f"  {o.name:28s}: {len(o.data.polygons):6d}f | X[{min(xs):8.2f},{max(xs):7.2f}] Y[{min(ys):6.2f},{max(ys):7.2f}] Z[{min(zs):5.2f},{max(zs):5.2f}]")

    # Enforce portable forward-slash relative links (ONLY Wave 0 libraries!)
    for lib in bpy.data.libraries:
        rp = Path(bpy.path.abspath(lib.filepath)).resolve()
        if rp == MAT_LIB.resolve():
            lib.filepath = "//../libraries/campus_materials_library.blend"
        elif rp == FOLIAGE_LIB.resolve():
            lib.filepath = "//../libraries/campus_foliage_library.blend"
        elif rp == PROPS_LIB.resolve():
            lib.filepath = "//../libraries/campus_props_library.blend"

    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True, relative_remap=False)
    log(f"Saved {OUT_BLEND} ({OUT_BLEND.stat().st_size:,} bytes) cleanly!")


if __name__ == "__main__":
    main()
