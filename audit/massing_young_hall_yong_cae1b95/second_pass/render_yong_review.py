"""Render full 24-view Cycles review set for Ernest C. Young Hall (YONG).
  - 10 Neutral-Daylight Exterior Views (matched to sv_01..sv_12 + roof aerial + closeups)
  - 11 Native-Lit Eye-Level Interior Views (F1 Lobby, Reception/Sign, Directory/Elevators, DRC, Grad School, F1 Restroom, F2 Advising, F5 Boardroom, F8 OGSPS Suite, F10 Executive Boardroom, SE Glazed Corner Stairwell)
  - 3 Orthographic Floor-Plan Cutaways (F1, F5, F10)
"""
import os
import sys
import math
import bpy
import bmesh
from mathutils import Vector

argv = sys.argv
args = argv[argv.index("--") + 1:] if "--" in argv else []
BLEND_REL = args[0] if len(args) > 0 else "modular/buildings/massing_young_hall_yong_cae1b95.blend"
OUT_DIR   = os.path.abspath(args[1] if len(args) > 1 else "audit/massing_young_hall_yong_cae1b95/second_pass/revision_r01")
only_filter = None
for a in args[2:]:
    if a.startswith("--only="):
        only_filter = set(a.split("=", 1)[1].split(","))

ext_dir = os.path.join(OUT_DIR, "renders_exterior")
int_dir = os.path.join(OUT_DIR, "renders_interior")
os.makedirs(ext_dir, exist_ok=True)
os.makedirs(int_dir, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_REL))
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.use_denoising = True
sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 6
sc.render.resolution_x = 960
sc.render.resolution_y = 540
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'None'

# Temporary neutral lawn ground plane (outside Export Collection, never saved!)
bpy.ops.mesh.primitive_plane_add(size=400.0, location=(0.0, 0.0, -0.02))
gnd = bpy.context.active_object
gnd.name = "Tmp_Ground"
gm = bpy.data.materials.new("Tmp_Lawn")
gm.use_nodes = True
bsdf = gm.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.14, 0.22, 0.09, 1.0)
bsdf.inputs["Roughness"].default_value = 0.92
gnd.data.materials.append(gm)

# Neutral daylight Nishita sky (MULTIPLE_SCATTERING, bg=0.16, exposure=0.0!)
world = bpy.data.worlds.new("Tmp_Daylight")
sc.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()
wout = wn.new("ShaderNodeOutputWorld")
bg   = wn.new("ShaderNodeBackground")
sky  = wn.new("ShaderNodeTexSky")
sky.sky_type = 'MULTIPLE_SCATTERING'
sky.sun_disc = True
sky.sun_elevation = math.radians(34.0)
sky.sun_rotation  = math.radians(135.0)
bg.inputs["Strength"].default_value = 0.16
wl.new(sky.outputs["Color"], bg.inputs["Color"])
wl.new(bg.outputs["Background"], wout.inputs["Surface"])

cam_data = bpy.data.cameras.new("Tmp_Cam")
cam_obj  = bpy.data.objects.new("Tmp_Cam", cam_data)
sc.collection.objects.link(cam_obj)
sc.camera = cam_obj


def aim(pos, tgt, lens=28.0):
    cam_obj.location = Vector(pos)
    d = Vector(tgt) - Vector(pos)
    cam_obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam_data.lens = lens
    cam_data.clip_start = 0.08
    cam_data.clip_end = 500.0


# --- 1. EXTERIOR REVIEW SET (10 views, neutral daylight) ---
sc.cycles.samples = 24
sc.view_settings.exposure = 0.0
ext_views = [
    ("ext_01_east_canopy_sv01",    ( 44.0,  -2.0,  6.5), ( -4.0,   0.0, 12.0), 26.0),
    ("ext_02_east_canopy_close",   ( 28.0,   4.0,  2.8), (  2.0,   1.5,  3.2), 28.0),
    ("ext_03_se_oblique_sv04",     ( 52.0, -82.0, 10.0), ( -5.0, -18.0, 15.0), 28.0),
    ("ext_04_south_end_sv05",      ( -6.0, -112.0, 10.0), ( -6.0, -60.0, 15.5), 28.0),
    ("ext_05_sw_oblique_sv08",     (-68.0, -84.0, 10.0), ( -8.0, -15.0, 15.0), 28.0),
    ("ext_06_west_rear_full",      (-78.0,   0.0, 14.0), ( -8.0,   0.0, 15.0), 22.0),
    ("ext_07_nw_oblique",          (-64.0,  86.0, 12.0), ( -8.0,  18.0, 15.0), 28.0),
    ("ext_08_north_end_sv12",      ( 28.0,  94.0, 10.0), ( -6.0,  36.0, 15.0), 28.0),
    ("ext_09_ne_oblique_sv03",     ( 54.0,  82.0, 10.0), ( -4.0,  15.0, 15.0), 28.0),
    ("ext_10_roof_aerial_top",     ( 26.0, -25.0,155.0), ( -4.0,   0.0, 18.0), 34.0),
    ("ext_p01_east_canopy_brick_shrubs", ( 22.0,  12.0,  2.2), (  0.0,   9.5,  2.4), 30.0),
    ("ext_p02_ne_pier_and_stairwell",    ( 22.0,  50.0, 14.5), ( -1.0,  38.0, 14.5), 34.0),
    ("ext_p03_sw_alcove_and_west_base",  (-32.0, -56.0,  3.2), (-12.5, -42.0,  2.8), 28.0),
]
for name, pos, tgt, lens in ext_views:
    if only_filter and name not in only_filter:
        continue
    # Flip sun to West for West-facing elevations so West facade is cleanly lit!
    if name in ("ext_05_sw_oblique_sv08", "ext_06_west_rear_full", "ext_07_nw_oblique", "ext_p03_sw_alcove_and_west_base"):
        sky.sun_rotation = math.radians(-120.0)
    else:
        sky.sun_rotation = math.radians(135.0)
    aim(pos, tgt, lens)
    sc.render.filepath = os.path.join(ext_dir, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name}", flush=True)

