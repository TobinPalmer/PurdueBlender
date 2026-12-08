"""
Reopen Audit (strict SAT coplanar @ area >= 0.01 m2) + Neutral-Daylight Exterior
& 100%-Native Interior Review Renderer for Chi Omega (massing_chi_omega_a9eb08d).
"""
from __future__ import annotations
import bpy
import bmesh
import math
import os
import sys
import json
import hashlib
from collections import defaultdict
from mathutils import Vector

ASSET_ID = "massing_chi_omega_a9eb08d"
BLEND_PATH = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")
COLL_NAME = f"Asset_{ASSET_ID}"
SCENE_NAME = f"Building_{ASSET_ID}"

OX = -336.039915
OY = 113.894891
THETA = math.radians(-0.135665)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

def uv_to_world(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))

# Parse CLI args: --rev revision_r01 [--audit-only] [--skip-audit] [--only name1,name2]
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
REV = "revision_r01"
AUDIT_ONLY = False
SKIP_AUDIT = False
ONLY_SET = None
for i, a in enumerate(argv):
    if a == "--rev" and i + 1 < len(argv):
        REV = argv[i + 1]
    elif a == "--audit-only":
        AUDIT_ONLY = True
    elif a == "--skip-audit":
        SKIP_AUDIT = True
    elif a == "--only" and i + 1 < len(argv):
        ONLY_SET = set(argv[i + 1].split(","))

OUT_DIR = os.path.join("audit", ASSET_ID, "second_pass", REV)
EXT_DIR = os.path.join(OUT_DIR, "renders")
INT_DIR = os.path.join(OUT_DIR, "renders_interior")
os.makedirs(EXT_DIR, exist_ok=True)
os.makedirs(INT_DIR, exist_ok=True)

# ------------------------------------------------------------------------------
# 1. STRICT TRUE-2D DIFFERENT-MATERIAL SAT COPLANAR DETECTOR (area >= 0.01 m2)
# ------------------------------------------------------------------------------
def clip_poly_2d(poly, edge_p0, edge_p1):
    if not poly:
        return []
    ex, ey = edge_p1[0] - edge_p0[0], edge_p1[1] - edge_p0[1]
    def inside(p):
        return ex * (p[1] - edge_p0[1]) - ey * (p[0] - edge_p0[0]) >= -1e-9
    def intersect(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        den = ex * dy - ey * dx
        if abs(den) < 1e-12:
            return a
        t = ((a[0] - edge_p0[0]) * ey - (a[1] - edge_p0[1]) * ex) / den
        return (a[0] + t * dx, a[1] + t * dy)
    out = []
    prev = poly[-1]
    prev_in = inside(prev)
    for cur in poly:
        cur_in = inside(cur)
        if cur_in:
            if not prev_in:
                out.append(intersect(prev, cur))
            out.append(cur)
        elif prev_in:
            out.append(intersect(prev, cur))
        prev, prev_in = cur, cur_in
    return out

def poly_area_2d(poly):
    if len(poly) < 3:
        return 0.0
    s = 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        s += x0 * y1 - x1 * y0
    return abs(s) * 0.5

def ensure_ccw(poly):
    s = sum(poly[i][0]*poly[(i+1)%len(poly)][1] - poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly)))
    return list(reversed(poly)) if s < 0 else poly

