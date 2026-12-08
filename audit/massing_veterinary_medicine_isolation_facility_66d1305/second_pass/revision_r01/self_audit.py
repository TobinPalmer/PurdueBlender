"""Strict zero-defect fresh-reopen self-audit for VMIF second-pass .blend."""
import bpy
import bmesh
import json
import math
import hashlib
import pathlib
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_veterinary_medicine_isolation_facility_66d1305"
BLEND_PATH = pathlib.Path(f"/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/{ASSET_ID}.blend")
OUT_JSON = pathlib.Path(f"/Users/tobin/Documents/Code/Blender/PurdueMap/audit/{ASSET_ID}/second_pass/revision_r01/audit_report.json")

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
bad_lights = []
lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
for lo in lights:
    if lo.visible_camera or lo.visible_glossy or lo.visible_transmission:
        bad_lights.append(lo.name)

root_empty = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")
root_ok = (root_empty is not None and root_empty.type == "EMPTY" and root_empty.location.length < 1e-6)
unparented = [o.name for o in bpy.data.objects if o != root_empty and o.parent != root_empty]

# 2. World bounds
xs, ys, zs = [], [], []
mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
tot_verts = sum(len(o.data.vertices) for o in mesh_objs)
tot_faces = sum(len(o.data.polygons) for o in mesh_objs)
for o in mesh_objs:
    M = o.matrix_world
    for v in o.data.vertices:
        w = M @ v.co
        xs.append(w.x); ys.append(w.y); zs.append(w.z)
bounds = [[round(min(xs), 4), round(max(xs), 4)], [round(min(ys), 4), round(max(ys), 4)], [round(min(zs), 4), round(max(zs), 4)]]

# 3. SAT Coplanar Face Overlap Audit (4mm & 6mm tolerances)
# Extract triangulated/quad world polygons with (obj_name, mat_name, normal, plane_d, verts_2d, aabb)
def build_face_records():
    recs = []
    for o in mesh_objs:
        M = o.matrix_world
        Nmat = M.to_3x3().inverted_safe().transposed()
        me = o.data
        mats = [m.name if m else "NONE" for m in me.materials]
        for p in me.polygons:
            wverts = [M @ me.vertices[vi].co for vi in p.vertices]
            if len(wverts) < 3:
                continue
            n = (Nmat @ p.normal).normalized()
            if n.length < 0.5:
                continue
            # Canonical normal direction for coplanar bucketing (keep signed too for opposite/same check)
            d = n.dot(wverts[0])
            mn = Vector((min(v.x for v in wverts), min(v.y for v in wverts), min(v.z for v in wverts)))
            mx = Vector((max(v.x for v in wverts), max(v.y for v in wverts), max(v.z for v in wverts)))
            mat_name = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            recs.append((o.name, mat_name, n, d, wverts, mn, mx, p.area))
    return recs

def poly_2d_overlap(pts_a, pts_b, eps=1e-4):
    """Exact 2D convex polygon SAT overlap check with inward margin eps."""
    def axes(pts):
        res = []
        n = len(pts)
        for i in range(n):
            e = (pts[(i+1)%n][0] - pts[i][0], pts[(i+1)%n][1] - pts[i][1])
            L = math.hypot(e[0], e[1])
            if L > 1e-8:
                res.append((-e[1]/L, e[0]/L))
        return res
    for ax, ay in axes(pts_a) + axes(pts_b):
        pa = [p[0]*ax + p[1]*ay for p in pts_a]
        pb = [p[0]*ax + p[1]*ay for p in pts_b]
        if min(pa) >= max(pb) - eps or min(pb) >= max(pa) - eps:
            return False
    return True

