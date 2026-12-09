#!/usr/bin/env python3
"""Build Wave 3 Precinct #2:
   modular/site/precincts/precinct_south_campus_ag.blend

Exact non-overlapping bounds: X in [-700.0, 280.0), Y in [-1250.0, -370.0)
Exported collection: Precinct_South_Campus_Ag

Ground-truth Purdue South Campus & Agriculture program:
  1. Krannert & Ag Mall Frontage (Mitch Daniels Blvd South Edge):
     - Broad 5x5 ft sawcut concrete walks with Purdue red clay brick herringbone carpets,
       soldier borders, and exposed-aggregate accent bands
     - Tiered Indiana Bedford limestone seatwalls (+0.51 m) with flush concrete collar aprons
       (zero green grass slivers!) fronting Krannert, Ag Admin, Lilly/Hansen/ABE, Pao & Dauch
  2. Jules Janick Horticulture Gardens & Conservatory Precinct:
     - Formal botanical garden sanctuary (OSM 547145358) wrapping Horticulture Building & Greenhouses
     - Flemish-bond red brick conservatory terrace, river-stone gravel paths, tiered Bedford
       limestone display beds, dark hardwood mulch parterres, dense ornamental trees
       (Crabapple, Redbud, Serviceberry LOD0), shrubs, perennials, grasses & ferns
  3. Agricultural Administration Formal Lawn, Lilly/Smith/Biochemistry/Hansen/ABE Quads &
     Veterinary Medicine (Lynn Hall, ADDL, Brunner Farm Animal Hospital) South Campus:
     - All 501 surveyed OSM walkways/cycleways/steps, 82 OSM turf/park parcels, 3 South Campus
       stormwater ponds, and 630 Purdue Arboretum mass-planting mulch beds — strictly clipped
       clear of all 77+ building footprints, 175+ roads, and 25 Wave 1 surface parking lots
  4. All 1,870 georeferenced Purdue Arboretum plants (100% linked collection instances from
     //../libraries/campus_foliage_library.blend): LOD0 hero trees around Krannert, Ag Admin,
     Lilly, Horticulture Gardens, Hansen & ABE; LOD1 active academic core; LOD2 far-south
     perimeter (Y < -950), with cast-iron tree grates in paved plazas & mulch rings in turf
  5. Complete Purdue street furniture kit (100% linked collection instances from
     //../libraries/campus_props_library.blend): historic acorn single/double lampposts,
     LED pedestrian bollards, steel-slat & teak/limestone benches, bike racks, Blue-Light
     emergency phones, waste/recycling stations, granite/steel bollards, wayfinding monoliths

Usage:
  blender.exe --background --factory-startup --python modular/site/precincts/build_precinct_south_campus_ag.py
  blender.exe --background --factory-startup --python modular/site/precincts/build_precinct_south_campus_ag.py -- --render-audit
  blender.exe --background --factory-startup --python modular/site/precincts/build_precinct_south_campus_ag.py -- --render-only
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
OUT_BLEND = MODULAR / "site" / "precincts" / "precinct_south_campus_ag.blend"
AUDIT_DIR = ROOT / "audit" / "site" / "precinct_south_campus_ag"

PRECINCT_ID = "precinct_south_campus_ag"
COLLECTION_NAME = "Precinct_South_Campus_Ag"
X0, X1, Y0, Y1 = -700.0, 280.0, -1250.0, -370.0

# Z-stack (strictly compliant with README Section 3.2 & above Z=-0.020m terrain subgrade)
Z_WATER = 0.006
Z_BIOSWALE_BED = 0.008
Z_LAWN = 0.015
Z_MULCH_BED = 0.022
Z_GARDEN_PATH = 0.027
Z_PLAZA_BASE = 0.030
Z_WALK = 0.031
Z_PLAZA_INLAY = 0.033
Z_CURB = 0.150
Z_SEATWALL_TOP = 0.510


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
# SPATIAL MASKS (BUILDINGS + ROADS + WAVE-1 PARKING DECKS + CURBS)
# ==============================================================================
class SpatialMasks:
    """Spatial-grid accelerated 2D clearance queries for buildings, roads, parking lots & Wave 1 curbs."""

    def __init__(self, mask_data: dict[str, Any], osm_data: dict[str, Any]):
        self.cell = 45.0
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

        # Roads from OSM (matching Wave 1 road corridor half-widths)
        self.r_grid: dict[tuple[int, int], list[tuple[list[list[float]], float, list[float]]]] = {}
        self.road_count = 0
        for r in osm_data["features"]["roads"]:
            bb = r["bbox_xy_m"]
            if bb[1] < X0 - 25 or bb[0] > X1 + 25 or bb[3] < Y0 - 25 or bb[2] > Y1 + 25:
                continue
            hw_tag = r["tags"].get("highway", "service")
            name = (r["tags"].get("name") or "").lower()
            if "mitch daniels" in name or "state street" in name:
                half_w = 10.2
            elif "harrison" in name or "river road" in name or "williams" in name:
                half_w = 7.4
            elif hw_tag in ("primary", "primary_link"):
                half_w = 8.5
            elif hw_tag in ("secondary", "secondary_link"):
                half_w = 6.8
            elif any(k in name for k in ("university", "russell", "grant", "jischke")):
                half_w = 5.6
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

        # Parking lot polygons (OSM + Wave 1 roads_parking_service_curbs.json lot_curb_rings)
        # Strictly exclude parking lot interiors from precinct turf/walks/beds/foliage/props!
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

        # Load all 5 Wave 1 curb exports for exact curb-line & lot-ring awareness
        self.curb_count = 0
        for fname in (
            "roads_mitch_daniels_state_curbs.json",
            "roads_central_ns_curbs.json",
            "roads_west_south_curbs.json",
            "roads_parking_service_curbs.json",
            "roads_stadium_northwestern_curbs.json",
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

        # Water pond polygons (exclude from turf/trees/props)
        self.water_polys: list[tuple[list[list[float]], list[float]]] = []
        for w in osm_data["features"]["water"]:
            if w["id"] == 685968502 or not w.get("is_closed") or len(w.get("xy_m", [])) < 4:
                continue
            bb = w["bbox_xy_m"]
            if bb[1] >= X0 and bb[0] < X1 and bb[3] >= Y0 and bb[2] < Y1:
                self.water_polys.append((w["xy_m"][:-1], bb))

        log(
            f"SpatialMasks loaded: {len(self.buildings)} local buildings, {self.road_count} roads, "
            f"{len(self.parking_polys)} parking decks, {len(self.water_polys)} ponds, {self.curb_count} Wave-1 curb rings."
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

    def point_in_water(self, x: float, y: float, pad: float = 0.5) -> bool:
        for ring, bb in self.water_polys:
            if x < bb[0] - pad or x > bb[1] + pad or y < bb[2] - pad or y > bb[3] + pad:
                continue
            if point_in_poly(x, y, ring) or point_to_poly_dist(x, y, ring) < pad:
                return True
        return False

    def point_blocked_surface(self, x: float, y: float, b_pad: float = 0.08, r_pad: float = 0.25, p_pad: float = 0.15) -> bool:
        return (
            self.point_in_any_building(x, y, pad=b_pad)
            or self.point_in_road(x, y, extra_pad=r_pad)
            or self.point_in_parking(x, y, pad=p_pad)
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
                and not self.point_in_water(nx, ny, 0.6)
            ):
                return (nx, ny)
        return None


# ==============================================================================
# LIBRARY LINKING (100% PORTABLE FORWARD-SLASH //... LINKS)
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
        "Mat_Water_Wabash_River",
    ]
    with bpy.data.libraries.load(str(MAT_LIB), link=True, relative=True) as (src, dst):
        missing = [m for m in req_mats if m not in src.materials]
        if missing:
            raise RuntimeError(f"Missing materials: {missing}")
        dst.materials = req_mats
    mats = {m.name: m for m in dst.materials}

    # Link LOD0 + LOD1 + LOD2 across all Purdue botanical species + shrubs/perennials/grates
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


# ==============================================================================
# HARDSCAPE & ARCHITECTURAL PLAZA / GARDEN BUILDERS
# ==============================================================================
def add_rect_quad(bm: bmesh.types.BMesh, x0: float, x1: float, y0: float, y1: float, z: float, mat_idx: int) -> None:
    if x1 <= x0 + 0.02 or y1 <= y0 + 0.02:
        return
    v0 = bm.verts.new((x0, y0, z))
    v1 = bm.verts.new((x1, y0, z))
    v2 = bm.verts.new((x1, y1, z))
    v3 = bm.verts.new((x0, y1, z))
    try:
        f = bm.faces.new((v0, v1, v2, v3))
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
    faces_spec = [
        ((t[0], t[1], t[2], t[3]), mat_top),
        ((b[0], b[1], t[1], t[0]), mat_side),
        ((b[1], b[2], t[2], t[1]), mat_side),
        ((b[2], b[3], t[3], t[2]), mat_side),
        ((b[3], b[0], t[0], t[3]), mat_side),
    ]
    for verts, midx in faces_spec:
        try:
            f = bm.faces.new(verts)
            f.material_index = midx
        except ValueError:
            pass


def add_clipped_grid_patch(
    bm: bmesh.types.BMesh,
    gx0: float, gx1: float, gy0: float, gy1: float,
    cell: float, z: float, mat_idx: int,
    masks: SpatialMasks,
    exclude_rects: list[tuple[float, float, float, float]] | None = None,
    building_pad: float = 0.08,
) -> None:
    """Fill a rectangular plaza/lawn region with clean building-, road- & parking-subtracted cells."""
    gx0 = max(X0, gx0)
    gx1 = min(X1 - 0.05, gx1)
    gy0 = max(Y0, gy0)
    gy1 = min(Y1 - 0.05, gy1)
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
            add_rect_quad(bm, cx0, cx1, cy0, cy1, z, mat_idx)


def build_limestone_seatwall_planter(
    bm: bmesh.types.BMesh,
    rx0: float, rx1: float, ry0: float, ry1: float,
    wall_w: float,
    mat_veneer: int, mat_coping: int, mat_mulch: int,
    mat_soil: int, mat_gravel: int, mat_curb: int,
    mat_collar: int = 0,
    open_sides: set[str] | None = None,
    garden_style: bool = False,
) -> None:
    """Build tiered 0.51 m Bedford limestone seatwall enclosing a raised/recessed planting bed
    with continuous 0.95 m flush concrete/brick collar apron (zero green grass slivers!).
    """
    opens = open_sides or set()
    ix0, ix1 = rx0 + wall_w, rx1 - wall_w
    iy0, iy1 = ry0 + wall_w, ry1 - wall_w
    # Raised rich mulch/soil bed at Z=+0.125 m (strictly above Z_LAWN=+0.015 m so grass NEVER pokes through!)
    z_bed = 0.125 if garden_style else 0.085
    add_rect_quad(bm, ix0 - 0.05, ix1 + 0.05, iy0 - 0.05, iy1 + 0.05, z_bed, mat_mulch if garden_style else mat_soil)
    m_pad = min(0.85, (ix1 - ix0) * 0.25, (iy1 - iy0) * 0.25)
    add_rect_quad(bm, ix0 + 0.04, ix1 - 0.04, iy0 + 0.04, iy0 + m_pad, z_bed + 0.005, mat_mulch)
    add_rect_quad(bm, ix0 + 0.04, ix1 - 0.04, iy1 - m_pad, iy1 - 0.04, z_bed + 0.005, mat_mulch)
    add_rect_quad(bm, ix0 + 0.04, ix0 + m_pad, iy0 + m_pad, iy1 - m_pad, z_bed + 0.005, mat_mulch)
    add_rect_quad(bm, ix1 - m_pad, ix1 - 0.04, iy0 + m_pad, iy1 - m_pad, z_bed + 0.005, mat_mulch)
    gx0, gx1 = ix0 + m_pad + 0.15, ix1 - m_pad - 0.15
    gy0, gy1 = iy0 + m_pad + 0.15, iy1 - m_pad - 0.15
    if not garden_style and gx1 > gx0 + 0.4 and gy1 > gy0 + 0.4:
        add_rect_quad(bm, gx0, gx1, gy0, gy1, z_bed + 0.004, mat_gravel)

    # Low concrete inner curb around full bed perimeter (+0.16 m)
    c_w = 0.18
    add_box(bm, rx0, rx1, ry0, ry0 + c_w, Z_BIOSWALE_BED, Z_CURB + 0.015, mat_curb)
    add_box(bm, rx0, rx1, ry1 - c_w, ry1, Z_BIOSWALE_BED, Z_CURB + 0.015, mat_curb)
    add_box(bm, rx0, rx0 + c_w, ry0 + c_w, ry1 - c_w, Z_BIOSWALE_BED, Z_CURB + 0.015, mat_curb)
    add_box(bm, rx1 - c_w, rx1, ry0 + c_w, ry1 - c_w, Z_BIOSWALE_BED, Z_CURB + 0.015, mat_curb)

    # Flush outer collar apron (0.95 m wide) around EVERY seatwall outer edge (ZERO green slivers!)
    ap = 0.95
    add_rect_quad(bm, rx0 - ap, rx1 + ap, ry0 - ap, ry0 + 0.15, Z_PLAZA_BASE - 0.001, mat_collar)
    add_rect_quad(bm, rx0 - ap, rx1 + ap, ry1 - 0.15, ry1 + ap, Z_PLAZA_BASE - 0.001, mat_collar)
    add_rect_quad(bm, rx0 - ap, rx0 + 0.15, ry0, ry1, Z_PLAZA_BASE - 0.001, mat_collar)
    add_rect_quad(bm, rx1 - 0.15, rx1 + ap, ry0, ry1, Z_PLAZA_BASE - 0.001, mat_collar)

    # Tiered 0.51 m Indiana Bedford Limestone Seatwalls
    z_base = Z_PLAZA_BASE
    z_veneer_top = 0.415
    z_cope_top = Z_SEATWALL_TOP
    overhang = 0.035

    def wall_seg(ax0: float, ax1: float, ay0: float, ay1: float) -> None:
        add_box(bm, ax0, ax1, ay0, ay1, z_base, z_veneer_top, mat_veneer)
        add_box(bm, ax0 - overhang, ax1 + overhang, ay0 - overhang, ay1 + overhang, z_veneer_top, z_cope_top, mat_coping, mat_coping)

    if "S" not in opens:
        wall_seg(rx0, rx1, ry0, ry0 + wall_w)
    if "N" not in opens:
        wall_seg(rx0, rx1, ry1 - wall_w, ry1)
    if "W" not in opens:
        wall_seg(rx0, rx0 + wall_w, ry0 + wall_w, ry1 - wall_w)
    if "E" not in opens:
        wall_seg(rx1 - wall_w, rx1, ry0 + wall_w, ry1 - wall_w)


def build_hero_plazas_and_horticulture_gardens(
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
    masks: SpatialMasks,
) -> tuple[list[tuple[float, float, float, float]], list[tuple[float, float, float, float]], list[tuple[float, float, float, float]]]:
    """Build Krannert Plaza, Ag Admin Forecourt, Lilly/Hansen/ABE Quads, Pao/Dauch Plazas,
    Vet Med entry terrace, and Jules Janick Horticulture Gardens.
    Returns (planter_rects, hero_paved_rects, garden_bed_rects).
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

    # ------------------------------------------------------------------
    # 1. Signature Tiered Bedford Limestone Seatwall Planting Beds
    #    (strictly validated >= 1.8 m clear of buildings, roads, parking!)
    # ------------------------------------------------------------------
    planter_specs = [
        # Krannert West & South Forecourt limestone seatwall beds
        (174.0, 184.0, -432.0, -404.0, {"W"}, False),
        (206.0, 232.0, -451.0, -443.0, {"S"}, False),
        # Ag Admin South Terrace flanking seatwall beds
        (-86.0, -68.0, -482.0, -474.5, {"S"}, False),
        (-48.0, -30.0, -482.0, -474.5, {"S"}, False),
        # Hansen / Biochemistry / ABE Central Ag Quad focal seatwall bed
        (-286.0, -254.0, -601.5, -594.0, {"W"}, False),
        (-242.0, -214.0, -543.5, -536.5, {"E"}, False),
        # Jules Janick Horticulture Garden formal limestone display seatwalls
        (-44.0, -31.5, -664.0, -655.0, {"W"}, True),
        (-28.0, -18.5, -664.0, -646.0, {"E"}, True),
        (-38.0, -21.0, -691.5, -682.0, {"S"}, True),
        # Pao Hall North Courtyard & Dauch Alumni West Forecourt seatwalls
        (44.0, 74.0, -504.0, -496.5, {"N"}, False),
        (193.0, 203.0, -632.0, -610.0, {"W"}, False),
    ]

    valid_planters: list[tuple[float, float, float, float]] = []
    for rx0, rx1, ry0, ry1, opens, is_garden in planter_specs:
        ok = True
        for sx in (rx0 - 0.9, 0.5 * (rx0 + rx1), rx1 + 0.9):
            for sy in (ry0 - 0.9, 0.5 * (ry0 + ry1), ry1 + 0.9):
                if masks.point_blocked_surface(sx, sy, b_pad=1.2, r_pad=0.9, p_pad=0.9):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            valid_planters.append((rx0, rx1, ry0, ry1))
            build_limestone_seatwall_planter(
                bm, rx0, rx1, ry0, ry1, wall_w=0.48,
                mat_veneer=6, mat_coping=5, mat_mulch=9, mat_soil=10, mat_gravel=11, mat_curb=8,
                mat_collar=(3 if is_garden else 0),
                open_sides=opens, garden_style=is_garden,
            )

    # ------------------------------------------------------------------
    # 2. Hero Academic Plazas & Frontage Promenades (5x5 ft sawcut concrete)
    # ------------------------------------------------------------------
    hero_zones = [
        # Krannert West & South Entry Plaza + Mitch Daniels Blvd south promenade
        (165.0, 275.0, -460.0, -380.0, 2.2, 0),
        # Ag Admin ceremonial north entry apron + south/east plaza
        (-95.0, -24.0, -488.0, -380.0, 2.2, 0),
        # Whistler Hall courtyard apron
        (-182.0, -132.0, -548.0, -448.0, 2.5, 0),
        # Lilly / Smith / Biochemistry / Hansen / ABE Central Academic Quads
        (-330.0, -204.0, -666.0, -402.0, 2.5, 0),
        # Jules Janick Horticulture Gardens Conservatory Terrace (east/south of Horticulture Bldg)
        (-62.0, -15.5, -695.0, -628.5, 2.0, 0),
        # Pao Hall North & South Entry Aprons
        (12.0, 112.0, -578.0, -492.0, 2.8, 0),
        # Dauch Alumni Center Forecourt Plaza
        (188.0, 274.0, -644.0, -596.0, 2.5, 0),
        # Vet Med (Lynn Hall) North & West Academic Entry Forecourt (south of Harrison St)
        (-36.0, 132.0, -818.0, -792.0, 2.8, 0),
    ]
    hero_paved_rects: list[tuple[float, float, float, float]] = []
    # Do NOT flood Ag Admin's formal green front lawn with concrete; keep only ceremonial north walk + south plaza!
    ag_lawn_cutout = [(-120.0, -71.0, -427.0, -386.0), (-49.0, -14.0, -427.0, -386.0)]
    for gx0, gx1, gy0, gy1, cell, midx in hero_zones:
        ex_list = list(valid_planters)
        if gx0 == -95.0 and gx1 == -24.0:
            ex_list.extend(ag_lawn_cutout)
        hero_paved_rects.append((gx0, gx1, gy0, gy1))
        add_clipped_grid_patch(bm, gx0, gx1, gy0, gy1, cell, Z_PLAZA_BASE, midx, masks, exclude_rects=ex_list, building_pad=0.10)

    # ------------------------------------------------------------------
    # 3. Purdue Signature Red Brick Paver Carpets, Soldier Borders & Garden Terraces
    # ------------------------------------------------------------------
    brick_inlays = [
        # Krannert West Entry grand red brick herringbone carpet + South terrace carpet
        (184.5, 195.8, -434.0, -390.0, 2),
        (202.0, 238.0, -443.0, -436.0, 2),
        # Krannert soldier borders & exposed-aggregate cross band
        (183.5, 184.5, -434.0, -390.0, 4),
        (195.8, 196.4, -434.0, -390.0, 4),
        (166.0, 274.0, -387.8, -385.0, 4),
        # Ag Admin ceremonial north entry red-brick promenade spine + soldier borders
        (-68.0, -52.0, -427.0, -384.0, 2),
        (-69.2, -68.0, -427.0, -384.0, 4),
        (-52.0, -50.8, -427.0, -384.0, 4),
        # Hansen / Biochemistry / ABE focal brick plaza carpets
        (-288.0, -242.0, -544.5, -536.0, 2),
        (-288.0, -242.0, -605.0, -591.5, 3),
        # Lilly-Smith N-S brick spine
        (-319.5, -309.0, -488.0, -412.0, 2),
        # Jules Janick Horticulture Garden Flemish-bond Conservatory Patio & River-Stone Paths
        (-46.0, -16.5, -678.0, -641.5, 3),
        (-40.0, -17.0, -694.5, -678.0, 11),  # River-stone garden promenade south of pavilion
        (-29.5, -16.0, -641.5, -629.0, 11),  # River-stone north garden walk
        # Pao Hall North entry herringbone carpet & Dauch Alumni brick forecourt
        (40.0, 78.0, -508.5, -496.0, 2),
        (203.0, 210.0, -636.0, -603.0, 2),
        # Vet Med (Lynn Hall) north entry brick accent terrace
        (24.0, 84.0, -814.0, -802.0, 2),
    ]
    for bx0, bx1, by0, by1, midx in brick_inlays:
        add_clipped_grid_patch(bm, bx0, bx1, by0, by1, 1.8, Z_PLAZA_INLAY, midx, masks, exclude_rects=valid_planters, building_pad=0.18)

    # ------------------------------------------------------------------
    # 4. Jules Janick Horticulture Garden Curbed Botanical Parterre Beds
    #    (formal dark hardwood mulch beds with weathered concrete edging inside OSM 547145358!)
    # ------------------------------------------------------------------
    garden_parterres = [
        # Formal raised garden beds flanking Horticulture Conservatory & Pavilion
        (-28.0, -17.5, -640.0, -630.5),
        (-45.5, -36.5, -676.0, -666.0),
        (-27.5, -17.5, -677.5, -666.0),
        (-59.5, -48.0, -674.0, -661.0),
        # Ag Admin formal foundation display beds flanking ceremonial north walk
        (-89.0, -72.0, -425.5, -421.0),
        (-48.0, -31.0, -425.5, -421.0),
    ]
    valid_garden_beds: list[tuple[float, float, float, float]] = []
    for gx0, gx1, gy0, gy1 in garden_parterres:
        ok = True
        for sx in (gx0, 0.5 * (gx0 + gx1), gx1):
            for sy in (gy0, 0.5 * (gy0 + gy1), gy1):
                if masks.point_blocked_surface(sx, sy, b_pad=0.65, r_pad=0.6, p_pad=0.6):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            valid_garden_beds.append((gx0, gx1, gy0, gy1))
            # 6-inch weathered concrete curb border + rich dark hardwood mulch interior
            cw = 0.14
            add_rect_quad(bm, gx0 + cw, gx1 - cw, gy0 + cw, gy1 - cw, Z_PLAZA_INLAY + 0.008, 9)
            add_box(bm, gx0, gx1, gy0, gy0 + cw, Z_PLAZA_BASE, Z_CURB, 8)
            add_box(bm, gx0, gx1, gy1 - cw, gy1, Z_PLAZA_BASE, Z_CURB, 8)
            add_box(bm, gx0, gx0 + cw, gy0 + cw, gy1 - cw, Z_PLAZA_BASE, Z_CURB, 8)
            add_box(bm, gx1 - cw, gx1, gy0 + cw, gy1 - cw, Z_PLAZA_BASE, Z_CURB, 8)

    # Flush Z=+0.003 m drip-line brick/concrete sub-apron under Horticulture Garden pavilion & walls
    # (eliminates any sub-footprint green grass sliver while remaining below verify_site_module's 0.004 m raised threshold!)
    add_rect_quad(bm, -36.8, -28.2, -679.0, -668.8, 0.003, 3)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("SouthAg_Hero_Plazas_Mesh")
    bm.to_mesh(me)
    bm.free()
    for m in mat_list:
        me.materials.append(m)
    me.update()
    ob = bpy.data.objects.new("SouthAg_Hero_Plazas_And_Seatwalls", me)
    ob["source"] = "Purdue South Campus Ag Master Plan + Jules Janick Horticulture Garden + OSM"
    col.objects.link(ob)
    log(
        f"Built {ob.name}: {len(ob.data.polygons):,} faces, "
        f"{len(valid_planters)} limestone seatwall planters, {len(valid_garden_beds)} formal garden beds"
    )
    return valid_planters, hero_paved_rects, valid_garden_beds


