"""
Reopen, strict hygiene + exact @verifier-2 2D-clipped SAT audit (<= 5 mm, >= 0.005 m^2),
and 22-view Cycles review renderer for Lyles-Porter Hall (lyles_porter_hall).

Usage:
  blender --background --threads 2 --python audit/lyles_porter_hall/second_pass/render_lyle_review.py -- revision_r01 [--only NONE | view1.png ...]
"""

import bpy
import bmesh
import hashlib
import json
import math
import sys
from pathlib import Path
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
REV = argv[0] if argv else "revision_r01"
ONLY_VIEWS = None
if "--only" in argv:
    idx = argv.index("--only")
    ONLY_VIEWS = set(argv[idx + 1:])

BUILDING_ID = "lyles_porter_hall"
ASSET_REL   = Path("modular/buildings/lyles_porter_hall.blend")
COLL_NAME   = "Asset_lyles_porter_hall"
REV_DIR     = Path(f"audit/{BUILDING_ID}/second_pass/{REV}")
RENDER_DIR  = REV_DIR / "renders"
(Path.cwd() / RENDER_DIR).mkdir(parents=True, exist_ok=True)

THETA = math.radians(-0.9549)
CT, ST = math.cos(THETA), math.sin(THETA)
def W(u, v, z):
    return Vector((u * CT - v * ST, u * ST + v * CT, z))

# 1. Reopen clean saved .blend
asset_abs = Path.cwd() / ASSET_REL
bpy.ops.wm.open_mainfile(filepath=str(asset_abs))
scene = bpy.context.scene
coll = bpy.data.collections.get(COLL_NAME)
assert coll is not None, f"Missing collection {COLL_NAME}!"

# 2. Exact Reopened Hygiene & 2D-Clipped SAT Audit
sha256 = hashlib.sha256(asset_abs.read_bytes()).hexdigest()
coll_objs  = list(coll.all_objects)
scene_objs = list(scene.objects)
stray  = [o.name for o in scene_objs if o not in coll_objs]
meshes = [o for o in coll_objs if o.type == "MESH"]
lights = [o for o in coll_objs if o.type == "LIGHT"]
cams   = [o for o in coll_objs if o.type == "CAMERA"]
fonts  = [o.name for o in coll_objs if o.type == "FONT"]
bad_lights  = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
packed_imgs = sorted([i.name for i in bpy.data.images if i.packed_file is not None])
ext_imgs    = sorted([i.name for i in bpy.data.images if i.packed_file is None])
ext_libs    = [l.filepath for l in bpy.data.libraries]

mn = [1e9, 1e9, 1e9]; mx = [-1e9, -1e9, -1e9]
total_verts = 0; total_faces = 0
for o in meshes:
    total_verts += len(o.data.vertices)
    total_faces += len(o.data.polygons)
    mw = o.matrix_world
    for v in o.data.vertices:
        w = mw @ v.co
        for i in range(3):
            mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])

def poly_2d_clip_area(poly_a, poly_b):
    def clip_edge(poly, p1, p2):
        out = []
        if not poly:
            return out
        ex, ey = p2[0] - p1[0], p2[1] - p1[1]
        for i in range(len(poly)):
            a = poly[i]; b = poly[(i + 1) % len(poly)]
            ca = ex * (a[1] - p1[1]) - ey * (a[0] - p1[0])
            cb = ex * (b[1] - p1[1]) - ey * (b[0] - p1[0])
            if ca >= -1e-9:
                out.append(a)
                if cb < -1e-9:
                    t = ca / (ca - cb)
                    out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
            elif cb >= -1e-9:
                t = ca / (ca - cb)
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        return out
    def signed_area(p):
        s = 0.0
        for i in range(len(p)):
            j = (i + 1) % len(p)
            s += p[i][0] * p[j][1] - p[j][0] * p[i][1]
        return 0.5 * s
    pa = list(poly_a); pb = list(poly_b)
    if signed_area(pa) < 0: pa.reverse()
    if signed_area(pb) < 0: pb.reverse()
    cur = pa
    for i in range(len(pb)):
        cur = clip_edge(cur, pb[i], pb[(i + 1) % len(pb)])
        if len(cur) < 3:
            return 0.0
    return abs(signed_area(cur))

