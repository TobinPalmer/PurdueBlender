import bpy
import bmesh
import math
import os
import json
import time
import hashlib
from collections import defaultdict
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

BLEND_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_utility_plant_office_facility_e219ef5.blend"
MANIFEST_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/manifest.json"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r02"
RENDER_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")
os.makedirs(RENDER_DIR, exist_ok=True)

EXPECTED_SHA = "c62c61b41011e9761c3e7ce3f644b3c582a779339779298fd4151cfdbbdccd1f"
ASSET_ID = "massing_utility_plant_office_facility_e219ef5"
EXPECTED_SCENE = f"Building_{ASSET_ID}"
EXPECTED_COLL = f"Asset_{ASSET_ID}"
EXPECTED_ROOT = f"AssetRoot_{ASSET_ID}"

# Local frame helper (exact campus world alignment)
SW_X, SW_Y = 95.6748, -1064.2407
THETA = math.radians(0.3147)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

def uv_to_world(u, v, z):
    x = SW_X + u * COS_T - v * SIN_T
    y = SW_Y + u * SIN_T + v * COS_T
    return Vector((x, y, z))

def world_to_uv(pt):
    dx = pt.x - SW_X
    dy = pt.y - SW_Y
    u = dx * COS_T + dy * SIN_T
    v = -dx * SIN_T + dy * COS_T
    return u, v

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

t0 = time.time()
actual_sha = sha256_file(BLEND_PATH)
bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
deps = bpy.context.evaluated_depsgraph_get()

scene = bpy.data.scenes[0]
# ---------------------------------------------------------------------------
# Cycles METAL GPU Independent Probe Renders (22 targeted views)
# ---------------------------------------------------------------------------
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

# Neutral daylight Nishita sky
world = bpy.data.worlds.new("ReviewWorld")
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

# Temporary neutral ground plane for exterior context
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

def render_view(fname, loc_uvz, tgt_uvz, lens=28.0, sun_rot=140.0, exposure=-0.3):
    w_sky.sun_rotation = math.radians(sun_rot)
    scene.view_settings.exposure = exposure
    aim_cam(uv_to_world(*loc_uvz), uv_to_world(*tgt_uvz), lens=lens)
    path = os.path.join(RENDER_DIR, fname)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"[RENDER] {fname}")


