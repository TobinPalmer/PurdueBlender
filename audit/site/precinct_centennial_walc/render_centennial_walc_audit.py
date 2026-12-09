#!/usr/bin/env python3
"""Render 8 multi-angle Cycles OPTIX audit views for Wave 2 Tier 1 Hero Precinct:
   precinct_centennial_walc (X[-160, 280), Y[-130, 90))

Links modular/site/precincts/precinct_centennial_walc.blend +
modular/site/terrain/campus_terrain.blend + real campus buildings into a
temporary preview-only scene (NEVER edits precinct_centennial_walc.blend or any building).
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import bpy
from mathutils import Vector

t0 = time.time()
ROOT = Path(__file__).resolve().parents[3]
MODULAR = ROOT / "modular"
PRECINCT_BLEND = MODULAR / "site" / "precincts" / "precinct_centennial_walc.blend"
TERRAIN_BLEND = MODULAR / "site" / "terrain" / "campus_terrain.blend"
OUT_DIR = ROOT / "audit" / "site" / "precinct_centennial_walc"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def log(msg: str) -> None:
    print(f"[{time.time() - t0:6.2f}s] {msg}", flush=True)


def setup_render(scene: bpy.types.Scene) -> None:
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

    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transparent_max_bounces = 16
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1000
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -1.70


def setup_sky(scene: bpy.types.Scene) -> None:
    world = bpy.data.worlds.new("Purdue_GoldenDaylight_Sky")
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


def link_collection_instance(scene: bpy.types.Scene, blend_path: Path, col_name: str, inst_name: str, loc=(0, 0, 0)) -> None:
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


def link_precinct_buildings(scene: bpy.types.Scene) -> None:
    manifest = json.loads((MODULAR / "manifest.json").read_text(encoding="utf-8"))
    by_id = {a["id"]: a for a in manifest["assets"]}
    bids = [
        "walc", "bell_tower", "mechanical_engineering", "hovde_hall",
        "potter_engineering", "wetherill_laboratory_of_chemistry", "brown_laboratory_of_chemistry",
        "stanley_coulter_hall", "elliott_hall_of_music", "psychological_sciences",
        "peirce_hall", "class_of_1950", "american_railway_building",
        "lambertus_hall", "dudley_hall", "knoy_hall", "massing_grissom_hall_01fd0e0",
    ]
    linked = 0
    for bid in bids:
        rec = by_id.get(bid)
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
    log(f"Linked {linked} real context buildings for preview audit.")


def render_cam(scene, cam_obj, filename, loc, target, lens=28.0, ortho_scale=None):
    cam_obj.location = Vector(loc)
    cam_obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.2
    cam_obj.data.clip_end = 5000.0
    scene.render.filepath = str(OUT_DIR / filename)
    bpy.ops.render.render(write_still=True)
    log(f"Rendered {filename}")


def main() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    setup_render(scene)
    setup_sky(scene)

    link_collection_instance(scene, TERRAIN_BLEND, "Terrain_Campus_Wabash", "Preview_Terrain")
    link_collection_instance(scene, PRECINCT_BLEND, "Precinct_Centennial_WALC", "Preview_Precinct_WALC")
    link_precinct_buildings(scene)

    cam_data = bpy.data.cameras.new("AuditCam")
    cam_obj = bpy.data.objects.new("AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    views = [
        # 1. Full precinct top-down orthophoto check (X[-160, 280] Y[-130, 90])
        ("01_topdown_precinct_ortho.png", (60.0, -20.0, 420.0), (60.0, -20.0, 0.0), 35.0, 460.0),
        # 2. Eye-level WALC West Forecourt (rain gardens, brick/concrete bands, acorn lamps, benches, WALC facade)
        ("02_eyelevel_walc_west_forecourt.png", (-20.0, -14.0, 1.85), (18.0, 2.0, 5.5), 24.0, None),
        # 3. Eye-level Bell Tower Plaza looking east across 37.5m concourse to WALC (unobstructed open walk!)
        ("03_eyelevel_bell_tower_to_walc.png", (-44.5, -13.0, 2.0), (16.0, -5.0, 7.5), 24.0, None),
        # 4. Eye-level Centennial Mall Promenade looking north toward Hovde & ME (clean center promenade!)
        ("04_eyelevel_centennial_mall_north.png", (-20.5, -42.0, 1.85), (-12.0, 45.0, 5.0), 24.0, None),
        # 5. Eye-level Potter Quad & Wetherill Walk looking northwest toward Potter & WALC (open plaza!)
        ("05_eyelevel_potter_quad_wetherill.png", (134.0, -30.0, 2.1), (95.0, -12.0, 5.5), 24.0, None),
        # 6. Eye-level WALC / Mechanical Engineering Breezeway looking west
        ("06_eyelevel_me_breezeway.png", (76.0, 53.0, 1.85), (4.0, 53.0, 4.5), 24.0, None),
        # 7. Close-up: Limestone seatwall + recessed rain garden + ornamental grasses + brick/concrete + grate
        ("07_closeup_seatwall_raingarden_grate.png", (-2.2, 6.5, 1.55), (-10.8, 16.0, 0.35), 32.0, None),
        # 8. Close-up: Bell Tower elevated Flemish-bond brick terrace, granite curb, seatwall, bench, acorn lamp
        ("08_closeup_bell_tower_terrace_furniture.png", (-19.5, -24.5, 1.65), (-30.5, -14.0, 0.9), 30.0, None),
    ]

    import sys
    only_prefixes = []
    if "--" in sys.argv:
        only_prefixes = [a for a in sys.argv[sys.argv.index("--") + 1:] if a]

    for fname, loc, tgt, lens, ortho in views:
        if only_prefixes and not any(fname.startswith(p) for p in only_prefixes):
            continue
        render_cam(scene, cam_obj, fname, loc, tgt, lens=lens, ortho_scale=ortho)

    log("Centennial/WALC audit renders completed.")


if __name__ == "__main__":
    main()
