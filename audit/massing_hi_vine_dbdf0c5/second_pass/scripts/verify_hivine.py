"""Strict reopened verification & exact 2D-clipped polygon SAT (<= 6.0 mm) + BVH glazing audit
for Rank 125: Hi Vine (massing_hi_vine_dbdf0c5).
"""
import bpy
import bmesh
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_hi_vine_dbdf0c5"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
BLEND_PATH = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")

REV = "revision_r01"
if "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1:]
    for i, a in enumerate(args):
        if a == "--rev" and i + 1 < len(args):
            REV = args[i + 1]
REV_TAG = REV.replace("revision_", "")
OUT_JSON = os.path.abspath(f"audit/{ASSET_ID}/second_pass/{REV}/verify_{REV_TAG}.json")

EXP_MIN = (482.1281, -171.4009, 0.0)
EXP_MAX = (525.1923, -89.9106, 19.700)
ORIGIN = Vector((503.5, -130.5, 0.0))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        x1, y1 = p1; x2, y2 = p2
        x3, y3 = a; x4, y4 = b
        denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(denom) < 1e-12:
            return p2
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))

    out = list(subject)
    if len(out) < 3:
        return []
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp, out = out, []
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
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return 0.5 * a


def ensure_ccw(pts):
    return list(reversed(pts)) if poly_area_2d(pts) < 0 else pts


def run_sat_audit(objs, gap_mm=6.0, min_area=0.004):
    gap_m = gap_mm * 0.001
    buckets = defaultdict(list)
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        me = o.data
        mats = [m.name if m else "None" for m in me.materials]
        verts = [(mw @ v.co) - ORIGIN for v in me.vertices]
        for poly in me.polygons:
            if poly.area < min_area or len(poly.vertices) < 3:
                continue
            pts = [verts[vi] for vi in poly.vertices]
            n = (mw.to_3x3() @ poly.normal).normalized()
            d = n.dot(pts[0])
            mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            mname = mats[poly.material_index] if poly.material_index < len(mats) else "None"
            nk = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
            dk = int(math.floor(d / 0.02))
            buckets[(nk, dk)].append((o.name, mname, n, d, pts, mn, mx))

    diff_hits, same_hits = [], []
    checked = set()
    for (nk, dk), items in buckets.items():
        cand = items + buckets.get((nk, dk + 1), [])
        n_a = len(items)
        for i in range(n_a):
            o1, m1, n1, d1, pts1, mn1, mx1 = items[i]
            ref = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
            bx = n1.cross(ref).normalized()
            by = n1.cross(bx).normalized()
            p0 = pts1[0]
            poly1_2d = ensure_ccw([((p - p0).dot(bx), (p - p0).dot(by)) for p in pts1])
            for j in range(i + 1, len(cand)):
                o2, m2, n2, d2, pts2, mn2, mx2 = cand[j]
                if j >= n_a:
                    key = (id(items[i]), id(cand[j]))
                    if key in checked:
                        continue
                    checked.add(key)
                if n1.dot(n2) < 0.998:
                    continue
                if abs(d1 - d2) > gap_m:
                    continue
                if (mx1.x + gap_m < mn2.x or mx2.x + gap_m < mn1.x or
                    mx1.y + gap_m < mn2.y or mx2.y + gap_m < mn1.y or
                    mx1.z + gap_m < mn2.z or mx2.z + gap_m < mn1.z):
                    continue
                poly2_2d = ensure_ccw([((p - p0).dot(bx), (p - p0).dot(by)) for p in pts2])
                clipped = clip_poly_2d(poly1_2d, poly2_2d)
                area = abs(poly_area_2d(clipped))
                if area >= min_area:
                    ex = pts1[0] + ORIGIN
                    rec = (o1, m1, o2, m2, round(abs(d1 - d2) * 1000, 2),
                           [round(ex.x, 2), round(ex.y, 2), round(ex.z, 2)],
                           [round(n1.x, 2), round(n1.y, 2), round(n1.z, 2)])
                    if m1 != m2:
                        diff_hits.append(rec)
                    else:
                        same_hits.append(rec)
    return diff_hits, same_hits


