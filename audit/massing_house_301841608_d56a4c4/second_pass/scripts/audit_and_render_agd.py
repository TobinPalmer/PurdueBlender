"""Independent fresh-open auditor + 25-view Cycles CPU renderer for Rank 203:
Alpha Gamma Delta — Beta Xi Chapter (`massing_house_301841608_d56a4c4`, r01)."""
import argparse
import hashlib
import json
import math
import os
import sys
import time
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BID = "massing_house_301841608_d56a4c4"
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
BLEND_PATH = os.path.join(ROOT_DIR, "modular", "buildings", f"{BID}.blend")
OUT_DIR = os.path.join(ROOT_DIR, "audit", BID, "second_pass", "r02")
FRAME_JSON = os.path.join(ROOT_DIR, "audit", BID, "second_pass", "sources", "agd_fid757_frame.json")

F_O = (-896.7979, 891.5750)
F_TH = math.radians(-50.5)
F_UX, F_UY = math.cos(F_TH), math.sin(F_TH)
F_VX, F_VY = -F_UY, F_UX


def f_xyz(u, v, z):
    return (F_O[0] + u * F_UX + v * F_VX, F_O[1] + u * F_UY + v * F_VY, z)


# 25 comprehensive camera views: (name, cam_pos, target_pos, lens_or_ortho, category, cut_mode)
VIEWS = [
    # --- 11 EXTERIOR VIEWS (matching GSV 01..03, Esri z20 & close-up craftsmanship!) ---
    ("ext_01_nw_hero_gsv_match",       f_xyz(-16.0, -18.5, 4.2),  f_xyz(10.0, 2.0, 4.4),    30, "ext", None),
    ("ext_02_sw_front_portico_hero",   f_xyz(11.0, -27.5, 4.8),   f_xyz(14.5, 0.0, 4.2),    26, "ext", None),
    ("ext_03_sw_sunroom_se_wing",      f_xyz(34.0, -24.0, 5.2),   f_xyz(20.0, 2.0, 4.2),    30, "ext", None),
    ("ext_04_nw_pediment_monument",    f_xyz(-16.0, -7.0, 3.6),   f_xyz(2.0, 3.5, 4.4),     30, "ext", None),
    ("ext_05_se_rear_wings",           f_xyz(52.0, 14.0, 8.5),    f_xyz(24.0, 16.0, 4.4),   28, "ext", None),
    ("ext_06_ne_wooded_wings",         f_xyz(42.0, 52.0, 11.0),   f_xyz(20.0, 22.0, 4.5),   28, "ext", None),
    ("ext_07_north_rear_elev",         f_xyz(-4.0, 46.0, 10.0),   f_xyz(15.0, 20.0, 4.8),   28, "ext", None),
    ("ext_08_aerial_sw_iso",           f_xyz(-12.0, -34.0, 34.0), f_xyz(16.0, 14.0, 4.0),   30, "ext", None),
    ("ext_09_aerial_ne_iso",           f_xyz(48.0, 56.0, 36.0),   f_xyz(16.0, 14.0, 4.0),   30, "ext", None),
    ("ext_10_aerial_roof_ortho",       (-871.5, 884.0, 75.0),     (-871.5, 884.0, 4.0),     82.0, "cut_ortho", None),
    ("ext_11_detail_portico_letters",  f_xyz(7.2, -13.5, 3.4),    f_xyz(9.2, 0.0, 3.6),     34, "ext", None),

    # --- 11 SHOWCASE INTERIOR VIEWS (matching DSC_0154..0212 + Kitchen, Library, Baths & 2F Suites!) ---
    ("int_01_l1_grand_foyer_purpose",  f_xyz(12.2, 1.0, 2.2),     f_xyz(8.4, 4.6, 3.2),     20, "int", None),
    ("int_02_l1_fireplace_piano",      f_xyz(7.1, 0.85, 1.55),    f_xyz(2.8, 5.4, 1.38),    19, "int", None),
    ("int_03_l1_red_chair_sunroom",    f_xyz(14.0, -0.2, 1.50),   f_xyz(21.2, -2.7, 1.28),  19, "int", None),
    ("int_04_l1_second_parlor",        f_xyz(14.5, 1.4, 1.55),    f_xyz(19.6, 7.6, 1.45),   22, "int", None),
    ("int_05_l1_chapter_dining",       f_xyz(28.5, -1.2, 1.75),   f_xyz(27.2, 12.0, 1.35),  22, "int", None),
    ("int_06_l1_commercial_kitchen",   f_xyz(22.4, 14.9, 1.68),   f_xyz(18.6, 10.1, 1.15),  19, "int", None),
    ("int_07_l1_study_library",        f_xyz(22.0, 24.5, 1.65),   f_xyz(12.2, 18.2, 1.35),  22, "int", None),
    ("int_08_l1_ada_guest_restroom",   f_xyz(7.8, 9.55, 1.50),    f_xyz(8.0, 13.5, 1.08),   18, "int", None),
    ("int_09_l2_sisterhood_lounge",    f_xyz(14.2, 3.8, 5.45),    f_xyz(22.4, 2.0, 5.15),   22, "int", None),
    ("int_10_l2_sorority_suite",       f_xyz(25.6, 4.35, 5.55),   f_xyz(25.6, -1.2, 5.25),  20, "int", None),
    ("int_11_l2_communal_bathroom",    f_xyz(7.8, 9.55, 5.35),    f_xyz(8.0, 13.5, 4.92),   18, "int", None),

    # --- 3 UNCROPPED CUTAWAY PLANS & ARCHITECTURAL SECTION ---
    ("cut_01_l1_plan",                 (-871.5, 884.0, 75.0),     (-871.5, 884.0, 1.5),     78.0, "cut_ortho", ("z_band", -0.2, 3.25)),
    ("cut_02_l2_plan",                 (-871.5, 884.0, 75.0),     (-871.5, 884.0, 5.2),     78.0, "cut_ortho", ("z_cap", 6.40)),
    ("cut_03_section_cutaway",         f_xyz(16.5, -36.0, 13.0),  f_xyz(16.5, 4.0, 4.2),    28,   "cut",       ("f_bisect", 1.8)),
]


