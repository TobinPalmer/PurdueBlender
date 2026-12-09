"""
Render complete revision_r02 Cycles review suite for Harvey W. Wiley Residence Hall (WILY).
13 Exterior views + 17 Eye-Level Native-Lit Interior views (incl. 5 @verifier-1 probe re-checks) + 4 BMesh-Sliced Orthographic Floor-Plan Cutaways.
Outputs exact SHA-256 synchronized inspection.json into audit/wiley_hall/second_pass/revision_r02/.
"""
import hashlib
import json
import math
import os
import sys
import time
import bpy
import bmesh
from mathutils import Vector

BLEND_REL = "modular/buildings/wiley_hall.blend"
OUT_ROOT = "audit/wiley_hall/second_pass/revision_r02"
EXT_DIR = os.path.join(OUT_ROOT, "renders")
INT_DIR = os.path.join(OUT_ROOT, "renders_interior")

CX_L = -147.426
CY_L = 0.030
ANG_U = math.radians(-0.105)
UX, UY = math.cos(ANG_U), math.sin(ANG_U)
VX, VY = -UY, UX


def uvz(u, v, z):
    return Vector((CX_L + u * UX + v * VX, CY_L + u * UY + v * VY, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def setup_world_and_cycles(scene, exposure=0.0, samples=24, res=(880, 580), bg_strength=0.16, sun_rot_deg=210.0, sun_elev_deg=40.0):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.045
    scene.cycles.use_light_tree = False
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 4

    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = exposure
    scene.view_settings.gamma = 1.0

    world = bpy.data.worlds.new("WILY_ReviewWorld")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = bg_strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return bg, sky


def add_review_ground(scene):
    """Hollow campus lawn ground skirt strictly OUTSIDE Wiley Hall's H-plan footprint so half-basement rooms are 100% unobstructed!"""
    mesh = bpy.data.meshes.new("ReviewGround")
    rects = [
        (-220.0, -45.2, -220.0, 220.0),   # West of NW Pavilion & West Wing
        (-45.2,  -42.7,  -59.7,  47.5),   # West lawn right along West Wing (strictly non-overlapping w/ South strip!)
        ( 43.4,  220.0, -220.0, 220.0),   # East of East Wing
        (-45.2,   43.4, -220.0, -59.7),   # South of building
        (-45.2,   43.4,   59.7, 220.0),   # North of NW Pavilion
        (-30.4,   43.4,   47.7,  59.7),   # North of North court & East Wing
        (-30.4,   31.0,  -59.7, -29.5),   # South Courtyard lawn!
        (-30.4,   31.0,   22.7,  47.7),   # North Parking Court!
        (-30.4,   -4.1,   18.8,  22.7),   # North Court West of Bumpout
        ( 10.4,   31.0,   18.8,  22.7),   # North Court East of Bumpout
        (-30.4,  -18.4,  -23.5,  11.4),   # Inner West Courtyard Well!
        ( 18.9,   31.0,  -23.5,  11.4),   # Inner East Courtyard Well!
    ]
    verts, faces = [], []
    for u0, u1, v0, v1 in rects:
        b = len(verts)
        verts.extend([uvz(u0, v0, -0.01), uvz(u1, v0, -0.01), uvz(u1, v1, -0.01), uvz(u0, v1, -0.01)])
        faces.append((b, b + 1, b + 2, b + 3))
    mesh.from_pydata(verts, [], faces)
    g_obj = bpy.data.objects.new("ReviewGround", mesh)
    scene.collection.objects.link(g_obj)
    mat = bpy.data.materials.new("ReviewGroundMat")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.13, 0.17, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    g_obj.data.materials.append(mat)
    return g_obj


def set_camera_lookat(cam_obj, eye_uvz, target_uvz, lens=28.0, ortho_scale=None, clip_start=0.05, clip_end=600.0):
    eye = uvz(*eye_uvz)
    tgt = uvz(*target_uvz)
    cam_obj.location = eye
    direction = (tgt - eye).normalized()
    if abs(direction.z) > 0.999:
        cam_obj.rotation_euler = (0.0, 0.0, ANG_U)
    else:
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = clip_start
    cam_obj.data.clip_end = clip_end


def render_cutaway_plan(blend_abs, out_path, z_min, z_max):
    bpy.ops.wm.open_mainfile(filepath=blend_abs)
    scene = bpy.context.scene
    setup_world_and_cycles(scene, exposure=0.20, samples=22, res=(900, 960), bg_strength=0.18, sun_rot_deg=210.0)
    for obj in list(bpy.data.objects):
        if obj.type != "MESH":
            continue
        if "ExtRoof" in obj.name:
            obj.hide_render = True
            continue
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
        if z_max is not None:
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_max), plane_no=(0, 0, 1), clear_outer=True)
        if z_min is not None:
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_min), plane_no=(0, 0, -1), clear_outer=True)
        bmesh.ops.transform(bm, matrix=mw.inverted(), verts=bm.verts)
        bm.to_mesh(obj.data)
        bm.free()
    cam_d = bpy.data.cameras.new("PlanCam")
    cam_o = bpy.data.objects.new("PlanCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    set_camera_lookat(cam_o, (0.2, 0.0, 95.0), (0.2, 0.0, 0.0), ortho_scale=130.0)
    scene.render.filepath = os.path.abspath(out_path)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"[PLAN] Rendered {os.path.basename(out_path)} in {time.time()-t0:.1f}s", flush=True)


