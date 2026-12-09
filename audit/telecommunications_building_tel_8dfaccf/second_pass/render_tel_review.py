"""
Independent-style self-audit, geometry/coplanar verification & full exterior+interior
Cycles render script for TEL (massing_telecommunications_building_tel_8dfaccf).
Reopens the EXACT saved modular/buildings/massing_telecommunications_building_tel_8dfaccf.blend.
Uses 100% relative paths (Windows Blender binary).
"""
import bpy
import bmesh
import json
import math
import hashlib
import sys
from pathlib import Path
from mathutils import Vector

BID = "massing_telecommunications_building_tel_8dfaccf"
COLL_NAME = f"Asset_{BID}"
ASSET_PATH = Path(f"modular/buildings/{BID}.blend")
GIS_PATH = Path(f"audit/{BID}/sources/purdue_gis_fid199_tel.json")

# Parse revision tag & optional --only filter from CLI args after '--'
REV = "revision_r01"
ONLY_VIEWS = None
if "--" in sys.argv:
    extra = sys.argv[sys.argv.index("--") + 1:]
    if extra:
        REV = extra[0]
    if "--only" in extra:
        idx = extra.index("--only")
        ONLY_VIEWS = set(extra[idx + 1:])

OUT_DIR = Path(f"audit/{BID}/second_pass/{REV}")
RENDER_DIR = OUT_DIR / "renders"
RENDER_DIR.mkdir(parents=True, exist_ok=True)

# Compute exact SHA-256 of the saved asset on disk BEFORE opening
ASSET_SHA256 = hashlib.sha256(ASSET_PATH.read_bytes()).hexdigest()

# Reopen exact saved asset
bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
scene = bpy.context.scene

# Load GIS local coordinate transform so cameras target exact rooms cleanly
gis = json.loads(GIS_PATH.read_text(encoding="utf-8-sig"))["features"][0]
def lonlat_to_campus(lon, lat):
    return (
        (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)),
        (lat - 40.4274) * 111040.0,
    )
ring = [lonlat_to_campus(*p) for p in gis["geometry"]["rings"][0]]
if math.dist(ring[0], ring[-1]) < 1e-8:
    ring.pop()
OX, OY = ring[27]
dx = ring[28][0] - ring[27][0]
dy = ring[28][1] - ring[27][1]
theta = math.atan2(dy, dx) - math.pi / 2.0
CT, ST = math.cos(theta), math.sin(theta)
def W(lx, ly, z):
    return Vector((OX + lx * CT - ly * ST, OY + lx * ST + ly * CT, z))

# ---------------------------------------------------------------------------
# 1. Automated Asset Audit (Collection, Portability, Bounds, Coplanar Z-Fight)
# ---------------------------------------------------------------------------
coll = bpy.data.collections.get(COLL_NAME)
coll_objs = list(coll.objects) if coll else []
all_objs = list(bpy.data.objects)
stray_objs = [o.name for o in all_objs if o not in coll_objs]
lights_in_asset = [o.name for o in all_objs if o.type == "LIGHT"]
cams_in_asset = [o.name for o in all_objs if o.type == "CAMERA"]
external_imgs = [im.name for im in bpy.data.images if not im.packed_file and im.source == "FILE"]
external_libs = [lb.filepath for lb in bpy.data.libraries]

# World bounds
min_v = [1e9, 1e9, 1e9]
max_v = [-1e9, -1e9, -1e9]
total_verts = 0
total_faces = 0
for o in coll_objs:
    if o.type != "MESH":
        continue
    total_verts += len(o.data.vertices)
    total_faces += len(o.data.polygons)
    for c in o.bound_box:
        wc = o.matrix_world @ Vector(c)
        for i in range(3):
            min_v[i] = min(min_v[i], wc[i])
            max_v[i] = max(max_v[i], wc[i])

