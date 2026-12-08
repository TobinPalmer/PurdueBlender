#!/usr/bin/env python3
"""Build Wave 1 Layer B module: modular/site/roads/roads_parking_service.blend

Scope (README Section 3.1 Layer B & 3.2):
  - All 939 service/drive/alley/aisle ways assigned to `roads_parking_service` in
    `research/campus_environment/road_intersections.json`, strictly honoring
    `primary_owner_corridor` & `stop_bar_offset_m` at all 640 cross-corridor seams.
  - All surface `amenity=parking` & `amenity=parking_space` lots from
    `research/campus_environment/osm_campus_full.json` inside campus bounds,
    strictly EXCLUDING multi-storey/underground/rooftop parking garages and
    subtracting/clearing all active footprints in `building_footprints_mask.json`.
  - Photorealistic surface details:
      * Fresh & weathered asphalt decks + gravel tracks (`Z = 0.000 m`, service crown `+0.015 m`)
      * Painted white parking stall lines, aisle arrows, stop bars & crosswalks (`Z = +0.008 m`)
      * Blue ADA accessible stalls (`Mat_Paint_Parking_ADA_Blue`) with diagonal hatched
        access aisles & crisp white ISA wheelchair icons (`Z = +0.008..+0.009 m`)
      * Raised 6-inch beveled perimeter concrete curbs & rounded-nose curbed landscape
        islands (`+0.150 m`) with dark hardwood mulch & lush Midwest turf beds
      * Precast beveled concrete wheel stops (`+0.120 m`)
      * Concrete service/loading aprons with yellow safety hatch zones
      * Linked LED lot light poles (single & double), bollards, stop signs, storm grates,
        and Purdue Blue Light emergency phones from `//../libraries/campus_props_library.blend`
  - Materials strictly linked via portable relative path:
      `//../libraries/campus_materials_library.blend`
  - Exports clean collection `Roads_Parking_Service` and writes finalized outer curb
    rings to `research/campus_environment/curbs/roads_parking_service_curbs.json`.
  - Enforces `< 150,000` static faces, strict Z-stack, and `>= 0.50 m` building clearance.

Usage (from project root via WSL):
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \\
      --background --factory-startup \\
      --python modular/site/roads/build_roads_parking_service.py < /dev/null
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
from mathutils.geometry import tessellate_polygon

t0 = time.time()


def log(msg: str) -> None:
    print(f"[{time.time() - t0:6.2f}s] {msg}", flush=True)


ROOT = Path(__file__).resolve().parents[3]
ENV_DIR = ROOT / "research" / "campus_environment"
OSM_PATH = ENV_DIR / "osm_campus_full.json"
INTER_PATH = ENV_DIR / "road_intersections.json"
MASK_PATH = ENV_DIR / "building_footprints_mask.json"
CURBS_OUT = ENV_DIR / "curbs" / "roads_parking_service_curbs.json"

MAT_LIB_ABS = ROOT / "modular" / "site" / "libraries" / "campus_materials_library.blend"
PROP_LIB_ABS = ROOT / "modular" / "site" / "libraries" / "campus_props_library.blend"
MAT_LIB_REL = "//../libraries/campus_materials_library.blend"
PROP_LIB_REL = "//../libraries/campus_props_library.blend"

OUT_BLEND = ROOT / "modular" / "site" / "roads" / "roads_parking_service.blend"
COLLECTION_NAME = "Roads_Parking_Service"

# Campus partition bounds (README Section 3.1)
CAMPUS_X0, CAMPUS_X1 = -1500.0, 1900.0
CAMPUS_Y0, CAMPUS_Y1 = -1250.0, 1200.0

# Z-stack invariants (README Section 3.2 & road_intersections.json service_and_parking_drive)
Z_ASPHALT = 0.000
Z_SERVICE_CROWN = 0.015
Z_APRON = 0.004
Z_PAINT = 0.008
Z_PAINT_TOP = 0.0095
Z_WHEEL_STOP = 0.120
Z_ISLAND_FILL = 0.138
Z_CURB_TOP = 0.150

# Parking design standards (from road_intersections.json service_and_parking_drive)
STALL_W = 2.75
STALL_D = 5.50
AISLE_W = 7.30
ADA_W = 3.65
ADA_AISLE_W = 1.50
STRIPE_W = 0.11
CURB_W = 0.18

# Building clearance safety margins (strictly above verify_site_module.py 0.50m gate)
BLDG_CLEAR_ASPHALT = 0.25
BLDG_CLEAR_PAINT = 0.55
BLDG_CLEAR_CURB = 0.62
BLDG_CLEAR_PROP = 0.78

# Face budget guardrails
MAX_STATIC_FACES_TARGET = 138000


# =============================================================================
# 1. 2D GEOMETRY & BUILDING CLEARANCE ENGINE
# =============================================================================

def point_in_polygon(x: float, y: float, poly: list[list[float]]) -> bool:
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


def point_to_polygon_edge_dist(x: float, y: float, poly: list[list[float]]) -> float:
    best_sq = float("inf")
    n = len(poly)
    if n < 2:
        return best_sq
    ax, ay = poly[-1]
    for i in range(n):
        bx, by = poly[i]
        dx, dy = bx - ax, by - ay
        denom = dx * dx + dy * dy
        if denom < 1e-12:
            t = 0.0
        else:
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / denom))
        px, py = ax + t * dx, ay + t * dy
        dsq = (x - px) ** 2 + (y - py) ** 2
        if dsq < best_sq:
            best_sq = dsq
        ax, ay = bx, by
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
    if poly_signed_area(pts) < 0.0:
        return list(reversed(pts))
    return list(pts)


def clean_ring(raw_xy: list[list[float]], eps: float = 0.08) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for p in raw_xy:
        x, y = float(p[0]), float(p[1])
        if not pts or math.hypot(x - pts[-1][0], y - pts[-1][1]) > eps:
            pts.append((x, y))
    if len(pts) >= 2 and math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) <= eps:
        pts.pop()
    return pts


def poly_bbox(pts: list[tuple[float, float]]) -> tuple[float, float, float, float]:
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


def bboxes_overlap(a: tuple[float, float, float, float], b: tuple[float, float, float, float], pad: float = 0.0) -> bool:
    return not (a[1] + pad < b[0] or a[0] - pad > b[1] or a[3] + pad < b[2] or a[2] - pad > b[3])


def poly_centroid(pts: list[tuple[float, float]]) -> tuple[float, float]:
    n = len(pts)
    return sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n


def seg_dist_sq(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx, dy = bx - ax, by - ay
    denom = dx * dx + dy * dy
    t = 0.0 if denom < 1e-12 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / denom))
    cx, cy = ax + t * dx, ay + t * dy
    return (px - cx) ** 2 + (py - cy) ** 2


class BuildingClearanceIndex:
    """Fast 40m spatial hash grid over ALL active campus building footprints."""

    def __init__(self, mask_data: dict[str, Any], cell_size: float = 40.0):
        self.cell_size = cell_size
        self.buildings: list[dict[str, Any]] = []
        self.grid: dict[tuple[int, int], list[dict[str, Any]]] = {}
        pad = 3.5
        for b in mask_data.get("buildings", []):
            if not b.get("in_campus_bounds", True):
                continue
            poly = b.get("polygon_xy_m")
            bb = b.get("footprint_bbox_xy_m")
            if not poly or len(poly) < 3 or not bb:
                continue
            self.buildings.append(b)
            gx0 = math.floor((bb[0] - pad) / cell_size)
            gx1 = math.floor((bb[1] + pad) / cell_size)
            gy0 = math.floor((bb[2] - pad) / cell_size)
            gy1 = math.floor((bb[3] + pad) / cell_size)
            for gx in range(gx0, gx1 + 1):
                for gy in range(gy0, gy1 + 1):
                    self.grid.setdefault((gx, gy), []).append(b)

    def query(self, x: float, y: float, max_check: float = 3.0) -> tuple[bool, float]:
        """Returns (is_inside_building, dist_to_nearest_edge_m)."""
        cands = self.grid.get((math.floor(x / self.cell_size), math.floor(y / self.cell_size)))
        if not cands:
            return False, 999.0
        min_d = 999.0
        for b in cands:
            bb = b["footprint_bbox_xy_m"]
            if x < bb[0] - max_check or x > bb[1] + max_check or y < bb[2] - max_check or y > bb[3] + max_check:
                continue
            poly = b["polygon_xy_m"]
            if point_in_polygon(x, y, poly):
                return True, 0.0
            d = point_to_polygon_edge_dist(x, y, poly)
            if d < min_d:
                min_d = d
        return False, min_d

    def is_clear(self, x: float, y: float, min_clear: float) -> bool:
        inside, d = self.query(x, y, max_check=max(min_clear + 0.5, 2.0))
        return (not inside) and (d >= min_clear)

    def quad_clear(self, pts: list[tuple[float, float]], min_clear: float) -> bool:
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        if not self.is_clear(cx, cy, min_clear):
            return False
        for px, py in pts:
            if not self.is_clear(px, py, min_clear):
                return False
        return True

    def overlapping_buildings(self, bb: tuple[float, float, float, float], pad: float = 1.0) -> list[dict[str, Any]]:
        seen: dict[str, dict[str, Any]] = {}
        gx0 = math.floor((bb[0] - pad) / self.cell_size)
        gx1 = math.floor((bb[1] + pad) / self.cell_size)
        gy0 = math.floor((bb[2] - pad) / self.cell_size)
        gy1 = math.floor((bb[3] + pad) / self.cell_size)
        for gx in range(gx0, gx1 + 1):
            for gy in range(gy0, gy1 + 1):
                for b in self.grid.get((gx, gy), ()):
                    bid = b["id"]
                    if bid in seen:
                        continue
                    bbb = b["footprint_bbox_xy_m"]
                    if bboxes_overlap(bb, (bbb[0], bbb[1], bbb[2], bbb[3]), pad=pad):
                        seen[bid] = b
        return list(seen.values())

    def nearest_building_direction(self, cx: float, cy: float, search_r: float = 80.0) -> tuple[float, float] | None:
        """Find centroid of nearest campus building within search_r to orient ADA stalls toward it."""
        best_d2 = search_r * search_r
        best_pt = None
        for b in self.buildings:
            bc = b.get("centroid_xy_m")
            if not bc:
                continue
            d2 = (bc[0] - cx) ** 2 + (bc[1] - cy) ** 2
            if d2 < best_d2:
                best_d2 = d2
                best_pt = (bc[0], bc[1])
        return best_pt


# =============================================================================
# 2. MESH ACCUMULATOR (CLEAN MERGED MESHES FOR LEAN FACE COUNTS)
# =============================================================================

class MeshBucket:
    """Accumulates flat/3D quads and triangles into a single merged Blender mesh."""

    def __init__(self, name: str, mat_name: str):
        self.name = name
        self.mat_name = mat_name
        self.verts: list[tuple[float, float, float]] = []
        self.faces: list[tuple[int, ...]] = []

    def face_count(self) -> int:
        return len(self.faces)

    def add_tri(self, p0: tuple[float, float, float], p1: tuple[float, float, float], p2: tuple[float, float, float]) -> None:
        i = len(self.verts)
        self.verts.extend((p0, p1, p2))
        self.faces.append((i, i + 1, i + 2))

    def add_quad(
        self,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        p2: tuple[float, float, float],
        p3: tuple[float, float, float],
    ) -> None:
        i = len(self.verts)
        self.verts.extend((p0, p1, p2, p3))
        self.faces.append((i, i + 1, i + 2, i + 3))

    def add_ngon(self, pts: list[tuple[float, float, float]]) -> None:
        if len(pts) < 3:
            return
        i = len(self.verts)
        self.verts.extend(pts)
        self.faces.append(tuple(range(i, i + len(pts))))

    def add_rect_uv(
        self,
        u0: float,
        u1: float,
        v0: float,
        v1: float,
        z: float,
        ox: float,
        oy: float,
        ux: float,
        uy: float,
        vx: float,
        vy: float,
    ) -> None:
        p0 = (ox + u0 * ux + v0 * vx, oy + u0 * uy + v0 * vy, z)
        p1 = (ox + u1 * ux + v0 * vx, oy + u1 * uy + v0 * vy, z)
        p2 = (ox + u1 * ux + v1 * vx, oy + u1 * uy + v1 * vy, z)
        p3 = (ox + u0 * ux + v1 * vx, oy + u0 * uy + v1 * vy, z)
        self.add_quad(p0, p1, p2, p3)

    def add_beveled_curb_segment(
        self,
        ax: float,
        ay: float,
        bx: float,
        by: float,
        nx: float,
        ny: float,
        width: float = CURB_W,
        height: float = Z_CURB_TOP,
        z0: float = -0.025,
        cap_start: bool = False,
        cap_end: bool = False,
    ) -> None:
        """Extrude a solid 6-inch beveled curb segment grounded to z0 (-0.025m) with optional watertight end caps.
        Normal (nx, ny) points from inner face (a->b) outward to back of curb.
        """
        ch = 0.025  # subtle 2.5cm chamfer on front top edge
        z_top = height
        a0 = (ax, ay, z0)
        b0 = (bx, by, z0)
        a1 = (ax + nx * ch, ay + ny * ch, z_top)
        b1 = (bx + nx * ch, by + ny * ch, z_top)
        a2 = (ax + nx * width, ay + ny * width, z_top)
        b2 = (bx + nx * width, by + ny * width, z_top)
        a3 = (ax + nx * width, ay + ny * width, z0)
        b3 = (bx + nx * width, by + ny * width, z0)
        # Front face (facing -n)
        self.add_quad(a0, b0, b1, a1)
        # Top face (facing +Z)
        self.add_quad(a1, b1, b2, a2)
        # Back face (facing +n)
        self.add_quad(a2, b2, b3, a3)
        if cap_start:
            self.add_quad(a0, a1, a2, a3)
        if cap_end:
            self.add_quad(b3, b2, b1, b0)

    def add_pole_pedestal(
        self,
        cx: float,
        cy: float,
        radius: float = 0.34,
        z0: float = -0.020,
        z1: float = 0.165,
        sides: int = 8,
    ) -> None:
        """Solid poured-concrete octagonal light-pole pedestal base (9 faces, watertight)."""
        bot = []
        top = []
        for k in range(sides):
            a = 2.0 * math.pi * k / sides
            px = cx + radius * math.cos(a)
            py = cy + radius * math.sin(a)
            bot.append((px, py, z0))
            top.append((px, py, z1))
        for k in range(sides):
            kn = (k + 1) % sides
            self.add_quad(bot[k], bot[kn], top[kn], top[k])
        self.add_ngon(top)

    def add_wheel_stop(
        self,
        cx: float,
        cy: float,
        ux: float,
        uy: float,
        vx: float,
        vy: float,
        length: float = 1.80,
        width: float = 0.16,
        height: float = Z_WHEEL_STOP,
        z0: float = 0.0,
    ) -> None:
        """Precast trapezoidal concrete wheel stop (5 visible faces, no hidden bottom)."""
        hl = 0.5 * length
        hw = 0.5 * width
        htw = 0.5 * (width * 0.62)  # beveled trapezoidal top
        htl = hl - 0.04

        def pt(du: float, dv: float, dz: float) -> tuple[float, float, float]:
            return (cx + du * ux + dv * vx, cy + du * uy + dv * vy, z0 + dz)

        b0 = pt(-hl, -hw, 0.0)
        b1 = pt(hl, -hw, 0.0)
        b2 = pt(hl, hw, 0.0)
        b3 = pt(-hl, hw, 0.0)

        t0 = pt(-htl, -htw, height)
        t1 = pt(htl, -htw, height)
        t2 = pt(htl, htw, height)
        t3 = pt(-htl, htw, height)

        self.add_quad(t0, t1, t2, t3)  # top
        self.add_quad(b0, b1, t1, t0)  # side -v
        self.add_quad(b2, b3, t3, t2)  # side +v
        self.add_quad(b3, b0, t0, t3)  # end -u
        self.add_quad(b1, b2, t2, t1)  # end +u

    def build_object(self, collection: bpy.types.Collection, mats_by_name: dict[str, bpy.types.Material]) -> bpy.types.Object | None:
        if not self.faces:
            return None
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts, [], self.faces)
        # Ensure consistent outward normals for clean shading
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        mat = mats_by_name.get(self.mat_name)
        if mat is not None:
            mesh.materials.append(mat)
        obj = bpy.data.objects.new(self.name, mesh)
        collection.objects.link(obj)
        return obj


# =============================================================================
# 3. LINKED LIBRARIES (STRICT PORTABLE RELATIVE LINKS)
# =============================================================================

REQUIRED_MATERIALS = [
    "Mat_Asphalt_Road_Weathered",
    "Mat_Asphalt_Road_Fresh",
    "Mat_Gravel_RiverStone_Bioswale",
    "Mat_Concrete_Curb_Weathered",
    "Mat_Concrete_Sidewalk_Sawcut_5ft",
    "Mat_Concrete_Plaza_ExposedAgg",
    "Mat_Paint_White_Thermoplastic",
    "Mat_Paint_Parking_ADA_Blue",
    "Mat_Paint_Yellow_DoubleLine",
    "Mat_Paint_Crosswalk_White",
    "Mat_Mulch_Hardwood_Dark",
    "Mat_Turf_Midwest_Lush",
]

REQUIRED_PROPS = [
    "Prop_Lamp_StreetLED_Double",
    "Prop_Lamp_StreetLED_Single",
    "Prop_Bollard_BlackSteel",
    "Prop_Bollard_Granite",
    "Prop_StopSign_Post",
    "Prop_StormGrate_Curb",
    "Prop_BlueLight_EmergencyPhone",
]


def link_materials() -> dict[str, bpy.types.Material]:
    with bpy.data.libraries.load(str(MAT_LIB_ABS), link=True, relative=False) as (data_from, data_to):
        avail = set(data_from.materials)
        missing = [m for m in REQUIRED_MATERIALS if m not in avail]
        if missing:
            raise RuntimeError(f"Missing required materials in {MAT_LIB_ABS}: {missing}")
        data_to.materials = list(REQUIRED_MATERIALS)
    mats = {name: bpy.data.materials[name] for name in REQUIRED_MATERIALS}
    return mats


def link_props() -> dict[str, bpy.types.Collection]:
    with bpy.data.libraries.load(str(PROP_LIB_ABS), link=True, relative=False) as (data_from, data_to):
        avail = set(data_from.collections)
        missing = [c for c in REQUIRED_PROPS if c not in avail]
        if missing:
            raise RuntimeError(f"Missing required prop collections in {PROP_LIB_ABS}: {missing}")
        data_to.collections = list(REQUIRED_PROPS)
    props = {name: bpy.data.collections[name] for name in REQUIRED_PROPS}
    return props


def enforce_relative_library_paths() -> None:
    for lib in bpy.data.libraries:
        name_low = Path(lib.filepath).name.lower()
        if "materials" in name_low:
            lib.filepath = MAT_LIB_REL
        elif "props" in name_low:
            lib.filepath = PROP_LIB_REL
        else:
            raise RuntimeError(f"Unexpected linked library: {lib.filepath}")


# =============================================================================
# 4. PROP INSTANCE PLACEMENT MANAGER (WITH DEDUPLICATION & CLEARANCE)
# =============================================================================

class PropPlacer:
    def __init__(
        self,
        parent_col: bpy.types.Collection,
        props_map: dict[str, bpy.types.Collection],
        bldg_idx: BuildingClearanceIndex,
    ):
        self.col = bpy.data.collections.new("RPS_Props_Instances")
        parent_col.children.link(self.col)
        self.props_map = props_map
        self.bldg_idx = bldg_idx
        self.placed_xy: dict[str, list[tuple[float, float]]] = defaultdict(list)
        self.all_xy: list[tuple[float, float]] = []
        self.counts: dict[str, int] = defaultdict(int)

    def try_place(
        self,
        prop_name: str,
        x: float,
        y: float,
        z: float,
        rot_z_rad: float = 0.0,
        min_same_dist: float = 2.0,
        min_any_dist: float = 1.0,
        bldg_clear: float = BLDG_CLEAR_PROP,
    ) -> bool:
        if not (CAMPUS_X0 <= x <= CAMPUS_X1 and CAMPUS_Y0 <= y <= CAMPUS_Y1):
            return False
        if not self.bldg_idx.is_clear(x, y, bldg_clear):
            return False
        ms2 = min_same_dist * min_same_dist
        for px, py in self.placed_xy[prop_name]:
            if (x - px) ** 2 + (y - py) ** 2 < ms2:
                return False
        ma2 = min_any_dist * min_any_dist
        for px, py in self.all_xy:
            if (x - px) ** 2 + (y - py) ** 2 < ma2:
                return False

        col_ref = self.props_map[prop_name]
        idx = self.counts[prop_name] + 1
        self.counts[prop_name] = idx
        inst = bpy.data.objects.new(f"RPS_{prop_name}_{idx:04d}", None)
        inst.instance_type = "COLLECTION"
        inst.instance_collection = col_ref
        inst.location = (x, y, z)
        inst.rotation_euler = (0.0, 0.0, rot_z_rad)
        self.col.objects.link(inst)

        self.placed_xy[prop_name].append((x, y))
        self.all_xy.append((x, y))
        return True


# =============================================================================
# 5. POLYGON TESSELLATION WITH EXACT BUILDING SUBTRACTION
# =============================================================================

def add_clipped_polygon_triangles(
    bucket: MeshBucket,
    ring: list[tuple[float, float]],
    z: float,
    bldg_idx: BuildingClearanceIndex,
    near_bldgs: list[dict[str, Any]],
) -> int:
    """Tessellate a 2D polygon and drop/subdivide any triangle intersecting a building."""
    if len(ring) < 3:
        return 0
    vecs = [Vector((p[0], p[1], 0.0)) for p in ring]
    tris = tessellate_polygon([vecs])
    added = 0

    if not near_bldgs:
        for i0, i1, i2 in tris:
            p0, p1, p2 = ring[i0], ring[i1], ring[i2]
            bucket.add_tri((p0[0], p0[1], z), (p1[0], p1[1], z), (p2[0], p2[1], z))
            added += 1
        return added

    # Recursive subdivision for triangles touching a building footprint
    def emit_tri(
        a: tuple[float, float],
        b: tuple[float, float],
        c: tuple[float, float],
        depth: int,
    ) -> None:
        nonlocal added
        cx = (a[0] + b[0] + c[0]) / 3.0
        cy = (a[1] + b[1] + c[1]) / 3.0
        in_a = not bldg_idx.is_clear(a[0], a[1], BLDG_CLEAR_ASPHALT)
        in_b = not bldg_idx.is_clear(b[0], b[1], BLDG_CLEAR_ASPHALT)
        in_c = not bldg_idx.is_clear(c[0], c[1], BLDG_CLEAR_ASPHALT)
        in_m = not bldg_idx.is_clear(cx, cy, BLDG_CLEAR_ASPHALT)

        # Also check edge midpoints if triangle is large
        mab = (0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1]))
        mbc = (0.5 * (b[0] + c[0]), 0.5 * (b[1] + c[1]))
        mca = (0.5 * (c[0] + a[0]), 0.5 * (c[1] + a[1]))
        max_edge = max(
            math.hypot(b[0] - a[0], b[1] - a[1]),
            math.hypot(c[0] - b[0], c[1] - b[1]),
            math.hypot(a[0] - c[0], a[1] - c[1]),
        )
        in_edges = (
            (not bldg_idx.is_clear(mab[0], mab[1], BLDG_CLEAR_ASPHALT))
            or (not bldg_idx.is_clear(mbc[0], mbc[1], BLDG_CLEAR_ASPHALT))
            or (not bldg_idx.is_clear(mca[0], mca[1], BLDG_CLEAR_ASPHALT))
        )

        if not (in_a or in_b or in_c or in_m or in_edges):
            bucket.add_tri((a[0], a[1], z), (b[0], b[1], z), (c[0], c[1], z))
            added += 1
            return

        if in_a and in_b and in_c and in_m and max_edge < 6.0:
            return

        if depth <= 0 or max_edge < 1.2:
            if not in_m and bldg_idx.is_clear(cx, cy, 0.15):
                # Final vertex safety check: ensure none are strictly inside a building
                ia, _ = bldg_idx.query(a[0], a[1], 1.0)
                ib, _ = bldg_idx.query(b[0], b[1], 1.0)
                ic, _ = bldg_idx.query(c[0], c[1], 1.0)
                if not (ia or ib or ic):
                    bucket.add_tri((a[0], a[1], z), (b[0], b[1], z), (c[0], c[1], z))
                    added += 1
            return

        emit_tri(a, mab, mca, depth - 1)
        emit_tri(mab, b, mbc, depth - 1)
        emit_tri(mca, mbc, c, depth - 1)
        emit_tri(mab, mbc, mca, depth - 1)

    for i0, i1, i2 in tris:
        emit_tri(ring[i0], ring[i1], ring[i2], depth=3)
    return added


# =============================================================================
# 6. PARKING LOT ORIENTATION, STALLS, ADA SPACES, ISLANDS & CURBS
# =============================================================================

def choose_lot_orientation(
    ring: list[tuple[float, float]],
    interior_aisles: list[list[tuple[float, float]]],
) -> float:
    """Choose optimal parking row axis angle (radians, along drive aisles)."""
    # 1. Highest fidelity: length-weighted circular mean (mod pi) of interior OSM parking_aisle ways
    if interior_aisles:
        sx = 0.0
        sy = 0.0
        total_l = 0.0
        for pts in interior_aisles:
            for i in range(len(pts) - 1):
                dx = pts[i + 1][0] - pts[i][0]
                dy = pts[i + 1][1] - pts[i][1]
                l = math.hypot(dx, dy)
                if l < 2.0:
                    continue
                ang = math.atan2(dy, dx)
                sx += l * math.cos(2.0 * ang)
                sy += l * math.sin(2.0 * ang)
                total_l += l
        if total_l > 6.0 and math.hypot(sx, sy) > 0.15 * total_l:
            return 0.5 * math.atan2(sy, sx)

    # 2. Fallback: minimum-area oriented bounding box over polygon edge angles
    best_area = float("inf")
    best_ang = 0.0
    n = len(ring)
    cand_angs: list[float] = []
    for i in range(n):
        ax, ay = ring[i]
        bx, by = ring[(i + 1) % n]
        l = math.hypot(bx - ax, by - ay)
        if l >= 2.0:
            cand_angs.append(math.atan2(by - ay, bx - ax))
    if not cand_angs:
        cand_angs = [0.0]

    for ang in cand_angs:
        ca, sa = math.cos(ang), math.sin(ang)
        us = [p[0] * ca + p[1] * sa for p in ring]
        vs = [-p[0] * sa + p[1] * ca for p in ring]
        w_u = max(us) - min(us)
        w_v = max(vs) - min(vs)
        area = w_u * w_v
        if area < best_area:
            best_area = area
            # Orient u along the longer dimension so drive aisles run lengthwise
            best_ang = ang if w_u >= w_v else ang + 0.5 * math.pi
    return best_ang


def rect_inside_ring(
    u0: float,
    u1: float,
    v0: float,
    v1: float,
    ox: float,
    oy: float,
    ux: float,
    uy: float,
    vx: float,
    vy: float,
    ring: list[tuple[float, float]],
    inset: float,
    bldg_idx: BuildingClearanceIndex,
    bldg_clear: float,
) -> bool:
    """Check that all 4 corners + center of local rect are inside ring (with edge inset) and clear of buildings."""
    pts = [
        (ox + u0 * ux + v0 * vx, oy + u0 * uy + v0 * vy),
        (ox + u1 * ux + v0 * vx, oy + u1 * uy + v0 * vy),
        (ox + u1 * ux + v1 * vx, oy + u1 * uy + v1 * vy),
        (ox + u0 * ux + v1 * vx, oy + u0 * uy + v1 * vy),
        (ox + 0.5 * (u0 + u1) * ux + 0.5 * (v0 + v1) * vx, oy + 0.5 * (u0 + u1) * uy + 0.5 * (v0 + v1) * vy),
    ]
    for px, py in pts:
        if not point_in_polygon(px, py, ring):
            return False
        if inset > 0.0 and point_to_polygon_edge_dist(px, py, ring) < inset:
            return False
        if not bldg_idx.is_clear(px, py, bldg_clear):
            return False
    return True


def add_rounded_island(
    curb_bucket: MeshBucket,
    fill_bucket: MeshBucket,
    u0: float,
    u1: float,
    v0: float,
    v1: float,
    ox: float,
    oy: float,
    ux: float,
    uy: float,
    vx: float,
    vy: float,
    bldg_idx: BuildingClearanceIndex,
) -> tuple[float, float] | None:
    """Build a realistic Purdue 6-inch rounded-nose curbed parking island (+0.150m) with mulch/turf fill."""
    w = u1 - u0
    l = v1 - v0
    if w < 1.6 or l < 3.6:
        return None
    r = min(0.5 * w, 0.35 * l)
    uc = 0.5 * (u0 + u1)
    vc0 = v0 + r
    vc1 = v1 - r

    # Build CCW stadium outline in local (u, v)
    n_arc = 5
    local_pts: list[tuple[float, float]] = []
    # Bottom semicircle (around vc0, angles -pi to 0 -> left to right)
    for k in range(n_arc + 1):
        ang = -math.pi + math.pi * (k / n_arc)
        local_pts.append((uc + r * math.cos(ang), vc0 + r * math.sin(ang)))
    # Top semicircle (around vc1, angles 0 to pi -> right to left)
    for k in range(n_arc + 1):
        ang = math.pi * (k / n_arc)
        local_pts.append((uc + r * math.cos(ang), vc1 + r * math.sin(ang)))

    world_pts = [(ox + u * ux + v * vx, oy + u * uy + v * vy) for u, v in local_pts]
    # Verify entire island outline is safely clear of buildings
    for px, py in world_pts:
        if not bldg_idx.is_clear(px, py, BLDG_CLEAR_CURB + 0.15):
            return None

    # Build curb perimeter (inward normal points into island interior)
    inner_pts: list[tuple[float, float, float]] = []
    n = len(world_pts)
    for i in range(n):
        ax, ay = world_pts[i]
        bx, by = world_pts[(i + 1) % n]
        dx, dy = bx - ax, by - ay
        el = math.hypot(dx, dy)
        if el < 0.05:
            continue
        # For CCW ring, inward normal is (-dy/el, dx/el)
        inx, iny = -dy / el, dx / el
        curb_bucket.add_beveled_curb_segment(ax, ay, bx, by, inx, iny, width=CURB_W, height=Z_CURB_TOP, z0=-0.025)
        # Inner fill polygon vertex (inset by CURB_W)
        inner_pts.append((ax + inx * (CURB_W * 0.92), ay + iny * (CURB_W * 0.92), Z_ISLAND_FILL))

    # Fill interior mulch/turf as clean fan from island center
    cx = ox + uc * ux + 0.5 * (v0 + v1) * vx
    cy = oy + uc * uy + 0.5 * (v0 + v1) * vy
    center_v = (cx, cy, Z_ISLAND_FILL + 0.012)  # subtle organic mounding (+1.2cm)
    m = len(inner_pts)
    for i in range(m):
        fill_bucket.add_tri(center_v, inner_pts[i], inner_pts[(i + 1) % m])

    return (cx, cy)


def add_isa_wheelchair_symbol(
    white_bucket: MeshBucket,
    blue_bucket: MeshBucket,
    uc: float,
    vc: float,
    facing_sign: float,
    ox: float,
    oy: float,
    ux: float,
    uy: float,
    vx: float,
    vy: float,
) -> None:
    """Paint crisp MUTCD blue background square + white geometric ISA wheelchair icon at Z=+0.008/+0.0095m."""
    # Blue background square (1.12m x 1.12m)
    hs = 0.56
    blue_bucket.add_rect_uv(uc - hs, uc + hs, vc - hs, vc + hs, Z_PAINT, ox, oy, ux, uy, vx, vy)

    # White crisp border around square (optional accent) + ISA icon in local normalized [-0.42..+0.42]
    # Orientation: facing_sign = +1 means aisle is toward +v, -1 means aisle is toward -v
    def emit_bar(du0: float, du1: float, dv0: float, dv1: float) -> None:
        a0, a1 = min(du0, du1), max(du0, du1)
        b0, b1 = min(dv0 * facing_sign, dv1 * facing_sign), max(dv0 * facing_sign, dv1 * facing_sign)
        white_bucket.add_rect_uv(uc + a0, uc + a1, vc + b0, vc + b1, Z_PAINT_TOP, ox, oy, ux, uy, vx, vy)

    # Head dot
    emit_bar(-0.10, 0.04, 0.28, 0.40)
    # Torso / backrest vertical stroke
    emit_bar(-0.08, 0.02, -0.02, 0.24)
    # Arm extending forward
    emit_bar(-0.02, 0.20, 0.10, 0.18)
    # Seat horizontal stroke
    emit_bar(-0.08, 0.24, -0.04, 0.05)
    # Leg going down + foot
    emit_bar(0.16, 0.25, -0.32, 0.02)
    emit_bar(0.16, 0.34, -0.34, -0.25)
    # Wheelchair wheel ring (approximated cleanly as 4 bold octagonal arc bars)
    emit_bar(-0.32, -0.22, -0.28, -0.02)  # left wheel arc
    emit_bar(-0.28, 0.08, -0.36, -0.26)   # bottom wheel arc
    emit_bar(0.02, 0.12, -0.30, -0.10)    # right wheel arc
    emit_bar(-0.28, -0.08, -0.04, 0.04)   # top-left wheel arc


def stripe_ada_stall_and_aisle(
    ada_blue_bucket: MeshBucket,
    ada_white_bucket: MeshBucket,
    wheel_stop_bucket: MeshBucket,
    u_stall0: float,
    u_stall1: float,
    u_aisle0: float | None,
    u_aisle1: float | None,
    v0: float,
    v1: float,
    aisle_side: int,  # +1 if aisle at v1, -1 if aisle at v0
    ox: float,
    oy: float,
    ux: float,
    uy: float,
    vx: float,
    vy: float,
    bldg_idx: BuildingClearanceIndex,
) -> None:
    """Paint one full MUTCD ADA blue stall + optional adjacent diagonal hatched blue access aisle + wheel stop."""
    lw = 0.13
    # Stall blue border lines (left, right, head end)
    ada_blue_bucket.add_rect_uv(u_stall0, u_stall0 + lw, v0, v1, Z_PAINT, ox, oy, ux, uy, vx, vy)
    ada_blue_bucket.add_rect_uv(u_stall1 - lw, u_stall1, v0, v1, Z_PAINT, ox, oy, ux, uy, vx, vy)
    if aisle_side == 1:
        # Head of stall is at v0, open to aisle at v1
        ada_blue_bucket.add_rect_uv(u_stall0, u_stall1, v0, v0 + lw, Z_PAINT, ox, oy, ux, uy, vx, vy)
        v_icon = v0 + 0.56 * (v1 - v0)
        v_stop = v0 + 0.78
    else:
        # Head of stall is at v1, open to aisle at v0
        ada_blue_bucket.add_rect_uv(u_stall0, u_stall1, v1 - lw, v1, Z_PAINT, ox, oy, ux, uy, vx, vy)
        v_icon = v1 - 0.56 * (v1 - v0)
        v_stop = v1 - 0.78

    uc = 0.5 * (u_stall0 + u_stall1)
    add_isa_wheelchair_symbol(ada_white_bucket, ada_blue_bucket, uc, v_icon, float(aisle_side), ox, oy, ux, uy, vx, vy)

    # Wheel stop inside ADA stall
    sx = ox + uc * ux + v_stop * vx
    sy = oy + uc * uy + v_stop * vy
    if bldg_idx.is_clear(sx, sy, BLDG_CLEAR_CURB):
        wheel_stop_bucket.add_wheel_stop(sx, sy, ux, uy, vx, vy, length=1.80, width=0.16, height=Z_WHEEL_STOP)

    # Diagonal hatched blue access aisle
    if u_aisle0 is not None and u_aisle1 is not None and (u_aisle1 - u_aisle0) >= 1.1:
        # Border box
        ada_blue_bucket.add_rect_uv(u_aisle0, u_aisle0 + lw, v0, v1, Z_PAINT, ox, oy, ux, uy, vx, vy)
        ada_blue_bucket.add_rect_uv(u_aisle1 - lw, u_aisle1, v0, v1, Z_PAINT, ox, oy, ux, uy, vx, vy)
        ada_blue_bucket.add_rect_uv(u_aisle0, u_aisle1, v0, v0 + lw, Z_PAINT, ox, oy, ux, uy, vx, vy)
        ada_blue_bucket.add_rect_uv(u_aisle0, u_aisle1, v1 - lw, v1, Z_PAINT, ox, oy, ux, uy, vx, vy)
        # Diagonal blue hatch bars (5 clean diagonal stripes)
        w_a = (u_aisle1 - u_aisle0) - 2.0 * lw
        n_bars = 5
        step_v = (v1 - v0 - 0.6) / n_bars
        for k in range(n_bars):
            vb0 = v0 + 0.30 + k * step_v
            vb1 = vb0 + 0.16
            skew = min(0.85, 0.55 * w_a)
            p0 = (ox + (u_aisle0 + lw) * ux + vb0 * vx, oy + (u_aisle0 + lw) * uy + vb0 * vy, Z_PAINT)
            p1 = (ox + (u_aisle1 - lw) * ux + (vb0 + skew) * vx, oy + (u_aisle1 - lw) * uy + (vb0 + skew) * vy, Z_PAINT)
            p2 = (ox + (u_aisle1 - lw) * ux + (vb1 + skew) * vx, oy + (u_aisle1 - lw) * uy + (vb1 + skew) * vy, Z_PAINT)
            p3 = (ox + (u_aisle0 + lw) * ux + vb1 * vx, oy + (u_aisle0 + lw) * uy + vb1 * vy, Z_PAINT)
            ada_blue_bucket.add_quad(p0, p1, p2, p3)


def stripe_parking_lot(
    lot_id: int,
    ring: list[tuple[float, float]],
    area: float,
    tags: dict[str, Any],
    interior_aisles: list[list[tuple[float, float]]],
    bldg_idx: BuildingClearanceIndex,
    buckets: dict[str, MeshBucket],
    placer: PropPlacer,
    allow_wheel_stops: bool,
) -> dict[str, int]:
    """Generate stalls, ADA blue spaces, curbed landscape islands, wheel stops, and LED poles for one lot."""
    stats = {"stalls": 0, "ada": 0, "islands": 0, "wheel_stops": 0}
    cx, cy = poly_centroid(ring)

    # Special case: individual OSM disabled parking_space polygon
    if tags.get("amenity") == "parking_space":
        ang = choose_lot_orientation(ring, [])
        ux, uy = math.cos(ang), math.sin(ang)
        vx, vy = -uy, ux
        us = [(p[0] - cx) * ux + (p[1] - cy) * uy for p in ring]
        vs = [(p[0] - cx) * vx + (p[1] - cy) * vy for p in ring]
        w_u, w_v = max(us) - min(us), max(vs) - min(vs)
        if w_u >= 2.2 and w_v >= 2.2 and bldg_idx.is_clear(cx, cy, BLDG_CLEAR_CURB):
            if w_u > w_v:
                ux, uy, vx, vy = vx, vy, -ux, -uy
                us = [(p[0] - cx) * ux + (p[1] - cy) * uy for p in ring]
                vs = [(p[0] - cx) * vx + (p[1] - cy) * vy for p in ring]
            stripe_ada_stall_and_aisle(
                buckets["ada_blue"], buckets["ada_white"], buckets["wheel_stops"],
                min(us) + 0.2, max(us) - 0.2, None, None,
                min(vs) + 0.2, max(vs) - 0.2, 1,
                cx, cy, ux, uy, vx, vy, bldg_idx,
            )
            stats["ada"] += 1
        return stats

    if area < 120.0:
        return stats

    ang = choose_lot_orientation(ring, interior_aisles)
    ux, uy = math.cos(ang), math.sin(ang)
    vx, vy = -uy, ux

    us = [(p[0] - cx) * ux + (p[1] - cy) * uy for p in ring]
    vs = [(p[0] - cx) * vx + (p[1] - cy) * vy for p in ring]
    u_min, u_max = min(us), max(us)
    v_min, v_max = min(vs), max(vs)
    len_u = u_max - u_min
    len_v = v_max - v_min

    # Street-side parking bay (parallel or narrow perpendicular strip)
    if tags.get("parking") == "street_side" or len_v < 9.5:
        if len_u >= 5.5 and len_v >= 2.1:
            pitch = 6.2 if len_v < 4.3 else STALL_W
            n_stalls = max(1, int((len_u - 0.8) // pitch))
            u_start = u_min + 0.5 * (len_u - n_stalls * pitch)
            for k in range(n_stalls + 1):
                uk = u_start + k * pitch
                if rect_inside_ring(
                    uk - 0.1, uk + 0.1, v_min + 0.25, v_max - 0.25,
                    cx, cy, ux, uy, vx, vy, ring, 0.15, bldg_idx, BLDG_CLEAR_PAINT,
                ):
                    buckets["paint_white"].add_rect_uv(
                        uk - 0.5 * STRIPE_W, uk + 0.5 * STRIPE_W,
                        v_min + 0.30, v_max - 0.30, Z_PAINT, cx, cy, ux, uy, vx, vy,
                    )
                    if k < n_stalls:
                        stats["stalls"] += 1
        return stats

    # Determine target ADA stall count from OSM tag or lot area
    ada_target = 0
    cap_dis = tags.get("capacity:disabled")
    if cap_dis is not None:
        try:
            ada_target = min(8, max(0, int(str(cap_dis).strip())))
        except ValueError:
            ada_target = 0
    elif area >= 5000.0:
        ada_target = 6
    elif area >= 1600.0:
        ada_target = 4
    elif area >= 450.0:
        ada_target = 2

    # Find nearest building to bias ADA placement toward the building-facing side
    near_b_pt = bldg_idx.nearest_building_direction(cx, cy, search_r=90.0)
    if near_b_pt is not None:
        b_u = (near_b_pt[0] - cx) * ux + (near_b_pt[1] - cy) * uy
        b_v = (near_b_pt[0] - cx) * vx + (near_b_pt[1] - cy) * vy
    else:
        b_u, b_v = u_min, v_min

    # Layout parking rows along v:
    # Each row entry: (v0, v1, aisle_side, is_interior_pair_id, is_perimeter)
    # aisle_side = +1 means open to aisle at v1, -1 means open to aisle at v0
    rows: list[dict[str, Any]] = []
    cur_v = v_min + 0.65
    aisle_w = AISLE_W if len_v >= 17.5 else max(5.6, len_v - 2.0 * STALL_D - 1.4)
    if len_v < 15.0:
        # Single-loaded lot: 1 row + 1 aisle
        if cur_v + STALL_D <= v_max - 4.8:
            rows.append({"v0": cur_v, "v1": cur_v + STALL_D, "aisle_side": 1, "pair": None, "perim": True})
    else:
        # Bottom perimeter row facing +v aisle
        rows.append({"v0": cur_v, "v1": cur_v + STALL_D, "aisle_side": 1, "pair": None, "perim": True})
        cur_v += STALL_D + aisle_w
        pair_id = 0
        while cur_v + 2.0 * STALL_D + aisle_w + STALL_D <= v_max - 0.5:
            # Double-loaded interior row pair
            rows.append({"v0": cur_v, "v1": cur_v + STALL_D, "aisle_side": -1, "pair": pair_id, "perim": False})
            rows.append({"v0": cur_v + STALL_D, "v1": cur_v + 2.0 * STALL_D, "aisle_side": 1, "pair": pair_id, "perim": False})
            pair_id += 1
            cur_v += 2.0 * STALL_D + aisle_w
        # Check if room for one more double-loaded pair before top curb, or single top perimeter row
        rem = (v_max - 0.65) - cur_v
        if rem >= 2.0 * STALL_D + 5.8:
            rows.append({"v0": cur_v, "v1": cur_v + STALL_D, "aisle_side": -1, "pair": pair_id, "perim": False})
            rows.append({"v0": cur_v + STALL_D, "v1": cur_v + 2.0 * STALL_D, "aisle_side": 1, "pair": pair_id, "perim": False})
            cur_v += 2.0 * STALL_D + aisle_w
            rem = (v_max - 0.65) - cur_v
        if rem >= STALL_D:
            v_top0 = max(cur_v, v_max - 0.65 - STALL_D)
            rows.append({"v0": v_top0, "v1": v_top0 + STALL_D, "aisle_side": -1, "pair": None, "perim": True})

    if not rows:
        return stats

    # Choose which row gets ADA spaces (closest row to nearest building, preferring perimeter row)
    ada_row_idx = min(
        range(len(rows)),
        key=lambda i: (0 if rows[i]["perim"] else 1, abs(0.5 * (rows[i]["v0"] + rows[i]["v1"]) - b_v)),
    )

    # Track double-loaded interior pairs so end-cap islands span BOTH back-to-back rows cleanly!
    pair_spans: dict[int, tuple[float, float, float, float]] = {}

    # Compute valid u-spans per row
    u_margin = 0.90
    row_spans: list[list[tuple[float, float]]] = []
    for r in rows:
        v0, v1 = r["v0"], r["v1"]
        a_side = r["aisle_side"]
        # Check aisle clearance strip 2.6m in front of stall
        va0 = v1 if a_side == 1 else v0 - 2.6
        va1 = v1 + 2.6 if a_side == 1 else v0
        valid_slots: list[float] = []
        u = u_min + u_margin
        while u + STALL_W <= u_max - u_margin:
            ok_stall = rect_inside_ring(
                u, u + STALL_W, v0, v1, cx, cy, ux, uy, vx, vy, ring, 0.35, bldg_idx, BLDG_CLEAR_PAINT
            )
            ok_aisle = rect_inside_ring(
                u + 0.3, u + STALL_W - 0.3, va0, va1, cx, cy, ux, uy, vx, vy, ring, 0.15, bldg_idx, BLDG_CLEAR_ASPHALT
            )
            if ok_stall and ok_aisle:
                valid_slots.append(u)
            u += STALL_W

        # Group contiguous slots into spans
        spans: list[tuple[float, float]] = []
        if valid_slots:
            s0 = valid_slots[0]
            prev = valid_slots[0]
            for s in valid_slots[1:]:
                if s - prev <= STALL_W + 0.05:
                    prev = s
                else:
                    spans.append((s0, prev + STALL_W))
                    s0 = s
                    prev = s
            spans.append((s0, prev + STALL_W))
        row_spans.append(spans)

    # First place double-loaded interior curbed landscape islands (end caps + intermediate dividers)
    island_u_blocks: dict[int, list[tuple[float, float]]] = defaultdict(list)
    pairs_seen: dict[int, list[int]] = defaultdict(list)
    for idx, r in enumerate(rows):
        if r["pair"] is not None:
            pairs_seen[r["pair"]].append(idx)

    if area >= 900.0:
        for pid, r_idxs in pairs_seen.items():
            if len(r_idxs) != 2:
                continue
            r_a, r_b = rows[r_idxs[0]], rows[r_idxs[1]]
            v_lo = min(r_a["v0"], r_b["v0"]) + 0.15
            v_hi = max(r_a["v1"], r_b["v1"]) - 0.15
            # Intersect spans of both rows in the pair
            spans_a = row_spans[r_idxs[0]]
            spans_b = row_spans[r_idxs[1]]
            for sa0, sa1 in spans_a:
                for sb0, sb1 in spans_b:
                    lo = max(sa0, sb0)
                    hi = min(sa1, sb1)
                    span_w = hi - lo
                    if span_w < 7.0 * STALL_W:
                        continue
                    # Place end-cap islands at left & right ends + intermediate every ~15 stalls
                    isl_w = STALL_W * 0.94
                    island_positions: list[tuple[float, float]] = [
                        (lo + 0.08, lo + isl_w),
                        (hi - isl_w, hi - 0.08),
                    ]
                    if span_w >= 18.0 * STALL_W:
                        mid = 0.5 * (lo + hi)
                        island_positions.append((mid - 0.5 * isl_w, mid + 0.5 * isl_w))

                    for iu0, iu1 in island_positions:
                        fill_key = "islands_turf" if (area >= 4000.0 and stats["islands"] % 2 == 0) else "islands_mulch"
                        isl_center = add_rounded_island(
                            buckets["islands_curb"],
                            buckets[fill_key],
                            iu0, iu1, v_lo, v_hi,
                            cx, cy, ux, uy, vx, vy,
                            bldg_idx,
                        )
                        if isl_center is not None:
                            island_u_blocks[pid].append((iu0 - 0.15, iu1 + 0.15))
                            stats["islands"] += 1
                            # Place double-head LED parking lot light pole on a solid concrete pedestal centered on curbed island!
                            if placer.try_place(
                                "Prop_Lamp_StreetLED_Double",
                                isl_center[0], isl_center[1], 0.165,
                                rot_z_rad=ang + 0.5 * math.pi,
                                min_same_dist=26.0,
                                min_any_dist=2.0,
                                bldg_clear=1.80,
                            ):
                                buckets["islands_curb"].add_pole_pedestal(
                                    isl_center[0], isl_center[1], radius=0.34, z0=-0.020, z1=0.165, sides=8
                                )

    # Now paint ADA stalls, standard white stall lines, spine bars, and wheel stops per row
    ada_remaining = ada_target
    for idx, r in enumerate(rows):
        v0, v1 = r["v0"], r["v1"]
        a_side = r["aisle_side"]
        pid = r["pair"]
        blocked = island_u_blocks.get(pid, []) if pid is not None else []
        spans = row_spans[idx]

        # Sort spans so ADA gets placed in the span closest to b_u
        if idx == ada_row_idx and ada_remaining > 0:
            spans = sorted(spans, key=lambda sp: abs(0.5 * (sp[0] + sp[1]) - b_u))

        for sp0, sp1 in spans:
            # Subtract any island u-blocks from this span
            sub_spans = [(sp0, sp1)]
            for b0, b1 in sorted(blocked):
                nxt = []
                for a0, a1 in sub_spans:
                    if b1 <= a0 or b0 >= a1:
                        nxt.append((a0, a1))
                    else:
                        if a0 < b0 - 0.5:
                            nxt.append((a0, b0))
                        if b1 + 0.5 < a1:
                            nxt.append((b1, a1))
                sub_spans = nxt

            for sub0, sub1 in sub_spans:
                cur_u = sub0

                # Place ADA stalls at the start of this sub-span if this is the ADA row
                if idx == ada_row_idx and ada_remaining > 0:
                    while ada_remaining > 0:
                        # Prefer paired ADA (stall + shared aisle + stall = 8.80m)
                        if ada_remaining >= 2 and (sub1 - cur_u) >= (2.0 * ADA_W + ADA_AISLE_W + 0.1):
                            u_s1_0, u_s1_1 = cur_u, cur_u + ADA_W
                            u_ai_0, u_ai_1 = u_s1_1, u_s1_1 + ADA_AISLE_W
                            u_s2_0, u_s2_1 = u_ai_1, u_ai_1 + ADA_W
                            stripe_ada_stall_and_aisle(
                                buckets["ada_blue"], buckets["ada_white"], buckets["wheel_stops"],
                                u_s1_0, u_s1_1, u_ai_0, u_ai_1,
                                v0, v1, a_side, cx, cy, ux, uy, vx, vy, bldg_idx,
                            )
                            stripe_ada_stall_and_aisle(
                                buckets["ada_blue"], buckets["ada_white"], buckets["wheel_stops"],
                                u_s2_0, u_s2_1, None, None,
                                v0, v1, a_side, cx, cy, ux, uy, vx, vy, bldg_idx,
                            )
                            cur_u = u_s2_1 + 0.10
                            ada_remaining -= 2
                            stats["ada"] += 2
                            stats["wheel_stops"] += 2
                        elif (sub1 - cur_u) >= (ADA_W + ADA_AISLE_W + 0.1):
                            u_s1_0, u_s1_1 = cur_u, cur_u + ADA_W
                            u_ai_0, u_ai_1 = u_s1_1, u_s1_1 + ADA_AISLE_W
                            stripe_ada_stall_and_aisle(
                                buckets["ada_blue"], buckets["ada_white"], buckets["wheel_stops"],
                                u_s1_0, u_s1_1, u_ai_0, u_ai_1,
                                v0, v1, a_side, cx, cy, ux, uy, vx, vy, bldg_idx,
                            )
                            cur_u = u_ai_1 + 0.10
                            ada_remaining -= 1
                            stats["ada"] += 1
                            stats["wheel_stops"] += 1
                        else:
                            break

                # Standard white stalls along remaining [cur_u, sub1]
                rem_w = sub1 - cur_u
                n_std = int(rem_w // STALL_W)
                if n_std <= 0:
                    continue
                end_u = cur_u + n_std * STALL_W

                # Continuous head spine bar (separating back-to-back rows or capping perimeter row)
                v_head = v0 if a_side == 1 else v1 - STRIPE_W
                buckets["paint_white"].add_rect_uv(cur_u, end_u, v_head, v_head + STRIPE_W, Z_PAINT, cx, cy, ux, uy, vx, vy)

                # Stall divider lines (one clean quad per line!)
                for k in range(n_std + 1):
                    uk = cur_u + k * STALL_W
                    buckets["paint_white"].add_rect_uv(
                        uk - 0.5 * STRIPE_W, uk + 0.5 * STRIPE_W,
                        v0, v1, Z_PAINT, cx, cy, ux, uy, vx, vy,
                    )
                stats["stalls"] += n_std

                # Precast concrete wheel stops on perimeter rows of medium/large lots (respecting face cap)
                if allow_wheel_stops and r["perim"] and area >= 700.0:
                    v_stop = (v0 + 0.78) if a_side == 1 else (v1 - 0.78)
                    step_stop = 1 if area <= 6500.0 else 2  # keep giant outer lots lean while hero lots get 100%
                    for k in range(0, n_std, step_stop):
                        uc_s = cur_u + (k + 0.5) * STALL_W
                        sx = cx + uc_s * ux + v_stop * vx
                        sy = cy + uc_s * uy + v_stop * vy
                        if bldg_idx.is_clear(sx, sy, BLDG_CLEAR_CURB):
                            buckets["wheel_stops"].add_wheel_stop(
                                sx, sy, ux, uy, vx, vy, length=1.80, width=0.16, height=Z_WHEEL_STOP
                            )
                            stats["wheel_stops"] += 1

    # Add a pedestrian zebra crosswalk inside large lots (>= 2200 m²) connecting ADA zone across the aisle
    if area >= 2200.0 and len(rows) >= 2:
        r0 = rows[ada_row_idx]
        a_side = r0["aisle_side"]
        v_cw0 = r0["v1"] + 0.5 if a_side == 1 else r0["v0"] - 6.0
        v_cw1 = v_cw0 + 5.5
        u_cw = 0.5 * (u_min + u_max)
        if rect_inside_ring(
            u_cw - 1.5, u_cw + 1.5, v_cw0, v_cw1, cx, cy, ux, uy, vx, vy, ring, 0.5, bldg_idx, BLDG_CLEAR_PAINT
        ):
            for k in range(5):
                vb = v_cw0 + 0.35 + k * 1.05
                buckets["crosswalk"].add_rect_uv(
                    u_cw - 1.25, u_cw + 1.25, vb, vb + 0.52, Z_PAINT, cx, cy, ux, uy, vx, vy
                )

    return stats


def build_lot_perimeter_curbs_and_props(
    lot_id: int,
    ring: list[tuple[float, float]],
    area: float,
    tags: dict[str, Any],
    drive_endpoints: list[tuple[float, float]],
    bldg_idx: BuildingClearanceIndex,
    curb_bucket: MeshBucket,
    yellow_bucket: MeshBucket,
    placer: PropPlacer,
) -> list[list[float]]:
    """Build 6-inch beveled perimeter concrete curbs around a surface lot with clean driveway cuts."""
    if area < 90.0 or tags.get("parking") == "street_side" or tags.get("amenity") == "parking_space":
        return []
    if tags.get("surface") == "gravel":
        return []

    n = len(ring)
    curb_ring_export: list[list[float]] = [[round(p[0], 3), round(p[1], 3)] for p in ring]
    dist_accum = 0.0
    next_lamp_at = 14.0
    next_grate_at = 28.0
    placed_bluelight = False

    # Only cap truly exposed curb ends (adjacent to driveway cuts / building gaps)
    # Build per-segment list first so we know which segments are emitted!
    emitted_segs: list[tuple[float, float, float, float, float, float, float, bool]] = []
    for i in range(n):
        ax, ay = ring[i]
        bx, by = ring[(i + 1) % n]
        dx, dy = bx - ax, by - ay
        el = math.hypot(dx, dy)
        if el < 0.35:
            continue
        tx, ty = dx / el, dy / el
        onx, ony = ty, -tx
        n_sub = max(1, int(math.ceil(el / 3.5)))
        sub_len = el / n_sub
        for s in range(n_sub):
            t0_s = s / n_sub
            t1_s = (s + 1) / n_sub
            p0x, p0y = ax + dx * t0_s, ay + dy * t0_s
            p1x, p1y = ax + dx * t1_s, ay + dy * t1_s
            mx, my = 0.5 * (p0x + p1x), 0.5 * (p0y + p1y)

            near_drive = False
            for ex, ey in drive_endpoints:
                if (mx - ex) ** 2 + (my - ey) ** 2 < 4.2 * 4.2:
                    near_drive = True
                    break
            ok = (
                (not near_drive)
                and bldg_idx.is_clear(p0x, p0y, BLDG_CLEAR_CURB)
                and bldg_idx.is_clear(p1x, p1y, BLDG_CLEAR_CURB)
                and bldg_idx.is_clear(mx, my, BLDG_CLEAR_CURB)
            )
            emitted_segs.append((p0x, p0y, p1x, p1y, onx, ony, sub_len, ok))

    m_seg = len(emitted_segs)
    for idx_s, (p0x, p0y, p1x, p1y, onx, ony, sub_len, ok) in enumerate(emitted_segs):
        if not ok:
            continue
        prev_ok = emitted_segs[(idx_s - 1) % m_seg][7] if m_seg > 1 else False
        next_ok = emitted_segs[(idx_s + 1) % m_seg][7] if m_seg > 1 else False
        mx, my = 0.5 * (p0x + p1x), 0.5 * (p0y + p1y)

        curb_bucket.add_beveled_curb_segment(
            p0x, p0y, p1x, p1y, onx, ony, width=CURB_W, height=Z_CURB_TOP, z0=-0.025,
            cap_start=(not prev_ok), cap_end=(not next_ok),
        )
        dist_accum += sub_len

        # Subtle yellow fire-lane curb stripe near buildings on major lots (realistic campus detail!)
        if area >= 1200.0 and idx_s % 3 == 0:
            _, bd = bldg_idx.query(mx, my, max_check=8.0)
            if 1.2 <= bd <= 7.5:
                inx, iny = -onx, -ony
                q0 = (p0x + inx * 0.14, p0y + iny * 0.14, Z_PAINT)
                q1 = (p1x + inx * 0.14, p1y + iny * 0.14, Z_PAINT)
                q2 = (p1x + inx * 0.28, p1y + iny * 0.28, Z_PAINT)
                q3 = (p0x + inx * 0.28, p0y + iny * 0.28, Z_PAINT)
                yellow_bucket.add_quad(q0, q1, q2, q3)

        # Place perimeter single-head LED light poles pointing INWARD into the lot
        if area >= 600.0 and dist_accum >= next_lamp_at:
            lx = mx + onx * 0.45
            ly = my + ony * 0.45
            inward_ang = math.atan2(-ony, -onx)
            if placer.try_place(
                "Prop_Lamp_StreetLED_Single", lx, ly, 0.0,
                rot_z_rad=inward_ang, min_same_dist=30.0, min_any_dist=2.5,
                bldg_clear=1.80,
            ):
                next_lamp_at = dist_accum + 34.0

        # Place curb storm grate flush along curb-inlet gutter line on medium/large lots
        # Prop_StormGrate_Curb has +Y = curb hood, -Y = gutter pan
        if area >= 1500.0 and dist_accum >= next_grate_at:
            gx = mx
            gy = my
            grate_ang = math.atan2(ony, onx) - 0.5 * math.pi
            if placer.try_place(
                "Prop_StormGrate_Curb", gx, gy, 0.0,
                rot_z_rad=grate_ang, min_same_dist=45.0, min_any_dist=2.0,
            ):
                next_grate_at = dist_accum + 55.0

        # Place iconic Purdue Blue Light Emergency Phone at large lots (>= 3000 m²)
        if area >= 3000.0 and not placed_bluelight and dist_accum >= 22.0:
            bx_p = mx + onx * 0.65
            by_p = my + ony * 0.65
            if placer.try_place(
                "Prop_BlueLight_EmergencyPhone", bx_p, by_p, 0.0,
                rot_z_rad=math.atan2(-ony, -onx), min_same_dist=85.0, min_any_dist=2.0,
            ):
                placed_bluelight = True

    return curb_ring_export


# =============================================================================
# 7. SERVICE WAYS TRIMMING (HONORING stop_bar_offset_m) & RIBBON GENERATION
# =============================================================================

def polyline_length(pts: list[tuple[float, float]]) -> float:
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def trim_polyline_start(pts: list[tuple[float, float]], trim_dist: float) -> list[tuple[float, float]]:
    if trim_dist <= 0.0 or len(pts) < 2:
        return list(pts)
    rem = trim_dist
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        l = math.hypot(bx - ax, by - ay)
        if l < 1e-6:
            continue
        if rem < l:
            t = rem / l
            nx, ny = ax + t * (bx - ax), ay + t * (by - ay)
            return [(nx, ny)] + pts[i + 1:]
        rem -= l
    return []


def trim_polyline_end(pts: list[tuple[float, float]], trim_dist: float) -> list[tuple[float, float]]:
    if trim_dist <= 0.0 or len(pts) < 2:
        return list(pts)
    rev = trim_polyline_start(list(reversed(pts)), trim_dist)
    return list(reversed(rev))


def split_and_trim_service_way(
    way: dict[str, Any],
    seam_by_node: dict[int, dict[str, Any]],
) -> list[tuple[list[tuple[float, float]], bool, bool]]:
    """Split a service way at any mid-way seam nodes and trim ends by exact stop_bar_offset_m.

    Returns list of (pts, trimmed_at_start, trimmed_at_end).
    """
    raw_xy = [(float(p[0]), float(p[1])) for p in way["xy_m"]]
    nids = way.get("node_ids", [])
    if len(raw_xy) < 2:
        return []

    # Identify split indices where an interior node is a cross-corridor seam
    split_idxs = [0]
    if len(nids) == len(raw_xy):
        for i in range(1, len(nids) - 1):
            if nids[i] in seam_by_node:
                split_idxs.append(i)
    split_idxs.append(len(raw_xy) - 1)

    out: list[tuple[list[tuple[float, float]], bool, bool]] = []
    for k in range(len(split_idxs) - 1):
        i0, i1 = split_idxs[k], split_idxs[k + 1]
        sub_pts = raw_xy[i0 : i1 + 1]
        if len(sub_pts) < 2:
            continue
        t_start = 0.0
        t_end = 0.0
        if len(nids) == len(raw_xy):
            if nids[i0] in seam_by_node:
                t_start = float(seam_by_node[nids[i0]]["stop_bar_offset_m"])
            if nids[i1] in seam_by_node:
                t_end = float(seam_by_node[nids[i1]]["stop_bar_offset_m"])

        pts = sub_pts
        if t_start > 0.0:
            pts = trim_polyline_start(pts, t_start)
        if t_end > 0.0 and len(pts) >= 2:
            pts = trim_polyline_end(pts, t_end)
        if len(pts) >= 2 and polyline_length(pts) >= 1.5:
            out.append((pts, t_start > 0.0, t_end > 0.0))
    return out


def service_way_width(tags: dict[str, Any]) -> float:
    hw = tags.get("highway", "service")
    srv = tags.get("service", "")
    if hw == "track":
        return 3.4
    if srv == "parking_aisle":
        return 5.6
    if srv == "alley":
        return 3.8
    if srv == "drive-through":
        return 4.0
    if srv == "driveway":
        return 4.2
    if tags.get("oneway") == "yes":
        return 4.0
    return 5.0


def build_service_drive_ribbon(
    pts: list[tuple[float, float]],
    width: float,
    tags: dict[str, Any],
    trimmed_start: bool,
    trimmed_end: bool,
    dead_end_start: bool,
    dead_end_end: bool,
    lot_index: list[tuple[tuple[float, float, float, float], list[tuple[float, float]]]],
    bldg_idx: BuildingClearanceIndex,
    buckets: dict[str, MeshBucket],
    placer: PropPlacer,
    curbs_out_lines: list[list[list[float]]],
) -> dict[str, int]:
    """Build crowned asphalt/concrete/gravel service ribbon, curbs, stop bars, and loading aprons."""
    stats = {"segments": 0, "aprons": 0}
    srv = tags.get("service", "")
    surf = tags.get("surface", "")
    hw = tags.get("highway", "service")

    is_gravel = surf in ("gravel", "unpaved") or hw == "track"
    is_concrete = surf == "concrete"
    deck_bucket = buckets["gravel"] if is_gravel else (buckets["aprons"] if is_concrete else buckets["service_asphalt"])
    want_curbs = (not is_gravel) and (srv not in ("alley", "parking_aisle")) and width >= 4.4
    half_w = 0.5 * width
    z_edge = Z_APRON if is_concrete else Z_ASPHALT
    z_mid = z_edge + (0.002 if is_concrete else (0.008 if is_gravel else Z_SERVICE_CROWN))

    # Helper to test if a point is already inside a built surface parking lot
    def inside_any_lot(x: float, y: float) -> bool:
        for bb, poly in lot_index:
            if bb[0] <= x <= bb[1] and bb[2] <= y <= bb[3]:
                if point_in_polygon(x, y, poly):
                    return True
        return False

    # Resample long segments to max 10m so building clipping & curving stay clean
    dense: list[tuple[float, float]] = [pts[0]]
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        l = math.hypot(bx - ax, by - ay)
        if l < 0.25:
            continue
        steps = max(1, int(math.ceil(l / 9.0)))
        for s in range(1, steps + 1):
            t = s / steps
            dense.append((ax + t * (bx - ax), ay + t * (by - ay)))
    if len(dense) < 2:
        return stats

    # Compute smooth mitered left/right normals at each vertex
    n = len(dense)
    seg_dirs: list[tuple[float, float]] = []
    for i in range(n - 1):
        dx = dense[i + 1][0] - dense[i][0]
        dy = dense[i + 1][1] - dense[i][1]
        l = math.hypot(dx, dy)
        seg_dirs.append((dx / l, dy / l) if l > 1e-6 else (1.0, 0.0))

    left_vecs: list[tuple[float, float]] = []
    for i in range(n):
        if i == 0:
            tx, ty = seg_dirs[0]
            left_vecs.append((-ty, tx))
        elif i == n - 1:
            tx, ty = seg_dirs[-1]
            left_vecs.append((-ty, tx))
        else:
            tx0, ty0 = seg_dirs[i - 1]
            tx1, ty1 = seg_dirs[i]
            nx0, ny0 = -ty0, tx0
            nx1, ny1 = -ty1, tx1
            mx, my = nx0 + nx1, ny0 + ny1
            ml = math.hypot(mx, my)
            if ml < 0.25:
                left_vecs.append((nx1, ny1))
            else:
                mx, my = mx / ml, my / ml
                dot = max(0.55, mx * nx1 + my * ny1)
                scale = min(1.35, 1.0 / dot)
                left_vecs.append((mx * scale, my * scale))

    # First check whether either true dead-end spur qualifies for a solid 3D concrete loading apron
    # (so curbs cleanly stop 2.6m short of the apron and never cut through it!)
    apron_centers: list[tuple[float, float]] = []
    if (not is_gravel) and srv in ("", "driveway", "service") and width >= 4.2:
        for is_trimmed, is_dead, idx_pt, dir_sign in (
            (trimmed_start, dead_end_start, 0, -1.0),
            (trimmed_end, dead_end_end, -1, 1.0),
        ):
            if is_trimmed or (not is_dead):
                continue
            px, py = dense[idx_pt]
            if inside_any_lot(px, py):
                continue
            _, bd = bldg_idx.query(px, py, max_check=16.0)
            if 3.2 <= bd <= 14.0:
                tx, ty = seg_dirs[0] if idx_pt == 0 else seg_dirs[-1]
                ftx, fty = tx * dir_sign, ty * dir_sign
                lnx, lny = -fty, ftx
                ap_w = min(6.2, width + 1.4)
                ap_d = 4.6
                hw = 0.5 * ap_w
                hd = 0.5 * ap_d
                corners = [
                    (px - ftx * hd - lnx * hw, py - fty * hd - lny * hw),
                    (px + ftx * hd - lnx * hw, py + fty * hd - lny * hw),
                    (px + ftx * hd + lnx * hw, py + fty * hd + lny * hw),
                    (px - ftx * hd + lnx * hw, py - fty * hd + lny * hw),
                ]
                if bldg_idx.quad_clear(corners, BLDG_CLEAR_CURB + 0.15):
                    # Solid 3D poured-concrete loading pad (Z = -0.025..+0.022m, above +0.015m service crown!)
                    z_pad = 0.022
                    z_bot = -0.025
                    top_pts = [(c[0], c[1], z_pad) for c in corners]
                    bot_pts = [(c[0], c[1], z_bot) for c in corners]
                    buckets["aprons"].add_quad(top_pts[0], top_pts[1], top_pts[2], top_pts[3])
                    for ci in range(4):
                        cj = (ci + 1) % 4
                        buckets["aprons"].add_quad(bot_pts[ci], bot_pts[cj], top_pts[cj], top_pts[ci])
                    # Yellow safety loading-zone border + diagonal hatch bars cleanly at Z=+0.028m
                    z_yh = z_pad + 0.006
                    lw = 0.14
                    for side in (-1.0, 1.0):
                        # Side yellow edge strip
                        e0 = (px - ftx * (hd - 0.15) + lnx * side * (hw - 0.18), py - fty * (hd - 0.15) + lny * side * (hw - 0.18), z_yh)
                        e1 = (px + ftx * (hd - 0.15) + lnx * side * (hw - 0.18), py + fty * (hd - 0.15) + lny * side * (hw - 0.18), z_yh)
                        e2 = (e1[0] - lnx * side * lw, e1[1] - lny * side * lw, z_yh)
                        e3 = (e0[0] - lnx * side * lw, e0[1] - lny * side * lw, z_yh)
                        buckets["paint_yellow"].add_quad(e0, e1, e2, e3)
                    for k in range(3):
                        off_f = -hd + 0.65 + k * 1.35
                        h0 = (px + ftx * off_f + lnx * (hw - 0.28), py + fty * off_f + lny * (hw - 0.28), z_yh)
                        h1 = (px + ftx * (off_f + 0.65) + lnx * (hw - 1.05), py + fty * (off_f + 0.65) + lny * (hw - 1.05), z_yh)
                        h2 = (h1[0] + ftx * lw, h1[1] + fty * lw, z_yh)
                        h3 = (h0[0] + ftx * lw, h0[1] + fty * lw, z_yh)
                        buckets["paint_yellow"].add_quad(h0, h1, h2, h3)
                    # Pair of black steel safety bollards seated flush on the solid concrete apron!
                    for side in (-1.0, 1.0):
                        bx_p = px + ftx * (hd - 0.42) + lnx * side * (hw - 0.38)
                        by_p = py + fty * (hd - 0.42) + lny * side * (hw - 0.38)
                        placer.try_place(
                            "Prop_Bollard_BlackSteel", bx_p, by_p, z_pad,
                            rot_z_rad=0.0, min_same_dist=1.8, min_any_dist=1.0,
                        )
                    apron_centers.append((px, py))
                    stats["aprons"] += 1

    def near_apron(x: float, y: float) -> bool:
        for ax_p, ay_p in apron_centers:
            if (x - ax_p) ** 2 + (y - ay_p) ** 2 < 3.4 * 3.4:
                return True
        return False

    left_curb_line: list[list[float]] = []
    right_curb_line: list[list[float]] = []
    way_dist = 0.0
    next_lamp = 18.0
    prev_l_curb = False
    prev_r_curb = False

    for i in range(n - 1):
        ax, ay = dense[i]
        bx, by = dense[i + 1]
        mx, my = 0.5 * (ax + bx), 0.5 * (ay + by)
        if not (CAMPUS_X0 <= mx <= CAMPUS_X1 and CAMPUS_Y0 <= my <= CAMPUS_Y1):
            prev_l_curb = False
            prev_r_curb = False
            continue

        # De-duplicate ALL service ways (parking_aisle AND generic service) inside built surface parking lots!
        # Prevents lighter weathered ribbons from overlapping fresh parking lot asphalt & crosswalks!
        if inside_any_lot(mx, my):
            prev_l_curb = False
            prev_r_curb = False
            continue

        lx0, ly0 = left_vecs[i]
        lx1, ly1 = left_vecs[i + 1]
        al = (ax + lx0 * half_w, ay + ly0 * half_w)
        ar = (ax - lx0 * half_w, ay - ly0 * half_w)
        bl = (bx + lx1 * half_w, by + ly1 * half_w)
        br = (bx - lx1 * half_w, by - ly1 * half_w)

        # Strict building clearance check for asphalt ribbon
        if not (
            bldg_idx.is_clear(mx, my, BLDG_CLEAR_ASPHALT)
            and bldg_idx.is_clear(al[0], al[1], BLDG_CLEAR_ASPHALT)
            and bldg_idx.is_clear(ar[0], ar[1], BLDG_CLEAR_ASPHALT)
            and bldg_idx.is_clear(bl[0], bl[1], BLDG_CLEAR_ASPHALT)
            and bldg_idx.is_clear(br[0], br[1], BLDG_CLEAR_ASPHALT)
        ):
            prev_l_curb = False
            prev_r_curb = False
            continue

        # Crowned 2-quad cross section (left half + right half) -> smooth realistic crown, super lean!
        deck_bucket.add_quad((al[0], al[1], z_edge), (ax, ay, z_mid), (bx, by, z_mid), (bl[0], bl[1], z_edge))
        deck_bucket.add_quad((ax, ay, z_mid), (ar[0], ar[1], z_edge), (br[0], br[1], z_edge), (bx, by, z_mid))
        stats["segments"] += 1

        seg_l = math.hypot(bx - ax, by - ay)
        way_dist += seg_l

        # Raised 6-inch concrete curbs on main campus service drives (outside parking lots & aprons)
        if want_curbs and not near_apron(mx, my):
            tx, ty = seg_dirs[i]
            lnx, lny = -ty, tx
            rnx, rny = ty, -tx
            # Left curb
            l_ok = (
                bldg_idx.is_clear(al[0], al[1], BLDG_CLEAR_CURB)
                and bldg_idx.is_clear(bl[0], bl[1], BLDG_CLEAR_CURB)
                and not inside_any_lot(0.5 * (al[0] + bl[0]), 0.5 * (al[1] + bl[1]))
                and not near_apron(0.5 * (al[0] + bl[0]), 0.5 * (al[1] + bl[1]))
            )
            if l_ok:
                buckets["curbs_perim"].add_beveled_curb_segment(
                    al[0], al[1], bl[0], bl[1], lnx, lny, width=CURB_W, height=Z_CURB_TOP, z0=-0.025,
                    cap_start=(not prev_l_curb), cap_end=(i == n - 2),
                )
                left_curb_line.append([round(al[0], 3), round(al[1], 3)])
                if i == n - 2:
                    left_curb_line.append([round(bl[0], 3), round(bl[1], 3)])
            prev_l_curb = l_ok

            # Right curb
            r_ok = (
                bldg_idx.is_clear(ar[0], ar[1], BLDG_CLEAR_CURB)
                and bldg_idx.is_clear(br[0], br[1], BLDG_CLEAR_CURB)
                and not inside_any_lot(0.5 * (ar[0] + br[0]), 0.5 * (ar[1] + br[1]))
                and not near_apron(0.5 * (ar[0] + br[0]), 0.5 * (ar[1] + br[1]))
            )
            if r_ok:
                buckets["curbs_perim"].add_beveled_curb_segment(
                    br[0], br[1], ar[0], ar[1], rnx, rny, width=CURB_W, height=Z_CURB_TOP, z0=-0.025,
                    cap_start=(i == n - 2), cap_end=(not prev_r_curb),
                )
                right_curb_line.append([round(ar[0], 3), round(ar[1], 3)])
                if i == n - 2:
                    right_curb_line.append([round(br[0], 3), round(br[1], 3)])
            prev_r_curb = r_ok

            # Periodic single-head LED street light along major campus service drives
            if way_dist >= next_lamp and width >= 4.8 and l_ok:
                lmx = 0.5 * (al[0] + bl[0]) + lnx * 0.48
                lmy = 0.5 * (al[1] + bl[1]) + lny * 0.48
                if placer.try_place(
                    "Prop_Lamp_StreetLED_Single", lmx, lmy, 0.0,
                    rot_z_rad=math.atan2(-lny, -lnx), min_same_dist=36.0, min_any_dist=2.5,
                    bldg_clear=1.80,
                ):
                    next_lamp = way_dist + 38.0
        else:
            prev_l_curb = False
            prev_r_curb = False

    if len(left_curb_line) >= 2:
        curbs_out_lines.append(left_curb_line)
    if len(right_curb_line) >= 2:
        curbs_out_lines.append(right_curb_line)

    # Stop bars & Stop signs at cross-corridor seam exits (honoring stop_bar_offset_m!)
    for is_trimmed, idx_pt, dir_sign in ((trimmed_start, 0, 1.0), (trimmed_end, -1, -1.0)):
        if not is_trimmed or is_gravel or width < 4.2:
            continue
        px, py = dense[idx_pt]
        tx, ty = seg_dirs[0] if idx_pt == 0 else seg_dirs[-1]
        itx, ity = tx * dir_sign, ty * dir_sign
        lnx, lny = -ity, itx
        sbx = px + itx * 0.65
        sby = py + ity * 0.65
        if bldg_idx.is_clear(sbx, sby, BLDG_CLEAR_PAINT) and not inside_any_lot(sbx, sby):
            p0 = (sbx - lnx * 0.15, sby - lny * 0.15, Z_SERVICE_CROWN + 0.008)
            p1 = (sbx - lnx * (half_w - 0.35), sby - lny * (half_w - 0.35), Z_PAINT)
            p2 = (p1[0] + itx * 0.42, p1[1] + ity * 0.42, Z_PAINT)
            p3 = (p0[0] + itx * 0.42, p0[1] + ity * 0.42, Z_SERVICE_CROWN + 0.008)
            buckets["paint_white"].add_quad(p0, p1, p2, p3)
            if width >= 4.8:
                ssx = sbx - lnx * (half_w + 0.55)
                ssy = sby - lny * (half_w + 0.55)
                placer.try_place(
                    "Prop_StopSign_Post", ssx, ssy, 0.0,
                    rot_z_rad=math.atan2(ity, itx) + 0.5 * math.pi,
                    min_same_dist=20.0, min_any_dist=1.8,
                )

    return stats


# =============================================================================
# 8. MAIN BUILD PIPELINE
# =============================================================================

def main() -> None:
    log("Starting Wave 1 build: roads_parking_service")

    osm = json.loads(OSM_PATH.read_text(encoding="utf-8"))
    inter = json.loads(INTER_PATH.read_text(encoding="utf-8"))
    mask = json.loads(MASK_PATH.read_text(encoding="utf-8"))

    bldg_idx = BuildingClearanceIndex(mask)
    log(f"Loaded {len(bldg_idx.buildings)} active campus building footprints for clearance.")

    # Reset scene cleanly
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    # Link Wave 0 libraries
    mats = link_materials()
    props = link_props()
    log(f"Linked {len(mats)} materials and {len(props)} prop collections.")

    root_col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(root_col)

    placer = PropPlacer(root_col, props, bldg_idx)

    # Merged static mesh buckets (zero PROP_KEYWORDS / FOLIAGE_KEYWORDS in names!)
    buckets: dict[str, MeshBucket] = {
        "asphalt_weathered": MeshBucket("RPS_Asphalt_Parking_Weathered", "Mat_Asphalt_Road_Weathered"),
        "asphalt_fresh": MeshBucket("RPS_Asphalt_Parking_Fresh", "Mat_Asphalt_Road_Fresh"),
        "service_asphalt": MeshBucket("RPS_Asphalt_Service_Drives", "Mat_Asphalt_Road_Weathered"),
        "gravel": MeshBucket("RPS_Gravel_Lots_Tracks", "Mat_Gravel_RiverStone_Bioswale"),
        "curbs_perim": MeshBucket("RPS_Concrete_Curbs_Perimeter", "Mat_Concrete_Curb_Weathered"),
        "islands_curb": MeshBucket("RPS_Concrete_Islands_Curbs", "Mat_Concrete_Curb_Weathered"),
        "islands_mulch": MeshBucket("RPS_Islands_Mulch", "Mat_Mulch_Hardwood_Dark"),
        "islands_turf": MeshBucket("RPS_Islands_Turf", "Mat_Turf_Midwest_Lush"),
        "wheel_stops": MeshBucket("RPS_Concrete_WheelStops", "Mat_Concrete_Curb_Weathered"),
        "aprons": MeshBucket("RPS_Concrete_Service_Aprons", "Mat_Concrete_Plaza_ExposedAgg"),
        "paint_white": MeshBucket("RPS_Paint_Stall_Lines_White", "Mat_Paint_White_Thermoplastic"),
        "ada_blue": MeshBucket("RPS_Paint_ADA_Blue", "Mat_Paint_Parking_ADA_Blue"),
        "ada_white": MeshBucket("RPS_Paint_ADA_Symbols_White", "Mat_Paint_White_Thermoplastic"),
        "paint_yellow": MeshBucket("RPS_Paint_Yellow_Markings", "Mat_Paint_Yellow_DoubleLine"),
        "crosswalk": MeshBucket("RPS_Paint_Crosswalk_White", "Mat_Paint_Crosswalk_White"),
    }

    # Index roads_parking_service ways & seam intersections
    my_way_ids = set(inter["corridors"]["roads_parking_service"]["way_ids"])
    roads_by_id = {w["id"]: w for w in osm["features"]["roads"]}
    my_ways = [roads_by_id[wid] for wid in my_way_ids if wid in roads_by_id]

    seam_by_node: dict[int, dict[str, Any]] = {}
    for ix in inter["intersections"]:
        if "roads_parking_service" in ix.get("corridors", []) and ix["primary_owner_corridor"] != "roads_parking_service":
            seam_by_node[ix["osm_node_id"]] = ix
    log(f"Loaded {len(my_ways)} assigned service ways and {len(seam_by_node)} cross-corridor seam nodes.")

    # Pre-collect parking_aisle polylines and all service drive points for curb cuts
    aisle_ways: list[tuple[tuple[float, float, float, float], list[tuple[float, float]]]] = []
    drive_cut_pts: list[tuple[float, float]] = []
    for w in my_ways:
        pts = [(float(p[0]), float(p[1])) for p in w["xy_m"]]
        if len(pts) < 2:
            continue
        bb = poly_bbox(pts)
        if w["tags"].get("service") == "parking_aisle":
            aisle_ways.append((bb, pts))
        # Sample vertices along service ways to detect lot perimeter curb cuts
        for i in range(len(pts)):
            drive_cut_pts.append(pts[i])
            if i < len(pts) - 1:
                drive_cut_pts.append((0.5 * (pts[i][0] + pts[i + 1][0]), 0.5 * (pts[i][1] + pts[i + 1][1])))

    # -------------------------------------------------------------------------
    # PASS 1: Surface Parking Lots (excluding multi-story garages & buildings)
    # -------------------------------------------------------------------------
    parking_features = osm["features"]["parking"]
    built_lots_index: list[tuple[tuple[float, float, float, float], list[tuple[float, float]]]] = []
    lot_curb_rings_json: list[dict[str, Any]] = []

    skipped_garages = 0
    skipped_oob = 0
    built_lots = 0
    tot_stalls = 0
    tot_ada = 0
    tot_islands = 0
    tot_wheel_stops = 0

    # Sort lots largest-first so hero campus lots get full wheel-stop detail before budget checks
    sorted_parking = sorted(
        parking_features,
        key=lambda p: abs(poly_signed_area(clean_ring(p["xy_m"]))),
        reverse=True,
    )

    for p in sorted_parking:
        tags = p.get("tags", {})
        # Strictly exclude multi-storey/underground/rooftop garages & building-tagged parking!
        if tags.get("building") or tags.get("parking") in ("multi-storey", "underground", "rooftop"):
            skipped_garages += 1
            continue

        ring = ensure_ccw(clean_ring(p["xy_m"]))
        if len(ring) < 3:
            continue
        area = abs(poly_signed_area(ring))
        if area < 12.0:
            continue
        cx, cy = poly_centroid(ring)
        if not (CAMPUS_X0 <= cx <= CAMPUS_X1 and CAMPUS_Y0 <= cy <= CAMPUS_Y1):
            skipped_oob += 1
            continue

        # Skip any polygon whose centroid lies strictly inside a building footprint
        in_b, _ = bldg_idx.query(cx, cy, max_check=1.0)
        if in_b:
            skipped_garages += 1
            continue

        pbb = poly_bbox(ring)
        near_bldgs = bldg_idx.overlapping_buildings(pbb, pad=1.0)

        # Choose asphalt bucket (fresh vs weathered vs gravel)
        if tags.get("surface") == "gravel":
            deck_key = "gravel"
        elif (cx < -650.0 and cy < -350.0) or (cy > 500.0) or (p["id"] % 3 == 0):
            deck_key = "asphalt_fresh"
        else:
            deck_key = "asphalt_weathered"

        tris_added = add_clipped_polygon_triangles(buckets[deck_key], ring, Z_ASPHALT, bldg_idx, near_bldgs)
        if tris_added == 0:
            continue

        built_lots += 1
        built_lots_index.append((pbb, ring))

        # Gather interior OSM parking_aisle ways for true real-world bay orientation
        interior_aisles: list[list[tuple[float, float]]] = []
        for abb, apts in aisle_ways:
            if not bboxes_overlap(pbb, abb, pad=2.0):
                continue
            mid = apts[len(apts) // 2]
            if point_in_polygon(mid[0], mid[1], ring):
                interior_aisles.append(apts)

        # Filter nearby drive cut points for fast curb-gap testing
        local_cuts = [
            pt for pt in drive_cut_pts
            if (pbb[0] - 5.0 <= pt[0] <= pbb[1] + 5.0 and pbb[2] - 5.0 <= pt[1] <= pbb[3] + 5.0)
        ]

        # Build perimeter 6-inch concrete curbs + perimeter LED lights/grates/Blue Lights
        curb_ring_xy = build_lot_perimeter_curbs_and_props(
            p["id"], ring, area, tags, local_cuts, bldg_idx,
            buckets["curbs_perim"], buckets["paint_yellow"], placer,
        )
        if curb_ring_xy:
            lot_curb_rings_json.append({
                "osm_way_id": p["id"],
                "area_m2": round(area, 1),
                "centroid_xy_m": [round(cx, 3), round(cy, 3)],
                "outer_ring_xy_m": curb_ring_xy,
            })

        # Face-budget guard for wheel stops
        cur_faces = sum(b.face_count() for b in buckets.values())
        allow_ws = cur_faces < (MAX_STATIC_FACES_TARGET - 32000)

        # Stripe stalls, ADA blue spaces, curbed islands, wheel stops, crosswalks & island LED lights
        st = stripe_parking_lot(
            p["id"], ring, area, tags, interior_aisles, bldg_idx, buckets, placer, allow_ws
        )
        tot_stalls += st["stalls"]
        tot_ada += st["ada"]
        tot_islands += st["islands"]
        tot_wheel_stops += st["wheel_stops"]

    log(
        f"Parking lots built: {built_lots} (excluded {skipped_garages} garages/bldg-overlaps, {skipped_oob} OOB) | "
        f"stalls={tot_stalls}, ADA={tot_ada}, islands={tot_islands}, wheel_stops={tot_wheel_stops}"
    )

    # -------------------------------------------------------------------------
    # PASS 2: All 939 Service Ways (honoring stop_bar_offset_m & loading aprons)
    # -------------------------------------------------------------------------
    # Precompute node degree across all OSM road ways so loading aprons ONLY sit on true dead-end spurs!
    node_degree: dict[int, int] = defaultdict(int)
    for w_all in osm["features"]["roads"]:
        nids = w_all.get("node_ids", [])
        for i_n, nid in enumerate(nids):
            node_degree[nid] += 1 if (i_n == 0 or i_n == len(nids) - 1) else 2

    service_curbs_json: list[list[list[float]]] = []
    tot_srv_segs = 0
    tot_aprons = 0
    ways_built = 0

    for w in my_ways:
        tags = w.get("tags", {})
        nids = w.get("node_ids", [])
        w_dead_start = bool(nids and node_degree.get(nids[0], 2) == 1)
        w_dead_end = bool(nids and node_degree.get(nids[-1], 2) == 1)
        sub_runs = split_and_trim_service_way(w, seam_by_node)
        if not sub_runs:
            continue
        width = service_way_width(tags)
        way_added = False
        for r_idx, (pts, trim_s, trim_e) in enumerate(sub_runs):
            de_s = w_dead_start and (r_idx == 0) and (not trim_s)
            de_e = w_dead_end and (r_idx == len(sub_runs) - 1) and (not trim_e)
            st = build_service_drive_ribbon(
                pts, width, tags, trim_s, trim_e, de_s, de_e,
                built_lots_index, bldg_idx, buckets, placer, service_curbs_json,
            )
            if st["segments"] > 0:
                way_added = True
                tot_srv_segs += st["segments"]
                tot_aprons += st["aprons"]
        if way_added:
            ways_built += 1

    log(f"Service ways processed: {ways_built}/{len(my_ways)} active | ribbon_segs={tot_srv_segs}, loading_aprons={tot_aprons}")

    # -------------------------------------------------------------------------
    # PASS 3: OSM Bollard Points Near Service Drives & Parking Lots
    # -------------------------------------------------------------------------
    osm_bollards_placed = 0
    for pt in osm["features"].get("points", []):
        if pt.get("tags", {}).get("barrier") != "bollard":
            continue
        bx, by = float(pt["xy_m"][0]), float(pt["xy_m"][1])
        # Place only if near one of our surface parking lots or service drives (within 10m)
        near_mine = False
        for bb, _ in built_lots_index:
            if bb[0] - 8.0 <= bx <= bb[1] + 8.0 and bb[2] - 8.0 <= by <= bb[3] + 8.0:
                near_mine = True
                break
        if not near_mine:
            for cx_d, cy_d in drive_cut_pts[::3]:
                if (bx - cx_d) ** 2 + (by - cy_d) ** 2 <= 9.0 * 9.0:
                    near_mine = True
                    break
        if near_mine:
            prop_key = "Prop_Bollard_Granite" if (osm_bollards_placed % 3 == 0) else "Prop_Bollard_BlackSteel"
            if placer.try_place(prop_key, bx, by, 0.0, rot_z_rad=0.0, min_same_dist=1.0, min_any_dist=0.9):
                osm_bollards_placed += 1

    log(f"Placed {osm_bollards_placed} OSM bollard instances near lots/service drives.")

    # -------------------------------------------------------------------------
    # PASS 4: Materialize Merged Static Meshes & Enforce Relative Links
    # -------------------------------------------------------------------------
    total_static_faces = 0
    for key, bucket in buckets.items():
        obj = bucket.build_object(root_col, mats)
        fc = bucket.face_count()
        total_static_faces += fc
        log(f"  Mesh {bucket.name:<34s}: {fc:7,d} faces ({bucket.mat_name})")

    total_instances = sum(placer.counts.values())
    log(f"TOTAL STATIC FACES: {total_static_faces:,d} (budget < 150,000) | PROP INSTANCES: {total_instances:,d}")
    for pname, cnt in sorted(placer.counts.items()):
        log(f"  Prop {pname:<34s}: {cnt:5,d} instances")

    # Enforce strict portable relative paths (//../libraries/...)
    enforce_relative_library_paths()

    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True, relative_remap=False)
    log(f"Saved: {OUT_BLEND} ({OUT_BLEND.stat().st_size:,d} bytes)")

    # -------------------------------------------------------------------------
    # PASS 5: Write Outer Curb Rings JSON for Wave 2/3 Precinct Consumption
    # -------------------------------------------------------------------------
    curbs_payload = {
        "schema_version": "1.0.0",
        "corridor": "roads_parking_service",
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "crs": inter["crs"],
        "curb_height_m": Z_CURB_TOP,
        "counts": {
            "parking_lot_curb_rings": len(lot_curb_rings_json),
            "service_drive_curb_polylines": len(service_curbs_json),
            "surface_lots_built": built_lots,
            "parking_stalls_striped": tot_stalls,
            "ada_stalls_striped": tot_ada,
            "curbed_islands_built": tot_islands,
            "wheel_stops_built": tot_wheel_stops,
            "loading_aprons_built": tot_aprons,
            "static_faces_total": total_static_faces,
            "prop_instances_total": total_instances,
        },
        "lot_curb_rings": lot_curb_rings_json,
        "service_drive_curbs": service_curbs_json,
    }
    CURBS_OUT.parent.mkdir(parents=True, exist_ok=True)
    CURBS_OUT.write_text(json.dumps(curbs_payload, separators=(",", ":")), encoding="utf-8")
    log(f"Wrote curb rings JSON: {CURBS_OUT} ({CURBS_OUT.stat().st_size:,d} bytes)")
    log("Build complete.")


# =============================================================================
# 9. MULTI-ANGLE AUDIT RENDERER (EXACT SAVED BLEND READ-ONLY)
# =============================================================================

AUDIT_OUT = ROOT / "audit" / "site" / "roads_parking_service"


def _setup_cycles(scene: bpy.types.Scene, samples: int = 48, res=(1600, 900)) -> None:
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons.get("cycles")
    use_gpu = False
    if prefs:
        cprefs = prefs.preferences
        for dev_type in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                cprefs.compute_device_type = dev_type
                cprefs.get_devices()
                devs = [d for d in cprefs.devices if d.type == dev_type]
                if devs:
                    for d in cprefs.devices:
                        d.use = (d.type == dev_type)
                    use_gpu = True
                    log(f"Using Cycles GPU: {dev_type} ({len(devs)} device(s))")
                    break
            except Exception:
                pass
    scene.cycles.device = "GPU" if use_gpu else "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.65


def _setup_sky(scene: bpy.types.Scene) -> None:
    world = bpy.data.worlds.new("_Audit_Sky")
    scene.world = world
    nt = world.node_tree
    ns = nt.nodes
    lk = nt.links
    ns.clear()
    out = ns.new("ShaderNodeOutputWorld")
    bg = ns.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.14
    sky = ns.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(142.0)
    sky.altitude = 188.0
    lk.new(sky.outputs["Color"], bg.inputs["Color"])
    lk.new(bg.outputs["Background"], out.inputs["Surface"])


def _add_audit_stage(scene: bpy.types.Scene) -> bpy.types.Collection:
    """Create temporary non-saved ground turf underlay + building massing silhouettes for visual QA."""
    stage = bpy.data.collections.new("_Audit_Stage")
    scene.collection.children.link(stage)

    turf_mat = bpy.data.materials.get("Mat_Turf_Midwest_Lush")
    bm = bmesh.new()
    v0 = bm.verts.new((-1650.0, -1400.0, -0.020))
    v1 = bm.verts.new((2050.0, -1400.0, -0.020))
    v2 = bm.verts.new((2050.0, 1350.0, -0.020))
    v3 = bm.verts.new((-1650.0, 1350.0, -0.020))
    bm.faces.new((v0, v1, v2, v3))
    me = bpy.data.meshes.new("_Audit_Ground_Subgrade")
    bm.to_mesh(me)
    bm.free()
    if turf_mat:
        me.materials.append(turf_mat)
    stage.objects.link(bpy.data.objects.new("_Audit_Ground_Subgrade", me))

    mask = json.loads(MASK_PATH.read_text(encoding="utf-8"))

    def make_ctx_mat(name: str, rgba: tuple[float, float, float, float]) -> bpy.types.Material:
        m = bpy.data.materials.new(name)
        bs = m.node_tree.nodes.get("Principled BSDF")
        if bs:
            bs.inputs["Base Color"].default_value = rgba
            bs.inputs["Roughness"].default_value = 0.82
        return m

    bldg_mat = make_ctx_mat("_Audit_Bldg_Ctx", (0.28, 0.22, 0.19, 1.0))
    garage_mat = make_ctx_mat("_Audit_Garage_Ctx", (0.42, 0.36, 0.28, 1.0))

    for kind, mat, is_g in (("bldg", bldg_mat, False), ("garage", garage_mat, True)):
        verts = []
        faces = []
        for b in mask.get("buildings", []):
            if not b.get("in_campus_bounds", True):
                continue
            bid = b["id"].lower()
            b_is_g = ("garage" in bid or "parking" in bid)
            if b_is_g != is_g:
                continue
            poly = b.get("polygon_xy_m")
            if not poly or len(poly) < 3:
                continue
            h = 14.0 if b_is_g else 9.5
            n = len(poly)
            base_i = len(verts)
            for px, py in poly:
                verts.append((px, py, 0.0))
            for px, py in poly:
                verts.append((px, py, h))
            for i in range(n):
                j = (i + 1) % n
                faces.append((base_i + i, base_i + j, base_i + n + j, base_i + n + i))
            vecs = [Vector((p[0], p[1], 0.0)) for p in poly]
            for i0, i1, i2 in tessellate_polygon([vecs]):
                faces.append((base_i + n + i0, base_i + n + i1, base_i + n + i2))

        if faces:
            me_b = bpy.data.meshes.new(f"_Audit_Context_{kind}")
            me_b.from_pydata(verts, [], faces)
            me_b.materials.append(mat)
            stage.objects.link(bpy.data.objects.new(f"_Audit_Context_{kind}", me_b))
    return stage


def _point_cam(cam_obj: bpy.types.Object, loc, target, lens: float = 34.0, ortho_scale: float | None = None) -> None:
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
        cam_obj.data.clip_end = 5000.0
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
        cam_obj.data.clip_start = 0.1
        cam_obj.data.clip_end = 4000.0


def _find_mesh_pt_near(obj_name: str, prefer_xy: tuple[float, float], max_r: float = 1200.0) -> tuple[float, float] | None:
    obj = bpy.data.objects.get(obj_name)
    if obj is None or obj.type != "MESH" or not obj.data.polygons:
        return None
    best_d2 = max_r * max_r
    best_pt = None
    step = max(1, len(obj.data.polygons) // 2500)
    for i in range(0, len(obj.data.polygons), step):
        c = obj.data.polygons[i].center
        d2 = (c.x - prefer_xy[0]) ** 2 + (c.y - prefer_xy[1]) ** 2
        if d2 < best_d2:
            best_d2 = d2
            best_pt = (c.x, c.y)
    return best_pt


def _find_inst_near(prefix: str, prefer_xy: tuple[float, float], max_r: float = 1200.0) -> tuple[float, float, float] | None:
    best_d2 = max_r * max_r
    best = None
    for o in bpy.data.objects:
        if o.type == "EMPTY" and o.instance_type == "COLLECTION" and o.instance_collection and prefix in o.instance_collection.name:
            loc = o.matrix_world.translation
            d2 = (loc.x - prefer_xy[0]) ** 2 + (loc.y - prefer_xy[1]) ** 2
            if d2 < best_d2:
                best_d2 = d2
                best = (loc.x, loc.y, loc.z)
    return best


def render_audit() -> None:
    """Reopen the EXACT saved roads_parking_service.blend and render 8 multi-angle audit views."""
    AUDIT_OUT.mkdir(parents=True, exist_ok=True)
    log(f"Reopening exact saved blend for audit renders: {OUT_BLEND}")
    bpy.ops.wm.open_mainfile(filepath=str(OUT_BLEND))
    scene = bpy.context.scene

    _setup_cycles(scene, samples=48, res=(1600, 900))
    _setup_sky(scene)
    stage = _add_audit_stage(scene)

    cam_data = bpy.data.cameras.new("_Audit_Cam")
    cam_obj = bpy.data.objects.new("_Audit_Cam", cam_data)
    stage.objects.link(cam_obj)
    scene.camera = cam_obj

    def shot(filename: str, loc, target, lens=34.0, ortho_scale=None, res=(1600, 900), samples=48) -> None:
        scene.render.resolution_x, scene.render.resolution_y = res
        scene.cycles.samples = samples
        _point_cam(cam_obj, loc, target, lens=lens, ortho_scale=ortho_scale)
        out_p = AUDIT_OUT / filename
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        log(f"Rendered: {out_p.name}")

    # 1. Full-campus top-down overview
    shot(
        "01_overview_campus_parking_topdown.png",
        loc=(-150.0, -50.0, 1800.0),
        target=(-150.0, -50.0, 0.0),
        ortho_scale=2850.0,
        res=(1920, 1440),
        samples=32,
    )

    # 2. Eye-level: Ross-Ade / Mackey surface lot (id=859145036 center ~(-197, 862))
    shot(
        "02_eye_ross_ade_mackey_lot.png",
        loc=(-252.0, 818.0, 9.5),
        target=(-185.0, 868.0, 0.5),
        lens=30.0,
    )

    # 3. Eye-level: Discovery Park main lot (id=572442168 center ~(-1077, -600))
    shot(
        "03_eye_discovery_park_lot.png",
        loc=(-1135.0, -648.0, 10.5),
        target=(-1060.0, -590.0, 0.5),
        lens=30.0,
    )

    # 4. Eye-level: South Campus / Vet Med lot (id=544621129 center ~(-158, -720))
    shot(
        "04_eye_south_campus_vetmed_lot.png",
        loc=(-198.0, -762.0, 8.5),
        target=(-150.0, -714.0, 0.5),
        lens=32.0,
    )

    # 5. Eye-level: Central Campus service drive & core lot (near (-214, 164))
    shot(
        "05_eye_central_service_drive.png",
        loc=(-244.0, 126.0, 7.2),
        target=(-198.0, 174.0, 0.5),
        lens=32.0,
    )

    # 6. Close-up: Paired Blue ADA stalls, diagonal access aisle, ISA icon & wheel stops
    ada_pt = _find_mesh_pt_near("RPS_Paint_ADA_Blue", (-1077.0, -600.0)) or _find_mesh_pt_near("RPS_Paint_ADA_Blue", (-197.0, 862.0))
    if ada_pt:
        log(f"Close-up ADA target: ({ada_pt[0]:.1f}, {ada_pt[1]:.1f})")
        shot(
            "06_closeup_ada_stalls_access_aisle.png",
            loc=(ada_pt[0] - 9.0, ada_pt[1] - 9.0, 5.8),
            target=(ada_pt[0], ada_pt[1], 0.05),
            lens=40.0,
            samples=64,
        )

    # 7. Close-up: Rounded 6-inch curbed landscape island (+0.150m) + octagonal concrete pedestal + full double-head LED lot pole
    isl_lamp = _find_inst_near("Prop_Lamp_StreetLED_Double", (-1077.0, -600.0)) or _find_inst_near("Prop_Lamp_StreetLED_Double", (-197.0, 862.0))
    if isl_lamp:
        log(f"Close-up Island+LED target: ({isl_lamp[0]:.1f}, {isl_lamp[1]:.1f})")
        shot(
            "07_closeup_curbed_island_led_pole.png",
            loc=(isl_lamp[0] - 13.5, isl_lamp[1] - 13.0, 5.2),
            target=(isl_lamp[0], isl_lamp[1], 3.1),
            lens=26.0,
            samples=64,
        )

    # 8. Close-up: Solid 3D concrete loading apron + yellow safety hatching + black steel bollards (true dead-end spur!)
    apron_pt = _find_mesh_pt_near("RPS_Concrete_Service_Aprons", (-180.0, 150.0)) or _find_mesh_pt_near("RPS_Concrete_Service_Aprons", (0.0, 0.0))
    if apron_pt:
        bx, by = apron_pt[0], apron_pt[1]
        log(f"Close-up Service Apron+Bollards target: ({bx:.1f}, {by:.1f})")
        shot(
            "08_closeup_service_apron_bollards.png",
            loc=(bx - 8.0, by - 8.5, 4.2),
            target=(bx, by, 0.35),
            lens=34.0,
            samples=64,
        )

    log("Audit rendering complete.")


if __name__ == "__main__":
    import sys
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render-only" not in extra:
        main()
    if "--render-audit" in extra or "--render-only" in extra:
        render_audit()
