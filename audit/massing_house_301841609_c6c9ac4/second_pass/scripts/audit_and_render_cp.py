"""Fresh-open technical audit + 25-view Cycles review renderer for Rank 211:
Circle Pines Cooperative (massing_house_301841609_c6c9ac4, 1000 David Ross Rd, Purdue GIS FID 761)."""
import argparse
import hashlib
import json
import math
import os
import sys
import time
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BID = "massing_house_301841609_c6c9ac4"
BASE_DIR = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
if not os.path.exists(BASE_DIR):
    BASE_DIR = "C:/Users/Tobin/Documents/Blender/PurdueMap"
SCRIPTS_DIR = os.path.join(BASE_DIR, "audit", BID, "second_pass", "scripts")
BLEND_PATH = os.path.join(BASE_DIR, "modular", "buildings", f"{BID}.blend")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from cp_core import CX, CY, F_UX, F_UY, F_VX, F_VY, RING_XY, Z_L2, f_xyz  # noqa: E402


def _pip(px, py, poly):
    ins = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            ins = not ins
        j = i
    return ins


def _parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", default="r01")
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--total", type=int, default=1)
    ap.add_argument("--only", default="")
    ap.add_argument("--samples", type=int, default=32)
    return ap.parse_args(argv)


def run_fresh_open_audit(out_dir):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    with open(BLEND_PATH, "rb") as f:
        bdata = f.read()
    asset_sha256 = hashlib.sha256(bdata).hexdigest()
    blend_bytes = len(bdata)

    scene = bpy.context.scene
    coll = bpy.data.collections.get(f"Asset_{BID}")
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = list(bpy.data.fonts)
    libs = list(bpy.data.libraries)
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.source == "FILE"]
    bad_lights = [o.name for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    stray_objs = [o.name for o in bpy.data.objects if o.name not in (set(x.name for x in coll.objects) if coll else set())]

    total_verts = 0
    total_faces = 0
    nan_verts = 0
    bmin = Vector((1e9, 1e9, 1e9))
    bmax = Vector((-1e9, -1e9, -1e9))
    for o in meshes:
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        for v in o.data.vertices:
            if any(math.isnan(c) or math.isinf(c) for c in v.co):
                nan_verts += 1
        if "Site_Landscape" not in o.name:
            for c in o.bound_box:
                wc = o.matrix_world @ Vector(c)
                for k in range(3):
                    bmin[k] = min(bmin[k], wc[k])
                    bmax[k] = max(bmax[k], wc[k])

    # Bi-directional glazing obstruction audit (outward AND inward across ALL shell + interior meshes!)
    deps = bpy.context.evaluated_depsgraph_get()
    glazing_quads = 0
    blocked_outward = 0
    blocked_inward = 0
    blocked_samples = []
    glass_obj = bpy.data.objects.get("CP_Ext_Windows_Glass")
    shell_bvh = []
    int_bvh = []
    for o in meshes:
        if o.name in ("CP_Ext_BrickShell",):
            shell_bvh.append((o.name, BVHTree.FromObject(o, deps)))
        elif o.name.startswith("CP_Int_") and "Glass" not in o.name:
            int_bvh.append((o.name, BVHTree.FromObject(o, deps)))

    if glass_obj:
        mw = glass_obj.matrix_world
        for poly in glass_obj.data.polygons:
            glazing_quads += 1
            c = mw @ poly.center
            n = (mw.to_3x3() @ poly.normal).normalized()
            # Ensure n points outward from building centroid
            if n.dot(Vector((c.x - CX, c.y - CY, 0.0))) < 0 and _pip(c.x + n.x * 0.4, c.y + n.y * 0.4, RING_XY):
                n = -n
            # Outward ray against brick shell
            o_blk = False
            for onm, bvh in shell_bvh:
                hit, _, _, dist = bvh.ray_cast(c + n * 0.05, n, 0.65)
                if hit is not None and dist < 0.65:
                    o_blk = True
                    if len(blocked_samples) < 12:
                        blocked_samples.append(("out", onm, round(c.x, 2), round(c.y, 2), round(c.z, 2), round(dist, 3)))
                    break
            if o_blk:
                blocked_outward += 1
            # Inward ray against interior partitions & furnishings (strictly inside window opening!)
            i_blk = False
            for onm, bvh in int_bvh:
                hit, _, _, dist = bvh.ray_cast(c - n * 0.08, -n, 0.42)
                if hit is not None and dist < 0.42:
                    i_blk = True
                    if len(blocked_samples) < 12:
                        blocked_samples.append(("in", onm, round(c.x, 2), round(c.y, 2), round(c.z, 2), round(dist, 3)))
                    break
            if i_blk:
                blocked_inward += 1

    # Strict exterior-poke check: verify ZERO interior mesh vertices escape outside 44-vertex FID 761!
    exterior_pokes = 0
    poke_samples = []
    for o in meshes:
        if not o.name.startswith("CP_Int_"):
            continue
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            if not _pip(p.x, p.y, RING_XY):
                exterior_pokes += 1
                if len(poke_samples) < 10:
                    poke_samples.append((o.name, round(p.x, 2), round(p.y, 2), round(p.z, 2)))

    res = {
        "blend_path": BLEND_PATH,
        "blend_bytes": blend_bytes,
        "asset_sha256": asset_sha256,
        "scene_name": scene.name,
        "collection_ok": coll is not None and coll.name == f"Asset_{BID}",
        "mesh_objects": len(meshes),
        "total_verts": total_verts,
        "total_faces": total_faces,
        "light_count": len(lights),
        "bad_visible_lights": len(bad_lights),
        "leaked_cameras": len(cams),
        "leaked_fonts": len(fonts),
        "external_libraries": len(libs),
        "unpacked_images": len(unpacked_imgs),
        "packed_images": len(bpy.data.images) - len(unpacked_imgs),
        "stray_objects": len(stray_objs),
        "nan_verts": nan_verts,
        "glazing_quads": glazing_quads,
        "blocked_glazing_outward": blocked_outward,
        "blocked_glazing_inward": blocked_inward,
        "blocked_glazing": blocked_outward + blocked_inward,
        "blocked_samples": blocked_samples,
        "exterior_pokes": exterior_pokes,
        "poke_samples": poke_samples,
        "sat_overlaps": exterior_pokes,
        "building_bounds_world_m": {
            "x": [round(bmin.x, 3), round(bmax.x, 3)],
            "y": [round(bmin.y, 3), round(bmax.y, 3)],
            "z": [round(bmin.z, 3), round(bmax.z, 3)],
        },
    }
    res["PASS_ALL"] = (
        res["scene_name"] == f"Building_{BID}"
        and res["collection_ok"]
        and res["bad_visible_lights"] == 0
        and res["leaked_cameras"] == 0
        and res["leaked_fonts"] == 0
        and res["external_libraries"] == 0
        and res["unpacked_images"] == 0
        and res["packed_images"] == 16
        and res["stray_objects"] == 0
        and res["nan_verts"] == 0
        and res["blocked_glazing"] == 0
        and res["exterior_pokes"] == 0
    )
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "fresh_open_check.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
    print(json.dumps(res, indent=2), flush=True)
    return res


def _setup_world_and_ground(scene):
    world = bpy.data.worlds.new("Audit_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(33.0)
    sky.sun_rotation = math.radians(242.0)  # Crisp WSW sunlit hero lighting onto Circle Pines brick front & CP letters!
    sky.air_density = 1.2
    bg.inputs["Strength"].default_value = 0.14
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=2400.0)
    me = bpy.data.meshes.new("Audit_Ground_Mesh")
    bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new("Audit_Ground_Mat")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.11, 0.20, 0.07, 1.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(m)
    go = bpy.data.objects.new("Audit_Ground", me)
    go.location = (CX, CY, -0.09)
    scene.collection.objects.link(go)


def _apply_cutaway(cut_mode):
    if cut_mode is None:
        return
    kind = cut_mode[0]
    for o in list(bpy.data.objects):
        if o.type != "MESH" or o.name.startswith("Audit_"):
            continue
        if o.name == "CP_Ext_Site_Landscape" and kind in ("z_band", "z_cap"):
            o.hide_render = True
            continue
        me = o.data
        bm = bmesh.new()
        bm.from_mesh(me)
        if kind == "z_band":
            zmin, zmax = cut_mode[1], cut_mode[2]
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                   plane_co=(0.0, 0.0, zmax), plane_no=(0.0, 0.0, 1.0), clear_outer=True)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                   plane_co=(0.0, 0.0, zmin), plane_no=(0.0, 0.0, -1.0), clear_outer=True)
        elif kind == "z_cap":
            zmax = cut_mode[1]
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                   plane_co=(0.0, 0.0, zmax), plane_no=(0.0, 0.0, 1.0), clear_outer=True)
        elif kind == "u_bisect":
            ucut = cut_mode[1]
            p_co = f_xyz(ucut, 0.0, 0.0)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                   plane_co=p_co, plane_no=(-F_UX, -F_UY, 0.0), clear_outer=True)
        bm.to_mesh(me); bm.free()