# Strict True-2D Polygon Coplanar Z-fighting Detector (exact Sutherland-Hodgman polygon intersection)
def poly_overlap_2d(p1, p2):
    def clip(subj, clip_p):
        out = subj
        for i in range(len(clip_p)):
            cp1 = clip_p[i]; cp2 = clip_p[(i + 1) % len(clip_p)]
            inp = out; out = []
            if not inp:
                break
            def inside(p):
                return (cp2[0] - cp1[0]) * (p[1] - cp1[1]) - (cp2[1] - cp1[1]) * (p[0] - cp1[0]) >= -1e-7
            def isect(a, b):
                dc = (cp1[0] - cp2[0], cp1[1] - cp2[1])
                dp = (a[0] - b[0], a[1] - b[1])
                n1 = cp1[0] * cp2[1] - cp1[1] * cp2[0]
                n2 = a[0] * b[1] - a[1] * b[0]
                den = dc[0] * dp[1] - dc[1] * dp[0]
                if abs(den) < 1e-12:
                    return a
                return ((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den)
            s = inp[-1]
            for e in inp:
                if inside(e):
                    if not inside(s):
                        out.append(isect(s, e))
                    out.append(e)
                elif inside(s):
                    out.append(isect(s, e))
                s = e
        return out
    def area(p):
        if len(p) < 3:
            return 0.0
        return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) * 0.5
    def ensure_ccw(p):
        s = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
        return p if s >= 0 else list(reversed(p))
    return area(clip(ensure_ccw(p1), ensure_ccw(p2)))

face_records = []
for o in coll_objs:
    if o.type != "MESH":
        continue
    mw = o.matrix_world
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.faces.ensure_lookup_table()
    for f in bm.faces:
        if f.calc_area() < 1e-4:
            continue
        pts = [mw @ v.co for v in f.verts]
        n = (mw.to_3x3() @ f.normal).normalized()
        sn = n.copy()
        if abs(sn.x) > 0.5:
            if sn.x < 0: sn = -sn
        elif abs(sn.y) > 0.5:
            if sn.y < 0: sn = -sn
        else:
            if sn.z < 0: sn = -sn
        d = sn.dot(pts[0])
        ax = max(range(3), key=lambda k: abs(sn[k]))
        a1, a2 = [k for k in range(3) if k != ax]
        p2d = [(p[a1], p[a2]) for p in pts]
        u0 = min(p[0] for p in p2d); u1 = max(p[0] for p in p2d)
        v0 = min(p[1] for p in p2d); v1 = max(p[1] for p in p2d)
        key = (round(sn.x, 2), round(sn.y, 2), round(sn.z, 2), round(d, 3))
        mname = o.data.materials[f.material_index].name if f.material_index < len(o.data.materials) else "?"
        face_records.append((key, o.name, mname, n, d, u0, u1, v0, v1, p2d))
    bm.free()

from collections import defaultdict
buckets = defaultdict(list)
for rec in face_records:
    buckets[rec[0]].append(rec)

coplanar_pairs = []
for key, recs in buckets.items():
    if len(recs) < 2:
        continue
    for i in range(len(recs)):
        _, o1, m1, n1, d1, u0a, u1a, v0a, v1a, p1 = recs[i]
        for j in range(i + 1, len(recs)):
            _, o2, m2, n2, d2, u0b, u1b, v0b, v1b, p2 = recs[j]
            if n1.dot(n2) < 0.99 or abs(d1 - d2) > 0.002:
                continue
            if min(u1a, u1b) - max(u0a, u0b) < 0.008 or min(v1a, v1b) - max(v0a, v0b) < 0.008:
                continue
            oa = poly_overlap_2d(p1, p2)
            if oa > 0.0005:
                coplanar_pairs.append({
                    "obj1": o1, "mat1": m1, "obj2": o2, "mat2": m2,
                    "overlap_m2": round(oa, 5), "plane": key,
                })

