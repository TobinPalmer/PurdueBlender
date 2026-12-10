"""Fresh-open audit & post-save Cycles render verification for
Riverside Covenant Church (massing_riverside_covenannt_church_3a60684)."""

import json
import math
import os
import sys
import time
import bpy
from mathutils import Vector

SCRIPTS_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\massing_riverside_covenannt_church_3a60684\second_pass\scripts"
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from rcc_core import (
    BUILDING_ID, COLL_NAME, CX, CY, HALF_U, HALF_V, IN_U, IN_V, SCENE_NAME,
    UX, UY, VX, VY, Z_EAVE, Z_LOW_FLR, Z_MAIN_FLR, Z_PORCH, Z_RIDGE,
    uvz_to_world,
)

BLEND_PATH = r"C:\Users\Tobin\Documents\Blender\PurdueMap\modular\buildings\massing_riverside_covenannt_church_3a60684.blend"
OUT_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\massing_riverside_covenannt_church_3a60684\second_pass\r02"
GLAZING_JSON = os.path.join(OUT_DIR, "glazing_manifest.json")
CHECK_JSON = os.path.join(OUT_DIR, "fresh_open_check.json")


def obb_corners_world(obj):
    return [obj.matrix_world @ Vector(c) for c in obj.bound_box]


def obj_aabb_world(obj):
    pts = obb_corners_world(obj)
    return (
        Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
        Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))),
    )


def obj_local_uvz_bounds(obj):
    """Exact bounds in building local (u, v, z) frame."""
    us, vs, zs = [], [], []
    for v in obj.data.vertices:
        w = obj.matrix_world @ v.co
        dx, dy = w.x - CX, w.y - CY
        us.append(dx * UX + dy * UY)
        vs.append(dx * VX + dy * VY)
        zs.append(w.z)
    if not us:
        return None
    return (min(us), max(us), min(vs), max(vs), min(zs), max(zs))


def is_overlap_3d(b1, b2, tol=0.008):
    return (
        min(b1[1], b2[1]) - max(b1[0], b2[0]) > tol
        and min(b1[3], b2[3]) - max(b1[2], b2[2]) > tol
        and min(b1[5], b2[5]) - max(b1[4], b2[4]) > tol
    )


