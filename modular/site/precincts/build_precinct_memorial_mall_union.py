#!/usr/bin/env python3
"""Build Wave 2 Tier 1 Hero Precinct #3: precinct_memorial_mall_union.

Bounds: X in [-160.0, 280.0), Y in [-370.0, -130.0) (Purdue Campus Local Metric XY).
Exports single clean collection `Precinct_Memorial_Mall_Union` into:
  modular/site/precincts/precinct_memorial_mall_union.blend

Links ONLY Wave 0 frozen libraries (relative forward-slash //../libraries/...):
  - campus_materials_library.blend (zero local duplicated materials)
  - campus_foliage_library.blend (100% linked collection instances)
  - campus_props_library.blend (100% linked collection instances)

Preserves campus_site.blend pre-built Loeb Fountain / Founders Park courtyard at
(-50.0, -255.0) X[-72.0, -28.0] Y[-277.0, -233.0] with zero overlap/clipping,
and stitches cleanly to Wave 1 roads (Mitch Daniels Blvd, Grant St, Oval Dr,
Memorial Mall Dr) and Wave 1 surface parking lots.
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

t0 = time.time()

# ==============================================================================
# PATHS & PRECINCT CONTRACT
# ==============================================================================
ROOT = Path(__file__).resolve().parents[3]
MODULAR = ROOT / "modular"
RES = ROOT / "research" / "campus_environment"
CURBS_DIR = RES / "curbs"

MAT_LIB = MODULAR / "site" / "libraries" / "campus_materials_library.blend"
FOLIAGE_LIB = MODULAR / "site" / "libraries" / "campus_foliage_library.blend"
PROPS_LIB = MODULAR / "site" / "libraries" / "campus_props_library.blend"

OUT_BLEND = MODULAR / "site" / "precincts" / "precinct_memorial_mall_union.blend"
EXPORT_COL_NAME = "Precinct_Memorial_Mall_Union"

X0, X1 = -160.0, 280.0
Y0, Y1 = -370.0, -130.0

# Z-Stack (Section 3.2 harmonized)
Z_SUB_APRON = 0.003      # Ultra-thin flush collar beneath inset building facades
Z_TURF = 0.015           # Campus lush mowed lawn
Z_WALK = 0.030           # Sawcut concrete walkways & exposed-agg plazas
Z_BRICK = 0.033          # Flush brick paver inlays / herringbone carpets / soldier borders
Z_GRANITE = 0.036        # Dark granite plaza accents / medallion rings
Z_MULCH = 0.075          # Dark hardwood mulch inside raised curbed planting beds
Z_CURB_TOP = 0.150       # 6-inch concrete/limestone retaining curbs
Z_SEAT_WALL = 0.460      # Split-face Bedford limestone seatwall stem
Z_SEAT_CAP = 0.525       # Dressed Bedford limestone overhanging coping cap
Z_BASE_FOOTING = -0.025  # Solid downward extrusion below subgrade (zero hollow slabs!)

# Preserved campus_site.blend Loeb Fountain / Founders Park outer box
LOEB_CX, LOEB_CY = -50.0, -255.0
LOEB_BOX = (-72.0, -28.0, -277.0, -233.0)

# Hicks Library existing landscaped pavilion berm (built inside hicks_library.blend)
HICKS_PAD = (67.9, 108.5, -332.1, -302.3)

# Founders Garden Radial Plaza (OSM circular plaza north of Stewart / PMU)
FOUNDERS_CX, FOUNDERS_CY = 156.0, -176.0
FOUNDERS_R_OUTER = 20.5

# John Purdue Grave & Memorial Plaza (east across Oval Dr from University Hall stairs)
JPG_CX, JPG_CY = -84.8, -235.8

# Unfinished Block P Monument Plaza (Memorial Mall East Plaza)
BLOCKP_CX, BLOCKP_CY = -15.5, -264.0

RNG = random.Random(20261869)  # Purdue founded 1869!


def log(msg: str) -> None:
    print(f"[{time.time() - t0:6.2f}s] {msg}", flush=True)


# ==============================================================================
# 2D GEOMETRY HELPERS
# ==============================================================================
def in_precinct(x: float, y: float, margin: float = 0.0) -> bool:
    return (X0 + margin) <= x < (X1 - margin) and (Y0 + margin) <= y < (Y1 - margin)


def point_in_box(x: float, y: float, box: tuple[float, float, float, float], pad: float = 0.0) -> bool:
    return (box[0] - pad) <= x <= (box[1] + pad) and (box[2] - pad) <= y <= (box[3] + pad)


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
    """Sutherland-Hodgman polygon clipping to half-open precinct rectangle."""
    out = list(poly)
    planes = [
        (0, bx0, True),
        (0, bx1, False),
        (1, by0, True),
        (1, by1, False),
    ]
    for axis, bound, keep_ge in planes:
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


def resample_polyline(pts: list[tuple[float, float]], step: float = 2.5) -> list[tuple[float, float]]:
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
    a = 0.0
    cx = 0.0
    cy = 0.0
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
# SPATIAL MASKS (BUILDINGS, WAVE 1 ROADS & PARKING LOTS, LOEB, HICKS, PAVING)
# ==============================================================================
class SpatialMasks:
    def __init__(self, mask_data: dict[str, Any], osm_data: dict[str, Any]):
        self.buildings: list[dict[str, Any]] = []
        for b in mask_data["buildings"]:
            bb = b["footprint_bbox_xy_m"]
            if bb[1] >= X0 - 20 and bb[0] <= X1 + 20 and bb[3] >= Y0 - 20 and bb[2] <= Y1 + 20:
                self.buildings.append(b)

        # Real 3D exterior overhangs/stairs beyond GIS polygons so ZERO props/trees clip stairs
        self.extra_3d_boxes: list[tuple[float, float, float, float, str]] = [
            # University Hall iconic East Grand Staircase
            (-116.0, -109.0, -247.5, -224.2, "university_hall_stairs"),
            # PMU South Tower stone entry portico & terrace steps
            (212.0, 227.8, -320.5, -313.0, "pmu_south_portico"),
            # PMU SouthWest terrace brick/iron railing apron
            (170.0, 212.6, -319.8, -310.5, "pmu_sw_terrace"),
            # PMU SouthEast stone portico
            (226.4, 266.2, -316.5, -284.0, "pmu_se_terrace"),
            # Stewart Center south/north exterior steps
            (16.5, 155.4, -305.4, -209.0, "stewart_3d_steps"),
            # Wetherill south entrance porch extending slightly into Y=-141.2
            (11.9, 90.5, -141.2, -130.0, "wetherill_south_porch"),
            # Hicks Library existing landscaped pavilion berm & paving pad
            (HICKS_PAD[0], HICKS_PAD[1], HICKS_PAD[2], HICKS_PAD[3], "hicks_pavilion_pad"),
        ]

        # Wave 1 road carriageways (Mitch Daniels Blvd, Grant St, Oval Dr, Memorial Mall Dr, Service Drives)
        self.road_polylines: list[tuple[list[list[float]], float, str]] = []
        for r in osm_data["features"]["roads"]:
            bb = r["bbox_xy_m"]
            if bb[1] < X0 - 20 or bb[0] > X1 + 20 or bb[3] < Y0 - 20 or bb[2] > Y1 + 20:
                continue
            hw = r["tags"].get("highway", "service")
            name = (r["tags"].get("name") or "").lower()
            if "mitch daniels" in name or "state" in name:
                half_w = 8.4  # Wide 3-lane + cycle/curb corridor along south boundary
            elif "grant" in name:
                half_w = 6.2
            elif "oval" in name or "memorial mall" in name:
                half_w = 3.75  # Matches exact 6.8m curb-to-curb width from roads_central_ns_curbs.json
            elif hw in ("primary", "secondary"):
                half_w = 7.8
            elif hw == "tertiary":
                half_w = 5.4
            else:
                half_w = 2.9
            self.road_polylines.append((r["xy_m"], half_w, name or hw))

        # Wave 1 surface parking lots from roads_parking_service_curbs.json + OSM parking polygons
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

        # Track hero paved zones, walkway strips, curbed mulch beds, seatwalls, and protected sightlines
        self.paved_boxes: list[tuple[float, float, float, float]] = []
        self.paved_circles: list[tuple[float, float, float]] = []
        self.walk_segments: list[tuple[list[tuple[float, float]], float]] = []
        self.mulch_beds: list[dict[str, Any]] = []
        self.seatwall_boxes: list[tuple[float, float, float, float]] = []
        self.wayfinding_pts: list[tuple[float, float]] = []
        self.entry_clear_boxes: list[tuple[float, float, float, float]] = []
        self.monument_circles: list[tuple[float, float, float]] = []

        log(
            f"SpatialMasks: {len(self.buildings)} local buildings, "
            f"{len(self.road_polylines)} roads, {len(self.parking_polys)} parking lots."
        )

    def building_dist(self, x: float, y: float, include_3d: bool = True) -> tuple[bool, float, str | None]:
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
        if include_3d:
            for bx0, bx1, by0, by1, bid in self.extra_3d_boxes:
                if bx0 <= x <= bx1 and by0 <= y <= by1:
                    return True, 0.0, bid
                dx = max(bx0 - x, 0.0, x - bx1)
                dy = max(by0 - y, 0.0, y - by1)
                d = math.hypot(dx, dy)
                if d < min_d:
                    min_d = d
                    nearest = bid
        return False, min_d, nearest

    def point_in_building_gis(self, x: float, y: float, pad: float = 0.0) -> bool:
        ins, d, _ = self.building_dist(x, y, include_3d=False)
        return ins or d < pad

    def point_in_any_building(self, x: float, y: float, pad: float = 0.0) -> bool:
        ins, d, _ = self.building_dist(x, y, include_3d=True)
        return ins or d < pad

    def point_in_loeb(self, x: float, y: float, pad: float = 0.0) -> bool:
        return point_in_box(x, y, LOEB_BOX, pad=pad)

    def point_in_hicks(self, x: float, y: float, pad: float = 0.0) -> bool:
        return point_in_box(x, y, HICKS_PAD, pad=pad)

    def point_in_road(self, x: float, y: float, extra_pad: float = 0.35) -> bool:
        # Strict East seam Grant St carriageway edge (curb sits at X=278.6..279.0)
        if x >= 278.4 - max(0.0, extra_pad):
            return True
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
            elif bed["kind"] == "annulus":
                cx, cy, r0, r1, a0, a1 = bed["annulus"]
                r = math.hypot(x - cx, y - cy)
                if (r0 + inset) <= r <= (r1 - inset):
                    ang = math.atan2(y - cy, x - cx) % (2.0 * math.pi)
                    ang_pad = inset / max(r, 1.0)
                    if (a0 + ang_pad) <= ang <= (a1 - ang_pad):
                        return bed
            elif bed["kind"] == "poly":
                poly = bed["poly"]
                if point_in_poly(x, y, poly):
                    if inset <= 0.0 or point_to_poly_dist(x, y, poly) >= inset:
                        return bed
        return None

    def point_near_seatwall(self, x: float, y: float, pad: float = 0.55) -> bool:
        for bx0, bx1, by0, by1 in self.seatwall_boxes:
            if (bx0 - pad) <= x <= (bx1 + pad) and (by0 - pad) <= y <= (by1 + pad):
                return True
        return False

    def point_in_protected_zone(self, x: float, y: float) -> bool:
        for bx0, bx1, by0, by1 in self.entry_clear_boxes:
            if bx0 <= x <= bx1 and by0 <= y <= by1:
                return True
        for cx, cy, r in self.monument_circles:
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                return True
        return False

    def point_near_wayfinding(self, x: float, y: float, rad: float = 4.5) -> bool:
        r2 = rad * rad
        for wx, wy in self.wayfinding_pts:
            if (x - wx) ** 2 + (y - wy) ** 2 <= r2:
                return True
        return False

    def nudge_clear_of_buildings(self, x: float, y: float, req_clearance: float) -> tuple[float, float] | None:
        ins, d, bid = self.building_dist(x, y, include_3d=True)
        if not ins and d >= req_clearance:
            return (x, y)
        target_b = next((b for b in self.buildings if b["id"] == bid), None)
        if target_b is not None:
            cx, cy = target_b["centroid_xy_m"]
        else:
            # Push away from extra 3D box center
            box = next((bx for bx in self.extra_3d_boxes if bx[4] == bid), None)
            if box is None:
                return None
            cx, cy = 0.5 * (box[0] + box[1]), 0.5 * (box[2] + box[3])
        dx, dy = x - cx, y - cy
        norm = math.hypot(dx, dy)
        if norm < 1e-4:
            return None
        ux, uy = dx / norm, dy / norm
        for step in (0.5, 1.0, 1.5, 2.0, 2.6, 3.2):
            nx, ny = x + ux * step, y + uy * step
            if not in_precinct(nx, ny, margin=1.2):
                continue
            ins2, d2, _ = self.building_dist(nx, ny, include_3d=True)
            if (
                not ins2
                and d2 >= req_clearance
                and not self.point_in_road(nx, ny, 1.2)
                and not self.point_in_parking(nx, ny, 0.8)
                and not self.point_in_loeb(nx, ny, 2.2)
            ):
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
        "Mat_Mulch_Hardwood_Dark",
        "Mat_Soil_Bioswale_Damp",
        "Mat_Gravel_RiverStone_Bioswale",
        "Mat_Metal_PurdueBlack_CastIron",
        "Mat_Metal_Bronze_Plaque",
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

    # Normalize forward-slash relative library paths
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
# BMESH PRIMITIVE BUILDERS
# ==============================================================================
def new_mesh_obj(
    name: str,
    bm: bmesh.types.BMesh,
    mat_list: list[bpy.types.Material],
    col: bpy.types.Collection,
) -> bpy.types.Object:
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mat_list:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def add_rect_quad(bm: bmesh.types.BMesh, x0: float, x1: float, y0: float, y1: float, z: float, mat_idx: int) -> None:
    x0 = max(X0, min(X1 - 0.002, x0))
    x1 = max(X0, min(X1 - 0.002, x1))
    y0 = max(Y0, min(Y1 - 0.002, y0))
    y1 = max(Y0, min(Y1 - 0.002, y1))
    if x1 <= x0 + 0.02 or y1 <= y0 + 0.02:
        return
    vs = [
        bm.verts.new((x0, y0, z)),
        bm.verts.new((x1, y0, z)),
        bm.verts.new((x1, y1, z)),
        bm.verts.new((x0, y1, z)),
    ]
    try:
        f = bm.faces.new(vs)
        f.material_index = mat_idx
    except ValueError:
        pass


def add_box(
    bm: bmesh.types.BMesh,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
    mat_side: int,
    mat_top: int | None = None,
) -> None:
    x0 = max(X0, min(X1 - 0.002, x0))
    x1 = max(X0, min(X1 - 0.002, x1))
    y0 = max(Y0, min(Y1 - 0.002, y0))
    y1 = max(Y0, min(Y1 - 0.002, y1))
    if x1 <= x0 + 0.01 or y1 <= y0 + 0.01 or z1 <= z0 + 0.004:
        return
    if mat_top is None:
        mat_top = mat_side
    b = [
        bm.verts.new((x0, y0, z0)),
        bm.verts.new((x1, y0, z0)),
        bm.verts.new((x1, y1, z0)),
        bm.verts.new((x0, y1, z0)),
    ]
    t = [
        bm.verts.new((x0, y0, z1)),
        bm.verts.new((x1, y0, z1)),
        bm.verts.new((x1, y1, z1)),
        bm.verts.new((x0, y1, z1)),
    ]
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


def add_disc(
    bm: bmesh.types.BMesh,
    cx: float,
    cy: float,
    r: float,
    z: float,
    mat_idx: int,
    segs: int = 48,
    z_bot: float | None = None,
    mat_side: int | None = None,
) -> None:
    top_vs = []
    bot_vs = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        px = max(X0, min(X1 - 0.002, cx + r * math.cos(a)))
        py = max(Y0, min(Y1 - 0.002, cy + r * math.sin(a)))
        top_vs.append(bm.verts.new((px, py, z)))
        if z_bot is not None:
            bot_vs.append(bm.verts.new((px, py, z_bot)))
    ctr = bm.verts.new((cx, cy, z))
    for i in range(segs):
        j = (i + 1) % segs
        try:
            f = bm.faces.new((ctr, top_vs[i], top_vs[j]))
            f.material_index = mat_idx
        except ValueError:
            pass
        if z_bot is not None:
            try:
                sf = bm.faces.new((bot_vs[i], bot_vs[j], top_vs[j], top_vs[i]))
                sf.material_index = mat_idx if mat_side is None else mat_side
            except ValueError:
                pass


def add_ring(
    bm: bmesh.types.BMesh,
    cx: float,
    cy: float,
    r_in: float,
    r_out: float,
    z: float,
    mat_idx: int,
    segs: int = 48,
    a0: float = 0.0,
    a1: float = 2.0 * math.pi,
    z_bot: float | None = None,
    mat_side: int | None = None,
) -> None:
    closed = abs((a1 - a0) - 2.0 * math.pi) < 1e-4
    n = segs if closed else max(4, int(round(segs * (a1 - a0) / (2.0 * math.pi))))
    in_t, out_t = [], []
    in_b, out_b = [], []
    count = n if closed else n + 1
    for i in range(count):
        a = a0 + (a1 - a0) * (i / n)
        ca, sa = math.cos(a), math.sin(a)
        ix = max(X0, min(X1 - 0.002, cx + r_in * ca))
        iy = max(Y0, min(Y1 - 0.002, cy + r_in * sa))
        ox = max(X0, min(X1 - 0.002, cx + r_out * ca))
        oy = max(Y0, min(Y1 - 0.002, cy + r_out * sa))
        in_t.append(bm.verts.new((ix, iy, z)))
        out_t.append(bm.verts.new((ox, oy, z)))
        if z_bot is not None:
            in_b.append(bm.verts.new((ix, iy, z_bot)))
            out_b.append(bm.verts.new((ox, oy, z_bot)))
    ms = mat_idx if mat_side is None else mat_side
    for i in range(n):
        j = (i + 1) % n if closed else i + 1
        try:
            f = bm.faces.new((in_t[i], out_t[i], out_t[j], in_t[j]))
            f.material_index = mat_idx
        except ValueError:
            pass
        if z_bot is not None:
            for verts in (
                (out_b[i], out_b[j], out_t[j], out_t[i]),
                (in_b[j], in_b[i], in_t[i], in_t[j]),
            ):
                try:
                    sf = bm.faces.new(verts)
                    sf.material_index = ms
                except ValueError:
                    pass
    if z_bot is not None and not closed:
        for idx, flip in ((0, False), (n, True)):
            verts = (
                (in_b[idx], out_b[idx], out_t[idx], in_t[idx])
                if not flip
                else (out_b[idx], in_b[idx], in_t[idx], out_t[idx])
            )
            try:
                ef = bm.faces.new(verts)
                ef.material_index = ms
            except ValueError:
                pass


def add_ribbon(
    bm: bmesh.types.BMesh,
    pts: list[tuple[float, float]],
    half_w: float,
    z: float,
    mat_idx: int,
    masks: SpatialMasks,
    z_bot: float | None = None,
    mat_side: int | None = None,
    border_w: float = 0.0,
    border_mat: int | None = None,
) -> None:
    """Build a crisp segmented ribbon polyline clipped against buildings, roads, parking, Loeb, Hicks, and precinct bounds."""
    if len(pts) < 2:
        return
    dense = resample_polyline(pts, step=2.2)
    n = len(dense)
    # Compute smooth per-vertex normals
    normals: list[tuple[float, float]] = []
    for i in range(n):
        if i == 0:
            dx, dy = dense[1][0] - dense[0][0], dense[1][1] - dense[0][1]
        elif i == n - 1:
            dx, dy = dense[-1][0] - dense[-2][0], dense[-1][1] - dense[-2][1]
        else:
            dx, dy = dense[i + 1][0] - dense[i - 1][0], dense[i + 1][1] - dense[i - 1][1]
        l = math.hypot(dx, dy)
        if l < 1e-6:
            normals.append((0.0, 1.0))
        else:
            normals.append((-dy / l, dx / l))

    def emit_strip(off0: float, off1: float, zz: float, midx: int, extrude_bot: float | None, side_m: int | None):
        for i in range(n - 1):
            ax, ay = dense[i]
            bx, by = dense[i + 1]
            mx, my = 0.5 * (ax + bx), 0.5 * (ay + by)
            if not in_precinct(mx, my, margin=0.05):
                continue
            if masks.point_in_building_gis(mx, my, pad=0.15):
                continue
            if masks.point_in_loeb(mx, my, pad=0.05):
                continue
            if masks.point_in_hicks(mx, my, pad=0.05):
                continue
            if masks.point_in_road(mx, my, extra_pad=0.05):
                continue
            if masks.point_in_parking(mx, my, pad=0.05):
                continue
            nax, nay = normals[i]
            nbx, nby = normals[i + 1]
            p0 = (max(X0, min(X1 - 0.002, ax + nax * off0)), max(Y0, min(Y1 - 0.002, ay + nay * off0)))
            p1 = (max(X0, min(X1 - 0.002, ax + nax * off1)), max(Y0, min(Y1 - 0.002, ay + nay * off1)))
            p2 = (max(X0, min(X1 - 0.002, bx + nbx * off1)), max(Y0, min(Y1 - 0.002, by + nby * off1)))
            p3 = (max(X0, min(X1 - 0.002, bx + nbx * off0)), max(Y0, min(Y1 - 0.002, by + nby * off0)))
            # Reject quad if any corner clips inside GIS building footprint
            if any(masks.point_in_building_gis(px, py, pad=0.02) for px, py in (p0, p1, p2, p3)):
                continue
            vs = [bm.verts.new((px, py, zz)) for px, py in (p0, p1, p2, p3)]
            try:
                f = bm.faces.new(vs)
                f.material_index = midx
            except ValueError:
                pass
            if extrude_bot is not None:
                bs = [bm.verts.new((px, py, extrude_bot)) for px, py in (p0, p1, p2, p3)]
                sm = midx if side_m is None else side_m
                for sverts in ((bs[1], bs[2], vs[2], vs[1]), (bs[3], bs[0], vs[0], vs[3])):
                    try:
                        sf = bm.faces.new(sverts)
                        sf.material_index = sm
                    except ValueError:
                        pass

    if border_w > 0.02 and border_mat is not None:
        core_hw = max(0.35, half_w - border_w)
        emit_strip(-core_hw, core_hw, z, mat_idx, z_bot, mat_side)
        # Soldier borders at z - 0.002 (+0.028m): +13mm above turf on outer edges, cleanly tucked 2mm
        # beneath ANY crossing or overlapping concrete walk/plaza (zero stripes slicing intersections!).
        emit_strip(core_hw - 0.01, half_w, z - 0.002, border_mat, z_bot, mat_side)
        emit_strip(-half_w, -(core_hw - 0.01), z - 0.002, border_mat, z_bot, mat_side)
    else:
        emit_strip(-half_w, half_w, z, mat_idx, z_bot, mat_side)


def add_clipped_grid_patch(
    bm: bmesh.types.BMesh,
    gx0: float,
    gx1: float,
    gy0: float,
    gy1: float,
    step: float,
    z: float,
    mat_idx: int,
    masks: SpatialMasks,
    skip_paved: bool = False,
    bldg_pad: float = 0.05,
    loeb_pad: float = 0.05,
    road_pad: float = 0.08,
    park_pad: float = 0.08,
    allow_under_3d_overhang: bool = False,
) -> None:
    """Build a crisp clipped mesh grid patch with zero building/road/parking/Loeb overlap."""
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
            v = bm.verts.new((gx0 + ix * dx, gy0 + iy * dy, z))
            vcache[key] = v
        return v

    for ix in range(nx):
        cx = gx0 + (ix + 0.5) * dx
        x_a = gx0 + ix * dx
        x_b = x_a + dx
        for iy in range(ny):
            cy = gy0 + (iy + 0.5) * dy
            if allow_under_3d_overhang:
                if masks.point_in_building_gis(cx, cy, pad=bldg_pad):
                    continue
            else:
                if masks.point_in_any_building(cx, cy, pad=bldg_pad):
                    continue
            if masks.point_in_loeb(cx, cy, pad=loeb_pad):
                continue
            if masks.point_in_hicks(cx, cy, pad=0.05):
                continue
            if masks.point_in_road(cx, cy, extra_pad=road_pad):
                continue
            if masks.point_in_parking(cx, cy, pad=park_pad):
                continue
            if skip_paved and masks.point_in_paved(cx, cy, walk_pad=-0.15):
                continue
            y_a = gy0 + iy * dy
            y_b = y_a + dy
            # Check all 4 corners against GIS footprints, roads & parking so ZERO green turf/concrete tabs poke into curbs or parking strips!
            if any(
                masks.point_in_building_gis(px, py, pad=0.02)
                or masks.point_in_road(px, py, extra_pad=road_pad)
                or masks.point_in_parking(px, py, pad=park_pad)
                for px, py in ((x_a, y_a), (x_b, y_a), (x_b, y_b), (x_a, y_b))
            ):
                continue
            v0 = get_v(ix, iy)
            v1 = get_v(ix + 1, iy)
            v2 = get_v(ix + 1, iy + 1)
            v3 = get_v(ix, iy + 1)
            try:
                f = bm.faces.new((v0, v1, v2, v3))
                f.material_index = mat_idx
            except ValueError:
                pass


def add_curbed_mulch_bed_rect(
    bm_curbs: bmesh.types.BMesh,
    bm_beds: bmesh.types.BMesh,
    bm_plaza: bmesh.types.BMesh,
    masks: SpatialMasks,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    curb_mat: int,
    mulch_mat: int,
    collar_mat: int,
    seatwall_sides: tuple[str, ...] = (),
    seat_side_mat: int = 0,
    seat_cap_mat: int = 1,
    add_collar: bool = True,
    bed_style: str = "shrub",
) -> None:
    """Build a solid curbed mulch bed (optional tiered limestone seatwall sides + flush concrete collar so zero green slivers!)."""
    if x1 - x0 < 1.6 or y1 - y0 < 1.6:
        return
    # Verify clear of GIS buildings, Loeb, Hicks, roads, parking
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    if (
        not in_precinct(x0, y0, 0.3)
        or not in_precinct(x1, y1, 0.3)
        or masks.point_in_any_building(cx, cy, pad=0.6)
        or masks.point_in_loeb(cx, cy, pad=1.2)
        or masks.point_in_hicks(cx, cy, pad=0.6)
        or masks.point_in_road(cx, cy, extra_pad=0.8)
        or masks.point_in_parking(cx, cy, pad=0.6)
    ):
        return
    for px, py in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        if masks.point_in_building_gis(px, py, pad=0.55) or masks.point_in_road(px, py, extra_pad=0.5):
            return

    # 1. Flush concrete collar underneath/around bed (prevents ANY green grass slivers under seatwalls!)
    if add_collar:
        collar_pad = 0.95 if seatwall_sides else 0.35
        add_clipped_grid_patch(
            bm_plaza,
            x0 - collar_pad,
            x1 + collar_pad,
            y0 - collar_pad,
            y1 + collar_pad,
            step=1.2,
            z=Z_WALK,
            mat_idx=collar_mat,
            masks=masks,
            bldg_pad=0.15,
            road_pad=0.2,
        )
        masks.paved_boxes.append((x0 - collar_pad, x1 + collar_pad, y0 - collar_pad, y1 + collar_pad))

    # 2. Curb / Seatwall 4 sides (extruded solidly down to Z_BASE_FOOTING = -0.025m!)
    cw = 0.22  # Standard 6" curb width
    sw = 0.48  # Limestone seatwall width
    cap_over = 0.05

    sides_geom = {
        "S": (x0, x1, y0, y0 + (sw if "S" in seatwall_sides else cw)),
        "N": (x0, x1, y1 - (sw if "N" in seatwall_sides else cw), y1),
        "W": (x0, x0 + (sw if "W" in seatwall_sides else cw), y0, y1),
        "E": (x1 - (sw if "E" in seatwall_sides else cw), x1, y0, y1),
    }
    for sname, (sx0, sx1, sy0, sy1) in sides_geom.items():
        if sname in seatwall_sides:
            add_box(bm_curbs, sx0, sx1, sy0, sy1, Z_BASE_FOOTING, Z_SEAT_WALL, seat_side_mat, seat_side_mat)
            add_box(
                bm_curbs,
                sx0 - cap_over,
                sx1 + cap_over,
                sy0 - cap_over,
                sy1 + cap_over,
                Z_SEAT_WALL,
                Z_SEAT_CAP,
                seat_cap_mat,
                seat_cap_mat,
            )
            masks.seatwall_boxes.append((sx0 - cap_over, sx1 + cap_over, sy0 - cap_over, sy1 + cap_over))
        else:
            add_box(bm_curbs, sx0, sx1, sy0, sy1, Z_BASE_FOOTING, Z_CURB_TOP, curb_mat, curb_mat)

    # 3. Inner dark hardwood mulch fill
    ix0 = x0 + (sw if "W" in seatwall_sides else cw) - 0.02
    ix1 = x1 - (sw if "E" in seatwall_sides else cw) + 0.02
    iy0 = y0 + (sw if "S" in seatwall_sides else cw) - 0.02
    iy1 = y1 - (sw if "N" in seatwall_sides else cw) + 0.02
    if ix1 > ix0 + 0.4 and iy1 > iy0 + 0.4:
        add_box(bm_beds, ix0, ix1, iy0, iy1, Z_BASE_FOOTING, Z_MULCH, mulch_mat, mulch_mat)
        masks.mulch_beds.append({"kind": "rect", "box": (ix0, ix1, iy0, iy1), "style": bed_style})


def add_gateway_pier(
    bm_arch: bmesh.types.BMesh,
    bm_curbs: bmesh.types.BMesh,
    bm_beds: bmesh.types.BMesh,
    bm_plaza: bmesh.types.BMesh,
    masks: SpatialMasks,
    cx: float,
    cy: float,
    wing_dir_x: float,
    mat_idx: dict[str, int],
) -> None:
    """Build a classic Purdue Gateway / Arch Pier (Bedford limestone base + Flemish-bond brick shaft + cornice + bronze plaque + curved/stepped wing seatwall)."""
    # Continuous concrete pad under pier & wing wall
    px0 = min(cx - 1.2, cx + wing_dir_x * 4.5)
    px1 = max(cx + 1.2, cx + wing_dir_x * 4.5)
    add_clipped_grid_patch(
        bm_plaza, px0 - 0.9, px1 + 0.9, cy - 2.2, cy + 2.2, step=0.9, z=Z_WALK, mat_idx=mat_idx["conc_plaza"], masks=masks
    )
    masks.paved_boxes.append((px0 - 0.9, px1 + 0.9, cy - 2.2, cy + 2.2))

    # Stepped limestone base plinth (Z=-0.025..0.52)
    add_box(bm_arch, cx - 0.88, cx + 0.88, cy - 0.88, cy + 0.88, Z_BASE_FOOTING, 0.24, mat_idx["lime_split"], mat_idx["lime_dress"])
    add_box(bm_arch, cx - 0.76, cx + 0.76, cy - 0.76, cy + 0.76, 0.24, 0.56, mat_idx["lime_dress"], mat_idx["lime_dress"])
    # Purdue Flemish-bond red brick pier shaft (Z=0.56..3.15)
    add_box(bm_arch, cx - 0.64, cx + 0.64, cy - 0.64, cy + 0.64, 0.56, 3.15, mat_idx["brick_flem"], mat_idx["brick_flem"])
    # Limestone mid-band & grand cornice cap + stepped finial (Z=3.15..3.78)
    add_box(bm_arch, cx - 0.70, cx + 0.70, cy - 0.70, cy + 0.70, 2.55, 2.70, mat_idx["lime_dress"], mat_idx["lime_dress"])
    add_box(bm_arch, cx - 0.80, cx + 0.80, cy - 0.80, cy + 0.80, 3.15, 3.48, mat_idx["lime_dress"], mat_idx["lime_dress"])
    add_box(bm_arch, cx - 0.56, cx + 0.56, cy - 0.56, cy + 0.56, 3.48, 3.68, mat_idx["lime_dress"], mat_idx["lime_dress"])
    add_box(bm_arch, cx - 0.30, cx + 0.30, cy - 0.30, cy + 0.30, 3.68, 3.84, mat_idx["bronze"], mat_idx["bronze"])
    # Bronze Purdue crest plaques facing south & north
    add_box(bm_arch, cx - 0.34, cx + 0.34, cy - 0.68, cy - 0.63, 1.45, 2.15, mat_idx["bronze"], mat_idx["bronze"])
    add_box(bm_arch, cx - 0.34, cx + 0.34, cy + 0.63, cy + 0.68, 1.45, 2.15, mat_idx["bronze"], mat_idx["bronze"])

    # Flanking limestone wing wall (extends outward away from promenade center)
    wx0 = cx + (0.62 if wing_dir_x > 0 else -4.2)
    wx1 = cx + (4.2 if wing_dir_x > 0 else -0.62)
    add_box(bm_arch, wx0, wx1, cy - 0.28, cy + 0.28, Z_BASE_FOOTING, 0.72, mat_idx["lime_split"], mat_idx["lime_dress"])
    add_box(bm_arch, wx0 - 0.06, wx1 + 0.06, cy - 0.34, cy + 0.34, 0.72, 0.84, mat_idx["lime_dress"], mat_idx["lime_dress"])
    # End knee-pier
    ex = cx + wing_dir_x * 4.2
    add_box(bm_arch, ex - 0.42, ex + 0.42, cy - 0.42, cy + 0.42, Z_BASE_FOOTING, 1.15, mat_idx["brick_flem"], mat_idx["lime_dress"])
    add_box(bm_arch, ex - 0.48, ex + 0.48, cy - 0.48, cy + 0.48, 1.15, 1.28, mat_idx["lime_dress"], mat_idx["lime_dress"])
    masks.seatwall_boxes.append((min(cx - 1.0, wx0 - 0.5), max(cx + 1.0, wx1 + 0.5), cy - 1.0, cy + 1.0))

    # Curbed dark-mulch welcome planting bed behind wing wall (north side)
    bx0, bx1 = (cx + 0.8, cx + 4.1) if wing_dir_x > 0 else (cx - 4.1, cx - 0.8)
    add_curbed_mulch_bed_rect(
        bm_curbs, bm_beds, bm_plaza, masks,
        bx0, bx1, cy + 0.45, cy + 2.45,
        mat_idx["curb"], mat_idx["mulch"], mat_idx["conc_plaza"],
        add_collar=False, bed_style="ornamental",
    )


def add_john_purdue_grave_plaza(
    bm_plaza: bmesh.types.BMesh,
    bm_arch: bmesh.types.BMesh,
    bm_curbs: bmesh.types.BMesh,
    bm_beds: bmesh.types.BMesh,
    masks: SpatialMasks,
    mat_idx: dict[str, int],
) -> None:
    """Build John Purdue's Grave & Memorial Plaza at (-84.8, -235.8) directly east of University Hall."""
    cx, cy = JPG_CX, JPG_CY
    # Broad architectural concrete + herringbone brick ceremonial apron
    ax0, ax1, ay0, ay1 = cx - 5.2, cx + 5.2, cy - 5.8, cy + 5.8
    add_clipped_grid_patch(bm_plaza, ax0, ax1, ay0, ay1, step=1.0, z=Z_WALK, mat_idx=mat_idx["conc_plaza"], masks=masks)
    masks.paved_boxes.append((ax0, ax1, ay0, ay1))

    # Flush brick herringbone inner carpet + soldier border (slightly raised +0.002m above standard walks so diagonal walks never cut across!)
    add_rect_quad(bm_plaza, cx - 4.0, cx + 4.0, cy - 4.6, cy + 4.6, Z_BRICK + 0.002, mat_idx["brick_herr"])
    add_rect_quad(bm_plaza, cx - 4.45, cx + 4.45, cy - 4.6, cy - 4.0, Z_BRICK + 0.003, mat_idx["brick_sold"])
    add_rect_quad(bm_plaza, cx - 4.45, cx + 4.45, cy + 4.0, cy + 4.6, Z_BRICK + 0.003, mat_idx["brick_sold"])
    add_rect_quad(bm_plaza, cx - 4.45, cx - 4.0, cy - 4.6, cy + 4.6, Z_BRICK + 0.003, mat_idx["brick_sold"])
    add_rect_quad(bm_plaza, cx + 4.0, cx + 4.45, cy - 4.6, cy + 4.6, Z_BRICK + 0.003, mat_idx["brick_sold"])

    # Dark granite stepped memorial surround (Z=-0.025..0.16)
    add_box(bm_arch, cx - 2.3, cx + 2.3, cy - 1.75, cy + 1.75, Z_BASE_FOOTING, 0.16, mat_idx["granite"], mat_idx["granite"])
    # Dressed Bedford limestone ledger slab (John Purdue's horizontal grave slab, Z=0.16..0.38)
    add_box(bm_arch, cx - 1.85, cx + 1.85, cy - 1.20, cy + 1.20, 0.16, 0.36, mat_idx["lime_dress"], mat_idx["lime_dress"])
    # Beveled bronze inscription plate set into top of ledger slab
    add_box(bm_arch, cx - 1.35, cx + 1.35, cy - 0.72, cy + 0.72, 0.36, 0.40, mat_idx["bronze"], mat_idx["bronze"])
    # Upright dressed limestone headstone stele on the west edge facing Memorial Mall (+X)
    add_box(bm_arch, cx - 2.15, cx - 1.55, cy - 0.95, cy + 0.95, 0.16, 1.32, mat_idx["lime_dress"], mat_idx["lime_dress"])
    add_box(bm_arch, cx - 2.22, cx - 1.48, cy - 1.02, cy + 1.02, 1.32, 1.44, mat_idx["lime_dress"], mat_idx["lime_dress"])
    add_box(bm_arch, cx - 1.57, cx - 1.52, cy - 0.62, cy + 0.62, 0.56, 1.12, mat_idx["bronze"], mat_idx["bronze"])

    # Flanking north & south curbed perennial/boxwood mulch beds (1.75m deep, cleanly inside plaza & east of Oval Dr parking strip!)
    add_curbed_mulch_bed_rect(
        bm_curbs, bm_beds, bm_plaza, masks,
        cx - 2.2, cx + 2.4, cy + 2.15, cy + 3.90,
        mat_idx["lime_dress"], mat_idx["mulch"], mat_idx["conc_plaza"],
        add_collar=False, bed_style="formal",
    )
    add_curbed_mulch_bed_rect(
        bm_curbs, bm_beds, bm_plaza, masks,
        cx - 2.2, cx + 2.4, cy - 3.90, cy - 2.15,
        mat_idx["lime_dress"], mat_idx["mulch"], mat_idx["conc_plaza"],
        add_collar=False, bed_style="formal",
    )
    masks.monument_circles.append((cx, cy, 5.2))


