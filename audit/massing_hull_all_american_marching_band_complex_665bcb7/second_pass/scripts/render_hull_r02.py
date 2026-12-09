"""Post-save Cycles review renderer for Rank 181 Hull AAMB Complex (r02: 12 ext + 11 int + 2 plan/cutaway = 25 views)."""
from __future__ import annotations
import math, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
from hull_common import ASSET_ID, ROOT_DIR, W

BLEND_PATH = ROOT_DIR / "modular" / "buildings" / f"{ASSET_ID}.blend"
OUT_BASE = SCRIPTS_DIR.parent / "r02"


def setup_cycles(scene, res_x=1280, res_y=800, samples=28, exposure=-0.10):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.032
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = exposure


def setup_sky(scene, elev_deg=36.0, azim_deg=225.0, strength=0.15):
    w = scene.world or bpy.data.worlds.new("RenderWorld")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(elev_deg)
    sky.sun_rotation = math.radians(azim_deg)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.15
    if hasattr(sky, "dust_density"):
        sky.dust_density = 1.05
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_site_ground(scene):
    """Expansive 4,000m temporary render ground + Hull Field dark turf apron (strictly render-only!)."""
    # 4,000m lawn horizon ground plane at Z = -0.025 (zero navy horizon void!)
    bpy.ops.mesh.primitive_plane_add(size=4000.0, location=(0.0, 0.0, -0.025))
    gnd = bpy.context.active_object
    mg = bpy.data.materials.new("Temp_Render_Lawn")
    mg.use_nodes = True
    mg.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.24, 0.08, 1.0)
    mg.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(mg)
    # Concrete apron wrapping Hull footprint (Z = -0.012)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=W(-3.0, +2.0, -0.012))
    ap = bpy.context.active_object
    ap.scale = (26.0, 32.0, 1.0)
    ma = bpy.data.materials.new("Temp_Render_Concrete")
    ma.use_nodes = True
    ma.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.48, 0.47, 0.44, 1.0)
    ma.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.88
    ap.data.materials.append(ma)
    # Dark asphalt/turf Hull Field immediately West of building (u = -48..-11)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=W(-30.0, +0.0, -0.008))
    hf = bpy.context.active_object
    hf.scale = (38.0, 56.0, 1.0)
    mh = bpy.data.materials.new("Temp_Render_HullTurf")
    mh.use_nodes = True
    mh.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.06, 0.065, 0.072, 1.0)
    mh.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
    hf.data.materials.append(mh)


def make_cam(scene):
    cd = bpy.data.cameras.new("RenderCam")
    cd.clip_start = 0.05
    cd.clip_end = 5000.0
    co = bpy.data.objects.new("RenderCam", cd)
    scene.collection.objects.link(co)
    scene.camera = co
    return co


