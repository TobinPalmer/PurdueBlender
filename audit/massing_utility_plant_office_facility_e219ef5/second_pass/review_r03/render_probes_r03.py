import bpy
import math
import os
import time
from mathutils import Vector

BLEND_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_utility_plant_office_facility_e219ef5.blend"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders"
os.makedirs(OUT_DIR, exist_ok=True)

SW_X, SW_Y = 95.6748, -1064.2407
THETA = math.radians(0.3147)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uv_to_world(u, v, z):
    x = SW_X + u * COS_T - v * SIN_T
    y = SW_Y + u * SIN_T + v * COS_T
    return Vector((x, y, z))


t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
scene = bpy.data.scenes[0]

scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "METAL"
prefs.get_devices()
for dev in prefs.devices:
    dev.use = (dev.type == "METAL")
scene.cycles.device = "GPU"
scene.cycles.samples = 48
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.03
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.cycles.max_bounces = 6
scene.cycles.diffuse_bounces = 3
scene.cycles.glossy_bounces = 3
scene.cycles.transmission_bounces = 6
scene.cycles.transparent_max_bounces = 6

scene.render.resolution_x = 1280
scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"

world = bpy.data.worlds.new("ReviewWorldR03")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()
w_out = wn.new("ShaderNodeOutputWorld")
w_bg = wn.new("ShaderNodeBackground")
w_sky = wn.new("ShaderNodeTexSky")
w_sky.sky_type = "MULTIPLE_SCATTERING"
w_sky.sun_disc = True
w_sky.sun_elevation = math.radians(38.0)
w_sky.sun_rotation = math.radians(140.0)
w_sky.air_density = 1.0
if hasattr(w_sky, "aerosol_density"):
    w_sky.aerosol_density = 1.0
w_bg.inputs["Strength"].default_value = 0.14
wl.new(w_sky.outputs["Color"], w_bg.inputs["Color"])
wl.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "None"
scene.view_settings.exposure = -0.25

bpy.ops.mesh.primitive_plane_add(size=180.0, location=(106.16, -1052.17, -0.005))
ground = bpy.context.active_object
ground.name = "_ReviewGround"
gmat = bpy.data.materials.new("_ReviewGroundMat")
gmat.use_nodes = True
gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.34, 0.35, 0.36, 1.0)
gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
ground.data.materials.append(gmat)

cam_data = bpy.data.cameras.new("_ReviewCam")
cam_obj = bpy.data.objects.new("_ReviewCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj


def aim_cam(loc, tgt, lens=28.0, clip_start=0.05):
    cam_obj.location = loc
    d = tgt - loc
    cam_obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = lens
    cam_data.clip_start = clip_start
    cam_data.clip_end = 500.0


def render_view(fname, loc_uvz, tgt_uvz, lens=28.0, sun_rot=140.0, exposure=-0.3, ortho=False, ortho_scale=34.0):
    w_sky.sun_rotation = math.radians(sun_rot)
    scene.view_settings.exposure = exposure
    cam_data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cam_data.ortho_scale = ortho_scale
    aim_cam(uv_to_world(*loc_uvz), uv_to_world(*tgt_uvz), lens=lens)
    path = os.path.join(OUT_DIR, fname)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"[RENDER] {fname}")


GROUP = os.environ.get("GROUP", "ext")

EXT = [
    ("x01_hero_se.png",              (38.0, -14.0, 12.5), (10.5, 11.5, 4.2), 32.0, 135.0, -0.3),
    ("x02_hero_nw.png",              (-20.0, 38.0, 12.5), (10.5, 12.5, 4.2), 32.0, 310.0, -0.3),
    ("x03_east_elev.png",            (48.0, 12.0, 5.2),   (18.0, 12.0, 4.5), 36.0, 125.0, -0.3),
    ("x04_west_elev.png",            (-28.0, 12.0, 5.2),  (2.0, 12.0, 4.2),  36.0, 245.0, -0.3),
    ("x05_south_elev.png",           (10.5, -28.0, 5.5),  (10.5, 2.0, 4.6),  36.0, 205.0, -0.3),
    ("x06_north_elev.png",           (10.5, 52.0, 5.5),   (10.5, 22.0, 4.6), 36.0, 325.0, -0.3),
    ("x07_aerial_ne.png",            (32.0, 30.0, 24.0),  (10.5, 12.0, 4.0), 30.0, 55.0,  -0.3),
    ("x08_roof_rtu_close.png",       (15.5, 4.5, 11.8),   (8.5, 11.0, 9.6),  38.0, 150.0, -0.45),
    ("x09_east_sign_ramp.png",       (28.0, 15.0, 3.0),   (19.8, 11.5, 2.1), 32.0, 110.0, -0.35),
    ("x10_south_service_close.png",  (6.5, -6.5, 2.2),    (5.5, 0.2, 2.0),   35.0, 195.0, -0.35),
    ("x11_west_service_close.png",   (-7.0, 13.0, 3.5),   (0.2, 13.0, 3.0),  35.0, 245.0, -0.35),
]

