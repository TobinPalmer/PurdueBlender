"""Fresh-Open 8-Gate Technical Auditor + RTX 5080 OPTIX GPU 25-View Renderer for Rank 108: Pi Kappa Alpha (PIKE).
Opens modular/buildings/massing_house_301841252_e4f8f05.blend fresh, runs all 8 strict technical gates (manifest
contract, XY bounds, neighbor collisions, NaNs/leaks, packed images, light invisibility, ALL-mesh BVH glazing
overlap check, bi-directional 0.40 m blocked exterior glazing check), writes fresh_open_check.json, stages
render-only University St / Stadium Ave / rear parking lot context, and renders 25 post-save OPTIX views.
"""
import hashlib
import json
import math
import os
import random
import sys
import time
from pathlib import Path
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(r"C:\Users\Tobin\Documents\Blender\PurdueMap") if os.name == "nt" else Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
BLEND_PATH = ROOT / "modular" / "buildings" / "massing_house_301841252_e4f8f05.blend"
MANIFEST_PATH = ROOT / "modular" / "manifest.json"
ROUND_NAME = os.environ.get("PIKE_ROUND", "r01")
OUT_DIR = ROOT / "audit" / "massing_house_301841252_e4f8f05" / "second_pass" / ROUND_NAME
OUT_DIR.mkdir(parents=True, exist_ok=True)

ASSET_ID = "massing_house_301841252_e4f8f05"
EXPECT_SCENE = "Building_massing_house_301841252_e4f8f05"
EXPECT_COLL = "Asset_massing_house_301841252_e4f8f05"
EXPECT_ROOT = "AssetRoot_massing_house_301841252_e4f8f05"


def _enable_optix(sc):
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == backend]
            if gpus:
                for d in prefs.devices:
                    d.use = (d.type == backend)
                sc.cycles.device = "GPU"
                print(f"Cycles GPU enabled: {backend} ({[d.name for d in gpus]})")
                return
        except Exception:
            pass
    sc.cycles.device = "CPU"


def _compute_world_bounds(objs):
    mn, mx = [1e9, 1e9, 1e9], [-1e9, -1e9, -1e9]
    nans = 0
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            if any(math.isnan(c) or math.isinf(c) for c in p):
                nans += 1
                continue
            for i in range(3):
                mn[i] = min(mn[i], p[i])
                mx[i] = max(mx[i], p[i])
    return [[round(mn[i], 4), round(mx[i], 4)] for i in range(3)], nans


def _check_manifest_neighbors(bounds):
    if not MANIFEST_PATH.exists():
        return []
    mf = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    x0, x1 = bounds[0]; y0, y1 = bounds[1]
    hits = []
    for rec in mf.get("assets", mf.get("buildings", [])):
        if not isinstance(rec, dict) or rec.get("id") in (ASSET_ID, "campus_site"):
            continue
        if rec.get("kind") in ("site", "terrain", "ground"):
            continue
        b = rec.get("bounds_world_m") or rec.get("world_bounds_m")
        if not b or len(b) < 2:
            continue
        if x0 < b[0][1] and x1 > b[0][0] and y0 < b[1][1] and y1 > b[1][0]:
            hits.append(rec.get("id"))
    return hits


def _build_bvh(obj):
    deps = bpy.context.evaluated_depsgraph_get()
    eo = obj.evaluated_get(deps)
    me = eo.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.transform(obj.matrix_world)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    tree = BVHTree.FromBMesh(bm)
    bm.free()
    eo.to_mesh_clear()
    return tree