def _bvh_from_obj(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.transform(bm, matrix=obj.matrix_world, verts=bm.verts)
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    return bvh


def _pip(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1):
            inside = not inside
    return inside


def run_fresh_open_audit():
    with open(BLEND_PATH, "rb") as f:
        bdata = f.read()
    asset_sha256 = hashlib.sha256(bdata).hexdigest()
    blend_bytes = len(bdata)

    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    coll = bpy.data.collections.get(f"Asset_{BID}")
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [f for f in bpy.data.fonts]
    libs = [l.filepath for l in bpy.data.libraries]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.source == "FILE"]
    coll_objs = set(coll.objects) if coll else set()
    stray_objs = [o.name for o in bpy.data.objects if o not in coll_objs]
    bad_lights = [l.name for l in lights if (l.visible_camera or l.visible_glossy or l.visible_transmission or not l.visible_diffuse)]

    bmin = Vector((1e9, 1e9, 1e9))
    bmax = Vector((-1e9, -1e9, -1e9))
    total_verts = total_faces = nan_verts = 0
    for o in meshes:
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        mw = o.matrix_world
        for v in o.data.vertices:
            if not (math.isfinite(v.co.x) and math.isfinite(v.co.y) and math.isfinite(v.co.z)):
                nan_verts += 1
        if o.name != "AGD_Ext_Site_Landscape":
            for corner in o.bound_box:
                p = mw @ Vector(corner)
                bmin.x, bmin.y, bmin.z = min(bmin.x, p.x), min(bmin.y, p.y), min(bmin.z, p.z)
                bmax.x, bmax.y, bmax.z = max(bmax.x, p.x), max(bmax.y, p.y), max(bmax.z, p.z)

    # Full 100% Bi-Directional Glazing Audit across ALL interior architecture & furnishings!
    glass_obj = bpy.data.objects.get("AGD_Ext_Glazing")
    glazing_quads = len(glass_obj.data.polygons) if glass_obj else 0
    blocked_outward = blocked_inward = 0
    blocked_samples = []
    if glass_obj:
        bvh_shell = _bvh_from_obj(bpy.data.objects["AGD_Ext_Stucco_Shell"])
        inward_bvhs = [(nm, _bvh_from_obj(bpy.data.objects[nm]))
                       for nm in ("AGD_Int_Architecture", "AGD_Int_L1_Furnishings", "AGD_Int_L2_Furnishings")
                       if bpy.data.objects.get(nm)]
        mw = glass_obj.matrix_world
        rot = mw.to_3x3()
        for poly in glass_obj.data.polygons:
            c = mw @ poly.center
            n = (rot @ poly.normal).normalized()
            loc, _, _, _ = bvh_shell.ray_cast(c + n * 0.04, n, 0.22)
            if loc is not None:
                blocked_outward += 1
                if len(blocked_samples) < 12:
                    blocked_samples.append(("outward", round(c.x, 2), round(c.y, 2), round(c.z, 2)))
            for nm, bvh_in in inward_bvhs:
                loc2, _, _, _ = bvh_in.ray_cast(c - n * 0.06, -n, 0.24)
                if loc2 is not None:
                    blocked_inward += 1
                    if len(blocked_samples) < 12:
                        blocked_samples.append((nm, round(c.x, 2), round(c.y, 2), round(c.z, 2)))
                    break

    # Strict 2D Point-in-GIS-Polygon Exterior-Poke Check across EVERY interior vertex!
    with open(FRAME_JSON, "r", encoding="utf-8") as f:
        fdata = json.load(f)
    raw_ring = [tuple(p) for p in fdata["ring_xy"]]
    p_foyer_r = (F_O[0] + 13.28 * F_UX + 0.02 * F_VX, F_O[1] + 13.28 * F_UY + 0.02 * F_VY)
    p_sun_se_back = (F_O[0] + 23.39 * F_UX + 0.02 * F_VX, F_O[1] + 23.39 * F_UY + 0.02 * F_VY)
    l1_poly = [raw_ring[0], raw_ring[1], p_foyer_r] + raw_ring[3:]
    l2_poly = [raw_ring[0], p_sun_se_back] + raw_ring[6:]

    exterior_pokes = 0
    poke_samples = []
    for o in meshes:
        if not o.name.startswith("AGD_Int_"):
            continue
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            poly_use = l2_poly if (o.name == "AGD_Int_L2_Furnishings" or p.z > 4.18) else l1_poly
            if not _pip(p.x, p.y, poly_use):
                exterior_pokes += 1
                if len(poke_samples) < 12:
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
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "fresh_open_check.json"), "w", encoding="utf-8") as f:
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
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(215.0)  # SW sunlit hero lighting on 1010 David Ross Rd front facade!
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
    go.location = (-871.5, 884.0, -0.08)
    scene.collection.objects.link(go)


