"""
Independent-style self-audit, exact SAT verification & 18-view Cycles review renderer
for Rank 79: University Street Parking Garage (PGU)
(massing_university_street_parking_garage_pgu_be81bec).
Reopens the EXACT saved modular/buildings/massing_university_street_parking_garage_pgu_be81bec.blend.
100% relative paths (Windows Blender binary).
"""
import bpy
import bmesh
import json
import math
import hashlib
import sys
from pathlib import Path
from mathutils import Vector
from collections import defaultdict

BID = "massing_university_street_parking_garage_pgu_be81bec"
COLL_NAME = f"Asset_{BID}"
ASSET_PATH = Path(f"modular/buildings/{BID}.blend")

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

ASSET_SHA256 = hashlib.sha256(ASSET_PATH.read_bytes()).hexdigest()

bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
scene = bpy.context.scene

# Building axis transform (-1.5816 deg) for exact room/facade camera targeting
THETA = math.radians(-1.5816)
CT, ST = math.cos(THETA), math.sin(THETA)
def W(u, v, z):
    return Vector((u * CT - v * ST, u * ST + v * CT, z))

# --- 1. REOPENED HYGIENE & EXACT VERIFIER-2 SAT AUDIT ---
coll = bpy.data.collections.get(COLL_NAME)
coll_objs = list(coll.objects) if coll else []
all_objs = list(bpy.data.objects)
stray_objs = [o.name for o in all_objs if o not in coll_objs]
lights_in_asset = [o for o in coll_objs if o.type == "LIGHT"]
bad_lights = [o.name for o in lights_in_asset if o.visible_camera or o.visible_glossy or o.visible_transmission]
cams_in_asset = [o.name for o in all_objs if o.type == "CAMERA"]
packed_imgs = sorted(im.name for im in bpy.data.images if im.packed_file)
external_imgs = [im.name for im in bpy.data.images if not im.packed_file and im.source == "FILE"]
external_libs = [lb.filepath for lb in bpy.data.libraries]

min_v = [1e9, 1e9, 1e9]; max_v = [-1e9, -1e9, -1e9]
total_verts = 0; total_faces = 0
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

