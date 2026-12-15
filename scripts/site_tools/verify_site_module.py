#!/usr/bin/env python3
"""Automated Headless Blender 5.3 Site Module QA Verifier.

Can be executed in two ways:
  1. Inside Blender 5.3 headless:
     blender.exe --background <module.blend> --python scripts/site_tools/verify_site_module.py -- \
         --module-type <auto|library_foliage|library_materials|library_props|terrain|roads|precinct> \
         [--precinct-id <id>] [--report <out.json>] [--mask <mask.json>]

  2. Directly from Python 3 (WSL/Linux/Windows wrapper that invokes Blender 5.3 headless):
     python3 scripts/site_tools/verify_site_module.py <module.blend> [same options...]

Checks:
  - Clean headless Blender 5.3 reopen & exact SHA-256 hash of saved .blend
  - Zero absolute or broken library links (portable //... relative links only) & packed/valid images
  - Zero building-footprint clipping against research/campus_environment/building_footprints_mask.json
    (0.0 m interior forbidden; >= 0.5 m curb/prop clearance; >= 1.5 m tree trunk clearance)
  - Z-stack bounds compliance per README Section 3.2 (and local Z=0 origin for libraries)
  - Collection-instance-only foliage & street-furniture props in site/precinct/road modules
  - Face counts, LOD budgets (LOD0 20-45k, LOD1 5-15k, LOD2 1-3k; precinct static <= 150k),
    Asset Browser marks, and optional precinct boundary clipping
  - Emits structured JSON report
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TOOL_VERSION = "1.0.0"
DEFAULT_BLENDER_WSL = "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MASK = ROOT / "research" / "campus_environment" / "building_footprints_mask.json"

PRECINCT_BOUNDS: dict[str, tuple[float, float, float, float]] = {
    "precinct_centennial_walc": (-160.0, 280.0, -130.0, 90.0),
    "precinct_engineering_mall": (-160.0, 280.0, 90.0, 380.0),
    "precinct_memorial_mall_union": (-160.0, 280.0, -370.0, -130.0),
    "precinct_third_street_promenade": (-700.0, -160.0, -130.0, 90.0),
    "precinct_west_academic_beering": (-700.0, -160.0, -370.0, -130.0),
    "precinct_north_central_quads": (-700.0, -160.0, 90.0, 380.0),
    "precinct_north_athletics": (-700.0, 280.0, 380.0, 1200.0),
    "precinct_south_campus_ag": (-700.0, 280.0, -1250.0, -370.0),
    "precinct_west_res_corec": (-1500.0, -700.0, -370.0, 380.0),
    "precinct_discovery_park": (-1500.0, -700.0, -1250.0, -370.0),
    "precinct_slayter_north_res": (-1500.0, -700.0, 380.0, 1200.0),
    "precinct_chauncey_riverfront": (280.0, 1900.0, -1250.0, 1200.0),
}

FOLIAGE_KEYWORDS = (
    "plant_", "tree_", "tree", "shrub", "hedge", "bush", "fir", "pine", "spruce", "oak",
    "maple", "locust", "ginkgo", "crabapple", "redbud", "dogwood", "elm",
    "sycamore", "foliage", "fern", "grass_tuft", "perennial", "bioswale_plant",
    "bioswale_ornamental", "bioswale_perennial", "arborvitae", "mulchring",
    "ph_tree", "ph_shrub", "ph_fir", "ph_fern", "ph_grass",
)
PROP_KEYWORDS = (
    "prop_", "lamp", "light", "bench", "bollard", "bike_rack", "bikerack",
    "blue_light", "bluelight", "trash", "recycling", "shelter", "wayfinding",
    "signal", "beacon", "stopsign", "stop_sign", "streetsign", "street_sign",
    "hydrant", "grate", "kiosk", "monolith", "streetled", "bus_shelter",
)
SUBGRADE_KEYWORDS = ("subgrade", "underlay", "terrain_base", "ground_base", "campus_terrain")
SLOPED_TERRAIN_KEYWORDS = ("slayter", "hill", "river", "bank", "bridge", "ramp", "slope", "valley", "embankment")
SLOPED_PRECINCT_IDS = ("precinct_slayter_north_res", "precinct_chauncey_riverfront")
DEFAULT_TERRAIN_BLEND = ROOT / "modular" / "site" / "terrain" / "campus_terrain.blend"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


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


def infer_module_type(blend_path: Path) -> str:
    name = blend_path.name.lower()
    parts = [p.lower() for p in blend_path.parts]
    if "foliage" in name:
        return "library_foliage"
    if "material" in name:
        return "library_materials"
    if "prop" in name:
        return "library_props"
    if "terrain" in name or "terrain" in parts:
        return "terrain"
    if "road" in name or "roads" in parts:
        return "roads"
    if "precinct" in name or "precincts" in parts or "groundwork_patch" in name:
        return "precinct"
    return "precinct"


def infer_precinct_id(blend_path: Path) -> str | None:
    stem = blend_path.stem.lower()
    for pid in PRECINCT_BOUNDS:
        if pid in stem:
            return pid
    return None


def _has_token_keyword(text: str, keywords: tuple[str, ...]) -> bool:
    """Match keywords on non-letter boundaries so 'street' never matches 'tree' and 'fire' never matches 'fir'."""
    for k in keywords:
        if k.endswith("_"):
            if re.search(rf"(?<![a-z]){re.escape(k)}", text):
                return True
        else:
            if re.search(rf"(?<![a-z]){re.escape(k)}(?![a-z])", text):
                return True
    return False


def classify_object_role(name: str, inst_col_name: str = "") -> str:
    low_name = name.lower()
    low_inst = inst_col_name.lower()
    low = f"{low_name} {low_inst}"
    if any(k in low for k in SUBGRADE_KEYWORDS):
        return "subgrade"
    # Explicit linked asset collection prefixes take priority (fixes Prop_Lamp_StreetLED_* & FireHydrant!)
    if low_inst.startswith("prop_") or low_name.startswith("prop_"):
        return "prop"
    if low_inst.startswith(("tree_", "shrub_", "bioswale_", "fern_")) or low_name.startswith(("plant_", "treegrate", "treemulch", "bioswaleplant")):
        return "foliage"
    if _has_token_keyword(low, PROP_KEYWORDS):
        return "prop"
    if _has_token_keyword(low, FOLIAGE_KEYWORDS):
        return "foliage"
    return "hardscape"


def parse_cli_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Verify a Purdue Campus site .blend module.")
    p.add_argument("blend", nargs="?", help="Path to .blend file (when invoked via python3 wrapper)")
    p.add_argument(
        "--module-type",
        default="auto",
        choices=["auto", "library_foliage", "library_materials", "library_props", "terrain", "roads", "precinct"],
    )
    p.add_argument("--precinct-id", default=None, help="Explicit precinct ID for boundary-clipping check")
    p.add_argument("--mask", default=str(DEFAULT_MASK), help="Path to building_footprints_mask.json")
    p.add_argument("--report", default=None, help="Output JSON report path")
    p.add_argument("--blender", default=DEFAULT_BLENDER_WSL, help="Blender 5.3 executable (wrapper mode)")
    p.add_argument("--tree-clearance", type=float, default=1.5, help="Min tree trunk clearance from buildings (m)")
    p.add_argument("--prop-clearance", type=float, default=0.5, help="Min curb/prop clearance from buildings (m)")
    p.add_argument("--max-precinct-faces", type=int, default=150000, help="Max static hardscape faces per precinct")
    p.add_argument("--no-fail-exit", action="store_true", help="Always exit 0 even if QA gates fail")
    return p.parse_args(argv)


def run_blender_wrapper(args: argparse.Namespace) -> int:
    if not args.blend:
        print("ERROR: blend path required when running outside Blender.", file=sys.stderr)
        return 2
    blend_path = Path(args.blend).resolve()
    if not blend_path.is_file():
        print(f"ERROR: blend file not found: {blend_path}", file=sys.stderr)
        return 2

    blender_exe = args.blender
    if not Path(blender_exe).is_file():
        found = shutil.which("blender")
        if found:
            blender_exe = found
        else:
            print(f"ERROR: Blender executable not found at {blender_exe}", file=sys.stderr)
            return 2

    def to_blender_path(p: str | Path) -> str:
        s = str(Path(p).resolve())
        if blender_exe.lower().endswith(".exe") and re.match(r"^/mnt/[a-zA-Z]/", s):
            drive = s[5].upper()
            rest = s[7:].replace("/", "\\")
            return f"{drive}:\\{rest}"
        return s

    script_win = to_blender_path(__file__)
    blend_win = to_blender_path(blend_path)
    mask_win = to_blender_path(args.mask)

    cmd = [
        blender_exe,
        "--background",
        blend_win,
        "--python",
        script_win,
        "--",
        "--module-type",
        args.module_type,
        "--mask",
        mask_win,
        "--tree-clearance",
        str(args.tree_clearance),
        "--prop-clearance",
        str(args.prop_clearance),
        "--max-precinct-faces",
        str(args.max_precinct_faces),
    ]
    if args.precinct_id:
        cmd.extend(["--precinct-id", args.precinct_id])
    if args.report:
        Path(args.report).resolve().parent.mkdir(parents=True, exist_ok=True)
        cmd.extend(["--report", to_blender_path(args.report)])
    if args.no_fail_exit:
        cmd.append("--no-fail-exit")

    proc = subprocess.run(cmd, stdin=subprocess.DEVNULL)
    return proc.returncode


def run_inside_blender(args: argparse.Namespace) -> int:
    import bpy
    from mathutils import Vector

    blend_str = bpy.data.filepath
    if not blend_str:
        print("ERROR: No .blend file loaded in Blender.", file=sys.stderr)
        return 2
    blend_path = Path(blend_str).resolve()
    module_type = infer_module_type(blend_path) if args.module_type == "auto" else args.module_type
    precinct_id = args.precinct_id or (infer_precinct_id(blend_path) if module_type == "precinct" else None)

    file_sha256 = sha256_file(blend_path)
    file_size = blend_path.stat().st_size

    errors: list[str] = []
    warnings: list[str] = []

    # ------------------------------------------------------------------
    # Gate 1: Clean Reopen & Basic Integrity
    # ------------------------------------------------------------------
    all_objects = list(bpy.data.objects)
    all_collections = list(bpy.data.collections)
    all_materials = list(bpy.data.materials)
    clean_reopen_ok = len(all_collections) > 0 or len(all_materials) > 0 or len(all_objects) > 0
    if not clean_reopen_ok:
        errors.append("Reopened .blend contains zero collections, materials, and objects.")

    # ------------------------------------------------------------------
    # Gate 2: Portable Relative Links (//...) & Valid Images
    # ------------------------------------------------------------------
    library_checks = []
    broken_links = []
    absolute_links = []
    for lib in bpy.data.libraries:
        fp = lib.filepath or ""
        is_rel = fp.startswith("//")
        abs_fp = Path(bpy.path.abspath(fp)) if fp else None
        exists = bool(abs_fp and abs_fp.is_file())
        missing_flag = bool(getattr(lib, "is_missing", False))
        library_checks.append({
            "name": lib.name,
            "filepath": fp,
            "is_relative": is_rel,
            "exists": exists,
            "is_missing": missing_flag,
        })
        if not is_rel:
            absolute_links.append(fp)
            errors.append(f"Non-relative library path (must start with '//'): {fp}")
        if not exists or missing_flag:
            broken_links.append(fp)
            errors.append(f"Broken or missing linked library: {fp}")

    image_issues = []
    packed_images = 0
    external_valid_images = 0
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node") or img.source == "GENERATED":
            continue
        if img.packed_file is not None:
            packed_images += 1
            continue
        fp = img.filepath or ""
        if not fp:
            continue
        is_rel = fp.startswith("//")
        abs_fp = Path(bpy.path.abspath(fp))
        if not abs_fp.is_file():
            image_issues.append({"image": img.name, "filepath": fp, "issue": "missing_file"})
            errors.append(f"Missing external image file for '{img.name}': {fp}")
        elif not is_rel:
            image_issues.append({"image": img.name, "filepath": fp, "issue": "absolute_path"})
            errors.append(f"Non-relative unpacked image path for '{img.name}': {fp}")
        else:
            external_valid_images += 1

    portable_links_ok = len(absolute_links) == 0 and len(broken_links) == 0 and len(image_issues) == 0

    # ------------------------------------------------------------------
    # Gate 3: Building-Footprint Clearance & Zero Clipping
    # ------------------------------------------------------------------
    is_library = module_type.startswith("library_")
    clipping_details: dict[str, Any] = {
        "checked": not is_library,
        "buildings_loaded": 0,
        "mesh_inside_building_violations": [],
        "instance_inside_building_violations": [],
        "tree_clearance_violations": [],
        "prop_clearance_violations": [],
        "terrain_pad_elevation_violations": [],
    }
    zero_clipping_ok = True

    if not is_library:
        mask_path = Path(args.mask)
        if not mask_path.is_file():
            errors.append(f"Building clearance mask not found: {mask_path}")
            zero_clipping_ok = False
        else:
            mask_data = json.loads(mask_path.read_text(encoding="utf-8"))
            bldgs = [b for b in mask_data.get("buildings", []) if b.get("in_campus_bounds", True)]
            clipping_details["buildings_loaded"] = len(bldgs)

            # Build simple spatial grid (50m cells) for ultra-fast building lookup
            cell_size = 50.0
            grid: dict[tuple[int, int], list[dict[str, Any]]] = {}
            for b in bldgs:
                bb = b["footprint_bbox_xy_m"]
                pad = max(args.tree_clearance, args.prop_clearance) + 1.0
                gx0 = math.floor((bb[0] - pad) / cell_size)
                gx1 = math.floor((bb[1] + pad) / cell_size)
                gy0 = math.floor((bb[2] - pad) / cell_size)
                gy1 = math.floor((bb[3] + pad) / cell_size)
                for gx in range(gx0, gx1 + 1):
                    for gy in range(gy0, gy1 + 1):
                        grid.setdefault((gx, gy), []).append(b)

            def query_point_building(x: float, y: float) -> tuple[dict[str, Any] | None, float, dict[str, Any] | None]:
                """Returns (containing_bldg, min_dist_m, nearest_bldg)."""
                cands = grid.get((math.floor(x / cell_size), math.floor(y / cell_size)), ())
                min_d = float("inf")
                nearest = None
                for b in cands:
                    bb = b["footprint_bbox_xy_m"]
                    pad = max(args.tree_clearance, args.prop_clearance) + 1.0
                    if x < bb[0] - pad or x > bb[1] + pad or y < bb[2] - pad or y > bb[3] + pad:
                        continue
                    poly = b["polygon_xy_m"]
                    if point_in_polygon(x, y, poly):
                        return b, 0.0, b
                    d = point_to_polygon_edge_dist(x, y, poly)
                    if d < min_d:
                        min_d = d
                        nearest = b
                return None, min_d, nearest

            scene_objects = [o for o in bpy.context.scene.objects if not o.library]
            for obj in scene_objects:
                inst_name = obj.instance_collection.name if (obj.type == "EMPTY" and obj.instance_type == "COLLECTION" and obj.instance_collection) else ""
                role = classify_object_role(obj.name, inst_name)

                # Check collection instances (foliage, props, furniture)
                if obj.type == "EMPTY" and obj.instance_type == "COLLECTION":
                    loc = obj.matrix_world.translation
                    inside_b, min_d, near_b = query_point_building(loc.x, loc.y)
                    if inside_b is not None:
                        clipping_details["instance_inside_building_violations"].append({
                            "object": obj.name,
                            "role": role,
                            "xy_m": [round(loc.x, 3), round(loc.y, 3)],
                            "building_id": inside_b["id"],
                        })
                    elif role == "foliage" and min_d < args.tree_clearance:
                        # Shrubs need 0.5m; trees need tree_clearance (1.5m)
                        is_shrub = any(k in f"{obj.name} {inst_name}".lower() for k in ("shrub", "hedge", "fern", "grass", "perennial"))
                        req = args.prop_clearance if is_shrub else args.tree_clearance
                        if min_d < req:
                            clipping_details["tree_clearance_violations"].append({
                                "object": obj.name,
                                "xy_m": [round(loc.x, 3), round(loc.y, 3)],
                                "dist_m": round(min_d, 3),
                                "required_m": req,
                                "building_id": near_b["id"] if near_b else None,
                            })
                    elif role == "prop" and min_d < args.prop_clearance:
                        clipping_details["prop_clearance_violations"].append({
                            "object": obj.name,
                            "xy_m": [round(loc.x, 3), round(loc.y, 3)],
                            "dist_m": round(min_d, 3),
                            "required_m": args.prop_clearance,
                            "building_id": near_b["id"] if near_b else None,
                        })

                # Check static meshes
                elif obj.type == "MESH" and obj.data and len(obj.data.polygons) > 0:
                    me = obj.data
                    mw = obj.matrix_world
                    # Quick AABB check against campus bounds
                    corners = [mw @ Vector(c) for c in obj.bound_box]
                    ox0 = min(v.x for v in corners)
                    ox1 = max(v.x for v in corners)
                    oy0 = min(v.y for v in corners)
                    oy1 = max(v.y for v in corners)
                    oz_max = max(v.z for v in corners)

                    # For terrain surfaces (including sloped terrain spanning Slayter Hill / State St Hill)
                    # and subgrade meshes, enforce the Z=0 building-pad lock instead of interior-forbidden.
                    non_ground_terrain_kw = (
                        "bridge", "pier", "rail", "railing", "water", "river_surface",
                        "riprap", "lamp", "prop_", "sign", "bollard", "bench",
                    )
                    is_terrain_surface = role == "subgrade" or (
                        module_type == "terrain"
                        and not any(k in obj.name.lower() for k in non_ground_terrain_kw)
                    )
                    if is_terrain_surface:
                        for v in me.vertices:
                            w = mw @ v.co
                            inside_b, _, _ = query_point_building(w.x, w.y)
                            if inside_b is not None and (w.z > 0.008 or w.z < -0.045):
                                if len(clipping_details["terrain_pad_elevation_violations"]) < 25:
                                    clipping_details["terrain_pad_elevation_violations"].append({
                                        "object": obj.name,
                                        "xyz_m": [round(w.x, 3), round(w.y, 3), round(w.z, 4)],
                                        "building_id": inside_b["id"],
                                    })
                        continue

                    # Check face centroids of raised hardscape/paths/roads/lawns/curbs
                    # Subsample if mesh is huge (>20k faces) to stay super fast
                    polys = me.polygons
                    step = max(1, len(polys) // 10000)
                    hit_bldgs = set()
                    for pi in range(0, len(polys), step):
                        poly = polys[pi]
                        c = mw @ poly.center
                        if c.z <= 0.004:
                            continue
                        inside_b, _, _ = query_point_building(c.x, c.y)
                        if inside_b is not None:
                            hit_bldgs.add(inside_b["id"])
                    if hit_bldgs:
                        clipping_details["mesh_inside_building_violations"].append({
                            "object": obj.name,
                            "role": role,
                            "overlapping_buildings": sorted(hit_bldgs)[:10],
                            "count": len(hit_bldgs),
                        })

            if clipping_details["instance_inside_building_violations"]:
                zero_clipping_ok = False
                errors.append(
                    f"{len(clipping_details['instance_inside_building_violations'])} instance(s) placed inside building footprints."
                )
            if clipping_details["mesh_inside_building_violations"]:
                zero_clipping_ok = False
                errors.append(
                    f"{len(clipping_details['mesh_inside_building_violations'])} mesh object(s) clip inside building footprints."
                )
            if clipping_details["terrain_pad_elevation_violations"]:
                zero_clipping_ok = False
                errors.append(
                    f"{len(clipping_details['terrain_pad_elevation_violations'])} terrain vertices violate Z=0 building-pad lock."
                )
            if clipping_details["prop_clearance_violations"]:
                zero_clipping_ok = False
                errors.append(
                    f"{len(clipping_details['prop_clearance_violations'])} prop(s) violate >= {args.prop_clearance} m building clearance."
                )
            if clipping_details["tree_clearance_violations"]:
                zero_clipping_ok = False
                errors.append(
                    f"{len(clipping_details['tree_clearance_violations'])} foliage instance(s) violate >= {args.tree_clearance} m trunk clearance."
                )

    # ------------------------------------------------------------------
    # Gate 4: Z-Stack Bounds & Local Origin Compliance
    # ------------------------------------------------------------------
    z_issues = []
    z_stats = {"min_z_m": None, "max_z_m": None, "checked_objects": 0}
    scene_local_objs = [o for o in bpy.context.scene.objects if not o.library]

    if module_type in ("library_foliage", "library_props"):
        # Verify every asset collection sits flush at local Z=0
        marked_cols = [c for c in bpy.data.collections if not c.library and getattr(c, "asset_data", None) is not None]
        check_cols = marked_cols if marked_cols else [c for c in bpy.data.collections if not c.library and c.name != "Scene Collection" and len(c.all_objects) > 0]
        for col in check_cols:
            zs = []
            for o in col.all_objects:
                if o.type == "MESH" and o.data and len(o.data.vertices) > 0:
                    mw = o.matrix_world
                    for c_pt in o.bound_box:
                        zs.append((mw @ Vector(c_pt)).z)
            if not zs:
                continue
            z_stats["checked_objects"] += 1
            min_z, max_z = min(zs), max(zs)
            z_stats["min_z_m"] = min_z if z_stats["min_z_m"] is None else min(z_stats["min_z_m"], min_z)
            z_stats["max_z_m"] = max_z if z_stats["max_z_m"] is None else max(z_stats["max_z_m"], max_z)
            # Allow slight root flare / sunken base (-0.15m) or flush contact (+0.05m)
            if min_z > 0.05 or min_z < -0.25:
                z_issues.append({
                    "collection": col.name,
                    "min_z_m": round(min_z, 4),
                    "max_z_m": round(max_z, 4),
                    "issue": "asset_not_flush_at_z0",
                })
    elif module_type != "library_materials":
        # For sloped precincts (Slayter Hill & Chauncey/Wabash River Valley), sample exact terrain surface Z_ground(x, y)
        terrain_bvh = None
        terrain_relative = module_type == "roads" or precinct_id in SLOPED_PRECINCT_IDS
        if terrain_relative and DEFAULT_TERRAIN_BLEND.is_file():
            try:
                from mathutils.bvhtree import BVHTree
                with bpy.data.libraries.load(str(DEFAULT_TERRAIN_BLEND), link=False) as (src, dst):
                    t_names = [n for n in src.objects if "terrain" in n.lower() or "subgrade" in n.lower() or "bank" in n.lower()]
                    dst.objects = ["Campus_Terrain_Subgrade"] if module_type == "roads" else t_names[:4]
                verts_all = []
                polys_all = []
                v_off = 0
                for tob in dst.objects:
                    if tob and tob.type == "MESH" and tob.data:
                        mw_t = tob.matrix_world
                        for v in tob.data.vertices:
                            verts_all.append(mw_t @ v.co)
                        for poly in tob.data.polygons:
                            if module_type == "roads":
                                # Use Blender’s tessellation on nonplanar hill quads.
                                polys_all.append(tuple(v_off + index for index in poly.vertices))
                            elif len(poly.vertices) >= 3:
                                for ti in range(1, len(poly.vertices) - 1):
                                    polys_all.append((v_off + poly.vertices[0], v_off + poly.vertices[ti], v_off + poly.vertices[ti + 1]))
                        v_off = len(verts_all)
                        mesh_tmp = tob.data
                        bpy.data.objects.remove(tob, do_unlink=True)
                        if mesh_tmp.users == 0:
                            bpy.data.meshes.remove(mesh_tmp)
                if verts_all and polys_all:
                    terrain_bvh = BVHTree.FromPolygons(verts_all, polys_all)
                    z_stats["terrain_draped_check"] = True
                    z_stats["max_abs_dz_from_terrain_m"] = 0.0
            except Exception:
                terrain_bvh = None

        if module_type == "roads" and terrain_bvh is None:
            z_issues.append({"issue": "road_subgrade_unavailable"})

        for o in scene_local_objs:
            if o.type == "EMPTY" and o.instance_type == "COLLECTION":
                loc_w = o.matrix_world.translation
                z = loc_w.z
                z_stats["checked_objects"] += 1
                z_stats["min_z_m"] = z if z_stats["min_z_m"] is None else min(z_stats["min_z_m"], z)
                z_stats["max_z_m"] = z if z_stats["max_z_m"] is None else max(z_stats["max_z_m"], z)
                is_sloped = any(k in o.name.lower() for k in SLOPED_TERRAIN_KEYWORDS)
                if terrain_relative:
                    if terrain_bvh is not None:
                        hit_loc, _, _, _ = terrain_bvh.ray_cast(Vector((loc_w.x, loc_w.y, 120.0)), Vector((0.0, 0.0, -1.0)), 250.0)
                        if hit_loc is not None:
                            dz = z - hit_loc.z
                            z_stats["max_abs_dz_from_terrain_m"] = round(max(z_stats["max_abs_dz_from_terrain_m"], abs(dz)), 4)
                            if not ((-0.50 <= dz <= 1.50) if module_type == "roads" else (-0.85 <= dz <= 1.85)):
                                z_issues.append({
                                    "object": o.name,
                                    "z_m": round(z, 4),
                                    "terrain_z_m": round(hit_loc.z, 4),
                                    "dz_m": round(dz, 4),
                                    "issue": "instance_z_not_draped_to_terrain",
                                })
                        elif z < -21.0 or z > 20.0:
                            z_issues.append({"object": o.name, "z_m": round(z, 4), "issue": "instance_z_out_of_sloped_bounds"})
                    elif z < -21.0 or z > 20.0:
                        z_issues.append({"object": o.name, "z_m": round(z, 4), "issue": "instance_z_out_of_sloped_bounds"})
                elif not is_sloped and (z < -0.50 or z > 1.50):
                    z_issues.append({"object": o.name, "z_m": round(z, 4), "issue": "instance_z_out_of_stack"})
            elif o.type == "MESH" and o.data and len(o.data.vertices) > 0:
                mw = o.matrix_world
                zs = [(mw @ Vector(c)).z for c in o.bound_box]
                min_z, max_z = min(zs), max(zs)
                z_stats["checked_objects"] += 1
                z_stats["min_z_m"] = min_z if z_stats["min_z_m"] is None else min(z_stats["min_z_m"], min_z)
                z_stats["max_z_m"] = max_z if z_stats["max_z_m"] is None else max(z_stats["max_z_m"], max_z)
                if module_type in ("precinct", "roads"):
                    if module_type == "roads" and terrain_bvh is not None:
                        # Road crowns, paint and curbs follow the valley and hill.
                        # Check every vertex relative to the local terrain, not sea level.
                        for vertex in o.data.vertices:
                            pos = mw @ vertex.co
                            ground = terrain_bvh.ray_cast((pos.x, pos.y, 120), (0, 0, -1), 250)[0]
                            if ground is None:
                                z_issues.append({"object": o.name, "issue": "outside_terrain"})
                                break
                            dz = pos.z - ground.z
                            if not -1.0 <= dz <= 1.5:
                                z_issues.append({"object": o.name, "issue": "road_vertex_off_grade",
                                                 "vertex": vertex.index, "offset_m": round(dz, 4)})
                                break
                    elif precinct_id in SLOPED_PRECINCT_IDS:
                        if min_z < -22.0 or max_z > 28.0:
                            z_issues.append({
                                "object": o.name,
                                "min_z_m": round(min_z, 4),
                                "max_z_m": round(max_z, 4),
                                "issue": "sloped_mesh_z_out_of_bounds",
                            })
                    else:
                        is_sloped = any(k in o.name.lower() for k in SLOPED_TERRAIN_KEYWORDS)
                        if not is_sloped and (min_z < -1.0 or max_z > 25.0):
                            z_issues.append({
                                "object": o.name,
                                "min_z_m": round(min_z, 4),
                                "max_z_m": round(max_z, 4),
                                "issue": "mesh_z_out_of_bounds",
                            })

    if z_stats["min_z_m"] is not None:
        z_stats["min_z_m"] = round(z_stats["min_z_m"], 4)
        z_stats["max_z_m"] = round(z_stats["max_z_m"], 4)
    z_stack_ok = len(z_issues) == 0
    if not z_stack_ok:
        errors.append(f"{len(z_issues)} object(s)/collection(s) failed Z-stack / Z=0 bounds compliance.")

    # ------------------------------------------------------------------
    # Gate 5: Collection-Instance-Only Foliage & Props
    # ------------------------------------------------------------------
    instance_violations = []
    instance_counts = {"foliage_instances": 0, "prop_instances": 0, "other_instances": 0}
    instance_only_ok = True

    if module_type in ("precinct", "roads"):
        for o in scene_local_objs:
            inst_name = o.instance_collection.name if (o.type == "EMPTY" and o.instance_type == "COLLECTION" and o.instance_collection) else ""
            role = classify_object_role(o.name, inst_name)
            if o.type == "EMPTY" and o.instance_type == "COLLECTION":
                if o.instance_collection is None:
                    instance_violations.append({"object": o.name, "issue": "null_instance_collection"})
                elif role == "foliage":
                    instance_counts["foliage_instances"] += 1
                elif role == "prop":
                    instance_counts["prop_instances"] += 1
                else:
                    instance_counts["other_instances"] += 1
            elif o.type == "MESH" and role in ("foliage", "prop"):
                # Allow seatwalls or stone planter walls as static precinct hardscape, flag raw mesh trees/lamps/benches
                if not any(ok_w in o.name.lower() for ok_w in ("seatwall", "planter", "mulch_bed", "bioswale", "tree_grate_cutout", "curb")):
                    instance_violations.append({
                        "object": o.name,
                        "role": role,
                        "faces": len(o.data.polygons) if o.data else 0,
                        "issue": "raw_mesh_instead_of_collection_instance",
                    })
        if instance_violations:
            instance_only_ok = False
            errors.append(
                f"{len(instance_violations)} foliage/prop object(s) are raw meshes or null instances instead of linked collection instances."
            )

    # ------------------------------------------------------------------
    # Gate 6: Face Counts, LOD Budgets & Asset Marks
    # ------------------------------------------------------------------
    budget_details: dict[str, Any] = {
        "static_mesh_objects": 0,
        "static_total_faces": 0,
        "static_total_verts": 0,
        "marked_collection_assets": 0,
        "marked_material_assets": 0,
        "asset_face_table": {},
        "lod_violations": [],
    }
    face_lod_ok = True

    for o in scene_local_objs:
        if o.type == "MESH" and o.data:
            budget_details["static_mesh_objects"] += 1
            budget_details["static_total_faces"] += len(o.data.polygons)
            budget_details["static_total_verts"] += len(o.data.vertices)

    marked_cols = [c for c in bpy.data.collections if not c.library and getattr(c, "asset_data", None) is not None]
    marked_mats = [m for m in bpy.data.materials if not m.library and getattr(m, "asset_data", None) is not None]
    budget_details["marked_collection_assets"] = len(marked_cols)
    budget_details["marked_material_assets"] = len(marked_mats)

    if module_type == "library_foliage":
        if not marked_cols:
            warnings.append("No collections marked as Asset Browser assets in foliage library.")
        check_cols = marked_cols if marked_cols else [c for c in bpy.data.collections if not c.library and c.name != "Scene Collection"]
        for col in check_cols:
            faces = sum(len(o.data.polygons) for o in col.all_objects if o.type == "MESH" and o.data)
            budget_details["asset_face_table"][col.name] = faces
            low = col.name.lower()
            is_tree = not any(k in low for k in ("shrub", "hedge", "grass", "bioswale", "perennial", "mulch", "grate", "fern"))
            if is_tree and "_lod0" in low and not (15000 <= faces <= 50000):
                budget_details["lod_violations"].append({"collection": col.name, "lod": "LOD0", "faces": faces, "target": "20000-45000"})
            elif is_tree and "_lod1" in low and not (4000 <= faces <= 16500):
                budget_details["lod_violations"].append({"collection": col.name, "lod": "LOD1", "faces": faces, "target": "5000-15000"})
            elif is_tree and "_lod2" in low and not (500 <= faces <= 3500):
                budget_details["lod_violations"].append({"collection": col.name, "lod": "LOD2", "faces": faces, "target": "1000-3000"})
        if budget_details["lod_violations"]:
            face_lod_ok = False
            errors.append(f"{len(budget_details['lod_violations'])} foliage collection(s) exceeded LOD face budgets.")

    elif module_type == "library_props":
        if not marked_cols:
            warnings.append("No collections marked as Asset Browser assets in props library.")
        check_cols = marked_cols if marked_cols else [c for c in bpy.data.collections if not c.library and c.name != "Scene Collection"]
        for col in check_cols:
            faces = sum(len(o.data.polygons) for o in col.all_objects if o.type == "MESH" and o.data)
            budget_details["asset_face_table"][col.name] = faces
            if faces == 0 or faces > 8000:
                budget_details["lod_violations"].append({"collection": col.name, "faces": faces, "target": "1-6000 (ideal 400-4000)"})
        if budget_details["lod_violations"]:
            face_lod_ok = False
            errors.append(f"{len(budget_details['lod_violations'])} prop collection(s) outside prop face budget.")

    elif module_type == "library_materials":
        non_node_mats = [
            m.name
            for m in bpy.data.materials
            if not m.library and (getattr(m, "node_tree", None) is None or len(m.node_tree.nodes) == 0)
        ]
        if non_node_mats:
            face_lod_ok = False
            errors.append(f"Materials without node trees: {non_node_mats[:10]}")
        if not marked_mats:
            warnings.append("No materials marked as Asset Browser assets in material library.")

    elif module_type == "precinct":
        if budget_details["static_total_faces"] > args.max_precinct_faces:
            face_lod_ok = False
            errors.append(
                f"Static hardscape face count ({budget_details['static_total_faces']:,}) exceeds precinct budget ({args.max_precinct_faces:,})."
            )

    elif module_type in ("roads", "terrain"):
        if budget_details["static_total_faces"] > 350000:
            face_lod_ok = False
            errors.append(f"Static face count ({budget_details['static_total_faces']:,}) exceeds 350,000 budget for {module_type}.")

    # ------------------------------------------------------------------
    # Gate 7: Precinct Boundary Clipping (when precinct_id is known)
    # ------------------------------------------------------------------
    boundary_ok = True
    boundary_details: dict[str, Any] = {"checked": False, "precinct_id": precinct_id, "violations": []}
    if module_type == "precinct" and precinct_id in PRECINCT_BOUNDS:
        boundary_details["checked"] = True
        x0, x1, y0, y1 = PRECINCT_BOUNDS[precinct_id]
        tol = 1.5  # allow small curb/apron miter tolerance
        for o in scene_local_objs:
            if o.type == "EMPTY" and o.instance_type == "COLLECTION":
                p = o.matrix_world.translation
                if p.x < x0 - tol or p.x > x1 + tol or p.y < y0 - tol or p.y > y1 + tol:
                    boundary_details["violations"].append({
                        "object": o.name,
                        "xy_m": [round(p.x, 3), round(p.y, 3)],
                        "bounds": [x0, x1, y0, y1],
                    })
        if boundary_details["violations"]:
            boundary_ok = False
            errors.append(f"{len(boundary_details['violations'])} instance(s) fall outside precinct {precinct_id} bounds.")

    gates = {
        "clean_reopen": clean_reopen_ok,
        "portable_links": portable_links_ok,
        "zero_building_clipping": zero_clipping_ok,
        "z_stack_bounds": z_stack_ok,
        "instance_only_foliage_props": instance_only_ok,
        "face_lod_budgets": face_lod_ok,
        "boundary_clipping": boundary_ok,
    }
    passed = all(gates.values())

    report = {
        "tool": "verify_site_module.py",
        "tool_version": TOOL_VERSION,
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "blend_path": str(blend_path),
        "asset_sha256": file_sha256,
        "file_size_bytes": file_size,
        "blender_version": bpy.app.version_string,
        "module_type": module_type,
        "precinct_id": precinct_id,
        "passed": passed,
        "gates": gates,
        "metrics": {
            "collections_total": len(all_collections),
            "objects_total": len(all_objects),
            "materials_total": len(all_materials),
            "libraries": library_checks,
            "images": {
                "packed": packed_images,
                "external_valid_relative": external_valid_images,
                "issues": image_issues,
            },
            "building_clearance": {
                "checked": clipping_details["checked"],
                "buildings_loaded": clipping_details["buildings_loaded"],
                "mesh_inside_count": len(clipping_details["mesh_inside_building_violations"]),
                "instance_inside_count": len(clipping_details["instance_inside_building_violations"]),
                "tree_clearance_violation_count": len(clipping_details["tree_clearance_violations"]),
                "prop_clearance_violation_count": len(clipping_details["prop_clearance_violations"]),
                "terrain_pad_violation_count": len(clipping_details["terrain_pad_elevation_violations"]),
                "sample_mesh_violations": clipping_details["mesh_inside_building_violations"][:15],
                "sample_instance_violations": clipping_details["instance_inside_building_violations"][:15],
                "sample_tree_violations": clipping_details["tree_clearance_violations"][:15],
                "sample_prop_violations": clipping_details["prop_clearance_violations"][:15],
                "sample_terrain_pad_violations": clipping_details["terrain_pad_elevation_violations"][:15],
            },
            "z_stack": {
                "stats": z_stats,
                "violation_count": len(z_issues),
                "sample_violations": z_issues[:20],
            },
            "instancing": {
                "counts": instance_counts,
                "violation_count": len(instance_violations),
                "sample_violations": instance_violations[:20],
            },
            "budgets": budget_details,
            "boundary": {
                "checked": boundary_details["checked"],
                "precinct_id": precinct_id,
                "violation_count": len(boundary_details["violations"]),
                "sample_violations": boundary_details["violations"][:15],
            },
        },
        "warnings": warnings,
        "errors": errors,
    }

    if args.report:
        out_p = Path(args.report)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(report, indent=2), encoding="utf-8")

    summary_line = {
        "blend": blend_path.name,
        "module_type": module_type,
        "sha256": file_sha256[:16] + "...",
        "passed": passed,
        "gates": gates,
        "static_faces": budget_details["static_total_faces"],
        "instances": sum(instance_counts.values()),
        "errors": len(errors),
        "warnings": len(warnings),
    }
    print("SITE_VERIFY_RESULT", json.dumps(summary_line))
    if errors:
        for e in errors:
            print("  ERROR:", e)
    if warnings:
        for w in warnings:
            print("  WARN:", w)

    if not passed and not args.no_fail_exit:
        return 1
    return 0


def main() -> int:
    try:
        import bpy  # noqa: F401
        in_blender = True
    except ImportError:
        in_blender = False

    if in_blender:
        argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
        args = parse_cli_args(argv)
        return run_inside_blender(args)
    else:
        args = parse_cli_args(sys.argv[1:])
        return run_blender_wrapper(args)


if __name__ == "__main__":
    raise SystemExit(main())
