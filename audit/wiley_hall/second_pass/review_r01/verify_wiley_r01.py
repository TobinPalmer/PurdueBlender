#!/usr/bin/env python3
"""Independent verifier-1 audit & probe renderer for Rank 123 Harvey W. Wiley Residence Hall (wiley_hall, review_r01)."""
import hashlib
import json
import math
import os
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "wiley_hall"
ASSET_BLEND = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/review_r01")
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")
os.makedirs(RENDERS_DIR, exist_ok=True)

CX_L = -147.426
CY_L = 0.030
ANG_U = math.radians(-0.105)
UX, UY = math.cos(ANG_U), math.sin(ANG_U)
VX, VY = -UY, UX


def uvz(u, v, z):
    return Vector((CX_L + u * UX + v * VX, CY_L + u * UY + v * VY, z))


def w_to_uv(p):
    dx, dy = p.x - CX_L, p.y - CY_L
    return (dx * UX + dy * UY, dx * VX + dy * VY, p.z)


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
    buckets = defaultdict(list)
    for o in mesh_objs:
        mw = o.matrix_world
        me = o.data
        wverts = [mw @ v.co for v in me.vertices]
        mats = [m.name if m else "NONE" for m in me.materials]
        nm = mw.to_3x3().inverted_safe().transposed()
        for p in me.polygons:
            if p.area < area_tol * 0.5:
                continue
            pts = [wverts[vi] for vi in p.vertices]
            n = (nm @ p.normal).normalized()
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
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
                if ni.dot(nj) < 0.99:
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
                    sig = (tuple(sorted([mati, matj])), round(ci.x, 1), round(ci.y, 1), round(ci.z, 1))
                    if sig in seen:
                        continue
                    seen.add(sig)
                    uvp = w_to_uv(ci)
                    rec = {
                        "obj_a": obji, "mat_a": mati, "obj_b": objj, "mat_b": matj,
                        "dist_mm": round(pdist * 1000.0, 2),
                        "area_m2": round(ov, 4),
                        "uvz": [round(uvp[0], 2), round(uvp[1], 2), round(uvp[2], 2)],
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
            if any(k in ml for k in ("glass", "glaz", "mirror")):
                continue
            all_tris.append((v_off + lt.vertices[0], v_off + lt.vertices[1], v_off + lt.vertices[2]))
            tri_meta.append((o.name, mat))
        v_off += len(wverts)
        for p in me.polygons:
            mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            ml = mat.lower()
            if ("glass" not in ml and "glaz" not in ml) or "mirror" in ml:
                continue
            if p.area < 0.08:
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
        hp_cnt, hm_cnt = 0, 0
        sample = []
        for sh in (-0.36, 0.36):
            for sv in (-0.36, 0.36):
                op = c + horiz * (sh * span_h) + up * (sv * span_v) + n * 0.05
                om = c + horiz * (sh * span_h) + up * (sv * span_v) - n * 0.05
                hp = bvh.ray_cast(op, n, max_dist)
                hm = bvh.ray_cast(om, -n, max_dist)
                if hp[0] is not None and hp[3] < 0.38:
                    ho, hm_m = tri_meta[hp[2]]
                    if not (hp[3] < 0.08 and any(k in hm_m.lower() for k in ("mullion", "frame", "alum", "silver", "bronze", "stone"))):
                        hp_cnt += 1
                        sample.append((round(hp[3], 3), ho, hm_m))
                if hm[0] is not None and hm[3] < 0.38:
                    ho, hm_m = tri_meta[hm[2]]
                    if not (hm[3] < 0.08 and any(k in hm_m.lower() for k in ("mullion", "frame", "alum", "silver", "bronze", "stone"))):
                        hm_cnt += 1
                        sample.append((round(hm[3], 3), ho, hm_m))
        if hp_cnt >= 3 and hm_cnt >= 3:
            uvp = w_to_uv(c)
            blocked.append({
                "pane_obj": oname, "mat": mat,
                "uvz": [round(uvp[0], 2), round(uvp[1], 2), round(uvp[2], 2)],
                "area": round(area, 2), "hits": sample[:4],
            })
    return len(panes), blocked


def add_review_ground(scene):
    mesh = bpy.data.meshes.new("V1_ReviewGround")
    rects = [
        (-220.0, -45.2, -220.0, 220.0),
        (-45.2,  -42.7,  -59.7,  47.5),
        ( 43.4,  220.0, -220.0, 220.0),
        (-45.2,   43.4, -220.0, -59.7),
        (-45.2,   43.4,   59.7, 220.0),
        (-30.4,   43.4,   47.7,  59.7),
        (-30.4,   31.0,  -59.7, -29.5),
        (-30.4,   31.0,   22.7,  47.7),
        (-30.4,   -4.1,   18.8,  22.7),
        ( 10.4,   31.0,   18.8,  22.7),
        (-30.4,  -18.4,  -23.5,  11.4),
        ( 18.9,   31.0,  -23.5,  11.4),
    ]
    verts, faces = [], []
    for u0, u1, v0, v1 in rects:
        b = len(verts)
        verts.extend([uvz(u0, v0, -0.01), uvz(u1, v0, -0.01), uvz(u1, v1, -0.01), uvz(u0, v1, -0.01)])
        faces.append((b, b + 1, b + 2, b + 3))
    mesh.from_pydata(verts, [], faces)
    g_obj = bpy.data.objects.new("V1_ReviewGround", mesh)
    scene.collection.objects.link(g_obj)
    mat = bpy.data.materials.new("V1_GroundMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.17, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    g_obj.data.materials.append(mat)
    return g_obj


def setup_cycles(is_interior=False, samples=14, res_x=840, res_y=540, sun_az=200.0):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.045
    sc.cycles.use_light_tree = False
    sc.cycles.max_bounces = 6 if is_interior else 4
    sc.cycles.diffuse_bounces = 3 if is_interior else 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 4
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.22 if is_interior else 0.0

    w = bpy.data.worlds.new("V1_WILY_Sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(sun_az)
    bg.inputs["Strength"].default_value = 0.09 if is_interior else 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return sc, sky


def render_cam(sc, name, loc_uv, tgt_uv, lens=24.0):
    cd = bpy.data.cameras.new("V1_Cam")
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 500.0
    co = bpy.data.objects.new("V1_Cam", cd)
    sc.collection.objects.link(co)
    sc.camera = co
    loc = uvz(*loc_uv)
    tgt = uvz(*tgt_uv)
    co.location = loc
    co.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(RENDERS_DIR, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
    print(f"[V1-WILY] Rendered {name}", flush=True)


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

    diff5, same5 = run_sat_polygon_audit(mesh_objs, dist_tol=0.005, area_tol=0.005)
    diff6, same6 = run_sat_polygon_audit(mesh_objs, dist_tol=0.006, area_tol=0.004)
    panes, blocked = check_blocked_glazing(mesh_objs, max_dist=0.45)

    glass_shaders = {}
    for m in bpy.data.materials:
        if any(k in m.name.lower() for k in ("glass", "glaz")):
            glass_shaders[m.name] = sorted({n.type for n in m.node_tree.nodes}) if m.use_nodes else []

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
        "sat_5mm_diff_count": len(diff5),
        "sat_5mm_same_count": len(same5),
        "sat_6mm_diff_count": len(diff6),
        "sat_6mm_same_count": len(same6),
        "sat_6mm_diff_samples": diff6[:15],
        "sat_6mm_same_samples": same6[:15],
        "glazing_panes_checked": panes,
        "blocked_glazing_count": len(blocked),
        "blocked_glazing_samples": blocked[:12],
        "glass_shaders_nodes": glass_shaders,
    }
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"[V1-WILY] Audit: sha={sha[:12]} diff5={len(diff5)} same5={len(same5)} diff6={len(diff6)} same6={len(same6)} blk={len(blocked)}/{panes}", flush=True)

    # 3 Independent Exterior Closeups
    sc, sky = setup_cycles(is_interior=False, samples=14, res_x=840, res_y=540, sun_az=140.0)
    gp = add_review_ground(sc)
    for o in light_objs:
        o.hide_render = True
    render_cam(sc, "ext_p01_nw_pavilion_steps_window", (-58.0,  54.0, 2.2), (-43.0,  53.0, 2.0), 34.0)
    sky.sun_rotation = math.radians(210.0)
    render_cam(sc, "ext_p02_se_entry_hero_close",      ( 22.0, -40.0, 2.3), ( 24.8, -26.8, 3.0), 32.0)
    sky.sun_rotation = math.radians(30.0)
    render_cam(sc, "ext_p03_north_service_bumpout",    (  3.0,  34.0, 2.4), (  3.0,  19.5, 2.4), 30.0)

    # 6 Independent Interior Probes (100% Native Illumination)
    for o in light_objs:
        o.hide_render = False
    bpy.data.objects.remove(gp, do_unlink=True)
    sc, sky = setup_cycles(is_interior=True, samples=16, res_x=840, res_y=540, sun_az=200.0)
    int_probes = [
        ("int_p01_central_lobby_stair",       ( -6.5,  -4.5, 3.25), (-11.0,   1.0, 2.40), 21.0),
        ("int_p02_kitchenette_sink_closeup",  ( 11.8,   8.0, 3.05), ( 15.8,   5.6, 2.55), 24.0),
        ("int_p03_2f_community_bath_reverse", (-32.2,   8.0, 5.95), (-34.4,   3.0, 5.45), 19.0),
        ("int_p04_2f_dorm_room_reverse",      (-41.8, -32.2, 5.90), (-38.0, -30.2, 5.45), 19.0),
        ("int_p05_2f_east_wing_typical_room", ( 38.6,  25.0, 5.90), ( 42.2,  25.0, 5.45), 19.0),
        ("int_p06_west_center_stairwell",     (-40.8,   0.0, 5.95), (-43.2,   3.5, 5.30), 20.0),
    ]
    for name, loc, tgt, lens in int_probes:
        render_cam(sc, name, loc, tgt, lens=lens)
    print("WILY_R01_VERIFY_DONE", flush=True)


if __name__ == "__main__":
    main()
