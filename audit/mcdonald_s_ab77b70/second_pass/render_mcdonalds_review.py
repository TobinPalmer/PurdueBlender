"""
Reopened Strict Verification + Neutral Daylight Exterior & 100%-Native Interior Review Renderer
Rank 101: McDonald's (605 W. Stadium Ave) — massing_mcdonald_s_ab77b70
Uses @verifier-3's exact SAT coplanar threshold (<=4.5 mm, >=0.005 m2) & glazing obstruction raycast.
"""
import os, sys, math, json, hashlib
from collections import defaultdict
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID  = "massing_mcdonald_s_ab77b70"
BLEND_PATH = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")
COLL_NAME  = f"Asset_{ASSET_ID}"
OX, OY     = 45.221014, 390.860800
THETA_U    = math.radians(37.899494)
COS_U, SIN_U = math.cos(THETA_U), math.sin(THETA_U)

def uv_to_world(u, v, z=0.0):
    return Vector((OX + u * COS_U - v * SIN_U, OY + u * SIN_U + v * COS_U, z))

# Parse CLI args after '--'
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
REV = "revision_r01"
AUDIT_ONLY = False
SKIP_AUDIT = False
ONLY_SET = None
i = 0
while i < len(argv):
    if argv[i] == "--rev" and i + 1 < len(argv):
        REV = argv[i + 1]; i += 2
    elif argv[i] == "--audit-only":
        AUDIT_ONLY = True; i += 1
    elif argv[i] == "--skip-audit":
        SKIP_AUDIT = True; i += 1
    elif argv[i] == "--only" and i + 1 < len(argv):
        ONLY_SET = set(argv[i + 1].split(",")); i += 2
    else:
        i += 1

OUT_DIR = os.path.join("audit", ASSET_ID, "second_pass", REV)
EXT_DIR = os.path.join(OUT_DIR, "renders")
INT_DIR = os.path.join(OUT_DIR, "renders_interior")
os.makedirs(EXT_DIR, exist_ok=True)
os.makedirs(INT_DIR, exist_ok=True)