INT = [
    ("i01_vestibule_display_f01.png", (19.6, 8.2, 1.55),   (18.1, 12.2, 1.55), 24.0, 120.0, 0.2),
    ("i02_vestibule_planters_f05.png",(18.4, 9.5, 1.55),   (20.6, 7.2, 1.25),  24.0, 120.0, 0.2),
    ("i03_reception_lounge_f02.png",  (12.2, 12.6, 1.55),  (16.2, 9.0, 1.15),  24.0, 120.0, 0.2),
    ("i04_room102_chairs_f02.png",    (16.0, 1.5, 1.55),   (12.0, 5.8, 1.35),  22.0, 160.0, 0.25),
    ("i05_mens_urinals_f02.png",      (6.8, 4.0, 1.45),    (5.2, 1.2, 1.05),   22.0, 200.0, 0.25),
    ("i06_womens_rr_wide.png",        (0.95, 1.15, 1.55),  (2.8, 4.2, 1.15),   19.0, 210.0, 0.25),
    ("i07_breakroom_f06.png",         (6.9, 9.9, 1.60),    (2.6, 6.7, 1.20),   20.0, 250.0, 0.25),
    ("i08_f1_bullpen_f02_f04.png",    (1.8, 22.0, 1.55),   (8.5, 16.5, 1.15),  24.0, 220.0, 0.25),
    ("i09_f1_corridor_f04.png",       (9.0, 1.4, 1.55),    (9.0, 14.5, 1.50),  24.0, 160.0, 0.25),
    ("i10_deputy_office_f03.png",     (17.1, 22.6, 1.60),  (13.0, 19.3, 1.30), 22.0, 120.0, 0.25),
    ("i11_f2_scada_f01_f03.png",      (17.1, 1.3, 5.50),   (11.4, 5.6, 5.25),  24.0, 150.0, 0.25),
    ("i12_f2_corridor_f03_f04.png",   (11.3, 7.5, 5.65),   (11.3, 22.0, 5.40), 22.0, 115.0, 0.25),
    ("i13_f2_eng_studio.png",         (6.8, 12.8, 5.65),   (2.2, 20.8, 5.15),  20.0, 300.0, 0.25),
    ("i14_f2_plan_archive.png",       (6.8, 10.8, 5.50),   (2.2, 6.9, 5.05),   24.0, 220.0, 0.25),
    ("i15_f2_mech_server.png",        (6.6, 4.5, 5.50),    (2.2, 1.8, 5.15),   22.0, 220.0, 0.25),
    ("i16_f2_director_office.png",    (11.5, 19.3, 5.50),  (16.5, 22.6, 5.10), 22.0, 110.0, 0.25),
]

CUT = [
    ("c01_f2_cutaway_iso.png",        (26.0, 30.0, 22.0),  (10.5, 12.0, 5.0),  34.0, 60.0,  -0.2, False, 34.0),
    ("c02_f2_plan_ortho.png",         (10.5, 12.0, 40.0),  (10.5, 12.0, 0.0),  30.0, 185.0, -0.2, True,  32.0),
]

if GROUP == "cut":
    for n in ("UPOF_Roofs_And_HVAC", "UPOF_Ceiling_F2"):
        if n in bpy.data.objects:
            bpy.data.objects[n].hide_render = True
    for fname, loc_uvz, tgt_uvz, lens, srot, exp, ortho, oscale in CUT:
        render_view(fname, loc_uvz, tgt_uvz, lens=lens, sun_rot=srot, exposure=exp, ortho=ortho, ortho_scale=oscale)
else:
    views = EXT if GROUP == "ext" else INT
    for fname, loc_uvz, tgt_uvz, lens, srot, exp in views:
        render_view(fname, loc_uvz, tgt_uvz, lens=lens, sun_rot=srot, exposure=exp)

print(f"[DONE] group={GROUP} in {time.time() - t0:.1f}s")