def _audit_fresh_open():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    sc = bpy.context.scene
    coll = bpy.data.collections.get(EXPECT_COLL)
    root = bpy.data.objects.get(EXPECT_ROOT)
    objs = list(coll.objects) if coll else []
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]

    bounds, nans = _compute_world_bounds(meshes)
    neighbor_hits = _check_manifest_neighbors(bounds)
    unpacked = [im.name for im in bpy.data.images if im.packed_file is None and im.source == "FILE"]
    bad_lights = [l.name for l in lights if (l.visible_camera or l.visible_glossy or l.visible_transmission)]
    leaked_cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    leaked_fonts = [o.name for o in bpy.data.objects if o.type == "FONT"]
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    trees = {o.name: _build_bvh(o) for o in meshes}
    glass_ov = []
    if "PKA_Exterior_Glazing" in trees:
        gt = trees["PKA_Exterior_Glazing"]
        for nm, t in trees.items():
            if nm != "PKA_Exterior_Glazing":
                ov = gt.overlap(t)
                if ov:
                    glass_ov.append({"other": nm, "pairs": len(ov)})

    blocked = []
    total_g = 0
    g_obj = bpy.data.objects.get("PKA_Exterior_Glazing")
    if g_obj:
        others = [(nm, t) for nm, t in trees.items() if nm != "PKA_Exterior_Glazing"]
        mw = g_obj.matrix_world
        for poly in g_obj.data.polygons:
            total_g += 1
            c = mw @ poly.center
            n = (mw.to_3x3() @ poly.normal).normalized()
            for sgn in (+1.0, -1.0):
                orig = c + n * (sgn * 0.035)
                hit_nm = None
                for nm, t in others:
                    loc, _, _, dist = t.ray_cast(orig, n * sgn, 0.35)
                    if loc is not None:
                        hit_nm = (nm, round(dist, 3))
                        break
                if hit_nm:
                    blocked.append({"center": [round(v, 2) for v in c], "dir": sgn, "hit": hit_nm})
                    break

    disk_sha = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    gates = {
        "manifest_contract": (sc.name == EXPECT_SCENE and coll is not None and root is not None and tuple(round(v, 4) for v in root.location) == (0.0, 0.0, 0.0)),
        "within_manifest_xy_bounds": (bounds[0][0] >= -286.30 and bounds[0][1] <= -269.20 and bounds[1][0] >= 381.90 and bounds[1][1] <= 425.40),
        "zero_neighbor_collisions": (len(neighbor_hits) == 0),
        "zero_nans_and_leaks": (nans == 0 and len(leaked_cams) == 0 and len(leaked_fonts) == 0 and len(ext_libs) == 0),
        "all_images_packed": (len(unpacked) == 0 and len(bpy.data.images) >= 16),
        "all_lights_invisible": (len(bad_lights) == 0 and len(lights) >= 20),
        "zero_glazing_bvh_overlaps": (len(glass_ov) == 0),
        "zero_blocked_exterior_glazing": (len(blocked) == 0 and total_g >= 60),
    }
    pass_all = all(gates.values())
    report = {
        "asset_id": ASSET_ID, "round": ROUND_NAME, "PASS_ALL": pass_all, "gates": gates,
        "blend_sha256": disk_sha, "blend_bytes": BLEND_PATH.stat().st_size,
        "scene": sc.name, "collection": coll.name if coll else None, "root": root.name if root else None,
        "mesh_count": len(meshes), "light_count": len(lights),
        "verts": sum(len(o.data.vertices) for o in meshes),
        "polys": sum(len(o.data.polygons) for o in meshes),
        "images_packed": len(bpy.data.images), "bounds_world_m": bounds,
        "neighbor_collisions": neighbor_hits, "glass_overlaps": glass_ov,
        "total_glazing_panes": total_g, "blocked_glazing": len(blocked),
        "blocked_samples": blocked[:12],
    }
    (OUT_DIR / "fresh_open_check.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"FRESH_OPEN_AUDIT PASS_ALL={pass_all} | gates={gates} | glazing={total_g} blocked={len(blocked)} ov={glass_ov}")
    if blocked:
        print("BLOCKED DETAILS:", blocked[:12])
    return pass_all


def _make_mat(name, col, rough=0.82):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    return m


def _add_render_only_context(sc):
    """Render-only N. University St., W. Stadium Ave., rear parking lot, lawn & campus trees (NEVER saved!)."""
    bm = bmesh.new()
    mats = [
        _make_mat("_Ctx_Grass", (0.14, 0.25, 0.09), 0.90),
        _make_mat("_Ctx_Asphalt", (0.14, 0.145, 0.155), 0.86),
        _make_mat("_Ctx_Sidewalk", (0.64, 0.63, 0.60), 0.84),
        _make_mat("_Ctx_Yellow", (0.78, 0.62, 0.12), 0.72),
        _make_mat("_Ctx_White", (0.86, 0.86, 0.84), 0.72),
        _make_mat("_Ctx_Bark", (0.20, 0.14, 0.10), 0.88),
        _make_mat("_Ctx_LeafG", (0.11, 0.24, 0.08), 0.72),
        _make_mat("_Ctx_LeafA", (0.48, 0.22, 0.08), 0.72),
    ]
    def box(x0, x1, y0, y1, z0, z1, mi):
        vs = [bm.verts.new((x0, y0, z0)), bm.verts.new((x1, y0, z0)), bm.verts.new((x1, y1, z0)), bm.verts.new((x0, y1, z0)),
              bm.verts.new((x0, y0, z1)), bm.verts.new((x1, y0, z1)), bm.verts.new((x1, y1, z1)), bm.verts.new((x0, y1, z1))]
        for ids in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            bm.faces.new([vs[i] for i in ids]).material_index = mi

    # Campus lawn base
    box(-355, -205, 325, 485, -0.10, -0.02, 0)
    # N. University St. (East, X=-261.0..-250.5) & Sidewalk (X=-265.2..-261.2)
    box(-261.0, -250.5, 325, 485, -0.02, 0.02, 1)
    box(-256.0, -255.85, 325, 485, 0.02, 0.026, 3)
    box(-255.70, -255.55, 325, 485, 0.02, 0.026, 3)
    box(-265.2, -261.2, 325, 434.0, -0.02, 0.04, 2)
    # Front concrete walkway linking Π Κ Α terrace (X=-269.4) to University St sidewalk (X=-265.2)
    box(-269.45, -265.15, 401.2, 406.1, -0.02, 0.05, 2)
    # W. Stadium Ave. (North, Y=434.0..446.0) & Sidewalk (Y=430.2..433.8)
    box(-355, -205, 434.0, 446.0, -0.02, 0.025, 1)
    box(-355, -205, 439.8, 440.1, 0.025, 0.032, 3)
    box(-355, -261.0, 430.2, 433.8, -0.02, 0.04, 2)
    # West Asphalt Fraternity Parking Lot (X=-305.0..-286.6, Y=380.0..434.0) w/ crisp white stall stripes!
    box(-305.0, -286.6, 380.0, 434.0, -0.02, 0.02, 1)
    box(-286.6, -285.8, 399.5, 405.5, -0.02, 0.035, 2)  # Rear entry apron
    for sy in range(384, 426, 3):
        box(-292.0, -287.2, sy - 0.07, sy + 0.07, 0.02, 0.026, 4)
        box(-304.2, -299.4, sy - 0.07, sy + 0.07, 0.02, 0.026, 4)

    # Lush organic deciduous campus trees w/ tapered cylindrical trunks & dense multi-branch canopies!
    def cyl(cx, cy, z0, z1, r0, r1, mi, segs=10):
        bot = [bm.verts.new((cx + r0 * math.cos(2 * math.pi * i / segs), cy + r0 * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        top = [bm.verts.new((cx + r1 * math.cos(2 * math.pi * i / segs), cy + r1 * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new([bot[i], bot[j], top[j], top[i]]).material_index = mi
    rng = random.Random(790)
    for tx, ty, h, cr, lmi in [
        (-266.0, 380.2, 9.5, 3.2, 6), (-266.0, 427.8, 8.8, 2.9, 7),
        (-245.0, 418.0, 10.5, 3.6, 6), (-245.0, 390.0, 9.8, 3.3, 7),
        (-297.5, 431.0, 8.2, 2.7, 6),
    ]:
        cyl(tx, ty, 0.0, h * 0.46, 0.24, 0.14, 5, 10)
        for b in range(5):
            ba = b * (2 * math.pi / 5.0) + 0.3
            bx, by = tx + math.cos(ba) * cr * 0.42, ty + math.sin(ba) * cr * 0.42
            for _ in range(48):
                ang = rng.uniform(0, 2 * math.pi)
                rad = rng.uniform(0.1, cr * 0.72)
                lx, ly = bx + math.cos(ang) * rad, by + math.sin(ang) * rad
                lz = h * 0.38 + rng.uniform(0.0, h * 0.58)
                s = rng.uniform(0.48, 0.88)
                ca, sa = math.cos(ang), math.sin(ang)
                pts = [(lx - ca * s * 0.45, ly - sa * s * 0.45, lz - 0.12), (lx - sa * s * 0.55, ly + ca * s * 0.55, lz + 0.12),
                       (lx + ca * s * 0.88, ly + sa * s * 0.88, lz + 0.25), (lx + sa * s * 0.55, ly - ca * s * 0.55, lz + 0.12)]
                bm.faces.new([bm.verts.new(p) for p in pts]).material_index = lmi

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("_RenderOnlyContext")
    bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    obj = bpy.data.objects.new("_RenderOnlyContext", me)
    sc.collection.objects.link(obj)


def _setup_world(sc, sun_el=34, sun_rot=112, bg_str=0.11, exposure=-1.05):
    w = bpy.data.worlds.new("AuditWorld")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = bg_str
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_el)
    sky.sun_rotation = math.radians(sun_rot)
    sky.altitude = 185.0
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = exposure


def _render_cam(sc, cam, fname, loc, tgt, lens=28.0, samples=56, res=(1280, 720)):
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.clip_start = 0.08
    cam.data.clip_end = 500.0
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.cycles.samples = samples
    sc.render.filepath = str(OUT_DIR / fname)
    bpy.ops.render.render(write_still=True)
    print(f"  Rendered {fname}")


def render_suite():
    sc = bpy.context.scene
    _enable_optix(sc)
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.render.image_settings.file_format = "PNG"

    _add_render_only_context(sc)
    cdata = bpy.data.cameras.new("AuditCam")
    cam = bpy.data.objects.new("AuditCam", cdata)
    sc.collection.objects.link(cam)
    sc.camera = cam

    # 1. EXTERIOR SUITE (ext_01..10)
    ext_views = [
        ("ext_01_east_hero.png",             (-247.5, 403.65, 2.6),  (-273.0, 403.65, 5.6), 26),
        ("ext_02_se_university_oblique.png", (-244.0, 370.0, 6.0),   (-275.0, 402.0, 5.5),  30),
        ("ext_03_ne_stadium_university.png", (-244.0, 439.0, 6.0),   (-276.0, 406.0, 5.5),  30),
        ("ext_04_north_stadium_gable.png",   (-279.5, 452.0, 5.5),   (-279.5, 422.0, 6.0),  28),
        ("ext_05_nw_parking_corner.png",     (-312.0, 439.0, 6.5),   (-282.0, 406.0, 5.8),  30),
        ("ext_06_west_parking_rear.png",     (-319.0, 403.65, 5.8),  (-285.8, 403.65, 5.8), 24),
        ("ext_07_sw_rear_corner.png",        (-312.0, 369.0, 6.5),   (-282.0, 401.0, 5.8),  30),
        ("ext_08_south_gable_elevation.png", (-279.5, 355.0, 5.5),   (-279.5, 385.0, 6.0),  28),
        ("ext_09_high_se_aerial.png",        (-238.0, 368.0, 32.0),  (-278.5, 403.65, 5.5), 34),
        ("ext_10_portico_closeup.png",       (-259.5, 402.8, 2.3),   (-272.5, 403.65, 4.8), 25),
    ]
    for fn, loc, tgt, fl in ext_views:
        if fn.startswith(("ext_05", "ext_06", "ext_07")):
            _setup_world(sc, sun_el=36, sun_rot=248, bg_str=0.11, exposure=-1.05)
        else:
            _setup_world(sc, sun_el=34, sun_rot=112, bg_str=0.11, exposure=-1.05)
        _render_cam(sc, cam, fn, loc, tgt, lens=fl, samples=56)

    # 2. INTERIOR SUITE (int_01..12)
    _setup_world(sc, sun_el=36, sun_rot=115, bg_str=0.07, exposure=-0.35)
    int_views = [
        ("int_01_f1_marble_foyer_stair.png",     (-274.2, 400.8, 1.95),  (-279.2, 406.2, 1.75), 22),
        ("int_02_f1_brotherhood_great_room.png", (-274.0, 413.8, 1.95),  (-279.6, 412.0, 1.55), 21),
        ("int_03_f1_chapter_library.png",        (-275.4, 417.2, 1.95),  (-281.5, 421.2, 1.50), 22),
        ("int_04_f1_chapter_dining_hall.png",    (-275.8, 398.2, 2.00),  (-279.5, 386.5, 1.45), 22),
        ("int_05_f1_commercial_kitchen.png",     (-284.7, 392.4, 1.95),  (-281.2, 397.2, 1.45), 21),
        ("int_06_f1_ada_restroom.png",           (-281.2, 411.8, 1.85),  (-284.7, 413.9, 1.05), 16),
        ("int_07_f2_billiards_rec_lounge.png",   (-275.3, 423.4, 5.15),  (-281.5, 417.6, 4.60), 20),
        ("int_08_f2_chapter_corridor.png",       (-279.68, 392.6, 5.05), (-279.68, 405.0, 4.95), 22),
        ("int_09_f2_brother_suite.png",          (-274.2, 392.8, 5.10),  (-277.8, 397.4, 4.45), 19),
        ("int_10_f2_brother_restroom.png",       (-281.2, 410.4, 4.95),  (-284.6, 413.0, 4.25), 16),
        ("int_11_f3_executive_boardroom.png",    (-275.4, 423.4, 8.15),  (-281.0, 418.8, 7.65), 21),
        ("int_12_f3_academic_study_commons.png", (-284.4, 383.8, 8.15),  (-277.6, 389.8, 7.65), 21),
    ]
    for fn, loc, tgt, fl in int_views:
        _render_cam(sc, cam, fn, loc, tgt, lens=fl, samples=56)

    # 3. CUTAWAY PLANS (plan_01..03)
    _setup_world(sc, sun_el=48, sun_rot=125, bg_str=0.09, exposure=-0.75)
    coll = bpy.data.collections.get(EXPECT_COLL)
    orig_meshes = [o for o in coll.objects if o.type == "MESH"]

    def render_cutaway(fn, z_cut, cam_loc, cam_tgt, lens=34.0):
        temp_objs = []
        for o in orig_meshes:
            o.hide_render = True
            me = o.data.copy()
            bm = bmesh.new()
            bm.from_mesh(me)
            bm.transform(o.matrix_world)
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
            bm.to_mesh(me); bm.free()
            to = bpy.data.objects.new(f"TmpCut_{o.name}", me)
            sc.collection.objects.link(to)
            temp_objs.append(to)
        _render_cam(sc, cam, fn, cam_loc, cam_tgt, lens=lens, samples=48)
        for to in temp_objs:
            m = to.data
            bpy.data.objects.remove(to, do_unlink=True)
            bpy.data.meshes.remove(m)
        for o in orig_meshes:
            o.hide_render = False

    render_cutaway("plan_01_f1_cutaway.png", 3.20, (-242.0, 378.0, 39.0), (-279.0, 403.65, 1.5), lens=36)
    render_cutaway("plan_02_f2_cutaway.png", 6.25, (-242.0, 378.0, 42.0), (-279.0, 403.65, 4.8), lens=36)
    render_cutaway("plan_03_f3_cutaway.png", 9.20, (-242.0, 378.0, 45.0), (-279.0, 403.65, 7.8), lens=36)


def main():
    t0 = time.time()
    ok = _audit_fresh_open()
    if not ok:
        print("AUDIT FAILED — skipping render so fixes happen immediately!")
        sys.exit(2)
    render_suite()
    print(f"ALL 25 POST-SAVE OPTIX RENDERS COMPLETE in {time.time() - t0:.1f}s!")


if __name__ == "__main__":
    main()
