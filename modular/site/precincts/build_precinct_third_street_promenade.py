#!/usr/bin/env python3
"""Build Wave 2 Tier 1 Hero Precinct #4:
   modular/site/precincts/precinct_third_street_promenade.blend

Exact non-overlapping bounds: X in [-700.0, -160.0), Y in [-130.0, 90.0)
Exported collection: Precinct_Third_Street_Promenade

Ground-truth architectural & landscape program (street_view_pavement_audit.md §3
+ research/campus_environment/README.md):
  1. Third Street Student Success Corridor (Martin Jischke Dr X=-700 east to University St & X=-160 seam):
     - Central 22-ft (6.70 m) dedicated asphalt cycle track & emergency vehicle way
       (Mat_Asphalt_CycleTrack_Smooth, Z=+0.025 m) with crisp white thermoplastic boundary stripes,
       dashed center cycle divider, gold/black accents, and prominent UV-mapped Purdue surface branding
       decals (Motion "P", Boilermaker Special, Bell Tower, "Every Giant Leap" typography)
     - Flanking 12-ft (3.66 m) broom-finished architectural concrete promenades (Z=+0.030 m)
       framed by 2-ft (0.65 m) Purdue red clay brick Flemish-bond & soldier-border bands (Z=+0.032 m)
     - Parallel 6-10 ft (1.8-3.0 m) sunken stormwater bioretention bioswales framed by 6-inch
       concrete curbs (+0.150 m) & tiered Indiana Bedford limestone seatwalls (+0.510 m),
       with continuous flush concrete collar aprons (zero green subgrade slivers!) and dense
       ornamental grass / native perennial / fern plantings (>=0.65 m clear of seatwalls!)
  2. Iconic Building Entry Plazas & Surrounding Quads:
     - Krach Leadership Center, Winifred Parker, Windsor Halls, Honors College North, Black Cultural Center,
       Bechtel Innovation Design Center, Marc & Sharon Hagle Hall, Lawson Hall, University St Parking Garage,
       Armory, and Felix Haas Hall forecourts, plus seamless X=-160 seam into precinct_centennial_walc
  3. Full Surveyed OSM Walkways (228 ways), Turf Parcels (98 parcels) & Arboretum Mass-Planting Mulch Beds (241):
     - Clipped strictly to [-700, -160) x [-130, 90), excluded cleanly from buildings, Wave 1 roads,
       hero promenade & sunken bioswales (zero walks slicing through rain gardens!)
  4. 100% Linked Arboretum Foliage (LOD0 hero corridor, LOD1 outer blocks; Tree_Grate_CastIron on paved
     zones only, Tree_MulchRing in turf; >=1.75 m building clearance; zero orphan shrubs on bare paving)
     and 100% Linked Purdue Street Furniture (acorn lamps, bollards, teak & steel benches, high-density
     bike racks, Code Blue towers, waste/recycling stations, unobstructed wayfinding monoliths).

Usage (from repo root via WSL):
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
      --background --factory-startup \
      --python modular/site/precincts/build_precinct_third_street_promenade.py < /dev/null
"""
from __future__ import annotations

import json
import math
import time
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
ENV_DIR = ROOT / "research" / "campus_environment"
CURBS_DIR = ENV_DIR / "curbs"
MAT_LIB = ROOT / "modular" / "site" / "libraries" / "campus_materials_library.blend"
FOLIAGE_LIB = ROOT / "modular" / "site" / "libraries" / "campus_foliage_library.blend"
PROPS_LIB = ROOT / "modular" / "site" / "libraries" / "campus_props_library.blend"
OUT_BLEND = ROOT / "modular" / "site" / "precincts" / "precinct_third_street_promenade.blend"

PRECINCT_ID = "precinct_third_street_promenade"
COLLECTION_NAME = "Precinct_Third_Street_Promenade"
X0, X1, Y0, Y1 = -700.0, -160.0, -130.0, 90.0

# Strict Section 3.2 Z-stack (above Z=-0.020 m terrain subgrade)
Z_SUBGRADE_EMBED = -0.025
Z_BUILDING_APRON = 0.004   # Flush architectural concrete drip-line/recessed-entry sub-apron (role='subgrade', <=+0.008 m)
Z_BIOSWALE_BED = 0.008
Z_LAWN = 0.015
Z_MULCH_BED = 0.022
Z_PLAZA_BASE = 0.0290
Z_WALK = 0.0295
Z_CYCLE_TRACK = 0.0305
Z_BRICK_BAND = 0.0315
Z_PAINT = 0.0325
Z_DECAL = 0.0338
Z_CURB = 0.150
Z_SEATWALL_TOP = 0.510


# ==============================================================================
# 1. THIRD STREET SURVEYED CENTERLINE SPLINE (FROM OSM WAY 888273588)
# ==============================================================================

# West-to-East control knots for Third Street Promenade centerline Y_c(x):
# Matches surveyed OSM way 888273588 while staying strictly centered between
# Krach/Windsor, Winifred Parker/Honors, BCC/Honors, Bechtel/Hagle, house_301934833/PGU, Lawson/PGU!
THIRD_ST_KNOTS: list[tuple[float, float]] = [
    (-700.0, -8.1),
    (-676.0, -8.4),
    (-640.0, -8.8),
    (-605.0, -7.8),
    (-560.0, -8.2),
    (-510.0, -10.5),
    (-474.0, -12.0),
    (-462.3, -12.6),  # Russell St intersection
    (-448.0, -12.8),
    (-415.0, -12.8),  # Between Bechtel (-2.9) and Hagle (-22.7) -> exact midpoint -12.8!
    (-385.0, -13.6),
    (-358.3, -14.2),  # Waldron St pedestrian node
    (-330.0, -16.4),  # Between house_301934833 (-8.1) and PGU (-24.8) -> exact midpoint -16.45!
    (-298.0, -15.6),  # Lawson (+1.5) and PGU (-24.8)
    (-262.0, -15.0),
    (-252.1, -14.6),  # University St intersection
    (-240.0, -14.5),
    (-200.0, -11.5),
    (-160.0, -6.5),   # Exact match to precinct_centennial_walc Third St Gateway Concourse!
]


def third_st_y(x: float) -> float:
    """Linearly interpolate surveyed Third Street centerline Y at campus X."""
    if x <= THIRD_ST_KNOTS[0][0]:
        return THIRD_ST_KNOTS[0][1]
    if x >= THIRD_ST_KNOTS[-1][0]:
        return THIRD_ST_KNOTS[-1][1]
    for i in range(len(THIRD_ST_KNOTS) - 1):
        x0, y0 = THIRD_ST_KNOTS[i]
        x1, y1 = THIRD_ST_KNOTS[i + 1]
        if x0 <= x <= x1:
            t = (x - x0) / max(1e-6, x1 - x0)
            return y0 + t * (y1 - y0)
    return -10.0


def third_st_frame(x: float) -> tuple[float, tuple[float, float], tuple[float, float]]:
    """Return (yc, unit_tangent_east (tx, ty), unit_north_normal (nx, ny)) at x."""
    eps = 0.5
    ya = third_st_y(x - eps)
    yb = third_st_y(x + eps)
    yc = third_st_y(x)
    dx, dy = 2.0 * eps, yb - ya
    L = math.hypot(dx, dy)
    tx, ty = dx / L, dy / L
    # Left of East (+X) is North (+Y): (-ty, tx)
    return yc, (tx, ty), (-ty, tx)


# ==============================================================================
# 2. 2D GEOMETRY & SPATIAL MASKS (BUILDINGS + WAVE 1 ROADS)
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


def clip_segment_box(a: tuple[float, float], b: tuple[float, float], bx0: float, bx1: float, by0: float, by1: float):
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


def clip_polygon_box(poly: list[list[float]], bx0: float, bx1: float, by0: float, by1: float) -> list[tuple[float, float]]:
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


class SpatialMasks:
    """Fast 2D spatial mask over buildings, Wave 1 roads/curbs, and surface parking lots."""

    def __init__(self, mask_data: dict[str, Any], osm_data: dict[str, Any]):
        self.buildings: list[dict[str, Any]] = []
        for b in mask_data["buildings"]:
            bb = b["footprint_bbox_xy_m"]
            if bb[1] >= X0 - 15 and bb[0] <= X1 + 15 and bb[3] >= Y0 - 15 and bb[2] <= Y1 + 15:
                self.buildings.append(b)

        # Road exclusion corridors (matching Wave 1 roads_central_ns, roads_west_south, roads_stadium_northwestern, roads_parking_service)
        self.road_polylines: list[tuple[list[list[float]], float]] = []
        for r in osm_data["features"]["roads"]:
            bb = r["bbox_xy_m"]
            if bb[1] < X0 - 15 or bb[0] > X1 + 15 or bb[3] < Y0 - 15 or bb[2] > Y1 + 15:
                continue
            hw = r["tags"].get("highway", "service")
            name = (r["tags"].get("name") or "").lower()
            if "jischke" in name:
                half_w = 6.2
            elif "university" in name or "russell" in name:
                half_w = 5.4
            elif "waldron" in name:
                half_w = 4.9
            elif "3rd" in name or "third" in name:
                half_w = 5.2
            elif "2nd" in name:
                half_w = 4.2
            elif hw in ("primary", "secondary", "tertiary"):
                half_w = 5.5
            elif hw in ("unclassified", "residential"):
                half_w = 4.4
            else:
                half_w = 2.7
            self.road_polylines.append((r["xy_m"], half_w))

        # Surface parking polygons from roads_parking_service (never overlap active surface lots!)
        self.parking_polys: list[tuple[list[float], list[list[float]]]] = []
        for pk in osm_data["features"].get("parking", []):
            if not pk.get("is_closed") or len(pk.get("xy_m", [])) < 4:
                continue
            bb = pk["bbox_xy_m"]
            if bb[1] < X0 - 5 or bb[0] > X1 + 5 or bb[3] < Y0 - 5 or bb[2] > Y1 + 5:
                continue
            # Exclude parking structures (buildings) — keep only surface lots
            if pk["tags"].get("parking") in ("multi-storey", "underground", "rooftop"):
                continue
            self.parking_polys.append((bb, pk["xy_m"][:-1]))

        # Load Wave 1 exported curb lines for diagnostics & curb-edge proximity
        self.curb_count = 0
        for fname in ("roads_central_ns_curbs.json", "roads_west_south_curbs.json",
                      "roads_stadium_northwestern_curbs.json", "roads_parking_service_curbs.json"):
            p = CURBS_DIR / fname
            if p.is_file():
                cd = json.loads(p.read_text(encoding="utf-8"))
                self.curb_count += len(cd.get("curb_segments") or cd.get("curbs") or [])

        log(f"Loaded {len(self.buildings)} local buildings, {len(self.road_polylines)} roads, {len(self.parking_polys)} surface lots, {self.curb_count} Wave-1 curbs.")

    def building_dist(self, x: float, y: float) -> tuple[bool, float, str | None]:
        min_d = 999.0
        nearest = None
        for b in self.buildings:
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
        for pts, hw in self.road_polylines:
            if point_to_polyline_dist(x, y, pts) <= hw + extra_pad:
                return True
        return False

    def point_in_parking(self, x: float, y: float) -> bool:
        for bb, poly in self.parking_polys:
            if bb[0] <= x <= bb[1] and bb[2] <= y <= bb[3]:
                if point_in_poly(x, y, poly):
                    return True
        return False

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
        for step in (0.4, 0.8, 1.2, 1.6, 2.0, 2.5, 3.0, 3.5):
            nx, ny = x + ux * step, y + uy * step
            if not in_precinct(nx, ny, margin=1.0):
                continue
            ins2, d2, _ = self.building_dist(nx, ny)
            if not ins2 and d2 >= req_clearance and not self.point_in_road(nx, ny, 0.6):
                return (nx, ny)
        return None


