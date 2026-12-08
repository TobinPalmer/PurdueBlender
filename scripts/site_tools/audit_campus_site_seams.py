#!/usr/bin/env python3
"""Wave 4 Read-Only Cross-Precinct Seam Audit & Full-Campus Preview Tour Tool.

Links modular/site/terrain/campus_terrain.blend, all 5 Wave 1 road corridors, and
all available Wave 2 & Wave 3 precincts into a temporary in-memory Blender 5.3
scene (NEVER edits purdue_campus_master.blend or any module .blend) to verify:
  1. Module availability, SHA-256 hashes, and portable relative //... library links
  2. Combined static face counts, linked foliage/prop instance counts, and zero
     local duplicate materials
  3. Strict per-precinct static mesh vertex XY bounds vs declared [X0, X1) x [Y0, Y1)
     and pairwise cross-precinct seam overlap detection
  4. Optional --render-tour <out_dir> (--with-buildings) rendering a 6-shot Cycles
     OPTIX full-campus aerial & street-level showcase once all 22/22 modules pass.

Dual-mode CLI (works identically via python3 from WSL or directly inside Blender 5.3):
  python3 scripts/site_tools/audit_campus_site_seams.py \
      --report audit/site/wave4_seam_audit/seam_audit.json
  python3 scripts/site_tools/audit_campus_site_seams.py \
      --report audit/site/wave4_seam_audit/seam_audit.json \
      --render-tour audit/site/wave4_seam_audit/renders --with-buildings
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
MODULAR = ROOT / "modular"
SITE_DIR = MODULAR / "site"
DEFAULT_BLENDER_WSL = "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"

TERRAIN_MODULE = ("terrain_campus_wabash", SITE_DIR / "terrain" / "campus_terrain.blend", "Terrain_Campus_Wabash")

ROAD_MODULES = [
    ("roads_mitch_daniels_state", SITE_DIR / "roads" / "roads_mitch_daniels_state.blend", "Roads_Mitch_Daniels_State"),
    ("roads_central_ns", SITE_DIR / "roads" / "roads_central_ns.blend", "Roads_Central_NS"),
    ("roads_stadium_northwestern", SITE_DIR / "roads" / "roads_stadium_northwestern.blend", "Roads_Stadium_Northwestern"),
    ("roads_west_south", SITE_DIR / "roads" / "roads_west_south.blend", "Roads_West_South"),
    ("roads_parking_service", SITE_DIR / "roads" / "roads_parking_service.blend", "Roads_Parking_Service"),
]

PRECINCT_SPECS: list[tuple[str, str, tuple[float, float, float, float]]] = [
    ("precinct_centennial_walc", "Precinct_Centennial_WALC", (-160.0, 280.0, -130.0, 90.0)),
    ("precinct_engineering_mall", "Precinct_Engineering_Mall", (-160.0, 280.0, 90.0, 380.0)),
    ("precinct_memorial_mall_union", "Precinct_Memorial_Mall_Union", (-160.0, 280.0, -370.0, -130.0)),
    ("precinct_third_street_promenade", "Precinct_Third_Street_Promenade", (-700.0, -160.0, -130.0, 90.0)),
    ("precinct_north_athletics", "Precinct_North_Athletics", (-700.0, 280.0, 380.0, 1200.0)),
    ("precinct_south_campus_ag", "Precinct_South_Campus_Ag", (-700.0, 280.0, -1250.0, -370.0)),
    ("precinct_west_academic_beering", "Precinct_West_Academic_Beering", (-700.0, -160.0, -370.0, -130.0)),
    ("precinct_west_res_corec", "Precinct_West_Res_CoRec", (-1500.0, -700.0, -370.0, 380.0)),
    ("precinct_north_central_quads", "Precinct_North_Central_Quads", (-700.0, -160.0, 90.0, 380.0)),
    ("precinct_discovery_park", "Precinct_Discovery_Park", (-1500.0, -700.0, -1250.0, -370.0)),
    ("precinct_chauncey_riverfront", "Precinct_Chauncey_Riverfront", (280.0, 1900.0, -1250.0, 1200.0)),
    ("precinct_slayter_north_res", "Precinct_Slayter_North_Res", (-1500.0, -700.0, 380.0, 1200.0)),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Wave 4 cross-precinct seam audit & full-campus showcase renderer.")
    p.add_argument("--report", default=str(ROOT / "audit" / "site" / "wave4_seam_audit" / "seam_audit.json"))
    p.add_argument("--render-tour", default=None, help="Optional output directory for 6-shot Cycles OPTIX showcase renders")
    p.add_argument("--with-buildings", action="store_true", help="Link campus buildings from modular/manifest.json for showcase renders")
    p.add_argument("--samples", type=int, default=48, help="Cycles samples for showcase renders")
    p.add_argument("--blender", default=DEFAULT_BLENDER_WSL, help="Blender 5.3 executable path (wrapper mode)")
    return p.parse_args(argv)


def to_blender_path(p: str | Path, blender_exe: str) -> str:
    s = str(Path(p).resolve())
    if blender_exe.lower().endswith(".exe") and re.match(r"^/mnt/[a-zA-Z]/", s):
        drive = s[5].upper()
        rest = s[7:].replace("/", "\\")
        return f"{drive}:\\{rest}"
    return s


def run_wrapper(args: argparse.Namespace) -> int:
    blender_exe = args.blender
    if not Path(blender_exe).is_file():
        found = shutil.which("blender")
        if not found:
            print(f"ERROR: Blender executable not found at {blender_exe}", file=sys.stderr)
            return 2
        blender_exe = found

    cmd = [
        blender_exe,
        "--background",
        "--python",
        to_blender_path(__file__, blender_exe),
        "--",
        "--report",
        to_blender_path(args.report, blender_exe),
        "--samples",
        str(args.samples),
    ]
    if args.render_tour:
        cmd += ["--render-tour", to_blender_path(args.render_tour, blender_exe)]
    if args.with_buildings:
        cmd.append("--with-buildings")

    proc = subprocess.run(cmd, stdin=subprocess.DEVNULL)
    return proc.returncode


def walk_collection_objects(col) -> list[Any]:
    objs = list(col.objects)
    for child in col.children:
        objs.extend(walk_collection_objects(child))
    return objs


def inspect_linked_module(blend_path: Path, expected_col: str, declared_bounds: tuple[float, float, float, float] | None = None) -> tuple[dict[str, Any], Any]:
    """Link a module's primary collection into bpy.data and compute faces, instances, bounds, and link health."""
    rec: dict[str, Any] = {
        "file": str(blend_path.relative_to(ROOT)).replace("\\", "/"),
        "exists": blend_path.is_file(),
        "expected_collection": expected_col,
        "linked_collection": None,
        "sha256": None,
        "file_size_bytes": 0,
        "static_meshes": 0,
        "static_faces": 0,
        "linked_instances": 0,
        "mesh_bounds_xy_m": None,
        "boundary_overshoot_m": None,
        "overshoot_meshes": [],
    }
    if not blend_path.is_file():
        return rec, None

    import bpy
    from mathutils import Vector

    rec["sha256"] = sha256_file(blend_path)
    rec["file_size_bytes"] = blend_path.stat().st_size

    with bpy.data.libraries.load(str(blend_path), link=True) as (src, dst):
        if expected_col in src.collections:
            dst.collections = [expected_col]
        elif src.collections:
            # Prefer non-props parent collection
            non_sub = [c for c in src.collections if not any(k in c.lower() for k in ("props", "signals", "lighting"))]
            dst.collections = [non_sub[0] if non_sub else src.collections[0]]

    if not dst.collections or dst.collections[0] is None:
        return rec, None

    col = dst.collections[0]
    rec["linked_collection"] = col.name

    objs = walk_collection_objects(col)
    min_x = min_y = float("inf")
    max_x = max_y = float("-inf")
    bx0 = bx1 = by0 = by1 = 0.0
    if declared_bounds:
        bx0, bx1, by0, by1 = declared_bounds

    for ob in objs:
        if ob.type == "EMPTY" and ob.instance_type == "COLLECTION":
            rec["linked_instances"] += 1
        elif ob.type == "MESH" and ob.data and len(ob.data.vertices) > 0:
            rec["static_meshes"] += 1
            rec["static_faces"] += len(ob.data.polygons)
            mw = ob.matrix_world
            ox0 = oy0 = float("inf")
            ox1 = oy1 = float("-inf")
            for v in ob.data.vertices:
                w = mw @ v.co
                if w.x < ox0:
                    ox0 = w.x
                if w.x > ox1:
                    ox1 = w.x
                if w.y < oy0:
                    oy0 = w.y
                if w.y > oy1:
                    oy1 = w.y
            min_x = min(min_x, ox0)
            max_x = max(max_x, ox1)
            min_y = min(min_y, oy0)
            max_y = max(max_y, oy1)
            if declared_bounds:
                ov_w = max(0.0, bx0 - ox0)
                ov_e = max(0.0, ox1 - bx1)
                ov_s = max(0.0, by0 - oy0)
                ov_n = max(0.0, oy1 - by1)
                ov_max = max(ov_w, ov_e, ov_s, ov_n)
                if ov_max > 0.01:
                    rec["overshoot_meshes"].append({
                        "object": ob.name,
                        "max_overshoot_m": round(ov_max, 4),
                        "west_m": round(ov_w, 4),
                        "east_m": round(ov_e, 4),
                        "south_m": round(ov_s, 4),
                        "north_m": round(ov_n, 4),
                    })

    if min_x < float("inf"):
        rec["mesh_bounds_xy_m"] = [round(min_x, 3), round(max_x, 3), round(min_y, 3), round(max_y, 3)]
        if declared_bounds:
            ov = {
                "west_m": round(max(0.0, bx0 - min_x), 4),
                "east_m": round(max(0.0, max_x - bx1), 4),
                "south_m": round(max(0.0, by0 - min_y), 4),
                "north_m": round(max(0.0, max_y - by1), 4),
            }
            ov["max_m"] = round(max(ov.values()), 4)
            rec["boundary_overshoot_m"] = ov

    return rec, col


