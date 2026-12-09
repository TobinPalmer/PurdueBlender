"""
Fresh-open verification and Cycles Metal GPU render suite for:
  R190 McCutcheon Hall (mccutcheon_hall) — second_pass revision_r01
"""

import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

REPO_ROOT = Path(__file__).resolve().parents[4]
ASSET_PATH = REPO_ROOT / "modular" / "buildings" / "mccutcheon_hall.blend"
OUT_DIR = Path(__file__).resolve().parent

CX = -5.939
CY = -0.651
THETA = math.radians(0.3264)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def W(u: float, v: float, z: float) -> Vector:
    return Vector((CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_asset() -> dict:
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    scene = bpy.context.scene
    coll = bpy.data.collections.get("Asset_mccutcheon_hall")
    root = bpy.data.objects.get("AssetRoot_mccutcheon_hall")

    unpacked = [im.name for im in bpy.data.images if im.packed_file is None]
    libs = [l.filepath for l in bpy.data.libraries]

    # Compute overall bounds & mesh stats
    xs, ys, zs = [], [], []
    total_verts = 0
    total_faces = 0
    zero_area_faces = 0
    mesh_objs = []
    for o in coll.all_objects:
        if o.type == "MESH":
            mesh_objs.append(o.name)
            me = o.data
            total_verts += len(me.vertices)
            total_faces += len(me.polygons)
            for p in me.polygons:
                if p.area < 1e-8:
                    zero_area_faces += 1
            for b in o.bound_box:
                p = o.matrix_world @ Vector(b)
                xs.append(p.x); ys.append(p.y); zs.append(p.z)

    # Check zero flat shaders (every material uses a texture or procedural noise/bump/emission/glass)
    flat_mats = []
    for mat in bpy.data.materials:
        if not mat.node_tree:
            flat_mats.append(mat.name)
            continue
        types = {n.type for n in mat.node_tree.nodes}
        if not (types & {"TEX_IMAGE", "TEX_NOISE", "TEX_BRICK", "BUMP", "BSDF_GLASS"}):
            # Allow physically clear Principled glass with alpha < 0.5
            bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf and bsdf.inputs["Alpha"].default_value < 0.5:
                continue
            flat_mats.append(mat.name)

    report = {
        "building_id": "mccutcheon_hall",
        "revision": "revision_r01",
        "verified_utc": datetime.now(timezone.utc).isoformat(),
        "blender_version": bpy.app.version_string,
        "asset_path": "modular/buildings/mccutcheon_hall.blend",
        "asset_size_bytes": ASSET_PATH.stat().st_size,
        "asset_sha256": sha256_file(ASSET_PATH),
        "scene_name": scene.name,
        "collection_name": coll.name if coll else None,
        "root_name": root.name if root else None,
        "root_location": list(root.location) if root else None,
        "root_scale": list(root.scale) if root else None,
        "object_count": len(coll.all_objects) if coll else 0,
        "mesh_objects": sorted(mesh_objs),
        "total_vertices": total_verts,
        "total_faces": total_faces,
        "zero_area_faces": zero_area_faces,
        "packed_images": len(bpy.data.images),
        "unpacked_images": unpacked,
        "external_libraries": libs,
        "flat_materials": flat_mats,
        "bounds_local_m": {
            "x": [round(min(xs), 3), round(max(xs), 3)],
            "y": [round(min(ys), 3), round(max(ys), 3)],
            "z": [round(min(zs), 3), round(max(zs), 3)],
        },
        "gates": {
            "fresh_open_ok": True,
            "scene_match": scene.name == "Building_mccutcheon_hall",
            "collection_match": coll is not None,
            "root_at_origin": root is not None and tuple(root.location) == (0.0, 0.0, 0.0),
            "zero_unpacked_images": len(unpacked) == 0,
            "zero_external_libraries": len(libs) == 0,
            "zero_flat_materials": len(flat_mats) == 0,
        },
    }
    return report


def setup_render_env():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.refresh_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.use_denoising = True
    scene.cycles.samples = 40
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    # Temporary neutral daylight context ground plane (NOT saved to .blend!)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=240.0)
    me = bpy.data.meshes.new("_Tmp_Render_Ground")
    bm.to_mesh(me)
    bm.free()
    mat = bpy.data.materials.new("_Tmp_Grass_Ground")
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.16, 0.23, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(mat)
    gobj = bpy.data.objects.new("_Tmp_Render_Ground", me)
    gobj.location = (CX, CY, -0.02)
    scene.collection.objects.link(gobj)

    cam_data = bpy.data.cameras.new("_Tmp_Cam")
    cam_obj = bpy.data.objects.new("_Tmp_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return scene, cam_obj, gobj


def set_sky_sun(elev_deg: float, rot_deg: float, strength: float = 0.10):
    nt = bpy.context.scene.world.node_tree
    for n in nt.nodes:
        if n.type == "TEX_SKY":
            n.sun_elevation = math.radians(elev_deg)
            n.sun_rotation = math.radians(rot_deg)
        elif n.type == "BACKGROUND":
            n.inputs["Strength"].default_value = strength


def render_view(scene, cam, fname: str, loc_uvz, tgt_uvz, lens: float = 28.0,
                sun_elev=38.0, sun_rot=135.0, samples=40, exposure=0.0, ortho_scale=None):
    set_sky_sun(sun_elev, sun_rot)
    scene.view_settings.exposure = exposure
    scene.cycles.samples = samples
    cam.data.clip_start = 0.1
    cam.data.clip_end = 1000.0
    if ortho_scale is not None:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lens

    p_loc = W(*loc_uvz)
    p_tgt = W(*tgt_uvz)
    cam.location = p_loc
    direction = p_tgt - p_loc
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    out_path = OUT_DIR / fname
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    print(f"[RENDER] {fname}")


def add_bisect_cutaway(z_cut: float):
    """Add temporary Boolean/Bisect clean horizontal slice across building meshes (NOT saved!)."""
    # Create a clean large cutter box from z_cut .. +40.0
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    me = bpy.data.meshes.new("_Tmp_CutBox")
    bm.to_mesh(me); bm.free()
    cutter = bpy.data.objects.new("_Tmp_CutBox", me)
    cutter.location = (CX, CY, 0.5 * (z_cut + 35.0))
    cutter.scale = (160.0, 160.0, 35.0 - z_cut)
    cutter.hide_render = True
    cutter.hide_viewport = True
    bpy.context.scene.collection.objects.link(cutter)

    mods = []
    for o in bpy.data.collections["Asset_mccutcheon_hall"].all_objects:
        if o.type == "MESH":
            m = o.modifiers.new("_Tmp_Cut", "BOOLEAN")
            m.operation = "DIFFERENCE"
            m.solver = "FLOAT"
            m.object = cutter
            mods.append((o, m))
    return cutter, mods


def remove_bisect_cutaway(cutter, mods):
    for o, m in mods:
        o.modifiers.remove(m)
    bpy.data.objects.remove(cutter, do_unlink=True)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    report = verify_asset()
    print(json.dumps(report["gates"], indent=2))
    print("Bounds:", report["bounds_local_m"], "SHA-256:", report["asset_sha256"])

    scene, cam, gobj = setup_render_env()
    rendered = []

    # ---- EXTERIOR VIEWS (10 views matching all 4 faces, obliques, aerial & closeups) ----
    ext_views = [
        ("ext_01_west_hero_frontal.png",         (-78.0,   0.0,  2.4), (-12.0,  0.0, 11.0), 26.0, 34.0, 240.0, 48, 0.0, None),
        ("ext_02_sw_hero_oblique.png",           (-76.0, -76.0, 18.0), (  0.0, -2.0,  9.5), 32.0, 36.0, 215.0, 48, 0.0, None),
        ("ext_03_nw_hero_oblique.png",           (-76.0,  76.0, 18.0), (  0.0,  2.0,  9.5), 32.0, 36.0, 305.0, 48, 0.0, None),
        ("ext_04_south_frontal.png",             (  0.0, -88.0,  3.0), (  0.0,-36.0, 12.0), 32.0, 36.0, 195.0, 40, 0.0, None),
        ("ext_05_north_frontal.png",             (  0.0,  88.0,  3.0), (  0.0, 36.0, 12.0), 32.0, 36.0, 345.0, 40, 0.0, None),
        ("ext_06_east_ne_oblique.png",           ( 82.0,  64.0, 14.0), ( 12.0,  0.0,  8.5), 32.0, 36.0,  55.0, 48, 0.0, None),
        ("ext_07_aerial_topdown.png",            (  2.0,   0.0,120.0), (  2.0,  0.0,  0.0), 35.0, 48.0, 210.0, 40, 0.0, 122.0),
        ("ext_08_aerial_sw_iso.png",             (-85.0, -85.0, 62.0), (  2.0,  0.0,  6.0), 34.0, 40.0, 225.0, 48, 0.0, None),
        ("ext_09_closeup_west_solar_screen.png", (-46.0,   0.0,  2.5), (-24.0,  0.0,  3.4), 38.0, 30.0, 245.0, 48, 0.0, None),
        ("ext_10_closeup_nw_entrance_sign.png",  (-47.5,  30.0,  2.3), (-24.5, 29.0,  3.4), 30.0, 30.0, 245.0, 48, 0.0, None),
    ]
    for v in ext_views:
        render_view(scene, cam, *v)
        rendered.append(v[0])

    # ---- INTERIOR VIEWS (12 room-by-room views across Commons + 8-Story Towers) ----
    int_views = [
        ("int_01_nw_lobby_front_desk.png",         (-17.8,  27.2,  2.25), (-11.8,  21.4, 1.75), 24.0, 35.0, 240.0, 48, 0.8, None),
        ("int_02_grand_lounge_solar_screen.png",   (-14.0,  -4.8,  2.40), (-21.8,   1.5, 1.85), 24.0, 28.0, 260.0, 56, 0.7, None),
        ("int_03_piano_study_lounge.png",          (-18.0,   8.2,  2.40), (-11.0,  15.2, 1.55), 24.0, 32.0, 240.0, 48, 0.8, None),
        ("int_04_rec_room_billiards_pingpong.png", ( -8.0, -17.0,  2.55), (-18.5, -11.5, 1.45), 24.0, 32.0, 240.0, 56, 0.8, None),
        ("int_05_computer_lab.png",                (  4.8,   7.8,  2.35), ( -2.2,  15.0, 1.45), 24.0, 32.0, 240.0, 48, 0.8, None),
        ("int_06_kitchenette_cafe.png",            ( -4.2,  -4.8,  2.35), (  1.5,   4.8, 1.65), 24.0, 32.0, 240.0, 48, 0.8, None),
        ("int_07_central_laundry.png",             ( 27.8,  17.5,  2.35), ( 16.5,  11.8, 1.50), 24.0, 32.0, 240.0, 48, 0.8, None),
        ("int_08_tower_corridor_elevators.png",    ( -9.5,  36.9,  6.95), (  2.0,  35.0, 6.60), 24.0, 32.0, 240.0, 48, 0.9, None),
        ("int_09_double_dorm_room.png",            (-13.65, 38.45, 6.85), (-13.65, 42.30, 6.20), 21.0, 32.0, 240.0, 56, 0.9, None),
        ("int_10_community_restroom_showers.png",  (  1.2,  35.4,  6.95), (  2.2,  32.0, 6.35), 22.0, 32.0, 240.0, 48, 0.9, None),
        ("int_11_dorm_built_in_closets.png",       (-13.65, 42.05, 6.85), (-13.65, 38.20, 6.25), 21.0, 32.0, 240.0, 56, 0.9, None),
        ("int_12_elevator_lobby.png",              ( -2.05, 37.30, 6.85), ( -2.05, 34.00, 6.45), 22.0, 32.0, 240.0, 48, 0.9, None),
    ]
    for v in int_views:
        render_view(scene, cam, *v)
        rendered.append(v[0])

    # ---- ARCHITECTURAL CUTAWAYS (2 clean high-angle cutaway renders!) ----
    # 1. Central Commons + Courtyards Floorplan Cutaway (sliced cleanly at Z = 3.20 m)
    cutter, mods = add_bisect_cutaway(3.20)
    render_view(scene, cam, "cut_01_commons_floorplan_cutaway.png",
                (-56.0, -56.0, 48.0), (2.0, 0.0, 1.0), 34.0, 50.0, 210.0, 48, 0.3, None)
    rendered.append("cut_01_commons_floorplan_cutaway.png")
    remove_bisect_cutaway(cutter, mods)

    # 2. North Tower Floor 3 Cutaway (sliced cleanly at Z = 7.45 m, showing all 28 dorms, corridor, elevators, stairs, restroom!)
    cutter, mods = add_bisect_cutaway(7.45)
    render_view(scene, cam, "cut_02_tower_floors_cutaway.png",
                (-38.0, -10.0, 38.0), (0.0, 36.9, 5.5), 34.0, 50.0, 210.0, 48, 0.3, None)
    rendered.append("cut_02_tower_floors_cutaway.png")
    remove_bisect_cutaway(cutter, mods)

    report["rendered_views"] = rendered
    with open(OUT_DIR / "metadata.json", "w") as f:
        json.dump(report, f, indent=2)
    print(f"[DONE] Verified & rendered {len(rendered)} views to {OUT_DIR}")


if __name__ == "__main__":
    main()
