import bpy
import math
import os
import time
from mathutils import Vector

BLEND_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/sigma_alpha_epsilon_fid849.blend"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/sigma_alpha_epsilon_fid849/second_pass/review_r03/renders"
os.makedirs(OUT_DIR, exist_ok=True)

WORLD_RING = [
    (984.009338, 51.890934), (992.928589, 49.239552), (999.143616, 66.971291),
    (1004.175171, 65.587143), (1010.974548, 89.270668), (1014.176453, 88.348282),
    (1016.363525, 94.754707), (1000.468445, 99.252113), (998.396423, 93.188911),
    (991.763672, 94.919724), (989.804932, 88.283875), (992.320740, 87.591805),
    (991.399231, 84.617233), (996.773682, 83.003418), (994.586060, 76.368088),
    (992.070496, 77.174591),
]
OX, OY = WORLD_RING[0]
_dxv, _dyv = WORLD_RING[15][0] - OX, WORLD_RING[15][1] - OY
THETA_V = math.atan2(_dyv, _dxv)
THETA_U = THETA_V - math.pi * 0.5
CU, SU = math.cos(THETA_U), math.sin(THETA_U)


def uv_to_world(u, v, z=0.0):
    return Vector((OX + u * CU - v * SU, OY + u * SU + v * CU, z))


t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
sc = bpy.data.scenes[0]
sc.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "METAL"
prefs.get_devices()
for d in prefs.devices:
    d.use = (d.type == "METAL")
sc.cycles.device = "GPU"
sc.cycles.samples = 24
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.04
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 4
sc.render.resolution_x = 1024
sc.render.resolution_y = 640
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"

world = bpy.data.worlds.new("RevWorldSAER03")
sc.world = world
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

sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "None"

bpy.ops.mesh.primitive_plane_add(size=220.0, location=(1000.0, 74.0, -0.01))
g = bpy.context.active_object
g.name = "_RevGround"
gm = bpy.data.materials.new("_RevGroundMat")
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.34, 0.24, 1.0)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
g.data.materials.append(gm)

cd = bpy.data.cameras.new("_RevCamR03")
co = bpy.data.objects.new("_RevCamR03", cd)
sc.collection.objects.link(co)
sc.camera = co


def render_v(fname, loc_uvz, tgt_uvz, lens=30.0, sun_rot=140.0, exp=-0.25):
    w_sky.sun_rotation = math.radians(sun_rot)
    sc.view_settings.exposure = exp
    loc = uv_to_world(*loc_uvz)
    tgt = uv_to_world(*tgt_uvz)
    co.location = loc
    co.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 500.0
    sc.render.filepath = os.path.join(OUT_DIR, fname)
    bpy.ops.render.render(write_still=True)
    print(f"[RENDER] {fname}")


VIEWS = [
    ("r03_v_ext_01_west_portal.png",    (-7.5, 30.0, 2.8),    (1.8, 30.0, 2.7),    34.0, 260.0, -0.25),
    ("r03_v_ext_02_east_balc_sae.png",  (29.0, 31.5, 5.2),    (14.5, 31.5, 5.8),   35.0, 125.0, -0.30),
    ("r03_v_int_01_2f_bath_win.png",    (11.15, 46.80, 5.45), (11.15, 50.10, 5.40),24.0, 40.0,   0.15),
    ("r03_v_int_02_2f_bed_mirror.png",  (9.40, 22.00, 5.20),  (10.65, 19.65, 5.18),32.0, 140.0,  0.15),
    ("r03_v_int_03_2f_stair_clean.png", (7.35, 30.50, 4.95),  (6.05, 33.05, 4.55), 32.0, 140.0,  0.15),
    ("r03_v_int_04_3f_bath_win.png",    (11.15, 46.80, 8.63), (11.15, 50.10, 8.55),24.0, 40.0,   0.15),
]
for fname, loc, tgt, lens, srot, exp in VIEWS:
    render_v(fname, loc, tgt, lens=lens, sun_rot=srot, exp=exp)

print(f"[DONE] R186 r03 independent probes in {time.time() - t0:.1f}s")
