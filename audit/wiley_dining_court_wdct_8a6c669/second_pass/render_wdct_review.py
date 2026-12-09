"""
Neutral-Daylight Exterior + 100%-Native-Lit Interior Cycles Review Renderer for:
  Rank 119: Wiley Dining Court (WDCT, massing_wiley_dining_court_wdct_8a6c669)

Usage:
  blender --background --threads 2 --python audit/massing_wiley_dining_court_wdct_8a6c669/second_pass/render_wdct_review.py -- <rev_dir> <samples> <mode:exterior|interior|cutaway> [comma_view_filter]
"""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
REV_DIR = Path(args[0]) if len(args) > 0 else Path("audit/massing_wiley_dining_court_wdct_8a6c669/second_pass/revision_r01")
SAMPLES = int(args[1]) if len(args) > 1 else 24
MODE = args[2] if len(args) > 2 else "exterior"
FILTER = set(args[3].split(",")) if len(args) > 3 and args[3] else None

ASSET = Path("modular/buildings/massing_wiley_dining_court_wdct_8a6c669.blend")
bpy.ops.wm.open_mainfile(filepath=str(ASSET.resolve()))

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 8
scene.cycles.diffuse_bounces = 4
scene.cycles.glossy_bounces = 4
scene.cycles.transmission_bounces = 6
scene.cycles.transparent_max_bounces = 6
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.0

# Neutral Nishita MULTIPLE_SCATTERING Daylight World (no warm/orange bias!)
w = bpy.data.worlds.new("WDCT_Review_World")
scene.world = w
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
bg = nt.nodes.new("ShaderNodeBackground")
out = nt.nodes.new("ShaderNodeOutputWorld")
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type = "MULTIPLE_SCATTERING"
sky.sun_disc = True
sky.sun_elevation = math.radians(34.0)
sky.sun_rotation = math.radians(225.0)  # SW afternoon sun illuminating West & South + crisp shadows
sky.air_density = 1.0
sky.ozone_density = 1.0
bg.inputs["Strength"].default_value = 0.16 if MODE == "exterior" else 0.12
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

# Add neutral campus ground plane ONLY for exterior views (never saved back to .blend!)
if MODE == "exterior":
    bpy.ops.mesh.primitive_plane_add(size=400.0, location=(0.0, 0.0, -0.015))
    gp = bpy.context.active_object
    gm = bpy.data.materials.new("Temp_Ground")
    gm.use_nodes = True
    bs = gm.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.24, 0.27, 0.21, 1.0)
    bs.inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gm)

cam_data = bpy.data.cameras.new("Review_Cam")
cam_obj = bpy.data.objects.new("Review_Cam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj


def point_cam(pos, target, lens=32.0, ortho_scale=None):
    cam_obj.location = Vector(pos)
    direction = Vector(target) - Vector(pos)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"
        cam_data.lens = lens


def render_view(out_path, pos, target, res=(1200, 800), lens=32.0, ortho_scale=None, sun_rot_deg=None):
    if sun_rot_deg is not None:
        sky.sun_rotation = math.radians(sun_rot_deg)
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    point_cam(pos, target, lens=lens, ortho_scale=ortho_scale)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out_path.resolve())
    bpy.ops.render.render(write_still=True)


if MODE == "exterior":
    rdir = REV_DIR / "renders"
    views = [
        ("ext_01_west_front",       (-78.0,   0.0,  3.2), (-36.0,   0.0,  4.2), (1200, 800), 42.0, None, 250.0),
        ("ext_02_nw_oblique",       (-68.0,  42.0,  5.5), (-18.0,   8.0,  4.2), (1200, 800), 34.0, None, 315.0),
        ("ext_03_north_gable",      (-9.72,  58.0,  3.2), (-9.72,  20.0,  4.5), (1200, 800), 34.0, None, 355.0),
        ("ext_04_ne_oblique",       ( 62.0,  50.0,  7.5), (  8.0,   6.0,  3.8), (1200, 800), 32.0, None,  45.0),
        ("ext_05_east_dock",        ( 68.0,   1.0,  3.5), ( 34.0,  -1.0,  3.0), (1200, 800), 36.0, None,  95.0),
        ("ext_06_se_oblique",       ( 64.0, -48.0,  7.5), ( 12.0,  -8.0,  3.5), (1200, 800), 32.0, None, 135.0),
        ("ext_07_south_gable",      (-9.72, -58.0,  3.2), (-9.72, -18.0,  4.5), (1200, 800), 34.0, None, 195.0),
        ("ext_08_sw_oblique",       (-68.0, -42.0,  5.5), (-18.0,  -8.0,  4.2), (1200, 800), 34.0, None, 225.0),
        ("ext_09_aerial_sw",        (-66.0, -56.0, 38.0), ( -2.0,   1.0,  3.5), (1200, 800), 34.0, None, 225.0),
        ("ext_10_roof_ortho",       (  0.0,   1.0, 85.0), (  0.0,   1.0,  0.0), (1200, 900), 35.0, 92.0, 225.0),
        ("ext_11_west_entry_close", (-56.0,  -4.5,  2.6), (-38.5,   2.0,  4.4), (1200, 800), 36.0, None, 250.0),
        ("ext_12_north_arch_close", (-9.72,  39.0,  2.8), (-9.72,  21.0,  4.2), (1200, 800), 30.0, None, 355.0),
        ("ext_13_sw_corner_hedge",  (-52.0, -24.0,  6.2), (-32.0,  -8.0,  5.2), (1200, 800), 28.0, None, 225.0),
        ("ext_14_east_dock_patio",  ( 52.0, -24.0,  3.8), ( 28.0,  -8.0,  2.8), (1200, 800), 30.0, None, 125.0),
    ]
    for name, pos, tgt, res, lens, osc, srot in views:
        if FILTER and name not in FILTER:
            continue
        render_view(rdir / f"{name}.png", pos, tgt, res=res, lens=lens, ortho_scale=osc, sun_rot_deg=srot)
        print("RENDERED EXT:", name)

