"""Fresh-Open 13-Gate Technical Audit (incl. Manifest Neighbor Collisions, 0/0 SAT & 0/N Glazing)
& Post-Save RTX 5080 OPTIX GPU 25-View Review Renderer for Rank 96: HCRN (`1101 Third Street`).
"""
import argparse
import hashlib
import json
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

AUDIT_ROOT = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(AUDIT_ROOT, "..", "..", ".."))
SCRIPTS_DIR = os.path.join(AUDIT_ROOT, "scripts")
BLEND_PATH = os.path.join(REPO_ROOT, "modular", "buildings", "massing_honors_college_and_residences_north_3de3b7c.blend")
MANIFEST_PATH = os.path.join(REPO_ROOT, "modular", "manifest.json")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from hcrn_core import ASSET_ID, COL_NAME, ROOT_NAME, SCENE_NAME, uvz_to_world


def _poly_2d_clip(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        denom = dx1 * dy2 - dy1 * dx2
        if abs(denom) < 1e-12: return p2
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / denom
        return (p1[0] + t * dx1, p1[1] + t * dy1)
    output = list(subject)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = output; output = []
        if not inp: break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b): output.append(intersect(s, e, a, b))
                output.append(e)
            elif inside(s, a, b):
                output.append(intersect(s, e, a, b))
            s = e
    return output


def _poly_area_2d(pts):
    if len(pts) < 3: return 0.0
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return 0.5 * abs(a)


def _check_coplanar_sat(mesh_objs, dist_tol=0.015, area_tol=0.0025):
    all_faces = []
    for o in mesh_objs:
        mw = o.matrix_world; me = o.data
        verts_w = [mw @ v.co for v in me.vertices]
        mats = [m.name if m else "" for m in me.materials]
        for fi, p in enumerate(me.polygons):
            if p.area < 0.002: continue
            mname = mats[p.material_index] if p.material_index < len(mats) else ""
            if "Foliage" in mname or "Bark" in mname or "Glass" in mname: continue
            pts = [verts_w[vi] for vi in p.vertices]
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            if n.length < 1e-8: continue
            n.normalize()
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            xs = [v.x for v in pts]; ys = [v.y for v in pts]; zs = [v.z for v in pts]
            all_faces.append((o.name, fi, pts, n, c, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)), mname))
    bins = {}
    for idx, f in enumerate(all_faces):
        _, _, _, n, _, _, _ = f
        key = (round(abs(n.x), 1), round(abs(n.y), 1), round(abs(n.z), 1))
        bins.setdefault(key, []).append(idx)
    inter_hits, intra_hits = [], []
    for _, idxs in bins.items():
        m = len(idxs)
        for ii in range(m):
            ia = idxs[ii]
            oa, fia, pa, na, ca, bba, _ = all_faces[ia]
            up = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
            ua = na.cross(up).normalized(); va = na.cross(ua).normalized()
            pa2 = [((p - ca).dot(ua), (p - ca).dot(va)) for p in pa]
            if sum(pa2[k][0] * pa2[(k + 1) % len(pa2)][1] - pa2[(k + 1) % len(pa2)][0] * pa2[k][1] for k in range(len(pa2))) < 0:
                pa2.reverse()
            for jj in range(ii + 1, m):
                ib = idxs[jj]
                ob, fib, pb, nb, cb, bbb, _ = all_faces[ib]
                if (bba[1] + dist_tol < bbb[0] or bbb[1] + dist_tol < bba[0] or
                    bba[3] + dist_tol < bbb[2] or bbb[3] + dist_tol < bba[2] or
                    bba[5] + dist_tol < bbb[4] or bbb[5] + dist_tol < bba[4]):
                    continue
                if abs(na.dot(nb)) < 0.996: continue
                dist = abs((cb - ca).dot(na))
                if dist > dist_tol: continue
                if oa == ob and dist < 1e-4:
                    shared = sum(1 for v1 in pa for v2 in pb if (v1 - v2).length < 1e-4)
                    if shared >= 2: continue
                pb2 = [((p - ca).dot(ua), (p - ca).dot(va)) for p in pb]
                if sum(pb2[k][0] * pb2[(k + 1) % len(pb2)][1] - pb2[(k + 1) % len(pb2)][0] * pb2[k][1] for k in range(len(pb2))) < 0:
                    pb2.reverse()
                area = _poly_area_2d(_poly_2d_clip(pa2, pb2))
                if area > area_tol:
                    rec = {"a": f"{oa}[{fia}]", "b": f"{ob}[{fib}]", "area": round(area, 4), "dist_mm": round(dist * 1000, 1)}
                    (intra_hits if oa == ob else inter_hits).append(rec)
    return inter_hits, intra_hits


