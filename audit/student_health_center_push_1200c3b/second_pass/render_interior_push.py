"""
100% Native-Lit Interior, Cutaway & Matched Exterior Probe Renderer for PUSH
============================================================================
Building ID: massing_student_health_center_push_1200c3b (Rank 43)
Uses ONLY the exact built-in native lights inside the .blend asset + neutral
daylight Nishita sky (ZERO injected interior fill lights!).

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
      modular/buildings/massing_student_health_center_push_1200c3b.blend \
      --python audit/massing_student_health_center_push_1200c3b/second_pass/render_interior_push.py < /dev/null -- \
      --out-int audit/massing_student_health_center_push_1200c3b/second_pass/revision_r01/renders_interior \
      --out-probes audit/massing_student_health_center_push_1200c3b/second_pass/revision_r01/renders_probes \
      --res 1000 --samples 14
"""

import os
import sys
import math
import argparse
import bpy
from mathutils import Vector

CX, CY = -205.40750336305015, 330.6138910190393
ROT_DEG = -50.65699509691183
ROT_RAD = math.radians(ROT_DEG)
COS_R = math.cos(ROT_RAD)
SIN_R = math.sin(ROT_RAD)


def uvz_to_xyz(u, v, z):
    return Vector((CX + u * COS_R - v * SIN_R, CY + u * SIN_R + v * COS_R, z))


def setup_cycles(scene, res, samples):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 4
    scene.render.resolution_x = res
    scene.render.resolution_y = int(round(res * 0.72))
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Base Contrast"
    except Exception:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    # Neutral daylight sky + clean sun (exact exposure match to sp_render.py; ZERO injected interior lights!)
    world = bpy.data.worlds.new("PUSH_Neutral_Daylight")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.58, 0.68, 0.82, 1.0)
    bg.inputs["Strength"].default_value = 0.85
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sun_data = bpy.data.lights.new("PUSH_Neutral_Sun", "SUN")
    sun_data.energy = 3.2
    sun_data.color = (1.0, 0.97, 0.92)
    sun_data.angle = math.radians(2.0)
    sun_ob = bpy.data.objects.new("PUSH_Neutral_Sun", sun_data)
    sun_ob.rotation_euler = (math.radians(48.0), math.radians(10.0), math.radians(42.0))
    scene.collection.objects.link(sun_ob)

    # Neutral matte plaza ground plane strictly at Z = -0.015 (clear of grade!)
    bpy.ops.mesh.primitive_plane_add(size=240.0, location=(CX, CY, -0.015))
    gnd = bpy.context.active_object
    gnd.name = "_Render_Ground_Plane"
    gm = bpy.data.materials.new("_Render_Ground_Mat")
    gm.use_nodes = True
    gb = gm.node_tree.nodes.get("Principled BSDF")
    gb.inputs["Base Color"].default_value = (0.34, 0.35, 0.33, 1.0)
    gb.inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(gm)


