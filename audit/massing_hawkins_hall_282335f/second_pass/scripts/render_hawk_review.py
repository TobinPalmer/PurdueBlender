"""
Matched-angle exterior + 100% NATIVE LIGHTING interior + orthographic cutaway renderer for George A. Hawkins Hall (HAWK).
Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
    --background --threads 2 \
    --python audit/massing_hawkins_hall_282335f/second_pass/scripts/render_hawk_review.py \
    < /dev/null -- r01
"""
import math
import os
import sys
import bpy
from mathutils import Vector

BUILDING_ID = "massing_hawkins_hall_282335f"
BLEND_PATH = f"modular/buildings/{BUILDING_ID}.blend"

CX = 175.40
CY = -500.00
THETA = math.radians(0.50)
UX, UY = math.cos(THETA), math.sin(THETA)
VX, VY = -UY, UX

def to_world(u, v, z):
    return Vector((CX + u * UX + v * VX, CY + u * UY + v * VY, z))

argv = sys.argv
extra = argv[argv.index("--") + 1:] if "--" in argv else []
rev = extra[0] if len(extra) > 0 else "r01"
subset = set(extra[1].split(",")) if len(extra) > 1 and extra[1] else None

ext_dir = os.path.abspath(f"audit/{BUILDING_ID}/second_pass/revision_{rev}/renders")
int_dir = os.path.abspath(f"audit/{BUILDING_ID}/second_pass/revision_{rev}/renders_interior")
os.makedirs(ext_dir, exist_ok=True)
os.makedirs(int_dir, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.04
scene.cycles.max_bounces = 5
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 3
scene.cycles.transparent_max_bounces = 4
scene.cycles.caustics_reflective = False
scene.cycles.caustics_refractive = False
scene.cycles.sample_clamp_indirect = 8.0
scene.render.threads_mode = 'FIXED'
scene.render.threads = 2
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'None'

# Calibrated neutral daylight sky + directional Sun lamp
world = bpy.data.worlds.new("HAWK_Review_World")
scene.world = world
world.use_nodes = True
nt = world.node_tree
nt.nodes.clear()
bg = nt.nodes.new("ShaderNodeBackground")
bg.inputs["Color"].default_value = (0.58, 0.68, 0.84, 1.0)
bg.inputs["Strength"].default_value = 0.85
out = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

sun_data = bpy.data.lights.new("REV_Sun", type='SUN')
sun_data.energy = 3.2
sun_data.angle = math.radians(1.2)
sun_data.color = (1.0, 0.97, 0.92)
sun_obj = bpy.data.objects.new("REV_Sun", sun_data)
scene.collection.objects.link(sun_obj)
def set_sun(elev_deg, azim_deg):
    sun_obj.rotation_euler = (math.radians(90.0 - elev_deg), 0.0, math.radians(azim_deg))
set_sun(38.0, 215.0)

# Temporary review ground plane (z = -0.02 -> 0 z-fighting with z=0.00 building base)
bpy.ops.mesh.primitive_plane_add(size=450.0, location=(CX, CY, -0.02))
gnd = bpy.context.active_object
gnd.name = "REV_TempGround"
gmat = bpy.data.materials.new("REV_GroundMat")
gmat.use_nodes = True
gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.34, 0.35, 0.33, 1.0)
gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
gnd.data.materials.append(gmat)

