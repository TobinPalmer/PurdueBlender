"""13-Gate Fresh-Open Technical Audit & 25-View Cycles OPTIX GPU Review Renderer for Rank 110:
Purdue Winifred Parker Residence Hall (`winifred_parker_hall`, `PKRW`, `kind = detailed` LOCAL coords).
Strictly opens the saved `.blend` fresh (`read_homefile` / `open_mainfile`) and NEVER modifies `.blend`!
"""
import argparse
import hashlib
import json
import math
import os
import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
AUDIT_ROOT = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.join(AUDIT_ROOT, "scripts")
BLEND_PATH = os.path.join(REPO_ROOT, "modular", "buildings", "winifred_parker_hall.blend")
MANIFEST_PATH = os.path.join(REPO_ROOT, "modular", "manifest.json")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from pkrw_core import ASSET_ID, COL_NAME, OX, OY, ROOT_NAME, SCENE_NAME


def _poly_area_2d(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return abs(a) * 0.5


def _clip_poly(subj, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def isect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return p2
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
        return (p1[0] + t * dx1, p1[1] + t * dy1)
    out = list(subj)
    for i in range(len(clip)):
        if not out:
            return []
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = out; out = []
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(isect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(isect(s, e, a, b))
            s = e
    return out


def _coplanar_sat_overlap(fa, fb):
    """Exact 2D coplanar polygon overlap area for parallel faces within <= 18 mm."""
    na, nb = fa["n"], fb["n"]
    if abs(na.dot(nb)) < 0.996:
        return 0.0, 999.0
    dist = abs((fb["c"] - fa["c"]).dot(na))
    if dist > 0.018:
        return 0.0, dist * 1000.0
    up = Vector((0.0, 0.0, 1.0)) if abs(na.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    t1 = na.cross(up).normalized()
    t2 = na.cross(t1).normalized()
    o = fa["c"]
    pa = [((v - o).dot(t1), (v - o).dot(t2)) for v in fa["v"]]
    pb = [((v - o).dot(t1), (v - o).dot(t2)) for v in fb["v"]]
    if _poly_area_2d(pa) < 1e-4 or _poly_area_2d(pb) < 1e-4:
        return 0.0, dist * 1000.0
    def ccw(poly):
        s = sum((poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]) for i in range(len(poly)))
        return poly if s >= 0 else list(reversed(poly))
    inter = _clip_poly(ccw(pa), ccw(pb))
    area = _poly_area_2d(inter) if len(inter) >= 3 else 0.0
    return area, dist * 1000.0


def run_fresh_open_audit(rev_dir: str):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    h = hashlib.sha256()
    with open(BLEND_PATH, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    sha = h.hexdigest()
    mtime = os.path.getmtime(BLEND_PATH)

    scene = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    root = bpy.data.objects.get(ROOT_NAME)
    objs = list(col.objects) if col else []
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]

    # 1. Exact scene/collection/root/leakage checks
    scene_ok = (scene.name == SCENE_NAME)
    col_ok = (col is not None and len(bpy.data.collections) == 1)
    root_ok = (root is not None and root.type == "EMPTY" and root.location.length < 1e-5
               and all((o == root or o.parent == root) for o in objs))
    zero_cams = (len(bpy.data.cameras) == 0)
    zero_libs = (len(bpy.data.libraries) == 0)
    zero_fonts = (len(bpy.data.fonts) <= 1)

    # 2. Packed images & invisible lights
    unpacked = [im.name for im in bpy.data.images if im.packed_file is None]
    bad_lights = [l.name for l in lights if (l.visible_camera or l.visible_glossy or l.visible_transmission)]

    # 3. Geometry bounds (LOCAL & WORLD via placement_origin_xy_m), NaN check & face collection
    nan_verts = 0
    total_verts = 0
    total_polys = 0
    bldg_xs, bldg_ys, bldg_zs = [], [], []
    all_xs, all_ys, all_zs = [], [], []
    faces_by_obj = {}
    all_opaque_verts, all_opaque_polys = [], []
    v_off = 0

    for o in meshes:
        me = o.data
        mw = o.matrix_world
        wvs = [mw @ v.co for v in me.vertices]
        total_verts += len(wvs)
        total_polys += len(me.polygons)
        for v in wvs:
            if not (math.isfinite(v.x) and math.isfinite(v.y) and math.isfinite(v.z)):
                nan_verts += 1
            all_xs.append(v.x); all_ys.append(v.y); all_zs.append(v.z)
            if o.name != "PKRW_Site_Context":
                bldg_xs.append(v.x); bldg_ys.append(v.y); bldg_zs.append(v.z)
        flist = []
        is_glass_obj = ("Glazing" in o.name)
        for pi, p in enumerate(me.polygons):
            vs = [wvs[vi] for vi in p.vertices]
            if len(vs) < 3:
                continue
            n = (vs[1] - vs[0]).cross(vs[2] - vs[0])
            if n.length < 1e-7:
                continue
            n.normalize()
            c = sum(vs, Vector((0, 0, 0))) / len(vs)
            mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
            mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
            mname = me.materials[p.material_index].name if p.material_index < len(me.materials) and me.materials[p.material_index] else ""
            if not ("Leaf" in mname or "Shrub" in mname or "Bark" in mname):
                flist.append({"i": pi, "v": vs, "n": n, "c": c, "mn": mn, "mx": mx, "m": mname})
            if not is_glass_obj and "Glass" not in mname:
                if len(p.vertices) == 3:
                    all_opaque_polys.append((v_off + p.vertices[0], v_off + p.vertices[1], v_off + p.vertices[2]))
                elif len(p.vertices) == 4:
                    all_opaque_polys.append((v_off + p.vertices[0], v_off + p.vertices[1], v_off + p.vertices[2]))
                    all_opaque_polys.append((v_off + p.vertices[0], v_off + p.vertices[2], v_off + p.vertices[3]))
        faces_by_obj[o.name] = flist
        if not is_glass_obj:
            all_opaque_verts.extend(wvs)
            v_off += len(wvs)

    # 4. Exact 3D Spatial-Hashed Coplanar SAT Overlap Audit (Inter- & Intra-Object!)
    sat_inter, sat_intra = [], []
    cell = 1.5
    grid = {}
    for oname, flist in faces_by_obj.items():
        if "Glazing" in oname:
            continue
        for f in flist:
            ix0, ix1 = int(math.floor((f["mn"].x - 0.02) / cell)), int(math.floor((f["mx"].x + 0.02) / cell))
            iy0, iy1 = int(math.floor((f["mn"].y - 0.02) / cell)), int(math.floor((f["mx"].y + 0.02) / cell))
            iz0, iz1 = int(math.floor((f["mn"].z - 0.02) / cell)), int(math.floor((f["mx"].z + 0.02) / cell))
            for ix in range(ix0, ix1 + 1):
                for iy in range(iy0, iy1 + 1):
                    for iz in range(iz0, iz1 + 1):
                        grid.setdefault((ix, iy, iz), []).append((oname, f))
    checked = set()
    for bucket in grid.values():
        nb = len(bucket)
        if nb < 2:
            continue
        for a in range(nb):
            oa, fa = bucket[a]
            for b in range(a + 1, nb):
                ob, fb = bucket[b]
                k = (oa, fa["i"], ob, fb["i"]) if (oa, fa["i"]) < (ob, fb["i"]) else (ob, fb["i"], oa, fa["i"])
                if k in checked:
                    continue
                checked.add(k)
                if (fa["mx"].x + 0.02 < fb["mn"].x or fb["mx"].x + 0.02 < fa["mn"].x or
                    fa["mx"].y + 0.02 < fb["mn"].y or fb["mx"].y + 0.02 < fa["mn"].y or
                    fa["mx"].z + 0.02 < fb["mn"].z or fb["mx"].z + 0.02 < fa["mn"].z):
                    continue
                area, dmm = _coplanar_sat_overlap(fa, fb)
                if area >= 0.015:
                    rec = {"a": f"{oa}[{fa['i']}]", "b": f"{ob}[{fb['i']}]", "area": round(area, 4), "dist_mm": round(dmm, 2)}
                    if oa == ob:
                        sat_intra.append(rec)
                    else:
                        sat_inter.append(rec)

    # 5. Bi-Directional Exterior Glazing Raycast Audit (0.60 m outward & inward!)
    bvh = BVHTree.FromPolygons(all_opaque_verts, all_opaque_polys)
    blocked = []
    n_panes = 0
    g_obj = bpy.data.objects.get("PKRW_Exterior_Glazing")
    if g_obj:
        me = g_obj.data; mw = g_obj.matrix_world
        for pi, p in enumerate(me.polygons):
            vs = [mw @ me.vertices[vi].co for vi in p.vertices]
            if len(vs) < 3:
                continue
            n_panes += 1
            n = (vs[1] - vs[0]).cross(vs[2] - vs[0]).normalized()
            c = sum(vs, Vector((0, 0, 0))) / len(vs)
            for sgn, dr in [(1.0, "out"), (-1.0, "in")]:
                hit, _, _, dist = bvh.ray_cast(c + n * (0.04 * sgn), n * sgn, 0.56)
                if hit is not None:
                    blocked.append({"pane": pi, "dir": dr, "dist": round(dist + 0.04, 3),
                                    "pos": [round(c.x, 2), round(c.y, 2), round(c.z, 2)]})
                    break

    # 6. Exact Manifest Neighbor Collision Check (WORLD = LOCAL + (OX, OY)!)
    b_local = {"x": [round(min(all_xs), 4), round(max(all_xs), 4)],
               "y": [round(min(all_ys), 4), round(max(all_ys), 4)],
               "z": [round(min(all_zs), 4), round(max(all_zs), 4)]}
    b_world = {"x": [round(min(all_xs) + OX, 4), round(max(all_xs) + OX, 4)],
               "y": [round(min(all_ys) + OY, 4), round(max(all_ys) + OY, 4)],
               "z": [round(min(all_zs), 4), round(max(all_zs), 4)]}
    b_bldg_w = {"x": [round(min(bldg_xs) + OX, 4), round(max(bldg_xs) + OX, 4)],
                "y": [round(min(bldg_ys) + OY, 4), round(max(bldg_ys) + OY, 4)],
                "z": [round(min(bldg_zs), 4), round(max(bldg_zs), 4)]}
    nbr_cols = []
    if os.path.exists(MANIFEST_PATH):
        man = json.load(open(MANIFEST_PATH))
        for a in man.get("assets", man if isinstance(man, list) else []):
            aid = a.get("id", "")
            if aid in (ASSET_ID, "campus_site") or a.get("kind") == "site":
                continue
            wb = a.get("bounds_world_m") or a.get("exterior_bounds_world_m")
            if not wb:
                continue
            nx0, nx1 = wb[0]; ny0, ny1 = wb[1]
            ox_ov = min(b_world["x"][1], nx1) - max(b_world["x"][0], nx0)
            oy_ov = min(b_world["y"][1], ny1) - max(b_world["y"][0], ny0)
            if ox_ov > 0.05 and oy_ov > 0.05:
                nbr_cols.append({"neighbor": aid, "ov_x": round(ox_ov, 3), "ov_y": round(oy_ov, 3)})

    checks = {
        "scene_match": scene_ok, "collection_match": col_ok, "root_match": root_ok,
        "zero_cameras": zero_cams, "zero_external_libs": zero_libs, "zero_fonts": zero_fonts,
        "zero_nan_verts": (nan_verts == 0), "all_images_packed": (len(unpacked) == 0),
        "zero_bad_visible_lights": (len(bad_lights) == 0),
        "zero_sat_inter": (len(sat_inter) == 0), "zero_sat_intra": (len(sat_intra) == 0),
        "zero_blocked_glazing": (len(blocked) == 0), "zero_neighbor_collisions": (len(nbr_cols) == 0),
    }
    pass_all = all(checks.values())
    report = {
        "asset_id": ASSET_ID, "blend_path": BLEND_PATH, "sha256": sha, "blend_mtime": mtime,
        "PASS_ALL": pass_all, "checks": checks,
        "counts": {
            "objects": len(objs), "meshes": len(meshes), "verts": total_verts, "polys": total_polys,
            "lights": len(lights), "bad_visible_lights": len(bad_lights),
            "images_total": len(bpy.data.images), "images_packed": len(bpy.data.images) - len(unpacked),
            "ext_glass_panes": n_panes, "blocked_glazing": len(blocked),
            "sat_inter_count": len(sat_inter), "sat_intra_count": len(sat_intra),
            "neighbor_collisions": len(nbr_cols), "nan_verts": nan_verts,
        },
        "bounds_local": b_local, "bounds_total_world": b_world, "bounds_building_world": b_bldg_w,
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

    world = bpy.data.worlds.new("PKRW_Audit_Sky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.085
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(145.0)
    sky.air_density = 1.1
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Render-only surround ground apron (NEVER saved to .blend!)
    bpy.ops.mesh.primitive_plane_add(size=600.0, location=(-18.0, 8.0, -0.06))
    g = bpy.context.active_object
    mg = bpy.data.materials.new("Stage_Ground")
    mg.use_nodes = True
    mg.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.22, 0.10, 1.0)
    mg.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
    g.data.materials.append(mg)


def get_camera_specs():
    return [
        # --- EXTERIOR (10 views matching sv_01..07, purdue_vpsl_2021_hero & indiana_ortho_6in!) ---
        ("ext_01_south_third_hero_sv01",    (-19.0, -76.0,  6.8), (-16.0, -24.0,  8.2), 26, "EXT", 1280, 720),
        ("ext_02_se_glass_tower_sv03",      ( 28.0, -66.0,  7.5), ( -8.0, -14.0,  9.0), 28, "EXT", 1280, 720),
        ("ext_03_sw_starbucks_slot_sv02",   (-68.0, -62.0,  6.5), (-28.0, -20.0,  8.5), 28, "EXT", 1280, 720),
        ("ext_04_east_promenade_vpsl2021",  ( 36.0, -26.0,  5.5), (  2.0,  16.0,  9.5), 26, "EXT", 1280, 720),
        ("ext_05_east_spine_full_elev",     ( 86.0,   8.0, 10.0), (  0.0,   8.0,  9.0), 34, "EXT", 1280, 720),
        ("ext_06_ne_north_wings_oblique",   ( 36.0,  76.0, 10.0), ( -8.0,  28.0,  9.0), 28, "EXT", 1280, 720),
        ("ext_07_west_courtyards_oblique",  (-80.0,  16.0, 12.0), (-14.0,   8.0,  8.5), 24, "EXT", 1280, 720),
        ("ext_08_nw_courtyard_elev",        (-58.0,  66.0,  9.5), (-12.0,  22.0,  8.8), 28, "EXT", 1280, 720),
        ("ext_09_se_monument_starbucks",    ( 13.5, -49.0,  2.5), ( -6.0, -32.0,  3.2), 26, "EXT", 1280, 720),
        ("ext_10_aerial_tpo_penthouses",    (-18.0,   8.0,175.0), (-18.0,   8.0, 10.0), 32, "EXT", 1280, 720),
        # --- SHOWCASE INTERIORS (12 views across Starbucks, Lobby, Market, Studio, Kitchen, ADA Bath & L2-L3!) ---
        ("int_01_starbucks_espresso_bar",   (-38.8, -28.2,  1.8), (-33.5, -18.2,  1.6), 18, "INT", 1280, 720),
        ("int_02_starbucks_seating_view",   (-28.4, -18.5,  1.8), (-37.8, -26.5,  1.3), 18, "INT", 1280, 720),
        ("int_03_main_lobby_reception",     (-24.8, -28.0,  1.9), (-19.2, -19.2,  1.6), 18, "INT", 1280, 720),
        ("int_04_lobby_grand_staircase",    (-24.2, -25.2,  1.9), (-14.2, -17.5,  2.2), 18, "INT", 1280, 720),
        ("int_05_third_street_market",      (  3.6, -24.2,  1.9), ( -9.5, -20.5,  1.5), 18, "INT", 1280, 720),
        ("int_06_east_learning_studio",     (  1.8,   5.2,  1.9), (  0.4, -10.5,  1.4), 18, "INT", 1280, 720),
        ("int_07_community_kitchen",        (-18.8,   4.8,  1.8), (-11.8,  11.8,  1.3), 18, "INT", 1280, 720),
        ("int_08_ada_restroom_l1",          (  1.2,  23.2,  1.62),(  1.2,  17.4,  1.45),13, "INT", 1280, 720),
        ("int_09_l2_se_glass_tower_lounge", (-11.2, -16.8,  6.2), (  1.5, -26.5,  5.8), 18, "INT", 1280, 720),
        ("int_10_l2_suite_living_room",     (-26.4, -28.4,  6.1), (-21.4, -25.5,  5.6), 16, "INT", 1280, 720),
        ("int_11_l2_double_dorm_suite",     (-33.4, -24.2,  6.1), (-29.0, -28.2,  5.4), 15, "INT", 1280, 720),
        ("int_12_l3_se_tower_tv_lounge",    (  3.6, -27.2,  9.5), ( -6.5, -16.2,  9.1), 18, "INT", 1280, 720),
        # --- UNCROPPED FLOORPLAN CUTAWAYS (3 views: L1, L2, L3!) ---
        ("plan_01_level1_cutaway",          (-19.5,   8.0,130.0), (-19.5,   8.0,  0.5),126, "PLAN_L1", 1280, 900),
        ("plan_02_level2_cutaway",          (-19.5,   8.0,130.0), (-19.5,   8.0,  4.8),126, "PLAN_L2", 1280, 900),
        ("plan_03_level3_cutaway",          (-19.5,   8.0,130.0), (-19.5,   8.0,  8.2),126, "PLAN_L3", 1280, 900),
    ]


def render_views(rev_dir, shard_idx, shard_total, only_filter=None, skip_existing=False):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    setup_render_world(scene)

    cam_data = bpy.data.cameras.new("AuditCam")
    cam = bpy.data.objects.new("AuditCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    o_roof = bpy.data.objects.get("PKRW_Exterior_Roofs")
    o_c1   = bpy.data.objects.get("PKRW_Interior_L1_Ceiling")
    o_l2   = bpy.data.objects.get("PKRW_Interior_L2_Space")
    o_c2   = bpy.data.objects.get("PKRW_Interior_L2_Ceiling")
    o_l3   = bpy.data.objects.get("PKRW_Interior_L3_Space")
    o_c3   = bpy.data.objects.get("PKRW_Interior_L3_Ceiling")
    o_up   = bpy.data.objects.get("PKRW_Interior_L4_L5_Space")
    all_toggle = [o for o in (o_roof, o_c1, o_l2, o_c2, o_l3, o_c3, o_up) if o]

    specs = get_camera_specs()
    if only_filter:
        specs = [s for s in specs if only_filter in s[0]]
    else:
        specs = [s for idx, s in enumerate(specs) if idx % shard_total == shard_idx]

    for (name, loc_xyz, tgt_xyz, lens, mode, rx, ry) in specs:
        for o in all_toggle:
            o.hide_render = False
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        if mode == "PLAN_L1":
            cam_data.type = "ORTHO"; cam_data.ortho_scale = float(lens)
            for o in (o_roof, o_c1, o_l2, o_c2, o_l3, o_c3, o_up):
                if o: o.hide_render = True
            cam_data.clip_start = float(loc_xyz[2]) - 4.10
        elif mode == "PLAN_L2":
            cam_data.type = "ORTHO"; cam_data.ortho_scale = float(lens)
            for o in (o_roof, o_c2, o_l3, o_c3, o_up):
                if o: o.hide_render = True
            cam_data.clip_start = float(loc_xyz[2]) - 7.50
        elif mode == "PLAN_L3":
            cam_data.type = "ORTHO"; cam_data.ortho_scale = float(lens)
            for o in (o_roof, o_c3, o_up):
                if o: o.hide_render = True
            cam_data.clip_start = float(loc_xyz[2]) - 10.75
        else:
            cam_data.type = "PERSP"; cam_data.lens = float(lens); cam_data.clip_start = 0.08
        loc = Vector(loc_xyz); tgt = Vector(tgt_xyz)
        cam.location = loc
        direction = tgt - loc
        cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler() if abs(direction.normalized().z) < 0.99 else (0.0, 0.0, 0.0)
        out_path = os.path.join(rev_dir, f"{name}.png")
        if skip_existing and os.path.exists(out_path) and os.path.getsize(out_path) > 10000:
            print(f"[SKIP] {out_path}")
            continue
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
    ap.add_argument("--skip-existing", action="store_true")
    args = ap.parse_args(argv)
    rev_dir = os.path.join(AUDIT_ROOT, args.rev)
    os.makedirs(rev_dir, exist_ok=True)
    if args.audit_only:
        run_fresh_open_audit(rev_dir)
        return
    si, st = [int(x) for x in args.shard.split("/")]
    render_views(rev_dir, si, st, only_filter=args.only, skip_existing=args.skip_existing)


if __name__ == "__main__":
    main()
