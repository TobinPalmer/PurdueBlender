"""
Matched-angle exterior + 100% NATIVE LIGHTING interior + orthographic cutaway floor plan renderer for Hampton Hall (HAMP).
Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
    --background --threads 2 \
    --python audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/scripts/render_hamp_review.py \
    < /dev/null -- r01
"""
import math
import os
import sys
import bpy
from mathutils import Vector

BUILDING_ID = "massing_hampton_hall_of_civil_engineering_hamp_9715f0e"
BLEND_PATH = f"modular/buildings/{BUILDING_ID}.blend"
COLL_NAME = f"Asset_{BUILDING_ID}"

CX = -94.5281
CY = 317.6418
THETA = math.radians(39.3064)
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

# Fast calibrated neutral daylight sky + directional Sun lamp (matches sp_render.py exposure & 6x faster than multiple scattering!)
world = bpy.data.worlds.new("HAMP_Review_World")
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
set_sun(38.0, 225.0)

# Temporary review ground plane (z = -0.02 so zero z-fighting with building base)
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
        cam_data.clip_end = 400.0

def render_shot(out_path, res_x=1000, res_y=680, samples=22, exposure=0.0):
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.cycles.samples = samples
    scene.view_settings.exposure = exposure
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", os.path.basename(out_path))

# -------------------------------------------------------------------------
# 1. MATCHED-ANGLE EXTERIOR HERO SHOTS (renders/)
# -------------------------------------------------------------------------
ext_shots = [
    # Matched to H1 (purdue_hamp_2024.jpg): SW oblique of 5-bay limestone portal + 3D lettering + flanking wings
    ("match_H1_sw_portal.png", (-47.0, -21.5, 2.6), (-26.5, -5.0, 7.6), 28.0, 24, 0.0, 230.0),
    # Matched to H2 / ce_history_front.jpg: direct close-up of 5-bay portal, doors, sconces, scalloped medallions & lettering
    ("match_H2_portal_closeup.png", (-43.5, -6.2, 3.2), (-27.6, -6.2, 6.8), 32.0, 24, 0.0, 230.0),
    # Matched to ce_history_back.jpg: NE gabled entrance pavilion with circular oculus + 3-story NW wing
    ("match_CE_back_ne_gable.png", (52.0, 22.0, 3.8), (24.0, 32.0, 9.5), 26.0, 24, 0.0, 60.0),
    # Elevated oblique showing M. Katherine Banks Green Roof Lab, curved glass corner, SE L-wing mansard & HVAC well
    ("ext_green_roof_courtyard.png", (42.0, -30.0, 26.0), (8.0, -10.0, 8.5), 28.0, 24, 0.0, 210.0),
    # Dramatic street-level oblique of SE L-wing corner (v24) + terracotta mansard + brick pilasters
    ("ext_se_lwing_corner.png", (-44.0, -74.0, 5.0), (-8.0, -42.0, 9.5), 28.0, 24, 0.0, 185.0),
    # NW wing oblique verifying uniform triplanar brick & 3D standing-seam terracotta mansard across all orientations
    ("ext_nw_wing_oblique.png", (-45.0, 54.0, 14.0), (-10.0, 32.0, 9.0), 28.0, 20, 0.0, 245.0),
]
for fname, pos, tgt, lens, smp, exp, sun_rot in ext_shots:
    if subset and fname not in subset:
        continue
    set_sun(36.0, sun_rot)
    aim_cam(pos, tgt, lens=lens)
    render_shot(os.path.join(ext_dir, fname), 920, 620, 18, exp)