# --- 2. INTERIOR REVIEW SET (11 eye-level views, 100% NATIVE ARCHITECTURAL LIGHTING!) ---
sky.sun_rotation = math.radians(135.0)
bg.inputs["Strength"].default_value = 0.14
sc.cycles.samples = 24
sc.cycles.max_bounces = 5
sc.view_settings.exposure = 0.25
int_views = [
    ("int_01_f1_lobby_welcome",     ( -0.6,   4.8,  1.65), ( -5.2,  -1.8,  1.40), 20.0),
    ("int_02_f1_lobby_sign_lounge", ( -0.8,  -1.5,  1.65), ( -3.0,  -8.4,  1.50), 20.0),
    ("int_03_f1_elevators_dir",     ( -5.2,  -5.5,  1.65), ( -7.8,   3.5,  1.55), 20.0),
    ("int_04_f1_drc_conference",    ( -1.0, -33.2,  1.65), ( -4.2, -26.0,  1.30), 21.0),
    ("int_05_f1_grad_school",       ( -0.8,  13.2,  1.65), ( -4.2,  19.5,  1.35), 21.0),
    ("int_06_f1_ada_restroom",      ( -9.0, -11.6,  1.60), (-12.8, -15.4,  1.25), 19.0),
    ("int_07_f2_advising_lounge",   ( -0.6,   2.8,  5.60), ( -6.5,  -3.0,  5.20), 20.0),
    ("int_08_f5_boardroom",         ( -0.65,  7.65, 13.70), ( -3.6,  12.6, 13.25), 20.0),
    ("int_09_f8_ogsps_corridor",    ( -6.90, -5.60, 21.80), ( -6.9,  12.0, 21.40), 20.0),
    ("int_10_f10_exec_boardroom",   ( -0.65,  7.65, 27.20), ( -3.6,  12.6, 26.75), 20.0),
    ("int_11_se_corner_stairwell",  ( -4.05, -59.9,  1.85), ( -2.1, -57.2,  2.75), 18.0),
    ("int_p01_f1_ada_restroom_stalls",     (-12.2, -15.2,  1.55), ( -9.2, -11.4,  1.25), 19.0),
    ("int_p02_f1_west_suite_hall",         ( -9.2, -17.2,  1.65), (-12.0, -23.5,  1.35), 20.0),
    ("int_p03_f1_sw_base_wing",            (-14.0, -47.0,  1.65), (-16.2, -52.5,  1.35), 20.0),
    ("int_p04_f5_typical_office",          ( -1.0,  21.5, 13.70), ( -4.5,  24.5, 13.30), 20.0),
    ("int_p05_f8_corridor_and_elevators",  ( -6.9,   8.0, 21.80), ( -6.9,  50.0, 21.50), 22.0),
    ("int_p06_se_stairwell_mid",           ( -2.65, -57.95, 14.00), ( -4.1, -59.9, 13.50), 18.0),
    ("int_p07_f10_stairwell_top",          ( -2.65, -57.95, 27.30), ( -4.1, -59.9, 27.10), 18.0),
]
for name, pos, tgt, lens in int_views:
    if only_filter and name not in only_filter:
        continue
    aim(pos, tgt, lens)
    sc.render.filepath = os.path.join(int_dir, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name}", flush=True)

# --- 3. THREE ORTHOGRAPHIC FLOOR-PLAN CUTAWAYS (F10, F5, F1) ---
def slice_above_z(z_cut):
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name == "Tmp_Ground":
            continue
        me = o.data
        bm = bmesh.new(); bm.from_mesh(me)
        to_del = [f for f in bm.faces if f.calc_center_median().z > z_cut]
        if to_del:
            bmesh.ops.delete(bm, geom=to_del, context='FACES')
            bm.to_mesh(me)
        bm.free()

sc.cycles.samples = 18
sc.view_settings.exposure = 0.25
bg.inputs["Strength"].default_value = 0.16
roof_o = bpy.data.objects.get("YONG_Ext_Roofs_Penthouses")
if roof_o:
    roof_o.hide_render = True
for pname, z_cut, cam_z, tgt_z in [
    ("plan_f10_cutaway", 27.80, 120.0, 26.0),
    ("plan_f5_cutaway",  14.20, 120.0, 12.5),
    ("plan_f1_cutaway",   3.40, 120.0,  0.5),
]:
    if only_filter and pname not in only_filter:
        continue
    slice_above_z(z_cut)
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = 132.0
    cam_obj.location = Vector((-3.5, 0.0, cam_z))
    cam_obj.rotation_euler = (0.0, 0.0, -math.pi / 2.0)  # +Y (North) -> Right, +X (East Grant St) -> Down!
    sc.render.filepath = os.path.join(int_dir, f"{pname}.png")
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {pname}", flush=True)

print("ALL_YONG_RENDERS_COMPLETE", flush=True)