def run_glazing_audit(objs):
    # Build BVH of all opaque non-glass meshes
    bm = bmesh.new()
    glass_panes = []
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        me = o.data
        mats = [m.name if m else "" for m in me.materials]
        for poly in me.polygons:
            mname = mats[poly.material_index] if poly.material_index < len(mats) else ""
            if "Glass" in mname:
                if poly.area > 0.08:
                    pts = [mw @ me.vertices[vi].co for vi in poly.vertices]
                    n = (mw.to_3x3() @ poly.normal).normalized()
                    ctr = sum(pts, Vector((0, 0, 0))) / len(pts)
                    glass_panes.append((o.name, mname, ctr, n, pts))
            else:
                bvs = [bm.verts.new(mw @ me.vertices[vi].co) for vi in poly.vertices]
                try:
                    bm.faces.new(bvs)
                except ValueError:
                    pass
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bvh = BVHTree.FromBMesh(bm)
    bm.free()

    blocked = []
    for oname, mname, ctr, n, pts in glass_panes:
        # 4-quadrant interior/exterior ray check at 0.08..0.38 m clear of thin mullions!
        ref = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
        u_ax = n.cross(ref).normalized()
        v_ax = n.cross(u_ax).normalized()
        us = [(p - ctr).dot(u_ax) for p in pts]
        vs = [(p - ctr).dot(v_ax) for p in pts]
        du, dv = max(us) - min(us), max(vs) - min(vs)
        if du < 0.25 or dv < 0.25:
            continue
        hits_q = 0
        for su in (-0.28, 0.28):
            for sv in (-0.28, 0.28):
                orig = ctr + u_ax * (su * du) + v_ax * (sv * dv) + n * 0.04
                loc, hn, idx, dist = bvh.ray_cast(orig, n, 0.35)
                if loc is not None and dist > 0.01:
                    hits_q += 1
        if hits_q >= 3:
            blocked.append((oname, mname, [round(ctr.x, 2), round(ctr.y, 2), round(ctr.z, 2)]))
    return len(glass_panes), blocked


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    assert col is not None, f"Missing collection {COL_NAME}"
    objs = list(col.objects)
    all_scene_objs = list(scene.objects)
    stray = [o.name for o in all_scene_objs if o not in objs]
    cams = [o.name for o in all_scene_objs if o.type == "CAMERA"]
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in meshes:
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
            mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)

    print("Running strict <=6.0mm same-facing 2D-clipped polygon SAT audit...")
    diff_hits, same_hits = run_sat_audit(meshes, gap_mm=6.0, min_area=0.004)
    print(f"  SAT diff-mat overlaps: {len(diff_hits)} | same-mat overlaps: {len(same_hits)}")
    for tag, arr in [("DIFF", diff_hits), ("SAME", same_hits)]:
        grp = defaultdict(list)
        for h in arr:
            grp[(h[0], h[1], h[2], h[3])].append(h)
        for k, v in sorted(grp.items(), key=lambda kv: -len(kv[1]))[:10]:
            print(f"   {tag}: {len(v)} {list(k)} gap={v[0][4]}mm ex={v[0][5]} n={v[0][6]}")

    print("Running 4-quadrant BVH glazing blockage audit...")
    n_gl, blocked = run_glazing_audit(meshes)
    print(f"  Glazing panes audited: {n_gl} | Blocked: {len(blocked)}")
    for b in blocked[:8]:
        print("   BLOCKED:", b)

    packed = sorted([im.name for im in bpy.data.images if im.packed_file is not None])
    external = sorted([im.name for im in bpy.data.images if im.packed_file is None and im.source == "FILE"])
    libs = [l.filepath for l in bpy.data.libraries]

    rep = {
        "asset_id": ASSET_ID,
        "sha256": sha256_file(BLEND_PATH),
        "scene_name": scene.name,
        "collection_name": col.name,
        "root_name": ROOT_NAME if ROOT_NAME in [o.name for o in objs] else None,
        "total_objects": len(objs),
        "mesh_count": len(meshes),
        "vertex_count": sum(len(o.data.vertices) for o in meshes),
        "face_count": sum(len(o.data.polygons) for o in meshes),
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "stray_objects": stray,
        "camera_objects": cams,
        "material_count": len(bpy.data.materials),
        "packed_images": packed,
        "external_images": external,
        "external_libraries": libs,
        "world_bounds_min": [round(mn.x, 4), round(mn.y, 4), round(mn.z, 4)],
        "world_bounds_max": [round(mx.x, 4), round(mx.y, 4), round(mx.z, 4)],
        "world_size_m": [round(mx.x - mn.x, 3), round(mx.y - mn.y, 3), round(mx.z - mn.z, 3)],
        "bounds_delta_min": [round(mn.x - EXP_MIN[0], 3), round(mn.y - EXP_MIN[1], 3), round(mn.z - EXP_MIN[2], 3)],
        "bounds_delta_max": [round(mx.x - EXP_MAX[0], 3), round(mx.y - EXP_MAX[1], 3), round(mx.z - EXP_MAX[2], 3)],
        "sat_diff_material_overlaps": len(diff_hits),
        "sat_same_material_overlaps": len(same_hits),
        "glazing_panes_audited": n_gl,
        "blocked_glazing_count": len(blocked),
    }
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump(rep, f, indent=2)
    print(json.dumps(rep, indent=2))


if __name__ == "__main__":
    main()