def check_sat_coplanar(objs, area_thresh=0.005, plane_tol=0.0045):
    """Find all true-2D different-material same-facing coplanar face overlaps with area >= area_thresh."""
    buckets = defaultdict(list)
    for obj in objs:
        if obj.type != "MESH":
            continue
        mw = obj.matrix_world
        me = obj.data
        mats = [m.name if m else "NONE" for m in me.materials]
        for poly in me.polygons:
            if poly.area < area_thresh:
                continue
            pts = [mw @ me.vertices[vi].co for vi in poly.vertices]
            n = (mw.to_3x3() @ poly.normal).normalized()
            d = n.dot(pts[0])
            # Quantize normal + plane offset into coarse bucket keys
            nk = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
            dk = round(d / 0.005)
            mn = mats[poly.material_index] if poly.material_index < len(mats) else "NONE"
            # Compute 3D AABB for fast reject
            xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
            aabb = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
            item = (obj.name, mn, n, d, pts, aabb)
            for off in (-1, 0, 1):
                buckets[(nk, dk + off)].append(item)

    overlaps = []
    seen_pairs = set()
    for items in buckets.values():
        m = len(items)
        if m < 2:
            continue
        for i in range(m):
            o1, m1, n1, d1, pts1, b1 = items[i]
            for j in range(i + 1, m):
                o2, m2, n2, d2, pts2, b2 = items[j]
                if m1 == m2:
                    continue
                if n1.dot(n2) < 0.999:
                    continue
                if abs(d1 - d2) > plane_tol:
                    continue
                if (b1[1] < b2[0] + 1e-4 or b2[1] < b1[0] + 1e-4 or
                    b1[3] < b2[2] + 1e-4 or b2[3] < b1[2] + 1e-4 or
                    b1[5] < b2[4] + 1e-4 or b2[5] < b1[4] + 1e-4):
                    continue
                pid = (id(pts1), id(pts2)) if id(pts1) < id(pts2) else (id(pts2), id(pts1))
                if pid in seen_pairs:
                    continue
                seen_pairs.add(pid)
                # Project onto plane orthonormal basis
                up = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
                t1 = n1.cross(up).normalized()
                t2 = n1.cross(t1).normalized()
                p1_2d = ensure_ccw([(p.dot(t1), p.dot(t2)) for p in pts1])
                p2_2d = ensure_ccw([(p.dot(t1), p.dot(t2)) for p in pts2])
                clipped = p1_2d
                for k in range(len(p2_2d)):
                    clipped = clip_poly_2d(clipped, p2_2d[k], p2_2d[(k + 1) % len(p2_2d)])
                    if not clipped:
                        break
                area = poly_area_2d(clipped)
                if area >= area_thresh:
                    c3 = sum(pts1, Vector()) / len(pts1)
                    rx, ry = c3.x - OX, c3.y - OY
                    lu = rx * COS_T + ry * SIN_T
                    lv = -rx * SIN_T + ry * COS_T
                    overlaps.append({
                        "area_m2": round(area, 4),
                        "mat1": m1, "mat2": m2,
                        "obj1": o1, "obj2": o2,
                        "uvz": [round(lu, 3), round(lv, 3), round(c3.z, 3)],
                        "normal": [round(n1.x, 2), round(n1.y, 2), round(n1.z, 2)],
                    })
    overlaps.sort(key=lambda x: -x["area_m2"])
    return overlaps

def check_blocked_glazing(mesh_objs):
    """Exact @verifier-3 glazing obstruction raycast check (both sides of every glass face > 0.12 m2)."""
    from mathutils.bvhtree import BVHTree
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
                if ("glass" in mname.lower() or "glaz" in mname.lower()) and "mirror" not in mname.lower() and f.calc_area() > 0.12 and abs(f.normal.z) < 0.35:
                    glass_polys.append((o.name, f.index, f.calc_center_median().copy(), f.normal.copy(), f.calc_area(), mname))
        if "furn" not in o.name.lower() and "light" not in o.name.lower():
            del_f = [f for f in bm_t.faces if any(k in (mats[f.material_index] if f.material_index < len(mats) else "").lower() for k in ("glass", "glaz", "mirror"))]
            if del_f:
                bmesh.ops.delete(bm_t, geom=del_f, context="FACES")
            me_t = bpy.data.meshes.new("_tmp_co_gl")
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
                lu = rx * COS_T + ry * SIN_T
                lv = -rx * SIN_T + ry * COS_T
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

# World bounds
bmin = [1e9, 1e9, 1e9]
bmax = [-1e9, -1e9, -1e9]
for o in meshes:
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        for k in range(3):
            bmin[k] = min(bmin[k], w[k])
            bmax[k] = max(bmax[k], w[k])

