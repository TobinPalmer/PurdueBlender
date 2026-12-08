#!/usr/bin/env python3
"""Independent verifier-3 audit & probe renderer for Rank 95 Baptist Student Foundation (review_r01)."""
import hashlib
import json
import math
import os
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_baptist_student_foundation_c3d8114"
ASSET_BLEND = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/review_r01")
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")
os.makedirs(RENDERS_DIR, exist_ok=True)

ORIGIN_X = -445.138961
ORIGIN_Y = -113.036819
THETA_RAD = math.radians(1.651927)
COS_T = math.cos(THETA_RAD)
SIN_T = math.sin(THETA_RAD)


def uv_to_world(u, v, z):
    return (ORIGIN_X + u * COS_T - v * SIN_T, ORIGIN_Y + u * SIN_T + v * COS_T, z)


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


def run_sat_audit(mesh_objs, center_xy, dist_tol=0.006, area_tol=0.004):
    cx, cy = center_xy
    tris = []
    for o in mesh_objs:
        me = o.data
        mw = o.matrix_world
        mats = [m.name if m else "NONE" for m in me.materials]
        me.calc_loop_triangles()
        wverts = [mw @ v.co for v in me.vertices]
        for lt in me.loop_triangles:
            p0, p1, p2 = wverts[lt.vertices[0]], wverts[lt.vertices[1]], wverts[lt.vertices[2]]
            e1 = p1 - p0
            e2 = p2 - p0
            cr = e1.cross(e2)
            area = 0.5 * cr.length
            if area < area_tol:
                continue
            n = cr.normalized()
            c = (p0 + p1 + p2) / 3.0
            # Skip ground-plane coplanar Z=0 faces (sidewalk/slab bottom)
            if abs(n.z) > 0.99 and abs(c.z) < 0.025:
                continue
            r0 = Vector((p0.x - cx, p0.y - cy, p0.z))
            r1 = Vector((p1.x - cx, p1.y - cy, p1.z))
            r2 = Vector((p2.x - cx, p2.y - cy, p2.z))
            d = n.dot(r0)
            mn = (min(r0.x, r1.x, r2.x), min(r0.y, r1.y, r2.y), min(r0.z, r1.z, r2.z))
            mx = (max(r0.x, r1.x, r2.x), max(r0.y, r1.y, r2.y), max(r0.z, r1.z, r2.z))
            mat = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            tris.append((o.name, mat, n, d, (r0, r1, r2), mn, mx, c))

    buckets = {}
    for idx, t in enumerate(tris):
        n = t[2]
        key = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
        buckets.setdefault(key, []).append(idx)

    diff_hits = []
    same_hits = []
    seen = set()
    for key, idxs in buckets.items():
        if len(idxs) < 2:
            continue
        idxs.sort(key=lambda i: tris[i][3])
        n0 = tris[idxs[0]][2]
        ref = Vector((1, 0, 0)) if abs(n0.x) < 0.8 else Vector((0, 1, 0))
        t1 = n0.cross(ref).normalized()
        t2 = n0.cross(t1).normalized()
        for a_i, ia in enumerate(idxs):
            oa, ma, na, da, ptsa, mna, mxa, ca = tris[ia]
            for b_i in range(a_i + 1, len(idxs)):
                ib = idxs[b_i]
                ob, mb, nb, db, ptsb, mnb, mxb, cb = tris[ib]
                if db - da > dist_tol:
                    break
                if na.dot(nb) < 0.995:
                    continue
                if (mxa[0] < mnb[0] - dist_tol or mxb[0] < mna[0] - dist_tol or
                        mxa[1] < mnb[1] - dist_tol or mxb[1] < mna[1] - dist_tol or
                        mxa[2] < mnb[2] - dist_tol or mxb[2] < mna[2] - dist_tol):
                    continue
                q1 = [(p.dot(t1), p.dot(t2)) for p in ptsa]
                q2 = [(p.dot(t1), p.dot(t2)) for p in ptsb]
                if poly_area_2d(q1) < 0:
                    q1 = list(reversed(q1))
                if poly_area_2d(q2) < 0:
                    q2 = list(reversed(q2))
                clipped = clip_poly_2d(q1, q2)
                ov_area = abs(poly_area_2d(clipped))
                if ov_area >= area_tol:
                    sig = (tuple(sorted([ma, mb])), round(ca.x, 1), round(ca.y, 1), round(ca.z, 1))
                    if sig in seen:
                        continue
                    seen.add(sig)
                    rec = {
                        "obj_a": oa, "mat_a": ma, "obj_b": ob, "mat_b": mb,
                        "dist_mm": round((db - da) * 1000.0, 2),
                        "area_m2": round(ov_area, 4),
                        "center": [round(ca.x, 2), round(ca.y, 2), round(ca.z, 2)],
                        "normal": [round(na.x, 2), round(na.y, 2), round(na.z, 2)],
                    }
                    if ma != mb:
                        diff_hits.append(rec)
                    else:
                        same_hits.append(rec)
    return diff_hits, same_hits


