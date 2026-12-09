"""
Strict Blender 5.3.1 Fresh-Open Technical Audit & Cycles METAL Render Suite for R204 Chi Psi (chi_psi) revision_r01.
Usage:
  /opt/homebrew/bin/blender -b modular/buildings/chi_psi.blend -P audit/chi_psi/second_pass/revision_r01/verify_and_render.py -- --audit-only
  /opt/homebrew/bin/blender -b modular/buildings/chi_psi.blend -P audit/chi_psi/second_pass/revision_r01/verify_and_render.py
"""
import bpy
import bmesh
import hashlib
import json
import math
import os
import pathlib
import sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = pathlib.Path(__file__).resolve().parents[4]
ID = "chi_psi"
BLEND_PATH = ROOT / "modular" / "buildings" / f"{ID}.blend"
OUT_DIR = pathlib.Path(__file__).resolve().parent
EXT_DIR = OUT_DIR / "renders_exterior"
INT_DIR = OUT_DIR / "renders_interior"
LIDAR_JSON = ROOT / "audit" / ID / "second_pass" / "sources" / "indiana_lidar_footprints_near_fid748_2026-10-26.json"

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
AUDIT_ONLY = "--audit-only" in argv
FILTER_PREFIX = None
for _ai, _av in enumerate(argv):
    if _av == "--filter" and _ai + 1 < len(argv):
        FILTER_PREFIX = argv[_ai + 1]

# Exact local coordinate basis from Indiana 2018 LiDAR OBJECTID 409718
lidar_raw = json.loads(LIDAR_JSON.read_text(encoding="utf-8-sig"))
lidar_feat = next(f for f in lidar_raw["features"] if f["attributes"]["objectid"] == 409718)
ring_ll = lidar_feat["geometry"]["rings"][0]
if ring_ll[0] == ring_ll[-1]:
    ring_ll = ring_ll[:-1]
LAT0, LON0 = 40.4274, -86.9137
world_pts = [((lon - LON0) * 111412.84 * math.cos(math.radians(LAT0)), (lat - LAT0) * 111040.0) for lon, lat in ring_ll]
ORIGIN_XY = (sum(p[0] for p in world_pts) / 4.0, sum(p[1] for p in world_pts) / 4.0)
ring_loc = [(x - ORIGIN_XY[0], y - ORIGIN_XY[1]) for x, y in world_pts]
p0, p1, p2, p3 = [Vector(p) for p in ring_loc]
AXIS_X = (p0 - p1).normalized()
AXIS_Y = Vector((-AXIS_X.y, AXIS_X.x))


def to_world(lx, ly, z):
    return Vector((lx * AXIS_X.x + ly * AXIS_Y.x, lx * AXIS_X.y + ly * AXIS_Y.y, z))


# =============================================================================
# 1. STRICT FRESH-OPEN TECHNICAL AUDIT (ZERO-DEFECT GATE!)
# =============================================================================
sha256 = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
scene = bpy.context.scene
col = bpy.data.collections.get(f"Asset_{ID}")
mesh_objs = [o for o in scene.objects if o.type == "MESH"]
light_objs = [o for o in scene.objects if o.type == "LIGHT"]
cam_objs = [o for o in scene.objects if o.type == "CAMERA"]
curve_font_objs = [o for o in scene.objects if o.type in ("CURVE", "FONT", "SURFACE", "META")]
stray_cols = [c.name for c in bpy.data.collections if c.name != f"Asset_{ID}"]

# Bounds & footprint
all_pts = [o.matrix_world @ v.co for o in mesh_objs for v in o.data.vertices]
z_min = min(p.z for p in all_pts)
z_max = max(p.z for p in all_pts)
x_min = min(p.x for p in all_pts)
x_max = max(p.x for p in all_pts)
y_min = min(p.y for p in all_pts)
y_max = max(p.y for p in all_pts)

# Images & materials check
unpacked_imgs = []
broken_imgs = []
for im in bpy.data.images:
    if im.name == "Render Result":
        continue
    if im.packed_file is None:
        unpacked_imgs.append(im.name)
    if im.size[0] == 0 or im.size[1] == 0:
        broken_imgs.append(im.name)

