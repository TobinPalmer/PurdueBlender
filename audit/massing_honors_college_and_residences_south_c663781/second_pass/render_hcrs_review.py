"""Fresh-open audit (welded-box 3D SAT + bi-directional glazing BVH + manifest neighbor clearance) & 25-view Cycles review renderer for HCRS (Rank 94)."""
import os, sys, json, math, time, hashlib, argparse
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
SCRIPTS_DIR = os.path.join(ROOT_WIN, "audit", "massing_honors_college_and_residences_south_c663781", "second_pass", "scripts")
BLEND_PATH = os.path.join(ROOT_WIN, "modular", "buildings", "massing_honors_college_and_residences_south_c663781.blend")
MANIFEST_PATH = os.path.join(ROOT_WIN, "modular", "manifest.json")
OUT_BASE = os.path.join(ROOT_WIN, "audit", "massing_honors_college_and_residences_south_c663781", "second_pass")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from hcrs_core import to_world, CX_W, CY_W


def _file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""): h.update(chunk)
    return h.hexdigest()


def _extract_welded_boxes(obj):
    """Weld coincident vertices first, then extract 6-face OBB/box components transformed back to local HCRS frame for exact SAT."""
    from hcrs_core import CA, SA
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    mw = obj.matrix_world
    visited = set()
    boxes = []
    for f in bm.faces:
        if f.index in visited: continue
        stack = [f]; comp = []; visited.add(f.index)
        while stack:
            cur = stack.pop(); comp.append(cur)
            for e in cur.edges:
                for lf in e.link_faces:
                    if lf.index not in visited:
                        visited.add(lf.index); stack.append(lf)
        if len(comp) != 6: continue
        us, vs, zs = [], [], []
        for cf in comp:
            for v in cf.verts:
                p = mw @ v.co
                dx, dy = p.x - CX_W, p.y - CY_W
                us.append(dx * CA + dy * SA)
                vs.append(-dx * SA + dy * CA)
                zs.append(p.z)
        u0, u1, v0, v1, z0, z1 = min(us), max(us), min(vs), max(vs), min(zs), max(zs)
        if (u1 - u0) > 1e-3 and (v1 - v0) > 1e-3 and (z1 - z0) > 1e-3:
            boxes.append((obj.name, u0, u1, v0, v1, z0, z1))
    bm.free()
    return boxes