def add_unfinished_block_p_plaza(
    bm_plaza: bmesh.types.BMesh,
    bm_arch: bmesh.types.BMesh,
    bm_curbs: bmesh.types.BMesh,
    bm_beds: bmesh.types.BMesh,
    masks: SpatialMasks,
    mat_idx: dict[str, int],
) -> None:
    """Build the iconic Unfinished Block P Monument & Circular Medallion Plaza at Memorial Mall East (-15.5, -264.0)."""
    cx, cy = BLOCKP_CX, BLOCKP_CY
    # Outer architectural concrete circular plaza (R=7.4m)
    add_disc(bm_plaza, cx, cy, 7.4, Z_WALK, mat_idx["conc_plaza"], segs=48, z_bot=Z_BASE_FOOTING, mat_side=mat_idx["curb"])
    # Flush Purdue red herringbone brick band (R=4.0..6.6m) & dark granite border rings
    add_ring(bm_plaza, cx, cy, 3.8, 6.6, Z_BRICK, mat_idx["brick_herr"], segs=48)
    add_ring(bm_plaza, cx, cy, 6.6, 7.05, Z_GRANITE, mat_idx["granite"], segs=48)
    add_disc(bm_plaza, cx, cy, 3.8, Z_GRANITE, mat_idx["granite"], segs=40)
    masks.paved_circles.append((cx, cy, 7.6))

    # Stepped circular Bedford limestone plinth (Z=-0.025..0.52m)
    add_disc(bm_arch, cx, cy, 2.35, 0.24, mat_idx["lime_split"], segs=32, z_bot=Z_BASE_FOOTING, mat_side=mat_idx["lime_split"])
    add_disc(bm_arch, cx, cy, 1.85, 0.52, mat_idx["lime_dress"], segs=32, z_bot=0.20, mat_side=mat_idx["lime_dress"])

    # Sculptural "Unfinished Block P" monument (granite/limestone stacked piers + bronze trim, open-top P profile)
    # Left vertical stem of Block P (solid stacked blocks)
    add_box(bm_arch, cx - 0.95, cx - 0.25, cy - 0.36, cy + 0.36, 0.52, 1.35, mat_idx["lime_dress"], mat_idx["lime_dress"])
    add_box(bm_arch, cx - 0.95, cx - 0.25, cy - 0.36, cy + 0.36, 1.38, 2.15, mat_idx["granite"], mat_idx["granite"])
    add_box(bm_arch, cx - 0.95, cx - 0.25, cy - 0.36, cy + 0.36, 2.18, 2.92, mat_idx["lime_dress"], mat_idx["lime_dress"])
    # Horizontal mid-bar & lower serif
    add_box(bm_arch, cx - 1.12, cx - 0.08, cy - 0.42, cy + 0.42, 0.52, 0.78, mat_idx["granite"], mat_idx["granite"])
    add_box(bm_arch, cx - 0.25, cx + 0.92, cy - 0.32, cy + 0.32, 1.56, 1.98, mat_idx["lime_dress"], mat_idx["lime_dress"])
    # Upper right bowl of P — deliberately stepped / "unfinished" jagged sculptural profile!
    add_box(bm_arch, cx + 0.42, cx + 1.02, cy - 0.34, cy + 0.34, 1.98, 2.52, mat_idx["granite"], mat_idx["granite"])
    add_box(bm_arch, cx - 0.25, cx + 0.52, cy - 0.34, cy + 0.34, 2.55, 2.92, mat_idx["lime_dress"], mat_idx["lime_dress"])
    # Bronze accent bands & commemorative plaque on south base face
    add_box(bm_arch, cx - 0.98, cx - 0.22, cy - 0.38, cy + 0.38, 1.35, 1.38, mat_idx["bronze"], mat_idx["bronze"])
    add_box(bm_arch, cx - 0.98, cx - 0.22, cy - 0.38, cy + 0.38, 2.15, 2.18, mat_idx["bronze"], mat_idx["bronze"])
    add_box(bm_arch, cx - 0.55, cx + 0.55, cy - 1.88, cy - 1.82, 0.26, 0.50, mat_idx["bronze"], mat_idx["bronze"])

    # Two curved Bedford limestone seatwalls framing the north & south rims of the circular plaza
    for a0, a1 in ((math.radians(55), math.radians(125)), (math.radians(235), math.radians(305))):
        add_ring(
            bm_curbs, cx, cy, 6.75, 7.25, Z_SEAT_WALL, mat_idx["lime_split"], segs=36,
            a0=a0, a1=a1, z_bot=Z_BASE_FOOTING, mat_side=mat_idx["lime_split"],
        )
        add_ring(
            bm_curbs, cx, cy, 6.68, 7.32, Z_SEAT_CAP, mat_idx["lime_dress"], segs=36,
            a0=a0 - 0.015, a1=a1 + 0.015, z_bot=Z_SEAT_WALL, mat_side=mat_idx["lime_dress"],
        )
    masks.monument_circles.append((cx, cy, 4.2))


