#!/usr/bin/env python3
"""Render 8 multi-angle Cycles OPTIX audit views for Wave 2 Tier 1 Hero Precinct:
   precinct_third_street_promenade (X[-700, -160), Y[-130, 90))

Links modular/site/precincts/precinct_third_street_promenade.blend +
modular/site/terrain/campus_terrain.blend + adjacent Wave 1 roads +
adjacent precinct_centennial_walc + real campus buildings into a
temporary preview-only scene (NEVER edits precinct_third_street_promenade.blend).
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
PRECINCT_BLEND = MODULAR / "site" / "precincts" / "precinct_third_street_promenade.blend"
WALC_BLEND = MODULAR / "site" / "precincts" / "precinct_centennial_walc.blend"
TERRAIN_BLEND = MODULAR / "site" / "terrain" / "campus_terrain.blend"
ROADS_CENTRAL_BLEND = MODULAR / "site" / "roads" / "roads_central_ns.blend"
ROADS_WEST_BLEND = MODULAR / "site" / "roads" / "roads_west_south.blend"
ROADS_PARKING_BLEND = MODULAR / "site" / "roads" / "roads_parking_service.blend"
OUT_DIR = ROOT / "audit" / "site" / "precinct_third_street_promenade"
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
    scene.view_settings.exposure = -1.68


def setup_sky(scene: bpy.types.Scene) -> None:
    world = bpy.data.worlds.new("Purdue_ThirdSt_Daylight_Sky")
    nt = world.node_tree
    nt.nodes.clear()
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(150.0)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.1
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.35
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


def link_context_buildings(scene: bpy.types.Scene) -> None:
    manifest = json.loads((MODULAR / "manifest.json").read_text(encoding="utf-8"))
    by_id = {a["id"]: a for a in manifest["assets"]}
    bids = [
        # Detailed hero buildings bordering Third Street Promenade & adjacent east/west hubs
        "krach_leadership_center",
        "massing_windsor_halls_80aeb51",
        "winifred_parker_hall",
        "frieda_parker_hall",
        "black_cultural_center",
        "bechtel_innovation_design_center_bidc",
        "massing_university_street_parking_garage_pgu_be81bec",
        "lawson_hall",
        "armory",
        "felix_haas_hall",
        "math_sciences",
        "elliott_hall_of_music",
        "psychological_sciences",
        "peirce_hall",
        "class_of_1950",
        "hovde_hall",
        "massing_wiley_dining_court_wdct_8a6c669",
        "morgan_j_burke_boilermaker_aquatic_center",
        # Massing buildings filling all remaining local footprints cleanly
        "massing_france_a_c_rdova_recreational_sports_center_ae69df0",
        "massing_honors_college_and_residences_north_3de3b7c",
        "massing_marc_and_sharon_hagle_hall_hagl_071ffd6",
        "massing_baptist_student_foundation_c3d8114",
        "massing_house_301934830_7cb26ae",
        "massing_house_301840870_c45a5f4",
        "massing_house_301840871_5d1bc06",
        "massing_house_301836574_fff1661",
        "massing_house_301840872_582df9d",
        "massing_house_301836572_9834d6c",
        "massing_house_301836571_50b7700",
        "massing_house_301934834_362a2ed",
        "massing_twin_pines_cooperative_8f606f9",
        "massing_house_301934833_f6640d1",
        "massing_chaney_hale_hall_of_science_chas_6bb9ef7",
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


def render_cam(scene, cam_obj, filename: str, loc, target, lens=28.0, ortho_scale=None) -> None:
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
        cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.clip_start = 0.2
    cam_obj.data.clip_end = 2500.0
    scene.camera = cam_obj
    out_path = OUT_DIR / filename
    scene.render.filepath = str(out_path)
    t1 = time.time()
    bpy.ops.render.render(write_still=True)
    log(f"Rendered {filename} ({time.time() - t1:.1f}s)")


def main() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    setup_render(scene)
    setup_sky(scene)

    # Link site terrain, adjacent Wave 1 roads, adjacent Centennial precinct, and our hero precinct
    link_collection_instance(scene, TERRAIN_BLEND, "Terrain_Campus_Wabash", "Ctx_Terrain")
    link_collection_instance(scene, ROADS_CENTRAL_BLEND, "Roads_Central_NS", "Ctx_Roads_Central_NS")
    link_collection_instance(scene, ROADS_WEST_BLEND, "Roads_West_South", "Ctx_Roads_West_South")
    link_collection_instance(scene, ROADS_PARKING_BLEND, "Roads_Parking_Service", "Ctx_Roads_Parking_Service")
    link_collection_instance(scene, WALC_BLEND, "Precinct_Centennial_WALC", "Ctx_Precinct_Centennial_WALC")
    link_collection_instance(scene, PRECINCT_BLEND, "Precinct_Third_Street_Promenade", "Hero_Third_Street_Promenade")
    link_context_buildings(scene)

    cam_data = bpy.data.cameras.new("AuditCam")
    cam_obj = bpy.data.objects.new("AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)

    views = [
        # 1. Top-down orthophoto covering entire Third St Promenade precinct X[-700, -160], Y[-130, 90]
        ("01_topdown_precinct_ortho.png", (-430.0, -20.0, 420.0), (-430.0, -20.0, 0.0), 28.0, 565.0),
        # 2. Eye-level Krach / Windsor west hub looking east down Third St branded cycle track
        ("02_eyelevel_krach_windsor_west_hub.png", (-672.0, -10.5, 2.5), (-610.0, -9.5, 1.5), 24.0, None),
        # 3. Eye-level Lawson / PGU / University St central academic hub looking east (clear of west massing wall!)
        ("03_eyelevel_lawson_bechtel_hagle_central.png", (-314.5, -13.5, 2.6), (-255.0, -9.0, 2.4), 25.0, None),
        # 4. Eye-level Armory South Concourse & Felix Haas east approach toward Elliott Hall & X=-160 seam (unobstructed!)
        ("04_eyelevel_armory_elliott_east_approach.png", (-238.0, -14.2, 2.9), (-150.0, 4.0, 4.5), 25.0, None),
        # 5. Eye-level vista looking WEST down the branded cycle track (Bechtel/Hagle -> Russell -> Honors/Krach)
        ("05_eyelevel_third_st_looking_west.png", (-418.0, -12.6, 2.6), (-508.0, -11.8, 1.6), 25.0, None),
        # 6. Eye-level Honors College North / Winifred Parker / BCC residential hub plaza & bioswales
        ("06_eyelevel_honors_winifred_parker_plaza.png", (-582.0, -13.2, 2.5), (-506.0, -11.5, 1.8), 25.0, None),
        # 7. Close-up Motion "P" branded cycle track + brick band + sawcut concrete + sunken bioswale + limestone seatwall + acorn lamp
        ("07_closeup_cycletrack_decals_bioswale_seatwall.png", (-658.5, -13.5, 2.4), (-646.5, -4.2, 0.45), 32.0, None),
        # 8. Close-up Lawson Hall south plaza: Motion "P" / Giant Leaps decals + bioswale seatwall + unobstructed Wayfinding Monolith + bike racks + bench
        ("08_closeup_lawson_plaza_wayfinding_bikeracks.png", (-288.5, -15.0, 2.2), (-269.0, -8.5, 0.9), 30.0, None),
    ]

    only_prefixes = []
    if "--only" in sys.argv:
        idx = sys.argv.index("--only")
        only_prefixes = sys.argv[idx + 1:]

    for fname, loc, tgt, lens, ortho in views:
        if only_prefixes and not any(fname.startswith(p) for p in only_prefixes):
            continue
        render_cam(scene, cam_obj, fname, loc, tgt, lens=lens, ortho_scale=ortho)

    log("All 8 Third Street Promenade audit views rendered successfully!")


if __name__ == "__main__":
    main()
