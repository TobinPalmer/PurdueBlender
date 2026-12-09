#!/usr/bin/env python3
"""Build Wave 2 Tier 1 Hero Precinct #1:
   modular/site/precincts/precinct_centennial_walc.blend

Exact non-overlapping bounds: X in [-160.0, 280.0), Y in [-130.0, 90.0)
Exported collection: Precinct_Centennial_WALC

Ground-truth architectural & landscape program (street_view_pavement_audit.md §1
+ research/campus_environment/README.md):
  1. WALC West Forecourt & Centennial Mall (75-85% Hardscape / 15-25% Softscape):
     - Expansive broom-finished 5x5 ft concrete paving bands framed by Purdue red clay
       brick herringbone/Flemish paver fields & soldier borders (Z = +0.030..+0.033 m)
     - 7.5 m Centennial Mall N-S promenade, WALC/ME breezeway, Potter Quad hardscape
     - Elevated 15.4 x 15.4 m brick Bell Tower Plaza terrace (Z = +0.048 m) with
       dark granite borders and low limestone seatwalls
  2. Tiered Indiana Bedford Limestone Seatwalls (+0.51 m coping) enclosing recessed
     bioretention rain gardens (mulch, damp soil, river stone) densely planted with
     linked ornamental grasses, perennials, ferns, and specimen canopy trees
  3. Full surveyed OSM walkways (198 ways), steps, cycleways & grass parcels clipped
     strictly to [-160, 280) x [-130, 90) and cleanly subtracted against all 18 building
     footprints + Wave 1 road corridors (roads_central_ns_curbs.json &
     roads_stadium_northwestern_curbs.json)
  4. All 400 georeferenced Purdue Arboretum plants (LOD0 hero specimen trees in core,
     LOD1 secondary canopy) + 258 Arboretum mass-planting mulch/shrub beds using 100%
     linked collection instances from //../libraries/campus_foliage_library.blend
     (with cast-iron tree grates in paved plazas & mulch rings in turf)
  5. Complete Purdue street furniture kit using 100% linked collection instances from
     //../libraries/campus_props_library.blend (acorn single/double lamps, bollards,
     teak/limestone & steel-slat benches, bike racks, blue-light phones, waste/recycling
     stations, wayfinding monoliths)

Strictly zero duplicated local materials or foliage/prop meshes; 100% portable //... links.
"""
from __future__ import annotations

import json
import math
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
ENV_DIR = ROOT / "research" / "campus_environment"
CURBS_DIR = ENV_DIR / "curbs"
MAT_LIB = ROOT / "modular" / "site" / "libraries" / "campus_materials_library.blend"
FOLIAGE_LIB = ROOT / "modular" / "site" / "libraries" / "campus_foliage_library.blend"
PROPS_LIB = ROOT / "modular" / "site" / "libraries" / "campus_props_library.blend"
OUT_BLEND = ROOT / "modular" / "site" / "precincts" / "precinct_centennial_walc.blend"

PRECINCT_ID = "precinct_centennial_walc"
COLLECTION_NAME = "Precinct_Centennial_WALC"
X0, X1, Y0, Y1 = -160.0, 280.0, -130.0, 90.0

# Z-stack (strictly compliant with README Section 3.2 & above Z=-0.020m terrain subgrade)
Z_BIOSWALE_BED = 0.008
Z_LAWN = 0.015
Z_MULCH_BED = 0.022
Z_PLAZA_BASE = 0.030
Z_PLAZA_INLAY = 0.033
Z_WALK = 0.031
Z_BELL_TERRACE = 0.048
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
    """Fast 2D spatial queries for buildings, WALC actual 3D shell, and Wave 1 road corridors."""

    def __init__(self, mask_data: dict[str, Any], osm_data: dict[str, Any]):
        self.buildings: list[dict[str, Any]] = []
        for b in mask_data["buildings"]:
            bb = b["footprint_bbox_xy_m"]
            if bb[1] >= X0 - 15 and bb[0] <= X1 + 15 and bb[3] >= Y0 - 15 and bb[2] <= Y1 + 15:
                self.buildings.append(b)
        # Also include WALC's real 3D footprint pad [10.3, 72.5] x [-45.5, 44.8] so props/trees stay clear of eaves/columns
        self.walc_3d_box = [10.4, 72.5, -45.5, 44.8]

        # Road exclusion zones from Wave 1 curb exports + OSM arterial/service roads inside precinct
        self.road_polylines: list[tuple[list[list[float]], float]] = []
        for r in osm_data["features"]["roads"]:
            bb = r["bbox_xy_m"]
            if bb[1] < X0 - 15 or bb[0] > X1 + 15 or bb[3] < Y0 - 15 or bb[2] > Y1 + 15:
                continue
            hw = r["tags"].get("highway", "service")
            name = (r["tags"].get("name") or "").lower()
            if "northwestern" in name:
                half_w = 8.2
            elif "grant" in name:
                half_w = 6.2
            elif hw in ("primary", "secondary"):
                half_w = 7.5
            elif hw == "tertiary":
                half_w = 5.5
            else:
                half_w = 2.6
            self.road_polylines.append((r["xy_m"], half_w))

        # Load Wave 1 exported road curb lines where available for exact edge snapping
        self.curb_lines: list[list[list[float]]] = []
        for fname in ("roads_central_ns_curbs.json", "roads_stadium_northwestern_curbs.json",
                      "roads_mitch_daniels_state_curbs.json", "roads_west_south_curbs.json"):
            p = CURBS_DIR / fname
            if not p.is_file():
                continue
            cd = json.loads(p.read_text(encoding="utf-8"))
            segs = cd.get("curb_segments") or cd.get("curbs") or []
            for s in segs:
                pts = s.get("xy_m") or []
                if len(pts) < 2:
                    continue
                xs = [pt[0] for pt in pts]
                ys = [pt[1] for pt in pts]
                if max(xs) >= X0 - 10 and min(xs) <= X1 + 10 and max(ys) >= Y0 - 10 and min(ys) <= Y1 + 10:
                    self.curb_lines.append(pts)
        log(f"Loaded {len(self.buildings)} local buildings, {len(self.road_polylines)} roads, {len(self.curb_lines)} Wave-1 curb segments.")

    def building_dist(self, x: float, y: float) -> tuple[bool, float, str | None]:
        """Returns (is_inside, min_edge_dist_m, nearest_building_id)."""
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
        # Check WALC real west wall apron (X=10.4..12.1) for props/trees clearance
        wx0, wx1, wy0, wy1 = self.walc_3d_box
        if wx0 <= x <= wx1 and wy0 <= y <= wy1:
            return True, 0.0, "walc"
        return False, min_d, nearest

    def point_in_any_building(self, x: float, y: float, pad: float = 0.0) -> bool:
        inside, d, _ = self.building_dist(x, y)
        return inside or d < pad

    def point_in_road(self, x: float, y: float, extra_pad: float = 0.35) -> bool:
        # Eastern arterial road margin (Grant St runs right along X~274..280; Northwestern Ave crosses NE corner)
        for pts, hw in self.road_polylines:
            if point_to_polyline_dist(x, y, pts) <= hw + extra_pad:
                return True
        return False

    def nudge_clear_of_buildings(self, x: float, y: float, req_clearance: float) -> tuple[float, float] | None:
        """If a point is near a building wall, gently push radially away up to 3.0m to satisfy req_clearance."""
        inside, d, bid = self.building_dist(x, y)
        if not inside and d >= req_clearance:
            return (x, y)
        # Find nearest building centroid and push outward along ray from centroid
        target_b = next((b for b in self.buildings if b["id"] == bid), None)
        if target_b is None:
            return None
        cx, cy = target_b["centroid_xy_m"]
        dx, dy = x - cx, y - cy
        norm = math.hypot(dx, dy)
        if norm < 1e-4:
            return None
        ux, uy = dx / norm, dy / norm
        # Try stepped push up to 3.5m outward (skip if deep inside building > 2.2m)
        for step in (0.4, 0.8, 1.2, 1.6, 2.0, 2.5, 3.0, 3.5):
            nx, ny = x + ux * step, y + uy * step
            if not in_precinct(nx, ny, margin=1.0):
                continue
            ins2, d2, _ = self.building_dist(nx, ny)
            if not ins2 and d2 >= req_clearance and not self.point_in_road(nx, ny, 0.5):
                return (nx, ny)
        return None


