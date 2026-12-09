"""Independent Second-Pass Review (review_r02) Audit & Neutral-Daylight Cycles METAL GPU Probe
for Rank 164: Virginia C. Meredith Residence Hall (MRDH, massing_meredith_hall_4bb4188).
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
EXPECTED_SHA256 = "8eb5f9a30405aac3923c3d37f6d2d393baa8864ddad154619ab7de5a1f93fc1c"
ASSET_ABS = os.path.abspath(os.path.join("modular", "buildings", f"{ASSET_ID}.blend"))
BASELINE_ABS = os.path.abspath(
    os.path.join("audit", ASSET_ID, "second_pass", "baseline", "baseline.blend")
)
REV_DIR = os.path.abspath(os.path.join("audit", ASSET_ID, "second_pass", "review_r02"))
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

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


def wing_frame(p_a, p_b):
    va = Vector((p_a[0], p_a[1], 0.0))
    vb = Vector((p_b[0], p_b[1], 0.0))
    mid = (va + vb) * 0.5
    edge = (vb - va).normalized()
    s_out = Vector((edge.y, -edge.x, 0.0)).normalized()
    return mid, s_out, edge


SW_MID, SW_S, SW_T = wing_frame((-866.21100, -162.04561), (-856.84528, -171.38948))
SE_MID, SE_S, SE_T = wing_frame((-775.45959, -170.92126), (-766.27618, -161.51955))
NE_MID, NE_S, NE_T = wing_frame((-766.47516, -79.88078), (-775.79224, -70.58564))
NW_MID, NW_S, NW_T = wing_frame((-857.38629, -71.10228), (-866.72211, -80.58307))


def wpt(mid, s_out, t_dir, s, t, z):
    p = mid + s_out * s + t_dir * t
    return (p.x, p.y, z)


def run_audit():
    t0 = time.time()
    asset_sha = sha256_file(ASSET_ABS)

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
                    mn_b.x = min(mn_b.x, wp.x)
                    mn_b.y = min(mn_b.y, wp.y)
                    mn_b.z = min(mn_b.z, wp.z)
                    mx_b.x = max(mx_b.x, wp.x)
                    mx_b.y = max(mx_b.y, wp.y)
                    mx_b.z = max(mx_b.z, wp.z)
        baseline_bounds = {
            "file": os.path.basename(BASELINE_ABS),
            "x": [round(mn_b.x, 4), round(mx_b.x, 4)],
            "y": [round(mn_b.y, 4), round(mx_b.y, 4)],
            "z": [round(mn_b.z, 4), round(mx_b.z, 4)],
            "dx": round(mx_b.x - mn_b.x, 4),
            "dy": round(mx_b.y - mn_b.y, 4),
            "dz": round(mx_b.z - mn_b.z, 4),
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
    fonts_objs = [o for o in sc.objects if o.type == "FONT"]
    other_objs = [o.name for o in sc.objects if o.type not in ("MESH", "LIGHT", "CAMERA", "EMPTY")]

    root = bpy.data.objects.get(ROOT_NAME)
    root_loc = [round(c, 6) for c in root.location] if root else None
    root_rot = [round(c, 6) for c in root.rotation_euler] if root else None
    root_scale = [round(c, 6) for c in root.scale] if root else None
    unparented = [
        o.name for o in col_objs
        if o != root and (o.parent is None or o.parent != root)
    ]

    bad_lights = [
        o.name for o in lights
        if o.visible_camera or o.visible_glossy or o.visible_transmission
    ]
    light_summary = {
        "count": len(lights),
        "types": sorted({o.data.type for o in lights}),
        "bad_visible_lights": bad_lights,
        "min_energy": round(min((o.data.energy for o in lights), default=0.0), 2),
        "max_energy": round(max((o.data.energy for o in lights), default=0.0), 2),
    }

    packed_images = []
    unpacked_images = []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is not None:
            packed_images.append({"name": img.name, "size": list(img.size)})
        elif img.filepath:
            unpacked_images.append({"name": img.name, "filepath": img.filepath})

    external_fonts = [
        ft.name for ft in bpy.data.fonts
        if ft.filepath and ft.filepath != "<builtin>"
    ]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    broken_img_nodes = []
    for m in bpy.data.materials:
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE":
                    if n.image is None or (n.image.packed_file is None and n.image.filepath):
                        broken_img_nodes.append((m.name, n.name))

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
            "name": ob.name,
            "verts": nv,
            "faces": nf,
            "materials": len(mats),
            "bounds_z": [round(om.z, 3), round(ox.z, 3)],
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

            ml = mat_name.lower()
            is_glass = ("glass" in ml or "glaz" in ml)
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

    # Independent SAT same-facing coplanar overlap check (4mm & 6mm):
    # Checks BOTH diff-material AND cross-object same-material!
    buckets = {}
    for td in tris_data:
        buckets.setdefault(td[0], []).append(td)

    diff_mat_4mm = []
    diff_mat_6mm = []
    cross_obj_same_mat_4mm = []
    cross_obj_same_mat_6mm = []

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
                same_mat = (mi == mj)
                if same_mat and obi == obj:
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
                if same_mat:
                    cross_obj_same_mat_6mm.append(rec)
                    if dist <= 0.004:
                        cross_obj_same_mat_4mm.append(rec)
                else:
                    diff_mat_6mm.append(rec)
                    if dist <= 0.004:
                        diff_mat_4mm.append(rec)

    # Independent BVH blocked exterior glazing check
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

    bounds_delta = None
    if baseline_bounds:
        bounds_delta = {
            "x_min_delta": round(mn.x - baseline_bounds["x"][0], 4),
            "x_max_delta": round(mx.x - baseline_bounds["x"][1], 4),
            "y_min_delta": round(mn.y - baseline_bounds["y"][0], 4),
            "y_max_delta": round(mx.y - baseline_bounds["y"][1], 4),
            "z_min_delta": round(mn.z - baseline_bounds["z"][0], 4),
            "z_max_delta": round(mx.z - baseline_bounds["z"][1], 4),
        }

    report = {
        "building_id": ASSET_ID,
        "revision": "revision_r02",
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": asset_sha,
        "expected_sha256": EXPECTED_SHA256,
        "sha256_match": asset_sha == EXPECTED_SHA256,
        "scene_name": sc.name,
        "scene_match": sc.name == SCENE_NAME,
        "collections": all_cols,
        "sole_collection_match": all_cols == [COL_NAME],
        "collection_name": col.name,
        "root_name": root.name if root else None,
        "root_location": root_loc,
        "root_rotation": root_rot,
        "root_scale": root_scale,
        "unparented_objects": unparented,
        "object_count": len(col_objs),
        "mesh_count": len(meshes),
        "empty_count": len(empties),
        "camera_count": len(cameras),
        "font_object_count": len(fonts_objs),
        "other_object_types": other_objs,
        "stray_objects": stray,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "material_count": len(bpy.data.materials),
        "broken_image_nodes": broken_img_nodes,
        "lights": light_summary,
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
        "bounds_delta_vs_baseline": bounds_delta,
        "non_ground_diff_mat_coplanar_4mm": len(diff_mat_4mm),
        "non_ground_diff_mat_coplanar_6mm": len(diff_mat_6mm),
        "diff_mat_coplanar_samples": diff_mat_6mm[:25],
        "non_ground_cross_obj_same_mat_coplanar_4mm": len(cross_obj_same_mat_4mm),
        "non_ground_cross_obj_same_mat_coplanar_6mm": len(cross_obj_same_mat_6mm),
        "cross_obj_same_mat_coplanar_samples": cross_obj_same_mat_6mm[:25],
        "exterior_glazing_tris_checked": ext_glazing_count,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:25],
        "meshes": mesh_info,
        "audit_seconds": round(time.time() - t0, 2),
    }

    rep_path = os.path.join(REV_DIR, "inspection_report.json")
    with open(rep_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(
        f"[REVIEWER MRDH r02] SHA_OK={report['sha256_match']} objs={report['object_count']} "
        f"meshes={report['mesh_count']} stray={len(stray)} cams={len(cameras)} fonts={len(fonts_objs)} "
        f"bad_lights={len(bad_lights)} "
        f"SAT_DIFF4={len(diff_mat_4mm)} SAT_DIFF6={len(diff_mat_6mm)} "
        f"SAT_XOBJ_SAME4={len(cross_obj_same_mat_4mm)} SAT_XOBJ_SAME6={len(cross_obj_same_mat_6mm)} "
        f"blocked_glazing={len(blocked_glazing)}/{ext_glazing_count} ({report['audit_seconds']}s)",
        flush=True,
    )
    return sc, bvh


def setup_world(sc, sun_elev=36.0, sun_rot=235.0, strength=0.16, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("_ReviewR02_Sky")
    sc.world = w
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
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_min_samples = 8
    sc.cycles.adaptive_threshold = 0.035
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
    print(f"[REVIEWER CYCLES] device={sc.cycles.device} samples={samples} res={res_x}x{res_y}", flush=True)


def render_probes(sc, bvh, shot_filter=None):
    configure_cycles_metal(sc, samples=48, res_x=1280, res_y=800)

    cam_d = bpy.data.cameras.new("_rev_cam")
    cam_d.clip_start = 0.08
    cam_d.clip_end = 500.0
    cam = bpy.data.objects.new("_rev_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    me = bpy.data.meshes.new("_rev_gnd")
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
    gm = bpy.data.materials.new("_rev_gnd_mat")
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.24, 0.25, 0.22, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_rev_gnd", me)
    sc.collection.objects.link(gnd)

    def shoot(fname, pos, tgt, lens=28.0):
        cam.location = Vector(pos)
        direction = Vector(tgt) - cam.location
        cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        sc.render.filepath = os.path.join(OUT_DIR, fname)
        t_s = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"  [PROBE] {fname} ({time.time() - t_s:.1f}s)", flush=True)

    # 4 Fresh Exterior Probes targeting EXT-1, EXT-2, diagonal wing brick, NE wing end
    ext_probes = [
        ("ext_01_west_porch_chairs_pier.png", (-847.5, -118.2, 1.9), (-835.8, -119.8, 1.4), 34.0, 32.0, 245.0),
        ("ext_02_rooftop_penthouse_detail.png", (-800.0, -137.0, 23.5), (-816.5, -121.0, 15.6), 34.0, 36.0, 140.0),
        ("ext_03_nw_wing_brick_bays.png", (-858.0, -108.0, 7.2), (-846.0, -90.0, 6.8), 32.0, 36.0, 215.0),
        ("ext_04_ne_wing_end_stairwell.png", (-754.0, -61.0, 8.2), (-771.1, -75.2, 7.2), 34.0, 35.0, 45.0),
    ]
    for fn, p, t, l, el, rot in ext_probes:
        if shot_filter and fn not in shot_filter:
            continue
        setup_world(sc, sun_elev=el, sun_rot=rot, strength=0.16, exposure=0.0)
        shoot(fn, p, t, l)

    bpy.data.objects.remove(gnd, do_unlink=True)

    # 9 Fresh Interior Probes targeting EVERY INT-1..INT-4 + NW Laundry doorway!
    setup_world(sc, sun_elev=34.0, sun_rot=225.0, strength=0.16, exposure=0.0)
    int_probes = [
        # INT-4: F1 Lobby Front Desk closeup on recessed mail cubbies, stand monitors & organic plants
        ("int_01_f1_lobby_mail_cubbies.png", (-830.5, -118.2, 1.78), (-822.0, -121.0, 1.55), 24.0),
        # INT-4: F1 South Grand Lounge closeup on hollow bookcases w/ books, fireplace & organic planters
        ("int_02_f1_south_lounge_bookcases.png", (-811.0, -138.8, 1.75), (-820.5, -133.5, 1.45), 22.0),
        # INT-4: F1 East Dining ("Sushi Boss / 1Bowl") from NE looking SW at enclosed kitchen, sushi case, menu boards & cookline
        ("int_03_f1_east_dining_kitchen.png", (-796.2, -112.5, 1.85), (-805.0, -121.5, 1.42), 21.0),
        # INT-4: F3 NE Dorm Room looking toward exterior window (lined reveals, 0 brick! + stand monitors)
        ("int_04_f3_ne_dorm_window_reveal.png", wpt(NE_MID, NE_S, NE_T, -16.8, 2.0, 8.90), wpt(NE_MID, NE_S, NE_T, -18.5, 5.4, 8.45), 20.0),
        # INT-3 & INT-4: F3 NE Dorm Room reverse (seamed oak wardrobe w/ pulls + interior door lever!)
        ("int_05_f3_ne_dorm_wardrobe_door.png", wpt(NE_MID, NE_S, NE_T, -17.5, 5.1, 8.90), wpt(NE_MID, NE_S, NE_T, -19.2, 1.5, 8.40), 19.0),
        # INT-3: F3 SE Corridor near stairwell (side door levers, flush plaques, framed vision-glass fire doors!)
        ("int_06_f3_se_corridor_fire_door.png", wpt(SE_MID, SE_S, SE_T, -11.5, 0.0, 8.95), wpt(SE_MID, SE_S, SE_T, -2.5, 0.0, 8.55), 22.0),
        # INT-1 & INT-2: F2 SW Communal Restroom (clear entry doorway + recessed porcelain sinks & chrome faucets!)
        ("int_07_f2_restroom_door_and_sinks.png", wpt(SW_MID, SW_S, SW_T, -36.8, -3.7, 5.45), wpt(SW_MID, SW_S, SW_T, -31.2, -2.6, 5.05), 19.0),
        # INT-2: F3 NW Communal Restroom (different wing & floor: hinged stall doors, toilets/grab bars, shower enclosures!)
        ("int_08_f3_nw_restroom_stalls.png", wpt(NW_MID, NW_S, NW_T, -31.2, -2.55, 8.90), wpt(NW_MID, NW_S, NW_T, -36.2, -3.65, 8.40), 20.0),
        # F1 NW Central Laundry Room aimed toward corridor doorway clearance + front-load washers/dryers/folding counter
        ("int_09_f1_nw_laundry_doorway.png", wpt(NW_MID, NW_S, NW_T, -36.5, -4.2, 1.75), wpt(NW_MID, NW_S, NW_T, -31.5, -2.2, 1.25), 20.0),
    ]

    for fn, p, t, l in int_probes:
        if shot_filter and fn not in shot_filter:
            continue
        p_v = Vector(p)
        t_v = Vector(t)
        d_v = t_v - p_v
        hit = bvh.ray_cast(p_v, d_v.normalized(), d_v.length)
        if hit[0] is not None and hit[3] < 0.8:
            print(f"  [WARN] {fn} camera close hit at {hit[3]:.2f}m", flush=True)
        shoot(fn, p, t, l)


if __name__ == "__main__":
    shot_filter = None
    for a in sys.argv:
        if a.startswith("--shots="):
            shot_filter = {x.strip() for x in a.split("=", 1)[1].split(",") if x.strip()}
    sc, bvh = run_audit()
    if "--audit-only" not in sys.argv:
        render_probes(sc, bvh, shot_filter=shot_filter)
        print("[REVIEWER MRDH r02] All independent audit & probes complete!", flush=True)
