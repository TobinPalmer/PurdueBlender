"""25-View Cycles OPTIX GPU Review Render Suite for Rank 104: Alpha Tau Omega (10 Ext + 12 Int + 3 Multi-Floor Cutaways, strictly post-save!)."""
from __future__ import annotations

import argparse
import math
import sys
import time
from pathlib import Path
import bpy
from mathutils import Vector

REPO = Path(__file__).resolve().parents[3]
SCRIPTS_DIR = REPO / "audit/massing_house_301840870_c45a5f4/second_pass/scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from ato_core import uv_to_world

ASSET_ID = "massing_house_301840870_c45a5f4"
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
    world = bpy.data.worlds.new("ATO_Review_World")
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
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.use_denoising=True
    sky = setup_world(scene)
    add_surround_ground(scene)

    cam_d = bpy.data.cameras.new("Review_Cam")
    cam = bpy.data.objects.new("Review_Cam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam

    out_dir = REPO / f"audit/{ASSET_ID}/second_pass/{args.rev}"
    out_dir.mkdir(parents=True, exist_ok=True)

    # (name, loc_uvz, tgt_uvz, lens, mode, sun_rot_deg, exposure, (w,h), spp)
    views = [
        # 10 Exterior Views (360° + hero close-ups of Crenellated Gothic Entry Tower, North Oriel/Chimney & NW Monument!)
        ("01_ext_hero_west_russell", (-40.0, 0.0, 5.6), (-6.0, 0.0, 5.8), 28.0, "ext", 225.0, -0.78, (1440, 900), 64),
        ("02_ext_nw_tower_dormers_gsv", (-29.5, 22.0, 4.8), (-4.0, 4.0, 5.6), 26.0, "ext", 215.0, -0.78, (1440, 900), 64),
        ("03_ext_sw_tower_1963_gsv", (-31.0, -24.5, 5.0), (-4.0, -4.0, 5.6), 26.0, "ext", 240.0, -0.78, (1440, 900), 64),
        ("04_ext_north_oriel_chimney", (-2.0, 44.5, 6.6), (0.0, 12.0, 7.4), 26.0, "ext", 200.0, -0.78, (1440, 900), 64),
        ("05_ext_ne_kitchen_chimney", (28.0, 26.0, 5.4), (2.0, 7.0, 5.8), 28.0, "ext", 145.0, -0.78, (1440, 900), 64),
        ("06_ext_se_east_rear_1963", (28.5, -24.0, 5.4), (0.0, -4.0, 5.6), 26.0, "ext", 150.0, -0.78, (1440, 900), 64),
        ("07_ext_aerial_sw", (-42.0, -34.0, 34.0), (-1.0, 0.0, 4.5), 34.0, "ext", 225.0, -0.82, (1440, 900), 64),
        ("08_ext_aerial_ne", (38.0, 34.0, 34.0), (-1.0, 0.0, 4.5), 34.0, "ext", 155.0, -0.82, (1440, 900), 64),
        ("09_ext_closeup_gothic_tower", (-22.5, 1.5, 4.2), (-11.2, 1.5, 4.8), 32.0, "ext", 225.0, -0.78, (1280, 800), 64),
        ("10_ext_closeup_nw_monument", (-20.0, 20.5, 2.0), (-13.0, 14.5, 1.8), 32.0, "ext", 215.0, -0.78, (1280, 800), 64),
        # 12 Interior Views covering ALL 3 Floors & Every NRHP Signature Space!
        ("11_int_f1_foyer_flagstone_stair", (-9.0, 2.7, 2.72), (-2.6, -1.8, 2.25), 21.0, "int", 225.0, -0.35, (1280, 800), 64),
        ("12_int_f1_living_inglenook", (-3.8, 9.6, 2.75), (1.0, 17.5, 2.55), 22.0, "int", 210.0, -0.35, (1280, 800), 64),
        ("13_int_f1_billiards_lounge", (3.6, 3.0, 2.75), (-0.8, -2.4, 2.25), 22.0, "int", 225.0, -0.35, (1280, 800), 64),
        ("14_int_f1_formal_dining_hall", (-7.1, -12.8, 2.75), (1.4, -6.4, 2.30), 21.0, "int", 150.0, -0.35, (1280, 800), 64),
        ("15_int_f1_commercial_kitchen", (10.9, 10.9, 2.75), (6.6, 15.6, 2.25), 20.0, "int", 145.0, -0.35, (1280, 800), 64),
        ("16_int_f1_library_study", (-7.3, -14.2, 2.75), (-2.4, -17.2, 2.25), 21.0, "int", 235.0, -0.35, (1280, 800), 64),
        ("17_int_f1_ada_restroom", (1.10, -14.1, 2.68), (-0.30, -17.9, 2.15), 18.0, "int", 170.0, -0.35, (1280, 800), 64),
        ("18_int_f2_oriel_study_lounge", (3.8, 17.6, 5.75), (-4.2, 13.8, 5.35), 20.0, "int", 200.0, -0.35, (1280, 800), 64),
        ("19_int_f2_chapter_suite_nw", (-2.95, 11.45, 5.75), (-7.80, 5.60, 5.15), 21.0, "int", 220.0, -0.35, (1280, 800), 64),
        ("20_int_f2_corridor", (-1.38, -12.6, 5.75), (-1.38, 10.0, 5.55), 24.0, "int", 225.0, -0.35, (1280, 800), 64),
        ("21_int_f3_ritual_chapter_hall", (-4.1, -9.2, 8.55), (0.2, -16.2, 8.15), 21.0, "int", 235.0, -0.35, (1280, 800), 64),
        ("22_int_f3_dormer_suite", (-2.85, 9.95, 8.50), (-6.20, 6.60, 8.05), 20.0, "int", 220.0, -0.35, (1280, 800), 64),
        # 3 Crystal-Clear Uncropped Multi-Floor Architectural Dollhouse Cutaways!
        ("23_cutaway_f1_plan", (0.0, 0.0, 62.0), (0.0, 0.0, 1.15), 36.0, "cut1", 225.0, -0.65, (1440, 1080), 64),
        ("24_cutaway_f2_plan", (0.0, 0.0, 65.0), (0.0, 0.0, 4.25), 36.0, "cut2", 225.0, -0.65, (1440, 1080), 64),
        ("25_cutaway_iso_3floor", (-36.0, -32.0, 37.0), (-1.0, 0.0, 4.5), 36.0, "cut3", 225.0, -0.65, (1440, 1080), 64),
    ]

    objs = {o.name: o for o in bpy.data.objects}
    t_all = time.time()
    views = [
        ("revive_entry",(-37,-24,7),(-9,-5,6),36,"ext",225,-.70,(1440,900),8),
        ("revive_kitchen",(-17.9,-17.4,5.85),(-19.7,-12.9,5.55),19,"int",225,-.25,(1300,850),8),
        ("revive_living",(-17.4,-14.3,5.88),(-20.45,-16.7,5.44),18,"int",225,-.25,(1300,850),8),
        ("revive_bedroom",(8.72,2.15,8.93),(9.90,5.1,8.05),20,"int",225,-.25,(1300,850),8),
        ("revive_corridor",(-20.8,-10.35,5.85),(7,-10.35,5.6),20,"int",225,-.25,(1300,850),8),
    ]
    for name, loc, tgt, lens, mode, srot, exp, (rw, rh), spp in views:
        if only and name not in only:
            continue
        t0 = time.time()
        for o in objs.values():
            if o.type == "MESH":
                o.hide_render = False
        if mode == "cut1":
            for k in ("ATO_Exterior_Shell", "ATO_Exterior_Trim", "ATO_Exterior_Glass", "ATO_Site_Foliage", "ATO_Floor1_Ceil", "ATO_Floor2_Main", "ATO_Floor2_Ceil", "ATO_Floor3_Main", "ATO_Floor3_Ceil"):
                if k in objs:
                    objs[k].hide_render = True
        elif mode == "cut2":
            for k in ("ATO_Exterior_Shell", "ATO_Exterior_Trim", "ATO_Exterior_Glass", "ATO_Site_Foliage", "ATO_Floor2_Ceil", "ATO_Floor3_Main", "ATO_Floor3_Ceil"):
                if k in objs:
                    objs[k].hide_render = True
        elif mode == "cut3":
            for k in ("ATO_Exterior_Shell", "ATO_Exterior_Trim", "ATO_Exterior_Glass", "ATO_Site_Foliage", "ATO_Floor1_Ceil", "ATO_Floor2_Ceil", "ATO_Floor3_Ceil"):
                if k in objs:
                    objs[k].hide_render = True

        cam.data.clip_start = 0.25 if mode.startswith("cut") else 0.08
        sky.sun_rotation = math.radians(srot)
        scene.view_settings.exposure = exp
        scene.render.resolution_x = int(rw*.65)
        scene.render.resolution_y = int(rh*.65)
        scene.cycles.samples = 7
        aim_camera(cam, loc, tgt, lens)

        scene.render.filepath = str(out_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {name}.png in {time.time() - t0:.1f}s")

    print(f"All requested views rendered in {time.time() - t_all:.1f}s -> {out_dir}")


if __name__ == "__main__":
    main()
