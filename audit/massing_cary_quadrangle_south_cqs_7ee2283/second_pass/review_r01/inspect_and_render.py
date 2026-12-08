#!/usr/bin/env python3
"""Independent verifier-3 audit & probe renderer for Rank 97 Cary Quadrangle South (review_r01)."""
import hashlib
import json
import math
import os
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_cary_quadrangle_south_cqs_7ee2283"
ASSET_BLEND = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/review_r01")
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")
os.makedirs(RENDERS_DIR, exist_ok=True)

CX = -362.1071
CY = 501.3711
THETA = math.radians(-1.399474)
CT, ST = math.cos(THETA), math.sin(THETA)


def uvz(u, v, z):
    return Vector((CX + u * CT - v * ST, CY + u * ST + v * CT, z))


def world_to_uvz(p):
    dx, dy = p.x - CX, p.y - CY
    return (dx * CT + dy * ST, -dx * ST + dy * CT, p.z)


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * a


def clip_poly_2d(subject, clip):
    out = list(subject)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp, out = out, []
        if not inp:
            break
        dx, dy = b[0] - a[0], b[1] - a[1]

        def inside(p):
            return dx * (p[1] - a[1]) - dy * (p[0] - a[0]) >= -1e-9

        def intersect(s, e):
            d1 = dx * (s[1] - a[1]) - dy * (s[0] - a[0])
            d2 = dx * (e[1] - a[1]) - dy * (e[0] - a[0])
            denom = d1 - d2
            t = d1 / denom if abs(denom) > 1e-12 else 0.0
            return (s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1]))

        s = inp[-1]
        for e in inp:
            if inside(e):
                if not inside(s):
                    out.append(intersect(s, e))
                out.append(e)
            elif inside(s):
                out.append(intersect(s, e))
            s = e
    return out


def run_sat_polygon_audit(mesh_objs, dist_tol=0.006, area_tol=0.004):
    """Exact polygon-level shared-basis center-relative SAT (<= 6.0 mm, >= 0.004 m2)."""
    origin = Vector((CX, CY, 0.0))
    buckets = defaultdict(list)
    for o in mesh_objs:
        mw = o.matrix_world
        me = o.data
        rverts = [(mw @ v.co) - origin for v in me.vertices]
        mats = [m.name if m else "NONE" for m in me.materials]
        nm = mw.to_3x3()
        for p in me.polygons:
            if p.area < area_tol * 0.5:
                continue
            pts = [rverts[vi] for vi in p.vertices]
            n = (nm @ p.normal).normalized()
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            if abs(n.z) > 0.99 and abs(c.z) < 0.025:
                continue
            d = n.dot(pts[0])
            mn = (min(q.x for q in pts), min(q.y for q in pts), min(q.z for q in pts))
            mx = (max(q.x for q in pts), max(q.y for q in pts), max(q.z for q in pts))
            key = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
            mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            buckets[key].append((d, mn, mx, n, pts, c, o.name, mat))

    diff_hits, same_hits = [], []
    seen = set()
    for key, items in buckets.items():
        if len(items) < 2:
            continue
        items.sort(key=lambda x: x[0])
        n0 = items[0][3]
        ref = Vector((1, 0, 0)) if abs(n0.x) < 0.8 else Vector((0, 1, 0))
        t1 = n0.cross(ref).normalized()
        t2 = n0.cross(t1).normalized()
        n_it = len(items)
        for i in range(n_it):
            di, mni, mxi, ni, ptsi, ci, obji, mati = items[i]
            q1 = None
            for j in range(i + 1, n_it):
                dj, mnj, mxj, nj, ptsj, cj, objj, matj = items[j]
                if dj - di > dist_tol + 0.002:
                    break
                if (mxi[0] < mnj[0] - dist_tol or mxj[0] < mni[0] - dist_tol or
                        mxi[1] < mnj[1] - dist_tol or mxj[1] < mni[1] - dist_tol or
                        mxi[2] < mnj[2] - dist_tol or mxj[2] < mni[2] - dist_tol):
                    continue
                if ni.dot(nj) < 0.995:
                    continue
                pdist = abs((cj - ci).dot(ni))
                if pdist > dist_tol:
                    continue
                if q1 is None:
                    q1 = [(p.dot(t1), p.dot(t2)) for p in ptsi]
                    if poly_area_2d(q1) < 0:
                        q1 = list(reversed(q1))
                q2 = [(p.dot(t1), p.dot(t2)) for p in ptsj]
                if poly_area_2d(q2) < 0:
                    q2 = list(reversed(q2))
                ov = abs(poly_area_2d(clip_poly_2d(q1, q2)))
                if ov >= area_tol:
                    wpt = ci + origin
                    u, v, z = world_to_uvz(wpt)
                    sig = (tuple(sorted([mati, matj])), round(u, 1), round(v, 1), round(z, 1))
                    if sig in seen:
                        continue
                    seen.add(sig)
                    rec = {
                        "obj_a": obji, "mat_a": mati, "obj_b": objj, "mat_b": matj,
                        "dist_mm": round(pdist * 1000.0, 2),
                        "area_m2": round(ov, 4),
                        "uvz": [round(u, 2), round(v, 2), round(z, 2)],
                        "normal": [round(ni.x, 2), round(ni.y, 2), round(ni.z, 2)],
                    }
                    if mati != matj:
                        diff_hits.append(rec)
                    else:
                        same_hits.append(rec)
    return diff_hits, same_hits


