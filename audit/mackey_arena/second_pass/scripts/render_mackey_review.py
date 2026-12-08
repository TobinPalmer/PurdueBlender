"""
Matched-angle neutral-daylight exterior + 100% NATIVE LIGHTING interior + cutaway renderer for Mackey Arena (`mackey_arena`).
Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
    --background --threads 2 \
    --python audit/mackey_arena/second_pass/scripts/render_mackey_review.py \
    < /dev/null -- r02
"""
import math
import os
import sys
import bpy
from mathutils import Vector

BLEND_PATH = os.path.abspath("modular/buildings/mackey_arena.blend")
argv = sys.argv
extra = argv[argv.index("--") + 1:] if "--" in argv else []
rev = extra[0] if len(extra) > 0 else "r02"
subset = set(extra[1].split(",")) if len(extra) > 1 and extra[1] else None

ext_dir = os.path.abspath(f"audit/mackey_arena/second_pass/revision_{rev}/renders")
int_dir = os.path.abspath(f"audit/mackey_arena/second_pass/revision_{rev}/renders_interior")
os.makedirs(ext_dir, exist_ok=True)
os.makedirs(int_dir, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.04
scene.cycles.max_bounces = 5
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 4
scene.cycles.transparent_max_bounces = 6
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'None'
scene.view_settings.exposure = 0.0

# Neutral physical Cycles Nishita sky (matches verifier neutral daylight calibration!)
world = bpy.data.worlds.new("MackeyReviewWorld")
scene.world = world
world.use_nodes = True
wn = world.node_tree
wn.nodes.clear()
wout = wn.nodes.new("ShaderNodeOutputWorld")
bg = wn.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 0.16
sky = wn.nodes.new("ShaderNodeTexSky")
sky.sky_type = 'MULTIPLE_SCATTERING'
sky.sun_disc = True
sky.sun_elevation = math.radians(36.0)
sky.sun_rotation = math.radians(215.0)
wn.links.new(sky.outputs["Color"], bg.inputs["Color"])
wn.links.new(bg.outputs["Background"], wout.inputs["Surface"])

# Clean neutral ground plane strictly below z=0
bpy.ops.mesh.primitive_plane_add(size=800.0, location=(0.0, 20.0, -0.02))
gnd = bpy.context.active_object
gmat = bpy.data.materials.new("ReviewGround")
gmat.use_nodes = True
gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.34, 0.35, 0.35, 1.0)
gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
gnd.data.materials.append(gmat)