def aim_cam(cam, pos_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    p = Vector(W(*pos_uvz))
    t = Vector(W(*tgt_uvz))
    cam.location = p
    cam.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lens


def render_exterior():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    setup_cycles(scene, res_x=1280, res_y=800, samples=28, exposure=-0.12)
    add_site_ground(scene)
    cam = make_cam(scene)
    out = OUT_BASE / "renders_exterior"
    out.mkdir(parents=True, exist_ok=True)
    views = [
        ("ext_01_sw_hero_photo_match.png",   (-23.5, -24.5, 2.6),  (0.0, +0.5, 3.3),  34.0, 34.0, 215.0),
        ("ext_02_south_hero_medallion.png",  (-1.0,  -25.0, 2.8),  (-0.3, -8.0, 3.6), 34.0, 34.0, 215.0),
        ("ext_03_se_oblique.png",            (+21.0, -23.0, 3.2),  (+0.5, +0.5, 3.2), 32.0, 36.0, 140.0),
        ("ext_04_west_hull_field_elev.png",  (-27.0, +1.0,  2.6),  (-6.5, +1.0, 3.4), 30.0, 36.0, 250.0),
        ("ext_05_nw_oblique_connector.png",  (-21.5, +21.5, 3.0),  (-2.0, +3.5, 3.2), 30.0, 38.0, 290.0),
        ("ext_06_north_trec_connector.png",  (-1.0,  +28.0, 3.5),  (0.0,  +9.0, 3.2), 32.0, 42.0, 325.0),
        ("ext_07_ne_oblique.png",            (+22.0, +21.5, 3.2),  (+1.0, +3.0, 3.0), 30.0, 38.0, 65.0),
        ("ext_08_east_parking_elev.png",     (+26.5, +1.0,  2.6),  (+6.5, +1.0, 3.0), 30.0, 38.0, 115.0),
        ("ext_09_west_entry_closeup.png",    (-15.5, -8.5,  2.1),  (-6.5, -3.5, 2.5), 34.0, 34.0, 235.0),
        ("ext_10_south_medallion_closeup.png",(-1.2, -16.5, 3.4),  (-0.4, -8.0, 4.4), 40.0, 34.0, 210.0),
        ("ext_11_aerial_sw_oblique.png",     (-26.0, -24.0, 19.5), (0.0,  +1.5, 2.8), 32.0, 42.0, 220.0),
        ("ext_12_aerial_roof_top.png",       (-0.5,  +2.0,  36.0), (0.0,  +2.0, 3.0), 35.0, 52.0, 215.0),
    ]
    for fn, pos, tgt, lens, elev, azim in views:
        setup_sky(scene, elev_deg=elev, azim_deg=azim, strength=0.15)
        aim_cam(cam, pos, tgt, lens=lens)
        scene.render.filepath = str(out / fn)
        bpy.ops.render.render(write_still=True)
        print("RENDERED_EXT:", fn)


def render_interior(slice_mode="int"):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    setup_cycles(scene, res_x=1280, res_y=800, samples=28, exposure=0.25)
    setup_sky(scene, elev_deg=42.0, azim_deg=220.0, strength=0.14)
    add_site_ground(scene)
    cam = make_cam(scene)
    out = OUT_BASE / "renders_interior"
    out.mkdir(parents=True, exist_ok=True)
    views = [
        ("int_01_highbay_hero_big_drum.png",   (-4.15, -4.05, 2.42), (-1.15, +1.50, 1.55), 18.0, 0.25),
        ("int_02_highbay_north_to_south.png",  (-4.20, +6.60, 2.25), (-1.20, -3.50, 1.50), 18.0, 0.25),
        ("int_03_highbay_drum_closeup.png",    (-4.15, +0.25, 1.55), (-1.10, +0.90, 1.38), 24.0, 0.20),
        ("int_04_highbay_brass_percussion.png",(-1.20, -2.20, 1.85), (-5.50, +3.60, 1.35), 20.0, 0.25),
        ("int_05_highbay_cart_overhead.png",   (-1.55, -3.95, 1.88), (-5.40, -1.65, 1.42), 19.0, 0.25),
        ("int_06_directors_field_office.png",  (+1.40, -5.05, 1.72), (-2.40, -6.75, 1.18), 18.0, 0.25),
        ("int_07_uniform_shako_room.png",      (+4.62, -2.78, 1.72), (+4.62, -7.20, 1.38), 18.0, 0.28),
        ("int_08_band_locker_room.png",        (+2.35, -0.45, 1.70), (+5.40, +0.05, 1.25), 18.0, 0.25),
        ("int_09_ada_restroom_south.png",      (+2.24, +3.18, 1.64), (+5.30, +3.20, 1.14), 15.0, 0.25),
        ("int_10_trec_transfer_vestibule.png", (-5.05, +8.45, 1.78), (-1.10, +11.60, 1.45), 18.0, 0.25),
        ("int_11_mep_mechanical_closet.png",   (+2.50, +11.65, 1.72),(+4.20, +9.60, 1.28), 18.0, 0.28),
    ]
    if slice_mode == "int1":
        views = views[:6]
    elif slice_mode == "int2":
        views = views[6:]
    for fn, pos, tgt, lens, exp in views:
        scene.view_settings.exposure = exp
        aim_cam(cam, pos, tgt, lens=lens)
        scene.render.filepath = str(out / fn)
        bpy.ops.render.render(write_still=True)
        print("RENDERED_INT:", fn)


def render_cutaways():
    out = OUT_BASE / "renders_interior"
    out.mkdir(parents=True, exist_ok=True)
    for fn, z_cut, pos, tgt, ortho in (
        ("plan_01_f1_cutaway_top.png",    2.65, (0.0, +2.0, 32.0),  (0.0, +2.0, 1.0),  26.0),
        ("plan_02_f1_cutaway_iso.png",    2.85, (-18.0, -18.0, 16.0),(0.0, +2.0, 1.2), None),
    ):
        bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
        scene = bpy.context.scene
        setup_cycles(scene, res_x=1200, res_y=1200 if ortho else 860, samples=28, exposure=-0.05)
        setup_sky(scene, elev_deg=56.0, azim_deg=215.0, strength=0.14)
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
        aim_cam(cam, pos, tgt, lens=32.0, ortho_scale=ortho)
        scene.render.filepath = str(out / fn)
        bpy.ops.render.render(write_still=True)
        print("RENDERED_CUT:", fn)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mode = argv[argv.index("--mode") + 1] if "--mode" in argv else "all"
    if mode in ("all", "ext"):
        render_exterior()
    if mode in ("all", "int", "int1", "int2"):
        render_interior(mode)
    if mode in ("all", "cut"):
        render_cutaways()
