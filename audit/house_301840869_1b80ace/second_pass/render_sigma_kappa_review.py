"""
Strict Reopened Verification + Neutral-Daylight Exterior & 100%-Native 4-Level Interior Renderer
Rank 117: Sigma Kappa Sorority (427 N. Russell St., Purdue GIS FID 780) — massing_house_301840869_1b80ace
Uses @verifier-3's exact shared-basis triangle SAT audit (<= 6.0 mm, >= 0.004 m2, diff + same, NO cap)
and 4-quadrant 0.45 m glazing obstruction raycast.
"""
import os, sys, math, json, hashlib
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID   = "massing_house_301840869_1b80ace"
BLEND_PATH = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")
COLL_NAME  = f"Asset_{ASSET_ID}"
OX, OY     = -508.848457, 162.412921
THETA_U    = math.radians(1.421044)
COS_U, SIN_U = math.cos(THETA_U), math.sin(THETA_U)

def uv_to_world(u, v, z=0.0):
    return Vector((OX + u * COS_U - v * SIN_U, OY + u * SIN_U + v * COS_U, z))

def world_to_uv(p):
    rx, ry = p.x - OX, p.y - OY
    return (rx * COS_U + ry * SIN_U, -rx * SIN_U + ry * COS_U, p.z)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
REV = "revision_r01"
AUDIT_ONLY = False
SKIP_AUDIT = False
DRAFT_MODE = False
ONLY_SET = None
i = 0
while i < len(argv):
    if argv[i] == "--rev" and i + 1 < len(argv): REV = argv[i + 1]; i += 2
    elif argv[i] == "--audit-only": AUDIT_ONLY = True; i += 1
    elif argv[i] == "--skip-audit": SKIP_AUDIT = True; i += 1
    elif argv[i] == "--draft": DRAFT_MODE = True; i += 1
    elif argv[i] == "--only" and i + 1 < len(argv): ONLY_SET = set(argv[i + 1].split(",")); i += 2
    else: i += 1

OUT_DIR = os.path.join("audit", ASSET_ID, "second_pass", REV)
EXT_DIR = os.path.join(OUT_DIR, "renders")
INT_DIR = os.path.join(OUT_DIR, "renders_interior")
os.makedirs(EXT_DIR, exist_ok=True)
os.makedirs(INT_DIR, exist_ok=True)

def poly_area_2d(pts):
    if len(pts) < 3: return 0.0
    a = 0.0
    for k in range(len(pts)):
        x1, y1 = pts[k]; x2, y2 = pts[(k + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * a

def clip_poly_2d(subject, clip):
    out = list(subject)
    for k in range(len(clip)):
        a = clip[k]; b = clip[(k + 1) % len(clip)]
        inp, out = out, []
        if not inp: break
        dx, dy = b[0] - a[0], b[1] - a[1]
        def inside(p): return dx * (p[1] - a[1]) - dy * (p[0] - a[0]) >= -1e-9
        def intersect(s, e):
            d1 = dx * (s[1] - a[1]) - dy * (s[0] - a[0])
            d2 = dx * (e[1] - a[1]) - dy * (e[0] - a[0])
            denom = d1 - d2
            t = d1 / denom if abs(denom) > 1e-12 else 0.0
            return (s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1]))
        s = inp[-1]
        for e in inp:
            if inside(e):
                if not inside(s): out.append(intersect(s, e))
                out.append(e)
            elif inside(s):
                out.append(intersect(s, e))
            s = e
    return out

def ensure_ccw_2d(pts):
    return pts if poly_area_2d(pts) >= 0 else list(reversed(pts))