cam_data = bpy.data.cameras.new("REV_Cam")
cam_obj = bpy.data.objects.new("REV_Cam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

def aim_cam(pos_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    p = to_world(*pos_uvz)
    t = to_world(*tgt_uvz)
    cam_obj.location = p
    direction = (t - p).normalized()
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    if ortho_scale is not None:
        cam_data.type = 'ORTHO'
        cam_data.ortho_scale = ortho_scale
        cam_data.clip_start = 0.1
        cam_data.clip_end = 300.0
    else:
        cam_data.type = 'PERSP'
        cam_data.lens = lens
        cam_data.clip_start = 0.08
        cam_data.clip_end = 450.0

def render_shot(out_path, res_x=920, res_y=620, samples=18, exposure=0.0):
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.cycles.samples = samples
    scene.view_settings.exposure = exposure
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", os.path.basename(out_path))

# -------------------------------------------------------------------------
# 1. MATCHED-ANGLE EXTERIOR VIEWS (renders/)
# -------------------------------------------------------------------------
ext_shots = [
    ("ext_match_hero_sw.png",       (-28.0, -52.0,  3.2), (  2.0, -10.0, 21.0), 22.0, 18, 0.0, 215.0),
    ("ext_match_se_east_wing.png",  ( 64.0, -82.0,  3.5), ( 15.0, -28.0, 20.0), 26.0, 18, 0.0, 145.0),
    ("ext_match_west_sheetz.png",   (-74.0,  15.0,  4.0), (-24.5,  15.0, 17.0), 28.0, 18, 0.0, 255.0),
    ("ext_match_nw_corner.png",     (-58.0,  70.0,  5.0), (-16.0,  22.0, 17.0), 28.0, 18, 0.0, 310.0),
    ("ext_match_canopy_closeup.png",(-22.0, -34.0,  2.2), ( -2.0, -10.0,  3.2), 24.0, 20, 0.0, 215.0),
    ("ext_ne_aerial_oblique.png",   ( 62.0,  68.0, 52.0), (  2.0,  -4.0, 18.0), 28.0, 18, 0.0,  45.0),
    ("ext_sw_aerial_oblique.png",   (-62.0, -82.0, 56.0), (  2.0, -12.0, 18.0), 28.0, 18, 0.0, 215.0),
]
for fname, pos, tgt, lens, smp, exp, sun_rot in ext_shots:
    if subset and fname not in subset:
        continue
    set_sun(38.0, sun_rot)
    aim_cam(pos, tgt, lens=lens)
    render_shot(os.path.join(ext_dir, fname), 920, 620, smp, exp)

if not subset or "ext_roof_ortho.png" in subset:
    set_sun(68.0, 205.0)
    aim_cam((0.0, -10.0, 130.0), (0.0, -10.0, 0.0), ortho_scale=112.0)
    cam_obj.rotation_euler = (0.0, 0.0, THETA)
    render_shot(os.path.join(ext_dir, "ext_roof_ortho.png"), 900, 1100, 16, 0.0)

# -------------------------------------------------------------------------
# 2. 100% NATIVE LIGHTING INTERIOR EYE-LEVEL VIEWS (renders_interior/)
# -------------------------------------------------------------------------
set_sun(36.0, 215.0)
bg.inputs["Strength"].default_value = 0.75
int_shots = [
    ("int_main_lobby_desk.png",   (  5.2,  -7.4,  1.75), ( -5.5,   1.2,  1.45), 20.0, 20, 0.30),
    ("int_rec_lounge_kitchen.png",( 10.0, -11.5,  1.80), ( 17.5, -26.0,  1.25), 19.0, 20, 0.30),
    ("int_itap_computer_lab.png", (-15.5,  -5.4,  1.70), (-10.5,   2.8,  1.25), 20.0, 18, 0.30),
    ("int_music_room.png",        (-23.2,  -4.8,  1.65), (-19.2,   3.5,  1.20), 20.0, 18, 0.35),
    ("int_f2_double_room.png",    (-18.2,   5.25, 5.55), (-24.0,   5.25, 5.15), 20.0, 20, 0.30),
    ("int_f2_single_room.png",    ( 12.8, -22.8,  5.55), (  8.2, -22.8,  5.10), 20.0, 20, 0.30),
    ("int_f2_restroom.png",       ( -8.8,  -5.8,  5.55), (-12.6,  -2.0,  5.10), 19.0, 18, 0.30),
    ("int_f13_sky_lounge.png",    ( 19.5, -54.5, 37.55), ( 11.5, -36.5, 37.15), 19.0, 20, 0.30),
    ("int_stairwell_sw1.png",     ( 18.7, -50.4,  5.45), ( 22.0, -46.8,  6.20), 19.0, 18, 0.35),
]
for fname, pos, tgt, lens, smp, exp in int_shots:
    if subset and fname not in subset:
        continue
    aim_cam(pos, tgt, lens=lens)
    render_shot(os.path.join(int_dir, fname), 900, 600, smp, exp)

# -------------------------------------------------------------------------
# 3. ORTHOGRAPHIC CUTAWAY FLOOR PLANS (Ground F1, Showcase F2, Sky Lounge F13)
# -------------------------------------------------------------------------
set_sun(68.0, 205.0)
bg.inputs["Strength"].default_value = 0.90
cam_z = 115.0
for cut_z, name in ((2.65, "cutaway_f1_ground.png"), (6.10, "cutaway_f2_res.png"), (38.05, "cutaway_f13_sky.png")):
    if subset and name not in subset:
        continue
    aim_cam((0.0, -10.0, cam_z), (0.0, -10.0, 0.0), ortho_scale=108.0)
    cam_obj.rotation_euler = (0.0, 0.0, THETA)
    cam_data.clip_start = cam_z - cut_z
    cam_data.clip_end = cam_z + 10.0
    render_shot(os.path.join(int_dir, name), 850, 1050, 16, 0.0)

print("ALL HAWKINS HALL REVIEW RENDERS COMPLETE!")