if not SKIP_AUDIT:
    sat_overlaps = check_sat_coplanar(meshes, area_thresh=0.005, plane_tol=0.0045)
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
        "packed_images": [img.name for img in bpy.data.images if img.packed_file is not None],
        "unpacked_images": unpacked_imgs,
        "external_libraries": ext_libs,
        "bounds_world_m": {"min": [round(x, 4) for x in bmin], "max": [round(x, 4) for x in bmax]},
        "sat_coplanar_count_ge_0_01": len(sat_overlaps),
        "sat_overlaps": sat_overlaps,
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
# 3. CYCLES RENDER SETUP (NEUTRAL PHYSICAL DAYLIGHT FOR EXT + 100% NATIVE FOR INT)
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
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.0

# Neutral green/concrete site apron ONLY for render preview (never saved back to .blend!)
bm_g = bmesh.new()
c_g = uv_to_world(12.5, 14.0, -0.02)
bmesh.ops.create_grid(bm_g, x_segments=1, y_segments=1, size=90.0)
for v in bm_g.verts:
    v.co += c_g
m_g = bpy.data.meshes.new("_RenderGround")
bm_g.to_mesh(m_g); bm_g.free()
mat_g = bpy.data.materials.new("_RenderGroundMat")
mat_g.use_nodes = True
mat_g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.20, 0.11, 1.0)
mat_g.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
m_g.materials.append(mat_g)
obj_g = bpy.data.objects.new("_RenderGround", m_g)
scene.collection.objects.link(obj_g)

# World with Multiple-Scattering Physical Sky (@verifier-3 exact calibration: bg=0.16, AgX exp=0.0)
world = bpy.data.worlds.new("_ReviewWorld")
scene.world = world
world.use_nodes = True
nt = world.node_tree
nt.nodes.clear()
out_n = nt.nodes.new("ShaderNodeOutputWorld")
bg_n = nt.nodes.new("ShaderNodeBackground")
sky_n = nt.nodes.new("ShaderNodeTexSky")
sky_n.sky_type = "MULTIPLE_SCATTERING"
sky_n.sun_elevation = math.radians(38.0)
sky_n.sun_rotation = math.radians(225.0)
sky_n.air_density = 1.2
bg_n.inputs["Strength"].default_value = 0.16
nt.links.new(sky_n.outputs["Color"], bg_n.inputs["Color"])
nt.links.new(bg_n.outputs["Background"], out_n.inputs["Surface"])

