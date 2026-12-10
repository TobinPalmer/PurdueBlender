"""Fresh-Open Technical Audit (7/7 Gates) & 25-View OPTIX GPU Review Renderer for Rank 80:
Purdue Agricultural & Biological Engineering (`agricultural_and_biological_engineering_abe`, `ABE`).
"""

import argparse, hashlib, json, math, os, sys
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(THIS_DIR, "..", "..", ".."))
SCRIPTS_DIR = os.path.join(THIS_DIR, "scripts")
BLEND_PATH = os.path.join(REPO_ROOT, "modular", "buildings", "agricultural_and_biological_engineering_abe.blend")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from abe_core import ASSET_ID, COL_NAME, ROOT_NAME, SCENE_NAME, THETA_RAD, uvz_to_local


def _poly_2d_clip(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def inter(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        den = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(den) < 1e-12:
            return p2
        return ((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den)

    out = list(subject)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(inter(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(inter(s, e, a, b))
            s = e
    return out


def _poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    return 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                         for i in range(len(pts))))


def _check_coplanar_sat(mesh_objs, dist_tol=0.015, area_tol=0.0025):
    """Exact 3D BVH-accelerated 2D polygon SAT overlap detector across all architectural meshes."""
    all_faces = []
    for o in mesh_objs:
        mw = o.matrix_world
        me = o.data
        verts_w = [mw @ v.co for v in me.vertices]
        mats = [m.name if m else "" for m in me.materials]
        for fi, p in enumerate(me.polygons):
            if p.area < 0.002:
                continue
            mname = mats[p.material_index] if p.material_index < len(mats) else ""
            if "Foliage" in mname or "Bark" in mname or "Glass" in mname:
                continue
            pts = [verts_w[vi] for vi in p.vertices]
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            if n.length < 1e-8:
                continue
            n.normalize()
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            xs = [v.x for v in pts]; ys = [v.y for v in pts]; zs = [v.z for v in pts]
            all_faces.append((o.name, fi, pts, n, c, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)), mname))

    bins = {}
    for idx, f in enumerate(all_faces):
        _, _, _, n, _, bb, _ = f
        key = (round(abs(n.x), 1), round(abs(n.y), 1), round(abs(n.z), 1))
        bins.setdefault(key, []).append(idx)

    inter_hits, intra_hits = [], []
    for _, idxs in bins.items():
        m = len(idxs)
        for ii in range(m):
            ia = idxs[ii]
            oa, fia, pa, na, ca, bba, ma = all_faces[ia]
            up = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
            ua = na.cross(up).normalized()
            va = na.cross(ua).normalized()
            pa2 = [((p - ca).dot(ua), (p - ca).dot(va)) for p in pa]
            if sum(pa2[k][0] * pa2[(k + 1) % len(pa2)][1] - pa2[(k + 1) % len(pa2)][0] * pa2[k][1] for k in range(len(pa2))) < 0:
                pa2.reverse()
            for jj in range(ii + 1, m):
                ib = idxs[jj]
                ob, fib, pb, nb, cb, bbb, mb = all_faces[ib]
                if (bba[1] + dist_tol < bbb[0] or bbb[1] + dist_tol < bba[0] or
                    bba[3] + dist_tol < bbb[2] or bbb[3] + dist_tol < bba[2] or
                    bba[5] + dist_tol < bbb[4] or bbb[5] + dist_tol < bba[4]):
                    continue
                if abs(na.dot(nb)) < 0.996:
                    continue
                dist = abs((cb - ca).dot(na))
                if dist > dist_tol:
                    continue
                if oa == ob and dist < 1e-4:
                    shared = sum(1 for v1 in pa for v2 in pb if (v1 - v2).length < 1e-4)
                    if shared >= 2:
                        continue
                pb2 = [((p - ca).dot(ua), (p - ca).dot(va)) for p in pb]
                if sum(pb2[k][0] * pb2[(k + 1) % len(pb2)][1] - pb2[(k + 1) % len(pb2)][0] * pb2[k][1] for k in range(len(pb2))) < 0:
                    pb2.reverse()
                inter_poly = _poly_2d_clip(pa2, pb2)
                area = _poly_area_2d(inter_poly)
                if area > area_tol:
                    rec = {"a": f"{oa}[{fia}]", "b": f"{ob}[{fib}]", "area": round(area, 4), "dist_mm": round(dist * 1000, 1)}
                    if oa == ob:
                        intra_hits.append(rec)
                    else:
                        inter_hits.append(rec)
    return inter_hits, intra_hits


def _check_blocked_glazing(mesh_objs):
    """Bi-directional outward & inward BVH raycast verifying 0 blocked exterior glazing panes."""
    bm_solid = bmesh.new()
    glass_panes = []
    for o in mesh_objs:
        mw = o.matrix_world
        me = o.data
        mats = [m.name if m else "" for m in me.materials]
        if o.name == "ABE_Exterior_Glazing":
            for fi, p in enumerate(me.polygons):
                pts = [mw @ me.vertices[vi].co for vi in p.vertices]
                c = sum(pts, Vector((0, 0, 0))) / len(pts)
                n = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
                glass_panes.append((fi, c, n))
        else:
            if o.name == "ABE_Site_Context":
                continue
            vmap = {}
            for p in me.polygons:
                mname = mats[p.material_index] if p.material_index < len(mats) else ""
                if "Glass" in mname or "Foliage" in mname:
                    continue
                fvs = []
                for vi in p.vertices:
                    if vi not in vmap:
                        vmap[vi] = bm_solid.verts.new(mw @ me.vertices[vi].co)
                    fvs.append(vmap[vi])
                try:
                    bm_solid.faces.new(fvs)
                except ValueError:
                    pass
    bvh = BVHTree.FromBMesh(bm_solid)
    blocked = []
    for fi, c, n in glass_panes:
        h_out = bvh.ray_cast(c + n * 0.08, n, 0.30)
        h_in = bvh.ray_cast(c - n * 0.08, -n, 0.30)
        if h_out[0] is not None or h_in[0] is not None:
            blocked.append({"pane": fi, "out": h_out[3] if h_out[0] else None, "in": h_in[3] if h_in[0] else None})
    bm_solid.free()
    return len(glass_panes), blocked


def run_fresh_open_audit(rev_dir):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sc = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    root = bpy.data.objects.get(ROOT_NAME)
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [o for o in bpy.data.objects if o.type == "FONT"]
    bad_lights = [l.name for l in lights if l.visible_camera or l.visible_glossy or l.visible_transmission]
    imgs = list(bpy.data.images)
    unpacked = [im.name for im in imgs if im.packed_file is None]
    nan_verts = sum(1 for o in mesh_objs for v in o.data.vertices if any(math.isnan(c) for c in v.co))
    inter_sat, intra_sat = _check_coplanar_sat(mesh_objs)
    n_glass, blocked_glass = _check_blocked_glazing(mesh_objs)

    # Compute building shell bounds (excluding site walkways/trees) AND overall bounds!
    shell_objs = [o for o in mesh_objs if o.name in ("ABE_Exterior_Shell", "ABE_Exterior_Roofs", "ABE_Exterior_Glazing")]
    def get_bounds(objs):
        xs, ys, zs = [], [], []
        for o in objs:
            for c in o.bound_box:
                p = o.matrix_world @ Vector(c)
                xs.append(p.x); ys.append(p.y); zs.append(p.z)
        return {"x": [round(min(xs), 4), round(max(xs), 4)],
                "y": [round(min(ys), 4), round(max(ys), 4)],
                "z": [round(min(zs), 4), round(max(zs), 4)]}

    sha = hashlib.sha256(open(BLEND_PATH, "rb").read()).hexdigest()
    checks = {
        "scene_match": sc.name == SCENE_NAME,
        "collection_match": col is not None,
        "root_match": root is not None and root.location.length < 1e-4,
        "zero_cameras": len(cams) == 0,
        "zero_external_libs": len(bpy.data.libraries) == 0,
        "zero_fonts": len(fonts) == 0,
        "zero_nan_verts": nan_verts == 0,
        "all_images_packed": len(unpacked) == 0 and len(imgs) >= 20,
        "zero_bad_visible_lights": len(bad_lights) == 0 and len(lights) >= 12,
        "zero_sat_inter": len(inter_sat) == 0,
        "zero_sat_intra": len(intra_sat) == 0,
        "zero_blocked_glazing": len(blocked_glass) == 0,
    }
    report = {
        "asset_id": ASSET_ID,
        "blend_path": BLEND_PATH,
        "sha256": sha,
        "blend_mtime": os.path.getmtime(BLEND_PATH),
        "PASS_ALL": all(checks.values()),
        "checks": checks,
        "counts": {
            "objects": len(bpy.data.objects),
            "meshes": len(mesh_objs),
            "verts": sum(len(o.data.vertices) for o in mesh_objs),
            "polys": sum(len(o.data.polygons) for o in mesh_objs),
            "lights": len(lights),
            "bad_visible_lights": len(bad_lights),
            "images_total": len(imgs),
            "images_packed": len(imgs) - len(unpacked),
            "ext_glass_panes": n_glass,
            "blocked_glazing": len(blocked_glass),
            "sat_inter_count": len(inter_sat),
            "sat_intra_count": len(intra_sat),
            "nan_verts": nan_verts,
        },
        "bounds_building_local": get_bounds(shell_objs),
        "bounds_total_local": get_bounds(mesh_objs),
        "sat_inter_samples": inter_sat[:10],
        "sat_intra_samples": intra_sat[:10],
        "blocked_glazing_samples": blocked_glass[:10],
        "bad_lights": bad_lights,
        "unpacked_images": unpacked,
    }
    out_j = os.path.join(rev_dir, "fresh_open_check.json")
    json.dump(report, open(out_j, "w", encoding="utf-8"), indent=2)
    print(f"[AUDIT] PASS_ALL={report['PASS_ALL']} | SHA={sha[:12]} | SAT={len(inter_sat)}/{len(intra_sat)} | BlockedGlass={len(blocked_glass)}/{n_glass} | BadLights={len(bad_lights)}/{len(lights)} | PackedImg={len(imgs)-len(unpacked)}/{len(imgs)}")
    if not report["PASS_ALL"]:
        print("[AUDIT] FAIL DETAILS:", json.dumps({k: v for k, v in checks.items() if not v}))
        if inter_sat: print("  SAT INTER:", inter_sat[:5])
        if intra_sat: print("  SAT INTRA:", intra_sat[:5])
        if blocked_glass: print("  BLOCKED:", blocked_glass[:5])
    return report


def setup_render_world(scene):
    scene.render.engine = "CYCLES"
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
    sky.sun_rotation = math.radians(212.0)
    bg.inputs["Strength"].default_value = 0.085
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Temporary campus lawn surround plane (NEVER saved in .blend!)
    bpy.ops.mesh.primitive_plane_add(size=4500.0, location=uvz_to_local(0.0, 0.0, -0.028))
    grd = bpy.context.active_object
    mg = bpy.data.materials.new("Temp_Review_Lawn")
    mg.use_nodes = True
    bsdf = mg.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.18, 0.28, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    grd.data.materials.append(mg)


def get_camera_specs():
    return [
        # --- EXTERIOR (10 views matching Flad/MSKTD/FarmProgress/Esri!) ---
        ("ext_01_se_hero_suniv_match",       ( 68.0, -56.0, 10.5), (  2.0,  -4.0,  9.5), 28, "EXT", 1280, 720),
        ("ext_02_east_canopy_entry_flad10",  ( 52.0,   4.0,  3.2), ( 30.0,   8.0,  5.5), 24, "EXT", 1280, 720),
        ("ext_03_sw_hero_monument_flad03",   (-66.0, -56.0,  8.5), ( -4.0,  -8.0,  9.0), 26, "EXT", 1280, 720),
        ("ext_04_south_full_elevation",      (  0.0, -86.0, 10.0), (  0.0, -24.0, 10.0), 28, "EXT", 1280, 720),
        ("ext_05_west_highbay_court",        (-76.0, -14.0,  8.5), (-32.0,  -4.0,  9.5), 26, "EXT", 1280, 720),
        ("ext_06_nw_1928_2021_oblique",      (-66.0,  58.0, 10.5), ( -2.0,   8.0,  9.0), 26, "EXT", 1280, 720),
        ("ext_07_north_1928_portal_match",   (  1.7,  74.0,  6.5), (  1.7,  26.3,  7.5), 26, "EXT", 1280, 720),
        ("ext_08_ne_1928_atrium_msktd03",    ( 68.0,  46.0,  9.5), (  6.0,  12.0,  8.5), 28, "EXT", 1280, 720),
        ("ext_09_east_full_elevation",       ( 86.0,   0.0, 10.5), ( 30.0,   0.0,  9.5), 28, "EXT", 1280, 720),
        ("ext_10_aerial_clay_roof_tpo_well", (  0.0,   0.0, 145.0),(  0.0,   0.0, 10.0), 32, "EXT", 1280, 720),
        # --- SHOWCASE INTERIORS (12 views matching Flad/MSKTD/Pepper!) ---
        ("int_01_atrium_oak_moss_flad01",    (  6.0,   5.2,  2.1), ( 14.0,  11.8,  2.4), 17, "INT", 1280, 720),
        ("int_02_atrium_reception_msktd05",  ( 27.5,  10.2,  1.8), ( 18.0,   6.0,  1.7), 18, "INT", 1280, 720),
        ("int_03_highbay_tractor_crane",     (-17.8,   1.8,  2.4), (-26.0,  -8.5,  2.2), 18, "INT", 1280, 720),
        ("int_04_highbay_bioprocess_tower",  (-27.8,  -5.4,  2.3), (-20.8, -13.2,  2.6), 18, "INT", 1280, 720),
        ("int_05_makerspace_lime_flad02",    ( -1.5, -23.5,  2.0), (-14.5, -16.8,  1.8), 18, "INT", 1280, 720),
        ("int_06_breakroom_island_pepper02", (  9.5, -23.5,  1.9), (  3.2, -16.5,  1.5), 18, "INT", 1280, 720),
        ("int_07_ada_restroom_terracotta",   ( 18.8, -12.5,  1.6), ( 20.4, -20.8,  1.2), 14, "INT", 1280, 720),
        ("int_08_1928_heritage_vestibule",   (  5.5,  21.5,  1.7), ( -5.5,  19.5,  1.4), 18, "INT", 1280, 720),
        ("int_09_l2_hex_mezzanine_msktd08",  ( -7.5,   5.2,  5.6), (  9.0,   7.5,  5.2), 18, "INT", 1280, 720),
        ("int_10_l2_advisory_lounge_msktd06",(-11.2, -14.2,  5.6), (  0.8, -18.2,  5.1), 17, "INT", 1280, 720),
        ("int_11_l2_drone_sensors_msktd11",  (  9.2, -23.0,  5.6), ( 17.5, -16.8,  5.1), 18, "INT", 1280, 720),
        ("int_12_l3_bioprocess_wetlab",      ( -8.5, -23.5,  9.3), (  4.5, -10.0,  8.8), 18, "INT", 1280, 720),
        # --- UNCROPPED FLOORPLAN CUTAWAYS (3 views: L1, L2, L3!) ---
        ("plan_01_level1_cutaway",           (  0.0,   0.0, 120.0),(  0.0,   0.0,  0.5), 96, "PLAN_L1", 1280, 900),
        ("plan_02_level2_cutaway",           (  0.0,   0.0, 120.0),(  0.0,   0.0,  4.5), 96, "PLAN_L2", 1280, 900),
        ("plan_03_level3_cutaway",           (  0.0,   0.0, 120.0),(  0.0,   0.0,  8.0), 96, "PLAN_L3", 1280, 900),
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

    o_roof = bpy.data.objects.get("ABE_Exterior_Roofs")
    o_c1 = bpy.data.objects.get("ABE_Interior_L1_Ceilings")
    o_l2 = bpy.data.objects.get("ABE_Interior_L2_Space")
    o_c2 = bpy.data.objects.get("ABE_Interior_L2_Ceilings")
    o_l3 = bpy.data.objects.get("ABE_Interior_L3_Space")
    o_c3 = bpy.data.objects.get("ABE_Interior_L3_Ceilings")
    o_up = bpy.data.objects.get("ABE_Interior_L4_L5_Space")
    all_cut = (o_roof, o_c1, o_l2, o_c2, o_l3, o_c3, o_up)

    specs = get_camera_specs()
    my_specs = [s for s in specs if only_filter in s[0]] if only_filter else [s for idx, s in enumerate(specs) if idx % shard_total == shard_idx]
    for name, loc_uv, tgt_uv, lens, mode, rx, ry in my_specs:
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        for o in all_cut:
            if o: o.hide_render = False
        if mode == "PLAN_L1":
            cam_data.type = "ORTHO"; cam_data.ortho_scale = float(lens)
            for o in all_cut:
                if o: o.hide_render = True
            cam_data.clip_start = float(loc_uv[2]) - 3.65
        elif mode == "PLAN_L2":
            cam_data.type = "ORTHO"; cam_data.ortho_scale = float(lens)
            for o in (o_roof, o_c2, o_l3, o_c3, o_up):
                if o: o.hide_render = True
            cam_data.clip_start = float(loc_uv[2]) - 7.20
        elif mode == "PLAN_L3":
            cam_data.type = "ORTHO"; cam_data.ortho_scale = float(lens)
            for o in (o_roof, o_c3, o_up):
                if o: o.hide_render = True
            cam_data.clip_start = float(loc_uv[2]) - 10.60
        else:
            cam_data.type = "PERSP"; cam_data.lens = float(lens); cam_data.clip_start = 0.08

        w_loc = Vector(uvz_to_local(*loc_uv))
        w_tgt = Vector(uvz_to_local(*tgt_uv))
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