def poly_2d_clip_area(poly_a, poly_b):
    def ensure_ccw(poly):
        a2 = sum(poly[i][0]*poly[(i+1)%len(poly)][1] - poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly)))
        return list(reversed(poly)) if a2 < 0 else poly
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def isect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
        return (p1[0] + t * dx1, p1[1] + t * dy1)
    out = ensure_ccw(poly_a)
    clip = ensure_ccw(poly_b)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp, out = out, []
        if not inp:
            return 0.0
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(isect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(isect(s, e, a, b))
            s = e
    if len(out) < 3:
        return 0.0
    a2 = sum(out[i][0]*out[(i+1)%len(out)][1] - out[(i+1)%len(out)][0]*out[i][1] for i in range(len(out)))
    return abs(a2) * 0.5

planes = {}
for obj in coll_objs:
    if obj.type != "MESH":
        continue
    mw = obj.matrix_world
    nm = mw.to_3x3().inverted_safe().transposed()
    me = obj.data
    mats = [m.name if m else "NONE" for m in me.materials]
    verts_w = [mw @ v.co for v in me.vertices]
    for p in me.polygons:
        if p.area < 0.005:
            continue
        n = (nm @ p.normal).normalized()
        c = mw @ p.center
        if c.z <= 0.015 and n.z < -0.95:
            continue
        pts = [verts_w[vi] for vi in p.vertices]
        d = n.dot(pts[0])
        mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        if abs(n.z) > 0.9:
            ax1, ax2 = Vector((1, 0, 0)), Vector((0, 1, 0))
        else:
            ax1 = n.cross(Vector((0, 0, 1))).normalized()
            ax2 = n.cross(ax1).normalized()
        p2d = [(q.dot(ax1), q.dot(ax2)) for q in pts]
        u0 = min(q[0] for q in p2d); u1 = max(q[0] for q in p2d)
        v0 = min(q[1] for q in p2d); v1 = max(q[1] for q in p2d)
        b_idx = round(d / 0.005)
        nk = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
        planes.setdefault((nk, b_idx), []).append((obj.name, mname, u0, u1, v0, v1, p2d, d, c, n))

diff_pairs, same_pairs, seen = [], [], set()
for (nk, b_idx), faces in planes.items():
    neighbors = list(faces) + list(planes.get((nk, b_idx + 1), []))
    nf, nn = len(faces), len(neighbors)
    for i in range(nf):
        o1, m1, a0, a1, b0, b1, p1, d1, c1, n1 = faces[i]
        for j in range(i + 1, nn):
            o2, m2, c0, cc1, e0, e1, p2, d2, c2, n2 = neighbors[j]
            if n1.dot(n2) < 0.995 or abs(d1 - d2) > 0.005:
                continue
            if min(a1, cc1) - max(a0, c0) <= 0.008 or min(b1, e1) - max(b0, e0) <= 0.008:
                continue
            area = poly_2d_clip_area(p1, p2)
            if area >= 0.005:
                sig = (tuple(sorted([m1, m2])), round(c1.x, 2), round(c1.y, 2), round(c1.z, 2))
                if sig in seen:
                    continue
                seen.add(sig)
                entry = f"{o1}[{m1}] vs {o2}[{m2}] area={area:.4f}m2 @ ({c1.x:.2f},{c1.y:.2f},{c1.z:.2f}) n=({n1.x:.1f},{n1.y:.1f},{n1.z:.1f})"
                if m1 != m2:
                    diff_pairs.append(entry)
                elif o1 != o2:
                    same_pairs.append(entry)
if diff_pairs or same_pairs:
    print("DIFF_SAMPLES:", diff_pairs[:15])
    print("SAME_SAMPLES:", same_pairs[:10])

inspection = {
    "building_id": BID,
    "revision": REV,
    "asset_path": str(ASSET_PATH),
    "asset_sha256": ASSET_SHA256,
    "collection_exists": coll is not None,
    "object_count": len(coll_objs),
    "mesh_count": sum(1 for o in coll_objs if o.type == "MESH"),
    "lights_in_asset": len(lights_in_asset),
    "bad_lights": bad_lights,
    "stray_objects": stray_objs,
    "cameras_in_asset": len(cams_in_asset),
    "packed_images": packed_imgs,
    "external_images": external_imgs,
    "external_libraries": external_libs,
    "materials_count": len(bpy.data.materials),
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in min_v],
    "bounds_max": [round(x, 4) for x in max_v],
    "size_m": [round(max_v[i] - min_v[i], 4) for i in range(3)],
    "sat_diff_material_overlaps": len(diff_pairs),
    "sat_same_material_overlaps": len(same_pairs),
}
(OUT_DIR / "inspection.json").write_text(json.dumps(inspection, indent=2))
print("INSPECTION:", json.dumps(inspection, indent=2))

# --- 2. CYCLES RENDER SETUP (Neutral Physical Daylight: MULTIPLE_SCATTERING, bg=0.16, AgX exp=0.0) ---
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.cycles.diffuse_bounces = 3
scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 4
scene.cycles.transparent_max_bounces = 6
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - Base Contrast"
except Exception:
    pass
scene.view_settings.exposure = 0.0

world = bpy.data.worlds.new("PGU_Review_World")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()
w_out = wn.new("ShaderNodeOutputWorld")
w_bg = wn.new("ShaderNodeBackground")
w_bg.inputs["Strength"].default_value = 0.16
w_sky = wn.new("ShaderNodeTexSky")
w_sky.sky_type = "MULTIPLE_SCATTERING"
w_sky.sun_disc = True
w_sky.sun_elevation = math.radians(36.0)
w_sky.sun_rotation = math.radians(140.0)
wl.new(w_sky.outputs["Color"], w_bg.inputs["Color"])
wl.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

# Temporary review ground plane (never saved to asset!)
bpy.ops.mesh.primitive_plane_add(size=450.0, location=(0.0, 0.0, -0.02))
ground = bpy.context.active_object
gmat = bpy.data.materials.new("PGU_Review_Ground")
gmat.use_nodes = True
gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.34, 0.34, 0.33, 1.0)
gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
ground.data.materials.append(gmat)