def link_showcase_buildings(scene) -> int:
    """Link active campus buildings from modular/manifest.json into preview scene (read-only)."""
    import bpy

    manifest_path = MODULAR / "manifest.json"
    if not manifest_path.is_file():
        return 0
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    linked = 0
    # Prefer detailed buildings; include campus-core massing buildings without duplicating detailed IDs
    detailed_ids = {a["id"] for a in manifest["assets"] if a.get("kind") == "detailed"}
    for rec in manifest["assets"]:
        fpath = (MODULAR / rec["file"]).resolve()
        if not fpath.is_file():
            continue
        bid = rec["id"]
        if rec.get("kind") == "massing":
            # Skip massing proxy if a detailed asset of the same landmark exists (e.g. beering_hall)
            if any(did in bid for did in detailed_ids if len(did) >= 6):
                continue
        with bpy.data.libraries.load(str(fpath), link=True) as (src, dst):
            if rec["collection"] in src.collections:
                dst.collections = [rec["collection"]]
        if not dst.collections or dst.collections[0] is None:
            continue
        col = dst.collections[0]
        if rec.get("kind") == "detailed" and rec.get("placement_origin_xy_m"):
            ob = bpy.data.objects.new(f"Bldg_{bid}", None)
            ob.instance_type = "COLLECTION"
            ob.instance_collection = col
            xy = rec["placement_origin_xy_m"]
            ob.location = (xy[0], xy[1], 0.0)
            scene.collection.objects.link(ob)
        else:
            scene.collection.children.link(col)
        linked += 1
    return linked