def check_blocked_glazing(mesh_objs, max_dist=0.55):
    all_verts = []
    all_tris = []
    tri_meta = []
    v_off = 0
    glass_panes = []
    for o in mesh_objs:
        me = o.data
        mw = o.matrix_world
        mats = [m.name if m else "NONE" for m in me.materials]
        me.calc_loop_triangles()
        wverts = [mw @ v.co for v in me.vertices]
        is_glass_obj = "Glass" in o.name
        if not is_glass_obj:
            for wv in wverts:
                all_verts.append(wv)
            for lt in me.loop_triangles:
                mat = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
                if "Glass" in mat or "Mirror" in mat:
                    continue
                all_tris.append((v_off + lt.vertices[0], v_off + lt.vertices[1], v_off + lt.vertices[2]))
                tri_meta.append((o.name, mat))
            v_off += len(wverts)
        for p in me.polygons:
            mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            if "Glass" not in mat:
                continue
            pts = [wverts[vi] for vi in p.vertices]
            if len(pts) < 3:
                continue
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            if n.length < 1e-6:
                continue
            n.normalize()
            if abs(n.z) > 0.5:
                continue
            if p.area < 0.08:
                continue
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            glass_panes.append((o.name, mat, c, n, pts, p.area))

    bvh = BVHTree.FromPolygons(all_verts, all_tris)
    # Deduplicate two-sided glass panes by rounded center
    uniq = {}
    for g in glass_panes:
        key = (round(g[2].x, 2), round(g[2].y, 2), round(g[2].z, 2))
        if key not in uniq or g[5] > uniq[key][5]:
            uniq[key] = g
    panes = list(uniq.values())

    # Building center in world coords to orient inward normal
    bcenter = Vector(uv_to_world(12.0, 12.0, 2.0))
    blocked = []
    for oname, mat, c, n, pts, area in panes:
        to_in = (bcenter - c)
        to_in.z = 0
        inward = n if n.dot(to_in) >= 0 else -n
        # Compute 4 quadrant sample points inside the pane
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        # Tangent vectors along pane
        up = Vector((0, 0, 1))
        horiz = inward.cross(up).normalized()
        span_h = max(abs((p - c).dot(horiz)) for p in pts)
        span_v = max(abs(p.z - c.z) for p in pts)
        hits = []
        for sh in (-0.45, 0.45):
            for sv in (-0.45, 0.45):
                orig = c + horiz * (sh * span_h) + up * (sv * span_v) + inward * 0.06
                loc, norm, idx, dist = bvh.ray_cast(orig, inward, max_dist)
                if loc is not None and dist >= 0.01:
                    ho, hm = tri_meta[idx]
                    # Ignore window frame/mullion/sill/casing right next to pane edge if dist < 0.08
                    if dist < 0.08 and any(k in hm for k in ("Mullion", "Frame", "Alum", "Limestone", "Casing")):
                        continue
                    hits.append((round(dist, 3), ho, hm))
        if len(hits) >= 2:
            # Convert center back to local (u, v, z) for easy diagnosis
            dx = c.x - ORIGIN_X
            dy = c.y - ORIGIN_Y
            u = dx * COS_T + dy * SIN_T
            v = -dx * SIN_T + dy * COS_T
            blocked.append({
                "pane_obj": oname,
                "uvz": [round(u, 2), round(v, 2), round(c.z, 2)],
                "area": round(area, 2),
                "hits": hits[:4],
            })
    return len(panes), blocked