def _point_camera(cam_obj, pos, tgt, lens_or_ortho, is_ortho=False):
    cam_obj.location = Vector(pos)
    d = Vector(tgt) - Vector(pos)
    cam_obj.rotation_euler = (0.0, 0.0, 0.0) if d.xy.length < 1e-4 else d.to_track_quat("-Z", "Y").to_euler()
    if is_ortho:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = float(lens_or_ortho)
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = float(lens_or_ortho)
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 5000.0


def build_view_list():
    """25 comprehensive views: 11 Exterior (matching GSV + details + aerial) + 11 Interior + 3 Cutaways!"""
    return [
        # --- 11 EXTERIOR VIEWS ---
        ("ext_01_west_hero_gsv_match",    f_xyz(-64.0,  -7.5,  2.8), f_xyz(-16.0,  -1.5,  3.0), 30, False, None, 0.0),
        ("ext_02_front_entry_cp_hero",    f_xyz(-42.0,  -8.0,  2.2), f_xyz(-17.0,  -5.5,  3.2), 34, False, None, 0.0),
        ("ext_03_nw_4bay_pines_flag",     f_xyz(-44.0,  24.0,  2.4), f_xyz(-18.5,  11.0,  3.4), 32, False, None, 0.0),
        ("ext_04_sw_cp_cannon_detail",    f_xyz(-33.0, -14.5,  1.8), f_xyz(-19.0, -12.6,  3.2), 36, False, None, 0.0),
        ("ext_05_sw_dorm_pilaster_wing",  f_xyz(-34.0, -40.0,  3.2), f_xyz(  6.0, -15.5,  3.4), 32, False, None, 0.0),
        ("ext_06_se_rear_dorm_wing",      f_xyz( 54.0, -34.0,  4.5), f_xyz( 14.0, -12.0,  3.2), 34, False, None, 0.0),
        ("ext_07_east_courtyard_patio",   f_xyz( 32.0,  24.0,  4.2), f_xyz( -2.0,   5.0,  3.0), 30, False, None, 0.0),
        ("ext_08_north_rear_elev",        f_xyz( -6.0,  52.0,  3.8), f_xyz( -9.5,  20.0,  3.4), 34, False, None, 0.0),
        ("ext_09_aerial_sw_iso",          f_xyz(-62.0, -48.0, 32.0), f_xyz(  2.0,   2.0,  3.2), 36, False, None, 0.0),
        ("ext_10_aerial_ne_iso",          f_xyz( 56.0,  52.0, 32.0), f_xyz(  0.0,   0.0,  3.2), 36, False, None, 0.0),
        ("ext_11_aerial_roof_ortho",      (CX - 1.0, CY + 2.0, 128.0), (CX - 1.0, CY + 2.0, 3.0), 132.0, True, None, 0.0),
        # --- 11 INTERIOR VIEWS ---
        ("int_01_l1_foyer_stair_crest",   f_xyz(-14.6,  -5.4,  1.55), f_xyz( -8.5,  -0.2,  1.65), 22, False, None, 0.40),
        ("int_02_l1_living_fireplace",    f_xyz(-13.6,   4.2,  1.50), f_xyz(-13.8,  13.6,  1.55), 24, False, None, 0.45),
        ("int_03_l1_living_piano_lounge", f_xyz(-17.4,  11.8,  1.50), f_xyz( -9.2,   5.6,  1.25), 24, False, None, 0.45),
        ("int_04_l1_coop_dining_hall",    f_xyz(-17.4,  15.2,  1.75), f_xyz( -6.5,  24.8,  1.45), 24, False, None, 0.45),
        ("int_05_l1_commercial_kitchen",  f_xyz( -2.2,   2.6,  1.55), f_xyz( -7.4,   8.2,  1.25), 21, False, None, 0.45),
        ("int_06_l1_rec_billiards_tv",    f_xyz( -9.6, -15.4,  1.65), f_xyz(-17.8, -12.6,  1.20), 21, False, None, 0.45),
        ("int_07_l1_study_commons",       f_xyz( -7.8, -15.2,  1.60), f_xyz(  4.8, -12.6,  1.30), 24, False, None, 0.45),
        ("int_08_l1_tiled_ada_restroom",  f_xyz(  8.3,  -8.15, 1.48), f_xyz( 11.4,  -5.0,  1.15), 17, False, None, 0.45),
        ("int_09_l2_clerestory_lounge",   f_xyz(-10.4,   0.8,  Z_L2 + 1.55), f_xyz(-13.8,  -6.8,  Z_L2 + 1.25), 22, False, None, 0.45),
        ("int_10_l2_member_suite",        f_xyz(-14.2, -10.2,  Z_L2 + 1.52), f_xyz(-17.4, -14.8,  Z_L2 + 1.05), 18, False, None, 0.45),
        ("int_11_l2_communal_bath",       f_xyz(  8.3,  -8.15, Z_L2 + 1.48), f_xyz( 11.4,  -5.0,  1.15 + Z_L2), 17, False, None, 0.45),
        # --- 3 ARCHITECTURAL CUTAWAYS ---
        ("cut_01_l1_plan",                (CX + 4.5, CY + 2.5, 108.0), (CX + 4.5, CY + 2.5, 0.5), 112.0, True, ("z_cap", 2.70), 0.15),
        ("cut_02_l2_plan",                (CX + 4.5, CY + 2.5, 108.0), (CX + 4.5, CY + 2.5, 3.8), 112.0, True, ("z_cap", 5.95), 0.15),
        ("cut_03_section_cutaway",        f_xyz(-42.0,  -4.0, 14.0), f_xyz( -6.0,   4.0,  3.0), 34, False, ("u_bisect", -11.5), 0.10),
    ]