def run_fresh_open_audit():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    coll = bpy.data.collections.get(COLL_NAME)
    blend_mtime = os.path.getmtime(BLEND_PATH)

    mesh_objs = [o for o in coll.objects if o.type == 'MESH'] if coll else []
    light_objs = [o for o in coll.objects if o.type == 'LIGHT'] if coll else []
    leaked_cams = [o.name for o in bpy.data.objects if o.type == 'CAMERA']
    leaked_fonts = [f.name for f in bpy.data.fonts]
    leaked_objs = [o.name for o in bpy.data.objects if coll is None or o.name not in coll.objects]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.source == 'FILE']
    bad_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]

    # Exact building footprint bounds (excluding Site_* & Ext_Portico_* / EastAda)
    bldg_us, bldg_vs, bldg_zs = [], [], []
    for o in mesh_objs:
        if o.name.startswith(("Ext_BrickWall_", "Ext_BrickGable_", "Ext_RoofSlope_", "Ext_RoofRidge")):
            b = obj_local_uvz_bounds(o)
            if b:
                bldg_us.extend([b[0], b[1]])
                bldg_vs.extend([b[2], b[3]])
                bldg_zs.extend([b[4], b[5]])

    # 3D SAT overlap audit across all structural & interior solids (skip pure decorative leaf cards & textured quads)
    bounds_map = {}
    for o in mesh_objs:
        if "_Leaves_" in o.name or "_Sprigs_" in o.name or o.name.startswith("Glazing_"):
            continue
        if len(o.data.polygons) <= 2:
            continue
        b = obj_local_uvz_bounds(o)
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
            if is_overlap_3d(b1, b2, tol=0.008):
                # Skip sloped/trapezoid roof vs chimney/vent/truss false positives only if actual BVH doesn't penetrate;
                # verify exact triangle-vs-triangle intersection using BVHTree!
                from mathutils.bvhtree import BVHTree
                o1, o2 = bpy.data.objects[n1], bpy.data.objects[n2]
                t1 = BVHTree.FromPolygons([o1.matrix_world @ v.co for v in o1.data.vertices],
                                          [list(p.vertices) for p in o1.data.polygons])
                t2 = BVHTree.FromPolygons([o2.matrix_world @ v.co for v in o2.data.vertices],
                                          [list(p.vertices) for p in o2.data.polygons])
                if t1.overlap(t2):
                    sat_overlaps.append([n1, n2])

    # Interior-poking-outside audit (no Int_* mesh may exceed exterior brick shell!)
    ext_pokes = []
    for o in mesh_objs:
        if o.name.startswith("Int_"):
            b = obj_local_uvz_bounds(o)
            if b and (b[0] < -HALF_U + 0.02 or b[1] > HALF_U - 0.02 or b[2] < -HALF_V + 0.02 or b[3] > HALF_V - 0.02 or b[5] > Z_RIDGE - 0.05):
                ext_pokes.append({"name": o.name, "bounds": [round(x, 3) for x in b]})

    # Bi-directional glazing raycast check (both outward + inward must be 100% clear!)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    blocked_glazing = []
    glazing_list = []
    if os.path.exists(GLAZING_JSON):
        with open(GLAZING_JSON, "r", encoding="utf-8") as f:
            glazing_list = json.load(f)
    for g in glazing_list:
        c_uvz = g["center_uvz"]
        out_uv = g["out_uv"]
        c_w = uvz_to_world(*c_uvz)
        d_out = Vector((out_uv[0] * UX + out_uv[1] * VX, out_uv[0] * UY + out_uv[1] * VY, 0.0)).normalized()
        for dir_lbl, d_vec, max_dist in (("out", d_out, 2.2), ("in", -d_out, 1.0)):
            orig = c_w + d_vec * 0.06
            hit, loc, norm, idx, obj, mat = scene.ray_cast(depsgraph, orig, d_vec, distance=max_dist)
            if hit and obj and obj.name != g["name"]:
                blocked_glazing.append({
                    "pane": g["name"], "dir": dir_lbl,
                    "blocker": obj.name, "dist_m": round((loc - orig).length, 3),
                })

    pass_all = (
        scene.name == SCENE_NAME
        and coll is not None
        and len(leaked_cams) == 0
        and len(leaked_fonts) == 0
        and len(leaked_objs) == 0
        and len(unpacked_imgs) == 0
        and len(bad_lights) == 0
        and len(sat_overlaps) == 0
        and len(ext_pokes) == 0
        and len(blocked_glazing) == 0
    )

    report = {
        "building_id": BUILDING_ID,
        "blend_path": BLEND_PATH,
        "blend_mtime": blend_mtime,
        "scene_name": scene.name,
        "collection_name": coll.name if coll else None,
        "mesh_count": len(mesh_objs),
        "light_count": len(light_objs),
        "packed_images": len(bpy.data.images),
        "glazing_panes": len(glazing_list),
        "building_u_span_m": round(max(bldg_us) - min(bldg_us), 3) if bldg_us else 0.0,
        "building_v_span_m": round(max(bldg_vs) - min(bldg_vs), 3) if bldg_vs else 0.0,
        "building_max_z_m": round(max(bldg_zs), 3) if bldg_zs else 0.0,
        "leaked_cameras": leaked_cams,
        "leaked_fonts": leaked_fonts,
        "leaked_objects": leaked_objs,
        "unpacked_images": unpacked_imgs,
        "bad_lights": bad_lights,
        "sat_overlap_count": len(sat_overlaps),
        "sat_overlaps": sat_overlaps[:25],
        "exterior_pokes": ext_pokes,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing": blocked_glazing[:25],
        "PASS_ALL": pass_all,
    }
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(CHECK_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"AUDIT PASS_ALL={pass_all} | SAT={len(sat_overlaps)} | BlockedGlazing={len(blocked_glazing)} | Pokes={len(ext_pokes)} | Unpacked={len(unpacked_imgs)} | BadLights={len(bad_lights)}")
    if sat_overlaps:
        print("  SAT sample:", sat_overlaps[:12])
    if blocked_glazing:
        print("  Blocked glazing:", blocked_glazing[:12])
    if ext_pokes:
        print("  Exterior pokes:", ext_pokes[:8])
    return report


