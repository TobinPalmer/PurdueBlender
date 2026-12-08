#!/usr/bin/env python3
"""Build Wave 3 Precinct #6:
   modular/site/precincts/precinct_discovery_park.blend

Exact non-overlapping bounds: X in [-1500.0, -700.0), Y in [-1250.0, -370.0)
Exported collection: Precinct_Discovery_Park

Ground-truth architectural & landscape program:
  1. Modern Research Campus Plazas & Pedestrian Spines:
     - Birck Nanotechnology Center & Bindley Bioscience Center Research Mall
     - Burton D. Morgan Center for Entrepreneurship & Mann Hall Innovation Plaza
       (Mitch Daniels Blvd / Martin Jischke Dr frontage)
     - Convergence Center for Innovation & Collaboration (Mitch Daniels Blvd Innovation Gateway)
     - Flex Lab & Hall for Discovery and Learning Research (DLR) South Research Quad
     - Niswonger Aviation Technology entry apron
     - Crisp 5x5 ft sawcut concrete & exposed-aggregate plazas accented with exterior-only
       Purdue red clay brick bands, tiered Bedford limestone seatwalls on flush concrete
       collars (zero green slivers), and flush Z=+0.004 m building-edge sub-aprons.
  2. Discovery Park Stormwater Retention Pond & Native Indiana Prairie Bioswales:
     - Surveyed Birck South Meadow (OSM 1318300766) architectural stormwater retention pond
       (Mat_Water_Wabash_River + sloped riprap/river-stone cobble shoreline + north concrete
       overlook terrace with limestone seatwall & illuminated bollards) flanked by sweeping
       native Indiana prairie rain-garden bioswales.
     - Birck North linear prairie stormwater bioswale corridor & building-plaza rain gardens.
  3. Surveyed OSM Walkways (233 ways), Landcover Turf (61 parcels incl. Squirrel Park),
     & Arboretum Mass-Planting Mulch Beds (127 beds):
     - Strictly clipped to [-1500.0, -700.0) x [-1250.0, -370.0) with bmesh.ops.bisect_plane
       (0.000 m static mesh overshoot!), cleanly excluded from all local buildings, Wave 1
       roads (roads_mitch_daniels_state, roads_west_south), and Wave 1 surface parking lots
       (roads_parking_service_curbs.json).
  4. 100% Linked Multi-LOD Purdue Arboretum Foliage (1,128 plants: LOD0 hero core, LOD1
     active Discovery Park, LOD2 far-southwest airport/perimeter X<-1250 or Y<-950;
     Tree_Grate_CastIron on fully paved plazas, Tree_MulchRing in turf; >=1.85 m building
     clearance; zero bare-paving orphan shrubs) & Linked Purdue Street Furniture (modern LED
     pedestrian bollards, acorn lampposts, teak/limestone & steel-slat benches on flush
     concrete, high-density Wave5 & U-shape bike racks, Code Blue towers, waste/recycling,
     4 unobstructed Wayfinding Monoliths >=4.6 m clear, granite/steel bollards).

Usage (from repo root via WSL):
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
      --background --factory-startup \
      --python modular/site/precincts/build_precinct_discovery_park.py < /dev/null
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
OUT_BLEND = ROOT / "modular" / "site" / "precincts" / "precinct_discovery_park.blend"

PRECINCT_ID = "precinct_discovery_park"
COLLECTION_NAME = "Precinct_Discovery_Park"
X0, X1, Y0, Y1 = -1500.0, -700.0, -1250.0, -370.0

# Strict Section 3.2 Z-stack (above Z=-0.020 m terrain subgrade)
Z_SUBGRADE_EMBED = -0.025
Z_BUILDING_APRON = 0.004   # Flush architectural concrete wall-inset sub-apron (role='subgrade', <=+0.008 m)
Z_BIOSWALE_BED = 0.008
Z_POND_WATER = 0.010
Z_POND_RIM = 0.014
Z_LAWN = 0.015
Z_MULCH_BED = 0.022
Z_WALK_BORDER = 0.0275     # Exterior-only brick border tucked 2 mm under crossing concrete walks!
Z_PLAZA_BASE = 0.0290
Z_WALK = 0.0295
Z_PLAZA_EXPOSED = 0.0305
Z_BRICK_CARPET = 0.0315
Z_CURB = 0.150
Z_SEATWALL_TOP = 0.510


# ==============================================================================
# 1. GEOMETRY & SPATIAL MASK UTILITIES
# ==============================================================================

def in_precinct(x: float, y: float, margin: float = 0.0) -> bool:
    return (X0 + margin) <= x < (X1 - margin) and (Y0 + margin) <= y < (Y1 - margin)


def point_in_poly(x: float, y: float, poly: list[list[float]]) -> bool:
    n = len(poly)
    if n < 3:
        return False
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = poly[i][0], poly[i][1]
        xj, yj = poly[j][0], poly[j][1]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def dist_point_seg(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 <= 1e-12:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def dist_point_poly_edge(px: float, py: float, poly: list[list[float]]) -> float:
    best = float("inf")
    n = len(poly)
    for i in range(n):
        a = poly[i]
        b = poly[(i + 1) % n]
        d = dist_point_seg(px, py, a[0], a[1], b[0], b[1])
        if d < best:
            best = d
    return best


def clip_segment_box(
    p0: tuple[float, float], p1: tuple[float, float],
    x0: float, x1: float, y0: float, y1: float,
) -> tuple[tuple[float, float], tuple[float, float]] | None:
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    t0_c, t1_c = 0.0, 1.0
    for p, q in (
        (-dx, p0[0] - x0),
        (dx, x1 - p0[0]),
        (-dy, p0[1] - y0),
        (dy, y1 - p0[1]),
    ):
        if abs(p) < 1e-12:
            if q < 0:
                return None
        else:
            r = q / p
            if p < 0:
                if r > t1_c:
                    return None
                if r > t0_c:
                    t0_c = r
            else:
                if r < t0_c:
                    return None
                if r < t1_c:
                    t1_c = r
    return (p0[0] + t0_c * dx, p0[1] + t0_c * dy), (p0[0] + t1_c * dx, p0[1] + t1_c * dy)


def clip_polygon_box(
    pts: list[tuple[float, float]], x0: float, x1: float, y0: float, y1: float
) -> list[tuple[float, float]]:
    def clip_edge(poly, inside_fn, intersect_fn):
        if not poly:
            return []
        out = []
        prev = poly[-1]
        prev_in = inside_fn(prev)
        for curr in poly:
            curr_in = inside_fn(curr)
            if curr_in:
                if not prev_in:
                    out.append(intersect_fn(prev, curr))
                out.append(curr)
            elif prev_in:
                out.append(intersect_fn(prev, curr))
            prev, prev_in = curr, curr_in
        return out

    def ix_x(a, b, xv):
        t = (xv - a[0]) / ((b[0] - a[0]) or 1e-12)
        return (xv, a[1] + t * (b[1] - a[1]))

    def ix_y(a, b, yv):
        t = (yv - a[1]) / ((b[1] - a[1]) or 1e-12)
        return (a[0] + t * (b[0] - a[0]), yv)

    p = list(pts)
    p = clip_edge(p, lambda v: v[0] >= x0, lambda a, b: ix_x(a, b, x0))
    p = clip_edge(p, lambda v: v[0] <= x1, lambda a, b: ix_x(a, b, x1))
    p = clip_edge(p, lambda v: v[1] >= y0, lambda a, b: ix_y(a, b, y0))
    p = clip_edge(p, lambda v: v[1] <= y1, lambda a, b: ix_y(a, b, y1))
    return p


def clip_bmesh_to_precinct(bm: bmesh.types.BMesh) -> None:
    """Strictly bisect and remove all geometry outside [X0, X1-0.002] x [Y0, Y1-0.002] (0.000 m overshoot!)."""
    planes = [
        (Vector((X0, 0.0, 0.0)), Vector((-1.0, 0.0, 0.0))),
        (Vector((X1 - 0.002, 0.0, 0.0)), Vector((1.0, 0.0, 0.0))),
        (Vector((0.0, Y0, 0.0)), Vector((0.0, -1.0, 0.0))),
        (Vector((0.0, Y1 - 0.002, 0.0)), Vector((0.0, 1.0, 0.0))),
    ]
    for co, no in planes:
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        if not geom:
            break
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, clear_outer=True, clear_inner=False)


class SpatialMasks:
    def __init__(self, mask_data: dict[str, Any], osm_data: dict[str, Any]):
        self.bldgs: list[dict[str, Any]] = []
        for b in mask_data.get("buildings", []):
            if not b.get("in_campus_bounds", True):
                continue
            bb = b["footprint_bbox_xy_m"]
            if bb[1] < X0 - 30 or bb[0] > X1 + 30 or bb[3] < Y0 - 30 or bb[2] > Y1 + 30:
                continue
            self.bldgs.append(b)

        # Roads inside or bordering Discovery Park (with calibrated half-widths!)
        self.road_segs: list[tuple[float, float, float, float, float]] = []
        hw_half_w = {
            "primary": 9.8, "primary_link": 7.5,
            "secondary": 8.6, "secondary_link": 6.8,
            "tertiary": 7.2, "unclassified": 5.8,
            "residential": 5.4, "service": 4.2, "track": 3.5, "construction": 5.0,
        }
        for r in osm_data["features"]["roads"]:
            pts = r["xy_m"]
            if len(pts) < 2:
                continue
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            if max(xs) < X0 - 25 or min(xs) > X1 + 25 or max(ys) < Y0 - 25 or min(ys) > Y1 + 25:
                continue
            hw = r["tags"].get("highway", "service")
            nm = (r["tags"].get("name") or "").lower()
            half_w = hw_half_w.get(hw, 4.5)
            if "mitch daniels" in nm or "state street" in nm:
                half_w = max(half_w, 11.0)
            elif "jischke" in nm or "airport" in nm:
                half_w = max(half_w, 8.2)
            elif "harrison" in nm or "macarthur" in nm or "nimitz" in nm or "gates" in nm:
                half_w = max(half_w, 6.4)
            for a, b_pt in zip(pts, pts[1:]):
                self.road_segs.append((a[0], a[1], b_pt[0], b_pt[1], half_w))

        # Surface parking lots from BOTH OSM and Wave 1 roads_parking_service_curbs.json!
        self.parking_polys: list[tuple[tuple[float, float, float, float], list[list[float]]]] = []
        for pk in osm_data["features"]["parking"]:
            pts = pk.get("xy_m") or []
            if len(pts) < 3:
                continue
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            if max(xs) < X0 - 20 or min(xs) > X1 + 20 or max(ys) < Y0 - 20 or min(ys) > Y1 + 20:
                continue
            self.parking_polys.append(((min(xs), max(xs), min(ys), max(ys)), pts))

        pcurb_path = CURBS_DIR / "roads_parking_service_curbs.json"
        if pcurb_path.is_file():
            pcurb = json.loads(pcurb_path.read_text(encoding="utf-8"))
            for item in pcurb.get("lot_curb_rings", []):
                ring = item.get("outer_ring_xy_m") or []
                if len(ring) < 3:
                    continue
                xs = [p[0] for p in ring]
                ys = [p[1] for p in ring]
                if max(xs) < X0 - 20 or min(xs) > X1 + 20 or max(ys) < Y0 - 20 or min(ys) > Y1 + 20:
                    continue
                self.parking_polys.append(((min(xs), max(xs), min(ys), max(ys)), ring))

        # Also read Wave 1 road curb segments for tight flush curb clearance checks
        self.curb_segs: list[tuple[float, float, float, float]] = []
        for fn in ("roads_mitch_daniels_state_curbs.json", "roads_west_south_curbs.json"):
            fp = CURBS_DIR / fn
            if not fp.is_file():
                continue
            d = json.loads(fp.read_text(encoding="utf-8"))
            for seg in d.get("curb_segments", []):
                pts = seg.get("xy_m") or []
                if len(pts) < 2:
                    continue
                xs = [p[0] for p in pts]
                ys = [p[1] for p in pts]
                if max(xs) < X0 - 10 or min(xs) > X1 + 10 or max(ys) < Y0 - 10 or min(ys) > Y1 + 10:
                    continue
                for a, b_pt in zip(pts, pts[1:]):
                    self.curb_segs.append((a[0], a[1], b_pt[0], b_pt[1]))

        log(f"Loaded {len(self.bldgs)} local buildings, {len(self.road_segs)} road segs, "
            f"{len(self.parking_polys)} parking polys, {len(self.curb_segs)} Wave-1 curb segs.")

    def building_clearance(self, x: float, y: float) -> tuple[bool, float]:
        min_d = float("inf")
        for b in self.bldgs:
            bb = b["footprint_bbox_xy_m"]
            if x < bb[0] - 8.0 or x > bb[1] + 8.0 or y < bb[2] - 8.0 or y > bb[3] + 8.0:
                continue
            poly = b["polygon_xy_m"]
            if point_in_poly(x, y, poly):
                return True, 0.0
            d = dist_point_poly_edge(x, y, poly)
            if d < min_d:
                min_d = d
        return False, min_d

    def point_in_any_building(self, x: float, y: float, pad: float = 0.0) -> bool:
        inside, d = self.building_clearance(x, y)
        return inside or (pad > 0.0 and d < pad)

    def point_in_road(self, x: float, y: float, extra_pad: float = 0.35) -> bool:
        for ax, ay, bx, by, hw in self.road_segs:
            lim = hw + extra_pad
            if x < min(ax, bx) - lim or x > max(ax, bx) + lim:
                continue
            if y < min(ay, by) - lim or y > max(ay, by) + lim:
                continue
            if dist_point_seg(x, y, ax, ay, bx, by) < lim:
                return True
        return False

    def point_in_parking(self, x: float, y: float, pad: float = 0.6) -> bool:
        for (bx0, bx1, by0, by1), poly in self.parking_polys:
            if x < bx0 - pad or x > bx1 + pad or y < by0 - pad or y > by1 + pad:
                continue
            if point_in_poly(x, y, poly):
                return True
            if pad > 0.0 and dist_point_poly_edge(x, y, poly) < pad:
                return True
        return False


# ==============================================================================
# 2. LIBRARY LINKING (100% RELATIVE POSIX LINKS, ZERO LOCAL COPIES)
# ==============================================================================

def link_libraries() -> tuple[dict[str, bpy.types.Material], dict[str, bpy.types.Collection], dict[str, bpy.types.Collection]]:
    needed_mats = [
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
        "Mat_Water_Wabash_River",
        "Mat_Riprap_Riverbank_Stone",
        "Mat_Asphalt_CycleTrack_Smooth",
    ]
    mats: dict[str, bpy.types.Material] = {}
    with bpy.data.libraries.load(str(MAT_LIB), link=True, relative=True) as (src, dst):
        avail = set(src.materials)
        dst.materials = [m for m in needed_mats if m in avail]
    for m in bpy.data.materials:
        if m.library:
            mats[m.name] = m

    foliage: dict[str, bpy.types.Collection] = {}
    with bpy.data.libraries.load(str(FOLIAGE_LIB), link=True, relative=True) as (src, dst):
        dst.collections = [c for c in src.collections if c != "Campus_Foliage_Library"]
    for c in bpy.data.collections:
        if c.library and "campus_foliage_library" in (c.library.filepath or ""):
            foliage[c.name] = c

    props: dict[str, bpy.types.Collection] = {}
    wanted_props = [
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
        avail = set(src.collections)
        dst.collections = [c for c in wanted_props if c in avail]
    for c in bpy.data.collections:
        if c.library and "campus_props_library" in (c.library.filepath or ""):
            props[c.name] = c

    for lib in bpy.data.libraries:
        lib.filepath = lib.filepath.replace("\\", "/")

    return mats, foliage, props


def species_to_foliage_key(common_name: str, bot_name: str, lod: int) -> tuple[str, bool]:
    s = f"{common_name} {bot_name}".lower()
    if any(k in s for k in ("boxwood", "buxus", "yew", "taxus", "spirea", "viburnum", "hydrangea",
                            "euonymus", "forsythia", "lilac", "juniper", "barberry", "cotoneaster",
                            "azalea", "rhododendron", "sumac", "rose", "shrub", "hedge")):
        if any(k in s for k in ("boxwood", "buxus")):
            return "Shrub_Boxwood_Hedge", True
        if any(k in s for k in ("yew", "taxus", "juniper", "evergreen")):
            return ("Shrub_Evergreen_A" if hash(s) % 2 == 0 else "Shrub_Evergreen_B"), True
        return ("Shrub_Deciduous_A", "Shrub_Deciduous_B", "Shrub_Deciduous_C")[abs(hash(s)) % 3], True
    if any(k in s for k in ("fern", "hosta", "daylily", "grass", "sedge", "miscanthus", "coneflower", "black-eyed")):
        return "Bioswale_Perennial_A", True

    if any(k in s for k in ("pine", "pinus")):
        base = "Tree_Pine_White"
    elif any(k in s for k in ("spruce", "picea", "fir", "abies", "hemlock")):
        base = "Tree_Spruce_Norway"
    elif any(k in s for k in ("arborvitae", "thuja", "cedar", "cypress")):
        base = "Tree_Arborvitae"
    elif any(k in s for k in ("ginkgo", "maidenhair")):
        base = "Tree_Ginkgo"
    elif any(k in s for k in ("sycamore", "plane", "platanus")):
        base = "Tree_Sycamore"
    elif any(k in s for k in ("locust", "gleditsia", "robinia")):
        base = ("Tree_HoneyLocust_A", "Tree_HoneyLocust_B")[abs(hash(s)) % 2]
    elif any(k in s for k in ("elm", "ulmus", "zelkova", "hackberry")):
        base = "Tree_Elm"
    elif any(k in s for k in ("crabapple", "malus", "pear", "pyrus", "cherry", "prunus", "magnolia", "dogwood")):
        base = "Tree_Crabapple"
    elif any(k in s for k in ("redbud", "cercis")):
        base = "Tree_Redbud"
    elif any(k in s for k in ("serviceberry", "amelanchier", "hawthorn", "hornbeam", "birch")):
        base = "Tree_Serviceberry"
    elif any(k in s for k in ("maple", "acer", "sweetgum", "tulip")):
        base = ("Tree_Maple_Sugar_A", "Tree_Maple_Sugar_B")[abs(hash(s)) % 2]
    elif any(k in s for k in ("oak", "quercus", "beech", "linden", "tilia", "ash", "walnut", "hickory")):
        base = ("Tree_Oak_Red_A", "Tree_Oak_Red_B")[abs(hash(s)) % 2]
    else:
        base = ("Tree_Oak_Red_A", "Tree_Maple_Sugar_A", "Tree_HoneyLocust_A", "Tree_Oak_Red_B")[abs(hash(s)) % 4]

    return f"{base}_LOD{lod}", False


# ==============================================================================
# 3. MESH CONSTRUCTION HELPERS
# ==============================================================================

def add_rect_quad(bm: bmesh.types.BMesh, x0: float, x1: float, y0: float, y1: float, z: float, mat_idx: int) -> None:
    if x1 <= x0 + 0.01 or y1 <= y0 + 0.01:
        return
    verts = [
        bm.verts.new((x0, y0, z)),
        bm.verts.new((x1, y0, z)),
        bm.verts.new((x1, y1, z)),
        bm.verts.new((x0, y1, z)),
    ]
    try:
        f = bm.faces.new(verts)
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
    cell: float, z: float, mat_idx: int,
    masks: SpatialMasks,
    exclude_rects: list[tuple[float, float, float, float]] | None = None,
    building_pad: float = 0.08,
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
            if masks.point_in_any_building(mx, my, pad=building_pad) or masks.point_in_road(mx, my, 0.25):
                continue
            if masks.point_in_parking(mx, my, pad=0.45):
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
    rx0: float, rx1: float, ry0: float, ry1: float,
    wall_w: float,
    mat_concrete: int, mat_veneer: int, mat_coping: int,
    mat_mulch: int, mat_soil: int, mat_gravel: int, mat_curb: int,
    seatwall_sides: set[str],
) -> None:
    """Modern Discovery Park sunken bioretention rain garden with embedded concrete retaining
    curbs, deep flush concrete collar aprons (zero green slivers!), and tiered Bedford limestone seatwalls."""
    c_w = 0.18
    ix0, ix1 = rx0 + c_w, rx1 - c_w
    iy0, iy1 = ry0 + c_w, ry1 - c_w

    add_rect_quad(bm, ix0, ix1, iy0, iy1, Z_BIOSWALE_BED, mat_soil)
    m_pad = min(0.75, (ix1 - ix0) * 0.26, (iy1 - iy0) * 0.26)
    add_rect_quad(bm, ix0 + 0.04, ix1 - 0.04, iy0 + 0.04, iy0 + m_pad, Z_BIOSWALE_BED + 0.004, mat_mulch)
    add_rect_quad(bm, ix0 + 0.04, ix1 - 0.04, iy1 - m_pad, iy1 - 0.04, Z_BIOSWALE_BED + 0.004, mat_mulch)
    add_rect_quad(bm, ix0 + 0.04, ix0 + m_pad, iy0 + m_pad, iy1 - m_pad, Z_BIOSWALE_BED + 0.004, mat_mulch)
    add_rect_quad(bm, ix1 - m_pad, ix1 - 0.04, iy0 + m_pad, iy1 - m_pad, Z_BIOSWALE_BED + 0.004, mat_mulch)
    gx0, gx1 = ix0 + m_pad + 0.10, ix1 - m_pad - 0.10
    gy0, gy1 = iy0 + m_pad + 0.10, iy1 - m_pad - 0.10
    if gx1 > gx0 + 0.4 and gy1 > gy0 + 0.35:
        add_rect_quad(bm, gx0, gx1, gy0, gy1, Z_BIOSWALE_BED + 0.003, mat_gravel)

    # Embedded 6-inch concrete retaining curbs around all 4 edges
    add_box(bm, rx0, rx1, ry0, ry0 + c_w, Z_SUBGRADE_EMBED, Z_CURB, mat_curb)
    add_box(bm, rx0, rx1, ry1 - c_w, ry1, Z_SUBGRADE_EMBED, Z_CURB, mat_curb)
    add_box(bm, rx0, rx0 + c_w, ry0 + c_w, ry1 - c_w, Z_SUBGRADE_EMBED, Z_CURB, mat_curb)
    add_box(bm, rx1 - c_w, rx1, ry0 + c_w, ry1 - c_w, Z_SUBGRADE_EMBED, Z_CURB, mat_curb)

    # Flush outer concrete collar apron (zero green slivers around seatwalls!)
    ap_s = 2.4 if "S" in seatwall_sides else 1.25
    ap_n = 2.4 if "N" in seatwall_sides else 1.25
    ap_w = 2.4 if "W" in seatwall_sides else 1.25
    ap_e = 2.4 if "E" in seatwall_sides else 1.25
    add_rect_quad(bm, rx0 - ap_w, rx1 + ap_e, ry0 - ap_s, ry0 + 0.12, Z_PLAZA_BASE - 0.002, mat_concrete)
    add_rect_quad(bm, rx0 - ap_w, rx1 + ap_e, ry1 - 0.12, ry1 + ap_n, Z_PLAZA_BASE - 0.002, mat_concrete)
    add_rect_quad(bm, rx0 - ap_w, rx0 + 0.12, ry0, ry1, Z_PLAZA_BASE - 0.002, mat_concrete)
    add_rect_quad(bm, rx1 - 0.12, rx1 + ap_e, ry0, ry1, Z_PLAZA_BASE - 0.002, mat_concrete)

    z_base = Z_PLAZA_BASE - 0.002
    z_veneer_top = 0.415
    z_cope_top = Z_SEATWALL_TOP
    ov = 0.035

    def wall_seg(ax0: float, ax1: float, ay0: float, ay1: float) -> None:
        add_box(bm, ax0, ax1, ay0, ay1, z_base, z_veneer_top, mat_veneer)
        add_box(bm, ax0 - ov, ax1 + ov, ay0 - ov, ay1 + ov, z_veneer_top, z_cope_top, mat_coping, mat_coping)

    if "S" in seatwall_sides:
        wall_seg(rx0, rx1, ry0, ry0 + wall_w)
    if "N" in seatwall_sides:
        wall_seg(rx0, rx1, ry1 - wall_w, ry1)
    if "W" in seatwall_sides:
        wall_seg(rx0, rx0 + wall_w, ry0, ry1)
    if "E" in seatwall_sides:
        wall_seg(rx1 - wall_w, rx1, ry0, ry1)


# ==============================================================================
# 4. HERO RESEARCH PLAZAS, LIMESTONE RAIN GARDENS & STORMWATER RETENTION POND
# ==============================================================================

# Stormwater Retention Pond center & semi-axes (inside real surveyed OSM meadow 1318300766!)
POND_CX, POND_CY = -942.0, -666.0
POND_RX, POND_RY = 38.0, 22.0


def point_in_pond(x: float, y: float, pad: float = 0.0) -> bool:
    nx = (x - POND_CX) / (POND_RX + pad)
    ny = (y - POND_CY) / (POND_RY + pad)
    return (nx * nx + ny * ny) <= 1.0


def build_discovery_park_plazas_and_pond(
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
    masks: SpatialMasks,
) -> tuple[list[tuple[float, float, float, float]], list[tuple[float, float, float, float]]]:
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

    # 1. Eight Contemporary Tiered Bedford Limestone Rain-Garden Bioswales across Discovery Park!
    bioswale_specs = [
        # (x0, x1, y0, y1, seatwall_sides)
        # Birck & Bindley Research Mall (flanking central research courtyard!)
        (-864.5, -847.5, -514.0, -482.0, {"W", "E"}),  # North Birck–Bindley courtyard rain garden
        (-864.5, -847.5, -562.0, -533.0, {"W", "E"}),  # South Birck–Bindley courtyard rain garden
        # Birck North Prairie Stormwater Bioswale Corridor (dramatic linear prairie swale!)
        (-978.0, -882.0, -456.0, -438.0, {"S"}),       # Birck North grand prairie bioswale
        # Burton D. Morgan & Mann Hall Plaza (Mitch Daniels Blvd / Jischke frontage!)
        (-778.0, -750.0, -452.0, -441.0, {"N", "S"}),  # Burton Morgan / Mann Hall courtyard rain garden
        (-798.0, -785.0, -454.0, -442.0, {"N", "E"}),  # Burton Morgan / Bindley link bioswale
        # Convergence Center Innovation Gateway (Mitch Daniels Blvd!)
        (-1148.0, -1115.0, -460.0, -451.0, {"N", "S"}),  # Convergence South rain garden & seatwall
        # Flex Lab & DLR South Research Quad
        (-822.0, -788.0, -654.0, -642.0, {"N", "S"}),  # Flex Lab / DLR central quad rain garden
        # Stormwater Retention Pond North Overlook Prairie Rain Garden (between Gates Rd & Pond!)
        (-966.0, -920.0, -638.0, -631.5, {"N", "S"}),  # Pond Overlook limestone seatwall & swale
    ]
    valid_bioswales: list[tuple[float, float, float, float]] = []
    for rx0, rx1, ry0, ry1, sw_sides in bioswale_specs:
        ok = True
        for sx in (rx0, 0.5 * (rx0 + rx1), rx1):
            for sy in (ry0, 0.5 * (ry0 + ry1), ry1):
                if masks.point_in_any_building(sx, sy, pad=1.4) or masks.point_in_road(sx, sy, 0.8) or masks.point_in_parking(sx, sy, 0.8):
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

    # 2. Modern Research Campus Concrete & Exposed-Aggregate Plazas
    hero_zones = [
        # Birck & Bindley Central Research Courtyard + North/East/South Forecourts
        (-994.0, -866.0, -478.0, -454.0, 2.0, 0),   # Birck North Promenade
        (-874.0, -802.0, -576.0, -454.0, 2.0, 0),   # Birck–Bindley Central Mall (connects under skybridge!)
        (-808.0, -780.0, -565.0, -456.0, 2.0, 0),   # Bindley East Promenade & Mann Hall west plaza
        # Burton D. Morgan & Mann Hall Innovation Gateway Plaza (Mitch Daniels Blvd / Jischke Dr!)
        (-806.0, -722.0, -460.0, -372.0, 2.0, 0),
        (-782.0, -740.0, -522.0, -456.0, 2.0, 0),   # Mann Hall forecourt
        # Convergence Center Innovation Gateway Plaza (Mitch Daniels Blvd!)
        (-1158.0, -1106.0, -466.0, -372.0, 2.0, 0),
        # Flex Lab & DLR South Research Quad
        (-866.0, -704.0, -708.0, -594.0, 2.2, 0),
        # Discovery Park Stormwater Pond North Overlook Promenade (south of Gates Rd!)
        (-984.0, -900.0, -644.0, -622.0, 2.0, 0),
        # Niswonger Aviation Technology Entry Forecourt
        (-1372.0, -1298.0, -1248.0, -1172.0, 2.4, 0),
    ]
    hero_paved_rects: list[tuple[float, float, float, float]] = []
    # Exclude pond water + riprap basin from rectangular plaza grids
    pond_excl = valid_bioswales + [(POND_CX - POND_RX - 3.0, POND_CX + POND_RX + 3.0, POND_CY - POND_RY - 2.0, POND_CY + POND_RY - 1.5)]
    for gx0, gx1, gy0, gy1, cell, midx in hero_zones:
        hero_paved_rects.append((gx0, gx1, gy0, gy1))
        add_clipped_grid_patch(bm_p, gx0, gx1, gy0, gy1, cell, Z_PLAZA_BASE, midx, masks, exclude_rects=pond_excl, building_pad=0.08)

    # 3. Exposed-Aggregate Architectural Bands & Purdue Red Clay Brick Herringbone Entry Carpets
    accent_carpets = [
        # Exposed-aggregate modern research spine inlays
        (-868.0, -844.0, -533.0, -514.0, 1, Z_PLAZA_EXPOSED),  # Birck–Bindley skybridge plaza hub
        (-796.0, -760.0, -448.0, -430.0, 1, Z_PLAZA_EXPOSED),  # Burton Morgan south forecourt
        (-1152.0, -1112.0, -451.0, -444.0, 1, Z_PLAZA_EXPOSED),# Convergence south terrace
        (-974.0, -910.0, -642.5, -636.0, 1, Z_PLAZA_EXPOSED),  # Stormwater Pond concrete overlook deck!
        # Purdue red clay herringbone brick entry carpets & ceremonial mats
        (-875.0, -864.5, -530.0, -514.0, 2, Z_BRICK_CARPET),   # Birck East glass entrance brick carpet
        (-942.0, -906.0, -474.5, -458.5, 2, Z_BRICK_CARPET),   # Birck North ceremonial brick entrance plaza
        (-847.5, -838.0, -530.0, -512.0, 2, Z_BRICK_CARPET),   # Bindley West glass entrance brick carpet
        (-763.5, -750.0, -414.0, -390.0, 2, Z_BRICK_CARPET),   # Burton Morgan East brick gateway carpet (clean rectangular edge!)
        (-1144.0, -1118.0, -450.5, -446.0, 2, Z_BRICK_CARPET), # Convergence South brick carpet
        (-1115.0, -1107.0, -420.0, -396.0, 2, Z_BRICK_CARPET), # Convergence East glass entrance carpet
        (-830.0, -818.0, -662.0, -638.0, 2, Z_BRICK_CARPET),   # Flex Lab East entry brick carpet
        (-756.0, -728.0, -666.5, -654.0, 2, Z_BRICK_CARPET),   # DLR North entrance brick carpet
        (-1348.0, -1322.0, -1188.0, -1176.0, 2, Z_BRICK_CARPET),# Niswonger Aviation north entry brick carpet
    ]
    for bx0, bx1, by0, by1, midx, zv in accent_carpets:
        add_clipped_grid_patch(bm_p, bx0, bx1, by0, by1, 1.8, zv, midx, masks, exclude_rects=valid_bioswales, building_pad=0.16)

    clip_bmesh_to_precinct(bm_p)
    bmesh.ops.recalc_face_normals(bm_p, faces=bm_p.faces)
    me_p = bpy.data.meshes.new("DiscoveryPark_Plazas_And_RainGardens_Mesh")
    bm_p.to_mesh(me_p)
    bm_p.free()
    for m in plaza_mats:
        me_p.materials.append(m)
    me_p.update()
    ob_p = bpy.data.objects.new("DiscoveryPark_Plazas_And_RainGardens", me_p)
    ob_p["source"] = "Discovery Park Research Campus Plazas & Stormwater Rain Gardens"
    col.objects.link(ob_p)
    log(f"Built {ob_p.name}: {len(ob_p.data.polygons):,} faces, {len(valid_bioswales)} limestone rain gardens")

    # 4. Flush Architectural Concrete Building-Edge Drip-Line Sub-Aprons (Z=+0.004 m, role='subgrade')
    bm_sub = bmesh.new()
    sub_aprons = [
        (-985.5, -869.5, -576.2, -472.5),   # Birck Nanotechnology Center perimeter inset seal
        (-843.0, -805.2, -563.5, -463.8),   # Bindley Bioscience Center
        (-789.0, -762.0, -435.0, -374.8),   # Burton D. Morgan Center
        (-780.5, -745.8, -518.8, -457.0),   # Mann Hall
        (-1152.0, -1108.0, -451.0, -370.2), # Convergence Center (closes SE corner glass inset 100%!)
        (-862.5, -828.5, -701.0, -601.2),   # Flex Lab
        (-782.5, -700.8, -702.8, -665.0),   # Hall for Discovery & Learning Research (DLR)
        (-741.5, -708.5, -597.8, -536.2),   # Purdue Police Department
        (-1365.5, -1303.8, -1249.8, -1184.5),# Niswonger Aviation Technology
    ]
    for sx0, sx1, sy0, sy1 in sub_aprons:
        add_rect_quad(bm_sub, max(X0 + 0.02, sx0), min(X1 - 0.02, sx1), max(Y0 + 0.02, sy0), min(Y1 - 0.02, sy1), Z_BUILDING_APRON, 0)
    clip_bmesh_to_precinct(bm_sub)
    bmesh.ops.recalc_face_normals(bm_sub, faces=bm_sub.faces)
    me_sub = bpy.data.meshes.new("DiscoveryPark_Building_Edge_Subgrade_Aprons_Mesh")
    bm_sub.to_mesh(me_sub)
    bm_sub.free()
    me_sub.materials.append(mats["Mat_Concrete_Sidewalk_Sawcut_5ft"])
    me_sub.update()
    ob_sub = bpy.data.objects.new("DiscoveryPark_Building_Edge_Subgrade_Aprons", me_sub)
    ob_sub["source"] = "Flush architectural concrete building-edge drip-line sub-aprons (Z=+0.004m)"
    col.objects.link(ob_sub)

    # 5. Discovery Park Stormwater Retention Pond & Natural Prairie Basin (Birck South Meadow OSM 1318300766!)
    pond_mats = [
        mats["Mat_Water_Wabash_River"],          # 0
        mats["Mat_Riprap_Riverbank_Stone"],      # 1
        mats["Mat_Gravel_RiverStone_Bioswale"],  # 2
        mats["Mat_Mulch_Hardwood_Dark"],         # 3
        mats["Mat_Soil_Bioswale_Damp"],          # 4
    ]
    bm_pond = bmesh.new()
    n_seg = 48

    def pond_pt(ang: float, scale_r: float) -> tuple[float, float]:
        # Organic gentle kidney contour (slightly indented on north overlook edge!)
        mod = 1.0 + 0.06 * math.cos(2.0 * ang) - 0.07 * math.sin(ang) * max(0.0, math.sin(ang))
        r_x = POND_RX * scale_r * mod
        r_y = POND_RY * scale_r * mod
        return (POND_CX + r_x * math.cos(ang), POND_CY + r_y * math.sin(ang))

    # Central open stormwater retention pond surface (Z=+0.010 m)
    c_vert = bm_pond.verts.new((POND_CX, POND_CY, Z_POND_WATER))
    ring_w = [bm_pond.verts.new((*pond_pt(2.0 * math.pi * i / n_seg, 0.86), Z_POND_WATER)) for i in range(n_seg)]
    for i in range(n_seg):
        f = bm_pond.faces.new((c_vert, ring_w[i], ring_w[(i + 1) % n_seg]))
        f.material_index = 0

    # Natural sloped riprap boulder shoreline band (0.84 -> 1.00, Z=0.008 -> 0.022 m)
    ring_r0 = [bm_pond.verts.new((*pond_pt(2.0 * math.pi * i / n_seg, 0.84), Z_POND_WATER - 0.002)) for i in range(n_seg)]
    ring_r1 = [bm_pond.verts.new((*pond_pt(2.0 * math.pi * i / n_seg, 1.00), Z_POND_RIM + 0.006)) for i in range(n_seg)]
    for i in range(n_seg):
        ni = (i + 1) % n_seg
        f = bm_pond.faces.new((ring_r0[i], ring_r1[i], ring_r1[ni], ring_r0[ni]))
        f.material_index = 1

    # River-stone cobble infiltration collar (1.00 -> 1.12, Z=0.020 -> 0.018 m)
    ring_g1 = [bm_pond.verts.new((*pond_pt(2.0 * math.pi * i / n_seg, 1.12), Z_POND_RIM + 0.003)) for i in range(n_seg)]
    for i in range(n_seg):
        ni = (i + 1) % n_seg
        f = bm_pond.faces.new((ring_r1[i], ring_g1[i], ring_g1[ni], ring_r1[ni]))
        f.material_index = 2

    # Outer native Indiana prairie bioswale rich uniform dark-mulch shoreline ring (1.12 -> 1.32)
    ring_m1 = [bm_pond.verts.new((*pond_pt(2.0 * math.pi * i / n_seg, 1.32), Z_MULCH_BED - 0.003)) for i in range(n_seg)]
    for i in range(n_seg):
        ni = (i + 1) % n_seg
        f = bm_pond.faces.new((ring_g1[i], ring_m1[i], ring_m1[ni], ring_g1[ni]))
        f.material_index = 3

    clip_bmesh_to_precinct(bm_pond)
    bmesh.ops.recalc_face_normals(bm_pond, faces=bm_pond.faces)
    me_pond = bpy.data.meshes.new("DiscoveryPark_Stormwater_Pond_And_Prairie_Mesh")
    bm_pond.to_mesh(me_pond)
    bm_pond.free()
    for m in pond_mats:
        me_pond.materials.append(m)
    me_pond.update()
    ob_pond = bpy.data.objects.new("DiscoveryPark_Stormwater_Pond_And_Prairie", me_pond)
    ob_pond["source"] = "Discovery Park Stormwater Retention Pond & Native Prairie Basin (OSM 1318300766)"
    col.objects.link(ob_pond)
    log(f"Built {ob_pond.name}: {len(ob_pond.data.polygons):,} faces (stormwater retention pond + riprap + prairie rim)")

    return valid_bioswales, hero_paved_rects


# ==============================================================================
# 5. SURVEYED OSM WALKWAYS (EXTERIOR-ONLY BRICK BORDERS), TURF & MULCH BEDS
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
    # 1. Surveyed OSM Walkways & Cycleways (233 ways)
    #    Exterior-only brick soldier borders sit at Z_WALK_BORDER = 0.0275 m (2 mm under Z_WALK = 0.0295 m)
    #    so ZERO red brick stripes ever slice across concrete walkway intersections!
    w_mats = [
        mats["Mat_Concrete_Sidewalk_Sawcut_5ft"],  # 0
        mats["Mat_Brick_Purdue_Herringbone"],      # 1
        mats["Mat_Asphalt_CycleTrack_Smooth"],     # 2
        mats["Mat_Concrete_Curb_Weathered"],       # 3
        mats["Mat_Brick_Purdue_SoldierBorder"],    # 4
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
            midx, width = 3, 2.6
        elif hw == "cycleway" or surf == "asphalt":
            midx, width = 2, 3.2
        elif surf in ("paving_stones", "brick", "cobblestone"):
            midx, width = 1, 3.2
        else:
            midx, width = 0, (3.2 if hw == "pedestrian" else 2.6)

        add_brick_edge = (midx == 0 and width >= 2.5)
        seg_added = False
        for a_pt, b_pt in zip(pts, pts[1:]):
            clipped = clip_segment_box((a_pt[0], a_pt[1]), (b_pt[0], b_pt[1]), X0, X1 - 0.01, Y0, Y1 - 0.01)
            if clipped is None:
                continue
            ca, cb = clipped
            seg_len = math.hypot(cb[0] - ca[0], cb[1] - ca[1])
            if seg_len < 0.15:
                continue
            n_sub = max(1, int(math.ceil(seg_len / 3.0)))
            ux, uy = (cb[0] - ca[0]) / seg_len, (cb[1] - ca[1]) / seg_len
            nx, ny = -uy * (width * 0.5), ux * (width * 0.5)
            bx_o, by_o = -uy * (width * 0.5 + 0.32), ux * (width * 0.5 + 0.32)
            for s in range(n_sub):
                t0_s, t1_s = s / n_sub, (s + 1) / n_sub
                p0x, p0y = ca[0] + (cb[0] - ca[0]) * t0_s, ca[1] + (cb[1] - ca[1]) * t0_s
                p1x, p1y = ca[0] + (cb[0] - ca[0]) * t1_s, ca[1] + (cb[1] - ca[1]) * t1_s
                mx, my = 0.5 * (p0x + p1x), 0.5 * (p0y + p1y)
                if masks.point_in_any_building(mx, my, pad=0.12) or masks.point_in_road(mx, my, 0.35):
                    continue
                if masks.point_in_parking(mx, my, pad=0.45):
                    continue
                if point_in_pond(mx, my, pad=2.5):
                    continue
                if any(rx0 - 0.4 <= mx <= rx1 + 0.4 and ry0 - 0.4 <= my <= ry1 + 0.4 for rx0, rx1, ry0, ry1 in bioswale_rects):
                    continue
                if midx in (0, 2) and any(hx0 <= mx <= hx1 and hy0 <= my <= hy1 for hx0, hx1, hy0, hy1 in hero_paved_rects):
                    continue
                quad_pts = (
                    (p0x + nx, p0y + ny),
                    (p0x - nx, p0y - ny),
                    (p1x - nx, p1y - ny),
                    (p1x + nx, p1y + ny),
                )
                if any(masks.point_in_any_building(qx, qy, pad=0.05) for qx, qy in quad_pts):
                    continue
                try:
                    f = bm_w.faces.new(tuple(bm_w.verts.new((qx, qy, Z_WALK)) for qx, qy in quad_pts))
                    f.material_index = midx
                    seg_added = True
                except ValueError:
                    pass
                # Exterior-only brick border on research-core walks (tucked 2 mm below Z_WALK so crossing walks stay crisp!)
                if add_brick_edge and mx >= -1200.0 and my >= -760.0:
                    for sgn in (-1.0, +1.0):
                        b_pts = (
                            (p0x + sgn * nx, p0y + sgn * ny),
                            (p0x + sgn * bx_o, p0y + sgn * by_o),
                            (p1x + sgn * bx_o, p1y + sgn * by_o),
                            (p1x + sgn * nx, p1y + sgn * ny),
                        )
                        if any(masks.point_in_any_building(qx, qy, pad=0.05) for qx, qy in b_pts):
                            continue
                        try:
                            fb = bm_w.faces.new(tuple(bm_w.verts.new((qx, qy, Z_WALK_BORDER)) for qx, qy in b_pts))
                            fb.material_index = 4
                        except ValueError:
                            pass
        if seg_added:
            walk_ways_built += 1

    clip_bmesh_to_precinct(bm_w)
    bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
    me_w = bpy.data.meshes.new("DiscoveryPark_OSM_Walkways_Mesh")
    bm_w.to_mesh(me_w)
    bm_w.free()
    for m in w_mats:
        me_w.materials.append(m)
    me_w.update()
    ob_w = bpy.data.objects.new("DiscoveryPark_OSM_Walkways", me_w)
    ob_w["source"] = "osm_campus_full.json walkways (exterior-only brick borders, strictly bisected)"
    col.objects.link(ob_w)
    log(f"Built {ob_w.name}: {len(ob_w.data.polygons):,} faces from {walk_ways_built} OSM ways")

    # 2. Surveyed OSM Campus Turf Parcels (61 parcels) + Research Core Manicured Lawns
    bm_t = bmesh.new()
    turf_count = 0
    for lc in osm_data["features"]["landcover"]:
        if PRECINCT_ID not in lc["precincts"]:
            continue
        pts = lc.get("xy_m") or []
        if len(pts) < 3:
            continue
        clipped_poly = clip_polygon_box([(p[0], p[1]) for p in pts], X0, X1 - 0.01, Y0, Y1 - 0.01)
        if len(clipped_poly) < 3:
            continue
        dedup = [clipped_poly[0]]
        for pt in clipped_poly[1:]:
            if math.hypot(pt[0] - dedup[-1][0], pt[1] - dedup[-1][1]) > 0.10:
                dedup.append(pt)
        if len(dedup) < 3:
            continue
        if math.hypot(dedup[0][0] - dedup[-1][0], dedup[0][1] - dedup[-1][1]) <= 0.10:
            dedup.pop()
        if len(dedup) < 3:
            continue
        tris = tessellate_polygon([[Vector((p[0], p[1], Z_LAWN)) for p in dedup]])
        added_here = False
        for t in tris:
            a, b_p, c = dedup[t[0]], dedup[t[1]], dedup[t[2]]
            cx, cy = (a[0] + b_p[0] + c[0]) / 3.0, (a[1] + b_p[1] + c[1]) / 3.0
            if masks.point_in_any_building(cx, cy, pad=0.05) or masks.point_in_road(cx, cy, 0.35) or masks.point_in_parking(cx, cy, 0.45):
                continue
            if point_in_pond(cx, cy, pad=6.0):
                continue
            if any(rx0 - 0.5 <= cx <= rx1 + 0.5 and ry0 - 0.5 <= cy <= ry1 + 0.5 for rx0, rx1, ry0, ry1 in bioswale_rects):
                continue
            if any(masks.point_in_any_building(p[0], p[1], pad=0.0) for p in (a, b_p, c)):
                continue
            try:
                f = bm_t.faces.new((
                    bm_t.verts.new((a[0], a[1], Z_LAWN)),
                    bm_t.verts.new((b_p[0], b_p[1], Z_LAWN)),
                    bm_t.verts.new((c[0], c[1], Z_LAWN)),
                ))
                f.material_index = 0
                added_here = True
            except ValueError:
                pass
        if added_here:
            turf_count += 1

    # Add sweeping manicured Midwest turf grid across Discovery Park research core lawns
    # (cleanly clipped around buildings, roads, parking, pond, bioswales & hero plazas!)
    turf_excl = list(bioswale_rects) + list(hero_paved_rects) + [
        (POND_CX - POND_RX - 10.0, POND_CX + POND_RX + 10.0, POND_CY - POND_RY - 8.0, POND_CY + POND_RY + 8.0)
    ]
    add_clipped_grid_patch(bm_t, -1180.0, -702.0, -760.0, -372.0, 5.5, Z_LAWN, 0, masks, exclude_rects=turf_excl, building_pad=0.35)

    clip_bmesh_to_precinct(bm_t)
    bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces)
    me_t = bpy.data.meshes.new("DiscoveryPark_Turf_Parcels_Mesh")
    bm_t.to_mesh(me_t)
    bm_t.free()
    me_t.materials.append(mats["Mat_Turf_Midwest_Lush"])
    me_t.update()
    ob_t = bpy.data.objects.new("DiscoveryPark_Turf_Parcels", me_t)
    ob_t["source"] = "osm_campus_full.json landcover + Discovery Park calibrated Midwest turf"
    col.objects.link(ob_t)
    log(f"Built {ob_t.name}: {len(ob_t.data.polygons):,} faces ({turf_count} OSM parcels + core turf)")

    # 3. Surveyed Purdue Arboretum Mass-Planting Mulch Beds (127 beds)
    bm_m = bmesh.new()
    bed_count = 0
    for mp in arb_data["mass_plantings"]:
        if mp["precinct"] != PRECINCT_ID:
            continue
        rings = mp.get("rings_xy_m") or []
        if not rings or len(rings[0]) < 3:
            continue
        clipped_poly = clip_polygon_box([(p[0], p[1]) for p in rings[0]], X0, X1 - 0.01, Y0, Y1 - 0.01)
        if len(clipped_poly) < 3:
            continue
        dedup = [clipped_poly[0]]
        for pt in clipped_poly[1:]:
            if math.hypot(pt[0] - dedup[-1][0], pt[1] - dedup[-1][1]) > 0.08:
                dedup.append(pt)
        if len(dedup) < 3:
            continue
        if math.hypot(dedup[0][0] - dedup[-1][0], dedup[0][1] - dedup[-1][1]) <= 0.08:
            dedup.pop()
        if len(dedup) < 3:
            continue
        tris = tessellate_polygon([[Vector((p[0], p[1], Z_MULCH_BED)) for p in dedup]])
        added_here = False
        for t in tris:
            a, b_p, c = dedup[t[0]], dedup[t[1]], dedup[t[2]]
            cx, cy = (a[0] + b_p[0] + c[0]) / 3.0, (a[1] + b_p[1] + c[1]) / 3.0
            if masks.point_in_any_building(cx, cy, pad=0.05) or masks.point_in_road(cx, cy, 0.35) or masks.point_in_parking(cx, cy, 0.45):
                continue
            if point_in_pond(cx, cy, pad=2.0):
                continue
            if any(rx0 <= cx <= rx1 and ry0 <= cy <= ry1 for rx0, rx1, ry0, ry1 in bioswale_rects):
                continue
            if any(masks.point_in_any_building(p[0], p[1], pad=0.0) for p in (a, b_p, c)):
                continue
            try:
                f = bm_m.faces.new((
                    bm_m.verts.new((a[0], a[1], Z_MULCH_BED)),
                    bm_m.verts.new((b_p[0], b_p[1], Z_MULCH_BED)),
                    bm_m.verts.new((c[0], c[1], Z_MULCH_BED)),
                ))
                f.material_index = 0
                added_here = True
            except ValueError:
                pass
        if added_here:
            bed_count += 1

    clip_bmesh_to_precinct(bm_m)
    bmesh.ops.recalc_face_normals(bm_m, faces=bm_m.faces)
    me_m = bpy.data.meshes.new("DiscoveryPark_Arboretum_MulchBeds_Mesh")
    bm_m.to_mesh(me_m)
    bm_m.free()
    me_m.materials.append(mats["Mat_Mulch_Hardwood_Dark"])
    me_m.update()
    ob_m = bpy.data.objects.new("DiscoveryPark_Arboretum_MulchBeds", me_m)
    ob_m["source"] = "arboretum_plants_full.json mass_plantings"
    col.objects.link(ob_m)
    log(f"Built {ob_m.name}: {len(ob_m.data.polygons):,} faces from {bed_count} Arboretum beds")


# ==============================================================================
# 6. 100% LINKED MULTI-LOD ARBORETUM VEGETATION & PRAIRIE BIOSWALE PLANTINGS
# ==============================================================================

# Wayfinding Monolith locations (shared with vegetation >= 4.6 m sightline guard!)
MONOLITH_ANCHORS = [
    (-902.0, -464.5, 0.0),      # Birck & Bindley North Research Plaza Hub!
    (-752.0, -402.0, 0.0),      # Burton D. Morgan & Mitch Daniels Blvd Gateway
    (-1111.0, -438.0, 0.0),     # Convergence Center Innovation Gateway
    (-942.0, -626.0, 0.0),      # Discovery Park Stormwater Pond Overlook
    (-806.0, -660.0, 0.0),      # Flex Lab & DLR South Research Quad
]


def place_collection_instance(
    col: bpy.types.Collection,
    name: str,
    inst_col: bpy.types.Collection,
    loc: tuple[float, float, float],
    rot_z: float = 0.0,
    scale: tuple[float, float, float] = (1.0, 1.0, 1.0),
    meta: dict[str, Any] | None = None,
) -> bpy.types.Object:
    ob = bpy.data.objects.new(name, None)
    ob.instance_type = "COLLECTION"
    ob.instance_collection = inst_col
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
    bioswale_rects: list[tuple[float, float, float, float]],
    hero_paved_rects: list[tuple[float, float, float, float]],
) -> dict[str, int]:
    bounds_by_col = {a["collection"]: a["bounds_xyz_m"] for a in foliage_manifest["assets"]}
    stats = {"trees_lod0": 0, "trees_lod1": 0, "trees_lod2": 0, "shrubs": 0, "grates": 0,
             "mulch_rings": 0, "bioswale_plants": 0, "prairie_plants": 0, "bed_shrubs": 0, "skipped_blocked": 0}

    # Building main entrance door clear zones (zero trees blocking entrances!)
    entry_clear_boxes = [
        (-876.0, -860.0, -532.0, -512.0),   # Birck East entrance
        (-944.0, -912.0, -476.0, -458.0),   # Birck North entrance
        (-850.0, -836.0, -532.0, -510.0),   # Bindley West entrance
        (-766.0, -744.0, -416.0, -390.0),   # Burton Morgan East entrance
        (-1146.0, -1116.0, -454.0, -444.0), # Convergence South entrance
        (-1116.0, -1104.0, -422.0, -394.0), # Convergence East entrance
        (-834.0, -816.0, -664.0, -636.0),   # Flex Lab East entrance
        (-758.0, -726.0, -670.0, -650.0),   # DLR North entrance
        (-978.0, -906.0, -644.0, -622.0),   # Stormwater Pond Overlook deck
    ]

    def in_protected_zone(x: float, y: float) -> bool:
        if point_in_pond(x, y, pad=4.0):
            return True
        if any(bx0 <= x <= bx1 and by0 <= y <= by1 for bx0, bx1, by0, by1 in entry_clear_boxes):
            return True
        if any(math.hypot(x - mx, y - my) < 4.6 for mx, my, _ in MONOLITH_ANCHORS):
            return True
        return False

    def is_fully_paved(x: float, y: float) -> bool:
        for dx, dy in ((-0.75, -0.75), (0.75, -0.75), (0.75, 0.75), (-0.75, 0.75)):
            cx, cy = x + dx, y + dy
            if not any(hx0 <= cx <= hx1 and hy0 <= cy <= hy1 for hx0, hx1, hy0, hy1 in hero_paved_rects):
                return False
            if any(rx0 - 0.5 <= cx <= rx1 + 0.5 and ry0 - 0.5 <= cy <= ry1 + 0.5 for rx0, rx1, ry0, ry1 in bioswale_rects):
                return False
        return True

    def in_any_bioswale_strict(x: float, y: float, margin: float = 0.85) -> bool:
        return any(rx0 + margin <= x <= rx1 - margin and ry0 + margin <= y <= ry1 - margin for rx0, rx1, ry0, ry1 in bioswale_rects)

    def near_bioswale_wall(x: float, y: float) -> bool:
        for rx0, rx1, ry0, ry1 in bioswale_rects:
            if rx0 - 1.2 <= x <= rx1 + 1.2 and ry0 - 1.2 <= y <= ry1 + 1.2:
                if not (rx0 + 0.90 <= x <= rx1 - 0.90 and ry0 + 0.90 <= y <= ry1 - 0.90):
                    return True
        return False

    # 1. Georeferenced Purdue Arboretum Trees & Shrubs (1,128 plants)
    for p in arb_data["plants"]:
        if p["precinct"] != PRECINCT_ID:
            continue
        px, py = p["xy_m"]
        if not in_precinct(px, py, margin=1.0):
            continue
        oid = int(p.get("objectid") or 0)
        # Multi-LOD selection per Wave 3 brief:
        #   LOD0: Hero research plazas (Birck, Bindley, Burton Morgan, Mann, Convergence, Flex Lab, DLR, Pond)
        #   LOD1: Active Discovery Park core (X >= -1250 and Y >= -950)
        #   LOD2: Far-southwest airport/perimeter edge (X < -1250 or Y < -950)
        in_hero_core = (
            (-1005.0 <= px <= -700.0 and -725.0 <= py <= -370.0)
            or (-1170.0 <= px <= -1085.0 and -485.0 <= py <= -370.0)
        )
        in_far_sw = (px < -1250.0 or py < -950.0)
        lod = 0 if in_hero_core else (2 if in_far_sw else 1)

        asset_key, is_shrub = species_to_foliage_key(p.get("common_name") or "", p.get("botanical_name") or "", lod)
        if asset_key not in foliage:
            asset_key = f"Tree_Oak_Red_A_LOD{lod}" if not is_shrub else "Shrub_Deciduous_A"
        asset_col = foliage[asset_key]

        req_bldg_pad = 0.85 if is_shrub else 1.85
        if masks.point_in_any_building(px, py, pad=req_bldg_pad):
            stats["skipped_blocked"] += 1
            continue
        if masks.point_in_road(px, py, 0.85) or masks.point_in_parking(px, py, 0.85):
            stats["skipped_blocked"] += 1
            continue
        if in_protected_zone(px, py) or near_bioswale_wall(px, py):
            stats["skipped_blocked"] += 1
            continue

        in_bs_strict = in_any_bioswale_strict(px, py, margin=0.90)
        # NEVER place orphan shrubs on bare paved plazas!
        if is_shrub and not in_bs_strict and any(hx0 <= px <= hx1 and hy0 <= py <= hy1 for hx0, hx1, hy0, hy1 in hero_paved_rects):
            stats["skipped_blocked"] += 1
            continue

        z_base = (Z_BIOSWALE_BED + 0.008) if in_bs_strict else (Z_PLAZA_BASE if is_fully_paved(px, py) else Z_LAWN)
        nat_b = bounds_by_col.get(asset_key, [4.0, 4.0, 6.0])
        var_xy = 0.86 + ((oid * 37) % 29) / 100.0
        var_z = 0.88 + ((oid * 53) % 25) / 100.0

        if is_shrub:
            sx = sy = 0.78 * var_xy
            sz = 0.78 * var_z
            stats["shrubs"] += 1
        else:
            dbh = p.get("dbh_in")
            if isinstance(dbh, (int, float)) and dbh > 0:
                target_h = max(4.2, min(14.0, 3.6 + float(dbh) * 0.36))
            else:
                target_h = 8.4 if lod == 0 else (7.6 if lod == 1 else 7.0)
            sc_h = max(0.45, min(1.12, (target_h / max(nat_b[2], 1.0)) * var_z))
            sx = sy = max(0.45, min(1.12, sc_h * (0.94 + ((oid * 17) % 13) / 100.0)))
            sz = sc_h
            stats[f"trees_lod{lod}"] += 1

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
                    loc=(round(px, 3), round(py, 3), Z_BRICK_CARPET + 0.001),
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

    # 2. Dense Native Indiana Rain-Garden Bioswale Plantings inside all 8 Limestone Bioswales!
    bio_cols = [
        foliage["Bioswale_OrnamentalGrass_A"],
        foliage["Bioswale_OrnamentalGrass_B"],
        foliage["Bioswale_OrnamentalGrass_C"],
        foliage["Bioswale_Perennial_A"],
        foliage["Bioswale_Perennial_B"],
        foliage["Fern_Cluster"],
        foliage["Shrub_Deciduous_A"],
    ]
    bio_trees = [
        foliage["Tree_HoneyLocust_A_LOD0"],
        foliage["Tree_Redbud_LOD0"],
        foliage["Tree_Serviceberry_LOD0"],
        foliage["Tree_Crabapple_LOD0"],
    ]
    for bi, (rx0, rx1, ry0, ry1) in enumerate(bioswale_rects):
        ix0, ix1 = rx0 + 0.95, rx1 - 0.95
        iy0, iy1 = ry0 + 0.95, ry1 - 0.95
        w, h = ix1 - ix0, iy1 - iy0
        if w <= 0.4 or h <= 0.4:
            continue
        nx = max(2, int(w / 1.85))
        ny = max(2, int(h / 1.85))
        # Cap total per giant linear bioswale so instance budget stays ultra-crisp
        nx = min(nx, 24)
        ny = min(ny, 8)
        for i in range(nx):
            for j in range(ny):
                idx = bi * 131 + i * 19 + j * 37
                jx = ((idx * 23) % 100 - 50) / 100.0 * 0.25
                jy = ((idx * 41) % 100 - 50) / 100.0 * 0.22
                px = max(ix0, min(ix1, ix0 + (i + 0.5) * (w / nx) + jx))
                py = max(iy0, min(iy1, iy0 + (j + 0.5) * (h / ny) + jy))
                if not in_precinct(px, py, margin=1.0) or masks.point_in_any_building(px, py, pad=0.85):
                    continue
                ac = bio_cols[idx % len(bio_cols)]
                sc = 0.80 + (idx % 28) / 100.0
                place_collection_instance(
                    col, f"BioswalePlant_{bi}_{i}_{j}", ac,
                    loc=(round(px, 3), round(py, 3), Z_BIOSWALE_BED + 0.008),
                    rot_z=((idx * 73) % 360) * math.pi / 180.0,
                    scale=(round(sc, 3), round(sc, 3), round(sc * 0.92, 3)),
                )
                stats["bioswale_plants"] += 1

        if max(w, h) >= 22.0:
            n_t = min(3, max(1, int(max(w, h) // 26.0)))
            for kt in range(n_t):
                if w >= h:
                    tx = ix0 + (kt + 0.5) * (w / n_t)
                    ty = 0.5 * (iy0 + iy1)
                else:
                    tx = 0.5 * (ix0 + ix1)
                    ty = iy0 + (kt + 0.5) * (h / n_t)
                if not masks.point_in_any_building(tx, ty, pad=2.0) and not in_protected_zone(tx, ty):
                    place_collection_instance(
                        col, f"Plant_BioswaleTree_{bi}_{kt}", bio_trees[(bi + kt) % len(bio_trees)],
                        loc=(round(tx, 3), round(ty, 3), Z_BIOSWALE_BED + 0.01),
                        rot_z=((bi * 97 + kt * 137) % 360) * math.pi / 180.0,
                        scale=(0.66, 0.66, 0.70),
                    )
                    stats["trees_lod0"] += 1

    # 3. Native Indiana Prairie Shoreline Swaths Ringing Discovery Park Stormwater Retention Pond!
    prairie_cols = [
        foliage["Bioswale_OrnamentalGrass_A"],
        foliage["Bioswale_OrnamentalGrass_B"],
        foliage["Bioswale_OrnamentalGrass_C"],
        foliage["Bioswale_Perennial_A"],
        foliage["Bioswale_Perennial_B"],
        foliage["Fern_Cluster"],
        foliage["Shrub_Deciduous_B"],
    ]
    n_ring = 80
    for i in range(n_ring):
        ang = 2.0 * math.pi * i / n_ring
        mod = 1.0 + 0.06 * math.cos(2.0 * ang) - 0.07 * math.sin(ang) * max(0.0, math.sin(ang))
        for ring_s, r_idx in ((1.06, 0), (1.16, 1), (1.26, 2)):
            # Keep tall outer ring clear of north overlook walkway centerline
            if r_idx >= 2 and 1.10 <= ang <= 2.04:
                continue
            px = POND_CX + POND_RX * ring_s * mod * math.cos(ang)
            py = POND_CY + POND_RY * ring_s * mod * math.sin(ang)
            if not in_precinct(px, py, margin=1.5) or masks.point_in_road(px, py, 1.0) or masks.point_in_parking(px, py, 1.0):
                continue
            if any(rx0 <= px <= rx1 and ry0 <= py <= ry1 for rx0, rx1, ry0, ry1 in bioswale_rects):
                continue
            idx = i * 17 + r_idx * 43
            ac = prairie_cols[idx % (6 if (0.95 <= ang <= 2.20) else len(prairie_cols))]
            sc = 0.90 + (idx % 34) / 100.0
            place_collection_instance(
                col, f"PrairiePlant_{i}_{r_idx}", ac,
                loc=(round(px, 3), round(py, 3), Z_POND_RIM + 0.005),
                rot_z=((idx * 61) % 360) * math.pi / 180.0,
                scale=(round(sc, 3), round(sc, 3), round(sc * 0.94, 3)),
            )
            stats["prairie_plants"] += 1

    # Accent native specimen trees framing the east/west/south banks of the Stormwater Pond!
    for ki, (tx, ty, tkey) in enumerate([
        (-988.0, -654.0, "Tree_Sycamore_LOD0"),
        (-985.0, -682.0, "Tree_Maple_Sugar_A_LOD0"),
        (-896.0, -652.0, "Tree_HoneyLocust_A_LOD0"),
        (-898.0, -684.0, "Tree_Oak_Red_A_LOD0"),
        (-954.0, -698.0, "Tree_Redbud_LOD0"),
        (-924.0, -698.0, "Tree_Serviceberry_LOD0"),
    ]):
        if not masks.point_in_road(tx, ty, 1.2) and not masks.point_in_any_building(tx, ty, pad=2.0):
            place_collection_instance(
                col, f"Plant_PondBankTree_{ki}", foliage[tkey],
                loc=(tx, ty, Z_LAWN),
                rot_z=(ki * 57 % 360) * math.pi / 180.0,
                scale=(0.76, 0.76, 0.80),
            )
            place_collection_instance(
                col, f"TreeMulch_PondBank_{ki}", foliage["Tree_MulchRing"],
                loc=(tx, ty, Z_LAWN + 0.002),
                rot_z=0.0,
            )
            stats["trees_lod0"] += 1
            stats["mulch_rings"] += 1

    # 4. Populate Arboretum Mass-Planting Beds strictly inside bed footprints!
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
        if masks.point_in_any_building(cx, cy, pad=0.85) or masks.point_in_road(cx, cy, 0.75) or masks.point_in_parking(cx, cy, 0.75):
            continue
        if in_protected_zone(cx, cy) or near_bioswale_wall(cx, cy):
            continue
        if any(hx0 <= cx <= hx1 and hy0 <= cy <= hy1 for hx0, hx1, hy0, hy1 in hero_paved_rects):
            continue
        area = float(mp.get("area_m2") or 10.0)
        oid = int(mp.get("objectid") or 0)
        n_sh = min(3, max(1, int(area // 18.0)))
        rings = mp.get("rings_xy_m") or []
        poly = rings[0] if rings else []
        for k in range(n_sh):
            ang = ((oid * 47 + k * 120) % 360) * math.pi / 180.0
            rad = 0.0 if n_sh == 1 else min(1.5, math.sqrt(area) * 0.22)
            sx = cx + math.cos(ang) * rad
            sy = cy + math.sin(ang) * rad
            if poly and not point_in_poly(sx, sy, poly):
                sx, sy = cx, cy
            if not in_precinct(sx, sy, margin=0.8) or masks.point_in_any_building(sx, sy, pad=0.85):
                continue
            sc = 0.68 + ((oid + k * 19) % 24) / 100.0
            place_collection_instance(
                col, f"BedShrub_{oid}_{k}", bed_cols[(oid + k) % len(bed_cols)],
                loc=(round(sx, 3), round(sy, 3), Z_MULCH_BED + 0.004),
                rot_z=ang,
                scale=(round(sc, 3), round(sc, 3), round(sc * 0.88, 3)),
            )
            stats["bed_shrubs"] += 1

    return stats


# ==============================================================================
# 7. 100% LINKED PURDUE STREET FURNITURE & RESEARCH CAMPUS INFRASTRUCTURE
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

    def try_place(prefix: str, prop_name: str, x: float, y: float, rot_z: float = 0.0, min_spacing: float = 2.0) -> bool:
        if prop_name not in props or not in_precinct(x, y, margin=1.0):
            return False
        if masks.point_in_any_building(x, y, pad=0.75) or masks.point_in_road(x, y, 0.70) or masks.point_in_parking(x, y, 0.70):
            return False
        if point_in_pond(x, y, pad=1.5):
            return False
        if any(rx0 - 0.15 <= x <= rx1 + 0.15 and ry0 - 0.15 <= y <= ry1 + 0.15 for rx0, rx1, ry0, ry1 in bioswale_rects):
            return False
        if any(math.hypot(x - ox, y - oy) < min_spacing for ox, oy in placed_xy):
            return False
        z = Z_PLAZA_BASE if any(hx0 <= x <= hx1 and hy0 <= y <= hy1 for hx0, hx1, hy0, hy1 in hero_paved_rects) else Z_WALK
        idx = counts.get(prop_name, 0) + 1
        counts[prop_name] = idx
        placed_xy.append((x, y))
        place_collection_instance(
            col, f"{prefix}_{idx:03d}", props[prop_name],
            loc=(round(x, 3), round(y, 3), z),
            rot_z=rot_z,
        )
        return True

    # 1. Purdue Fluted Acorn Lampposts & Modern LED Pedestrian Bollards
    # Birck–Bindley Central Research Mall double & single acorn lamps
    for y_l in (-562.0, -540.0, -518.0, -496.0, -474.0):
        try_place("Prop_Lamp_BBW", "Prop_Lamp_PurdueAcorn_Double", -866.5, y_l, rot_z=math.pi * 0.5, min_spacing=6.0)
        try_place("Prop_Lamp_BBE", "Prop_Lamp_PurdueAcorn_Double", -845.5, y_l, rot_z=math.pi * 0.5, min_spacing=6.0)
    # Birck North Promenade acorn lamps
    for x_l in (-978.0, -954.0, -930.0, -906.0, -882.0):
        try_place("Prop_Lamp_BirckN", "Prop_Lamp_PurdueAcorn_Single", x_l, -462.0, rot_z=0.0, min_spacing=6.0)
    # Burton Morgan / Mann / Mitch Daniels Blvd Gateway double acorn lamps
    for x_l in (-798.0, -776.0, -754.0, -732.0):
        try_place("Prop_Lamp_MorganN", "Prop_Lamp_PurdueAcorn_Double", x_l, -378.0, rot_z=0.0, min_spacing=6.0)
    for y_l in (-402.0, -428.0, -454.0):
        try_place("Prop_Lamp_MorganE", "Prop_Lamp_PurdueAcorn_Single", -748.0, y_l, rot_z=math.pi * 0.5, min_spacing=6.0)
    # Convergence Center Innovation Gateway double acorn lamps
    for x_l in (-1150.0, -1130.0, -1110.0):
        try_place("Prop_Lamp_ConvS", "Prop_Lamp_PurdueAcorn_Double", x_l, -462.5, rot_z=0.0, min_spacing=6.0)
    for y_l in (-434.0, -408.0, -384.0):
        try_place("Prop_Lamp_ConvE", "Prop_Lamp_PurdueAcorn_Single", -1108.5, y_l, rot_z=math.pi * 0.5, min_spacing=6.0)
    # Flex Lab / DLR South Quad lamps
    for x_l in (-826.0, -804.0, -782.0, -756.0, -730.0):
        try_place("Prop_Lamp_FlexDLR", "Prop_Lamp_PurdueAcorn_Single", x_l, -658.0, rot_z=0.0, min_spacing=6.0)

    # Modern Illuminated LED Pedestrian Bollards (signature Discovery Park architectural lighting!)
    for bx, by in [
        # Stormwater Pond Overlook Deck (framing the pond vista!)
        (-970.0, -640.5), (-956.0, -640.5), (-942.0, -640.5), (-928.0, -640.5), (-914.0, -640.5),
        # Birck & Bindley glass entrance approaches
        (-869.0, -528.0), (-869.0, -516.0), (-843.0, -528.0), (-843.0, -516.0),
        # Convergence Center south & east modern entry plaza
        (-1144.0, -448.5), (-1131.0, -448.5), (-1118.0, -448.5),
        (-1111.0, -418.0), (-1111.0, -398.0),
        # Burton Morgan east gateway
        (-760.5, -409.0), (-760.5, -395.0),
    ]:
        try_place("Prop_LightBollard", "Prop_Lamp_Pedestrian_Bollard", bx, by, min_spacing=1.6)

    # 2. Teak/Limestone & Black Steel-Slat Benches seated cleanly on paved plazas!
    bench_specs = [
        # Birck & Bindley courtyard
        (-866.2, -504.0, math.pi * 0.5, "Prop_Bench_Purdue_TeakLimestone"),
        (-866.2, -490.0, math.pi * 0.5, "Prop_Bench_Purdue_SteelSlat"),
        (-845.8, -504.0, -math.pi * 0.5, "Prop_Bench_Purdue_TeakLimestone"),
        (-845.8, -490.0, -math.pi * 0.5, "Prop_Bench_Purdue_SteelSlat"),
        (-866.2, -552.0, math.pi * 0.5, "Prop_Bench_Purdue_SteelSlat"),
        (-845.8, -552.0, -math.pi * 0.5, "Prop_Bench_Purdue_TeakLimestone"),
        # Birck North Promenade
        (-960.0, -460.0, 0.0, "Prop_Bench_Purdue_TeakLimestone"),
        (-900.0, -460.0, 0.0, "Prop_Bench_Purdue_SteelSlat"),
        # Burton Morgan Gateway Plaza
        (-754.0, -410.2, math.pi, "Prop_Bench_Purdue_TeakLimestone"),
        (-740.0, -410.2, math.pi, "Prop_Bench_Purdue_SteelSlat"),
        (-792.0, -439.2, math.pi, "Prop_Bench_Purdue_TeakLimestone"),
        # Convergence Center Innovation Gateway
        (-1140.0, -449.2, math.pi, "Prop_Bench_Purdue_TeakLimestone"),
        (-1124.0, -449.2, math.pi, "Prop_Bench_Purdue_SteelSlat"),
        (-1109.5, -410.0, -math.pi * 0.5, "Prop_Bench_Purdue_TeakLimestone"),
        # Flex Lab & DLR Quad
        (-814.0, -640.2, math.pi, "Prop_Bench_Purdue_TeakLimestone"),
        (-796.0, -640.2, math.pi, "Prop_Bench_Purdue_SteelSlat"),
        (-742.0, -656.5, 0.0, "Prop_Bench_Purdue_TeakLimestone"),
        # Stormwater Pond Overlook Deck (facing south over the water & prairie!)
        (-960.0, -638.0, 0.0, "Prop_Bench_Purdue_TeakLimestone"),
        (-942.0, -638.0, 0.0, "Prop_Bench_Purdue_TeakLimestone"),
        (-924.0, -638.0, 0.0, "Prop_Bench_Purdue_TeakLimestone"),
    ]
    for bx, by, brot, btype in bench_specs:
        try_place("Prop_Bench", btype, bx, by, rot_z=brot, min_spacing=2.5)

    # Birck North Promenade bike racks, LED bollards & benches right beside Birck North entrance & Wayfinding Monolith!
    for bx, by in [(-920.0, -460.0), (-910.0, -460.0), (-896.0, -460.0)]:
        try_place("Prop_LightBollard_BirckN", "Prop_Lamp_Pedestrian_Bollard", bx, by, min_spacing=1.6)
    for bx, by, rot, ptype in [
        (-915.0, -466.5, 0.0, "Prop_BikeRack_Wave5"), (-911.5, -466.5, 0.0, "Prop_BikeRack_Wave5"),
    ]:
        try_place("Prop_BikeRack_BirckN", ptype, bx, by, rot_z=rot, min_spacing=1.5)

    # 3. High-Density Student & Researcher Bike Rack Hubs (honoring real surveyed OSM bike parking!)
    bike_hubs = [
        # Birck & Bindley hubs (matching surveyed OSM 1088705218/19, 1097618128, 1072861031-35!)
        (-867.0, -568.0, 0.0, "Prop_BikeRack_Wave5"), (-863.5, -568.0, 0.0, "Prop_BikeRack_Wave5"),
        (-826.0, -568.0, 0.0, "Prop_BikeRack_Wave5"), (-822.5, -568.0, 0.0, "Prop_BikeRack_Wave5"),
        (-856.0, -460.0, 0.0, "Prop_BikeRack_Wave5"), (-852.5, -460.0, 0.0, "Prop_BikeRack_Wave5"),
        (-948.0, -465.0, 0.0, "Prop_BikeRack_UShape"), (-946.0, -465.0, 0.0, "Prop_BikeRack_UShape"),
        # Burton Morgan & Mann Hall
        (-770.0, -441.0, 0.0, "Prop_BikeRack_Wave5"), (-766.5, -441.0, 0.0, "Prop_BikeRack_Wave5"),
        (-754.0, -438.0, 0.0, "Prop_BikeRack_UShape"), (-752.0, -438.0, 0.0, "Prop_BikeRack_UShape"),
        # Convergence Center
        (-1152.0, -453.0, 0.0, "Prop_BikeRack_Wave5"), (-1148.5, -453.0, 0.0, "Prop_BikeRack_Wave5"),
        (-1109.5, -432.0, math.pi * 0.5, "Prop_BikeRack_UShape"), (-1109.5, -430.0, math.pi * 0.5, "Prop_BikeRack_UShape"),
        # Flex Lab & DLR
        (-826.0, -630.0, 0.0, "Prop_BikeRack_Wave5"), (-822.5, -630.0, 0.0, "Prop_BikeRack_Wave5"),
        (-768.0, -658.0, 0.0, "Prop_BikeRack_Wave5"), (-764.5, -658.0, 0.0, "Prop_BikeRack_Wave5"),
        # Niswonger Aviation
        (-1318.0, -1180.0, 0.0, "Prop_BikeRack_Wave5"), (-1314.5, -1180.0, 0.0, "Prop_BikeRack_Wave5"),
    ]
    for bx, by, rot, ptype in bike_hubs:
        try_place("Prop_BikeRack", ptype, bx, by, rot_z=rot, min_spacing=1.5)

    # 4. Unobstructed Campus Wayfinding Monoliths (>= 4.6 m tree-clear!)
    for mx, my, mrot in MONOLITH_ANCHORS:
        try_place("Prop_Wayfinding", "Prop_Wayfinding_Monolith", mx, my, rot_z=mrot, min_spacing=2.5)

    # 5. Blue-Light Emergency Phone Towers
    for bx, by in [
        (-856.0, -470.0),   # Birck/Bindley North Plaza
        (-744.0, -400.0),   # Burton Morgan / Jischke Gateway
        (-1112.0, -456.0),  # Convergence South Gateway
        (-810.0, -660.0),   # Flex Lab / DLR Research Quad
        (-978.0, -632.0),   # Stormwater Pond West Trailhead
    ]:
        try_place("Prop_BlueLight", "Prop_BlueLight_EmergencyPhone", bx, by, rot_z=0.0, min_spacing=2.5)

    # 6. Paired Landfill / Recycling Stations
    for bx, by, rot in [
        (-867.0, -531.0, math.pi * 0.5),
        (-844.5, -513.0, -math.pi * 0.5),
        (-759.5, -408.0, 0.0),
        (-1110.0, -424.0, -math.pi * 0.5),
        (-758.0, -656.5, 0.0),
        (-910.0, -636.0, 0.0),
    ]:
        try_place("Prop_TrashStation", "Prop_TrashRecycling_Station", bx, by, rot_z=rot, min_spacing=2.2)

    # 7. Architectural Granite & Black-Steel Plaza Bollards (protecting research mall entries!)
    for bx, by, ptype in [
        (-861.0, -574.0, "Prop_Bollard_Granite"), (-856.0, -574.0, "Prop_Bollard_Granite"), (-851.0, -574.0, "Prop_Bollard_Granite"),
        (-861.0, -456.0, "Prop_Bollard_Granite"), (-856.0, -456.0, "Prop_Bollard_Granite"), (-851.0, -456.0, "Prop_Bollard_Granite"),
        (-1142.0, -464.5, "Prop_Bollard_BlackSteel"), (-1131.0, -464.5, "Prop_Bollard_BlackSteel"), (-1120.0, -464.5, "Prop_Bollard_BlackSteel"),
        (-758.0, -376.0, "Prop_Bollard_Granite"), (-752.0, -376.0, "Prop_Bollard_Granite"), (-746.0, -376.0, "Prop_Bollard_Granite"),
    ]:
        try_place("Prop_Bollard", ptype, bx, by, rot_z=0.0, min_spacing=1.5)

    return counts


# ==============================================================================
# 8. MAIN BUILD ENTRYPOINT
# ==============================================================================

def main() -> None:
    log("Loading env_data_pack datasets for precinct_discovery_park...")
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

    # 1. Research Plazas, 8 Limestone Rain Gardens, Building Sub-Aprons & Stormwater Retention Pond
    bioswale_rects, hero_paved_rects = build_discovery_park_plazas_and_pond(col, mats, masks)

    # 2. Surveyed OSM Walkways (exterior-only brick borders), Turf & Arboretum Mass-Planting Mulch Beds
    build_osm_walkways_turf_and_beds(col, mats, osm_data, arb_data, masks, hero_paved_rects, bioswale_rects)

    # 3. 100% Linked Multi-LOD Arboretum Foliage + Bioswale & Prairie Pond Plantings
    veg_stats = place_all_vegetation(col, foliage, arb_data, foliage_manifest, masks, bioswale_rects, hero_paved_rects)
    log(f"Placed foliage instances: {veg_stats}")

    # 4. 100% Linked Purdue Street Furniture & Modern Research Campus Infrastructure
    prop_stats = place_street_furniture(col, props, osm_data, masks, bioswale_rects, hero_paved_rects)
    log(f"Placed prop instances ({sum(prop_stats.values())} total): {prop_stats}")

    # Normalize forward-slash relative links and save with relative_remap=False
    for lib in bpy.data.libraries:
        lib.filepath = lib.filepath.replace("\\", "/")
        assert lib.filepath.startswith("//"), f"Non-relative library path: {lib.filepath}"

    static_faces = sum(len(o.data.polygons) for o in col.objects if o.type == "MESH" and o.data)
    inst_count = sum(1 for o in col.objects if o.type == "EMPTY" and o.instance_type == "COLLECTION")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True, relative_remap=False)
    log(f"SAVED {OUT_BLEND} | static_faces={static_faces:,} | instances={inst_count:,} | libs={[l.filepath for l in bpy.data.libraries]}")


if __name__ == "__main__":
    main()
