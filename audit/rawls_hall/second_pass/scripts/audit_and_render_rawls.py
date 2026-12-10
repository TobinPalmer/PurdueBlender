"""Fresh-open technical audit & post-save Cycles render suite for Jerry S. Rawls Hall
(rawls_hall, RAWL, Mitchell E. Daniels, Jr. School of Business, kind = detailed LOCAL coords)."""

import hashlib
import json
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SCRIPTS_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\rawls_hall\second_pass\scripts"
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from rawls_core import (
    BUILDING_ID, COLL_NAME, COS_T, ROOT_NAME, SCENE_NAME, SIN_T,
    Z_L1, Z_L2, Z_L3, Z_L4, local_to_uv, uvz_to_local,
)

BLEND_PATH = r"C:\Users\Tobin\Documents\Blender\PurdueMap\modular\buildings\rawls_hall.blend"
OUT_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\rawls_hall\second_pass\r02"
GLAZING_JSON = os.path.join(OUT_DIR, "glazing_manifest.json")
CHECK_JSON = os.path.join(OUT_DIR, "fresh_open_check.json")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def obj_uvz_bounds(obj):
    us, vs, zs = [], [], []
    for v in obj.data.vertices:
        p = obj.matrix_world @ v.co
        u, vv = local_to_uv(p.x, p.y)
        us.append(u); vs.append(vv); zs.append(p.z)
    if not us:
        return None
    return (min(us), max(us), min(vs), max(vs), min(zs), max(zs))


def obj_xyz_bounds(obj):
    xs, ys, zs = [], [], []
    for v in obj.data.vertices:
        p = obj.matrix_world @ v.co
        xs.append(p.x); ys.append(p.y); zs.append(p.z)
    if not xs:
        return None
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def aabb_overlap_3d(b1, b2, tol=0.008):
    return (
        min(b1[1], b2[1]) - max(b1[0], b2[0]) > tol
        and min(b1[3], b2[3]) - max(b1[2], b2[2]) > tol
        and min(b1[5], b2[5]) - max(b1[4], b2[4]) > tol
    )


