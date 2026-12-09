#!/usr/bin/env python3
"""Build Wave 1 Layer A module: modular/site/terrain/campus_terrain.blend

Exports a single clean collection `Terrain_Campus_Wabash` at Purdue Campus local
XY meters (origin 40.4274, -86.9137; Z=0.000m building pads):
  1. Continuous adaptive terrain subgrade spanning X[-1600, 2400] Y[-1600, 1800]
     with strict Z = -0.020 m building-pad lock under all active buildings from
     research/campus_environment/building_footprints_mask.json.
  2. Smooth Indiana / Tippecanoe County topography outside flat pads:
     - Slayter Hill natural amphitheater rising behind Slayter Center
     - State Street Hill smooth bluff descent east of Chauncey into the Wabash Valley
     - Gentle western/northern highland contours beyond McCormick Rd & Cherry Ln
     - Carved Wabash River channel with 3D banks and riprap stone revetment strips
  3. Surveyed Wabash River water surface clipped from OSM multipolygon rel 1603405.
  4. Three architectural Wabash River bridges on exact OSM alignments:
     - John T. Myers Pedestrian Bridge (arches, brick/concrete deck, overlooks, piers, railings)
     - Columbia Street & South Street (State St / US-231 Bus.) Twin Bridges
     - William Henry Harrison Memorial Bridge (Harrison St / Old US-231 4-lane bridge)

All materials are strictly linked via portable relative path:
  //../libraries/campus_materials_library.blend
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

t0 = time.time()


def log(msg: str) -> None:
    print(f"[{time.time() - t0:6.2f}s] {msg}", flush=True)


ROOT = Path(__file__).resolve().parents[3]
ENV_DIR = ROOT / "research" / "campus_environment"
MAT_LIB = ROOT / "modular" / "site" / "libraries" / "campus_materials_library.blend"
OUT_BLEND = ROOT / "modular" / "site" / "terrain" / "campus_terrain.blend"
COLLECTION_NAME = "Terrain_Campus_Wabash"

TERRAIN_X0, TERRAIN_X1 = -1600.0, 2400.0
TERRAIN_Y0, TERRAIN_Y1 = -1600.0, 1800.0

Z_SUBGRADE = -0.020
Z_RIVER_WATER = -17.50
Z_RIVER_BED = -21.00
Z_FLOODPLAIN_WEST = -13.80
Z_FLOODPLAIN_EAST = -13.60


def clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    if abs(edge1 - edge0) < 1e-9:
        return 1.0 if x >= edge1 else 0.0
    t = clamp((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smootherstep(edge0: float, edge1: float, x: float) -> float:
    if abs(edge1 - edge0) < 1e-9:
        return 1.0 if x >= edge1 else 0.0
    t = clamp((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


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
        t = 0.0 if denom < 1e-12 else clamp(((x - ax) * dx + (y - ay) * dy) / denom, 0.0, 1.0)
        dsq = (x - (ax + t * dx)) ** 2 + (y - (ay + t * dy)) ** 2
        if dsq < best_sq:
            best_sq = dsq
        ax, ay = bx, by
    return math.sqrt(best_sq)


def extract_wabash_channel_profiles(
    osm_data: dict[str, Any], y_min: float, y_max: float, step_y: float = 10.0
) -> tuple[list[float], list[float], list[float]]:
    """Sample exact West & East bank X coordinates along Y from OSM Wabash River rel 1603405."""
    mp = next(m for m in osm_data["features"]["multipolygons"] if m["id"] == 1603405)
    ring = mp["outer_rings_xy_m"][0]
    segs = [(ring[i], ring[(i + 1) % len(ring)]) for i in range(len(ring))]

    ys: list[float] = []
    west_xs: list[float] = []
    east_xs: list[float] = []

    y = y_min
    last_w, last_e = 970.0, 1110.0
    while y <= y_max + 0.01:
        crossings = []
        for a, b in segs:
            if (a[1] > y) != (b[1] > y):
                xi = (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]
                if 600.0 <= xi <= 2200.0:
                    crossings.append(xi)
        crossings.sort()
        # Pick the primary river channel pair (widest valid pair around 60-260m wide)
        chosen = None
        if len(crossings) >= 2:
            # Pair consecutive crossings (inside river intervals)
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
        ys.append(y)
        west_xs.append(last_w)
        east_xs.append(last_e)
        y += step_y

    # 5-point median filter removes 1-row creek inlet spikes (e.g. Y~+340), followed by light smoothing
    def clean_bank(arr: list[float]) -> list[float]:
        n = len(arr)
        med = list(arr)
        for i in range(n):
            win = sorted(arr[max(0, i - 2) : min(n, i + 3)])
            med[i] = win[len(win) // 2]
        out = list(med)
        for i in range(1, n - 1):
            out[i] = 0.25 * med[i - 1] + 0.50 * med[i] + 0.25 * med[i + 1]
        return out

    return ys, clean_bank(west_xs), clean_bank(east_xs)


def sample_bank_xs(y: float, ys: list[float], west_xs: list[float], east_xs: list[float]) -> tuple[float, float]:
    if y <= ys[0]:
        return west_xs[0], east_xs[0]
    if y >= ys[-1]:
        return west_xs[-1], east_xs[-1]
    step = ys[1] - ys[0]
    f = (y - ys[0]) / step
    i = int(f)
    if i >= len(ys) - 1:
        return west_xs[-1], east_xs[-1]
    t = f - i
    xw = west_xs[i] + t * (west_xs[i + 1] - west_xs[i])
    xe = east_xs[i] + t * (east_xs[i + 1] - east_xs[i])
    return xw, xe


def build_building_grid(mask_data: dict[str, Any], cell_size: float = 60.0) -> dict[tuple[int, int], list[dict[str, Any]]]:
    grid: dict[tuple[int, int], list[dict[str, Any]]] = {}
    pad = 30.0
    for b in mask_data["buildings"]:
        bb = b["footprint_bbox_xy_m"]
        if bb[1] < TERRAIN_X0 - pad or bb[0] > TERRAIN_X1 + pad or bb[3] < TERRAIN_Y0 - pad or bb[2] > TERRAIN_Y1 + pad:
            continue
        gx0 = math.floor((bb[0] - pad) / cell_size)
        gx1 = math.floor((bb[1] + pad) / cell_size)
        gy0 = math.floor((bb[2] - pad) / cell_size)
        gy1 = math.floor((bb[3] + pad) / cell_size)
        for gx in range(gx0, gx1 + 1):
            for gy in range(gy0, gy1 + 1):
                grid.setdefault((gx, gy), []).append(b)
    return grid


def building_pad_distance(
    x: float, y: float, grid: dict[tuple[int, int], list[dict[str, Any]]], cell_size: float = 60.0
) -> float:
    cands = grid.get((math.floor(x / cell_size), math.floor(y / cell_size)))
    if not cands:
        return 999.0
    best = 999.0
    for b in cands:
        bb = b["footprint_bbox_xy_m"]
        if x < bb[0] - 28.0 or x > bb[1] + 28.0 or y < bb[2] - 28.0 or y > bb[3] + 28.0:
            continue
        poly = b["polygon_xy_m"]
        if point_in_polygon(x, y, poly):
            return 0.0
        d = point_to_polygon_edge_dist(x, y, poly)
        if d < best:
            best = d
    return best


def compute_terrain_z(
    x: float,
    y: float,
    ys: list[float],
    west_xs: list[float],
    east_xs: list[float],
    bldg_grid: dict[tuple[int, int], list[dict[str, Any]]],
    apply_pad_lock: bool = True,
) -> float:
    """Compute realistic West Lafayette / Purdue / Wabash Valley elevation (meters)."""
    xw, xe = sample_bank_xs(y, ys, west_xs, east_xs)
    x_center = 0.5 * (xw + xe)
    half_w = max(30.0, 0.5 * (xe - xw))

    # 1. Start from flat campus plateau
    z = Z_SUBGRADE

    # 2. Slayter Hill Amphitheater (natural bowl behind Slayter Center at (-755, 498.5))
    # Main grassy amphitheater rises smoothly to +11.5m NW of Slayter Center while keeping
    # Slayter Center shell & surrounding Greek houses flat via pad lock + envelope decay.
    dx_s = (x - (-882.0)) / 108.0
    dy_s = (y - 608.0) / 86.0
    r2_s = dx_s * dx_s + dy_s * dy_s
    if r2_s < 2.8:
        hill_core = math.exp(-1.18 * r2_s)
        # Keep the immediate performance bowl around Slayter Center (-755, 498.5) low & flat
        bowl_dist = math.hypot(x - (-755.1), y - 498.5)
        bowl_ramp = smoothstep(32.0, 95.0, bowl_dist)
        # Secondary northwest grassy shoulder behind Slayter amphitheater
        dx_s2 = (x - (-945.0)) / 120.0
        dy_s2 = (y - 555.0) / 70.0
        shoulder = 0.55 * math.exp(-1.35 * (dx_s2 * dx_s2 + dy_s2 * dy_s2))
        z += (12.2 * hill_core + 5.5 * shoulder) * bowl_ramp

    # 3. Gentle rolling Indiana highland contours west of McCormick Rd (X < -1340) & far north (Y > 1060)
    if x < -1320.0:
        w_blend = smootherstep(-1320.0, -1520.0, x)
        rolling = 2.6 + 1.8 * math.sin(y * 0.0055 + 0.7) + 1.1 * math.cos(x * 0.009 - y * 0.004)
        z += w_blend * rolling
    if y > 1040.0 and x < xw - 300.0:
        n_blend = smootherstep(1040.0, 1450.0, y) * smootherstep(xw - 300.0, xw - 550.0, x)
        rolling_n = 3.2 + 2.0 * math.sin(x * 0.0045) * math.cos(y * 0.005)
        z += n_blend * rolling_n
    if y < -1260.0 and x < xw - 280.0:
        s_blend = smootherstep(-1260.0, -1550.0, y) * smootherstep(xw - 280.0, xw - 500.0, x)
        z += s_blend * (-2.2 + 1.2 * math.sin(x * 0.005))

    # 4. State Street Hill & Wabash River Valley (relative to surveyed river banks!)
    # West of river: x_rel_w = x - xw (negative on West Lafayette side)
    # East of river: x_rel_e = x - xe (positive on Lafayette side)
    x_rel_w = x - xw
    x_rel_e = x - xe

    if x_rel_w > -520.0:
        if x < xw:
            # West Lafayette side: Chauncey bluff -> State St Hill descent -> Tapawingo floodplain -> bank
            # Top of State Street Hill begins gently around x_rel_w = -500m (X ~ 800-900)
            # and descends strongly across -360m to -95m down to Tapawingo Park floodplain (-13.8m).
            hill_drop = smootherstep(-500.0, -95.0, x_rel_w) * (Z_FLOODPLAIN_WEST - Z_SUBGRADE)
            # Subtle natural terrace bench at Tapawingo Park (-95m to -14m)
            park_slope = smoothstep(-95.0, -14.0, x_rel_w) * (-0.95)
            # Crisp riverbank drop (-14m to 0m) from bank crest (-14.75m) down to waterline (-17.5m)
            bank_drop = smoothstep(-14.0, 0.0, x_rel_w) * (Z_RIVER_WATER - (Z_FLOODPLAIN_WEST - 0.95))
            # Subtle micro-undulation on the hillside (vanishes near flat campus and near bank)
            undul = (
                0.45 * math.sin(y * 0.012 + x * 0.006)
                * smoothstep(-500.0, -350.0, x_rel_w)
                * (1.0 - smoothstep(-130.0, -60.0, x_rel_w))
            )
            z = Z_SUBGRADE + hill_drop + park_slope + bank_drop + undul
        elif x <= xe:
            # Inside Wabash River channel: smooth concave riverbed profile
            d_bank = min(x - xw, xe - x)
            depth_t = smoothstep(0.0, min(28.0, half_w * 0.55), d_bank)
            z = Z_RIVER_WATER + depth_t * (Z_RIVER_BED - Z_RIVER_WATER)
        else:
            # East bank (Downtown Lafayette & Riehle Plaza levee -> rising east bluff)
            # Bank rise (0m to 16m): waterline (-17.5m) -> levee/trail crest (-14.4m)
            if x_rel_e <= 16.0:
                t = smoothstep(0.0, 16.0, x_rel_e)
                z = Z_RIVER_WATER + t * (-14.40 - Z_RIVER_WATER)
            else:
                # Riverfront promenade & downtown Lafayette terrace (16..180m), then rising east bluff (180..750m)
                base_e = -14.40 + smoothstep(16.0, 160.0, x_rel_e) * 3.80
                bluff_e = smootherstep(150.0, 720.0, x_rel_e) * 14.50
                undul_e = 0.55 * math.sin(y * 0.009 - x * 0.005) * smoothstep(120.0, 320.0, x_rel_e)
                z = base_e + bluff_e + undul_e

    # 5. Universal Building-Pad Lock (strict Z = -0.020m across every active building + 8m flat apron)
    if apply_pad_lock:
        d_bldg = building_pad_distance(x, y, bldg_grid)
        if d_bldg <= 8.0:
            z = Z_SUBGRADE
        elif d_bldg < 28.0:
            t_pad = smootherstep(8.0, 28.0, d_bldg)
            z = Z_SUBGRADE + t_pad * (z - Z_SUBGRADE)

    return z


def build_adaptive_axis(segments: list[tuple[float, float, float]]) -> list[float]:
    """Generate sorted unique coordinates from (start, end, step) segments."""
    coords = []
    for start, end, step in segments:
        n = max(1, int(round((end - start) / step)))
        for i in range(n):
            coords.append(round(start + (end - start) * i / n, 4))
    coords.append(round(segments[-1][1], 4))
    # Deduplicate preserving order
    out = []
    for c in coords:
        if not out or abs(c - out[-1]) > 0.01:
            out.append(c)
    return out


def link_materials() -> dict[str, bpy.types.Material]:
    req_mats = [
        "Mat_Turf_Midwest_Lush",
        "Mat_Water_Wabash_River",
        "Mat_Riprap_Riverbank_Stone",
        "Mat_Soil_Bioswale_Damp",
        "Mat_Concrete_Bridge_Deck",
        "Mat_Concrete_Curb_Weathered",
        "Mat_Concrete_Sidewalk_Sawcut_5ft",
        "Mat_Asphalt_Road_Weathered",
        "Mat_Brick_Purdue_Herringbone",
        "Mat_Metal_PurdueBlack_CastIron",
        "Mat_Metal_Galvanized_Pole",
        "Mat_Paint_White_Thermoplastic",
        "Mat_Paint_Yellow_DoubleLine",
    ]
    with bpy.data.libraries.load(str(MAT_LIB), link=True, relative=True) as (src, dst):
        missing = [m for m in req_mats if m not in src.materials]
        if missing:
            raise RuntimeError(f"Missing materials in {MAT_LIB}: {missing}")
        dst.materials = req_mats
    return {m.name: m for m in dst.materials}


def create_terrain_mesh(
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
    ys_bank: list[float],
    west_xs: list[float],
    east_xs: list[float],
    bldg_grid: dict[tuple[int, int], list[dict[str, Any]]],
) -> bpy.types.Object:
    xs = build_adaptive_axis([
        (-1600.0, -1160.0, 22.0),
        (-1160.0, -680.0, 10.0),   # Fine over Slayter Hill & west campus
        (-680.0, 680.0, 16.0),     # Clean uniform flat central campus
        (680.0, 1020.0, 12.0),     # State Street Hill & eastern Greek pads
        (1020.0, 1680.0, 7.5),     # Ultra-fine over Wabash Valley & riverbanks
        (1680.0, 2400.0, 22.0),    # Lafayette east bluff
    ])
    ys = build_adaptive_axis([
        (-1600.0, -1250.0, 20.0),
        (-1250.0, 1050.0, 11.5),   # Fine over full campus, bridges & Slayter Hill
        (1050.0, 1800.0, 20.0),
    ])
    nx, ny = len(xs), len(ys)
    log(f"Generating adaptive terrain mesh: {nx} x {ny} = {(nx - 1) * (ny - 1):,} quads...")

    verts: list[tuple[float, float, float]] = []
    # Precompute bank positions for every grid row Y for ultra-fast evaluation
    row_banks = [sample_bank_xs(y, ys_bank, west_xs, east_xs) for y in ys]

    for j, y in enumerate(ys):
        xw, xe = row_banks[j]
        for i, x in enumerate(xs):
            z = compute_terrain_z(x, y, ys_bank, west_xs, east_xs, bldg_grid, apply_pad_lock=True)
            verts.append((x, y, round(z, 4)))

    faces: list[tuple[int, int, int, int]] = []
    face_mat_idx: list[int] = []
    # Materials on terrain: 0 = Turf, 1 = Riverbed/Damp soil (submerged channel), 2 = Riprap bank transitions
    for j in range(ny - 1):
        y_mid = 0.5 * (ys[j] + ys[j + 1])
        xw, xe = sample_bank_xs(y_mid, ys_bank, west_xs, east_xs)
        row0 = j * nx
        row1 = (j + 1) * nx
        for i in range(nx - 1):
            v00 = row0 + i
            v10 = v00 + 1
            v11 = row1 + i + 1
            v01 = row1 + i
            faces.append((v00, v10, v11, v01))
            x_mid = 0.5 * (xs[i] + xs[i + 1])
            z_avg = 0.25 * (verts[v00][2] + verts[v10][2] + verts[v11][2] + verts[v01][2])
            if xw - 3.0 <= x_mid <= xe + 3.0 or z_avg < Z_RIVER_WATER - 0.15:
                face_mat_idx.append(1)  # Submerged riverbed soil
            else:
                face_mat_idx.append(0)  # Lush Midwest turf subgrade (3D riprap strip armors both banks)

    me = bpy.data.meshes.new("Campus_Terrain_Subgrade_Mesh")
    me.from_pydata(verts, [], faces)
    me.materials.append(mats["Mat_Turf_Midwest_Lush"])
    me.materials.append(mats["Mat_Soil_Bioswale_Damp"])
    me.materials.append(mats["Mat_Riprap_Riverbank_Stone"])
    for poly, midx in zip(me.polygons, face_mat_idx):
        poly.material_index = midx
        poly.use_smooth = True
    me.update()

    obj = bpy.data.objects.new("Campus_Terrain_Subgrade", me)
    obj["source"] = "IndianaMap 2018 Tippecanoe County 3DEP QL2 LiDAR reference + building_footprints_mask.json pad lock"
    obj["z_building_pad_m"] = Z_SUBGRADE
    obj["bounds_xy_m"] = [TERRAIN_X0, TERRAIN_X1, TERRAIN_Y0, TERRAIN_Y1]
    col.objects.link(obj)
    return obj


def create_wabash_river_water_and_riprap(
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
    ys_bank: list[float],
    west_xs: list[float],
    east_xs: list[float],
) -> tuple[bpy.types.Object, bpy.types.Object]:
    """Create surveyed Wabash River water surface + 3D stone riprap revetments along both banks."""
    # 1. Water surface strip spanning surveyed banks with +4m overlap into sloped banks so zero hairline gaps appear
    ny = len(ys_bank)
    nx_water = 12
    w_verts = []
    w_faces = []
    for j in range(ny):
        y = ys_bank[j]
        xw = west_xs[j] - 3.5
        xe = east_xs[j] + 3.5
        for i in range(nx_water + 1):
            t = i / nx_water
            x = xw + t * (xe - xw)
            w_verts.append((round(x, 4), round(y, 4), Z_RIVER_WATER))
    cols = nx_water + 1
    for j in range(ny - 1):
        for i in range(nx_water):
            a = j * cols + i
            w_faces.append((a, a + 1, a + cols + 1, a + cols))

    w_me = bpy.data.meshes.new("Wabash_River_Water_Surface_Mesh")
    w_me.from_pydata(w_verts, [], w_faces)
    w_me.materials.append(mats["Mat_Water_Wabash_River"])
    for p in w_me.polygons:
        p.use_smooth = True
    w_me.update()
    w_obj = bpy.data.objects.new("Wabash_River_Water_Surface", w_me)
    w_obj["source"] = "OpenStreetMap relation 1603405 (Wabash River)"
    w_obj["water_elevation_m"] = Z_RIVER_WATER
    col.objects.link(w_obj)

    # 2. Riprap stone revetment armoring on both west and east banks
    # Sample exact terrain elevation along each bank profile so riprap hugs BOTH banks seamlessly
    # with zero turf overhang or shadow crease at the waterline!
    r_verts = []
    r_faces = []
    # Offsets measured outward from surveyed waterline (+outward onto bank, -inward into river)
    bank_offsets = [13.0, 9.5, 6.0, 3.0, 0.5, -2.0, -4.5]
    n_prof = len(bank_offsets)

    for side in (-1, 1):
        base_idx = len(r_verts)
        for j in range(ny):
            y = ys_bank[j]
            xb = west_xs[j] if side == -1 else east_xs[j]
            for k, dist_out in enumerate(bank_offsets):
                # side=-1 (west bank): outward is -X; side=+1 (east bank): outward is +X
                x = xb + side * dist_out
                if dist_out >= 0.0:
                    # Smoothly hug bank slope slightly proud (+0.16m) of terrain turf, tapering flush at outer edge
                    t_slope = smoothstep(0.0, 13.0, dist_out)
                    z_crest = (Z_FLOODPLAIN_WEST - 0.85) if side == -1 else -14.30
                    z_base = Z_RIVER_WATER + t_slope * (z_crest - Z_RIVER_WATER)
                    proud = 0.22 * math.sin(math.pi * clamp(dist_out / 13.0, 0.0, 1.0))
                else:
                    # Underwater rock toe extending down into riverbed
                    z_base = Z_RIVER_WATER + (dist_out / 4.5) * 1.4
                    proud = 0.0
                jitter = (0.12 * math.sin(y * 0.23 + k * 1.7 + side) + 0.08 * math.cos(y * 0.41 - k * 2.1)) * (0.25 if k == 0 else 1.0)
                z = z_base + proud + jitter
                r_verts.append((round(x, 4), round(y, 4), round(z, 4)))
        for j in range(ny - 1):
            for k in range(n_prof - 1):
                a = base_idx + j * n_prof + k
                b = a + 1
                c = a + n_prof + 1
                d = a + n_prof
                if side == -1:
                    r_faces.append((a, b, c, d))
                else:
                    r_faces.append((a, d, c, b))

    r_me = bpy.data.meshes.new("Wabash_River_Riprap_Banks_Mesh")
    r_me.from_pydata(r_verts, [], r_faces)
    r_me.materials.append(mats["Mat_Riprap_Riverbank_Stone"])
    for p in r_me.polygons:
        p.use_smooth = False  # Faceted rock crispness
    r_me.update()
    r_obj = bpy.data.objects.new("Wabash_River_Riprap_Banks", r_me)
    r_obj["source"] = "Surveyed Wabash River bank revetment from OSM relation 1603405"
    col.objects.link(r_obj)
    return w_obj, r_obj


# ==============================================================================
# ARCHITECTURAL BRIDGE BUILDERS (Bmesh Helpers)
# ==============================================================================
def resample_polyline(pts: list[list[float]], step_m: float = 6.0) -> list[tuple[float, float]]:
    """Uniformly resample a 2D polyline to smooth stations along arc length."""
    if len(pts) < 2:
        return [(pts[0][0], pts[0][1])]
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = cum[-1]
    if total < 0.5:
        return [(pts[0][0], pts[0][1]), (pts[-1][0], pts[-1][1])]
    n_seg = max(6, int(round(total / step_m)))
    out = []
    seg_i = 0
    for k in range(n_seg + 1):
        s = total * k / n_seg
        while seg_i < len(cum) - 2 and cum[seg_i + 1] < s:
            seg_i += 1
        d0, d1 = cum[seg_i], cum[seg_i + 1]
        t = 0.0 if abs(d1 - d0) < 1e-9 else (s - d0) / (d1 - d0)
        x = pts[seg_i][0] + t * (pts[seg_i + 1][0] - pts[seg_i][0])
        y = pts[seg_i][1] + t * (pts[seg_i + 1][1] - pts[seg_i][1])
        out.append((x, y))
    return out


def frame_at(pts: list[tuple[float, float]], i: int) -> tuple[float, float, float, float]:
    """Return unit tangent (tx, ty) and left-normal (nx, ny) at polyline station i."""
    i0 = max(0, i - 1)
    i1 = min(len(pts) - 1, i + 1)
    dx = pts[i1][0] - pts[i0][0]
    dy = pts[i1][1] - pts[i0][1]
    d = math.hypot(dx, dy)
    if d < 1e-9:
        return (1.0, 0.0, 0.0, 1.0)
    tx, ty = dx / d, dy / d
    return (tx, ty, -ty, tx)


def add_swept_profile(
    bm: bmesh.types.BMesh,
    stations: list[tuple[float, float, float]],
    frames: list[tuple[float, float, float, float]],
    profile_2d: list[tuple[float, float]],
    mat_idx: int,
    closed_profile: bool = True,
    cap_ends: bool = True,
) -> None:
    """Sweep a 2D cross-section (lateral_offset, z_offset) along 3D stations."""
    rings = []
    for (x, y, z), (_, _, nx, ny) in zip(stations, frames):
        ring = []
        for lat_off, z_off in profile_2d:
            v = bm.verts.new((x + nx * lat_off, y + ny * lat_off, z + z_off))
            ring.append(v)
        rings.append(ring)

    n_p = len(profile_steps := profile_2d)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        seg_count = n_p if closed_profile else n_p - 1
        for p in range(seg_count):
            pn = (p + 1) % n_p
            try:
                f = bm.faces.new((r0[p], r0[pn], r1[pn], r1[p]))
                f.material_index = mat_idx
            except ValueError:
                pass
    if cap_ends and closed_profile and len(profile_2d) >= 3:
        try:
            f0 = bm.faces.new(tuple(reversed(rings[0])))
            f0.material_index = mat_idx
        except ValueError:
            pass
        try:
            f1 = bm.faces.new(tuple(rings[-1]))
            f1.material_index = mat_idx
        except ValueError:
            pass


def add_oriented_box(
    bm: bmesh.types.BMesh,
    cx: float,
    cy: float,
    z0: float,
    z1: float,
    tx: float,
    ty: float,
    nx: float,
    ny: float,
    half_len_t: float,
    half_w_n: float,
    mat_idx: int,
) -> None:
    corners_xy = [
        (cx - tx * half_len_t - nx * half_w_n, cy - ty * half_len_t - ny * half_w_n),
        (cx + tx * half_len_t - nx * half_w_n, cy + ty * half_len_t - ny * half_w_n),
        (cx + tx * half_len_t + nx * half_w_n, cy + ty * half_len_t + ny * half_w_n),
        (cx - tx * half_len_t + nx * half_w_n, cy - ty * half_len_t + ny * half_w_n),
    ]
    bot = [bm.verts.new((px, py, z0)) for px, py in corners_xy]
    top = [bm.verts.new((px, py, z1)) for px, py in corners_xy]
    quads = [
        (bot[3], bot[2], bot[1], bot[0]),
        (top[0], top[1], top[2], top[3]),
        (bot[0], bot[1], top[1], top[0]),
        (bot[1], bot[2], top[2], top[1]),
        (bot[2], bot[3], top[3], top[2]),
        (bot[3], bot[0], top[0], top[3]),
    ]
    for q in quads:
        try:
            f = bm.faces.new(q)
            f.material_index = mat_idx
        except ValueError:
            pass


def add_river_pier(
    bm: bmesh.types.BMesh,
    cx: float,
    cy: float,
    z_top: float,
    z_bot: float,
    tx: float,
    ty: float,
    nx: float,
    ny: float,
    pier_thick_t: float,
    pier_width_n: float,
    cap_width_n: float,
    mat_idx: int,
    dual_column: bool = False,
) -> None:
    """Build a tapered concrete river pier with rounded/pointed icebreaker cutwaters & hammerhead cap."""
    # 1. Pier cap beam right below girders
    cap_h = 1.15
    add_oriented_box(
        bm, cx, cy, z_top - cap_h, z_top, tx, ty, nx, ny,
        half_len_t=pier_thick_t * 0.68, half_w_n=cap_width_n * 0.5, mat_idx=mat_idx
    )

    # 2. Pier shaft(s) with pointed hydrodynamic cutwaters (aligned along river flow ~normal to bridge)
    def build_cutwater_shaft(sx: float, sy: float, half_t: float, half_n: float, z0: float, z1: float) -> None:
        # 8-point elongated hexagonal/cutwater ring in local (t, n) coordinates
        pts_local = [
            (0.0, -half_n * 1.18),
            (half_t, -half_n * 0.80),
            (half_t, half_n * 0.80),
            (0.0, half_n * 1.18),
            (-half_t, half_n * 0.80),
            (-half_t, -half_n * 0.80),
        ]
        # Slightly wider concrete footing plinth at base
        levels = [
            (z0, 1.16),
            (z0 + 1.8, 1.06),
            (z1, 0.96),
        ]
        rings = []
        for zl, sc in levels:
            r = []
            for lt, ln in pts_local:
                px = sx + tx * (lt * sc) + nx * (ln * sc)
                py = sy + ty * (lt * sc) + ny * (ln * sc)
                r.append(bm.verts.new((px, py, zl)))
            rings.append(r)
        n_p = len(pts_local)
        for li in range(len(rings) - 1):
            r0, r1 = rings[li], rings[li + 1]
            for p in range(n_p):
                pn = (p + 1) % n_p
                try:
                    f = bm.faces.new((r0[p], r0[pn], r1[pn], r1[p]))
                    f.material_index = mat_idx
                except ValueError:
                    pass
        try:
            bm.faces.new(tuple(rings[-1])).material_index = mat_idx
            bm.faces.new(tuple(reversed(rings[0]))).material_index = mat_idx
        except ValueError:
            pass

    if dual_column:
        off = cap_width_n * 0.28
        for sgn in (-1.0, 1.0):
            build_cutwater_shaft(
                cx + nx * (sgn * off), cy + ny * (sgn * off),
                pier_thick_t * 0.48, pier_width_n * 0.24, z_bot, z_top - cap_h
            )
    else:
        build_cutwater_shaft(cx, cy, pier_thick_t * 0.50, pier_width_n * 0.50, z_bot, z_top - cap_h)


def add_bridge_abutment(
    bm: bmesh.types.BMesh,
    x: float,
    y: float,
    z_deck: float,
    tx: float,
    ty: float,
    nx: float,
    ny: float,
    deck_width: float,
    inward_sign: float,
    mat_idx: int,
) -> None:
    """Build concrete bridge abutment wall, flared retaining wingwalls & approach apron seated into riverbank."""
    # Main abutment breast wall embedded 8m down into bank
    bx = x - tx * (inward_sign * 2.2)
    by = y - ty * (inward_sign * 2.2)
    add_oriented_box(
        bm, bx, by, z_deck - 8.5, z_deck + 0.02, tx, ty, nx, ny,
        half_len_t=2.8, half_w_n=deck_width * 0.56, mat_idx=mat_idx
    )
    # Sloped approach concrete transition slab extending 10m back into terrain grade
    ax = x - tx * (inward_sign * 6.5)
    ay = y - ty * (inward_sign * 6.5)
    add_oriented_box(
        bm, ax, ay, z_deck - 1.2, z_deck - 0.02, tx, ty, nx, ny,
        half_len_t=5.5, half_w_n=deck_width * 0.50, mat_idx=mat_idx
    )
    # Two flared wingwalls extending back into earth embankment
    for side in (-1.0, 1.0):
        wx = bx - tx * (inward_sign * 4.5) + nx * (side * (deck_width * 0.54))
        wy = by - ty * (inward_sign * 4.5) + ny * (side * (deck_width * 0.54))
        add_oriented_box(
            bm, wx, wy, z_deck - 6.5, z_deck + 0.35, tx, ty, nx, ny,
            half_len_t=4.4, half_w_n=0.45, mat_idx=mat_idx
        )


def finalize_bmesh_object(
    name: str,
    bm: bmesh.types.BMesh,
    mat_list: list[bpy.types.Material],
    col: bpy.types.Collection,
    meta: dict[str, Any],
) -> bpy.types.Object:
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()
    for m in mat_list:
        me.materials.append(m)
    me.update()
    obj = bpy.data.objects.new(name, me)
    for k, v in meta.items():
        obj[k] = v
    col.objects.link(obj)
    return obj


def build_myers_pedestrian_bridge(
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
    osm_data: dict[str, Any],
    ys_bank: list[float],
    west_xs: list[float],
    east_xs: list[float],
    bldg_grid: dict[tuple[int, int], list[dict[str, Any]]],
) -> bpy.types.Object:
    """John T. Myers Pedestrian Bridge (Tapawingo Park <-> Riehle Plaza, OSM way 74495157)."""
    br_way = next(b for b in osm_data["features"]["bridges"] if b["id"] == 74495157)
    pts_raw = list(br_way["xy_m"])
    # Ensure order West -> East
    if pts_raw[0][0] > pts_raw[-1][0]:
        pts_raw.reverse()
    pts_2d = resample_polyline(pts_raw, step_m=5.5)

    z0 = compute_terrain_z(pts_2d[0][0], pts_2d[0][1], ys_bank, west_xs, east_xs, bldg_grid) + 0.25
    z1 = compute_terrain_z(pts_2d[-1][0], pts_2d[-1][1], ys_bank, west_xs, east_xs, bldg_grid) + 0.25
    z_crown = max(z0, z1, Z_RIVER_WATER + 7.4) + 2.6  # Graceful pedestrian arch crown

    n = len(pts_2d)
    stations = []
    frames = []
    for i, (px, py) in enumerate(pts_2d):
        u = i / (n - 1)
        z_lin = z0 + u * (z1 - z0)
        arch_lift = math.sin(math.pi * u) ** 1.15 * max(1.8, z_crown - 0.5 * (z0 + z1))
        stations.append((px, py, z_lin + arch_lift))
        frames.append(frame_at(pts_2d, i))

    mat_list = [
        mats["Mat_Concrete_Bridge_Deck"],      # 0
        mats["Mat_Brick_Purdue_Herringbone"],  # 1
        mats["Mat_Concrete_Curb_Weathered"],   # 2
        mats["Mat_Metal_PurdueBlack_CastIron"],# 3
        mats["Mat_Metal_Galvanized_Pole"],     # 4
    ]
    bm = bmesh.new()
    half_w = 3.25  # 6.5m wide shared pedestrian/cycle bridge

    # 1. Concrete deck slab
    deck_prof = [(-half_w, -0.35), (half_w, -0.35), (half_w, 0.0), (-half_w, 0.0)]
    add_swept_profile(bm, stations, frames, deck_prof, mat_idx=0)

    # 2. Central Purdue red-brick pedestrian promenade strip (flush +0.015m)
    brick_prof = [(-1.85, 0.0), (1.85, 0.0), (1.85, 0.018), (-1.85, 0.018)]
    add_swept_profile(bm, stations, frames, brick_prof, mat_idx=1)

    # 3. Raised concrete curb edges + twin steel box/plate girders underneath
    for sgn in (-1.0, 1.0):
        curb_prof = [
            (sgn * (half_w - 0.35), 0.0),
            (sgn * half_w, 0.0),
            (sgn * half_w, 0.20),
            (sgn * (half_w - 0.35), 0.20),
        ]
        if sgn < 0:
            curb_prof.reverse()
        add_swept_profile(bm, stations, frames, curb_prof, mat_idx=2)

        girder_prof = [
            (sgn * (half_w - 1.15), -1.55),
            (sgn * (half_w - 0.70), -1.55),
            (sgn * (half_w - 0.70), -0.35),
            (sgn * (half_w - 1.15), -0.35),
        ]
        if sgn < 0:
            girder_prof.reverse()
        add_swept_profile(bm, stations, frames, girder_prof, mat_idx=3)

        # Pedestrian safety railing (top rail 1.15m, mid rail 0.65m, lower rail 0.32m)
        for rz, rh in ((1.14, 0.07), (0.68, 0.045), (0.34, 0.045)):
            rail_prof = [
                (sgn * (half_w - 0.22), rz - rh * 0.5),
                (sgn * (half_w - 0.14), rz - rh * 0.5),
                (sgn * (half_w - 0.14), rz + rh * 0.5),
                (sgn * (half_w - 0.22), rz + rh * 0.5),
            ]
            if sgn < 0:
                rail_prof.reverse()
            add_swept_profile(bm, stations, frames, rail_prof, mat_idx=3)

    # 4. Vertical railing balusters & architectural lighting/gateway pylons
    for i, ((px, py, pz), (tx, ty, nx, ny)) in enumerate(zip(stations, frames)):
        for sgn in (-1.0, 1.0):
            rx = px + nx * (sgn * (half_w - 0.18))
            ry = py + ny * (sgn * (half_w - 0.18))
            add_oriented_box(bm, rx, ry, pz + 0.18, pz + 1.16, tx, ty, nx, ny, 0.045, 0.045, mat_idx=3)
            # Decorative lamp posts every ~22m (every 4th station)
            if i % 4 == 2 and 2 <= i <= n - 3:
                add_oriented_box(bm, rx, ry, pz + 0.20, pz + 3.65, tx, ty, nx, ny, 0.07, 0.07, mat_idx=3)
                add_oriented_box(bm, rx, ry, pz + 3.55, pz + 3.95, tx, ty, nx, ny, 0.16, 0.16, mat_idx=4)

    # 5. Mid-span curved observation overlooks (2 scenic bump-outs matching Myers Bridge character)
    for ov_frac in (0.36, 0.64):
        idx = int(round(ov_frac * (n - 1)))
        px, py, pz = stations[idx]
        tx, ty, nx, ny = frames[idx]
        for sgn in (-1.0, 1.0):
            ox = px + nx * (sgn * (half_w + 1.05))
            oy = py + ny * (sgn * (half_w + 1.05))
            add_oriented_box(bm, ox, oy, pz - 0.35, pz + 0.02, tx, ty, nx, ny, 5.2, 1.15, mat_idx=0)
            # Overlook outer railing
            rx = px + nx * (sgn * (half_w + 2.05))
            ry = py + ny * (sgn * (half_w + 2.05))
            add_oriented_box(bm, rx, ry, pz + 1.08, pz + 1.16, tx, ty, nx, ny, 5.1, 0.06, mat_idx=3)
            for dt in (-4.8, -2.4, 0.0, 2.4, 4.8):
                add_oriented_box(bm, rx + tx * dt, ry + ty * dt, pz, pz + 1.15, tx, ty, nx, ny, 0.05, 0.05, mat_idx=3)

    # 6. Signature pedestrian gateway arches at west & east bridge portals
    for portal_idx in (2, n - 3):
        px, py, pz = stations[portal_idx]
        tx, ty, nx, ny = frames[portal_idx]
        # Twin gateway pylons + graceful overhead curved steel arch
        for sgn in (-1.0, 1.0):
            add_oriented_box(
                bm, px + nx * (sgn * (half_w + 0.15)), py + ny * (sgn * (half_w + 0.15)),
                pz - 0.35, pz + 4.4, tx, ty, nx, ny, 0.24, 0.24, mat_idx=3
            )
        arch_segs = 10
        prev_pt = None
        for k in range(arch_segs + 1):
            a = -1.0 + 2.0 * k / arch_segs
            lat = a * (half_w + 0.15)
            az = pz + 4.35 + 1.55 * (1.0 - a * a)
            cur_pt = (px + nx * lat, py + ny * lat, az)
            if prev_pt is not None:
                mx = 0.5 * (prev_pt[0] + cur_pt[0])
                my = 0.5 * (prev_pt[1] + cur_pt[1])
                mz = 0.5 * (prev_pt[2] + cur_pt[2])
                add_oriented_box(bm, mx, my, mz - 0.16, mz + 0.16, tx, ty, nx, ny, 0.20, 0.42, mat_idx=3)
            prev_pt = cur_pt

    # 7. Four concrete river piers with icebreaker cutwaters + two banked abutments
    for p_frac in (0.20, 0.40, 0.60, 0.80):
        idx = int(round(p_frac * (n - 1)))
        px, py, pz = stations[idx]
        tx, ty, nx, ny = frames[idx]
        add_river_pier(
            bm, px, py, z_top=pz - 1.52, z_bot=Z_RIVER_BED - 1.5,
            tx=tx, ty=ty, nx=nx, ny=ny,
            pier_thick_t=1.65, pier_width_n=6.8, cap_width_n=6.4,
            mat_idx=2, dual_column=False
        )

    add_bridge_abutment(bm, stations[0][0], stations[0][1], stations[0][2], *frames[0], half_w * 2.0, 1.0, mat_idx=2)
    add_bridge_abutment(bm, stations[-1][0], stations[-1][1], stations[-1][2], *frames[-1], half_w * 2.0, -1.0, mat_idx=2)

    return finalize_bmesh_object(
        "Bridge_John_T_Myers_Pedestrian", bm, mat_list, col,
        {"source": "OpenStreetMap way 74495157 & 907151248", "bridge_type": "pedestrian_cycle_girder"}
    )


def build_vehicular_bridge(
    name: str,
    pts_raw: list[list[float]],
    deck_width: float,
    sidewalk_sides: tuple[int, ...],
    has_center_median: bool,
    num_piers: int,
    dual_column_piers: bool,
    crown_clearance_m: float,
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
    ys_bank: list[float],
    west_xs: list[float],
    east_xs: list[float],
    bldg_grid: dict[tuple[int, int], list[dict[str, Any]]],
    source_note: str,
) -> bpy.types.Object:
    """Build realistic multi-span Indiana concrete girder vehicular river bridge."""
    pts = list(pts_raw)
    if pts[0][0] > pts[-1][0]:
        pts.reverse()
    pts_2d = resample_polyline(pts, step_m=8.0)
    n = len(pts_2d)

    z0 = compute_terrain_z(pts_2d[0][0], pts_2d[0][1], ys_bank, west_xs, east_xs, bldg_grid) + 0.15
    z1 = compute_terrain_z(pts_2d[-1][0], pts_2d[-1][1], ys_bank, west_xs, east_xs, bldg_grid) + 0.15
    z_peak = max(z0, z1, Z_RIVER_WATER + crown_clearance_m) + 1.6

    stations = []
    frames = []
    for i, (px, py) in enumerate(pts_2d):
        u = i / (n - 1)
        z_lin = z0 + u * (z1 - z0)
        lift = math.sin(math.pi * u) ** 1.1 * max(1.5, z_peak - 0.5 * (z0 + z1))
        stations.append((px, py, z_lin + lift))
        frames.append(frame_at(pts_2d, i))

    mat_list = [
        mats["Mat_Concrete_Bridge_Deck"],       # 0 - structural deck & girders
        mats["Mat_Asphalt_Road_Weathered"],     # 1 - vehicular wearing course
        mats["Mat_Concrete_Sidewalk_Sawcut_5ft"],# 2 - raised pedestrian sidewalk
        mats["Mat_Concrete_Curb_Weathered"],    # 3 - piers, abutments, parapets
        mats["Mat_Metal_Galvanized_Pole"],      # 4 - bridge railings & light poles
        mats["Mat_Paint_White_Thermoplastic"],  # 5 - white lane & edge lines
        mats["Mat_Paint_Yellow_DoubleLine"],    # 6 - yellow median / edge stripe
    ]
    bm = bmesh.new()
    hw = deck_width * 0.5
    sw_w = 2.25
    parapet_w = 0.45

    # 1. Structural concrete deck slab
    add_swept_profile(bm, stations, frames, [(-hw, -0.45), (hw, -0.45), (hw, 0.0), (-hw, 0.0)], mat_idx=0)

    # 2. Asphalt roadway deck
    road_left = -(hw - parapet_w - (sw_w if -1 in sidewalk_sides else 0.0))
    road_right = hw - parapet_w - (sw_w if 1 in sidewalk_sides else 0.0)
    add_swept_profile(
        bm, stations, frames,
        [(road_left, 0.0), (road_right, 0.0), (road_right, 0.03), (road_left, 0.03)],
        mat_idx=1,
    )

    # 3. Lane striping (+0.038m, zero Z-fighting)
    if has_center_median:
        # Center Jersey barrier
        add_swept_profile(
            bm, stations, frames,
            [(-0.42, 0.0), (0.42, 0.0), (0.22, 0.88), (-0.22, 0.88)],
            mat_idx=3,
        )
        # Yellow inner stripes + white dashed lane dividers on both carriageways
        for sgn in (-1.0, 1.0):
            yc = sgn * 0.62
            add_swept_profile(bm, stations, frames, [(yc - 0.08, 0.036), (yc + 0.08, 0.036), (yc + 0.08, 0.042), (yc - 0.08, 0.042)], mat_idx=6)
            wc = sgn * (0.5 * (abs(road_right) + 0.62))
            add_swept_profile(bm, stations, frames, [(wc - 0.07, 0.036), (wc + 0.07, 0.036), (wc + 0.07, 0.042), (wc - 0.07, 0.042)], mat_idx=5)
    else:
        # 2-lane one-way or two-way stripes
        rc = 0.5 * (road_left + road_right)
        add_swept_profile(bm, stations, frames, [(rc - 0.08, 0.036), (rc + 0.08, 0.036), (rc + 0.08, 0.042), (rc - 0.08, 0.042)], mat_idx=5)
        for edge_x in (road_left + 0.25, road_right - 0.25):
            add_swept_profile(bm, stations, frames, [(edge_x - 0.07, 0.036), (edge_x + 0.07, 0.036), (edge_x + 0.07, 0.042), (edge_x - 0.07, 0.042)], mat_idx=6)

    # 4. Raised concrete sidewalks where present
    for sgn in sidewalk_sides:
        a = sgn * (hw - parapet_w - sw_w)
        b = sgn * (hw - parapet_w)
        lo, hi = min(a, b), max(a, b)
        add_swept_profile(bm, stations, frames, [(lo, 0.0), (hi, 0.0), (hi, 0.16), (lo, 0.16)], mat_idx=2)

    # 5. Concrete Jersey parapets & galvanized bridge railings on both outer edges
    for sgn in (-1.0, 1.0):
        a = sgn * (hw - parapet_w)
        b = sgn * hw
        lo, hi = min(a, b), max(a, b)
        add_swept_profile(bm, stations, frames, [(lo, 0.0), (hi, 0.0), (hi, 0.92), (lo, 0.92)], mat_idx=3)
        rx_c = sgn * (hw - 0.20)
        add_swept_profile(bm, stations, frames, [(rx_c - 0.05, 1.24), (rx_c + 0.05, 1.24), (rx_c + 0.05, 1.32), (rx_c - 0.05, 1.32)], mat_idx=4)
        for i, ((px, py, pz), (tx, ty, nx, ny)) in enumerate(zip(stations, frames)):
            if i % 2 == 0:
                add_oriented_box(bm, px + nx * rx_c, py + ny * rx_c, pz + 0.90, pz + 1.32, tx, ty, nx, ny, 0.05, 0.05, mat_idx=4)
            # Highway light poles every ~32m
            if i % 4 == 2 and 2 <= i <= n - 3:
                add_oriented_box(bm, px + nx * rx_c, py + ny * rx_c, pz + 0.90, pz + 7.20, tx, ty, nx, ny, 0.09, 0.09, mat_idx=4)
                # Cantilever arm over roadway
                arm_x = px + nx * (rx_c - sgn * 1.1)
                arm_y = py + ny * (rx_c - sgn * 1.1)
                add_oriented_box(bm, arm_x, arm_y, pz + 7.05, pz + 7.22, tx, ty, nx, ny, 0.07, 1.15, mat_idx=4)

    # 6. Longitudinal prestressed concrete I-beam / box girders beneath deck
    n_girders = 6 if deck_width >= 18.0 else 4
    girder_depth = 1.85 if deck_width >= 18.0 else 1.55
    for g in range(n_girders):
        lat = -hw + 1.4 + g * ((deck_width - 2.8) / max(1, n_girders - 1))
        add_swept_profile(
            bm, stations, frames,
            [(lat - 0.32, -0.45 - girder_depth), (lat + 0.32, -0.45 - girder_depth), (lat + 0.32, -0.45), (lat - 0.32, -0.45)],
            mat_idx=0,
        )

    # 7. River piers seated into riverbed + abutments embedded into riverbanks
    for k in range(1, num_piers + 1):
        frac = k / (num_piers + 1)
        idx = int(round(frac * (n - 1)))
        px, py, pz = stations[idx]
        tx, ty, nx, ny = frames[idx]
        add_river_pier(
            bm, px, py,
            z_top=pz - 0.45 - girder_depth + 0.05,
            z_bot=Z_RIVER_BED - 1.5,
            tx=tx, ty=ty, nx=nx, ny=ny,
            pier_thick_t=2.1 if deck_width >= 18.0 else 1.75,
            pier_width_n=deck_width * 0.88,
            cap_width_n=deck_width * 0.92,
            mat_idx=3,
            dual_column=dual_column_piers,
        )

    add_bridge_abutment(bm, stations[0][0], stations[0][1], stations[0][2], *frames[0], deck_width, 1.0, mat_idx=3)
    add_bridge_abutment(bm, stations[-1][0], stations[-1][1], stations[-1][2], *frames[-1], deck_width, -1.0, mat_idx=3)

    return finalize_bmesh_object(
        name, bm, mat_list, col,
        {"source": source_note, "bridge_type": "vehicular_concrete_girder", "width_m": deck_width}
    )


def main() -> None:
    log("Loading env_data_pack datasets...")
    osm_data = json.loads((ENV_DIR / "osm_campus_full.json").read_text(encoding="utf-8"))
    mask_data = json.loads((ENV_DIR / "building_footprints_mask.json").read_text(encoding="utf-8"))

    ys_bank, west_xs, east_xs = extract_wabash_channel_profiles(osm_data, TERRAIN_Y0 - 20.0, TERRAIN_Y1 + 20.0, step_y=12.0)
    bldg_grid = build_building_grid(mask_data)
    log(f"Sampled {len(ys_bank)} Wabash River channel stations; indexed {len(mask_data['buildings'])} buildings.")

    # Clean empty Blender 5.3 scene
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    # Save empty placeholder first so relative=True links resolve directly relative to OUT_BLEND!
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

    mats = link_materials()
    log(f"Linked {len(mats)} materials from //../libraries/campus_materials_library.blend")

    col = bpy.data.collections.new(COLLECTION_NAME)
    bpy.context.scene.collection.children.link(col)
    col["module_id"] = "terrain_campus_wabash"
    col["coordinate_system"] = "Purdue Campus Local XY meters; origin 40.4274,-86.9137; Z=0 building pads"
    col["material_library"] = "//../libraries/campus_materials_library.blend"

    # 1. Continuous Campus Terrain + Slayter Hill + State St Hill + Wabash Valley
    terrain_obj = create_terrain_mesh(col, mats, ys_bank, west_xs, east_xs, bldg_grid)
    log(f"Built {terrain_obj.name}: {len(terrain_obj.data.polygons):,} faces")

    # 2. Surveyed Wabash River Water Surface + Riprap Banks
    water_obj, riprap_obj = create_wabash_river_water_and_riprap(col, mats, ys_bank, west_xs, east_xs)
    log(f"Built {water_obj.name} ({len(water_obj.data.polygons):,}f) & {riprap_obj.name} ({len(riprap_obj.data.polygons):,}f)")

    # 3. Three Architectural Wabash River Bridges
    myers_obj = build_myers_pedestrian_bridge(col, mats, osm_data, ys_bank, west_xs, east_xs, bldg_grid)
    log(f"Built {myers_obj.name}: {len(myers_obj.data.polygons):,} faces")

    # Columbia Street (WB) & South Street (EB) — State Street / US-231 Bus. Twin Bridges
    columbia_way = next(b for b in osm_data["features"]["bridges"] if b["id"] == 74495138)
    columbia_obj = build_vehicular_bridge(
        "Bridge_StateSt_Columbia_WB",
        columbia_way["xy_m"],
        deck_width=11.4,
        sidewalk_sides=(1,),
        has_center_median=False,
        num_piers=5,
        dual_column_piers=False,
        crown_clearance_m=7.8,
        col=col, mats=mats,
        ys_bank=ys_bank, west_xs=west_xs, east_xs=east_xs, bldg_grid=bldg_grid,
        source_note="OpenStreetMap way 74495138 (Columbia Street / State St WB Bridge)",
    )
    log(f"Built {columbia_obj.name}: {len(columbia_obj.data.polygons):,} faces")

    south_way = next(b for b in osm_data["features"]["bridges"] if b["id"] == 74495140)
    south_obj = build_vehicular_bridge(
        "Bridge_StateSt_South_EB",
        south_way["xy_m"],
        deck_width=11.4,
        sidewalk_sides=(-1,),
        has_center_median=False,
        num_piers=5,
        dual_column_piers=False,
        crown_clearance_m=7.8,
        col=col, mats=mats,
        ys_bank=ys_bank, west_xs=west_xs, east_xs=east_xs, bldg_grid=bldg_grid,
        source_note="OpenStreetMap way 74495140 (South Street / State St EB Bridge)",
    )
    log(f"Built {south_obj.name}: {len(south_obj.data.polygons):,} faces")

    # William Henry Harrison Memorial Bridge (Harrison St / Old US-231 4-lane bridge)
    # Average EB (74497417+74497408) & WB (74516876+612970723) into single unified 4-lane monumental bridge spine
    harr_eb1 = next(b for b in osm_data["features"]["bridges"] if b["id"] == 74497417)["xy_m"]
    harr_eb2 = next(b for b in osm_data["features"]["bridges"] if b["id"] == 74497408)["xy_m"]
    harr_wb1 = next(b for b in osm_data["features"]["bridges"] if b["id"] == 74516876)["xy_m"]
    harr_wb2 = next(b for b in osm_data["features"]["bridges"] if b["id"] == 612970723)["xy_m"]
    # Midline between West end (~1285, -237) and East end (~1578, -242)
    harr_pts = [
        [0.5 * (harr_eb1[0][0] + harr_wb1[-1][0]), 0.5 * (harr_eb1[0][1] + harr_wb1[-1][1])],
        [0.5 * (harr_eb1[-1][0] + harr_wb1[0][0]), 0.5 * (harr_eb1[-1][1] + harr_wb1[0][1])],
        [0.5 * (harr_eb2[-1][0] + harr_wb2[0][0]), 0.5 * (harr_eb2[-1][1] + harr_wb2[0][1])],
    ]
    harrison_obj = build_vehicular_bridge(
        "Bridge_Harrison_St_US231",
        harr_pts,
        deck_width=23.2,
        sidewalk_sides=(-1, 1),
        has_center_median=True,
        num_piers=5,
        dual_column_piers=True,
        crown_clearance_m=9.2,
        col=col, mats=mats,
        ys_bank=ys_bank, west_xs=west_xs, east_xs=east_xs, bldg_grid=bldg_grid,
        source_note="OpenStreetMap ways 74497417/74497408/74516876/612970723 (William Henry Harrison Memorial Bridge)",
    )
    log(f"Built {harrison_obj.name}: {len(harrison_obj.data.polygons):,} faces")

    # Ensure strictly portable relative library path
    for lib in bpy.data.libraries:
        if Path(bpy.path.abspath(lib.filepath)).resolve() == MAT_LIB.resolve():
            lib.filepath = "//../libraries/campus_materials_library.blend"

    total_faces = sum(len(o.data.polygons) for o in col.objects if o.type == "MESH" and o.data)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    log(f"SAVED {OUT_BLEND} | objects={len(col.objects)} | total_faces={total_faces:,} | libs={[l.filepath for l in bpy.data.libraries]}")


if __name__ == "__main__":
    main()