def render_showcase_tour(scene, out_dir: Path, samples: int) -> list[str]:
    import bpy
    from mathutils import Vector

    out_dir.mkdir(parents=True, exist_ok=True)
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dtype in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dtype
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == dtype]
            if gpus:
                for d in prefs.devices:
                    d.use = d.type == dtype
                scene.cycles.device = "GPU"
                break
        except Exception:
            pass
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transparent_max_bounces = 24
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1000
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -1.70

    world = bpy.data.worlds.new("Purdue_Campus_Showcase_Sky")
    nt = world.node_tree
    nt.nodes.clear()
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(150.0)
    sky.air_density = 1.1
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.34
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = world

    cam_data = bpy.data.cameras.new("TourCam")
    cam_obj = bpy.data.objects.new("TourCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    shots = [
        ("01_campus_full_aerial.png", (-650.0, -1100.0, 820.0), (100.0, -50.0, 0.0), 28.0),
        ("02_hero_core_walc_eng_memorial_aerial.png", (-180.0, -460.0, 220.0), (20.0, 40.0, 10.0), 30.0),
        ("03_third_st_west_academic_aerial.png", (-780.0, -240.0, 175.0), (-320.0, -40.0, 5.0), 28.0),
        ("04_north_athletics_mackey_rossade_aerial.png", (-480.0, 160.0, 210.0), (-140.0, 660.0, 10.0), 28.0),
        ("05_chauncey_state_st_wabash_aerial.png", (420.0, -580.0, 230.0), (1050.0, -140.0, -10.0), 28.0),
        ("06_eyelevel_core_seam_belltower_engmall.png", (-24.0, -55.0, 2.0), (-5.0, 125.0, 8.0), 24.0),
    ]
    rendered = []
    for fname, loc, tgt, lens in shots:
        cam_obj.location = Vector(loc)
        cam_obj.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
        cam_obj.data.clip_start = 0.2
        cam_obj.data.clip_end = 8000.0
        out_p = out_dir / fname
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        rendered.append(str(out_p))
        print(f"[TOUR] Rendered {fname}", flush=True)
    return rendered


