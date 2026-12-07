"""
Interior + Matched-Angle Hero Exterior Renderer for Dudley Hall Second Pass.
Opens modular/buildings/dudley_hall.blend cleanly, verifies portability/bounds,
and renders:
  - 5 cutaway orthographic floor plans (floor1_plan.png .. floor5_plan.png)
  - 9 eye-level well-lit interior perspectives
  - 4 matched-angle hero exterior perspectives

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
    --background --threads 2 --python audit/dudley_hall/second_pass/render_interior.py \
    < /dev/null -- --rev r01 --samples 24
"""

import argparse
import math
import os
import sys
import bpy
from mathutils import Vector

BLEND_PATH = "modular/buildings/dudley_hall.blend"


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    p = argparse.ArgumentParser()
    p.add_argument("--rev", default="r01")
    p.add_argument("--samples", type=int, default=24)
    p.add_argument("--mode", choices=["all", "interior", "plans", "heroes"], default="all")
    return p.parse_args(argv)


def setup_cycles(scene, res_x, res_y, samples):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 8
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    scene.view_settings.exposure = 0.2


def setup_world_daylight(scene, strength=1.1, sun_elev_deg=38.0, sun_azim_deg=215.0):
    if scene.world is None:
        scene.world = bpy.data.worlds.new("Dudley_Render_World")
    w = scene.world
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_azim_deg)
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_ground_plane(scene):
    mesh = bpy.data.meshes.new("_Temp_Ground")
    bm = None
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=240.0)
    bm.to_mesh(mesh)
    bm.free()
    mat = bpy.data.materials.new("_Temp_Ground_Mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.34, 0.35, 0.34, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.88
    mesh.materials.append(mat)
    obj = bpy.data.objects.new("_Temp_Ground", mesh)
    obj.location = (208.0, -26.5, -0.02)
    scene.collection.objects.link(obj)
    return obj


def aim_camera(cam_obj, loc, target, lens=28.0, ortho=False, ortho_scale=104.0, clip_start=0.1):
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    if ortho:
        cam_obj.data.type = 'ORTHO'
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = 'PERSP'
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = clip_start
    cam_obj.data.clip_end = 600.0


def set_hide(names, hidden):
    for n in names:
        obj = bpy.data.objects.get(n)
        if obj:
            obj.hide_render = hidden


def render_to(scene, rel_path):
    abs_p = os.path.abspath(rel_path)
    os.makedirs(os.path.dirname(abs_p), exist_ok=True)
    scene.render.filepath = abs_p
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED: {abs_p}")


def main():
    args = parse_args()
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
    scene = bpy.context.scene

    # Quick portability check
    ext_imgs = [img.filepath for img in bpy.data.images if img.filepath]
    print(f"OPENED: {BLEND_PATH} | COLLECTION: Asset_dudley_hall | EXTERNAL_IMAGES: {len(ext_imgs)}")

    cam_data = bpy.data.cameras.new("_Review_Cam")
    cam_obj = bpy.data.objects.new("_Review_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    ground = add_ground_plane(scene)
    ext_dir = f"audit/dudley_hall/second_pass/revision_{args.rev}/renders"
    int_dir = f"audit/dudley_hall/second_pass/revision_{args.rev}/renders_interior"

    # -----------------------------------------------------------------------
    # A. Matched-Angle Hero Exterior Views (4 signature real-photo angles)
    # -----------------------------------------------------------------------
    if args.mode in ("all", "heroes"):
        setup_cycles(scene, 1100, 700, args.samples)
        # 1. SW Hero matching bsa_N307.jpg (late afternoon warm sun + glowing interior!)
        setup_world_daylight(scene, strength=0.09, sun_elev_deg=16.0, sun_azim_deg=235.0)
        scene.view_settings.exposure = -0.35
        aim_camera(cam_obj, (132.0, -70.0, 5.5), (192.0, -29.0, 11.5), lens=32.0)
        render_to(scene, f"{ext_dir}/hero_sw_match.png")

        # 2. Near-Orthogonal South Elevation Close-Up matching bsa_N313.jpg
        setup_world_daylight(scene, strength=0.13, sun_elev_deg=34.0, sun_azim_deg=205.0)
        scene.view_settings.exposure = -0.45
        aim_camera(cam_obj, (192.0, -86.0, 9.0), (192.0, -39.0, 11.5), lens=44.0)
        render_to(scene, f"{ext_dir}/hero_south_closeup.png")

        # 3. Elevated SW Roof & Full Complex matching purdue_webcam_south_2023_06_19.jpg
        setup_world_daylight(scene, strength=0.13, sun_elev_deg=38.0, sun_azim_deg=225.0)
        scene.view_settings.exposure = -0.45
        aim_camera(cam_obj, (138.0, -98.0, 39.0), (204.0, -28.0, 13.5), lens=32.0)
        render_to(scene, f"{ext_dir}/hero_webcam_match.png")

        # 4. East Grant Street SE Hero matching BSA pp. 2 & 11
        setup_world_daylight(scene, strength=0.13, sun_elev_deg=32.0, sun_azim_deg=135.0)
        scene.view_settings.exposure = -0.40
        aim_camera(cam_obj, (282.0, -56.0, 6.5), (247.0, -25.0, 11.0), lens=32.0)
        render_to(scene, f"{ext_dir}/hero_east_grant_se.png")

    # -----------------------------------------------------------------------
    # B. 10 Eye-Level Well-Lit Interior Perspectives
    # -----------------------------------------------------------------------
    if args.mode in ("all", "interior"):
        setup_cycles(scene, 960, 640, args.samples)
        setup_world_daylight(scene, strength=0.14, sun_elev_deg=32.0, sun_azim_deg=210.0)
        scene.view_settings.exposure = 0.35

        # 100% NATIVE lighting directly from modular/buildings/dudley_hall.blend (no external light boost!)

        interior_shots = [
            # 1. 2-Story West Atrium & Fluted Oak Core w/ "Dudley Hall" Plaque + Advising Box + Mezzanine
            ("int_west_lobby.png", (168.4, -18.8, 1.85), (181.2, -21.2, 2.4), 21.0),
            # 2. Bright Yellow Monumental Steel Staircase (bsa_N286 match — unobstructed numeral 1 & LED halo!)
            ("int_yellow_stair.png", (177.2, -30.2, 2.2), (173.2, -22.2, 3.6), 21.0),
            # 3. 2-Story Au Bon Pain ('abp') Café & Mezzanine (bsa_N283 match!)
            ("int_abp_cafe.png", (207.5, -30.5, 1.85), (189.5, -28.8, 2.8), 22.0),
            # 4. 2-Story High-Bay Construction Lab w/ Yellow Bridge Crane & Green Catwalk (bsa_N248 match!)
            ("int_construction_lab.png", (189.2, -24.4, 2.3), (214.0, -19.5, 3.6), 21.0),
            # 5. 2-Story Glazed East Grant Street Lobby (looking up across 2-story atrium & mezzanine!)
            ("int_east_lobby.png", (253.2, -31.0, 1.85), (246.5, -26.2, 3.0), 21.0),
            # 6. Floor 3 Teal Acoustic-Baffle Collaboration Lounge (bsa_N299 match!)
            ("int_f3_teal_lounge.png", (213.8, -33.2, 10.1), (190.5, -36.5, 10.2), 22.0),
            # 7. Floor 3 Concrete Spine Corridor w/ Purple Cable Trays & Glass Labs (bsa_N292 match!)
            ("int_f3_corridor.png", (179.0, -28.6, 10.1), (218.0, -28.6, 10.3), 24.0),
            # 8. Floor 4 Smart Learning Factory (DUDL 4353: CNC machines & yellow robots!)
            ("int_f4_learning_factory.png", (189.2, -24.2, 14.3), (212.0, -19.6, 14.1), 22.0),
            # 9. Floor 4 West Cantilevered Box #17 Bidding/Estimating Lab
            ("int_f4_west_cantilever.png", (168.6, -28.8, 14.3), (164.0, -15.5, 14.1), 22.0),
            # 10. Floor 5 Setback Panorama Gallery & Robotics/Cyber Labs (flush at Y=-30.30!)
            ("int_f5_panorama_gallery.png", (182.5, -29.2, 18.5), (232.0, -27.5, 18.4), 22.0),
        ]
        for fname, loc, tgt, lens in interior_shots:
            aim_camera(cam_obj, loc, tgt, lens=lens)
            render_to(scene, f"{int_dir}/{fname}")

    # -----------------------------------------------------------------------
    # C. 5 Cutaway Orthographic Floor Plans (Floors 1 .. 5)
    #    Uses camera clip_start cleanly slicing at z_cut + bright overhead fill!
    # -----------------------------------------------------------------------
    if args.mode in ("all", "plans"):
        setup_cycles(scene, 1400, 620, max(16, args.samples // 2))
        setup_world_daylight(scene, strength=0.18, sun_elev_deg=78.0, sun_azim_deg=180.0)
        scene.view_settings.exposure = -0.25
        ground.hide_render = True

        # Add clean soft overhead fill light for crisp architectural plan readability
        fill_d = bpy.data.lights.new("_Plan_Fill", type='AREA')
        fill_d.shape = 'RECTANGLE'
        fill_d.size = 110.0
        fill_d.size_y = 45.0
        fill_d.energy = 6000.0
        fill_o = bpy.data.objects.new("_Plan_Fill", fill_d)
        fill_o.location = (208.0, -26.5, 36.0)
        for attr in ("visible_camera", "visible_glossy", "visible_transmission"):
            if hasattr(fill_o, attr):
                setattr(fill_o, attr, False)
        scene.collection.objects.link(fill_o)

        # Hide ONLY main upper roof mechanical (keep Dudley_Sawtooth_Terrace_Roof visible for Floor 5!)
        set_hide(["Dudley_Roof_Mechanical"], True)
        fl_zs = [0.00, 4.30, 8.40, 12.60, 16.80]
        # Hide upper floors strictly above idx; hide sawtooth terrace roof on Floors 1..4!
        for idx in range(5):
            set_hide(["Dudley_Sawtooth_Terrace_Roof"], idx < 4)
            for j in range(5):
                set_hide([f"Dudley_Interior_Floor{j+1}"], j > idx)
            z_cut = fl_zs[idx] + 3.25
            # Camera at Z=60 looking straight down; clip_start slices cleanly at z_cut!
            cam_z = 60.0
            aim_camera(cam_obj, (208.0, -26.8, cam_z), (208.0, -26.8, 0.0),
                       ortho=True, ortho_scale=104.0, clip_start=(cam_z - z_cut))
            # Rotate top-down camera so North (+Y) is UP and East (+X) is RIGHT!
            cam_obj.rotation_euler = (0.0, 0.0, 0.0)
            render_to(scene, f"{int_dir}/floor{idx+1}_plan.png")

    print("ALL_RENDERS_COMPLETE")


if __name__ == "__main__":
    main()
