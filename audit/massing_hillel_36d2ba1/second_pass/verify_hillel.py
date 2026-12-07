"""Reopen, bounds, portability, blocked-glass & zero-overlap geometry verification for Hillel (massing_hillel_36d2ba1)."""
import bpy, sys, os, json, hashlib, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
blend_rel = argv[0] if len(argv) > 0 else "modular/buildings/massing_hillel_36d2ba1.blend"
out_rel   = argv[1] if len(argv) > 1 else "audit/massing_hillel_36d2ba1/second_pass/revision_r01/verify_r01.json"

blend_abs = os.path.abspath(blend_rel)
out_abs   = os.path.abspath(out_rel)
sha = hashlib.sha256(open(blend_abs, "rb").read()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=blend_abs)

sc = bpy.context.scene
col = bpy.data.collections.get("Asset_massing_hillel_36d2ba1")
assert col is not None, "Missing Asset_massing_hillel_36d2ba1!"
objs = list(col.objects)
outside = [o.name for o in bpy.data.objects if o not in objs]
meshes = [o for o in objs if o.type == "MESH"]
lights = [o for o in objs if o.type == "LIGHT"]
bad_lights = [l.name for l in lights if l.visible_camera or l.visible_glossy]

xs, ys, zs = [], [], []
total_verts = total_faces = 0
for o in meshes:
    total_verts += len(o.data.vertices)
    total_faces += len(o.data.polygons)
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        xs.append(w.x); ys.append(w.y); zs.append(w.z)

CX, CY = -322.0, -330.0
THETA = math.radians(-1.1404524863908034)
CT, ST = math.cos(THETA), math.sin(THETA)

def w_to_uvz(v):
    dx, dy = v.x - CX, v.y - CY
    return (dx * CT + dy * ST, -dx * ST + dy * CT, v.z)

planes = {}
deps = bpy.context.evaluated_depsgraph_get()
bvh_by_obj = {}
glass_faces = []

for o in meshes:
    me = o.data; mw = o.matrix_world
    mats = [m.name if m else "NONE" for m in me.materials]
    bvh_by_obj[o.name] = (BVHTree.FromObject(o, deps), o, mats)
    for p in me.polygons:
        if p.area < 0.004:
            continue
        mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        if "Glass" in mname:
            c_w = mw @ p.center
            n_w = (mw.to_3x3() @ p.normal).normalized()
            glass_faces.append((o.name, mname, c_w, n_w))
        pts = [w_to_uvz(mw @ me.vertices[vi].co) for vi in p.vertices]
        us = [pt[0] for pt in pts]; vs = [pt[1] for pt in pts]; pzs = [pt[2] for pt in pts]
        du, dv, dz = max(us) - min(us), max(vs) - min(vs), max(pzs) - min(pzs)
        e1 = Vector(pts[1]) - Vector(pts[0]); e2 = Vector(pts[2]) - Vector(pts[0])
        n = e1.cross(e2)
        if n.length < 1e-8:
            continue
        n.normalize()
        if du < 1e-3 and abs(n.x) > 0.99:
            key = ("+U" if n.x > 0 else "-U", round(us[0], 3))
            rect = (min(vs), max(vs), min(pzs), max(pzs), o.name, mname)
        elif dv < 1e-3 and abs(n.y) > 0.99:
            key = ("+V" if n.y > 0 else "-V", round(vs[0], 3))
            rect = (min(us), max(us), min(pzs), max(pzs), o.name, mname)
        elif dz < 1e-3 and abs(n.z) > 0.99:
            key = ("+Z" if n.z > 0 else "-Z", round(pzs[0], 3))
            rect = (min(us), max(us), min(vs), max(vs), o.name, mname)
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
            oa = min(a1, c1) - max(a0, c0); ob = min(b1, d1) - max(b0, d0)
            if oa > 0.004 and ob > 0.004:
                overlaps.append({"axis": axis, "plane": coord, "obj1": on1, "mat1": m1, "obj2": on2, "mat2": m2,
                                 "span": [round(max(a0, c0), 3), round(min(a1, c1), 3), round(max(b0, d0), 3), round(min(b1, d1), 3)]})

blocked_glass = []
for (oname, mname, c, n) in glass_faces:
    for sign in (1.0, -1.0):
        origin = c + n * (sign * 0.004)
        direction = n * sign
        for bn, (bvh, bo, bmats) in bvh_by_obj.items():
            loc, norm, fidx, dist = bvh.ray_cast(origin, direction, 0.04)
            if loc is not None:
                hmat = bmats[bo.data.polygons[fidx].material_index]
                if "Glass" not in hmat:
                    blocked_glass.append((oname, [round(c.x, 2), round(c.y, 2), round(c.z, 2)], bn, hmat, round(dist*1000, 1)))
                    break

ext_imgs = [i.filepath for i in bpy.data.images if i.filepath]
report = {
    "asset_path": blend_rel, "asset_sha256": sha,
    "scene_name": sc.name, "collection_name": col.name,
    "objects_in_collection": len(objs), "mesh_objects": len(meshes), "light_objects": len(lights),
    "bad_lights": bad_lights, "objects_outside_collection": len(outside),
    "cameras": len(bpy.data.cameras), "external_images": ext_imgs, "libraries": len(bpy.data.libraries),
    "total_verts": total_verts, "total_faces": total_faces,
    "bounds_world_m": {"x": [round(min(xs), 3), round(max(xs), 3)],
                       "y": [round(min(ys), 3), round(max(ys), 3)],
                       "z": [round(min(zs), 3), round(max(zs), 3)]},
    "same_facing_zfighting_total": len(overlaps),
    "glass_faces_checked": len(glass_faces),
    "blocked_glass_count": len(blocked_glass),
    "blocked_glass_samples": blocked_glass[:12],
    "zfighting_samples": overlaps[:20],
}
os.makedirs(os.path.dirname(out_abs), exist_ok=True)
json.dump(report, open(out_abs, "w"), indent=2)
print("VERIFY_HILLEL=" + json.dumps({
    "sha256": sha[:16], "objs": len(objs), "verts": total_verts, "faces": total_faces,
    "bounds": report["bounds_world_m"], "zfight": len(overlaps),
    "glass": len(glass_faces), "blocked_glass": len(blocked_glass),
    "bad_lights": len(bad_lights), "ext_imgs": len(ext_imgs), "outside": len(outside),
}))
if overlaps:
    grp = Counter((ov["obj1"], ov["mat1"], ov["obj2"], ov["mat2"], ov["axis"], round(ov["plane"], 2)) for ov in overlaps)
    print("ZFIGHT_GROUPS:")
    for k, cnt in grp.most_common(15):
        print(" ", cnt, k)
if blocked_glass:
    print("BLOCKED_GLASS:")
    for b in blocked_glass[:12]:
        print(" ", b)