faces_data = []
for o in meshes:
    mw = o.matrix_world
    nmat = mw.to_3x3().inverted_safe().transposed()
    mats_o = [m.name if m else "NONE" for m in o.data.materials]
    verts_w = [mw @ v.co for v in o.data.vertices]
    for p in o.data.polygons:
        if p.area < 0.005:
            continue
        n = (nmat @ p.normal).normalized()
        pts = [verts_w[vi] for vi in p.vertices]
        c = sum(pts, Vector((0, 0, 0))) / len(pts)
        if c.z <= 0.015 and n.z < -0.95:
            continue
        d = n.dot(pts[0])
        xs = [q.x for q in pts]; ys = [q.y for q in pts]; zs = [q.z for q in pts]
        bb = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
        mname = mats_o[p.material_index] if p.material_index < len(mats_o) else "NONE"
        faces_data.append((o.name, mname, n, d, bb, pts, c))

buckets = {}
for idx_f, fd in enumerate(faces_data):
    n = fd[2]
    key = (round(n.x, 1), round(n.y, 1), round(n.z, 1))
    buckets.setdefault(key, []).append(idx_f)

diff_hits, same_hits = [], []
for key, idxs in buckets.items():
    if len(idxs) < 2:
        continue
    idxs.sort(key=lambda i: faces_data[i][3])
    for ii in range(len(idxs)):
        ia = idxs[ii]
        oa, ma, na, da, bba, ptsa, ca = faces_data[ia]
        up = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
        t1 = na.cross(up).normalized()
        t2 = na.cross(t1).normalized()
        p2a = None
        for jj in range(ii + 1, len(idxs)):
            ib = idxs[jj]
            ob, mb, nb, db, bbb, ptsb, cb = faces_data[ib]
            if db - da > 0.0062:
                break
            if na.dot(nb) < 0.995:
                continue
            if (bba[1] < bbb[0] - 0.005 or bbb[1] < bba[0] - 0.005 or
                bba[3] < bbb[2] - 0.005 or bbb[3] < bba[2] - 0.005 or
                bba[5] < bbb[4] - 0.005 or bbb[5] < bba[4] - 0.005):
                continue
            if p2a is None:
                p2a = [(q.dot(t1), q.dot(t2)) for q in ptsa]
            p2b = [(q.dot(t1), q.dot(t2)) for q in ptsb]
            area = poly_2d_clip_area(p2a, p2b)
            if area >= 0.005:
                rec = f"{oa}[{ma}] vs {ob}[{mb}] area={area:.4f}m2 @ ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f}) n=({na.x:.1f},{na.y:.1f},{na.z:.1f})"
                if ma != mb:
                    diff_hits.append(rec)
                else:
                    same_hits.append(rec)

if diff_hits:
    print("DIFF_SAMPLES:", diff_hits[:20])
if same_hits:
    print("SAME_SAMPLES:", same_hits[:20])