def _check_blocked_glazing(mesh_objs):
    bm_solid = bmesh.new()
    glass_panes = []
    for o in mesh_objs:
        mw = o.matrix_world; me = o.data
        mats = [m.name if m else "" for m in me.materials]
        if o.name == "HCRN_Exterior_Glazing":
            for fi, p in enumerate(me.polygons):
                pts = [mw @ me.vertices[vi].co for vi in p.vertices]
                c = sum(pts, Vector((0, 0, 0))) / len(pts)
                n = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
                glass_panes.append((fi, c, n))
        else:
            if o.name == "HCRN_Site_Context": continue
            vmap = {}
            for p in me.polygons:
                mname = mats[p.material_index] if p.material_index < len(mats) else ""
                if "Glass" in mname or "Foliage" in mname or "Bark" in mname: continue
                fv = []
                for vi in p.vertices:
                    if vi not in vmap: vmap[vi] = bm_solid.verts.new(mw @ me.vertices[vi].co)
                    fv.append(vmap[vi])
                try: bm_solid.faces.new(fv)
                except ValueError: pass
    bm_solid.normal_update()
    bvh = BVHTree.FromBMesh(bm_solid)
    blocked = []
    for fi, c, n in glass_panes:
        for sgn, tag in ((1.0, "out"), (-1.0, "in")):
            hit, _, _, dist = bvh.ray_cast(c + n * (sgn * 0.04), n * sgn, 0.60)
            if hit is not None:
                blocked.append({"pane": fi, "dir": tag, "dist": round(dist, 3), "pos": [round(c.x, 2), round(c.y, 2), round(c.z, 2)]})
    bm_solid.free()
    return len(glass_panes), blocked


def _check_manifest_neighbors(b_all):
    collisions = []
    if not os.path.exists(MANIFEST_PATH): return collisions
    m = json.load(open(MANIFEST_PATH))
    ax0, ax1 = b_all["x"]; ay0, ay1 = b_all["y"]
    for a in m.get("assets", []):
        aid = a.get("id")
        if aid in (ASSET_ID, "campus_site") or a.get("kind") == "site": continue
        wb = a.get("bounds_world_m") or a.get("exterior_bounds_world_m")
        if not wb: continue
        nx0, nx1 = wb[0]; ny0, ny1 = wb[1]
        if ax0 < nx1 and ax1 > nx0 and ay0 < ny1 and ay1 > ny0:
            collisions.append({"neighbor": aid, "nx": [nx0, nx1], "ny": [ny0, ny1]})
    return collisions


