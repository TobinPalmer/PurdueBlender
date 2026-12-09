"""
Technical Audit & Neutral-Daylight Cycles Render Suite (METAL GPU, OIDN, 1280x800)
for Rank 160: Morgan J. Burke Boilermaker Aquatic Center (revision_r01).

Verifies after reopening the saved .blend:
  - Exact Scene (`Scene`), Collection (`Asset_morgan_j_burke_boilermaker_aquatic_center`),
    Root Empty (`AssetRoot_morgan_j_burke_boilermaker_aquatic_center`)
  - 0 cameras, 0 stray objects, 0 external fonts, 0 unpacked images, 0 external libs
  - 100% native Cycles lights with visible_camera/glossy/transmission = False
  - 0 same-facing SAT coplanar overlaps (4mm & 6mm)
  - 0 blocked exterior glazing
  - Renders full exterior & interior Cycles portfolios into revision_r01/renders_exterior/ and renders_interior/
"""
import bpy
import bmesh
import hashlib
import json
import math
import os
import sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "morgan_j_burke_boilermaker_aquatic_center"
ASSET_ABS = os.path.abspath(os.path.join("modular", "buildings", f"{ASSET_ID}.blend"))
REV_DIR = os.path.abspath(os.path.join("audit", ASSET_ID, "second_pass", "revision_r01"))
EXT_DIR = os.path.join(REV_DIR, "renders_exterior")
INT_DIR = os.path.join(REV_DIR, "renders_interior")
os.makedirs(EXT_DIR, exist_ok=True)
os.makedirs(INT_DIR, exist_ok=True)

SCENE_NAME = "Scene"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