import sys
GROUP = os.environ.get("GROUP","ext")
# ext/aerial/roof hides nothing; 'cut' hides roof + F2 ceiling for plan-view of F2
EXT = [
 ("x01_east_elev.png",      (48.0, 12.0, 5.2), (18.0, 12.0, 4.5), 36.0, 125.0, -0.3),
 ("x02_west_elev.png",      (-28.0, 12.0, 5.2), (2.0, 12.0, 4.2), 36.0, 245.0, -0.3),
 ("x03_north_elev.png",     (10.5, 52.0, 5.5), (10.5, 22.0, 4.6), 36.0, 325.0, -0.3),
 ("x04_south_elev.png",     (10.5, -28.0, 5.5), (10.5, 2.0, 4.6), 36.0, 205.0, -0.3),
 ("x05_hero_se.png",        (38.0, -14.0, 12.5), (10.5, 11.5, 4.2), 32.0, 135.0, -0.3),
 ("x06_hero_ne.png",        (38.0, 38.0, 12.5), (10.5, 12.5, 4.2), 32.0, 50.0, -0.3),
 ("x07_hero_sw.png",        (-20.0, -14.0, 12.5), (10.5, 11.5, 4.2), 32.0, 225.0, -0.3),
 ("x08_hero_nw.png",        (-20.0, 38.0, 12.5), (10.5, 12.5, 4.2), 32.0, 310.0, -0.3),
 ("x09_aerial_ne.png",      (32.0, 30.0, 24.0), (10.5, 12.0, 4.0), 30.0, 55.0, -0.3),
 ("x10_east_signage_close.png", (26.5, 10.0, 2.7), (21.0, 10.0, 2.7), 42.0, 115.0, -0.35),
 ("x11_ne_ada_ramp_terrace.png",(25.0, 22.0, 2.4), (19.2, 15.2, 1.4), 32.0, 105.0, -0.35),
 ("x12_west_downspouts.png",(-7.5, 13.5, 4.8), (0.2, 14.2, 5.2), 45.0, 250.0, -0.35),
 ("x13_roof_rtu_close.png", (15.5, 4.5, 11.8), (8.5, 11.0, 9.6), 38.0, 150.0, -0.45),
 ("x14_eaves_gutter_sw.png",(-8.5, -5.5, 3.2), (1.5, 4.5, 4.5), 32.0, 225.0, -0.35),
 ("x15_south_entry_facade.png",(9.2, -7.8, 2.2), (9.2, 0.3, 2.0), 35.0, 175.0, -0.35),
 ("x16_cladding_ribs_north.png",(9.0, 32.5, 5.0), (9.0, 23.8, 5.2), 40.0, 45.0, -0.35),
 ("x17_west_door_close.png",(-6.5, 11.4, 1.9), (0.14, 12.0, 1.5), 32.0, 250.0, -0.35),
 ("x18_se_corner_close.png",(25.0, -4.0, 3.2), (18.0, 1.0, 2.2), 30.0, 135.0, -0.35),
 ("x19_north_canopy_close.png",(24.0, 19.0, 2.6), (19.5, 13.2, 1.9), 30.0, 60.0, -0.35),
 ("x20_south_door_close.png",(9.6, -6.0, 1.9), (8.9, 0.14, 1.5), 32.0, 200.0, -0.35),
 ("x21_north_wall_low.png", (3.0, 29.0, 2.0), (6.0, 23.9, 2.6), 35.0, 45.0, -0.35),
 ("x22_east_pavilion_oblique.png",(30.0, 2.0, 3.0), (20.0, 9.5, 2.2), 38.0, 130.0, -0.35),
]
INT = [
 ("i01_vestibule_directory.png",   (19.3, 7.6, 1.55),  (19.3, 12.6, 1.45), 22.0, 120.0, 0.2),
 ("i02_vestibule_nw_corner.png",   (20.3, 8.0, 1.60),  (18.2, 12.8, 1.40), 22.0, 120.0, 0.2),
 ("i03_reception_lounge.png",      (11.8, 12.6, 1.60), (16.5, 9.2, 1.30), 24.0, 120.0, 0.2),
 ("i04_room102_reverse_av.png",    (15.8, 1.4, 1.55),  (12.2, 6.2, 1.55), 22.0, 160.0, 0.25),
 ("i05_womens_stall.png",          (2.6, 4.1, 1.45),   (3.1, 1.3, 0.95), 20.0, 200.0, 0.25),
 ("i06_mens_urinal_stall.png",     (6.9, 4.1, 1.50),   (5.0, 1.3, 1.05), 20.0, 200.0, 0.25),
 ("i07_womens_rr_wide.png",        (0.85, 1.05, 1.55), (2.75, 4.25, 1.15), 18.5, 210.0, 0.25),
 ("i08_mens_rr_wide.png",          (4.55, 1.05, 1.55), (6.80, 3.80, 1.12), 18.5, 210.0, 0.25),
 ("i09_breakroom.png",             (5.2, 10.8, 1.45),  (3.5, 6.4, 1.35), 22.0, 220.0, 0.25),
 ("i10_breakroom_wide.png",        (6.95, 9.95, 1.62), (2.80, 6.75, 1.18), 20.0, 250.0, 0.25),
 ("i11_f1_bullpen.png",            (2.0, 22.2, 1.55),  (8.5, 16.5, 1.15), 24.0, 220.0, 0.25),
 ("i12_f1_bullpen_b.png",          (1.2, 14.3, 1.72),  (8.8, 20.5, 1.20), 20.0, 310.0, 0.25),
 ("i13_deputy_office.png",         (17.2, 22.8, 1.60), (13.0, 19.3, 1.25), 22.0, 120.0, 0.25),
 ("i14_f1_corridor_s_n.png",       (9.0, 1.2, 1.55),   (9.0, 14.5, 1.50), 24.0, 160.0, 0.25),
 ("i15_f1_corridor_n_s.png",       (11.3, 22.0, 1.65), (11.3, 7.5, 1.5), 20.0, 115.0, 0.25),
 ("i16_stairwell_f2_landing.png",  (12.8, 15.8, 5.55), (17.2, 15.6, 4.70), 22.0, 120.0, 0.2),
 ("i17_stair_f1.png",              (13.3, 14.2, 1.75), (16.8, 16.4, 2.35), 19.0, 115.0, 0.25),
 ("i18_stair_mid.png",             (14.0, 16.9, 3.6),  (17.0, 14.6, 3.1), 19.0, 115.0, 0.25),
 ("i19_f2_director_office.png",    (11.4, 19.3, 5.50), (16.5, 22.6, 5.10), 22.0, 110.0, 0.25),
 ("i20_f2_sr_eng_office.png",      (11.3, 13.0, 5.50), (16.5, 9.2, 5.10), 22.0, 120.0, 0.25),
 ("i21_f2_scada.png",              (17.2, 1.2, 5.50),  (11.2, 5.5, 5.25), 24.0, 150.0, 0.25),
 ("i22_f2_scada_b.png",            (9.2, 1.3, 5.68),   (14.4, 5.8, 5.30), 20.0, 175.0, 0.25),
 ("i23_f2_plan_archive.png",       (6.9, 11.0, 5.50),  (2.2, 6.9, 5.05), 24.0, 220.0, 0.25),
 ("i24_f2_mech_server.png",        (6.9, 4.8, 5.50),   (2.2, 1.8, 5.15), 22.0, 220.0, 0.25),
 ("i25_f2_eng_studio.png",         (6.8, 12.6, 5.68),  (2.2, 20.8, 5.15), 20.0, 300.0, 0.25),
 ("i26_f2_corridor.png",           (11.3, 7.3, 5.68),  (11.3, 22.0, 5.4), 20.0, 115.0, 0.25),
 ("i27_conf102_ceiling.png",       (11.0, 6.4, 1.7),   (15.5, 2.5, 3.0), 20.0, 175.0, 0.25),
 ("i28_f1_east_offices.png",       (13.55, 14.0, 1.65),(17.2, 17.0, 1.2), 20.0, 75.0, 0.25),
 ("i29_vestibule_door_back.png",   (14.0, 10.0, 1.6),  (20.9, 10.0, 1.5), 24.0, 120.0, 0.25),
]
CUT = [
 ("c1_f2_plan_top.png",   (10.5, 12.0, 40.0), (10.5, 12.0, 0.0), 30.0, 185.0, -0.2),
 ("c2_f2_iso_sw.png",     (-6.0, -8.0, 24.0), (10.5, 12.0, 5.0), 34.0, 215.0, -0.2),
 ("c3_f2_iso_ne.png",     (26.0, 30.0, 22.0), (10.5, 12.0, 5.0), 34.0, 60.0, -0.2),
]
if GROUP == "cut":
    for n in ("UPOF_Roofs_And_HVAC","UPOF_Ceiling_F2"):
        bpy.data.objects[n].hide_render = True
VIEWS = {"ext": EXT, "int": INT, "cut": CUT}[GROUP]
for fname, loc_uvz, tgt_uvz, lens, srot, exp in VIEWS:
    if GROUP == "cut" and fname.startswith("c1"):
        cam_data.type = "ORTHO"; cam_data.ortho_scale = 34.0
    else:
        cam_data.type = "PERSP"
    render_view(fname, loc_uvz, tgt_uvz, lens=lens, sun_rot=srot, exposure=exp)
print("[DONE] group", GROUP)