cam_data = bpy.data.cameras.new("PGU_Review_Cam")
cam_obj = bpy.data.objects.new("PGU_Review_Cam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

def render_view(fname, loc_uv, tgt_uv, lens=28.0, res=(864, 576), samples=18, sun_rot_deg=140.0, sun_elev_deg=36.0, exposure=0.0, ortho_scale=None, bg_str=0.16):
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
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"
        cam_data.lens = lens
    cam_data.clip_start = 0.08
    cam_data.clip_end = 600.0
    out_p = Path.cwd() / RENDER_DIR / fname
    scene.render.filepath = str(out_p)
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", out_p)

# --- A. 8 MATCHED EXTERIOR & AERIAL VIEWS ---
render_view("ext_01_se_corner_matched.png",      ( 68.0, -76.0, 5.5),  ( 10.0, -18.0, 7.5),  lens=28, sun_rot_deg=125)
render_view("ext_02_south_portal_matched.png",   (  0.0, -96.0, 4.2),  (  0.0, -45.0, 6.2),  lens=30, sun_rot_deg=155)
render_view("ext_03_sw_corner_matched.png",      (-68.0, -76.0, 5.5),  (-10.0, -18.0, 7.5),  lens=28, sun_rot_deg=215)
render_view("ext_04_east_university_matched.png",( 92.0,  -4.0, 8.0),  ( 36.0,   0.0, 7.5),  lens=28, sun_rot_deg=105)
render_view("ext_05_ne_corner_matched.png",      ( 68.0,  76.0, 6.5),  ( 12.0,  18.0, 8.2),  lens=28, sun_rot_deg=55)
render_view("ext_06_north_3rd_st_matched.png",   (  0.0, 102.0, 6.5),  (  0.0,  42.0, 8.2),  lens=28, sun_rot_deg=35)
render_view("ext_07_nw_west_matched.png",        (-76.0,  72.0, 6.5),  (-16.0,  10.0, 7.5),  lens=28, sun_rot_deg=300)
render_view("ext_08_roof_aerial_matched.png",    (  0.0,   0.0, 130.0),(  0.0,   0.0, 13.0), ortho_scale=112.0, res=(780, 840), samples=18, sun_rot_deg=145, sun_elev_deg=44.0)

# --- B. 8 100%-NATIVE-LIT INTERIOR & ROOF DECK VIEWS ---
render_view("int_01_south_entry_gates.png",      (  5.5, -51.5, 1.85), (  0.0, -40.0, 1.55), lens=24, samples=22, exposure=0.10, sun_rot_deg=155)
render_view("int_02_l2_parking_aisle.png",       (-24.0, -38.0, 4.75), ( 12.0, -36.5, 4.45), lens=24, samples=22, exposure=0.12)
render_view("int_03_central_vehicular_ramps.png",(-19.5, -19.2, 4.45), ( 12.0, -19.2, 6.20), lens=24, samples=22, exposure=0.12)
render_view("int_04_se_glazed_elevator_lobby.png",( 36.2, -44.2, 4.65),( 34.4, -42.4, 4.55), lens=20, samples=22, exposure=0.10, sun_rot_deg=125)
render_view("int_05_se_corner_glass_stair.png",  ( 36.2, -45.8, 4.85), ( 38.2, -44.2, 3.60), lens=22, samples=22, exposure=0.10, sun_rot_deg=125)
render_view("int_06_ne_brick_stairwell.png",     ( 31.1,  42.75, 7.95), ( 32.6,  45.4, 5.15), lens=20, samples=22, exposure=0.14)
render_view("int_07_north_l2_transfer_aisle.png",(-26.0,  17.8, 4.75), ( 14.0,  18.5, 4.45), lens=24, samples=22, exposure=0.12)
render_view("int_08_roof_parking_deck_eyelevel.png",(-24.0, -35.0, 14.5),( 18.0, 18.0, 14.0), lens=24, samples=20, exposure=0.0, sun_rot_deg=135)

# --- C. 2 BISECTED ORTHOGRAPHIC FLOOR-PLAN CUTAWAYS (L1 & L2) ---
def render_cutaway(fname, z_cut):
    if ONLY_VIEWS is not None and fname not in ONLY_VIEWS:
        return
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
    render_view(fname, (0.0, 0.0, 130.0), (0.0, 0.0, z_cut - 1.5), ortho_scale=108.0, res=(780, 840), samples=16, exposure=0.12)
    for o in list(cut_coll.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(cut_coll)
    for o in coll_objs:
        o.hide_render = False

render_cutaway("plan_01_level1_cutaway.png", 2.15)
render_cutaway("plan_02_level2_cutaway.png", 5.20)
print("ALL 18 PGU REVIEW RENDERS COMPLETE.")