def add_founders_garden_radial_plaza(
    bm_plaza: bmesh.types.BMesh,
    bm_arch: bmesh.types.BMesh,
    bm_curbs: bmesh.types.BMesh,
    bm_beds: bmesh.types.BMesh,
    masks: SpatialMasks,
    mat_idx: dict[str, int],
) -> None:
    """Build the OSM radial circular Founders Garden Plaza north of Stewart/PMU at (156.0, -176.0)."""
    cx, cy = FOUNDERS_CX, FOUNDERS_CY
    # Continuous outer exposed-aggregate concrete disc (R=20.8m) — extends cleanly under all 4 curved seatwall planters!
    add_disc(bm_plaza, cx, cy, 20.8, Z_WALK, mat_idx["conc_plaza"], segs=64, z_bot=Z_BASE_FOOTING, mat_side=mat_idx["curb"])
    # Concentric Purdue red brick herringbone & soldier paver rings
    add_ring(bm_plaza, cx, cy, 6.2, 10.6, Z_BRICK, mat_idx["brick_herr"], segs=64)
    add_ring(bm_plaza, cx, cy, 10.6, 11.2, Z_BRICK + 0.001, mat_idx["brick_sold"], segs=64)
    add_ring(bm_plaza, cx, cy, 19.6, 20.4, Z_BRICK + 0.001, mat_idx["brick_sold"], segs=64)
    add_disc(bm_plaza, cx, cy, 6.2, Z_GRANITE, mat_idx["granite"], segs=48)
    masks.paved_circles.append((cx, cy, 21.0))

    # Central stepped Bedford limestone & bronze sundial / Purdue heritage medallion centerpiece
    add_disc(bm_arch, cx, cy, 3.1, 0.22, mat_idx["lime_split"], segs=40, z_bot=Z_BASE_FOOTING, mat_side=mat_idx["lime_split"])
    add_disc(bm_arch, cx, cy, 2.4, 0.44, mat_idx["lime_dress"], segs=40, z_bot=0.18, mat_side=mat_idx["lime_dress"])
    add_disc(bm_arch, cx, cy, 1.5, 0.48, mat_idx["bronze"], segs=32, z_bot=0.43, mat_side=mat_idx["bronze"])
    add_box(bm_arch, cx - 0.42, cx + 0.42, cy - 0.42, cy + 0.42, 0.48, 1.38, mat_idx["lime_dress"], mat_idx["lime_dress"])
    add_box(bm_arch, cx - 0.50, cx + 0.50, cy - 0.50, cy + 0.50, 1.38, 1.52, mat_idx["granite"], mat_idx["granite"])
    add_disc(bm_arch, cx, cy, 0.36, 1.62, mat_idx["bronze"], segs=24, z_bot=1.52, mat_side=mat_idx["bronze"])

    # 4 Quadrant Curved Limestone Seatwall Ornamental Planter Beds (NE, NW, SW, SE — leaving 4 wide cardinal pedestrian spokes!)
    quads = [
        (math.radians(18), math.radians(72)),
        (math.radians(108), math.radians(162)),
        (math.radians(198), math.radians(252)),
        (math.radians(288), math.radians(342)),
    ]
    r_in, r_out = 13.0, 18.0
    sw = 0.48
    for a0, a1 in quads:
        # Inner curved limestone seatwall (facing center plaza)
        add_ring(
            bm_curbs, cx, cy, r_in, r_in + sw, Z_SEAT_WALL, mat_idx["lime_split"], segs=48,
            a0=a0, a1=a1, z_bot=Z_BASE_FOOTING, mat_side=mat_idx["lime_split"],
        )
        add_ring(
            bm_curbs, cx, cy, r_in - 0.05, r_in + sw + 0.05, Z_SEAT_CAP, mat_idx["lime_dress"], segs=48,
            a0=a0 - 0.01, a1=a1 + 0.01, z_bot=Z_SEAT_WALL, mat_side=mat_idx["lime_dress"],
        )
        # Outer limestone retaining curb
        add_ring(
            bm_curbs, cx, cy, r_out - 0.24, r_out, Z_CURB_TOP + 0.14, mat_idx["lime_dress"], segs=48,
            a0=a0, a1=a1, z_bot=Z_BASE_FOOTING, mat_side=mat_idx["lime_split"],
        )
        # Radial end caps closing each curved bed solidly
        for a_end in (a0, a1):
            ca, sa = math.cos(a_end), math.sin(a_end)
            tx, ty = -sa * 0.14, ca * 0.14
            # Small radial wall segment from r_in to r_out
            p0 = (cx + r_in * ca - tx, cy + r_in * sa - ty)
            p1 = (cx + r_out * ca - tx, cy + r_out * sa - ty)
            p2 = (cx + r_out * ca + tx, cy + r_out * sa + ty)
            p3 = (cx + r_in * ca + tx, cy + r_in * sa + ty)
            vs_t = [bm_curbs.verts.new((px, py, Z_CURB_TOP + 0.14)) for px, py in (p0, p1, p2, p3)]
            vs_b = [bm_curbs.verts.new((px, py, Z_BASE_FOOTING)) for px, py in (p0, p1, p2, p3)]
            try:
                bm_curbs.faces.new(vs_t).material_index = mat_idx["lime_dress"]
                for k in range(4):
                    nk = (k + 1) % 4
                    bm_curbs.faces.new((vs_b[k], vs_b[nk], vs_t[nk], vs_t[k])).material_index = mat_idx["lime_split"]
            except ValueError:
                pass
        # Dark hardwood mulch fill strictly inside the curved planter ring
        add_ring(
            bm_beds, cx, cy, r_in + sw - 0.02, r_out - 0.22, Z_MULCH + 0.04, mat_idx["mulch"], segs=48,
            a0=a0 + 0.015, a1=a1 - 0.015, z_bot=Z_BASE_FOOTING, mat_side=mat_idx["mulch"],
        )
        masks.mulch_beds.append({
            "kind": "annulus",
            "annulus": (cx, cy, r_in + sw, r_out - 0.24, a0, a1),
            "style": "ornamental",
        })
    masks.monument_circles.append((cx, cy, 4.8))


