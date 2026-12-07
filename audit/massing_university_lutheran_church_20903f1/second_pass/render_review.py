"""
Matched-Angle Exterior + 100% Native Interior + 4-Level Cutaway Plan Renderer
for University Lutheran Church (massing_university_lutheran_church_20903f1).

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
    --background --threads 2 \
    --python audit/massing_university_lutheran_church_20903f1/second_pass/render_review.py \
    < /dev/null -- --rev r01 --samples 24 --mode all
"""
import argparse
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

BLEND_PATH = "modular/buildings/massing_university_lutheran_church_20903f1.blend"
BASE_DIR = "audit/massing_university_lutheran_church_20903f1/second_pass"

THETA = math.radians(-70.60)
UX, UY = math.cos(THETA), math.sin(THETA)
VX, VY = -UY, UX


def uvz(u, v, z):
    return Vector((u * UX + v * VX, u * UY + v * VY, z))


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--rev", default="r01")
    p.add_argument("--samples", type=int, default=24)
    p.add_argument("--mode", choices=["all", "heroes", "interior", "plans"], default="all")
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


def setup_world_daylight(scene, strength=0.14, sun_elev_deg=34.0, sun_azim_deg=220.0):
    if scene.world is None:
        scene.world = bpy.data.worlds.new("ULu_Render_World")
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
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=140.0)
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
    obj.location = (0.0, 0.0, -0.02)
    scene.collection.objects.link(obj)
    return obj


