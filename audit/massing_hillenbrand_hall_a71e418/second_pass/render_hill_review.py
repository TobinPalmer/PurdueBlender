"""Post-save Cycles review renderer for Rank 185: Hillenbrand Hall (`massing_hillenbrand_hall_a71e418`).
Renders 10 exterior + 14 interior + 2 floorplan cutaway PNGs strictly post-save with 4000m Temp_Ground
in BOTH exterior & interior modes and calibrated Sky (0.055 ext / 0.045 int)."""
import math
import os
import sys
import bpy
from mathutils import Vector

BASE = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
if not os.path.exists(BASE):
    BASE = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"

ASSET_ID = "massing_hillenbrand_hall_a71e418"
BLEND_PATH = os.path.join(BASE, "modular", "buildings", f"{ASSET_ID}.blend")
REV = "r01"
MODE_FILTER = "all"
SLICE_RANGE = None
if "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1:]
    for i, a in enumerate(args):
        if a == "--rev" and i + 1 < len(args):
            REV = args[i + 1]
        elif a == "--mode" and i + 1 < len(args):
            MODE_FILTER = args[i + 1]
        elif a == "--slice" and i + 1 < len(args):
            p0, p1 = args[i + 1].split(":")
            SLICE_RANGE = (int(p0), int(p1))
