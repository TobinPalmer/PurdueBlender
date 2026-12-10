"""Fresh-Open 7-Gate Audit (0.55m inward / 0.45m outward glazing raycast, welded-box SAT, manifest neighbor check)
& 22-View Cycles OPTIX GPU Review Renderer for Rank 100: Our Saviour Lutheran Church (OSLC)."""
import os, sys, json, time, math, hashlib, argparse
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SCRIPTS_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\massing_our_saviour_lutheran_church_118afa2\second_pass\scripts"
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)
from oslc_core import CX_W, CY_W, to_world, to_local

BID = "massing_our_saviour_lutheran_church_118afa2"
BLEND_PATH = rf"C:\Users\Tobin\Documents\Blender\PurdueMap\modular\buildings\{BID}.blend"
MANIFEST_PATH = r"C:\Users\Tobin\Documents\Blender\PurdueMap\modular\manifest.json"
OUT_BASE = rf"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\{BID}\second_pass"


def _sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def _extract_welded_boxes(obj):
    """Extract axis-aligned boxes in local orthogonal OSLC space for strict 3D SAT overlap checking."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    mw = obj.matrix_world
    visited = set()
    boxes = []
    for v in bm.verts:
        if v.index in visited: continue
        comp, stack = [], [v]
        visited.add(v.index)
        while stack:
            cur = stack.pop(); comp.append(cur)
            for e in cur.link_edges:
                nb = e.other_vert(cur)
                if nb.index not in visited:
                    visited.add(nb.index); stack.append(nb)
        if len(comp) != 8: continue
        pts = [to_local(*(mw @ x.co)) for x in comp]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
        x0, x1, y0, y1, z0, z1 = min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)
        if (x1 - x0) < 0.005 or (y1 - y0) < 0.005 or (z1 - z0) < 0.005: continue
        # Confirm strictly axis-aligned box (all 8 verts near box corners; skips rotated diagonal narthex boxes)
        if all((min(abs(p[0]-x0), abs(p[0]-x1)) < 0.004 and min(abs(p[1]-y0), abs(p[1]-y1)) < 0.004 and min(abs(p[2]-z0), abs(p[2]-z1)) < 0.004) for p in pts):
            boxes.append((obj.name, x0, x1, y0, y1, z0, z1))
    bm.free()
    return boxes


def run_fresh_open_audit(out_dir):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    scene_ok = (scene.name == f"Building_{BID}")
    col_ok = (f"Asset_{BID}" in bpy.data.collections)
    root = bpy.data.objects.get(f"AssetRoot_{BID}")
    root_ok = (root is not None and root.location.length < 1e-4)
    cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [f.name for f in bpy.data.fonts]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    unpacked = [im.name for im in bpy.data.images if im.packed_file is None]
    ext_libs = [l.filepath for l in bpy.data.libraries]
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    nans = 0
    wmin, wmax = [1e9, 1e9, 1e9], [-1e9, -1e9, -1e9]
    for o in meshes:
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            if any(math.isnan(c) or math.isinf(c) for c in p): nans += 1
            for k in range(3):
                wmin[k] = min(wmin[k], p[k]); wmax[k] = max(wmax[k], p[k])

    # Manifest neighbor collision check
    neighbor_hits = []
    if os.path.exists(MANIFEST_PATH):
        mf = json.load(open(MANIFEST_PATH))
        items = mf.get("assets") or mf.get("buildings") or []
        for it in items:
            aid = it.get("id", "")
            if aid in (BID, "campus_site", ""): continue
            b = it.get("world_bounds_m") or it.get("bounds_world_m") or it.get("exterior_bounds_world_m")
            if not b: continue
            if min(wmax[0], b[0][1]) > max(wmin[0], b[0][0]) + 0.05 and min(wmax[1], b[1][1]) > max(wmin[1], b[1][0]) + 0.05:
                neighbor_hits.append(aid)

    # Welded-box 3D SAT overlap check (tol = 0.008m)
    boxes = []
    for o in meshes: boxes.extend(_extract_welded_boxes(o))
    overlaps = []
    eps = 0.008
    for i in range(len(boxes)):
        n1, ax0, ax1, ay0, ay1, az0, az1 = boxes[i]
        for j in range(i + 1, len(boxes)):
            n2, bx0, bx1, by0, by1, bz0, bz1 = boxes[j]
            ox = min(ax1, bx1) - max(ax0, bx0)
            if ox <= eps: continue
            oy = min(ay1, by1) - max(ay0, by0)
            if oy <= eps: continue
            oz = min(az1, bz1) - max(az0, bz0)
            if oz <= eps: continue
            overlaps.append({"a": n1, "b": n2, "ov": [round(ox,4), round(oy,4), round(oz,4)],
                             "local_uvz": [round(0.5*(max(ax0,bx0)+min(ax1,bx1)),2), round(0.5*(max(ay0,by0)+min(ay1,by1)),2), round(0.5*(max(az0,bz0)+min(az1,bz1)),2)]})

    # Strict Bi-Directional Exterior Glazing BVH Raycast (0.45m outward, 0.55m inward!)
    opaque_verts = []; opaque_polys = []; glass_samples = []
    for o in meshes:
        mw = o.matrix_world
        mats = [m.name if m else "" for m in o.data.materials]
        base = len(opaque_verts)
        for v in o.data.vertices: opaque_verts.append(mw @ v.co)
        for p in o.data.polygons:
            mn = mats[p.material_index] if p.material_index < len(mats) else ""
            if mn in ("OSLC_Glass", "OSLC_FrostedGlass"):
                if o.name in ("OSLC_Exterior_Shell", "OSLC_Roof_And_Vault"):
                    c = mw @ p.center
                    n = (mw.to_3x3() @ p.normal).normalized()
                    glass_samples.append((o.name, mn, c, n))
            elif mn not in ("OSLC_StainedGlass", "OSLC_Tex_SWBanners"):
                opaque_polys.append(tuple(base + vi for vi in p.vertices))
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    blocked = []
    for oname, mn, c, n in glass_samples:
        hit_out = bvh.ray_cast(c + n * 0.04, n, 0.45)
        hit_in  = bvh.ray_cast(c - n * 0.04, -n, 0.55)
        if hit_out[0] is not None or hit_in[0] is not None:
            blocked.append({"obj": oname, "mat": mn, "world": [round(c.x,2), round(c.y,2), round(c.z,2)],
                            "out": hit_out[0] is not None, "in": hit_in[0] is not None})

    pass_all = (
        scene_ok and col_ok and root_ok and len(cams) == 0 and len(fonts) == 0
        and len(bad_lights) == 0 and len(unpacked) == 0 and len(ext_libs) == 0
        and nans == 0 and len(neighbor_hits) == 0 and len(overlaps) == 0
        and len(blocked) == 0 and len(boxes) > 0
    )
    report = {
        "blend_path": BLEND_PATH, "blend_bytes": os.path.getsize(BLEND_PATH),
        "blend_mtime": os.path.getmtime(BLEND_PATH), "blend_sha256": _sha256(BLEND_PATH),
        "PASS_ALL": pass_all, "scene": scene.name, "scene_ok": scene_ok,
        "collection": f"Asset_{BID}", "col_ok": col_ok, "root": f"AssetRoot_{BID}", "root_ok": root_ok,
        "meshes": [o.name for o in meshes], "lights_total": len(lights), "bad_lights": bad_lights,
        "cameras_leaked": len(cams), "fonts_leaked": len(fonts),
        "images_total": len(bpy.data.images), "unpacked_images": unpacked,
        "external_libs": ext_libs, "nan_verts": nans, "neighbor_collisions": neighbor_hits,
        "bounds_world_min": [round(x, 3) for x in wmin], "bounds_world_max": [round(x, 3) for x in wmax],
        "sat_boxes_audited": len(boxes), "sat_overlaps_count": len(overlaps), "sat_overlaps_sample": overlaps[:15],
        "glazing_checked": len(glass_samples), "blocked_glazing_count": len(blocked), "blocked_glazing_sample": blocked[:15],
    }
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "fresh_open_check.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(f"AUDIT PASS_ALL={pass_all} | Boxes={len(boxes)} | SAT={len(overlaps)} | BlockedGlass={len(blocked)}/{len(glass_samples)} | Neighbors={len(neighbor_hits)} | Images={len(bpy.data.images)} | SHA256={report['blend_sha256'][:16]}", flush=True)
    for ov in overlaps[:10]: print("  SAT OVERLAP:", ov, flush=True)
    for bg in blocked[:10]: print("  BLOCKED GLASS:", bg, flush=True)
    return report


def setup_cycles(scene, samples=32):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = 1280; scene.render.resolution_y = 720
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend; prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == backend]
            if gpus:
                for d in prefs.devices: d.use = (d.type == backend)
                scene.cycles.device = "GPU"; return "GPU"
        except Exception: pass
    scene.cycles.device = "CPU"; return "CPU"


def setup_world(scene, interior=False):
    w = bpy.data.worlds.new("ReviewWorld"); scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(32.0); sky.sun_rotation = math.radians(228.0)
    sky.sun_intensity = 0.35 if not interior else 0.25
    sky.air_density = 1.15
    bg.inputs["Strength"].default_value = 0.045 if interior else 0.11
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"]); nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    if "ReviewHorizon" not in bpy.data.objects:
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=2, y_segments=2, size=500.0)
        m = bpy.data.meshes.new("ReviewHorizon"); bm.to_mesh(m); bm.free()
        mat = bpy.data.materials.new("ReviewHorizonMat"); mat.use_nodes = True
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.20, 0.30, 0.16, 1.0)
        mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.96
        m.materials.append(mat)
        ho = bpy.data.objects.new("ReviewHorizon", m); ho.location = (CX_W, CY_W, -0.08)
        scene.collection.objects.link(ho)


def _point_cam(cam, loc_uvz, tgt_uvz, lens=28.0):
    loc = Vector(to_world(*loc_uvz)); tgt = Vector(to_world(*tgt_uvz))
    cam.location = loc
    cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens; cam.data.clip_start = 0.12; cam.data.clip_end = 1000.0


def get_views():
    """22 Curated Cycles Review Views: 10 Exterior, 10 Interior (Sanctuary + West Wing) & 2 Cutaways!"""
    return [
        # 10 Exterior Views (generous framing w/ full 21.55m white rooftop cross & complete parcel!)
        ("ext_01_sw_fowler_hero",    (-28.0, -46.0,  8.5), ( -3.5,  -4.0,  9.5), 28, False, []),
        ("ext_02_se_fowler_corner",  ( 32.0, -42.0,  8.5), ( -1.0,  -2.0,  9.5), 28, False, []),
        ("ext_03_nw_west_gable",     (-45.0,  36.0,  8.5), ( -6.0,   4.0,  8.5), 30, False, []),
        ("ext_04_ne_salisbury_rear", ( 35.0,  38.0,  8.5), ( -2.0,   4.0,  9.2), 28, False, []),
        ("ext_05_south_fowler_elev", ( -5.5, -58.0,  8.5), ( -5.5,   0.0, 10.2), 32, False, []),
        ("ext_06_east_salisbury_elev",( 52.0,  0.0,  8.5), (  0.0,   0.0,  9.5), 32, False, []),
        ("ext_07_north_rear_elev",   ( -5.5,  56.0,  8.5), ( -5.5,   0.0, 10.0), 32, False, []),
        ("ext_08_west_wing_elev",    (-56.0,   2.0,  8.0), ( -8.0,   2.0,  8.5), 32, False, []),
        ("ext_09_narthex_entry_close",(-24.0,-22.0,  2.8), (-13.5,  -7.5,  3.8), 26, False, []),
        ("ext_10_aerial_roof_esri",  (  9.0, -28.0, 68.0), ( -6.0,   0.0,  8.0), 32, False, []),
        # 10 Interior Views (Cathedral Sanctuary + Chancel + Balcony + Narthex + Fellowship + Kitchen + Office + ADA Restroom!)
        ("int_01_sanctuary_nave",    (  0.0,  -7.0,  2.4), (  0.0,  12.5,  4.2), 18, True,  []),
        ("int_02_chancel_tree_close",( -2.2,   4.8,  2.2), (  0.2,  13.2,  3.6), 20, True,  []),
        ("int_03_nave_to_balcony",   (  0.0,   7.5,  2.4), (  0.0, -13.5,  5.5), 18, True,  []),
        ("int_04_piano_and_baptism", (  4.2,   2.8,  1.9), ( -3.5,   7.5,  1.6), 21, True,  []),
        ("int_05_balcony_organ",     (  0.0,  -7.2,  6.1), (  0.0, -13.6,  6.8), 19, True,  []),
        ("int_06_narthex_banners",   ( -8.5,  -4.2,  1.8), (-17.5,  -6.8,  1.9), 20, True,  []),
        ("int_07_fellowship_hall",   ( -7.0,   0.6,  1.9), (-14.5,   7.2,  1.6), 19, True,  []),
        ("int_08_kitchenette",       (-11.2,   5.6,  1.8), (-14.8,   9.2,  1.5), 21, True,  []),
        ("int_09_pastors_study",     (-15.5,  10.3,  1.8), (-12.5,  12.6,  1.4), 20, True,  []),
        ("int_10_ada_restroom",      ( -9.1,   9.85, 1.55),( -8.45, 13.35, 1.25),18, True,  []),
        # 2 Uncropped Architectural Cutaways (Full Floorplan & 3D Section Oblique!)
        ("plan_01_full_floorplan",   ( -5.5,   0.0, 56.0), ( -5.5,   0.0,  1.0), 34, False, ["OSLC_Roof_And_Vault", "OSLC_West_Ceilings"]),
        ("plan_02_section_oblique",  (-32.0, -32.0, 28.0), ( -5.5,   0.0,  2.0), 30, False, ["OSLC_Roof_And_Vault", "OSLC_West_Ceilings"]),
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
        run_fresh_open_audit(out_dir); return

    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    dev = setup_cycles(scene, samples=args.samples)
    cam_d = bpy.data.cameras.new("ReviewCam"); cam = bpy.data.objects.new("ReviewCam", cam_d)
    scene.collection.objects.link(cam); scene.camera = cam

    want = set(x.strip() for x in args.views.split(",") if x.strip()) if args.views else None
    for name, loc, tgt, lens, is_int, hides in get_views():
        if want and name not in want: continue
        t0 = time.time()
        setup_world(scene, interior=is_int)
        if "ReviewHorizon" in bpy.data.objects:
            bpy.data.objects["ReviewHorizon"].hide_render = False
        for o in bpy.data.objects:
            if o.type == "MESH" and o.name != "ReviewHorizon":
                o.hide_render = (o.name in hides)
        _point_cam(cam, loc, tgt, lens=lens)
        out_p = os.path.join(out_dir, f"{name}.png")
        scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {name}.png in {time.time()-t0:.1f}s (device={dev})", flush=True)


if __name__ == "__main__":
    main()