def run_fresh_open_audit(out_dir):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    expected_scene = "Building_massing_honors_college_and_residences_south_c663781"
    expected_col = "Asset_massing_honors_college_and_residences_south_c663781"
    expected_root = "AssetRoot_massing_honors_college_and_residences_south_c663781"

    scene_ok = (len(bpy.data.scenes) == 1 and bpy.context.scene.name == expected_scene)
    col = bpy.data.collections.get(expected_col)
    col_ok = (col is not None and len(bpy.data.collections) == 1)
    root = bpy.data.objects.get(expected_root)
    root_ok = (root is not None and root.type == "EMPTY" and (root.location - Vector((0, 0, 0))).length < 1e-5)

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [o for o in bpy.data.objects if o.type == "FONT"]
    bad_lights = [o.name for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    unpacked = [i.name for i in bpy.data.images if i.packed_file is None]
    ext_libs = [l.filepath for l in bpy.data.libraries]

    bmin = [1e9, 1e9, 1e9]; bmax = [-1e9, -1e9, -1e9]; nans = 0
    for o in meshes:
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            if any(math.isnan(c) or math.isinf(c) for c in p): nans += 1
            for k in range(3):
                bmin[k] = min(bmin[k], p[k]); bmax[k] = max(bmax[k], p[k])

    # Manifest neighbor collision check (0 collisions!)
    neighbor_hits = []
    if os.path.exists(MANIFEST_PATH):
        man = json.load(open(MANIFEST_PATH))
        for a in man.get("assets", []):
            aid = a.get("id", "")
            if aid in ("massing_honors_college_and_residences_south_c663781", "campus_site"): continue
            bw = a.get("bounds_world_m") or a.get("exterior_bounds_world_m")
            if bw and len(bw) >= 2:
                nx0, nx1 = bw[0]; ny0, ny1 = bw[1]
                if min(bmax[0], nx1) > max(bmin[0], nx0) and min(bmax[1], ny1) > max(bmin[1], ny0):
                    neighbor_hits.append(aid)

    # Welded-box strict 3D SAT overlap check (tol = 0.008m)
    boxes = []
    for o in meshes:
        boxes.extend(_extract_welded_boxes(o))
    overlaps = []
    eps = 0.008
    n_b = len(boxes)
    for i in range(n_b):
        n1, ax0, ax1, ay0, ay1, az0, az1 = boxes[i]
        for j in range(i + 1, n_b):
            n2, bx0, bx1, by0, by1, bz0, bz1 = boxes[j]
            ox = min(ax1, bx1) - max(ax0, bx0)
            if ox <= eps: continue
            oy = min(ay1, by1) - max(ay0, by0)
            if oy <= eps: continue
            oz = min(az1, bz1) - max(az0, bz0)
            if oz <= eps: continue
            overlaps.append({"a": n1, "b": n2, "ov": [round(ox, 4), round(oy, 4), round(oz, 4)],
                             "local_uvz": [round(0.5*(max(ax0,bx0)+min(ax1,bx1)), 2), round(0.5*(max(ay0,by0)+min(ay1,by1)), 2), round(0.5*(max(az0,bz0)+min(az1,bz1)), 2)]})

    # Bi-directional exterior glazing BVH raycast (0 blocked outward AND inward!)
    opaque_verts = []; opaque_polys = []; glass_samples = []
    for o in meshes:
        mw = o.matrix_world
        mats = [m.name if m else "" for m in o.data.materials]
        base = len(opaque_verts)
        for v in o.data.vertices:
            opaque_verts.append(mw @ v.co)
        for p in o.data.polygons:
            mn = mats[p.material_index] if p.material_index < len(mats) else ""
            if mn in ("HCRS_Glass", "HCRS_FrostedGlass"):
                if o.name in ("HCRS_Exterior_Shell", "HCRS_Roof_Assembly"):
                    c = mw @ p.center
                    n = (mw.to_3x3() @ p.normal).normalized()
                    glass_samples.append((o.name, mn, c, n))
            else:
                opaque_polys.append(tuple(base + vi for vi in p.vertices))
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    blocked = []
    for oname, mn, c, n in glass_samples:
        hit_out = bvh.ray_cast(c + n * 0.04, n, 0.22)
        hit_in  = bvh.ray_cast(c - n * 0.04, -n, 0.22)
        if hit_out[0] is not None or hit_in[0] is not None:
            blocked.append({"obj": oname, "mat": mn, "world": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                            "out": hit_out[0] is not None, "in": hit_in[0] is not None})

    pass_all = (
        scene_ok and col_ok and root_ok and len(cams) == 0 and len(fonts) == 0
        and len(bad_lights) == 0 and len(unpacked) == 0 and len(ext_libs) == 0
        and nans == 0 and len(neighbor_hits) == 0 and len(overlaps) == 0
        and len(blocked) == 0 and len(boxes) > 0
    )
    report = {
        "blend_path": BLEND_PATH, "blend_bytes": os.path.getsize(BLEND_PATH),
        "blend_mtime": os.path.getmtime(BLEND_PATH), "blend_sha256": _file_sha256(BLEND_PATH),
        "PASS_ALL": pass_all, "scene": bpy.context.scene.name, "scene_ok": scene_ok,
        "collection": expected_col, "col_ok": col_ok, "root": expected_root, "root_ok": root_ok,
        "meshes": [o.name for o in meshes], "lights_total": len(lights), "bad_lights": bad_lights,
        "cameras_leaked": len(cams), "fonts_leaked": len(fonts),
        "images_total": len(bpy.data.images), "unpacked_images": unpacked, "external_libs": ext_libs,
        "nan_verts": nans, "neighbor_collisions": neighbor_hits,
        "bounds_world_min": [round(x, 3) for x in bmin], "bounds_world_max": [round(x, 3) for x in bmax],
        "sat_boxes_audited": len(boxes), "sat_overlaps_count": len(overlaps), "sat_overlaps_sample": overlaps[:15],
        "glazing_checked": len(glass_samples), "blocked_glazing_count": len(blocked), "blocked_glazing_sample": blocked[:15],
    }
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "fresh_open_check.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(f"AUDIT PASS_ALL={pass_all} | Boxes={len(boxes)} | SAT={len(overlaps)} | BlockedGlass={len(blocked)}/{len(glass_samples)} | Neighbors={len(neighbor_hits)} | Images={len(bpy.data.images)} | SHA256={report['blend_sha256'][:16]}", flush=True)
    for ov in overlaps[:12]: print("  SAT OVERLAP:", ov, flush=True)
    for bl in blocked[:12]: print("  BLOCKED GLASS:", bl, flush=True)
    return report


def setup_review_world(scene, is_interior=False):
    w = bpy.data.worlds.new("ReviewWorld")
    scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "PREETHAM"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(150.0)  # Sunny golden Purdue SE/South afternoon sun lighting Russell St & State St!
    sky.turbidity = 2.0
    bg.inputs["Strength"].default_value = 0.50 if is_interior else 1.15
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sun = bpy.data.objects.get("ReviewSun")
    if sun is None:
        sd = bpy.data.lights.new("ReviewSun", type="SUN"); sd.angle = math.radians(1.2)
        sun = bpy.data.objects.new("ReviewSun", sd); scene.collection.objects.link(sun)
    sun.data.energy = 2.8 if is_interior else 4.6
    sun.rotation_euler = (math.radians(48.0), math.radians(12.0), math.radians(-58.0))

    if bpy.data.objects.get("ReviewHorizon") is None:
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=260.0)
        m = bpy.data.meshes.new("ReviewHorizon"); bm.to_mesh(m); bm.free()
        mat = bpy.data.materials.new("ReviewHorizonMat"); mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (0.26, 0.34, 0.21, 1.0); bsdf.inputs["Roughness"].default_value = 0.94
        m.materials.append(mat)
        ho = bpy.data.objects.new("ReviewHorizon", m); ho.location = (CX_W, CY_W, -0.08)
        scene.collection.objects.link(ho)