OUT_DIR = os.path.join(BASE, "audit", ASSET_ID, "second_pass", REV, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

S2 = math.sqrt(0.5)


def diag_pt(u, v, z):
    return (-1102.50 - u * S2 + v * S2, -78.50 - u * S2 - v * S2, z)


def setup_world(scene, is_ext=True):
    w = bpy.data.worlds.new("Temp_Review_World")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "NISHITA" if not hasattr(sky, "sky_type") else "MULTIPLE_SCATTERING"
    try:
        sky.sky_type = "MULTIPLE_SCATTERING"
    except Exception:
        sky.sky_type = "NISHITA"
    sky.sun_elevation = math.radians(34.0 if is_ext else 28.0)
    sky.sun_rotation = math.radians(38.0)
    sky.altitude = 185.0
    bg.inputs["Strength"].default_value = 0.055 if is_ext else 0.045
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_temp_ground(scene):
    """4000m seamless turf horizon plane used in BOTH exterior & interior modes."""
    bpy.ops.mesh.primitive_plane_add(size=4000.0, location=(-1102.5, -78.5, -0.02))
    g = bpy.context.active_object
    g.name = "Temp_Ground"
    m = bpy.data.materials.new("Temp_Turf_Mat")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.045, 0.095, 0.032, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.92
    g.data.materials.append(m)
    return g


def setup_cycles(scene, w=1280, h=720, samples=16):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 3
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = 0.0


def aim_camera(cam, loc, target, lens=28.0, clip_start=0.05, clip_end=5000.0):
    cam.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    rot_quat = direction.to_track_quat("-Z", "Y")
    cam.rotation_euler = rot_quat.to_euler()
    cam.data.lens = lens
    cam.data.clip_start = clip_start
    cam.data.clip_end = clip_end


def render_shots(shots, mode_tag):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sc = bpy.context.scene
    is_ext = (mode_tag != "int")
    setup_cycles(sc, 1280, 720, samples=12)
    setup_world(sc, is_ext=is_ext)
    add_temp_ground(sc)

    cdata = bpy.data.cameras.new("Temp_Cam")
    cam = bpy.data.objects.new("Temp_Cam", cdata)
    sc.collection.objects.link(cam)
    sc.camera = cam

    # For cutaway mode, add a boolean slice box on copies/meshes cleanly via modifier!
    if mode_tag == "plan":
        for name, loc, target, lens, z_cut in shots:
            # Reload fresh for clean slice height per cutaway
            bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
            sc = bpy.context.scene
            setup_cycles(sc, 1280, 720, samples=12)
            setup_world(sc, is_ext=True)
            add_temp_ground(sc)
            cdata = bpy.data.cameras.new("Temp_Cam")
            cam = bpy.data.objects.new("Temp_Cam", cdata)
            sc.collection.objects.link(cam)
            sc.camera = cam
            # Create cutting cube above z_cut
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-1102.5, -78.5, z_cut + 25.0))
            cutter = bpy.context.active_object
            cutter.scale = (260.0, 260.0, 50.0)
            cutter.display_type = "WIRE"
            cutter.hide_render = True
            for o in list(bpy.data.objects):
                if o.type == "MESH" and o.name not in ("Temp_Ground", cutter.name):
                    mod = o.modifiers.new("Cut", "BOOLEAN")
                    mod.operation = "DIFFERENCE"
                    mod.solver = "FLOAT"
                    mod.object = cutter
            aim_camera(cam, loc, target, lens=lens)
            sc.render.filepath = os.path.join(OUT_DIR, f"{name}.png")
            bpy.ops.render.render(write_still=True)
            print(f"RENDERED {name}.png")
        return

    for name, loc, target, lens in shots:
        aim_camera(cam, loc, target, lens=lens)
        sc.render.filepath = os.path.join(OUT_DIR, f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {name}.png")


EXT_SHOTS = [
    ("ext_01_ne_hero_photo_match", (-1060.0, -14.0, 4.5), (-1095.0, -56.0, 9.5), 26.0),
    ("ext_02_north_canopy_detail", (-1082.8, -26.5, 2.5), (-1083.1, -40.5, 3.2), 34.0),
    ("ext_03_east_dining_plaza", (-1032.0, -56.0, 5.2), (-1078.0, -62.0, 8.0), 26.0),
    ("ext_04_se_tower_corner", (-1018.0, -158.0, 12.0), (-1076.0, -104.0, 13.5), 26.0),
    ("ext_05_south_rotunda_entry", (-1122.0, -162.0, 5.5), (-1118.0, -112.0, 8.5), 26.0),
    ("ext_06_sw_diagonal_gable", (-1182.0, -146.0, 10.0), (-1128.0, -96.0, 7.5), 26.0),
    ("ext_07_west_nw_tower", (-1216.0, -70.0, 14.5), (-1132.0, -56.0, 14.5), 24.0),
    ("ext_08_nw_corner_3rd_st", (-1174.0, 12.0, 14.0), (-1118.0, -48.0, 13.5), 24.0),
    ("ext_09_aerial_ne_iso", (-996.0, 18.0, 74.0), (-1102.0, -78.0, 8.0), 28.0),
    ("ext_10_aerial_top_plan", (-1102.5, -78.5, 245.0), (-1102.5, -78.5, 0.0), 34.0),
]

INT_SHOTS = [
    ("int_01_dining_ne_octagon_hero", (-1065.6, -42.2, 2.0), (-1074.5, -51.0, 3.6), 20.0),
    ("int_02_dining_entry_and_sign", (-1083.1, -42.4, 1.72), (-1083.1, -55.0, 2.30), 20.0),
    ("int_03_dining_servery_safebytes", (-1086.0, -55.2, 1.8), (-1090.5, -63.0, 1.85), 22.0),
    ("int_04_dining_grill_and_kitchen", (-1086.2, -67.6, 1.85), (-1090.8, -76.0, 1.50), 21.0),
    ("int_05_south_rotunda_main_desk", (-1124.2, -128.4, 1.9), (-1120.2, -120.8, 2.4), 21.0),
    ("int_06_datamine_hub_mural", diag_pt(28.5, 5.2, 1.8), diag_pt(14.5, 0.5, 2.3), 21.0),
    ("int_07_datamine_phoenix_study", diag_pt(22.5, -2.2, 1.8), diag_pt(37.5, 1.0, 2.2), 21.0),
    ("int_08_music_room_piano", diag_pt(39.4, -7.8, 1.65), diag_pt(44.2, -12.6, 1.15), 23.0),
    ("int_09_central_laundry", diag_pt(24.6, -8.2, 1.65), diag_pt(15.0, -13.2, 1.15), 22.0),
    ("int_10_ada_restroom", diag_pt(33.2, -7.2, 1.65), diag_pt(33.6, -13.6, 1.25), 18.5),
    ("int_11_fireplace_living_room", (-1135.5, -54.5, 1.7), (-1145.5, -58.0, 1.4), 22.0),
    ("int_12_billiards_rec_lounge", (-1147.2, -53.2, 1.7), (-1152.8, -58.8, 1.15), 21.0),
    ("int_13_2f_dorm_suite_210a", (-1124.2, -47.2, 5.45), (-1128.2, -47.2, 4.90), 18.5),
    ("int_14_2f_suite_bathroom", (-1129.3, -43.5, 5.45), (-1126.3, -41.6, 4.92), 16.5),
]

PLAN_SHOTS = [
    ("plan_01_f1_dining_lobby_cutaway", (-1052.0, -28.0, 62.0), (-1100.0, -82.0, 1.5), 32.0, 3.60),
    ("plan_02_f2_tower_suites_cutaway", (-1100.0, -16.0, 34.0), (-1129.0, -47.0, 4.8), 28.0, 6.40),
]


def main():
    if MODE_FILTER in ("all", "ext"):
        s = EXT_SHOTS[SLICE_RANGE[0]:SLICE_RANGE[1]] if (SLICE_RANGE and MODE_FILTER == "ext") else EXT_SHOTS
        render_shots(s, "ext")
    if MODE_FILTER in ("all", "int"):
        s = INT_SHOTS[SLICE_RANGE[0]:SLICE_RANGE[1]] if (SLICE_RANGE and MODE_FILTER == "int") else INT_SHOTS
        render_shots(s, "int")
    if MODE_FILTER in ("all", "plan"):
        render_shots(PLAN_SHOTS, "plan")


if __name__ == "__main__":
    main()