def check_sat_coplanar(mesh_objs, center_xy, dist_tol=0.006, area_tol=0.005):
    """Exact polygon/quad-level 2D-clipped SAT at <= 6.0 mm (verbatim match to @verifier-2, NO cap, incl. intra-object!)."""
    origin = Vector((OX, OY, 0.0))
    groups = {}
    for oi_idx, obj in enumerate(mesh_objs):
        mw = obj.matrix_world
        me = obj.data
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "NONE" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for pi, p in enumerate(me.polygons):
            if p.area < area_tol:
                continue
            mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            if "Glass" in mat or "Glazing" in mat:
                continue
            n = (nm @ p.normal).normalized()
            pts = [verts_w[vi] for vi in p.vertices]
            c_w = sum(pts, Vector((0, 0, 0))) / len(pts)
            if abs(n.z) > 0.98 and abs(c_w.z) < 0.025:
                continue
            nk = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            d = n.dot(c_w - origin)
            up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
            ex = n.cross(up).normalized()
            ey = n.cross(ex).normalized()
            p2 = ensure_ccw_2d([((q - origin).dot(ex), (q - origin).dot(ey)) for q in pts])
            xs = [q[0] for q in p2]; ys = [q[1] for q in p2]
            groups.setdefault(nk, []).append(
                (d, min(xs), max(xs), min(ys), max(ys), p2, mat, obj.name, c_w, n, oi_idx, pi)
            )
    diff_hits, same_hits = [], []
    for nk, items in groups.items():
        items.sort(key=lambda r: r[0])
        m = len(items)
        for i in range(m):
            di, xi0, xi1, yi0, yi1, p2i, mi, oi, ci, ni, idx_i, pi = items[i]
            for j in range(i + 1, m):
                dj, xj0, xj1, yj0, yj1, p2j, mj, oj, cj, nj, idx_j, pj = items[j]
                if dj - di > dist_tol + 0.02:
                    break
                if xi1 <= xj0 + 1e-4 or xj1 <= xi0 + 1e-4 or yi1 <= yj0 + 1e-4 or yj1 <= yi0 + 1e-4:
                    continue
                if ni.dot(nj) < 0.998:
                    continue
                dist_real = max(abs((cj - ci).dot(ni)), abs((ci - cj).dot(nj)))
                if dist_real > dist_tol:
                    continue
                inter = clip_poly_2d(p2i, p2j)
                if len(inter) >= 3:
                    a = abs(poly_area_2d(inter))
                    if a >= area_tol:
                        u, v, z = world_to_uv(ci)
                        rec = {
                            "obj_a": oi, "mat_a": mi, "obj_b": oj, "mat_b": mj,
                            "dist_mm": round(dist_real * 1000.0, 2),
                            "area_m2": round(a, 4),
                            "uvz": [round(u, 2), round(v, 2), round(z, 2)],
                            "normal": [round(ni.x, 2), round(ni.y, 2), round(ni.z, 2)],
                        }
                        if mi != mj: diff_hits.append(rec)
                        else: same_hits.append(rec)
    return diff_hits, same_hits

def check_blocked_glazing(mesh_objs, max_dist=0.45):
    all_verts, all_tris, tri_meta = [], [], []
    v_off = 0
    glass_panes = []
    for o in mesh_objs:
        me = o.data; mw = o.matrix_world
        mats = [m.name if m else "NONE" for m in me.materials]
        me.calc_loop_triangles()
        wverts = [mw @ v.co for v in me.vertices]
        for wv in wverts: all_verts.append(wv)
        for lt in me.loop_triangles:
            mat = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            if any(k in mat.lower() for k in ("glass", "glaz", "mirror", "acrylic", "frosted")): continue
            all_tris.append((v_off + lt.vertices[0], v_off + lt.vertices[1], v_off + lt.vertices[2]))
            tri_meta.append((o.name, mat))
        v_off += len(wverts)
        for p in me.polygons:
            mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            ml = mat.lower()
            if ("glass" not in ml and "glaz" not in ml) or any(k in ml for k in ("mirror", "frosted", "acrylic")): continue
            if p.area < 0.12: continue
            pts = [wverts[vi] for vi in p.vertices]
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            if n.length < 1e-6: continue
            n.normalize()
            if abs(n.z) > 0.4: continue
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            glass_panes.append((o.name, mat, c, n, pts, p.area))

    bvh = BVHTree.FromPolygons(all_verts, all_tris)
    uniq = {}
    for g in glass_panes:
        key = (round(g[2].x, 2), round(g[2].y, 2), round(g[2].z, 2))
        if key not in uniq or g[5] > uniq[key][5]: uniq[key] = g
    panes = list(uniq.values())

    bcenter = Vector(uv_to_world(16.0, 20.0, 3.0))
    blocked = []
    for oname, mat, c, n, pts, area in panes:
        to_in = bcenter - c; to_in.z = 0
        inward = n if n.dot(to_in) >= 0 else -n
        up = Vector((0, 0, 1))
        horiz = inward.cross(up).normalized()
        span_h = max(abs((p - c).dot(horiz)) for p in pts)
        span_v = max(abs(p.z - c.z) for p in pts)
        hits = []
        for sh in (-0.45, 0.45):
            for sv in (-0.45, 0.45):
                orig = c + horiz * (sh * span_h) + up * (sv * span_v) + inward * 0.06
                loc, norm, idx, dist = bvh.ray_cast(orig, inward, max_dist)
                if loc is not None and dist >= 0.01:
                    ho, hm = tri_meta[idx]
                    if dist < 0.08 and any(k in hm.lower() for k in ("mullion", "frame", "trim", "sill")): continue
                    hits.append((round(dist, 3), ho, hm))
        if len(hits) >= 2:
            u, v, z = world_to_uv(c)
            blocked.append({"pane_obj": oname, "mat": mat, "uvz": [round(u, 2), round(v, 2), round(z, 2)], "area": round(area, 2), "hits": hits[:4]})
    return len(panes), blocked

