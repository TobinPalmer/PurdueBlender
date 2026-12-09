import bpy
import math
import os
import time
from mathutils import Vector

BLEND_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/utility_plant_office_facility_e219ef5.blend"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/renders"
os.makedirs(OUT_DIR, exist_ok=True)

SW_X, SW_Y = 95.6748, -1064.2407
THETA = math.radians(0.3147)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uv_to_world(u, v, z):
    return Vector((SW_X + u * COS_T - v * SIN_T, SW_Y + u * SIN_T + v * COS_T, z))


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

world = bpy.data.worlds.new("ReviewWorldR04")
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

bpy.ops.mesh.primitive_plane_add(size=180.0, location=(106.16, -1052.17, -0.005))
g = bpy.context.active_object
g.name = "_RevGround"
gm = bpy.data.materials.new("_RevGroundMat")
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.34, 0.35, 0.36, 1.0)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
g.data.materials.append(gm)

cd = bpy.data.cameras.new("_RevCamR04")
co = bpy.data.objects.new("_RevCamR04", cd)
scene.collection.objects.link(co)
scene.camera = co


def render_v(fname, loc_uvz, tgt_uvz, lens=28.0, sun_rot=140.0, exp=-0.3):
    w_sky.sun_rotation = math.radians(sun_rot)
    scene.view_settings.exposure = exp
    loc = uv_to_world(*loc_uvz)
    tgt = uv_to_world(*tgt_uvz)
    co.location = loc
    co.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 500.0
    scene.render.filepath = os.path.join(OUT_DIR, fname)
    bpy.ops.render.render(write_still=True)
    print(f"[RENDER] {fname}")


VIEWS = [
    ("r04_ext_01_hero_se.png",           (38.0, -14.0, 12.5),  (10.5, 11.5, 4.2),  32.0, 135.0, -0.30),
    ("r04_ext_02_south_lb_wallpack.png", (9.6, -5.2, 2.7),     (9.6, 0.2, 2.7),    36.0, 190.0, -0.30),
    ("r04_ext_03_west_louver_wp.png",    (-5.5, 4.8, 5.7),     (0.1, 4.8, 5.7),    38.0, 245.0, -0.30),
    ("r04_int_01_f1_hydration.png",      (9.35, 9.25, 1.28),   (7.85, 9.95, 1.12), 30.0, 150.0,  0.22),
    ("r04_int_02_mens_urinals.png",      (5.85, 3.55, 1.35),   (4.25, 1.85, 1.05), 24.0, 200.0,  0.22),
    ("r04_int_03_breakroom_cafe.png",    (6.80, 9.85, 1.55),   (2.50, 6.60, 1.18), 20.0, 250.0,  0.22),
    ("r04_int_04_reception_wall.png",    (11.6, 10.2, 1.55),   (13.2, 13.2, 1.40), 26.0, 120.0,  0.22),
    ("r04_int_05_deputy_charcoal.png",   (17.1, 22.8, 1.60),   (13.2, 19.3, 1.20), 22.0, 120.0,  0.22),
]
for fname, loc, tgt, lens, srot, exp in VIEWS:
    render_v(fname, loc, tgt, lens=lens, sun_rot=srot, exp=exp)

print(f"[DONE] R184 r04 independent probes in {time.time() - t0:.1f}s")