def run_fresh_open_audit():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    coll = bpy.data.collections.get(COLL_NAME)
    root = bpy.data.objects.get(ROOT_NAME)
    blend_mtime = os.path.getmtime(BLEND_PATH)
    blend_size = os.path.getsize(BLEND_PATH)
    blend_sha = sha256_file(BLEND_PATH)

    mesh_objs = [o for o in coll.objects if o.type == 'MESH'] if coll else []
    light_objs = [o for o in coll.objects if o.type == 'LIGHT'] if coll else []
    leaked_cams = [o.name for o in bpy.data.objects if o.type == 'CAMERA']
    leaked_fonts = [f.name for f in bpy.data.fonts]
    leaked_objs = [o.name for o in bpy.data.objects if coll is None or o.name not in coll.objects]
    unparented = [o.name for o in (coll.objects if coll else []) if o != root and o.parent != root]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.source == 'FILE']
    bad_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]

    # Exact ALL-object local XYZ bounds + Krannert / Wood St. Garage neighbor clearance check
    all_xs, all_ys, all_zs = [], [], []
    krannert_collisions = []
    garage_collisions = []
    for o in mesh_objs:
        b = obj_xyz_bounds(o)
        if not b:
            continue
        all_xs.extend([b[0], b[1]])
        all_ys.extend([b[2], b[3]])
        all_zs.extend([b[4], b[5]])
        # Krannert Building sits at X <= -48.20, Y in [-28.5, +21.3]
        if b[0] < -48.18 and b[3] > -28.5 and b[2] < 21.3:
            krannert_collisions.append({"name": o.name, "x_min": round(b[0], 3)})
        # Wood St. Parking Garage sits South at Y <= -33.8
        if b[2] < -33.75:
            garage_collisions.append({"name": o.name, "y_min": round(b[2], 3)})

    # 3D BVH SAT overlap audit across all structural & interior solids (skip leaf cards & 1-quad panels)
    bounds_map = {}
    bvh_cache = {}
    for o in mesh_objs:
        if "_Leaves" in o.name or o.name.startswith("Glazing_"):
            continue
        if len(o.data.polygons) <= 2:
            continue
        b = obj_uvz_bounds(o)
        if b:
            bounds_map[o.name] = b

    sat_overlaps = []
    names = sorted(bounds_map.keys())
    for i in range(len(names)):
        n1 = names[i]
        b1 = bounds_map[n1]
        for j in range(i + 1, len(names)):
            n2 = names[j]
            b2 = bounds_map[n2]
            if aabb_overlap_3d(b1, b2, tol=0.008):
                if n1 not in bvh_cache:
                    o1 = bpy.data.objects[n1]
                    bvh_cache[n1] = BVHTree.FromPolygons(
                        [o1.matrix_world @ v.co for v in o1.data.vertices],
                        [list(p.vertices) for p in o1.data.polygons],
                    )
                if n2 not in bvh_cache:
                    o2 = bpy.data.objects[n2]
                    bvh_cache[n2] = BVHTree.FromPolygons(
                        [o2.matrix_world @ v.co for v in o2.data.vertices],
                        [list(p.vertices) for p in o2.data.polygons],
                    )
                if bvh_cache[n1].overlap(bvh_cache[n2]):
                    sat_overlaps.append([n1, n2])

    # Bi-directional glazing raycast check (outward + inward must be 100% clear!)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    blocked_glazing = []
    glazing_list = []
    if os.path.exists(GLAZING_JSON):
        with open(GLAZING_JSON, "r", encoding="utf-8") as f:
            glazing_list = json.load(f)
    for g in glazing_list:
        c_uvz = g["center_uvz"]
        out_uv = g["out_uv"]
        c_loc = uvz_to_local(*c_uvz)
        d_out = Vector((out_uv[0] * COS_T - out_uv[1] * SIN_T, out_uv[0] * SIN_T + out_uv[1] * COS_T, 0.0)).normalized()
        for dir_lbl, d_vec, max_dist in (("out", d_out, 1.4), ("in", -d_out, 0.85)):
            orig = c_loc + d_vec * 0.06
            hit, loc, norm, idx, obj, mat = scene.ray_cast(depsgraph, orig, d_vec, distance=max_dist)
            if hit and obj and obj.name != g["name"] and not obj.name.startswith("Glazing_"):
                blocked_glazing.append({
                    "pane": g["name"], "dir": dir_lbl,
                    "blocker": obj.name, "dist_m": round((loc - orig).length, 3),
                })

    root_ok = (root is not None and root.type == 'EMPTY' and root.location.length < 1e-6 and len(unparented) == 0)
    pass_all = (
        scene.name == SCENE_NAME
        and coll is not None
        and root_ok
        and len(leaked_cams) == 0
        and len(leaked_fonts) == 0
        and len(leaked_objs) == 0
        and len(unpacked_imgs) == 0
        and len(bad_lights) == 0
        and len(krannert_collisions) == 0
        and len(garage_collisions) == 0
        and len(sat_overlaps) == 0
        and len(blocked_glazing) == 0
    )

    report = {
        "building_id": BUILDING_ID,
        "blend_path": BLEND_PATH,
        "blend_size_bytes": blend_size,
        "blend_sha256": blend_sha,
        "blend_mtime": blend_mtime,
        "scene_name": scene.name,
        "collection_name": coll.name if coll else None,
        "root_name": root.name if root else None,
        "root_ok": root_ok,
        "mesh_count": len(mesh_objs),
        "light_count": len(light_objs),
        "packed_images": len(bpy.data.images),
        "glazing_panes": len(glazing_list),
        "bounds_local_xyz_m": {
            "x_min": round(min(all_xs), 3), "x_max": round(max(all_xs), 3),
            "y_min": round(min(all_ys), 3), "y_max": round(max(all_ys), 3),
            "z_min": round(min(all_zs), 3), "z_max": round(max(all_zs), 3),
        } if all_xs else {},
        "leaked_cameras": leaked_cams,
        "leaked_fonts": leaked_fonts,
        "leaked_objects": leaked_objs,
        "unparented_objects": unparented,
        "unpacked_images": unpacked_imgs,
        "bad_lights": bad_lights,
        "krannert_collisions": krannert_collisions,
        "garage_collisions": garage_collisions,
        "sat_overlap_count": len(sat_overlaps),
        "sat_overlaps": sat_overlaps[:40],
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing": blocked_glazing[:40],
        "PASS_ALL": pass_all,
    }
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(CHECK_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"AUDIT PASS_ALL={pass_all} | SAT={len(sat_overlaps)} | BlockedGlazing={len(blocked_glazing)} | Krannert={len(krannert_collisions)} | Unpacked={len(unpacked_imgs)} | BadLights={len(bad_lights)} | RootOK={root_ok}")
    if sat_overlaps:
        print("  SAT overlaps:", sat_overlaps[:25])
    if blocked_glazing:
        print("  Blocked glazing:", blocked_glazing[:25])
    if krannert_collisions:
        print("  Krannert collisions:", krannert_collisions[:10])
    return report


