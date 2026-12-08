"""Strict Zero-Defect Self-Audit & Neutral-Daylight Cycles METAL GPU Render Harness
for Rank 174: First Street Towers, Central (FSTC) — massing_first_street_towers_central_fstc_929924d (revision_r02).
Checks ALL 12 technical gates including diff-mat, cross-obj same-mat, AND same-obj same-mat SAT (4mm & 6mm),
interior vertex protrusion check, and blocked exterior glazing!
"""
from __future__ import annotations
import bpy, bmesh, hashlib, json, math, os, sys, time
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_first_street_towers_central_fstc_929924d"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
ASSET_ABS = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")
BASE_ABS  = os.path.join(ROOT_DIR, "audit", ASSET_ID, "second_pass", "baseline", "baseline.blend")
REV_DIR   = os.path.dirname(os.path.abspath(__file__))
EXT_DIR   = os.path.join(REV_DIR, "renders_exterior")
INT_DIR   = os.path.join(REV_DIR, "renders_interior")
os.makedirs(EXT_DIR, exist_ok=True)
os.makedirs(INT_DIR, exist_ok=True)

OX = -958.504041
OY = -289.443527
THETA = math.radians(-0.10331981030811112)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)
CX, CY = OX + 37.14, OY + 18.60

def uv_w(u: float, v: float, z: float) -> Vector:
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))

def w_uv(x: float, y: float) -> tuple[float, float]:
    rx, ry = x - OX, y - OY
    return (rx * COS_T + ry * SIN_T, -rx * SIN_T + ry * COS_T)