def _point_cam(cam, loc_uvz, tgt_uvz, lens=28.0):
    loc = Vector(to_world(*loc_uvz))
    tgt = Vector(to_world(*tgt_uvz))
    cam.location = loc
    cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.clip_start = 0.12
    cam.data.clip_end = 1200.0


def get_views():
    """25 curated Cycles views (local HCRS uvz mapped to WORLD): 10 Exterior, 12 Interior & 3 Cutaways."""
    return [
        # 10 Exterior Views (matching sv_02, sv_03, sv_07..09, 4 uncropped elevations & esri_z20!)
        ("ext_01_se_hero_russell",   ( 62.0, -76.0, 11.0), (  2.0, -10.0, 12.0), 32, False, []),
        ("ext_02_ne_portal_hero",    ( 52.0,  78.0, 11.0), ( -2.0,  16.0, 12.0), 32, False, []),
        ("ext_03_sw_glass_towers",   (-62.0, -74.0, 11.0), ( -2.0, -10.0, 12.0), 32, False, []),
        ("ext_04_nw_courtyard",      (-58.0,  76.0, 11.0), ( -2.0,  14.0, 12.0), 32, False, []),
        ("ext_05_east_russell_elev", (132.0,   0.0, 14.0), (  0.0,   0.0, 13.0), 34, False, []),
        ("ext_06_west_park_elev",    (-132.0,  0.0, 14.0), (  0.0,   0.0, 13.0), 34, False, []),
        ("ext_07_south_state_elev",  (  2.0, -96.0, 12.0), (  2.0, -20.0, 13.0), 34, False, []),
        ("ext_08_north_plaza_elev",  ( -2.0,  96.0, 12.0), ( -2.0,  20.0, 13.0), 34, False, []),
        ("ext_09_north_portal_close",(  9.0,  62.0,  3.2), ( -2.4,  47.0,  3.2), 28, False, []),
        ("ext_10_aerial_roof_esri",  ( 48.0, -22.0,130.0), (  0.0,   0.0, 14.0), 32, False, []),
        # 12 Interior Views (8 Floor 1 Academic Podium + 4 Floor 2 Residential Pod & Tower Lounges!)
        ("int_01_l1_north_lobby",    ( -4.2,  43.8,  1.8), (  3.6,  32.4,  1.8), 21, True,  []),
        ("int_02_l1_reading_fire",   ( -0.6,  28.6,  1.8), (-11.0,  24.4,  1.6), 21, True,  []),
        ("int_03_l1_innov_forum",    ( -6.2,   2.8,  2.1), (  2.4,  15.5,  1.3), 20, True,  []),
        ("int_04_l1_great_hall",     (  8.8, -32.2,  1.9), (  1.8, -44.2,  1.8), 21, True,  []),
        ("int_05_l1_seminar_studio", ( -6.6, -16.6,  1.9), (  1.6,  -7.4,  1.6), 21, True,  []),
        ("int_06_l1_collaboratory",  (  3.2, -16.4,  1.9), (  8.2,  -5.4,  1.5), 21, True,  []),
        ("int_07_l1_steam_lab",      ( -6.6, -29.8,  1.9), (  1.8, -22.0,  1.6), 21, True,  []),
        ("int_08_l1_ada_restroom",   (  9.1,   7.6,  1.58),( 10.2,   2.8,  1.48),18, True,  []),
        ("int_09_l2_tower_lounge",   ( -0.8,  -4.6,  6.1), ( -8.2,  -1.2,  5.9), 20, True,  []),
        ("int_10_l2_dorm_double",    (  4.4, -12.0,  6.1), ( 11.4,  -8.2,  5.6), 20, True,  []),
        ("int_11_l2_house_kitchen",  (  9.4, -17.1,  6.1), (  6.2, -13.0,  5.8), 20, True,  []),
        ("int_12_l2_res_corridor",   (  2.1, -33.5,  6.1), (  1.8, -14.0,  5.9), 22, True,  []),
        # 3 Uncropped Architectural Cutaways (L1 Academic Plan, L2 Residential Plan & 3D Oblique Section!)
        ("plan_01_l1_academic",      ( 10.0,   0.0,118.0), (  0.0,   0.0,  1.0), 34, False, ["HCRS_Roof_Assembly", "HCRS_Interior_L2", "HCRS_Interior_L3_L6"]),
        ("plan_02_l2_residential",   ( 10.0,   0.0,122.0), (  0.0,   0.0,  5.5), 34, False, ["HCRS_Roof_Assembly", "HCRS_Interior_L3_L6"]),
        ("plan_03_section_oblique",  (-56.0, -56.0, 52.0), (  0.0,  -4.0,  6.5), 32, False, ["HCRS_Roof_Assembly", "HCRS_Interior_L3_L6"]),
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--views", default="")
    ap.add_argument("--samples", type=int, default=32)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    out_dir = os.path.join(OUT_BASE, args.rev)
    os.makedirs(out_dir, exist_ok=True)
    if args.audit_only:
        run_fresh_open_audit(out_dir)
        return

    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    use_gpu = any(d.type in ("OPTIX", "CUDA") for d in prefs.devices)
    for d in prefs.devices:
        d.use = (d.type in ("OPTIX", "CUDA")) if use_gpu else (d.type == "CPU")
    scene.cycles.device = "GPU" if use_gpu else "CPU"
    scene.cycles.samples = args.samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.035
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 2
    scene.cycles.transparent_max_bounces = 4
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"

    cd = bpy.data.cameras.new("ReviewCam")
    cam = bpy.data.objects.new("ReviewCam", cd)
    scene.collection.objects.link(cam)
    scene.camera = cam

    views = get_views()
    wanted = set(v.strip() for v in args.views.split(",") if v.strip()) if args.views else None
    for name, loc, tgt, lens, is_int, hide_list in views:
        if wanted and name not in wanted: continue
        t0 = time.time()
        setup_review_world(scene, is_interior=is_int)
        for o in bpy.data.objects:
            if o.type == "MESH" and o.name.startswith("HCRS_"):
                o.hide_render = (o.name in hide_list)
        _point_cam(cam, loc, tgt, lens=lens)
        scene.render.filepath = os.path.join(out_dir, f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {name}.png in {time.time() - t0:.1f}s (device={scene.cycles.device})", flush=True)


if __name__ == "__main__":
    main()