def check_blocked_glazing(mesh_objs, max_dist=0.45):
    all_verts, all_tris, tri_meta = [], [], []
    v_off = 0
    glass_panes = []
    for o in mesh_objs:
        me = o.data
        mw = o.matrix_world
        mats = [m.name if m else "NONE" for m in me.materials]
        me.calc_loop_triangles()
        wverts = [mw @ v.co for v in me.vertices]
        for wv in wverts:
            all_verts.append(wv)
        for lt in me.loop_triangles:
            mat = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            ml = mat.lower()
            if any(k in ml for k in ("glass", "glaz", "mirror", "shower")):
                continue
            all_tris.append((v_off + lt.vertices[0], v_off + lt.vertices[1], v_off + lt.vertices[2]))
            tri_meta.append((o.name, mat))
        v_off += len(wverts)
        for p in me.polygons:
            mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            ml = mat.lower()
            if ("glass" not in ml and "glaz" not in ml) or any(k in ml for k in ("mirror", "shower")):
                continue
            if p.area < 0.12:
                continue
            pts = [wverts[vi] for vi in p.vertices]
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            if n.length < 1e-6:
                continue
            n.normalize()
            if abs(n.z) > 0.4:
                continue
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            glass_panes.append((o.name, mat, c, n, pts, p.area))

    bvh = BVHTree.FromPolygons(all_verts, all_tris)
    uniq = {}
    for g in glass_panes:
        key = (round(g[2].x, 2), round(g[2].y, 2), round(g[2].z, 2))
        if key not in uniq or g[5] > uniq[key][5]:
            uniq[key] = g
    panes = list(uniq.values())

    blocked = []
    up = Vector((0, 0, 1))
    for oname, mat, c, n, pts, area in panes:
        horiz = n.cross(up)
        if horiz.length < 1e-6:
            continue
        horiz.normalize()
        span_h = max(abs((p - c).dot(horiz)) for p in pts)
        span_v = max(abs(p.z - c.z) for p in pts)
        # Check BOTH directions; exterior pane has one side open to sky (> 4 m) and one side interior.
        # Only flag if BOTH sides hit opaque geometry within max_dist OR interior side hits < max_dist on >=3 quadrants!
        dir_hits = []
        for sign in (1.0, -1.0):
            d = n * sign
            hits = []
            for sh in (-0.42, 0.42):
                for sv in (-0.42, 0.42):
                    orig = c + horiz * (sh * span_h) + up * (sv * span_v) + d * 0.06
                    loc, norm, idx, dist = bvh.ray_cast(orig, d, max_dist)
                    if loc is not None and dist >= 0.01:
                        ho, hm = tri_meta[idx]
                        if dist < 0.08 and any(k in hm.lower() for k in ("mullion", "frame", "bronze", "limestone", "sill", "casing")):
                            continue
                        hits.append((round(dist, 3), ho, hm))
            dir_hits.append(hits)
        # If either side has >= 3 quadrants blocked closely (< 0.35 m), record it
        for side_idx, hits in enumerate(dir_hits):
            close_hits = [h for h in hits if h[0] < 0.35]
            if len(close_hits) >= 3:
                u, v, z = world_to_uvz(c)
                blocked.append({
                    "pane_obj": oname, "mat": mat,
                    "uvz": [round(u, 2), round(v, 2), round(z, 2)],
                    "area": round(area, 2), "hits": close_hits[:4],
                })
                break
    return len(panes), blocked


def setup_cycles(samples=14, res_x=864, res_y=576):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("V3_SkyWorld")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(145.0)
    bg.inputs["Strength"].default_value = 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=420.0, location=uvz(0.0, 0.0, -0.02))
    gp = bpy.context.active_object
    gp.name = "V3_Ground"
    gm = bpy.data.materials.new("V3_GroundMat")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.15, 0.19, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    gp.data.materials.append(gm)
    return sc, sky