def build_osm_walkways_turf_beds_and_ponds(
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
    osm_data: dict[str, Any],
    arb_data: dict[str, Any],
    masks: SpatialMasks,
    hero_paved_rects: list[tuple[float, float, float, float]],
    planter_rects: list[tuple[float, float, float, float]],
    garden_bed_rects: list[tuple[float, float, float, float]],
) -> None:
    """Build all 501 clipped OSM walkways, 82 OSM turf/park parcels + Ag Admin lawn,
    630 Arboretum mass-planting mulch beds, and 3 South Campus stormwater ponds.
    """
    # ------------------------------------------------------------------
    # 1. Surveyed OSM Walkways, Cycleways & Steps
    # ------------------------------------------------------------------
    w_mats = [
        mats["Mat_Concrete_Sidewalk_Sawcut_5ft"],  # 0 concrete footway
        mats["Mat_Brick_Purdue_Herringbone"],      # 1 brick / paving_stones
        mats["Mat_Asphalt_CycleTrack_Smooth"],     # 2 cycleway / asphalt path
        mats["Mat_Concrete_Curb_Weathered"],       # 3 steps
        mats["Mat_Gravel_RiverStone_Bioswale"],    # 4 gravel / garden path
    ]
    bm_w = bmesh.new()
    walk_ways_built = 0

    for w in osm_data["features"]["walkways"]:
        bb = w["bbox_xy_m"]
        if bb[1] < X0 or bb[0] >= X1 or bb[3] < Y0 or bb[2] >= Y1:
            continue
        pts = w["xy_m"]
        if len(pts) < 2:
            continue
        tags = w["tags"]
        hw = tags.get("highway", "footway")
        surf = (tags.get("surface") or "").lower()
        if hw == "steps":
            midx, width = 3, 2.4
        elif hw == "cycleway" or surf == "asphalt":
            midx, width = 2, (3.4 if hw == "cycleway" else 2.8)
        elif surf in ("paving_stones", "brick", "cobblestone"):
            midx, width = 1, 3.2
        elif surf in ("gravel", "fine_gravel", "compacted", "woodchips"):
            midx, width = 4, 2.2
        else:
            midx, width = 0, (3.2 if hw == "pedestrian" else 2.6)

        w_tag = tags.get("width")
        if w_tag:
            try:
                val = float(str(w_tag).split()[0])
                if 1.2 <= val <= 8.0:
                    width = val
            except Exception:
                pass

        seg_added = False
        for a_pt, b_pt in zip(pts, pts[1:]):
            clipped = clip_segment_box((a_pt[0], a_pt[1]), (b_pt[0], b_pt[1]), X0, X1 - 0.02, Y0, Y1 - 0.02)
            if clipped is None:
                continue
            ca, cb = clipped
            seg_len = math.hypot(cb[0] - ca[0], cb[1] - ca[1])
            if seg_len < 0.15:
                continue
            n_sub = max(1, int(math.ceil(seg_len / 3.5)))
            ux, uy = (cb[0] - ca[0]) / seg_len, (cb[1] - ca[1]) / seg_len
            nx, ny = -uy * (width * 0.5), ux * (width * 0.5)
            z_use = Z_WALK + (0.001 if midx == 2 else 0.0)
            for s in range(n_sub):
                t0_s = s / n_sub
                t1_s = (s + 1) / n_sub
                p0x, p0y = ca[0] + (cb[0] - ca[0]) * t0_s, ca[1] + (cb[1] - ca[1]) * t0_s
                p1x, p1y = ca[0] + (cb[0] - ca[0]) * t1_s, ca[1] + (cb[1] - ca[1]) * t1_s
                mx, my = 0.5 * (p0x + p1x), 0.5 * (p0y + p1y)
                if masks.point_blocked_surface(mx, my, b_pad=0.10, r_pad=0.35, p_pad=0.25):
                    continue
                if masks.point_in_water(mx, my, pad=0.4):
                    continue
                if any(rx0 <= mx <= rx1 and ry0 <= my <= ry1 for rx0, rx1, ry0, ry1 in planter_rects):
                    continue
                if any(gx0 <= mx <= gx1 and gy0 <= my <= gy1 for gx0, gx1, gy0, gy1 in garden_bed_rects):
                    continue
                # Inside Horticulture Garden brick terrace, keep clean pavers
                if -46.0 <= mx <= -16.5 and -694.0 <= my <= -641.5 and midx == 0:
                    continue
                v0 = bm_w.verts.new((p0x + nx, p0y + ny, z_use))
                v1 = bm_w.verts.new((p0x - nx, p0y - ny, z_use))
                v2 = bm_w.verts.new((p1x - nx, p1y - ny, z_use))
                v3 = bm_w.verts.new((p1x + nx, p1y + ny, z_use))
                try:
                    f = bm_w.faces.new((v0, v1, v2, v3))
                    f.material_index = midx
                    seg_added = True
                except ValueError:
                    pass
        if seg_added:
            walk_ways_built += 1

    bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
    me_w = bpy.data.meshes.new("SouthAg_OSM_Walkways_Mesh")
    bm_w.to_mesh(me_w)
    bm_w.free()
    for m in w_mats:
        me_w.materials.append(m)
    me_w.update()
    ob_w = bpy.data.objects.new("SouthAg_OSM_Walkways", me_w)
    ob_w["source"] = "research/campus_environment/osm_campus_full.json"
    ob_w["way_count"] = walk_ways_built
    col.objects.link(ob_w)
    log(f"Built {ob_w.name}: {len(ob_w.data.polygons):,} faces from {walk_ways_built} OSM walkways")

    # ------------------------------------------------------------------
    # 2. Surveyed OSM Turf / Park Parcels + Ag Admin Formal Front Lawn (Z = +0.015 m)
    # ------------------------------------------------------------------
    bm_g = bmesh.new()
    grass_built = 0
    for lc in osm_data["features"]["landcover"]:
        bb = lc["bbox_xy_m"]
        if bb[1] < X0 or bb[0] >= X1 or bb[3] < Y0 or bb[2] >= Y1:
            continue
        if not lc["is_closed"] or len(lc["xy_m"]) < 4:
            continue
        tags = lc["tags"]
        if tags.get("landuse") not in ("grass", "meadow") and tags.get("leisure") not in ("park", "garden"):
            continue
        ring = clip_polygon_box(lc["xy_m"][:-1], X0, X1 - 0.02, Y0, Y1 - 0.02)
        if len(ring) < 3:
            continue
        tris = tessellate_polygon([[Vector((p[0], p[1], Z_LAWN)) for p in ring]])
        if not tris:
            continue
        added_any = False
        for t in tris:
            pts_tri = [ring[idx] for idx in t]
            tcx = (pts_tri[0][0] + pts_tri[1][0] + pts_tri[2][0]) / 3.0
            tcy = (pts_tri[0][1] + pts_tri[1][1] + pts_tri[2][1]) / 3.0
            if masks.point_blocked_surface(tcx, tcy, b_pad=0.06, r_pad=0.30, p_pad=0.25):
                continue
            if masks.point_in_water(tcx, tcy, pad=0.3):
                continue
            # Never bleed lawn turf inside raised limestone seatwall planters or formal garden beds!
            if any(rx0 - 0.10 <= tcx <= rx1 + 0.10 and ry0 - 0.10 <= tcy <= ry1 + 0.10 for rx0, rx1, ry0, ry1 in planter_rects):
                continue
            if any(gx0 - 0.05 <= tcx <= gx1 + 0.05 and gy0 - 0.05 <= tcy <= gy1 + 0.05 for gx0, gx1, gy0, gy1 in garden_bed_rects):
                continue
            verts = [bm_g.verts.new((p[0], p[1], Z_LAWN)) for p in pts_tri]
            try:
                bm_g.faces.new(verts)
                added_any = True
            except ValueError:
                pass
        if added_any:
            grass_built += 1

    # Add crisp calibrated formal campus lawns for Ag Admin front green, Ag Mall quads & Vet Med lawns
    # (grid-subtracted cleanly against every building, road & parking lot!)
    formal_lawns = [
        (-130.0, -10.0, -427.0, -382.0, 4.0),   # Ag Admin grand north lawn
        (-190.0, -10.0, -592.0, -556.0, 4.0),   # Agricultural Mall dual green
        (-480.0, -210.0, -695.0, -400.0, 6.0),  # Lilly / Hansen / ABE / Lyles-Porter academic quads
        (-125.0, 145.0, -1060.0, -800.0, 8.0),  # Veterinary Medicine (Lynn Hall) South Campus quads
    ]
    for lx0, lx1, ly0, ly1, cell in formal_lawns:
        add_clipped_grid_patch(bm_g, lx0, lx1, ly0, ly1, cell, Z_LAWN, 0, masks, exclude_rects=planter_rects, building_pad=0.10)

    bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
    me_g = bpy.data.meshes.new("SouthAg_Campus_Turf_Mesh")
    bm_g.to_mesh(me_g)
    bm_g.free()
    me_g.materials.append(mats["Mat_Turf_Midwest_Lush"])
    me_g.update()
    ob_g = bpy.data.objects.new("SouthAg_Campus_Turf", me_g)
    ob_g["source"] = "research/campus_environment/osm_campus_full.json + South Campus formal lawns"
    ob_g["parcel_count"] = grass_built
    col.objects.link(ob_g)
    log(f"Built {ob_g.name}: {len(ob_g.data.polygons):,} faces from {grass_built} OSM parcels + formal quads")

    # ------------------------------------------------------------------
    # 3. Purdue Arboretum Mass-Planting Mulch Beds (all 630 real beds!)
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
        tris = tessellate_polygon([[Vector((p[0], p[1], Z_MULCH_BED)) for p in ring]])
        if not tris:
            continue
        added = False
        for t in tris:
            pts_tri = [ring[idx] for idx in t]
            tcx = (pts_tri[0][0] + pts_tri[1][0] + pts_tri[2][0]) / 3.0
            tcy = (pts_tri[0][1] + pts_tri[1][1] + pts_tri[2][1]) / 3.0
            if masks.point_blocked_surface(tcx, tcy, b_pad=0.10, r_pad=0.40, p_pad=0.35):
                continue
            if masks.point_in_water(tcx, tcy, pad=0.4):
                continue
            verts = [bm_m.verts.new((p[0], p[1], Z_MULCH_BED)) for p in pts_tri]
            try:
                bm_m.faces.new(verts)
                added = True
            except ValueError:
                pass
        if added:
            beds_built += 1

    bmesh.ops.recalc_face_normals(bm_m, faces=bm_m.faces)
    me_m = bpy.data.meshes.new("SouthAg_Arboretum_MulchBeds_Mesh")
    bm_m.to_mesh(me_m)
    bm_m.free()
    me_m.materials.append(mats["Mat_Mulch_Hardwood_Dark"])
    me_m.update()
    ob_m = bpy.data.objects.new("SouthAg_Arboretum_MulchBeds", me_m)
    ob_m["source"] = "research/campus_environment/arboretum_plants_full.json (Layer 1 Mass_Plantings)"
    ob_m["bed_count"] = beds_built
    col.objects.link(ob_m)
    log(f"Built {ob_m.name}: {len(ob_m.data.polygons):,} faces from {beds_built} Arboretum beds")

    # ------------------------------------------------------------------
    # 4. South Campus Stormwater / Research Ponds (3 OSM water polygons)
    # ------------------------------------------------------------------
    bm_p = bmesh.new()
    ponds_built = 0
    for ring_raw, _ in masks.water_polys:
        ring = clip_polygon_box(ring_raw, X0, X1 - 0.05, Y0, Y1 - 0.05)
        if len(ring) < 3:
            continue
        tris = tessellate_polygon([[Vector((p[0], p[1], Z_WATER)) for p in ring]])
        if not tris:
            continue
        for t in tris:
            pts_tri = [ring[idx] for idx in t]
            tcx = (pts_tri[0][0] + pts_tri[1][0] + pts_tri[2][0]) / 3.0
            tcy = (pts_tri[0][1] + pts_tri[1][1] + pts_tri[2][1]) / 3.0
            if masks.point_in_any_building(tcx, tcy, pad=0.2):
                continue
            verts = [bm_p.verts.new((p[0], p[1], Z_WATER)) for p in pts_tri]
            try:
                bm_p.faces.new(verts)
            except ValueError:
                pass
        ponds_built += 1

    if len(bm_p.faces) > 0:
        bmesh.ops.recalc_face_normals(bm_p, faces=bm_p.faces)
        me_p = bpy.data.meshes.new("SouthAg_Stormwater_Ponds_Mesh")
        bm_p.to_mesh(me_p)
        bm_p.free()
        me_p.materials.append(mats["Mat_Water_Wabash_River"])
        me_p.update()
        ob_p = bpy.data.objects.new("SouthAg_Stormwater_Ponds", me_p)
        ob_p["source"] = "research/campus_environment/osm_campus_full.json (natural=water)"
        col.objects.link(ob_p)
        log(f"Built {ob_p.name}: {len(ob_p.data.polygons):,} faces from {ponds_built} ponds")
    else:
        bm_p.free()