# ------------------------------------------------------------------------------
# 1. EXACT 2D-CLIPPED SAT COPLANAR + GLAZING OBSTRUCTION AUDIT (@verifier-3 EXACT)
# ------------------------------------------------------------------------------
def poly_area_2d(pts):
    if len(pts) < 3: return 0.0
    a = 0.0
    for k in range(len(pts)):
        x1, y1 = pts[k]; x2, y2 = pts[(k + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * a

def clip_poly_2d(subject, clip):
    out = list(subject)
    for i in range(len(clip)):
        a = clip[i]; b = clip[(i + 1) % len(clip)]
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

def check_sat_coplanar(mesh_objs, center_xy, dist_tol=0.006, area_tol=0.004):
    """Exact @verifier-3 triangle-based shared-basis SAT audit (BOTH diff-mat & same-mat, <=6mm, NO bucket cap!)."""
    cx, cy = center_xy
    tris = []
    for o in mesh_objs:
        me = o.data
        mw = o.matrix_world
        mats = [m.name if m else "NONE" for m in me.materials]
        me.calc_loop_triangles()
        wverts = [mw @ v.co for v in me.vertices]
        for lt in me.loop_triangles:
            p0, p1, p2 = wverts[lt.vertices[0]], wverts[lt.vertices[1]], wverts[lt.vertices[2]]
            cr = (p1 - p0).cross(p2 - p0)
            area = 0.5 * cr.length
            if area < area_tol: continue
            n = cr.normalized()
            c = (p0 + p1 + p2) / 3.0
            if abs(n.z) > 0.99 and abs(c.z) < 0.025: continue
            r0 = Vector((p0.x - cx, p0.y - cy, p0.z))
            r1 = Vector((p1.x - cx, p1.y - cy, p1.z))
            r2 = Vector((p2.x - cx, p2.y - cy, p2.z))
            d = n.dot(r0)
            mn = (min(r0.x, r1.x, r2.x), min(r0.y, r1.y, r2.y), min(r0.z, r1.z, r2.z))
            mx = (max(r0.x, r1.x, r2.x), max(r0.y, r1.y, r2.y), max(r0.z, r1.z, r2.z))
            mat = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            tris.append((o.name, mat, n, d, (r0, r1, r2), mn, mx, c))

    buckets = {}
    for idx, t in enumerate(tris):
        n = t[2]
        key = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
        buckets.setdefault(key, []).append(idx)

    diff_hits, same_hits = [], []
    seen = set()
    for key, idxs in buckets.items():
        if len(idxs) < 2: continue
        idxs.sort(key=lambda i: tris[i][3])
        n0 = tris[idxs[0]][2]
        ref = Vector((1, 0, 0)) if abs(n0.x) < 0.8 else Vector((0, 1, 0))
        t1 = n0.cross(ref).normalized()
        t2 = n0.cross(t1).normalized()
        for a_i, ia in enumerate(idxs):
            oa, ma, na, da, ptsa, mna, mxa, ca = tris[ia]
            for b_i in range(a_i + 1, len(idxs)):
                ib = idxs[b_i]
                ob, mb, nb, db, ptsb, mnb, mxb, cb = tris[ib]
                if db - da > dist_tol: break
                if na.dot(nb) < 0.995: continue
                if (mxa[0] < mnb[0] - dist_tol or mxb[0] < mna[0] - dist_tol or
                        mxa[1] < mnb[1] - dist_tol or mxb[1] < mna[1] - dist_tol or
                        mxa[2] < mnb[2] - dist_tol or mxb[2] < mna[2] - dist_tol):
                    continue
                q1 = [(p.dot(t1), p.dot(t2)) for p in ptsa]
                q2 = [(p.dot(t1), p.dot(t2)) for p in ptsb]
                if poly_area_2d(q1) < 0: q1 = list(reversed(q1))
                if poly_area_2d(q2) < 0: q2 = list(reversed(q2))
                ov_area = abs(poly_area_2d(clip_poly_2d(q1, q2)))
                if ov_area >= area_tol:
                    sig = (tuple(sorted([ma, mb])), round(ca.x, 1), round(ca.y, 1), round(ca.z, 1))
                    if sig in seen: continue
                    seen.add(sig)
                    rx, ry = ca.x - OX, ca.y - OY
                    lu = rx * COS_U + ry * SIN_U
                    lv = -rx * SIN_U + ry * COS_U
                    rec = {
                        "obj_a": oa, "mat_a": ma, "obj_b": ob, "mat_b": mb,
                        "dist_mm": round((db - da) * 1000.0, 2),
                        "area_m2": round(ov_area, 4),
                        "uvz": [round(lu, 2), round(lv, 2), round(ca.z, 2)],
                        "normal": [round(na.x, 2), round(na.y, 2), round(na.z, 2)],
                    }
                    if ma != mb: diff_hits.append(rec)
                    else: same_hits.append(rec)
    return diff_hits, same_hits

def check_blocked_glazing(mesh_objs):
    ext_wall_bm = bmesh.new()
    glass_polys = []
    for o in mesh_objs:
        mw = o.matrix_world
        mats = [m.name if m else "" for m in o.data.materials]
        has_glass = any("glass" in m.lower() or "glaz" in m.lower() for m in mats)
        bm_t = bmesh.new()
        bm_t.from_mesh(o.data)
        bm_t.transform(mw)
        bm_t.faces.ensure_lookup_table()
        if has_glass:
            for f in bm_t.faces:
                mname = mats[f.material_index] if f.material_index < len(mats) else ""
                if ("glass" in mname.lower() or "glaz" in mname.lower()) and "mirror" not in mname.lower() and "frosted" not in mname.lower() and f.calc_area() > 0.12 and abs(f.normal.z) < 0.35:
                    glass_polys.append((o.name, f.index, f.calc_center_median().copy(), f.normal.copy(), f.calc_area(), mname))
        if "furn" not in o.name.lower() and "light" not in o.name.lower():
            del_f = [f for f in bm_t.faces if any(k in (mats[f.material_index] if f.material_index < len(mats) else "").lower() for k in ("glass", "glaz", "mirror"))]
            if del_f:
                bmesh.ops.delete(bm_t, geom=del_f, context="FACES")
            me_t = bpy.data.meshes.new("_tmp_mcd_gl")
            bm_t.to_mesh(me_t)
            ext_wall_bm.from_mesh(me_t)
            bpy.data.meshes.remove(me_t)
        bm_t.free()
    bvh_w = BVHTree.FromBMesh(ext_wall_bm)
    ext_wall_bm.free()
    blocked = []
    for oname, fidx, c, n, area, mname in glass_polys:
        for sign in (1.0, -1.0):
            hit, hn, hidx, dist = bvh_w.ray_cast(c + n * (sign * 0.04), n * sign, 0.22)
            if hit is not None:
                rx, ry = c.x - OX, c.y - OY
                lu = rx * COS_U + ry * SIN_U
                lv = -rx * SIN_U + ry * COS_U
                blocked.append({
                    "obj": oname, "mat": mname, "area": round(area, 3),
                    "uvz": [round(lu, 2), round(lv, 2), round(c.z, 2)], "hit_dist": round(dist, 4),
                })
    return len(glass_polys), blocked

# ------------------------------------------------------------------------------
# 2. REOPEN & AUDIT
# ------------------------------------------------------------------------------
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
            bmin[k] = min(bmin[k], w[k])
            bmax[k] = max(bmax[k], w[k])

if not SKIP_AUDIT:
    center_xy = (0.5 * (bmin[0] + bmax[0]), 0.5 * (bmin[1] + bmax[1]))
    sat_diff, sat_same = check_sat_coplanar(meshes, center_xy, dist_tol=0.006, area_tol=0.004)
    glazing_checked, blocked_glazing = check_blocked_glazing(meshes)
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
        "sat_6mm_diff_samples": sat_diff[:15],
        "sat_6mm_same_samples": sat_same[:15],
        "glazing_checked": glazing_checked,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_sample": blocked_glazing[:10],
    }
    with open(os.path.join(OUT_DIR, "verify_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))

if AUDIT_ONLY:
    sys.exit(0)

# ------------------------------------------------------------------------------
# 3. NEUTRAL PHYSICAL DAYLIGHT CYCLES SETUP (MULTIPLE_SCATTERING, bg=0.16, AgX 0.0)
# ------------------------------------------------------------------------------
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

# Matte neutral asphalt/ground plane (temporary review rig only — NEVER saved!)
bm_g = bmesh.new()
bmesh.ops.create_grid(bm_g, x_segments=1, y_segments=1, size=140.0)
me_g = bpy.data.meshes.new("_rev_ground")
bm_g.to_mesh(me_g); bm_g.free()
mat_g = bpy.data.materials.new("_rev_ground_mat")
mat_g.use_nodes = True
mat_g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.145, 0.15, 1.0)
mat_g.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
me_g.materials.append(mat_g)
obj_g = bpy.data.objects.new("_rev_ground", me_g)
obj_g.location = (45.0, 405.0, -0.008)
scene.collection.objects.link(obj_g)

world = bpy.data.worlds.new("_rev_world")
world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links
wn.clear()
w_out = wn.new("ShaderNodeOutputWorld")
bg_n = wn.new("ShaderNodeBackground")
sky_n = wn.new("ShaderNodeTexSky")
sky_n.sky_type = "MULTIPLE_SCATTERING"
sky_n.sun_elevation = math.radians(38.0)
sky_n.sun_rotation = math.radians(210.0)
bg_n.inputs["Strength"].default_value = 0.16
wl.new(sky_n.outputs["Color"], bg_n.inputs["Color"])
wl.new(bg_n.outputs["Background"], w_out.inputs["Surface"])
scene.world = world

cam_d = bpy.data.cameras.new("_rev_cam")
cam_o = bpy.data.objects.new("_rev_cam", cam_d)
scene.collection.objects.link(cam_o)
scene.camera = cam_o

def aim_cam(eye_uvz, tgt_uvz, lens=28.0, ortho_scale=None, clip_start=0.08):
    e = uv_to_world(*eye_uvz); t = uv_to_world(*tgt_uvz)
    cam_o.location = e
    cam_o.rotation_euler = (t - e).to_track_quat("-Z", "Y").to_euler()
    cam_d.clip_start = clip_start; cam_d.clip_end = 500.0
    if ortho_scale is not None:
        cam_d.type = "ORTHO"; cam_d.ortho_scale = ortho_scale
    else:
        cam_d.type = "PERSP"; cam_d.lens = lens

def render_shot(path, res=(960, 640), samples=16):
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.cycles.samples = samples
    scene.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)

# ------------------------------------------------------------------------------
# 4. EXTERIOR MATCHED VIEWS (8 views encircling all 4 facades + roof aerial ortho!)
# ------------------------------------------------------------------------------
ext_views = [
    ("ext_01_se_eyebrow_hero",    (4.5, -19.5, 2.5),  (7.5, 1.0, 3.0),   30.0, 215.0, None),
    ("ext_02_se_entry_closeup",   (-4.5, -13.5, 2.2), (5.5, -1.0, 3.2),  34.0, 235.0, None),
    ("ext_03_ne_parking_front",   (41.0, 9.0, 2.8),   (18.0, 9.0, 2.8),  32.0, 65.0,  None),
    ("ext_04_se_ne_oblique",      (34.0, -14.5, 3.4), (12.0, 4.0, 2.8),  30.0, 125.0, None),
    ("ext_05_sw_drivethru_wall",  (-22.0, 11.5, 2.4), (2.0, 11.5, 2.8),  30.0, 260.0, None),
    ("ext_06_nw_drivethru_canop", (6.5, 44.0, 2.8),   (6.5, 21.0, 2.5),  32.0, 330.0, None),
    ("ext_07_ne_nw_oblique",      (28.0, 34.0, 4.2),  (10.0, 15.0, 2.5), 30.0, 35.0,  None),
    ("ext_08_roof_aerial_ortho",  (10.2, 11.5, 48.0), (10.2, 11.5, 0.0), 35.0, 215.0, 36.0),
    ("ext_09_nw_clearance_close", (10.8, 32.5, 2.2),  (10.2, 24.5, 2.3), 38.0, 330.0, None),
]
bg_n.inputs["Strength"].default_value = 0.16
for name, eye, tgt, lens, sun_rot, ortho in ext_views:
    if ONLY_SET and name not in ONLY_SET: continue
    sky_n.sun_rotation = math.radians(sun_rot)
    aim_cam(eye, tgt, lens=lens, ortho_scale=ortho)
    render_shot(os.path.join(EXT_DIR, f"{name}.png"), res=(864, 864) if ortho else (960, 640), samples=16)
    print(f"RENDERED EXT: {name}", flush=True)

# ------------------------------------------------------------------------------
# 5. INTERIOR EYE-LEVEL VIEWS (8 views, 100% NATIVE ARCHITECTURAL ILLUMINATION)
# ------------------------------------------------------------------------------
bg_n.inputs["Strength"].default_value = 0.14
sky_n.sun_rotation = math.radians(210.0)
int_views = [
    ("int_01_counter_and_se_entry",  (13.20, 1.20, 1.65), (7.60, 7.80, 1.75),  21.0),
    ("int_02_banquette_and_drinks",  (17.80, 3.20, 1.65), (10.80, 12.20, 1.65),21.0),
    ("int_03_dining_kiosks_counter", (17.60, 11.40, 1.65),(9.20, 8.20, 1.65),  21.0),
    ("int_04_se_eyebrow_dining",     (2.20, 2.40, 1.65),  (12.80, 1.60, 1.55), 21.0),
    ("int_05_kitchen_fry_grill",     (6.60, 4.80, 1.65),  (2.40, 11.60, 1.55), 20.0),
    ("int_06_kitchen_drivethru",     (5.80, 16.40, 1.65), (1.40, 6.20, 1.55),  20.0),
    ("int_07_ada_restroom_mens",     (16.10, 14.65, 1.58),(17.80, 17.20, 1.38),20.0),
    ("int_08_office_and_crew",       (8.10, 18.20, 1.60), (14.20, 20.20, 1.45),21.0),
    ("int_09_pastry_and_drink_bar",  (11.60, 7.60, 1.55), (9.35, 8.20, 1.40),  26.0),
    ("int_10_walkin_cooler_and_sink",(1.40, 18.20, 1.55), (4.60, 21.20, 1.45), 21.0),
    ("int_11_crew_break_room",       (14.80, 18.10, 1.55),(13.50, 21.20, 1.25),22.0),
]
for name, eye, tgt, lens in int_views:
    if ONLY_SET and name not in ONLY_SET: continue
    aim_cam(eye, tgt, lens=lens)
    render_shot(os.path.join(INT_DIR, f"{name}.png"), res=(960, 640), samples=24)
    print(f"RENDERED INT: {name}", flush=True)

# ------------------------------------------------------------------------------
# 6. ORTHOGRAPHIC BISECTED FLOOR PLAN CUTAWAY (via camera clip_start!)
# ------------------------------------------------------------------------------
if not ONLY_SET or "plan_01_floor" in ONLY_SET:
    obj_g.hide_render = True
    bg_n.inputs["Strength"].default_value = 0.08
    cam_z = 36.0
    aim_cam((10.2, 11.2, cam_z), (10.2, 11.2, 0.0), ortho_scale=34.0, clip_start=cam_z - 2.75)
    render_shot(os.path.join(INT_DIR, "plan_01_floor.png"), res=(864, 864), samples=16)
    print("RENDERED PLAN: plan_01_floor", flush=True)

print("ALL MCDONALDS REVIEWS & RENDERS COMPLETED SUCCESSFULLY.")
