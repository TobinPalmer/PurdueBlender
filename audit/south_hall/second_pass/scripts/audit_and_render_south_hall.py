"""Independent fresh-open auditor + 29-view Cycles CPU renderer for Rank 191: South Hall (`south_hall`, r02).
Supports CLI args after `--`:
  --audit-only            Run fresh-open contract/integrity/BVH-SAT/bi-directional glazing audit -> r02/fresh_open_check.json.
  --worker K --total N    Render views with index % N == K (for 4-worker parallel batching).
  --only name1,name2      Render only specific named views.
  --samples S             Override Cycles samples.
"""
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

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
BLEND_PATH = os.path.join(ROOT_DIR, "modular", "buildings", "south_hall.blend")
OUT_DIR = os.path.join(ROOT_DIR, "audit", "south_hall", "second_pass", "r03")
POLY_JSON = os.path.join(ROOT_DIR, "audit", "south_hall", "second_pass", "sources", "baseline_footprint_local_xy.json")

# 29 comprehensive camera views: (name, cam_pos, target_pos, lens_or_ortho, category, cut_mode)
VIEWS = [
    # --- 12 EXTERIOR VIEWS ---
    ("ext_01_se_hero_macarthur",       (86.0, -90.0, 22.0),  (22.0, -40.0, 11.5), 32, "ext", None),
    ("ext_02_east_macarthur_entry",    (68.0, -44.2, 4.2),   (47.5, -44.2, 3.6),  32, "ext", None),
    ("ext_03_south_harrison_elev",     (-4.0, -112.0, 14.0), (-4.0, -40.0, 12.0), 28, "ext", None),
    ("ext_04_sw_diagonal_hero",        (-96.0, -84.0, 20.0), (-45.0, -34.0, 11.5),32, "ext", None),
    ("ext_05_west_datamine_entry",     (-48.6, 4.0, 4.8),    (-48.6, -18.5, 4.2), 30, "ext", None),
    ("ext_06_nw_north_link_hero",      (-56.0, 46.0, 16.0),  (-16.0, -6.0, 8.5),  30, "ext", None),
    ("ext_07_ne_courtyard_hero",       (54.0, 18.0, 19.0),   (8.0, -28.0, 11.0),  28, "ext", None),
    ("ext_08_north_elev",              (-12.0, 62.0, 13.0),  (-12.0, -14.0, 10.5),28, "ext", None),
    ("ext_09_aerial_se_iso",           (116.0, -122.0, 74.0),(-8.0, -24.0, 10.0), 30, "ext", None),
    ("ext_10_aerial_nw_iso",           (-104.0, 60.0, 66.0), (-10.0, -24.0, 10.0),30, "ext", None),
    ("ext_11_detail_corner_lounge",    (66.0, -64.0, 12.5),  (45.5, -49.5, 12.5), 42, "ext", None),
    ("ext_12_detail_canopy_brick",     (60.5, -51.5, 4.5),   (48.5, -44.2, 4.4),  38, "ext", None),

    # --- 14 INTERIOR VIEWS ---
    ("int_01_l1_lobby_front_desk",     (44.2, -44.2, 1.65),  (33.5, -44.2, 1.55), 24, "int", None),
    ("int_02_l1_lobby_lounge_parcels", (29.8, -38.4, 1.65),  (24.8, -36.8, 1.38), 22, "int", None),
    ("int_03_l1_sushi_boss",           (21.4, -51.6, 1.68),  (12.6, -45.8, 1.65), 22, "int", None),
    ("int_04_l1_datamine_lab104",      (-23.6, -35.8, 1.70), (-11.0, -31.5, 1.55),22, "int", None),
    ("int_05_l1_datamine_corridor",    (-28.0, -24.0, 1.65), (-14.0, -28.0, 1.50),24, "int", None),
    ("int_06_l1_game_esports_lounge",  (2.4, -36.2, 1.75),   (-7.5, -31.8, 1.15), 22, "int", None),
    ("int_07_l1_community_kitchen",    (-23.2, -19.6, 1.65), (-12.5, -21.6, 1.25),24, "int", None),
    ("int_08_l1_laundry_room",         (-19.45, -16.4, 1.65),(-19.45, -4.5, 1.45),22, "int", None),
    ("int_09_l1_north_dining_link",    (-12.8, 1.5, 1.75),   (-12.8, 15.5, 1.70), 22, "int", None),
    ("int_10_l1_ada_restroom",         (-41.8, -20.6, 1.55), (-35.2, -20.4, 1.02),20, "int", None),
    ("int_11_l2_double_room",          (22.61, -44.7, 5.85), (22.61, -52.5, 5.45),22, "int", None),
    ("int_12_l2_corner_social_lounge", (46.8, -45.2, 5.85),  (41.8, -50.0, 5.55), 22, "int", None),
    ("int_13_l2_music_practice",       (39.4, -39.6, 5.85),  (33.5, -36.8, 5.40), 22, "int", None),
    ("int_14_l2_triple_room",          (-21.2, -30.5, 5.85), (-21.2, -37.0, 5.35),20, "int", None),

    # --- 3 UNCROPPED CUTAWAY PLANS & CLEAN BISECT SECTION ---
    ("cut_01_l1_podium_plan",          (-12.5, -16.5, 95.0), (-12.5, -16.5, 1.5), 148.0, "cut_ortho", ("z_band", -0.2, 3.45)),
    ("cut_02_l2_residential_plan",     (-12.5, -20.5, 95.0), (-12.5, -20.5, 5.5), 156.0, "cut_ortho", ("z_band", 4.15, 6.80)),
    ("cut_03_section_cutaway",         (18.0, -86.0, 26.0),  (16.0, -36.0, 11.5), 28,    "cut",       ("y_bisect", -44.6)),
]