def run_fresh_open_audit(rev_dir):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sha = hashlib.sha256(open(BLEND_PATH, "rb").read()).hexdigest()
    bmtime = os.path.getmtime(BLEND_PATH)
    sc = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    root = bpy.data.objects.get(ROOT_NAME)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
    bad_lights = [l.name for l in lights if (l.visible_camera or l.visible_glossy or l.visible_transmission)]
    unpacked = [im.name for im in bpy.data.images if im.packed_file is None]
    nan_verts = 0
    total_verts = 0; total_polys = 0
    b_min = [1e9, 1e9, 1e9]; b_max = [-1e9, -1e9, -1e9]
    s_min = [1e9, 1e9, 1e9]; s_max = [-1e9, -1e9, -1e9]
    for o in meshes:
        mw = o.matrix_world; me = o.data
        total_verts += len(me.vertices); total_polys += len(me.polygons)
        for v in me.vertices:
            w = mw @ v.co
            if any(math.isnan(c) or math.isinf(c) for c in (w.x, w.y, w.z)): nan_verts += 1
            for k, c in enumerate((w.x, w.y, w.z)):
                if c < b_min[k]: b_min[k] = c
                if c > b_max[k]: b_max[k] = c
                if o.name != "HCRN_Site_Context":
                    if c < s_min[k]: s_min[k] = c
                    if c > s_max[k]: s_max[k] = c
    b_all = {"x": [round(b_min[0], 4), round(b_max[0], 4)], "y": [round(b_min[1], 4), round(b_max[1], 4)], "z": [round(b_min[2], 4), round(b_max[2], 4)]}
    b_bldg = {"x": [round(s_min[0], 4), round(s_max[0], 4)], "y": [round(s_min[1], 4), round(s_max[1], 4)], "z": [round(s_min[2], 4), round(s_max[2], 4)]}
    sat_inter, sat_intra = _check_coplanar_sat(meshes)
    n_panes, blocked = _check_blocked_glazing(meshes)
    nbr_cols = _check_manifest_neighbors(b_all)
    checks = {
        "scene_match": (sc.name == SCENE_NAME),
        "collection_match": (col is not None),
        "root_match": (root is not None and root.location.length < 1e-4),
        "zero_cameras": (len(cams) == 0),
        "zero_external_libs": (len(bpy.data.libraries) == 0),
        "zero_fonts": (len(bpy.data.fonts) == 0),
        "zero_nan_verts": (nan_verts == 0),
        "all_images_packed": (len(unpacked) == 0 and len(bpy.data.images) > 0),
        "zero_bad_visible_lights": (len(bad_lights) == 0 and len(lights) > 0),
        "zero_sat_inter": (len(sat_inter) == 0),
        "zero_sat_intra": (len(sat_intra) == 0),
        "zero_blocked_glazing": (len(blocked) == 0 and n_panes > 0),
        "zero_neighbor_collisions": (len(nbr_cols) == 0),
    }
    pass_all = all(checks.values())
    report = {
        "asset_id": ASSET_ID, "blend_path": BLEND_PATH, "sha256": sha, "blend_mtime": bmtime,
        "PASS_ALL": pass_all, "checks": checks,
        "counts": {
            "objects": len(bpy.data.objects), "meshes": len(meshes), "verts": total_verts, "polys": total_polys,
            "lights": len(lights), "bad_visible_lights": len(bad_lights),
            "images_total": len(bpy.data.images), "images_packed": len(bpy.data.images) - len(unpacked),
            "ext_glass_panes": n_panes, "blocked_glazing": len(blocked),
            "sat_inter_count": len(sat_inter), "sat_intra_count": len(sat_intra),
            "neighbor_collisions": len(nbr_cols), "nan_verts": nan_verts,
        },
        "bounds_building_world": b_bldg, "bounds_total_world": b_all,
        "sat_inter_samples": sat_inter[:15], "sat_intra_samples": sat_intra[:15],
        "blocked_glazing_samples": blocked[:15], "neighbor_collision_samples": nbr_cols[:10],
        "bad_lights": bad_lights, "unpacked_images": unpacked,
    }
    os.makedirs(rev_dir, exist_ok=True)
    with open(os.path.join(rev_dir, "fresh_open_check.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(f"[AUDIT] PASS_ALL={pass_all} | SHA={sha[:12]} | SAT={len(sat_inter)}/{len(sat_intra)} | "
          f"BlockedGlass={len(blocked)}/{n_panes} | BadLights={len(bad_lights)}/{len(lights)} | "
          f"PackedImg={len(bpy.data.images)-len(unpacked)}/{len(bpy.data.images)} | NbrCol={len(nbr_cols)}")
    if not pass_all:
        print("[AUDIT] FAIL DETAILS:", json.dumps({k: v for k, v in checks.items() if not v}))
        if sat_inter: print("  SAT INTER:", sat_inter[:5])
        if sat_intra: print("  SAT INTRA:", sat_intra[:5])
        if blocked: print("  BLOCKED:", blocked[:5])
        if nbr_cols: print("  NEIGHBORS:", nbr_cols[:5])
    return pass_all


def setup_render_world(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    used_gpu = False
    for btype in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = btype
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == btype]
            if gpus:
                for d in prefs.devices: d.use = (d.type == btype)
                scene.cycles.device = "GPU"
                scene.cycles.denoiser = "OPTIX" if btype == "OPTIX" else "OPENIMAGEDENOISE"
                used_gpu = True
                break
        except Exception:
            pass
    if not used_gpu:
        scene.cycles.device = "CPU"
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.samples = 64
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 12
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("HCRN_Audit_Sky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.085
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(132.0)
    sky.air_density = 1.1
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Exterior surround ground apron (strictly render-only, NOT saved to .blend!)
    bpy.ops.mesh.primitive_plane_add(size=600.0, location=uvz_to_world(-20.0, 0.0, -0.06))
    g = bpy.context.active_object
    mg = bpy.data.materials.new("Stage_Ground")
    mg.use_nodes = True
    mg.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.22, 0.10, 1.0)
    mg.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
    g.data.materials.append(mg)


def get_camera_specs():
    return [
        # --- EXTERIOR (10 views matching purdue_news_2016.jpg, sv_01..04 & indiana_ortho_6in!) ---
        ("ext_01_north_hero_purdue2016",   (-10.0,  96.0, 11.0), (-10.0,  34.0, 12.5), 26, "EXT", 1280, 720),
        ("ext_02_ne_third_russell_sv02",   ( 54.0,  76.0,  8.5), ( -2.0,  16.0, 11.5), 26, "EXT", 1280, 720),
        ("ext_03_east_russell_bays_sv01",  ( 86.0,   4.0, 11.5), (  8.0,   2.0, 11.5), 26, "EXT", 1280, 720),
        ("ext_04_se_honors_quad_oblique",  ( 62.0, -76.0, 11.5), ( -6.0, -14.0, 11.5), 26, "EXT", 1280, 720),
        ("ext_05_south_pavilion_elev",     (-12.0, -98.0, 11.5), (-12.0, -32.0, 12.0), 26, "EXT", 1280, 720),
        ("ext_06_sw_wing_courtyard_obl",   (-96.0, -64.0, 12.0), (-26.0,  -8.0, 10.5), 26, "EXT", 1280, 720),
        ("ext_07_west_courtyard_firepit",  (-86.0,   3.0, 13.5), (-22.0,   3.0,  9.5), 24, "EXT", 1280, 720),
        ("ext_08_nw_wing_third_sv03",      (-72.0,  78.0, 10.5), (-26.0,  22.0, 10.5), 26, "EXT", 1280, 720),
        ("ext_09_ne_monument_portal",      ( 30.0,  58.0,  3.8), (  6.0,  42.0,  5.5), 24, "EXT", 1280, 720),
        ("ext_10_aerial_slate_courtyard",  (-20.0,   2.0, 196.0),(-20.0,   2.0, 10.0), 32, "EXT", 1280, 720),
        # --- SHOWCASE INTERIORS (12 views matching purdue_tour_jmhc12, entrance, 2025 & HCRN program!) ---
        ("int_01_honors_hall_jmhc12",      (  0.0,   8.8,  2.6), (  0.0, -13.5,  2.4), 18, "INT", 1280, 720),
        ("int_02_honors_hall_stage_view",  (  6.8, -11.5,  2.5), ( -3.5,   5.5,  3.2), 18, "INT", 1280, 720),
        ("int_03_innovation_forum_lobby",  (  7.2,  14.2,  2.1), ( -4.0,  31.5,  1.8), 18, "INT", 1280, 720),
        ("int_04_north_reception_entry",   ( -7.8,  38.2,  2.0), (  4.5,  29.5,  1.6), 18, "INT", 1280, 720),
        ("int_05_active_learning_studio",  (-16.5,  26.2,  2.0), (-34.5,  31.2,  1.8), 18, "INT", 1280, 720),
        ("int_06_teaching_kitchen_cafe",   (-15.2, -29.8,  1.9), (-23.8, -24.5,  1.4), 18, "INT", 1280, 720),
        ("int_07_ada_restroom_l1",         (-31.2, -23.4,  1.56),(-31.0, -28.6,  1.05), 13, "INT", 1280, 720),
        ("int_08_deans_suite_advising",    (  7.5, -33.2,  1.9), ( -4.5, -24.5,  1.5), 18, "INT", 1280, 720),
        ("int_09_l2_north_glass_lounge",   ( -7.8,  28.2,  5.8), (  1.5,  40.2,  5.5), 18, "INT", 1280, 720),
        ("int_10_l2_music_reading_piano",  (  5.8, -24.2,  5.6), ( -1.2, -34.2,  5.1), 18, "INT", 1280, 720),
        ("int_11_l2_honors_dorm_suite",    (-29.9,  32.3,  5.6), (-26.8,  36.2,  4.9), 15, "INT", 1280, 720),
        ("int_12_l3_east_tower_lounge",    ( -1.8,  15.5,  9.2), (  8.5,  22.5,  8.8), 18, "INT", 1280, 720),
        # --- UNCROPPED FLOORPLAN CUTAWAYS (3 views: L1, L2, L3!) ---
        ("plan_01_level1_cutaway",         (-22.0,   2.0, 140.0),(-22.0,   2.0,  0.5),122, "PLAN_L1", 1280, 900),
        ("plan_02_level2_cutaway",         (-22.0,   2.0, 140.0),(-22.0,   2.0,  4.5),122, "PLAN_L2", 1280, 900),
        ("plan_03_level3_cutaway",         (-22.0,   2.0, 140.0),(-22.0,   2.0,  8.0),122, "PLAN_L3", 1280, 900),
    ]


def render_views(rev_dir, shard_idx, shard_total, only_filter=None):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    setup_render_world(scene)

    cam_data = bpy.data.cameras.new("Audit_Cam")
    cam_data.clip_start = 0.08; cam_data.clip_end = 6000.0
    cam = bpy.data.objects.new("Audit_Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    o_roof = bpy.data.objects.get("HCRN_Exterior_Roofs")
    o_c1 = bpy.data.objects.get("HCRN_Interior_L1_Ceilings")
    o_l2 = bpy.data.objects.get("HCRN_Interior_L2_Space")
    o_c2 = bpy.data.objects.get("HCRN_Interior_L2_Ceilings")
    o_l3 = bpy.data.objects.get("HCRN_Interior_L3_Space")
    o_c3 = bpy.data.objects.get("HCRN_Interior_L3_Ceilings")
    o_up = bpy.data.objects.get("HCRN_Interior_L4_L6_Space")
    all_cut = (o_roof, o_c1, o_l2, o_c2, o_l3, o_c3, o_up)

    specs = get_camera_specs()
    my_specs = [s for s in specs if only_filter in s[0]] if only_filter else [s for idx, s in enumerate(specs) if idx % shard_total == shard_idx]
    for name, loc_uv, tgt_uv, lens, mode, rx, ry in my_specs:
        scene.render.resolution_x = rx; scene.render.resolution_y = ry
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
            cam_data.clip_start = float(loc_uv[2]) - 7.05
        elif mode == "PLAN_L3":
            cam_data.type = "ORTHO"; cam_data.ortho_scale = float(lens)
            for o in (o_roof, o_c3, o_up):
                if o: o.hide_render = True
            cam_data.clip_start = float(loc_uv[2]) - 10.35
        else:
            cam_data.type = "PERSP"; cam_data.lens = float(lens); cam_data.clip_start = 0.08
        loc = Vector(uvz_to_world(*loc_uv)); tgt = Vector(uvz_to_world(*tgt_uv))
        cam.location = loc
        direction = tgt - loc
        cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler() if abs(direction.normalized().z) < 0.99 else (0.0, 0.0, 0.0)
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
    rev_dir = os.path.join(AUDIT_ROOT, args.rev)
    os.makedirs(rev_dir, exist_ok=True)
    if args.audit_only:
        run_fresh_open_audit(rev_dir)
        return
    si, st = [int(x) for x in args.shard.split("/")]
    render_views(rev_dir, si, st, only_filter=args.only)


if __name__ == "__main__":
    main()
