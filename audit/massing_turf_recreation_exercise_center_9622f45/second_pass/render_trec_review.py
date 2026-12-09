"""
Neutral-Daylight Exterior + 100%-Native-Lit Interior Cycles Review Renderer for:
  Rank 167: Turf Recreation Exercise Center (TREC)
  Asset ID: massing_turf_recreation_exercise_center_9622f45

Usage:
  blender --background --threads 4 --python audit/massing_turf_recreation_exercise_center_9622f45/second_pass/render_trec_review.py -- <rev_dir> <samples> <mode:exterior|interior|cutaway> [comma_filter]
"""
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "massing_turf_recreation_exercise_center_9622f45"
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
REV_DIR = Path(args[0]) if len(args) > 0 else Path(f"audit/{ASSET_ID}/second_pass/r01")
SAMPLES = int(args[1]) if len(args) > 1 else 24
MODE = args[2] if len(args) > 2 else "exterior"
FILTER = set(args[3].split(",")) if len(args) > 3 and args[3] else None

CX_W, CY_W = -898.7814, 122.5062
YAW_RAD = math.radians(-1.44609)
COS_Y, SIN_Y = math.cos(YAW_RAD), math.sin(YAW_RAD)


def tw(u, v, z):
    return (CX_W + u * COS_Y - v * SIN_Y, CY_W + u * SIN_Y + v * COS_Y, z)


ASSET = Path(f"modular/buildings/{ASSET_ID}.blend")
bpy.ops.wm.open_mainfile(filepath=str(ASSET.resolve()))

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.03
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.cycles.diffuse_bounces = 3
scene.cycles.glossy_bounces = 3
scene.cycles.transmission_bounces = 4
scene.cycles.transparent_max_bounces = 6
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.0

w = bpy.data.worlds.new("TREC_Review_World")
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
sky.sun_rotation = math.radians(135.0)
sky.air_density = 1.0
sky.ozone_density = 1.0
bg.inputs["Strength"].default_value = 0.055 if MODE == "exterior" else 0.045
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

if MODE in ("exterior", "interior"):
    bpy.ops.mesh.primitive_plane_add(size=4000.0, location=(CX_W, CY_W, -0.02))
    gp = bpy.context.active_object
    gm = bpy.data.materials.new("Temp_Ground")
    gm.use_nodes = True
    bs = gm.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.085, 0.135, 0.055, 1.0)
    bs.inputs["Roughness"].default_value = 0.94
    gp.data.materials.append(gm)

cam_data = bpy.data.cameras.new("Review_Cam")
cam_data.clip_start = 0.08
cam_data.clip_end = 800.0
cam_obj = bpy.data.objects.new("Review_Cam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj


def point_cam(pos_w, tgt_w, lens=32.0, ortho_scale=None):
    cam_obj.location = Vector(pos_w)
    direction = Vector(tgt_w) - Vector(pos_w)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"
        cam_data.lens = lens


def render_view(out_path, pos_uv, tgt_uv, res=(1200, 800), lens=32.0, ortho_scale=None, sun_rot_deg=None):
    if sun_rot_deg is not None:
        sky.sun_rotation = math.radians(sun_rot_deg)
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    point_cam(tw(*pos_uv), tw(*tgt_uv), lens=lens, ortho_scale=ortho_scale)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out_path.resolve())
    bpy.ops.render.render(write_still=True)


if MODE == "exterior":
    rdir = REV_DIR / "renders_exterior"
    views = [
        ("ext_01_ne_entry_hero",      ( 42.0,  58.0,  3.6), ( 14.0,  30.0,  4.8), (1200, 800), 32.0, None,  55.0),
        ("ext_02_ne_canopy_close",    ( 33.5,  46.5,  2.2), ( 18.5,  34.5,  3.8), (1200, 800), 28.0, None,  50.0),
        ("ext_03_north_gable_elev",   (  0.0,  86.0,  5.5), (  0.0,  36.8,  6.5), (1200, 800), 36.0, None, 330.0),
        ("ext_04_north_niches_close", (  2.0,  52.0,  2.2), ( -1.0,  36.0,  2.4), (1200, 800), 28.0, None, 340.0),
        ("ext_05_east_elevation",     ( 92.0,   0.0,  5.5), ( 21.5,   0.0,  6.5), (1200, 800), 34.0, None, 115.0),
        ("ext_06_se_oblique",         ( 64.0, -64.0,  6.0), (  4.0, -14.0,  6.0), (1200, 800), 32.0, None, 145.0),
        ("ext_07_south_gable_elev",   (  0.0, -86.0,  5.5), (  0.0, -36.8,  6.5), (1200, 800), 36.0, None, 195.0),
        ("ext_08_sw_oblique",         (-64.0, -64.0,  6.0), ( -4.0, -14.0,  6.0), (1200, 800), 32.0, None, 225.0),
        ("ext_09_west_elevation",     (-92.0,   0.0,  5.5), (-21.5,   0.0,  6.5), (1200, 800), 34.0, None, 255.0),
        ("ext_10_nw_service_close",   (-46.0,  48.0,  3.5), (-21.5,  18.0,  4.2), (1200, 800), 30.0, None, 295.0),
        ("ext_11_aerial_ne",          ( 74.0,  76.0, 52.0), (  0.0,   0.0,  5.0), (1200, 800), 34.0, None,  70.0),
        ("ext_12_roof_ortho",         (  0.0,   0.0,150.0), (  0.0,   0.0,  0.0), ( 900,1300), 35.0, 92.0, 125.0),
    ]
    for name, pos, tgt, res, lens, osc, srot in views:
        if FILTER and name not in FILTER:
            continue
        render_view(rdir / f"{name}.png", pos, tgt, res=res, lens=lens, ortho_scale=osc, sun_rot_deg=srot)
        print("RENDERED EXT:", name)

