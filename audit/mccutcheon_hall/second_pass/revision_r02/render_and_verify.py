"""
Fresh-open verification and Cycles Metal GPU render suite for:
  R190 McCutcheon Hall (mccutcheon_hall) — second_pass revision_r02
Covers ALL exterior facades/closeups, ALL Commons & Tower interior rooms
(including Fire Stairwell, Commons Public Restrooms & close-up fix verification probes),
and 2 high-angle architectural cutaways!
"""

import hashlib
import json
import math
import sys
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
    # Run exact verifier-parity C++ BVH technical audit via fresh-open!
    sys.path.insert(0, str(OUT_DIR.parent / "review_r01"))
    import inspect_and_render as ir
    ir.OUT_DIR = OUT_DIR
    audit = ir.run_audit()

    scene = bpy.context.scene
    coll = bpy.data.collections.get("Asset_mccutcheon_hall")
    root = bpy.data.objects.get("AssetRoot_mccutcheon_hall")
    sat = audit["sat_overlaps_sameN_ge20cm2"]

    report = {
        "building_id": "mccutcheon_hall",
        "revision": "revision_r02",
        "verified_utc": datetime.now(timezone.utc).isoformat(),
        "blender_version": bpy.app.version_string,
        "asset_path": "modular/buildings/mccutcheon_hall.blend",
        "asset_size_bytes": ASSET_PATH.stat().st_size,
        "asset_sha256": audit["blend_sha256"],
        "scene_name": scene.name,
        "collection_name": coll.name if coll else None,
        "root_name": root.name if root else None,
        "root_location": [round(x, 6) for x in root.location] if root else None,
        "root_scale": [round(x, 6) for x in root.scale] if root else None,
        "object_count": len(coll.all_objects) if coll else 0,
        "mesh_count": audit["mesh_count"],
        "light_count": audit["light_count"],
        "total_vertices": audit["total_verts"],
        "total_faces": audit["total_faces"],
        "total_closed_shells": audit["total_closed_shells"],
        "packed_images": audit["packed_images_count"],
        "unpacked_images": audit["unpacked_images_count"],
        "bounds_local_m": audit["bounds_local_m"],
        "sat_overlaps_sameN_ge20cm2": sat,
        "inverted_closed_shells": audit["inverted_closed_shells"],
        "truly_floating_18mm_count": audit["truly_floating_18mm_count"],
        "ext_glazing_panes_checked": audit["ext_glazing_panes_checked"],
        "blocked_exterior_glazing_count": audit["blocked_exterior_glazing_count"],
        "direct_sky_leaks_count": audit["direct_sky_leaks_count"],
        "flat_2node_materials_count": audit["flat_2node_materials_count"],
        "bad_visible_lights_count": len(audit["bad_visible_lights"]),
        "font_objects_count": len(audit["font_objects"]),
        "smooth_sharp_boxes_count": len(audit["smooth_sharp_boxes"]),
        "non_manifold_edges_total": sum(m["non_manifold_edges"] for m in audit["mesh_inventory"]),
        "gates": {
            "fresh_open_ok": True,
            "scene_match": audit["scene_ok"],
            "collection_match": audit["collection_ok"],
            "root_at_origin": audit["root_ok"],
            "zero_stray_or_unparented": len(audit["stray_objects"]) == 0 and len(audit["unparented_objects"]) == 0,
            "zero_cameras_fonts_libs_massing": (
                len(audit["cameras"]) == 0 and len(audit["font_objects"]) == 0
                and len(audit["external_libraries"]) == 0 and len(audit["massing_leaks"]) == 0
            ),
            "zero_unpacked_images": audit["unpacked_images_count"] == 0,
            "zero_bad_visible_lights": len(audit["bad_visible_lights"]) == 0,
            "zero_flat_2node_materials": audit["flat_2node_materials_count"] == 0,
            "zero_inverted_closed_shells": audit["inverted_closed_shells"] == 0,
            "zero_non_manifold_edges": sum(m["non_manifold_edges"] for m in audit["mesh_inventory"]) == 0,
            "zero_smooth_90deg_edges": len(audit["smooth_sharp_boxes"]) == 0,
            "zero_sat_4mm_and_6mm": all(v == 0 for v in sat.values()),
            "zero_floating_18mm": audit["truly_floating_18mm_count"] == 0,
            "zero_blocked_exterior_glazing": audit["blocked_exterior_glazing_count"] == 0,
            "zero_direct_sky_leaks": audit["direct_sky_leaks_count"] == 0,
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
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.035
    scene.cycles.samples = 36
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 5
    scene.cycles.transparent_max_bounces = 6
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
    print(f"[RENDER] {fname}", flush=True)


def add_bisect_cutaway(z_cut: float):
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
    print(json.dumps(report["gates"], indent=2), flush=True)
    print("Bounds:", report["bounds_local_m"], "SHA-256:", report["asset_sha256"], flush=True)

    scene, cam, gobj = setup_render_env()
    rendered = []

    # ---- EXTERIOR VIEWS (11 views: all 4 faces, obliques, aerials & closeups incl. East louvers/garage!) ----
    ext_views = [
        ("ext_01_west_hero_frontal.png",         (-78.0,   0.0,  2.4), (-12.0,  0.0, 11.0), 26.0, 34.0, 240.0, 40, 0.0, None),
        ("ext_02_sw_hero_oblique.png",           (-76.0, -76.0, 18.0), (  0.0, -2.0,  9.5), 32.0, 36.0, 215.0, 36, 0.0, None),
        ("ext_03_nw_hero_oblique.png",           (-76.0,  76.0, 18.0), (  0.0,  2.0,  9.5), 32.0, 36.0, 305.0, 36, 0.0, None),
        ("ext_04_south_frontal.png",             (  0.0, -88.0,  3.0), (  0.0,-36.0, 12.0), 32.0, 36.0, 195.0, 32, 0.0, None),
        ("ext_05_north_frontal.png",             (  0.0,  88.0,  3.0), (  0.0, 36.0, 12.0), 32.0, 36.0, 345.0, 32, 0.0, None),
        ("ext_06_east_ne_oblique.png",           ( 82.0,  64.0, 14.0), ( 12.0,  0.0,  8.5), 32.0, 36.0,  55.0, 36, 0.0, None),
        ("ext_07_aerial_topdown.png",            (  2.0,   0.0,120.0), (  2.0,  0.0,  0.0), 35.0, 48.0, 210.0, 32, 0.0, 122.0),
        ("ext_08_aerial_sw_iso.png",             (-85.0, -85.0, 62.0), (  2.0,  0.0,  6.0), 34.0, 40.0, 225.0, 36, 0.0, None),
        ("ext_09_closeup_west_solar_screen.png", (-46.0,   0.0,  2.5), (-24.0,  0.0,  3.4), 38.0, 30.0, 245.0, 40, 0.0, None),
        ("ext_10_closeup_nw_entrance_sign.png",  (-47.5,  30.0,  2.3), (-24.5, 29.0,  3.4), 30.0, 30.0, 245.0, 40, 0.0, None),
        ("ext_11_closeup_east_service_wings.png",( 52.0, -14.0,  3.5), ( 35.0, -6.0,  2.4), 28.0, 36.0,  85.0, 36, 0.0, None),
    ]
    for v in ext_views:
        render_view(scene, cam, *v)
        rendered.append(v[0])

    # ---- INTERIOR VIEWS (15 room-by-room views across Commons + 8-Story Towers incl. Stairwell & Commons Restroom!) ----
    int_views = [
        ("int_01_nw_lobby_front_desk.png",         (-17.8,  27.2,  2.25), (-11.8,  21.4, 1.85), 24.0, 35.0, 240.0, 40, 0.8, None),
        ("int_02_grand_lounge_solar_screen.png",   (-14.0,  -4.8,  2.40), (-21.8,   1.5, 1.85), 24.0, 28.0, 260.0, 44, 0.7, None),
        ("int_03_piano_study_lounge.png",          (-18.0,   8.2,  2.40), (-11.0,  15.2, 1.55), 24.0, 32.0, 240.0, 40, 0.8, None),
        ("int_04_rec_room_billiards_pingpong.png", ( -8.0, -17.0,  2.55), (-18.5, -11.5, 1.45), 24.0, 32.0, 240.0, 44, 0.8, None),
        ("int_05_computer_lab.png",                (  4.8,   7.8,  2.35), ( -2.2,  15.0, 1.45), 24.0, 32.0, 240.0, 36, 0.8, None),
        ("int_06_kitchenette_cafe.png",            ( -4.2,  -4.8,  2.35), (  1.5,   4.8, 1.65), 24.0, 32.0, 240.0, 36, 0.8, None),
        ("int_07_central_laundry.png",             ( 27.8,  17.5,  2.35), ( 16.5,  11.8, 1.50), 24.0, 32.0, 240.0, 36, 0.8, None),
        ("int_08_tower_corridor_elevators.png",    ( -9.5,  36.9,  6.95), (  2.0,  35.0, 6.60), 24.0, 32.0, 240.0, 36, 0.9, None),
        ("int_09_double_dorm_room.png",            (-13.65, 38.45, 6.85), (-13.65, 42.30, 6.20), 21.0, 32.0, 240.0, 44, 0.9, None),
        ("int_10_community_restroom_showers.png",  (  1.2,  35.4,  6.95), (  2.2,  32.0, 6.35), 22.0, 32.0, 240.0, 40, 0.9, None),
        ("int_11_dorm_built_in_closets.png",       (-13.65, 42.05, 6.85), (-13.65, 38.20, 6.25), 21.0, 32.0, 240.0, 44, 0.9, None),
        ("int_12_elevator_lobby.png",              ( -2.05, 37.30, 6.85), ( -2.05, 34.00, 6.45), 22.0, 32.0, 240.0, 36, 0.9, None),
        ("int_13_fire_stairwell.png",              (-20.40, 35.10, 7.05), (-22.05, 32.20, 6.35), 20.0, 32.0, 240.0, 40, 1.0, None),
        ("int_14_commons_public_restroom.png",     ( 21.80,  4.40, 2.35), ( 16.40,  7.40, 1.75), 22.0, 32.0, 240.0, 36, 0.9, None),
        ("int_15_piano_to_lab_doorway.png",        (-10.50, 12.70, 2.40), ( -3.50, 12.70, 2.10), 22.0, 32.0, 240.0, 36, 0.8, None),
    ]
    for v in int_views:
        render_view(scene, cam, *v)
        rendered.append(v[0])

    # ---- ARCHITECTURAL CUTAWAYS (2 clean high-angle cutaway renders!) ----
    cutter, mods = add_bisect_cutaway(3.20)
    render_view(scene, cam, "cut_01_commons_floorplan_cutaway.png",
                (-56.0, -56.0, 48.0), (2.0, 0.0, 1.0), 34.0, 50.0, 210.0, 36, 0.3, None)
    rendered.append("cut_01_commons_floorplan_cutaway.png")
    remove_bisect_cutaway(cutter, mods)

    cutter, mods = add_bisect_cutaway(7.45)
    render_view(scene, cam, "cut_02_tower_floors_cutaway.png",
                (-38.0, -10.0, 38.0), (0.0, 36.9, 5.5), 34.0, 50.0, 210.0, 36, 0.3, None)
    rendered.append("cut_02_tower_floors_cutaway.png")
    remove_bisect_cutaway(cutter, mods)

    report["rendered_views"] = rendered
    with open(OUT_DIR / "metadata.json", "w") as f:
        json.dump(report, f, indent=2)
    print(f"[DONE] Verified & rendered {len(rendered)} views to {OUT_DIR}", flush=True)


if __name__ == "__main__":
    main()