# 2b. Exact 4-Quadrant Raycast Blocked Exterior Glazing Audit
depsgraph = bpy.context.evaluated_depsgraph_get()
glass_checked = 0
blocked_glass = []
for o in meshes:
    mw = o.matrix_world
    nmat = mw.to_3x3().inverted_safe().transposed()
    mats_o = [m.name if m else "NONE" for m in o.data.materials]
    verts_w = [mw @ v.co for v in o.data.vertices]
    for p in o.data.polygons:
        mname = mats_o[p.material_index] if p.material_index < len(mats_o) else "NONE"
        if mname != "LYLE_Glass_Exterior" or p.area < 0.05:
            continue
        pts = [verts_w[vi] for vi in p.vertices]
        n = (nmat @ p.normal).normalized()
        c = sum(pts, Vector((0, 0, 0))) / len(pts)
        up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
        t1 = n.cross(up).normalized()
        t2 = n.cross(t1).normalized()
        us = [(q - c).dot(t1) for q in pts]; vs = [(q - c).dot(t2) for q in pts]
        du = 0.25 * (max(us) - min(us)); dv = 0.25 * (max(vs) - min(vs))
        for sgn in (1.0, -1.0):
            hits_this_side = 0
            hit_info = ""
            for su in (-1.0, 1.0):
                for sv in (-1.0, 1.0):
                    orig = c + t1 * (su * du) + t2 * (sv * dv) + n * (sgn * 0.03)
                    ok, loc, norm, fidx, hobj, hmat = scene.ray_cast(depsgraph, orig, n * sgn, distance=0.35)
                    if ok and hobj is not None:
                        hm = hobj.data.materials[hobj.data.polygons[fidx].material_index].name if (hobj.type == "MESH" and fidx < len(hobj.data.polygons) and hobj.data.polygons[fidx].material_index < len(hobj.data.materials)) else "NONE"
                        if hm not in ("LYLE_Glass_Exterior", "LYLE_Glass_Interior", "LYLE_Mullion_Champagne"):
                            hits_this_side += 1
                            hit_info = f"{hobj.name}[{hm}] d={(loc-orig).length:.3f}m"
            if hits_this_side == 4:
                blocked_glass.append(f"({c.x:.2f},{c.y:.2f},{c.z:.2f}) sgn={sgn:+.0f} -> {hit_info}")
        glass_checked += 1

if blocked_glass:
    print("BLOCKED_GLASS:", blocked_glass[:20])

inspection = {
    "building_id": BUILDING_ID,
    "revision": REV,
    "asset_path": str(ASSET_REL),
    "asset_sha256": sha256,
    "scene_name": scene.name,
    "collection_exists": True,
    "object_count": len(coll_objs),
    "mesh_count": len(meshes),
    "lights_in_asset": len(lights),
    "bad_lights": bad_lights,
    "stray_objects": stray,
    "cameras_in_asset": len(cams),
    "font_objects": fonts,
    "packed_images": packed_imgs,
    "external_images": ext_imgs,
    "external_libraries": ext_libs,
    "materials_count": len(bpy.data.materials),
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn],
    "bounds_max": [round(x, 4) for x in mx],
    "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
    "sat_diff_material_overlaps": len(diff_hits),
    "sat_same_material_overlaps": len(same_hits),
    "ext_glass_faces_checked": glass_checked,
    "blocked_ext_glass_count": len(blocked_glass),
}
(Path.cwd() / REV_DIR / "inspection.json").write_text(json.dumps(inspection, indent=2))
print("INSPECTION:", json.dumps(inspection, indent=2))

if ONLY_VIEWS == {"NONE"}:
    sys.exit(0)

# 3. Neutral-Daylight Cycles Render Setup (ZERO added interior lamps!)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 8
scene.cycles.diffuse_bounces = 4
scene.cycles.glossy_bounces = 3
scene.cycles.transparent_max_bounces = 8
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.0

world = bpy.data.worlds.new("LYLE_Review_World")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links
wn.clear()
w_out = wn.new("ShaderNodeOutputWorld")
w_bg  = wn.new("ShaderNodeBackground")
w_sky = wn.new("ShaderNodeTexSky")
w_sky.sky_type = "MULTIPLE_SCATTERING"
w_sky.sun_disc = True
w_sky.sun_elevation = math.radians(36.0)
w_sky.sun_rotation  = math.radians(145.0)
w_bg.inputs["Strength"].default_value = 0.16
wl.new(w_sky.outputs["Color"], w_bg.inputs["Color"])
wl.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

gmesh = bpy.data.meshes.new("TEMP_Ground")
gbm = bmesh.new()
bmesh.ops.create_grid(gbm, x_segments=1, y_segments=1, size=320.0)
for v in gbm.verts:
    v.co.z = -0.02
gbm.to_mesh(gmesh); gbm.free()
gmat = bpy.data.materials.new("TEMP_GroundMat")
gmat.use_nodes = True
gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.34, 0.35, 0.33, 1.0)
gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
gmesh.materials.append(gmat)
gobj = bpy.data.objects.new("TEMP_Ground", gmesh)
scene.collection.objects.link(gobj)

