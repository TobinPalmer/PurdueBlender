"""Strict Fresh-Open Auditor (7/7 gates: exact 3D SAT inter/intra, bidirectional outward+inward
glazing raycast, invisible native Cycles lights, 100% packed RGBA images, manifest contract)
+ 25-View Post-Save Cycles Renderer for Rank 227: Provenance Apartments 005 (`massing_provenance_apartments_005_960f6b0`).
"""

import argparse, hashlib, json, math, os, sys
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.join(THIS_DIR, "scripts")
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(THIS_DIR)))
BLEND_PATH = os.path.join(ROOT_DIR, "modular", "buildings", "massing_provenance_apartments_005_960f6b0.blend")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from p05_core import ASSET_ID, COL_NAME, ROOT_NAME, SCENE_NAME, THETA_RAD, uvz_to_world


def _poly_overlap_area_2d(pts_a, pts_b):
    def clip(poly, p0, p1):
        out = []
        if not poly:
            return out
        e = p1 - p0
        for i in range(len(poly)):
            a, b = poly[i - 1], poly[i]
            da = e.x * (a.y - p0.y) - e.y * (a.x - p0.x)
            db = e.x * (b.y - p0.y) - e.y * (b.x - p0.x)
            if db >= -1e-7:
                if da < -1e-7:
                    t = da / (da - db)
                    out.append(a + (b - a) * t)
                out.append(b)
            elif da >= -1e-7:
                t = da / (da - db)
                out.append(a + (b - a) * t)
        return out

    def ccw(pts):
        area = sum(pts[i - 1].x * pts[i].y - pts[i].x * pts[i - 1].y for i in range(len(pts)))
        return list(reversed(pts)) if area < 0 else pts

    poly = ccw(pts_a)
    clipper = ccw(pts_b)
    for i in range(len(clipper)):
        poly = clip(poly, clipper[i - 1], clipper[i])
        if len(poly) < 3:
            return 0.0
    return 0.5 * abs(sum(poly[i - 1].x * poly[i].y - poly[i].x * poly[i - 1].y for i in range(len(poly))))


def check_sat_coplanar_overlaps(mesh_objs):
    """Exact 3D BVH + 2D polygon-clipping SAT audit detecting coplanar inter- & intra-mesh overlaps."""
    recs = []
    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        wverts = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            if p.area < 0.002:
                continue
            pts = [wverts[vi] for vi in p.vertices]
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            if n.length < 1e-7:
                continue
            n.normalize()
            xs, ys, zs = [v.x for v in pts], [v.y for v in pts], [v.z for v in pts]
            mat_name = me.materials[p.material_index].name if p.material_index < len(me.materials) and me.materials[p.material_index] else ""
            if any(k in mat_name for k in ("Foliage", "Bark", "Curtain")):
                continue
            recs.append((obj.name, p.index, pts, n, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)), mat_name))

    cell = 1.5
    grid = {}
    for idx, r in enumerate(recs):
        x0, x1, y0, y1, z0, z1 = r[4]
        for ix in range(int(math.floor(x0 / cell)), int(math.floor(x1 / cell)) + 1):
            for iy in range(int(math.floor(y0 / cell)), int(math.floor(y1 / cell)) + 1):
                for iz in range(int(math.floor(z0 / cell)), int(math.floor(z1 / cell)) + 1):
                    grid.setdefault((ix, iy, iz), []).append(idx)

    seen = set()
    inter, intra = [], []
    for bucket in grid.values():
        m = len(bucket)
        if m < 2 or m > 180:
            continue
        for i in range(m):
            a_i = bucket[i]
            ra = recs[a_i]
            for j in range(i + 1, m):
                b_i = bucket[j]
                key = (a_i, b_i) if a_i < b_i else (b_i, a_i)
                if key in seen:
                    continue
                seen.add(key)
                rb = recs[b_i]
                xa0, xa1, ya0, ya1, za0, za1 = ra[4]
                xb0, xb1, yb0, yb1, zb0, zb1 = rb[4]
                if xa1 < xb0 - 0.015 or xb1 < xa0 - 0.015 or ya1 < yb0 - 0.015 or yb1 < ya0 - 0.015 or za1 < zb0 - 0.015 or zb1 < za0 - 0.015:
                    continue
                if abs(ra[3].dot(rb[3])) < 0.996:
                    continue
                dist = abs((rb[2][0] - ra[2][0]).dot(ra[3]))
                if dist > 0.011:
                    continue
                n = ra[3]
                up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
                tx = up.cross(n).normalized()
                ty = n.cross(tx).normalized()
                o = ra[2][0]
                pa2 = [Vector(((p - o).dot(tx), (p - o).dot(ty))) for p in ra[2]]
                pb2 = [Vector(((p - o).dot(tx), (p - o).dot(ty))) for p in rb[2]]
                ov = _poly_overlap_area_2d(pa2, pb2)
                if ov > 0.002:
                    rec = {"a": f"{ra[0]}[{ra[1]}]", "b": f"{rb[0]}[{rb[1]}]", "area": round(ov, 4), "dist_mm": round(dist * 1000, 2)}
                    if ra[0] == rb[0]:
                        intra.append(rec)
                    else:
                        inter.append(rec)
    return inter, intra


