"""Full Exterior (neutral daylight) + Interior (100% native lighting, zero fake fill) + Cutaway Plans
Review Renderer for Purdue Hillel Foundation (massing_hillel_36d2ba1).
"""
import bpy, os, sys, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
only_filter = None
pos_args = []
for a in argv:
    if a.startswith("--only="):
        only_filter = set(a.split("=", 1)[1].split(","))
    else:
        pos_args.append(a)
blend_rel = pos_args[0] if len(pos_args) > 0 else "modular/buildings/massing_hillel_36d2ba1.blend"
out_dir   = pos_args[1] if len(pos_args) > 1 else "audit/massing_hillel_36d2ba1/second_pass/revision_r01"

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

CX, CY = -322.0, -330.0
THETA = math.radians(-1.1404524863908034)
CT, ST = math.cos(THETA), math.sin(THETA)

def uvz(u, v, z):
    return Vector((CX + u * CT - v * ST, CY + u * ST + v * CT, z))

cam_data = bpy.data.cameras.new("RenderCam")
cam_obj = bpy.data.objects.new("RenderCam", cam_data)
sc.collection.objects.link(cam_obj)
sc.camera = cam_obj

# Exterior ground lawn SURROUNDING the building (cut out around footprint so stairwell/basement are NEVER sliced!)
import bmesh as _bm
gnd_bm = _bm.new()
g_z = -0.005
def _add_gquad(u0, u1, v0, v1):
    vs = [gnd_bm.verts.new(uvz(u0, v0, g_z)), gnd_bm.verts.new(uvz(u1, v0, g_z)),
          gnd_bm.verts.new(uvz(u1, v1, g_z)), gnd_bm.verts.new(uvz(u0, v1, g_z))]
    gnd_bm.faces.new(vs)
_add_gquad(-110, 110, -110, -11.215)   # South lawn
_add_gquad(-110, 110,  13.752, 110)    # North lawn
_add_gquad(-110, -15.26, -11.215, 13.752)  # West lawn
_add_gquad( 15.85, 110,  -11.215, 13.752)  # East lawn
_add_gquad(-15.26, 1.494, -11.215, -10.039) # SW front grass strip
_add_gquad(-15.26, -14.44, -10.039, -8.520) # SW recessed corner notch lawn
_add_gquad(-7.246, 15.85,  7.629,  13.752)  # NE rear parking/lawn court
_add_gquad(  8.997, 15.85,  7.133,   7.629) # NE setback notch lawn
gnd_me = bpy.data.meshes.new("Tmp_Ground")
gnd_bm.to_mesh(gnd_me); gnd_bm.free()
gnd = bpy.data.objects.new("Tmp_Ground", gnd_me)
sc.collection.objects.link(gnd)
gmat = bpy.data.materials.new("Tmp_Lawn")
gmat.use_nodes = True
gmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.14, 0.22, 0.09, 1.0)
gmat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.92
gnd.data.materials.append(gmat)

# Neutral physical daylight sky
world = bpy.data.worlds.new("Tmp_Daylight")
sc.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()
wout = wn.new('ShaderNodeOutputWorld')
bg = wn.new('ShaderNodeBackground')
sky = wn.new('ShaderNodeTexSky')
sky.sky_type = 'MULTIPLE_SCATTERING'
sky.sun_disc = True
sky.sun_elevation = math.radians(38.0)
sky.sun_rotation = math.radians(150.0)
bg.inputs['Strength'].default_value = 0.14
wl.new(sky.outputs['Color'], bg.inputs['Color'])
wl.new(bg.outputs['Background'], wout.inputs['Surface'])

def aim_camera(pos, target, lens=32.0):
    cam_obj.location = pos
    cam_data.lens = lens
    cam_data.clip_start = 0.1
    cam_data.clip_end = 400.0
    direction = target - pos
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

ext_dir = os.path.join(os.path.abspath(out_dir), "renders_exterior")
int_dir = os.path.join(os.path.abspath(out_dir), "renders_interior")
os.makedirs(ext_dir, exist_ok=True)
os.makedirs(int_dir, exist_ok=True)

# --- 1. EXTERIOR REVIEW SET (9 views) ---
sc.cycles.samples = 24
sc.view_settings.exposure = -0.15

ext_views = [
    ("ext_se_hero_2022_match", uvz( 24.5, -24.5,  2.2), uvz( 2.0, -7.0, 2.0), 34.0),
    ("ext_sw_oblique",         uvz(-28.0, -25.0,  6.5), uvz(-2.0, -4.0, 2.0), 32.0),
    ("ext_south_elevation",    uvz(  0.5, -38.0,  2.4), uvz( 0.5, -9.5, 2.0), 28.0),
    ("ext_entry_closeup",      uvz( -1.8, -17.5,  1.65), uvz( 1.0, -8.5, 1.85), 32.0),
    ("ext_east_elevation",     uvz( 38.0,  -2.5,  3.5), uvz(14.0, -2.5, 2.0), 32.0),
    ("ext_west_elevation",     uvz(-40.0,   1.0,  3.5), uvz(-14.0, 1.0, 2.0), 30.0),
    ("ext_north_elevation",    uvz(  0.0,  34.0,  4.0), uvz( 0.0,  6.0, 2.0), 30.0),
    ("ext_ne_oblique",         uvz( 28.0,  22.0, 10.5), uvz( 0.0, -1.0, 1.8), 32.0),
    ("ext_roof_aerial",        uvz(  0.5,  -2.0, 44.0), uvz( 0.5,  0.0, 2.0), 36.0),
]