inspection = {
    "building_id": BID,
    "revision": REV,
    "asset_path": str(ASSET_PATH),
    "asset_sha256": ASSET_SHA256,
    "collection_exists": coll is not None,
    "object_count": len(coll_objs),
    "stray_objects": stray_objs,
    "lights_in_asset": len(lights_in_asset),
    "cameras_in_asset": len(cams_in_asset),
    "external_images": external_imgs,
    "external_libraries": external_libs,
    "materials_count": len(bpy.data.materials),
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(v, 4) for v in min_v],
    "bounds_max": [round(v, 4) for v in max_v],
    "size_m": [round(max_v[i] - min_v[i], 4) for i in range(3)],
    "true_coplanar_zfighting_pairs": len(coplanar_pairs),
    "diff_material_coplanar_pairs": sum(1 for p in coplanar_pairs if p["mat1"] != p["mat2"]),
    "non_ground_diff_material_coplanar_pairs": sum(1 for p in coplanar_pairs if p["mat1"] != p["mat2"] and abs(p["plane"][3]) > 0.005),
    "coplanar_samples": [p for p in coplanar_pairs if p["mat1"] != p["mat2"]][:20],
}
(OUT_DIR / "inspection.json").write_text(json.dumps(inspection, indent=2), encoding="utf-8")
print("INSPECTION:", json.dumps({k: v for k, v in inspection.items() if k != "coplanar_samples"}, indent=2))

# ---------------------------------------------------------------------------
# 2. Configure Neutral Physical Daylight Cycles Renderer (NO Fake Interior Lights!)
# ---------------------------------------------------------------------------
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 28
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.035
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 4
scene.cycles.transparent_max_bounces = 6
scene.render.resolution_x = 960
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.0

# Neutral physical daylight world (calibrated for Blender 5.3 MULTIPLE_SCATTERING sky)
world = bpy.data.worlds.new("TEL_Review_Sky")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()
w_out = wn.new("ShaderNodeOutputWorld")
w_bg = wn.new("ShaderNodeBackground")
w_sky = wn.new("ShaderNodeTexSky")
w_sky.sky_type = "MULTIPLE_SCATTERING"
w_sky.sun_disc = True
w_sky.sun_elevation = math.radians(38.0)
w_sky.sun_rotation = math.radians(135.0)
w_bg.inputs["Strength"].default_value = 0.16
wl.new(w_sky.outputs["Color"], w_bg.inputs["Color"])
wl.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

# Temporary render-only ground plane (NOT saved to asset!)
r_coll = bpy.data.collections.new("TEMP_RENDER_STAGE")
scene.collection.children.link(r_coll)
gm = bpy.data.meshes.new("GroundMesh")
gverts = [W(-25, -25, -0.02), W(65, -25, -0.02), W(65, 50, -0.02), W(-25, 50, -0.02)]
gm.from_pydata([tuple(v) for v in gverts], [], [(0, 1, 2, 3)])
gmat = bpy.data.materials.new("GroundMat")
gmat.use_nodes = True
gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.48, 0.49, 0.47, 1.0)
gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.88
gm.materials.append(gmat)
gobj = bpy.data.objects.new("GroundPlane", gm)
r_coll.objects.link(gobj)

cam_data = bpy.data.cameras.new("ReviewCam")
cam_obj = bpy.data.objects.new("ReviewCam", cam_data)
r_coll.objects.link(cam_obj)
scene.camera = cam_obj