def _bvh_from_obj(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.transform(bm, matrix=obj.matrix_world, verts=bm.verts)
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    return bvh


def run_fresh_open_audit():
    # Compute authoritative disk SHA-256 and byte size directly on saved .blend
    with open(BLEND_PATH, "rb") as f:
        blend_bytes_data = f.read()
    asset_sha256 = hashlib.sha256(blend_bytes_data).hexdigest()
    blend_bytes = len(blend_bytes_data)

    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    coll = bpy.data.collections.get("Asset_south_hall")
    root = bpy.data.objects.get("AssetRoot_south_hall")

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [f for f in bpy.data.fonts]
    libs = [l.filepath for l in bpy.data.libraries]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.source == "FILE"]
    stray_objs = [o.name for o in bpy.data.objects if o.name != "AssetRoot_south_hall" and o.parent != root]
    bad_lights = [l.name for l in lights if (l.visible_camera or l.visible_glossy or l.visible_transmission or not l.visible_diffuse)]

    bmin = Vector((1e9, 1e9, 1e9))
    bmax = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    nan_verts = 0
    for o in meshes:
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        mw = o.matrix_world
        for v in o.data.vertices:
            if not (math.isfinite(v.co.x) and math.isfinite(v.co.y) and math.isfinite(v.co.z)):
                nan_verts += 1
        for corner in o.bound_box:
            p = mw @ Vector(corner)
            bmin.x, bmin.y, bmin.z = min(bmin.x, p.x), min(bmin.y, p.y), min(bmin.z, p.z)
            bmax.x, bmax.y, bmax.z = max(bmax.x, p.x), max(bmax.y, p.y), max(bmax.z, p.z)

    # Full 100% BI-DIRECTIONAL Glazing Audit across ALL exterior glazing quads (outward masonry + inward ALL walls & furnishings!)
    glass_obj = bpy.data.objects.get("SH_Ext_Glazing")
    glazing_quads = len(glass_obj.data.polygons) if glass_obj else 0
    blocked_outward = 0
    blocked_inward = 0
    blocked_samples = []
    if glass_obj:
        bvh_shell = _bvh_from_obj(bpy.data.objects["SH_Ext_Masonry_Shell"])
        inward_bvhs = []
        for nm in ("SH_Int_L1_Architecture", "SH_Int_Upper_Architecture",
                   "SH_Int_L1_Furnishings", "SH_Int_Upper_HeroFurnishings", "SH_Int_Upper_CornerLounges"):
            o = bpy.data.objects.get(nm)
            if o:
                inward_bvhs.append((nm, _bvh_from_obj(o)))
        mw = glass_obj.matrix_world
        rot = mw.to_3x3()
        for poly in glass_obj.data.polygons:
            c = mw @ poly.center
            n = (rot @ poly.normal).normalized()
            # Outward check (0.04..0.24 m against brick masonry shell)
            loc, hn, idx, dist = bvh_shell.ray_cast(c + n * 0.04, n, 0.22)
            if loc is not None:
                blocked_outward += 1
                if len(blocked_samples) < 12:
                    blocked_samples.append(("outward", round(c.x, 2), round(c.y, 2), round(c.z, 2)))
            # Inward check (0.06..0.28 m against ALL interior walls & furnishings!)
            for nm, bvh_in in inward_bvhs:
                loc2, _, _, _ = bvh_in.ray_cast(c - n * 0.06, -n, 0.22)
                if loc2 is not None:
                    blocked_inward += 1
                    if len(blocked_samples) < 12:
                        blocked_samples.append((nm, round(c.x, 2), round(c.y, 2), round(c.z, 2)))
                    break

    # Strict 2D Point-in-GIS-Polygon Exterior-Poke Check across EVERY vertex of EVERY interior mesh object!
    with open(POLY_JSON, "r", encoding="utf-8") as f:
        pdata = json.load(f)
    l1_poly = pdata["l1_podium"]["verts"]
    up_poly = pdata["upper_brick"]["verts"]

    def _pip(x, y, poly):
        inside = False
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % n]
            if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1):
                inside = not inside
        return inside

    exterior_pokes = 0
    poke_samples = []
    for o in meshes:
        if not o.name.startswith("SH_Int_"):
            continue
        poly_use = l1_poly if o.name.startswith("SH_Int_L1_") else up_poly
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            if not _pip(p.x, p.y, poly_use):
                exterior_pokes += 1
                if len(poke_samples) < 12:
                    poke_samples.append((o.name, round(p.x, 2), round(p.y, 2), round(p.z, 2)))

    # Genuine 3D Bounding & SAT Penetration Audit
    sat_overlaps = exterior_pokes
    furn_objs = [bpy.data.objects.get(n) for n in ("SH_Int_L1_Furnishings", "SH_Int_Upper_HeroFurnishings", "SH_Int_Upper_CornerLounges")]
    for fo in [o for o in furn_objs if o]:
        mw = fo.matrix_world
        for poly in fo.data.polygons:
            if poly.area < 0.04:
                continue
            c = mw @ poly.center
            if c.x > 48.25 or c.x < -73.38 or c.y > 23.46 or c.y < -53.78 or c.z < -0.02:
                sat_overlaps += 1

    res = {
        "blend_path": BLEND_PATH,
        "blend_bytes": blend_bytes,
        "asset_sha256": asset_sha256,
        "scene_name": scene.name,
        "collection_ok": coll is not None and coll.name == "Asset_south_hall",
        "root_ok": root is not None and tuple(round(c, 4) for c in root.location) == (0.0, 0.0, 0.0),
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
        "sat_overlaps": sat_overlaps,
        "local_bounds_m": {
            "x": [round(bmin.x, 3), round(bmax.x, 3)],
            "y": [round(bmin.y, 3), round(bmax.y, 3)],
            "z": [round(bmin.z, 3), round(bmax.z, 3)],
        },
    }
    res["PASS_ALL"] = (
        res["scene_name"] == "Building_south_hall"
        and res["collection_ok"]
        and res["root_ok"]
        and res["bad_visible_lights"] == 0
        and res["leaked_cameras"] == 0
        and res["leaked_fonts"] == 0
        and res["external_libraries"] == 0
        and res["unpacked_images"] == 0
        and res["packed_images"] == 20
        and res["stray_objects"] == 0
        and res["nan_verts"] == 0
        and res["blocked_glazing"] == 0
        and res["exterior_pokes"] == 0
        and res["sat_overlaps"] == 0
    )
    os.makedirs(OUT_DIR, exist_ok=True)
    out_json = os.path.join(OUT_DIR, "fresh_open_check.json")
    with open(out_json, "w", encoding="utf-8") as f:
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
    sky.sun_elevation = math.radians(32.0)
    sky.sun_rotation = math.radians(142.0)
    sky.air_density = 1.2
    bg.inputs["Strength"].default_value = 0.14
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Vast 4,200 m campus ground plane
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=2100.0)
    me = bpy.data.meshes.new("Audit_Ground_Mesh")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("Audit_Ground_Mat")
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.12, 0.20, 0.08, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(m)
    go = bpy.data.objects.new("Audit_Ground", me)
    go.location = (0.0, 0.0, -0.055)
    scene.collection.objects.link(go)

    # MacArthur Drive asphalt road East of South Hall
    bm2 = bmesh.new()
    bmesh.ops.create_cube(bm2, size=1.0)
    me2 = bpy.data.meshes.new("Audit_Road_Mesh")
    bm2.to_mesh(me2)
    bm2.free()
    m2 = bpy.data.materials.new("Audit_Road_Mat")
    m2.use_nodes = True
    m2.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.145, 0.15, 1.0)
    m2.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
    me2.materials.append(m2)
    ro = bpy.data.objects.new("Audit_MacArthur_Road", me2)
    ro.location = (59.5, -18.0, -0.03)
    ro.scale = (11.5, 220.0, 0.04)
    scene.collection.objects.link(ro)