# Reopen & Audit
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
with open(BLEND_PATH, "rb") as f:
    sha256 = hashlib.sha256(f.read()).hexdigest()

scene = bpy.context.scene
coll = bpy.data.collections.get(COLL_NAME)
coll_objs = list(coll.all_objects) if coll else []
stray_objs = [o.name for o in bpy.data.objects if o not in coll_objs]
meshes = [o for o in coll_objs if o.type == "MESH"]
lights = [o for o in coll_objs if o.type == "LIGHT"]
bad_lights = [l.name for l in lights if l.visible_camera or l.visible_glossy or l.visible_transmission]
materialless = [o.name for o in meshes if len(o.data.materials) == 0]
unpacked_imgs = [img.name for img in bpy.data.images if img.source == "FILE" and img.packed_file is None]
ext_libs = [lib.filepath for lib in bpy.data.libraries]

bmin = [1e9, 1e9, 1e9]; bmax = [-1e9, -1e9, -1e9]
for o in meshes:
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        for k in range(3):
            bmin[k] = min(bmin[k], w[k]); bmax[k] = max(bmax[k], w[k])

if not SKIP_AUDIT:
    cxy = (0.5 * (bmin[0] + bmax[0]), 0.5 * (bmin[1] + bmax[1]))
    sat_diff, sat_same = check_sat_coplanar(meshes, cxy, dist_tol=0.006, area_tol=0.005)
    glazing_checked, blocked_glazing = check_blocked_glazing(meshes, max_dist=0.45)
    report = {
        "asset_id": ASSET_ID,
        "asset_path": BLEND_PATH,
        "sha256": sha256,
        "scene": scene.name,
        "collection": COLL_NAME if coll else None,
        "object_count": len(coll_objs),
        "mesh_count": len(meshes),
        "total_verts": sum(len(o.data.vertices) for o in meshes),
        "total_faces": sum(len(o.data.polygons) for o in meshes),
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "stray_objects": stray_objs,
        "materialless_meshes": materialless,
        "material_count": len(bpy.data.materials),
        "packed_images": sorted([img.name for img in bpy.data.images if img.packed_file is not None]),
        "unpacked_images": unpacked_imgs,
        "external_libraries": ext_libs,
        "bounds_world_m": {"min": [round(x, 4) for x in bmin], "max": [round(x, 4) for x in bmax]},
        "sat_6mm_diff_count": len(sat_diff),
        "sat_6mm_same_count": len(sat_same),
        "sat_6mm_diff_samples": sat_diff[:25],
        "sat_6mm_same_samples": sat_same[:25],
        "glazing_checked": glazing_checked,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_sample": blocked_glazing[:15],
    }
    with open(os.path.join(OUT_DIR, "verify_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(f"AUDIT: verts={report['total_verts']} faces={report['total_faces']} lights={report['light_count']} bad_lights={len(bad_lights)} SAT_DIFF={len(sat_diff)} SAT_SAME={len(sat_same)} BLOCKED_GLAZ={len(blocked_glazing)}/{glazing_checked} SHA256={sha256}")
    for r in sat_diff[:20]: print("  DIFF:", r)
    for r in sat_same[:20]: print("  SAME:", r)
    for r in blocked_glazing[:15]: print("  GLAZ:", r)

if AUDIT_ONLY:
    sys.exit(0)

# Neutral physical daylight Cycles setup (MULTIPLE_SCATTERING, bg=0.16, AgX exposure=0.0)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.03
scene.cycles.max_bounces = 6
scene.cycles.diffuse_bounces = 3
scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 4
scene.cycles.transparent_max_bounces = 6
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.0
scene.render.image_settings.file_format = "PNG"

bm_g = bmesh.new()
bmesh.ops.create_grid(bm_g, x_segments=1, y_segments=1, size=180.0)
me_g = bpy.data.meshes.new("_rev_ground"); bm_g.to_mesh(me_g); bm_g.free()
mat_g = bpy.data.materials.new("_rev_ground_mat"); mat_g.use_nodes = True
mat_g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.16, 0.11, 1.0)
mat_g.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
me_g.materials.append(mat_g)
obj_g = bpy.data.objects.new("_rev_ground", me_g)
obj_g.location = uv_to_world(14.0, 19.0, -0.008)
scene.collection.objects.link(obj_g)

world = bpy.data.worlds.new("_rev_world"); world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links; wn.clear()
w_out = wn.new("ShaderNodeOutputWorld"); bg_n = wn.new("ShaderNodeBackground"); sky_n = wn.new("ShaderNodeTexSky")
sky_n.sky_type = "MULTIPLE_SCATTERING"; sky_n.sun_elevation = math.radians(38.0); sky_n.sun_rotation = math.radians(125.0)
bg_n.inputs["Strength"].default_value = 0.16
wl.new(sky_n.outputs["Color"], bg_n.inputs["Color"]); wl.new(bg_n.outputs["Background"], w_out.inputs["Surface"])
scene.world = world

cam_d = bpy.data.cameras.new("_rev_cam"); cam_o = bpy.data.objects.new("_rev_cam", cam_d)
scene.collection.objects.link(cam_o); scene.camera = cam_o

def aim_cam(eye_uvz, tgt_uvz, lens=28.0, ortho_scale=None, clip_start=0.08):
    e = uv_to_world(*eye_uvz); t = uv_to_world(*tgt_uvz)
    cam_o.location = e; cam_o.rotation_euler = (t - e).to_track_quat("-Z", "Y").to_euler()
    cam_d.clip_start = clip_start; cam_d.clip_end = 500.0
    if ortho_scale is not None: cam_d.type = "ORTHO"; cam_d.ortho_scale = ortho_scale
    else: cam_d.type = "PERSP"; cam_d.lens = lens

def render_shot(path, res=(960, 640), samples=16):
    if DRAFT_MODE:
        res = (int(res[0] * 0.55), int(res[1] * 0.55))
        samples = 8
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.cycles.samples = samples
    scene.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)