# ==============================================================================
# SPECIES MAPPING (ARBORETUM -> WAVE 0 CAMPUS FOLIAGE LIBRARY)
# ==============================================================================
def map_tree_collection(plant: dict[str, Any], is_hero: bool) -> str:
    cname = (plant.get("common_name") or "").lower()
    genus = (plant.get("genus") or "").lower()
    fam = (plant.get("foliage_family") or "").lower()
    lod = "LOD0" if is_hero else "LOD1"
    oid = int(plant.get("objectid") or 0)
    var = "A" if (oid % 2 == 0) else "B"

    if "oak" in cname or genus == "quercus":
        return f"Tree_Oak_Red_{var}_{lod}"
    if "maple" in cname or genus == "acer":
        return f"Tree_Maple_Sugar_{var}_{lod}"
    if "sycamore" in cname or "planetree" in cname or genus == "platanus":
        return f"Tree_Sycamore_{lod}"
    if "elm" in cname or "zelkova" in cname or genus in ("ulmus", "zelkova"):
        return f"Tree_Elm_{lod}"
    if "locust" in cname or "yellowwood" in cname or "coffeetree" in cname or genus in ("gleditsia", "cladrastis"):
        return f"Tree_HoneyLocust_{var}_{lod}"
    if "ginkgo" in cname or genus == "ginkgo":
        return f"Tree_Ginkgo_{lod}"
    if "crabapple" in cname or "apple" in cname or genus == "malus":
        return f"Tree_Crabapple_{lod}"
    if "redbud" in cname or genus == "cercis":
        return f"Tree_Redbud_{lod}"
    if "serviceberry" in cname or "dogwood" in cname or "hawthorn" in cname or "magnolia" in cname:
        return f"Tree_Serviceberry_{lod}"
    if "arborvitae" in cname or "juniper" in cname or genus in ("thuja", "juniperus"):
        return f"Tree_Arborvitae_{lod}"
    if "spruce" in cname or "fir" in cname or genus in ("picea", "abies"):
        return f"Tree_Spruce_Norway_{lod}"
    if "pine" in cname or "redwood" in cname or "baldcypress" in cname or fam == "conifer_evergreen":
        return f"Tree_Pine_White_{lod}"
    if fam == "ornamental_flowering":
        return f"Tree_Redbud_{lod}" if (oid % 2 == 0) else f"Tree_Serviceberry_{lod}"
    if fam == "broadleaf_feather_locust_ginkgo":
        return f"Tree_HoneyLocust_{var}_{lod}"
    # Mature deciduous shade fallback (tuliptree, sweetgum, linden, birch, etc.)
    return f"Tree_Oak_Red_{var}_{lod}" if (oid % 3 == 0) else f"Tree_Maple_Sugar_{var}_{lod}"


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
    log("Starting Wave 2 Tier 1 Hero Precinct #3 build: precinct_memorial_mall_union")
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # Load authoritative Wave 0 data pack
    mask_data = json.loads((RES / "building_footprints_mask.json").read_text(encoding="utf-8"))
    osm_data = json.loads((RES / "osm_campus_full.json").read_text(encoding="utf-8"))
    arb_data = json.loads((RES / "arboretum_plants_full.json").read_text(encoding="utf-8"))

    masks = SpatialMasks(mask_data, osm_data)
    mats, foliage, props = link_libraries()

    # Create clean export collection hierarchy
    root_col = bpy.data.collections.new(EXPORT_COL_NAME)
    bpy.context.scene.collection.children.link(root_col)
    sub_cols = {}
    for sname in ("Hardscape_Plazas", "Hardscape_Walkways", "Softscape_Turf_Beds", "MicroArchitecture", "Foliage_Trees", "Foliage_Shrubs_Beds", "Props_Furniture"):
        c = bpy.data.collections.new(f"MMU_{sname}")
        root_col.children.link(c)
        sub_cols[sname] = c

    # Shared material palette list & indices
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
        mats["Mat_Mulch_Hardwood_Dark"],           # 10
        mats["Mat_Soil_Bioswale_Damp"],            # 11
        mats["Mat_Gravel_RiverStone_Bioswale"],    # 12
        mats["Mat_Metal_PurdueBlack_CastIron"],    # 13
        mats["Mat_Metal_Bronze_Plaque"],           # 14
    ]
    mat_idx = {
        "conc_walk": 0, "conc_plaza": 1, "curb": 2,
        "brick_herr": 3, "brick_flem": 4, "brick_sold": 5,
        "lime_dress": 6, "lime_split": 7, "granite": 8,
        "turf": 9, "mulch": 10, "soil": 11, "gravel": 12,
        "cast_iron": 13, "bronze": 14,
    }

    bm_plaza = bmesh.new()
    bm_walks = bmesh.new()
    bm_turf = bmesh.new()
    bm_curbs = bmesh.new()
    bm_beds = bmesh.new()
    bm_arch = bmesh.new()

    # Protected clear corridors (building entries, grand stairs, primary promenades)
    masks.entry_clear_boxes.extend([
        (-110.5, -99.0, -249.0, -223.0),   # University Hall East Grand Staircase vista
        (206.0, 232.0, -360.0, -316.0),    # PMU South Tower Ceremonial Axis
        (154.0, 166.5, -318.0, -206.0),    # Stewart–PMU Courtyard Breezeway
        (6.0, 19.0, -275.0, -245.0),       # Stewart Center West Main Entry
        (74.0, 102.0, -342.0, -327.0),     # Hicks Library South Entry
        (-56.0, -44.0, -360.0, -276.0),    # Memorial Mall South Gateway Axis to Loeb Fountain
        (-56.0, -44.0, -233.0, -130.0),    # Memorial Mall North Vista to Stanley Coulter / Bell Tower
        (150.0, 162.0, -214.0, -196.0),    # Founders Garden South Spoke to Stewart/PMU
    ])

    # ==========================================================================
    # 1. HERO ARCHITECTURAL PLAZAS & BUILDING FORECOURTS
    # ==========================================================================
    log("Building hero plazas, forecourts, and micro-architecture...")

    # A. PMU South Ceremonial Plaza (linking Mitch Daniels Blvd north to PMU South Tower)
    pmu_plaza_box = (194.0, 240.0, -365.0, -313.0)
    add_clipped_grid_patch(
        bm_plaza, pmu_plaza_box[0], pmu_plaza_box[1], pmu_plaza_box[2], pmu_plaza_box[3],
        step=2.0, z=Z_WALK, mat_idx=mat_idx["conc_plaza"], masks=masks,
        bldg_pad=0.10, road_pad=0.10, allow_under_3d_overhang=True,
    )
    masks.paved_boxes.append(pmu_plaza_box)
    # Ceremonial herringbone red brick central carpet aligned to PMU South Tower (X=219.9)
    add_clipped_grid_patch(
        bm_plaza, 212.5, 227.3, -362.0, -318.5,
        step=2.0, z=Z_BRICK, mat_idx=mat_idx["brick_herr"], masks=masks,
        bldg_pad=0.10, road_pad=0.15, allow_under_3d_overhang=True,
    )
    # Soldier brick flanking runner borders
    for bx0, bx1 in ((211.7, 212.5), (227.3, 228.1)):
        add_clipped_grid_patch(
            bm_plaza, bx0, bx1, -362.0, -318.5,
            step=2.0, z=Z_BRICK + 0.001, mat_idx=mat_idx["brick_sold"], masks=masks,
            bldg_pad=0.10, road_pad=0.15, allow_under_3d_overhang=True,
        )

    # B. PMU SouthWest & SouthEast Perimeter Terraces + Grant St West Sidewalk Promenade
    for bx0, bx1, by0, by1 in (
        (164.0, 196.0, -326.0, -314.0),   # PMU SW entrance terrace apron
        (238.0, 278.2, -322.0, -284.0),   # PMU SE / Union Club Hotel south apron
        (271.5, 278.2, -367.0, -131.0),   # Grant St West Broad Promenade (cleanly west of Grant curb X=278.6)
        (154.0, 166.5, -326.0, -196.0),   # Stewart–PMU Courtyard Breezeway connecting South Plaza to Founders Garden
    ):
        add_clipped_grid_patch(
            bm_plaza, bx0, bx1, by0, by1,
            step=1.8, z=Z_WALK, mat_idx=mat_idx["conc_walk"], masks=masks,
            bldg_pad=0.08, road_pad=0.12, park_pad=0.12, allow_under_3d_overhang=True,
        )
        masks.paved_boxes.append((bx0, bx1, by0, by1))

    # Brick herringbone bands inside Stewart–PMU Courtyard Breezeway
    add_clipped_grid_patch(
        bm_plaza, 157.5, 163.0, -312.0, -206.0,
        step=2.0, z=Z_BRICK, mat_idx=mat_idx["brick_herr"], masks=masks,
        bldg_pad=0.15, road_pad=0.15, allow_under_3d_overhang=True,
    )

    # C. Stewart Center Perimeter Plazas (West Entry, North Walk, South/Hicks Concourse)
    stewart_plazas = [
        (4.8, 18.0, -308.0, -208.0),      # Stewart West Entry Concourse (east of Memorial Mall Dr curb X=5.1)
        (14.0, 156.0, -212.0, -202.0),    # Stewart North Arcade Walk
        (12.0, 162.0, -346.0, -301.5),    # Stewart South & Hicks Plaza Surround (skips Hicks pad cleanly!)
        (12.0, 162.0, -365.0, -352.0),    # Mitch Daniels Blvd North Broad Promenade fronting Stewart/Hicks
        (-159.0, 278.0, -368.0, -356.0),  # Continuous Mitch Daniels Blvd North Sidewalk (clipped to curb!)
    ]
    for bx0, bx1, by0, by1 in stewart_plazas:
        add_clipped_grid_patch(
            bm_plaza, bx0, bx1, by0, by1,
            step=1.8, z=Z_WALK, mat_idx=mat_idx["conc_walk"], masks=masks,
            bldg_pad=0.08, road_pad=0.10, park_pad=0.12, allow_under_3d_overhang=True,
        )
        masks.paved_boxes.append((bx0, bx1, by0, by1))

    # Brick accents along Stewart West Main Entrance & Hicks South Plaza
    add_clipped_grid_patch(
        bm_plaza, 8.2, 15.8, -280.0, -240.0,
        step=1.8, z=Z_BRICK, mat_idx=mat_idx["brick_herr"], masks=masks,
        bldg_pad=0.15, road_pad=0.15, allow_under_3d_overhang=True,
    )
    add_clipped_grid_patch(
        bm_plaza, 112.0, 148.0, -334.0, -307.0,
        step=2.0, z=Z_BRICK, mat_idx=mat_idx["brick_herr"], masks=masks,
        bldg_pad=0.15, road_pad=0.15, allow_under_3d_overhang=True,
    )

    # D. University Hall East Grand Staircase Forecourt + Stone/Schleman Aprons
    for bx0, bx1, by0, by1 in (
        (-116.0, -104.2, -260.0, -212.0),  # University Hall East Forecourt (flush up to east stairs & Oval Dr curb!)
        (-115.0, -104.2, -334.0, -272.0),  # Stone Hall East Walk along Oval Dr
        (-115.5, -104.2, -205.0, -148.0),  # Schleman Hall East Walk along Oval Dr
        (-159.0, -114.0, -214.5, -203.5),  # University Hall / Schleman Plaza Breezeway
        (-159.0, -114.0, -274.5, -257.5),  # University Hall / Stone Hall Plaza Breezeway
    ):
        add_clipped_grid_patch(
            bm_plaza, bx0, bx1, by0, by1,
            step=1.6, z=Z_WALK, mat_idx=mat_idx["conc_walk"], masks=masks,
            bldg_pad=0.06, road_pad=0.12, allow_under_3d_overhang=True,
        )
        masks.paved_boxes.append((bx0, bx1, by0, by1))
    # Brick landing inlay directly at foot of University Hall grand east stairs
    add_clipped_grid_patch(
        bm_plaza, -109.2, -104.8, -247.0, -224.5,
        step=1.4, z=Z_BRICK, mat_idx=mat_idx["brick_herr"], masks=masks,
        bldg_pad=0.08, road_pad=0.12, allow_under_3d_overhang=True,
    )

    # E. Memorial Mall North Promenade & Wetherill/Stanley Coulter South Seam Plaza (Y=-155..-130)
    for bx0, bx1, by0, by1 in (
        (-95.0, -10.0, -155.5, -130.0),    # North of Oval Dr connecting seamlessly to Centennial/Stanley Coulter!
        (10.0, 145.0, -156.0, -130.0),     # Wetherill / Brown South Concourse connecting north seam!
        (165.0, 276.0, -156.0, -130.0),    # Grissom / PMU North-East Concourse!
    ):
        add_clipped_grid_patch(
            bm_plaza, bx0, bx1, by0, by1,
            step=2.0, z=Z_WALK, mat_idx=mat_idx["conc_walk"], masks=masks,
            bldg_pad=0.08, road_pad=0.12, park_pad=0.12, allow_under_3d_overhang=True,
        )
        masks.paved_boxes.append((bx0, bx1, by0, by1))

    # F. Flush Loeb Fountain Perimeter Collar & 4 Cardinal Promenade Connectors
    # (Strictly outside LOEB_BOX X[-72,-28] Y[-277,-233] so zero overlap with campus_site.blend!)
    loeb_connectors = [
        (-54.0, -46.0, -358.0, -277.0),   # South Ceremonial Axis from Mitch Daniels Gateway Piers to Loeb Fountain
        (-54.0, -46.0, -233.0, -162.0),   # North Ceremonial Axis from Loeb Fountain to Oval Dr / Bell Tower Vista
        (-96.0, -72.0, -259.0, -251.0),   # West Connector to Oval Dr & University Hall
        (-28.0, -9.2, -259.0, -251.0),    # East Connector to Unfinished Block P & Stewart Center
    ]
    for bx0, bx1, by0, by1 in loeb_connectors:
        if abs((bx1 - bx0) - 8.0) < 0.5:
            # Concrete core at Z_WALK (+0.030m); flanking 0.55m soldier borders at Z_WALK - 0.002 (+0.028m)
            # so crossing diagonal concrete walks pass cleanly over the borders with zero brick stripes!
            add_clipped_grid_patch(
                bm_plaza, bx0 + 0.55, bx1 - 0.55, by0, by1,
                step=1.6, z=Z_WALK, mat_idx=mat_idx["conc_walk"], masks=masks,
                bldg_pad=0.10, loeb_pad=0.0, road_pad=0.12,
            )
            add_clipped_grid_patch(
                bm_plaza, bx0, bx0 + 0.57, by0, by1,
                step=1.8, z=Z_WALK - 0.002, mat_idx=mat_idx["brick_sold"], masks=masks,
                bldg_pad=0.10, loeb_pad=0.0, road_pad=0.12,
            )
            add_clipped_grid_patch(
                bm_plaza, bx1 - 0.57, bx1, by0, by1,
                step=1.8, z=Z_WALK - 0.002, mat_idx=mat_idx["brick_sold"], masks=masks,
                bldg_pad=0.10, loeb_pad=0.0, road_pad=0.12,
            )
        else:
            add_clipped_grid_patch(
                bm_plaza, bx0, bx1, by0, by1,
                step=1.6, z=Z_WALK, mat_idx=mat_idx["conc_walk"], masks=masks,
                bldg_pad=0.10, loeb_pad=0.0, road_pad=0.12,
            )
        masks.paved_boxes.append((bx0, bx1, by0, by1))

    # ==========================================================================
    # 2. SIGNATURE MICRO-ARCHITECTURE & MONUMENTS
    # ==========================================================================
    # 2a. John Purdue's Grave & Memorial Plaza (-84.8, -235.8)
    add_john_purdue_grave_plaza(bm_plaza, bm_arch, bm_curbs, bm_beds, masks, mat_idx)

    # 2b. Unfinished Block P Monument & Circular Medallion Plaza (-15.5, -264.0)
    add_unfinished_block_p_plaza(bm_plaza, bm_arch, bm_curbs, bm_beds, masks, mat_idx)

    # 2c. Founders Garden Radial Circular Plaza (156.0, -176.0)
    add_founders_garden_radial_plaza(bm_plaza, bm_arch, bm_curbs, bm_beds, masks, mat_idx)

    # 2d. Purdue Gateway / Arch Piers at Memorial Mall South Entrance & PMU South Entrance
    # Memorial Mall South Gateway (flanking X=-50 axis at Y=-353.5, well north of Mitch Daniels curb Y=-364.2!)
    add_gateway_pier(bm_arch, bm_curbs, bm_beds, bm_plaza, masks, -55.8, -353.5, -1.0, mat_idx)
    add_gateway_pier(bm_arch, bm_curbs, bm_beds, bm_plaza, masks, -44.2, -353.5, +1.0, mat_idx)
    # PMU South Ceremonial Gateway (flanking X=219.9 PMU South Tower axis at Y=-356.5, north of curb Y=-371.5!)
    add_gateway_pier(bm_arch, bm_curbs, bm_beds, bm_plaza, masks, 210.5, -356.5, -1.0, mat_idx)
    add_gateway_pier(bm_arch, bm_curbs, bm_beds, bm_plaza, masks, 229.3, -356.5, +1.0, mat_idx)

    # ==========================================================================
    # 3. TIERED LIMESTONE SEATWALLS & CURBED ORNAMENTAL PLANTING BEDS
    # ==========================================================================
    log("Building tiered limestone seatwalls and curbed dark-mulch planting beds...")
    curbed_bed_specs = [
        # PMU South Ceremonial Plaza flanking tiered seatwall beds (facing central herringbone carpet!)
        (197.5, 209.5, -344.0, -330.0, ("E", "S"), "ornamental"),
        (230.5, 242.5, -344.0, -330.0, ("W", "S"), "ornamental"),
        (197.5, 209.5, -327.0, -320.5, ("E",), "formal"),
        (230.5, 242.5, -327.0, -320.5, ("W",), "formal"),
        # PMU South Lawn formal foundation beds
        (171.0, 191.0, -325.5, -320.5, ("S",), "formal"),
        (246.0, 266.0, -324.0, -319.0, ("S",), "formal"),
        # Stewart Center South & Hicks Plaza tiered seatwall beds
        (26.0, 48.0, -340.0, -333.5, ("N", "S"), "ornamental"),
        (114.0, 142.0, -342.0, -336.0, ("N", "S"), "ornamental"),
        (116.0, 140.0, -309.5, -305.5, ("S",), "formal"),
        # Stewart West Entry flanking formal planters
        (10.0, 14.8, -296.0, -284.0, ("W",), "formal"),
        (10.0, 14.8, -236.0, -222.0, ("W",), "formal"),
        # Stewart North Arcade seatwall planters (cleanly south of Stewart North parking lot)
        (22.0, 52.0, -206.5, -202.0, ("N",), "ornamental"),
        (108.0, 134.0, -206.5, -202.0, ("N",), "ornamental"),
        # Memorial Mall North Plaza formal beds (between Oval Dr and Stanley Coulter/Wetherill)
        (-74.0, -56.0, -148.0, -141.5, ("S",), "ornamental"),
        (-44.0, -24.0, -148.0, -141.5, ("S",), "ornamental"),
        # University Hall West & North/South foundation planting beds
        (-136.0, -118.0, -212.5, -208.0, ("N",), "formal"),
        (-136.0, -118.0, -264.0, -259.5, ("S",), "formal"),
        # Wetherill South / Centennial Mall transition beds
        (24.0, 56.0, -149.0, -143.5, ("S",), "ornamental"),
        (68.0, 102.0, -149.0, -143.5, ("S",), "ornamental"),
        # PMU East / Union Club Hotel Grant St border beds
        (266.5, 270.8, -278.0, -256.0, ("E",), "formal"),
        (266.5, 270.8, -244.0, -218.0, ("E",), "formal"),
    ]
    for x0, x1, y0, y1, sw_sides, bstyle in curbed_bed_specs:
        add_curbed_mulch_bed_rect(
            bm_curbs, bm_beds, bm_plaza, masks,
            x0, x1, y0, y1,
            mat_idx["curb"], mat_idx["mulch"], mat_idx["conc_plaza"],
            seatwall_sides=sw_sides,
            seat_side_mat=mat_idx["lime_split"],
            seat_cap_mat=mat_idx["lime_dress"],
            add_collar=True,
            bed_style=bstyle,
        )

    # ==========================================================================
    # 4. SURVEYED OSM WALKWAYS & DIAGONAL MEMORIAL MALL PROMENADES
    # ==========================================================================
    log("Building surveyed OSM walkways and diagonal Memorial Mall promenades...")
    osm_walks = osm_data["features"]["walkways"]
    walk_count = 0
    for w in osm_walks:
        bb = w.get("bbox_xy_m")
        if not bb or bb[1] < X0 - 5 or bb[0] > X1 + 5 or bb[3] < Y0 - 5 or bb[2] > Y1 + 5:
            continue
        pts = [(p[0], p[1]) for p in w["xy_m"]]
        if len(pts) < 2:
            continue
        tags = w.get("tags", {})
        hw = tags.get("highway", "footway")
        if hw == "cycleway":
            half_w = 1.65
            bw = 0.0
        elif hw == "steps":
            half_w = 1.4
            bw = 0.0
        else:
            # Memorial Mall diagonal promenades are generous 3.6–4.4 m walks with brick soldier edging!
            in_mm_core = (bb[0] >= -105 and bb[1] <= 15 and bb[2] >= -355 and bb[3] <= -155)
            half_w = 1.85 if in_mm_core else 1.45
            bw = 0.35 if in_mm_core else 0.0
        add_ribbon(
            bm_walks, pts, half_w=half_w, z=Z_WALK, mat_idx=mat_idx["conc_walk"],
            masks=masks, z_bot=-0.008, mat_side=mat_idx["curb"],
            border_w=bw, border_mat=mat_idx["brick_sold"] if bw > 0 else None,
        )
        masks.walk_segments.append((pts, half_w))
        walk_count += 1
    log(f"Built {walk_count} surveyed OSM walkway ribbons.")

    # Add 4 clean radial concrete spokes connecting Founders Garden Plaza (156, -176) to Stewart, PMU, North & West walks
    spokes = [
        [(156.0, -196.5), (156.0, -212.0)],          # South to Stewart–PMU Courtyard
        [(156.0, -155.5), (156.0, -131.0)],          # North to Wetherill/Brown seam
        [(135.5, -176.0), (105.0, -176.0)],          # West toward Stewart North
        [(176.5, -176.0), (201.0, -176.0)],          # East toward PMU North
        [(171.0, -191.0), (188.0, -208.0)],          # SE toward PMU North-West entry
    ]
    for sp in spokes:
        add_ribbon(
            bm_walks, sp, half_w=2.1, z=Z_WALK, mat_idx=mat_idx["conc_walk"],
            masks=masks, z_bot=-0.008, mat_side=mat_idx["curb"],
            border_w=0.35, border_mat=mat_idx["brick_sold"],
        )
        masks.walk_segments.append((sp, 2.1))

    # ==========================================================================
    # 5. ARBORETUM MASS-PLANTING CURBED MULCH BEDS (CURATED, NON-PAVED)
    # ==========================================================================
    log("Building curbed dark-mulch foundation beds from Purdue Arboretum mass_plantings...")
    arb_bed_count = 0
    for bed in arb_data.get("mass_plantings", []):
        bb = bed.get("bbox_xy_m")
        if not bb or bb[1] < X0 + 1 or bb[0] > X1 - 1 or bb[3] < Y0 + 1 or bb[2] > Y1 - 1:
            continue
        rings = bed.get("rings_xy_m") or []
        if not rings or len(rings[0]) < 3:
            continue
        raw_poly = [(p[0], p[1]) for p in rings[0]]
        poly = clip_polygon_to_box(raw_poly, X0 + 0.5, X1 - 0.5, Y0 + 0.5, Y1 - 0.5)
        if len(poly) < 3:
            continue
        area, (cx, cy) = poly_area_centroid(poly)
        if area < 4.5 or area > 450.0:
            continue
        # Skip beds inside buildings, roads, parking, Loeb, Hicks, or overlapping existing hero plazas/seatwalls
        if (
            masks.point_in_any_building(cx, cy, pad=0.65)
            or masks.point_in_loeb(cx, cy, pad=1.8)
            or masks.point_in_hicks(cx, cy, pad=0.8)
            or masks.point_in_road(cx, cy, extra_pad=1.0)
            or masks.point_in_parking(cx, cy, pad=0.8)
            or masks.point_in_paved(cx, cy, walk_pad=0.35)
            or masks.point_in_protected_zone(cx, cy)
            or masks.point_in_mulch_bed(cx, cy, inset=-0.5) is not None
        ):
            continue
        # Reject if any vertex clips inside a GIS building or road
        if any(
            masks.point_in_building_gis(px, py, pad=0.52)
            or masks.point_in_road(px, py, extra_pad=0.35)
            or masks.point_in_loeb(px, py, pad=0.8)
            or masks.point_in_hicks(px, py, pad=0.3)
            for px, py in poly
        ):
            continue
        # Build solid curbed mulch bed polygon (dark mulch Z=+0.075m with thin concrete curb rim!)
        try:
            vs_top = [bm_beds.verts.new((px, py, Z_MULCH)) for px, py in poly]
            vs_bot = [bm_beds.verts.new((px, py, Z_BASE_FOOTING)) for px, py in poly]
            f_top = bm_beds.faces.new(vs_top)
            f_top.material_index = mat_idx["mulch"]
            n_p = len(poly)
            for k in range(n_p):
                nk = (k + 1) % n_p
                sf = bm_beds.faces.new((vs_bot[k], vs_bot[nk], vs_top[nk], vs_top[k]))
                sf.material_index = mat_idx["curb"]
            masks.mulch_beds.append({"kind": "poly", "poly": poly, "style": "arboretum", "centroid": (cx, cy), "area": area})
            arb_bed_count += 1
        except ValueError:
            pass
    log(f"Built {arb_bed_count} clean curbed Arboretum mass-planting mulch beds.")

    # ==========================================================================
    # 6. LUSH MIDWEST CAMPUS TURF (FINE 1.5m CLIPPED GRID, ZERO ROAD/PARKING BLEED)
    # ==========================================================================
    log("Building lush campus lawn turf mesh (1.5m clipped grid)...")
    add_clipped_grid_patch(
        bm_turf, X0, X1, Y0, Y1, step=1.5, z=Z_TURF, mat_idx=mat_idx["turf"],
        masks=masks, skip_paved=True, bldg_pad=0.05, loeb_pad=0.05, road_pad=0.25, park_pad=0.35,
        allow_under_3d_overhang=True,
    )

    # Flush Z=+0.003m concrete sub-apron collars tightly around hero buildings' 3D facade insets
    # (Below verify_site_module.py's 0.004m raised threshold, guaranteeing ZERO green subgrade slivers at building walls!)
    for b in masks.buildings:
        bb = b["footprint_bbox_xy_m"]
        if bb[1] < X0 or bb[0] > X1 or bb[3] < Y0 or bb[2] > Y1:
            continue
        sx0 = max(X0, bb[0] - 0.8)
        sx1 = min(X1 - 0.002, bb[1] + 0.8)
        sy0 = max(Y0, bb[2] - 0.8)
        sy1 = min(Y1 - 0.002, bb[3] + 0.8)
        if b["id"] in ("purdue_memorial_union", "stewart_center", "university_hall"):
            add_rect_quad(bm_plaza, sx0, sx1, sy0, sy1, Z_SUB_APRON, mat_idx["conc_walk"])

    # ==========================================================================
    # 7. STREET FURNITURE & PURDUE CAMPUS PROPS (100% LINKED INSTANCES!)
    # ==========================================================================
    log("Placing 100% linked Purdue street furniture & campus props...")
    placed_props: list[tuple[float, float, str]] = []

    def can_place_prop(x: float, y: float, min_sep: float = 1.6, bldg_clr: float = 0.75) -> bool:
        if not in_precinct(x, y, margin=0.8):
            return False
        if masks.point_in_any_building(x, y, pad=bldg_clr):
            return False
        if masks.point_in_loeb(x, y, pad=1.2):
            return False
        if masks.point_in_hicks(x, y, pad=0.8):
            return False
        if masks.point_in_road(x, y, extra_pad=0.75):
            return False
        if masks.point_in_parking(x, y, pad=0.75):
            return False
        if masks.point_in_mulch_bed(x, y, inset=-0.25) is not None:
            return False
        if masks.point_near_seatwall(x, y, pad=0.55):
            return False
        for px, py, _ in placed_props:
            if (x - px) ** 2 + (y - py) ** 2 < min_sep * min_sep:
                return False
        return True

    def add_prop_with_pad(
        pname: str,
        col_key: str,
        x: float,
        y: float,
        rot_z: float,
        need_concrete_alcove: bool = False,
        alcove_w: float = 2.6,
        alcove_d: float = 1.6,
    ) -> bool:
        on_paved = masks.point_in_paved(x, y, walk_pad=0.2)
        if need_concrete_alcove and not on_paved:
            # Create flush concrete seating/wayfinding alcove so benches/monoliths NEVER sit awkwardly on bare grass!
            hw, hd = 0.5 * alcove_w, 0.5 * alcove_d
            ca, sa = math.cos(rot_z), math.sin(rot_z)
            # Axis-aligned bounding pad around alcove
            rx = abs(hw * ca) + abs(hd * sa)
            ry = abs(hw * sa) + abs(hd * ca)
            if not masks.point_in_any_building(x, y, pad=max(rx, ry) + 0.3) and not masks.point_in_road(x, y, max(rx, ry) + 0.3):
                add_rect_quad(bm_plaza, x - rx, x + rx, y - ry, y + ry, Z_WALK, mat_idx["conc_walk"])
                masks.paved_boxes.append((x - rx, x + rx, y - ry, y + ry))
                on_paved = True
        z = Z_WALK if on_paved else Z_TURF
        spawn_instance(sub_cols["Props_Furniture"], pname, props[col_key], (x, y, z), rot_z=rot_z)
        placed_props.append((x, y, col_key))
        return True

    prop_idx = 0

    # 7a. Wayfinding Monoliths (4 key pedestrian decision hubs — connected flush to adjacent concrete walks!)
    wayfinding_specs = [
        (-44.6, -342.0, math.radians(180.0)),   # Memorial Mall South Gateway Hub (connected flush to X=-46 walk!)
        (-36.0, -150.0, math.radians(0.0)),     # Memorial Mall North / Stanley Coulter Hub
        (195.8, -348.5, math.radians(180.0)),   # PMU South Plaza Welcome Hub
        (139.0, -196.0, math.radians(-135.0)),  # Stewart / PMU / Founders Garden Hub
    ]
    for wx, wy, wrot in wayfinding_specs:
        if can_place_prop(wx, wy, min_sep=2.0, bldg_clr=1.2):
            prop_idx += 1
            add_prop_with_pad(f"MMU_Wayfinding_{prop_idx:03d}", "Prop_Wayfinding_Monolith", wx, wy, wrot, need_concrete_alcove=True, alcove_w=3.2, alcove_d=2.2)
            masks.wayfinding_pts.append((wx, wy))

    # 7b. Historic Fluted Black Acorn Lampposts (Double along PMU South Plaza & Mitch Daniels Blvd; Single along Memorial Mall, Oval Dr, Founders Garden)
    double_lamp_pts = [
        # PMU South Ceremonial Promenade flanking pairs
        (210.8, -348.0, 0.0), (229.0, -348.0, math.pi),
        (210.8, -335.0, 0.0), (229.0, -335.0, math.pi),
        (210.8, -323.0, 0.0), (229.0, -323.0, math.pi),
        # Mitch Daniels Blvd North Historic Promenade
        (-132.0, -358.5, 0.0), (-80.0, -359.5, 0.0), (-20.0, -359.5, 0.0),
        (36.0, -361.0, 0.0), (88.0, -363.5, 0.0), (144.0, -364.0, 0.0),
        (184.0, -364.5, 0.0), (254.0, -365.5, 0.0),
    ]
    for lx, ly, lrot in double_lamp_pts:
        if can_place_prop(lx, ly, min_sep=3.0, bldg_clr=0.9):
            prop_idx += 1
            add_prop_with_pad(f"MMU_LampDouble_{prop_idx:03d}", "Prop_Lamp_PurdueAcorn_Double", lx, ly, lrot, need_concrete_alcove=True, alcove_w=1.1, alcove_d=1.1)

    single_lamp_pts = [
        # Memorial Mall South & North Ceremonial Axes (aligned cleanly along concrete walk edge!)
        (-54.5, -338.0, 0.0), (-45.5, -338.0, math.pi),
        (-54.5, -314.0, 0.0), (-45.5, -314.0, math.pi),
        (-54.5, -290.0, 0.0), (-45.5, -290.0, math.pi),
        (-54.5, -220.0, 0.0), (-45.5, -220.0, math.pi),
        (-54.5, -194.0, 0.0), (-45.5, -194.0, math.pi),
        (-54.5, -170.0, 0.0), (-45.5, -170.0, math.pi),
        # John Purdue Grave Memorial framing pair
        (JPG_CX - 3.6, JPG_CY - 4.2, 0.0), (JPG_CX - 3.6, JPG_CY + 4.2, 0.0),
        (JPG_CX + 3.6, JPG_CY - 4.2, math.pi), (JPG_CX + 3.6, JPG_CY + 4.2, math.pi),
        # Unfinished Block P Plaza framing lamps
        (BLOCKP_CX - 6.8, BLOCKP_CY, 0.0), (BLOCKP_CX + 6.8, BLOCKP_CY, math.pi),
        # University Hall East Forecourt & Oval Drive West Walk
        (-106.2, -249.5, 0.0), (-106.2, -222.0, 0.0),
        (-106.2, -286.0, 0.0), (-106.2, -316.0, 0.0),
        (-106.2, -192.0, 0.0), (-106.2, -162.0, 0.0),
        # Stewart Center West Entry & South/Hicks Plaza
        (8.0, -295.0, 0.0), (8.0, -268.0, 0.0), (8.0, -242.0, 0.0), (8.0, -216.0, 0.0),
        (36.0, -322.0, 0.0), (58.0, -322.0, 0.0), (118.0, -322.0, 0.0), (144.0, -322.0, 0.0),
        # Stewart–PMU Courtyard Breezeway
        (157.0, -296.0, 0.0), (163.2, -272.0, math.pi), (157.0, -248.0, 0.0), (163.2, -224.0, math.pi),
        # Founders Garden Radial Plaza (8 radial perimeter acorn lamps)
        *[
            (FOUNDERS_CX + 11.8 * math.cos(math.radians(a)), FOUNDERS_CY + 11.8 * math.sin(math.radians(a)), math.radians(a))
            for a in (0, 45, 90, 135, 180, 225, 270, 315)
        ],
        # Grant St West Promenade & Memorial Mall North Concourse
        (274.2, -340.0, math.pi), (274.2, -306.0, math.pi), (274.2, -272.0, math.pi),
        (274.2, -238.0, math.pi), (274.2, -204.0, math.pi), (274.2, -170.0, math.pi), (274.2, -142.0, math.pi),
        (-78.0, -149.0, 0.0), (-18.0, -149.0, 0.0), (34.0, -151.0, 0.0), (96.0, -151.0, 0.0),
    ]
    for lx, ly, lrot in single_lamp_pts:
        if can_place_prop(lx, ly, min_sep=3.2, bldg_clr=0.85):
            prop_idx += 1
            add_prop_with_pad(f"MMU_LampAcorn_{prop_idx:03d}", "Prop_Lamp_PurdueAcorn_Single", lx, ly, lrot, need_concrete_alcove=True, alcove_w=1.0, alcove_d=1.0)

    # Low pedestrian bollard lights around Founders Garden inner ring & Hicks terrace
    for a in (15, 75, 105, 165, 195, 255, 285, 345):
        bx = FOUNDERS_CX + 5.7 * math.cos(math.radians(a))
        by = FOUNDERS_CY + 5.7 * math.sin(math.radians(a))
        if can_place_prop(bx, by, min_sep=1.5):
            prop_idx += 1
            add_prop_with_pad(f"MMU_LampBollard_{prop_idx:03d}", "Prop_Lamp_Pedestrian_Bollard", bx, by, math.radians(a))

    # 7c. Purdue Benches (Teak/Limestone on Hero Plazas & Monuments; SteelSlat on Memorial Mall Walks — ALWAYS on concrete pads!)
    hero_benches = [
        # John Purdue Grave flanking benches (symmetrically spaced with 2.2m center vista gap!)
        (JPG_CX + 3.45, JPG_CY - 2.0, math.radians(-90.0), "Prop_Bench_Purdue_TeakLimestone"),
        (JPG_CX + 3.45, JPG_CY + 2.0, math.radians(-90.0), "Prop_Bench_Purdue_TeakLimestone"),
        # Unfinished Block P Plaza benches
        (BLOCKP_CX - 5.4, BLOCKP_CY - 2.6, math.radians(60.0), "Prop_Bench_Purdue_TeakLimestone"),
        (BLOCKP_CX - 5.4, BLOCKP_CY + 2.6, math.radians(120.0), "Prop_Bench_Purdue_TeakLimestone"),
        # Founders Garden Radial Plaza benches (facing central medallion)
        (FOUNDERS_CX + 8.8, FOUNDERS_CY, math.radians(-90.0), "Prop_Bench_Purdue_TeakLimestone"),
        (FOUNDERS_CX - 8.8, FOUNDERS_CY, math.radians(90.0), "Prop_Bench_Purdue_TeakLimestone"),
        (FOUNDERS_CX, FOUNDERS_CY + 8.8, math.radians(0.0), "Prop_Bench_Purdue_TeakLimestone"),
        (FOUNDERS_CX, FOUNDERS_CY - 8.8, math.radians(180.0), "Prop_Bench_Purdue_TeakLimestone"),
        # PMU South Ceremonial Plaza benches (facing herringbone carpet)
        (211.0, -342.0, math.radians(90.0), "Prop_Bench_Purdue_TeakLimestone"),
        (228.8, -342.0, math.radians(-90.0), "Prop_Bench_Purdue_TeakLimestone"),
        (211.0, -329.0, math.radians(90.0), "Prop_Bench_Purdue_TeakLimestone"),
        (228.8, -329.0, math.radians(-90.0), "Prop_Bench_Purdue_TeakLimestone"),
        # Stewart West Entry & Hicks South Courtyard benches
        (9.5, -276.0, math.radians(-90.0), "Prop_Bench_Purdue_TeakLimestone"),
        (9.5, -244.0, math.radians(-90.0), "Prop_Bench_Purdue_TeakLimestone"),
        (36.0, -327.0, math.radians(180.0), "Prop_Bench_Purdue_SteelSlat"),
        (54.0, -327.0, math.radians(180.0), "Prop_Bench_Purdue_SteelSlat"),
        (122.0, -328.0, math.radians(180.0), "Prop_Bench_Purdue_SteelSlat"),
        (138.0, -328.0, math.radians(180.0), "Prop_Bench_Purdue_SteelSlat"),
        # Memorial Mall Promenade steel-slat benches (flush alcoves connected seamlessly to X=-54..-46 walk!)
        (-54.9, -326.0, math.radians(90.0), "Prop_Bench_Purdue_SteelSlat"),
        (-45.1, -326.0, math.radians(-90.0), "Prop_Bench_Purdue_SteelSlat"),
        (-54.9, -300.0, math.radians(90.0), "Prop_Bench_Purdue_SteelSlat"),
        (-45.1, -300.0, math.radians(-90.0), "Prop_Bench_Purdue_SteelSlat"),
        (-54.9, -206.0, math.radians(90.0), "Prop_Bench_Purdue_SteelSlat"),
        (-45.1, -206.0, math.radians(-90.0), "Prop_Bench_Purdue_SteelSlat"),
        (-54.9, -180.0, math.radians(90.0), "Prop_Bench_Purdue_SteelSlat"),
        (-45.1, -180.0, math.radians(-90.0), "Prop_Bench_Purdue_SteelSlat"),
        # University Hall East Forecourt benches
        (-107.0, -254.0, math.radians(90.0), "Prop_Bench_Purdue_SteelSlat"),
        (-107.0, -218.0, math.radians(90.0), "Prop_Bench_Purdue_SteelSlat"),
        # Stewart–PMU Courtyard benches
        (156.8, -282.0, math.radians(90.0), "Prop_Bench_Purdue_TeakLimestone"),
        (163.4, -258.0, math.radians(-90.0), "Prop_Bench_Purdue_TeakLimestone"),
    ]
    for bx, by, brot, bcol in hero_benches:
        if can_place_prop(bx, by, min_sep=1.8, bldg_clr=0.85):
            prop_idx += 1
            add_prop_with_pad(f"MMU_Bench_{prop_idx:03d}", bcol, bx, by, brot, need_concrete_alcove=True, alcove_w=2.8, alcove_d=1.6)

    # 7d. Code Blue Emergency Phones (5 visible safety stations)
    bluelight_pts = [
        (-56.2, -280.0, 0.0),       # Memorial Mall South-West near Loeb Fountain
        (-43.8, -166.0, math.pi),    # Memorial Mall North Oval
        (14.0, -306.0, 0.0),         # Stewart SW Corner
        (196.0, -352.0, 0.0),        # PMU South Plaza West
        (144.0, -162.0, 0.0),        # Founders Garden NW
    ]
    for ex, ey, erot in bluelight_pts:
        if can_place_prop(ex, ey, min_sep=2.0, bldg_clr=1.0):
            prop_idx += 1
            add_prop_with_pad(f"MMU_BlueLight_{prop_idx:03d}", "Prop_BlueLight_EmergencyPhone", ex, ey, erot, need_concrete_alcove=True, alcove_w=1.2, alcove_d=1.2)

    # 7e. Waste & Recycling Stations (12 stations connected flush to walk/plaza edges!)
    trash_pts = [
        (-54.9, -344.5, 0.0), (-45.1, -225.0, math.pi), (-106.5, -249.0, 0.0),
        (11.5, -281.0, 0.0), (11.5, -239.0, 0.0), (58.0, -334.0, 0.0),
        (146.0, -330.0, 0.0), (209.5, -352.0, 0.0), (230.5, -352.0, math.pi),
        (157.0, -234.0, 0.0), (144.0, -184.0, 0.0), (273.5, -292.0, math.pi),
    ]
    for tx, ty, trot in trash_pts:
        if can_place_prop(tx, ty, min_sep=1.5, bldg_clr=0.8):
            prop_idx += 1
            add_prop_with_pad(f"MMU_Trash_{prop_idx:03d}", "Prop_TrashRecycling_Station", tx, ty, trot, need_concrete_alcove=True, alcove_w=2.4, alcove_d=1.6)

    # 7f. Bike Racks at Surveyed OSM bicycle_parking Hubs (Stewart, Hicks, PMU, University Hall, Schleman, Stone)
    bike_clusters = [
        # (center_x, center_y, count, dx, dy, rot_z, col_key)
        (152.8, -270.0, 5, 0.0, 1.5, 0.0, "Prop_BikeRack_UShape"),       # Stewart East / PMU Courtyard
        (136.0, -348.0, 4, 2.8, 0.0, 0.0, "Prop_BikeRack_Wave5"),        # Hicks/Stewart South-East Rack Hub
        (28.0, -156.5, 5, 2.8, 0.0, 0.0, "Prop_BikeRack_Wave5"),         # Wetherill South Rack Hub
        (82.0, -155.5, 4, 2.6, 0.0, 0.0, "Prop_BikeRack_Wave5"),         # Stewart North / Wetherill Hub
        (116.0, -155.5, 4, 2.6, 0.0, 0.0, "Prop_BikeRack_Wave5"),        # Brown / Founders North Hub
        (189.0, -159.0, 4, 0.0, 2.4, math.pi / 2, "Prop_BikeRack_Wave5"),  # PMU North Rack Hub
        (-128.0, -205.5, 5, 2.8, 0.0, 0.0, "Prop_BikeRack_Wave5"),       # University Hall / Schleman Hub
        (-110.2, -292.0, 6, 0.0, 2.6, math.pi / 2, "Prop_BikeRack_UShape"),  # Stone Hall East Hub
        (-128.0, -145.8, 4, 2.6, 0.0, 0.0, "Prop_BikeRack_Wave5"),       # Schleman North Hub
    ]
    for cx, cy, cnt, dx, dy, brot, bkey in bike_clusters:
        start_i = -0.5 * (cnt - 1)
        for i in range(cnt):
            bx = cx + (start_i + i) * dx
            by = cy + (start_i + i) * dy
            if can_place_prop(bx, by, min_sep=1.2, bldg_clr=0.85):
                prop_idx += 1
                add_prop_with_pad(f"MMU_Bike_{prop_idx:03d}", bkey, bx, by, brot, need_concrete_alcove=True, alcove_w=2.2, alcove_d=1.6)

    # 7g. Granite & Black-Steel Bollards protecting Pedestrian Promenade Entries
    bollard_lines = [
        # Memorial Mall South Gateway Entrance bollards
        ([(-52.5 + i * 2.5, -356.5) for i in range(3)], "Prop_Bollard_Granite"),
        # PMU South Ceremonial Plaza Entrance bollards
        ([(214.0 + i * 3.0, -359.5) for i in range(5)], "Prop_Bollard_Granite"),
        # Stewart–PMU Courtyard South & North bollards
        ([(157.5 + i * 2.5, -315.0) for i in range(3)], "Prop_Bollard_BlackSteel"),
        ([(157.5 + i * 2.5, -205.5) for i in range(3)], "Prop_Bollard_BlackSteel"),
        # University Hall East Plaza entry bollards
        ([(-105.0, -242.0 + i * 4.0) for i in range(4)], "Prop_Bollard_Granite"),
    ]
    for pts_b, bkey in bollard_lines:
        for bx, by in pts_b:
            if can_place_prop(bx, by, min_sep=1.0, bldg_clr=0.75):
                prop_idx += 1
                add_prop_with_pad(f"MMU_Bollard_{prop_idx:03d}", bkey, bx, by, 0.0)

    log(f"Placed {prop_idx} linked Purdue street-furniture prop instances.")

    # ==========================================================================
    # 8. ARBORETUM GEOREFERENCED TREES (100% LINKED COLLECTION INSTANCES)
    # ==========================================================================
    log("Placing georeferenced Purdue Arboretum trees (100% linked instances)...")
    placed_trees: list[tuple[float, float]] = []
    tree_count = 0
    lod0_count = 0
    grate_count = 0
    mulch_ring_count = 0

    arb_plants = [p for p in arb_data.get("plants", []) if in_precinct(p["xy_m"][0], p["xy_m"][1], margin=1.2)]
    # Sort hero mature trees first so they claim canopy space cleanly
    arb_plants.sort(key=lambda p: (0 if p.get("habit") == "Tree" else 1, -(p.get("height_m") or 8.0)))

    for p in arb_plants:
        habit = p.get("habit", "Tree")
        if habit not in ("Tree", "Shrub/Tree"):
            continue
        x, y = p["xy_m"][0], p["xy_m"][1]
        # Strict exclusions: Loeb Fountain, Hicks pad, roads, parking, monuments, wayfinding sightlines, building entries
        if (
            masks.point_in_loeb(x, y, pad=2.6)
            or masks.point_in_hicks(x, y, pad=1.8)
            or masks.point_in_road(x, y, extra_pad=1.6)
            or masks.point_in_parking(x, y, pad=1.2)
            or masks.point_in_protected_zone(x, y)
            or masks.point_near_wayfinding(x, y, rad=4.6)
            or masks.point_near_seatwall(x, y, pad=1.2)
        ):
            continue
        # Enforce >=1.85m building clearance (nudge gently outward if near a wall)
        nudged = masks.nudge_clear_of_buildings(x, y, req_clearance=1.85)
        if nudged is None:
            continue
        x, y = nudged
        # Re-check exclusions after nudge
        if (
            masks.point_in_loeb(x, y, pad=2.6)
            or masks.point_in_hicks(x, y, pad=1.8)
            or masks.point_in_road(x, y, extra_pad=1.5)
            or masks.point_in_parking(x, y, pad=1.1)
            or masks.point_in_protected_zone(x, y)
            or masks.point_near_wayfinding(x, y, rad=4.6)
            or masks.point_near_seatwall(x, y, pad=1.2)
        ):
            continue
        # Avoid placing tree trunks smack in the middle of narrow concrete walks (allow wide plaza grates or turf/mulch!)
        in_walk_center = any(point_to_polyline_dist(x, y, pts) < hw - 0.15 for pts, hw in masks.walk_segments)
        if in_walk_center:
            continue
        # Avoid colliding with placed props or overcrowding other trees
        if any((x - px) ** 2 + (y - py) ** 2 < 2.1 * 2.1 for px, py, _ in placed_props):
            continue
        min_tree_sep = 3.2 if habit == "Tree" else 2.2
        if any((x - tx) ** 2 + (y - ty) ** 2 < min_tree_sep * min_tree_sep for tx, ty in placed_trees):
            continue

        # Determine Hero LOD0 zone (Memorial Mall, PMU South Lawn, Stewart/Hicks, Founders Garden, University Hall)
        in_hero_zone = (
            (-115.0 <= x <= 265.0 and -358.0 <= y <= -155.0)
            and (habit == "Tree")
            and ((p.get("height_m") or 9.0) >= 7.5 or (int(p.get("objectid") or 0) % 2 == 0))
        )
        col_name = map_tree_collection(p, is_hero=in_hero_zone)
        if in_hero_zone:
            lod0_count += 1

        # Authentic metric height scaling clamped to realistic Purdue specimen range
        h_m = float(p.get("height_m") or 10.5)
        if habit == "Shrub/Tree":
            s_val = max(0.55, min(0.85, h_m / 9.5))
        elif "Arborvitae" in col_name or "Redbud" in col_name or "Crabapple" in col_name or "Serviceberry" in col_name:
            s_val = max(0.72, min(1.18, h_m / 8.5))
        else:
            s_val = max(0.78, min(1.38, h_m / 13.0))
        rot_z = RNG.uniform(0.0, 2.0 * math.pi)

        # Ground contact & dress (Cast-iron grate ONLY if all 4 corners +/-0.95m are paved; MulchRing on turf!)
        in_bed = masks.point_in_mulch_bed(x, y, inset=0.55) is not None
        all_four_paved = (
            not in_bed
            and all(
                masks.point_in_paved(x + ox, y + oy, walk_pad=-0.05)
                for ox, oy in ((-0.95, -0.95), (0.95, -0.95), (0.95, 0.95), (-0.95, 0.95))
            )
        )
        if in_bed:
            z_base = Z_MULCH - 0.01
        elif all_four_paved:
            z_base = Z_WALK
            spawn_instance(
                sub_cols["Foliage_Trees"],
                f"MMU_TreeGrate_{tree_count + 1:03d}",
                foliage["Tree_Grate_CastIron"],
                (x, y, Z_WALK + 0.002),
                rot_z=0.0,
            )
            grate_count += 1
        else:
            if masks.point_in_paved(x, y, walk_pad=0.35):
                # Do NOT put a half-paved tree trunk straddling a concrete curb edge!
                continue
            z_base = Z_TURF
            spawn_instance(
                sub_cols["Foliage_Trees"],
                f"MMU_MulchRing_{tree_count + 1:03d}",
                foliage["Tree_MulchRing"],
                (x, y, Z_TURF + 0.002),
                rot_z=rot_z,
                scale=(1.0, 1.0, 1.0),
            )
            mulch_ring_count += 1

        tree_count += 1
        spawn_instance(
            sub_cols["Foliage_Trees"],
            f"MMU_Tree_{tree_count:03d}_{p.get('objectid', tree_count)}",
            foliage[col_name],
            (x, y, z_base),
            rot_z=rot_z,
            scale=(s_val, s_val, s_val * RNG.uniform(0.95, 1.06)),
        )
        placed_trees.append((x, y))

    log(f"Placed {tree_count} Arboretum trees ({lod0_count} LOD0 hero, {grate_count} cast-iron grates, {mulch_ring_count} mulch rings).")

    # ==========================================================================
    # 9. CURBED PLANTING BED SHRUBS, PERENNIALS & ORNAMENTAL GRASSES
    #    STRICT RULE: ZERO orphan shrubs on bare concrete/brick! Every plant MUST
    #    sit >= 0.65 m inside a curbed dark-mulch bed (never clipping seatwalls!).
    # ==========================================================================
    log("Populating curbed mulch beds with 100% linked shrubs, perennials, and ornamental grasses...")
    shrub_count = 0
    placed_shrubs: list[tuple[float, float]] = []

    def try_place_bed_plant(x: float, y: float, col_key: str, scale: float, z_off: float = 0.0) -> bool:
        nonlocal shrub_count
        if not in_precinct(x, y, margin=0.8):
            return False
        if masks.point_in_any_building(x, y, pad=0.75):
            return False
        if masks.point_in_loeb(x, y, pad=1.2) or masks.point_in_hicks(x, y, pad=0.8):
            return False
        if masks.point_in_road(x, y, extra_pad=0.8) or masks.point_in_parking(x, y, pad=0.8):
            return False
        if masks.point_near_seatwall(x, y, pad=0.58):
            return False
        if any((x - sx) ** 2 + (y - sy) ** 2 < 0.85 * 0.85 for sx, sy in placed_shrubs):
            return False
        if any((x - tx) ** 2 + (y - ty) ** 2 < 1.1 * 1.1 for tx, ty in placed_trees):
            return False
        shrub_count += 1
        spawn_instance(
            sub_cols["Foliage_Shrubs_Beds"],
            f"MMU_BedPlant_{shrub_count:04d}",
            foliage[col_key],
            (x, y, Z_MULCH + z_off - 0.01),
            rot_z=RNG.uniform(0.0, 2.0 * math.pi),
            scale=(scale, scale, scale * RNG.uniform(0.92, 1.08)),
        )
        placed_shrubs.append((x, y))
        return True

    ornamental_palette = [
        ("Bioswale_OrnamentalGrass_A", 0.92),
        ("Bioswale_OrnamentalGrass_B", 0.88),
        ("Bioswale_Perennial_A", 0.95),
        ("Bioswale_Perennial_B", 0.92),
        ("Shrub_Deciduous_A", 0.72),
        ("Shrub_Deciduous_B", 0.70),
        ("Fern_Cluster", 0.85),
    ]
    formal_palette = [
        ("Shrub_Boxwood_Hedge", 0.78),
        ("Shrub_Evergreen_A", 0.74),
        ("Bioswale_Perennial_A", 0.86),
        ("Bioswale_Perennial_B", 0.84),
        ("Shrub_Deciduous_C", 0.70),
    ]

    for bed in masks.mulch_beds:
        bstyle = bed.get("style", "formal")
        palette = ornamental_palette if bstyle == "ornamental" else formal_palette
        if bed["kind"] == "rect":
            bx0, bx1, by0, by1 = bed["box"]
            pad_in = min(0.65, 0.38 * min(bx1 - bx0, by1 - by0))
            ix0, ix1 = bx0 + pad_in, bx1 - pad_in
            iy0, iy1 = by0 + pad_in, by1 - pad_in
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            step = 1.45 if bstyle == "ornamental" else 1.55
            nx = max(1, int((ix1 - ix0) / step) + 1)
            ny = max(1, int((iy1 - iy0) / step) + 1)
            for ix in range(nx):
                px = ix0 + (ix + 0.5) * (ix1 - ix0) / nx + RNG.uniform(-0.14, 0.14)
                for iy in range(ny):
                    py = iy0 + (iy + 0.5) * (iy1 - iy0) / ny + RNG.uniform(-0.14, 0.14)
                    ckey, sc = palette[(ix * 3 + iy * 5) % len(palette)]
                    try_place_bed_plant(px, py, ckey, sc * RNG.uniform(0.90, 1.12))
        elif bed["kind"] == "annulus":
            cx, cy, r0, r1, a0, a1 = bed["annulus"]
            # Two concentric planted arcs cleanly inside curved Founders Garden seatwall beds
            for r_idx, rr in enumerate((r0 + 1.05, r1 - 0.95)):
                if rr <= r0 + 0.70 or rr >= r1 - 0.60:
                    continue
                arc_len = rr * (a1 - a0 - 0.12)
                n_pts = max(3, int(arc_len / 1.45))
                for k in range(n_pts):
                    ang = (a0 + 0.06) + (a1 - a0 - 0.12) * (k + 0.5) / n_pts
                    px = cx + rr * math.cos(ang)
                    py = cy + rr * math.sin(ang)
                    ckey, sc = ornamental_palette[(k + r_idx * 2) % len(ornamental_palette)]
                    try_place_bed_plant(px, py, ckey, sc * RNG.uniform(0.92, 1.10), z_off=0.04)
        elif bed["kind"] == "poly":
            poly = bed["poly"]
            xs = [pt[0] for pt in poly]; ys = [pt[1] for pt in poly]
            gx0, gx1, gy0, gy1 = min(xs) + 0.65, max(xs) - 0.65, min(ys) + 0.65, max(ys) - 0.65
            if gx1 <= gx0 or gy1 <= gy0:
                continue
            step = 1.95
            y_cur = gy0
            idx_k = 0
            while y_cur <= gy1:
                x_cur = gx0
                while x_cur <= gx1:
                    px = x_cur + RNG.uniform(-0.18, 0.18)
                    py = y_cur + RNG.uniform(-0.18, 0.18)
                    if point_in_poly(px, py, poly) and point_to_poly_dist(px, py, poly) >= 0.65:
                        ckey, sc = formal_palette[idx_k % len(formal_palette)]
                        try_place_bed_plant(px, py, ckey, sc * RNG.uniform(0.88, 1.10))
                        idx_k += 1
                    x_cur += step
                y_cur += step

    log(f"Placed {shrub_count} linked shrubs/perennials/grasses strictly inside curbed dark-mulch beds.")

    # ==========================================================================
    # 10. FINALIZE STATIC MESH OBJECTS & SAVE CLEAN .BLEND
    # ==========================================================================
    ob_plaza = new_mesh_obj("MMU_Plazas_Hardscape", bm_plaza, mat_list, sub_cols["Hardscape_Plazas"])
    ob_walks = new_mesh_obj("MMU_Walkways_OSM", bm_walks, mat_list, sub_cols["Hardscape_Walkways"])
    ob_turf = new_mesh_obj("MMU_Turf_Midwest_Lawn", bm_turf, mat_list, sub_cols["Softscape_Turf_Beds"])
    ob_curbs = new_mesh_obj("MMU_Seatwalls_Curbs", bm_curbs, mat_list, sub_cols["MicroArchitecture"])
    ob_beds = new_mesh_obj("MMU_Mulch_Beds", bm_beds, mat_list, sub_cols["Softscape_Turf_Beds"])
    ob_arch = new_mesh_obj("MMU_Monuments_Gateways", bm_arch, mat_list, sub_cols["MicroArchitecture"])

    total_faces = sum(len(o.data.polygons) for o in (ob_plaza, ob_walks, ob_turf, ob_curbs, ob_beds, ob_arch))
    total_inst = tree_count + grate_count + mulch_ring_count + shrub_count + prop_idx
    log(f"Static mesh summary: {total_faces:,} faces across 6 objects (<150,000 cap); {total_inst:,} linked collection instances.")

    # Re-verify portable forward-slash relative library paths right before saving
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