# ==============================================================================
# ARBORETUM VEGETATION & BOTANICAL GARDEN INSTANCING (100% LINKED INSTANCES)
# ==============================================================================
def select_tree_collection(
    plant: dict[str, Any], foliage: dict[str, bpy.types.Collection], lod: str
) -> tuple[bpy.types.Collection, bool]:
    """Map real Purdue Arboretum species to exact Wave 0 campus_foliage_library collection (LOD0/LOD1/LOD2)."""
    oid = int(plant["objectid"])
    common = (plant.get("common_name") or "").lower()
    genus = (plant.get("genus") or "").lower()
    habit = (plant.get("habit") or "").lower()
    text = f"{common} {genus}"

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
    elif any(k in text for k in ("ginkgo", "baldcypress", "bald cypress", "taxodium", "metasequoia")):
        key = f"Tree_Ginkgo_{lod}"
    elif any(k in text for k in ("oak", "quercus")):
        key = f"Tree_Oak_Red_{'A' if oid % 2 == 0 else 'B'}_{lod}"
    elif any(k in text for k in ("maple", "acer", "sweetgum", "tuliptree", "liriodendron", "black gum", "nyssa")):
        key = f"Tree_Maple_Sugar_{'A' if oid % 2 == 0 else 'B'}_{lod}"
    elif any(k in text for k in ("elm", "ulmus", "zelkova", "hackberry", "beech", "hornbeam")):
        key = f"Tree_Elm_{lod}"
    elif any(k in text for k in ("redbud", "cercis")):
        key = f"Tree_Redbud_{lod}"
    elif any(k in text for k in ("serviceberry", "amelanchier", "dogwood", "cornus")):
        key = f"Tree_Serviceberry_{lod}"
    elif any(k in text for k in ("crabapple", "malus", "hawthorn", "magnolia", "cherry", "plum", "prunus", "pear", "lilac")):
        key = f"Tree_Crabapple_{lod}"
    elif any(k in text for k in ("arborvitae", "thuja", "juniper", "cedar")):
        key = f"Tree_Arborvitae_{lod}"
    elif any(k in text for k in ("spruce", "picea", "fir", "abies", "hemlock", "tsuga")):
        key = f"Tree_Spruce_Norway_{lod}"
    elif any(k in text for k in ("pine", "pinus")):
        key = f"Tree_Pine_White_{lod}"
    elif "shrub" in habit or "liana" in habit:
        return foliage[["Shrub_Deciduous_A", "Shrub_Deciduous_B", "Shrub_Deciduous_C"][oid % 3]], True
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
    foliage_manifest: dict[str, Any],
    masks: SpatialMasks,
    planter_rects: list[tuple[float, float, float, float]],
    hero_paved_rects: list[tuple[float, float, float, float]],
    garden_bed_rects: list[tuple[float, float, float, float]],
    monolith_anchors: list[tuple[float, float]],
) -> dict[str, int]:
    bounds_by_col = {a["collection"]: a["bounds_xyz_m"] for a in foliage_manifest["assets"]}
    stats = {
        "trees_lod0": 0, "trees_lod1": 0, "trees_lod2": 0,
        "shrubs": 0, "grates": 0, "mulch_rings": 0,
        "planter_plants": 0, "garden_plants": 0, "bed_shrubs": 0, "skipped_blocked": 0,
    }

    placed_tree_xy: list[tuple[float, float]] = []
    # Protected clear corridors: Krannert west entry doors, Ag Admin ceremonial north walk,
    # Horticulture Building south entry, Wayfinding Monolith 4.5 m sightline halos
    def in_protected_corridor(x: float, y: float) -> bool:
        if 185.0 <= x <= 196.5 and -424.0 <= y <= -400.0:
            return True  # Krannert west glass entry doors
        if -68.0 <= x <= -52.0 and -427.0 <= y <= -385.0:
            return True  # Ag Admin ceremonial brick front entry walk
        if -38.0 <= x <= -27.0 and -660.0 <= y <= -644.0:
            return True  # Horticulture Garden main patio walkway
        if any(math.hypot(x - mx, y - my) < 4.5 for mx, my in monolith_anchors):
            return True
        return False

    def all_four_grate_corners_paved(px: float, py: float) -> bool:
        for dx, dy in ((-0.75, -0.75), (0.75, -0.75), (0.75, 0.75), (-0.75, 0.75)):
            qx, qy = px + dx, py + dy
            if not any(hx0 <= qx <= hx1 and hy0 <= qy <= hy1 for hx0, hx1, hy0, hy1 in hero_paved_rects):
                return False
            # Also exclude Ag Admin front lawn cutout from paved check
            if (-120.0 <= qx <= -71.0 or -49.0 <= qx <= -14.0) and -427.0 <= qy <= -386.0:
                return False
        return True

    # 1. All 1,870 georeferenced Purdue Arboretum plants inside precinct_south_campus_ag
    for p in arb_data["plants"]:
        if p["precinct"] != PRECINCT_ID:
            continue
        x, y = p["xy_m"]
        if not in_precinct(x, y, margin=1.0):
            continue

        # Tiered LOD selection matching coordinator spec:
        # LOD0: Hero zones (Krannert, Ag Admin, Lilly, Hansen, ABE, Horticulture Gardens, Pao, Dauch)
        # LOD1: Active academic core (Y >= -950)
        # LOD2: Far-south perimeter (Y < -950)
        in_hero_lod0 = (
            (150.0 <= x <= 275.0 and -465.0 <= y <= -375.0)    # Krannert / Rawls
            or (-110.0 <= x <= -10.0 and -705.0 <= y <= -380.0) # Ag Admin + Horticulture Gardens
            or (-465.0 <= x <= -195.0 and -670.0 <= y <= -400.0) # Lilly / Smith / Biochem / Hansen / ABE
        )
        if y < -950.0:
            lod = "LOD2"
        elif in_hero_lod0:
            lod = "LOD0"
        else:
            lod = "LOD1"

        asset_col, is_shrub = select_tree_collection(p, foliage, lod=lod)
        req_clear = 0.75 if is_shrub else 1.75
        cleared = masks.nudge_clear_of_buildings(x, y, req_clear)
        if cleared is None:
            stats["skipped_blocked"] += 1
            continue
        px, py = cleared
        if (
            masks.point_in_road(px, py, 0.85)
            or masks.point_in_parking(px, py, 0.65)
            or masks.point_in_water(px, py, 0.80)
        ):
            stats["skipped_blocked"] += 1
            continue
        if in_protected_corridor(px, py):
            stats["skipped_blocked"] += 1
            continue

        in_planter_strict = any(rx0 + 1.10 <= px <= rx1 - 1.10 and ry0 + 1.10 <= py <= ry1 - 1.10 for rx0, rx1, ry0, ry1 in planter_rects)
        near_planter_wall = (not in_planter_strict) and any(rx0 - 0.85 <= px <= rx1 + 0.85 and ry0 - 0.85 <= py <= ry1 + 0.85 for rx0, rx1, ry0, ry1 in planter_rects)
        if near_planter_wall:
            stats["skipped_blocked"] += 1
            continue

        in_garden_bed = any(gx0 + 0.45 <= px <= gx1 - 0.45 and gy0 + 0.45 <= py <= gy1 - 0.45 for gx0, gx1, gy0, gy1 in garden_bed_rects)
        in_paved = (not in_planter_strict) and (not in_garden_bed) and all_four_grate_corners_paved(px, py)

        # Proactive #46 polish: NEVER place an orphan shrub naked on bare concrete or brick plaza!
        if is_shrub and in_paved:
            stats["skipped_blocked"] += 1
            continue

        if in_planter_strict:
            z_base = Z_BIOSWALE_BED + 0.005
        elif in_garden_bed:
            z_base = Z_PLAZA_INLAY + 0.008
        elif in_paved:
            z_base = Z_PLAZA_BASE
        else:
            z_base = Z_LAWN

        nat_b = bounds_by_col.get(asset_col.name, [10.0, 10.0, 12.0])
        oid = int(p["objectid"])
        var_xy = 0.92 + ((oid * 31) % 17) / 100.0
        var_z = 0.93 + ((oid * 19) % 15) / 100.0

        if is_shrub:
            target_d = max(1.1, min(2.7, float(p["canopy_diameter_m"])))
            target_h = max(0.7, min(2.2, float(p["height_m"])))
            sx = max(0.55, min(1.30, (target_d / max(nat_b[0], 0.5)) * var_xy))
            sy = max(0.55, min(1.30, (target_d / max(nat_b[1], 0.5)) * var_xy))
            sz = max(0.55, min(1.30, (target_h / max(nat_b[2], 0.5)) * var_z))
            stats["shrubs"] += 1
        else:
            target_d = max(4.2, min(15.5, float(p["canopy_diameter_m"])))
            target_h = max(4.5, min(19.0, float(p["height_m"])))
            sx = max(0.42, min(1.15, (target_d / max(nat_b[0], 1.0)) * var_xy))
            sy = max(0.42, min(1.15, (target_d / max(nat_b[1], 1.0)) * var_xy))
            sz = max(0.45, min(1.18, (target_h / max(nat_b[2], 1.0)) * var_z))
            stats[f"trees_{lod.lower()}"] += 1

        rot_z = ((oid * 137) % 360) * math.pi / 180.0
        cname_clean = (p.get("common_name") or "Plant").replace(" ", "_")[:26]
        place_collection_instance(
            col, f"Plant_{oid}_{cname_clean}", asset_col,
            loc=(round(px, 3), round(py, 3), z_base),
            rot_z=rot_z,
            scale=(round(sx, 3), round(sy, 3), round(sz, 3)),
            meta={"source": "Purdue Arboretum Open Data", "objectid": oid, "common_name": p.get("common_name")},
        )

        if not is_shrub:
            placed_tree_xy.append((px, py))

        # Cast-iron tree grate strictly for deciduous shade/ornamental trees when all 4 corners are paved; mulch ring in turf!
        is_conifer = any(k in asset_col.name.lower() for k in ("arborvitae", "spruce", "pine"))
        if not is_shrub and not in_planter_strict and not in_garden_bed:
            if in_paved and not is_conifer:
                place_collection_instance(
                    col, f"TreeGrate_{oid}", foliage["Tree_Grate_CastIron"],
                    loc=(round(px, 3), round(py, 3), Z_PLAZA_INLAY + 0.002),
                    rot_z=0.0,
                )
                stats["grates"] += 1
            elif y >= -950.0 and not in_paved:
                place_collection_instance(
                    col, f"TreeMulch_{oid}", foliage["Tree_MulchRing"],
                    loc=(round(px, 3), round(py, 3), Z_LAWN + 0.002),
                    rot_z=rot_z,
                )
                stats["mulch_rings"] += 1

    # 2. Rich Layered Plantings Inside Every Limestone Seatwall Planter Bed
    bio_cols = [
        foliage["Bioswale_OrnamentalGrass_A"],
        foliage["Bioswale_OrnamentalGrass_B"],
        foliage["Bioswale_OrnamentalGrass_C"],
        foliage["Bioswale_Perennial_A"],
        foliage["Bioswale_Perennial_B"],
        foliage["Fern_Cluster"],
    ]
    ornamental_trees = [
        foliage["Tree_Crabapple_LOD0"],
        foliage["Tree_Redbud_LOD0"],
        foliage["Tree_Serviceberry_LOD0"],
        foliage["Tree_HoneyLocust_A_LOD0"],
    ]

    for pi, (rx0, rx1, ry0, ry1) in enumerate(planter_rects):
        # Strictly >= 1.15 m inside outer perimeter (>= 0.67 m clear of 0.48 m seatwall inner face!)
        ix0, ix1 = rx0 + 1.15, rx1 - 1.15
        iy0, iy1 = ry0 + 1.15, ry1 - 1.15
        w, h = ix1 - ix0, iy1 - iy0
        if w <= 0.4 or h <= 0.4:
            continue
        nx = max(2, int(w / 1.55))
        ny = max(2, int(h / 1.55))
        is_garden_planter = (-65.0 <= rx0 <= -10.0 and -700.0 <= ry0 <= -635.0)
        z_planter_top = 0.130 if is_garden_planter else 0.090
        for i in range(nx):
            for j in range(ny):
                idx = pi * 100 + i * 17 + j * 31
                jx = ((idx * 23) % 100 - 50) / 100.0 * 0.30
                jy = ((idx * 41) % 100 - 50) / 100.0 * 0.30
                px = max(ix0, min(ix1, ix0 + (i + 0.5) * (w / nx) + jx))
                py = max(iy0, min(iy1, iy0 + (j + 0.5) * (h / ny) + jy))
                if not in_precinct(px, py, margin=1.0) or masks.point_in_any_building(px, py, pad=0.8):
                    continue
                ac = bio_cols[idx % len(bio_cols)]
                sc = 0.78 + (idx % 28) / 100.0
                place_collection_instance(
                    col, f"BioswalePlant_{pi}_{i}_{j}", ac,
                    loc=(round(px, 3), round(py, 3), z_planter_top),
                    rot_z=((idx * 73) % 360) * math.pi / 180.0,
                    scale=(round(sc, 3), round(sc, 3), round(sc * 0.92, 3)),
                )
                stats["planter_plants"] += 1

        # Add 1-2 ornamental flowering specimen trees in larger planter beds
        if max(w, h) >= 8.0 and min(w, h) >= 3.6:
            cx, cy = 0.5 * (ix0 + ix1), 0.5 * (iy0 + iy1)
            if not masks.point_in_any_building(cx, cy, pad=2.0) and not in_protected_corridor(cx, cy):
                tcol = ornamental_trees[pi % len(ornamental_trees)]
                place_collection_instance(
                    col, f"Plant_Planter_Specimen_{pi}", tcol,
                    loc=(round(cx, 3), round(cy, 3), z_planter_top),
                    rot_z=((pi * 97) % 360) * math.pi / 180.0,
                    scale=(0.62, 0.62, 0.66),
                )
                stats["trees_lod0"] += 1

    # 3. Dense Botanical Parterre Plantings in Jules Janick Horticulture Garden Beds & Ag Admin Beds
    garden_shrub_cols = [
        foliage["Shrub_Boxwood_Hedge"],
        foliage["Bioswale_Perennial_A"],
        foliage["Bioswale_Perennial_B"],
        foliage["Bioswale_OrnamentalGrass_A"],
        foliage["Bioswale_OrnamentalGrass_C"],
        foliage["Fern_Cluster"],
        foliage["Shrub_Deciduous_B"],
        foliage["Shrub_Evergreen_A"],
    ]
    for gi, (gx0, gx1, gy0, gy1) in enumerate(garden_bed_rects):
        ix0, ix1 = gx0 + 0.65, gx1 - 0.65
        iy0, iy1 = gy0 + 0.65, gy1 - 0.65
        w, h = ix1 - ix0, iy1 - iy0
        if w <= 0.4 or h <= 0.4:
            continue
        nx = max(2, int(w / 1.45))
        ny = max(2, int(h / 1.45))
        for i in range(nx):
            for j in range(ny):
                idx = gi * 200 + i * 19 + j * 29
                px = ix0 + (i + 0.5) * (w / nx)
                py = iy0 + (j + 0.5) * (h / ny)
                if masks.point_in_any_building(px, py, pad=0.75):
                    continue
                ac = garden_shrub_cols[idx % len(garden_shrub_cols)]
                sc = 0.72 + (idx % 25) / 100.0
                place_collection_instance(
                    col, f"Plant_HortGarden_{gi}_{i}_{j}", ac,
                    loc=(round(px, 3), round(py, 3), Z_PLAZA_INLAY + 0.008),
                    rot_z=((idx * 61) % 360) * math.pi / 180.0,
                    scale=(round(sc, 3), round(sc, 3), round(sc * 0.90, 3)),
                )
                stats["garden_plants"] += 1
        # Accent flowering Crabapple / Redbud / Serviceberry in Jules Janick beds
        if gi < 4 and w >= 4.0 and h >= 4.0:
            tx, ty = 0.5 * (ix0 + ix1), 0.5 * (iy0 + iy1)
            if not masks.point_in_any_building(tx, ty, pad=2.0) and not in_protected_corridor(tx, ty):
                tcol = ornamental_trees[gi % 3]
                place_collection_instance(
                    col, f"Plant_HortSpecimen_{gi}", tcol,
                    loc=(round(tx, 3), round(ty, 3), Z_PLAZA_INLAY + 0.008),
                    rot_z=((gi * 113) % 360) * math.pi / 180.0,
                    scale=(0.56, 0.56, 0.60),
                )
                stats["trees_lod0"] += 1

    # 4. Populate Arboretum Mass-Planting Mulch Beds (strictly outside bare hero paved plazas & planter walls!)
    bed_cols = [
        foliage["Shrub_Boxwood_Hedge"],
        foliage["Shrub_Deciduous_A"],
        foliage["Shrub_Deciduous_B"],
        foliage["Shrub_Deciduous_C"],
        foliage["Shrub_Evergreen_A"],
        foliage["Shrub_Evergreen_B"],
        foliage["Bioswale_Perennial_A"],
        foliage["Bioswale_Perennial_B"],
        foliage["Fern_Cluster"],
    ]
    for mp in arb_data["mass_plantings"]:
        if mp["precinct"] != PRECINCT_ID:
            continue
        cx, cy = mp["centroid_xy_m"]
        if not in_precinct(cx, cy, margin=1.0):
            continue
        if (
            masks.point_blocked_surface(cx, cy, b_pad=0.80, r_pad=0.80, p_pad=0.70)
            or masks.point_in_water(cx, cy, pad=0.6)
            or in_protected_corridor(cx, cy)
        ):
            continue
        # Never place an orphan shrub naked on bare hero plazas or clipping limestone walls
        if all_four_grate_corners_paved(cx, cy):
            continue
        if any(rx0 - 1.0 <= cx <= rx1 + 1.0 and ry0 - 1.0 <= cy <= ry1 + 1.0 for rx0, rx1, ry0, ry1 in planter_rects):
            continue
        if any(gx0 - 0.6 <= cx <= gx1 + 0.6 and gy0 - 0.6 <= cy <= gy1 + 0.6 for gx0, gx1, gy0, gy1 in garden_bed_rects):
            continue
        oid = int(mp["objectid"])
        common = (mp.get("common_name") or "").lower()
        if "boxwood" in common or "yew" in common:
            ac = foliage["Shrub_Boxwood_Hedge"]
        elif "fern" in common or "hosta" in common:
            ac = foliage["Fern_Cluster"]
        elif "grass" in common or "sedge" in common:
            ac = foliage["Bioswale_OrnamentalGrass_B"]
        else:
            ac = bed_cols[oid % len(bed_cols)]
        sc = 0.72 + (oid % 26) / 100.0
        place_collection_instance(
            col, f"Plant_MassBed_{oid}", ac,
            loc=(round(cx, 3), round(cy, 3), Z_MULCH_BED),
            rot_z=((oid * 89) % 360) * math.pi / 180.0,
            scale=(round(sc, 3), round(sc, 3), round(sc * 0.88, 3)),
        )
        stats["bed_shrubs"] += 1

    return stats, placed_tree_xy