def setup_cycles(is_interior=False, samples=20, res_x=960, res_y=640, sun_az=145.0):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6 if is_interior else 4
    sc.cycles.diffuse_bounces = 4 if is_interior else 2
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
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(sun_az)
    sky.air_density = 1.2
    bg.inputs["Strength"].default_value = 0.06 if is_interior else 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    if not is_interior:
        bpy.ops.mesh.primitive_plane_add(size=160.0, location=uv_to_world(12.0, 12.0, -0.02))
        gp = bpy.context.active_object
        gp.name = "V3_Ground"
        gm = bpy.data.materials.new("V3_GroundMat")
        gm.use_nodes = True
        bsdf = gm.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (0.28, 0.31, 0.25, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.94
        gp.data.materials.append(gm)
    return sc, sky


def render_cam(sc, name, loc_uv, tgt_uv, lens=26.0):
    cd = bpy.data.cameras.new("V3_Cam")
    cd.lens = lens
    cd.clip_start = 0.06
    cd.clip_end = 400.0
    co = bpy.data.objects.new("V3_Cam", cd)
    sc.collection.objects.link(co)
    sc.camera = co
    loc = Vector(uv_to_world(*loc_uv))
    tgt = Vector(uv_to_world(*tgt_uv))
    co.location = loc
    co.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    out_p = os.path.join(RENDERS_DIR, f"{name}.png")
    sc.render.filepath = out_p
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
    print(f"[V3] Rendered {name}")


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
    bad_lights = [
        o.name for o in light_objs
        if o.visible_camera or o.visible_glossy or o.visible_transmission
    ]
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

    center_xy = (0.5 * (mn.x + mx.x), 0.5 * (mn.y + mx.y))
    diff5, same5 = run_sat_audit(mesh_objs, center_xy, dist_tol=0.005, area_tol=0.004)
    diff6, same6 = run_sat_audit(mesh_objs, center_xy, dist_tol=0.006, area_tol=0.004)
    panes_45, blocked_45 = check_blocked_glazing(mesh_objs, max_dist=0.45)
    panes_85, blocked_85 = check_blocked_glazing(mesh_objs, max_dist=0.85)

    # List light positions in UVZ and object names
    lights_info = []
    for lo in light_objs:
        p = lo.matrix_world.translation
        dx, dy = p.x - ORIGIN_X, p.y - ORIGIN_Y
        u = dx * COS_T + dy * SIN_T
        v = -dx * SIN_T + dy * COS_T
        lights_info.append({
            "name": lo.name,
            "energy": round(lo.data.energy, 1),
            "uvz": [round(u, 2), round(v, 2), round(p.z, 2)],
        })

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
        "sat_5mm_diff_count": len(diff5),
        "sat_5mm_same_count": len(same5),
        "sat_6mm_diff_count": len(diff6),
        "sat_6mm_same_count": len(same6),
        "sat_6mm_diff_samples": diff6[:12],
        "sat_6mm_same_samples": same6[:12],
        "glazing_panes_checked": panes_45,
        "blocked_glazing_045m": blocked_45,
        "blocked_glazing_085m": blocked_85,
        "mesh_names": sorted(o.name for o in mesh_objs),
        "lights_summary": lights_info,
    }
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"[V3] Audit written: diff5={len(diff5)} same5={len(same5)} diff6={len(diff6)} same6={len(same6)} blk45={len(blocked_45)} blk85={len(blocked_85)}")

    # Render exterior probes
    sc, sky = setup_cycles(is_interior=False, samples=20, res_x=960, res_y=640)
    ext_probes = [
        ("ext_p01_sw_entry_sign_close", (-7.5, -4.0, 1.9),  ( 3.2,  6.5, 2.2), 34.0, 215.0),
        ("ext_p02_west_fins_windows",   (-11.0, 14.5, 2.0), ( 0.8, 14.5, 2.1), 32.0, 250.0),
        ("ext_p03_se_courtyard_close",  (24.5, -1.5, 2.2),  (17.5,  8.5, 2.1), 32.0, 130.0),
        ("ext_p04_ne_north_well_close", (26.5, 31.5, 2.5),  (19.5, 22.0, 1.8), 32.0,  60.0),
    ]
    for name, loc, tgt, lens, az in ext_probes:
        sky.sun_rotation = math.radians(az)
        render_cam(sc, name, loc, tgt, lens=lens)

    # Reopen clean for interior probes (no ground plane blocking basement)
    bpy.ops.wm.open_mainfile(filepath=ASSET_BLEND)
    sc, sky = setup_cycles(is_interior=True, samples=22, res_x=960, res_y=640, sun_az=145.0)
    int_probes = [
        ("int_p01_vestibule_down_stairs", ( 1.9, 13.5, 0.9),  ( 1.9, 16.5, -1.0), 20.0),
        ("int_p02_vestibule_up_gap",      ( 2.6, 10.6, 1.05), ( 3.1, 13.8,  1.20), 26.0),
        ("int_p03_sanctuary_north_back",  (11.0,  2.5, 2.55), (10.5, 13.5,  2.40), 22.0),
        ("int_p04_seminar_room",          (11.0, 17.5, 2.45), (15.5, 21.8,  2.15), 22.0),
        ("int_p05_fellowship_east_wall",  (18.0, 17.0, 2.55), (23.2, 13.5,  2.55), 20.0),
        ("int_p06_coffeehouse_bar",       ( 6.5,  4.0, -0.30),(13.5, 10.8, -0.55), 22.0),
        ("int_p07_ace_pantry_sw_corner",  (22.0, 16.5, -0.25),(17.5, 10.8, -0.45), 22.0),
        ("int_p08_lower_restroom",        ( 2.2, 17.0, -0.35),( 1.8, 22.0, -0.60), 20.0),
    ]
    for name, loc, tgt, lens in int_probes:
        render_cam(sc, name, loc, tgt, lens=lens)


if __name__ == "__main__":
    main()