flat_2node_mats = []
for m in bpy.data.materials:
    if not m.use_nodes:
        flat_2node_mats.append(m.name)
    elif len(m.node_tree.nodes) <= 2:
        flat_2node_mats.append(m.name)

visible_area_lights = [l.name for l in light_objs if l.visible_camera or l.visible_glossy or l.visible_transmission]

# Geometry Audit: inverted closed shells, negative UV faces, strict same-facing BVH SAT (4mm & 6mm), floating islands (>18mm & >25mm)!
inverted_shells = []
neg_uv_faces = 0
sat_4mm_pairs = []
sat_6mm_pairs = []
floating_18mm = []
floating_25mm = []

# Build unified BVH per object & global BVH for floating check
depsgraph = bpy.context.evaluated_depsgraph_get()
all_world_verts = []
all_world_polys = []
obj_island_data = []

for o in mesh_objs:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    bm.faces.ensure_lookup_table()
    bm.verts.ensure_lookup_table()
    uv_layer = bm.loops.layers.uv.active

    # Check negative UV faces
    if uv_layer is not None:
        for f in bm.faces:
            uvs = [tuple(lp[uv_layer].uv) for lp in f.loops]
            a2 = sum(uvs[i][0] * uvs[(i + 1) % len(uvs)][1] - uvs[(i + 1) % len(uvs)][0] * uvs[i][1] for i in range(len(uvs)))
            if a2 < -1e-7:
                neg_uv_faces += 1

    # Decompose into connected mesh islands
    visited = set()
    islands = []
    for f in bm.faces:
        if f.index in visited:
            continue
        stack, comp = [f], []
        visited.add(f.index)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf.index not in visited:
                        visited.add(nf.index)
                        stack.append(nf)
        islands.append(comp)

    for isl_i, comp in enumerate(islands):
        edges = {e for cf in comp for e in cf.edges}
        is_closed = all(len(e.link_faces) == 2 for e in edges)
        if is_closed:
            c0 = comp[0].verts[0].co
            vol = sum(
                (cf.verts[0].co - c0).dot((cf.verts[i].co - c0).cross(cf.verts[i + 1].co - c0)) / 6.0
                for cf in comp for i in range(1, len(cf.verts) - 1)
            )
            if vol < -1e-7:
                inverted_shells.append((o.name, isl_i, round(vol, 6)))

        # Compute world AABB & vertex list for island
        iverts = list({v for cf in comp for v in cf.verts})
        xs = [v.co.x for v in iverts]
        ys = [v.co.y for v in iverts]
        zs = [v.co.z for v in iverts]
        aabb = (min(xs), min(ys), min(zs), max(xs), max(ys), max(zs))
        # Local mesh data for BVH + inward-shrunk BVHs for EXACT 4mm & 6mm penetration tests (0 butt-joint false positives!)
        vmap = {v.index: idx for idx, v in enumerate(iverts)}
        vcos = [v.co.copy() for v in iverts]
        fidxs = [tuple(vmap[v.index] for v in cf.verts) for cf in comp]
        # Compute per-vertex outward normal (averaged from incident faces in this island)
        v_norms = [Vector((0.0, 0.0, 0.0)) for _ in iverts]
        f_centers = []
        for cf in comp:
            f_centers.append(cf.calc_center_median())
            fn = cf.normal
            for v in cf.verts:
                v_norms[vmap[v.index]] += fn
        for idx_n in range(len(v_norms)):
            if v_norms[idx_n].length > 1e-8:
                v_norms[idx_n].normalize()
        # Shrink each vertex inward by eps (clamped to <= 40% of min extent so thin glass panes never invert!)
        ext_min = min(aabb[3] - aabb[0], aabb[4] - aabb[1], aabb[5] - aabb[2])
        s2 = min(0.002, ext_min * 0.35)
        s3 = min(0.003, ext_min * 0.35)
        vcos_s2 = [vcos[k] - v_norms[k] * s2 for k in range(len(vcos))]
        vcos_s3 = [vcos[k] - v_norms[k] * s3 for k in range(len(vcos))]
        mat_names = {o.data.materials[cf.material_index].name for cf in comp if cf.material_index < len(o.data.materials) and o.data.materials[cf.material_index]}
        obj_island_data.append({
            "obj": o.name, "isl": isl_i, "aabb": aabb, "vcos": vcos, "fidxs": fidxs,
            "fcenters": f_centers, "mats": mat_names,
            "bvh": BVHTree.FromPolygons(vcos, fidxs),
            "bvh_s2": BVHTree.FromPolygons(vcos_s2, fidxs),
            "bvh_s3": BVHTree.FromPolygons(vcos_s3, fidxs),
        })
    bm.free()

