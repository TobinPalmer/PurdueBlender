"""Strict reopened SAT coplanar + glazing obstruction + portability audit for Mackey Arena (mackey_arena)."""
import hashlib
import json
import os
import bpy
from mathutils import Vector

BLEND = os.path.abspath("modular/buildings/mackey_arena.blend")
OUT_JSON = os.path.abspath("audit/mackey_arena/second_pass/revision_r02/sat_audit_r02.json")
COLL_NAME = "Asset_mackey_arena"
ROOT_NAME = "AssetRoot_mackey_arena"

bpy.ops.wm.open_mainfile(filepath=BLEND)
sha = hashlib.sha256(open(BLEND, "rb").read()).hexdigest()

coll = bpy.data.collections.get(COLL_NAME)
objs = list(coll.all_objects) if coll else []
meshes = [o for o in objs if o.type == 'MESH']
lights = [o for o in objs if o.type == 'LIGHT']
root = bpy.data.objects.get(ROOT_NAME)
leaked = [o.name for o in bpy.data.objects if coll is None or o.name not in {x.name for x in objs}]
vis_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

mn = [1e9, 1e9, 1e9]; mx = [-1e9, -1e9, -1e9]
total_verts = 0; total_faces = 0
for o in meshes:
    total_verts += len(o.data.vertices)
    total_faces += len(o.data.polygons)
    mw = o.matrix_world
    for c in o.bound_box:
        wc = mw @ Vector(c)
        for k in range(3):
            mn[k] = min(mn[k], wc[k]); mx[k] = max(mx[k], wc[k])

packed_imgs = sorted([img.name for img in bpy.data.images if img.packed_file is not None])
unpacked_imgs = sorted([img.name for img in bpy.data.images if img.packed_file is None and img.filepath])
ext_libs = [lib.filepath for lib in bpy.data.libraries]

