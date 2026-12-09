"""True triangulated tangent-plane SAT (4mm & 6mm) + full contract & glazing audit for VMIF revision_r03."""
import bpy
import bmesh
import json
import math
import hashlib
import pathlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_veterinary_medicine_isolation_facility_66d1305"
BLEND_PATH = pathlib.Path(f"/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/{ASSET_ID}.blend")
OUT_JSON = pathlib.Path(f"/Users/tobin/Documents/Code/Blender/PurdueMap/audit/{ASSET_ID}/second_pass/revision_r03/audit_report.json")

bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
sc = bpy.context.scene

# 1. Contract checks
scenes = [s.name for s in bpy.data.scenes]
colls = [c.name for c in bpy.data.collections]
root_objs_stray = [o.name for o in sc.collection.objects]
cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
fonts_objs = [o.name for o in bpy.data.objects if o.type == "FONT"]
curves_db = [c.name for c in bpy.data.curves]
fonts_db = [f.name for f in bpy.data.fonts]
ext_libs = [l.filepath for l in bpy.data.libraries]
unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.filepath]
lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
bad_lights = [lo.name for lo in lights if lo.visible_camera or lo.visible_glossy or lo.visible_transmission]

root_empty = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")
root_ok = (root_empty is not None and root_empty.type == "EMPTY" and root_empty.location.length < 1e-6)
unparented = [o.name for o in bpy.data.objects if o != root_empty and o.parent != root_empty]

# 2. World bounds & triangulated face extraction
mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
tot_verts = sum(len(o.data.vertices) for o in mesh_objs)
tot_faces = sum(len(o.data.polygons) for o in mesh_objs)
xs, ys, zs = [], [], []
tris = []
for o in mesh_objs:
    M = o.matrix_world
    mats = [m.name if m else "NONE" for m in o.data.materials]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    for v in bm.verts:
        xs.append(v.co.x); ys.append(v.co.y); zs.append(v.co.z)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.faces.ensure_lookup_table()
    for f in bm.faces:
        if f.calc_area() < 1e-5:
            continue
        vs = [v.co.copy() for v in f.verts]
        n = (vs[1] - vs[0]).cross(vs[2] - vs[0])
        if n.length < 1e-7:
            continue
        n.normalize()
        c = (vs[0] + vs[1] + vs[2]) / 3.0
        mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        mat_name = mats[f.material_index] if f.material_index < len(mats) else "NONE"
        tris.append((o.name, mat_name, n, c, vs, mn, mx))
    bm.free()

bounds = [[round(min(xs), 4), round(max(xs), 4)], [round(min(ys), 4), round(max(ys), 4)], [round(min(zs), 4), round(max(zs), 4)]]

def sat_2d(pa, pb, eps=1e-4):
    def axes(pts):
        res = []
        for i in range(len(pts)):
            dx = pts[(i+1)%len(pts)][0] - pts[i][0]
            dy = pts[(i+1)%len(pts)][1] - pts[i][1]
            L = math.hypot(dx, dy)
            if L > 1e-8:
                res.append((-dy/L, dx/L))
        return res
    for ax, ay in axes(pa) + axes(pb):
        qa = [p[0]*ax + p[1]*ay for p in pa]
        qb = [p[0]*ax + p[1]*ay for p in pb]
        if min(qa) >= max(qb) - eps or min(qb) >= max(qa) - eps:
            return False
    return True

