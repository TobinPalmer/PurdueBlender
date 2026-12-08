#!/usr/bin/env python3
"""Independent verifier-1 audit & probe renderer for Rank 105 Horticulture Building (HORT, review_r01)."""
import hashlib
import json
import math
import os
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "horticulture_building"
ASSET_BLEND = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/review_r01")
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")
os.makedirs(RENDERS_DIR, exist_ok=True)

ANG_U = math.radians(-1.29708)
UX, UY = math.cos(ANG_U), math.sin(ANG_U)
VX, VY = -math.sin(ANG_U), math.cos(ANG_U)


def uvz(u, v, z):
    return Vector((u * UX + v * VX, u * UY + v * VY, z))


def w_to_uv(p):
    return (p.x * UX + p.y * UY, p.x * VX + p.y * VY, p.z)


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


def run_sat_audit(mesh_objs, dist_tol=0.005, area_tol=0.005):
    faces = []
    for o in mesh_objs:
        me = o.data
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "NONE" for m in me.materials]
        wverts = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            if p.area < area_tol * 0.8:
                continue
            pts = [wverts[vi] for vi in p.vertices]
            n = (nm @ p.normal).normalized()
            c = mw @ p.center
            if abs(n.z) > 0.99 and abs(c.z) < 0.02:
                continue
            d = n.dot(pts[0])
            xs = [q.x for q in pts]; ys = [q.y for q in pts]; zs = [q.z for q in pts]
            mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            faces.append((o.name, mat, n, d, pts, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)), c))

    buckets = {}
    for idx, f in enumerate(faces):
        n = f[2]
        key = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
        buckets.setdefault(key, []).append(idx)

    diff_hits = []
    same_hits = []
    for key, idxs in buckets.items():
        if len(idxs) < 2:
            continue
        idxs.sort(key=lambda i: faces[i][3])
        n0 = faces[idxs[0]][2]
        ref = Vector((1, 0, 0)) if abs(n0.x) < 0.8 else Vector((0, 1, 0))
        t1 = n0.cross(ref).normalized()
        t2 = n0.cross(t1).normalized()
        for a_i, ia in enumerate(idxs):
            oa, ma, na, da, ptsa, ba, ca = faces[ia]
            for b_i in range(a_i + 1, len(idxs)):
                ib = idxs[b_i]
                ob, mb, nb, db, ptsb, bb, cb = faces[ib]
                if db - da > dist_tol:
                    break
                if na.dot(nb) < 0.99:
                    continue
                if ba[1] + dist_tol < bb[0] or bb[1] + dist_tol < ba[0]: continue
                if ba[3] + dist_tol < bb[2] or bb[3] + dist_tol < ba[2]: continue
                if ba[5] + dist_tol < bb[4] or bb[5] + dist_tol < ba[4]: continue
                q1 = [(p.dot(t1), p.dot(t2)) for p in ptsa]
                q2 = [(p.dot(t1), p.dot(t2)) for p in ptsb]
                if poly_area_2d(q1) < 0: q1.reverse()
                if poly_area_2d(q2) < 0: q2.reverse()
                clipped = clip_poly_2d(q1, q2)
                ov_area = abs(poly_area_2d(clipped))
                if ov_area >= area_tol:
                    uvp = w_to_uv(ca)
                    rec = {
                        "obj_a": oa, "mat_a": ma, "obj_b": ob, "mat_b": mb,
                        "dist_mm": round((db - da) * 1000.0, 2),
                        "area_m2": round(ov_area, 4),
                        "uvz": [round(uvp[0], 2), round(uvp[1], 2), round(uvp[2], 2)],
                        "normal": [round(na.x, 2), round(na.y, 2), round(na.z, 2)],
                    }
                    if ma != mb:
                        diff_hits.append(rec)
                    else:
                        same_hits.append(rec)
    diff_hits.sort(key=lambda r: -r["area_m2"])
    same_hits.sort(key=lambda r: -r["area_m2"])
    return diff_hits, same_hits