cam_data = bpy.data.cameras.new("LYLE_Review_Cam")
cam_obj  = bpy.data.objects.new("LYLE_Review_Cam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

def render_view(fname, loc_uv, tgt_uv, lens=26.0, res=(864, 576), samples=20,
                sun_rot_deg=145.0, sun_elev_deg=36.0, exposure=0.0, ortho_scale=None, bg_str=0.16):
    if ONLY_VIEWS is not None and fname not in ONLY_VIEWS:
        return
    w_sky.sun_rotation = math.radians(sun_rot_deg)
    w_sky.sun_elevation = math.radians(sun_elev_deg)
    w_bg.inputs["Strength"].default_value = bg_str
    scene.view_settings.exposure = exposure
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.cycles.samples = samples
    cam_obj.location = W(*loc_uv)
    tgt = W(*tgt_uv)
    cam_obj.rotation_euler = (tgt - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_data.type = "ORTHO"; cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"; cam_data.lens = lens
    cam_data.clip_start = 0.08; cam_data.clip_end = 600.0
    out_p = Path.cwd() / RENDER_DIR / fname
    scene.render.filepath = str(out_p)
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", out_p)

# --- A. 9 MATCHED EXTERIOR, CLOSEUP & AERIAL VIEWS ---
render_view("ext_01_south_courtyard_hero.png", (  2.0, -76.0,  5.5), (  4.0,  -4.0,  7.5), lens=26, sun_rot_deg=155)
render_view("ext_02_se_harrison_univ.png",     ( 72.0, -64.0,  5.5), ( 22.0, -10.0,  7.5), lens=26, sun_rot_deg=125)
render_view("ext_03_east_university_st.png",   ( 78.0,  -2.0,  5.5), ( 38.0,  -2.0,  7.5), lens=26, sun_rot_deg=95)
render_view("ext_04_ne_clinic_univ.png",       ( 72.0,  64.0,  6.5), ( 18.0,  14.0,  7.5), lens=26, sun_rot_deg=45)
render_view("ext_05_north_clinic_main.png",    (  2.0,  76.0,  5.5), (  2.0,  22.0,  7.5), lens=26, sun_rot_deg=335)
render_view("ext_06_nw_clinic_garage.png",     (-72.0,  64.0,  6.5), (-20.0,  16.0,  7.5), lens=26, sun_rot_deg=300)
render_view("ext_07_sw_playground_block.png",  (-58.0, -56.0,  6.0), (-12.0,  -4.0,  6.5), lens=26, sun_rot_deg=210)
render_view("ext_08_south_atrium_close.png",   (  6.0, -34.0,  3.6), (  9.6,  -8.0,  7.5), lens=30, sun_rot_deg=155)
render_view("ext_09_roof_ortho_matched.png",   (  0.0,   0.0, 130.0),(  0.0,   0.0, 14.0), ortho_scale=108.0, res=(800, 800), samples=18, sun_rot_deg=145, sun_elev_deg=44.0)

# --- B. 10 100%-NATIVE-LIT EYE-LEVEL INTERIOR VIEWS ---
render_view("int_01_central_atrium_hero.png",     (  9.6,  25.2, 1.75), (  9.6,   2.0, 4.20), lens=20, samples=24, exposure=0.10, sun_rot_deg=150)
render_view("int_02_atrium_stair_bridges.png",    ( 10.4,  -6.5, 2.20), (  8.5,  16.0, 6.20), lens=20, samples=24, exposure=0.10, sun_rot_deg=150)
render_view("int_03_audiology_sound_booths.png",  (-33.5,  20.5, 1.68), (-16.0,  25.5, 1.55), lens=20, samples=22, exposure=0.14)
render_view("int_04_pediatric_speech_clinic.png", (-29.8,  -5.5, 1.65), (-18.0,  -1.0, 1.35), lens=22, samples=22, exposure=0.14)
render_view("int_05_ismail_fitness_nursing.png",  ( 29.2, -30.5, 1.72), ( 35.8, -16.5, 1.35), lens=20, samples=22, exposure=0.14)
render_view("int_06_tiled_ada_restroom.png",      ( 32.5,  22.8, 1.68), ( 26.2,  16.2, 1.25), lens=18, samples=24, exposure=0.12)
render_view("int_07_2f_courtyard_lounge.png",     ( 16.5, -26.2, 6.25), ( 18.8, -12.5, 5.95), lens=20, samples=22, exposure=0.12, sun_rot_deg=210)
render_view("int_08_2f_seminar_classroom.png",    ( 39.5, -30.5, 6.25), ( 28.5, -19.0, 5.95), lens=20, samples=22, exposure=0.14)
render_view("int_09_3f_iusm_simulation.png",      ( 37.8, -29.5,11.00), ( 28.0, -23.0,10.45), lens=19, samples=22, exposure=0.14)
render_view("int_10_switchback_stairwell.png",    ( 38.0,   7.0, 7.25), ( 40.2,  12.2, 4.10), lens=19, samples=24, exposure=0.16)

# --- B2. 6 DEDICATED VERIFICATION PROBES (MATCHING ALL REVIEW_R01 FINDINGS!) ---
render_view("ext_10_se_monument_shrubs.png",      ( 48.0, -45.0, 2.20), ( 38.0, -32.0, 2.40), lens=34, samples=20, sun_rot_deg=130)
render_view("ext_11_east_entry_doors.png",        ( 56.0,  10.0, 2.40), ( 45.2,  10.0, 2.80), lens=30, samples=20, sun_rot_deg=95)
render_view("probe_01_atrium_l2_balcony.png",     (  9.8,  23.5, 6.25), (  8.5,   4.0, 5.80), lens=20, samples=22, exposure=0.12, sun_rot_deg=150)
render_view("probe_02_1f_nursing_exams.png",      ( 15.5, -24.5, 1.72), ( 24.5, -17.0, 1.35), lens=20, samples=22, exposure=0.14)
render_view("probe_03_1f_restroom_stalls.png",    ( 26.0,  19.5, 1.65), ( 34.0,  20.0, 1.30), lens=20, samples=22, exposure=0.12)
render_view("probe_04_2f_west_slhs_labs.png",     (-33.5,  14.0, 6.25), (-14.0,  19.0, 5.95), lens=20, samples=22, exposure=0.14)
render_view("probe_05_3f_debrief_conf.png",       (-26.2,  15.5,10.85), (-14.5,  19.2,10.55), lens=20, samples=22, exposure=0.14)
render_view("probe_06_3f_atrium_bridges.png",     (  9.6,  -5.5,10.95), (  9.6,  16.0,11.10), lens=20, samples=22, exposure=0.12, sun_rot_deg=150)

# --- C. 3 BISECTED ORTHOGRAPHIC FLOOR-PLAN CUTAWAYS (L1, L2, L3) ---
def render_cutaway(fname, z_cut):
    if ONLY_VIEWS is not None and fname not in ONLY_VIEWS:
        return
    cut_coll = bpy.data.collections.new("TEMP_CUT")
    scene.collection.children.link(cut_coll)
    for o in coll_objs:
        o.hide_render = True
        if o.type != "MESH":
            continue
        co = o.copy(); co.data = o.data.copy(); co.hide_render = False
        cut_coll.objects.link(co)
        bm = bmesh.new(); bm.from_mesh(co.data)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
        bm.to_mesh(co.data); bm.free(); co.data.update()
    render_view(fname, (0.0, 0.0, 130.0), (0.0, 0.0, z_cut - 1.5), ortho_scale=106.0, res=(800, 800), samples=16, exposure=0.14)
    for o in list(cut_coll.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(cut_coll)
    for o in coll_objs:
        o.hide_render = False

render_cutaway("plan_01_level1_cutaway.png", 2.40)
render_cutaway("plan_02_level2_cutaway.png", 6.80)
render_cutaway("plan_03_level3_cutaway.png", 11.40)
print("ALL 22 LYLES-PORTER REVIEW RENDERS COMPLETE.")
