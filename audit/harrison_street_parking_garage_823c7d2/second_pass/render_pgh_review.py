"""
Render complete revision_r01 Cycles review suite for Harrison Street Parking Garage (PGH).
12 Exterior views + 10 Eye-Level Native-Lit Interior views + 4 BMesh-Sliced Floor-Plan Cutaways = 26 PNGs.
Outputs exact SHA-256 synchronized inspection.json into audit/massing_harrison_street_parking_garage_823c7d2/second_pass/revision_r01/.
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

ASSET_ID = "massing_harrison_street_parking_garage_823c7d2"
BLEND_REL = f"modular/buildings/{ASSET_ID}.blend"
OUT_ROOT = f"audit/{ASSET_ID}/second_pass/revision_r01"
EXT_DIR = os.path.join(OUT_ROOT, "renders")
INT_DIR = os.path.join(OUT_ROOT, "renders_interior")

CX = -332.3828
CY = -704.9396
ANG_U = math.radians(-0.945)
UX, UY = math.cos(ANG_U), math.sin(ANG_U)
VX, VY = -UY, UX


def uvz(u, v, z):
    return Vector((CX + u * UX + v * VX, CY + u * UY + v * VY, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def setup_world_and_cycles(scene, exposure=0.0, samples=18, res=(840, 540), bg_strength=0.16, sun_rot_deg=210.0, sun_elev_deg=38.0):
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

    world = bpy.data.worlds.new("PGH_ReviewWorld")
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
    """Hollow campus street/plaza ground skirt strictly OUTSIDE FID 892 so subterranean Level B1 renders unobstructed!"""
    mesh = bpy.data.meshes.new("ReviewGround")
    rects = [
        (-220.0, -28.60, -220.0, 220.0),   # West (Clinic Dr)
        ( 29.05,  220.0, -220.0, 220.0),   # East (Lyles-Porter Plaza)
        (-28.60,  29.05, -220.0, -41.90),  # South (Harrison St)
        (-28.60,  29.05,   42.00, 220.0),  # North (Clinic Dr North)
        ( 25.95,  29.05,  -41.90,  -3.90), # SE East strip outside main wall
        ( 25.95,  29.05,   12.45,  42.00), # NE East strip outside main wall
    ]
    verts, faces = [], []
    for u0, u1, v0, v1 in rects:
        b = len(verts)
        verts.extend([uvz(u0, v0, -0.02), uvz(u1, v0, -0.02), uvz(u1, v1, -0.02), uvz(u0, v1, -0.02)])
        faces.append((b, b + 1, b + 2, b + 3))
    # NW 45-deg chamfer outer triangle so ground meets the beveled NW lobby cleanly!
    b = len(verts)
    verts.extend([uvz(-28.60, 33.75, -0.02), uvz(-20.30, 42.00, -0.02), uvz(-28.60, 42.00, -0.02)])
    faces.append((b, b + 1, b + 2))
    mesh.from_pydata(verts, [], faces)
    g_obj = bpy.data.objects.new("ReviewGround", mesh)
    scene.collection.objects.link(g_obj)
    mat = bpy.data.materials.new("ReviewGroundMat")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.16, 0.16, 0.15, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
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
    setup_world_and_cycles(scene, exposure=0.22, samples=20, res=(820, 960), bg_strength=0.18, sun_rot_deg=210.0)
    for obj in list(bpy.data.objects):
        if obj.type != "MESH":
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
    set_camera_lookat(cam_o, (-0.5, 0.0, 90.0), (-0.5, 0.0, 0.0), ortho_scale=94.0)
    scene.render.filepath = os.path.abspath(out_path)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"[PLAN] {os.path.basename(out_path)} in {time.time()-t0:.1f}s", flush=True)


def render_suite(mode="all"):
    blend_abs = os.path.abspath(BLEND_REL)
    os.makedirs(os.path.abspath(EXT_DIR), exist_ok=True)
    os.makedirs(os.path.abspath(INT_DIR), exist_ok=True)
    sha = sha256_file(blend_abs)

    ext_views = [
        ("ext_01_sw_hero_harrison_clinic.png",  (-54.0, -72.0, 3.2),  (-14.0, -24.0, 8.2), 28.0, None, 165.0),
        ("ext_02_south_harrison_facade.png",    (-1.5, -80.0, 3.2),   (-1.5, -41.0, 7.6),  32.0, None, 195.0),
        ("ext_03_se_lyles_porter_oblique.png",  (56.0, -70.0, 3.4),   (16.0, -18.0, 8.8),  28.0, None, 225.0),
        ("ext_04_west_clinic_entry_portal.png", (-56.0, -8.0, 2.8),   (-28.0, -3.5, 6.2),  30.0, None, 145.0),
        ("ext_05_nw_chamfer_tower_hero.png",    (-48.0, 62.0, 3.4),   (-22.0, 36.0, 9.6),  26.0, None, 115.0),
        ("ext_06_north_clinic_4lane_portal.png",(-1.0, 72.0, 3.2),    (-1.0, 41.5, 6.4),   28.0, None, 40.0),
        ("ext_07_ne_corner_east_facade.png",    (56.0, 64.0, 3.6),    (22.0, 22.0, 8.4),   28.0, None, 305.0),
        ("ext_08_east_lyles_core_close.png",    (56.0, 4.0, 3.2),     (27.0, 4.0, 9.2),    30.0, None, 260.0),
        ("ext_09_sw_aerial_oblique.png",        (-78.0, -88.0, 36.0), (-2.0, -2.0, 7.0),   32.0, None, 160.0),
        ("ext_10_ne_aerial_oblique.png",        (78.0, 88.0, 36.0),   (-2.0, 2.0, 7.0),    32.0, None, 320.0),
        ("ext_11_roof_deck_ramp_oblique.png",   (-16.0, -36.0, 15.8), (6.0, 14.0, 13.8),   24.0, None, 175.0),
        ("ext_12_roof_aerial_ortho.png",        (-0.5, 0.0, 120.0),   (-0.5, 0.0, 0.0),    35.0, 94.0, 195.0),
    ]

    int_views = [
        ("int_01_l1_west_entry_gates.png",          (-16.5, -14.5, 1.85), (-27.8, -3.5, 1.55),  22.0),
        ("int_02_l1_ev_charging_clinical.png",      (13.5, -28.5, 1.75),  (24.5, -17.5, 1.40),  22.0),
        ("int_03_l1_east_lyles_elevator_lobby.png", (27.1, 10.6, 1.65),   (26.9, 3.9, 1.45),    19.0),
        ("int_04_l1_nw_chamfer_lobby_stair.png",    (-22.2, 37.8, 1.65),  (-17.4, 38.2, 1.45),  19.0),
        ("int_05_b1_subterranean_deck.png",         (12.0, -36.0, -1.65), (21.5, -18.0, -1.85), 21.0),
        ("int_06_l2_center_sloped_ramp.png",        (-1.2, -33.0, 5.20),  (-1.2, 14.0, 2.40),   22.0),
        ("int_07_l3_west_drive_aisle.png",          (-18.8, -26.0, 8.45), (-21.0, 16.0, 8.20),  22.0),
        ("int_08_sw_glazed_stairwell.png",          (-26.8, -40.2, 8.70), (-25.2, -35.8, 7.60), 19.0),
        ("int_09_l4_north_cross_aisle.png",         (-12.5, 34.0, 11.75), (8.0, 22.0, 11.40),   22.0),
        ("int_10_l5_roof_elevator_vestibule.png",   (14.5, 15.5, 15.10),  (26.5, 6.5, 15.00),   24.0),
    ]

    plan_views = [
        ("plan_00_b1_cutaway.png", -3.60, -0.45),
        ("plan_01_l1_cutaway.png", -0.25,  3.10),
        ("plan_02_l3_cutaway.png",  6.65,  9.70),
        ("plan_03_l5_roof_plan.png", 10.00, 20.50),
    ]

    if mode == "polish":
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        scene = bpy.context.scene
        bg, sky = setup_world_and_cycles(scene, exposure=0.0, samples=18, res=(840, 540), bg_strength=0.16, sun_rot_deg=195.0)
        scene.cycles.max_bounces = 4; scene.cycles.diffuse_bounces = 2; scene.cycles.glossy_bounces = 2
        add_review_ground(scene)
        for obj in bpy.data.objects:
            if obj.type == "LIGHT": obj.hide_render = True
        cam_d = bpy.data.cameras.new("ReviewCam"); cam_o = bpy.data.objects.new("ReviewCam", cam_d)
        scene.collection.objects.link(cam_o); scene.camera = cam_o
        for fname, eye, tgt, lens, oscale, srot in ext_views:
            sky.sun_rotation = math.radians(srot)
            scene.render.resolution_x, scene.render.resolution_y = (820, 960) if oscale is not None else (840, 540)
            set_camera_lookat(cam_o, eye, tgt, lens=lens, ortho_scale=oscale)
            scene.render.filepath = os.path.abspath(os.path.join(EXT_DIR, fname))
            t0 = time.time(); bpy.ops.render.render(write_still=True)
            print(f"[POL-EXT] {fname} in {time.time()-t0:.1f}s", flush=True)
        for obj in bpy.data.objects:
            if obj.type == "LIGHT": obj.hide_render = False
        scene.render.resolution_x, scene.render.resolution_y = 840, 540
        scene.cycles.samples = 22; scene.cycles.max_bounces = 6; scene.cycles.diffuse_bounces = 3; scene.cycles.glossy_bounces = 3
        scene.view_settings.exposure = 0.22; bg.inputs["Strength"].default_value = 0.10; sky.sun_rotation = math.radians(180.0)
        for fname, eye, tgt, lens in [v for v in int_views if v[0] in ("int_01_l1_west_entry_gates.png", "int_04_l1_nw_chamfer_lobby_stair.png", "int_10_l5_roof_elevator_vestibule.png")]:
            set_camera_lookat(cam_o, eye, tgt, lens=lens, ortho_scale=None, clip_start=0.05)
            scene.render.filepath = os.path.abspath(os.path.join(INT_DIR, fname))
            t0 = time.time(); bpy.ops.render.render(write_still=True)
            print(f"[POL-INT] {fname} in {time.time()-t0:.1f}s", flush=True)

    if mode in ("all", "ext"):
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        scene = bpy.context.scene
        bg, sky = setup_world_and_cycles(scene, exposure=0.0, samples=18, res=(840, 540), bg_strength=0.16, sun_rot_deg=195.0)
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
            scene.render.resolution_x, scene.render.resolution_y = (820, 960) if oscale is not None else (840, 540)
            set_camera_lookat(cam_o, eye, tgt, lens=lens, ortho_scale=oscale)
            scene.render.filepath = os.path.abspath(os.path.join(EXT_DIR, fname))
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"[EXT] {fname} in {time.time()-t0:.1f}s", flush=True)

    if mode in ("all", "int"):
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        scene = bpy.context.scene
        bg, sky = setup_world_and_cycles(scene, exposure=0.22, samples=22, res=(840, 540), bg_strength=0.10, sun_rot_deg=180.0)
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
            print(f"[INT] {fname} in {time.time()-t0:.1f}s", flush=True)

    if mode in ("all", "plans"):
        for fname, z0, z1 in plan_views:
            render_cutaway_plan(blend_abs, os.path.join(INT_DIR, fname), z0, z1)

    audit_path = os.path.abspath(f"audit/{ASSET_ID}/second_pass/audit_r01.json")
    audit_data = json.load(open(audit_path)) if os.path.exists(audit_path) else {}
    insp = {
        "asset_id": ASSET_ID,
        "revision": "r01",
        "blend_path": BLEND_REL,
        "sha256": sha,
        "audit_sha256_match": (audit_data.get("sha256") == sha),
        "exterior_renders": [v[0] for v in ext_views],
        "interior_renders": [v[0] for v in int_views],
        "floor_plan_cutaways": [v[0] for v in plan_views],
        "audit_summary": {k: audit_data.get(k) for k in (
            "object_count", "mesh_count", "light_count", "verts", "faces",
            "bounds_world_m", "sat_diff_same_dir", "sat_same_same_dir",
            "glass_faces", "blocked_glazing_count", "leaked_objects",
            "cameras", "bad_visible_lights", "packed_images",
            "unpacked_images", "external_libs", "external_fonts",
        )},
    }
    insp_path = os.path.abspath(os.path.join(OUT_ROOT, "inspection.json"))
    with open(insp_path, "w") as f:
        json.dump(insp, f, indent=2)
    print(f"[PGH REVIEW] Wrote {insp_path} | SHA={sha}", flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mode = argv[0] if argv else "all"
    render_suite(mode)