# True-2D polygon clipping SAT coplanar audit (different materials, non-ground, area >= 0.01 m2)
def clip_poly_2d(subj, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def intersect(s, e, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (s[0] - e[0], s[1] - e[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = s[0] * e[1] - s[1] * e[0]
        den = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(den) < 1e-12:
            return s
        return ((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den)
    out = list(subj)
    for i in range(len(clip)):
        a, b = clip[i - 1], clip[i]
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
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return abs(0.5 * a)

faces = []
for o in meshes:
    me = o.data
    mw = o.matrix_world
    nmat = mw.to_3x3().inverted_safe().transposed()
    mats = me.materials
    for p in me.polygons:
        if p.area < 0.01:
            continue
        mname = mats[p.material_index].name if p.material_index < len(mats) and mats[p.material_index] else "NONE"
        wpts = [mw @ me.vertices[vi].co for vi in p.vertices]
        wn = (nmat @ p.normal).normalized()
        c = sum(wpts, Vector((0, 0, 0))) / len(wpts)
        # Skip ground bottom faces at z <= 0.025 facing down
        if abs(wn.z) > 0.99 and c.z <= 0.025:
            continue
        d = wn.dot(c)
        bb0 = (min(v.x for v in wpts), min(v.y for v in wpts), min(v.z for v in wpts))
        bb1 = (max(v.x for v in wpts), max(v.y for v in wpts), max(v.z for v in wpts))
        faces.append((o.name, mname, wn, d, c, wpts, bb0, bb1))

# Spatial hash by quantized normal + plane offset
buckets = {}
for idx, f in enumerate(faces):
    wn, d = f[2], f[3]
    # Canonical orientation so opposite normals are skipped (same-facing check!)
    key = (int(round(wn.x * 10)), int(round(wn.y * 10)), int(round(wn.z * 10)), int(round(d * 100)))
    buckets.setdefault(key, []).append(idx)

hits = []
pair_counts = {}
seen = set()
for key, idxs in buckets.items():
    nx, ny, nz, dd = key
    cand = []
    for dx in (-1, 0, 1):
        cand.extend(buckets.get((nx, ny, nz, dd + dx), ()))
    for i in idxs:
        fa = faces[i]
        for j in cand:
            if j <= i:
                continue
            if (i, j) in seen:
                continue
            fb = faces[j]
            if fa[1] == fb[1]:
                continue
            if fa[2].dot(fb[2]) < 0.998:
                continue
            pdist = abs(fa[2].dot(fb[4] - fa[4]))
            if pdist > 0.0045:
                continue
            # 3D AABB overlap test
            a0, a1 = fa[6], fa[7]
            b0, b1 = fb[6], fb[7]
            if a1[0] < b0[0] + 0.005 or b1[0] < a0[0] + 0.005:
                continue
            if a1[1] < b0[1] + 0.005 or b1[1] < a0[1] + 0.005:
                continue
            if a1[2] < b0[2] + 0.005 or b1[2] < a0[2] + 0.005:
                continue
            seen.add((i, j))
            # Project onto face plane
            wn = fa[2]
            ref = Vector((0, 0, 1)) if abs(wn.z) < 0.9 else Vector((1, 0, 0))
            u_ax = wn.cross(ref).normalized()
            v_ax = wn.cross(u_ax).normalized()
            pa = [(p.dot(u_ax), p.dot(v_ax)) for p in fa[5]]
            pb = [(p.dot(u_ax), p.dot(v_ax)) for p in fb[5]]
            # Ensure CCW
            def ensure_ccw(poly):
                s = sum(poly[k][0] * poly[(k + 1) % len(poly)][1] - poly[(k + 1) % len(poly)][0] * poly[k][1] for k in range(len(poly)))
                return poly if s >= 0 else list(reversed(poly))
            inter = clip_poly_2d(ensure_ccw(pa), ensure_ccw(pb))
            area = poly_area_2d(inter)
            if area >= 0.01:
                kpair = f"{min(fa[1], fb[1])} vs {max(fa[1], fb[1])}"
                pair_counts[kpair] = pair_counts.get(kpair, 0) + 1
                if len(hits) < 15:
                    hits.append({"a": f"{fa[0]}:{fa[1]}", "b": f"{fb[0]}:{fb[1]}",
                                 "plane_dist": round(pdist, 5), "area": round(area, 4),
                                 "center": [round(x, 2) for x in fa[4]]})

# Glazing obstruction raycast check
deps = bpy.context.evaluated_depsgraph_get()
glazing_checked = 0
blocked = []
for o in meshes:
    me = o.data
    mw = o.matrix_world
    nmat = mw.to_3x3().inverted_safe().transposed()
    for p in me.polygons:
        m = me.materials[p.material_index] if p.material_index < len(me.materials) else None
        if not m or "Glass" not in m.name or "Backboard" in m.name:
            continue
        glazing_checked += 1
        c = mw @ p.center
        wn = (nmat @ p.normal).normalized()
        # Check immediately inward (within 0.12m) for opaque blockers
        for sgn in (-1.0, 1.0):
            hit, loc, nrm, idx, ho, _ = bpy.context.scene.ray_cast(deps, c + wn * (sgn * 0.03), wn * sgn, distance=0.14)
            if hit and ho != o:
                hm = ho.data.materials[ho.data.polygons[idx].material_index].name if ho.data.materials else "NONE"
                if "Glass" not in hm and "Frame" not in hm and "Louvre" not in hm and "TowerPBand" not in hm:
                    blocked.append({"pane": o.name, "blocker": f"{ho.name}:{hm}", "dist": round((loc - c).length, 3),
                                    "loc": [round(x, 2) for x in loc]})
                    break

rep = {
    "asset_sha256": sha,
    "expected_collection": COLL_NAME,
    "collection_found": coll is not None,
    "root_found": root is not None and tuple(round(x, 4) for x in root.location) == (0.0, 0.0, 0.0),
    "object_count": len(objs),
    "mesh_count": len(meshes),
    "light_count": len(lights),
    "visible_lights": vis_lights,
    "leaked_objects": leaked,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn],
    "bounds_max": [round(x, 4) for x in mx],
    "size_m": [round(mx[k] - mn[k], 4) for k in range(3)],
    "packed_images": packed_imgs,
    "unpacked_external_images": unpacked_imgs,
    "external_libraries": ext_libs,
    "true_2d_diff_mat_coplanar_total": sum(pair_counts.values()),
    "true_2d_diff_mat_coplanar_top": dict(sorted(pair_counts.items(), key=lambda kv: -kv[1])[:10]),
    "true_2d_diff_mat_samples": hits,
    "glazing_checked": glazing_checked,
    "blocked_glazing_count": len(blocked),
    "blocked_glazing_sample": blocked[:10],
}
os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
open(OUT_JSON, "w").write(json.dumps(rep, indent=2))
print(json.dumps({k: rep[k] for k in ("asset_sha256", "object_count", "mesh_count", "light_count", "visible_lights", "leaked_objects", "total_verts", "total_faces", "bounds_min", "bounds_max", "packed_images", "true_2d_diff_mat_coplanar_total", "true_2d_diff_mat_coplanar_top", "glazing_checked", "blocked_glazing_count")}, indent=2))