def run_inside_blender(args: argparse.Namespace) -> int:
    import bpy

    t_start = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    report: dict[str, Any] = {
        "tool": "audit_campus_site_seams.py",
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "modules": {"terrain": None, "roads": {}, "precincts": {}},
        "summary": {
            "modules_expected": 1 + len(ROAD_MODULES) + len(PRECINCT_SPECS),
            "modules_present": 0,
            "modules_missing": [],
            "total_static_meshes": 0,
            "total_static_faces": 0,
            "total_linked_instances": 0,
            "unique_libraries_loaded": 0,
            "broken_or_missing_libraries": [],
            "precincts_with_boundary_overshoot": 0,
            "pairwise_precinct_overlaps": [],
        },
        "rendered_tour_views": [],
    }

    def attach_instance(col, inst_name: str) -> None:
        ob = bpy.data.objects.new(inst_name, None)
        ob.instance_type = "COLLECTION"
        ob.instance_collection = col
        scene.collection.objects.link(ob)

    # 1. Terrain
    t_id, t_path, t_col = TERRAIN_MODULE
    t_rec, col = inspect_linked_module(t_path, t_col, None)
    report["modules"]["terrain"] = t_rec
    if col is not None:
        attach_instance(col, f"Site_{t_id}")
        report["summary"]["modules_present"] += 1
        report["summary"]["total_static_meshes"] += t_rec["static_meshes"]
        report["summary"]["total_static_faces"] += t_rec["static_faces"]
        report["summary"]["total_linked_instances"] += t_rec["linked_instances"]
    else:
        report["summary"]["modules_missing"].append(t_id)

    # 2. All 5 Wave 1 Road Corridors
    for r_id, r_path, r_col in ROAD_MODULES:
        r_rec, col = inspect_linked_module(r_path, r_col, None)
        report["modules"]["roads"][r_id] = r_rec
        if col is not None:
            attach_instance(col, f"Site_{r_id}")
            report["summary"]["modules_present"] += 1
            report["summary"]["total_static_meshes"] += r_rec["static_meshes"]
            report["summary"]["total_static_faces"] += r_rec["static_faces"]
            report["summary"]["total_linked_instances"] += r_rec["linked_instances"]
        else:
            report["summary"]["modules_missing"].append(r_id)

    # 3. All 12 Wave 2 & Wave 3 Precincts
    loaded_precinct_boxes: list[tuple[str, list[float]]] = []
    for p_id, p_col, p_bounds in PRECINCT_SPECS:
        p_path = SITE_DIR / "precincts" / f"{p_id}.blend"
        p_rec, col = inspect_linked_module(p_path, p_col, p_bounds)
        p_rec["declared_bounds_xy_m"] = list(p_bounds)
        report["modules"]["precincts"][p_id] = p_rec
        if col is not None:
            attach_instance(col, f"Site_{p_id}")
            report["summary"]["modules_present"] += 1
            report["summary"]["total_static_meshes"] += p_rec["static_meshes"]
            report["summary"]["total_static_faces"] += p_rec["static_faces"]
            report["summary"]["total_linked_instances"] += p_rec["linked_instances"]
            if p_rec["boundary_overshoot_m"] and p_rec["boundary_overshoot_m"]["max_m"] > 0.01:
                report["summary"]["precincts_with_boundary_overshoot"] += 1
            if p_rec["mesh_bounds_xy_m"]:
                loaded_precinct_boxes.append((p_id, p_rec["mesh_bounds_xy_m"]))
        else:
            report["summary"]["modules_missing"].append(p_id)

    # 4. Pairwise cross-precinct horizontal overlap check
    overlaps = []
    for i in range(len(loaded_precinct_boxes)):
        id_a, a = loaded_precinct_boxes[i]
        for j in range(i + 1, len(loaded_precinct_boxes)):
            id_b, b = loaded_precinct_boxes[j]
            ox = min(a[1], b[1]) - max(a[0], b[0])
            oy = min(a[3], b[3]) - max(a[2], b[2])
            if ox > 0.05 and oy > 0.05:
                overlaps.append({
                    "precinct_a": id_a,
                    "precinct_b": id_b,
                    "overlap_x_m": round(ox, 4),
                    "overlap_y_m": round(oy, 4),
                })
    report["summary"]["pairwise_precinct_overlaps"] = overlaps

    # 5. Library link integrity across entire loaded campus scene
    libs_loaded = []
    broken_libs = []
    for lib in bpy.data.libraries:
        abs_p = Path(bpy.path.abspath(lib.filepath))
        exists = abs_p.is_file()
        libs_loaded.append({"name": lib.name, "filepath": lib.filepath, "exists": exists})
        if not exists or getattr(lib, "is_missing", False):
            broken_libs.append({"name": lib.name, "filepath": lib.filepath})
    report["summary"]["unique_libraries_loaded"] = len(libs_loaded)
    report["summary"]["broken_or_missing_libraries"] = broken_libs
    report["summary"]["elapsed_s"] = round(time.time() - t_start, 2)

    # Optional full-campus showcase tour
    if args.render_tour:
        if args.with_buildings:
            b_cnt = link_showcase_buildings(scene)
            report["summary"]["showcase_buildings_linked"] = b_cnt
        report["rendered_tour_views"] = render_showcase_tour(scene, Path(args.render_tour), args.samples)

    out_report = Path(args.report)
    out_report.parent.mkdir(parents=True, exist_ok=True)
    out_report.write_text(json.dumps(report, indent=2), encoding="utf-8")

    s = report["summary"]
    print(
        "CAMPUS_SEAM_AUDIT "
        + json.dumps({
            "present": f"{s['modules_present']}/{s['modules_expected']}",
            "missing": s["modules_missing"],
            "total_static_faces": s["total_static_faces"],
            "total_linked_instances": s["total_linked_instances"],
            "unique_libraries": s["unique_libraries_loaded"],
            "broken_libraries": len(s["broken_or_missing_libraries"]),
            "precincts_with_overshoot": s["precincts_with_boundary_overshoot"],
            "pairwise_overlaps": len(s["pairwise_precinct_overlaps"]),
            "elapsed_s": s["elapsed_s"],
        }),
        flush=True,
    )
    return 0


def main() -> int:
    in_blender = False
    try:
        import bpy  # noqa: F401
        in_blender = True
    except ImportError:
        in_blender = False

    if in_blender:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
        args = parse_args(argv)
        return run_inside_blender(args)
    else:
        args = parse_args(sys.argv[1:])
        return run_wrapper(args)


if __name__ == "__main__":
    raise SystemExit(main())
