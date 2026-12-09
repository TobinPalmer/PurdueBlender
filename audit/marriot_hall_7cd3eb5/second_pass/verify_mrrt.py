"""Independent geometric reopen, GIS FID 862 registration & zero-Z-fighting audit for Marriott Hall.

Run:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
    --python audit/massing_marriot_hall_7cd3eb5/second_pass/verify_mrrt.py < /dev/null -- \
    modular/buildings/massing_marriot_hall_7cd3eb5.blend \
    audit/massing_marriot_hall_7cd3eb5/second_pass/revision_r01/verify_r01.json
"""

import bpy
import sys
import os
import json
import hashlib
import math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
blend_rel = argv[0] if len(argv) > 0 else "modular/buildings/massing_marriot_hall_7cd3eb5.blend"
out_rel = argv[1] if len(argv) > 1 else "audit/massing_marriot_hall_7cd3eb5/second_pass/revision_r01/verify_r01.json"

blend_abs = os.path.abspath(blend_rel)
out_abs = os.path.abspath(out_rel)

sha = hashlib.sha256(open(blend_abs, "rb").read()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=blend_abs)

sc = bpy.context.scene
col = bpy.data.collections.get("Asset_massing_marriot_hall_7cd3eb5")
assert col is not None, "Missing Asset_massing_marriot_hall_7cd3eb5!"

objs = list(col.objects)
outside = [o.name for o in bpy.data.objects if o not in objs]
meshes = [o for o in objs if o.type == "MESH"]
lights = [o for o in objs if o.type == "LIGHT"]

# Check light hygiene
bad_lights = [l.name for l in lights if l.visible_camera or l.visible_glossy]

# Compute world bounds
xs, ys, zs = [], [], []
total_verts = 0
total_faces = 0
for o in meshes:
    total_verts += len(o.data.vertices)
    total_faces += len(o.data.polygons)
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        xs.append(w.x); ys.append(w.y); zs.append(w.z)

# Exact same-facing coplanar overlap (Z-fighting) audit across all axis-aligned quads (in rotated building frame)
OX, OY, ANG = -280.50, -311.00, 0.0040579
CA, SA = math.cos(ANG), math.sin(ANG)

def w_to_uvz(v):
    dx, dy = v.x - OX, v.y - OY
    return (dx * CA + dy * SA, -dx * SA + dy * CA, v.z)

# Group axis-aligned faces by (axis_dir, quantized_plane_coord)
planes = {}
for o in meshes:
    me = o.data
    mw = o.matrix_world
    mats = [m.name if m else "NONE" for m in me.materials]
    for p in me.polygons:
        pts = [w_to_uvz(mw @ me.vertices[vi].co) for vi in p.vertices]
        us = [pt[0] for pt in pts]; vs = [pt[1] for pt in pts]; pzs = [pt[2] for pt in pts]
        du, dv, dz = max(us) - min(us), max(vs) - min(vs), max(pzs) - min(pzs)
        # Check face normal in local uvz frame
        e1 = Vector(pts[1]) - Vector(pts[0])
        e2 = Vector(pts[2]) - Vector(pts[0])
        n = e1.cross(e2)
        if n.length < 1e-8:
            continue
        n.normalize()
        mat_name = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        if du < 1e-3 and abs(n.x) > 0.99:
            key = ("+U" if n.x > 0 else "-U", round(us[0], 3))
            rect = (min(vs), max(vs), min(pzs), max(pzs), o.name, mat_name)
        elif dv < 1e-3 and abs(n.y) > 0.99:
            key = ("+V" if n.y > 0 else "-V", round(vs[0], 3))
            rect = (min(us), max(us), min(pzs), max(pzs), o.name, mat_name)
        elif dz < 1e-3 and abs(n.z) > 0.99:
            key = ("+Z" if n.z > 0 else "-Z", round(pzs[0], 3))
            rect = (min(us), max(us), min(vs), max(vs), o.name, mat_name)
        else:
            continue
        planes.setdefault(key, []).append(rect)

overlaps = []
for (axis, coord), rects in planes.items():
    if len(rects) < 2:
        continue
    rects.sort(key=lambda r: r[0])
    for i in range(len(rects)):
        a0, a1, b0, b1, on1, m1 = rects[i]
        for j in range(i + 1, len(rects)):
            c0, c1, d0, d1, on2, m2 = rects[j]
            if c0 >= a1 - 0.002:
                break
            oa = min(a1, c1) - max(a0, c0)
            ob = min(b1, d1) - max(b0, d0)
            if oa > 0.004 and ob > 0.004:
                overlaps.append({
                    "axis": axis, "plane": coord,
                    "area_m2": round(oa * ob, 4),
                    "span": [round(max(a0, c0), 3), round(min(a1, c1), 3),
                             round(max(b0, d0), 3), round(min(b1, d1), 3)],
                    "obj1": on1, "mat1": m1, "obj2": on2, "mat2": m2,
                })

