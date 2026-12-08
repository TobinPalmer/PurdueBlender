#!/usr/bin/env python3
"""Strict reopened hygiene & exact Sutherland-Hodgman 2D-clipped SAT audit for Baptist Student Foundation."""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_baptist_student_foundation_c3d8114"
ASSET_BLEND = Path(f"modular/buildings/{ASSET_ID}.blend").resolve()
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"


def poly_area_2d(p):
    return 0.5 * sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))


def clip_poly_2d(sub, clp):
    out = list(sub)
    for i in range(len(clp)):
        a, b = clp[i], clp[(i + 1) % len(clp)]
        inp, out = out, []
        if not inp:
            break
        def ins(pt):
            return (b[0] - a[0]) * (pt[1] - a[1]) - (b[1] - a[1]) * (pt[0] - a[0]) >= -1e-9
        def inter(s, e):
            d1 = (b[0] - a[0]) * (s[1] - a[1]) - (b[1] - a[1]) * (s[0] - a[0])
            d2 = (b[0] - a[0]) * (e[1] - a[1]) - (b[1] - a[1]) * (e[0] - a[0])
            t = d1 / (d1 - d2) if abs(d1 - d2) > 1e-12 else 0.0
            return (s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1]))
        s = inp[-1]
        for e in inp:
            if ins(e):
                if not ins(s):
                    out.append(inter(s, e))
                out.append(e)
            elif ins(s):
                out.append(inter(s, e))
            s = e
    return out


