"""22-View Cycles OPTIX GPU Review Render Suite for Rank 231: Horizon Bank (strictly post-save!)."""
from __future__ import annotations

import argparse
import math
import os
import sys
import time
from pathlib import Path
import bpy
from mathutils import Vector

REPO = Path(__file__).resolve().parents[3]
SCRIPTS_DIR = REPO / "audit/massing_horizon_bank_debc8f2/second_pass/scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from horizon_core import uv_to_world

ASSET_ID = "massing_horizon_bank_debc8f2"
BLEND_PATH = REPO / f"modular/buildings/{ASSET_ID}.blend"


def setup_cycles_gpu(scene: bpy.types.Scene) -> None:
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type != "CPU"]
            if gpus:
                for d in prefs.devices:
                    d.use = (d.type != "CPU")
                scene.cycles.device = "GPU"
                print(f"Cycles GPU enabled: {backend}")
                break
        except Exception:
            pass
    scene.cycles.use_denoising = True
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"


def setup_world(scene: bpy.types.Scene) -> bpy.types.ShaderNodeTexSky:
    world = bpy.data.worlds.new("HB_Review_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.24
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "SINGLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(225.0)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.2
    if hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 1.0
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return sky


def add_surround_lawn(scene: bpy.types.Scene) -> bpy.types.Object:
    bpy.ops.mesh.primitive_plane_add(size=420.0, location=uv_to_world(0.0, 0.0, -0.14))
    ob = bpy.context.active_object
    ob.name = "Review_Surround_Ground"
    m = bpy.data.materials.new("Review_Grass")
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.17, 0.30, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    ob.data.materials.append(m)
    return ob


def aim_camera(cam: bpy.types.Object, loc_uvz: tuple[float, float, float], tgt_uvz: tuple[float, float, float], lens: float) -> None:
    loc = Vector(uv_to_world(*loc_uvz))
    tgt = Vector(uv_to_world(*tgt_uvz))
    cam.location = loc
    cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--only", default="")
    args = ap.parse_args(argv)
    only = {s.strip() for s in args.only.split(",") if s.strip()}

    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    setup_cycles_gpu(scene)
    sky = setup_world(scene)
    surround = add_surround_lawn(scene)

    cam_d = bpy.data.cameras.new("Review_Cam")
    cam = bpy.data.objects.new("Review_Cam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam

    out_dir = REPO / f"audit/{ASSET_ID}/second_pass/{args.rev}"
    out_dir.mkdir(parents=True, exist_ok=True)

    # (name, loc_uvz, tgt_uvz, lens, mode, sun_rot_deg, exposure, (w,h), spp)
    views = [
        # 10 Exterior Views (360° + close-ups, 100% clear of perimeter trees, rich balanced exposure!)
        ("01_ext_hero_west_nw_ave", (-32.0, -3.5, 4.2), (-6.0, 0.0, 2.8), 34.0, "ext", 225.0, -0.78, (1440, 900), 64),
        ("02_ext_nw_corner_gsv_match", (-31.0, 17.2, 3.8), (-7.5, 2.5, 2.4), 28.0, "ext", 215.0, -0.78, (1440, 900), 64),
        ("03_ext_sw_oblique_gsv_match", (-20.5, -22.5, 4.0), (-3.5, -2.0, 2.6), 32.0, "ext", 240.0, -0.78, (1440, 900), 64),
        ("04_ext_north_parking", (-4.5, 29.0, 3.8), (-3.5, 3.0, 2.6), 34.0, "ext", 200.0, -0.78, (1440, 900), 64),
        ("05_ext_ne_drivethru_atm", (23.5, 15.0, 3.8), (3.5, 1.0, 2.4), 34.0, "ext", 145.0, -0.78, (1440, 900), 64),
        ("06_ext_se_drivethru_south", (12.2, -21.5, 3.8), (1.5, -2.5, 2.4), 30.0, "ext", 150.0, -0.78, (1440, 900), 64),
        ("07_ext_aerial_sw", (-30.0, -26.0, 24.0), (-2.0, 0.0, 2.2), 36.0, "ext", 225.0, -0.82, (1440, 900), 64),
        ("08_ext_aerial_ne", (28.0, 26.0, 24.0), (-1.5, 0.0, 2.2), 36.0, "ext", 155.0, -0.82, (1440, 900), 64),
        ("09_ext_closeup_entry_tower", (-21.8, -1.5, 2.8), (-11.6, 0.0, 3.45), 34.0, "ext", 225.0, -0.78, (1280, 800), 64),
        ("10_ext_closeup_monument_sign", (-24.4, 8.8, 1.35), (-24.4, 13.8, 1.05), 42.0, "ext", 215.0, -0.78, (1280, 800), 64),
        # 10 Interior Views covering EVERY room cleanly!
        ("11_int_lobby_teller_hero", (-9.4, -0.2, 1.62), (-1.2, 0.0, 1.45), 24.0, "int", 225.0, -0.35, (1280, 800), 64),
        ("12_int_lobby_nw_lounge", (-4.8, 1.2, 1.60), (-9.2, 4.4, 1.15), 24.0, "int", 225.0, -0.35, (1280, 800), 64),
        ("13_int_lobby_sw_checkstand", (-3.8, -1.0, 1.60), (-8.5, -4.4, 1.15), 24.0, "int", 225.0, -0.35, (1280, 800), 64),
        ("14_int_teller_back_drivethru", (1.58, -3.55, 1.56), (2.55, 0.35, 1.32), 22.0, "int", 145.0, -0.35, (1280, 800), 64),
        ("15_int_steel_vault_open", (2.82, 7.05, 1.56), (0.35, 9.35, 1.25), 21.0, "int", 155.0, -0.25, (1280, 800), 64),
        ("16_int_nw_manager_suite", (-7.10, 7.15, 1.58), (-9.25, 9.35, 1.22), 24.0, "int", 215.0, -0.35, (1280, 800), 64),
        ("17_int_conf_room_screen", (-9.85, -8.55, 1.58), (-2.40, -8.70, 1.35), 24.0, "int", 230.0, -0.35, (1280, 800), 64),
        ("18_int_conf_room_windows", (-3.20, -7.40, 1.58), (-8.60, -9.40, 1.25), 24.0, "int", 230.0, -0.35, (1280, 800), 64),
        ("19_int_breakroom_advisor", (-2.68, 7.15, 1.55), (-1.15, 9.45, 1.20), 22.0, "int", 195.0, -0.35, (1280, 800), 64),
        ("20_int_ada_restroom", (1.78, -10.55, 1.52), (-0.75, -8.15, 1.05), 18.0, "int", 160.0, -0.35, (1280, 800), 64),
        # 2 Crystal-Clear Architectural Dollhouse Cutaway Views (HB_Interior_Ceiling hidden cleanly!)
        ("21_cutaway_plan", (-2.0, 0.0, 36.0), (-2.0, 0.0, 0.1), 36.0, "cut", 225.0, -0.65, (1440, 1080), 64),
        ("22_cutaway_iso", (-22.0, -20.0, 22.0), (-3.0, 0.0, 0.8), 38.0, "cut", 225.0, -0.65, (1440, 1080), 64),
    ]

    ext_shell = bpy.data.objects.get("HB_Exterior_Shell")
    ext_trim = bpy.data.objects.get("HB_Exterior_Trim")
    ext_glass = bpy.data.objects.get("HB_Exterior_Glass")
    int_ceil = bpy.data.objects.get("HB_Interior_Ceiling")
    foliage = bpy.data.objects.get("HB_Site_Foliage")

    t_all = time.time()
    for name, loc, tgt, lens, mode, srot, exp, (rw, rh), spp in views:
        if only and name not in only:
            continue
        t0 = time.time()
        for o in (ext_shell, ext_trim, ext_glass, int_ceil, foliage, surround):
            if o:
                o.hide_render = False
        if mode == "cut":
            for o in (ext_shell, ext_trim, ext_glass, int_ceil, foliage):
                if o:
                    o.hide_render = True
            cam.data.clip_start = 0.2
        else:
            cam.data.clip_start = 0.08

        sky.sun_rotation = math.radians(srot)
        scene.view_settings.exposure = exp
        scene.render.resolution_x = rw
        scene.render.resolution_y = rh
        scene.cycles.samples = spp
        aim_camera(cam, loc, tgt, lens)

        scene.render.filepath = str(out_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {name}.png in {time.time() - t0:.1f}s")

    print(f"All requested views rendered in {time.time() - t_all:.1f}s -> {out_dir}")


if __name__ == "__main__":
    main()
