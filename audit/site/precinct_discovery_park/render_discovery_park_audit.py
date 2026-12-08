#!/usr/bin/env python3
"""Render 8 multi-angle Cycles OPTIX audit views for Wave 3 Precinct #6:
   precinct_discovery_park (X[-1500, -700), Y[-1250, -370))

Links modular/site/precincts/precinct_discovery_park.blend +
modular/site/terrain/campus_terrain.blend + adjacent Wave 1 roads/parking +
real Purdue Discovery Park buildings into a temporary preview-only scene
(NEVER edits precinct_discovery_park.blend).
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
PRECINCT_BLEND = MODULAR / "site" / "precincts" / "precinct_discovery_park.blend"
TERRAIN_BLEND = MODULAR / "site" / "terrain" / "campus_terrain.blend"
ROADS_STATE_BLEND = MODULAR / "site" / "roads" / "roads_mitch_daniels_state.blend"
ROADS_WEST_BLEND = MODULAR / "site" / "roads" / "roads_west_south.blend"
ROADS_PARKING_BLEND = MODULAR / "site" / "roads" / "roads_parking_service.blend"
OUT_DIR = ROOT / "audit" / "site" / "precinct_discovery_park"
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
    scene.cycles.transparent_max_bounces = 24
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
    world = bpy.data.worlds.new("Purdue_DiscoveryPark_Daylight_Sky")
    nt = world.node_tree
    nt.nodes.clear()
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(145.0)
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
        # Detailed hero Discovery Park buildings + immediate neighbors
        "birck_nanotechnology_center",
        "bindley_bioscience_center",
        "burton_morgan_center",
        "convergence_center",
        "flex_lab",
        "hall_for_discovery_and_learning_research",
        "niswonger_aviation_tech",
        "benjamin_harrison_hall",
        "mccutcheon_hall",
        # Massing Discovery Park buildings filling local footprints
        "massing_mann_hall_2b4ebda",
        "massing_purdue_police_department_19f467e",
        "massing_purdue_village_administration_building_3faae6c",
        "massing_hockmeyer_hall_of_structural_biology_hock_4d524ab",
        "massing_house_941664819_9c60e13",
        "massing_house_1088705223_ad6a78b",
        "massing_provenance_apartments_001_1b3223b",
        "massing_provenance_apartments_002_a9a7f4a",
        "massing_provenance_apartments_003_682c8e8",
        "massing_provenance_apartments_004_1bc10e3",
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
    cam_obj.data.clip_end = 3000.0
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

    link_collection_instance(scene, TERRAIN_BLEND, "Terrain_Campus_Wabash", "Ctx_Terrain")
    link_collection_instance(scene, ROADS_STATE_BLEND, "Roads_Mitch_Daniels_State", "Ctx_Roads_State")
    link_collection_instance(scene, ROADS_WEST_BLEND, "Roads_West_South", "Ctx_Roads_West")
    link_collection_instance(scene, ROADS_PARKING_BLEND, "Roads_Parking_Service", "Ctx_Roads_Parking")
    link_collection_instance(scene, PRECINCT_BLEND, "Precinct_Discovery_Park", "Hero_Discovery_Park")
    link_context_buildings(scene)

    cam_data = bpy.data.cameras.new("AuditCam")
    cam_obj = bpy.data.objects.new("AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)

    views = [
        # 1. Top-down orthophoto covering Discovery Park precinct X[-1500, -700], Y[-1250, -370]
        ("01_topdown_precinct_ortho.png", (-1040.0, -730.0, 650.0), (-1040.0, -730.0, 0.0), 28.0, 960.0),
        # 2. Eye-level Birck & Bindley North Research Mall looking east across Birck brick entrance, monolith, prairie bioswale & Bindley!
        ("02_eyelevel_birck_bindley_research_mall.png", (-948.0, -462.5, 2.7), (-846.0, -472.0, 3.8), 25.0, None),
        # 3. Eye-level Burton D. Morgan Plaza, Mann Hall & Martin Jischke / Mitch Daniels Blvd frontage
        ("03_eyelevel_burton_morgan_jischke_plaza.png", (-742.0, -446.0, 2.7), (-778.0, -406.0, 3.2), 25.0, None),
        # 4. Eye-level Convergence Center & Mitch Daniels Blvd Innovation Gateway
        ("04_eyelevel_convergence_mitch_daniels_gateway.png", (-1102.0, -466.0, 2.8), (-1138.0, -412.0, 4.5), 25.0, None),
        # 5. Eye-level Discovery Park Stormwater Retention Pond & Native Indiana Prairie Bioswales
        ("05_eyelevel_stormwater_pond_prairie_bioswales.png", (-972.0, -637.5, 2.9), (-916.0, -674.0, 0.8), 25.0, None),
        # 6. Eye-level Flex Lab & Hall for Discovery and Learning Research (DLR) South Research Quad
        ("06_eyelevel_flex_lab_dlr_south_quad.png", (-824.0, -640.0, 2.7), (-746.0, -672.0, 4.0), 25.0, None),
        # 7. Close-up Convergence Center modern limestone seatwall, sunken rain garden, LED pedestrian bollards & teak bench
        ("07_closeup_limestone_seatwall_raingarden_bollard.png", (-1148.0, -464.5, 2.2), (-1129.0, -451.0, 0.65), 32.0, None),
        # 8. Close-up Birck/Bindley research plaza: concrete/brick walk, unobstructed Wayfinding Monolith, Wave5 bike racks, limestone rain garden!
        ("08_closeup_birck_bindley_walk_monolith_bikeracks.png", (-924.0, -469.0, 2.2), (-898.0, -456.0, 1.0), 30.0, None),
    ]

    only_prefixes = []
    if "--only" in sys.argv:
        idx = sys.argv.index("--only")
        only_prefixes = sys.argv[idx + 1:]

    for fname, loc, tgt, lens, ortho in views:
        if only_prefixes and not any(fname.startswith(p) for p in only_prefixes):
            continue
        render_cam(scene, cam_obj, fname, loc, tgt, lens=lens, ortho_scale=ortho)

    log("All 8 Discovery Park audit views rendered successfully!")


if __name__ == "__main__":
    main()