def aim_camera(cam, eye, target, lens=24.0):
    cam.data.type = "PERSP"
    cam.data.lens = lens
    cam.data.clip_start = 0.05
    cam.data.clip_end = 500.0
    cam.location = eye
    direction = (target - eye).normalized()
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def render_cutaway(scene, cam, col_meshes, z_cut, out_path, res, ortho_scale=78.0):
    # Apply temporary Boolean difference box cutting everything above z_cut
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(CX, CY, z_cut + 25.0))
    cutter = bpy.context.active_object
    cutter.name = "_Temp_Cutaway_Cutter"
    cutter.scale = (140.0, 140.0, 50.0)
    cutter.hide_render = True
    cutter.hide_viewport = True

    mods = []
    for ob in col_meshes:
        m = ob.modifiers.new(name="_Cutaway", type="BOOLEAN")
        m.operation = "DIFFERENCE"
        m.object = cutter
        try:
            m.solver = "FLOAT"
        except Exception:
            pass
        mods.append((ob, m))

    # Hide native lights ABOVE z_cut so they don't wash out lower floors
    hidden_lights = []
    for ob in scene.objects:
        if ob.type == "LIGHT" and ob.location.z > z_cut + 0.15:
            hidden_lights.append((ob, ob.hide_render))
            ob.hide_render = True

    cam.data.type = "ORTHO"
    cam.data.ortho_scale = ortho_scale
    cam.location = uvz_to_xyz(-0.5, +0.5, 45.0)
    # Align ortho camera cleanly to building axes (NE Stadium Mall at TOP of cutaway!)
    cam.rotation_euler = (0.0, 0.0, ROT_RAD)
    scene.render.resolution_x = res
    scene.render.resolution_y = int(round(res * 0.62))
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)

    for ob, prev in hidden_lights:
        ob.hide_render = prev
    for ob, m in mods:
        ob.modifiers.remove(m)
    bpy.data.objects.remove(cutter, do_unlink=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-int", required=True)
    ap.add_argument("--out-probes", required=True)
    ap.add_argument("--res", type=int, default=1000)
    ap.add_argument("--samples", type=int, default=14)
    ap.add_argument("--part", default="all", choices=["all", "probes_cutaways", "interiors", "interiors_a", "interiors_b"])
    args = ap.parse_args(argv)

    out_int = os.path.abspath(args.out_int)
    out_probes = os.path.abspath(args.out_probes)
    os.makedirs(out_int, exist_ok=True)
    os.makedirs(out_probes, exist_ok=True)

    scene = bpy.context.scene
    setup_cycles(scene, args.res, args.samples)

    cam_data = bpy.data.cameras.new("PUSH_Cam")
    cam = bpy.data.objects.new("PUSH_Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    # 1) 5 MATCHED EXTERIOR CLOSE-UP PROBES (matching real Purdue Today, IGIO & April 2026 GSV sources!)
    if args.part in ("all", "probes_cutaways"):
        probes = [
            ("ext_ne_entrance_plaza",  (+47.5, +31.5, 3.0), (+15.5, +11.2, 5.2), 30.0),
            ("ext_sw_tower_facade",    (-44.0, -30.0, 2.5), (-11.0, -2.5,  6.5), 32.0),
            ("ext_sw_ramp_se_wing",    (+2.5,  -25.5, 2.4), (+21.0, -7.2,  3.2), 34.0),
            ("ext_nw_end_oblique",     (-52.5, +17.0, 2.8), (-29.5, +4.8,  6.2), 34.0),
        ]
        for name, eye_uvz, tgt_uvz, lens in probes:
            aim_camera(cam, uvz_to_xyz(*eye_uvz), uvz_to_xyz(*tgt_uvz), lens=lens)
            scene.render.filepath = os.path.join(out_probes, f"{name}.png")
            bpy.ops.render.render(write_still=True)

        # Overhead ortho roof probe matching IGIO 2023 orthophoto (exact North-Up!)
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = 82.0
        cam.location = Vector((CX + 1.5, CY - 1.0, 58.0))
        cam.rotation_euler = (0.0, 0.0, 0.0)
        scene.render.resolution_x = args.res
        scene.render.resolution_y = args.res
        scene.render.filepath = os.path.join(out_probes, "ext_roof_ortho.png")
        bpy.ops.render.render(write_still=True)

    # 2) 8 EYE-LEVEL 100%-NATIVE INTERIOR PERSPECTIVES
    if args.part in ("all", "interiors", "interiors_a", "interiors_b"):
        scene.render.resolution_x = args.res
        scene.render.resolution_y = int(round(args.res * 0.72))
        interiors = [
            ("int_se_main_lobby",          (+19.0, +13.1, 2.15), (+30.5, +9.4,  1.65), 22.0),
            ("int_f1_spine_corridor",      (-20.0, +4.75, 3.05), (+22.0, +4.75, 2.90), 24.0),
            ("int_f1_exam_room",           (-1.3,  +10.9, 3.02), (-4.7,  +7.3,  2.40), 22.0),
            ("int_se_radiology_xray",      (+27.5, -14.6, 3.12), (+23.3, -9.2,  2.55), 22.0),
            ("int_se_labcorp_pharmacy",    (+28.8, -14.2, 3.05), (+32.3, -4.5,  2.60), 22.0),
            ("int_nw_glassblock_stairwell",(-23.5, +2.65, 6.62), (-26.1, -2.35, 5.75), 22.0),
            ("int_f2_caps_lounge",         (+17.4, +7.25, 6.65), (+5.5,  +9.55, 6.30), 22.0),
            ("int_f3_boardroom",           (+2.6,  +10.9, 10.25),(-5.2,  +7.95, 9.70), 22.0),
        ]
        if args.part == "interiors_a":
            interiors = interiors[:4]
        elif args.part == "interiors_b":
            interiors = interiors[4:]
        for name, eye_uvz, tgt_uvz, lens in interiors:
            aim_camera(cam, uvz_to_xyz(*eye_uvz), uvz_to_xyz(*tgt_uvz), lens=lens)
            scene.render.filepath = os.path.join(out_int, f"{name}.png")
            bpy.ops.render.render(write_still=True)

    # 3) 3 ORTHOGRAPHIC FLOOR-PLAN CUTAWAYS (Floors 1, 2, 3!)
    if args.part in ("all", "probes_cutaways"):
        col_meshes = [ob for ob in scene.objects if ob.type == "MESH" and ob.name.startswith("PUSH_")]
        for fl, z_cut in ((1, 3.95), (2, 7.55), (3, 11.15)):
            render_cutaway(scene, cam, col_meshes, z_cut, os.path.join(out_int, f"cutaway_floor_{fl}.png"), args.res)

    print("RENDER_INTERIOR_PUSH_COMPLETE")


if __name__ == "__main__":
    main()