def check_blocked_glazing(mesh_objs, max_dist=0.45):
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
        is_glass_obj = "glass" in o.name.lower() or "glaz" in o.name.lower()
        if not is_glass_obj:
            for wv in wverts:
                all_verts.append(wv)
            for lt in me.loop_triangles:
                mat = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
                if "glass" in mat.lower() or "mirror" in mat.lower():
                    continue
                all_tris.append((v_off + lt.vertices[0], v_off + lt.vertices[1], v_off + lt.vertices[2]))
                tri_meta.append((o.name, mat))
            v_off += len(wverts)
        for p in me.polygons:
            mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            if "glass" not in mat.lower():
                continue
            if "vitrine" in o.name.lower() or "int" in o.name.lower():
                continue
            pts = [wverts[vi] for vi in p.vertices]
            if len(pts) < 3 or p.area < 0.08:
                continue
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            if n.length < 1e-6:
                continue
            n.normalize()
            if abs(n.z) > 0.5:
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
    for oname, mat, c, n, pts, area in panes:
        # Determine inward direction: check which side hits interior / building mass
        # For U-shaped building, test both sides at short distance and orient toward building interior
        uvp = w_to_uv(c)
        # Heuristic inward vector based on U-shaped wing geometry:
        u, v, z = uvp
        if abs(n.x) > abs(n.y):
            # E/W facing wall
            if u < -26.0: inward = Vector((UX, UY, 0))
            elif u > 26.0: inward = Vector((-UX, -UY, 0))
            elif u < 0.0: inward = Vector((-UX, -UY, 0)) # Courtyard facing East -> inward is West
            else: inward = Vector((UX, UY, 0))           # Courtyard facing West -> inward is East
        else:
            # N/S facing wall
            if v > 15.0: inward = Vector((-VX, -VY, 0))
            elif v < -16.0: inward = Vector((VX, VY, 0))
            elif u > 12.0 and v < -4.0: inward = Vector((VX, VY, 0))
            else: inward = Vector((VX, VY, 0))
        inward.normalize()

        up = Vector((0, 0, 1))
        horiz = inward.cross(up).normalized()
        span_h = max(abs((p - c).dot(horiz)) for p in pts)
        span_v = max(abs(p.z - c.z) for p in pts)
        hits = []
        for sh in (-0.40, 0.40):
            for sv in (-0.40, 0.40):
                orig = c + horiz * (sh * span_h) + up * (sv * span_v) + inward * 0.06
                loc, norm, idx, dist = bvh.ray_cast(orig, inward, max_dist)
                if loc is not None and dist >= 0.01:
                    ho, hm = tri_meta[idx]
                    if dist < 0.08 and any(k in hm.lower() for k in ("mullion", "frame", "bronze", "stone", "trim")):
                        continue
                    hits.append((round(dist, 3), ho, hm))
        if len(hits) >= 3:
            blocked.append({
                "pane_obj": oname,
                "uvz": [round(u, 2), round(v, 2), round(z, 2)],
                "area": round(area, 2),
                "hits": hits[:4],
            })
    return len(panes), blocked