def render_suite(mode="all"):
    blend_abs = os.path.abspath(BLEND_REL)
    os.makedirs(os.path.abspath(EXT_DIR), exist_ok=True)
    os.makedirs(os.path.abspath(INT_DIR), exist_ok=True)
    sha = sha256_file(blend_abs)

    ext_views = [
        # (filename, eye_uvz, target_uvz, lens, ortho_scale, sun_rot_deg)
        ("ext_01_se_entry_hero.png",           (16.0, -48.0, 2.3),  (24.8, -26.8, 3.2), 34.0, None, 210.0),
        ("ext_01b_se_entry_hero_close.png",    (22.0, -40.0, 2.3),  (24.8, -26.8, 3.0), 32.0, None, 210.0),
        ("ext_02_west_north_link.png",         (-68.0, 62.0, 2.5),  (-39.0, 50.0, 3.8), 32.0, None, 130.0),
        ("ext_03_west_center.png",             (-68.0, -14.0, 2.5), (-42.0, 2.0, 5.2),  32.0, None, 135.0),
        ("ext_04_west_south.png",              (-68.0, -56.0, 2.5), (-42.0, -42.0, 5.0), 32.0, None, 145.0),
        ("ext_05_sw_oblique.png",              (-62.0, -82.0, 4.5), (-26.0, -45.0, 4.8), 30.0, None, 165.0),
        ("ext_06_se_oblique.png",              (64.0, -82.0, 4.5),  (28.0, -45.0, 4.8), 30.0, None, 215.0),
        ("ext_07_east_center.png",             (68.0, -14.0, 2.5),  (43.0, 2.0, 5.2),   32.0, None, 230.0),
        ("ext_08_south_courtyard_commons.png", (0.2, -62.0, 2.8),   (0.2, -26.0, 3.6),  28.0, None, 195.0),
        ("ext_09_north_parking_court.png",     (12.0, 58.0, 6.5),   (-2.0, 18.0, 3.5),  26.0, None, 30.0),
        ("ext_10_west_full.png",               (-92.0, -84.0, 26.0), (-8.0, -6.0, 4.0), 32.0, None, 155.0),
        ("ext_11_east_full.png",               (94.0, 82.0, 26.0),  (6.0, 4.0, 4.0),    32.0, None, 315.0),
        ("ext_12_roof_aerial.png",             (0.2, 0.0, 150.0),   (0.2, 0.0, 0.0),    35.0, 138.0, 200.0),
    ]

    int_views = [
        ("int_01_main_lobby_desk.png",         (-4.8, -6.8, 3.25),   (3.0, 3.5, 3.20),   24.0),
        ("int_02_south_grand_lounge.png",      (-15.5, -26.5, 3.25), (3.5, -14.5, 3.10), 22.0),
        ("int_03_academic_success_center.png", (-15.8, 5.4, 3.25),   (2.5, 13.8, 2.90),  22.0),
        ("int_04_kitchenette.png",             (10.8, 10.6, 3.20),   (15.2, 4.6, 2.85),  22.0),
        ("int_05_1f_restroom.png",             (9.3, 12.1, 3.20),    (5.8, 16.8, 2.75),  18.0),
        ("int_06_se_entry_vestibule.png",      (20.0, -24.5, 3.20),  (25.2, -29.2, 3.15), 24.0),
        ("int_07_pot_n_derby_lounge.png",      (-13.8, -24.5, 0.52), (2.2, -10.5, 0.25), 21.0),
        ("int_08_central_laundry.png",         (-9.5, 10.3, 0.55),   (3.5, 10.3, 0.10),  22.0),
        ("int_09_2f_dorm_room.png",            (-38.80, -36.15, 5.90), (-41.80, -38.15, 5.25), 18.5),
        ("int_10_2f_community_bath.png",       (-34.6, 7.6, 5.95),   (-31.6, 3.0, 5.35), 18.0),
        ("int_11_2f_corridor_and_stair.png",   (-36.40, -5.2, 5.95), (-38.5, 2.2, 5.65), 19.0),
        ("int_12_nw_tarkington_link.png",      (-31.6, 50.0, 3.20),  (-42.5, 54.5, 3.10), 22.0),
        # Direct @verifier-1 review_r01 probe re-checks:
        ("probe_int_01_central_lobby_stair.png", (-6.5, -4.5, 3.25),  (-11.0, 1.0, 2.40), 21.0),
        ("probe_int_02_kitchenette_sink.png",    (11.8, 8.0, 3.05),   (15.8, 5.6, 2.55),  24.0),
        ("probe_int_03_2f_bath_reverse.png",     (-32.2, 7.8, 5.95),  (-34.4, 3.0, 5.45), 19.0),
        ("probe_int_04_2f_dorm_reverse.png",     (-41.8, -32.2, 5.90), (-38.0, -30.2, 5.45), 19.0),
        ("probe_int_05_2f_east_typical.png",     (38.6, 25.0, 5.90),  (42.2, 25.0, 5.45), 19.0),
    ]

    plan_views = [
        ("plan_00_lower_cutaway.png", -1.20, 1.38),
        ("plan_01_f1_cutaway.png",     1.50, 4.18),
        ("plan_02_f2_cutaway.png",     4.30, 6.96),
        ("plan_03_f3_cutaway.png",     7.10, 9.76),
    ]

    if mode == "fix6":
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        scene = bpy.context.scene
        bg, sky = setup_world_and_cycles(scene, exposure=0.0, samples=20, res=(820, 540), bg_strength=0.16, sun_rot_deg=210.0)
        scene.cycles.adaptive_threshold = 0.04
        add_review_ground(scene)
        for obj in bpy.data.objects:
            if obj.type == "LIGHT":
                obj.hide_render = True
        cam_d = bpy.data.cameras.new("ReviewCam")
        cam_o = bpy.data.objects.new("ReviewCam", cam_d)
        scene.collection.objects.link(cam_o)
        scene.camera = cam_o
        for fname, eye, tgt, lens, oscale, srot in [v for v in ext_views if v[0] in ("ext_05_sw_oblique.png", "ext_10_west_full.png", "ext_11_east_full.png", "ext_12_roof_aerial.png")]:
            sky.sun_rotation = math.radians(srot)
            if oscale is not None:
                scene.render.resolution_x, scene.render.resolution_y = 840, 900
            else:
                scene.render.resolution_x, scene.render.resolution_y = 820, 540
            set_camera_lookat(cam_o, eye, tgt, lens=lens, ortho_scale=oscale)
            scene.render.filepath = os.path.abspath(os.path.join(EXT_DIR, fname))
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"[FIX-EXT] {fname} in {time.time()-t0:.1f}s", flush=True)
        for obj in bpy.data.objects:
            if obj.type == "LIGHT":
                obj.hide_render = False
        scene.render.resolution_x, scene.render.resolution_y = 820, 540
        scene.cycles.samples = 26
        scene.view_settings.exposure = 0.22
        bg.inputs["Strength"].default_value = 0.08
        sky.sun_rotation = math.radians(195.0)
        for fname, eye, tgt, lens in [v for v in int_views if v[0] in ("int_09_2f_dorm_room.png", "int_11_2f_corridor_and_stair.png")]:
            set_camera_lookat(cam_o, eye, tgt, lens=lens, ortho_scale=None, clip_start=0.05)
            scene.render.filepath = os.path.abspath(os.path.join(INT_DIR, fname))
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"[FIX-INT] {fname} in {time.time()-t0:.1f}s", flush=True)
        return

    if mode == "fastcheck":
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        scene = bpy.context.scene
        bg, sky = setup_world_and_cycles(scene, exposure=0.0, samples=12, res=(640, 420), bg_strength=0.16, sun_rot_deg=210.0)
        scene.cycles.max_bounces = 4
        scene.cycles.diffuse_bounces = 2
        scene.cycles.glossy_bounces = 2
        add_review_ground(scene)
        cam_d = bpy.data.cameras.new("ReviewCam")
        cam_o = bpy.data.objects.new("ReviewCam", cam_d)
        scene.collection.objects.link(cam_o)
        scene.camera = cam_o
        # Fast check 4 key exteriors + all 12 interiors!
        for obj in bpy.data.objects:
            if obj.type == "LIGHT":
                obj.hide_render = True
        for fname, eye, tgt, lens, oscale, srot in [v for v in ext_views if v[0] in ("ext_01_se_entry_hero.png", "ext_08_south_courtyard_commons.png", "ext_09_north_parking_court.png", "ext_12_roof_aerial.png")]:
            sky.sun_rotation = math.radians(srot)
            set_camera_lookat(cam_o, eye, tgt, lens=lens, ortho_scale=oscale)
            scene.render.filepath = os.path.abspath(os.path.join(EXT_DIR, fname))
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"[FAST-EXT] {fname} in {time.time()-t0:.1f}s", flush=True)
        for obj in bpy.data.objects:
            if obj.type == "LIGHT":
                obj.hide_render = False
        scene.view_settings.exposure = 0.22
        bg.inputs["Strength"].default_value = 0.08
        sky.sun_rotation = math.radians(195.0)
        for fname, eye, tgt, lens in int_views:
            set_camera_lookat(cam_o, eye, tgt, lens=lens, ortho_scale=None, clip_start=0.05)
            scene.render.filepath = os.path.abspath(os.path.join(INT_DIR, fname))
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"[FAST-INT] {fname} in {time.time()-t0:.1f}s", flush=True)
        return

    if mode == "polish":
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        scene = bpy.context.scene
        bg, sky = setup_world_and_cycles(scene, exposure=0.0, samples=18, res=(840, 540), bg_strength=0.16, sun_rot_deg=210.0)
        scene.cycles.max_bounces = 4
        scene.cycles.diffuse_bounces = 2
        scene.cycles.glossy_bounces = 2
        add_review_ground(scene)
        for obj in bpy.data.objects:
            if obj.type == "LIGHT":
                obj.hide_render = True
        cam_d = bpy.data.cameras.new("ReviewCam")
        cam_o = bpy.data.objects.new("ReviewCam", cam_d)
        scene.collection.objects.link(cam_o)
        scene.camera = cam_o
        for fname, eye, tgt, lens, oscale, srot in ext_views:
            sky.sun_rotation = math.radians(srot)
            scene.render.resolution_x, scene.render.resolution_y = (840, 900) if oscale is not None else (840, 540)
            set_camera_lookat(cam_o, eye, tgt, lens=lens, ortho_scale=oscale)
            scene.render.filepath = os.path.abspath(os.path.join(EXT_DIR, fname))
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"[POLISH-EXT] {fname} in {time.time()-t0:.1f}s", flush=True)
        for obj in bpy.data.objects:
            if obj.type == "LIGHT":
                obj.hide_render = False
        scene.render.resolution_x, scene.render.resolution_y = 840, 540
        scene.cycles.samples = 22
        scene.cycles.max_bounces = 6
        scene.cycles.diffuse_bounces = 3
        scene.cycles.glossy_bounces = 3
        scene.view_settings.exposure = 0.22
        bg.inputs["Strength"].default_value = 0.08
        sky.sun_rotation = math.radians(195.0)
        polish_ints = {
            "int_01_main_lobby_desk.png",
            "int_02_south_grand_lounge.png",
            "int_07_pot_n_derby_lounge.png",
            "int_08_central_laundry.png",
            "int_09_2f_dorm_room.png",
            "int_12_nw_tarkington_link.png",
            "probe_int_01_central_lobby_stair.png",
            "probe_int_04_2f_dorm_reverse.png",
            "probe_int_05_2f_east_typical.png",
        }
        for fname, eye, tgt, lens in [v for v in int_views if v[0] in polish_ints]:
            set_camera_lookat(cam_o, eye, tgt, lens=lens, ortho_scale=None, clip_start=0.05)
            scene.render.filepath = os.path.abspath(os.path.join(INT_DIR, fname))
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"[POLISH-INT] {fname} in {time.time()-t0:.1f}s", flush=True)
        for fname, z0, z1 in [v for v in plan_views if v[0] in ("plan_00_lower_cutaway.png", "plan_01_f1_cutaway.png")]:
            render_cutaway_plan(blend_abs, os.path.join(INT_DIR, fname), z0, z1)

    if mode in ("all", "ext"):
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        scene = bpy.context.scene
        bg, sky = setup_world_and_cycles(scene, exposure=0.0, samples=18, res=(840, 540), bg_strength=0.16, sun_rot_deg=210.0)
        scene.cycles.max_bounces = 4
        scene.cycles.diffuse_bounces = 2
        scene.cycles.glossy_bounces = 2
        add_review_ground(scene)
        # Hide interior lights during exterior daylight renders for crisp speed (interior lights aren't needed in midday sun!)
        for obj in bpy.data.objects:
            if obj.type == "LIGHT":
                obj.hide_render = True
        cam_d = bpy.data.cameras.new("ReviewCam")
        cam_o = bpy.data.objects.new("ReviewCam", cam_d)
        scene.collection.objects.link(cam_o)
        scene.camera = cam_o
        for fname, eye, tgt, lens, oscale, srot in ext_views:
            sky.sun_rotation = math.radians(srot)
            if oscale is not None:
                scene.render.resolution_x = 840
                scene.render.resolution_y = 900
            else:
                scene.render.resolution_x = 840
                scene.render.resolution_y = 540
            set_camera_lookat(cam_o, eye, tgt, lens=lens, ortho_scale=oscale)
            scene.render.filepath = os.path.abspath(os.path.join(EXT_DIR, fname))
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"[EXT] Rendered {fname} in {time.time()-t0:.1f}s", flush=True)

    if mode in ("all", "int"):
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        scene = bpy.context.scene
        bg, sky = setup_world_and_cycles(scene, exposure=0.22, samples=22, res=(840, 540), bg_strength=0.08, sun_rot_deg=195.0)
        add_review_ground(scene)
        cam_d = bpy.data.cameras.new("ReviewCam")
        cam_o = bpy.data.objects.new("ReviewCam", cam_d)
        scene.collection.objects.link(cam_o)
        scene.camera = cam_o
        for fname, eye, tgt, lens in int_views:
            set_camera_lookat(cam_o, eye, tgt, lens=lens, ortho_scale=None, clip_start=0.05)
            scene.render.filepath = os.path.abspath(os.path.join(INT_DIR, fname))
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"[INT] Rendered {fname} in {time.time()-t0:.1f}s", flush=True)

    if mode in ("all", "plans"):
        for fname, z0, z1 in plan_views:
            render_cutaway_plan(blend_abs, os.path.join(INT_DIR, fname), z0, z1)

    # Synchronize inspection.json with exact SHA-256 & audit metrics!
    audit_path = os.path.abspath("audit/wiley_hall/second_pass/audit_r02.json")
    audit_data = json.load(open(audit_path)) if os.path.exists(audit_path) else {}
    insp = {
        "asset_id": "wiley_hall",
        "revision": "r02",
        "blend_path": BLEND_REL,
        "sha256": sha,
        "audit_sha256_match": (audit_data.get("sha256") == sha),
        "exterior_renders": [v[0] for v in ext_views],
        "interior_renders": [v[0] for v in int_views],
        "floor_plan_cutaways": [v[0] for v in plan_views],
        "audit_summary": {
            "object_count": audit_data.get("object_count"),
            "mesh_count": audit_data.get("mesh_count"),
            "light_count": audit_data.get("light_count"),
            "verts": audit_data.get("verts"),
            "faces": audit_data.get("faces"),
            "bounds_local_m": audit_data.get("bounds_local_m"),
            "sat_diff_same_dir": audit_data.get("sat_diff_same_dir"),
            "sat_same_same_dir": audit_data.get("sat_same_same_dir"),
            "glass_faces": audit_data.get("glass_faces"),
            "blocked_glazing_count": audit_data.get("blocked_glazing_count"),
            "leaked_objects": audit_data.get("leaked_objects"),
            "cameras": audit_data.get("cameras"),
            "bad_visible_lights": audit_data.get("bad_visible_lights"),
            "packed_images": audit_data.get("packed_images"),
            "unpacked_images": audit_data.get("unpacked_images"),
            "external_libs": audit_data.get("external_libs"),
            "external_fonts": audit_data.get("external_fonts"),
        },
    }
    insp_path = os.path.abspath(os.path.join(OUT_ROOT, "inspection.json"))
    with open(insp_path, "w") as f:
        json.dump(insp, f, indent=2)
    print(f"[WILY REVIEW] Wrote {insp_path} | SHA={sha}", flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mode = argv[0] if argv else "all"
    render_suite(mode)