# ==============================================================================
# 3. LIBRARY LINKING (100% PORTABLE //../libraries/... RELATIVE LINKS)
# ==============================================================================

def link_libraries():
    req_mats = [
        "Mat_Asphalt_CycleTrack_Smooth",
        "Mat_Paint_White_Thermoplastic",
        "Mat_ThirdSt_MotionP",
        "Mat_ThirdSt_BoilermakerSpecial",
        "Mat_ThirdSt_BellTower",
        "Mat_ThirdSt_GiantLeapsText",
        "Mat_ThirdSt_GoldStripe",
        "Mat_ThirdSt_BlackAccent",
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
    ]
    with bpy.data.libraries.load(str(MAT_LIB), link=True, relative=True) as (src, dst):
        missing = [m for m in req_mats if m not in src.materials]
        if missing:
            raise RuntimeError(f"Missing materials: {missing}")
        dst.materials = req_mats
    mats = {m.name: m for m in dst.materials}

    req_foliage = [
        "Tree_Oak_Red_A_LOD0", "Tree_Oak_Red_B_LOD0", "Tree_Oak_Red_A_LOD1", "Tree_Oak_Red_B_LOD1",
        "Tree_Maple_Sugar_A_LOD0", "Tree_Maple_Sugar_B_LOD0", "Tree_Maple_Sugar_A_LOD1", "Tree_Maple_Sugar_B_LOD1",
        "Tree_Sycamore_LOD0", "Tree_Sycamore_LOD1",
        "Tree_Elm_LOD0", "Tree_Elm_LOD1",
        "Tree_HoneyLocust_A_LOD0", "Tree_HoneyLocust_B_LOD0", "Tree_HoneyLocust_A_LOD1", "Tree_HoneyLocust_B_LOD1",
        "Tree_Ginkgo_LOD0", "Tree_Ginkgo_LOD1",
        "Tree_Crabapple_LOD0", "Tree_Crabapple_LOD1",
        "Tree_Redbud_LOD0", "Tree_Redbud_LOD1",
        "Tree_Serviceberry_LOD0", "Tree_Serviceberry_LOD1",
        "Tree_Pine_White_LOD0", "Tree_Pine_White_LOD1",
        "Tree_Spruce_Norway_LOD0", "Tree_Spruce_Norway_LOD1",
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
# 4. BMESH HARDSCAPE PRIMITIVES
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


def add_quad_xy(bm: bmesh.types.BMesh, p0, p1, p2, p3, z: float, mat_idx: int) -> bmesh.types.BMFace | None:
    verts = [bm.verts.new((p[0], p[1], z)) for p in (p0, p1, p2, p3)]
    try:
        f = bm.faces.new(verts)
        f.material_index = mat_idx
        if f.normal.z < -0.5:
            f.normal_flip()
        return f
    except ValueError:
        return None


def add_box(bm: bmesh.types.BMesh, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, mat_side: int, mat_top: int | None = None) -> None:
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


def add_uv_decal_card(
    bm: bmesh.types.BMesh,
    uv_layer,
    center_xy: tuple[float, float],
    dir_east: tuple[float, float],
    width_along_x: float,
    height_across_y: float,
    z: float,
    mat_idx: int,
) -> None:
    """Place a flush UV-mapped Third Street Purdue branding decal oriented cleanly along the cycle track."""
    tx, ty = dir_east
    nx, ny = -ty, tx  # North (+V)
    hw, hh = width_along_x * 0.5, height_across_y * 0.5
    cx, cy = center_xy
    # Corners in CCW order: SW (0,0), SE (1,0), NE (1,1), NW (0,1)
    pts = [
        (cx - tx * hw - nx * hh, cy - ty * hw - ny * hh, z),
        (cx + tx * hw - nx * hh, cy + ty * hw - ny * hh, z),
        (cx + tx * hw + nx * hh, cy + ty * hw + ny * hh, z),
        (cx - tx * hw + nx * hh, cy - ty * hw + ny * hh, z),
    ]
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    verts = [bm.verts.new(p) for p in pts]
    try:
        f = bm.faces.new(verts)
        f.material_index = mat_idx
        for lp, uv in zip(f.loops, uvs):
            lp[uv_layer].uv = uv
    except ValueError:
        pass


def add_clipped_grid_patch(
    bm: bmesh.types.BMesh,
    gx0: float,
    gx1: float,
    gy0: float,
    gy1: float,
    cell: float,
    z: float,
    mat_idx: int,
    masks: SpatialMasks,
    exclude_rects: list[tuple[float, float, float, float]] | None = None,
    building_pad: float = 0.08,
    exclude_cycle_track: bool = True,
) -> None:
    gx0 = max(X0, gx0)
    gx1 = min(X1 - 0.03, gx1)
    gy0 = max(Y0, gy0)
    gy1 = min(Y1 - 0.03, gy1)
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
            if masks.point_in_any_building(mx, my, pad=building_pad) or masks.point_in_road(mx, my, 0.25):
                continue
            if masks.point_in_parking(mx, my):
                continue
            if exclude_cycle_track and ((-697.0 <= mx <= -467.5) or (-457.4 <= mx <= -257.1)):
                if abs(my - third_st_y(mx)) < 3.45:
                    continue
            if any(rx0 <= mx <= rx1 and ry0 <= my <= ry1 for rx0, rx1, ry0, ry1 in ex):
                continue
            bad = False
            for px, py in ((cx0 + 0.04, cy0 + 0.04), (cx1 - 0.04, cy0 + 0.04), (cx1 - 0.04, cy1 - 0.04), (cx0 + 0.04, cy1 - 0.04)):
                if masks.point_in_any_building(px, py, pad=0.0):
                    bad = True
                    break
            if bad:
                continue
            add_rect_quad(bm, cx0, cx1, cy0, cy1, z, mat_idx)


def build_bioswale_seatwall_box(
    bm: bmesh.types.BMesh,
    rx0: float,
    rx1: float,
    ry0: float,
    ry1: float,
    wall_w: float,
    mat_concrete: int,
    mat_veneer: int,
    mat_coping: int,
    mat_mulch: int,
    mat_soil: int,
    mat_gravel: int,
    mat_curb: int,
    seatwall_sides: set[str],
) -> None:
    """Build a signature Third Street Promenade sunken bioretention bioswale:
    recessed damp soil + dark mulch + river-stone infiltration channel, 6-inch concrete retaining
    curbs embedded to -0.025 m, flush 1.0 m concrete collar apron (zero green slivers!), and
    tiered 0.51 m Indiana Bedford Limestone seatwalls facing the pedestrian promenade."""
    c_w = 0.18
    ix0, ix1 = rx0 + c_w, rx1 - c_w
    iy0, iy1 = ry0 + c_w, ry1 - c_w

    # Recessed bioretention floor
    add_rect_quad(bm, ix0, ix1, iy0, iy1, Z_BIOSWALE_BED, mat_soil)
    m_pad = min(0.65, (ix1 - ix0) * 0.25, (iy1 - iy0) * 0.28)
    add_rect_quad(bm, ix0 + 0.04, ix1 - 0.04, iy0 + 0.04, iy0 + m_pad, Z_BIOSWALE_BED + 0.004, mat_mulch)
    add_rect_quad(bm, ix0 + 0.04, ix1 - 0.04, iy1 - m_pad, iy1 - 0.04, Z_BIOSWALE_BED + 0.004, mat_mulch)
    add_rect_quad(bm, ix0 + 0.04, ix0 + m_pad, iy0 + m_pad, iy1 - m_pad, Z_BIOSWALE_BED + 0.004, mat_mulch)
    add_rect_quad(bm, ix1 - m_pad, ix1 - 0.04, iy0 + m_pad, iy1 - m_pad, Z_BIOSWALE_BED + 0.004, mat_mulch)
    # Central river-stone stormwater cobble infiltration channel
    gx0, gx1 = ix0 + m_pad + 0.10, ix1 - m_pad - 0.10
    gy0, gy1 = iy0 + m_pad + 0.08, iy1 - m_pad - 0.08
    if gx1 > gx0 + 0.4 and gy1 > gy0 + 0.35:
        add_rect_quad(bm, gx0, gx1, gy0, gy1, Z_BIOSWALE_BED + 0.003, mat_gravel)

    # Continuous 6-inch concrete retaining curb around all 4 sides (embedded to Z=-0.025m)
    add_box(bm, rx0, rx1, ry0, ry0 + c_w, Z_SUBGRADE_EMBED, Z_CURB, mat_curb)
    add_box(bm, rx0, rx1, ry1 - c_w, ry1, Z_SUBGRADE_EMBED, Z_CURB, mat_curb)
    add_box(bm, rx0, rx0 + c_w, ry0 + c_w, ry1 - c_w, Z_SUBGRADE_EMBED, Z_CURB, mat_curb)
    add_box(bm, rx1 - c_w, rx1, ry0 + c_w, ry1 - c_w, Z_SUBGRADE_EMBED, Z_CURB, mat_curb)

    # Flush outer concrete collar apron around outer rim — extended deeply on promenade-facing edge
    # so it tucks cleanly underneath the sloped concrete/brick flanking walk with ZERO green wedges!
    ap_s = 3.8 if "S" in seatwall_sides else 1.20
    ap_n = 3.8 if "N" in seatwall_sides else 1.20
    ap_w = 1.40
    ap_e = 1.40
    add_rect_quad(bm, rx0 - ap_w, rx1 + ap_e, ry0 - ap_s, ry0 + 0.12, Z_PLAZA_BASE - 0.002, mat_concrete)
    add_rect_quad(bm, rx0 - ap_w, rx1 + ap_e, ry1 - 0.12, ry1 + ap_n, Z_PLAZA_BASE - 0.002, mat_concrete)
    add_rect_quad(bm, rx0 - ap_w, rx0 + 0.12, ry0, ry1, Z_PLAZA_BASE - 0.002, mat_concrete)
    add_rect_quad(bm, rx1 - 0.12, rx1 + ap_e, ry0, ry1, Z_PLAZA_BASE - 0.002, mat_concrete)

    # Tiered 0.51 m Indiana Bedford Limestone Seatwalls on promenade-facing edge(s)
    z_base = Z_PLAZA_BASE
    z_veneer_top = 0.415
    z_cope_top = Z_SEATWALL_TOP
    overhang = 0.035

    def wall_seg(ax0: float, ax1: float, ay0: float, ay1: float):
        add_box(bm, ax0, ax1, ay0, ay1, z_base, z_veneer_top, mat_veneer)
        add_box(bm, ax0 - overhang, ax1 + overhang, ay0 - overhang, ay1 + overhang, z_veneer_top, z_cope_top, mat_coping, mat_coping)

    if "S" in seatwall_sides:
        wall_seg(rx0, rx1, ry0, ry0 + wall_w)
    if "N" in seatwall_sides:
        wall_seg(rx0, rx1, ry1 - wall_w, ry1)
    if "W" in seatwall_sides:
        wall_seg(rx0, rx0 + wall_w, ry0, ry1)
    if "E" in seatwall_sides:
        wall_seg(rx1 - wall_w, rx1, ry0, ry1)


# ==============================================================================
# 5. BUILD THIRD STREET PROMENADE CORRIDOR, DECALS, BIOSWALES & HERO PLAZAS
# ==============================================================================

def build_third_street_corridor(
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
    masks: SpatialMasks,
) -> tuple[list[tuple[float, float, float, float]], list[tuple[float, float, float, float]]]:
    """Build the iconic 540 m Third Street Student Success Corridor:
      - 6.70 m smooth asphalt central cycle track with white stripes + Purdue UV branding decals
      - Flanking 3.66 m concrete promenades + 0.65 m Purdue red brick Flemish/soldier bands
      - 10 architectural sunken bioretention bioswales with limestone seatwalls
      - Hero entry plazas for Krach, Winifred Parker, Windsor, Honors, Bechtel, Hagle, Lawson, Armory, Haas
    Returns (bioswale_rects, hero_paved_rects)."""

    # ------------------------------------------------------------------
    # PART A: Central Branded Asphalt Cycle Track & Surface Branding Decals
    # ------------------------------------------------------------------
    cyc_mats = [
        mats["Mat_Asphalt_CycleTrack_Smooth"],  # 0
        mats["Mat_Paint_White_Thermoplastic"],  # 1
        mats["Mat_ThirdSt_GoldStripe"],         # 2
        mats["Mat_ThirdSt_BlackAccent"],        # 3
        mats["Mat_ThirdSt_MotionP"],            # 4
        mats["Mat_ThirdSt_BoilermakerSpecial"], # 5
        mats["Mat_ThirdSt_BellTower"],          # 6
        mats["Mat_ThirdSt_GiantLeapsText"],     # 7
    ]
    bm_c = bmesh.new()
    uv_c = bm_c.loops.layers.uv.new("UVMap")

    # Continuous pedestrian/cycleway spans snapped to exact surveyed Wave 1 road curbs
    # (Jischke east curb -696.94, Russell W/E curbs -467.76/-457.14, University west curb -257.30!)
    corridor_spans = [
        (-696.9, -467.6),  # Segment A: West Residential Hub (Jischke -> Russell)
        (-457.3, -257.2),  # Segment B: Central Innovation/Academic Hub (Russell -> University)
    ]

    # Prominent Purdue Third Street Branding Graphics along the central cycle track!
    decal_specs = [
        # (x_center, width_m, height_m, mat_idx, add_gold_frame)
        (-676.0, 4.4, 4.4, 6, True),   # Bell Tower graphic at Jischke/Krach west gateway
        (-648.0, 4.4, 4.4, 4, True),   # Motion "P" fronting Krach Leadership Center!
        (-606.0, 6.2, 4.4, 7, True),   # "EVERY GIANT LEAP" typography between Krach & Winifred Parker!
        (-556.0, 4.4, 4.4, 4, True),   # Motion "P" fronting Winifred Parker & Windsor/Honors!
        (-502.0, 4.6, 4.6, 5, True),   # Boilermaker Special fronting Honors North & BCC!
        (-434.0, 6.2, 4.4, 7, True),   # "EVERY GIANT LEAP" between Bechtel & Hagle Hall!
        (-388.0, 4.4, 4.4, 4, True),   # Motion "P" approaching Waldron Innovation Hub!
        (-356.0, 4.6, 4.6, 5, True),   # Boilermaker Special at Waldron Plaza!
        (-312.0, 4.4, 4.4, 6, True),   # Bell Tower graphic west of Lawson Hall!
        (-281.0, 4.4, 4.4, 4, True),   # Motion "P" fronting Lawson Hall & PGU!
        (-266.0, 5.8, 4.2, 7, True),   # "EVERY GIANT LEAP" east gateway before University St!
    ]

    half_track = 3.35  # 6.70 m (22 ft) central dedicated cycle track & emergency way!
    step_x = 3.0

    for sx0, sx1 in corridor_spans:
        xs = []
        x = sx0
        while x < sx1 - 0.1:
            xs.append(x)
            x += step_x
        xs.append(sx1)

        for i in range(len(xs) - 1):
            xa, xb = xs[i], xs[i + 1]
            ya, _, (nax, nay) = third_st_frame(xa)
            yb, _, (nbx, nby) = third_st_frame(xb)
            xm, ym = 0.5 * (xa + xb), 0.5 * (ya + yb)
            if masks.point_in_any_building(xm, ym, pad=0.15) or masks.point_in_road(xm, ym, 0.12):
                continue

            # Main 6.70 m smooth asphalt cycle track slab (Z = +0.0305 m)
            p_sw = (xa - nax * half_track, ya - nay * half_track)
            p_se = (xb - nbx * half_track, yb - nby * half_track)
            p_ne = (xb + nbx * half_track, yb + nby * half_track)
            p_nw = (xa + nax * half_track, ya + nay * half_track)
            add_quad_xy(bm_c, p_sw, p_se, p_ne, p_nw, Z_CYCLE_TRACK, 0)

            # High-contrast white thermoplastic boundary stripes at +/- 3.08 m (0.18 m wide)
            for sgn in (-1.0, +1.0):
                o0 = sgn * 3.00
                o1 = sgn * 3.18
                a0 = (xa + nax * o0, ya + nay * o0)
                b0 = (xb + nbx * o0, yb + nby * o0)
                b1 = (xb + nbx * o1, yb + nby * o1)
                a1 = (xa + nax * o1, ya + nay * o1)
                add_quad_xy(bm_c, a0, b0, b1, a1, Z_PAINT, 1)

            # Subtle Purdue Gold architectural inner pinstripe at +/- 2.86 m (0.09 m wide)
            for sgn in (-1.0, +1.0):
                o0 = sgn * 2.82
                o1 = sgn * 2.91
                a0 = (xa + nax * o0, ya + nay * o0)
                b0 = (xb + nbx * o0, yb + nby * o0)
                b1 = (xb + nbx * o1, yb + nby * o1)
                a1 = (xa + nax * o1, ya + nay * o1)
                add_quad_xy(bm_c, a0, b0, b1, a1, Z_PAINT, 2)

            # Dashed white two-way center cycle-lane divider (strictly clear of ALL branding decals!)
            near_decal = any(abs(xm - dx_c) < (dw * 0.5 + 3.8) for dx_c, dw, _, _, _ in decal_specs)
            if i % 3 == 0 and not near_decal:
                a0 = (xa - nax * 0.06, ya - nay * 0.06)
                b0 = (xb - nbx * 0.06, yb - nby * 0.06)
                b1 = (xb + nbx * 0.06, yb + nby * 0.06)
                a1 = (xa + nax * 0.06, ya + nay * 0.06)
                add_quad_xy(bm_c, a0, b0, b1, a1, Z_PAINT, 1)

    for dx_c, dw, dh, midx, framed in decal_specs:
        yc, t_vec, n_vec = third_st_frame(dx_c)
        if masks.point_in_any_building(dx_c, yc, pad=1.0) or masks.point_in_road(dx_c, yc, 0.5):
            continue
        if framed:
            # Sleek Purdue black accent medallion backing + gold transverse accent bars
            add_uv_decal_card(bm_c, uv_c, (dx_c, yc), t_vec, dw + 0.55, dh + 0.45, Z_PAINT + 0.0004, 3)
            for bar_s in (-1.0, +1.0):
                bx = dx_c + t_vec[0] * bar_s * (dw * 0.5 + 0.48)
                by = yc + t_vec[1] * bar_s * (dw * 0.5 + 0.48)
                add_uv_decal_card(bm_c, uv_c, (bx, by), t_vec, 0.24, dh + 0.45, Z_PAINT + 0.0008, 2)
        add_uv_decal_card(bm_c, uv_c, (dx_c, yc), t_vec, dw, dh, Z_DECAL, midx)

    bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
    me_c = bpy.data.meshes.new("ThirdSt_Branded_CycleTrack_Mesh")
    bm_c.to_mesh(me_c)
    bm_c.free()
    for m in cyc_mats:
        me_c.materials.append(m)
    me_c.update()
    ob_c = bpy.data.objects.new("ThirdSt_Branded_CycleTrack", me_c)
    ob_c["source"] = "street_view_pavement_audit.md §3.2 + OSM way 888273588"
    col.objects.link(ob_c)
    log(f"Built {ob_c.name}: {len(ob_c.data.polygons):,} faces with {len(decal_specs)} Purdue surface decals")

    # ------------------------------------------------------------------
    # PART B: Flanking Concrete Promenades, Red Brick Bands, Sunken Bioswales & Plazas
    # ------------------------------------------------------------------
    plaza_mats = [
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
    bm_p = bmesh.new()

    # 1. Ten Architectural Sunken Stormwater Bioswales + Tiered Limestone Seatwalls
    #    Positioned cleanly outside the 12-ft flanking walks (|y - yc| >= 7.7 m) & >= 1.8 m clear of buildings!
    bioswale_specs = [
        # (x0, x1, y0, y1, seatwall_sides)
        # Segment A: Krach / Windsor / Winifred Parker / Honors North (30-35 m wide hub!)
        (-672.0, -648.5,  -0.4,   3.0, {"S"}),       # Krach SW bioswale (leaves grand 16.5 m open plaza for Krach entrance canopy!)
        (-632.0, -602.0,  -0.2,   3.2, {"S"}),       # Krach SE bioswale
        (-668.0, -612.0, -20.2, -16.8, {"N"}),       # Windsor North bioswale (south of walk)
        (-586.0, -544.0,   0.0,   3.4, {"S"}),       # Winifred Parker South bioswale
        (-586.0, -542.0, -20.8, -17.2, {"N"}),       # Windsor/Honors plaza south bioswale
        (-534.0, -490.0, -22.2, -18.8, {"N"}),       # Honors College North forecourt bioswale
        # Segment B: Waldron Innovation Hub & Lawson Hall South Forecourt
        (-400.0, -374.0, -24.5, -20.8, {"N"}),       # South bioswale between Hagle & Waldron
        (-298.0, -268.0,  -7.2,  -3.6, {"S", "E"}),  # Lawson Hall South signature limestone rain garden!
        # Segment C: Armory South Lawn & Felix Haas North Forecourt (east of University St)
        (-236.0, -200.0,  11.5,  15.5, {"S"}),       # Armory South concourse bioswale
        (-236.0, -202.0, -32.0, -28.0, {"N"}),       # Felix Haas Hall North forecourt bioswale
    ]
    valid_bioswales: list[tuple[float, float, float, float]] = []
    for rx0, rx1, ry0, ry1, sw_sides in bioswale_specs:
        ok = True
        for sx in (rx0, 0.5 * (rx0 + rx1), rx1):
            for sy in (ry0, 0.5 * (ry0 + ry1), ry1):
                if masks.point_in_any_building(sx, sy, pad=1.4) or masks.point_in_road(sx, sy, 0.9):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            valid_bioswales.append((rx0, rx1, ry0, ry1))
            build_bioswale_seatwall_box(
                bm_p, rx0, rx1, ry0, ry1, wall_w=0.46,
                mat_concrete=0, mat_veneer=6, mat_coping=5,
                mat_mulch=9, mat_soil=10, mat_gravel=11, mat_curb=8,
                seatwall_sides=sw_sides,
            )

    # 2. Continuous Flanking 12-ft (3.66 m) Concrete Promenades + 2-ft (0.65 m) Purdue Red Brick Bands
    #    Directly hugging both sides of the 6.70 m cycle track from Jischke -> Russell -> University!
    for sx0, sx1 in corridor_spans:
        xs = []
        x = sx0
        while x < sx1 - 0.1:
            xs.append(x)
            x += step_x
        xs.append(sx1)
        for i in range(len(xs) - 1):
            xa, xb = xs[i], xs[i + 1]
            ya, _, (nax, nay) = third_st_frame(xa)
            yb, _, (nbx, nby) = third_st_frame(xb)
            for sgn in (-1.0, +1.0):
                # 2a. Inner 0.65 m Purdue Red Brick Flemish-Bond Band (3.35 .. 4.00 m from centerline)
                o_b0, o_b1 = sgn * 3.35, sgn * 4.00
                mx_b = 0.5 * (xa + xb) + 0.5 * (nax + nbx) * (0.5 * (o_b0 + o_b1))
                my_b = 0.5 * (ya + yb) + 0.5 * (nay + nby) * (0.5 * (o_b0 + o_b1))
                if not masks.point_in_any_building(mx_b, my_b, pad=0.15) and not masks.point_in_road(mx_b, my_b, 0.20):
                    add_quad_xy(
                        bm_p,
                        (xa + nax * o_b0, ya + nay * o_b0),
                        (xb + nbx * o_b0, yb + nby * o_b0),
                        (xb + nbx * o_b1, yb + nby * o_b1),
                        (xa + nax * o_b1, ya + nay * o_b1),
                        Z_BRICK_BAND, 3,
                    )
                # 2b. Flanking 3.65 m (12 ft) Architectural Concrete Promenade (4.00 .. 7.65 m from centerline)
                #     Narrow gracefully to 3.10 m ONLY where house_301934833 pinches north edge (X=-342..-315)
                w_walk = 3.10 if (sgn > 0 and -342.0 <= 0.5 * (xa + xb) <= -315.0) else 3.65
                o_w0, o_w1 = sgn * 4.00, sgn * (4.00 + w_walk)
                mx_w = 0.5 * (xa + xb) + 0.5 * (nax + nbx) * (0.5 * (o_w0 + o_w1))
                my_w = 0.5 * (ya + yb) + 0.5 * (nay + nby) * (0.5 * (o_w0 + o_w1))
                if (
                    not masks.point_in_any_building(mx_w, my_w, pad=0.12)
                    and not masks.point_in_road(mx_w, my_w, 0.25)
                    and not any(rx0 <= mx_w <= rx1 and ry0 <= my_w <= ry1 for rx0, rx1, ry0, ry1 in valid_bioswales)
                ):
                    add_quad_xy(
                        bm_p,
                        (xa + nax * o_w0, ya + nay * o_w0),
                        (xb + nbx * o_w0, yb + nby * o_w0),
                        (xb + nbx * o_w1, yb + nby * o_w1),
                        (xa + nax * o_w1, ya + nay * o_w1),
                        Z_PLAZA_BASE, 0,
                    )
                # 2c. Outer 0.42 m Soldier-Course Red Brick Border along outer edge of promenade
                o_s0, o_s1 = sgn * (4.00 + w_walk - 0.42), sgn * (4.00 + w_walk)
                mx_s = 0.5 * (xa + xb) + 0.5 * (nax + nbx) * (0.5 * (o_s0 + o_s1))
                my_s = 0.5 * (ya + yb) + 0.5 * (nay + nby) * (0.5 * (o_s0 + o_s1))
                if (
                    not masks.point_in_any_building(mx_s, my_s, pad=0.15)
                    and not masks.point_in_road(mx_s, my_s, 0.25)
                    and not any(rx0 <= mx_s <= rx1 and ry0 <= my_s <= ry1 for rx0, rx1, ry0, ry1 in valid_bioswales)
                ):
                    add_quad_xy(
                        bm_p,
                        (xa + nax * o_s0, ya + nay * o_s0),
                        (xb + nbx * o_s0, yb + nby * o_s0),
                        (xb + nbx * o_s1, yb + nby * o_s1),
                        (xa + nax * o_s1, ya + nay * o_s1),
                        Z_BRICK_BAND, 4,
                    )

    # 3. Hero Building Forecourts, Entry Plazas & Seamless East Gateway (X=-245..-160 -> precinct_centennial_walc!)
    hero_zones = [
        # Krach Leadership Center South Forecourt Plaza (high-traffic student hub!)
        (-676.0, -602.0, -2.5, 8.8, 1.8, 0),
        # Winifred Parker South Entry Terrace
        (-590.0, -536.0, -2.0, 10.6, 2.0, 0),
        # Windsor Halls & Honors North Courtyard Aprons (extending right to Russell west curb!)
        (-668.0, -560.0, -25.0, -16.0, 2.0, 0),
        (-544.0, -467.6, -26.2, -18.0, 2.0, 0),
        # Bechtel Innovation Design Center & Hagle Hall Forecourt (extends to Russell east curb, excludes cycle track!)
        (-457.3, -412.0, -23.5, -2.5, 1.6, 0),
        # Waldron Pedestrian Plaza Node (gating Waldron St N & S, framing cycle track cleanly!)
        (-372.0, -346.0, -26.5, 0.5, 1.8, 0),
        # Lawson Hall South CS Plaza Forecourt (extending flush to University St west curb -257.2!)
        (-299.0, -257.2, -10.5, 2.0, 1.6, 0),
        # Armory South Concourse & East Third St Gateway (seamlessly matching precinct_centennial_walc at X=-160!)
        (-244.0, -160.0, -23.0, 24.5, 2.0, 0),
        # Felix Haas Hall North Entry Apron
        (-242.0, -200.0, -37.5, -22.5, 2.0, 0),
    ]
    hero_paved_rects: list[tuple[float, float, float, float]] = [
        (-696.9, -467.6, -20.5, 4.0),
        (-457.3, -257.2, -23.5, -3.0),
    ]
    for gx0, gx1, gy0, gy1, cell, midx in hero_zones:
        hero_paved_rects.append((gx0, gx1, gy0, gy1))
        add_clipped_grid_patch(bm_p, gx0, gx1, gy0, gy1, cell, Z_PLAZA_BASE, midx, masks, exclude_rects=valid_bioswales, building_pad=0.06, exclude_cycle_track=True)

    # 4. Signature Red Brick Herringbone Entry Carpets & Seam Matching Runner Bands (X=-240..-160 -> Centennial/WALC!)
    brick_carpets = [
        (-650.0, -630.0,   1.0,   8.0, 2),   # Krach main south entrance brick carpet (wide open welcome!)
        (-572.0, -552.0,   3.4,   9.8, 2),   # Winifred Parker entrance brick carpet
        (-522.0, -498.0, -25.4, -22.2, 2),   # Honors College North entrance brick carpet
        (-368.0, -348.0, -20.5,  -7.5, 2),   # Waldron St pedestrian hub herringbone flanking aprons
        (-294.0, -270.0,  -3.6,   1.2, 2),   # Lawson Hall main south entry brick carpet
        (-232.0, -204.0,  15.5,  23.5, 2),   # Armory grand south entry brick carpet
        # Exact match to precinct_centennial_walc's Third St Eastern Gateway brick runners at X=-160!
        (-202.0, -160.0, -13.5, -11.5, 4),
        (-202.0, -160.0,   0.5,   2.5, 4),
        # Exposed-aggregate architectural cross-bands at Krach & Armory
        (-672.0, -605.0,   3.0,   4.8, 1),
        (-240.0, -196.0,   7.0,  11.0, 1),
    ]
    for bx0, bx1, by0, by1, midx in brick_carpets:
        add_clipped_grid_patch(bm_p, bx0, bx1, by0, by1, 1.5, Z_BRICK_BAND, midx, masks, exclude_rects=valid_bioswales, building_pad=0.18, exclude_cycle_track=True)

    # 5. Flush Architectural Concrete Drip-Line & Recessed-Entry Sub-Aprons (Z=+0.004 m, role='subgrade')
    #    Eliminates 100% of green turf slivers where real 3D building walls/glass entries inset slightly inside
    #    building_footprints_mask.json (Bechtel, Hagle, Krach, Winifred Parker, Honors, Lawson, PGU, Armory, Haas).
    bm_sub = bmesh.new()
    sub_aprons = [
        (-675.2, -604.6,   3.0,  10.5),  # Krach Leadership Center south glass lobby & canopy
        (-590.0, -537.5,   3.5,  12.0),  # Winifred Parker south terrace
        (-512.0, -476.0,  -3.5,   1.5),  # Black Cultural Center south drip-line
        (-544.5, -480.8, -28.5, -22.5),  # Honors College North facade drip-line
        (-450.5, -413.5,  -4.5,   1.8),  # Bechtel Innovation Design Center south facade drip-line
        (-452.5, -416.0, -27.0, -19.5),  # Marc & Sharon Hagle Hall north curved glass entrance!
        (-345.5, -262.0, -27.5, -21.5),  # University St Parking Garage (PGU) north facade
        (-298.5, -265.0,  -2.0,   4.5),  # Lawson Hall south recessed lobby
        (-244.5, -192.5,  20.0,  26.5),  # Armory south wall & main entrance steps
        (-241.5, -201.5, -39.5, -32.5),  # Felix Haas Hall north entrance
    ]
    for sx0, sx1, sy0, sy1 in sub_aprons:
        add_rect_quad(bm_sub, max(X0 + 0.05, sx0), min(X1 - 0.05, sx1), max(Y0 + 0.05, sy0), min(Y1 - 0.05, sy1), Z_BUILDING_APRON, 0)
    bmesh.ops.recalc_face_normals(bm_sub, faces=bm_sub.faces)
    me_sub = bpy.data.meshes.new("ThirdSt_Building_Edge_Subgrade_Aprons_Mesh")
    bm_sub.to_mesh(me_sub)
    bm_sub.free()
    me_sub.materials.append(mats["Mat_Concrete_Sidewalk_Sawcut_5ft"])
    me_sub.update()
    ob_sub = bpy.data.objects.new("ThirdSt_Building_Edge_Subgrade_Aprons", me_sub)
    ob_sub["source"] = "Flush architectural concrete drip-line sub-aprons (Z=+0.004m)"
    col.objects.link(ob_sub)

    bmesh.ops.recalc_face_normals(bm_p, faces=bm_p.faces)
    me_p = bpy.data.meshes.new("ThirdSt_Promenade_Plazas_Bioswales_Mesh")
    bm_p.to_mesh(me_p)
    bm_p.free()
    for m in plaza_mats:
        me_p.materials.append(m)
    me_p.update()
    ob_p = bpy.data.objects.new("ThirdSt_Promenade_Plazas_And_Bioswales", me_p)
    ob_p["source"] = "street_view_pavement_audit.md §3 + REA Giant Leaps Student Success Corridor"
    col.objects.link(ob_p)
    log(f"Built {ob_p.name}: {len(ob_p.data.polygons):,} faces, {len(valid_bioswales)} limestone-walled sunken bioswales")
    return valid_bioswales, hero_paved_rects


# ==============================================================================
# 6. SURVEYED OSM WALKWAYS, TURF PARCELS & ARBORETUM MASS-PLANTING MULCH BEDS
# ==============================================================================

def build_osm_walkways_turf_and_beds(
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
    osm_data: dict[str, Any],
    arb_data: dict[str, Any],
    masks: SpatialMasks,
    hero_paved_rects: list[tuple[float, float, float, float]],
    bioswale_rects: list[tuple[float, float, float, float]],
) -> None:
    # 1. Surveyed OSM Walkways, Cycleways & Steps (built AFTER bioswales so ZERO walks slice any bioswale!)
    w_mats = [
        mats["Mat_Concrete_Sidewalk_Sawcut_5ft"],  # 0
        mats["Mat_Brick_Purdue_Herringbone"],      # 1
        mats["Mat_Asphalt_CycleTrack_Smooth"],     # 2
        mats["Mat_Concrete_Curb_Weathered"],       # 3
    ]
    bm_w = bmesh.new()
    walk_ways_built = 0

    for w in osm_data["features"]["walkways"]:
        if PRECINCT_ID not in w["precincts"]:
            continue
        # Suppress duplicate raw OSM Third Street Mall / Bike Path ways since our bespoke branded corridor owns them!
        if w["id"] in (888273588, 1085151754):
            continue
        pts = w["xy_m"]
        if len(pts) < 2:
            continue
        tags = w["tags"]
        hw = tags.get("highway", "footway")
        surf = (tags.get("surface") or "").lower()
        if hw == "steps":
            midx, width = 3, 2.6
        elif hw == "cycleway" or surf == "asphalt":
            midx, width = 2, 3.2
        elif surf in ("paving_stones", "brick", "cobblestone"):
            midx, width = 1, 3.4
        else:
            midx, width = 0, (3.0 if hw == "pedestrian" else 2.5)

        seg_added = False
        for a_pt, b_pt in zip(pts, pts[1:]):
            clipped = clip_segment_box((a_pt[0], a_pt[1]), (b_pt[0], b_pt[1]), X0, X1 - 0.02, Y0, Y1 - 0.02)
            if clipped is None:
                continue
            ca, cb = clipped
            seg_len = math.hypot(cb[0] - ca[0], cb[1] - ca[1])
            if seg_len < 0.15:
                continue
            n_sub = max(1, int(math.ceil(seg_len / 2.6)))
            ux, uy = (cb[0] - ca[0]) / seg_len, (cb[1] - ca[1]) / seg_len
            nx, ny = -uy * (width * 0.5), ux * (width * 0.5)
            z_use = Z_WALK
            for s in range(n_sub):
                t0_s, t1_s = s / n_sub, (s + 1) / n_sub
                p0x, p0y = ca[0] + (cb[0] - ca[0]) * t0_s, ca[1] + (cb[1] - ca[1]) * t0_s
                p1x, p1y = ca[0] + (cb[0] - ca[0]) * t1_s, ca[1] + (cb[1] - ca[1]) * t1_s
                mx, my = 0.5 * (p0x + p1x), 0.5 * (p0y + p1y)
                if masks.point_in_any_building(mx, my, pad=0.12) or masks.point_in_road(mx, my, 0.35):
                    continue
                if masks.point_in_parking(mx, my):
                    continue
                # STRICT: Never let any OSM walkway slice across a sunken bioswale or its limestone seatwall!
                if any(rx0 - 0.4 <= mx <= rx1 + 0.4 and ry0 - 0.4 <= my <= ry1 + 0.4 for rx0, rx1, ry0, ry1 in bioswale_rects):
                    continue
                # Never overwrite the central Third Street branded cycle track & brick bands!
                yc = third_st_y(mx)
                if -696.0 <= mx <= -256.0 and abs(my - yc) <= 7.8:
                    continue
                # Suppress duplicate concrete OSM ribbons inside hero concrete plazas
                if midx in (0, 2) and any(hx0 <= mx <= hx1 and hy0 <= my <= hy1 for hx0, hx1, hy0, hy1 in hero_paved_rects):
                    continue
                def clamp_xy(px: float, py: float) -> tuple[float, float, float]:
                    return (max(X0 + 0.005, min(X1 - 0.005, px)), max(Y0 + 0.005, min(Y1 - 0.005, py)), z_use)

                v0 = bm_w.verts.new(clamp_xy(p0x + nx, p0y + ny))
                v1 = bm_w.verts.new(clamp_xy(p0x - nx, p0y - ny))
                v2 = bm_w.verts.new(clamp_xy(p1x - nx, p1y - ny))
                v3 = bm_w.verts.new(clamp_xy(p1x + nx, p1y + ny))
                try:
                    f = bm_w.faces.new((v0, v1, v2, v3))
                    f.material_index = midx
                    seg_added = True
                except ValueError:
                    pass
        if seg_added:
            walk_ways_built += 1

    bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
    me_w = bpy.data.meshes.new("OSM_Walkways_Cycleways_Mesh")
    bm_w.to_mesh(me_w)
    bm_w.free()
    for m in w_mats:
        me_w.materials.append(m)
    me_w.update()
    ob_w = bpy.data.objects.new("OSM_Walkways_And_Cycleways", me_w)
    ob_w["source"] = "research/campus_environment/osm_campus_full.json"
    ob_w["way_count"] = walk_ways_built
    col.objects.link(ob_w)
    log(f"Built {ob_w.name}: {len(ob_w.data.polygons):,} faces from {walk_ways_built} OSM ways")

    # 2. Surveyed OSM Turf / Grass Parcels (Z = +0.015 m, strictly clear of buildings, roads, parking & bioswales)
    bm_g = bmesh.new()
    grass_built = 0
    for lc in osm_data["features"]["landcover"]:
        if PRECINCT_ID not in lc["precincts"] or not lc["is_closed"] or len(lc["xy_m"]) < 4:
            continue
        tags = lc["tags"]
        if tags.get("landuse") != "grass" and tags.get("leisure") not in ("park", "garden"):
            continue
        ring = clip_polygon_box(lc["xy_m"][:-1], X0, X1 - 0.02, Y0, Y1 - 0.02)
        if len(ring) < 3:
            continue
        tris = tessellate_polygon([[Vector((p[0], p[1], Z_LAWN)) for p in ring]])
        if not tris:
            continue
        added = False
        for t in tris:
            pts_tri = [ring[idx] for idx in t]
            tcx = (pts_tri[0][0] + pts_tri[1][0] + pts_tri[2][0]) / 3.0
            tcy = (pts_tri[0][1] + pts_tri[1][1] + pts_tri[2][1]) / 3.0
            if masks.point_in_any_building(tcx, tcy, pad=0.05) or masks.point_in_road(tcx, tcy, 0.30):
                continue
            if masks.point_in_parking(tcx, tcy):
                continue
            if any(rx0 <= tcx <= rx1 and ry0 <= tcy <= ry1 for rx0, rx1, ry0, ry1 in bioswale_rects):
                continue
            yc = third_st_y(tcx)
            if -696.0 <= tcx <= -256.0 and abs(tcy - yc) <= 7.6:
                continue
            verts = [bm_g.verts.new((p[0], p[1], Z_LAWN)) for p in pts_tri]
            try:
                bm_g.faces.new(verts)
                added = True
            except ValueError:
                pass
        if added:
            grass_built += 1

    bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
    me_g = bpy.data.meshes.new("OSM_Campus_Turf_Parcels_Mesh")
    bm_g.to_mesh(me_g)
    bm_g.free()
    me_g.materials.append(mats["Mat_Turf_Midwest_Lush"])
    me_g.update()
    ob_g = bpy.data.objects.new("OSM_Campus_Turf_Parcels", me_g)
    ob_g["source"] = "research/campus_environment/osm_campus_full.json"
    ob_g["parcel_count"] = grass_built
    col.objects.link(ob_g)
    log(f"Built {ob_g.name}: {len(ob_g.data.polygons):,} faces from {grass_built} OSM parcels")

    # 3. Purdue Arboretum Mass-Planting Mulch Beds (241 beds, excluded from cycle track, buildings & roads!)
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
            if masks.point_in_any_building(tcx, tcy, pad=0.10) or masks.point_in_road(tcx, tcy, 0.40):
                continue
            if masks.point_in_parking(tcx, tcy):
                continue
            yc = third_st_y(tcx)
            if -696.0 <= tcx <= -256.0 and abs(tcy - yc) <= 7.8:
                continue
            if any(rx0 - 0.3 <= tcx <= rx1 + 0.3 and ry0 - 0.3 <= tcy <= ry1 + 0.3 for rx0, rx1, ry0, ry1 in bioswale_rects):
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
    me_m = bpy.data.meshes.new("Arboretum_MassPlanting_MulchBeds_Mesh")
    bm_m.to_mesh(me_m)
    bm_m.free()
    me_m.materials.append(mats["Mat_Mulch_Hardwood_Dark"])
    me_m.update()
    ob_m = bpy.data.objects.new("Arboretum_MassPlanting_MulchBeds", me_m)
    ob_m["source"] = "research/campus_environment/arboretum_plants_full.json"
    ob_m["bed_count"] = beds_built
    col.objects.link(ob_m)
    log(f"Built {ob_m.name}: {len(ob_m.data.polygons):,} faces from {beds_built} Arboretum beds")


# ==============================================================================
# 7. ARBORETUM VEGETATION & BIOSWALE INSTANCING (100% LINKED INSTANCES)
# ==============================================================================

def select_tree_collection(plant: dict[str, Any], foliage: dict[str, bpy.types.Collection], use_lod0: bool):
    lod = "LOD0" if use_lod0 else "LOD1"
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
    elif "shrub" in habit:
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


# Wayfinding Monolith locations (shared with vegetation sightline guard: >= 4.5 m tree-clear!)
MONOLITH_ANCHORS = [
    (-670.0,  -2.2, 0.0),         # Jischke & Krach West Gateway
    (-475.0,  -6.2, 0.0),         # Russell & Honors/BCC Crossroads
    (-358.0,  -7.5, 0.0),         # Waldron Pedestrian Innovation Node
    (-265.0,  -8.2, 0.0),         # Lawson & University St Crossroads
    (-195.0,   4.0, -0.35),       # Armory & Elliott East Promenade Gateway
]


def place_all_vegetation(
    col: bpy.types.Collection,
    foliage: dict[str, bpy.types.Collection],
    arb_data: dict[str, Any],
    foliage_manifest: dict[str, Any],
    masks: SpatialMasks,
    bioswale_rects: list[tuple[float, float, float, float]],
    hero_paved_rects: list[tuple[float, float, float, float]],
) -> dict[str, int]:
    bounds_by_col = {a["collection"]: a["bounds_xyz_m"] for a in foliage_manifest["assets"]}
    stats = {"trees_lod0": 0, "trees_lod1": 0, "shrubs": 0, "grates": 0, "mulch_rings": 0,
             "bioswale_plants": 0, "bed_shrubs": 0, "skipped_blocked": 0}

    def in_protected_zone(x: float, y: float) -> bool:
        # Entire 6.7 m central branded cycle track + brick runner borders MUST stay 100% clear!
        yc = third_st_y(x)
        if -696.0 <= x <= -256.0 and abs(y - yc) <= 5.2:
            return True
        # Keep key building main entrance doors completely unobstructed!
        entry_clear_boxes = [
            (-654.0, -626.0,   2.0,   9.0),  # Krach main south glass entry
            (-574.0, -550.0,   3.0,  11.0),  # Winifred Parker south entry
            (-524.0, -496.0, -26.5, -20.0),  # Honors North entry
            (-442.0, -422.0,  -8.0,  -2.0),  # Bechtel south doors
            (-442.0, -422.0, -23.5, -18.5),  # Hagle north doors
            (-294.0, -270.0,  -4.0,   2.5),  # Lawson south main doors
            (-232.0, -204.0,  15.0,  25.0),  # Armory south main doors
            (-232.0, -206.0, -38.0, -31.5),  # Felix Haas north entry
        ]
        if any(bx0 <= x <= bx1 and by0 <= y <= by1 for bx0, bx1, by0, by1 in entry_clear_boxes):
            return True
        # Wayfinding monolith >= 4.5 m unobstructed sightlines
        if any(math.hypot(x - mx, y - my) < 4.5 for mx, my, _ in MONOLITH_ANCHORS):
            return True
        return False

    def is_fully_paved(x: float, y: float) -> bool:
        """True only if ALL 4 corners of a 1.5x1.5m tree grate fall inside hero paved hardscape."""
        for ox, oy in ((-0.75, -0.75), (0.75, -0.75), (0.75, 0.75), (-0.75, 0.75)):
            px, py = x + ox, y + oy
            if not any(hx0 <= px <= hx1 and hy0 <= py <= hy1 for hx0, hx1, hy0, hy1 in hero_paved_rects):
                return False
            if any(rx0 - 0.2 <= px <= rx1 + 0.2 and ry0 - 0.2 <= py <= ry1 + 0.2 for rx0, rx1, ry0, ry1 in bioswale_rects):
                return False
        return True

    # 1. All 473 georeferenced Purdue Arboretum plants inside precinct_third_street_promenade
    for p in arb_data["plants"]:
        if p["precinct"] != PRECINCT_ID:
            continue
        x, y = p["xy_m"]
        if not in_precinct(x, y, margin=0.8):
            continue
        in_hero_band = (-48.0 <= y <= 48.0)
        asset_col, is_shrub = select_tree_collection(p, foliage, use_lod0=in_hero_band)
        req_clear = 0.75 if is_shrub else 1.75
        cleared = masks.nudge_clear_of_buildings(x, y, req_clear)
        if cleared is None or masks.point_in_road(cleared[0], cleared[1], 0.85) or masks.point_in_parking(cleared[0], cleared[1]):
            stats["skipped_blocked"] += 1
            continue
        px, py = cleared

        if in_protected_zone(px, py):
            stats["skipped_blocked"] += 1
            continue

        # Strict inner clearance >= 0.70 m inside bioswale curbs/seatwalls; never clip walls!
        in_bs_strict = any(rx0 + 0.90 <= px <= rx1 - 0.90 and ry0 + 0.90 <= py <= ry1 - 0.90 for rx0, rx1, ry0, ry1 in bioswale_rects)
        near_bs_wall = (not in_bs_strict) and any(rx0 - 0.85 <= px <= rx1 + 0.85 and ry0 - 0.85 <= py <= ry1 + 0.85 for rx0, rx1, ry0, ry1 in bioswale_rects)
        if near_bs_wall:
            stats["skipped_blocked"] += 1
            continue
        in_paved = (not in_bs_strict) and any(hx0 <= px <= hx1 and hy0 <= py <= hy1 for hx0, hx1, hy0, hy1 in hero_paved_rects)

        # NEVER place an orphan shrub on bare concrete/brick paving!
        if is_shrub and in_paved:
            stats["skipped_blocked"] += 1
            continue

        z_base = Z_BIOSWALE_BED + 0.005 if in_bs_strict else (Z_PLAZA_BASE if in_paved else Z_LAWN)
        nat_b = bounds_by_col.get(asset_col.name, [10.0, 10.0, 12.0])
        oid = int(p["objectid"])
        var_xy = 0.92 + ((oid * 31) % 17) / 100.0
        var_z = 0.93 + ((oid * 19) % 15) / 100.0

        if is_shrub:
            target_d = max(1.0, min(2.4, float(p["canopy_diameter_m"])))
            target_h = max(0.65, min(1.9, float(p["height_m"])))
            sx = max(0.50, min(1.25, (target_d / max(nat_b[0], 0.5)) * var_xy))
            sy = max(0.50, min(1.25, (target_d / max(nat_b[1], 0.5)) * var_xy))
            sz = max(0.50, min(1.25, (target_h / max(nat_b[2], 0.5)) * var_z))
            stats["shrubs"] += 1
        else:
            target_d = max(4.2, min(13.5, float(p["canopy_diameter_m"])))
            target_h = max(4.8, min(16.5, float(p["height_m"])))
            sx = max(0.42, min(1.08, (target_d / max(nat_b[0], 1.0)) * var_xy))
            sy = max(0.42, min(1.08, (target_d / max(nat_b[1], 1.0)) * var_xy))
            sz = max(0.45, min(1.12, (target_h / max(nat_b[2], 1.0)) * var_z))
            if in_hero_band:
                stats["trees_lod0"] += 1
            else:
                stats["trees_lod1"] += 1

        rot_z = ((oid * 137) % 360) * math.pi / 180.0
        cname = (p.get("common_name") or "Plant").replace(" ", "_")[:28]
        place_collection_instance(
            col, f"Plant_{oid}_{cname}", asset_col,
            loc=(round(px, 3), round(py, 3), z_base),
            rot_z=rot_z,
            scale=(round(sx, 3), round(sy, 3), round(sz, 3)),
            meta={"source": "Purdue Arboretum Open Data", "objectid": oid, "common_name": p.get("common_name")},
        )

        if not is_shrub and not in_bs_strict:
            if is_fully_paved(px, py):
                place_collection_instance(
                    col, f"TreeGrate_{oid}", foliage["Tree_Grate_CastIron"],
                    loc=(round(px, 3), round(py, 3), Z_BRICK_BAND + 0.001),
                    rot_z=0.0,
                )
                stats["grates"] += 1
            else:
                place_collection_instance(
                    col, f"TreeMulch_{oid}", foliage["Tree_MulchRing"],
                    loc=(round(px, 3), round(py, 3), Z_LAWN + 0.002),
                    rot_z=rot_z,
                )
                stats["mulch_rings"] += 1

    # 2. Dense Linear Stormwater Bioswale Plantings (Ornamental Grasses, Perennials, Ferns + Specimen Canopy Trees!)
    bio_cols = [
        foliage["Bioswale_OrnamentalGrass_A"],
        foliage["Bioswale_OrnamentalGrass_B"],
        foliage["Bioswale_OrnamentalGrass_C"],
        foliage["Bioswale_Perennial_A"],
        foliage["Bioswale_Perennial_B"],
        foliage["Fern_Cluster"],
    ]
    bioswale_trees = [
        foliage["Tree_HoneyLocust_A_LOD0"],
        foliage["Tree_Redbud_LOD0"],
        foliage["Tree_Serviceberry_LOD0"],
        foliage["Tree_Sycamore_LOD0"],
    ]
    for bi, (rx0, rx1, ry0, ry1) in enumerate(bioswale_rects):
        # Strictly >= 0.90 m inside outer perimeter (>= 0.44 m clear of inner seatwall/curb face!)
        ix0, ix1 = rx0 + 0.95, rx1 - 0.95
        iy0, iy1 = ry0 + 0.90, ry1 - 0.90
        w, h = ix1 - ix0, iy1 - iy0
        if w <= 0.4 or h <= 0.4:
            continue
        nx = max(3, int(w / 1.35))
        ny = max(1, int(round(h / 1.25)))
        for i in range(nx):
            for j in range(ny):
                idx = bi * 131 + i * 19 + j * 37
                jx = ((idx * 23) % 100 - 50) / 100.0 * 0.20
                jy = ((idx * 41) % 100 - 50) / 100.0 * 0.16
                px = max(ix0, min(ix1, ix0 + (i + 0.5) * (w / nx) + jx))
                py = max(iy0, min(iy1, iy0 + (j + 0.5) * (h / ny) + jy))
                if not in_precinct(px, py, margin=0.8) or masks.point_in_any_building(px, py, pad=0.8):
                    continue
                ac = bio_cols[idx % len(bio_cols)]
                sc = 0.78 + (idx % 28) / 100.0
                place_collection_instance(
                    col, f"BioswalePlant_{bi}_{i}_{j}", ac,
                    loc=(round(px, 3), round(py, 3), Z_BIOSWALE_BED + 0.008),
                    rot_z=((idx * 73) % 360) * math.pi / 180.0,
                    scale=(round(sc, 3), round(sc, 3), round(sc * 0.90, 3)),
                )
                stats["bioswale_plants"] += 1

        # Architectural rhythmic street-corridor specimen trees inside long linear bioswales!
        if w >= 18.0:
            n_t = max(1, int(w // 18.0))
            for kt in range(n_t):
                tx = ix0 + (kt + 0.5) * (w / n_t)
                ty = 0.5 * (iy0 + iy1)
                if not masks.point_in_any_building(tx, ty, pad=2.0) and not in_protected_zone(tx, ty):
                    tcol = bioswale_trees[(bi + kt) % len(bioswale_trees)]
                    place_collection_instance(
                        col, f"Plant_BioswaleTree_{bi}_{kt}", tcol,
                        loc=(round(tx, 3), round(ty, 3), Z_BIOSWALE_BED + 0.01),
                        rot_z=((bi * 97 + kt * 137) % 360) * math.pi / 180.0,
                        scale=(0.64, 0.64, 0.68),
                    )
                    stats["trees_lod0"] += 1

    # 3. Populate Arboretum Mass-Planting Beds STRICTLY outside bare paved plazas & bioswale walls!
    bed_cols = [
        foliage["Shrub_Boxwood_Hedge"],
        foliage["Shrub_Deciduous_A"],
        foliage["Shrub_Deciduous_C"],
        foliage["Shrub_Evergreen_B"],
        foliage["Bioswale_Perennial_A"],
        foliage["Fern_Cluster"],
    ]
    for mp in arb_data["mass_plantings"]:
        if mp["precinct"] != PRECINCT_ID:
            continue
        cx, cy = mp["centroid_xy_m"]
        if not in_precinct(cx, cy, margin=1.0):
            continue
        if masks.point_in_any_building(cx, cy, pad=0.75) or masks.point_in_road(cx, cy, 0.75) or masks.point_in_parking(cx, cy):
            continue
        if in_protected_zone(cx, cy):
            continue
        if any(hx0 <= cx <= hx1 and hy0 <= cy <= hy1 for hx0, hx1, hy0, hy1 in hero_paved_rects):
            continue
        if any(rx0 - 1.0 <= cx <= rx1 + 1.0 and ry0 - 1.0 <= cy <= ry1 + 1.0 for rx0, rx1, ry0, ry1 in bioswale_rects):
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
        sc = 0.70 + (oid % 24) / 100.0
        place_collection_instance(
            col, f"Plant_MassBed_{oid}", ac,
            loc=(round(cx, 3), round(cy, 3), Z_MULCH_BED),
            rot_z=((oid * 89) % 360) * math.pi / 180.0,
            scale=(round(sc, 3), round(sc, 3), round(sc * 0.85, 3)),
        )
        stats["bed_shrubs"] += 1

    return stats


# ==============================================================================
# 8. PURDUE STREET FURNITURE & INFRASTRUCTURE (100% LINKED INSTANCES)
# ==============================================================================

def place_street_furniture(
    col: bpy.types.Collection,
    props: dict[str, bpy.types.Collection],
    osm_data: dict[str, Any],
    masks: SpatialMasks,
    bioswale_rects: list[tuple[float, float, float, float]],
    hero_paved_rects: list[tuple[float, float, float, float]],
) -> dict[str, int]:
    counts: dict[str, int] = {}
    placed_xy: list[tuple[float, float]] = []

    def try_place(
        prefix: str,
        prop_name: str,
        x: float,
        y: float,
        rot_z: float = 0.0,
        min_spacing: float = 1.6,
        z_override: float | None = None,
    ) -> bool:
        if not in_precinct(x, y, margin=1.0):
            return False
        if masks.point_in_any_building(x, y, pad=0.75) or masks.point_in_road(x, y, 0.75) or masks.point_in_parking(x, y):
            return False
        if any(rx0 - 0.30 <= x <= rx1 + 0.30 and ry0 - 0.30 <= y <= ry1 + 0.30 for rx0, rx1, ry0, ry1 in bioswale_rects):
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

    # 1. Rhythmic Historic Purdue Double-Acorn & Single-Acorn Lampposts lining BOTH sides of Third St Promenade!
    for x in range(-686, -472, 22):
        yc, (tx, ty), (nx, ny) = third_st_frame(float(x))
        ang = math.atan2(ty, tx)
        try_place("Prop_Lamp_ThirdStN", "Prop_Lamp_PurdueAcorn_Double", x + nx * 6.9, yc + ny * 6.9, rot_z=ang, min_spacing=6.0)
        try_place("Prop_Lamp_ThirdStS", "Prop_Lamp_PurdueAcorn_Double", x - nx * 6.9, yc - ny * 6.9, rot_z=ang, min_spacing=6.0)
    for x in range(-448, -262, 22):
        yc, (tx, ty), (nx, ny) = third_st_frame(float(x))
        ang = math.atan2(ty, tx)
        try_place("Prop_Lamp_ThirdStCN", "Prop_Lamp_PurdueAcorn_Single", x + nx * 6.6, yc + ny * 6.6, rot_z=ang, min_spacing=6.0)
        try_place("Prop_Lamp_ThirdStCS", "Prop_Lamp_PurdueAcorn_Single", x - nx * 6.6, yc - ny * 6.6, rot_z=ang, min_spacing=6.0)
    # Armory / Haas east gateway acorn lamps
    for x in range(-236, -165, 20):
        try_place("Prop_Lamp_ArmoryE", "Prop_Lamp_PurdueAcorn_Double", float(x), 8.5, rot_z=0.0, min_spacing=6.0)
        try_place("Prop_Lamp_HaasE", "Prop_Lamp_PurdueAcorn_Single", float(x), -14.0, rot_z=0.0, min_spacing=6.0)

    # Illuminated pedestrian bollards accenting Krach, Waldron, Lawson & Armory entry plazas
    for bx, by in [
        (-655.0, 2.2), (-625.0, 2.2), (-575.0, 2.5), (-550.0, 2.5),
        (-367.0, -8.5), (-349.0, -8.5), (-367.0, -19.5), (-349.0, -19.5),
        (-295.0, -3.0), (-269.0, -3.0), (-232.0, 14.5), (-204.0, 14.5),
    ]:
        try_place("Prop_LightBollard", "Prop_Lamp_Pedestrian_Bollard", bx, by, min_spacing=1.5)

    # 2. Teak/Limestone & Black Steel-Slat Benches seated cleanly on paved promenade edges (facing cycle track!)
    bench_xs = [-664, -644, -618, -580, -552, -520, -496, -438, -392, -364, -352, -288, -274]
    for idx_b, bx in enumerate(bench_xs):
        yc, (tx, ty), (nx, ny) = third_st_frame(float(bx))
        ang = math.atan2(ty, tx)
        b_type = "Prop_Bench_Purdue_TeakLimestone" if idx_b % 2 == 0 else "Prop_Bench_Purdue_SteelSlat"
        # North bench facing South (towards promenade: local -Y = -N -> rot_z = ang)
        try_place("Prop_Bench_N", b_type, bx + nx * 6.8, yc + ny * 6.8, rot_z=ang, min_spacing=3.0)
        # South bench facing North (towards promenade: local -Y = +N -> rot_z = ang + pi)
        try_place("Prop_Bench_S", b_type, bx - nx * 6.8, yc - ny * 6.8, rot_z=ang + math.pi, min_spacing=3.0)
    for bx, by, rot in [(-228.0, 16.5, 0.0), (-208.0, 16.5, 0.0), (-226.0, -26.8, math.pi), (-210.0, -26.8, math.pi)]:
        try_place("Prop_Bench_Armory", "Prop_Bench_Purdue_TeakLimestone", bx, by, rot_z=rot, min_spacing=3.0)

    # 3. High-Density Student Bike Rack Hubs (Krach, Winifred Parker, Windsor, Honors, Bechtel, Hagle, Lawson, Armory!)
    bike_hubs = [
        # Krach Leadership Center south & west bike racks
        (-666.0, 5.8, 0.0, "Prop_BikeRack_Wave5"), (-662.5, 5.8, 0.0, "Prop_BikeRack_Wave5"),
        (-614.0, 5.8, 0.0, "Prop_BikeRack_Wave5"), (-610.5, 5.8, 0.0, "Prop_BikeRack_Wave5"),
        # Winifred Parker
        (-582.0, 6.2, 0.0, "Prop_BikeRack_Wave5"), (-578.5, 6.2, 0.0, "Prop_BikeRack_Wave5"),
        # Windsor Halls & Honors College North
        (-650.0, -22.5, 0.0, "Prop_BikeRack_Wave5"), (-646.5, -22.5, 0.0, "Prop_BikeRack_Wave5"),
        (-534.0, -24.0, 0.0, "Prop_BikeRack_Wave5"), (-530.5, -24.0, 0.0, "Prop_BikeRack_Wave5"),
        (-490.0, -24.0, 0.0, "Prop_BikeRack_UShape"), (-488.2, -24.0, 0.0, "Prop_BikeRack_UShape"),
        # Bechtel & Hagle Hall
        (-446.0, -4.6, 0.0, "Prop_BikeRack_UShape"), (-444.2, -4.6, 0.0, "Prop_BikeRack_UShape"),
        (-446.0, -21.0, 0.0, "Prop_BikeRack_UShape"), (-444.2, -21.0, 0.0, "Prop_BikeRack_UShape"),
        # Lawson Hall South CS bike plaza
        (-295.0, -0.5, 0.0, "Prop_BikeRack_Wave5"), (-291.5, -0.5, 0.0, "Prop_BikeRack_Wave5"),
        (-272.0, -0.5, 0.0, "Prop_BikeRack_Wave5"), (-268.5, -0.5, 0.0, "Prop_BikeRack_Wave5"),
        # Armory & Felix Haas
        (-238.0, 19.5, 0.0, "Prop_BikeRack_Wave5"), (-234.5, 19.5, 0.0, "Prop_BikeRack_Wave5"),
        (-234.0, -34.5, 0.0, "Prop_BikeRack_UShape"), (-232.2, -34.5, 0.0, "Prop_BikeRack_UShape"),
    ]
    for bx, by, rot, ptype in bike_hubs:
        try_place("Prop_BikeRack", ptype, bx, by, rot_z=rot, min_spacing=1.5)

    # 4. Campus Wayfinding Monoliths (guaranteed >= 4.5 m tree-clear sightlines!)
    for mx, my, mrot in MONOLITH_ANCHORS:
        try_place("Prop_Wayfinding", "Prop_Wayfinding_Monolith", mx, my, rot_z=mrot, min_spacing=2.5)

    # 5. Blue-Light Emergency Phone Towers (strategic student corridor visibility!)
    for bx, by in [
        (-634.0, -2.0),   # Krach / Windsor central node
        (-540.0, -14.5),  # Winifred Parker / Honors node
        (-420.0, -19.5),  # Bechtel / Hagle node
        (-302.0, -9.0),   # Lawson west corner
        (-216.0, 9.5),    # Armory south concourse
    ]:
        try_place("Prop_BlueLight", "Prop_BlueLight_EmergencyPhone", bx, by, rot_z=0.0, min_spacing=2.5)

    # 6. Paired Landfill / Recycling Stations
    for bx, by, rot in [
        (-658.0, -1.5, 0.0), (-600.0, -15.0, math.pi),
        (-536.0, -2.5, 0.0), (-484.0, -17.5, math.pi),
        (-364.0, -7.8, 0.0), (-296.0, -8.5, 0.0),
        (-272.0, -21.5, math.pi), (-218.0, 16.0, 0.0),
    ]:
        try_place("Prop_TrashStation", "Prop_TrashRecycling_Station", bx, by, rot_z=rot, min_spacing=2.5)

    # 7. Vehicle-Exclusion Bollards gating Third Street Promenade at Jischke, Russell, Waldron & University!
    bollard_gates = [
        # West entry at Martin Jischke Dr (X=-692)
        (-692.0, -10.4), (-692.0, -8.1), (-692.0, -5.8),
        # West & East sides of N Russell St (X=-470.5 & -454.0)
        (-470.5, -14.2), (-470.5, -12.0), (-470.5, -9.8),
        (-454.0, -14.8), (-454.0, -12.6), (-454.0, -10.4),
        # Waldron St North & South pedestrian gate (Granite bollards!)
        (-361.0, -25.0), (-358.5, -25.0), (-356.0, -25.0),
        (-361.0,  -2.5), (-358.5,  -2.5), (-356.0,  -2.5),
        # West side of N University St (X=-260.0)
        (-260.0, -17.0), (-260.0, -14.8), (-260.0, -12.6),
    ]
    for bi, (bx, by) in enumerate(bollard_gates):
        ptype = "Prop_Bollard_Granite" if -365.0 <= bx <= -350.0 else "Prop_Bollard_BlackSteel"
        try_place("Prop_Bollard", ptype, bx, by, min_spacing=1.2)

    # 8. Additional OSM-surveyed lamps, bike racks & bins in surrounding quads (respecting all guards)
    for p in osm_data["features"]["points"]:
        if p["precinct"] != PRECINCT_ID:
            continue
        px, py = p["xy_m"]
        # Skip inside central branded track
        if -696.0 <= px <= -256.0 and abs(py - third_st_y(px)) <= 5.5:
            continue
        cat = p["category"]
        if cat == "highway:street_lamp":
            try_place("Prop_Lamp_OSM", "Prop_Lamp_PurdueAcorn_Single", px, py, rot_z=0.0, min_spacing=6.5)
        elif cat == "amenity:bicycle_parking":
            try_place("Prop_BikeRack_OSM", "Prop_BikeRack_Wave5", px, py, rot_z=0.0, min_spacing=3.0)
        elif cat in ("amenity:waste_basket", "amenity:recycling"):
            try_place("Prop_Trash_OSM", "Prop_TrashRecycling_Station", px, py, rot_z=0.0, min_spacing=4.0)

    return counts


# ==============================================================================
# 9. MAIN BUILD ENTRYPOINT
# ==============================================================================

def main() -> None:
    log("Loading env_data_pack datasets for precinct_third_street_promenade...")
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

    # 1. Third Street Branded Cycle Track, Flanking Concrete/Brick Promenades, Sunken Bioswales & Hero Plazas
    bioswale_rects, hero_paved_rects = build_third_street_corridor(col, mats, masks)

    # 2. Surveyed OSM Walkways, Lush Midwest Turf Parcels & Arboretum Mass-Planting Mulch Beds
    build_osm_walkways_turf_and_beds(col, mats, osm_data, arb_data, masks, hero_paved_rects, bioswale_rects)

    # 3. 100% Linked Arboretum Foliage + Bioswale Plantings + Grates/Mulch Rings
    veg_stats = place_all_vegetation(col, foliage, arb_data, foliage_manifest, masks, bioswale_rects, hero_paved_rects)
    log(f"Placed foliage instances: {veg_stats}")

    # 4. 100% Linked Purdue Street Furniture & Infrastructure
    prop_stats = place_street_furniture(col, props, osm_data, masks, bioswale_rects, hero_paved_rects)
    log(f"Placed prop instances ({sum(prop_stats.values())} total): {prop_stats}")

    # Normalize relative POSIX links and save with relative_remap=False
    for lib in bpy.data.libraries:
        lib.filepath = lib.filepath.replace("\\", "/")
        assert lib.filepath.startswith("//"), f"Non-relative library path: {lib.filepath}"

    static_faces = sum(len(o.data.polygons) for o in col.objects if o.type == "MESH" and o.data)
    inst_count = sum(1 for o in col.objects if o.type == "EMPTY" and o.instance_type == "COLLECTION")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True, relative_remap=False)
    log(f"SAVED {OUT_BLEND} | static_faces={static_faces:,} | instances={inst_count:,} | libs={[l.filepath for l in bpy.data.libraries]}")


if __name__ == "__main__":
    main()
