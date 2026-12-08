"""Independent Second-Pass Visual & Technical Review (review_r03)
for Rank 166: Birck Nanotechnology Center (birck_nanotechnology_center, revision_r03).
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

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
ASSET_ABS = os.path.join(ROOT_DIR, "modular", "buildings", "birck_nanotechnology_center.blend")
BASELINE_ABS = os.path.join(
    ROOT_DIR, "audit", "birck_nanotechnology_center", "second_pass", "baseline", "baseline.blend"
)
MANIFEST_ABS = os.path.join(ROOT_DIR, "modular", "manifest.json")
REV_DIR = os.path.join(ROOT_DIR, "audit", "birck_nanotechnology_center", "second_pass", "review_r03")
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

EXPECTED_SHA256 = "04f738de4dd7cffde170dc62beebfe1ce5ccb880928000b642f107d937d867cb"
SCENE_NAME = "Scene"
COL_NAME = "Asset_birck_nanotechnology_center"
ROOT_NAME = "AssetRoot_birck_nanotechnology_center"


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


def point_in_poly_edges(px, py, edges):
    inside = False
    for a, b in edges:
        x1, y1 = a.x, a.y
        x2, y2 = b.x, b.y
        if (y1 > py) != (y2 > py):
            xint = (x2 - x1) * (py - y1) / (y2 - y1 + 1e-12) + x1
            if px < xint:
                inside = not inside
    return inside


def dist_to_edges(px, py, edges):
    p = Vector((px, py))
    md = 1e9
    for a, b in edges:
        ab = b - a
        l2 = ab.length_squared
        if l2 < 1e-12:
            d = (p - a).length
        else:
            t = max(0.0, min(1.0, (p - a).dot(ab) / l2))
            d = (p - (a + ab * t)).length
        if d < md:
            md = d
    return md


def read_manifest_entry():
    if not os.path.exists(MANIFEST_ABS):
        return None
    with open(MANIFEST_ABS, "r", encoding="utf-8") as f:
        data = json.load(f)
    for key in ("buildings", "assets"):
        for item in data.get(key, []):
            if item.get("id") == "birck_nanotechnology_center":
                return {
                    "id": item.get("id"),
                    "kind": item.get("kind"),
                    "scene": item.get("scene"),
                    "collection": item.get("collection"),
                    "local_coordinates": item.get("local_coordinates"),
                    "placement_origin_xy_m": item.get("placement_origin_xy_m"),
                    "local_bounds_m": item.get("local_bounds_m"),
                    "bounds_world_m": item.get("bounds_world_m"),
                }
    return None


def run_audit():
    manifest_entry = read_manifest_entry()

    baseline_bounds = None
    if os.path.exists(BASELINE_ABS):
        bpy.ops.wm.open_mainfile(filepath=BASELINE_ABS)
        bcol = bpy.data.collections.get(COL_NAME)
        mn_b = Vector((1e9, 1e9, 1e9))
        mx_b = Vector((-1e9, -1e9, -1e9))
        b_meshes = 0
        for ob in (bcol.objects if bcol else bpy.context.scene.objects):
            if ob.type == "MESH":
                b_meshes += 1
                mw = ob.matrix_world
                for v in ob.data.vertices:
                    wp = mw @ v.co
                    mn_b.x, mn_b.y, mn_b.z = min(mn_b.x, wp.x), min(mn_b.y, wp.y), min(mn_b.z, wp.z)
                    mx_b.x, mx_b.y, mx_b.z = max(mx_b.x, wp.x), max(mx_b.y, wp.y), max(mx_b.z, wp.z)
        baseline_bounds = {
            "file": "baseline.blend",
            "mesh_count": b_meshes,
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
    scene_cols = [c.name for c in sc.collection.children]
    col = bpy.data.collections.get(COL_NAME)
    if col is None:
        raise RuntimeError(f"Missing collection {COL_NAME}")

    col_objs = list(col.objects)
    col_names = {o.name for o in col_objs}
    stray = [o.name for o in sc.objects if o.name not in col_names]
    all_data_objs = [o.name for o in bpy.data.objects if o.name not in col_names]

    meshes = [o for o in col_objs if o.type == "MESH"]
    lights = [o for o in col_objs if o.type == "LIGHT"]
    cameras = [o for o in bpy.data.objects if o.type == "CAMERA"]
    font_objs = [o for o in bpy.data.objects if o.type == "FONT"]
    empties = [o for o in col_objs if o.type == "EMPTY"]

    root = bpy.data.objects.get(ROOT_NAME)
    root_loc = [round(c, 6) for c in root.location] if root else None
    root_rot = [round(c, 6) for c in root.rotation_euler] if root else None
    root_scale = [round(c, 6) for c in root.scale] if root else None
    unparented = [o.name for o in col_objs if o != root and o.parent != root]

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
        "z_levels": sorted({round(o.matrix_world.translation.z, 2) for o in lights}),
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

    external_fonts = [ft.name for ft in bpy.data.fonts if ft.filepath and ft.filepath != "<builtin>"]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    # Exact 65-edge Ext_Base_Plinth footprint containment check for all Int_* meshes
    plinth = bpy.data.objects.get("Ext_Base_Plinth")
    b_edges = []
    if plinth is not None:
        bm_p = bmesh.new()
        bm_p.from_mesh(plinth.data)
        bmesh.ops.transform(bm_p, matrix=plinth.matrix_world, verts=bm_p.verts)
        top_faces = [f for f in bm_p.faces if f.normal.z > 0.9]
        ec = {}
        for f in top_faces:
            for e in f.edges:
                ec[e] = ec.get(e, 0) + 1
        b_edges = [(e.verts[0].co.xy.copy(), e.verts[1].co.xy.copy()) for e, c in ec.items() if c == 1]
        bm_p.free()

    int_outside = []
    for ob in meshes:
        if not ob.name.startswith("Int_"):
            continue
        mw = ob.matrix_world
        for v in ob.data.vertices:
            p = mw @ v.co
            if b_edges and not point_in_poly_edges(p.x, p.y, b_edges):
                d = dist_to_edges(p.x, p.y, b_edges)
                if d > 0.05:
                    int_outside.append({
                        "obj": ob.name,
                        "pos_xyz": [round(p.x, 3), round(p.y, 3), round(p.z, 3)],
                        "dist_outside_m": round(d, 3),
                    })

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
            "materials": mats,
            "bounds_x": [round(om.x, 3), round(ox.x, 3)],
            "bounds_y": [round(om.y, 3), round(ox.y, 3)],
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

            is_glass = (
                "glass" in mat_name.lower()
                or "glaz" in mat_name.lower()
                or "window" in mat_name.lower()
            )
            if is_glass:
                if abs(n.z) < 0.35 and area > 0.05:
                    glazing_polys.append((ob.name, mat_name, c, n, area))
            else:
                base_i = len(opaque_verts)
                opaque_verts.extend(pts3)
                opaque_polys.append((base_i, base_i + 1, base_i + 2))
                opaque_meta.append((ob.name, mat_name))

            nkey = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            d = n.dot(c)
            tris_data.append((nkey, d, n, mat_name, ob.name, pts3, c))
        bm.free()

    # Independent SAT same-facing coplanar overlap check (diff-mat AND cross-object same-mat at 4mm & 6mm)
    buckets = {}
    for td in tris_data:
        buckets.setdefault(td[0], []).append(td)

    overlaps_4mm = []
    overlaps_6mm = []
    same_mat_overlaps_4mm = []
    same_mat_overlaps_6mm = []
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
                    "pos_xyz": [
                        round((ci.x + cj.x) * 0.5, 3),
                        round((ci.y + cj.y) * 0.5, 3),
                        round((ci.z + cj.z) * 0.5, 3),
                    ],
                }
                if mi == mj:
                    if obi != obj:
                        same_mat_overlaps_6mm.append(rec)
                        if dist <= 0.004:
                            same_mat_overlaps_4mm.append(rec)
                else:
                    overlaps_6mm.append(rec)
                    if dist <= 0.004:
                        overlaps_4mm.append(rec)

    # Independent blocked-exterior-glazing raycast check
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
                    "pos_xyz": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                })

    actual_sha = sha256_file(ASSET_ABS)
    bounds_delta_vs_baseline = None
    if baseline_bounds:
        bounds_delta_vs_baseline = {
            "x_min_diff": round(mn.x - baseline_bounds["x"][0], 4),
            "x_max_diff": round(mx.x - baseline_bounds["x"][1], 4),
            "y_min_diff": round(mn.y - baseline_bounds["y"][0], 4),
            "y_max_diff": round(mx.y - baseline_bounds["y"][1], 4),
            "z_min_diff": round(mn.z - baseline_bounds["z"][0], 4),
            "z_max_diff": round(mx.z - baseline_bounds["z"][1], 4),
        }

    materials_list = sorted(m.name for m in bpy.data.materials)

    report = {
        "building_id": "birck_nanotechnology_center",
        "revision": "revision_r03",
        "asset_path": "modular/buildings/birck_nanotechnology_center.blend",
        "asset_sha256": actual_sha,
        "expected_sha256": EXPECTED_SHA256,
        "sha256_match": actual_sha == EXPECTED_SHA256,
        "scene_name": sc.name,
        "scene_match": sc.name == SCENE_NAME,
        "all_collections": all_cols,
        "scene_child_collections": scene_cols,
        "sole_collection_match": all_cols == [COL_NAME] and scene_cols == [COL_NAME],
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
        "font_object_count": len(font_objs),
        "stray_objects": stray,
        "orphan_data_objects": all_data_objs,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "material_count": len(bpy.data.materials),
        "materials": materials_list,
        "lights": light_summary,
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
        "baseline_bounds_m": baseline_bounds,
        "bounds_delta_vs_baseline": bounds_delta_vs_baseline,
        "manifest_entry": manifest_entry,
        "plinth_polygon_edges": len(b_edges),
        "int_verts_outside_footprint": len(int_outside),
        "int_outside_samples": int_outside[:25],
        "non_ground_diff_mat_coplanar_4mm": len(overlaps_4mm),
        "non_ground_diff_mat_coplanar_6mm": len(overlaps_6mm),
        "coplanar_samples": overlaps_6mm[:25],
        "same_mat_cross_obj_coplanar_4mm": len(same_mat_overlaps_4mm),
        "same_mat_cross_obj_coplanar_6mm": len(same_mat_overlaps_6mm),
        "same_mat_cross_obj_samples": same_mat_overlaps_6mm[:25],
        "exterior_glazing_tris_checked": ext_glazing_count,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:25],
        "meshes": mesh_info,
    }
    report_path = os.path.join(REV_DIR, "inspection_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(
        f"[REVIEWER BRK r03] SHA_OK={report['sha256_match']} scene_ok={report['scene_match']} "
        f"sole_col={report['sole_collection_match']} objs={report['object_count']} stray={len(stray)} "
        f"cams={len(cameras)} fonts={len(font_objs)} bad_lights={len(bad_lights)} "
        f"int_outside={len(int_outside)}/{len(b_edges)}edges "
        f"SAT4={len(overlaps_4mm)} SAT6={len(overlaps_6mm)} "
        f"same_mat4={len(same_mat_overlaps_4mm)} same_mat6={len(same_mat_overlaps_6mm)} "
        f"blocked_glazing={len(blocked_glazing)}/{ext_glazing_count}",
        flush=True,
    )
    return sc


def setup_cycles(sc):
    sc.render.engine = "CYCLES"
    device_used = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        gpu_devs = [d for d in prefs.devices if d.type == "METAL"]
        if gpu_devs:
            for d in prefs.devices:
                d.use = (d.type == "METAL")
            sc.cycles.device = "GPU"
            device_used = f"GPU/METAL ({gpu_devs[0].name})"
        else:
            sc.cycles.device = "CPU"
    except Exception as ex:
        print(f"[RENDER] Metal setup fallback to CPU: {ex}", flush=True)
        sc.cycles.device = "CPU"

    sc.cycles.samples = 48
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.sample_clamp_indirect = 8.0
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    print(f"[RENDER] Cycles {device_used} samples=48 1280x800 OPENIMAGEDENOISE", flush=True)


def setup_world(sc, sun_elev=35.0, sun_rot=145.0, strength=0.16, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("Rev_NeutralDaylight")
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


def render_probes(sc):
    setup_cycles(sc)

    cam_d = bpy.data.cameras.new("_rev_cam")
    cam_d.clip_start = 0.08
    cam_d.clip_end = 450.0
    cam = bpy.data.objects.new("_rev_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    # Neutral matte ground plane for exterior probes only
    me = bpy.data.meshes.new("_rev_gnd")
    bm = bmesh.new()
    s = 220.0
    bm.faces.new([
        bm.verts.new((-s, -s, -0.02)), bm.verts.new((s, -s, -0.02)),
        bm.verts.new((s, s, -0.02)), bm.verts.new((-s, s, -0.02)),
    ])
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new("_rev_gnd_mat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.26, 0.26, 0.25, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_rev_gnd", me)
    sc.collection.objects.link(gnd)

    def shoot(fname, pos, tgt, lens=32.0, ortho_scale=None, elev=35.0, rot=40.0, strength=0.16, exp=0.0):
        setup_world(sc, sun_elev=elev, sun_rot=rot, strength=strength, exposure=exp)
        cam.location = Vector(pos)
        cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
        if ortho_scale is not None:
            cam_d.type = "ORTHO"
            cam_d.ortho_scale = ortho_scale
        else:
            cam_d.type = "PERSP"
            cam_d.lens = lens
        sc.render.filepath = os.path.join(OUT_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print(f"  [PROBE] {fname} done", flush=True)

    # 3 Fresh Exterior Confirmation Probes covering EXT-R02-1
    shoot("ext_01_se_east_facade_closeup.png",    ( 78.0, -52.0,  10.5), ( 45.0, -28.0,  8.2), lens=36.0, elev=36.0, rot=220.0)
    shoot("ext_02_roof_se_penthouses_stacks.png", ( 62.0, -60.0,  33.5), (  0.0,   2.0, 13.8), lens=34.0, elev=40.0, rot=215.0)
    shoot("ext_03_roof_ortho_footprint.png",      (  0.0,   0.0, 160.0), (  0.0,   0.0,  0.0), ortho_scale=172.0, elev=42.0, rot=145.0)

    bpy.data.objects.remove(gnd, do_unlink=True)

    # 3 Fresh Interior Confirmation Probes covering INT-R02-1 + clear F3 AHU catwalk view
    shoot("int_01_f2_east_corridor_bindley.png",     ( 30.0,  16.0,  5.95), ( 44.0,  -6.0,  5.40), lens=20.0, elev=36.0, rot=40.0)
    shoot("int_02_cleanroom_nw_viewing_gallery.png", ( -9.5,  10.5,  1.75), (  3.5,  -6.0,  1.80), lens=21.0, elev=36.0, rot=40.0)
    shoot("int_03_f3_ahu_catwalk_clear.png",         ( 18.0,   2.2, 10.45), (-22.0,   2.2, 10.15), lens=22.0, elev=36.0, rot=40.0)


if __name__ == "__main__":
    sc = run_audit()
    if "--audit-only" not in sys.argv:
        render_probes(sc)
        print("[REVIEWER BRK r03] All independent confirmation probes complete!", flush=True)
