import bpy
import os
import json
import math
import hashlib
from mathutils import Vector

ASSET_ID = "massing_islamic_societyof_greater_lafayette_0130012"
BLEND_PATH = f"modular/buildings/{ASSET_ID}.blend"
REV_DIR = f"audit/{ASSET_ID}/second_pass/revision_r02"
EXT_DIR = os.path.join(REV_DIR, "renders")
INT_DIR = os.path.join(REV_DIR, "renders_interior")
INSP_JSON = os.path.join(REV_DIR, "inspection.json")

# Exact ISGL UV -> Campus World Frame
OX, OY = -441.815911, -224.345195
UX, UY = 0.999556, -0.029810
VX, VY = 0.029810, 0.999556

def uvz(u, v, z):
    return Vector((OX + u * UX + v * VX, OY + u * UY + v * VY, z))

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def setup_world_and_cycles(scene, exposure=0.0, samples=32, res=(840, 560)):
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

    # Neutral physical daylight sky (exact verifier standard!)
    world = bpy.data.worlds.new("ISGL_Review_World")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.16
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(42.0)
    sky.sun_rotation = math.radians(235.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

def add_ground_plane(scene):
    # Subtle matte neutral context ground plane strictly below Z=-0.004 (temporary render-only)
    mesh = bpy.data.meshes.new("_TempGroundMesh")
    obj = bpy.data.objects.new("_TempGround", mesh)
    scene.collection.objects.link(obj)
    cx, cy, _ = uvz(11.0, 10.5, 0.0)
    sz = 90.0
    verts = [(cx - sz, cy - sz, -0.004), (cx + sz, cy - sz, -0.004),
             (cx + sz, cy + sz, -0.004), (cx - sz, cy + sz, -0.004)]
    mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
    mat = bpy.data.materials.new("_TempGroundMat")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.15, 0.13, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.95
    obj.data.materials.append(mat)
    return obj

def make_camera(scene, name, loc, target, lens=32.0, ortho=False, ortho_scale=30.0):
    cd = bpy.data.cameras.new(name)
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    else:
        cd.type = "PERSP"
        cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 500.0
    co = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(co)
    co.location = loc
    direction = (target - loc).normalized()
    if abs(direction.z) > 0.999:
        # top-down camera aligned with +V (North) up!
        ang = math.atan2(UY, UX)
        co.rotation_euler = (0.0, 0.0, ang)
    else:
        co.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = co
    return co

def render_shot(scene, out_path, loc, target, lens=32.0, ortho=False, ortho_scale=30.0):
    cam = make_camera(scene, "_TempCam", loc, target, lens=lens, ortho=ortho, ortho_scale=ortho_scale)
    scene.render.filepath = os.path.abspath(out_path)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

def render_cutaway_plan(blend_path, out_path, z_min, z_max, keep_stairs=False):
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    scene = bpy.context.scene
    setup_world_and_cycles(scene, exposure=0.20, samples=28, res=(840, 840))
    # Bisect every mesh object cleanly between z_min and z_max!
    import bmesh
    for obj in list(bpy.data.objects):
        if obj.type != "MESH":
            continue
        if keep_stairs and "IntStair" in obj.name:
            continue
        if "ExtRoof" in obj.name or "ExtTrim_CreamTrim" in obj.name:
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
    # Add subtle flat plan fill sun overhead so floor layouts read clearly
    render_shot(scene, out_path, uvz(10.8, 10.5, 28.0), uvz(10.8, 10.5, 0.0), ortho=True, ortho_scale=25.5)

def main():
    os.makedirs(EXT_DIR, exist_ok=True)
    os.makedirs(INT_DIR, exist_ok=True)

    # 1. EXTERIOR RENDERS (12 views under neutral daylight, exposure=0.0)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    setup_world_and_cycles(scene, exposure=0.0, samples=26, res=(840, 560))
    add_ground_plane(scene)

    ext_shots = [
        ("northeast.png",           uvz(35.0, 35.0, 8.5), uvz(15.0, 15.0, 4.2), 32.0, False, 0),
        ("matched_south_front.png", uvz(10.5, -18.5, 2.3), uvz(10.5, 1.0, 4.2), 30.0, False, 0),
        ("matched_sw_gazebo.png",   uvz(-13.5, -13.5, 2.2), uvz(6.0, 6.0, 3.8), 28.0, False, 0),
        ("matched_se_oblique.png",  uvz(36.0, -11.5, 2.4), uvz(16.5, 8.5, 4.6), 30.0, False, 0),
        ("matched_west_russell.png",uvz(-17.5, 10.0, 2.3), uvz(1.0, 10.0, 4.2), 28.0, False, 0),
        ("matched_nw_oblique.png",  uvz(-14.5, 31.0, 2.8), uvz(9.5, 14.0, 4.2), 30.0, False, 0),
        ("matched_roof_aerial.png", uvz(-9.0, -12.0, 26.0), uvz(11.5, 11.0, 3.5), 32.0, False, 0),
        ("south.png",               uvz(10.8, -26.0, 4.5), uvz(10.8, 0.0, 4.5), 36.0, False, 0),
        ("west.png",                uvz(-26.0, 10.5, 4.5), uvz(0.0, 10.5, 4.5), 36.0, False, 0),
        ("east.png",                uvz(46.0, 10.5, 4.5), uvz(22.0, 10.5, 4.5), 36.0, False, 0),
        ("north.png",               uvz(11.0, 46.0, 4.5), uvz(11.0, 21.0, 4.5), 36.0, False, 0),
        ("roof.png",                uvz(10.0, 10.0, 34.0), uvz(10.0, 10.0, 0.0), 32.0, True, 30.0),
    ]
    for fname, loc, tgt, lens, ortho, oscl in ext_shots:
        out = os.path.join(EXT_DIR, fname)
        render_shot(scene, out, loc, tgt, lens=lens, ortho=ortho, ortho_scale=oscl)
        print(f"[EXT] Rendered {fname}")

    # 2. INTERIOR EYE-LEVEL RENDERS (8 rooms, 100% native lighting, exposure=0.25)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    setup_world_and_cycles(scene, exposure=0.25, samples=26, res=(840, 560))

    int_shots = [
        ("int_L1_foyer_shoe_stair.png",     uvz(1.25, 5.20, 1.55), uvz(5.60, 8.80, 1.55), 22.0),
        ("int_L1_foyer_sw_corner.png",      uvz(5.80, 6.20, 1.50), uvz(3.20, 3.60, 1.35), 22.0),
        ("int_L1_main_prayer_hall.png",     uvz(9.20, 5.60, 1.60), uvz(17.60, 14.14, 1.65), 22.0),
        ("int_L1_prayer_sw_beams.png",      uvz(16.80, 12.20, 1.70), uvz(8.50, 3.20, 1.95), 22.0),
        ("int_L1_wudu_room.png",            uvz(1.00, 11.10, 1.55), uvz(4.20, 14.30, 0.72), 20.0),
        ("int_L1_restroom.png",             uvz(1.15, 17.85, 1.55), uvz(5.20, 16.50, 1.15), 20.0),
        ("int_L1_annex_iftar_kitchen.png",  uvz(20.60, 13.40, 1.65), uvz(16.80, 19.20, 1.30), 22.0),
        ("int_L2_womens_gallery.png",       uvz(10.65, 5.30, 5.15), uvz(17.60, 14.14, 5.10), 20.0),
        ("int_L2_mashrabiya_niche.png",     uvz(13.80, 7.20, 5.10), uvz(10.22, 6.80, 5.00), 22.0),
        ("int_L2_classroom.png",            uvz(8.80, 1.40, 5.15), uvz(3.60, 5.60, 4.95), 22.0),
        ("int_L2_library_imam.png",         uvz(1.10, 19.60, 5.15), uvz(4.80, 18.60, 4.95), 22.0),
        ("int_L2_imam_office.png",          uvz(8.55, 14.85, 5.15), uvz(8.55, 19.80, 4.95), 22.0),
    ]
    for fname, loc, tgt, lens in int_shots:
        out = os.path.join(INT_DIR, fname)
        render_shot(scene, out, loc, tgt, lens=lens)
        print(f"[INT] Rendered {fname}")

    # 3. ORTHOGRAPHIC FLOOR-PLAN CUTAWAYS (L1 & L2!)
    render_cutaway_plan(BLEND_PATH, os.path.join(INT_DIR, "plan_L1_cutaway.png"), None, 2.95, keep_stairs=False)
    print("[INT] Rendered plan_L1_cutaway.png")
    render_cutaway_plan(BLEND_PATH, os.path.join(INT_DIR, "plan_L2_cutaway.png"), 3.50, 6.15, keep_stairs=True)
    print("[INT] Rendered plan_L2_cutaway.png")

    # Write synchronized inspection.json
    insp = {
        "asset_id": ASSET_ID,
        "blend_path": BLEND_PATH,
        "sha256": sha256_file(BLEND_PATH),
        "revision": "r02",
        "exterior_renders": [os.path.join(EXT_DIR, s[0]) for s in ext_shots],
        "interior_renders": [os.path.join(INT_DIR, s[0]) for s in int_shots] + [
            os.path.join(INT_DIR, "plan_L1_cutaway.png"),
            os.path.join(INT_DIR, "plan_L2_cutaway.png"),
        ],
    }
    with open(INSP_JSON, "w", encoding="utf-8") as f:
        json.dump(insp, f, indent=2)
    print(f"[DONE] Wrote {INSP_JSON} | SHA-256={insp['sha256']}")

if __name__ == "__main__":
    main()
