"""Strict Second-Pass Audit & Neutral-Daylight Cycles METAL Renderer
for Rank 158: Unitarian Universalist Church of Tippecanoe County
Asset ID: massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d
"""
import hashlib
import json
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d"
ASSET_ABS = os.path.abspath(os.path.join("modular", "buildings", f"{ASSET_ID}.blend"))
BASELINE_ABS = os.path.abspath(os.path.join("audit", ASSET_ID, "second_pass", "baseline", "baseline.blend"))
REV_DIR = os.path.abspath(os.path.join("audit", ASSET_ID, "second_pass", "revision_r01"))
EXT_DIR = os.path.join(REV_DIR, "renders_exterior")
INT_DIR = os.path.join(REV_DIR, "renders_interior")
os.makedirs(EXT_DIR, exist_ok=True)
os.makedirs(INT_DIR, exist_ok=True)

SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# Local coordinate helper matching builder
OX, OY = 360.0464, 713.0101
THETA = math.radians(-0.75)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)
OX2, OY2 = 396.4387, 722.1486
THETA2 = math.radians(41.57)
COS_2, SIN_2 = math.cos(THETA2), math.sin(THETA2)

CX, CY = 388.0, 734.0

def uvz(u, v, z):
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))

def pqz(p, q, z):
    return Vector((OX2 + p * COS_2 - q * SIN_2, OY2 + p * SIN_2 + q * COS_2, z))

