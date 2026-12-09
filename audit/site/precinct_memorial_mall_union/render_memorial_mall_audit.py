#!/usr/bin/env python3
"""Render 8 multi-angle contextual Cycles OPTIX audit views for Wave 2 Tier 1 Hero Precinct #3:
   precinct_memorial_mall_union (X[-160, 280), Y[-370, -130))

Links read-only into a temporary preview scene (NEVER modifies precinct or any library/building):
  - modular/site/precincts/precinct_memorial_mall_union.blend
  - modular/site/terrain/campus_terrain.blend
  - Wave 1 roads (roads_mitch_daniels_state, roads_central_ns, roads_parking_service)
  - Existing Loeb Fountain / Founders Park objects from campus_site.blend (stitch check!)
  - Real nearby Purdue detailed + massing buildings from modular/manifest.json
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
PRECINCT_BLEND = MODULAR / "site" / "precincts" / "precinct_memorial_mall_union.blend"
TERRAIN_BLEND = MODULAR / "site" / "terrain" / "campus_terrain.blend"
SITE_BLEND = MODULAR / "site" / "campus_site.blend"
ROADS_DIR = MODULAR / "site" / "roads"
OUT_DIR = ROOT / "audit" / "site" / "precinct_memorial_mall_union"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def log(msg: str) -> None:
    print(f"[{time.time() - t0:6.2f}s] {msg}", flush=True)


def setup_render(scene: bpy.types.Scene) -> None:
    try:
        bpy.ops.preferences.addon_enable(module="cycles")
    except Exception:
        pass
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
        log("Cycles fallback: CPU")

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
    world = bpy.data.worlds.new("Purdue_MemorialMall_Sky")
    nt = world.node_tree
    nt.nodes.clear()
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(35.0)
    sky.sun_rotation = math.radians(145.0)
    sky.air_density = 1.15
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


def link_loeb_fountain_preview(scene: bpy.types.Scene) -> None:
    """Link ONLY existing Loeb Fountain & Founders Park objects from campus_site.blend (read-only preview stitch check)."""
    if not SITE_BLEND.is_file():
        return
    with bpy.data.libraries.load(str(SITE_BLEND), link=True) as (src, dst):
        names = [n for n in src.objects if n.startswith(("Loeb", "FoundersPark"))]
        dst.objects = names
    cnt = 0
    for ob in dst.objects:
        if ob is not None:
            scene.collection.objects.link(ob)
            cnt += 1
    log(f"Linked {cnt} existing Loeb Fountain / Founders Park objects from campus_site.blend.")


def link_precinct_buildings(scene: bpy.types.Scene) -> None:
    manifest = json.loads((MODULAR / "manifest.json").read_text(encoding="utf-8"))
    by_id = {a["id"]: a for a in manifest["assets"]}
    bids = [
        # Inside precinct
        "purdue_memorial_union", "stewart_center", "hicks_library", "university_hall",
        "massing_stone_hall_ston_d3f479a", "massing_schleman_hall_schm_ad4b05b",
        "class_of_1950", "wetherill_laboratory_of_chemistry",
        "massing_grissom_hall_01fd0e0", "massing_union_club_hotel_0d22460",
        # Immediate visual context around perimeter
        "stanley_coulter_hall", "brown_laboratory_of_chemistry", "bell_tower", "walc",
        "beering_hall", "math_sciences", "krannert_building", "rawls_hall",
        "massing_st_thomas_aquinas_5535390", "massing_phi_delta_theta_258cddd",
        "massing_university_book_store_717bf2c", "massing_university_church_84b2a1b",
        "massing_grant_street_parking_garage_pgg_f46c894",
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
    link_collection_instance(scene, ROADS_DIR / "roads_mitch_daniels_state.blend", "Roads_MitchDaniels_State", "Preview_Roads_State")
    link_collection_instance(scene, ROADS_DIR / "roads_central_ns.blend", "Roads_Central_NS", "Preview_Roads_CentralNS")
    link_collection_instance(scene, ROADS_DIR / "roads_parking_service.blend", "Roads_Parking_Service", "Preview_Roads_Parking")
    link_collection_instance(scene, PRECINCT_BLEND, "Precinct_Memorial_Mall_Union", "Preview_Precinct_MMU")
    link_loeb_fountain_preview(scene)
    link_precinct_buildings(scene)

    cam_data = bpy.data.cameras.new("AuditCam")
    cam_obj = bpy.data.objects.new("AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    views = [
        # 1. Full precinct top-down orthophoto check (X[-160, 280] Y[-370, -130])
        ("01_topdown_precinct_ortho.png", (60.0, -250.0, 440.0), (60.0, -250.0, 0.0), 35.0, 470.0),
        # 2. Eye-level: Memorial Mall South Gateway Piers looking north toward Loeb Fountain, University Hall & Bell Tower
        ("02_eyelevel_memorial_mall_north.png", (-50.0, -355.2, 2.05), (-50.0, -240.0, 6.2), 23.0, None),
        # 3. Eye-level: PMU South Ceremonial Plaza & Gateway Piers from Mitch Daniels Blvd looking straight to PMU South Tower
        ("03_eyelevel_pmu_south_gateway.png", (219.9, -365.0, 2.15), (219.9, -312.0, 9.5), 24.0, None),
        # 4. Eye-level: Memorial Mall East / Unfinished Block P looking toward Stewart Center & Hicks Plaza
        ("04_eyelevel_stewart_hicks_courtyard.png", (-27.0, -278.0, 2.1), (18.0, -258.0, 5.0), 24.0, None),
        # 5. Eye-level: Founders Garden Radial Circular Plaza (PMU North / Stewart North Quad — unobstructed!)
        ("05_eyelevel_founders_garden_plaza.png", (141.0, -191.5, 2.15), (160.0, -173.5, 2.6), 24.0, None),
        # 6. Eye-level: Oval Drive, University Hall East Forecourt, John Purdue Grave & Loeb Fountain Surround (unobstructed!)
        ("06_eyelevel_university_hall_oval_loeb.png", (-90.5, -262.0, 2.1), (-106.0, -234.0, 5.5), 24.0, None),
        # 7. Close-up: John Purdue's Grave & Memorial Plaza (limestone ledger, bronze plaque, flanking mulch beds, benches, acorn lamps)
        ("07_closeup_john_purdue_grave_memorial.png", (-78.0, -242.0, 1.70), (-85.2, -235.6, 0.60), 30.0, None),
        # 8. Close-up: PMU South Plaza tiered limestone seatwall, curbed mulch bed, Wayfinding Monolith & double acorn lamp
        ("08_closeup_pmu_seatwall_wayfinding.png", (199.0, -358.5, 1.68), (210.0, -338.0, 1.25), 26.0, None),
    ]

    import sys
    only_prefixes = None
    if "--" in sys.argv:
        extra = sys.argv[sys.argv.index("--") + 1 :]
        if extra:
            only_prefixes = tuple(extra)

    for fname, loc, tgt, lens, ortho in views:
        if only_prefixes and not fname.startswith(only_prefixes):
            continue
        render_cam(scene, cam_obj, fname, loc, tgt, lens=lens, ortho_scale=ortho)

    log("All 8 Memorial Mall & Union audit renders completed.")


if __name__ == "__main__":
    main()