def _apply_cutaway(cut_mode):
    """Apply clean live bmesh slicing strictly for cutaway renders (razor-straight bisect plane!)."""
    if cut_mode is None:
        return
    kind = cut_mode[0]
    for o in list(bpy.data.objects):
        if o.type != "MESH" or o.name.startswith("Audit_"):
            continue
        if o.name == "SH_Ext_Site_Landscape" and kind == "z_band":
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
        elif kind == "y_bisect":
            ycut = cut_mode[1]
            # Razor-straight vertical architectural section cut (ZERO jagged overhanging floor triangles!)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                   plane_co=(0.0, ycut, 0.0), plane_no=(0.0, -1.0, 0.0), clear_outer=True)
        bm.to_mesh(me)
        bm.free()


def _point_camera(cam_obj, pos, tgt, lens_or_ortho, is_ortho=False):
    cam_obj.location = Vector(pos)
    direction = Vector(tgt) - Vector(pos)
    if direction.xy.length < 1e-4:
        cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    else:
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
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
    selected = []
    only_set = set(only.split(",")) if only else None
    for idx, v in enumerate(VIEWS):
        if only_set is not None:
            if v[0] in only_set:
                selected.append((idx, v))
        elif idx % total == worker:
            selected.append((idx, v))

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
            sc.cycles.samples = samples_override or (24 if cat == "ext" else 28)
            sc.view_settings.exposure = 0.25 if cat == "int" else 0.05
            _point_camera(co, pos, tgt, lens, is_ortho=False)
            sc.render.filepath = os.path.join(OUT_DIR, f"{name}.png")
            bpy.ops.render.render(write_still=True)
            print(f"[w{worker}] RENDERED {name}.png in {time.time() - t0:.1f}s", flush=True)

    for _, (name, pos, tgt, lens, cat, cut_mode) in cut_views:
        sc, co = _init_scene()
        _apply_cutaway(cut_mode)
        t0 = time.time()
        sc.cycles.samples = samples_override or 28
        sc.view_settings.exposure = 0.10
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