def sha256_file(path):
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
        if abs(denom) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / denom
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = list(subject)
    for i in range(len(clip_poly)):
        a, b = clip_poly[i], clip_poly[(i + 1) % len(clip_poly)]
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(intersect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(intersect(s, e, a, b))
            s = e
    return out

def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5


def run_audit():
    # Baseline bounds
    baseline_bounds = None
    if os.path.isfile(BASELINE_ABS):
        bpy.ops.wm.open_mainfile(filepath=BASELINE_ABS)
        mn_b = Vector((1e9, 1e9, 1e9))
        mx_b = Vector((-1e9, -1e9, -1e9))
        for ob in bpy.context.scene.objects:
            if ob.type == "MESH":
                mw = ob.matrix_world
                for v in ob.data.vertices:
                    wp = mw @ v.co
                    mn_b.x, mn_b.y, mn_b.z = min(mn_b.x, wp.x), min(mn_b.y, wp.y), min(mn_b.z, wp.z)
                    mx_b.x, mx_b.y, mx_b.z = max(mx_b.x, wp.x), max(mx_b.y, wp.y), max(mx_b.z, wp.z)
        baseline_bounds = {
            "x": [round(mn_b.x, 4), round(mx_b.x, 4)],
            "y": [round(mn_b.y, 4), round(mx_b.y, 4)],
            "z": [round(mn_b.z, 4), round(mx_b.z, 4)],
        }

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
    cameras = [o for o in col_objs if o.type == "CAMERA"]
    empties = [o for o in col_objs if o.type == "EMPTY"]

    root = bpy.data.objects.get(ROOT_NAME)
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    packed_images = []
    unpacked_images = []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is not None:
            packed_images.append(img.name)
        elif img.filepath:
            unpacked_images.append(img.filepath)
    external_fonts = [ft.name for ft in bpy.data.fonts if ft.filepath and ft.filepath != "<builtin>"]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = total_faces = 0
    tris_data = []
    opaque_verts = []
    opaque_polys = []
    opaque_meta = []
    glazing_polys = []

    for ob in meshes:
        me = ob.data
        mw = ob.matrix_world
        total_verts += len(me.vertices)
        total_faces += len(me.polygons)
        for v in me.vertices:
            wp = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, wp.x), min(mn.y, wp.y), min(mn.z, wp.z)
            mx.x, mx.y, mx.z = max(mx.x, wp.x), max(mx.y, wp.y), max(mx.z, wp.z)
        mats = [m.name if m else "<None>" for m in me.materials]

        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            area = f.calc_area()
            if area < 1e-4:
                continue
            mat_name = mats[f.material_index] if f.material_index < len(mats) else "<None>"
            n = f.normal
            if n.length < 1e-6:
                continue
            n = n.normalized()
            pts3 = [v.co.copy() for v in f.verts]
            c = (pts3[0] + pts3[1] + pts3[2]) / 3.0

            is_glass = ("glass" in mat_name.lower() or "glaz" in mat_name.lower() or "window" in mat_name.lower())
            if is_glass:
                if abs(n.z) < 0.35 and area > 0.05:
                    glazing_polys.append((ob.name, mat_name, c, n, area))
            else:
                base_i = len(opaque_verts)
                opaque_verts.extend(pts3)
                opaque_polys.append((base_i, base_i + 1, base_i + 2))
                opaque_meta.append((ob.name, mat_name))

            nkey = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            rel_pts = [Vector((p.x - CX, p.y - CY, p.z)) for p in pts3]
            rel_c = (rel_pts[0] + rel_pts[1] + rel_pts[2]) / 3.0
            d = n.dot(rel_c)
            tris_data.append((nkey, d, n, mat_name, ob.name, rel_pts, c))
        bm.free()

    # Exact SAT 4mm & 6mm same-facing different-material coplanar check
    buckets = {}
    for td in tris_data:
        buckets.setdefault(td[0], []).append(td)

    overlaps_4mm = []
    overlaps_6mm = []
    for nkey, items in buckets.items():
        if len(items) < 2:
            continue
        items.sort(key=lambda x: x[1])
        n_ref = items[0][2]
        ref = Vector((0, 0, 1)) if abs(n_ref.z) < 0.9 else Vector((1, 0, 0))
        t1 = n_ref.cross(ref).normalized()
        t2 = n_ref.cross(t1).normalized()
        proj = []
        for it in items:
            p2 = [(p.dot(t1), p.dot(t2)) for p in it[5]]
            if (p2[1][0] - p2[0][0]) * (p2[2][1] - p2[0][1]) - (p2[1][1] - p2[0][1]) * (p2[2][0] - p2[0][0]) < 0:
                p2 = [p2[0], p2[2], p2[1]]
            xs = [q[0] for q in p2]
            ys = [q[1] for q in p2]
            proj.append((p2, (min(xs), max(xs), min(ys), max(ys))))

        m = len(items)
        for i in range(m):
            _, di, ni, mi, obi, _, ci = items[i]
            p2i, bi = proj[i]
            for j in range(i + 1, m):
                _, dj, nj, mj, obj, _, cj = items[j]
                if abs(dj - di) > 0.020:
                    break
                if mi == mj:
                    continue
                if ni.dot(nj) < 0.995:
                    continue
                dist = abs(ni.dot(cj - ci))
                if dist > 0.006:
                    continue
                p2j, bj = proj[j]
                if bi[1] <= bj[0] + 1e-5 or bj[1] <= bi[0] + 1e-5 or bi[3] <= bj[2] + 1e-5 or bj[3] <= bi[2] + 1e-5:
                    continue
                if abs(ni.z) > 0.98 and ci.z <= 0.02 and cj.z <= 0.02:
                    continue
                clipped = poly_clip_2d(p2i, p2j)
                if len(clipped) < 3:
                    continue
                oa = poly_area_2d(clipped)
                if oa < 0.004:
                    continue
                rec = {
                    "obj_a": obi, "mat_a": mi, "obj_b": obj, "mat_b": mj,
                    "dist_mm": round(dist * 1000.0, 2),
                    "area_m2": round(oa, 4),
                    "pos_xyz": [round((ci.x + cj.x) * 0.5, 3), round((ci.y + cj.y) * 0.5, 3), round((ci.z + cj.z) * 0.5, 3)],
                }
                overlaps_6mm.append(rec)
                if dist <= 0.004:
                    overlaps_4mm.append(rec)

    # Exact BVH Blocked Exterior Glazing check
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    ext_glazing_count = 0
    blocked_glazing = []
    for obn, matn, c, n, area in glazing_polys:
        h_pos = bvh.ray_cast(c + n * 0.02, n, 20.0)
        h_neg = bvh.ray_cast(c - n * 0.02, -n, 20.0)
        in_hit = None
        if h_pos[0] is None and h_neg[0] is not None:
            in_hit = h_neg
        elif h_neg[0] is None and h_pos[0] is not None:
            in_hit = h_pos
        elif h_pos[0] is None and h_neg[0] is None:
            ext_glazing_count += 1
            continue
        else:
            continue
        ext_glazing_count += 1
        hit_loc, hit_norm, hit_idx, hit_dist = in_hit
        if 0.015 < hit_dist < 0.25:
            hob, hmat = opaque_meta[hit_idx]
            hm_l = hmat.lower()
            if not any(k in hm_l for k in ("mullion", "frame", "shade", "blind", "aluminum", "metal", "steel", "bronze", "brass")):
                blocked_glazing.append({
                    "glass_obj": obn, "glass_mat": matn,
                    "hit_obj": hob, "hit_mat": hmat,
                    "dist_m": round(hit_dist, 4),
                    "pos_xyz": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                })

    report = {
        "building_id": ASSET_ID,
        "revision": "revision_r01",
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": sha256_file(ASSET_ABS),
        "scene_name": sc.name,
        "scene_match": sc.name == SCENE_NAME,
        "collections": all_cols,
        "only_target_collection": all_cols == [COL_NAME],
        "root_name": root.name if root else None,
        "object_count": len(col_objs),
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "empty_count": len(empties),
        "camera_count": len(cameras),
        "stray_objects": stray,
        "bad_visible_lights": bad_lights,
        "material_count": len(bpy.data.materials),
        "total_verts": total_verts,
        "total_faces": total_faces,
        "packed_images": packed_images,
        "unpacked_images": unpacked_images,
        "external_fonts": external_fonts,
        "external_libs": external_libs,
        "world_bounds": {
            "x": [round(mn.x, 4), round(mx.x, 4)],
            "y": [round(mn.y, 4), round(mx.y, 4)],
            "z": [round(mn.z, 4), round(mx.z, 4)],
        },
        "baseline_bounds": baseline_bounds,
        "non_ground_diff_mat_coplanar_4mm": len(overlaps_4mm),
        "non_ground_diff_mat_coplanar_6mm": len(overlaps_6mm),
        "coplanar_samples": overlaps_6mm[:25],
        "exterior_glazing_tris_checked": ext_glazing_count,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:25],
    }
    with open(os.path.join(REV_DIR, "audit_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(f"[AUDIT r01] SHA={report['asset_sha256'][:12]}... cols={all_cols} stray={len(stray)} "
          f"cams={len(cameras)} bad_lights={len(bad_lights)} SAT4={len(overlaps_4mm)} SAT6={len(overlaps_6mm)} "
          f"blocked_glazing={len(blocked_glazing)}/{ext_glazing_count}", flush=True)
    if overlaps_6mm:
        print("  SAMPLE SAT6:", json.dumps(overlaps_6mm[:8], indent=2), flush=True)
    if blocked_glazing:
        print("  SAMPLE BLOCKED:", json.dumps(blocked_glazing[:8], indent=2), flush=True)
    return sc, report


def setup_world(sc, sun_elev=36.0, sun_rot=145.0, strength=0.16, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("NeutralDaylight")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev)
    sky.sun_rotation = math.radians(sun_rot)
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0


def configure_cycles_metal(sc, samples=48, res_x=1280, res_y=800):
    sc.render.engine = "CYCLES"
    # Headless Metal GPU stalls without GUI windowserver in Blender 5.3.0; M1 Pro CPU + OIDN + fast bounces is crisp & fast.
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.055
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 1
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    print(f"[CYCLES] device={sc.cycles.device} samples={samples} res={res_x}x{res_y}", flush=True)


def render_all(sc):
    configure_cycles_metal(sc, samples=48, res_x=1280, res_y=800)

    cam_d = bpy.data.cameras.new("_audit_cam")
    cam_d.clip_start = 0.08
    cam_d.clip_end = 350.0
    cam = bpy.data.objects.new("_audit_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    # Temporary neutral ground plane for exterior renders ONLY (never saved!)
    me = bpy.data.meshes.new("_audit_gnd")
    bm = bmesh.new()
    s = 260.0
    bm.faces.new([
        bm.verts.new(Vector((CX - s, CY - s, -0.015))),
        bm.verts.new(Vector((CX + s, CY - s, -0.015))),
        bm.verts.new(Vector((CX + s, CY + s, -0.015))),
        bm.verts.new(Vector((CX - s, CY + s, -0.015))),
    ])
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new("_audit_gnd_mat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.19, 0.24, 0.16, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_audit_gnd", me)
    sc.collection.objects.link(gnd)

    def shoot(out_dir, fname, pos_w, tgt_w, lens=28.0, ortho_scale=None):
        cam.location = pos_w
        cam.rotation_euler = (tgt_w - pos_w).to_track_quat("-Z", "Y").to_euler()
        if ortho_scale is not None:
            cam.data.type = "ORTHO"
            cam.data.ortho_scale = ortho_scale
        else:
            cam.data.type = "PERSP"
            cam.data.lens = lens
        sc.render.filepath = os.path.join(out_dir, fname)
        bpy.ops.render.render(write_still=True)

    # 1. EXTERIOR RENDERS (N, S, E, W elevations, 4 hero obliques, 2 entrance closeups, top-down roof ortho)
    ext_shots = [
        ("ext_01_west_meridian_elev.png",   uvz(-46.0, 22.0, 5.2),  uvz(12.0, 22.0, 4.5),  36.0, None, 34.0, 235.0),
        ("ext_02_north_smiley_elev.png",    uvz(22.0,  82.0, 5.8),  uvz(22.0, 32.0, 4.5),  36.0, None, 34.0, 145.0),
        ("ext_03_south_parking_elev.png",   uvz(22.0, -44.0, 5.5),  uvz(22.0, 16.0, 4.2),  34.0, None, 36.0, 215.0),
        ("ext_04_east_fellowship_elev.png", uvz(94.0,  22.0, 6.2),  uvz(36.0, 24.0, 4.2),  36.0, None, 36.0, 125.0),
        ("ext_05_hero_nw_oblique.png",      uvz(-26.0, 64.0, 12.5), uvz(18.0, 28.0, 4.2),  30.0, None, 34.0, 210.0),
        ("ext_06_hero_sw_oblique.png",      uvz(-28.0,-22.0, 11.0), uvz(16.0, 20.0, 4.0),  30.0, None, 36.0, 230.0),
        ("ext_07_hero_se_oblique.png",      uvz(74.0, -16.0, 14.0), uvz(32.0, 24.0, 4.0),  30.0, None, 36.0, 145.0),
        ("ext_08_hero_ne_oblique.png",      uvz(72.0,  72.0, 14.0), uvz(28.0, 30.0, 4.2),  30.0, None, 36.0, 115.0),
        ("ext_09_closeup_west_sanctuary_foyer.png", uvz(-16.5, 31.0, 3.8), uvz(3.5, 31.8, 4.5), 24.0, None, 34.0, 235.0),
        ("ext_10_closeup_south_entrance.png",       uvz(5.5,  -15.5, 2.8), uvz(8.0, -1.5, 2.6), 28.0, None, 36.0, 215.0),
        ("ext_11_top_roof_ortho.png",       Vector((CX, CY, 68.0)), Vector((CX, CY, 0.0)), 35.0, 74.0, 42.0, 165.0),
    ]
    # Optional --shots filter (comma-separated substrings) for fast targeted re-renders
    shot_filter = None
    for idx_a, a in enumerate(sys.argv):
        if a == "--shots" and idx_a + 1 < len(sys.argv):
            shot_filter = [x.strip() for x in sys.argv[idx_a + 1].split(",") if x.strip()]

    def want(fn):
        return (shot_filter is None) or any(k in fn for k in shot_filter)

    for fn, p, t, l, osc, el, rot in ext_shots:
        if not want(fn):
            continue
        setup_world(sc, sun_elev=el, sun_rot=rot, strength=0.16, exposure=0.0)
        shoot(EXT_DIR, fn, p, t, lens=l, ortho_scale=osc)

    # 2. INTERIOR VIEWS (7 key interior shots covering Sanctuary, Balcony, Foyer, Fellowship Hall, Kitchen, Room 101/103, Restroom)
    setup_world(sc, sun_elev=34.0, sun_rot=230.0, strength=0.16, exposure=0.0)
    int_shots = [
        ("int_01_sanctuary_nave_to_chancel.png",   uvz(11.2, 36.9, 1.85), uvz(28.5, 36.9, 2.20), 22.0),
        ("int_02_sanctuary_chancel_to_stained.png",uvz(25.5, 36.9, 2.25), uvz(2.8,  36.9, 4.50), 21.0),
        ("int_03_sanctuary_balcony_av.png",        uvz(7.8,  32.4, 4.65), uvz(24.0, 38.2, 2.60), 22.0),
        ("int_04_main_foyer_skylight.png",         uvz(2.1,  22.2, 1.70), uvz(9.5,  28.2, 2.00), 22.0),
        ("int_05_fellowship_hall_stage.png",       pqz(8.4,   5.2, 2.15), pqz(26.5, 10.5, 1.95), 22.0),
        ("int_06_commercial_kitchen_passthrough.png", pqz(1.8, 6.8, 1.80), pqz(7.4,  2.8, 1.45), 21.0),
        ("int_07_room_101_103_forum.png",          uvz(1.2,   4.0, 1.75), uvz(5.6,  13.2, 1.35), 21.0),
        ("int_08_ada_restroom.png",                uvz(28.9, 25.0, 1.68), uvz(30.2, 29.8, 1.25), 19.0),
    ]
    for fn, p, t, l in int_shots:
        if not want(fn):
            continue
        shoot(INT_DIR, fn, p, t, lens=l)

    if not want("int_00_floorplan_cutaway.png"):
        print("[RENDER r01] Selected renders complete!", flush=True)
        return

    # 3. FLOOR PLAN CUTAWAY RENDER (temporarily hide roofs & flat ceilings above Z=2.9 m using boolean/hide on roof mesh!)
    roof_ob = bpy.data.objects.get("Ext_Roofs_Metal_HVAC")
    if roof_ob:
        roof_ob.hide_render = True
    # Also hide ceiling/truss faces above Z = 2.85 m in a temporary copy of Int_Floors_Ceilings_Trusses & Ext_Limestone_Shell
    fc_ob = bpy.data.objects.get("Int_Floors_Ceilings_Trusses")
    if fc_ob:
        bm = bmesh.new()
        bm.from_mesh(fc_ob.data)
        kill = [f for f in bm.faces if f.calc_center_median().z > 2.65]
        bmesh.ops.delete(bm, geom=kill, context="FACES")
        bm.to_mesh(fc_ob.data)
        bm.free()
    shell_ob = bpy.data.objects.get("Ext_Limestone_Shell")
    if shell_ob:
        bm = bmesh.new()
        bm.from_mesh(shell_ob.data)
        kill = [f for f in bm.faces if f.calc_center_median().z > 3.65]
        bmesh.ops.delete(bm, geom=kill, context="FACES")
        bm.to_mesh(shell_ob.data)
        bm.free()
    part_ob = bpy.data.objects.get("Int_Partitions_Doors_Balcony")
    if part_ob:
        bm = bmesh.new()
        bm.from_mesh(part_ob.data)
        kill = [f for f in bm.faces if f.calc_center_median().z > 2.95]
        bmesh.ops.delete(bm, geom=kill, context="FACES")
        bm.to_mesh(part_ob.data)
        bm.free()
    fix_ob = bpy.data.objects.get("Int_Light_Fixtures")
    if fix_ob:
        fix_ob.hide_render = True
    setup_world(sc, sun_elev=48.0, sun_rot=155.0, strength=0.18, exposure=0.0)
    shoot(INT_DIR, "int_00_floorplan_cutaway.png", Vector((CX - 2.0, CY - 22.0, 52.0)), Vector((CX, CY, 0.5)), lens=35.0)
    print("[RENDER r01] All exterior & interior renders complete!", flush=True)


if __name__ == "__main__":
    sc, rep = run_audit()
    if "--audit-only" not in sys.argv:
        render_all(sc)