def render_cam(sc, name, loc_uv, tgt_uv, lens=24.0):
    cd = bpy.data.cameras.new("V3_Cam")
    cd.lens = lens
    cd.clip_start = 0.06
    cd.clip_end = 500.0
    co = bpy.data.objects.new("V3_Cam", cd)
    sc.collection.objects.link(co)
    sc.camera = co
    loc = uvz(*loc_uv)
    tgt = uvz(*tgt_uv)
    co.location = loc
    co.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(RENDERS_DIR, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
    print(f"[V3-CQS] Rendered {name}")


def main():
    sha = hashlib.sha256(Path(ASSET_BLEND).read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=ASSET_BLEND)
    sc = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    col_objs = list(col.all_objects) if col else []
    scene_objs = list(sc.objects)
    col_set = set(col_objs)
    leaked = [o.name for o in scene_objs if o not in col_set]
    mesh_objs = [o for o in col_objs if o.type == "MESH"]
    light_objs = [o for o in col_objs if o.type == "LIGHT"]
    cam_objs = [o.name for o in scene_objs if o.type == "CAMERA"]
    bad_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]
    packed_imgs = sorted(im.name for im in bpy.data.images if im.packed_file is not None)
    unpacked_imgs = sorted(im.name for im in bpy.data.images if im.packed_file is None and im.source == "FILE")
    ext_libs = [l.filepath for l in bpy.data.libraries]
    ext_fonts = [f.filepath for f in bpy.data.fonts if f.packed_file is None and f.filepath not in ("", "<builtin>")]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in mesh_objs:
        mw = o.matrix_world
        for corner in o.bound_box:
            w = mw @ Vector(corner)
            mn.x, mn.y, mn.z = min(mn.x, w.x), min(mn.y, w.y), min(mn.z, w.z)
            mx.x, mx.y, mx.z = max(mx.x, w.x), max(mx.y, w.y), max(mx.z, w.z)

    diff6, same6 = run_sat_polygon_audit(mesh_objs, dist_tol=0.006, area_tol=0.004)
    panes_45, blocked_45 = check_blocked_glazing(mesh_objs, max_dist=0.45)

    report = {
        "asset_id": ASSET_ID,
        "asset_sha256": sha,
        "scene_name": sc.name,
        "collection_present": col is not None,
        "root_present": f"AssetRoot_{ASSET_ID}" in {o.name for o in col_objs},
        "total_objects": len(col_objs),
        "mesh_objects": len(mesh_objs),
        "light_objects": len(light_objs),
        "leaked_objects": leaked,
        "cameras": cam_objs,
        "bad_visible_lights": bad_lights,
        "materials_count": len(bpy.data.materials),
        "packed_images": packed_imgs,
        "unpacked_images": unpacked_imgs,
        "external_libraries": ext_libs,
        "external_fonts": ext_fonts,
        "total_verts": sum(len(o.data.vertices) for o in mesh_objs),
        "total_faces": sum(len(o.data.polygons) for o in mesh_objs),
        "bounds_min": [round(mn.x, 4), round(mn.y, 4), round(mn.z, 4)],
        "bounds_max": [round(mx.x, 4), round(mx.y, 4), round(mx.z, 4)],
        "dimensions": [round(mx.x - mn.x, 3), round(mx.y - mn.y, 3), round(mx.z - mn.z, 3)],
        "sat_6mm_diff_count": len(diff6),
        "sat_6mm_same_count": len(same6),
        "sat_6mm_diff_samples": diff6[:12],
        "sat_6mm_same_samples": same6[:12],
        "glazing_panes_checked": panes_45,
        "blocked_glazing_count": len(blocked_45),
        "blocked_glazing_samples": blocked_45[:12],
        "mesh_names": sorted(o.name for o in mesh_objs),
    }
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"[V3-CQS] Audit written: diff6={len(diff6)} same6={len(same6)} blk={len(blocked_45)}/{panes_45}")

    sc, sky = setup_cycles(samples=14, res_x=864, res_y=576)
    ext_probes = [
        ("ext_p01_south_gatehouse_close", ( 0.0, -14.0,  7.5), ( 0.0,  9.5, 11.5), 34.0, 145.0),
        ("ext_p02_south_connector_gable", (38.0, -40.0,  6.5), (38.0, -21.0,  9.5), 34.0, 140.0),
        ("ext_p03_east_tudor_vestibule",  (95.0, -14.0,  2.1), (82.0, -14.0,  2.2), 36.0, 110.0),
    ]
    for name, loc, tgt, lens, az in ext_probes:
        sky.sun_rotation = math.radians(az)
        render_cam(sc, name, loc, tgt, lens=lens)

    sc.cycles.samples = 16
    sky.sun_rotation = math.radians(150.0)
    int_probes = [
        ("int_p01_f1_billiards_commons",   (13.5,  14.5,  2.20), (26.5,  15.5,  1.65), 22.0),
        ("int_p02_f1_lobby_desk_back",     ( 6.5,  19.0,  2.15), (-4.0,  16.5,  1.85), 22.0),
        ("int_p03_f4_tower_archive",       (-5.5,  14.0, 13.00), ( 4.5,  16.0, 12.60), 22.0),
        ("int_p04_f3_private_stair",       ( 2.0,  14.5,  9.40), ( 8.8,  19.8,  9.50), 22.0),
        ("int_p05_f2_connector_bay_alcove",(35.5, -16.0,  5.80), (39.5, -21.8,  5.30), 22.0),
        ("int_p06_f2_double_suite_reverse",(56.2, -20.2,  5.75), (56.2, -15.5,  5.25), 22.0),
        ("int_p07_stairwell_balusters",    (44.3, -17.5,  6.10), (44.3, -14.2,  5.40), 22.0),
    ]
    for name, loc, tgt, lens in int_probes:
        render_cam(sc, name, loc, tgt, lens=lens)


if __name__ == "__main__":
    main()