def _apply_cutaway(cut_mode):
    if cut_mode is None:
        return
    kind = cut_mode[0]
    for o in list(bpy.data.objects):
        if o.type != "MESH" or o.name.startswith("Audit_"):
            continue
        if o.name == "AGD_Ext_Site_Landscape" and kind in ("z_band", "z_cap"):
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
        elif kind == "f_bisect":
            vcut = cut_mode[1]
            p_co = f_xyz(16.0, vcut, 0.0)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                   plane_co=p_co, plane_no=(-F_VX, -F_VY, 0.0), clear_outer=True)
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


def render_views(worker=0, total=1, only=None, samples_override=None):
    os.makedirs(OUT_DIR, exist_ok=True)
    only_set = set(only.split(",")) if only else None
    selected = [(i, v) for i, v in enumerate(VIEWS) if (v[0] in only_set if only_set else i % total == worker)]
    normal_views = [item for item in selected if item[1][5] is None]
    cut_views = [item for item in selected if item[1][5] is not None]

    def _init_scene():
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        sc = bpy.context.scene
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.use_denoising = True
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.adaptive_threshold = 0.04
        sc.cycles.max_bounces = 4
        sc.cycles.diffuse_bounces = 2
        sc.cycles.glossy_bounces = 2
        sc.cycles.transmission_bounces = 4
        sc.cycles.transparent_max_bounces = 6
        sc.render.resolution_x = 1280
        sc.render.resolution_y = 720
        sc.render.image_settings.file_format = "PNG"
        sc.view_settings.view_transform = "AgX"
        _setup_world_and_ground(sc)
        cd = bpy.data.cameras.new("Audit_Cam")
        co = bpy.data.objects.new("Audit_Cam", cd)
        sc.collection.objects.link(co)
        sc.camera = co
        return sc, co

    if normal_views:
        sc, co = _init_scene()
        for _, (name, pos, tgt, lens, cat, _) in normal_views:
            t0 = time.time()
            sc.cycles.samples = samples_override or (24 if cat != "int" else 28)
            sc.view_settings.exposure = 0.28 if cat == "int" else 0.05
            _point_camera(co, pos, tgt, lens, is_ortho=(cat == "cut_ortho"))
            sc.render.filepath = os.path.join(OUT_DIR, f"{name}.png")
            bpy.ops.render.render(write_still=True)
            print(f"[w{worker}] RENDERED {name}.png in {time.time() - t0:.1f}s", flush=True)

    for _, (name, pos, tgt, lens, cat, cut_mode) in cut_views:
        sc, co = _init_scene()
        _apply_cutaway(cut_mode)
        t0 = time.time()
        sc.cycles.samples = samples_override or 28
        sc.view_settings.exposure = 0.12
        _point_camera(co, pos, tgt, lens, is_ortho=(cat == "cut_ortho"))
        sc.render.filepath = os.path.join(OUT_DIR, f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"[w{worker}] RENDERED CUT {name}.png in {time.time() - t0:.1f}s", flush=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--total", type=int, default=1)
    ap.add_argument("--only", type=str, default=None)
    ap.add_argument("--samples", type=int, default=None)
    args = ap.parse_args(argv)
    if args.audit_only:
        run_fresh_open_audit()
    else:
        render_views(worker=args.worker, total=args.total, only=args.only, samples_override=args.samples)


if __name__ == "__main__":
    main()