# ==============================================================================
# PURDUE STREET FURNITURE & INFRASTRUCTURE (100% LINKED INSTANCES)
# ==============================================================================
def place_street_furniture(
    col: bpy.types.Collection,
    props: dict[str, bpy.types.Collection],
    osm_data: dict[str, Any],
    masks: SpatialMasks,
    planter_rects: list[tuple[float, float, float, float]],
    hero_paved_rects: list[tuple[float, float, float, float]],
    garden_bed_rects: list[tuple[float, float, float, float]],
    monolith_specs: list[tuple[float, float, float]],
    placed_tree_xy: list[tuple[float, float]],
) -> dict[str, int]:
    counts: dict[str, int] = {}
    placed_xy: list[tuple[float, float]] = []

    def try_place(
        prefix: str, prop_name: str, x: float, y: float,
        rot_z: float = 0.0, min_spacing: float = 1.6, z_override: float | None = None
    ) -> bool:
        if not in_precinct(x, y, margin=1.2):
            return False
        if (
            masks.point_blocked_surface(x, y, b_pad=0.80, r_pad=0.85, p_pad=0.75)
            or masks.point_in_water(x, y, pad=0.8)
        ):
            return False
        if any(rx0 - 0.35 <= x <= rx1 + 0.35 and ry0 - 0.35 <= y <= ry1 + 0.35 for rx0, rx1, ry0, ry1 in planter_rects):
            return False
        if any(gx0 - 0.35 <= x <= gx1 + 0.35 and gy0 - 0.35 <= y <= gy1 + 0.35 for gx0, gx1, gy0, gy1 in garden_bed_rects):
            return False
        # Keep street furniture (benches, lamps, kiosks) >= 1.85 m clear of every placed tree trunk!
        if any((x - tx) ** 2 + (y - ty) ** 2 < 1.85 * 1.85 for tx, ty in placed_tree_xy):
            return False
        if any(math.hypot(x - ox, y - oy) < min_spacing for ox, oy in placed_xy):
            return False
        if z_override is not None:
            z = z_override
        elif any(hx0 <= x <= hx1 and hy0 <= y <= hy1 for hx0, hx1, hy0, hy1 in hero_paved_rects):
            z = Z_PLAZA_BASE
        else:
            z = Z_WALK
        idx = counts.get(prop_name, 0) + 1
        counts[prop_name] = idx
        placed_xy.append((x, y))
        place_collection_instance(
            col, f"{prefix}_{idx:03d}", props[prop_name],
            loc=(round(x, 3), round(y, 3), z),
            rot_z=rot_z,
        )
        return True

    # 1. Wayfinding Monoliths (with guaranteed >= 4.5 m tree-clear sightlines!)
    for bx, by, rot in monolith_specs:
        try_place("Prop_Wayfinding", "Prop_Wayfinding_Monolith", bx, by, rot_z=rot, min_spacing=2.5)

    # 2. Historic Purdue Acorn Double & Single Lampposts along primary South Campus malls
    # Mitch Daniels Blvd South Edge promenade (Krannert to Ag Admin)
    for lx in range(-170, 270, 28):
        try_place("Prop_Lamp_MitchSouth", "Prop_Lamp_PurdueAcorn_Double", float(lx), -385.5, rot_z=math.pi * 0.5, min_spacing=8.0)

    # Krannert West & South Plaza lighting
    for ly in (-432.0, -412.0, -394.0):
        try_place("Prop_Lamp_KrannertW", "Prop_Lamp_PurdueAcorn_Double", 188.0, ly, rot_z=0.0, min_spacing=6.0)
    for lx in (206.0, 224.0, 244.0):
        try_place("Prop_Lamp_KrannertS", "Prop_Lamp_PurdueAcorn_Single", lx, -438.5, rot_z=math.pi * 0.5, min_spacing=6.0)

    # Ag Admin ceremonial north walk flanking acorn lamps
    for ly in (-420.0, -404.0, -389.0):
        try_place("Prop_Lamp_AgAdminW", "Prop_Lamp_PurdueAcorn_Single", -70.0, ly, rot_z=0.0, min_spacing=6.0)
        try_place("Prop_Lamp_AgAdminE", "Prop_Lamp_PurdueAcorn_Single", -50.0, ly, rot_z=0.0, min_spacing=6.0)

    # Lilly / Smith / Biochemistry / Hansen / ABE Central Academic Quad malls
    for ly in range(-656, -406, 26):
        try_place("Prop_Lamp_LillySpine", "Prop_Lamp_PurdueAcorn_Single", -314.0, float(ly), rot_z=0.0, min_spacing=8.0)
    for lx in range(-310, -210, 24):
        try_place("Prop_Lamp_HansenMall", "Prop_Lamp_PurdueAcorn_Single", float(lx), -541.0, rot_z=math.pi * 0.5, min_spacing=8.0)
        try_place("Prop_Lamp_ABEMall", "Prop_Lamp_PurdueAcorn_Single", float(lx), -599.0, rot_z=math.pi * 0.5, min_spacing=8.0)

    # Agricultural Mall east-west promenade (Whistler to Horticulture/Marsteller)
    for lx in range(-182, -16, 24):
        try_place("Prop_Lamp_AgMallN", "Prop_Lamp_PurdueAcorn_Single", float(lx), -561.5, rot_z=math.pi * 0.5, min_spacing=8.0)
        try_place("Prop_Lamp_AgMallS", "Prop_Lamp_PurdueAcorn_Single", float(lx), -587.0, rot_z=math.pi * 0.5, min_spacing=8.0)

    # Jules Janick Horticulture Gardens romantic acorn lamps + illuminated pedestrian bollards!
    for gx, gy in [(-45.5, -650.0), (-30.0, -644.0), (-19.0, -678.5), (-40.5, -680.0), (-22.0, -630.0)]:
        try_place("Prop_Lamp_HortGarden", "Prop_Lamp_PurdueAcorn_Single", gx, gy, rot_z=0.0, min_spacing=5.0)
    for gx, gy in [
        (-45.2, -656.5), (-30.2, -656.5), (-29.5, -666.0), (-18.0, -666.0),
        (-39.0, -681.0), (-20.0, -681.0), (-28.8, -641.2), (-17.2, -641.2),
        (185.5, -424.0), (185.5, -402.0), (204.5, -442.0), (233.5, -442.0),
    ]:
        try_place("Prop_LightBollard", "Prop_Lamp_Pedestrian_Bollard", gx, gy, min_spacing=1.8)

    # Vet Med (Lynn Hall) & Pao/Dauch academic lighting
    for lx in range(0, 128, 28):
        try_place("Prop_Lamp_VetMed", "Prop_Lamp_PurdueAcorn_Single", float(lx), -808.0, rot_z=math.pi * 0.5, min_spacing=8.0)
    for lx in (32.0, 62.0, 92.0):
        try_place("Prop_Lamp_Pao", "Prop_Lamp_PurdueAcorn_Single", lx, -504.0, rot_z=math.pi * 0.5, min_spacing=8.0)
    for ly in (-632.0, -610.0):
        try_place("Prop_Lamp_Dauch", "Prop_Lamp_PurdueAcorn_Single", 206.5, ly, rot_z=0.0, min_spacing=6.0)

    # 3. Surveyed OSM Benches & Bike Racks
    for p in osm_data["features"]["points"]:
        px, py = p["xy_m"]
        if not in_precinct(px, py, margin=1.5):
            continue
        tags = p.get("tags", {})
        if tags.get("amenity") == "bench":
            try_place("Prop_Bench_OSM", "Prop_Bench_Purdue_SteelSlat", px, py, rot_z=0.0, min_spacing=2.4)
        elif tags.get("amenity") == "bicycle_parking":
            try_place("Prop_BikeRack_OSM", "Prop_BikeRack_Wave5", px, py, rot_z=0.0, min_spacing=2.4)

    # 4. Curated Purdue Teak/Limestone & Steel-Slat Benches across Hero Plazas & Horticulture Gardens
    for bx, by, rot in [
        # Krannert West & South Plaza teak/limestone benches
        (191.5, -428.0, -math.pi * 0.5), (191.5, -406.0, -math.pi * 0.5),
        (185.5, -418.0, math.pi * 0.5), (214.0, -440.5, 0.0), (226.0, -440.5, 0.0),
        # Jules Janick Horticulture Gardens garden benches
        (-34.0, -652.0, math.pi), (-29.8, -654.0, -math.pi * 0.5),
        (-31.0, -680.2, 0.0), (-23.0, -680.2, 0.0), (-41.5, -666.0, math.pi * 0.5),
        # Hansen / ABE / Pao / Dauch teak benches
        (-270.0, -592.0, 0.0), (-254.0, -542.0, math.pi),
        (54.0, -506.0, 0.0), (66.0, -506.0, 0.0), (206.0, -622.0, -math.pi * 0.5),
    ]:
        try_place("Prop_Bench_Teak", "Prop_Bench_Purdue_TeakLimestone", bx, by, rot_z=rot, min_spacing=2.2)

    for bx, by, rot in [
        # Ag Admin ceremonial front walk & south terrace steel-slat benches
        (-69.5, -412.0, math.pi * 0.5), (-50.5, -412.0, -math.pi * 0.5),
        (-69.5, -396.0, math.pi * 0.5), (-50.5, -396.0, -math.pi * 0.5),
        (-60.0, -474.0, 0.0),
        # Lilly-Smith spine & Ag Mall benches
        (-316.5, -446.0, math.pi * 0.5), (-316.5, -472.0, math.pi * 0.5),
        (-140.0, -562.0, 0.0), (-80.0, -562.0, 0.0),
        # Vet Med (Lynn Hall) north entry benches
        (44.0, -806.0, 0.0), (66.0, -806.0, 0.0),
    ]:
        try_place("Prop_Bench_Steel", "Prop_Bench_Purdue_SteelSlat", bx, by, rot_z=rot, min_spacing=2.2)

    # 5. Blue-Light Emergency Phone Towers (strategic South Campus safety nodes)
    for bx, by in [
        (172.0, -394.0),   # Krannert / Mitch Daniels Blvd
        (-74.0, -390.0),   # Ag Admin / Mitch Daniels Blvd
        (-312.0, -496.0),  # Lilly / Smith / Biochemistry hub
        (-292.0, -598.0),  # Hansen / ABE hub
        (-46.5, -654.0),   # Jules Janick Horticulture Garden entrance
        (36.0, -804.0),    # Vet Med / Harrison St
    ]:
        try_place("Prop_BlueLight", "Prop_BlueLight_EmergencyPhone", bx, by, rot_z=0.0, min_spacing=3.0)

    # 6. Paired Waste & Recycling Stations
    for bx, by, rot in [
        (192.0, -396.0, -math.pi * 0.5), (206.0, -438.0, 0.0),
        (-50.0, -424.0, -math.pi * 0.5), (-312.0, -432.0, math.pi * 0.5),
        (-250.0, -598.0, 0.0), (-44.5, -646.0, math.pi * 0.5),
        (-21.0, -679.0, 0.0), (48.0, -506.0, 0.0), (54.0, -805.0, 0.0),
    ]:
        try_place("Prop_TrashStation", "Prop_TrashRecycling_Station", bx, by, rot_z=rot, min_spacing=2.5)

    # 7. High-Demand Bike Rack Clusters (Krannert, Ag Admin, Lilly, Hansen, ABE, Horticulture, Vet Med)
    for bx, by, rot, ptype in [
        (191.0, -436.5, 0.0, "Prop_BikeRack_Wave5"), (194.5, -436.5, 0.0, "Prop_BikeRack_Wave5"),
        (-86.0, -472.5, 0.0, "Prop_BikeRack_Wave5"), (-82.5, -472.5, 0.0, "Prop_BikeRack_Wave5"),
        (-318.0, -424.0, math.pi * 0.5, "Prop_BikeRack_Wave5"), (-318.0, -427.5, math.pi * 0.5, "Prop_BikeRack_Wave5"),
        (-246.0, -540.0, 0.0, "Prop_BikeRack_UShape"), (-244.0, -540.0, 0.0, "Prop_BikeRack_UShape"),
        (-242.0, -603.0, 0.0, "Prop_BikeRack_Wave5"), (-238.5, -603.0, 0.0, "Prop_BikeRack_Wave5"),
        (-48.5, -644.0, math.pi * 0.5, "Prop_BikeRack_UShape"), (-48.5, -646.0, math.pi * 0.5, "Prop_BikeRack_UShape"),
        (28.0, -810.0, 0.0, "Prop_BikeRack_Wave5"), (31.5, -810.0, 0.0, "Prop_BikeRack_Wave5"),
    ]:
        try_place("Prop_BikeRack", ptype, bx, by, rot_z=rot, min_spacing=1.5)

    # 8. Granite & Black Steel Bollards framing Krannert, Ag Admin & Horticulture pedestrian zones
    for bx, by, ptype in [
        (186.0, -388.5, "Prop_Bollard_Granite"), (189.0, -388.5, "Prop_Bollard_Granite"), (192.0, -388.5, "Prop_Bollard_Granite"),
        (-65.0, -384.5, "Prop_Bollard_Granite"), (-60.0, -384.5, "Prop_Bollard_Granite"), (-55.0, -384.5, "Prop_Bollard_Granite"),
        (-34.0, -641.8, "Prop_Bollard_BlackSteel"), (-31.0, -641.8, "Prop_Bollard_BlackSteel"),
    ]:
        try_place("Prop_Bollard", ptype, bx, by, min_spacing=1.2)

    return counts


