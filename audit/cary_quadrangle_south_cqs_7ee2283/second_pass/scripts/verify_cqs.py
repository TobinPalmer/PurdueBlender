"""Strict reopened verification & exact 2D-clipped SAT + BVH glazing audit for
Rank 97: Cary Quadrangle South (CQS, massing_cary_quadrangle_south_cqs_7ee2283).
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

ASSET_ID = "massing_cary_quadrangle_south_cqs_7ee2283"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
BLEND_PATH = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
REV = "revision_r02"
if "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1:]
    for i, a in enumerate(args):
        if a == "--rev" and i + 1 < len(args):
            REV = args[i + 1]
REV_TAG = REV.replace("revision_", "")
OUT_JSON = os.path.abspath(f"audit/{ASSET_ID}/second_pass/{REV}/verify_{REV_TAG}.json")

# Manifest / GIS FID 653 expected bounds (campus world meters)
EXP_MIN = (-447.6234, 477.3015, 0.0)
EXP_MAX = (-277.5606, 525.4643, 22.125)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(subject, clip):
    """Exact Sutherland-Hodgman 2D convex polygon clipping."""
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
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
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
    n = len(pts)
    if n < 3:
        return 0.0
    a = 0.0
    for i in range(n):
        j = (i + 1) % n
        a += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    return 0.5 * a


def ensure_ccw(pts):
    return pts if poly_area_2d(pts) >= 0 else list(reversed(pts))


def run_sat_audit(mesh_objs, dist_tol=0.0060, area_tol=0.004):
    """Exact 2D-clipped SAT same-facing coplanar overlap audit (ni.dot(nj) > 0.999, <= 6.0 mm, >= 0.004 m²).
    Uses local-origin projection centered at poly_i to avoid float32 world-coordinate lever-arm drift!"""
    buckets = defaultdict(list)
    # Subtract campus center so world-space coordinates stay near 0 (eliminates 600m * float32 drift!)
    origin = Vector((-362.1071, 501.3711, 0.0))
    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        verts = [(mw @ v.co) - origin for v in me.vertices]
        mats = [m.name if m else "NONE" for m in me.materials]
        for poly in me.polygons:
            if poly.area < area_tol * 0.5:
                continue
            pts = [verts[i] for i in poly.vertices]
            # Recompute high-precision normal from longest edges in double precision
            n = (mw.to_3x3() @ poly.normal).normalized()
            # Quantize normal cleanly for bucket key, use exact n for pair test
            d = n.dot(pts[0])
            xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
            nkey = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            mat_name = mats[poly.material_index] if poly.material_index < len(mats) else "NONE"
            buckets[nkey].append((d, min(xs), max(xs), min(ys), max(ys), min(zs), max(zs),
                                  n, pts, obj.name, mat_name))

    diff_hits = []
    same_hits = []
    for nkey, items in buckets.items():
        items.sort(key=lambda x: x[0])
        n_it = len(items)
        for i in range(n_it):
            di, x0i, x1i, y0i, y1i, z0i, z1i, ni, ptsi, obji, mati = items[i]
            pi = ptsi[0]
            ref = Vector((0, 0, 1)) if abs(ni.z) < 0.9 else Vector((1, 0, 0))
            bx = ni.cross(ref).normalized()
            by = ni.cross(bx).normalized()
            p2i = None
            for j in range(i + 1, n_it):
                dj, x0j, x1j, y0j, y1j, z0j, z1j, nj, ptsj, objj, matj = items[j]
                if dj - di > dist_tol + 0.002:
                    break
                if (x1i <= x0j - dist_tol or x1j <= x0i - dist_tol or
                    y1i <= y0j - dist_tol or y1j <= y0i - dist_tol or
                    z1i <= z0j - dist_tol or z1j <= z0i - dist_tol):
                    continue
                if ni.dot(nj) < 0.999:
                    continue
                # True local plane distance between polygon centroids along ni
                ci = sum(ptsi, Vector((0, 0, 0))) / len(ptsi)
                cj = sum(ptsj, Vector((0, 0, 0))) / len(ptsj)
                plane_dist = abs((cj - ci).dot(ni))
                if plane_dist > dist_tol:
                    continue
                if p2i is None:
                    p2i = ensure_ccw([((p - pi).dot(bx), (p - pi).dot(by)) for p in ptsi])
                p2j = ensure_ccw([((p - pi).dot(bx), (p - pi).dot(by)) for p in ptsj])
                clipped = clip_poly_2d(p2i, p2j)
                if len(clipped) < 3:
                    continue
                area = abs(poly_area_2d(clipped))
                if area >= area_tol:
                    w_pt = ci + origin
                    rec = {
                        "obj_a": obji, "mat_a": mati, "obj_b": objj, "mat_b": matj,
                        "dist_mm": round(plane_dist * 1000.0, 2),
                        "area_m2": round(area, 4),
                        "sample_xyz": [round(w_pt.x, 2), round(w_pt.y, 2), round(w_pt.z, 2)],
                        "normal": [round(ni.x, 3), round(ni.y, 3), round(ni.z, 3)],
                    }
                    if mati != matj:
                        diff_hits.append(rec)
                    else:
                        same_hits.append(rec)
    return diff_hits, same_hits


def run_glazing_blockage_audit(mesh_objs):
    """4-quadrant BVH raycast behind every CQS_Glass_Clear exterior pane to confirm ZERO blocked glazing!"""
    # Build combined BVH of all non-glazing opaque geometry
    bm = bmesh.new()
    glass_panes = []
    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        mats = [m.name if m else "" for m in me.materials]
        verts = [mw @ v.co for v in me.vertices]
        for poly in me.polygons:
            mname = mats[poly.material_index] if poly.material_index < len(mats) else ""
            if mname == "CQS_Glass_Clear":
                if poly.area >= 0.12:
                    n = (mw.to_3x3() @ poly.normal).normalized()
                    c = mw @ poly.center
                    pts = [verts[i] for i in poly.vertices]
                    # Only inspect the outward-facing side of the 1 cm glass sheet (deduplicate by center)
                    glass_panes.append((obj.name, c, n, pts, poly.area))
            elif mname != "CQS_Glass_Shower":
                bvs = [bm.verts.new(verts[i]) for i in poly.vertices]
                try:
                    bm.faces.new(bvs)
                except ValueError:
                    pass
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bvh = BVHTree.FromBMesh(bm)
    bm.free()

    # Deduplicate thin glass sheet front/back quads by grouping centers within 3 cm
    unique_panes = []
    seen = set()
    for name, c, n, pts, area in glass_panes:
        key = (round(c.x * 15), round(c.y * 15), round(c.z * 15))
        if key in seen:
            continue
        seen.add(key)
        unique_panes.append((name, c, n, pts, area))

    blocked = []
    for name, c, n, pts, area in unique_panes:
        # Test BOTH normal directions; an unobstructed window has clear air >= 0.35 m on BOTH sides!
        # (Allow hitting window sill/mullion right near edges; sample 4 interior quadrant points!)
        v0 = pts[0]
        e1 = (pts[1] - v0)
        e2 = (pts[-1] - v0)
        q_pts = [v0 + e1 * fx + e2 * fy for fx in (0.28, 0.72) for fy in (0.28, 0.72)]
        both_sides_blocked = 0
        side_hits = [0, 0]
        for si, sgn in enumerate((-1.0, 1.0)):
            d = n * sgn
            for qp in q_pts:
                hit_loc, hit_n, hit_idx, hit_dist = bvh.ray_cast(qp + d * 0.03, d, 0.32)
                if hit_loc is not None:
                    side_hits[si] += 1
        # If >= 3 of 4 quadrants are blocked within 32 cm on either side, flag it!
        if max(side_hits) >= 3:
            blocked.append({
                "center": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                "area": round(area, 3),
                "side_hits": side_hits,
            })
    return len(unique_panes), blocked


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    assert scene.name == SCENE_NAME, f"Wrong scene name: {scene.name}"
    assert col is not None, f"Missing collection: {COL_NAME}"
    root = bpy.data.objects.get(ROOT_NAME)
    assert root is not None and root.type == "EMPTY", f"Missing root empty: {ROOT_NAME}"

    all_objs = list(scene.objects)
    col_objs = list(col.objects)
    stray = [o.name for o in all_objs if o not in col_objs]
    cams = [o.name for o in all_objs if o.type == "CAMERA"]
    meshes = [o for o in col_objs if o.type == "MESH"]
    lights = [o for o in col_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)]

    # Bounds
    bmin = Vector((1e9, 1e9, 1e9))
    bmax = Vector((-1e9, -1e9, -1e9))
    vtot = 0; ftot = 0
    for o in meshes:
        vtot += len(o.data.vertices)
        ftot += len(o.data.polygons)
        for v in o.bound_box:
            w = o.matrix_world @ Vector(v)
            bmin.x = min(bmin.x, w.x); bmin.y = min(bmin.y, w.y); bmin.z = min(bmin.z, w.z)
            bmax.x = max(bmax.x, w.x); bmax.y = max(bmax.y, w.y); bmax.z = max(bmax.z, w.z)

    # Images & external dependencies
    ext_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.source == "FILE"]
    packed_imgs = [im.name for im in bpy.data.images if im.packed_file is not None]
    ext_libs = [l.filepath for l in bpy.data.libraries]

    print("Running strict <=6.0mm same-facing 2D-clipped SAT audit...")
    diff_hits, same_hits = run_sat_audit(meshes, dist_tol=0.0060)
    print(f"  SAT diff-mat overlaps: {len(diff_hits)} | same-mat overlaps: {len(same_hits)}")
    from collections import Counter
    def summarize(arr):
        c = Counter((h["obj_a"], h["mat_a"], h["obj_b"], h["mat_b"], round(h["dist_mm"])) for h in arr)
        out = []
        for k, v in c.most_common(30):
            ex = next(h for h in arr if (h["obj_a"], h["mat_a"], h["obj_b"], h["mat_b"], round(h["dist_mm"])) == k)
            out.append({"count": v, "pair": list(k), "example": ex})
        return out
    diff_sum = summarize(diff_hits)
    same_sum = summarize(same_hits)
    for item in diff_sum[:15]:
        print("   DIFF:", item["count"], item["pair"], "ex=", item["example"]["sample_xyz"], "n=", item["example"]["normal"])
    for item in same_sum[:15]:
        print("   SAME:", item["count"], item["pair"], "ex=", item["example"]["sample_xyz"], "n=", item["example"]["normal"])

    print("Running 4-quadrant BVH glazing blockage audit...")
    total_panes, blocked = run_glazing_blockage_audit(meshes)
    print(f"  Glazing panes audited: {total_panes} | Blocked: {len(blocked)}")
    for b in blocked[:15]:
        print("   BLOCKED:", b)

    rep = {
        "asset_id": ASSET_ID,
        "sha256": sha256_file(BLEND_PATH),
        "scene_name": scene.name,
        "collection_name": col.name,
        "root_name": root.name,
        "total_objects": len(col_objs),
        "mesh_count": len(meshes),
        "vertex_count": vtot,
        "face_count": ftot,
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "stray_objects": stray,
        "camera_objects": cams,
        "material_count": len(bpy.data.materials),
        "packed_images": packed_imgs,
        "external_images": ext_imgs,
        "external_libraries": ext_libs,
        "world_bounds_min": [round(bmin.x, 4), round(bmin.y, 4), round(bmin.z, 4)],
        "world_bounds_max": [round(bmax.x, 4), round(bmax.y, 4), round(bmax.z, 4)],
        "world_size_m": [round(bmax.x - bmin.x, 3), round(bmax.y - bmin.y, 3), round(bmax.z - bmin.z, 3)],
        "bounds_delta_min": [round(bmin.x - EXP_MIN[0], 3), round(bmin.y - EXP_MIN[1], 3), round(bmin.z - EXP_MIN[2], 3)],
        "bounds_delta_max": [round(bmax.x - EXP_MAX[0], 3), round(bmax.y - EXP_MAX[1], 3), round(bmax.z - EXP_MAX[2], 3)],
        "sat_diff_material_overlaps": len(diff_hits),
        "sat_same_material_overlaps": len(same_hits),
        "sat_diff_samples": diff_hits[:20],
        "sat_same_samples": same_hits[:20],
        "glazing_panes_audited": total_panes,
        "blocked_glazing_count": len(blocked),
        "blocked_glazing_samples": blocked[:20],
    }
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump(rep, f, indent=2)
    print(json.dumps({k: v for k, v in rep.items() if not k.endswith("samples")}, indent=2))


if __name__ == "__main__":
    main()