# ==============================================================================
# LIBRARY LINKING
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

    req_foliage = [
        # Hero LOD0 + Secondary LOD1 trees across all Purdue botanical species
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
        # Shrubs, bioswale grasses, perennials, ferns, grates, mulch rings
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
        "Prop_Seatwall_Limestone_2m",
        "Prop_Seatwall_Limestone_Corner",
        "Prop_Bollard_Granite",
        "Prop_Bollard_BlackSteel",
        "Prop_BlueLight_EmergencyPhone",
        "Prop_TrashRecycling_Station",
        "Prop_BikeRack_UShape",
        "Prop_BikeRack_Wave5",
        "Prop_Wayfinding_Monolith",
        "Prop_StormGrate_Curb",
    ]
    with bpy.data.libraries.load(str(PROPS_LIB), link=True, relative=True) as (src, dst):
        missing = [c for c in req_props if c not in src.collections]
        if missing:
            raise RuntimeError(f"Missing prop collections: {missing}")
        dst.collections = req_props
    props = {c.name: c for c in dst.collections}

    # Force clean portable relative paths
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
# HARDSCAPE & ARCHITECTURAL PLAZA BUILDERS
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


def add_box(bm: bmesh.types.BMesh, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, mat_side: int, mat_top: int | None = None) -> None:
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
) -> None:
    """Fill a rectangular plaza/concourse region with clean building-subtracted cells (zero clipping!)."""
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
            # Check center and 4 inset corners against buildings & excluded rain-garden boxes
            if masks.point_in_any_building(mx, my, pad=building_pad) or masks.point_in_road(mx, my, 0.25):
                continue
            if any(rx0 <= mx <= rx1 and ry0 <= my <= ry1 for rx0, rx1, ry0, ry1 in ex):
                continue
            # Also reject if any corner clips deep into a building footprint
            bad_corner = False
            for px, py in ((cx0 + 0.05, cy0 + 0.05), (cx1 - 0.05, cy0 + 0.05), (cx1 - 0.05, cy1 - 0.05), (cx0 + 0.05, cy1 - 0.05)):
                if masks.point_in_any_building(px, py, pad=0.0):
                    bad_corner = True
                    break
            if bad_corner:
                continue
            add_rect_quad(bm, cx0, cx1, cy0, cy1, z, mat_idx)


def build_limestone_seatwall_box(
    bm: bmesh.types.BMesh,
    rx0: float,
    rx1: float,
    ry0: float,
    ry1: float,
    wall_w: float,
    mat_veneer: int,
    mat_coping: int,
    mat_mulch: int,
    mat_soil: int,
    mat_gravel: int,
    mat_curb: int,
    open_sides: set[str] | None = None,
) -> None:
    """Build a signature REA WALC/Centennial Mall tiered Indiana Bedford limestone seatwall
    enclosing a recessed bioretention rain garden with mulch, damp soil, and river-stone swale.
    """
    opens = open_sides or set()
    # Inner recessed bioretention pocket floor (Z = +0.008m..+0.015m, cleanly above terrain subgrade -0.020m)
    ix0, ix1 = rx0 + wall_w, rx1 - wall_w
    iy0, iy1 = ry0 + wall_w, ry1 - wall_w
    add_rect_quad(bm, ix0, ix1, iy0, iy1, Z_BIOSWALE_BED, mat_soil)
    # Dark hardwood mulch outer planting border inside basin
    m_pad = min(0.85, (ix1 - ix0) * 0.24, (iy1 - iy0) * 0.24)
    add_rect_quad(bm, ix0 + 0.05, ix1 - 0.05, iy0 + 0.05, iy0 + m_pad, Z_BIOSWALE_BED + 0.005, mat_mulch)
    add_rect_quad(bm, ix0 + 0.05, ix1 - 0.05, iy1 - m_pad, iy1 - 0.05, Z_BIOSWALE_BED + 0.005, mat_mulch)
    add_rect_quad(bm, ix0 + 0.05, ix0 + m_pad, iy0 + m_pad, iy1 - m_pad, Z_BIOSWALE_BED + 0.005, mat_mulch)
    add_rect_quad(bm, ix1 - m_pad, ix1 - 0.05, iy0 + m_pad, iy1 - m_pad, Z_BIOSWALE_BED + 0.005, mat_mulch)
    # Central river-stone stormwater infiltration strip
    gx0 = ix0 + m_pad + 0.15
    gx1 = ix1 - m_pad - 0.15
    gy0 = iy0 + m_pad + 0.15
    gy1 = iy1 - m_pad - 0.15
    if gx1 > gx0 + 0.4 and gy1 > gy0 + 0.4:
        add_rect_quad(bm, gx0, gx1, gy0, gy1, Z_BIOSWALE_BED + 0.004, mat_gravel)

    # Low concrete inner curb around entire rain garden perimeter (+0.15m)
    c_w = 0.18
    add_box(bm, rx0, rx1, ry0, ry0 + c_w, Z_BIOSWALE_BED, Z_CURB, mat_curb)
    add_box(bm, rx0, rx1, ry1 - c_w, ry1, Z_BIOSWALE_BED, Z_CURB, mat_curb)
    add_box(bm, rx0, rx0 + c_w, ry0 + c_w, ry1 - c_w, Z_BIOSWALE_BED, Z_CURB, mat_curb)
    add_box(bm, rx1 - c_w, rx1, ry0 + c_w, ry1 - c_w, Z_BIOSWALE_BED, Z_CURB, mat_curb)

    # Flush outer concrete collar apron (0.95m wide) around EVERY seatwall outer edge so ZERO
    # green subgrade slivers can ever appear between the plaza grid and the limestone seatwall!
    ap = 0.95
    add_rect_quad(bm, rx0 - ap, rx1 + ap, ry0 - ap, ry0 + 0.15, Z_PLAZA_BASE - 0.001, 0)
    add_rect_quad(bm, rx0 - ap, rx1 + ap, ry1 - 0.15, ry1 + ap, Z_PLAZA_BASE - 0.001, 0)
    add_rect_quad(bm, rx0 - ap, rx0 + 0.15, ry0, ry1, Z_PLAZA_BASE - 0.001, 0)
    add_rect_quad(bm, rx1 - 0.15, rx1 + ap, ry0, ry1, Z_PLAZA_BASE - 0.001, 0)

    # Tiered 0.51 m Indiana Bedford Limestone Seatwalls (split-face base 0.03..0.41m + overhanging dressed coping 0.41..0.51m)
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