def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def poly_clip_2d(subject, clip_poly):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        denom = dx1 * dy2 - dy1 * dx2
        if abs(denom) < 1e-12: return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / denom
        return (p1[0] + t * dx1, p1[1] + t * dy1)
    out = list(subject)
    for i in range(len(clip_poly)):
        a, b = clip_poly[i], clip_poly[(i + 1) % len(clip_poly)]
        inp = out; out = []
        if not inp: break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b): out.append(intersect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(intersect(s, e, a, b))
            s = e
    return out

def poly_area_2d(pts):
    if len(pts) < 3: return 0.0
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5

# Exact 13-rectangle footprint union for fast interior vertex protrusion check!
FOOTPRINT_RECTS = [
    (13.074, 23.533, 0.000,  3.861),
    (31.056, 43.220, 0.492,  3.861),
    (50.746, 61.204, 0.000,  3.861),
    (13.074, 61.204, 3.861, 19.990),
    (30.577, 43.701, 19.990, 21.767),
    (9.443,  13.074, 12.852, 16.485),
    (61.204, 64.834, 12.852, 16.485),
    (0.000,  13.074, 16.485, 26.950),
    (13.074, 17.567, 19.990, 26.950),
    (7.108,  17.567, 26.950, 37.211),
    (61.204, 74.278, 16.485, 26.950),
    (56.711, 61.204, 19.990, 26.950),
    (56.711, 67.170, 26.950, 37.212),
]

def in_footprint_uv(u: float, v: float, tol: float = 0.02) -> bool:
    for u0, u1, v0, v1 in FOOTPRINT_RECTS:
        if u0 - tol <= u <= u1 + tol and v0 - tol <= v <= v1 + tol:
            return True
    return False

def run_audit():
    t0 = time.time()
    asset_sha = sha256_file(ASSET_ABS)

    bpy.ops.wm.open_mainfile(filepath=BASE_ABS)
    mn_b = Vector((1e9, 1e9, 1e9)); mx_b = Vector((-1e9, -1e9, -1e9))
    for ob in bpy.context.scene.objects:
        if ob.type == "MESH":
            mw = ob.matrix_world
            for v in ob.data.vertices:
                wp = mw @ v.co
                mn_b.x, mn_b.y, mn_b.z = min(mn_b.x, wp.x), min(mn_b.y, wp.y), min(mn_b.z, wp.z)
                mx_b.x, mx_b.y, mx_b.z = max(mx_b.x, wp.x), max(mx_b.y, wp.y), max(mx_b.z, wp.z)

    bpy.ops.wm.open_mainfile(filepath=ASSET_ABS)
    sc = bpy.context.scene
    all_cols = [c.name for c in bpy.data.collections]
    col = bpy.data.collections.get(COL_NAME)
    if col is None:
        raise RuntimeError(f"Missing collection {COL_NAME}")

    col_objs = list(col.objects)
    col_names = {o.name for o in col_objs}
    stray = [o.name for o in sc.objects if o.name not in col_names]
    meshes = [o for o in col_objs if o.type == "MESH"]
    lights = [o for o in col_objs if o.type == "LIGHT"]
    cameras = [o for o in bpy.data.objects if o.type == "CAMERA"]
    fonts_objs = [o for o in bpy.data.objects if o.type == "FONT"]
    root = bpy.data.objects.get(ROOT_NAME)
    unparented = [o.name for o in col_objs if o != root and o.parent != root]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    packed_images = [img.name for img in bpy.data.images if img.name not in ("Render Result", "Viewer Node") and img.packed_file is not None]
    unpacked_images = [img.name for img in bpy.data.images if img.name not in ("Render Result", "Viewer Node") and img.packed_file is None and img.filepath]
    external_fonts = [ft.name for ft in bpy.data.fonts if ft.filepath and ft.filepath != "<builtin>"]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    tot_v = 0; tot_f = 0
    tris_data = []; opaque_verts = []; opaque_polys = []; opaque_meta = []; glazing_polys = []
    int_verts_checked = 0; protruding = []

    for ob in meshes:
        me = ob.data; mw = ob.matrix_world
        tot_v += len(me.vertices); tot_f += len(me.polygons)
        is_int = any(k in ob.name.lower() for k in ("f1_", "f2_", "f3_", "furn", "structure"))
        for v in me.vertices:
            wp = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, wp.x), min(mn.y, wp.y), min(mn.z, wp.z)
            mx.x, mx.y, mx.z = max(mx.x, wp.x), max(mx.y, wp.y), max(mx.z, wp.z)
            if is_int:
                int_verts_checked += 1
                lu, lv = w_uv(wp.x, wp.y)
                if not in_footprint_uv(lu, lv) or wp.z < -0.02 or wp.z > 21.84:
                    protruding.append((ob.name, round(lu, 3), round(lv, 3), round(wp.z, 3)))
        mats = [m.name if m else "<None>" for m in me.materials]

        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            area = f.calc_area()
            if area < 1e-4: continue
            mat_name = mats[f.material_index] if f.material_index < len(mats) else "<None>"
            n = f.normal
            if n.length < 1e-6: continue
            n = n.normalized()
            pts3 = [v.co.copy() for v in f.verts]
            c = (pts3[0] + pts3[1] + pts3[2]) / 3.0
            ml = mat_name.lower()
            is_glass = ("glass" in ml or "glaz" in ml)
            if is_glass:
                if abs(n.z) < 0.35 and area > 0.05:
                    glazing_polys.append((ob.name, mat_name, c, n, area))
            else:
                bi = len(opaque_verts)
                opaque_verts.extend(pts3)
                opaque_polys.append((bi, bi + 1, bi + 2))
                opaque_meta.append((ob.name, mat_name))
            nkey = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            rel_pts = [Vector((p.x - CX, p.y - CY, p.z)) for p in pts3]
            rel_c = (rel_pts[0] + rel_pts[1] + rel_pts[2]) / 3.0
            d = n.dot(rel_c)
            tris_data.append((nkey, d, n, mat_name, ob.name, rel_pts, c))
        bm.free()

    # FULL SAT coplanar overlap check (4mm & 6mm) across ALL 3 categories:
    # 1) diff-material, 2) cross-object same-material, 3) same-object same-material!
    buckets = {}
    for td in tris_data:
        buckets.setdefault(td[0], []).append(td)
    diff_4, diff_6, xsame_4, xsame_6, ssame_4, ssame_6 = [], [], [], [], [], []
    for nkey, items in buckets.items():
        if len(items) < 2: continue
        items.sort(key=lambda x: x[1])
        n_ref = items[0][2]
        ref = Vector((0, 0, 1)) if abs(n_ref.z) < 0.9 else Vector((1, 0, 0))
        t1 = n_ref.cross(ref).normalized()
        t2 = n_ref.cross(t1).normalized()
        proj = []
        for it in items:
            p2 = [(p.dot(t1), p.dot(t2)) for p in it[5]]
            if (p2[1][0]-p2[0][0])*(p2[2][1]-p2[0][1]) - (p2[1][1]-p2[0][1])*(p2[2][0]-p2[0][0]) < 0:
                p2 = [p2[0], p2[2], p2[1]]
            xs = [q[0] for q in p2]; ys = [q[1] for q in p2]
            proj.append((p2, (min(xs), max(xs), min(ys), max(ys))))
        m = len(items)
        for i in range(m):
            _, di, ni, mi, obi, _, ci = items[i]
            p2i, bi = proj[i]
            for j in range(i + 1, m):
                _, dj, nj, mj, obj, _, cj = items[j]
                if abs(dj - di) > 0.020: break
                if ni.dot(nj) < 0.995: continue
                dist = abs(ni.dot(cj - ci))
                if dist > 0.006: continue
                p2j, bj = proj[j]
                if bi[1] <= bj[0]+1e-5 or bj[1] <= bi[0]+1e-5 or bi[3] <= bj[2]+1e-5 or bj[3] <= bi[2]+1e-5:
                    continue
                if abs(ni.z) > 0.98 and ci.z <= 0.02 and cj.z <= 0.02:
                    continue
                clipped = poly_clip_2d(p2i, p2j)
                if len(clipped) < 3: continue
                oa = poly_area_2d(clipped)
                if oa < 0.004: continue
                mc = (ci + cj) * 0.5
                lu, lv = w_uv(mc.x, mc.y)
                rec = {
                    "obj_a": obi, "mat_a": mi, "obj_b": obj, "mat_b": mj,
                    "dist_mm": round(dist * 1000.0, 2), "area_m2": round(oa, 4),
                    "uvz": [round(lu, 3), round(lv, 3), round(mc.z, 3)],
                    "norm": [round(ni.x, 1), round(ni.y, 1), round(ni.z, 1)],
                }
                if mi != mj:
                    diff_6.append(rec)
                    if dist <= 0.004: diff_4.append(rec)
                elif obi != obj:
                    xsame_6.append(rec)
                    if dist <= 0.004: xsame_4.append(rec)
                else:
                    ssame_6.append(rec)
                    if dist <= 0.004: ssame_4.append(rec)

    # BVH blocked exterior glazing check
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    ext_glaz_n = 0; blocked = []
    for obn, matn, c, n, area in glazing_polys:
        h_pos = bvh.ray_cast(c + n * 0.02, n, 20.0)
        h_neg = bvh.ray_cast(c - n * 0.02, -n, 20.0)
        if h_pos[0] is None and h_neg[0] is not None: in_hit = h_neg
        elif h_neg[0] is None and h_pos[0] is not None: in_hit = h_pos
        elif h_pos[0] is None and h_neg[0] is None:
            ext_glaz_n += 1; continue
        else: continue
        ext_glaz_n += 1
        hit_loc, hit_norm, hit_idx, hit_dist = in_hit
        if 0.015 < hit_dist < 0.25:
            hob, hmat = opaque_meta[hit_idx]
            hm_l = hmat.lower()
            if not any(k in hm_l for k in ("mullion", "frame", "shade", "blind", "aluminum", "metal", "steel")):
                lu, lv = w_uv(c.x, c.y)
                blocked.append({"glass_obj": obn, "glass_mat": matn, "hit_obj": hob, "hit_mat": hmat,
                                "dist_m": round(hit_dist, 4), "uvz": [round(lu, 3), round(lv, 3), round(c.z, 3)]})

    report = {
        "building_id": ASSET_ID, "revision": "revision_r02",
        "asset_path": f"modular/buildings/{ASSET_ID}.blend", "asset_sha256": asset_sha,
        "scene_name": sc.name, "scene_match": sc.name == SCENE_NAME,
        "collections": all_cols, "sole_collection_match": all_cols == [COL_NAME],
        "root_name": root.name if root else None,
        "root_location": [round(x, 6) for x in root.location] if root else None,
        "unparented_count": len(unparented),
        "counts": {
            "total_objects": len(col_objs), "meshes": len(meshes), "lights": len(lights),
            "cameras": len(cameras), "font_objects": len(fonts_objs), "stray_objects": len(stray),
            "bad_visible_lights": len(bad_lights), "verts": tot_v, "faces": tot_f,
            "materials": len(bpy.data.materials),
            "packed_images": len(packed_images), "unpacked_images": len(unpacked_images),
            "external_fonts": len(external_fonts), "external_libs": len(external_libs),
        },
        "bounds": {
            "x": [round(mn.x, 4), round(mx.x, 4)], "y": [round(mn.y, 4), round(mx.y, 4)], "z": [round(mn.z, 4), round(mx.z, 4)],
            "size": [round(mx.x - mn.x, 4), round(mx.y - mn.y, 4), round(mx.z - mn.z, 4)],
            "baseline_x": [round(mn_b.x, 4), round(mx_b.x, 4)],
            "baseline_y": [round(mn_b.y, 4), round(mx_b.y, 4)],
            "baseline_z": [round(mn_b.z, 4), round(mx_b.z, 4)],
        },
        "audit": {
            "diff_mat_sat_4mm": len(diff_4), "diff_mat_sat_6mm": len(diff_6),
            "cross_obj_same_mat_sat_4mm": len(xsame_4), "cross_obj_same_mat_sat_6mm": len(xsame_6),
            "same_obj_same_mat_sat_4mm": len(ssame_4), "same_obj_same_mat_sat_6mm": len(ssame_6),
            "interior_verts_checked": int_verts_checked, "protruding_interior_verts": len(protruding),
            "ext_glazing_checked": ext_glaz_n, "blocked_exterior_glazing": len(blocked),
            "elapsed_s": round(time.time() - t0, 2),
        },
    }
    print("AUDIT_SUMMARY:", json.dumps(report, indent=2))
    for label, lst in (("DIFF_MAT_6MM", diff_6), ("CROSS_OBJ_SAME_6MM", xsame_6), ("SAME_OBJ_SAME_6MM", ssame_6)):
        if lst:
            c_grp = Counter((r["obj_a"], r["mat_a"], r["obj_b"], r["mat_b"], tuple(r["norm"])) for r in lst)
            print(f"=== {label} ({len(lst)} total) ===")
            for k, cnt in c_grp.most_common(15):
                ex = next(r for r in lst if (r["obj_a"], r["mat_a"], r["obj_b"], r["mat_b"], tuple(r["norm"])) == k)
                print(f"  {cnt:4d}x {k}  ex={ex['uvz']} d={ex['dist_mm']}mm")
    if protruding:
        print(f"PROTRUDING_INTERIOR ({len(protruding)}):", protruding[:15])
    if blocked:
        print(f"BLOCKED_GLAZING ({len(blocked)}):", blocked[:15])
    return report