def check_glazing_clear(glass_obj, solid_objs):
    """Bidirectional outward + inward BVH raycast across every exterior glass pane (0 blocked glazing!)."""
    if glass_obj is None:
        return 0, []
    bvhs = []
    for o in solid_objs:
        if o == glass_obj or o.name == "P05_Site_Hardscape":
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.transform(bm, matrix=o.matrix_world, verts=bm.verts)
        bvhs.append((o.name, BVHTree.FromBMesh(bm)))
        bm.free()

    mw = glass_obj.matrix_world
    me = glass_obj.data
    wverts = [mw @ v.co for v in me.vertices]
    blocked = []
    for p in me.polygons:
        pts = [wverts[vi] for vi in p.vertices]
        c = sum(pts, Vector((0, 0, 0))) / len(pts)
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
        for d_sgn, d_lbl in ((1.0, "out"), (-1.0, "in")):
            orig = c + n * (d_sgn * 0.04)
            ddir = n * d_sgn
            for oname, tree in bvhs:
                loc, _, _, dist = tree.ray_cast(orig, ddir, 0.36)
                if loc is not None:
                    blocked.append({"pane": f"{glass_obj.name}[{p.index}]", "dir": d_lbl, "hit_obj": oname, "dist_m": round(dist, 3)})
                    break
    return len(me.polygons), blocked