elif MODE == "interior":
    idir = REV_DIR / "renders_interior"
    scene.view_settings.exposure = 0.0
    views = [
        ("int_01_turf_hero_from_ne",      ( 16.5,  19.5,  2.40), (-10.0, -28.0,  3.20), (1200, 800), 21.0,  60.0),
        ("int_02_turf_mezz_overlook",     (  8.0,  25.2,  5.95), ( -2.0, -18.0,  2.20), (1200, 800), 20.0, 120.0),
        ("int_03_turf_south_scoreboard",  (-14.0,  -4.0,  2.20), (  2.0, -35.8,  4.50), (1200, 800), 22.0, 180.0),
        ("int_04_turf_north_glass_wall",  ( -8.0, -18.0,  2.40), (  6.0,  24.0,  4.80), (1200, 800), 21.0,  60.0),
        ("int_05_turf_sideline_bleachers",( 18.8, -24.0,  2.00), ( 13.0,  12.0,  2.60), (1200, 800), 22.0, 110.0),
        ("int_06_lobby_checkin_desk",     ( 19.6,  34.6,  1.85), ( 13.0,  26.5,  1.65), (1200, 800), 20.0,  55.0),
        ("int_07_lobby_stair_and_turf",   ( 11.8,  26.8,  1.85), ( 18.5,  33.5,  3.40), (1200, 800), 20.0,  55.0),
        ("int_08_control_office",         ( 13.6,  32.2,  1.70), ( 10.6,  35.4,  1.45), (1200, 800), 20.0,  45.0),
        ("int_09_locker_room_suite",      (  7.8,  26.5,  1.75), (  1.5,  34.2,  1.45), (1200, 800), 20.0, 120.0),
        ("int_10_restroom_vanity_stalls", ( -1.5,  26.6,  1.70), ( -8.8,  33.8,  1.35), (1200, 800), 20.0, 120.0),
        ("int_11_nw_equipment_mech",      (-13.4,  25.8,  1.95), (-19.5,  33.5,  1.80), (1200, 800), 20.0, 260.0),
        ("int_12_l2_mezzanine_gallery",   ( 19.2,  34.4,  6.00), (  4.0,  25.8,  5.50), (1200, 800), 20.0,  55.0),
    ]
    for name, pos, tgt, res, lens, srot in views:
        if FILTER and name not in FILTER:
            continue
        render_view(idir / f"{name}.png", pos, tgt, res=res, lens=lens, sun_rot_deg=srot)
        print("RENDERED INT:", name)

elif MODE == "cutaway":
    idir = REV_DIR / "renders_interior"
    scene.view_settings.exposure = 0.25
    bg.inputs["Strength"].default_value = 0.08
    for cname, z_cut, hide_keys in (
        ("plan_l2_cutaway", 7.80, ("Ext_Roof", "Ext_RoofTrim", "Int_RoofLiner", "Int_Trusses", "Int_Purlins")),
        ("plan_l1_cutaway", 3.45, ("Ext_Roof", "Ext_RoofTrim", "Int_RoofLiner", "Int_Trusses", "Int_Purlins", "Int_Ceilings", "Int_L2")),
    ):
        if FILTER and cname not in FILTER:
            continue
        for ob in list(bpy.data.objects):
            if ob.type == "MESH" and any(k in ob.name for k in hide_keys):
                ob.hide_render = True
            elif ob.type == "MESH":
                bm = bmesh.new()
                bm.from_mesh(ob.data)
                geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
                bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0), clear_outer=True)
                bm.to_mesh(ob.data)
                bm.free()
        render_view(idir / f"{cname}.png", (0.0, 0.0, 145.0), (0.0, 0.0, 0.2), res=(900, 1300), ortho_scale=84.0, sun_rot_deg=125.0)
        print("RENDERED CUTAWAY:", cname)