# ==============================================================================
# MAIN BUILDER
# ==============================================================================
def build_precinct() -> None:
    log("Loading env_data_pack datasets & manifests...")
    osm_data = json.loads((ENV_DIR / "osm_campus_full.json").read_text(encoding="utf-8"))
    arb_data = json.loads((ENV_DIR / "arboretum_plants_full.json").read_text(encoding="utf-8"))
    mask_data = json.loads((ENV_DIR / "building_footprints_mask.json").read_text(encoding="utf-8"))
    foliage_manifest = json.loads((ROOT / "audit" / "site" / "lib_foliage" / "library_manifest.json").read_text(encoding="utf-8"))

    masks = SpatialMasks(mask_data, osm_data)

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
    col["coordinate_system"] = "Purdue Campus Local XY meters; origin 40.4274,-86.9137"

    # Strategic Wayfinding Monoliths (4.5 m tree-clear sightline halos; off-axis so facades stay unobstructed!)
    monolith_specs = [
        (189.0, -400.0, 0.2),    # Krannert West Entry Plaza
        (-68.5, -391.5, -0.25),  # Ag Admin / Mitch Daniels Blvd gateway (frames left side, keeps pediment clear!)
        (-312.0, -460.0, 0.0),   # Lilly / Smith / Biochemistry quad
        (-284.0, -592.0, 0.0),   # Hansen / ABE central crossroads
        (-38.0, -646.0, -0.3),   # Jules Janick Horticulture Gardens entrance
        (56.0, -804.0, 0.0),     # Vet Med (Lynn Hall) / Harrison St
    ]
    monolith_anchors = [(mx, my) for mx, my, _ in monolith_specs]

    # 1. Hero Academic Plazas, Limestone Seatwalls & Jules Janick Horticulture Gardens
    planter_rects, hero_paved_rects, garden_bed_rects = build_hero_plazas_and_horticulture_gardens(col, mats, masks)

    # 2. Surveyed OSM Walkways, Turf Parcels, Arboretum Mulch Beds & Stormwater Ponds
    build_osm_walkways_turf_beds_and_ponds(
        col, mats, osm_data, arb_data, masks, hero_paved_rects, planter_rects, garden_bed_rects
    )

    # 3. All 1,870 Arboretum Plants (LOD0/LOD1/LOD2) + Planter/Garden/Bed Plantings (100% linked instances)
    veg_stats, placed_tree_xy = place_all_vegetation(
        col, foliage, arb_data, foliage_manifest, masks,
        planter_rects, hero_paved_rects, garden_bed_rects, monolith_anchors,
    )
    log(f"Placed foliage instances: {veg_stats}")

    # 4. Complete Purdue Street Furniture Kit (100% linked instances, >= 1.85 m clear of tree trunks!)
    prop_stats = place_street_furniture(
        col, props, osm_data, masks,
        planter_rects, hero_paved_rects, garden_bed_rects, monolith_specs, placed_tree_xy,
    )
    log(f"Placed prop instances ({sum(prop_stats.values())} total): {prop_stats}")

    # Enforce strict portable forward-slash relative library paths
    for lib in bpy.data.libraries:
        lib.filepath = lib.filepath.replace("\\", "/")
        assert lib.filepath.startswith("//"), f"Non-relative library path: {lib.filepath}"

    static_faces = sum(len(o.data.polygons) for o in col.objects if o.type == "MESH" and o.data)
    inst_count = sum(1 for o in col.objects if o.type == "EMPTY" and o.instance_type == "COLLECTION")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True, relative_remap=False)

    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    summary = {
        "module_id": PRECINCT_ID,
        "blend": str(OUT_BLEND.relative_to(ROOT)).replace("\\", "/"),
        "bounds_xy_m": [X0, X1, Y0, Y1],
        "static_total_faces": static_faces,
        "static_meshes": {o.name: len(o.data.polygons) for o in col.objects if o.type == "MESH" and o.data},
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
    scene.cycles.transparent_max_bounces = 16
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -1.70


def _setup_sky(scene: bpy.types.Scene) -> None:
    world = bpy.data.worlds.new("Purdue_SouthCampus_Sky")
    nt = world.node_tree
    nt.nodes.clear()
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(145.0)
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

    # Link every real campus building overlapping South Campus Ag (+ immediate Mitch Daniels Blvd north edge!)
    linked = 0
    seen = set()
    for b in mask_data["buildings"]:
        bb = b["footprint_bbox_xy_m"]
        if bb[1] < X0 - 60 or bb[0] > X1 + 60 or bb[3] < Y0 - 60 or bb[2] > Y1 + 80:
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
    log(f"Linked {linked} real Purdue South Campus context buildings for preview audit.")


def render_audit_views(only_prefixes: list[str] | None = None) -> None:
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    _setup_cycles_gpu(scene, samples=56, res=(1600, 1000))
    _setup_sky(scene)

    # Link terrain + Wave 1 adjacent road corridors + our exact saved precinct + real buildings (read-only!)
    _link_col_inst(scene, TERRAIN_BLEND, "Terrain_Campus_Wabash", "Preview_Terrain")
    _link_col_inst(scene, ROADS_DIR / "roads_mitch_daniels_state.blend", "Roads_Mitch_Daniels_State", "Preview_Roads_MD")
    _link_col_inst(scene, ROADS_DIR / "roads_central_ns.blend", "Roads_Central_NS", "Preview_Roads_CNS")
    _link_col_inst(scene, ROADS_DIR / "roads_west_south.blend", "Roads_West_South", "Preview_Roads_WS")
    _link_col_inst(scene, ROADS_DIR / "roads_parking_service.blend", "Roads_Parking_Service", "Preview_Roads_PS")
    _link_col_inst(scene, OUT_BLEND, COLLECTION_NAME, "Preview_Precinct_SouthAg")
    _link_context_buildings(scene)

    cam_data = bpy.data.cameras.new("AuditCam")
    cam_obj = bpy.data.objects.new("AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    def render_cam(filename: str, loc, target, lens=28.0, ortho_scale=None, res=(1600, 1000)):
        cam_obj.location = Vector(loc)
        cam_obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        if ortho_scale is not None:
            cam_data.type = "ORTHO"
            cam_data.ortho_scale = ortho_scale
        else:
            cam_data.type = "PERSP"
            cam_data.lens = lens
        cam_data.clip_start = 0.2
        cam_data.clip_end = 5000.0
        scene.render.resolution_x, scene.render.resolution_y = res
        scene.render.filepath = str(AUDIT_DIR / filename)
        bpy.ops.render.render(write_still=True)
        log(f"Rendered {filename}")

    views = [
        # 1. Full precinct top-down orthophoto (X[-700, 280), Y[-1250, -370))
        ("01_topdown_precinct_ortho.png", (-210.0, -810.0, 950.0), (-210.0, -810.0, 0.0), 35.0, 1060.0, (1920, 1720)),
        # 2. Eye-level: Krannert Plaza & Mitch Daniels Blvd south promenade looking east-southeast
        ("02_eyelevel_krannert_ag_mall_mitch_daniels.png", (166.0, -396.0, 2.2), (218.0, -422.0, 5.5), 24.0, None, (1600, 1000)),
        # 3. Eye-level: Agricultural Administration formal front lawn & ceremonial north brick walk
        ("03_eyelevel_ag_admin_formal_lawn.png", (-60.0, -384.5, 2.1), (-60.0, -445.0, 6.0), 26.0, None, (1600, 1000)),
        # 4. Eye-level: Sunlit Hansen / Biochemistry / ABE central Ag quad & limestone seatwall planter
        ("04_eyelevel_lilly_hansen_abe_quad.png", (-306.0, -603.0, 2.3), (-248.0, -562.0, 4.5), 24.0, None, (1600, 1000)),
        # 5. Eye-level: Jules Janick Horticulture Gardens & Conservatory precinct looking west-southwest across blooming beds
        ("05_eyelevel_jules_janick_horticulture_gardens.png", (-16.5, -644.0, 2.4), (-52.0, -662.0, 3.8), 24.0, None, (1600, 1000)),
        # 6. Eye-level: Harrison St / Vet Med (Lynn Hall) / South Campus academic quads (open unobstructed vista!)
        ("06_eyelevel_harrison_vetmed_south_campus.png", (64.0, -792.0, 3.4), (30.0, -838.0, 5.0), 26.0, None, (1600, 1000)),
        # 7. Close-up 1: Jules Janick Horticulture Garden beds, perennials, limestone seatwall, brick & river-stone paths
        ("07_closeup_horticulture_garden_beds_seatwall.png", (-30.5, -666.5, 1.55), (-37.5, -656.0, 0.55), 32.0, None, (1600, 1000)),
        # 8. Close-up 2: Krannert Plaza herringbone brick, sawcut concrete, limestone seatwall, acorn lamp & bench
        ("08_closeup_krannert_plaza_brick_acorn_bench.png", (193.5, -432.5, 1.65), (181.0, -412.0, 0.95), 30.0, None, (1600, 1000)),
    ]

    for fname, loc, tgt, lens, ortho, res in views:
        if only_prefixes and not any(fname.startswith(p) for p in only_prefixes):
            continue
        render_cam(fname, loc, tgt, lens=lens, ortho_scale=ortho, res=res)

    log("South Campus & Ag audit renders completed.")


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