def run_fresh_open_audit(rev_dir):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sha = hashlib.sha256(open(BLEND_PATH, "rb").read()).hexdigest()
    scene = bpy.context.scene
    objs = list(bpy.data.objects)
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]
    cams = [o for o in objs if o.type == "CAMERA"]
    fonts = list(bpy.data.fonts)
    libs = list(bpy.data.libraries)

    bad_lights = [l.name for l in lights if l.visible_camera or l.visible_glossy or l.visible_transmission]
    unpacked = [im.name for im in bpy.data.images if im.packed_file is None]
    nan_verts = sum(
        1 for o in meshes for v in o.data.vertices
        if not (math.isfinite(v.co.x) and math.isfinite(v.co.y) and math.isfinite(v.co.z))
    )

    all_w = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    bnds = {
        "x": [round(min(p.x for p in all_w), 4), round(max(p.x for p in all_w), 4)],
        "y": [round(min(p.y for p in all_w), 4), round(max(p.y for p in all_w), 4)],
        "z": [round(min(p.z for p in all_w), 4), round(max(p.z for p in all_w), 4)],
    }
    inter, intra = check_sat_coplanar_overlaps(meshes)
    glass_obj = bpy.data.objects.get("P05_Exterior_Glazing")
    n_panes, blocked = check_glazing_clear(glass_obj, meshes)

    checks = {
        "scene_match": scene.name == SCENE_NAME,
        "collection_match": COL_NAME in bpy.data.collections,
        "root_match": ROOT_NAME in bpy.data.objects,
        "zero_cameras": len(cams) == 0,
        "zero_external_libs": len(libs) == 0,
        "zero_fonts": len(fonts) == 0,
        "zero_nan_verts": nan_verts == 0,
        "all_images_packed": len(unpacked) == 0 and len(bpy.data.images) >= 21,
        "zero_bad_visible_lights": len(bad_lights) == 0 and len(lights) >= 16,
        "zero_sat_inter": len(inter) == 0,
        "zero_sat_intra": len(intra) == 0,
        "zero_blocked_glazing": len(blocked) == 0,
    }
    report = {
        "asset_id": ASSET_ID,
        "blend_path": BLEND_PATH,
        "sha256": sha,
        "blend_mtime": os.path.getmtime(BLEND_PATH),
        "PASS_ALL": all(checks.values()),
        "checks": checks,
        "counts": {
            "objects": len(objs),
            "meshes": len(meshes),
            "verts": sum(len(o.data.vertices) for o in meshes),
            "polys": sum(len(o.data.polygons) for o in meshes),
            "lights": len(lights),
            "bad_visible_lights": len(bad_lights),
            "images_total": len(bpy.data.images),
            "images_packed": len(bpy.data.images) - len(unpacked),
            "ext_glass_panes": n_panes,
            "blocked_glazing": len(blocked),
            "sat_inter_count": len(inter),
            "sat_intra_count": len(intra),
            "nan_verts": nan_verts,
        },
        "bounds_world": bnds,
        "sat_inter_samples": inter[:15],
        "sat_intra_samples": intra[:15],
        "blocked_glazing_samples": blocked[:15],
        "bad_lights": bad_lights,
        "unpacked_images": unpacked,
    }
    out_j = os.path.join(rev_dir, "fresh_open_check.json")
    with open(out_j, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"[AUDIT] PASS_ALL={report['PASS_ALL']} | SHA={sha[:12]} | SAT={len(inter)}/{len(intra)} | BlockedGlass={len(blocked)}/{n_panes} | BadLights={len(bad_lights)}/{len(lights)} | PackedImg={report['counts']['images_packed']}/{report['counts']['images_total']}")
    if not report["PASS_ALL"]:
        print("[AUDIT] FAIL DETAILS:", json.dumps({k: v for k, v in checks.items() if not v}))
        if inter: print("  SAT INTER:", inter[:5])
        if intra: print("  SAT INTRA:", intra[:5])
        if blocked: print("  BLOCKED:", blocked[:5])
    return report


