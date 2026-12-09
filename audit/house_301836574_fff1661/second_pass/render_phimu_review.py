"""Full Neutral-Daylight Exterior + 100%-Native-Lit Interior + 3 Floor-Plan Cutaways
Review Renderer for Phi Mu (massing_house_301836574_fff1661, 201 Waldron St).
Uses exact @verifier-1 neutral physical daylight (MULTIPLE_SCATTERING, bg=0.16, AgX exposure=0.0).
"""
import bpy, bmesh, os, sys, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
only_filter = None
pos_args = []
for a in argv:
    if a.startswith("--only="):
        only_filter = set(a.split("=", 1)[1].split(","))
    else:
        pos_args.append(a)
blend_rel = pos_args[0] if len(pos_args) > 0 else "modular/buildings/massing_house_301836574_fff1661.blend"
out_dir   = pos_args[1] if len(pos_args) > 1 else "audit/massing_house_301836574_fff1661/second_pass/revision_r01"

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend_rel))
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.use_denoising = True
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.06
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 4
sc.render.resolution_x = 960
sc.render.resolution_y = 540
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'None'

OX, OY = -390.0, -95.0
THETA = math.radians(0.559019)
CT, ST = math.cos(THETA), math.sin(THETA)

def uvz(u, v, z):
    return Vector((OX + u*CT - v*ST, OY + u*ST + v*CT, z))

cam_data = bpy.data.cameras.new("RenderCam")
cam_obj = bpy.data.objects.new("RenderCam", cam_data)
sc.collection.objects.link(cam_obj)
sc.camera = cam_obj

# Temporary Lawn Ground Plane at z=-0.01 (never saved!)
bm = bmesh.new()
vs = [bm.verts.new(uvz(u, v, -0.01)) for (u, v) in [(-120, -120), (120, -120), (120, 120), (-120, 120)]]
bm.faces.new(vs)
gme = bpy.data.meshes.new("Tmp_Ground")
bm.to_mesh(gme); bm.free()
gnd = bpy.data.objects.new("Tmp_Ground", gme)
sc.collection.objects.link(gnd)
gm = bpy.data.materials.new("Tmp_Lawn"); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.11, 0.19, 0.07, 1.0)
gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.94
gnd.data.materials.append(gm)

# Neutral physical daylight sky matching @verifier-1
world = bpy.data.worlds.new("Tmp_Daylight")
sc.world = world
world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links; wn.clear()
wout = wn.new('ShaderNodeOutputWorld')
bg   = wn.new('ShaderNodeBackground')
sky  = wn.new('ShaderNodeTexSky')
sky.sky_type = 'MULTIPLE_SCATTERING'
sky.sun_disc = True
sky.sun_elevation = math.radians(38.0)
sky.sun_rotation  = math.radians(140.0)
bg.inputs['Strength'].default_value = 0.16
wl.new(sky.outputs['Color'], bg.inputs['Color'])
wl.new(bg.outputs['Background'], wout.inputs['Surface'])

def aim(pos, tgt, lens=30.0):
    cam_obj.location = pos
    cam_data.lens = lens
    cam_data.clip_start = 0.1; cam_data.clip_end = 400.0
    cam_obj.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()

ext_dir = os.path.join(os.path.abspath(out_dir), "renders_exterior")
int_dir = os.path.join(os.path.abspath(out_dir), "renders_interior")
os.makedirs(ext_dir, exist_ok=True)
os.makedirs(int_dir, exist_ok=True)

# --- 1. EXTERIOR REVIEW SET (10 views — exact neutral daylight exposure=0.0!) ---
sc.cycles.samples = 24
sc.view_settings.exposure = 0.0
ext_views = [
    ("ext_01_east_front_sv01",    uvz( 34.0,  -6.5,  3.2), uvz( 4.0,  -4.5, 4.8), 28.0),
    ("ext_02_portico_closeup",    uvz( 21.5,  -8.2,  3.6), uvz( 6.5,  -8.2, 4.6), 34.0),
    ("ext_03_se_oblique_sv03",    uvz( 32.0, -32.0,  5.5), uvz( 2.0,  -4.0, 4.5), 30.0),
    ("ext_04_ne_wing_courtyard",  uvz( 30.0,  14.0,  3.8), uvz( 9.0,  11.0, 3.8), 30.0),
    ("ext_05_se_corner_monument", uvz( 26.0, -30.0,  2.2), uvz( 4.0, -16.0, 3.6), 30.0),
    ("ext_06_south_gable_sv07",   uvz( -2.0, -42.0,  3.8), uvz(-2.0, -20.0, 5.2), 30.0),
    ("ext_07_sw_oblique_sv08",    uvz(-34.0, -32.0,  5.5), uvz(-6.0,  -8.0, 4.8), 30.0),
    ("ext_08_west_alley_rear",    uvz(-36.0,  -4.0,  4.2), uvz(-10.0, -4.0, 4.6), 26.0),
    ("ext_09_nw_rear_oblique",    uvz(-34.0,  34.0,  6.5), uvz( -1.0,  8.0, 4.5), 30.0),
    ("ext_10_roof_aerial_top",    uvz(  0.5,  -2.0, 58.0), uvz(  0.5, -0.5, 5.0), 34.0),
]
for name, pos, tgt, lens in ext_views:
    if only_filter and name not in only_filter:
        continue
    aim(pos, tgt, lens)
    sc.render.filepath = os.path.join(ext_dir, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name}", flush=True)

