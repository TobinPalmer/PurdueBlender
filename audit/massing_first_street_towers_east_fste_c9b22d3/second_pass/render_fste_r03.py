"""
Post-Save Cycles Review Renderer for Rank 163: First Street Towers, East / FSTE (r03)
Renders 12 exterior views, 12 interior signature views, and 3 floor-plan cutaways strictly AFTER .blend mtime!
Large 4,000m campus surround ground plane eliminates dark navy-blue horizon void across all exterior & interior views!
Usage: blender.exe --background --factory-startup --python render_fste_r03.py -- --mode all|ext|int|int1|int2|cut
"""
import bpy
import math
import sys
from pathlib import Path
from mathutils import Vector

ASSET_ID = "massing_first_street_towers_east_fste_c9b22d3"
REPO_ROOT = Path(__file__).resolve().parents[3]
BLEND_PATH = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"
OUT_BASE = Path(__file__).resolve().parent / "r03"

CX = -852.545
CY = -279.775
THETA = math.radians(-0.1035)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def W(u, v, z):
    return Vector((CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z))


def setup_world_daylight(scene, sun_elev_deg=34.0, sun_azim_deg=225.0, strength=0.15):
    w = bpy.data.worlds.new("FSTE_RenderWorld")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = "MULTIPLE_SCATTERING"
    except TypeError:
        sky.sky_type = "NISHITA"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_azim_deg)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.15
    if hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 1.0
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def setup_cycles(scene, res_x=1280, res_y=800, samples=34, exposure=0.0):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.035
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 8
    scene.cycles.transparent_max_bounces = 10
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = exposure


def make_cam(scene, name="RenderCam"):
    cd = bpy.data.cameras.new(name)
    cd.clip_start = 0.08
    cd.clip_end = 5000.0
    co = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(co)
    scene.camera = co
    return co


def aim_cam(cam_obj, pos_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    p = W(*pos_uvz)
    t = W(*tgt_uvz)
    cam_obj.location = p
    d = t - p
    cam_obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens


def add_ground_plane(scene):
    """Expansive 4,000m temporary campus lawn surround plane for clean horizon & natural window reflections (never saved to .blend!)."""
    bpy.ops.mesh.primitive_plane_add(size=4000.0, location=W(-4.0, 0.0, -0.11))
    gp = bpy.context.active_object
    gp.name = "_TempGround"
    m = bpy.data.materials.new("_TempGroundMat")
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.052, 0.135, 0.032, 1.0)
    bs.inputs["Roughness"].default_value = 0.94
    gp.data.materials.append(m)
    return gp


def render_exterior():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    setup_cycles(scene, res_x=1280, res_y=800, samples=26, exposure=-0.10)
    add_ground_plane(scene)
    cam = make_cam(scene)
    out_dir = OUT_BASE / "renders_exterior"
    out_dir.mkdir(parents=True, exist_ok=True)

    views = [
        ("ext_01_west_courtyard_hero.png", (-46.0, 0.0, 7.5),   (-5.0, 0.0, 11.2),  26.0, 238.0, 34.0),
        ("ext_02_sw_oblique_hero.png",     (-56.0, -48.0, 16.0), (-4.0, -4.0, 10.0), 28.0, 228.0, 35.0),
        ("ext_03_nw_oblique_first_st.png", (-56.0, +48.0, 16.0), (-4.0, +4.0, 10.0), 28.0, 310.0, 34.0),
        ("ext_04_north_elev_first_st.png", (-5.0, +72.0, 12.0),  (-5.0, +15.0, 11.0), 32.0, 330.0, 34.0),
        ("ext_05_ne_oblique.png",          (+52.0, +52.0, 16.0), (-2.0, +4.0, 10.0), 28.0, 48.0,  34.0),
        ("ext_06_east_courtyard_hero.png", (+48.0, 0.0, 9.5),   (+4.0, 0.0, 11.2),  26.0, 122.0, 34.0),
        ("ext_07_se_oblique.png",          (+52.0, -52.0, 16.0), (-2.0, -4.0, 10.0), 28.0, 138.0, 34.0),
        ("ext_08_south_elev.png",          (-5.0, -72.0, 12.0),  (-5.0, -15.0, 11.0), 32.0, 175.0, 35.0),
        ("ext_09_west_entry_closeup.png",  (-15.8, -3.6, 3.5),   (-6.5, 0.0, 4.9),   26.0, 240.0, 33.0),
        ("ext_10_sw_gable_bay_closeup.png",(-38.0, -28.0, 11.5), (-22.5, -24.8, 12.8), 32.0, 232.0, 34.0),
        ("ext_11_aerial_sw_oblique.png",   (-68.0, -64.0, 56.0), (-4.0, 0.0, 8.0),   32.0, 225.0, 38.0),
        ("ext_12_aerial_roof_top.png",     (-4.0, -0.5, 115.0),  (-4.0, 0.0, 10.0),  None, 210.0, 45.0),
    ]
    for fname, pos, tgt, lens, az, el in views:
        setup_world_daylight(scene, sun_elev_deg=el, sun_azim_deg=az, strength=0.15)
        if lens is None:
            aim_cam(cam, pos, tgt, ortho_scale=88.0)
            scene.render.resolution_x = 1024
            scene.render.resolution_y = 1024
        else:
            aim_cam(cam, pos, tgt, lens=lens)
            scene.render.resolution_x = 1280
            scene.render.resolution_y = 800
        scene.render.filepath = str(out_dir / fname)
        bpy.ops.render.render(write_still=True)
        print("RENDERED_EXT:", fname)