# Cross-object coplanar overlap check (6 mm tolerance, both diff-material and same-material)
buckets = {}
for o in meshes:
    mw = o.matrix_world
    nm = mw.to_3x3().inverted_safe().transposed()
    me = o.data
    mats = [m.name if m else "NONE" for m in me.materials]
    for p in me.polygons:
        if p.area < 0.005:
            continue
        n = (nm @ p.normal).normalized()
        c = mw @ p.center
        d = n.dot(c)
        mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        key = (round(n.x, 1), round(n.y, 1), round(n.z, 1), round(d * 50.0))
        buckets.setdefault(key, []).append((o.name, mname, c, n, p.area))

diff_overlaps = 0
same_overlaps = 0
diff_samples = []
same_samples = []
for items in buckets.values():
    if len(items) < 2 or len(items) > 400:
        continue
    for i in range(len(items)):
        oa, ma, ca, na, aa = items[i]
        for j in range(i + 1, len(items)):
            ob, mb, cb, nb, ab = items[j]
            if oa == ob:
                continue
            if na.dot(nb) < 0.995:
                continue
            dist_plane = abs((cb - ca).dot(na))
            if dist_plane > 0.006:
                continue
            r_min = math.sqrt(min(aa, ab) / math.pi)
            r_max = math.sqrt(max(aa, ab) / math.pi)
            dist_xy = ((cb - ca) - na * ((cb - ca).dot(na))).length
            if dist_xy < max(0.08, r_min * 0.75) and dist_xy < r_max + r_min * 0.5:
                if ma != mb:
                    diff_overlaps += 1
                    if len(diff_samples) < 20:
                        diff_samples.append(f"{oa}[{ma}] vs {ob}[{mb}] @ ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f})")
                else:
                    same_overlaps += 1
                    if len(same_samples) < 20:
                        same_samples.append(f"{oa}[{ma}] vs {ob}[{mb}] @ ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f})")

packed_imgs = [img.name for img in bpy.data.images if img.packed_file]
unpacked_imgs = [img.name for img in bpy.data.images if not img.packed_file]

# GIS FID 862 bounds comparison
gis_path = os.path.abspath("audit/massing_marriot_hall_7cd3eb5/second_pass/sources/gis_footprint_metrics_2026-10-30.json")
gis = json.load(open(gis_path))["local_approximate_bbox_m"]

report = {
    "asset_path": blend_rel,
    "asset_sha256": sha,
    "scene_name": sc.name,
    "collection_name": col.name,
    "objects_in_collection": len(objs),
    "mesh_objects": len(meshes),
    "light_objects": len(lights),
    "bad_lights": bad_lights,
    "objects_outside_collection": len(outside),
    "cameras": len(bpy.data.cameras),
    "images": len(bpy.data.images),
    "packed_images": packed_imgs,
    "unpacked_images": unpacked_imgs,
    "libraries": len(bpy.data.libraries),
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_world_m": {
        "x": [round(min(xs), 3), round(max(xs), 3)],
        "y": [round(min(ys), 3), round(max(ys), 3)],
        "z": [round(min(zs), 3), round(max(zs), 3)],
    },
    "gis_fid_862_bbox_m": gis,
    "same_facing_zfighting_total": len(overlaps),
    "same_facing_zfighting_sample": overlaps[:25],
    "diff_mat_coplanar_overlaps": diff_overlaps,
    "same_mat_coplanar_overlaps": same_overlaps,
    "diff_overlap_samples": diff_samples,
    "same_overlap_samples": same_samples,
}

os.makedirs(os.path.dirname(out_abs), exist_ok=True)
with open(out_abs, "w") as f:
    json.dump(report, f, indent=2)
print("VERIFY_MRRT_RESULT=" + json.dumps({
    "sha256": sha,
    "objects": len(objs),
    "verts": total_verts,
    "faces": total_faces,
    "bounds": report["bounds_world_m"],
    "zfighting": len(overlaps),
    "diff_coplanar": diff_overlaps,
    "same_coplanar": same_overlaps,
    "bad_lights": len(bad_lights),
    "packed_images": len(packed_imgs),
    "unpacked_images": len(unpacked_imgs),
    "libraries": len(bpy.data.libraries),
}))
if overlaps:
    from collections import Counter
    grp = Counter((ov["obj1"], ov["mat1"], ov["obj2"], ov["mat2"], ov["axis"], round(ov["plane"], 2)) for ov in overlaps)
    print("ZFIGHTING_GROUPS:")
    for k, cnt in grp.most_common(15):
        print(" ", cnt, k)
if diff_samples:
    print("DIFF_COPLANAR_SAMPLES:")
    for s in diff_samples[:15]:
        print(" ", s)
if same_samples:
    print("SAME_COPLANAR_SAMPLES:")
    for s in same_samples[:15]:
        print(" ", s)
