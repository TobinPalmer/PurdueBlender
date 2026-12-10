"""25-View Cycles OPTIX GPU Review Render Suite for Rank 86: Sigma Pi (10 Ext + 12 Int + 3 Multi-Floor Cutaways, strictly post-save!)."""
from __future__ import annotations

import argparse
import math
import sys
import time
from pathlib import Path
import bpy
from mathutils import Vector

REPO = Path(__file__).resolve().parents[3]
SCRIPTS_DIR = REPO / "audit/massing_house_301836568_0fbca0e/second_pass/scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from sp_core import uv_to_world

ASSET_ID = "massing_house_301836568_0fbca0e"
BLEND_PATH = REPO / f"modular/buildings/{ASSET_ID}.blend"


def setup_cycles_gpu(scene: bpy.types.Scene) -> None:
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            if any(d.type != "CPU" for d in prefs.devices):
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
    world = bpy.data.worlds.new("SP_Review_World")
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
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return sky


def add_surround_ground(scene: bpy.types.Scene) -> bpy.types.Object:
    bpy.ops.mesh.primitive_plane_add(size=420.0, location=uv_to_world(0.0, 0.0, -0.14))
    ob = bpy.context.active_object
    ob.name = "Review_Surround_Ground"
    m = bpy.data.materials.new("Review_Grass")
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.16, 0.29, 0.11, 1.0)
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
    surround = add_surround_ground(scene)

    cam_d = bpy.data.cameras.new("Review_Cam")
    cam = bpy.data.objects.new("Review_Cam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam

    out_dir = REPO / f"audit/{ASSET_ID}/second_pass/{args.rev}"
    out_dir.mkdir(parents=True, exist_ok=True)

    # (name, loc_uvz, tgt_uvz, lens, mode, sun_rot_deg, exposure, (w,h), spp)
    views = [
        # 10 Exterior Views (360° + close-ups of Sigma Pi Badge/Catslide, NW Monument & Sand Volleyball!)
        ("01_ext_hero_west_russell", (-36.0, -2.0, 5.5), (-6.0, 0.0, 5.2), 30.0, "ext", 225.0, -0.78, (1440, 900), 64),
        ("02_ext_nw_russell_4th_gsv", (-26.5, 25.0, 4.6), (-4.0, 6.0, 4.8), 26.0, "ext", 215.0, -0.78, (1440, 900), 64),
        ("03_ext_sw_catslide_gsv", (-28.5, -24.5, 4.8), (-4.0, -5.0, 5.2), 28.0, "ext", 240.0, -0.78, (1440, 900), 64),
        ("04_ext_north_volleyball", (-2.0, 39.5, 5.2), (-2.0, 11.0, 4.8), 30.0, "ext", 200.0, -0.78, (1440, 900), 64),
        ("05_ext_ne_chimney_kitchen", (28.0, 22.0, 5.2), (2.0, 3.0, 4.8), 30.0, "ext", 145.0, -0.78, (1440, 900), 64),
        ("06_ext_se_solarium_east", (26.5, -24.5, 5.0), (2.0, -6.0, 4.8), 28.0, "ext", 150.0, -0.78, (1440, 900), 64),
        ("07_ext_aerial_sw", (-38.0, -34.0, 32.0), (-1.0, 0.0, 4.0), 34.0, "ext", 225.0, -0.82, (1440, 900), 64),
        ("08_ext_aerial_ne", (36.0, 34.0, 32.0), (-1.0, 0.0, 4.0), 34.0, "ext", 155.0, -0.82, (1440, 900), 64),
        ("09_ext_closeup_catslide_badge", (-22.0, -5.8, 3.6), (-9.6, -5.8, 3.8), 34.0, "ext", 225.0, -0.78, (1280, 800), 64),
        ("10_ext_closeup_nw_monument_bench", (-19.2, 23.0, 1.8), (-12.5, 16.5, 1.5), 34.0, "ext", 215.0, -0.78, (1280, 800), 64),
        # 12 Interior Views covering ALL 3 Floors cleanly!
        ("11_int_f1_foyer_heritage_stair", (-5.4, -6.6, 2.75), (-0.8, -2.2, 2.55), 22.0, "int", 225.0, -0.35, (1280, 800), 64),
        ("12_int_f1_greathall_fireplace", (-6.2, 7.6, 2.75), (-0.4, 10.6, 2.55), 22.0, "int", 215.0, -0.35, (1280, 800), 64),
        ("13_int_f1_greathall_billiards", (-8.4, 0.4, 2.75), (-3.5, 4.4, 2.25), 22.0, "int", 225.0, -0.35, (1280, 800), 64),
        ("14_int_f1_formal_dining_hall", (2.1, -9.2, 2.75), (6.0, 0.6, 2.35), 22.0, "int", 150.0, -0.35, (1280, 800), 64),
        ("15_int_f1_commercial_kitchen", (6.5, 4.8, 2.75), (2.4, 7.8, 2.25), 20.0, "int", 145.0, -0.35, (1280, 800), 64),
        ("16_int_f1_library_study", (-8.8, -8.8, 2.75), (-3.2, -13.0, 2.25), 22.0, "int", 235.0, -0.35, (1280, 800), 64),
        ("17_int_f1_ada_restroom", (0.52, -7.85, 2.68), (-0.70, -9.65, 2.15), 18.0, "int", 170.0, -0.35, (1280, 800), 64),
        ("18_int_f2_study_lounge", (-8.8, -15.6, 5.65), (-4.4, -11.4, 5.25), 20.0, "int", 235.0, -0.35, (1280, 800), 64),
        ("19_int_f2_chapter_suite_nw", (-4.55, 10.55, 5.60), (-8.40, 5.60, 5.05), 21.0, "int", 220.0, -0.35, (1280, 800), 64),
        ("20_int_f2_corridor", (-3.08, -8.8, 5.65), (-3.08, 9.0, 5.45), 24.0, "int", 225.0, -0.35, (1280, 800), 64),
        ("21_int_f3_ritual_chapter_hall", (-8.4, -10.5, 8.25), (-4.2, -14.8, 7.90), 22.0, "int", 235.0, -0.35, (1280, 800), 64),
        ("22_int_f3_dormer_suite", (-4.55, 10.55, 8.22), (-8.40, 6.20, 7.72), 21.0, "int", 220.0, -0.35, (1280, 800), 64),
        # 3 Crystal-Clear Uncropped Multi-Floor Architectural Dollhouse Cutaways!
        ("23_cutaway_f1_plan", (0.0, 0.0, 56.0), (0.0, 0.0, 1.2), 36.0, "cut1", 225.0, -0.65, (1440, 1080), 64),
        ("24_cutaway_f2_plan", (0.0, 0.0, 59.0), (0.0, 0.0, 4.1), 36.0, "cut2", 225.0, -0.65, (1440, 1080), 64),
        ("25_cutaway_iso_3floor", (-34.0, -30.0, 35.0), (-1.0, -1.0, 4.5), 36.0, "cut3", 225.0, -0.65, (1440, 1080), 64),
    ]

    objs = {o.name: o for o in bpy.data.objects}
    t_all = time.time()
    for name, loc, tgt, lens, mode, srot, exp, (rw, rh), spp in views:
        if only and name not in only:
            continue
        t0 = time.time()
        for o in objs.values():
            if o.type == "MESH":
                o.hide_render = False
        if mode == "cut1":
            for k in ("SP_Exterior_Shell", "SP_Exterior_Trim", "SP_Exterior_Glass", "SP_Site_Foliage", "SP_Floor1_Ceil", "SP_Floor2_Main", "SP_Floor2_Ceil", "SP_Floor3_Main", "SP_Floor3_Ceil"):
                if k in objs:
                    objs[k].hide_render = True
        elif mode == "cut2":
            for k in ("SP_Exterior_Shell", "SP_Exterior_Trim", "SP_Exterior_Glass", "SP_Site_Foliage", "SP_Floor2_Ceil", "SP_Floor3_Main", "SP_Floor3_Ceil"):
                if k in objs:
                    objs[k].hide_render = True
        elif mode == "cut3":
            for k in ("SP_Exterior_Shell", "SP_Exterior_Trim", "SP_Exterior_Glass", "SP_Site_Foliage", "SP_Floor1_Ceil", "SP_Floor2_Ceil", "SP_Floor3_Ceil"):
                if k in objs:
                    objs[k].hide_render = True

        cam.data.clip_start = 0.25 if mode.startswith("cut") else 0.08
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
