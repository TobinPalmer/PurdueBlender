"""Render full 27-view Cycles review suite (12 exterior + 12 interior + 3 floor-plan cutaways) for Horticulture Building (HORT)."""
import os
import json
import math
import hashlib
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "horticulture_building"
BLEND_PATH = f"modular/buildings/{ASSET_ID}.blend"
REV_DIR = f"audit/{ASSET_ID}/second_pass/revision_r02"
EXT_DIR = os.path.join(REV_DIR, "renders")
INT_DIR = os.path.join(REV_DIR, "renders_interior")
INSP_JSON = os.path.join(REV_DIR, "inspection.json")

ANG_U = math.radians(-1.29708)
UX, UY = math.cos(ANG_U), math.sin(ANG_U)
VX, VY = -math.sin(ANG_U), math.cos(ANG_U)


def uvz(u, v, z):
    return Vector((u * UX + v * VX, u * UY + v * VY, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def setup_world_and_cycles(scene, exposure=0.0, samples=26, res=(840, 560), sun_rot_deg=210.0):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.035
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

    world = bpy.data.worlds.new("HORT_Review_World")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.16
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(40.0)
    sky.sun_rotation = math.radians(sun_rot_deg)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_ground_plane(scene):
    mesh = bpy.data.meshes.new("_TempGroundMesh")
    obj = bpy.data.objects.new("_TempGround", mesh)
    scene.collection.objects.link(obj)
    sz = 140.0
    verts = [(-sz, -sz, -0.005), (sz, -sz, -0.005), (sz, sz, -0.005), (-sz, sz, -0.005)]
    mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
    mat = bpy.data.materials.new("_TempGroundMat")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.13, 0.16, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.95
    obj.data.materials.append(mat)
    return obj


def make_camera(scene, name, loc, target, lens=32.0, ortho=False, ortho_scale=72.0):
    cd = bpy.data.cameras.new(name)
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    else:
        cd.type = "PERSP"
        cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 600.0
    co = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(co)
    co.location = loc
    direction = (target - loc).normalized()
    if abs(direction.z) > 0.999:
        co.rotation_euler = (0.0, 0.0, ANG_U)
    else:
        co.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = co
    return co


def render_shot(scene, out_path, loc, target, lens=32.0, ortho=False, ortho_scale=72.0):
    cam = make_camera(scene, "_TempCam", loc, target, lens=lens, ortho=ortho, ortho_scale=ortho_scale)
    scene.render.filepath = os.path.abspath(out_path)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)


def render_cutaway_plan(blend_path, out_path, z_min, z_max):
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    scene = bpy.context.scene
    setup_world_and_cycles(scene, exposure=0.22, samples=26, res=(960, 680), sun_rot_deg=210.0)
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
    render_shot(scene, out_path, uvz(0.0, 0.0, 58.0), uvz(0.0, 0.0, 0.0), ortho=True, ortho_scale=72.0)


def main():
    os.makedirs(EXT_DIR, exist_ok=True)
    os.makedirs(INT_DIR, exist_ok=True)

    # 1. EXTERIOR RENDERS (12 views under crisp neutral daylight, exposure=0.0)
    # Note: Use front-lit sun rotation for North facade shots vs South/West/East so every facade shows brick/stone/tile relief clearly!
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    setup_world_and_cycles(scene, exposure=0.0, samples=24, res=(840, 560), sun_rot_deg=35.0)
    add_ground_plane(scene)

    ext_north = [
        ("matched_north_portal.png",   uvz(0.15, 42.0, 2.6),  uvz(0.15, 18.6, 5.8), 32.0, False, 0),
        ("ext_p01_north_portal_close.png", uvz(0.15, 29.0, 3.2), uvz(0.15, 18.6, 4.3), 40.0, False, 0),
        ("matched_nw_ag_mall.png",     uvz(-46.0, 44.0, 3.2), uvz(-12.0, 14.0, 6.2), 30.0, False, 0),
        ("matched_ne_ag_mall.png",     uvz(46.0, 44.0, 3.2),  uvz(12.0, 14.0, 6.2), 30.0, False, 0),
        ("north.png",                  uvz(0.0, 74.0, 7.5),   uvz(0.0, 18.0, 6.8), 36.0, False, 0),
    ]
    for fname, loc, tgt, lens, ortho, oscl in ext_north:
        render_shot(scene, os.path.join(EXT_DIR, fname), loc, tgt, lens=lens, ortho=ortho, ortho_scale=oscl)
        print(f"[EXT] Rendered {fname}")

    # Switch sun to SW/SE afternoon daylight for West, East, South Courtyard & Aerial shots!
    setup_world_and_cycles(scene, exposure=0.0, samples=24, res=(840, 560), sun_rot_deg=225.0)
    ext_other = [
        ("matched_west_hort_dr.png",   uvz(-62.0, 1.0, 3.0),   uvz(-31.8, 1.0, 6.4), 28.0, False, 0),
        ("ext_p02_west_arched_portal.png", uvz(-44.0, 2.8, 4.8), uvz(-31.8, 2.8, 6.0), 30.0, False, 0),
        ("matched_sw_oblique.png",     uvz(-54.0, -40.0, 3.2), uvz(-22.0, -8.0, 6.4), 30.0, False, 0),
        ("ext_p03_south_annex_egress.png", uvz(-16.5, -31.0, 2.8), uvz(-18.0, -21.1, 1.6), 34.0, False, 0),
        ("matched_east_marsteller.png", uvz(62.0, 5.2, 3.0),   uvz(31.8, 5.2, 6.6), 30.0, False, 0),
        ("matched_se_garden.png",      uvz(54.0, -34.0, 3.4),  uvz(14.0, -2.0, 6.8), 30.0, False, 0),
        ("south_courtyard.png",        uvz(0.0, -46.0, 6.0),   uvz(0.0, 2.0, 6.2), 28.0, False, 0),
        ("west.png",                   uvz(-76.0, 0.0, 7.5),   uvz(-31.8, 0.0, 6.8), 38.0, False, 0),
        ("east.png",                   uvz(72.0, 5.0, 7.5),    uvz(31.8, 5.0, 6.8), 38.0, False, 0),
        ("roof_aerial.png",            uvz(0.0, 0.0, 80.0),    uvz(0.0, 0.0, 0.0), 32.0, True, 76.0),
    ]
    for fname, loc, tgt, lens, ortho, oscl in ext_other:
        render_shot(scene, os.path.join(EXT_DIR, fname), loc, tgt, lens=lens, ortho=ortho, ortho_scale=oscl)
        print(f"[EXT] Rendered {fname}")

    # 2. INTERIOR EYE-LEVEL RENDERS (12 rooms, 100% native Cycles illumination, exposure=0.25)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    setup_world_and_cycles(scene, exposure=0.25, samples=24, res=(840, 560), sun_rot_deg=210.0)

    int_shots = [
        ("int_L1_north_lobby.png",         uvz(-3.40, 11.40, 1.85), uvz(6.80, 15.20, 1.80), 22.0),
        ("int_L1_conservatory.png",        uvz(-8.80, 7.80, 1.75),  uvz(4.80, 5.60, 1.50),  22.0),
        ("int_L1_hort117_lecture.png",     uvz(-29.20, 17.80, 1.95), uvz(-22.00, 6.20, 1.65), 22.0),
        ("int_L1_plant_science_lab.png",   uvz(15.60, 10.20, 1.85), uvz(24.50, 14.80, 1.45), 22.0),
        ("int_L1_west_stairwell.png",      uvz(-23.80, 2.80, 1.95), uvz(-31.50, 2.80, 5.40), 22.0),
        ("int_L1_restroom.png",            uvz(-24.30, -3.40, 1.75), uvz(-29.80, -4.60, 1.30), 19.0),
        ("int_L2_la_drafting_studio.png",  uvz(-29.50, -14.50, 5.75), uvz(-21.00, -1.50, 5.45), 22.0),
        ("int_L2_hla_main_office.png",     uvz(-8.40, 13.00, 5.65), uvz(4.50, 15.80, 5.40), 22.0),
        ("int_L2_seminar_222.png",         uvz(-29.20, 17.50, 5.75), uvz(-22.00, 11.20, 5.30), 22.0),
        ("int_L2_east_stairwell_arched.png", uvz(25.80, 5.20, 5.85), uvz(31.50, 5.20, 8.10), 20.0),
        ("int_L3_herbarium_library.png",   uvz(-8.60, 12.20, 9.55), uvz(5.20, 14.60, 9.25), 22.0),
        ("int_L3_nw_herbarium_stacks.png", uvz(-15.50, 7.20, 9.55), uvz(-24.80, 13.80, 9.15), 21.0),
        ("int_L3_genetics_lab.png",        uvz(17.50, 17.80, 9.55), uvz(26.50, 9.20, 9.10), 22.0),
        ("int_L3_east_stair_and_lab.png",  uvz(22.50, 6.00, 9.55),  uvz(29.80, 5.20, 9.30), 21.0),
        ("int_L2_east_restroom.png",       uvz(19.05, 10.60, 5.65), uvz(15.20, 12.20, 5.25), 19.0),
    ]
    for fname, loc, tgt, lens in int_shots:
        render_shot(scene, os.path.join(INT_DIR, fname), loc, tgt, lens=lens)
        print(f"[INT] Rendered {fname}")

    # 3. THREE ORTHOGRAPHIC FLOOR-PLAN CUTAWAYS (L1, L2, L3!)
    render_cutaway_plan(BLEND_PATH, os.path.join(INT_DIR, "plan_L1_cutaway.png"), None, 3.20)
    print("[INT] Rendered plan_L1_cutaway.png")
    render_cutaway_plan(BLEND_PATH, os.path.join(INT_DIR, "plan_L2_cutaway.png"), 3.90, 7.05)
    print("[INT] Rendered plan_L2_cutaway.png")
    render_cutaway_plan(BLEND_PATH, os.path.join(INT_DIR, "plan_L3_cutaway.png"), 7.70, 10.85)
    print("[INT] Rendered plan_L3_cutaway.png")

    insp = {
        "asset_id": ASSET_ID,
        "blend_path": BLEND_PATH,
        "sha256": sha256_file(BLEND_PATH),
        "revision": "r02",
        "exterior_renders": [os.path.join(EXT_DIR, s[0]) for s in ext_north + ext_other],
        "interior_renders": [os.path.join(INT_DIR, s[0]) for s in int_shots] + [
            os.path.join(INT_DIR, "plan_L1_cutaway.png"),
            os.path.join(INT_DIR, "plan_L2_cutaway.png"),
            os.path.join(INT_DIR, "plan_L3_cutaway.png"),
        ],
    }
    with open(INSP_JSON, "w", encoding="utf-8") as f:
        json.dump(insp, f, indent=2)
    print(f"[DONE] Wrote {INSP_JSON} | SHA-256={insp['sha256']} | ext={len(insp['exterior_renders'])} int={len(insp['interior_renders'])}")


if __name__ == "__main__":
    main()