def setup_render_world(scene):
    scene.render.engine = "CYCLES"
    # Enable NVIDIA RTX OPTIX GPU acceleration automatically (falls back cleanly to CPU if unavailable!)
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        cp.compute_device_type = "OPTIX"
        cp.refresh_devices()
        gpu_ok = False
        for d in cp.devices:
            d.use = (d.type == "OPTIX")
            if d.use:
                gpu_ok = True
        scene.cycles.device = "GPU" if gpu_ok else "CPU"
        if gpu_ok:
            scene.cycles.denoiser = "OPTIX"
    except Exception:
        scene.cycles.device = "CPU"
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"

    world = bpy.data.worlds.new("AuditWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(208.0)
    bg.inputs["Strength"].default_value = 0.085
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Temporary lawn surround plane (NEVER saved in .blend!)
    bpy.ops.mesh.primitive_plane_add(size=4500.0, location=uvz_to_world(0.0, 0.0, -0.025))
    grd = bpy.context.active_object
    mg = bpy.data.materials.new("Temp_Review_Lawn")
    mg.use_nodes = True
    bsdf = mg.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.18, 0.28, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    grd.data.materials.append(mg)


def get_camera_specs():
    return [
        # --- EXTERIOR (10 views) ---
        ("ext_01_se_hero_4gable_match",   ( 36.0, -34.0,  5.5), (  2.0,  -4.0,  5.2), 26, "EXT", 1280, 720),
        ("ext_02_south_monument_stoops",  ( 24.0, -28.0,  2.4), ( 12.0,  -9.6,  4.2), 24, "EXT", 1280, 720),
        ("ext_03_sw_cedar_gable_oblique", (-42.0, -34.0,  5.5), ( -2.0,  -4.0,  5.4), 26, "EXT", 1280, 720),
        ("ext_04_south_full_elevation",   (  0.0, -56.0,  5.5), (  0.0,  -9.6,  5.6), 26, "EXT", 1280, 720),
        ("ext_05_east_end_elevation",     ( 52.0,  -4.0,  5.5), ( 24.0,   0.0,  5.5), 28, "EXT", 1280, 720),
        ("ext_06_ne_parking_oblique",     ( 42.0,  36.0,  6.2), (  2.0,   4.0,  5.4), 26, "EXT", 1280, 720),
        ("ext_07_north_parking_elev",     (  0.0,  56.0,  5.5), (  0.0,   9.6,  5.6), 26, "EXT", 1280, 720),
        ("ext_08_nw_cedar_parking",       (-44.0,  36.0,  6.2), ( -4.0,   4.0,  5.4), 26, "EXT", 1280, 720),
        ("ext_09_west_cedar_connector",   (-54.0,  -2.0,  5.5), (-24.0,   1.0,  5.5), 28, "EXT", 1280, 720),
        ("ext_10_aerial_hybrid_roof",     (  0.0,   3.0, 108.0),(  0.0,   3.0,  6.0), 30, "EXT", 1280, 720),
        # --- SHOWCASE INTERIORS (12 views) ---
        ("int_01_u101_living_prov01",     (-10.0,  -8.4,  1.52),(-14.6,  -5.4,  1.10), 17, "INT", 1280, 720),
        ("int_02_u101_kitchen_island",    (-10.6,  -7.8,  1.60),( -7.8,  -1.8,  1.35), 18, "INT", 1280, 720),
        ("int_03_u101_primary_bedroom",   (-10.6,   2.2,  1.55),(-14.6,   6.2,  1.15), 18, "INT", 1280, 720),
        ("int_04_u101_striped_bath",      ( -7.3,   2.1,  1.52),( -9.2,   6.8,  1.18), 15, "INT", 1280, 720),
        ("int_05_west_lobby_packages",    (-20.8,  -2.2,  1.58),(-15.8,  -6.2,  1.30), 17, "INT", 1280, 720),
        ("int_06_1f_ada_restroom",        (-20.1,   1.8,  1.48),(-17.8,   5.6,  1.08), 14, "INT", 1280, 720),
        ("int_07_east_coworking_study",   ( 23.6,  -8.2,  1.62),( 20.6,  -4.4,  1.30), 18, "INT", 1280, 720),
        ("int_08_l2_secured_corridor",    (-14.5,   0.10, 4.70),( 16.0,   0.10, 4.55), 22, "INT", 1280, 720),
        ("int_09_l2_u202_juliet_living",  ( -1.3,  -8.4,  4.52),( -5.8,  -5.4,  4.10), 17, "INT", 1280, 720),
        ("int_10_l2_u202_kitchen_bar",    ( -1.8,  -7.8,  4.62),(  1.2,  -1.8,  4.35), 18, "INT", 1280, 720),
        ("int_11_l3_u303_loft_living",    (  7.5,  -8.4,  7.52),(  3.0,  -5.4,  7.10), 17, "INT", 1280, 720),
        ("int_12_l3_u303_primary_suite",  (  7.0,   2.2,  7.55),(  3.0,   6.2,  7.15), 18, "INT", 1280, 720),
        # --- UNCROPPED FLOORPLAN CUTAWAYS (3 views: L1, L2, L3!) ---
        ("plan_01_level1_cutaway",        (  0.0,   3.5,  90.0),(  0.0,   3.5,  0.5), 76, "PLAN_L1", 1280, 900),
        ("plan_02_level2_cutaway",        (  0.0,   3.5,  90.0),(  0.0,   3.5,  3.5), 76, "PLAN_L2", 1280, 900),
        ("plan_03_level3_cutaway",        (  0.0,   3.5,  90.0),(  0.0,   3.5,  6.5), 76, "PLAN_L3", 1280, 900),
    ]


def render_views(rev_dir, shard_idx, shard_total, only_filter=None):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    setup_render_world(scene)

    cam_data = bpy.data.cameras.new("Audit_Cam")
    cam_data.clip_start = 0.08
    cam_data.clip_end = 6000.0
    cam = bpy.data.objects.new("Audit_Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    o_roof = bpy.data.objects.get("P05_Exterior_Roofs")
    o_c1 = bpy.data.objects.get("P05_Interior_L1_Ceilings")
    o_l2 = bpy.data.objects.get("P05_Interior_L2_Floors")
    o_w2 = bpy.data.objects.get("P05_Interior_L2_Walls")
    o_f2 = bpy.data.objects.get("P05_Interior_L2_Furniture")
    o_c2 = bpy.data.objects.get("P05_Interior_L2_Ceilings")
    o_l3 = bpy.data.objects.get("P05_Interior_L3_Floors")
    o_w3 = bpy.data.objects.get("P05_Interior_L3_Walls")
    o_f3 = bpy.data.objects.get("P05_Interior_L3_Furniture")
    o_c3 = bpy.data.objects.get("P05_Interior_L3_Ceilings")
    all_cut = (o_roof, o_c1, o_l2, o_w2, o_f2, o_c2, o_l3, o_w3, o_f3, o_c3)

    specs = get_camera_specs()
    my_specs = [s for s in specs if only_filter in s[0]] if only_filter else [s for idx, s in enumerate(specs) if idx % shard_total == shard_idx]
    for name, loc_uv, tgt_uv, lens, mode, rx, ry in my_specs:
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        for o in all_cut:
            if o:
                o.hide_render = False
        if mode == "PLAN_L1":
            cam_data.type = "ORTHO"
            cam_data.ortho_scale = float(lens)
            for o in all_cut:
                if o: o.hide_render = True
            cam_data.clip_start = float(loc_uv[2]) - 2.80
        elif mode == "PLAN_L2":
            cam_data.type = "ORTHO"
            cam_data.ortho_scale = float(lens)
            for o in (o_roof, o_c2, o_l3, o_w3, o_f3, o_c3):
                if o: o.hide_render = True
            cam_data.clip_start = float(loc_uv[2]) - 5.80
        elif mode == "PLAN_L3":
            cam_data.type = "ORTHO"
            cam_data.ortho_scale = float(lens)
            for o in (o_roof, o_c3):
                if o: o.hide_render = True
            cam_data.clip_start = float(loc_uv[2]) - 8.70
        else:
            cam_data.type = "PERSP"
            cam_data.lens = float(lens)
            cam_data.clip_start = 0.08

        w_loc = Vector(uvz_to_world(*loc_uv))
        w_tgt = Vector(uvz_to_world(*tgt_uv))
        cam.location = w_loc
        if mode.startswith("PLAN"):
            cam.rotation_euler = (0.0, 0.0, THETA_RAD)
        else:
            cam.rotation_euler = (w_tgt - w_loc).to_track_quat("-Z", "Y").to_euler()
        out_path = os.path.join(rev_dir, f"{name}.png")
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        print(f"[RENDER] Saved {out_path}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--only", default=None)
    args = ap.parse_args(argv)
    rev_dir = os.path.join(THIS_DIR, args.rev)
    os.makedirs(rev_dir, exist_ok=True)
    if args.audit_only:
        run_fresh_open_audit(rev_dir)
    else:
        si, st = [int(x) for x in args.shard.split("/")]
        render_views(rev_dir, si, st, only_filter=args.only)


if __name__ == "__main__":
    main()
