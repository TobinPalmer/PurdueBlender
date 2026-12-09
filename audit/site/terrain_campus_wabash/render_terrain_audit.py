#!/usr/bin/env python3
"""Render multi-angle audit verification views for Wave 1 terrain_campus_wabash.

Links modular/site/terrain/campus_terrain.blend (read-only) into a temporary
preview scene (NEVER edits campus_terrain.blend or any building .blend) and
renders 8 verification views into audit/site/terrain_campus_wabash/:
  01_topdown_campus_elevation_ortho.png
  02_slayter_hill_oblique.png
  03_state_st_hill_wabash_overview.png
  04_closeup_myers_pedestrian_bridge.png
  05_closeup_columbia_state_st_bridges.png
  06_closeup_harrison_bridge_riprap.png
  07_pad_contact_walc_belltower.png
  08_pad_contact_slayter_hill_base.png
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
TERRAIN_BLEND = ROOT / "modular" / "site" / "terrain" / "campus_terrain.blend"
MODULAR = ROOT / "modular"
OUT_DIR = ROOT / "audit" / "site" / "terrain_campus_wabash"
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
                log(f"Cycles GPU enabled: {dtype} ({len(gpus)} device(s))")
                break
        except Exception:
            pass
    if not device_set:
        scene.cycles.device = "CPU"
        log("Cycles CPU mode")

    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1000
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -2.45


def setup_sky(scene: bpy.types.Scene) -> None:
    world = bpy.data.worlds.new("Audit_Daylight_Sky")
    nt = world.node_tree
    nt.nodes.clear()
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(19.0)
    sky.sun_rotation = math.radians(125.0)
    sky.air_density = 1.2
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.28
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = world


def link_terrain(scene: bpy.types.Scene) -> None:
    with bpy.data.libraries.load(str(TERRAIN_BLEND), link=True) as (src, dst):
        dst.collections = ["Terrain_Campus_Wabash"]
    inst = bpy.data.objects.new("Terrain_Preview_Instance", None)
    inst.instance_type = "COLLECTION"
    inst.instance_collection = dst.collections[0]
    scene.collection.objects.link(inst)


def link_context_buildings(scene: bpy.types.Scene) -> None:
    """Link 6 real campus buildings from modular/manifest.json into preview scene only."""
    manifest = json.loads((MODULAR / "manifest.json").read_text(encoding="utf-8"))
    by_id = {a["id"]: a for a in manifest["assets"]}
    target_ids = [
        "walc",
        "bell_tower",
        "hovde_hall",
        "mechanical_engineering",
        "owen_hall",
        "massing_slayter_center_for_performing_arts_f45259b",
    ]
    for bid in target_ids:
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
        log(f"Linked preview context building: {bid}")


def render_cam(
    scene: bpy.types.Scene,
    cam_obj: bpy.types.Object,
    filename: str,
    loc: tuple[float, float, float],
    target: tuple[float, float, float],
    lens: float = 35.0,
    ortho_scale: float | None = None,
) -> None:
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.5
    cam_obj.data.clip_end = 10000.0
    out_p = OUT_DIR / filename
    scene.render.filepath = str(out_p)
    bpy.ops.render.render(write_still=True)
    log(f"Rendered {filename}")


def main() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    setup_render(scene)
    setup_sky(scene)
    link_terrain(scene)
    link_context_buildings(scene)

    cam_data = bpy.data.cameras.new("AuditCam")
    cam_obj = bpy.data.objects.new("AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    views = [
        # 1. Full campus + Wabash River top-down ortho
        ("01_topdown_campus_elevation_ortho.png", (400.0, 100.0, 2600.0), (400.0, 100.0, 0.0), 35.0, 4200.0),
        # 2. Slayter Hill oblique looking across Slayter Center up the grassy amphitheater slope
        ("02_slayter_hill_oblique.png", (-610.0, 405.0, 62.0), (-845.0, 565.0, 4.0), 30.0, None),
        # 3. State Street Hill & Wabash River valley overview showing descent, river, riprap, and all 3 bridges
        ("03_state_st_hill_wabash_overview.png", (640.0, -720.0, 175.0), (1380.0, -640.0, -14.0), 26.0, None),
        # 4. Close-up of John T. Myers Pedestrian Bridge (arches, brick deck, overlooks, piers, riprap)
        ("04_closeup_myers_pedestrian_bridge.png", (1245.0, -765.0, -5.5), (1345.0, -865.0, -11.5), 32.0, None),
        # 5. Close-up of Columbia Street & South Street (State St) Twin Bridges
        ("05_closeup_columbia_state_st_bridges.png", (1185.0, -865.0, 10.0), (1365.0, -1015.0, -12.0), 28.0, None),
        # 6. Close-up of William Henry Harrison Memorial Bridge (4-lane piers, median, riprap banks)
        ("06_closeup_harrison_bridge_riprap.png", (1260.0, -145.0, 5.0), (1430.0, -240.0, -12.0), 32.0, None),
        # 7. Building-pad contact check: WALC, Bell Tower, Hovde, ME flush at Z=0 on Z=-0.02m subgrade
        ("07_pad_contact_walc_belltower.png", (-85.0, -65.0, 8.5), (22.0, 12.0, 4.0), 30.0, None),
        # 8. Building-pad contact check: Slayter Center base flush at Z=0 transitioning smoothly up Slayter Hill
        ("08_pad_contact_slayter_hill_base.png", (-705.0, 442.0, 5.5), (-805.0, 535.0, 5.0), 28.0, None),
    ]

    for fname, loc, tgt, lens, ortho in views:
        render_cam(scene, cam_obj, fname, loc, tgt, lens=lens, ortho_scale=ortho)

    log("All 8 terrain audit renders completed.")


if __name__ == "__main__":
    main()
