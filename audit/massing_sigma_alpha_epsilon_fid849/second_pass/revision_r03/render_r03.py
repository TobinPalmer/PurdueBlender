"""Targeted + Hero Verification Render Harness for R186 Sigma Alpha Epsilon revision_r03."""
import bpy
import bmesh
import math
import os
import time
from mathutils import Vector

BLEND_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_sigma_alpha_epsilon_fid849.blend"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r03/renders"
os.makedirs(OUT_DIR, exist_ok=True)

WORLD_RING = [
    (984.009338, 51.890934), (992.928589, 49.239552), (999.143616, 66.971291),
    (1004.175171, 65.587143), (1010.974548, 89.270668), (1014.176453, 88.348282),
    (1016.363525, 94.754707), (1000.468445, 99.252113), (998.396423, 93.188911),
    (991.763672, 94.919724), (989.804932, 88.283875), (992.320740, 87.591805),
    (991.399231, 84.617233), (996.773682, 83.003418), (994.586060, 76.368088),
    (992.070496, 77.174591),
]
OX, OY = WORLD_RING[0]
_dxv, _dyv = WORLD_RING[15][0] - OX, WORLD_RING[15][1] - OY
THETA_V = math.atan2(_dyv, _dxv)
THETA_U = THETA_V - math.pi * 0.5
CU, SU = math.cos(THETA_U), math.sin(THETA_U)


def uv_to_world(u, v, z=0.0):
    return Vector((OX + u * CU - v * SU, OY + u * SU + v * CU, z))


def setup_scene(scene, samples=48, res_x=1280, res_y=800, exposure=-0.2):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("RevWorldSAER03")
    scene.world = world
    wn = world.node_tree.nodes
    wl = world.node_tree.links
    wn.clear()
    w_out = wn.new("ShaderNodeOutputWorld")
    w_bg = wn.new("ShaderNodeBackground")
    w_sky = wn.new("ShaderNodeTexSky")
    w_sky.sky_type = "MULTIPLE_SCATTERING"
    w_sky.sun_disc = True
    w_sky.sun_elevation = math.radians(38.0)
    w_sky.sun_rotation = math.radians(140.0)
    w_bg.inputs["Strength"].default_value = 0.14
    wl.new(w_sky.outputs["Color"], w_bg.inputs["Color"])
    wl.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = exposure

    bpy.ops.mesh.primitive_plane_add(size=220.0, location=(1000.0, 74.0, -0.01))
    g = bpy.context.active_object
    g.name = "_RevGround"
    gm = bpy.data.materials.new("_RevGroundMat")
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.34, 0.24, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
    g.data.materials.append(gm)

    cd = bpy.data.cameras.new("_RevCam")
    co = bpy.data.objects.new("_RevCam", cd)
    scene.collection.objects.link(co)
    scene.camera = co
    return co, cd, w_sky


def render_v(scene, co, cd, w_sky, fname, loc_uvz, tgt_uvz, lens=28.0, sun_rot=140.0, exp=-0.25, ortho_scale=None):
    w_sky.sun_rotation = math.radians(sun_rot)
    scene.view_settings.exposure = exp
    loc = uv_to_world(*loc_uvz)
    tgt = uv_to_world(*tgt_uvz)
    co.location = loc
    if ortho_scale is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
        co.rotation_euler = (0.0, 0.0, THETA_U - math.pi * 0.5)
    else:
        cd.type = "PERSP"
        cd.lens = lens
        co.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    cd.clip_start = 0.05
    cd.clip_end = 500.0
    scene.render.filepath = os.path.join(OUT_DIR, fname)
    bpy.ops.render.render(write_still=True)
    print(f"[RENDER] {fname}")


t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
sc = bpy.data.scenes[0]
co, cd, w_sky = setup_scene(sc)

VIEWS = [
    # Exterior hero + targeted F01/F04/F05 closeups
    ("r03_ext_01_east_bluff.png",       (46.0, 12.0, 10.0),   (11.0, 27.0, 5.2),   32.0, 115.0, -0.30),
    ("r03_ext_02_west_portal.png",      (-7.5, 30.0, 2.8),    (1.8, 30.0, 2.7),    34.0, 260.0, -0.25),
    ("r03_ext_03_east_arcade_sae.png",  (29.0, 31.5, 5.2),    (14.5, 31.5, 5.8),   35.0, 125.0, -0.30),
    ("r03_ext_04_north_bath_win.png",   (11.2, 58.0, 6.8),    (11.2, 50.2, 6.8),   40.0, 35.0,  -0.25),
    ("r03_ext_05_hero_sw.png",          (-34.0, -14.0, 13.5), (5.0, 23.0, 5.8),    30.0, 220.0, -0.30),
    # Interior targeted F01/F02/F03/F06 closeups + hero interior
    ("r03_int_01_foyer_stair.png",      (3.75, 27.10, 2.05),  (6.80, 31.60, 1.85), 21.0, 140.0, 0.15),
    ("r03_int_02_2f_stair_arrival.png", (7.35, 30.50, 4.95),  (6.05, 33.05, 4.55), 32.0, 140.0, 0.15),
    ("r03_int_03_2f_bath_north.png",    (11.15, 46.80, 5.45), (11.15, 50.10, 5.40),24.0, 40.0,  0.15),
    ("r03_int_04_2f_bed_mirror.png",    (9.40, 22.00, 5.20),  (10.65, 19.65, 5.18),32.0, 140.0, 0.15),
    ("r03_int_05_nw_study_guitar.png",  (2.80, 34.10, 5.50),  (-1.50, 36.40, 4.90),18.0, 140.0, 0.15),
    ("r03_int_06_nw_east_fridge.png",   (1.90, 37.40, 5.50),  (-0.40, 42.50, 4.70),18.0, 140.0, 0.15),
    ("r03_int_07_great_hall.png",       (13.60, 26.80, 2.10), (8.90, 31.60, 1.65), 21.0, 140.0, 0.15),
]
for fname, loc, tgt, lens, srot, exp in VIEWS:
    render_v(sc, co, cd, w_sky, fname, loc, tgt, lens=lens, sun_rot=srot, exp=exp)

# 2F floor plan cutaway
bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
sc = bpy.data.scenes[0]
co, cd, w_sky = setup_scene(sc, samples=32)
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("_Rev"):
        continue
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=(0.0, 0.0, 6.25), plane_no=(0.0, 0.0, 1.0), clear_outer=True)
    bm.transform(o.matrix_world.inverted())
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
render_v(sc, co, cd, w_sky, "r03_cut_01_f2_plan.png", (6.0, 25.5, 70.0), (6.0, 25.5, 4.8), exp=-0.1, ortho_scale=54.0)

print(f"[DONE] R186 r03 renders in {time.time() - t0:.1f}s")