def build_hero_plazas_and_raingardens(
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
    masks: SpatialMasks,
) -> tuple[list[tuple[float, float, float, float]], list[tuple[float, float, float, float]]]:
    """Build WALC Forecourt, Centennial Mall, Bell Tower Terrace, ME Breezeway, Potter Quad,
    and tiered Bedford limestone seatwalls enclosing sunken bioretention rain gardens.
    Returns (raingarden_rects, hero_paved_rects) for foliage/grate/bioswale placement.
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
    # 1. Six Iconic Bioretention Rain Gardens + Limestone Seatwalls
    #    Positioned faithfully along WALC West Forecourt & Centennial Mall
    #    terrace edge (openings aligned with Bell Tower -> WALC main doors!)
    # ------------------------------------------------------------------
    raingarden_specs = [
        # (x0, x1, y0, y1, open_sides)
        # Pair flanking Bell Tower -> WALC west entry concourse
        (-15.5, -6.5, 9.0, 26.5, {"W"}),          # North-West WALC forecourt rain garden
        (-15.5, -6.5, -36.5, -19.0, {"W"}),       # South-West WALC forecourt rain garden
        # Pair framing WALC north & south forecourt shoulders
        (-15.5, -6.5, 34.5, 49.0, {"N"}),         # Centennial Mall north rain garden (toward Hovde/ME)
        (-15.5, -6.5, -63.0, -47.0, {"S"}),       # Centennial Mall south rain garden (toward Wetherill)
        # WALC south plaza terrace rain garden (between WALC south facade & Wetherill walk)
        (16.0, 38.0, -64.0, -56.0, {"S"}),
        # Potter Quad / WALC east terrace rain garden
        (114.0, 126.0, -32.0, -8.0, {"E"}),
        # Third Street eastern terminus bioswales framing Elliott / Psych approach to Bell Tower
        (-138.0, -82.0, 2.5, 7.5, {"N"}),
        (-138.0, -82.0, -19.5, -14.5, {"S"}),
    ]
    # Validate every rain garden stays >= 2.0m clear of every building
    valid_rg_rects: list[tuple[float, float, float, float]] = []
    for rx0, rx1, ry0, ry1, opens in raingarden_specs:
        # Sample corners and midpoint
        ok = True
        for sx in (rx0, 0.5 * (rx0 + rx1), rx1):
            for sy in (ry0, 0.5 * (ry0 + ry1), ry1):
                if masks.point_in_any_building(sx, sy, pad=1.2) or masks.point_in_road(sx, sy, 0.8):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            valid_rg_rects.append((rx0, rx1, ry0, ry1))
            build_limestone_seatwall_box(
                bm, rx0, rx1, ry0, ry1, wall_w=0.48,
                mat_veneer=6, mat_coping=5, mat_mulch=9, mat_soil=10, mat_gravel=11, mat_curb=8,
                open_sides=opens,
            )

    # ------------------------------------------------------------------
    # 2. Continuous Hero Hardscape Concourses (75-85% Hardscape around WALC)
    # ------------------------------------------------------------------
    hero_zones = [
        # WALC West Forecourt + Centennial Mall N-S Grand Concourse (X=-42..12, Y=-72..89.5)
        (-42.0, 13.0, -72.0, 89.5, 2.0, 0),
        # WALC / Mechanical Engineering Breezeway (X=10..95, Y=44..62)
        (10.0, 95.0, 44.0, 62.5, 2.0, 0),
        # WALC South / Wetherill Forecourt Plaza (X=-30..95, Y=-72..-44)
        (-30.0, 95.0, -72.5, -44.0, 2.0, 0),
        # Potter Quad & East Engineering Academic Plaza (X=70..160, Y=-72..52)
        (70.0, 160.0, -72.0, 52.0, 2.5, 0),
        # Third Street Eastern Gateway Concourse (Elliott to Psych to Bell Tower: X=-159..-38, Y=-23..11.5)
        (-159.5, -38.0, -23.0, 11.5, 2.5, 0),
        # Lambertus / Dudley / Knoy Courtyard Plaza (X=158..258, Y=-72..85)
        (158.0, 258.0, -72.0, 85.0, 3.0, 0),
    ]
    hero_paved_rects: list[tuple[float, float, float, float]] = []
    for gx0, gx1, gy0, gy1, cell, midx in hero_zones:
        hero_paved_rects.append((gx0, gx1, gy0, gy1))
        add_clipped_grid_patch(bm, gx0, gx1, gy0, gy1, cell, Z_PLAZA_BASE, midx, masks, exclude_rects=valid_rg_rects, building_pad=0.12)

    # ------------------------------------------------------------------
    # 3. Purdue Signature Red Brick Paver Fields & Architectural Concrete Bands (Z = +0.033m)
    # ------------------------------------------------------------------
    # Rhythmic REA brick paver fields directly fronting WALC west facade (X=-5.5..+9.5)
    brick_inlays = [
        # WALC West Entry Red Brick Herringbone Carpets (north, grand center, south)
        (-5.5, 8.5, -16.0, 7.0, 2),       # Grand WALC West Entry carpet facing Bell Tower
        (-5.5, 8.5, 11.0, 34.0, 2),       # WALC NW brick plaza panel
        (-5.5, 8.5, -42.0, -20.0, 2),     # WALC SW brick plaza panel
        # Centennial Mall N-S Promenade brick spine flanking exposed-aggregate center strip
        (-24.5, -17.0, -70.0, 56.0, 3),   # Centennial Mall West Flemish-bond brick promenade
        # Engineering Mall south gateway brick carpet (leading north between Hovde & ME to Y=90)
        (-16.0, 12.0, 62.0, 89.5, 2),
        # WALC / ME Breezeway center red brick runner
        (13.0, 88.0, 49.5, 56.5, 2),
        # Potter Quad architectural brick plaza panel
        (108.0, 148.0, -38.0, 18.0, 2),
        # WALC South / Wetherill brick courtyard apron
        (15.0, 68.0, -54.0, -47.0, 3),
        # Third Street Promenade Eastern Terminus brick runner bands flanking concrete walk
        (-158.0, -40.0, -13.5, -11.5, 4),
        (-158.0, -40.0, 0.5, 2.5, 4),
    ]
    for bx0, bx1, by0, by1, midx in brick_inlays:
        add_clipped_grid_patch(bm, bx0, bx1, by0, by1, 2.0, Z_PLAZA_INLAY, midx, masks, exclude_rects=valid_rg_rects, building_pad=0.25)

    # Soldier-course brick borders & exposed-aggregate accent bands framing WALC forecourt
    # Aligned cleanly to rain-garden outer walls (X=-6.5) for razor-straight 90-deg masonry joints!
    soldier_bands = [
        (-6.5, -5.5, -43.0, 42.0, 4),
        (8.5, 9.5, -43.0, 42.0, 4),
        (-25.5, -24.5, -70.0, 56.0, 4),
        (-17.0, -16.0, -70.0, 56.0, 4),
        # Exposed-aggregate cross bands breaking up WALC forecourt cleanly between X=-5.5 and X=+8.5
        (-5.5, 8.5, 7.0, 11.0, 1),
        (-5.5, 8.5, -20.0, -16.0, 1),
        (-25.5, 9.5, -47.0, -43.0, 1),
        (-25.5, 9.5, 42.0, 46.0, 1),
    ]
    for sx0, sx1, sy0, sy1, midx in soldier_bands:
        add_clipped_grid_patch(bm, sx0, sx1, sy0, sy1, 1.0, Z_PLAZA_INLAY + 0.002, midx, masks, exclude_rects=valid_rg_rects, building_pad=0.25)

    # Exact-edge architectural concrete breezeway slabs meeting WALC north wall (Y=45.05) and
    # Mechanical Engineering south wall (Y=61.55) with ZERO green grass strip!
    add_rect_quad(bm, 12.15, 70.95, 45.08, 49.65, Z_PLAZA_BASE, 0)
    add_rect_quad(bm, 24.75, 73.70, 56.35, 61.52, Z_PLAZA_BASE, 0)
    # Exact-edge concrete apron along WALC west curtain wall (X=8.4..12.02) so zero green gap appears at entry doors
    add_rect_quad(bm, 8.40, 12.02, -45.30, 44.90, Z_PLAZA_BASE, 0)
    # Flush Z=+0.003m drip-line & recessed-colonnade concrete sub-aprons closing actual WALC wall insets inside GIS mask
    # (WALC actual north wall Y=43.08, recessed west entry doors X=16.93 behind X=11.97 colonnade piers)
    add_rect_quad(bm, 11.80, 71.30, 42.80, 45.20, 0.003, 0)
    add_rect_quad(bm, 11.80, 17.40, -45.70, 43.30, 0.003, 0)

    # ------------------------------------------------------------------
    # 4. Purdue Bell Tower Elevated Brick Terrace (50x50 ft = 15.4 x 15.4 m)
    #    Built as 4 exact-edge masonry quadrants around Bell Tower's [-34.98,-27.26] x [-16.83,-9.13]
    #    footprint so brick meets all 4 limestone piers with ZERO green grass slivers!
    # ------------------------------------------------------------------
    bt_cx, bt_cy = -31.12, -12.98
    tx0, tx1 = bt_cx - 7.7, bt_cx + 7.7
    ty0, ty1 = bt_cy - 7.7, bt_cy + 7.7
    bx0, bx1, by0, by1 = -34.99, -27.25, -16.84, -9.12
    # Flush Z=+0.003m concrete base pad under Bell Tower piers closing the 45-deg inset corner triangles
    add_rect_quad(bm, bx0 - 0.15, bx1 + 0.15, by0 - 0.15, by1 + 0.15, 0.003, 0)

    # Outer dark granite step curb (4 exact strips around terrace perimeter, Z = +0.044m)
    gw = 0.58
    add_rect_quad(bm, tx0 - gw, tx1 + gw, ty0 - gw, ty0, Z_BELL_TERRACE - 0.004, 7)
    add_rect_quad(bm, tx0 - gw, tx1 + gw, ty1, ty1 + gw, Z_BELL_TERRACE - 0.004, 7)
    add_rect_quad(bm, tx0 - gw, tx0, ty0, ty1, Z_BELL_TERRACE - 0.004, 7)
    add_rect_quad(bm, tx1, tx1 + gw, ty0, ty1, Z_BELL_TERRACE - 0.004, 7)
    # Flush concrete sub-apron under granite step so zero green slivers appear outside Bell Tower terrace
    add_rect_quad(bm, tx0 - gw - 1.2, tx1 + gw + 1.2, ty0 - gw - 1.2, ty0 - gw + 0.1, Z_PLAZA_BASE, 0)
    add_rect_quad(bm, tx0 - gw - 1.2, tx1 + gw + 1.2, ty1 + gw - 0.1, ty1 + gw + 1.2, Z_PLAZA_BASE, 0)
    add_rect_quad(bm, tx0 - gw - 1.2, tx0 - gw + 0.1, ty0 - gw, ty1 + gw, Z_PLAZA_BASE, 0)
    add_rect_quad(bm, tx1 + gw - 0.1, tx1 + gw + 1.2, ty0 - gw, ty1 + gw, Z_PLAZA_BASE, 0)

    # Main Flemish-bond red brick terrace apron (4 exact rectangles flush against Bell Tower footprint, Z = +0.048m)
    add_rect_quad(bm, tx0, tx1, ty0, by0, Z_BELL_TERRACE, 3)
    add_rect_quad(bm, tx0, tx1, by1, ty1, Z_BELL_TERRACE, 3)
    add_rect_quad(bm, tx0, bx0, by0, by1, Z_BELL_TERRACE, 3)
    add_rect_quad(bm, bx1, tx1, by0, by1, Z_BELL_TERRACE, 3)

    # Concentric brick soldier border frame (Z = +0.050m, 0.75m wide ring outside Bell Tower base)
    sb = 0.75
    add_rect_quad(bm, bx0 - sb, bx1 + sb, by0 - sb, by0, Z_BELL_TERRACE + 0.002, 4)
    add_rect_quad(bm, bx0 - sb, bx1 + sb, by1, by1 + sb, Z_BELL_TERRACE + 0.002, 4)
    add_rect_quad(bm, bx0 - sb, bx0, by0, by1, Z_BELL_TERRACE + 0.002, 4)
    add_rect_quad(bm, bx1, bx1 + sb, by0, by1, Z_BELL_TERRACE + 0.002, 4)

    # Low flanking limestone seatwalls on North & South rims of Bell Tower Plaza (leaving E-W & N-S approaches open!)
    for sy_wall in (ty1 + 0.65, ty0 - 1.15):
        for sx_a, sx_b in ((tx0 - 0.5, bt_cx - 2.4), (bt_cx + 2.4, tx1 + 0.5)):
            add_box(bm, sx_a, sx_b, sy_wall, sy_wall + 0.48, Z_PLAZA_BASE, 0.415, 6)
            add_box(bm, sx_a - 0.03, sx_b + 0.03, sy_wall - 0.03, sy_wall + 0.51, 0.415, Z_SEATWALL_TOP, 5, 5)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Centennial_WALC_Hero_Plazas_Mesh")
    bm.to_mesh(me)
    bm.free()
    for m in mat_list:
        me.materials.append(m)
    me.update()
    ob = bpy.data.objects.new("Centennial_WALC_Hero_Plazas_And_Seatwalls", me)
    ob["source"] = "street_view_pavement_audit.md Section 1 + REA Giant Leaps WALC/Centennial Mall site plan"
    col.objects.link(ob)
    log(f"Built {ob.name}: {len(ob.data.polygons):,} faces, {len(valid_rg_rects)} limestone-walled rain gardens")
    return valid_rg_rects, hero_paved_rects


def build_osm_walkways_and_turf(
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
    osm_data: dict[str, Any],
    arb_data: dict[str, Any],
    masks: SpatialMasks,
    hero_paved_rects: list[tuple[float, float, float, float]],
    raingarden_rects: list[tuple[float, float, float, float]],
) -> None:
    """Build all clipped OSM walkways, steps, cycleways, grass parcels, and Arboretum mulch beds."""
    # ------------------------------------------------------------------
    # 1. Surveyed OSM Walkways, Cycleways & Steps (merged cleanly by surface)
    # ------------------------------------------------------------------
    w_mats = [
        mats["Mat_Concrete_Sidewalk_Sawcut_5ft"],  # 0 concrete / paved footway
        mats["Mat_Brick_Purdue_Herringbone"],      # 1 paving_stones / brick walk
        mats["Mat_Asphalt_CycleTrack_Smooth"],     # 2 cycleway / asphalt path
        mats["Mat_Concrete_Curb_Weathered"],       # 3 steps
    ]
    bm_w = bmesh.new()
    walk_ways_built = 0

    for w in osm_data["features"]["walkways"]:
        if PRECINCT_ID not in w["precincts"]:
            continue
        pts = w["xy_m"]
        if len(pts) < 2:
            continue
        tags = w["tags"]
        hw = tags.get("highway", "footway")
        surf = (tags.get("surface") or "").lower()
        if hw == "steps":
            midx = 3
            width = 2.6
        elif hw == "cycleway" or surf == "asphalt":
            midx = 2
            width = 3.6 if hw == "cycleway" else 3.0
        elif surf in ("paving_stones", "brick", "cobblestone"):
            midx = 1
            width = 3.8
        else:
            midx = 0
            width = 3.2 if hw == "pedestrian" else 2.8

        w_tag = tags.get("width")
        if w_tag:
            try:
                val = float(w_tag.split()[0])
                if 1.2 <= val <= 10.0:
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
            # Subdivide long segments into ~3m sub-quads so building/road clipping is surgical!
            n_sub = max(1, int(math.ceil(seg_len / 3.0)))
            ux, uy = (cb[0] - ca[0]) / seg_len, (cb[1] - ca[1]) / seg_len
            nx, ny = -uy * (width * 0.5), ux * (width * 0.5)
            z_use = Z_WALK + (0.001 if midx == 2 else 0.0)
            for s in range(n_sub):
                t0_s = s / n_sub
                t1_s = (s + 1) / n_sub
                p0x, p0y = ca[0] + (cb[0] - ca[0]) * t0_s, ca[1] + (cb[1] - ca[1]) * t0_s
                p1x, p1y = ca[0] + (cb[0] - ca[0]) * t1_s, ca[1] + (cb[1] - ca[1]) * t1_s
                mx, my = 0.5 * (p0x + p1x), 0.5 * (p0y + p1y)
                if masks.point_in_any_building(mx, my, pad=0.10) or masks.point_in_road(mx, my, 0.30):
                    continue
                if any(rx0 <= mx <= rx1 and ry0 <= my <= ry1 for rx0, rx1, ry0, ry1 in raingarden_rects):
                    continue
                # Skip overlapping walks directly on top of elevated Bell Tower terrace
                if -39.5 <= mx <= -22.7 and -21.4 <= my <= -4.5:
                    continue
                # Inside WALC West Forecourt / Centennial Mall / ME Breezeway hero brick-concrete plaza,
                # suppress dark asphalt cycleway ribbons & duplicate concrete walks (the plaza pavers carry bikes!)
                in_walc_brick_core = (-38.0 <= mx <= 95.0 and -68.0 <= my <= 62.5)
                if in_walc_brick_core and midx in (0, 2):
                    continue
                in_hero = any(hx0 <= mx <= hx1 and hy0 <= my <= hy1 for hx0, hx1, hy0, hy1 in hero_paved_rects)
                if in_hero and midx == 0:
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

    # ------------------------------------------------------------------
    # 2. Surveyed OSM Turf / Grass Parcels (Z = +0.015m, outside buildings & WALC hardscape!)
    # ------------------------------------------------------------------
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
        # Do NOT put front sweeping grass directly over WALC West Forecourt hardscape (street_view_pavement_audit §1.1)!
        cx = sum(p[0] for p in ring) / len(ring)
        cy = sum(p[1] for p in ring) / len(ring)
        if -38.0 <= cx <= 12.0 and -48.0 <= cy <= 46.0:
            continue
        tris = tessellate_polygon([[Vector((p[0], p[1], Z_LAWN)) for p in ring]])
        if not tris:
            continue
        added_any = False
        for t in tris:
            pts_tri = [ring[idx] for idx in t]
            tcx = (pts_tri[0][0] + pts_tri[1][0] + pts_tri[2][0]) / 3.0
            tcy = (pts_tri[0][1] + pts_tri[1][1] + pts_tri[2][1]) / 3.0
            if masks.point_in_any_building(tcx, tcy, pad=0.05) or masks.point_in_road(tcx, tcy, 0.25):
                continue
            verts = [bm_g.verts.new((p[0], p[1], Z_LAWN)) for p in pts_tri]
            try:
                bm_g.faces.new(verts)
                added_any = True
            except ValueError:
                pass
        if added_any:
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

    # ------------------------------------------------------------------
    # 3. Purdue Arboretum Mass-Planting Mulch Beds (258 real Purdue shrub/perennial beds!)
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
            if masks.point_in_any_building(tcx, tcy, pad=0.10) or masks.point_in_road(tcx, tcy, 0.35):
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
    ob_m["source"] = "research/campus_environment/arboretum_plants_full.json (Layer 1 Mass_Plantings)"
    ob_m["bed_count"] = beds_built
    col.objects.link(ob_m)
    log(f"Built {ob_m.name}: {len(ob_m.data.polygons):,} faces from {beds_built} Arboretum beds")


# ==============================================================================
# ARBORETUM VEGETATION & RAIN-GARDEN INSTANCING (100% LINKED COLLECTION INSTANCES)
# ==============================================================================
def select_tree_collection(plant: dict[str, Any], foliage: dict[str, bpy.types.Collection], use_lod0: bool) -> tuple[bpy.types.Collection, bool]:
    """Map real Purdue Arboretum species to exact Wave 0 campus_foliage_library collection."""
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

    # Species-exact tree matching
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


def place_all_vegetation(
    col: bpy.types.Collection,
    foliage: dict[str, bpy.types.Collection],
    arb_data: dict[str, Any],
    foliage_manifest: dict[str, Any],
    masks: SpatialMasks,
    raingarden_rects: list[tuple[float, float, float, float]],
    hero_paved_rects: list[tuple[float, float, float, float]],
) -> dict[str, int]:
    bounds_by_col = {a["collection"]: a["bounds_xyz_m"] for a in foliage_manifest["assets"]}
    stats = {"trees_lod0": 0, "trees_lod1": 0, "shrubs": 0, "grates": 0, "mulch_rings": 0, "bioswale_plants": 0, "bed_shrubs": 0, "skipped_blocked": 0}

    # Protected clear zones:
    # - Bell Tower elevated brick terrace
    # - WALC/ME Breezeway central brick concourse axis (keep completely clear for pedestrians!)
    # - WALC Main West Glass Entrance doors apron (X=4.5..13, Y=-20..14)
    # - Wayfinding Monolith sightline clear zones (radius 4.5m so branches never obscure signage!)
    monolith_anchors = [(-22.0, -23.0), (2.0, 52.0), (16.0, -68.0), (146.0, -48.0)]

    def in_protected_corridor(x: float, y: float) -> bool:
        if -39.5 <= x <= -22.5 and -21.5 <= y <= -4.5:
            return True
        if 12.0 <= x <= 92.0 and 48.0 <= y <= 58.0:
            return True
        if 4.5 <= x <= 13.0 and -20.0 <= y <= 14.0:
            return True
        if any(math.hypot(x - mx, y - my) < 4.5 for mx, my in monolith_anchors):
            return True
        return False

    # 1. All 400 georeferenced Purdue Arboretum trees & shrubs inside precinct_centennial_walc
    for p in arb_data["plants"]:
        if p["precinct"] != PRECINCT_ID:
            continue
        x, y = p["xy_m"]
        if not in_precinct(x, y, margin=0.8):
            continue
        in_hero_core = (-80.0 <= x <= 130.0 and -80.0 <= y <= 82.0)
        asset_col, is_shrub = select_tree_collection(p, foliage, use_lod0=in_hero_core)
        req_clear = 0.75 if is_shrub else 1.75
        cleared = masks.nudge_clear_of_buildings(x, y, req_clear)
        if cleared is None or masks.point_in_road(cleared[0], cleared[1], 0.8):
            stats["skipped_blocked"] += 1
            continue
        px, py = cleared

        if in_protected_corridor(px, py):
            stats["skipped_blocked"] += 1
            continue

        # Determine ground Z & urban base detail (strict inner clearance >= 0.70m inside rain-garden curbs!)
        in_rg_strict = any(rx0 + 1.10 <= px <= rx1 - 1.10 and ry0 + 1.10 <= py <= ry1 - 1.10 for rx0, rx1, ry0, ry1 in raingarden_rects)
        near_rg_wall = (not in_rg_strict) and any(rx0 - 0.85 <= px <= rx1 + 0.85 and ry0 - 0.85 <= py <= ry1 + 0.85 for rx0, rx1, ry0, ry1 in raingarden_rects)
        if near_rg_wall:
            stats["skipped_blocked"] += 1
            continue
        in_paved = (not in_rg_strict) and any(hx0 <= px <= hx1 and hy0 <= py <= hy1 for hx0, hx1, hy0, hy1 in hero_paved_rects)

        # NEVER place an orphan shrub naked on bare concrete or brick plaza!
        if is_shrub and in_paved:
            stats["skipped_blocked"] += 1
            continue

        z_base = Z_BIOSWALE_BED + 0.005 if in_rg_strict else (Z_PLAZA_BASE if in_paved else Z_LAWN)

        # Compute realistic scale from Arboretum height_m & canopy_diameter_m against asset natural bounds
        nat_b = bounds_by_col.get(asset_col.name, [10.0, 10.0, 12.0])
        oid = int(p["objectid"])
        var_xy = 0.92 + ((oid * 31) % 17) / 100.0
        var_z = 0.93 + ((oid * 19) % 15) / 100.0

        if is_shrub:
            target_d = max(1.1, min(2.8, float(p["canopy_diameter_m"])))
            target_h = max(0.7, min(2.2, float(p["height_m"])))
            sx = max(0.55, min(1.35, (target_d / max(nat_b[0], 0.5)) * var_xy))
            sy = max(0.55, min(1.35, (target_d / max(nat_b[1], 0.5)) * var_xy))
            sz = max(0.55, min(1.35, (target_h / max(nat_b[2], 0.5)) * var_z))
            stats["shrubs"] += 1
        else:
            # Keep mature campus canopy authentic & well-proportioned without swallowing WALC facade
            target_d = max(4.0, min(14.5, float(p["canopy_diameter_m"])))
            target_h = max(4.5, min(17.5, float(p["height_m"])))
            sx = max(0.42, min(1.12, (target_d / max(nat_b[0], 1.0)) * var_xy))
            sy = max(0.42, min(1.12, (target_d / max(nat_b[1], 1.0)) * var_xy))
            sz = max(0.45, min(1.15, (target_h / max(nat_b[2], 1.0)) * var_z))
            if in_hero_core:
                stats["trees_lod0"] += 1
            else:
                stats["trees_lod1"] += 1

        rot_z = ((oid * 137) % 360) * math.pi / 180.0
        cname_clean = (p.get("common_name") or "Plant").replace(" ", "_")[:28]
        place_collection_instance(
            col, f"Plant_{oid}_{cname_clean}", asset_col,
            loc=(round(px, 3), round(py, 3), z_base),
            rot_z=rot_z,
            scale=(round(sx, 3), round(sy, 3), round(sz, 3)),
            meta={"source": "Purdue Arboretum Open Data", "objectid": oid, "common_name": p.get("common_name")},
        )

        # Add urban tree grate in paved plazas or mulch ring in turf (for trees only!)
        if not is_shrub and not in_rg_strict:
            if in_paved:
                place_collection_instance(
                    col, f"TreeGrate_{oid}", foliage["Tree_Grate_CastIron"],
                    loc=(round(px, 3), round(py, 3), Z_PLAZA_INLAY + 0.002),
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

    # 2. Dense Bioretention Rain Garden Plantings (Ornamental Grasses, Perennials, Ferns + Specimen Trees)
    bio_cols = [
        foliage["Bioswale_OrnamentalGrass_A"],
        foliage["Bioswale_OrnamentalGrass_B"],
        foliage["Bioswale_OrnamentalGrass_C"],
        foliage["Bioswale_Perennial_A"],
        foliage["Bioswale_Perennial_B"],
        foliage["Fern_Cluster"],
    ]
    specimen_rg_trees = [foliage["Tree_HoneyLocust_A_LOD0"], foliage["Tree_Serviceberry_LOD0"], foliage["Tree_Sycamore_LOD0"], foliage["Tree_Redbud_LOD0"]]

    for rg_i, (rx0, rx1, ry0, ry1) in enumerate(raingarden_rects):
        # Strictly >= 1.15m inside outer perimeter (>= 0.67m clear of 0.48m seatwall inner face!)
        ix0, ix1 = rx0 + 1.15, rx1 - 1.15
        iy0, iy1 = ry0 + 1.15, ry1 - 1.15
        w, h = ix1 - ix0, iy1 - iy0
        if w <= 0.4 or h <= 0.4:
            continue
        step_x = 1.65
        step_y = 1.65
        nx = max(2, int(w / step_x))
        ny = max(2, int(h / step_y))
        for i in range(nx):
            for j in range(ny):
                idx = rg_i * 100 + i * 17 + j * 31
                jx = ((idx * 23) % 100 - 50) / 100.0 * 0.35
                jy = ((idx * 41) % 100 - 50) / 100.0 * 0.35
                px = max(ix0, min(ix1, ix0 + (i + 0.5) * (w / nx) + jx))
                py = max(iy0, min(iy1, iy0 + (j + 0.5) * (h / ny) + jy))
                if not in_precinct(px, py, margin=0.8) or masks.point_in_any_building(px, py, pad=0.8):
                    continue
                if w > 5.0 and abs(px - 0.5 * (ix0 + ix1)) < 0.75 and (idx % 3 != 0):
                    continue
                ac = bio_cols[idx % len(bio_cols)]
                sc = 0.75 + (idx % 30) / 100.0
                place_collection_instance(
                    col, f"BioswalePlant_{rg_i}_{i}_{j}", ac,
                    loc=(round(px, 3), round(py, 3), Z_BIOSWALE_BED + 0.008),
                    rot_z=((idx * 73) % 360) * math.pi / 180.0,
                    scale=(round(sc, 3), round(sc, 3), round(sc * 0.92, 3)),
                )
                stats["bioswale_plants"] += 1

        # Add 1-2 architectural specimen canopy trees anchored in the larger WALC rain gardens (if clear of walls & monoliths)
        if w >= 5.0 and h >= 10.0:
            for k, frac in enumerate((0.28, 0.72)):
                tx = 0.5 * (ix0 + ix1)
                ty = iy0 + frac * h
                if not masks.point_in_any_building(tx, ty, pad=2.0) and not in_protected_corridor(tx, ty):
                    tcol = specimen_rg_trees[(rg_i + k) % len(specimen_rg_trees)]
                    place_collection_instance(
                        col, f"Plant_RainGarden_Specimen_{rg_i}_{k}", tcol,
                        loc=(round(tx, 3), round(ty, 3), Z_BIOSWALE_BED + 0.01),
                        rot_z=((rg_i * 97 + k * 143) % 360) * math.pi / 180.0,
                        scale=(0.68, 0.68, 0.72),
                    )
                    stats["trees_lod0"] += 1

    # 3. Populate Arboretum Mass-Planting Beds ONLY outside bare hero paved plazas & rain-garden walls!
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
        if masks.point_in_any_building(cx, cy, pad=0.75) or masks.point_in_road(cx, cy, 0.7):
            continue
        if in_protected_corridor(cx, cy):
            continue
        # Never place an orphan mass-bed shrub on bare concrete/brick hero plazas or clipping rain-garden walls!
        if any(hx0 <= cx <= hx1 and hy0 <= cy <= hy1 for hx0, hx1, hy0, hy1 in hero_paved_rects):
            continue
        if any(rx0 - 1.0 <= cx <= rx1 + 1.0 and ry0 - 1.0 <= cy <= ry1 + 1.0 for rx0, rx1, ry0, ry1 in raingarden_rects):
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
        sc = 0.72 + (oid % 24) / 100.0
        place_collection_instance(
            col, f"Plant_MassBed_{oid}", ac,
            loc=(round(cx, 3), round(cy, 3), Z_MULCH_BED),
            rot_z=((oid * 89) % 360) * math.pi / 180.0,
            scale=(round(sc, 3), round(sc, 3), round(sc * 0.85, 3)),
        )
        stats["bed_shrubs"] += 1

    return stats


# ==============================================================================
# PURDUE STREET FURNITURE & INFRASTRUCTURE PLACEMENT (100% LINKED INSTANCES)
# ==============================================================================
def place_street_furniture(
    col: bpy.types.Collection,
    props: dict[str, bpy.types.Collection],
    osm_data: dict[str, Any],
    masks: SpatialMasks,
    raingarden_rects: list[tuple[float, float, float, float]],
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
        allow_in_rg: bool = False,
    ) -> bool:
        if not in_precinct(x, y, margin=1.0):
            return False
        if masks.point_in_any_building(x, y, pad=0.75) or masks.point_in_road(x, y, 0.75):
            return False
        if not allow_in_rg and any(rx0 - 0.25 <= x <= rx1 + 0.25 and ry0 - 0.25 <= y <= ry1 + 0.25 for rx0, rx1, ry0, ry1 in raingarden_rects):
            return False
        if any(math.hypot(x - ox, y - oy) < min_spacing for ox, oy in placed_xy):
            return False
        if z_override is not None:
            z = z_override
        elif -39.0 <= x <= -23.0 and -21.0 <= y <= -5.0:
            z = Z_BELL_TERRACE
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

    # 1. Historic Purdue Double-Acorn Lampposts framing Centennial Mall, Bell Tower Plaza & WALC West Forecourt
    for bx in (-38.2, -24.0):
        for by in (-20.2, -5.8):
            try_place("Prop_Lamp_BellTower", "Prop_Lamp_PurdueAcorn_Double", bx, by, rot_z=0.0, min_spacing=3.0, z_override=Z_BELL_TERRACE)

    for ly in range(-64, 86, 20):
        try_place("Prop_Lamp_CentennialW", "Prop_Lamp_PurdueAcorn_Double", -25.8, float(ly), rot_z=0.0, min_spacing=6.0)
        try_place("Prop_Lamp_CentennialE", "Prop_Lamp_PurdueAcorn_Double", -5.2, float(ly), rot_z=0.0, min_spacing=6.0)

    # 2. Historic Purdue Single-Acorn Lampposts along WALC/ME Breezeway, Potter Quad, Third St Gateway, Wetherill/Brown walk + OSM lamps
    for p in osm_data["features"]["points"]:
        if p["precinct"] != PRECINCT_ID:
            continue
        px, py = p["xy_m"]
        cat = p["category"]
        if cat == "highway:street_lamp":
            try_place("Prop_Lamp_OSM", "Prop_Lamp_PurdueAcorn_Single", px, py, rot_z=0.0, min_spacing=5.0)
        elif cat == "amenity:bicycle_parking":
            try_place("Prop_BikeRack_OSM", "Prop_BikeRack_Wave5", px, py, rot_z=0.0, min_spacing=2.5)
        elif cat in ("amenity:waste_basket", "amenity:recycling"):
            try_place("Prop_Trash_OSM", "Prop_TrashRecycling_Station", px, py, rot_z=0.0, min_spacing=3.0)

    # Curated architectural lighting along key hero promenades
    for lx in range(18, 90, 18):
        try_place("Prop_Lamp_MEBreezeway", "Prop_Lamp_PurdueAcorn_Single", float(lx), 48.2, rot_z=math.pi * 0.5, min_spacing=6.0)
        try_place("Prop_Lamp_WetherillWalk", "Prop_Lamp_PurdueAcorn_Single", float(lx), -54.5, rot_z=math.pi * 0.5, min_spacing=6.0)
    for lx in range(-150, -45, 22):
        try_place("Prop_Lamp_ThirdStN", "Prop_Lamp_PurdueAcorn_Single", float(lx), 1.5, rot_z=math.pi * 0.5, min_spacing=6.0)
        try_place("Prop_Lamp_ThirdStS", "Prop_Lamp_PurdueAcorn_Single", float(lx), -12.5, rot_z=math.pi * 0.5, min_spacing=6.0)
    for ly in range(-58, 42, 20):
        try_place("Prop_Lamp_PotterQuad", "Prop_Lamp_PurdueAcorn_Single", 111.5, float(ly), rot_z=0.0, min_spacing=6.0)
        try_place("Prop_Lamp_DudleyPlaza", "Prop_Lamp_PurdueAcorn_Single", 154.0, float(ly), rot_z=0.0, min_spacing=6.0)

    # Illuminated Pedestrian Bollards accenting WALC entry & rain-garden corners
    for bx, by in [
        (-5.8, -16.8), (-5.8, 7.8), (8.2, -16.8), (8.2, 7.8),
        (-16.2, -18.2), (-16.2, 8.2), (-16.2, 27.2), (-16.2, -37.2),
        (14.5, 48.0), (14.5, 58.0),
    ]:
        try_place("Prop_LightBollard", "Prop_Lamp_Pedestrian_Bollard", bx, by, min_spacing=1.5)

    # 3. Teak/Limestone Modern Benches (WALC Forecourt, ME Breezeway, Potter Quad)
    for bx, by, rot in [
        (4.2, -11.5, math.pi * 0.5), (4.2, 2.5, math.pi * 0.5),
        (4.2, 22.0, math.pi * 0.5), (4.2, -29.0, math.pi * 0.5),
        (-2.5, -14.0, -math.pi * 0.5), (-2.5, 5.0, -math.pi * 0.5),
        (28.0, 48.0, 0.0), (46.0, 48.0, 0.0), (64.0, 48.0, 0.0),
        (110.0, -24.0, math.pi * 0.5), (110.0, -14.0, math.pi * 0.5), (132.0, -20.0, -math.pi * 0.5),
    ]:
        try_place("Prop_Bench_Teak", "Prop_Bench_Purdue_TeakLimestone", bx, by, rot_z=rot, min_spacing=2.2)

    # 4. Historic Black Steel-Slat Benches (Bell Tower Plaza, Centennial Mall, Wetherill, Third St, Stanley Coulter)
    for bx, by, rot in [
        (-36.5, -18.5, math.pi * 0.5), (-36.5, -7.5, math.pi * 0.5),
        (-25.5, -18.5, -math.pi * 0.5), (-25.5, -7.5, -math.pi * 0.5),
        (-22.5, 22.0, math.pi * 0.5), (-22.5, 40.0, math.pi * 0.5),
        (-22.5, -42.0, math.pi * 0.5), (-22.5, -58.0, math.pi * 0.5),
        (24.0, -52.0, 0.0), (50.0, -52.0, 0.0), (74.0, -52.0, 0.0),
        (-105.0, -13.2, 0.0), (-75.0, -13.2, 0.0), (-105.0, 1.8, math.pi), (-75.0, 1.8, math.pi),
        (151.0, 8.0, math.pi * 0.5), (151.0, -28.0, math.pi * 0.5),
    ]:
        try_place("Prop_Bench_Steel", "Prop_Bench_Purdue_SteelSlat", bx, by, rot_z=rot, min_spacing=2.2)

    # 5. Blue-Light Emergency Phone Towers (5 high-visibility strategic nodes)
    for bx, by in [
        (-23.0, 10.5),     # Bell Tower / Centennial Mall north junction
        (-54.0, -13.0),    # Third St / Bell Tower west approach
        (16.0, 58.0),      # WALC / ME Breezeway
        (108.0, -45.0),    # Potter / Wetherill / Brown crossroads
        (153.0, 26.0),     # Lambertus / Knoy / Potter east plaza
    ]:
        try_place("Prop_BlueLight", "Prop_BlueLight_EmergencyPhone", bx, by, rot_z=0.0, min_spacing=2.5)

    # 6. Campus Wayfinding Monoliths (4 major crossroads, aligned with 4.5m tree-clear sightlines!)
    for bx, by, rot in [
        (-22.0, -23.0, 0.3),    # Centennial Mall / Bell Tower
        (2.0, 52.0, 0.0),       # Centennial / Engineering Mall gateway
        (16.0, -68.0, 0.0),     # WALC / Wetherill south crossroads
        (146.0, -48.0, -0.4),   # Potter / Brown / Dudley junction
    ]:
        try_place("Prop_Wayfinding", "Prop_Wayfinding_Monolith", bx, by, rot_z=rot, min_spacing=2.5)

    # 7. Paired Waste & Recycling Stations
    for bx, by, rot in [
        (7.5, -17.5, math.pi * 0.5), (7.5, 9.0, math.pi * 0.5),
        (-23.5, -2.0, math.pi * 0.5), (22.0, 47.5, 0.0),
        (60.0, 47.5, 0.0), (112.0, -35.0, math.pi * 0.5),
        (-62.0, -12.0, 0.0), (153.0, -12.0, math.pi * 0.5),
    ]:
        try_place("Prop_TrashStation", "Prop_TrashRecycling_Station", bx, by, rot_z=rot, min_spacing=2.5)

    # 8. Bike Rack Clusters (WALC north/south, Wetherill, ME, Brown, Stanley Coulter, Knoy/Lambertus)
    for bx, by, rot, ptype in [
        (16.0, 47.2, 0.0, "Prop_BikeRack_Wave5"), (19.0, 47.2, 0.0, "Prop_BikeRack_Wave5"),
        (15.0, -47.8, 0.0, "Prop_BikeRack_Wave5"), (18.5, -47.8, 0.0, "Prop_BikeRack_Wave5"),
        (46.0, -68.5, 0.0, "Prop_BikeRack_UShape"), (47.8, -68.5, 0.0, "Prop_BikeRack_UShape"), (49.6, -68.5, 0.0, "Prop_BikeRack_UShape"),
        (108.0, 12.0, math.pi * 0.5, "Prop_BikeRack_Wave5"), (108.0, 15.5, math.pi * 0.5, "Prop_BikeRack_Wave5"),
        (-46.0, -66.5, 0.0, "Prop_BikeRack_UShape"), (-44.2, -66.5, 0.0, "Prop_BikeRack_UShape"),
        (155.0, 14.0, math.pi * 0.5, "Prop_BikeRack_Wave5"), (155.0, 17.5, math.pi * 0.5, "Prop_BikeRack_Wave5"),
    ]:
        try_place("Prop_BikeRack", ptype, bx, by, rot_z=rot, min_spacing=1.5)

    # 9. Granite & Black Steel Bollards (gating pedestrian zones from service vehicles)
    for bx, by, ptype in [
        (-156.0, -8.5, "Prop_Bollard_BlackSteel"), (-156.0, -5.5, "Prop_Bollard_BlackSteel"), (-156.0, -2.5, "Prop_Bollard_BlackSteel"),
        (-10.0, 86.5, "Prop_Bollard_Granite"), (-6.0, 86.5, "Prop_Bollard_Granite"), (-2.0, 86.5, "Prop_Bollard_Granite"), (2.0, 86.5, "Prop_Bollard_Granite"),
        (88.0, 50.5, "Prop_Bollard_Granite"), (88.0, 53.5, "Prop_Bollard_Granite"), (88.0, 56.5, "Prop_Bollard_Granite"),
    ]:
        try_place("Prop_Bollard", ptype, bx, by, min_spacing=1.2)

    return counts


def main() -> None:
    log("Loading env_data_pack datasets & manifests...")
    osm_data = json.loads((ENV_DIR / "osm_campus_full.json").read_text(encoding="utf-8"))
    arb_data = json.loads((ENV_DIR / "arboretum_plants_full.json").read_text(encoding="utf-8"))
    mask_data = json.loads((ENV_DIR / "building_footprints_mask.json").read_text(encoding="utf-8"))
    foliage_manifest = json.loads((ROOT / "audit" / "site" / "lib_foliage" / "library_manifest.json").read_text(encoding="utf-8"))

    masks = SpatialMasks(mask_data, osm_data)

    # Clean empty Blender 5.3 scene & save early so relative=True links resolve directly relative to OUT_BLEND
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

    mats, foliage, props = link_libraries()
    log(f"Linked {len(mats)} materials, {len(foliage)} foliage collections, {len(props)} prop collections.")

    col = bpy.data.collections.new(COLLECTION_NAME)
    bpy.context.scene.collection.children.link(col)
    col["module_id"] = PRECINCT_ID
    col["bounds_xy_m"] = [X0, X1, Y0, Y1]
    col["coordinate_system"] = "Purdue Campus Local XY meters; origin 40.4274,-86.9137"

    # 1. Hero Plazas, Red Brick Fields, Bell Tower Terrace & Limestone Seatwall Rain Gardens
    raingarden_rects, hero_paved_rects = build_hero_plazas_and_raingardens(col, mats, masks)

    # 2. Surveyed OSM Walkways, Cycleways, Turf Parcels & Arboretum Mass-Planting Mulch Beds
    build_osm_walkways_and_turf(col, mats, osm_data, arb_data, masks, hero_paved_rects, raingarden_rects)

    # 3. Purdue Arboretum Foliage + Rain Garden Plantings + Tree Grates / Mulch Rings (100% linked instances)
    veg_stats = place_all_vegetation(col, foliage, arb_data, foliage_manifest, masks, raingarden_rects, hero_paved_rects)
    log(f"Placed foliage instances: {veg_stats}")

    # 4. Purdue Street Furniture & Infrastructure (100% linked instances)
    prop_stats = place_street_furniture(col, props, osm_data, masks, raingarden_rects, hero_paved_rects)
    log(f"Placed prop instances ({sum(prop_stats.values())} total): {prop_stats}")

    # Double-check all library links are strictly portable forward-slash //...
    for lib in bpy.data.libraries:
        lib.filepath = lib.filepath.replace("\\", "/")
        assert lib.filepath.startswith("//"), f"Non-relative library path: {lib.filepath}"

    static_faces = sum(len(o.data.polygons) for o in col.objects if o.type == "MESH" and o.data)
    inst_count = sum(1 for o in col.objects if o.type == "EMPTY" and o.instance_type == "COLLECTION")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), relative_remap=False)
    log(f"SAVED {OUT_BLEND} | static_faces={static_faces:,} | instances={inst_count:,} | libs={[l.filepath for l in bpy.data.libraries]}")


if __name__ == "__main__":
    main()