def render_view(fname, loc_local, tgt_local, lens=32.0, ortho_scale=None, res=(864, 576), samples=18, sun_rot_deg=135.0, exposure=0.0):
    if ONLY_VIEWS is not None and fname not in ONLY_VIEWS:
        return
    w_sky.sun_rotation = math.radians(sun_rot_deg)
    scene.view_settings.exposure = exposure
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.cycles.samples = samples
    cam_obj.location = W(*loc_local)
    tgt = W(*tgt_local)
    cam_obj.rotation_euler = (tgt - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"
        cam_data.lens = lens
    cam_data.clip_start = 0.08
    cam_data.clip_end = 500.0
    out_p = Path.cwd() / RENDER_DIR / fname
    scene.render.filepath = str(out_p)
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", out_p)

# --- A. 8 EXTERIOR VIEWS (Matched to real Street View & Indiana Current Ortho!) ---
render_view("ext_01_east_entry_matched.png",    (52.0, 7.5, 2.2),   (30.5, 9.0, 4.4),   lens=34, sun_rot_deg=115)
render_view("ext_02_ne_corner_matched.png",     (48.0, 34.0, 2.8),  (24.0, 12.0, 4.5),  lens=32, sun_rot_deg=140)
render_view("ext_03_north_frontal_matched.png", (15.0, 39.0, 2.2),  (15.0, 18.0, 4.4),  lens=30, sun_rot_deg=165)
render_view("ext_04_nw_west_matched.png",       (-22.0, 30.0, 2.5), (5.0, 10.5, 4.5),   lens=30, sun_rot_deg=225)
render_view("ext_05_se_south_matched.png",      (46.0, -22.0, 2.5), (19.0, 3.0, 4.4),   lens=32, sun_rot_deg=65)
render_view("ext_06_sw_corner_oblique.png",     (-20.0, -18.0, 4.0),(10.0, 6.0, 4.4),   lens=30, sun_rot_deg=310)
render_view("ext_07_roof_aerial_matched.png",   (16.7, 9.1, 65.0),  (16.7, 9.1, 8.7),   ortho_scale=42.0, res=(780, 780), samples=18, sun_rot_deg=145)
render_view("ext_08_entry_stair_closeup.png",   (41.5, 13.8, 2.2),  (30.5, 13.2, 4.0),  lens=34, samples=22, sun_rot_deg=110)

# --- B. 9 INTERIOR VIEWS (100% Native Emissive + Fixture-Matched Invisible Area Lights at neutral exposure!) ---
render_view("int_01_east_lobby_reception.png",  (29.7, 11.4, 1.65), (26.6, 7.6, 1.35),  lens=24, samples=24, exposure=0.10)
render_view("int_02_ne_glass_stair_tower.png",  (30.5, 13.1, 1.60), (29.4, 16.5, 2.70), lens=22, samples=24, exposure=0.05)
render_view("int_03_l1_noc_operations.png",     (8.5, 17.2, 1.75),  (16.2, 11.5, 1.45), lens=24, samples=24, exposure=0.10)
render_view("int_04_l1_core_switch_vault.png",  (23.6, 6.2, 1.80),  (13.5, 4.2, 1.45),  lens=24, samples=24, exposure=0.10)
render_view("int_05_l1_nw_restroom.png",        (3.35, 12.2, 1.55), (1.90, 16.4, 1.15), lens=22, samples=24, exposure=0.10)
render_view("int_06_l2_executive_conference.png",(24.4, 7.6, 5.95), (18.8, 3.8, 5.45),  lens=24, samples=24, exposure=0.10)
render_view("int_07_l2_gallery_kitchenette.png",(30.8, 11.2, 5.95), (26.5, 7.2, 5.55),  lens=24, samples=24, exposure=0.10)
render_view("int_08_l2_north_office_202.png",   (16.9, 11.5, 5.95), (14.4, 16.4, 5.65), lens=24, samples=24, exposure=0.10)
render_view("int_09_sw_egress_stairwell.png",   (2.6, 4.2, 5.85),   (3.3, 1.4, 3.80),   lens=22, samples=24, exposure=0.10)

# --- C. 2 BISECTED FLOOR-PLAN CUTAWAYS (Level 1 & Level 2 complete walkable plan checks!) ---
def render_cutaway(fname, z_cut):
    if ONLY_VIEWS is not None and fname not in ONLY_VIEWS:
        return
    # Duplicate collection meshes temporarily and bisect above z_cut so original asset is never modified
    cut_coll = bpy.data.collections.new("TEMP_CUT")
    scene.collection.children.link(cut_coll)
    for o in coll_objs:
        o.hide_render = True
        if o.type != "MESH":
            continue
        co = o.copy()
        co.data = o.data.copy()
        co.hide_render = False
        cut_coll.objects.link(co)
        bm = bmesh.new()
        bm.from_mesh(co.data)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
        bm.to_mesh(co.data)
        bm.free()
        co.data.update()
    render_view(fname, (16.7, 9.1, 55.0), (16.7, 9.1, z_cut - 1.5), ortho_scale=39.0, res=(864, 610), samples=18, exposure=0.15)
    for o in list(cut_coll.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(cut_coll)
    for o in coll_objs:
        o.hide_render = False

render_cutaway("plan_01_level1_cutaway.png", 2.75)
render_cutaway("plan_02_level2_cutaway.png", 6.95)
print("ALL 19 REVIEW RENDERS COMPLETE.")
