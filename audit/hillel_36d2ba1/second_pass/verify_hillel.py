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

# Exact True-2D SAT Polygon Intersection Check (diff-material coplanar faces within 6 mm, area >= 0.005 m^2)
def _poly_area_2d(pts):
    a = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)

def _clip_poly(subj, clip):
    out = list(subj)
    for i in range(len(clip)):
        if not out:
            return []
        cx1, cy1 = clip[i]; cx2, cy2 = clip[(i + 1) % len(clip)]
        ex, ey = cx2 - cx1, cy2 - cy1
        inp = out; out = []
        s = inp[-1]
        for e in inp:
            s_in = (ex * (s[1] - cy1) - ey * (s[0] - cx1)) >= -1e-9
            e_in = (ex * (e[1] - cy1) - ey * (e[0] - cx1)) >= -1e-9
            if e_in:
                if not s_in:
                    dx, dy = e[0] - s[0], e[1] - s[1]
                    denom = ex * dy - ey * dx
                    if abs(denom) > 1e-12:
                        t = ((cx1 - s[0]) * ey - (cy1 - s[1]) * ex) / (-denom)
                        out.append((s[0] + t * dx, s[1] + t * dy))
                out.append(e)
            elif s_in:
                dx, dy = e[0] - s[0], e[1] - s[1]
                denom = ex * dy - ey * dx
                if abs(denom) > 1e-12:
                    t = ((cx1 - s[0]) * ey - (cy1 - s[1]) * ex) / (-denom)
                    out.append((s[0] + t * dx, s[1] + t * dy))
            s = e
    return out

sat_buckets = {}
for o in meshes:
    me = o.data; mw = o.matrix_world
    nm = mw.to_3x3().inverted_safe().transposed()
    mats = [m.name if m else "NONE" for m in me.materials]
    for p in me.polygons:
        if p.area < 0.005:
            continue
        mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        n_w = (nm @ p.normal).normalized()
        c_w = mw @ p.center
        vs_w = [mw @ me.vertices[vi].co for vi in p.vertices]
        bkey = (round(n_w.x, 1), round(n_w.y, 1), round(n_w.z, 1))
        sat_buckets.setdefault(bkey, []).append((o.name, mname, c_w, n_w, vs_w, p.area))

sat_diff_overlaps = []
for bkey, items in sat_buckets.items():
    if len(items) < 2:
        continue
    n_ref = items[0][3]
    up = Vector((0, 0, 1)) if abs(n_ref.z) < 0.9 else Vector((1, 0, 0))
    ax1 = n_ref.cross(up).normalized()
    ax2 = n_ref.cross(ax1).normalized()
    pre = []
    for (on, mn, cw, nw, vsw, ar) in items:
        d = cw.dot(n_ref)
        p2 = [(v.dot(ax1), v.dot(ax2)) for v in vsw]
        # Ensure CCW
        s_area = sum(p2[k][0]*p2[(k+1)%len(p2)][1] - p2[(k+1)%len(p2)][0]*p2[k][1] for k in range(len(p2)))
        if s_area < 0:
            p2.reverse()
        xs2 = [pt[0] for pt in p2]; ys2 = [pt[1] for pt in p2]
        pre.append((d, on, mn, cw, nw, p2, (min(xs2), max(xs2), min(ys2), max(ys2))))
    pre.sort(key=lambda r: r[0])
    for i in range(len(pre)):
        d1, on1, m1, c1, n1, p1, bb1 = pre[i]
        for j in range(i + 1, len(pre)):
            d2, on2, m2, c2, n2, p2, bb2 = pre[j]
            if d2 - d1 > 0.006:
                break
            if m1 == m2 or n1.dot(n2) < 0.995:
                continue
            if bb1[1] <= bb2[0] + 1e-4 or bb2[1] <= bb1[0] + 1e-4 or bb1[3] <= bb2[2] + 1e-4 or bb2[3] <= bb1[2] + 1e-4:
                continue
            inter = _clip_poly(p1, p2)
            if len(inter) >= 3:
                ia = _poly_area_2d(inter)
                if ia >= 0.005:
                    sat_diff_overlaps.append({"a": f"{on1}:{m1}", "b": f"{on2}:{m2}", "plane_dist": round(abs(d2-d1), 5),
                                              "area": round(ia, 4), "center": [round(c1.x, 3), round(c1.y, 3), round(c1.z, 3)]})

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
    "true_2d_diff_mat_sat_total": len(sat_diff_overlaps),
    "true_2d_diff_mat_sat_samples": sat_diff_overlaps[:20],
    "glass_faces_checked": len(glass_faces),
    "blocked_glass_count": len(blocked_glass),
    "blocked_glass_samples": blocked_glass[:12],
    "zfighting_samples": overlaps[:20],
}
os.makedirs(os.path.dirname(out_abs), exist_ok=True)
json.dump(report, open(out_abs, "w"), indent=2)
print("VERIFY_HILLEL=" + json.dumps({
    "sha256": sha[:16], "objs": len(objs), "verts": total_verts, "faces": total_faces,
    "bounds": report["bounds_world_m"], "zfight": len(overlaps), "sat_diff": len(sat_diff_overlaps),
    "glass": len(glass_faces), "blocked_glass": len(blocked_glass),
    "bad_lights": len(bad_lights), "ext_imgs": len(ext_imgs), "outside": len(outside),
}))
if sat_diff_overlaps:
    print("SAT_DIFF_SAMPLES:")
    for s in sat_diff_overlaps[:12]:
        print(" ", s)
if overlaps:
    grp = Counter((ov["obj1"], ov["mat1"], ov["obj2"], ov["mat2"], ov["axis"], round(ov["plane"], 2)) for ov in overlaps)
    print("ZFIGHT_GROUPS:")
    for k, cnt in grp.most_common(15):
        print(" ", cnt, k)
if blocked_glass:
    print("BLOCKED_GLASS:")
    for b in blocked_glass[:12]:
        print(" ", b)
