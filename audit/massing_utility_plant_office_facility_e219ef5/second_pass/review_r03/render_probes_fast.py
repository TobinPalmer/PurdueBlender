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
scene.cycles.samples = 32
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.04
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 4
scene.cycles.transparent_max_bounces = 4

scene.render.resolution_x = 1024
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"

world = bpy.data.worlds.new("ReviewWorldFast")
scene.world = world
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
w_bg.inputs["Strength"].default_value = 0.14
wl.new(w_sky.outputs["Color"], w_bg.inputs["Color"])
wl.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "None"

cam_data = bpy.data.cameras.new("_ReviewCamFast")
cam_obj = bpy.data.objects.new("_ReviewCamFast", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj


def render_view(fname, loc_uvz, tgt_uvz, lens=24.0, sun_rot=140.0, exposure=0.25):
    w_sky.sun_rotation = math.radians(sun_rot)
    scene.view_settings.exposure = exposure
    loc = uv_to_world(*loc_uvz)
    tgt = uv_to_world(*tgt_uvz)
    cam_obj.location = loc
    cam_obj.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = lens
    cam_data.clip_start = 0.05
    cam_data.clip_end = 500.0
    scene.render.filepath = os.path.join(OUT_DIR, fname)
    bpy.ops.render.render(write_still=True)
    print(f"[RENDER] {fname}")


INT_VIEWS = [
    ("i04_f1_hydration_closeup.png",    (9.35, 9.25, 1.30),  (7.85, 9.98, 1.18),  32.0, 150.0, 0.25),
    ("i05_mens_urinals_closeup.png",    (5.80, 3.60, 1.35),  (4.30, 1.75, 1.05),  24.0, 200.0, 0.25),
    ("i06_room102_soundbar_chairs.png", (15.8, 1.60, 1.55),  (13.8, 6.20, 1.45),  24.0, 160.0, 0.25),
    ("i07_breakroom_f06.png",           (6.80, 9.85, 1.55),  (2.50, 6.60, 1.18),  20.0, 250.0, 0.25),
    ("i08_f2_scada_wall.png",           (17.0, 1.50, 5.50),  (11.6, 5.80, 5.30),  24.0, 150.0, 0.25),
    ("i09_f2_corridor_art_hydration.png",(9.50, 18.8, 5.35), (8.20, 21.8, 5.15),  24.0, 115.0, 0.25),
]
for fname, loc, tgt, lens, srot, exp in INT_VIEWS:
    render_view(fname, loc, tgt, lens=lens, sun_rot=srot, exposure=exp)

for n in ("UPOF_Roofs_And_HVAC", "UPOF_Ceiling_F2"):
    if n in bpy.data.objects:
        bpy.data.objects[n].hide_render = True
render_view("c01_f2_cutaway_iso.png", (26.0, 30.0, 22.0), (10.5, 12.0, 5.0), lens=34.0, sun_rot=60.0, exposure=-0.2)

print(f"[DONE] fast probes in {time.time() - t0:.1f}s")
