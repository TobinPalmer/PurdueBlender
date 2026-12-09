"""Strict reopen, hygiene, light visibility & exact true-2D SAT coplanar overlap audit for CQE."""
import bpy, sys, os, json, hashlib, math
from mathutils import Vector
from collections import Counter

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
blend_rel = argv[0] if len(argv) > 0 else "modular/buildings/massing_cary_quadrangle_east_cqe_230c813.blend"
out_rel = argv[1] if len(argv) > 1 else "audit/massing_cary_quadrangle_east_cqe_230c813/second_pass/revision_r01/verify_r01.json"

blend_abs = os.path.abspath(blend_rel)
out_abs = os.path.abspath(out_rel)
os.makedirs(os.path.dirname(out_abs), exist_ok=True)
sha = hashlib.sha256(open(blend_abs, "rb").read()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=blend_abs)

sc = bpy.context.scene
col = bpy.data.collections.get("Asset_massing_cary_quadrangle_east_cqe_230c813")
assert col is not None, "Missing Asset_massing_cary_quadrangle_east_cqe_230c813!"
objs = list(col.objects)
outside = [o.name for o in bpy.data.objects if o not in objs]
meshes = [o for o in objs if o.type == "MESH"]
lights = [o for o in objs if o.type == "LIGHT"]
bad_lights = [l.name for l in lights if l.visible_camera or l.visible_glossy or l.visible_transmission]

xs, ys, zs = [], [], []
total_verts = total_faces = 0
for o in meshes:
    total_verts += len(o.data.vertices)
    total_faces += len(o.data.polygons)
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        xs.append(w.x); ys.append(w.y); zs.append(w.z)

CX, CY = -277.8764, 551.9038
THETA = math.radians(0.284508)
CT, ST = math.cos(THETA), math.sin(THETA)

def w_to_uvz(v):
    dx, dy = v.x - CX, v.y - CY
    return (dx * CT + dy * ST, -dx * ST + dy * CT, v.z)

# Exact 2D convex polygon intersection area (Sutherland-Hodgman)
def poly_clip_area(poly_a, poly_b):
    out = list(poly_a)
    for i in range(len(poly_b)):
        p1 = poly_b[i]
        p2 = poly_b[(i + 1) % len(poly_b)]
        ex, ey = p2[0] - p1[0], p2[1] - p1[1]
        inp = out
        out = []
        if not inp:
            return 0.0
        for j in range(len(inp)):
            s = inp[j - 1]
            e = inp[j]
            sc = ex * (s[1] - p1[1]) - ey * (s[0] - p1[0])
            ec = ex * (e[1] - p1[1]) - ey * (e[0] - p1[0])
            if ec >= -1e-9:
                if sc < -1e-9:
                    t = sc / (sc - ec)
                    out.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
                out.append(e)
            elif sc >= -1e-9:
                t = sc / (sc - ec)
                out.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
    if len(out) < 3:
        return 0.0
    area = 0.0
    for i in range(len(out)):
        x1, y1 = out[i]; x2, y2 = out[(i + 1) % len(out)]
        area += x1 * y2 - x2 * y1
    return abs(area) * 0.5

# Plane-bucket true-2D SAT overlap check across ALL mesh faces (area >= 0.004 m^2)
# Sweep-line exact true-2D Sutherland-Hodgman SAT coplanar overlap audit (strict <= 5.2 mm plane dist!)
nbuckets = {}
origin_c = Vector((CX, CY, 0.0))
for o in meshes:
    me = o.data; mw = o.matrix_world
    nm = mw.to_3x3().inverted_safe().transposed()
    mats = [m.name if m else "NONE" for m in me.materials]
    for p in me.polygons:
        if p.area < 0.004:
            continue
        mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        n_w = (nm @ p.normal).normalized()
        pts_w = [mw @ me.vertices[vi].co for vi in p.vertices]
        d_w = n_w.dot(pts_w[0] - origin_c)
        if n_w.z < -0.99 and pts_w[0].z < 0.02:
            continue
        nk = (round(n_w.x, 1), round(n_w.y, 1), round(n_w.z, 1))
        nbuckets.setdefault(nk, []).append((d_w, o.name, mname, n_w, pts_w))

