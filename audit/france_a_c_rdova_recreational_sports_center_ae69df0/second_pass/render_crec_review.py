"""
Neutral-Daylight Exterior + 100%-Native-Lit Interior Cycles Review Renderer for:
  Rank 135: France A. Córdova Recreational Sports Center (CoRec / CREC)
  Asset ID: massing_france_a_c_rdova_recreational_sports_center_ae69df0

Usage:
  blender --background --threads 2 --python audit/massing_france_a_c_rdova_recreational_sports_center_ae69df0/second_pass/render_crec_review.py -- <rev_dir> <samples> <mode:exterior|interior|cutaway> [comma_filter]
"""
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "massing_france_a_c_rdova_recreational_sports_center_ae69df0"
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
REV_DIR = Path(args[0]) if len(args) > 0 else Path(f"audit/{ASSET_ID}/second_pass/revision_r01")
SAMPLES = int(args[1]) if len(args) > 1 else 20
MODE = args[2] if len(args) > 2 else "exterior"
FILTER = set(args[3].split(",")) if len(args) > 3 and args[3] else None

CX_W, CY_W = -740.0, 113.0
YAW_RAD = math.radians(-1.5274)
COS_Y, SIN_Y = math.cos(YAW_RAD), math.sin(YAW_RAD)


def tw(u, v, z):
    return (CX_W + u * COS_Y - v * SIN_Y, CY_W + u * SIN_Y + v * COS_Y, z)


ASSET = Path(f"modular/buildings/{ASSET_ID}.blend")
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

w = bpy.data.worlds.new("CREC_Review_World")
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
bg.inputs["Strength"].default_value = 0.16 if MODE == "exterior" else 0.12
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