cam_data = bpy.data.cameras.new("_ReviewCam")
cam_obj = bpy.data.objects.new("_ReviewCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

def aim_cam(eye_uvz, tgt_uvz, lens=28.0, ortho_scale=None, clip_start=0.1):
    e = uv_to_world(*eye_uvz)
    t = uv_to_world(*tgt_uvz)
    cam_obj.location = e
    direction = t - e
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_data.clip_start = clip_start
    cam_data.clip_end = 500.0
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"
        cam_data.lens = lens

def render_view(out_path, res=(1152, 768), samples=48):
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.cycles.samples = samples
    scene.render.filepath = os.path.abspath(out_path)
    bpy.ops.render.render(write_still=True)

# ------------------------------------------------------------------------------
# 4. EXTERIOR VIEWS (8 views under calibrated neutral physical daylight)
# ------------------------------------------------------------------------------
ext_views = [
    ("ext_01_west_front",         (-22.0, 11.4, 3.2),   (6.0, 11.4, 5.8),   32.0, 245.0, None),
    ("ext_02_west_portico_close", (-11.0, 7.5, 2.4),    (1.0, 11.4, 4.6),   36.0, 245.0, None),
    ("ext_03_sw_oblique",         (-19.0, -14.0, 4.0),  (9.0, 9.0, 5.5),    30.0, 230.0, None),
    ("ext_04_south_5th_st",       (12.4, -22.5, 3.2),   (12.4, 4.0, 5.4),   30.0, 210.0, None),
    ("ext_05_se_east_oblique",    (44.0, -13.0, 4.2),   (17.0, 12.0, 5.2),  30.0, 155.0, None),
    ("ext_06_ne_north_oblique",   (45.0, 44.0, 6.0),    (16.0, 18.0, 5.2),  32.0, 40.0,  None),
    ("ext_07_nw_terrace_oblique", (-17.5, 38.0, 4.8),   (8.0, 18.5, 5.0),   30.0, 310.0, None),
    ("ext_08_roof_aerial_ortho",  (12.2, 15.0, 55.0),   (12.2, 15.0, 0.0),  35.0, 225.0, 42.0),
]
bg_n.inputs["Strength"].default_value = 0.16
for name, eye, tgt, lens, sun_rot, ortho in ext_views:
    if ONLY_SET and name not in ONLY_SET:
        continue
    sky_n.sun_rotation = math.radians(sun_rot)
    aim_cam(eye, tgt, lens=lens, ortho_scale=ortho)
    render_view(os.path.join(EXT_DIR, f"{name}.png"), res=(960, 640), samples=16)
    print(f"RENDERED EXT: {name}", flush=True)

# ------------------------------------------------------------------------------
# 5. INTERIOR EYE-LEVEL VIEWS (11 views, 100% NATIVE ARCHITECTURAL ILLUMINATION)
# ------------------------------------------------------------------------------
# Mild daylight outside windows + 100% native interior fixtures inside
bg_n.inputs["Strength"].default_value = 0.14
sky_n.sun_rotation = math.radians(225.0)
int_views = [
    ("int_01_f1_grand_foyer",        (1.65, 10.60, 1.85), (9.80, 12.20, 2.25), 22.0),
    ("int_02_f1_formal_parlor",      (1.10, 5.20, 1.85),  (8.40, 5.60, 1.80),  20.0),
    ("int_03_f1_library_sunroom",    (2.10, 15.60, 1.80), (8.20, 26.20, 1.80), 21.0),
    ("int_04_f1_dining_hall",        (14.10, 1.50, 1.85), (22.00, 6.40, 1.75), 21.0),
    ("int_05_f1_commercial_kitchen", (22.60, 18.60, 1.85),(13.80, 23.40, 1.65),20.0),
    ("int_06_f2_chapter_lounge",     (1.60, 1.60, 5.75),  (10.50, 5.80, 5.60), 21.0),
    ("int_07_f2_stair_gallery",      (2.40, 10.60, 5.75), (10.40, 13.80, 5.75),21.0),
    ("int_08_f2_bedroom_suite",      (19.20, 0.95, 5.70), (23.20, 4.10, 5.45), 21.0),
    ("int_09_f2_community_bath",     (15.20, 18.90, 5.70),(15.00, 25.80, 5.55),20.0),
    ("int_10_f3_palladian_suite",    (8.40, 7.60, 9.05),  (8.40, 0.50, 9.05),  21.0),
    ("int_11_f3_dormer_suite",       (13.20, 5.10, 8.95), (21.50, 3.30, 8.85), 21.0),
    ("int_12_f3_west_lounge",        (8.50, 10.80, 9.05), (2.20, 17.50, 8.85), 20.0),
    ("int_13_f3_archives",           (16.80, 10.20, 8.85),(13.40, 15.80, 8.60),21.0),
    ("int_14_f3_community_bath",     (15.20, 18.90, 8.85),(15.00, 25.80, 8.65),20.0),
]
for name, eye, tgt, lens in int_views:
    if ONLY_SET and name not in ONLY_SET:
        continue
    aim_cam(eye, tgt, lens=lens)
    render_view(os.path.join(INT_DIR, f"{name}.png"), res=(960, 640), samples=24)
    print(f"RENDERED INT: {name}", flush=True)

# ------------------------------------------------------------------------------
# 6. ORTHOGRAPHIC CUTAWAY FLOOR PLANS (F1, F2, F3 via camera clip_start!)
# ------------------------------------------------------------------------------
obj_g.hide_render = True
bg_n.inputs["Strength"].default_value = 0.08
plans = [
    ("plan_01_first",  3.25),
    ("plan_02_second", 6.60),
    ("plan_03_third",  9.20),
]
for name, cut_z in plans:
    if ONLY_SET and name not in ONLY_SET:
        continue
    cam_z = 38.0
    aim_cam((12.2, 15.0, cam_z), (12.2, 15.0, 0.0), ortho_scale=33.0, clip_start=cam_z - cut_z)
    render_view(os.path.join(INT_DIR, f"{name}.png"), res=(864, 864), samples=16)
    print(f"RENDERED PLAN: {name}", flush=True)

print("ALL REVIEWS & RENDERS COMPLETED SUCCESSFULLY.")
