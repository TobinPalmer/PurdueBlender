#!/usr/bin/env python3
"""Independent verifier-3 audit & 10-probe Cycles renderer for R113 Ernest C. Young Hall (review_r01)."""
import hashlib
import json
import math
import os
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_young_hall_yong_cae1b95"
ASSET_BLEND = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/review_r01")
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")
os.makedirs(RENDERS_DIR, exist_ok=True)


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
    """Exact polygon-level shared-basis center-relative SAT (diff-mat & same-mat, incl. intra-object)."""
    buckets = defaultdict(list)
    for o in mesh_objs:
        mw = o.matrix_world
        me = o.data
        wverts = [mw @ v.co for v in me.vertices]
        mats = [m.name if m else "NONE" for m in me.materials]
        nm = mw.to_3x3()
        for p in me.polygons:
            if p.area < area_tol * 0.5:
                continue
            pts = [wverts[vi] for vi in p.vertices]
            n = (nm @ p.normal).normalized()
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            # Exclude ground-level Z=0 underside/site faces
            if abs(n.z) > 0.99 and abs(c.z) < 0.025:
                continue
            d = n.dot(pts[0])
            mn = (min(q.x for q in pts), min(q.y for q in pts), min(q.z for q in pts))
            mx = (max(q.x for q in pts), max(q.y for q in pts), max(q.z for q in pts))
            key = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
            mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            buckets[key].append((d, mn, mx, n, pts, c, o.name, mat))

    diff_hits, same_hits = [], []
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
                    q1 = [((p - ci).dot(t1), (p - ci).dot(t2)) for p in ptsi]
                    if poly_area_2d(q1) < 0:
                        q1 = list(reversed(q1))
                q2 = [((p - ci).dot(t1), (p - ci).dot(t2)) for p in ptsj]
                if poly_area_2d(q2) < 0:
                    q2 = list(reversed(q2))
                clipped = clip_poly_2d(q1, q2)
                if len(clipped) < 3:
                    continue
                ov = abs(poly_area_2d(clipped))
                if ov >= area_tol:
                    rec = {
                        "obj_a": obji, "mat_a": mati,
                        "obj_b": objj, "mat_b": matj,
                        "dist_mm": round(pdist * 1000.0, 2),
                        "area_m2": round(ov, 4),
                        "center": [round(ci.x, 2), round(ci.y, 2), round(ci.z, 2)],
                    }
                    if mati != matj:
                        diff_hits.append(rec)
                    else:
                        same_hits.append(rec)
    return diff_hits, same_hits


def check_blocked_glazing(mesh_objs, max_dist=0.45):
    opaque_verts, opaque_polys, opaque_meta = [], [], []
    glass_panes = []
    v_off = 0
    for o in mesh_objs:
        mw = o.matrix_world
        me = o.data
        wverts = [mw @ v.co for v in me.vertices]
        mats = [m.name if m else "NONE" for m in me.materials]
        nm = mw.to_3x3()
        is_glass_mat = [
            any(k in mn.lower() for k in ("glass", "glaz", "window", "mirror"))
            and "spandrel" not in mn.lower()
            and "seafoam" not in mn.lower()
            and "mirror" not in mn.lower()
            for mn in mats
        ]
        # Build BVH from opaque faces
        local_idx = {}
        for p in me.polygons:
            mi = p.material_index
            mname = mats[mi] if mi < len(mats) else "NONE"
            is_g = is_glass_mat[mi] if mi < len(is_glass_mat) else False
            pts = [wverts[vi] for vi in p.vertices]
            n = (nm @ p.normal).normalized()
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            if is_g:
                # Only exterior vertical glass panes
                if abs(n.z) < 0.25 and p.area >= 0.15:
                    # Determine outward normal: building main facade faces +X (x>-1), -X (x<-12), +Y (y>56), -Y (y<-56)
                    if abs(n.x) > 0.8 and (c.x > -1.0 or c.x < -12.0):
                        glass_panes.append((o.name, mname, pts, c, n))
                    elif abs(n.y) > 0.8 and (abs(c.y) > 55.0):
                        glass_panes.append((o.name, mname, pts, c, n))
            else:
                if any(k in mname.lower() for k in ("frame", "mullion", "transom", "trim", "curb")):
                    continue
                poly_ids = []
                for vi in p.vertices:
                    if vi not in local_idx:
                        local_idx[vi] = v_off
                        opaque_verts.append(wverts[vi])
                        v_off += 1
                    poly_ids.append(local_idx[vi])
                for k in range(1, len(poly_ids) - 1):
                    opaque_polys.append((poly_ids[0], poly_ids[k], poly_ids[k + 1]))
                    opaque_meta.append((o.name, mname))

    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys, all_triangles=True)
    blocked = []
    # Deduplicate double-sided glass faces by rounded center
    seen_c = set()
    checked = 0
    for oname, mname, pts, c, n in glass_panes:
        ck = (round(c.x, 1), round(c.y, 1), round(c.z, 1))
        if ck in seen_c:
            continue
        seen_c.add(ck)
        # Ensure normal points inward into building
        inward = -n
        if abs(n.x) > 0.8:
            if c.x > -5.0 and inward.x > 0:
                inward = -inward
            elif c.x < -8.0 and inward.x < 0:
                inward = -inward
        elif abs(n.y) > 0.8:
            if c.y > 0.0 and inward.y > 0:
                inward = -inward
            elif c.y < 0.0 and inward.y < 0:
                inward = -inward

        checked += 1
        ref = Vector((0, 0, 1))
        t1 = inward.cross(ref).normalized()
        t2 = t1.cross(inward).normalized()
        xs = [(p - c).dot(t1) for p in pts]
        ys = [(p - c).dot(t2) for p in pts]
        hw = 0.25 * (max(xs) - min(xs))
        hh = 0.25 * (max(ys) - min(ys))
        sample_pts = [
            c,
            c + t1 * hw + t2 * hh,
            c - t1 * hw + t2 * hh,
            c + t1 * hw - t2 * hh,
            c - t1 * hw - t2 * hh,
        ]
        hits = 0
        hit_info = None
        for sp in sample_pts:
            loc, hn, idx, dist = bvh.ray_cast(sp + inward * 0.06, inward, max_dist - 0.06)
            if loc is not None:
                hits += 1
                hit_info = (opaque_meta[idx][0], opaque_meta[idx][1], round(dist + 0.06, 3))
        if hits >= 3:
            blocked.append({
                "glass_obj": oname, "center": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                "hits": hits, "blocker": hit_info,
            })
    return checked, blocked