def _setup_render_env(scene, is_interior=False):
    scene.render.engine = 'CYCLES'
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
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(145.0)
    bg.inputs["Strength"].default_value = 0.22 if is_interior else 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def _aim_cam(cam_obj, pos_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    pw = uvz_to_world(*pos_uvz)
    tw = uvz_to_world(*tgt_uvz)
    cam_obj.location = pw
    direction = (tw - pw).normalized()
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = 'ORTHO'
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = 'PERSP'
        cam_obj.data.lens = lens


def _add_temp_surround_turf(scene):
    """Temporary wide campus turf ground plane used ONLY during rendering (never saved to .blend!)
    to eliminate dark outer-space void around site apron and outside windows."""
    import bmesh
    me = bpy.data.meshes.new("TempRenderTurf")
    bm = bmesh.new()
    s = 160.0
    pts = [uvz_to_world(-s, -s, -0.055), uvz_to_world(s, -s, -0.055),
           uvz_to_world(s, s, -0.055), uvz_to_world(-s, s, -0.055)]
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
    turf_obj = _add_temp_surround_turf(scene)
    cam_data = bpy.data.cameras.new("TempAuditCam")
    cam_obj = bpy.data.objects.new("TempAuditCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # --- 11 EXTERIOR VIEWS (matching all GSV angles + uncropped ext_07/ext_10/ext_11!) ---
    _setup_render_env(scene, is_interior=False)
    ext_views = [
        ("ext_01_nw_hero", (-29.5, 19.5, 4.2), (-2.0, 0.0, 2.8), 32.0, None),
        ("ext_02_west_portico", (-27.0, 1.5, 2.4), (-16.2, 0.0, 2.8), 35.0, None),
        ("ext_03_west_stairs_closeup", (-23.0, 6.2, 2.2), (-17.2, 1.2, 2.3), 38.0, None),
        ("ext_04_north_elev", (0.0, 25.0, 3.2), (0.0, 4.0, 2.8), 28.0, None),
        ("ext_05_ne_hero", (27.0, 20.0, 4.2), (3.0, 0.0, 2.8), 32.0, None),
        ("ext_06_ne_sign_closeup", (14.2, 14.5, 2.6), (13.6, 6.6, 2.4), 45.0, None),
        ("ext_07_east_gable", (31.5, 1.8, 2.8), (16.2, 0.6, 2.8), 28.0, None),
        ("ext_08_sw_chimney", (-27.0, -18.5, 4.2), (-3.0, -2.0, 3.4), 32.0, None),
        ("ext_09_south_elev", (0.0, -24.5, 3.8), (0.0, -4.0, 3.0), 28.0, None),
        ("ext_10_aerial_nw", (-31.0, 25.5, 21.0), (-0.5, 0.8, 2.4), 28.0, None),
        ("ext_11_top_ortho", (-0.5, 2.2, 34.0), (-0.5, 2.2, 0.0), 35.0, 48.0),
    ]
    for name, pos, tgt, lens, ortho in ext_views:
        _aim_cam(cam_obj, pos, tgt, lens, ortho)
        scene.render.filepath = os.path.join(OUT_DIR, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    # --- 12 INTERIOR VIEWS (every room, wide clean framing, unobstructed sightlines!) ---
    _setup_render_env(scene, is_interior=True)
    int_views = [
        ("int_01_sanctuary_east_hero", (-11.0, 0.0, 4.2), (6.5, 0.0, 3.9), 20.0, None),
        ("int_02_sanctuary_chancel_detail", (0.5, -2.4, 4.1), (6.6, 0.8, 3.8), 24.0, None),
        ("int_03_sanctuary_west_vault", (3.2, 0.0, 4.1), (-12.5, 0.0, 3.8), 20.0, None),
        ("int_04_narthex_split_foyer", (-15.5, 0.2, 3.1), (-11.5, 0.5, 2.6), 20.0, None),
        ("int_05_narthex_welcome_board", (-12.5, 4.2, 4.18), (-15.8, 4.0, 3.95), 22.0, None),
        ("int_06_pastor_study", (8.3, 5.4, 3.9), (14.2, 3.2, 3.4), 20.0, None),
        ("int_07_upper_ada_restroom", (8.65, -1.55, 3.95), (10.1, -4.6, 3.35), 18.0, None),
        ("int_08_fellowship_hall", (-11.0, 4.8, 1.65), (1.8, -1.2, 1.15), 20.0, None),
        ("int_09_warming_kitchen", (2.7, 2.0, 1.55), (6.8, 4.0, 1.10), 19.0, None),
        ("int_10_sunday_school", (2.8, -5.6, 1.55), (7.2, -3.4, 1.25), 20.0, None),
        ("int_11_nursery_playroom", (8.5, 5.6, 1.55), (15.2, 3.2, 1.10), 19.0, None),
        ("int_12_lower_ada_restroom", (8.65, -1.55, 1.48), (10.1, -4.6, 0.92), 18.0, None),
    ]
    for name, pos, tgt, lens, ortho in int_views:
        _aim_cam(cam_obj, pos, tgt, lens, ortho)
        scene.render.filepath = os.path.join(OUT_DIR, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    # --- 2 UNCROPPED ORTHOGRAPHIC FLOOR-PLAN CUTAWAYS (Upper Sanctuary + Lower Fellowship) ---
    _setup_render_env(scene, is_interior=False)
    # Cut 01: Upper Main Level (hide roof, gables, vaulted ceiling, trusses, East ceiling)
    hide_upper = [
        o for o in bpy.data.objects if o.type == 'MESH' and (
            o.name.startswith(("Ext_Roof", "Ext_GableRake", "Ext_BrickGable", "Ext_Portico_Roof", "Ext_Portico_Tympanum",
                               "Ext_Portico_Lap", "Ext_Portico_Soffit", "Ext_BrickChimney", "Ext_EaveSoffit", "Ext_Gutter",
                               "Int_SanctuaryVault", "Int_Vault_", "Int_GlulamTruss", "Int_TrussTieRod", "Int_Ceil_EastWing",
                               "Int_ChancelWall_Gable", "Int_GableLining", "Int_Pendant_", "Site_Tree_"))
        )
    ]
    for o in hide_upper:
        o.hide_render = True
    _aim_cam(cam_obj, (0.0, 0.0, 26.0), (0.0, 0.0, 2.52), 35.0, 38.0)
    scene.render.filepath = os.path.join(OUT_DIR, "cut_01_upper_plan.png")
    bpy.ops.render.render(write_still=True)

    # Cut 02: Lower Daylight Basement Level (also hide all Upper Main Level floor slabs, upper walls, pews, chancel & upper fixtures!)
    for o in bpy.data.objects:
        if o.type == 'MESH':
            b = obj_local_uvz_bounds(o)
            if b and b[4] >= Z_MAIN_FLR - 0.16:
                o.hide_render = True
            if o.name.startswith(("Int_Slab_Upper", "Int_Ceil_Lower", "Int_Slab_Narthex", "Int_Stair_WestUp")) or any(t in o.name for t in ("_LedFrm", "_LedLens", "_CeilRing", "_CeilLens")):
                o.hide_render = True
    _aim_cam(cam_obj, (0.0, 0.0, 26.0), (0.0, 0.0, 0.10), 35.0, 38.0)
    scene.render.filepath = os.path.join(OUT_DIR, "cut_02_lower_plan.png")
    bpy.ops.render.render(write_still=True)

    print(f"RENDERED {len(ext_views)} ext + {len(int_views)} int + 2 cutaway views in {OUT_DIR}")


if __name__ == "__main__":
    rep = run_fresh_open_audit()
    if "--audit-only" not in sys.argv:
        render_all_views()
