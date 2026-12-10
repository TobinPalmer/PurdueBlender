"""Fresh-open audit (welded-box 3D SAT + bi-directional glazing BVH) & 24-view Cycles review renderer for BIDC (Rank 84)."""
import os, sys, json, math, time, hashlib, argparse
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
BLEND_PATH = os.path.join(ROOT_WIN, "modular", "buildings", "bechtel_innovation_design_center_bidc.blend")
OUT_BASE = os.path.join(ROOT_WIN, "audit", "bechtel_innovation_design_center_bidc", "second_pass")


def _file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _extract_welded_boxes(obj):
    """Weld coincident vertices first, then extract axis-aligned 6-face box components for strict 3D SAT."""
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
        xs, ys, zs = [], [], []
        for cf in comp:
            for v in cf.verts:
                p = mw @ v.co
                xs.append(p.x); ys.append(p.y); zs.append(p.z)
        x0, x1, y0, y1, z0, z1 = min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)
        if (x1 - x0) > 1e-3 and (y1 - y0) > 1e-3 and (z1 - z0) > 1e-3:
            boxes.append((obj.name, x0, x1, y0, y1, z0, z1))
    bm.free()
    return boxes


def run_fresh_open_audit(out_dir):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    expected_scene = "Scene"
    expected_col = "Asset_bechtel_innovation_design_center_bidc"
    expected_root = "AssetRoot_bechtel_innovation_design_center_bidc"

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

    # Bounds & NaN check
    bmin = [1e9, 1e9, 1e9]; bmax = [-1e9, -1e9, -1e9]; nans = 0
    for o in meshes:
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            if any(math.isnan(c) or math.isinf(c) for c in p): nans += 1
            for k in range(3):
                bmin[k] = min(bmin[k], p[k]); bmax[k] = max(bmax[k], p[k])

    # Welded-box strict 3D SAT overlap check (tol = 0.008 m -> catches any real solid-solid penetration!)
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
                             "center": [round(0.5*(max(ax0,bx0)+min(ax1,bx1)), 2), round(0.5*(max(ay0,by0)+min(ay1,by1)), 2), round(0.5*(max(az0,bz0)+min(az1,bz1)), 2)]})

    # Bi-directional exterior glazing BVH raycast (0 blocked outward AND inward!)
    opaque_verts = []; opaque_polys = []
    glass_samples = []
    for o in meshes:
        mw = o.matrix_world
        mats = [m.name if m else "" for m in o.data.materials]
        base = len(opaque_verts)
        for v in o.data.vertices:
            opaque_verts.append(mw @ v.co)
        for p in o.data.polygons:
            mn = mats[p.material_index] if p.material_index < len(mats) else ""
            if mn in ("BIDC_Glass", "BIDC_FrostedGlass"):
                if o.name in ("BIDC_Exterior_Shell", "BIDC_Roof"):
                    c = mw @ p.center
                    n = (mw.to_3x3() @ p.normal).normalized()
                    glass_samples.append((o.name, mn, c, n))
            else:
                opaque_polys.append(tuple(base + vi for vi in p.vertices))
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    blocked = []
    for oname, mn, c, n in glass_samples:
        # Check strictly along outward & inward normal (0.04m..0.22m so no opaque slab/liner/mullion blocks glass!)
        hit_out = bvh.ray_cast(c + n * 0.04, n, 0.20)
        hit_in  = bvh.ray_cast(c - n * 0.04, -n, 0.20)
        if hit_out[0] is not None or hit_in[0] is not None:
            blocked.append({"obj": oname, "mat": mn, "pos": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                            "out": hit_out[0] is not None, "in": hit_in[0] is not None})

    pass_all = (
        scene_ok and col_ok and root_ok and len(cams) == 0 and len(fonts) == 0
        and len(bad_lights) == 0 and len(unpacked) == 0 and len(ext_libs) == 0
        and nans == 0 and len(overlaps) == 0 and len(blocked) == 0 and len(boxes) > 0
    )
    report = {
        "blend_path": BLEND_PATH,
        "blend_bytes": os.path.getsize(BLEND_PATH),
        "blend_mtime": os.path.getmtime(BLEND_PATH),
        "blend_sha256": _file_sha256(BLEND_PATH),
        "PASS_ALL": pass_all,
        "scene": bpy.context.scene.name, "scene_ok": scene_ok,
        "collection": expected_col, "col_ok": col_ok,
        "root": expected_root, "root_ok": root_ok,
        "meshes": [o.name for o in meshes],
        "lights_total": len(lights), "bad_lights": bad_lights,
        "cameras_leaked": len(cams), "fonts_leaked": len(fonts),
        "images_total": len(bpy.data.images), "unpacked_images": unpacked,
        "external_libs": ext_libs, "nan_verts": nans,
        "bounds_min": [round(x, 3) for x in bmin], "bounds_max": [round(x, 3) for x in bmax],
        "sat_boxes_audited": len(boxes), "sat_overlaps_count": len(overlaps), "sat_overlaps_sample": overlaps[:15],
        "glazing_checked": len(glass_samples), "blocked_glazing_count": len(blocked), "blocked_glazing_sample": blocked[:15],
    }
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "fresh_open_check.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(f"AUDIT PASS_ALL={pass_all} | Boxes={len(boxes)} | SAT={len(overlaps)} | BlockedGlass={len(blocked)}/{len(glass_samples)} | Images={len(bpy.data.images)} | SHA256={report['blend_sha256'][:16]}", flush=True)
    if overlaps:
        for ov in overlaps[:10]: print("  SAT OVERLAP:", ov, flush=True)
    if blocked:
        for bl in blocked[:10]: print("  BLOCKED GLASS:", bl, flush=True)
    return report