def setup_cycles(is_interior=False, samples=14, res_x=840, res_y=540, sun_az=40.0):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_light_tree = False
    sc.cycles.max_bounces = 5 if is_interior else 4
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
    sc.view_settings.exposure = 0.25 if is_interior else 0.0

    w = bpy.data.worlds.new("V1_HORT_Sky")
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
    bg.inputs["Strength"].default_value = 0.10 if is_interior else 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    if not is_interior:
        bpy.ops.mesh.primitive_plane_add(size=240.0, location=(0.0, 0.0, -0.01))
        gp = bpy.context.active_object
        gp.name = "V1_Ground"
        gm = bpy.data.materials.new("V1_GroundMat")
        gm.use_nodes = True
        bsdf = gm.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (0.14, 0.18, 0.12, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.95
        gp.data.materials.append(gm)
    return sc, sky


def render_cam(sc, name, loc_uv, tgt_uv, lens=26.0):
    cd = bpy.data.cameras.new("V1_Cam")
    cd.lens = lens
    cd.clip_start = 0.06
    cd.clip_end = 500.0
    co = bpy.data.objects.new("V1_Cam", cd)
    sc.collection.objects.link(co)
    sc.camera = co
    loc = uvz(*loc_uv)
    tgt = uvz(*tgt_uv)
    co.location = loc
    co.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    out_p = os.path.join(RENDERS_DIR, f"{name}.png")
    sc.render.filepath = out_p
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
    print(f"[V1] Rendered {name}", flush=True)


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

    diff5, same5 = run_sat_audit(mesh_objs, dist_tol=0.005, area_tol=0.005)
    diff6, same6 = run_sat_audit(mesh_objs, dist_tol=0.006, area_tol=0.004)
    panes, blocked = check_blocked_glazing(mesh_objs, max_dist=0.45)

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
        "sat_5mm_same_facing_diff_count": len(diff5),
        "sat_5mm_same_facing_same_count": len(same5),
        "sat_6mm_same_facing_diff_count": len(diff6),
        "sat_6mm_same_facing_same_count": len(same6),
        "sat_6mm_diff_samples": diff6[:15],
        "sat_6mm_same_samples": same6[:20],
        "glazing_panes_checked": panes,
        "blocked_glazing_count": len(blocked),
        "blocked_glazing_samples": blocked[:20],
    }
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"[V1] HORT_R01 Audit: sha={sha[:12]} diff5={len(diff5)} same5={len(same5)} diff6={len(diff6)} same6={len(same6)} blk45={len(blocked)}/{panes}", flush=True)

    # 3 Independent Exterior Closeups
    sc, sky = setup_cycles(is_interior=False, samples=14, res_x=840, res_y=540, sun_az=35.0)
    render_cam(sc, "ext_p01_north_portal_close",  (  0.15,  33.0,  2.6), (  0.15,  18.6,  5.6), 34.0)
    sky.sun_rotation = math.radians(230.0)
    render_cam(sc, "ext_p02_west_arched_portal",  (-50.0,    2.5,  3.2), (-31.8,    2.5,  6.5), 32.0)
    render_cam(sc, "ext_p03_south_annex_egress",  (-12.0,  -35.0,  3.2), (-21.0,  -12.0,  3.5), 30.0)

    # 5 Independent Interior Probes (100% Native Illumination — checking unshown/suspect rooms!)
    bpy.ops.wm.open_mainfile(filepath=ASSET_BLEND)
    sc, sky = setup_cycles(is_interior=True, samples=16, res_x=840, res_y=540, sun_az=210.0)
    int_probes = [
        ("int_p01_L1_restroom_full",         (-25.0,  -9.0, 1.65), (-29.5,  -4.0, 1.35), 20.0),
        ("int_p02_L1_west_corridor_north",   (-13.6,  -5.0, 1.75), (-13.6,  14.0, 1.65), 21.0),
        ("int_p03_L2_east_restroom_probe",   ( 16.5,  10.5, 5.55), ( 21.5,  14.0, 5.25), 20.0),
        ("int_p04_L3_nw_herbarium_stacks",   (-29.0,   8.0, 9.55), (-21.0,  16.5, 9.25), 21.0),
        ("int_p05_L3_east_stair_and_lab",    ( 22.0,  12.0, 9.55), ( 29.0,   5.2, 9.35), 21.0),
    ]
    for name, loc, tgt, lens in int_probes:
        render_cam(sc, name, loc, tgt, lens=lens)
    print("HORT_R01_VERIFY_DONE", flush=True)


if __name__ == "__main__":
    main()