if MODE == "exterior":
    bpy.ops.mesh.primitive_plane_add(size=600.0, location=(CX_W, CY_W, -0.02))
    gp = bpy.context.active_object
    gm = bpy.data.materials.new("Temp_Ground")
    gm.use_nodes = True
    bs = gm.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.24, 0.27, 0.21, 1.0)
    bs.inputs["Roughness"].default_value = 0.92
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
    rdir = REV_DIR / "renders"
    views = [
        ("ext_01_east_atrium_hero",    (  92.0,   14.0,  4.2), ( 35.0,  20.0,  8.0), (1200, 800), 34.0, None, 115.0),
        ("ext_02_se_oblique_jischke",  ( 104.0,  -44.0,  6.5), ( 22.0,  -2.0,  7.5), (1200, 800), 32.0, None, 135.0),
        ("ext_03_se_3rd_mural_corner", (  68.0, -128.0,  4.5), ( 18.0, -72.0,  5.5), (1200, 800), 34.0, None, 150.0),
        ("ext_04_south_3rd_elevation", (   6.0, -148.0,  4.0), (  6.0, -88.0,  5.5), (1200, 800), 36.0, None, 185.0),
        ("ext_05_sw_3rd_overhang",     ( -66.0, -125.0,  5.0), (-22.0, -64.0,  7.0), (1200, 800), 34.0, None, 225.0),
        ("ext_06_west_roundabout",     ( -96.0,   20.0,  4.2), (-42.0,  30.0,  7.5), (1200, 800), 32.0, None, 260.0),
        ("ext_07_nw_oblique_angled",   (-108.0,   92.0,  6.0), (-36.0,  50.0,  6.8), (1200, 800), 34.0, None, 300.0),
        ("ext_08_north_gym_elevation", (   0.0,  168.0,  6.0), (  0.0,  90.0,  6.5), (1200, 800), 34.0, None, 345.0),
        ("ext_09_ne_oblique_jischke",  ( 104.0,  148.0,  7.5), ( 18.0,  68.0,  7.0), (1200, 800), 32.0, None,  45.0),
        ("ext_10_aerial_se",           ( 125.0, -120.0, 82.0), (  0.0,   5.0,  6.0), (1200, 800), 32.0, None, 135.0),
        ("ext_11_aerial_nw",           (-125.0,  135.0, 82.0), (  0.0,   5.0,  6.0), (1200, 800), 32.0, None, 315.0),
        ("ext_12_roof_ortho",          (  -2.0,    0.0,220.0), ( -2.0,   0.0,  0.0), (1000,1400), 35.0,215.0, 135.0),
        # Exact Verifier-3 exterior close-up probes (r02 verification parity!)
        ("ext_p01_east_canopy_pinnacle_close", ( 64.0,  14.0,  3.2), ( 34.0,  22.0,  6.2), (1080, 720), 28.0, None, 115.0),
        ("ext_p02_north_tower_seam_close",     (-26.0, 124.0,  5.5), (-26.0,  94.0,  6.0), (1080, 720), 30.0, None, 345.0),
        ("ext_p03_se_mural_and_stair_link",    ( 48.0,-102.0,  3.8), ( 26.0, -78.0,  5.0), (1080, 720), 28.0, None, 150.0),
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
        ("int_01_east_atrium_pinnacle",   ( 36.5,  12.0,  2.20), ( 28.0,  28.0,  6.20), (1080, 720), 21.0, 115.0),
        ("int_02_atrium_concourse_desk",  ( 24.0,  16.5,  2.00), (  4.0,  23.5,  2.40), (1080, 720), 22.0, 115.0),
        ("int_03_bistro_west_atrium",     ( -2.0,  16.5,  2.00), (-22.0,  24.5,  2.50), (1080, 720), 22.0, 260.0),
        ("int_04_elevated_track_view",    (-26.0,  11.0,  9.90), ( 26.0,  26.0,  9.50), (1080, 720), 21.0, 115.0),
        ("int_05_gold_black_gyms",        (-32.0,  47.0,  2.40), ( 18.0,  76.0,  2.80), (1080, 720), 22.0,  45.0),
        ("int_06_se_strength_l1",         ( 24.5,   4.0,  1.90), ( 35.5, -24.0,  1.70), (1080, 720), 22.0, 135.0),
        ("int_07_se_cardio_l2_view",      ( 25.0,   4.0,  6.40), ( 36.5, -22.0,  6.10), (1080, 720), 22.0, 135.0),
        ("int_08_feature_gym_l1",         ( -3.0,   3.0,  2.20), ( 12.0, -32.0,  2.40), (1080, 720), 22.0, 135.0),
        ("int_09_upper_gym_l3",           (-28.0,   2.0, 11.20), ( 14.0, -34.0, 11.40), (1080, 720), 22.0, 135.0),
        ("int_10_locker_restroom_suite",  ( 24.0, -58.5,  1.75), ( 35.5, -74.0,  1.45), (1080, 720), 21.0, 150.0),
        ("int_11_south_wellness_l1",      ( -8.5, -90.5,  1.85), (  8.0, -82.5,  1.75), (1080, 720), 22.0, 185.0),
        ("int_12_south_admin_l2",         ( -6.0, -91.0,  7.05), ( 14.0, -86.0,  6.65), (1080, 720), 22.0, 185.0),
        ("int_13_restroom_vanity_stalls", ( 32.5, -63.0,  1.68), ( 36.2, -74.5,  1.25), (1080, 720), 20.0, 150.0),
        ("int_14_squash_turf_zone",       ( -3.0, -75.5,  1.85), ( 11.0, -59.5,  1.50), (1080, 720), 21.0, 185.0),
        # Exact Verifier-3 interior probes (r02 verification parity!)
        ("int_p01_l1_mac_soccer_court",   (-29.0, -40.0,  2.20), (-16.0, -10.0,  2.00), (1080, 720), 21.0, 220.0),
        ("int_p02_l1_squash_courts",      (-25.0, -75.5,  1.80), (-11.0, -61.0,  1.60), (1080, 720), 21.0, 185.0),
        ("int_p03_l2_spin_cycling_studio",( 13.0, -74.5,  7.00), (-15.0, -63.0,  6.40), (1080, 720), 21.0, 185.0),
        ("int_p04_l2_groupx_studio",      ( 25.5, -74.5,  7.00), ( 29.0, -48.0,  6.50), (1080, 720), 21.0, 150.0),
        ("int_p05_l1_equipment_checkout", ( 24.0, -53.5,  1.80), ( 27.5, -42.5,  1.50), (1080, 720), 21.0, 150.0),
        ("int_p06_atrium_stair_and_l2",   (-14.0,  18.5,  2.20), (  2.0,  11.0,  3.40), (1080, 720), 21.0, 115.0),
    ]
    for name, pos, tgt, res, lens, srot in views:
        if FILTER and name not in FILTER:
            continue
        render_view(idir / f"{name}.png", pos, tgt, res=res, lens=lens, sun_rot_deg=srot)
        print("RENDERED INT:", name)

elif MODE == "cutaway":
    idir = REV_DIR / "renders_interior"
    # Render L3 (12.6m), L2 (8.1m), L1 (3.6m) top-down cutaways descending cleanly in one pass!
    scene.view_settings.exposure = 0.25
    bg.inputs["Strength"].default_value = 0.08
    for cname, z_cut, hide_keys in (
        ("plan_l3_cutaway", 12.50, ("Ext_FlatRoof", "Ext_HVAC", "Int_Ceilings")),
        ("plan_l2_cutaway",  8.10, ("Ext_FlatRoof", "Ext_HVAC", "Int_Ceilings", "Int_Track")),
        ("plan_l1_cutaway",  3.60, ("Ext_FlatRoof", "Ext_HVAC", "Int_Ceilings", "Int_Track")),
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
        render_view(idir / f"{cname}.png", (-2.0, 0.0, 210.0), (-2.0, 0.0, 0.2), res=(1000, 1400), ortho_scale=210.0, sun_rot_deg=135.0)
        print("RENDERED CUTAWAY:", cname)