def setup_cycles(samples=14, res_x=864, res_y=576):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 5
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0

    bpy.ops.mesh.primitive_plane_add(size=400.0, location=(0.0, 0.0, -0.02))
    gnd = bpy.context.active_object
    gnd.name = "V3_Tmp_Ground"
    gm = bpy.data.materials.new("V3_Tmp_Lawn")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.14, 0.22, 0.09, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(gm)

    world = bpy.data.worlds.new("V3_Daylight")
    sc.world = world
    world.use_nodes = True
    wn = world.node_tree.nodes
    wl = world.node_tree.links
    wn.clear()
    wout = wn.new("ShaderNodeOutputWorld")
    bg = wn.new("ShaderNodeBackground")
    sky = wn.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(135.0)
    bg.inputs["Strength"].default_value = 0.16
    wl.new(sky.outputs["Color"], bg.inputs["Color"])
    wl.new(bg.outputs["Background"], wout.inputs["Surface"])

    cam_data = bpy.data.cameras.new("V3_Cam")
    cam_obj = bpy.data.objects.new("V3_Cam", cam_data)
    sc.collection.objects.link(cam_obj)
    sc.camera = cam_obj
    return sc, sky, bg, cam_obj, cam_data


def render_cam(sc, cam_obj, cam_data, name, loc, tgt, lens=24.0):
    cam_obj.location = Vector(loc)
    d = Vector(tgt) - Vector(loc)
    cam_obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam_data.lens = lens
    cam_data.clip_start = 0.06
    cam_data.clip_end = 500.0
    sc.render.filepath = os.path.join(RENDERS_DIR, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print(f"[V3-YONG] Rendered {name}", flush=True)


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

    # Check glass shaders
    glass_shaders = {}
    for m in bpy.data.materials:
        if any(k in m.name.lower() for k in ("glass", "glaz", "mirror")):
            ntypes = sorted(set(n.type for n in m.node_tree.nodes)) if m.use_nodes else []
            glass_shaders[m.name] = ntypes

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
        "sat_6mm_diff_samples": diff6[:15],
        "sat_6mm_same_samples": same6[:15],
        "glazing_panes_checked": panes_45,
        "blocked_glazing_count": len(blocked_45),
        "blocked_glazing_samples": blocked_45[:15],
        "glass_shaders": glass_shaders,
    }
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"[V3-YONG] Audit: diff6={len(diff6)} same6={len(same6)} blk={len(blocked_45)}/{panes_45}", flush=True)

    sc, sky, bg, cam_obj, cam_data = setup_cycles(samples=14, res_x=864, res_y=576)
    ext_probes = [
        ("ext_p01_east_canopy_brick_shrubs", ( 22.0,  12.0,  2.2), (  0.0,   9.5,  2.4), 30.0,  135.0),
        ("ext_p02_ne_pier_and_stairwell",    ( 22.0,  50.0, 14.5), ( -1.0,  38.0, 14.5), 34.0,  120.0),
        ("ext_p03_sw_alcove_and_west_base",  (-32.0, -56.0,  3.2), (-12.5, -42.0,  2.8), 28.0, -125.0),
    ]
    for name, loc, tgt, lens, az in ext_probes:
        sky.sun_rotation = math.radians(az)
        render_cam(sc, cam_obj, cam_data, name, loc, tgt, lens=lens)

    # Interior probes at neutral physical exposure=0.25 (honest native lighting check)
    sc.cycles.samples = 16
    bg.inputs["Strength"].default_value = 0.14
    sc.view_settings.exposure = 0.25
    sky.sun_rotation = math.radians(135.0)
    int_probes = [
        ("int_p01_f1_ada_restroom_stalls",     (-12.2, -15.2,  1.55), ( -9.2, -11.4,  1.25), 19.0),
        ("int_p02_f1_west_empty_hall",         ( -9.5, -24.0,  1.65), (-12.5, -34.0,  1.45), 20.0),
        ("int_p03_f1_sw_base_wing",            (-15.5, -42.0,  1.65), (-16.8, -51.0,  1.45), 20.0),
        ("int_p04_f5_typical_office",          ( -1.0,  21.5, 13.70), ( -4.5,  24.5, 13.30), 20.0),
        ("int_p05_f8_corridor_and_elevators",  ( -6.9,   8.0, 21.80), ( -6.9,  50.0, 21.50), 22.0),
        ("int_p06_se_stairwell_mid",           ( -2.2, -57.2, 14.00), ( -4.2, -59.8, 13.50), 18.0),
        ("int_p07_f10_stairwell_top",          ( -2.2, -57.2, 27.30), ( -4.2, -59.8, 27.10), 18.0),
    ]
    for name, loc, tgt, lens in int_probes:
        render_cam(sc, cam_obj, cam_data, name, loc, tgt, lens=lens)

    print("[V3-YONG] ALL_PROBES_DONE", flush=True)


if __name__ == "__main__":
    main()