diff_hits = []
same_hits = []
for nk, items in nbuckets.items():
    if len(items) < 2:
        continue
    items.sort(key=lambda r: r[0])
    n = items[0][3]
    ref = Vector((0.0, 0.0, 1.0)) if abs(n.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    t1 = n.cross(ref).normalized()
    t2 = n.cross(t1).normalized()
    proj = []
    for di, oname, mname, ni, pts_w in items:
        p2 = [(pt.dot(t1), pt.dot(t2)) for pt in pts_w]
        a2 = sum(p2[k][0] * p2[(k + 1) % len(p2)][1] - p2[(k + 1) % len(p2)][0] * p2[k][1] for k in range(len(p2)))
        if a2 < 0:
            p2.reverse()
        xs2 = [q[0] for q in p2]; ys2 = [q[1] for q in p2]
        proj.append((di, min(xs2), max(xs2), min(ys2), max(ys2), p2, oname, mname, ni, pts_w[0]))
    for i in range(len(proj)):
        da, a0, a1, b0, b1, pa, oa, ma, na, pta = proj[i]
        for j in range(i + 1, len(proj)):
            db, c0, c1, d0, d1, pb, ob, mb, nb, ptb = proj[j]
            if db - da > 0.0055:
                break
            if c0 >= a1 - 0.002 or a0 >= c1 - 0.002 or d0 >= b1 - 0.002 or b0 >= d1 - 0.002:
                continue
            if na.dot(nb) < 0.998 or abs((ptb - pta).dot(na)) > 0.0052:
                continue
            ov_area = poly_clip_area(pa, pb)
            if ov_area > 0.004:
                uvp = w_to_uvz(pta)
                rec = {"obj1": oa, "mat1": ma, "obj2": ob, "mat2": mb, "area": round(ov_area, 4),
                       "uvz": [round(uvp[0], 3), round(uvp[1], 3), round(uvp[2], 3)],
                       "n": [round(na.x, 2), round(na.y, 2), round(na.z, 2)]}
                if ma != mb:
                    diff_hits.append(rec)
                else:
                    same_hits.append(rec)

packed_imgs = [img.name for img in bpy.data.images if img.packed_file]
unpacked_imgs = [img.name for img in bpy.data.images if not img.packed_file]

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
    "cameras": len([o for o in bpy.data.objects if o.type == "CAMERA"]),
    "packed_images": sorted(packed_imgs),
    "unpacked_images": unpacked_imgs,
    "libraries": len(bpy.data.libraries),
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_world_m": {"x": [round(min(xs), 4), round(max(xs), 4)],
                       "y": [round(min(ys), 4), round(max(ys), 4)],
                       "z": [round(min(zs), 4), round(max(zs), 4)]},
    "sat_diff_mat_overlaps": len(diff_hits),
    "sat_same_mat_overlaps": len(same_hits),
    "diff_samples": diff_hits[:25],
    "same_samples": same_hits[:25],
}
with open(out_abs, "w") as f:
    json.dump(report, f, indent=2)

print("VERIFY_CQE_RESULT=" + json.dumps({
    "sha256": sha, "objects": len(objs), "verts": total_verts, "faces": total_faces,
    "bounds": report["bounds_world_m"], "sat_diff": len(diff_hits), "sat_same": len(same_hits),
    "bad_lights": len(bad_lights), "outside": len(outside), "cameras": report["cameras"],
    "packed_images": len(packed_imgs), "unpacked_images": len(unpacked_imgs),
}))
if diff_hits:
    print("SAT_DIFF_GROUPS:")
    c = Counter((h["obj1"], h["mat1"], h["obj2"], h["mat2"], tuple(h["n"])) for h in diff_hits)
    for k, v in c.most_common(15):
        s = next(h for h in diff_hits if (h["obj1"], h["mat1"], h["obj2"], h["mat2"], tuple(h["n"])) == k)
        print(f"  {v:3d} {k} sample_uvz={s['uvz']} area={s['area']}")
if same_hits:
    print("SAT_SAME_GROUPS:")
    c = Counter((h["obj1"], h["mat1"], h["obj2"], tuple(h["n"])) for h in same_hits)
    for k, v in c.most_common(15):
        s = next(h for h in same_hits if (h["obj1"], h["mat1"], h["obj2"], tuple(h["n"])) == k)
        print(f"  {v:3d} {k} sample_uvz={s['uvz']} area={s['area']}")