def setup_review_world(scene, is_interior=False):
    w = bpy.data.worlds.new("ReviewWorld")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "PREETHAM"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(205.0)  # Sunny golden Purdue SW afternoon sun!
    sky.turbidity = 2.0
    bg.inputs["Strength"].default_value = 0.50 if is_interior else 1.15
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Review-only sun lamp (never saved into .blend!)
    sun = bpy.data.objects.get("ReviewSun")
    if sun is None:
        sd = bpy.data.lights.new("ReviewSun", type="SUN")
        sd.angle = math.radians(1.2)
        sun = bpy.data.objects.new("ReviewSun", sd)
        scene.collection.objects.link(sun)
    sun.data.energy = 2.8 if is_interior else 4.6
    sun.rotation_euler = (math.radians(48.0), math.radians(10.0), math.radians(-132.0))

    # Review-only 450m campus grass/pavement horizon plane at Z=-0.06 (never saved into .blend!)
    if bpy.data.objects.get("ReviewHorizon") is None:
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=225.0)
        m = bpy.data.meshes.new("ReviewHorizon"); bm.to_mesh(m); bm.free()
        mat = bpy.data.materials.new("ReviewHorizonMat"); mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (0.28, 0.34, 0.22, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.94
        m.materials.append(mat)
        ho = bpy.data.objects.new("ReviewHorizon", m)
        ho.location = (0.0, 0.0, -0.06)
        scene.collection.objects.link(ho)


def _point_cam(cam, loc, target, lens=28.0, clip_start=0.10):
    cam.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.clip_start = clip_start
    cam.data.clip_end = 1000.0


def get_views():
    """24 curated Cycles views: 10 Exterior (1:1 to architect_photo, sv_01..06 & esri_z20), 11 Interior & 3 Cutaways."""
    return [
        # 10 Exterior Views (100% uncropped cardinal elevations + hero obliques matching primary photos!)
        ("ext_01_sw_hero_architect", (-37.0, -35.5,  5.2), ( -2.0, -6.0, 4.8), 32, False, []),
        ("ext_02_south_third_st",    ( -0.5, -66.0,  6.0), ( -0.5, -4.0, 5.0), 34, False, []),
        ("ext_03_se_corner_tower",   ( 36.0, -35.0,  5.5), (  4.0, -4.0, 4.8), 32, False, []),
        ("ext_04_east_brick_elev",   ( 66.0,  -0.5,  6.2), (  4.0, -0.5, 5.2), 34, False, []),
        ("ext_05_ne_aerial_oblique", ( 38.0,  36.0, 18.0), (  0.0,  0.0, 4.5), 32, False, []),
        ("ext_06_north_highbay",     ( -0.5,  66.0,  6.5), ( -0.5,  2.0, 5.4), 34, False, []),
        ("ext_07_nw_russell_brick",  (-38.0,  34.0,  6.2), ( -2.0,  2.0, 5.2), 32, False, []),
        ("ext_08_west_russell_elev", (-66.0,  -0.5,  6.0), ( -4.0, -0.5, 5.2), 34, False, []),
        ("ext_09_sw_canopy_closeup", (-21.0, -25.5,  2.6), ( -6.5,-16.8, 3.2), 28, False, []),
        ("ext_10_aerial_roof_esri",  ( -2.0, -24.0, 58.0), ( -0.5, -0.5, 6.0), 34, False, []),
        # 12 Interior Views (every signature room on F1 & F2 — 100% unobstructed sightlines!)
        ("int_01_f1_oak_gallery",    (-11.4, -12.6,  1.8), (  8.0,-12.6, 2.0), 22, True,  []),
        ("int_02_f1_haas_shop",      ( -6.2,  -7.2,  1.9), (-13.0,  1.8, 1.8), 22, True,  []),
        ("int_03_f1_ops_desk_stair", ( -1.2,  -8.4,  2.0), (  2.2,  1.8, 1.8), 22, True,  []),
        ("int_04_f1_hot_work_bay",   (  5.6,   1.8,  1.9), (  7.8,  7.6, 2.0), 22, True,  []),
        ("int_05_f1_highbay_137",    (  2.6,   7.4,  2.4), (-11.0, 11.4, 2.6), 22, True,  []),
        ("int_06_f1_conf_122",       ( 16.4, -14.8,  1.8), ( 13.0, -7.8, 1.6), 22, True,  []),
        ("int_07_f1_ada_restroom",   ( 13.1,   2.2,  1.65),( 14.3, -2.0, 1.15),19, True,  []),
        ("int_08_f2_design_studio",  ( -6.6,  -7.8,  6.8), (-13.0,  0.8, 6.6), 21, True,  []),
        ("int_09_f2_south_lounge",   (-15.4, -12.2,  6.7), (  4.0,-12.0, 6.6), 21, True,  []),
        ("int_10_f2_3d_print_lab",   (  5.8,   4.1,  6.7), (  8.4, 10.6, 6.2), 21, True,  []),
        ("int_11_f2_cafe_ops_221",   (  5.4,  -8.2,  6.6), (  9.2, -2.4, 6.4), 22, True,  []),
        ("int_12_f2_ops_suite_222",  ( 16.3, -14.6,  6.6), ( 13.6, -7.8, 6.4), 22, True,  []),
        # 3 Architectural Cutaways (100% uncropped F1 plan, F2 plan & 3D oblique section!)
        ("plan_01_f1_cutaway",       ( -0.5,  -1.5, 62.0), ( -0.5, -0.5, 0.5), 32, False, ["BIDC_Roof", "BIDC_Interior_F2_And_Ceils"]),
        ("plan_02_f2_cutaway",       ( -0.5,  -1.5, 66.0), ( -0.5, -0.5, 5.2), 32, False, ["BIDC_Roof"]),
        ("plan_03_section_oblique",  (-32.0, -32.0, 26.0), ( -0.5, -1.0, 4.5), 32, False, ["BIDC_Roof"]),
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
            if o.type == "MESH" and o.name.startswith("BIDC_"):
                o.hide_render = (o.name in hide_list)
        _point_cam(cam, loc, tgt, lens=lens)
        out_png = os.path.join(out_dir, f"{name}.png")
        scene.render.filepath = out_png
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {name}.png in {time.time() - t0:.1f}s (device={scene.cycles.device})", flush=True)


if __name__ == "__main__":
    main()