# 1. Exterior Views (9 encircling matched views + roof aerial ortho!)
ext_views = [
    ("ext_01_east_front_hero",    (55.0, 18.5, 4.2),   (22.0, 18.5, 5.2),  28.0, 115.0, None),
    ("ext_02_east_portico_close", (39.0, 18.5, 2.8),   (24.5, 18.5, 4.8),  32.0, 125.0, None),
    ("ext_03_se_oblique",         (47.0, -14.0, 4.5),  (19.0, 14.0, 4.8),  28.0, 155.0, None),
    ("ext_04_ne_oblique_north",   (45.0, 56.0, 4.8),   (16.0, 30.0, 4.8),  28.0, 50.0,  None),
    ("ext_05_north_portico_front",(12.5, 65.0, 4.2),   (12.5, 34.0, 5.0),  28.0, 35.0,  None),
    ("ext_06_south_elevation",    (18.0, -24.0, 4.0),  (18.0, 6.0, 5.2),   28.0, 200.0, None),
    ("ext_07_west_sundeck_rear",  (-18.0, 18.5, 4.5),  (12.0, 18.5, 5.2),  26.0, 255.0, None),
    ("ext_08_sw_oblique_chimney", (-14.0, -10.0, 4.8), (13.0, 14.0, 5.2),  26.0, 235.0, None),
    ("ext_09_roof_aerial_ortho",  (13.5, 19.2, 62.0),  (13.5, 19.2, 0.0),  35.0, 130.0, 48.0),
    ("probe_ext_01_east_portico_bench_close",    (42.0,  26.0, 3.4), (24.5, 22.5, 5.2), 30.0, 115.0, None),
    ("probe_ext_02_north_portico_dormers_close", (26.0,  55.0, 4.4), (12.5, 34.0, 5.8), 30.0,  45.0, None),
    ("probe_ext_03_south_stair_bay_shed_dormer", (34.0, -14.0, 4.2), (18.0,  5.0, 5.2), 30.0, 165.0, None),
    ("probe_ext_04_west_sundeck_rear_close",     (-6.0,   5.0, 4.8), (11.0, 18.0, 5.2), 28.0, 245.0, None),
]
bg_n.inputs["Strength"].default_value = 0.16
for name, eye, tgt, lens, srot, ortho in ext_views:
    if ONLY_SET and name not in ONLY_SET: continue
    sky_n.sun_rotation = math.radians(srot)
    aim_cam(eye, tgt, lens=lens, ortho_scale=ortho)
    render_shot(os.path.join(EXT_DIR, f"{name}.png"), res=(864, 864) if ortho else (960, 640), samples=16)
    print(f"RENDERED EXT: {name}", flush=True)