for name, pos, tgt, lens in ext_views:
    if only_filter and name not in only_filter:
        continue
    aim_camera(pos, tgt, lens)
    sc.render.filepath = os.path.join(ext_dir, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name}", flush=True)

# --- 2. INTERIOR REVIEW SET (100% NATIVE ARCHITECTURAL LIGHTING) ---
bg.inputs['Strength'].default_value = 0.12
sc.cycles.samples = 24
sc.cycles.max_bounces = 5
sc.cycles.diffuse_bounces = 2
sc.view_settings.exposure = 0.75

int_views = [
    ("int_sanctuary_bimah",      uvz(-10.8, -5.8, 1.65), uvz(-2.2, -5.9, 1.65), 24.0),
    ("int_sanctuary_south_hall", uvz(-12.6, -2.2, 1.65), uvz(-3.0, -7.2, 1.45), 24.0),
    ("int_foyer_entry",          uvz( -0.1, -6.8, 1.60), uvz(-0.1,  1.0, 1.55), 22.0),
    ("int_fireside_lounge",      uvz( 11.4, -7.2, 1.55), uvz( 3.2, -7.6, 1.35), 24.0),
    ("int_se_glass_library",     uvz(  5.2, -2.4, 1.65), uvz(13.5, -7.8, 1.40), 22.0),
    ("int_coffee_bar_library",   uvz(  7.2, -5.2, 1.60), uvz( 6.8,  0.8, 1.45), 22.0),
    ("int_kosher_kitchen",       uvz(-11.0,  1.6, 1.70), uvz(-11.0, 5.8, 1.30), 19.0),
    ("int_office_and_conf",      uvz( 12.6,  6.4, 1.58), uvz(14.5,  4.5, 1.20), 21.0),
    ("int_restroom_l1",          uvz(  0.65, 3.45, 1.55), uvz( 1.45, 5.95, 1.20), 19.0),
    ("int_stairwell",            uvz( -3.5,  3.6, 1.65), uvz(-1.9,  6.8, -0.65), 22.0),
    ("int_bsm_rec_lounge",       uvz( -3.2, -1.6, -1.35), uvz(-11.5, -5.0, -1.70), 22.0),
    ("int_bsm_music_and_vault",  uvz(  5.8, -1.4, -1.35), uvz( -0.4, -5.2, -1.75), 22.0),
    ("int_bsm_kosher_vault",     uvz(  8.8,  0.2, -1.35), uvz( 12.6, -6.2, -1.75), 22.0),
    ("int_bsm_mechanical",       uvz( 14.3,  3.55, -1.35), uvz( 7.8,  5.3, -1.65), 20.0),
    ("int_bsm_archives_laundry", uvz( -5.8,  2.2, -1.35), uvz(-12.5,  5.0, -1.70), 22.0),
]

for name, pos, tgt, lens in int_views:
    if only_filter and name not in only_filter:
        continue
    aim_camera(pos, tgt, lens)
    sc.render.filepath = os.path.join(int_dir, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name}", flush=True)

# --- 3. LEVEL 1 & LOWER LEVEL BISECTED PLAN CUTAWAYS (temporary hide roof/upper slabs for walkability check) ---
sc.cycles.samples = 20
sc.view_settings.exposure = 0.25
# Level 1 Plan Cutaway: hide roof canopy and L1 ceilings (only hide faces z > 3.2 via roof obj + ceiling hide)
roof_obj = bpy.data.objects.get("Hillel_Roof_Canopy_And_Chimney")
if roof_obj:
    roof_obj.hide_render = True
# Also temporarily slice L1 ceiling polygons > 3.2 m for clean plan view
flr_obj = bpy.data.objects.get("Hillel_L1_Floors_And_Ceilings")
if flr_obj:
    for p in flr_obj.data.polygons:
        if p.center.z > 3.0:
            p.hide = True
    # Actually Cycles ignores polygon.hide; build a quick boolean-free copy without z>3.0 faces!
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(flr_obj.data)
    to_del = [f for f in bm.faces if f.calc_center_median().z > 3.0]
    bmesh.ops.delete(bm, geom=to_del, context='FACES')
    bm.to_mesh(flr_obj.data)
    bm.free()

if not only_filter or "plan_l1_cutaway" in only_filter:
    aim_camera(uvz(0.5, -1.5, 42.0), uvz(0.5, 0.5, 0.2), 36.0)
    sc.render.filepath = os.path.join(int_dir, "plan_l1_cutaway.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED plan_l1_cutaway", flush=True)

# Lower Level Plan Cutaway: hide L1 objects & ground plane
if not only_filter or "plan_lower_cutaway" in only_filter:
    gnd.hide_render = True
    for o in bpy.data.objects:
        if any(k in o.name for k in ("_L1_", "Exterior", "Sign", "Terrace", "Roof")):
            o.hide_render = True
    sc.view_settings.exposure = 0.65
    aim_camera(uvz(0.5, -2.0, 34.0), uvz(0.5, -1.0, -2.8), 36.0)
    sc.render.filepath = os.path.join(int_dir, "plan_lower_cutaway.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED plan_lower_cutaway", flush=True)

print("ALL_RENDERS_COMPLETE", flush=True)