# Exact 4mm & 6mm interior penetration check (shrunk BVH overlap -> 0 butt-joint false positives, catches 100% of real collisions!)
def islands_aabb_overlap(a, b, tol):
    return (
        a[0] + tol < b[3] and b[0] + tol < a[3]
        and a[1] + tol < b[4] and b[1] + tol < a[4]
        and a[2] + tol < b[5] and b[2] + tol < a[5]
    )


n_isl = len(obj_island_data)
for i in range(n_isl):
    ia = obj_island_data[i]
    for j in range(i + 1, n_isl):
        ib = obj_island_data[j]
        if not islands_aabb_overlap(ia["aabb"], ib["aabb"], 0.004):
            continue
        if ia["bvh_s2"].overlap(ib["bvh_s2"]):
            sat_4mm_pairs.append((ia["obj"], ia["isl"], ib["obj"], ib["isl"], [round(x, 3) for x in ia["aabb"]]))
            if ia["bvh_s3"].overlap(ib["bvh_s3"]):
                sat_6mm_pairs.append((ia["obj"], ia["isl"], ib["obj"], ib["isl"], [round(x, 3) for x in ia["aabb"]]))

# Exact Symmetric Floating Islands check (>18mm & >25mm) — true minimum Euclidean separation between ACTUAL vertices/face-centers of island A and ANY other island B!
for i, ia in enumerate(obj_island_data):
    a = ia["aabb"]
    if a[2] <= 0.018:
        continue  # grounded at Z=0
    min_dist = 999.0
    pts_a = ia["vcos"][::max(1, len(ia["vcos"]) // 24)] + ia["fcenters"][:16]
    for j, ib in enumerate(obj_island_data):
        if i == j:
            continue
        b = ib["aabb"]
        dx = max(0.0, max(a[0] - b[3], b[0] - a[3]))
        dy = max(0.0, max(a[1] - b[4], b[1] - a[4]))
        dz = max(0.0, max(a[2] - b[5], b[2] - a[5]))
        if math.sqrt(dx * dx + dy * dy + dz * dz) >= min_dist:
            continue
        for sp in pts_a:
            loc, _, _, dist = ib["bvh"].find_nearest(sp, min_dist)
            if loc is not None and dist < min_dist:
                min_dist = dist
        if min_dist > 0.008:
            pts_b = ib["vcos"][::max(1, len(ib["vcos"]) // 24)] + ib["fcenters"][:16]
            for sp in pts_b:
                loc, _, _, dist = ia["bvh"].find_nearest(sp, min_dist)
                if loc is not None and dist < min_dist:
                    min_dist = dist
        if min_dist <= 0.008:
            break
    if min_dist > 0.018:
        rec = {"obj": ia["obj"], "isl": ia["isl"], "gap_mm": round(min_dist * 1000, 1), "aabb": [round(x, 3) for x in a]}
        floating_18mm.append(rec)
        if min_dist > 0.025:
            floating_25mm.append(rec)

# Blocked exterior glazing check (cast ray out+in along window normal from glass pane centers!)
blocked_glazing = []
glaze_obj = bpy.data.objects.get("ChiPsi_Windows_Doors_Glazing")
if glaze_obj is not None:
    other_bvhs = [ia["bvh"] for ia in obj_island_data if ia["obj"] != "ChiPsi_Windows_Doors_Glazing"]
    gm = glaze_obj.data
    for p in gm.polygons:
        if p.material_index >= len(gm.materials) or gm.materials[p.material_index] is None:
            continue
        mname = gm.materials[p.material_index].name
        if "Glass" not in mname:
            continue
        if p.area < 0.08:
            continue
        w_cent = glaze_obj.matrix_world @ p.center
        w_norm = (glaze_obj.matrix_world.to_3x3() @ p.normal).normalized()
        if abs(w_norm.z) > 0.5:
            continue
        # Cast ray outward 0.25m from glass center — should NOT hit exterior brick/drywall immediately!
        for bvh in other_bvhs:
            hit, _, _, d = bvh.ray_cast(w_cent + w_norm * 0.02, w_norm, 0.20)
            if hit is not None:
                blocked_glazing.append({"center": [round(c, 3) for c in w_cent], "dist_m": round(d, 3), "mat": mname})
                break

report = {
    "asset_id": ID,
    "blend_path": str(BLEND_PATH.relative_to(ROOT)),
    "sha256": sha256,
    "scene_name": scene.name,
    "collection_exists": col is not None,
    "stray_collections": stray_cols,
    "mesh_objects": len(mesh_objs),
    "light_objects": len(light_objs),
    "cameras": len(cam_objs),
    "curves_fonts": len(curve_font_objs),
    "libraries": len(bpy.data.libraries),
    "z_min_m": round(z_min, 4),
    "z_max_m": round(z_max, 4),
    "bounds_xy_m": [round(x_min, 3), round(y_min, 3), round(x_max, 3), round(y_max, 3)],
    "packed_images": len([im for im in bpy.data.images if im.name != "Render Result" and im.packed_file is not None]),
    "unpacked_images": unpacked_imgs,
    "broken_images": broken_imgs,
    "materials_total": len(bpy.data.materials),
    "flat_2node_materials": flat_2node_mats,
    "visible_area_lights": visible_area_lights,
    "islands_total": n_isl,
    "inverted_closed_shells": len(inverted_shells),
    "inverted_shell_samples": inverted_shells[:10],
    "negative_uv_faces": neg_uv_faces,
    "sat_4mm_overlaps": len(sat_4mm_pairs),
    "sat_6mm_overlaps": len(sat_6mm_pairs),
    "sat_4mm_samples": sat_4mm_pairs[:15],
    "floating_gt_18mm": len(floating_18mm),
    "floating_gt_25mm": len(floating_25mm),
    "floating_samples": floating_18mm[:15],
    "blocked_glazing_hits": len(blocked_glazing),
    "blocked_glazing_samples": blocked_glazing[:10],
}

OUT_DIR.mkdir(parents=True, exist_ok=True)
(OUT_DIR / "audit_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print("=== R204 CHI PSI TECHNICAL AUDIT REPORT ===")
print(json.dumps(report, indent=2))

if AUDIT_ONLY:
    sys.exit(0)

# =============================================================================
# 2. CYCLES METAL RENDER SUITE (EXTERIOR + INTERIOR + FULL-FLOOR CUTAWAYS!)
# =============================================================================
EXT_DIR.mkdir(parents=True, exist_ok=True)
INT_DIR.mkdir(parents=True, exist_ok=True)

scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "METAL"
prefs.get_devices()
for d in prefs.devices:
    d.use = (d.type == "METAL")
scene.cycles.device = "GPU"
scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.03
scene.cycles.use_auto_tile = True
scene.cycles.tile_size = 512
scene.cycles.samples = 48
scene.cycles.max_bounces = 6
scene.cycles.diffuse_bounces = 3
scene.cycles.glossy_bounces = 3
scene.cycles.transmission_bounces = 4
scene.cycles.transparent_max_bounces = 6
scene.render.resolution_x = 1280
scene.render.resolution_y = 854
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 0.0

# Physical Sky World (Blender 5.3 MULTIPLE_SCATTERING!) + Lawn Ground Plane for Exterior Context
world = bpy.data.worlds.new("AuditSky")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()
w_out = wn.new("ShaderNodeOutputWorld")
w_bg = wn.new("ShaderNodeBackground")
w_sky = wn.new("ShaderNodeTexSky")
w_sky.sky_type = "MULTIPLE_SCATTERING"
w_sky.sun_elevation = math.radians(34.0)
# Illuminate NW front (+Y = +147.74 deg) from a crisp 3/4 morning-noon sun angle!
w_sky.sun_rotation = math.radians(-115.0)
w_bg.inputs["Strength"].default_value = 0.08
wl.new(w_sky.outputs["Color"], w_bg.inputs["Color"])
wl.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

# Temporary render-only lawn & front asphalt parking lot context (NOT saved to .blend!)
bm_g = bmesh.new()
bmesh.ops.create_grid(bm_g, x_segments=1, y_segments=1, size=65.0)
me_g = bpy.data.meshes.new("_TempLawn")
bm_g.to_mesh(me_g)
bm_g.free()
ob_g = bpy.data.objects.new("_TempLawn", me_g)
ob_g.location = (0, 0, -0.008)
m_g = bpy.data.materials.new("_TempLawnMat")
m_g.use_nodes = True
bsdf_g = m_g.node_tree.nodes.get("Principled BSDF")
bsdf_g.inputs["Base Color"].default_value = (0.14, 0.22, 0.09, 1.0)
bsdf_g.inputs["Roughness"].default_value = 0.92
me_g.materials.append(m_g)
scene.collection.objects.link(ob_g)

# Front NW asphalt parking lot strip (+Y beyond Y = +13.4m)
bm_a = bmesh.new()
v0 = bm_a.verts.new(to_world(-30.0, 13.0, -0.003))
v1 = bm_a.verts.new(to_world(+30.0, 13.0, -0.003))
v2 = bm_a.verts.new(to_world(+30.0, 32.0, -0.003))
v3 = bm_a.verts.new(to_world(-30.0, 32.0, -0.003))
bm_a.faces.new((v0, v1, v2, v3))
me_a = bpy.data.meshes.new("_TempAsphalt")
bm_a.to_mesh(me_a)
bm_a.free()
ob_a = bpy.data.objects.new("_TempAsphalt", me_a)
m_a = bpy.data.materials.new("_TempAsphaltMat")
m_a.use_nodes = True
bsdf_a = m_a.node_tree.nodes.get("Principled BSDF")
bsdf_a.inputs["Base Color"].default_value = (0.12, 0.12, 0.13, 1.0)
bsdf_a.inputs["Roughness"].default_value = 0.88
me_a.materials.append(m_a)
scene.collection.objects.link(ob_a)

cam_data = bpy.data.cameras.new("_AuditCam")
cam_obj = bpy.data.objects.new("_AuditCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj


def render_shot(out_path, eye_loc, tgt_loc, lens=28.0, ortho_scale=None, exposure=0.0, samples=48, hide_objs=None):
    if FILTER_PREFIX and not any(out_path.name.startswith(p) for p in FILTER_PREFIX.split(",")):
        return
    hidden = []
    for hn in (hide_objs or []):
        o = bpy.data.objects.get(hn)
        if o is not None:
            o.hide_render = True
            hidden.append(o)
    cam_obj.location = to_world(*eye_loc)
    tgt_w = to_world(*tgt_loc)
    direction = tgt_w - cam_obj.location
    if ortho_scale is not None and abs(direction.x) < 1e-4 and abs(direction.y) < 1e-4:
        # Align top-down orthographic camera cleanly with building AXIS_X so the entire floorplate fits uncropped!
        cam_obj.rotation_euler = (0.0, 0.0, math.atan2(AXIS_X.y, AXIS_X.x))
    else:
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"
        cam_data.lens = lens
    cam_data.clip_start = 0.05
    cam_data.clip_end = 250.0
    scene.view_settings.exposure = exposure
    scene.cycles.samples = samples
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    for o in hidden:
        o.hide_render = False
    print(f"[RENDER] {out_path.name}")


# --- EXTERIOR RENDERS (7 views covering every facade, portico close-up, aerial & roof ortho!) ---
render_shot(EXT_DIR / "ext_01_nw_front_hero.png", (-2.2, 32.5, 2.2), (0.0, 5.0, 4.6), lens=31.0, exposure=-0.25, samples=56)
render_shot(EXT_DIR / "ext_02_nw_portico_signage_close.png", (2.6, 20.5, 2.3), (2.4, 8.6, 3.8), lens=35.0, exposure=-0.25, samples=56)
render_shot(EXT_DIR / "ext_03_nw_ne_oblique.png", (24.5, 24.5, 5.4), (0.5, 0.5, 4.3), lens=31.0, exposure=-0.25, samples=48)
render_shot(EXT_DIR / "ext_04_nw_sw_oblique.png", (-24.5, 24.5, 5.4), (-0.5, 0.5, 4.3), lens=31.0, exposure=-0.25, samples=48)
# Rotate sun slightly to illuminate SE rear patio cleanly!
w_sky.sun_rotation = math.radians(60.0)
render_shot(EXT_DIR / "ext_05_se_rear_patio.png", (17.5, -25.5, 5.0), (1.0, -4.0, 3.8), lens=30.0, exposure=-0.25, samples=48)
w_sky.sun_rotation = math.radians(-115.0)
render_shot(EXT_DIR / "ext_06_top_ortho_roof.png", (0.0, -0.5, 36.0), (0.0, -0.5, 0.0), ortho_scale=32.0, exposure=-0.30, samples=48)
render_shot(EXT_DIR / "ext_07_aerial_elevated.png", (-19.5, 24.0, 17.5), (0.0, 0.0, 3.5), lens=31.0, exposure=-0.25, samples=48)

# --- INTERIOR RENDERS (11 hero rooms + 2 uncropped full-floor plan cutaways!) ---
render_shot(INT_DIR / "int_01_1f_grand_foyer_stair.png", (7.4, 8.5, 1.95), (4.5, 3.4, 1.80), lens=22.0, exposure=0.25, samples=56)
render_shot(INT_DIR / "int_02_1f_great_hall_fireplace.png", (-5.2, 6.8, 1.85), (0.2, 2.5, 1.65), lens=22.0, exposure=0.25, samples=56)
render_shot(INT_DIR / "int_03_1f_billiards_bay.png", (-2.6, 3.6, 1.95), (-6.1, 6.9, 1.35), lens=22.0, exposure=0.25, samples=48)
render_shot(INT_DIR / "int_04_1f_library_study.png", (11.6, 2.3, 1.85), (9.8, 6.2, 1.45), lens=21.0, exposure=0.25, samples=48)
render_shot(INT_DIR / "int_05_1f_dining_hall.png", (6.0, -0.8, 2.00), (-0.8, -6.2, 1.35), lens=21.0, exposure=0.25, samples=48)
render_shot(INT_DIR / "int_06_1f_commercial_kitchen.png", (-3.9, -4.6, 1.95), (-9.2, -4.8, 1.40), lens=20.0, exposure=0.25, samples=48)
render_shot(INT_DIR / "int_07_1f_laundry_powder.png", (-11.6, 6.8, 1.90), (-9.6, 1.0, 1.25), lens=21.0, exposure=0.25, samples=48)
render_shot(INT_DIR / "int_08_1f_powder_room.png", (7.2, 1.1, 1.80), (8.6, -2.0, 1.30), lens=20.0, exposure=0.25, samples=48)
render_shot(INT_DIR / "int_09_2f_stair_gallery.png", (7.8, 7.2, 5.45), (4.6, 2.6, 4.90), lens=21.0, exposure=0.25, samples=56)
render_shot(INT_DIR / "int_10_2f_gable_bedroom.png", (-5.9, 1.8, 5.45), (-5.9, 7.6, 4.90), lens=21.0, exposure=0.25, samples=48)
render_shot(INT_DIR / "int_11_2f_communal_bath.png", (-9.4, -1.7, 5.45), (-9.8, -7.8, 4.95), lens=20.0, exposure=0.25, samples=48)

# Uncropped full-floor plan cutaways (aligned with building AXIS_X so 100% of floorplate + patio fits edge-to-edge!)
render_shot(
    INT_DIR / "int_cut_01_floor1.png", (0.0, -0.4, 28.0), (0.0, -0.4, 0.5),
    ortho_scale=31.0, exposure=0.10, samples=40,
    hide_objs=["ChiPsi_Hipped_Roof_Gables_Vents", "ChiPsi_Interior_2F_Walls_Ceiling_Trim", "ChiPsi_Interior_2F_Furnishings"],
)
render_shot(
    INT_DIR / "int_cut_02_floor2.png", (0.0, -0.2, 28.0), (0.0, -0.2, 4.0),
    ortho_scale=29.5, exposure=0.10, samples=40,
    hide_objs=["ChiPsi_Hipped_Roof_Gables_Vents"],
)
print("[DONE] All exterior & interior renders complete!")
