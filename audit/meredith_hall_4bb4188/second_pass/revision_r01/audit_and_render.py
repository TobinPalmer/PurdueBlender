"""
Independent-Grade Audit & Neutral-Daylight Cycles Metal GPU Render Suite
for Rank 164: Virginia C. Meredith Residence Hall (massing_meredith_hall_4bb4188) — revision_r01
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_meredith_hall_4bb4188"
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

# Center of the X-plan footprint for numerical stability in SAT projection & camera framing
CX, CY = -816.50, -121.00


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


def run_audit() -> tuple[bpy.types.Scene, dict]:
    t0 = time.time()
    baseline_bounds = None
    if os.path.exists(BASELINE_ABS):
        bpy.ops.wm.open_mainfile(filepath=BASELINE_ABS)
        mn_b = Vector((1e9, 1e9, 1e9))
        mx_b = Vector((-1e9, -1e9, -1e9))
        for ob in bpy.context.scene.objects:
            if ob.type == "MESH":
                mw = ob.matrix_world
                for v in ob.data.vertices:
                    wp = mw @ v.co
                    mn_b.x = min(mn_b.x, wp.x); mn_b.y = min(mn_b.y, wp.y); mn_b.z = min(mn_b.z, wp.z)
                    mx_b.x = max(mx_b.x, wp.x); mx_b.y = max(mx_b.y, wp.y); mx_b.z = max(mx_b.z, wp.z)
        baseline_bounds = {
            "x": [round(mn_b.x, 4), round(mx_b.x, 4)],
            "y": [round(mn_b.y, 4), round(mx_b.y, 4)],
            "z": [round(mn_b.z, 4), round(mx_b.z, 4)],
        }

    bpy.ops.wm.open_mainfile(filepath=ASSET_ABS)
    sc = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    if col is None:
        raise RuntimeError(f"Missing collection {COL_NAME}")

    all_cols = [c.name for c in bpy.data.collections]
    col_objs = list(col.objects)
    col_names = {o.name for o in col_objs}
    stray = [o.name for o in sc.objects if o.name not in col_names]
    meshes = [o for o in col_objs if o.type == "MESH"]
    lights = [o for o in col_objs if o.type == "LIGHT"]
    cameras = [o for o in col_objs if o.type == "CAMERA"]
    empties = [o for o in col_objs if o.type == "EMPTY"]

    root = bpy.data.objects.get(ROOT_NAME)
    bad_lights = [
        o.name for o in lights
        if o.visible_camera or o.visible_glossy or o.visible_transmission
    ]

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
            mn.x = min(mn.x, wp.x); mn.y = min(mn.y, wp.y); mn.z = min(mn.z, wp.z)
            mx.x = max(mx.x, wp.x); mx.y = max(mx.y, wp.y); mx.z = max(mx.z, wp.z)
            om.x = min(om.x, wp.x); om.y = min(om.y, wp.y); om.z = min(om.z, wp.z)
            ox.x = max(ox.x, wp.x); ox.y = max(ox.y, wp.y); ox.z = max(ox.z, wp.z)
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

    # Exact SAT coplanar diff-material overlap check (4mm & 6mm)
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
            xs = [q[0] for q in p2]; ys = [q[1] for q in p2]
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

    # Exact BVH blocked exterior glazing check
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
            if not any(k in hm_l for k in ("mullion", "frame", "shade", "blind", "aluminum", "metal", "steel")):
                blocked_glazing.append({
                    "glass_obj": obn, "glass_mat": matn,
                    "hit_obj": hob, "hit_mat": hmat,
                    "dist_m": round(hit_dist, 4),
                    "pos_xyz": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                })

    report = {
        "building_id": ASSET_ID,
        "building_name": "Virginia C. Meredith Residence Hall (MRDH)",
        "rank": 164,
        "revision": "revision_r01",
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": sha256_file(ASSET_ABS),
        "scene_name": sc.name,
        "scene_match": sc.name == SCENE_NAME,
        "collections": all_cols,
        "sole_collection_match": all_cols == [COL_NAME],
        "root_name": root.name if root else None,
        "root_location": [round(c, 6) for c in root.location] if root else None,
        "object_count": len(col_objs),
        "mesh_count": len(meshes),
        "empty_count": len(empties),
        "camera_count": len(cameras),
        "stray_objects": stray,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "material_count": len(bpy.data.materials),
        "lights": {
            "count": len(lights),
            "types": sorted({o.data.type for o in lights}),
            "bad_visible_lights": bad_lights,
            "min_energy": round(min((o.data.energy for o in lights), default=0.0), 2),
            "max_energy": round(max((o.data.energy for o in lights), default=0.0), 2),
        },
        "packed_images": packed_images,
        "unpacked_images": unpacked_images,
        "external_fonts": external_fonts,
        "external_libs": external_libs,
        "world_bounds": {
            "x": [round(mn.x, 4), round(mx.x, 4)],
            "y": [round(mn.y, 4), round(mx.y, 4)],
            "z": [round(mn.z, 4), round(mx.z, 4)],
            "dx": round(mx.x - mn.x, 4),
            "dy": round(mx.y - mn.y, 4),
            "dz": round(mx.z - mn.z, 4),
        },
        "baseline_bounds": baseline_bounds,
        "non_ground_diff_mat_coplanar_4mm": len(overlaps_4mm),
        "non_ground_diff_mat_coplanar_6mm": len(overlaps_6mm),
        "coplanar_samples": overlaps_6mm[:30],
        "exterior_glazing_tris_checked": ext_glazing_count,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:30],
        "meshes": mesh_info,
        "audit_seconds": round(time.time() - t0, 2),
        "renders_exterior": [],
        "renders_interior": [],
    }
    print(f"[AUDIT MRDH r01] SHA={report['asset_sha256'][:16]}... objs={report['object_count']} "
          f"meshes={report['mesh_count']} stray={len(stray)} cams={len(cameras)} "
          f"bad_lights={len(bad_lights)} imgs={len(packed_images)+len(unpacked_images)} "
          f"fonts={len(external_fonts)} libs={len(external_libs)} "
          f"SAT4={len(overlaps_4mm)} SAT6={len(overlaps_6mm)} "
          f"blocked_glazing={len(blocked_glazing)}/{ext_glazing_count} ({report['audit_seconds']}s)", flush=True)
    if overlaps_6mm:
        from collections import Counter
        pairs = Counter((min(o["mat_a"], o["mat_b"]), max(o["mat_a"], o["mat_b"])) for o in overlaps_6mm)
        print("  COPLANAR PAIRS:", dict(pairs), flush=True)
        print("  COPLANAR SAMPLES:", json.dumps(overlaps_6mm[:12], indent=2), flush=True)
    if blocked_glazing:
        print("  BLOCKED GLAZING SAMPLES:", json.dumps(blocked_glazing[:10], indent=2), flush=True)
    return sc, report


def setup_world(sc, sun_elev=36.0, sun_rot=145.0, strength=0.16, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("_MRDH_AuditSky")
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


def configure_cycles(sc, samples=48, res_x=1280, res_y=800, use_gpu=False):
    sc.render.engine = "CYCLES"
    if use_gpu:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        gpu_found = False
        for d in prefs.devices:
            if d.type == "METAL":
                d.use = True
                gpu_found = True
            else:
                d.use = False
        sc.cycles.device = "GPU" if gpu_found else "CPU"
    else:
        sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_min_samples = 8
    sc.cycles.adaptive_threshold = 0.042
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.use_persistent_data = True
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    print(f"[CYCLES] device={sc.cycles.device} samples={samples} min=8 res={res_x}x{res_y}", flush=True)


def render_suite(sc, report: dict, do_ext: bool = True, do_int: bool = True, shot_filter: set[str] | None = None):
    configure_cycles(sc, samples=48, res_x=1280, res_y=800, use_gpu=False)

    cam_d = bpy.data.cameras.new("_audit_cam")
    cam_d.clip_start = 0.08
    cam_d.clip_end = 500.0
    cam = bpy.data.objects.new("_audit_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    # Temporary neutral campus lawn/ground plane ONLY for exterior renders (never saved!)
    me = bpy.data.meshes.new("_audit_gnd")
    bm = bmesh.new()
    s = 220.0
    bm.faces.new([
        bm.verts.new(Vector((CX - s, CY - s, -0.02))),
        bm.verts.new(Vector((CX + s, CY - s, -0.02))),
        bm.verts.new(Vector((CX + s, CY + s, -0.02))),
        bm.verts.new(Vector((CX - s, CY + s, -0.02))),
    ])
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new("_audit_gnd_mat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.20, 0.14, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_audit_gnd", me)
    sc.collection.objects.link(gnd)

    def shoot(out_dir: str, fname: str, pos, tgt, lens=28.0, ortho_scale=None):
        cam.location = Vector(pos)
        direction = Vector(tgt) - cam.location
        if abs(direction.normalized().z) > 0.999:
            cam.rotation_euler = (0.0, 0.0, 0.0)
        else:
            cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        if ortho_scale is not None:
            cam.data.type = "ORTHO"
            cam.data.ortho_scale = ortho_scale
        else:
            cam.data.type = "PERSP"
            cam.data.lens = lens
        path = os.path.join(out_dir, fname)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        return os.path.relpath(path, start=os.getcwd())

    # ------------------------------------------------------------------
    # 1. EXTERIOR RENDERS (11 views: 4 obliques, 4 elevations, 2 closeups, 1 roof ortho)
    # ------------------------------------------------------------------
    ext_shots = [
        # (filename, pos, tgt, lens, ortho_scale, sun_elev, sun_rot)
        ("ext_01_sw_west_hero.png",    (CX - 98, CY - 62, 23.0), (CX - 2, CY - 2, 6.5),  26.5, None, 35.0, 125.0),
        ("ext_02_nw_hero_oblique.png", (CX - 92, CY + 66, 25.0), (CX - 2, CY + 2, 6.5),  26.5, None, 35.0, 55.0),
        ("ext_03_se_hero_oblique.png", (CX + 92, CY - 66, 25.0), (CX + 2, CY - 2, 6.5),  26.5, None, 36.0, 225.0),
        ("ext_04_ne_hero_oblique.png", (CX + 90, CY + 68, 25.0), (CX + 2, CY + 2, 6.5),  26.5, None, 36.0, 310.0),
        ("ext_05_west_elevation.png",  (CX - 118, CY, 11.0),     (CX, CY, 8.0),          40.0, None, 34.0, 115.0),
        ("ext_06_south_elevation.png", (CX, CY - 118, 11.0),     (CX, CY, 8.0),          40.0, None, 36.0, 170.0),
        ("ext_07_east_elevation.png",  (CX + 118, CY, 11.0),     (CX, CY, 8.0),          40.0, None, 36.0, 255.0),
        ("ext_08_north_elevation.png", (CX, CY + 118, 11.0),     (CX, CY, 8.0),          40.0, None, 34.0, 15.0),
        ("ext_09_west_porch_closeup.png", (-854.5, -130.5, 4.2), (-835.2, -120.8, 3.2),  34.0, None, 32.0, 125.0),
        ("ext_10_wing_end_closeup.png",   (-878.5, -182.0, 8.5), (-858.0, -162.5, 7.2),  34.0, None, 35.0, 135.0),
        ("ext_11_topdown_roof_ortho.png", (CX, CY, 160.0),       (CX, CY, 14.0),         35.0, 175.0, 42.0, 145.0),
    ]
    if do_ext:
        report["renders_exterior"] = [
            os.path.relpath(os.path.join(EXT_DIR, s[0]), start=os.getcwd()) for s in ext_shots
        ]
        for fn, pos, tgt, lens, ortho, el, rot in ext_shots:
            if shot_filter and fn not in shot_filter:
                continue
            t_s = time.time()
            setup_world(sc, sun_elev=el, sun_rot=rot, strength=0.16, exposure=0.0)
            shoot(EXT_DIR, fn, pos, tgt, lens=lens, ortho_scale=ortho)
            print(f"  [EXT] {fn} ({time.time() - t_s:.1f}s)", flush=True)

    # Remove ground plane for clean interior & cutaway renders
    bpy.data.objects.remove(gnd, do_unlink=True)

    if not do_int:
        return
    report["renders_interior"] = []

    # ------------------------------------------------------------------
    # 2. FLOOR CUTAWAY RENDERS (F1, F2, F3, F4 — clean open-top isometric!)
    # ------------------------------------------------------------------
    def set_cutaway_floor(target_floor: int | None):
        for ob in bpy.data.collections[COL_NAME].objects:
            if ob.type != "MESH":
                continue
            name = ob.name
            if target_floor is None:
                ob.hide_render = False
                continue
            if name == "MRDH_Roof_and_Penthouse":
                ob.hide_render = True
                continue
            if name == "MRDH_Porch_and_Stoops":
                ob.hide_render = (target_floor != 1)
                continue
            # Per-floor meshes: MRDH_{Kind}_F{k}
            fnum = None
            for k in (1, 2, 3, 4):
                if name.endswith(f"_F{k}"):
                    fnum = k
                    break
            if fnum is None:
                ob.hide_render = False
            elif fnum > target_floor:
                ob.hide_render = True
            elif fnum == target_floor and name.startswith("MRDH_Ceiling_"):
                ob.hide_render = True
            else:
                ob.hide_render = False

    setup_world(sc, sun_elev=48.0, sun_rot=135.0, strength=0.16, exposure=0.0)
    cutaway_fnames = [f"int_0{k}_cutaway_F{k}.png" for k in (1, 2, 3, 4)]
    for k, z_tgt in ((1, 1.5), (2, 5.2), (3, 8.6), (4, 12.0)):
        fn = f"int_0{k}_cutaway_F{k}.png"
        if shot_filter and fn not in shot_filter:
            continue
        t_s = time.time()
        set_cutaway_floor(k)
        shoot(INT_DIR, fn, (CX - 84, CY - 84, z_tgt + 92.0), (CX, CY, z_tgt), lens=27.5)
        print(f"  [CUTAWAY] {fn} ({time.time() - t_s:.1f}s)", flush=True)

    # Restore full building visibility for enclosed eye-level interior renders!
    set_cutaway_floor(None)

    # ------------------------------------------------------------------
    # 3. ENCLOSED EYE-LEVEL INTERIOR RENDERS (8 hero spaces across F1 & F2!)
    # ------------------------------------------------------------------
    configure_cycles(sc, samples=48, res_x=1280, res_y=800, use_gpu=False)
    setup_world(sc, sun_elev=34.0, sun_rot=145.0, strength=0.16, exposure=0.0)

    # Compute exact world points inside SW wing F2 dorm room & corridor & bathroom!
    # SW wing tip_mid = (-861.528, -166.718), s_dir = (-0.7063, -0.7079), t_dir = (+0.7079, -0.7063)
    sw_tip = Vector((-861.528, -166.718, 0.0))
    sw_s = Vector((-0.7063, -0.7079, 0.0))
    sw_t = Vector((+0.7079, -0.7063, 0.0))
    def sw_pt(s, t, z):
        p = sw_tip + sw_s * s + sw_t * t
        return (p.x, p.y, z)

    int_shots = [
        # F1 Main Lobby & Oak/Limestone Front Desk with "MEREDITH HALL" feature wall
        ("int_05_f1_lobby_front_desk.png",   (-832.8, -124.2, 1.85), (-822.2, -120.5, 1.65), 22.0),
        # F1 South Grand Main Lounge with Indiana Limestone Fireplace & sunny South windows
        ("int_06_f1_grand_main_lounge.png",  (-827.2, -139.8, 1.80), (-815.0, -132.5, 1.55), 21.0),
        # F1 North Music/Piano Room (Baby Grand Piano) looking East into Media Room
        ("int_07_f1_piano_and_media.png",    (-827.4, -108.8, 1.75), (-818.5, -104.8, 1.25), 22.0),
        # F1 East Retail Dining Cafe ("Sushi Boss / 1Bowl") & sunny cafe seating
        ("int_08_f1_dining_cafe.png",        (-796.5, -129.0, 1.85), (-803.8, -119.5, 1.45), 21.0),
        # F2 West Front-Lawn Overlook Lounge & study bar
        ("int_09_f2_west_overlook_lounge.png", (-822.2, -116.2, 5.55), (-832.2, -123.5, 5.10), 21.0),
        # F2 Traditional Double Dorm Room (SW Wing Bay 3, Left side: s in [-15.5, -11.8], t in [+1.29, +6.15])
        ("int_10_f2_dorm_room_double.png",   sw_pt(-14.9, 1.75, 5.45), sw_pt(-12.9, 5.40, 4.95), 20.0),
        # F2 Double-Loaded Residential Wing Corridor (SW Wing looking down corridor)
        ("int_11_f2_wing_corridor.png",      sw_pt(-35.5, 0.0, 5.50),  sw_pt(-8.0, 0.0, 5.30),   22.0),
        # F2 Communal Wing Restroom (SW Wing Bays 8-9 Right side: s in [-37.6, -30.4], t in [-6.15, -1.29])
        ("int_12_f2_community_restroom.png", sw_pt(-31.1, -2.55, 5.45), sw_pt(-36.2, -3.50, 5.10), 20.0),
    ]
    report["renders_interior"] = [
        os.path.relpath(os.path.join(INT_DIR, fn), start=os.getcwd())
        for fn in cutaway_fnames + [s[0] for s in int_shots]
    ]
    for fn, pos, tgt, lens in int_shots:
        if shot_filter and fn not in shot_filter:
            continue
        t_s = time.time()
        shoot(INT_DIR, fn, pos, tgt, lens=lens)
        print(f"  [INT] {fn} ({time.time() - t_s:.1f}s)", flush=True)


if __name__ == "__main__":
    meta_path = os.path.join(REV_DIR, "metadata.json")
    ext_only = "--ext-only" in sys.argv
    int_only = "--int-only" in sys.argv
    audit_only = "--audit-only" in sys.argv
    shot_filter = None
    for a in sys.argv:
        if a.startswith("--shots="):
            shot_filter = set(x.strip() for x in a.split("=", 1)[1].split(",") if x.strip())

    if ext_only or int_only:
        bpy.ops.wm.open_mainfile(filepath=ASSET_ABS)
        sc = bpy.context.scene
        if os.path.exists(meta_path):
            with open(meta_path, encoding="utf-8") as f:
                report = json.load(f)
        else:
            report = {"renders_exterior": [], "renders_interior": []}
        render_suite(sc, report, do_ext=ext_only, do_int=int_only, shot_filter=shot_filter)
        if os.path.exists(meta_path):
            with open(meta_path, encoding="utf-8") as f:
                cur = json.load(f)
            if ext_only:
                cur["renders_exterior"] = report["renders_exterior"]
            if int_only:
                cur["renders_interior"] = report["renders_interior"]
            report = cur
    else:
        sc, report = run_audit()
        if not audit_only:
            render_suite(sc, report, do_ext=True, do_int=True, shot_filter=shot_filter)

    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"[DONE] Wrote {meta_path}", flush=True)