def run_sat_audit(recs, tol_m):
    # Spatial hash by 1.0 m grid cells on AABB to run fast
    cell = 1.0
    grid = {}
    for idx, r in enumerate(recs):
        _, _, _, _, _, mn, mx, area = r
        if area < 1e-5:
            continue
        x0, x1 = int(math.floor((mn.x - tol_m)/cell)), int(math.floor((mx.x + tol_m)/cell))
        y0, y1 = int(math.floor((mn.y - tol_m)/cell)), int(math.floor((mx.y + tol_m)/cell))
        z0, z1 = int(math.floor((mn.z - tol_m)/cell)), int(math.floor((mx.z + tol_m)/cell))
        for gx in range(x0, x1+1):
            for gy in range(y0, y1+1):
                for gz in range(z0, z1+1):
                    grid.setdefault((gx, gy, gz), []).append(idx)
    checked = set()
    diff_mat = []
    cross_same = []
    for idxs in grid.values():
        m = len(idxs)
        if m < 2:
            continue
        for a_i in range(m):
            ia = idxs[a_i]
            oa, ma, na, da, va, mna, mxa, _ = recs[ia]
            for b_i in range(a_i + 1, m):
                ib = idxs[b_i]
                pair = (ia, ib) if ia < ib else (ib, ia)
                if pair in checked:
                    continue
                checked.add(pair)
                ob, mb, nb, db, vb, mnb, mxb, _ = recs[ib]
                is_diff = (ma != mb)
                is_cross_same = (oa != ob and ma == mb)
                if not is_diff and not is_cross_same:
                    continue
                # Quick AABB check
                if (mxa.x < mnb.x - tol_m or mxb.x < mna.x - tol_m or
                    mxa.y < mnb.y - tol_m or mxb.y < mna.y - tol_m or
                    mxa.z < mnb.z - tol_m or mxb.z < mna.z - tol_m):
                    continue
                # Coplanar normal check (same-facing parallel faces!)
                dot = na.dot(nb)
                if dot < 0.999:
                    continue
                # True local plane-to-plane distance (world-coordinate invariant!)
                ca = sum(va, Vector((0, 0, 0))) / len(va)
                cb = sum(vb, Vector((0, 0, 0))) / len(vb)
                dist = abs(na.dot(cb - ca))
                if dist > tol_m:
                    continue
                # Project onto dominant 2D plane
                ax, ay, az = abs(na.x), abs(na.y), abs(na.z)
                if az >= ax and az >= ay:
                    pa = [(v.x, v.y) for v in va]; pb = [(v.x, v.y) for v in vb]
                elif ax >= ay:
                    pa = [(v.y, v.z) for v in va]; pb = [(v.y, v.z) for v in vb]
                else:
                    pa = [(v.x, v.z) for v in va]; pb = [(v.x, v.z) for v in vb]
                if poly_2d_overlap(pa, pb, eps=0.004):
                    info = {
                        "obj_a": oa, "mat_a": ma, "obj_b": ob, "mat_b": mb,
                        "dist_mm": round(dist * 1000.0, 2),
                        "center": [round(0.5*(mna.x+mxa.x), 3), round(0.5*(mna.y+mxa.y), 3), round(0.5*(mna.z+mxa.z), 3)]
                    }
                    if is_diff:
                        diff_mat.append(info)
                    else:
                        cross_same.append(info)
    return diff_mat, cross_same

recs = build_face_records()
diff4, cross4 = run_sat_audit(recs, 0.004)
diff6, cross6 = run_sat_audit(recs, 0.006)

# 4. Blocked Exterior Glazing Audit
# Build BVHTree of all non-glass meshes, raycast inward from exterior glass faces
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
    # Exterior building boundary check in local (u, v)
    OX, OY = -138.357527, -1046.114271
    THETA = math.radians(-1.1735)
    CT, ST = math.cos(THETA), math.sin(THETA)
    for p in me.polygons:
        if p.area < 0.05:
            continue
        c = M @ p.center
        n = (M.to_3x3() @ p.normal).normalized()
        rx, ry = c.x - OX, c.y - OY
        u = rx * CT + ry * ST
        v = -rx * ST + ry * CT
        # Is this face on the exterior perimeter?
        on_ext = (u < 0.35 or u > 36.75 or v < 0.35 or v > 10.10 or (11.8 < u < 22.4 and (v > 12.5 or v < -7.1)))
        if not on_ext:
            continue
        # Check outward vs inward normal: shoot ray along -n and +n from offset 0.05m to 0.45m;
        # an unobstructed exterior window must be clear on BOTH sides (outside to sky, inside >= 0.35m into room)
        ext_glass_checked += 1
        hit_pos, _, _, dist_pos = bvh.ray_cast(c + n * 0.05, n, 0.40)
        hit_neg, _, _, dist_neg = bvh.ray_cast(c - n * 0.05, -n, 0.40)
        if hit_pos is not None and hit_neg is not None:
            blocked_glazing.append({
                "uvz": [round(u, 3), round(v, 3), round(c.z, 3)],
                "dist_pos": round(dist_pos, 3), "dist_neg": round(dist_neg, 3)
            })

sha256 = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
report = {
    "asset_id": ASSET_ID,
    "blend_sha256": sha256,
    "scene_ok": scenes == [f"Building_{ASSET_ID}"],
    "scenes": scenes,
    "collection_ok": colls == [f"Asset_{ASSET_ID}"] and len(root_objs_stray) == 0,
    "collections": colls,
    "stray_root_objects": root_objs_stray,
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
    "bounds_world_m": bounds,
    "sat_4mm_diff_material": len(diff4),
    "sat_4mm_cross_same_material": len(cross4),
    "sat_6mm_diff_material": len(diff6),
    "sat_6mm_cross_same_material": len(cross6),
    "sat_6mm_samples": (diff6[:15] + cross6[:15]),
    "sat_6mm_groups": [
        {"count": v, "pair": list(k)}
        for k, v in __import__("collections").Counter(
            (x["obj_a"], x["mat_a"], x["obj_b"], x["mat_b"], round(x["center"][2], 2))
            for x in (diff6 + cross6)
        ).most_common(40)
    ],
    "ext_glazing_faces_checked": ext_glass_checked,
    "blocked_exterior_glazing": len(blocked_glazing),
    "blocked_glazing_samples": blocked_glazing[:10],
}
OUT_JSON.write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
