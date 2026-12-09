#!/usr/bin/env python3
"""Render 8 multi-angle Cycles OPTIX audit views for Wave 3 Precinct #3:
   precinct_west_academic_beering (X[-700, -160), Y[-370, -130))

Links modular/site/precincts/precinct_west_academic_beering.blend +
modular/site/terrain/campus_terrain.blend + Wave 1 roads & parking +
real campus buildings into a temporary preview-only scene
(NEVER edits precinct_west_academic_beering.blend or any building/road).
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

t0 = time.time()
ROOT = Path(__file__).resolve().parents[3]
MODULAR = ROOT / "modular"
PRECINCT_BLEND = MODULAR / "site" / "precincts" / "precinct_west_academic_beering.blend"
TERRAIN_BLEND = MODULAR / "site" / "terrain" / "campus_terrain.blend"
ROADS_DIR = MODULAR / "site" / "roads"
OUT_DIR = ROOT / "audit" / "site" / "precinct_west_academic_beering"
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


def link_first_collection(scene: bpy.types.Scene, blend_path: Path, inst_name: str, prefer_name: str | None = None) -> None:
    if not blend_path.is_file():
        return
    with bpy.data.libraries.load(str(blend_path), link=True) as (src, dst):
        if prefer_name and prefer_name in src.collections:
            dst.collections = [prefer_name]
        elif src.collections:
            dst.collections = [src.collections[0]]
    if dst.collections and dst.collections[0]:
        ob = bpy.data.objects.new(inst_name, None)
        ob.instance_type = "COLLECTION"
        ob.instance_collection = dst.collections[0]
        ob.location = (0.0, 0.0, 0.0)
        scene.collection.objects.link(ob)
        log(f"Linked {blend_path.name} -> {dst.collections[0].name}")


def link_precinct_buildings(scene: bpy.types.Scene) -> None:
    manifest = json.loads((MODULAR / "manifest.json").read_text(encoding="utf-8"))
    by_id = {a["id"]: a for a in manifest["assets"]}
    bids = [
        "beering_hall",
        "math_sciences",
        "felix_haas_hall",
        "university_hall",
        "massing_matthews_hall_mthw_9326885",
        "massing_stone_hall_ston_d3f479a",
        "massing_schleman_hall_schm_ad4b05b",
        "massing_marriot_hall_7cd3eb5",
        "massing_honors_college_and_residences_south_c663781",
        "massing_honors_college_and_residences_north_3de3b7c",
        "massing_windsor_halls_80aeb51",
        "massing_duhme_ophelia_residence_hall_1bb4e9c",
        "massing_telecommunications_building_tel_8dfaccf",
        "massing_hillel_36d2ba1",
        "massing_the_church_of_jesus_christ_of_latter_day_saints_6f2a451",
        "massing_triangle_fraternity_8477ad9",
        "massing_zeta_tau_alpha_af8a443",
        "massing_farmhouse_fraternity_purdue_chapter_0b8908b",
        "massing_alpha_chi_rho_0cb591a",
        "massing_islamic_societyof_greater_lafayette_0130012",
        "massing_university_street_parking_garage_pgu_be81bec",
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

    link_first_collection(scene, TERRAIN_BLEND, "Preview_Terrain", "Terrain_Campus_Wabash")
    link_first_collection(scene, ROADS_DIR / "roads_mitch_daniels_state.blend", "Preview_Roads_MD", "Roads_Mitch_Daniels_State")
    link_first_collection(scene, ROADS_DIR / "roads_central_ns.blend", "Preview_Roads_Central", "Roads_Central_NS")
    link_first_collection(scene, ROADS_DIR / "roads_west_south.blend", "Preview_Roads_WestSouth", "Roads_West_South")
    link_first_collection(scene, ROADS_DIR / "roads_parking_service.blend", "Preview_Roads_Parking", "Roads_Parking_Service")
    link_first_collection(scene, PRECINCT_BLEND, "Preview_Precinct_WestAcademic", "Precinct_West_Academic_Beering")
    link_precinct_buildings(scene)

    cam_data = bpy.data.cameras.new("AuditCam")
    cam_obj = bpy.data.objects.new("AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    views = [
        # 1. Full precinct top-down orthophoto (X[-700, -160], Y[-370, -130])
        ("01_topdown_precinct_ortho.png", (-430.0, -250.0, 520.0), (-430.0, -250.0, 0.0), 35.0, 565.0),
        # 2. Eye-level Founders Park & Loeb Fountain looking NE toward Beering Hall & University Hall
        ("02_eyelevel_founders_park_loeb_fountain.png", (-199.5, -280.5, 2.0), (-175.0, -250.0, 5.0), 24.0, None),
        # 3. Eye-level Beering Hall & Math Sciences West Plaza along University St looking NE
        ("03_eyelevel_beering_math_university_st.png", (-249.5, -225.0, 1.95), (-226.0, -172.0, 6.0), 24.0, None),
        # 4. Eye-level Mitch Daniels Blvd North Promenade, Marriott Hall Forecourt & Matthews Hall Gateway looking NE
        ("04_eyelevel_matthews_stone_quad_mitch_daniels.png", (-274.0, -356.5, 2.1), (-230.0, -326.0, 4.5), 24.0, None),
        # 5. Eye-level Honors College South Courtyard & Russell St Promenade looking NW
        ("05_eyelevel_honors_south_courtyard.png", (-465.5, -242.0, 2.0), (-488.0, -195.0, 6.0), 24.0, None),
        # 6. Eye-level Windsor Halls (Shealy-Duhme) Historic Brick Courtyard & Garden Walls looking west
        ("06_eyelevel_windsor_courtyard_walls.png", (-564.0, -176.5, 1.90), (-618.0, -176.5, 4.5), 24.0, None),
        # 7. Close-up: Loeb Fountain tiered limestone basin + water + Founders Park rain garden & seatwall
        ("07_closeup_loeb_fountain_seatwall_raingarden.png", (-197.5, -271.5, 1.65), (-182.5, -264.5, 0.85), 30.0, None),
        # 8. Close-up: Beering Hall / University St sidewalk, Wayfinding Monolith, acorn lamp, bench & rain garden
        ("08_closeup_beering_university_monolith_lamp.png", (-247.5, -214.0, 1.65), (-241.0, -201.5, 1.25), 28.0, None),
    ]

    only_prefixes = []
    if "--" in sys.argv:
        only_prefixes = [a for a in sys.argv[sys.argv.index("--") + 1:] if a]

    for fname, loc, tgt, lens, ortho in views:
        if only_prefixes and not any(fname.startswith(p) for p in only_prefixes):
            continue
        render_cam(scene, cam_obj, fname, loc, tgt, lens=lens, ortho_scale=ortho)

    log("West Academic / Beering audit renders completed.")


if __name__ == "__main__":
    main()