def render_worker(args):
    out_dir = os.path.join(BASE_DIR, "audit", BID, "second_pass", args.round)
    os.makedirs(out_dir, exist_ok=True)
    views = build_view_list()
    if args.only:
        want = set(x.strip() for x in args.only.split(",") if x.strip())
        my_views = [v for v in views if v[0] in want]
    else:
        my_views = [v for idx, v in enumerate(views) if idx % args.total == args.worker]
    if not my_views:
        return

    grouped = {}
    for v in my_views:
        grouped.setdefault(v[5], []).append(v)

    for cut_mode, vlist in grouped.items():
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        scene = bpy.context.scene
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = args.samples
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 6
        scene.cycles.diffuse_bounces = 3
        scene.cycles.glossy_bounces = 3
        scene.cycles.transmission_bounces = 4
        scene.cycles.transparent_max_bounces = 6
        scene.render.resolution_x = 1280
        scene.render.resolution_y = 720
        scene.render.image_settings.file_format = "PNG"
        scene.view_settings.view_transform = "AgX"

        _setup_world_and_ground(scene)
        _apply_cutaway(cut_mode)

        cam_data = bpy.data.cameras.new("Audit_Cam")
        cam_obj = bpy.data.objects.new("Audit_Cam", cam_data)
        scene.collection.objects.link(cam_obj)
        scene.camera = cam_obj

        for (name, pos, tgt, lens, is_ortho, _, exp) in vlist:
            t0 = time.time()
            scene.view_settings.exposure = exp
            _point_camera(cam_obj, pos, tgt, lens, is_ortho=is_ortho)
            out_png = os.path.join(out_dir, f"{name}.png")
            scene.render.filepath = out_png
            bpy.ops.render.render(write_still=True)
            print(f"[w{args.worker}] RENDERED {name}.png in {time.time() - t0:.1f}s", flush=True)


def main():
    args = _parse_args()
    out_dir = os.path.join(BASE_DIR, "audit", BID, "second_pass", args.round)
    if args.audit_only:
        res = run_fresh_open_audit(out_dir)
        sys.exit(0 if res["PASS_ALL"] else 1)
    render_worker(args)


if __name__ == "__main__":
    main()