def run_tri_sat(tol_m):
    cell = 1.0
    grid = {}
    for idx, r in enumerate(tris):
        _, _, _, _, _, mn, mx = r
        for gx in range(int(math.floor((mn.x - tol_m)/cell)), int(math.floor((mx.x + tol_m)/cell)) + 1):
            for gy in range(int(math.floor((mn.y - tol_m)/cell)), int(math.floor((mx.y + tol_m)/cell)) + 1):
                for gz in range(int(math.floor((mn.z - tol_m)/cell)), int(math.floor((mx.z + tol_m)/cell)) + 1):
                    grid.setdefault((gx, gy, gz), []).append(idx)
    seen = set()
    diff_hits, cross_hits = [], []
    for idxs in grid.values():
        m = len(idxs)
        if m < 2:
            continue
        for i in range(m):
            ia = idxs[i]
            oa, ma, na, ca, va, mna, mxa = tris[ia]
            for j in range(i + 1, m):
                ib = idxs[j]
                pair = (ia, ib) if ia < ib else (ib, ia)
                if pair in seen:
                    continue
                seen.add(pair)
                ob, mb, nb, cb, vb, mnb, mxb = tris[ib]
                is_diff = (ma != mb)
                is_cross = (oa != ob and ma == mb)
                if not is_diff and not is_cross:
                    continue
                if (mxa.x < mnb.x - tol_m or mxb.x < mna.x - tol_m or
                    mxa.y < mnb.y - tol_m or mxb.y < mna.y - tol_m or
                    mxa.z < mnb.z - tol_m or mxb.z < mna.z - tol_m):
                    continue
                if na.dot(nb) < 0.995:
                    continue
                # True tangent-plane distance check across vertices of vb to plane of va
                dists = [abs(na.dot(v - ca)) for v in vb]
                d_min = min(dists)
                d_cen = abs(na.dot(cb - ca))
                if min(d_min, d_cen) > tol_m:
                    continue
                # Exact orthonormal tangent basis (t1, t2) on plane of na
                ref = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                t1 = na.cross(ref).normalized()
                t2 = na.cross(t1).normalized()
                pa = [((v - ca).dot(t1), (v - ca).dot(t2)) for v in va]
                pb = [((v - ca).dot(t1), (v - ca).dot(t2)) for v in vb]
                if sat_2d(pa, pb, eps=0.003):
                    info = {
                        "obj_a": oa, "mat_a": ma, "obj_b": ob, "mat_b": mb,
                        "dist_mm": round(min(d_min, d_cen) * 1000.0, 2),
                        "center": [round(ca.x, 3), round(ca.y, 3), round(ca.z, 3)]
                    }
                    if is_diff: diff_hits.append(info)
                    else:       cross_hits.append(info)
    return diff_hits, cross_hits

diff4, cross4 = run_tri_sat(0.004)
diff6, cross6 = run_tri_sat(0.006)

# 3. Blocked Exterior Glazing Audit
non_glass_bm = bmesh.new()
for o in mesh_objs:
    if o.name == "VMIF_Glazing":
        continue
    tmp = o.data.copy()
    tmp.transform(o.matrix_world)
    non_glass_bm.from_mesh(tmp)
    bpy.data.meshes.remove(tmp)
bvh = BVHTree.FromBMesh(non_glass_bm)
non_glass_bm.free()

glass_obj = bpy.data.objects.get("VMIF_Glazing")
blocked_glazing = []
ext_glass_checked = 0
if glass_obj:
    M = glass_obj.matrix_world
    me = glass_obj.data
    OX, OY = -138.357527, -1046.114271
    THETA = math.radians(-1.1735)
    CT, ST = math.cos(THETA), math.sin(THETA)
    for p in me.polygons:
        if p.area < 0.05:
            continue
        c = M @ p.center
        n = (M.to_3x3() @ p.normal).normalized()
        rx, ry = c.x - OX, c.y - OY
        u = rx * CT + ry * ST; v = -rx * ST + ry * CT
        on_ext = (u < 0.35 or u > 36.75 or v < 0.35 or v > 10.10 or (11.8 < u < 22.4 and (v > 12.5 or v < -7.1)))
        if not on_ext:
            continue
        ext_glass_checked += 1
        hit_pos, _, _, dist_pos = bvh.ray_cast(c + n * 0.05, n, 0.40)
        hit_neg, _, _, dist_neg = bvh.ray_cast(c - n * 0.05, -n, 0.40)
        if hit_pos is not None and hit_neg is not None:
            blocked_glazing.append({"uvz": [round(u, 3), round(v, 3), round(c.z, 3)]})

sha256 = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
report = {
    "asset_id": ASSET_ID,
    "revision": "revision_r03",
    "blend_sha256": sha256,
    "scene_ok": scenes == [f"Building_{ASSET_ID}"],
    "collection_ok": colls == [f"Asset_{ASSET_ID}"] and len(root_objs_stray) == 0,
    "root_empty_ok": root_ok,
    "unparented_objects": unparented,
    "cameras": cams,
    "font_objects": fonts_objs,
    "curve_datablocks": curves_db,
    "font_datablocks": fonts_db,
    "external_libraries": ext_libs,
    "unpacked_images": unpacked_imgs,
    "light_count": len(lights),
    "bad_visible_lights": bad_lights,
    "mesh_count": len(mesh_objs),
    "total_objects": len(bpy.data.objects),
    "total_verts": tot_verts,
    "total_faces": tot_faces,
    "triangulated_faces_audited": len(tris),
    "bounds_world_m": bounds,
    "sat_4mm_diff_material": len(diff4),
    "sat_4mm_cross_same_material": len(cross4),
    "sat_6mm_diff_material": len(diff6),
    "sat_6mm_cross_same_material": len(cross6),
    "sat_6mm_samples": (diff6[:10] + cross6[:10]),
    "ext_glazing_faces_checked": ext_glass_checked,
    "blocked_exterior_glazing": len(blocked_glazing),
}
OUT_JSON.write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