# -------------------------------------------------------------------------
# 2. 100% NATIVE LIGHTING INTERIOR EYE-LEVEL VIEWS (renders_interior/)
#    ZERO external REV_IntLight lamps — illuminated strictly by building's native fixtures & daylight!
# -------------------------------------------------------------------------
set_sun(36.0, 225.0)
bg.inputs["Strength"].default_value = 0.75
int_shots = [
    # Wood Commons double-height sunlit atrium (looking toward 5-bay glazed portal, mezzanine & study tables)
    ("int_wood_commons_atrium.png", (-12.5, -10.5, 2.2), (-24.5, -4.0, 3.2), 20.0, 22, 0.35),
    # Wood Commons reverse view (looking at oak columns, Alumni Gateway plaque, open grand stair & F1 mezzanine)
    ("int_wood_commons_stair.png", (-24.5, -2.5, 2.0), (-12.5, -9.5, 2.8), 20.0, 22, 0.35),
    # Teaching Lab No. 3 — High-Bay Structural Crane Lab (BRIGHT YELLOW OVERHEAD CRANE on blue I-beams, concrete test beam, racks, white stools!)
    ("int_highbay_crane_lab3.png", (15.2, -14.2, 2.4), (27.5, -6.5, 3.2), 18.0, 24, 0.35),
    # Teaching Lab No. 2 — Conner Structural Teaching Lab (4 dark-steel grated load-testing frames, roll-up door, plaque!)
    ("int_conner_lab2.png", (7.0, -4.2, 1.75), (10.5, -16.5, 1.5), 20.0, 22, 0.40),
    # Teaching Lab No. 1 (oak cabinets, teal wall, 4 white seminar tables & chairs!)
    ("int_lab1_seminar.png", (-3.8, -5.0, 1.70), (3.5, 0.8, 1.4), 20.0, 22, 0.35),
    # Curved Glass Courtyard Vestibule & Swanlund Student Lounge (green tub chairs, curved glass wall, teal display!)
    ("int_swanlund_curved_vestibule.png", (3.8, -14.5, 1.65), (-2.8, -9.5, 1.4), 20.0, 22, 0.35),
    # HAMP 1144 — 100-Seat Tiered Civil Engineering Lecture Hall (stepped burgundy seating, CE 371 screen, chalkboards!)
    ("int_hamp1144_auditorium.png", (-23.5, -31.2, 2.65), (-15.5, -17.5, 1.5), 18.0, 22, 0.40),
    # HAMP 3144 — 60-Station Purdue ITaP Computer Lab (Floor 2)
    ("int_hamp3144_itap_lab.png", (-24.2, -32.0, 9.85), (-14.5, -20.0, 9.0), 20.0, 20, 0.35),
    # Floor 2 Study Lounge looking directly out through glazed doors onto M. Katherine Banks Green Roof Laboratory!
    ("int_greenroof_lounge_f2.png", (3.5, 10.8, 9.65), (7.5, -3.5, 9.1), 22.0, 20, 0.20),
    # NE Gabled Glazed Stairwell (monolithic-soffit flights, stainless rails, 3-story curtainwall!)
    ("int_ne_glazed_stairwell.png", (24.0, 27.6, 5.65), (27.8, 30.8, 6.4), 19.0, 20, 0.30),
]
for fname, pos, tgt, lens, smp, exp in int_shots:
    if subset and fname not in subset:
        continue
    aim_cam(pos, tgt, lens=lens)
    render_shot(os.path.join(int_dir, fname), 900, 600, 18, exp)

# -------------------------------------------------------------------------
# 3. ORTHOGRAPHIC CUTAWAY FLOOR PLANS (Ground, F1, F2, F3)
# -------------------------------------------------------------------------
set_sun(68.0, 205.0)
bg.inputs["Strength"].default_value = 0.90
cam_z = 90.0
for fl, name in ((0, "cutaway_ground.png"), (1, "cutaway_f1.png"), (2, "cutaway_f2.png"), (3, "cutaway_f3.png")):
    if subset and name not in subset:
        continue
    cut_z = fl * 4.00 + 2.75
    aim_cam((3.0, 2.0, cam_z), (3.0, 2.0, 0.0), ortho_scale=118.0)
    cam_obj.rotation_euler = (0.0, 0.0, THETA)
    cam_data.clip_start = cam_z - cut_z
    cam_data.clip_end = cam_z + 10.0
    render_shot(os.path.join(int_dir, name), 900, 900, 16, 0.0)

print("ALL HAMP REVIEW RENDERS COMPLETE!")