def _setup_render_env(scene, is_interior=False):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'OPTIX'
        prefs.get_devices()
        gpus = [d for d in prefs.devices if d.type == 'OPTIX']
        if gpus:
            for d in prefs.devices:
                d.use = (d.type == 'OPTIX')
            scene.cycles.device = 'GPU'
    except Exception:
        scene.cycles.device = 'CPU'
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.samples = 24 if is_interior else 20
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.transmission_bounces = 5
    scene.render.resolution_x = 1152
    scene.render.resolution_y = 684
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = 0.25 if is_interior else -0.15

    world = scene.world or bpy.data.worlds.new("AuditSky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_intensity = 0.28
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(140.0)
    bg.inputs["Strength"].default_value = 0.22 if is_interior else 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def _aim_cam(cam_obj, pos_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    pw = uvz_to_local(*pos_uvz)
    tw = uvz_to_local(*tgt_uvz)
    cam_obj.location = pw
    direction = (tw - pw).normalized()
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    cam_obj.data.clip_end = 500.0
    if ortho_scale is not None:
        cam_obj.data.type = 'ORTHO'
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = 'PERSP'
        cam_obj.data.lens = lens


def _add_temp_surround_turf(scene):
    """Temporary wide matte campus turf ground plane used ONLY during rendering (never saved to .blend!)
    to eliminate any dark outer-space void around the site apron or out windows."""
    me = bpy.data.meshes.new("TempRenderTurf")
    bm = bmesh.new()
    s = 220.0
    pts = [uvz_to_local(-s, -s, -0.055), uvz_to_local(s, -s, -0.055),
           uvz_to_local(s, s, -0.055), uvz_to_local(-s, s, -0.055)]
    bm.faces.new([bm.verts.new(p) for p in pts])
    bm.to_mesh(me)
    bm.free()
    mat = bpy.data.materials.new("TempTurfMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.072, 0.168, 0.046, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    obj = bpy.data.objects.new("TempRenderTurf", me)
    obj.data.materials.append(mat)
    scene.collection.objects.link(obj)
    return obj


def render_all_views():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    _add_temp_surround_turf(scene)
    cam_data = bpy.data.cameras.new("TempAuditCam")
    cam_obj = bpy.data.objects.new("TempAuditCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # --- 11 EXTERIOR VIEWS (matching all GSV skyward angles + aerials + uncropped top ortho!) ---
    _setup_render_env(scene, is_interior=False)
    ext_views = [
        ("ext_01_nw_hero_state_grant", (-56.0, 46.0, 8.5), (-8.0, 6.0, 12.0), 27.0, None),
        ("ext_02_nw_entry_lintel_closeup", (-36.0, 29.0, 4.5), (-19.5, 16.5, 4.4), 34.0, None),
        ("ext_03_north_state_st", (8.0, 82.0, 10.5), (8.0, 14.0, 12.5), 26.0, None),
        ("ext_04_ne_loggia_sheetz", (70.0, 48.0, 9.5), (22.0, 8.0, 11.5), 27.0, None),
        ("ext_05_east_sheetz_bikes", (90.0, 6.0, 9.0), (42.0, 6.0, 11.0), 28.0, None),
        ("ext_06_se_diagonal_courtyard", (54.0, -50.0, 10.5), (18.0, -4.0, 11.5), 26.0, None),
        ("ext_07_sw_loggia_skywalk", (-56.0, -46.0, 9.0), (-12.0, -8.0, 11.5), 26.0, None),
        ("ext_08_west_grant_skywalk", (-72.0, -34.0, 9.5), (-26.0, 4.0, 13.5), 26.0, None),
        ("ext_09_aerial_nw_vault", (-68.0, 64.0, 44.0), (2.0, 2.0, 11.0), 29.0, None),
        ("ext_10_aerial_se_vault", (76.0, -58.0, 44.0), (6.0, 2.0, 11.0), 29.0, None),
        ("ext_11_top_ortho", (2.0, -2.0, 68.0), (2.0, -2.0, 0.0), 35.0, 118.0),
    ]
    for name, pos, tgt, lens, ortho in ext_views:
        _aim_cam(cam_obj, pos, tgt, lens, ortho)
        scene.render.filepath = os.path.join(OUT_DIR, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    # --- 12 INTERIOR VIEWS (every signature Rawls Hall space across Levels 1–4!) ---
    _setup_render_env(scene, is_interior=True)
    int_views = [
        ("int_01_atrium_hero_east", (-17.5, 3.2, 2.8), (8.0, 4.8, 12.5), 18.0, None),
        ("int_02_atrium_mezzanine_lookdown", (-18.0, 10.4, 12.8), (6.0, 2.0, 6.2), 18.0, None),
        ("int_03_state_st_commons_cafe", (-2.5, 16.2, 2.2), (11.5, 16.0, 2.3), 21.0, None),
        ("int_04_room1086_auditorium", (14.4, 2.7, 3.3), (28.5, 2.7, 2.5), 20.0, None),
        ("int_05_career_center_sw", (-7.8, -6.5, 2.2), (-7.8, -23.0, 2.2), 22.0, None),
        ("int_06_l2_trading_lab", (16.4, 6.8, 7.6), (26.2, 6.8, 7.3), 20.0, None),
        ("int_07_l3_mba_seminar", (5.0, 14.5, 12.3), (15.0, 16.0, 12.2), 20.0, None),
        ("int_08_l3_faculty_suite", (46.2, 12.1, 12.25), (41.2, 7.0, 11.75), 18.0, None),
        ("int_09_l4_deans_boardroom", (-27.6, 10.6, 17.5), (-23.4, 4.0, 17.2), 20.0, None),
        ("int_10_l4_krannert_skywalk", (-22.6, -1.2, 17.55), (-44.0, -1.2, 17.35), 20.0, None),
        ("int_11_restroom_l1_ada", (32.25, 6.32, 1.66), (34.40, 8.85, 1.18), 15.0, None),
        ("int_12_restroom_l2_ada", (35.20, 6.45, 7.04), (32.20, 8.85, 6.54), 15.5, None),
    ]
    for name, pos, tgt, lens, ortho in int_views:
        _aim_cam(cam_obj, pos, tgt, lens, ortho)
        scene.render.filepath = os.path.join(OUT_DIR, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    # --- 3 UNCROPPED ORTHOGRAPHIC FLOOR-PLAN CUTAWAYS (L1, L2, L4) ---
    _setup_render_env(scene, is_interior=False)
    def hide_above_z(z_cut, extra_prefixes=()):
        for o in bpy.data.objects:
            if o.type != 'MESH' or o.name == "TempRenderTurf":
                continue
            o.hide_render = False
            b = obj_uvz_bounds(o)
            if not b:
                continue
            if b[4] >= z_cut or o.name.startswith(("Ext_Roof", "Ext_BarrelVault", "Ext_Vault", "Int_AtriumArchRib", "Int_AtriumBanner", "Site_Tree")):
                o.hide_render = True
            if any(o.name.startswith(p) for p in extra_prefixes) or "_LedF_" in o.name or "_LedL_" in o.name or "_CeilR" in o.name or "_CeilL" in o.name:
                o.hide_render = True

    # L1 Cutaway Plan
    hide_above_z(Z_L2 - 0.35, ("Int_Ceil_L2", "Int_Slab_L2", "Int_AtriumCol"))
    _aim_cam(cam_obj, (8.0, -2.0, 62.0), (8.0, -2.0, Z_L1), 35.0, 96.0)
    scene.render.filepath = os.path.join(OUT_DIR, "cut_01_l1_plan.png")
    bpy.ops.render.render(write_still=True)

    # L2 Cutaway Plan
    hide_above_z(Z_L3 - 0.35, ("Int_Ceil_L3", "Int_Slab_L3"))
    _aim_cam(cam_obj, (8.0, -2.0, 62.0), (8.0, -2.0, Z_L2), 35.0, 96.0)
    scene.render.filepath = os.path.join(OUT_DIR, "cut_02_l2_plan.png")
    bpy.ops.render.render(write_still=True)

    # L4 Cutaway Plan (shows Dean's Boardroom + 4F Krannert Skywalk + 4-Story Atrium Void!)
    hide_above_z(Z_L4 + 4.40, ("Int_Ceil_L4", "Ext_Skywalk_Roof", "Ext_Skywalk_BeamTop"))
    _aim_cam(cam_obj, (2.0, -2.0, 62.0), (2.0, -2.0, Z_L4), 35.0, 108.0)
    scene.render.filepath = os.path.join(OUT_DIR, "cut_03_l4_plan.png")
    bpy.ops.render.render(write_still=True)

    print(f"RENDERED {len(ext_views)} ext + {len(int_views)} int + 3 cutaway views in {OUT_DIR}")


if __name__ == "__main__":
    rep = run_fresh_open_audit()
    if "--audit-only" not in sys.argv:
        render_all_views()