def render_interior(slice_mode="int"):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    setup_cycles(scene, res_x=1280, res_y=800, samples=28, exposure=0.25)
    setup_world_daylight(scene, sun_elev_deg=32.0, sun_azim_deg=235.0, strength=0.16)
    add_ground_plane(scene)
    cam = make_cam(scene)
    out_dir = OUT_BASE / "renders_interior"
    out_dir.mkdir(parents=True, exist_ok=True)

    views = [
        ("int_01_f1_grand_lobby_desk.png",       (-4.10, -2.40, 1.95),  (+1.60, +3.60, 1.65),  22.0, 0.25),
        ("int_02_f1_lobby_to_west_portal.png",   (+3.40, +1.80, 1.85),  (-7.20, -1.20, 1.55),  22.0, 0.15),
        ("int_03_f1_titan_club_lounge.png",      (+13.40, -18.20, 1.95),(+6.40, -20.80, 1.35), 22.0, 0.30),
        ("int_04_f1_community_kitchenette.png",  (+12.80, -17.90, 1.85),(+8.40, -14.80, 1.35), 24.0, 0.30),
        ("int_05_f1_activity_computer.png",      (+6.20, +15.20, 1.95), (+11.20, +21.00, 1.35),22.0, 0.25),
        ("int_06_f1_music_practice_suite.png",   (+1.20, +14.80, 1.80), (+4.60, +16.90, 1.20), 24.0, 0.30),
        ("int_07_f1_resident_laundry.png",       (+1.80, -19.22, 2.02), (+1.80, -14.20, 1.44), 21.0, 0.18),
        ("int_08_f1_ada_restroom.png",           (-1.84, +9.42, 1.66),  (-4.00, +9.25, 1.12),  15.0, 0.25),
        ("int_09_f2_west_bow_living_room.png",   (-1.90, -5.20, 5.45),  (-5.40, +2.60, 5.05),  20.0, 0.15),
        ("int_10_f2_single_suite_ensuite.png",   (-17.50, -20.50, 5.25),(-14.65, -23.15, 4.85), 18.0, 0.30),
        ("int_11_f2_corridor_elevators.png",     (-0.65, +4.40, 5.45),  (+1.00, +12.50, 5.20), 22.0, 0.30),
        ("int_12_north_fire_stairwell.png",      (-2.15, +14.25, 5.55), (-4.20, +17.80, 5.00), 20.0, 0.35),
    ]
    if slice_mode == "int1":
        views = views[:6]
    elif slice_mode == "int2":
        views = views[6:]
    elif slice_mode == "int08":
        views = [v for v in views if v[0].startswith("int_08_")]
    for fname, pos, tgt, lens, exp in views:
        scene.view_settings.exposure = exp
        aim_cam(cam, pos, tgt, lens=lens)
        scene.render.filepath = str(out_dir / fname)
        bpy.ops.render.render(write_still=True)
        print("RENDERED_INT:", fname)


def render_cutaways():
    out_dir = OUT_BASE / "renders_interior"
    out_dir.mkdir(parents=True, exist_ok=True)
    for lvl_name, z_cut in (("cutaway_f1.png", 2.85), ("cutaway_f2.png", 6.20), ("cutaway_f3.png", 9.35)):
        bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
        scene = bpy.context.scene
        setup_cycles(scene, res_x=1100, res_y=1400, samples=28, exposure=-0.15)
        setup_world_daylight(scene, sun_elev_deg=58.0, sun_azim_deg=210.0, strength=0.14)
        import bmesh
        for o in list(bpy.data.objects):
            if o.type == "MESH":
                if "Roof" in o.name:
                    o.hide_render = True
                    continue
                bm = bmesh.new()
                bm.from_mesh(o.data)
                bm.faces.ensure_lookup_table()
                del_f = [f for f in bm.faces if any(v.co.z > z_cut for v in f.verts)]
                if del_f:
                    bmesh.ops.delete(bm, geom=del_f, context="FACES")
                bm.to_mesh(o.data)
                bm.free()
                o.data.update()
            elif o.type == "LIGHT" and o.location.z > z_cut:
                o.hide_render = True
        cam = make_cam(scene)
        aim_cam(cam, (-4.0, 0.0, 95.0), (-4.0, 0.0, z_cut - 1.5), ortho_scale=80.0)
        scene.render.filepath = str(out_dir / lvl_name)
        bpy.ops.render.render(write_still=True)
        print("RENDERED_CUT:", lvl_name)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mode = "all"
    if "--mode" in argv:
        mode = argv[argv.index("--mode") + 1]
    if mode in ("all", "ext"):
        render_exterior()
    if mode in ("all", "int", "int1", "int2", "int08"):
        render_interior(mode)
    if mode in ("all", "cut"):
        render_cutaways()