# --- 2. INTERIOR REVIEW SET (100% NATIVE ARCHITECTURAL LIGHTING!) ---
bg.inputs['Strength'].default_value = 0.12
sc.cycles.samples = 24
sc.cycles.max_bounces = 5
sc.view_settings.exposure = 0.70
int_views = [
    ("int_01_f1_foyer_stair",       uvz(  4.2,  -8.2, 1.65), uvz( -2.8,  -8.0, 1.75), 22.0),
    ("int_02_f1_parlor_fireplace",  uvz(  3.4, -12.6, 1.60), uvz( -0.8, -19.5, 1.50), 22.0),
    ("int_03_f1_parlor_piano",      uvz( -2.8, -13.0, 1.60), uvz(  3.6, -17.5, 1.30), 22.0),
    ("int_04_f1_dining_hall",       uvz( -5.2, -19.0, 1.65), uvz( -9.4,  -9.0, 1.30), 21.0),
    ("int_05_f1_commercial_kitchen",uvz(-10.8,  -4.4, 1.65), uvz( -6.8,   2.8, 1.45), 20.0),
    ("int_06_f1_study_library",     uvz(  4.0,  -4.2, 1.65), uvz( -2.2,   1.0, 1.45), 21.0),
    ("int_07_f1_chapter_hall",      uvz(  3.6,   9.0, 1.65), uvz( -2.6,  18.8, 1.65), 21.0),
    ("int_08_f2_bathroom_main",     uvz( -5.0,  -1.1, 5.05), uvz( -4.2,   3.2, 4.70), 19.0),
    ("int_09_f2_sister_bedroom",    uvz(  4.2, -13.0, 5.05), uvz(  1.2, -15.2, 4.55), 21.0),
    ("int_10_f2_stair_and_lounge",  uvz(  4.0,  -7.2, 5.05), uvz( -2.2,  -8.8, 4.75), 21.0),
    ("int_11_f3_attic_cold_dorm",   uvz( -1.35,-19.2, 8.05), uvz( -1.35,  -2.0, 7.60), 22.0),
    ("int_12_f1_director_suite",    uvz(  5.6,  12.4, 1.65), uvz( 11.4,  16.8, 1.35), 21.0),
    ("int_13_f1_se_powder_room",    uvz(  6.1,   8.3, 1.62), uvz(  8.6,  11.2, 1.32), 20.0),
    ("int_14_f2_ne_suite",          uvz( 13.2,  15.2, 5.05), uvz( 10.4,  18.2, 4.55), 21.0),
    ("int_15_f3_cold_dorm_south",   uvz( -1.35,  -4.8, 8.05), uvz( -1.35,-19.8, 7.75), 21.0),
]
for name, pos, tgt, lens in int_views:
    if only_filter and name not in only_filter:
        continue
    aim(pos, tgt, lens)
    sc.render.filepath = os.path.join(int_dir, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name}", flush=True)

# --- 3. THREE ORTHOGRAPHIC FLOOR-PLAN CUTAWAYS (F1, F2, F3) ---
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
sc.view_settings.exposure = 0.35
# Hide roof mesh cleanly before F3 cutaway so F3 Cold Dorm interior is 100% open & readable!
roof_o = bpy.data.objects.get("PM_Exterior_Roofs_Dormers_Chimneys")
if roof_o:
    roof_o.hide_render = True
for pname, z_cut, cam_z, tgt_z in [
    ("plan_f3_cutaway", 7.20, 74.0, 6.8),
    ("plan_f2_cutaway", 6.10, 74.0, 3.8),
    ("plan_f1_cutaway", 3.15, 74.0, 0.5),
]:
    if only_filter and pname not in only_filter:
        continue
    slice_above_z(z_cut)
    aim(uvz(0.5, -0.5, cam_z), uvz(0.5, -0.5, tgt_z), 30.0)
    sc.render.filepath = os.path.join(int_dir, f"{pname}.png")
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {pname}", flush=True)

print("ALL_PHIMU_RENDERS_COMPLETE", flush=True)