def main():
    out_json = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    sha = hashlib.sha256(ASSET_BLEND.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_BLEND))
    sc = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    col_objs = list(col.all_objects) if col else []
    scene_objs = list(sc.objects)
    col_set = set(col_objs)
    leaked = [o.name for o in scene_objs if o not in col_set]
    mesh_objs = [o for o in col_objs if o.type == "MESH"]
    light_objs = [o for o in col_objs if o.type == "LIGHT"]
    cam_objs = [o for o in scene_objs if o.type == "CAMERA"]
    bad_lights = [
        o.name for o in light_objs
        if o.visible_camera or o.visible_glossy or o.visible_transmission
    ]
    packed_imgs = sorted(im.name for im in bpy.data.images if im.packed_file is not None)
    unpacked_imgs = sorted(im.name for im in bpy.data.images if im.packed_file is None and im.source == "FILE")
    ext_libs = [l.filepath for l in bpy.data.libraries]

    total_verts = sum(len(o.data.vertices) for o in mesh_objs)
    total_faces = sum(len(o.data.polygons) for o in mesh_objs)
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    faces = []
    for o in mesh_objs:
        me = o.data
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "NONE" for m in me.materials]
        for corner in o.bound_box:
            w = mw @ Vector(corner)
            mn.x, mn.y, mn.z = min(mn.x, w.x), min(mn.y, w.y), min(mn.z, w.z)
            mx.x, mx.y, mx.z = max(mx.x, w.x), max(mx.y, w.y), max(mx.z, w.z)
        for p in me.polygons:
            if p.area < 0.005:
                continue
            pts = [mw @ me.vertices[vi].co for vi in p.vertices]
            n = (nm @ p.normal).normalized()
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            if abs(n.z) > 0.99 and abs(c.z) < 0.025:
                continue
            fmn = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
            fmx = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
            mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            faces.append((o.name, mat, n, n.dot(pts[0]), pts, fmn, fmx, c))

    bins = {}
    for idx, f in enumerate(faces):
        n = f[2]
        bins.setdefault((round(n.x, 2), round(n.y, 2), round(n.z, 2)), []).append(idx)

    diff_counts = {}
    diff_samples = {}
    same_samples = []
    seen = set()
    for key, idxs in bins.items():
        if len(idxs) < 2:
            continue
        idxs.sort(key=lambda i: faces[i][3])
        n0 = faces[idxs[0]][2]
        ref = Vector((1, 0, 0)) if abs(n0.x) < 0.8 else Vector((0, 1, 0))
        uax = n0.cross(ref).normalized()
        vax = n0.cross(uax).normalized()
        for a_pos, ia in enumerate(idxs):
            oa, ma, na, da, ptsa, mna, mxa, ca = faces[ia]
            for b_pos in range(a_pos + 1, len(idxs)):
                ib = idxs[b_pos]
                ob, mb, nb, db, ptsb, mnb, mxb, cb = faces[ib]
                if db - da > 0.006:
                    break
                if na.dot(nb) < 0.999:
                    continue
                if (mxa.x < mnb.x - 0.006 or mxb.x < mna.x - 0.006 or
                        mxa.y < mnb.y - 0.006 or mxb.y < mna.y - 0.006 or
                        mxa.z < mnb.z - 0.006 or mxb.z < mna.z - 0.006):
                    continue
                p1 = [(p.dot(uax), p.dot(vax)) for p in ptsa]
                p2 = [(p.dot(uax), p.dot(vax)) for p in ptsb]
                if poly_area_2d(p1) < 0: p1 = list(reversed(p1))
                if poly_area_2d(p2) < 0: p2 = list(reversed(p2))
                area = abs(poly_area_2d(clip_poly_2d(p1, p2)))
                if area >= 0.005:
                    sig = (tuple(sorted([ma, mb])), round(ca.x, 2), round(ca.y, 2), round(ca.z, 2))
                    if sig in seen:
                        continue
                    seen.add(sig)
                    desc = f"{oa}[{ma}] vs {ob}[{mb}] dd={(db-da)*1000:.2f}mm area={area:.4f}m2 @ ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f}) n=({na.x:.1f},{na.y:.1f},{na.z:.1f})"
                    if ma != mb:
                        gk = f"{oa}[{ma}] vs {ob}[{mb}]"
                        diff_counts[gk] = diff_counts.get(gk, 0) + 1
                        diff_samples.setdefault(gk, [])
                        if len(diff_samples[gk]) < 4:
                            diff_samples[gk].append(desc)
                    else:
                        same_samples.append(desc)

    # Blocked exterior glazing check (4-quadrant inward raycast on BSF_Glass_Clear)
    all_verts = []
    all_tris = []
    tri_meta = []
    v_off = 0
    for o in mesh_objs:
        if "Glass" in o.name:
            continue
        me = o.data
        mw = o.matrix_world
        mats = [m.name if m else "NONE" for m in me.materials]
        for v in me.vertices:
            all_verts.append(mw @ v.co)
        me.calc_loop_triangles()
        for t in me.loop_triangles:
            mname = mats[t.material_index] if t.material_index < len(mats) else "NONE"
            if "Glass" in mname:
                continue
            all_tris.append((v_off + t.vertices[0], v_off + t.vertices[1], v_off + t.vertices[2]))
            tri_meta.append((o.name, mname))
        v_off += len(me.vertices)
    bvh = BVHTree.FromPolygons(all_verts, all_tris)

    glass_total = 0
    blocked_glass = []
    # Exact local footprint test (check which side of each glass quad is OUTSIDE the building!)
    cos_t = math.cos(math.radians(1.651927))
    sin_t = math.sin(math.radians(1.651927))
    ox, oy = -445.138961, -113.036819
    def is_inside(wpt):
        dx, dy = wpt.x - ox, wpt.y - oy
        u = dx * cos_t + dy * sin_t
        v = -dx * sin_t + dy * cos_t
        in_main = (4.136 <= u <= 17.060 and 0.0 <= v <= 23.018)
        in_west = (0.0 <= u <= 4.136 and 8.535 <= v <= 23.018)
        in_east = (17.060 <= u <= 24.040 and 10.345 <= v <= 23.018)
        return in_main or in_west or in_east

    for o in mesh_objs:
        if "Glass" not in o.name:
            continue
        me = o.data
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        for p in me.polygons:
            if p.area < 0.08:
                continue
            pts = [mw @ me.vertices[vi].co for vi in p.vertices]
            n = (nm @ p.normal).normalized()
            if abs(n.z) > 0.5:
                continue
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            # Determine true inward direction (points INTO building footprint; skip interior cooler glass!)
            in_plus = is_inside(c + n * 0.50)
            in_minus = is_inside(c - n * 0.50)
            if in_plus and in_minus:
                continue  # interior glass (e.g. pantry cooler doors)
            inward = n if in_plus else -n
            glass_total += 1
            hits = []
            for pt in pts:
                q = c * 0.55 + pt * 0.45
                loc, hn, idx, dist = bvh.ray_cast(q + inward * 0.04, inward, 0.42)
                if loc is not None:
                    hits.append((round(dist, 3), tri_meta[idx][0], tri_meta[idx][1]))
            if len(hits) >= 2:
                blocked_glass.append({
                    "pos": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                    "inward": [round(inward.x, 2), round(inward.y, 2), round(inward.z, 2)],
                    "area": round(p.area, 3),
                    "hits": hits[:4],
                })

    report = {
        "asset": f"modular/buildings/{ASSET_ID}.blend",
        "sha256": sha,
        "scene": sc.name,
        "collection": COL_NAME if col else None,
        "total_objects": len(col_objs),
        "mesh_objects": len(mesh_objs),
        "light_objects": len(light_objs),
        "leaked_objects": leaked,
        "cameras": cam_objs,
        "bad_visible_lights": bad_lights,
        "packed_images": packed_imgs,
        "unpacked_images": unpacked_imgs,
        "external_libraries": ext_libs,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "bounds_min": [round(mn.x, 4), round(mn.y, 4), round(mn.z, 4)],
        "bounds_max": [round(mx.x, 4), round(mx.y, 4), round(mx.z, 4)],
        "visible_true_2d_sat_diff_overlaps": sum(diff_counts.values()),
        "visible_true_2d_sat_same_overlaps": len(same_samples),
        "exterior_glass_panes_checked": glass_total,
        "blocked_glazing_count": len(blocked_glass),
        "blocked_glazing_samples": blocked_glass[:12],
        "diff_group_counts": diff_counts,
        "diff_group_samples": diff_samples,
        "same_overlap_samples": same_samples[:15],
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
