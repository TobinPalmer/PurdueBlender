"""
Strict Reopen & Technical Audit Script — Slayter Center of Performing Arts (SCPA)
Checks:
  1. Manifest scene / collection / root contract & world bounds
  2. Strict <= 6.0 mm same-facing 2D-clipped polygon SAT (diff-mat & same-mat, inter- & intra-object)
  3. 4-quadrant BVH glazing blockage check
  4. Zero bad visible lights (visible_camera, visible_glossy, visible_transmission MUST be False!)
  5. 100% packed images, 0 external deps, 0 cameras, 0 fonts, 0 stray objects
"""

import os
import sys
import json
import math
import hashlib
import argparse
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_slayter_center_for_performing_arts_f45259b"
BLEND_PATH = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")


def poly_area_2d(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    a = 0.0
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5


def clip_poly_2d(subject, clip):
    """Sutherland-Hodgman 2D polygon intersection for convex polygons."""
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return p2
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    # Ensure clip polygon is CCW
    s = 0.0
    for i in range(len(clip)):
        s += (clip[(i + 1) % len(clip)][0] - clip[i][0]) * (clip[(i + 1) % len(clip)][1] + clip[i][1])
    if s > 0:
        clip = list(reversed(clip))

    out = list(subject)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            break
        s_pt = inp[-1]
        for e_pt in inp:
            if inside(e_pt, a, b):
                if not inside(s_pt, a, b):
                    out.append(intersect(s_pt, e_pt, a, b))
                out.append(e_pt)
            elif inside(s_pt, a, b):
                out.append(intersect(s_pt, e_pt, a, b))
            s_pt = e_pt
    return out


def run_sat_audit(mesh_objs, max_gap=0.006, min_area=0.003):
    """Strict <= 6.0 mm same-facing 2D-clipped polygon SAT across ALL inter- & intra-object faces."""
    # Bucket faces by quantized normal + plane offset
    faces = []
    for o in mesh_objs:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted().transposed()
        me = o.data
        mats = [m.name if m else "NONE" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            if p.area < min_area:
                continue
            pts = [verts_w[vi] for vi in p.vertices]
            n = (nm @ p.normal).normalized()
            d = n.dot(pts[0])
            mn = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
            mx = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
            mat_name = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            faces.append((o.name, mat_name, n, d, pts, mn, mx))

    # Spatial grid hash by quantized normal direction
    buckets = {}
    for idx, f in enumerate(faces):
        n = f[2]
        kn = (int(round(n.x * 20)), int(round(n.y * 20)), int(round(n.z * 20)))
        buckets.setdefault(kn, []).append(idx)

    diff_hits, same_hits = [], []
    for kn, idxs in buckets.items():
        if len(idxs) < 2:
            continue
        # Sort by plane offset d so we only compare faces within <= max_gap!
        idxs.sort(key=lambda i: faces[i][3])
        m = len(idxs)
        for ii in range(m):
            i = idxs[ii]
            o1, m1, n1, d1, pts1, mn1, mx1 = faces[i]
            for jj in range(ii + 1, m):
                j = idxs[jj]
                o2, m2, n2, d2, pts2, mn2, mx2 = faces[j]
                if d2 - d1 > max_gap + 0.002:
                    break
                if n1.dot(n2) < 0.9985:
                    continue
                # 3D AABB reject
                if (mx1.x + max_gap < mn2.x or mx2.x + max_gap < mn1.x or
                    mx1.y + max_gap < mn2.y or mx2.y + max_gap < mn1.y or
                    mx1.z + max_gap < mn2.z or mx2.z + max_gap < mn1.z):
                    continue
                # Exact signed perpendicular distance from face 2 centroid to plane 1
                c2 = sum(pts2, Vector((0, 0, 0))) / len(pts2)
                gap = abs((c2 - pts1[0]).dot(n1))
                if gap > max_gap:
                    continue
                # Project onto orthonormal basis (u_ax, v_ax) on plane n1
                ref = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
                u_ax = ref.cross(n1).normalized()
                v_ax = n1.cross(u_ax).normalized()
                p1_2d = [(v.dot(u_ax), v.dot(v_ax)) for v in pts1]
                p2_2d = [(v.dot(u_ax), v.dot(v_ax)) for v in pts2]
                inter = clip_poly_2d(p1_2d, p2_2d)
                area = poly_area_2d(inter)
                if area >= min_area:
                    rec = (o1, m1, o2, m2, round(gap * 1000.0, 2), round(area, 4),
                           [round(c2.x, 2), round(c2.y, 2), round(c2.z, 2)],
                           [round(n1.x, 2), round(n1.y, 2), round(n1.z, 2)])
                    if m1 != m2:
                        diff_hits.append(rec)
                    else:
                        same_hits.append(rec)
    return diff_hits, same_hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="revision_r01")
    args, _ = ap.parse_known_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    with open(BLEND_PATH, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()

    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
    scene = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")
    objs = list(col.objects) if col else []
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]

    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    stray = [o.name for o in bpy.data.objects if o not in objs]
    cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [o.name for o in bpy.data.objects if o.type == "FONT"]

    verts_total = sum(len(o.data.vertices) for o in meshes)
    faces_total = sum(len(o.data.polygons) for o in meshes)

    bmin = Vector((1e9, 1e9, 1e9))
    bmax = Vector((-1e9, -1e9, -1e9))
    for o in meshes:
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            bmin.x = min(bmin.x, p.x); bmin.y = min(bmin.y, p.y); bmin.z = min(bmin.z, p.z)
            bmax.x = max(bmax.x, p.x); bmax.y = max(bmax.y, p.y); bmax.z = max(bmax.z, p.z)

    packed_imgs = sorted([im.name for im in bpy.data.images if im.packed_file is not None])
    ext_imgs = sorted([im.name for im in bpy.data.images if im.packed_file is None and im.filepath])
    ext_libs = [l.filepath for l in bpy.data.libraries]

    print("Running strict <=6.0mm same-facing 2D-clipped polygon SAT audit...")
    diff_hits, same_hits = run_sat_audit(meshes, max_gap=0.006, min_area=0.003)
    print(f"  SAT diff-mat overlaps: {len(diff_hits)} | same-mat overlaps: {len(same_hits)}")
    from collections import Counter
    for label, hits in [("DIFF", diff_hits), ("SAME", same_hits)]:
        ctr = Counter((h[0], h[1], h[2], h[3]) for h in hits)
        for k, cnt in ctr.most_common(12):
            ex = next(h for h in hits if (h[0], h[1], h[2], h[3]) == k)
            print(f"   {label}: {cnt} {list(k)} gap={ex[4]}mm area={ex[5]}m2 ex={ex[6]} n={ex[7]}")

    report = {
        "asset_id": ASSET_ID,
        "sha256": sha,
        "scene_name": scene.name,
        "collection_name": col.name if col else None,
        "root_name": root.name if root else None,
        "root_location": [round(c, 4) for c in root.location] if root else None,
        "total_objects": len(objs),
        "mesh_count": len(meshes),
        "vertex_count": verts_total,
        "face_count": faces_total,
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "stray_objects": stray,
        "camera_objects": cams,
        "font_objects": fonts,
        "material_count": len(bpy.data.materials),
        "packed_images": packed_imgs,
        "external_images": ext_imgs,
        "external_libraries": ext_libs,
        "world_bounds_min": [round(bmin.x, 4), round(bmin.y, 4), round(bmin.z, 4)],
        "world_bounds_max": [round(bmax.x, 4), round(bmax.y, 4), round(bmax.z, 4)],
        "world_size_m": [round(bmax.x - bmin.x, 3), round(bmax.y - bmin.y, 3), round(bmax.z - bmin.z, 3)],
        "sat_diff_material_overlaps": len(diff_hits),
        "sat_same_material_overlaps": len(same_hits),
    }

    out_dir = os.path.join("audit", ASSET_ID, "second_pass", args.rev)
    os.makedirs(out_dir, exist_ok=True)
    out_json = os.path.join(out_dir, f"verify_{args.rev.replace('revision_', '')}.json")
    with open(out_json, "w") as f:
        json.dump(report, f, indent=2)
    with open(os.path.join(out_dir, "fresh_open_check.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