cam_data = bpy.data.cameras.new("ReviewCam")
cam_obj = bpy.data.objects.new("ReviewCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

def set_sun(elev_deg, rot_deg, bg_str=0.18):
    sky.sun_elevation = math.radians(elev_deg)
    sky.sun_rotation = math.radians(rot_deg)
    bg.inputs["Strength"].default_value = bg_str

def aim_cam(pos, tgt, lens=26.0, ortho_scale=None):
    p = Vector(pos)
    t = Vector(tgt)
    cam_obj.location = p
    cam_obj.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler()
    if ortho_scale is not None:
        cam_data.type = 'ORTHO'
        cam_data.ortho_scale = ortho_scale
        cam_data.clip_start = 0.2
        cam_data.clip_end = 400.0
    else:
        cam_data.type = 'PERSP'
        cam_data.lens = lens
        cam_data.clip_start = 0.12
        cam_data.clip_end = 600.0

def render_shot(out_path, rx=960, ry=620, samples=18, exposure=0.0):
    scene.render.resolution_x = rx
    scene.render.resolution_y = ry
    scene.cycles.samples = samples
    scene.view_settings.exposure = exposure
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", os.path.basename(out_path))

# 1. MATCHED-ANGLE EXTERIOR VIEWS (10 views covering ALL 4 elevations, corners, apse, annex & roof ortho!)
ext_shots = [
    ("ext_match_sw_2016_02.png",      (-62.0, -98.0,  2.4), ( -5.0, -25.0, 12.0), 22.0, 18, 0.0, 210.0),
    ("ext_match_sw_drone04.png",      (-72.0, -92.0, 32.0), (  0.0, -18.0, 12.0), 28.0, 18, 0.0, 210.0),
    ("ext_match_se_2016_01.png",      ( 92.0,-104.0,  2.5), ( 54.0, -35.0,  8.5), 26.0, 18, 0.0, 135.0),
    ("ext_match_east_curved.png",     (102.0, -13.0,  3.2), ( 62.0, -13.0,  7.5), 24.0, 18, 0.0, 110.0),
    ("ext_match_east_drone05.png",    (142.0,  10.0, 44.0), ( 28.0, -10.0, 12.0), 26.0, 18, 0.0, 120.0),
    ("ext_match_ne_north_apse.png",   ( 92.0, 168.0,  5.5), ( 48.0, 115.0,  7.5), 26.0, 18, 0.0,  40.0),
    ("ext_match_weist_plaza_sdac.png",(-18.0,  86.0,  2.8), ( 25.0,  56.0,  7.0), 22.0, 18, 0.0, 290.0),
    ("ext_match_west_annex.png",      (-96.0,  16.0,  3.5), (-52.0,   0.0,  8.0), 28.0, 18, 0.0, 255.0),
    ("ext_nw_aerial_oblique.png",     (-95.0, 125.0, 56.0), ( 12.0,  20.0, 10.0), 28.0, 18, 0.0, 315.0),
]
for fname, pos, tgt, lens, smp, exp, sun_rot in ext_shots:
    if subset and fname not in subset:
        continue
    set_sun(38.0, sun_rot, 0.18)
    aim_cam(pos, tgt, lens=lens)
    render_shot(os.path.join(ext_dir, fname), 960, 620, smp, exp)

if not subset or "ext_roof_ortho.png" in subset:
    set_sun(68.0, 195.0, 0.18)
    aim_cam((4.0, 30.0, 220.0), (4.0, 30.0, 0.0), ortho_scale=232.0)
    cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    render_shot(os.path.join(ext_dir, "ext_roof_ortho.png"), 900, 1200, 16, 0.0)

# 2. 100% NATIVE LIGHTING INTERIOR SHOWCASE VIEWS (9 eye-level views!)
set_sun(36.0, 210.0, 0.16)
int_shots = [
    ("int_arena_bowl_hero.png",       ( -34.0, -34.0, 11.5), (  4.0, -12.0,  5.5), 18.0, 22, 0.30),
    ("int_keady_court_floor.png",     ( -16.5, -22.5,  2.2), ( 10.0, -13.5,  3.5), 19.0, 22, 0.30),
    ("int_dome_truss_jumbotron.png",  ( -24.0, -28.0,  6.5), (  0.0, -14.1, 17.5), 18.0, 20, 0.30),
    ("int_sdac_curved_atrium.png",    (  18.5,  42.0,  2.0), ( 29.0,  50.5,  5.0), 19.0, 20, 0.30),
    ("int_cardinal_practice_gym.png", (  29.0,  64.0,  2.5), ( 42.0,  90.0,  3.5), 19.0, 20, 0.30),
    ("int_spurgeon_club_2f.png",      (  58.5, -18.5,  7.0), ( 51.0,   4.0,  6.8), 19.0, 20, 0.30),
    ("int_locker_room.png",           (  54.2, -52.5,  1.8), ( 54.2, -33.0,  1.8), 19.0, 20, 0.30),
    ("int_north_apse_lounge_2f.png",  (  46.3, 115.0,  7.0), ( 46.3, 134.0,  7.0), 19.0, 20, 0.30),
    ("int_public_restroom.png",       (  54.6,  18.8,  1.7), ( 48.5,  17.5,  1.4), 19.0, 18, 0.30),
    ("int_concourse_ring.png",        ( -47.8, -33.5,  1.9), (-49.6, -18.5,  2.1), 21.0, 20, 0.25),
]
for fname, pos, tgt, lens, smp, exp in int_shots:
    if subset and fname not in subset:
        continue
    aim_cam(pos, tgt, lens=lens)
    render_shot(os.path.join(int_dir, fname), 920, 600, smp, exp)

# 3. ORTHOGRAPHIC CUTAWAY FLOOR PLANS (Level 1 Court/Concourse/Gym & Level 2 Bowl/Spurgeon/Apse!)
set_sun(68.0, 195.0, 0.18)
cam_z = 210.0
for cut_z, name in ((3.8, "cutaway_f1_complex.png"), (9.2, "cutaway_f2_bowl_clubs.png")):
    if subset and name not in subset:
        continue
    aim_cam((4.0, 30.0, cam_z), (4.0, 30.0, 0.0), ortho_scale=228.0)
    cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    cam_data.clip_start = cam_z - cut_z
    cam_data.clip_end = cam_z + 10.0
    render_shot(os.path.join(int_dir, name), 860, 1160, 16, 0.25)

print("ALL MACKEY ARENA REVIEW RENDERS COMPLETE!")