def setup_cycles_metal(sc, res_x=1280, res_y=800, samples=48):
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    sc.cycles.device = "GPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("FSTC_NeutralDaylight")
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(145.0)
    if hasattr(sky, "air_density"): sky.air_density = 1.1
    if hasattr(sky, "aerosol_density"): sky.aerosol_density = 0.8
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.20
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.world = w

    bpy.ops.mesh.primitive_plane_add(size=400.0, location=uv_w(37.14, 18.60, -0.02))
    g = bpy.context.active_object; g.name = "TMP_Ground"
    gm = bpy.data.materials.new("TMP_GroundMat"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.16, 0.12, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    g.data.materials.append(gm)

def render_cam(sc, out_path, loc_uvz, tgt_uvz, lens=32.0, ortho_scale=None, exposure=0.0):
    cd = bpy.data.cameras.new("TMP_Cam")
    cd.clip_start = 0.08; cd.clip_end = 1000.0
    if ortho_scale is not None:
        cd.type = "ORTHO"; cd.ortho_scale = ortho_scale
    else:
        cd.lens = lens
    co = bpy.data.objects.new("TMP_Cam", cd)
    sc.collection.objects.link(co)
    loc = uv_w(*loc_uvz); tgt = uv_w(*tgt_uvz)
    co.location = loc
    co.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    sc.view_settings.exposure = exposure
    sc.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.cameras.remove(cd, do_unlink=True)

def render_all(report, only_set=None):
    bpy.ops.wm.open_mainfile(filepath=ASSET_ABS)
    sc = bpy.context.scene
    setup_cycles_metal(sc, res_x=1280, res_y=800, samples=48)

    ext_views = [
        ("ext_01_south_elev.png",              (37.14, -72.0, 13.0), (37.14, 12.0, 12.0),  40.0, None, 0.0),
        ("ext_02_north_elev.png",              (37.14, 112.0, 13.0), (37.14, 20.0, 12.0),  40.0, None, 0.0),
        ("ext_03_hero_sw.png",                 (-26.0, -48.0, 22.0), (37.14, 16.0, 11.0),  35.0, None, 0.0),
        ("ext_04_hero_se.png",                 (100.0, -48.0, 22.0), (37.14, 16.0, 11.0),  35.0, None, 0.0),
        ("ext_05_entrance_canopy_oblique.png", (43.50, -9.80, 2.80), (37.14, 0.40, 3.20),  30.0, None, 0.0),
        ("ext_06_rooftop_penthouse_rtus.png",  (22.00, 1.50,  31.5), (37.14, 15.0, 23.0),  34.0, None, 0.0),
        ("ext_07_north_courtyard_frosted.png", (44.00, 39.00, 3.20), (47.50, 19.8, 3.00),  36.0, None, 0.0),
        ("ext_08_roof_ortho.png",              (37.14, 18.60, 85.0), (37.14, 18.60, 22.0), 35.0, 86.0, 0.0),
    ]
    ext_paths = []
    for fname, loc, tgt, lens, osc, exp in ext_views:
        p = os.path.join(EXT_DIR, fname)
        if only_set is None or fname in only_set:
            render_cam(sc, p, loc, tgt, lens=lens, ortho_scale=osc, exposure=exp)
        ext_paths.append(os.path.relpath(p, ROOT_DIR))

    # 14 Targeted Interior Verification Views covering ALL 10 findings!
    int_views = [
        ("int_01_f1_lobby_vestibule_desk.png",   (41.50, 9.40, 1.85),  (34.80, 3.20, 1.50),  22.0, None, 0.5),
        ("int_02_f1_fireside_lounge.png",        (21.50, 5.20, 1.75),  (27.00, 10.20, 1.40), 24.0, None, 0.5),
        ("int_03_f1_multipurpose_lectern.png",   (45.50, 4.40, 1.80),  (53.20, 9.20, 1.35),  24.0, None, 0.5),
        ("int_04_f1_community_kitchen.png",      (16.20, 15.40, 1.75), (23.80, 16.90, 1.40), 23.0, None, 0.5),
        ("int_05_f1_music_piano_eastwall.png",   (25.30, 14.70, 1.65), (28.20, 17.00, 1.15), 22.0, None, 0.5),
        ("int_06_f1_laundry_washers.png",        (55.40, 14.40, 1.60), (52.40, 17.20, 0.95), 22.0, None, 0.5),
        ("int_07_f1_fitness_east_corner.png",    (57.20, 17.80, 1.65), (63.40, 15.20, 1.15), 22.0, None, 0.4),
        ("int_08_f1_game_room_billiards.png",    (62.80, 17.60, 1.80), (68.50, 22.20, 1.15), 22.0, None, 0.4),
        ("int_09_f1_ada_restroom_frosted.png",   (45.10, 14.30, 1.65), (46.25, 18.40, 1.15), 22.0, None, 0.5),
        ("int_10_f3_student_suite_bathdoor.png", (14.60, 1.40, 9.30),  (16.95, 8.20, 8.65),  21.0, None, 0.6),
        ("int_11_f3_nw_wing_corridor_doors.png", (12.34, 24.50, 9.30), (12.34, 34.50, 8.95), 22.0, None, 0.6),
        ("int_12_f3_open_lounge_kitchenette.png",(32.50, 3.00, 9.45),  (39.80, 11.20, 8.85), 22.0, None, 0.4),
        ("int_13_f2_illuminated_stairwell.png",  (32.55, 20.80, 7.20), (32.55, 15.80, 5.40), 22.0, None, 0.5),
        ("int_14_f2_corridor_plaques_doors.png", (25.50, 12.60, 5.85), (36.00, 13.80, 5.55), 24.0, None, 0.6),
    ]
    int_paths = []
    for fname, loc, tgt, lens, osc, exp in int_views:
        p = os.path.join(INT_DIR, fname)
        if only_set is None or fname in only_set:
            render_cam(sc, p, loc, tgt, lens=lens, ortho_scale=osc, exposure=exp)
        int_paths.append(os.path.relpath(p, ROOT_DIR))

    # Monotonic in-memory floor cutaways (F2 Z=7.10, then F1 Z=3.45)
    def render_floor_cutaway(fname, z_cut_top, hide_names):
        p = os.path.join(INT_DIR, fname)
        int_paths.append(os.path.relpath(p, ROOT_DIR))
        if only_set is not None and fname not in only_set:
            return
        for nm in hide_names:
            o = bpy.data.objects.get(nm)
            if o: o.hide_render = True
        for nm in ("FSTC_ExteriorShell", "FSTC_ExteriorTrim", "FSTC_Glazing", "FSTC_F1_Structure", "FSTC_F2_Structure"):
            o = bpy.data.objects.get(nm)
            if o and not o.hide_render:
                bm = bmesh.new()
                bm.from_mesh(o.data)
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                       plane_co=(0, 0, z_cut_top), plane_no=(0, 0, 1), clear_outer=True)
                bm.to_mesh(o.data); bm.free()
        for o in bpy.data.objects:
            if o.type == "LIGHT" and o.location.z > z_cut_top + 0.5:
                o.hide_render = True
        render_cam(sc, p, (37.14, 18.60, 72.0), (37.14, 18.60, z_cut_top - 2.0), ortho_scale=78.0, exposure=0.2)

    render_floor_cutaway("int_16_f2_cutaway_plan.png", 7.10,
                         ["FSTC_RoofsAndMech", "FSTC_F1_Furnishings",
                          "FSTC_F3_F6_Structure", "FSTC_F3_F6_Furnishings"])
    f1f = bpy.data.objects.get("FSTC_F1_Furnishings")
    if f1f: f1f.hide_render = False
    render_floor_cutaway("int_15_f1_cutaway_plan.png", 3.45,
                         ["FSTC_RoofsAndMech", "FSTC_F2_Structure", "FSTC_F2_Furnishings",
                          "FSTC_F3_F6_Structure", "FSTC_F3_F6_Furnishings", "FSTC_Sign_Main", "FSTC_Sign_Sub"])

    report["renders_exterior"] = ext_paths
    report["renders_interior"] = int_paths
    with open(os.path.join(REV_DIR, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("REVISION_R02_RENDERS_AND_METADATA_COMPLETE")

if __name__ == "__main__":
    rep = run_audit()
    only_arg = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")), None)
    only_set = set(only_arg.split(",")) if only_arg else None
    if "--audit-only" not in sys.argv:
        render_all(rep, only_set=only_set)
    else:
        with open(os.path.join(REV_DIR, "metadata.json"), "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=2)