def aim_cam(cam_obj, loc_xyz, tgt_xyz, lens=28.0, ortho=False, ortho_scale=38.0, clip_start=0.1):
    cam_obj.location = Vector(loc_xyz)
    d = Vector(tgt_xyz) - Vector(loc_xyz)
    cam_obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if ortho:
        cam_obj.data.type = 'ORTHO'
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = 'PERSP'
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = clip_start
    cam_obj.data.clip_end = 400.0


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
    cam_data = bpy.data.cameras.new("_Review_Cam")
    cam_obj = bpy.data.objects.new("_Review_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    ground = add_ground_plane(scene)

    ext_dir = f"{BASE_DIR}/revision_{args.rev}/renders"
    int_dir = f"{BASE_DIR}/revision_{args.rev}/renders_interior"

    # A. Matched-Angle Exterior Hero Views (neutral physical daylight sky: strength=0.16, exposure=0.0!)
    if args.mode in ("all", "heroes"):
        setup_cycles(scene, 1100, 750, args.samples)
        setup_world_daylight(scene, strength=0.16, sun_elev_deg=34.0, sun_azim_deg=235.0)
        scene.view_settings.exposure = 0.0

        # 1. Northwestern Ave Oblique Hero matching ulu_full_building.jpg!
        aim_cam(cam_obj, uvz(-22.0, -34.0, 4.2), uvz(-0.5, -5.0, 6.2), lens=34.0)
        render_to(scene, f"{ext_dir}/hero_northwestern_match.png")

        # 2. North Parking Lot Portico & Recessed Office Entry matching fuelwest_entrance.jpg!
        setup_world_daylight(scene, strength=0.16, sun_elev_deg=32.0, sun_azim_deg=315.0)
        aim_cam(cam_obj, uvz(-26.5, 5.5, 2.2), uvz(-13.8, 5.2, 2.4), lens=32.0)
        render_to(scene, f"{ext_dir}/hero_north_portico_match.png")

        # 3. South-West Stepped Bays & Fuel Coffee Corner
        setup_world_daylight(scene, strength=0.16, sun_elev_deg=34.0, sun_azim_deg=210.0)
        aim_cam(cam_obj, uvz(22.0, -28.0, 5.5), uvz(1.0, -4.0, 6.0), lens=34.0)
        render_to(scene, f"{ext_dir}/hero_sw_oblique.png")

        # 4. East Rear Lawn & Pitched Gable Roof Aerial Oblique
        setup_world_daylight(scene, strength=0.16, sun_elev_deg=38.0, sun_azim_deg=110.0)
        aim_cam(cam_obj, uvz(18.0, 32.0, 14.0), uvz(0.0, 2.0, 6.0), lens=34.0)
        render_to(scene, f"{ext_dir}/hero_east_rear_oblique.png")

    # B. 8 Eye-Level 100%-Native Interior Perspectives (matching cc_lutheran_1..5 & ulu_communion!)
    if args.mode in ("all", "interior"):
        setup_cycles(scene, 960, 640, args.samples)
        setup_world_daylight(scene, strength=0.14, sun_elev_deg=34.0, sun_azim_deg=230.0)
        scene.view_settings.exposure = 0.25

        int_shots = [
            # 1. 3F Vaulted Sanctuary matching cc_lutheran_1.jpg (looking SSE toward stone apse, cross, windows, font!)
            ("int_sanctuary_wide.png", uvz(-6.5, -2.5, 9.2), uvz(8.5, 0.6, 9.6), 20.0),
            # 2. 3F Sanctuary Chancel Close-up matching cc_lutheran_5 & ulu_communion.jpg (altar, pulpit, rails, mural!)
            ("int_sanctuary_chancel.png", uvz(1.8, 0.3, 9.0), uvz(9.2, 0.5, 9.3), 24.0),
            # 3. 3F Sanctuary East Wall & Baptismal Font matching cc_lutheran_2.jpg (organ, 3 plaques, mural, apse!)
            ("int_sanctuary_east_wall.png", uvz(-5.8, -3.5, 9.1), uvz(5.0, 3.2, 9.3), 21.0),
            # 4. 1F Fuel Coffee Shop matching cc_lutheran_3.jpg (walnut floor, silver-tin ceiling, yellow sofas, windows!)
            ("int_fuel_cafe_west.png", uvz(4.8, 2.8, 1.65), uvz(-5.5, -5.8, 1.45), 20.0),
            # 5. 1F Fuel Coffee Fireplace & Espresso Bar matching cc_lutheran_4.jpg!
            ("int_fuel_fireplace_bar.png", uvz(-0.5, -4.6, 1.65), uvz(3.2, 5.2, 1.65), 21.0),
            # 6. 2F Campus Ministry Student Lounge & Bible Study Conference Room
            ("int_f2_student_center.png", uvz(4.2, -1.2, 5.45), uvz(-6.5, -6.2, 5.25), 21.0),
            # 7. Basement Fellowship Dining Hall & Commercial Kitchen Pass-Through
            ("int_basement_fellowship.png", uvz(-8.5, -3.5, -0.95), uvz(6.0, 4.2, -1.25), 21.0),
            # 8. Enclosed Walkable Switchback Stairwell & Restroom/Elevator Lobby
            ("int_stairwell_core.png", uvz(-6.8, 6.8, 1.65), uvz(-9.4, 9.8, 2.65), 20.0),
        ]
        for fname, loc, tgt, lens in int_shots:
            aim_cam(cam_obj, loc, tgt, lens=lens)
            render_to(scene, f"{int_dir}/{fname}")

    # C. 4 Cutaway Orthographic Floor Plans (Basement, 1F, 2F, 3F Sanctuary!)
    if args.mode in ("all", "plans"):
        setup_cycles(scene, 1100, 1000, max(16, args.samples // 2))
        setup_world_daylight(scene, strength=0.18, sun_elev_deg=75.0, sun_azim_deg=180.0)
        scene.view_settings.exposure = -0.15
        ground.hide_render = True

        fill_d = bpy.data.lights.new("_Plan_Fill", type='AREA')
        fill_d.shape = 'RECTANGLE'
        fill_d.size = 36.0
        fill_d.size_y = 36.0
        fill_d.energy = 3200.0
        fill_o = bpy.data.objects.new("_Plan_Fill", fill_d)
        fill_o.location = (0.0, 0.0, 26.0)
        for attr in ("visible_camera", "visible_glossy", "visible_transmission"):
            if hasattr(fill_o, attr):
                setattr(fill_o, attr, False)
        scene.collection.objects.link(fill_o)

        levels = [
            ("plan_basement.png", -0.65, ["ULu_Interior_Floor1_FuelCafe", "ULu_Interior_Floor2_Offices", "ULu_Interior_Floor3_Sanctuary"]),
            ("plan_floor1_fuel.png", 2.65, ["ULu_Interior_Floor2_Offices", "ULu_Interior_Floor3_Sanctuary"]),
            ("plan_floor2_offices.png", 6.45, ["ULu_Interior_Floor3_Sanctuary"]),
            ("plan_floor3_sanctuary.png", 10.65, []),
        ]
        all_floor_objs = ["ULu_Interior_Basement_Fellowship", "ULu_Interior_Floor1_FuelCafe",
                          "ULu_Interior_Floor2_Offices", "ULu_Interior_Floor3_Sanctuary"]
        for fname, z_cut, hide_list in levels:
            for on in all_floor_objs:
                o = bpy.data.objects.get(on)
                if o:
                    o.hide_render = (on in hide_list)
            cam_z = 38.0
            aim_cam(cam_obj, (0.0, 0.0, cam_z), (0.0, 0.0, 0.0),
                    ortho=True, ortho_scale=34.0, clip_start=(cam_z - z_cut))
            cam_obj.rotation_euler = (0.0, 0.0, 0.0)
            render_to(scene, f"{int_dir}/{fname}")

    print("ULU_ALL_RENDERS_COMPLETE")


if __name__ == "__main__":
    main()