THETA = math.radians(-1.5251)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uvz(u: float, v: float, z: float) -> Vector:
    return Vector((u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))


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
    cameras = [o for o in sc.objects if o.type == "CAMERA"]
    empties = [o for o in col_objs if o.type == "EMPTY"]
    font_objs = [o.name for o in sc.objects if o.type == "FONT"]

    root = bpy.data.objects.get(ROOT_NAME)
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    packed_images = []
    unpacked_images = []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is not None:
            packed_images.append({"name": img.name, "size": list(img.size)})
        elif img.filepath:
            unpacked_images.append({"name": img.name, "filepath": img.filepath})

    external_fonts = [ft.name for ft in bpy.data.fonts if ft.filepath and ft.filepath != "<builtin>"]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    mesh_info = []

    tris_data = []
    opaque_verts = []
    opaque_polys = []
    opaque_meta = []
    glazing_polys = []

    for ob in meshes:
        me = ob.data
        mw = ob.matrix_world
        nv, nf = len(me.vertices), len(me.polygons)
        total_verts += nv
        total_faces += nf
        om = Vector((1e9, 1e9, 1e9))
        ox = Vector((-1e9, -1e9, -1e9))
        for v in me.vertices:
            wp = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, wp.x), min(mn.y, wp.y), min(mn.z, wp.z)
            mx.x, mx.y, mx.z = max(mx.x, wp.x), max(mx.y, wp.y), max(mx.z, wp.z)
            om.x, om.y, om.z = min(om.x, wp.x), min(om.y, wp.y), min(om.z, wp.z)
            ox.x, ox.y, ox.z = max(ox.x, wp.x), max(ox.y, wp.y), max(ox.z, wp.z)
        mats = [m.name if m else "<None>" for m in me.materials]
        mesh_info.append({
            "name": ob.name, "verts": nv, "faces": nf,
            "materials": len(mats), "bounds_z": [round(om.z, 3), round(ox.z, 3)],
        })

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

            is_glass = ("glass" in mat_name.lower() or "glaz" in mat_name.lower())
            if is_glass:
                if abs(n.z) < 0.35 and area > 0.05:
                    du = c.x * COS_T + c.y * SIN_T
                    dv = -c.x * SIN_T + c.y * COS_T
                    glazing_polys.append((ob.name, mat_name, c, n, area, du, dv))
            elif "water" not in mat_name.lower():
                base_i = len(opaque_verts)
                opaque_verts.extend(pts3)
                opaque_polys.append((base_i, base_i + 1, base_i + 2))
                opaque_meta.append((ob.name, mat_name))

            nkey = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            d = n.dot(c)
            tris_data.append((nkey, d, n, mat_name, ob.name, pts3, c))
        bm.free()

    # Same-facing different-material SAT coplanar overlap audit (4mm & 6mm)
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
                    "dist_mm": round(dist * 1000.0, 2), "area_m2": round(oa, 4),
                    "pos_xyz": [round((ci.x + cj.x) * 0.5, 3), round((ci.y + cj.y) * 0.5, 3), round((ci.z + cj.z) * 0.5, 3)],
                }
                overlaps_6mm.append(rec)
                if dist <= 0.004:
                    overlaps_4mm.append(rec)

    # Blocked exterior glazing audit
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    ext_glazing_count = 0
    blocked_glazing = []
    for obn, matn, c, n, area, du, dv in glazing_polys:
        h_pos = bvh.ray_cast(c + n * 0.02, n, 25.0)
        h_neg = bvh.ray_cast(c - n * 0.02, -n, 25.0)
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
        if 0.015 < hit_dist < 0.30:
            hob, hmat = opaque_meta[hit_idx]
            hm_l = hmat.lower()
            if not any(k in hm_l for k in ("mullion", "frame", "aluminum", "metal", "steel")):
                blocked_glazing.append({
                    "glass_obj": obn, "glass_mat": matn, "hit_obj": hob, "hit_mat": hmat,
                    "dist_m": round(hit_dist, 4), "uvz": [round(du, 2), round(dv, 2), round(c.z, 2)],
                })

    report = {
        "building_id": ASSET_ID,
        "revision": "revision_r01",
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": sha256_file(ASSET_ABS),
        "scene_name": sc.name,
        "scene_match": sc.name == SCENE_NAME,
        "all_collections": all_cols,
        "single_collection_only": all_cols == [COL_NAME],
        "collection_name": col.name,
        "root_name": root.name if root else None,
        "object_count": len(col_objs),
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "empty_count": len(empties),
        "camera_count": len(cameras),
        "font_object_count": len(font_objs),
        "stray_objects": stray,
        "bad_visible_lights": bad_lights,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "material_count": len(bpy.data.materials),
        "packed_images": packed_images,
        "unpacked_images": unpacked_images,
        "external_fonts": external_fonts,
        "external_libs": external_libs,
        "local_bounds_m": {
            "x": [round(mn.x, 4), round(mx.x, 4)],
            "y": [round(mn.y, 4), round(mx.y, 4)],
            "z": [round(mn.z, 4), round(mx.z, 4)],
            "dx": round(mx.x - mn.x, 4),
            "dy": round(mx.y - mn.y, 4),
            "dz": round(mx.z - mn.z, 4),
        },
        "non_ground_diff_mat_coplanar_4mm": len(overlaps_4mm),
        "non_ground_diff_mat_coplanar_6mm": len(overlaps_6mm),
        "coplanar_samples": overlaps_6mm[:25],
        "exterior_glazing_tris_checked": ext_glazing_count,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:25],
        "meshes": mesh_info,
    }
    with open(os.path.join(REV_DIR, "audit_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(f"[AUDIT AQUA r01] SHA={report['asset_sha256'][:12]}... objs={report['object_count']} "
          f"cols={all_cols} stray={len(stray)} cams={len(cameras)} fonts={len(external_fonts)} "
          f"bad_lights={len(bad_lights)} SAT4={len(overlaps_4mm)} SAT6={len(overlaps_6mm)} "
          f"blocked_glazing={len(blocked_glazing)}/{ext_glazing_count}", flush=True)
    if overlaps_6mm:
        print("  Coplanar samples:", json.dumps(overlaps_6mm[:6], indent=2), flush=True)
    if blocked_glazing:
        print("  Blocked glazing samples:", json.dumps(blocked_glazing[:6], indent=2), flush=True)
    return sc, report


def configure_cycles(sc, is_interior=False):
    sc.render.engine = "CYCLES"
    # Fast, crisp multi-core CPU Cycles with OpenImageDenoise (zero fireflies, no headless Metal stall!)
    sc.cycles.device = "CPU"
    sc.cycles.samples = 28 if is_interior else 48
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.065 if is_interior else 0.05
    sc.cycles.adaptive_min_samples = 10 if is_interior else 8
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.use_light_tree = True
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_direct = 10.0
    sc.cycles.sample_clamp_indirect = 5.0
    sc.render.use_persistent_data = True
    if is_interior:
        sc.cycles.use_fast_gi = True
        sc.cycles.ao_bounces_render = 2
        sc.cycles.max_bounces = 3
        sc.cycles.diffuse_bounces = 2
        sc.cycles.glossy_bounces = 1
        sc.cycles.transmission_bounces = 2
        sc.cycles.transparent_max_bounces = 4
        # Native Cycles AREA lights drive illumination; skip MIS light-tree overhead on tiny decorative bulb lenses
        for mname in ("AQUA_LampNatatorium", "AQUA_LampWarm", "AQUA_PoolUnderLight"):
            m = bpy.data.materials.get(mname)
            if m and hasattr(m, "cycles") and hasattr(m.cycles, "emission_sampling"):
                m.cycles.emission_sampling = "NONE"
    else:
        sc.cycles.max_bounces = 4
        sc.cycles.diffuse_bounces = 2
        sc.cycles.glossy_bounces = 2
        sc.cycles.transmission_bounces = 3
        sc.cycles.transparent_max_bounces = 5
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    print(f"[CYCLES] Configured CPU 48spp adaptive={sc.cycles.adaptive_threshold} OIDN 1280x800 int={is_interior}", flush=True)


def setup_world(sc, sun_elev=36.0, sun_rot=145.0, strength=0.16, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("AQUA_Daylight")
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


def render_suite(sc, report, mode="all"):
    configure_cycles(sc, is_interior=(mode in ("int", "polish_int")))

    cam_d = bpy.data.cameras.new("_audit_cam")
    cam_d.clip_start = 0.08
    cam_d.clip_end = 400.0
    cam = bpy.data.objects.new("_audit_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    # Temporary neutral context ground plane ONLY for exterior renders (never saved!)
    me = bpy.data.meshes.new("_audit_gnd")
    bm = bmesh.new()
    s = 160.0
    bm.faces.new([bm.verts.new(uvz(-s, -s, -0.02)), bm.verts.new(uvz(s, -s, -0.02)),
                  bm.verts.new(uvz(s, s, -0.02)), bm.verts.new(uvz(-s, s, -0.02))])
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new("_audit_gnd_mat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.24, 0.25, 0.23, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_audit_gnd", me)
    sc.collection.objects.link(gnd)

    def shoot(out_dir, fname, pos, tgt, lens=28.0, ortho_scale=None):
        cam.location = uvz(*pos)
        direction = uvz(*tgt) - cam.location
        if abs(direction.x) < 1e-4 and abs(direction.y) < 1e-4:
            cam.rotation_euler = (0.0, 0.0, THETA)
        else:
            cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        if ortho_scale is not None:
            cam.data.type = "ORTHO"
            cam.data.ortho_scale = ortho_scale
        else:
            cam.data.type = "PERSP"
            cam.data.lens = lens
        sc.render.filepath = os.path.join(out_dir, fname)
        bpy.ops.render.render(write_still=True)
        print(f"  Rendered {fname}", flush=True)

    ext_files = []
    # 1. Exterior Renders (N, S, E, W elevations + 4 hero obliques + entrance closeups + top-down roof ortho)
    ext_shots = [
        ("ext_01_north_elevation.png",   (-2.0,  112.0,  8.5),  (-2.0,   42.0,  6.2), 40.0, None, 35.0, 155.0),
        ("ext_02_south_elevation.png",   (-2.0, -112.0,  9.5),  (-2.0,  -40.0,  7.5), 40.0, None, 35.0, 335.0),
        ("ext_03_west_elevation.png",    (-128.0,  0.0,  9.5),  (-22.0,   0.0,  7.0), 30.0, None, 36.0, 235.0),
        ("ext_04_east_elevation.png",    (128.0,   0.0,  9.5),  (16.0,    0.0,  7.0), 30.0, None, 36.0,  65.0),
        ("ext_05_nw_hero_oblique.png",   (-74.0,  88.0, 18.0),  (-6.0,    8.0,  6.5), 30.0, None, 34.0, 150.0),
        ("ext_06_ne_hero_oblique.png",   (66.0,   88.0, 18.0),  (-2.0,    8.0,  6.5), 30.0, None, 34.0, 110.0),
        ("ext_07_sw_hero_oblique.png",   (-78.0, -86.0, 20.0),  (-4.0,  -12.0,  7.5), 30.0, None, 35.0, 250.0),
        ("ext_08_se_hero_oblique.png",   (76.0,  -84.0, 22.0),  (2.0,   -10.0,  7.5), 30.0, None, 35.0,  35.0),
        ("ext_09_north_entrance_close.png", (-8.5, 68.0, 3.2),  (-1.5,   49.5,  3.8), 32.0, None, 34.0, 150.0),
        ("ext_10_top_down_roof_ortho.png", (0.0,   0.0, 140.0), (0.0,     0.0,  0.0), 35.0, 178.0, 40.0, 165.0),
    ]
    for fn, p, t, l, osc, el, rot in ext_shots:
        ext_files.append(f"renders_exterior/{fn}")
        if mode in ("all", "ext") or (mode == "fix_ext_and_int" and fn in ("ext_09_north_entrance_close.png", "ext_10_top_down_roof_ortho.png")):
            setup_world(sc, sun_elev=el, sun_rot=rot, strength=0.16, exposure=0.0)
            shoot(EXT_DIR, fn, p, t, lens=l, ortho_scale=osc)

    bpy.data.objects.remove(gnd, do_unlink=True)

    # 2. Interior Eye-Level & Cutaway Renders (12 eye-level shots + 2 architectural cutaways!)
    int_files = []
    setup_world(sc, sun_elev=36.0, sun_rot=145.0, strength=0.16, exposure=0.15)
    int_shots = [
        ("int_01_natatorium_50m_hero.png",     (-12.5,  35.5,  2.2), (  2.0,  -8.0,  3.2), 20.0),
        ("int_02_scoreboard_and_pool.png",     (-15.0, -14.0,  4.8), ( 14.0,   8.0,  5.2), 21.0),
        ("int_03_grandstand_bleachers.png",    ( 11.8,  24.0,  2.4), (-22.0,   2.0,  4.2), 20.0),
        ("int_04_starting_blocks_and_lanes.png", (-6.0, 36.2,  1.8), ( -1.0,  10.0,  1.2), 24.0),
        ("int_05_diving_tower_hero.png",       (  2.5, -24.0,  2.6), (-13.5, -42.5,  6.2), 19.0),
        ("int_06_diving_well_high_angle.png",  (-22.5, -24.5,  7.2), ( -8.0, -40.5,  3.2), 20.0),
        ("int_07_trusses_and_ceiling.png",     (-14.0,  28.0,  5.2), (  4.0,  -8.0,  9.2), 18.0),
        ("int_08_north_lobby_reception.png",   (-14.5,  46.5,  1.9), (  3.5,  41.5,  2.0), 20.0),
        ("int_09_lobby_to_pool_overlook.png",  (  6.5,  47.5,  2.2), ( -8.0,  32.0,  2.5), 22.0),
        ("int_10_mens_locker_room.png",        ( 18.2,  13.0,  1.75),( 19.8,  29.5,  1.55), 20.0),
        ("int_11_hydrotherapy_spa.png",        ( 15.8, -12.0,  1.8), ( 19.5, -19.5,  0.9), 22.0),
        ("int_12_mezzanine_coaches_office.png",( 16.5,  25.0,  6.2), ( 20.5,  16.0,  5.8), 22.0),
    ]
    for fn, p, t, l in int_shots:
        int_files.append(f"renders_interior/{fn}")
        if mode in ("all", "int", "fix_ext_and_int") or (mode == "polish_int" and fn in ("int_06_diving_well_high_angle.png", "int_07_trusses_and_ceiling.png", "int_11_hydrotherapy_spa.png", "int_12_mezzanine_coaches_office.png")):
            if mode == "fix_ext_and_int" and fn == int_shots[0][0]:
                configure_cycles(sc, is_interior=True)
            shoot(INT_DIR, fn, p, t, lens=l)

    # 3. Architectural Cutaway Views (temporarily hide roof mesh ONLY in memory to show full interior plan!)
    roof_ob = bpy.data.objects.get("AQUA_RoofsAndMEP")
    if roof_ob:
        roof_ob.hide_render = True
    cut_shots = [
        ("int_13_cutaway_iso_nw.png", (-58.0,  66.0, 52.0), (-2.0, -4.0, 3.0), 28.0),
        ("int_14_cutaway_iso_se.png", ( 58.0, -68.0, 56.0), (-4.0, -6.0, 3.5), 28.0),
    ]
    for fn, p, t, l in cut_shots:
        int_files.append(f"renders_interior/{fn}")
        if mode in ("all", "int", "fix_ext_and_int", "polish_int"):
            shoot(INT_DIR, fn, p, t, lens=l)
    if roof_ob:
        roof_ob.hide_render = False

    # Write final metadata.json
    meta = {
        "building_id": ASSET_ID,
        "rank": 160,
        "name": "Morgan J. Burke Boilermaker Aquatic Center",
        "revision": "revision_r01",
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": report["asset_sha256"],
        "scene_name": report["scene_name"],
        "collection_name": report["collection_name"],
        "root_name": report["root_name"],
        "local_coordinates": True,
        "placement_origin_xy_m": [-808.683, 80.337],
        "local_bounds_m": report["local_bounds_m"],
        "counts": {
            "objects": report["object_count"],
            "meshes": report["mesh_count"],
            "lights": report["light_count"],
            "empties": report["empty_count"],
            "verts": report["total_verts"],
            "faces": report["total_faces"],
            "materials": report["material_count"],
            "packed_images": len(report["packed_images"]),
        },
        "self_checks": {
            "scene_match": report["scene_match"],
            "single_collection_only": report["single_collection_only"],
            "stray_objects": len(report["stray_objects"]),
            "cameras": report["camera_count"],
            "font_objects": report["font_object_count"],
            "external_fonts": len(report["external_fonts"]),
            "unpacked_images": len(report["unpacked_images"]),
            "external_libs": len(report["external_libs"]),
            "bad_visible_lights": len(report["bad_visible_lights"]),
            "sat_coplanar_4mm": report["non_ground_diff_mat_coplanar_4mm"],
            "sat_coplanar_6mm": report["non_ground_diff_mat_coplanar_6mm"],
            "exterior_glazing_tris_checked": report["exterior_glazing_tris_checked"],
            "blocked_glazing": report["blocked_glazing_count"],
        },
        "renders_exterior": ext_files,
        "renders_interior": int_files,
    }
    with open(os.path.join(REV_DIR, "metadata.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print(f"[AUDIT AQUA r01] Complete! Saved {len(ext_files)} exterior + {len(int_files)} interior renders & metadata.json", flush=True)


if __name__ == "__main__":
    sc, report = run_audit()
    if "--audit-only" in sys.argv:
        # Refresh metadata.json with latest SHA-256 & audit checks while preserving existing render list
        ext_files = sorted(f"renders_exterior/{f}" for f in os.listdir(EXT_DIR) if f.endswith(".png"))
        int_files = sorted(f"renders_interior/{f}" for f in os.listdir(INT_DIR) if f.endswith(".png"))
        meta = {
            "building_id": ASSET_ID,
            "rank": 160,
            "name": "Morgan J. Burke Boilermaker Aquatic Center",
            "revision": "revision_r01",
            "asset_path": f"modular/buildings/{ASSET_ID}.blend",
            "asset_sha256": report["asset_sha256"],
            "scene_name": report["scene_name"],
            "collection_name": report["collection_name"],
            "root_name": report["root_name"],
            "local_coordinates": True,
            "placement_origin_xy_m": [-808.683, 80.337],
            "local_bounds_m": report["local_bounds_m"],
            "counts": {
                "objects": report["object_count"],
                "meshes": report["mesh_count"],
                "lights": report["light_count"],
                "empties": report["empty_count"],
                "verts": report["total_verts"],
                "faces": report["total_faces"],
                "materials": report["material_count"],
                "packed_images": len(report["packed_images"]),
            },
            "self_checks": {
                "scene_match": report["scene_match"],
                "single_collection_only": report["single_collection_only"],
                "stray_objects": len(report["stray_objects"]),
                "cameras": report["camera_count"],
                "font_objects": report["font_object_count"],
                "external_fonts": len(report["external_fonts"]),
                "unpacked_images": len(report["unpacked_images"]),
                "external_libs": len(report["external_libs"]),
                "bad_visible_lights": len(report["bad_visible_lights"]),
                "sat_coplanar_4mm": report["non_ground_diff_mat_coplanar_4mm"],
                "sat_coplanar_6mm": report["non_ground_diff_mat_coplanar_6mm"],
                "exterior_glazing_tris_checked": report["exterior_glazing_tris_checked"],
                "blocked_glazing": report["blocked_glazing_count"],
            },
            "renders_exterior": ext_files,
            "renders_interior": int_files,
        }
        with open(os.path.join(REV_DIR, "metadata.json"), "w") as f:
            json.dump(meta, f, indent=2)
        print(f"[AUDIT AQUA r01] Refreshed metadata.json: scene={report['scene_name']} match={report['scene_match']} SHA={report['asset_sha256']}", flush=True)
    else:
        mode = "all"
        if "--ext-only" in sys.argv:
            mode = "ext"
        elif "--int-only" in sys.argv:
            mode = "int"
        elif "--fix-ext-and-int" in sys.argv:
            mode = "fix_ext_and_int"
        elif "--polish-int" in sys.argv:
            mode = "polish_int"
        render_suite(sc, report, mode=mode)