elif MODE == "interior":
    # 100% NATIVE INTERIOR ILLUMINATION ONLY — zero added render lights! Standard neutral AgX 0.0 exposure!
    idir = REV_DIR / "renders_interior"
    scene.view_settings.exposure = 0.0
    views = [
        ("int_01_west_lobby",             (-37.8,  -3.2, 1.85), (-27.0,   0.0, 1.95), (1080, 720), 24.0, 250.0),
        ("int_02_north_dining_hall",      (-9.72,  11.8, 1.85), (-9.72,  24.0, 2.80), (1080, 720), 22.0, 355.0),
        ("int_03_marketplace_promenade",  (-22.8,   4.8, 1.85), (-13.5,  -1.5, 1.65), (1080, 720), 24.0, 250.0),
        ("int_04_north_hall_clerestory",  (-19.5,  19.0, 2.15), ( -1.5,  10.5, 2.40), (1080, 720), 22.0, 355.0),
        ("int_05_churrascaria_salad",     ( -7.8,  -3.6, 1.85), ( -1.5,   2.4, 1.65), (1080, 720), 24.0, 195.0),
        ("int_06_delectables_classics",   (-19.2,  -9.8, 1.85), ( -8.5,  -5.0, 1.65), (1080, 720), 24.0, 195.0),
        ("int_07_south_dining_booths",    ( -4.2, -18.0, 1.90), (  7.5, -13.0, 1.75), (1080, 720), 24.0, 195.0),
        ("int_08_nw_restroom",            (-28.4,  13.2, 1.65), (-32.4,  16.2, 1.30), (1080, 720), 22.0, 315.0),
        ("int_09_production_kitchen",     ( 11.2,  -5.5, 2.05), ( 22.0,   4.2, 1.55), (1080, 720), 24.0, 135.0),
        ("int_10_dishroom_and_office",    ( 20.0, -13.8, 1.65), ( 22.8,  -8.0, 1.45), (1080, 720), 22.0, 135.0),
        ("int_11_receiving_dry_storage",  ( 24.8,   0.0, 2.05), ( 33.5,   8.0, 1.50), (1080, 720), 24.0,  95.0),
        ("int_12_nw_restroom_stalls",     (-31.8,  15.8, 1.65), (-25.2,  14.8, 1.30), (1080, 720), 21.0, 315.0),
        ("int_13_dishroom_machine",       ( 16.8, -14.8, 1.85), ( 11.4,  -6.8, 1.35), (1080, 720), 22.0, 135.0),
        ("int_14_walkin_cooler_interior", ( 14.0,   8.2, 1.70), ( 14.0,  14.8, 1.45), (1080, 720), 22.0,  95.0),
        ("int_15_north_corner_eave",      (-20.0,  16.5, 2.30), (-26.5,  20.0, 4.30), (1080, 720), 22.0, 355.0),
        ("int_16_south_corner_eave",      ( -1.5, -14.5, 1.80), (  4.0, -19.0, 2.60), (1080, 720), 22.0, 195.0),
    ]
    for name, pos, tgt, res, lens, srot in views:
        if FILTER and name not in FILTER:
            continue
        render_view(idir / f"{name}.png", pos, tgt, res=res, lens=lens, sun_rot_deg=srot)
        print("RENDERED INT:", name)

elif MODE == "cutaway":
    # Bisected Orthographic Full-Footprint Floor-Plan Cutaway (hide roofs/ceilings + bisect walls at Z = 3.2 m in memory only!)
    import bmesh
    idir = REV_DIR / "renders_interior"
    scene.view_settings.exposure = 0.35
    bg.inputs["Strength"].default_value = 0.08
    for ob in list(bpy.data.objects):
        if ob.type == "MESH" and any(k in ob.name for k in ("Ext_ShingleRoof", "Ext_FlatRoof", "Ext_HVAC", "Int_VaultedCeiling", "Int_Ceilings", "Int_Fixtures")):
            ob.hide_render = True
        elif ob.type == "MESH" and any(k in ob.name for k in ("Walls", "Limestone", "Frames", "Glass", "Columns", "Signage")):
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0.0, 0.0, 3.15), plane_no=(0.0, 0.0, 1.0), clear_outer=True)
            bm.to_mesh(ob.data)
            bm.free()
    render_view(idir / "cutaway_floor_plan.png", (0.0, 1.0, 65.0), (0.0, 1.0, 0.2), res=(1400, 900), ortho_scale=88.0, sun_rot_deg=225.0)
    print("RENDERED CUTAWAY: cutaway_floor_plan")