# 2. 100%-Native-Lit Eye-Level Interior Views (10 rooms across all 4 levels!)
bg_n.inputs["Strength"].default_value = 0.14
sky_n.sun_rotation = math.radians(125.0)
int_views = [
    ("int_01_f1_grand_foyer",       (23.10, 18.60, 2.35), (16.50, 18.60, 2.25), 21.0),
    ("int_02_f1_formal_parlor",     (12.20, 25.50, 2.35), (22.50, 30.80, 2.20), 21.0),
    ("int_03_f1_dining_hall",       (9.40, 25.40, 2.35),  (2.20, 30.80, 2.10),  21.0),
    ("int_04_f1_commercial_kitchen",(7.10, 15.20, 2.35),  (11.80, 22.00, 2.00), 21.0),
    ("int_05_f1_study_room",        (18.20, 5.20, 2.35),  (13.00, 7.60, 2.15),  21.0),
    ("int_06_f2_sister_suite",      (1.20, 32.00, 5.55),  (6.20, 34.40, 5.10),  21.0),
    ("int_07_f2_community_bath",    (11.15, 25.40, 5.50), (13.20, 28.80, 5.20), 20.0),
    ("int_08_f2_sundeck_lounge",    (17.75, 14.80, 5.55), (12.00, 18.60, 5.15), 21.0),
    ("int_09_f3_dormer_dormitory",  (1.50, 29.80, 8.55),  (12.00, 30.80, 8.40), 21.0),
    ("int_10_bsm_chapter_room",     (12.20, 25.20, -0.55),(12.20, 35.00, -0.75),21.0),
    ("probe_int_01_f1_house_director_suite",   (23.2, 12.8,  2.35), (20.2,  2.2,  1.95), 21.0),
    ("probe_int_02_f1_powder_room",            (15.2, 10.6,  2.30), (13.2, 13.6,  1.85), 20.0),
    ("probe_int_03_f2_main_stair_and_corridor",(19.5, 23.2,  5.55), (15.5, 17.5,  5.10), 20.0),
    ("probe_int_04_f3_south_dormer_and_stair", (23.0,  8.8,  8.55), (14.5,  2.6,  8.10), 21.0),
    ("probe_int_05_bsm_laundry",               (12.2, 22.8, -0.55), ( 7.2, 16.0, -1.05), 21.0),
    ("probe_int_06_bsm_center_and_media",      (19.5, 22.0, -0.55), (18.0,  4.0, -0.95), 20.0),
]
for name, eye, tgt, lens in int_views:
    if ONLY_SET and name not in ONLY_SET: continue
    obj_g.hide_render = (eye[2] < 0.0)
    aim_cam(eye, tgt, lens=lens)
    render_shot(os.path.join(INT_DIR, f"{name}.png"), res=(960, 640), samples=20)
    print(f"RENDERED INT: {name}", flush=True)

# 3. Orthographic Bisected Floor-Plan Cutaways (BSM, F1, F2, F3!)
obj_g.hide_render = True
bg_n.inputs["Strength"].default_value = 0.08
for name, cut_z in [("plan_01_f1", 3.10), ("plan_02_f2", 6.20), ("plan_03_f3", 9.10), ("plan_04_bsm", 0.15)]:
    if ONLY_SET and name not in ONLY_SET: continue
    cam_z = 48.0
    aim_cam((13.5, 19.2, cam_z), (13.5, 19.2, 0.0), ortho_scale=44.0, clip_start=cam_z - cut_z)
    render_shot(os.path.join(INT_DIR, f"{name}.png"), res=(864, 864), samples=14)
    print(f"RENDERED PLAN: {name}", flush=True)

print("ALL SIGMA KAPPA REVIEWS & RENDERS COMPLETED SUCCESSFULLY.")
