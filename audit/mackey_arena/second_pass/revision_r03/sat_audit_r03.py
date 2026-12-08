"""Strict reopened hygiene, portability, exact 2D-clipped SAT coplanar (<=4mm, >=0.005 m2)
and glazing clearance audit for Mackey Arena revision_r03.
"""
import os, json, hashlib
from collections import defaultdict, Counter
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET = os.path.abspath("modular/buildings/mackey_arena.blend")
OUT_JSON = os.path.abspath("audit/mackey_arena/second_pass/revision_r03/sat_audit_r03.json")

h = hashlib.sha256()
with open(ASSET, "rb") as f:
    for ch in iter(lambda: f.read(1 << 20), b""):
        h.update(ch)
digest = h.hexdigest()

bpy.ops.wm.open_mainfile(filepath=ASSET)
col = bpy.data.collections.get("Asset_mackey_arena")
objs = list(col.all_objects) if col else []
stray = [o.name for o in bpy.data.objects if o not in objs]
dg = bpy.context.evaluated_depsgraph_get()
mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
mesh_cnt = total_verts = total_faces = 0
lights, bad_lights, cams = [], [], []
for o in objs:
    if o.type == 'MESH':
        mesh_cnt += 1
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            wc = oe.matrix_world @ Vector(c)
            mn = Vector((min(mn.x, wc.x), min(mn.y, wc.y), min(mn.z, wc.z)))
            mx = Vector((max(mx.x, wc.x), max(mx.y, wc.y), max(mx.z, wc.z)))
    elif o.type == 'LIGHT':
        lights.append(o.name)
        if o.visible_camera or o.visible_glossy or o.visible_transmission:
            bad_lights.append(o.name)
    elif o.type == 'CAMERA':
        cams.append(o.name)

packed = sorted([i.name for i in bpy.data.images if i.packed_file])
unpacked = [i.filepath for i in bpy.data.images if not i.packed_file and i.filepath]
ext_libs = [l.filepath for l in bpy.data.libraries]
ext_fonts = [f.filepath for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>" and not f.packed_file]

def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)

def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def intersect(p1, p2, a, b):
        dcx, dcy = a[0] - b[0], a[1] - b[1]
        dpx, dpy = p1[0] - p2[0], p1[1] - p2[1]
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dcx * dpy - dcy * dpx
        if abs(denom) < 1e-12:
            return p2
        return ((n1 * dpx - n2 * dcx) / denom, (n1 * dpy - n2 * dcy) / denom)
    s = sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1] for i in range(len(clip)))
    if s < 0:
        clip = list(reversed(clip))
    output = list(subject)
    for i in range(len(clip)):
        if not output:
            return []
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp, output = output, []
        S = inp[-1]
        for E in inp:
            if inside(E, a, b):
                if not inside(S, a, b):
                    output.append(intersect(S, E, a, b))
                output.append(E)
            elif inside(S, a, b):
                output.append(intersect(S, E, a, b))
            S = E
    return output

buckets = defaultdict(list)
for o in objs:
    if o.type != 'MESH':
        continue
    mw = o.matrix_world
    mats = [m.name if m else "NONE" for m in o.data.materials]
    verts = [mw @ v.co for v in o.data.vertices]
    for p in o.data.polygons:
        if p.area < 0.005 or len(p.vertices) < 3 or len(p.vertices) > 10:
            continue
        pts3 = [verts[vi] for vi in p.vertices]
        n = (pts3[1] - pts3[0]).cross(pts3[2] - pts3[0])
        if n.length < 1e-9:
            continue
        n.normalize()
        cn = -n if ((n.x < -1e-4) or (abs(n.x) <= 1e-4 and n.y < -1e-4) or (abs(n.x) <= 1e-4 and abs(n.y) <= 1e-4 and n.z < 0)) else n
        d = cn.dot(pts3[0])
        key = (round(cn.x, 2), round(cn.y, 2), round(cn.z, 2), round(d * 100.0))
        mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        xs = [v.x for v in pts3]; ys = [v.y for v in pts3]; zs = [v.z for v in pts3]
        buckets[key].append((o.name, mname, n, d, pts3, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))

overlaps = []
for key, faces in buckets.items():
    if len(faces) < 2 or len(faces) > 1200:
        continue
    cn = Vector((key[0], key[1], key[2]))
    if cn.length < 1e-6:
        continue
    cn.normalize()
    up = Vector((0, 0, 1)) if abs(cn.z) < 0.9 else Vector((1, 0, 0))
    u = cn.cross(up).normalized()
    v = cn.cross(u).normalized()
    for i in range(len(faces)):
        o1, m1, n1, d1, pts1, bb1 = faces[i]
        for j in range(i + 1, len(faces)):
            o2, m2, n2, d2, pts2, bb2 = faces[j]
            if m1 == m2 or abs(d1 - d2) > 0.004 or n1.dot(n2) < 0.998:
                continue
            if bb1[1] < bb2[0] + 1e-4 or bb2[1] < bb1[0] + 1e-4:
                continue
            if bb1[3] < bb2[2] + 1e-4 or bb2[3] < bb1[2] + 1e-4:
                continue
            if bb1[5] < bb2[4] + 1e-4 or bb2[5] < bb1[4] + 1e-4:
                continue
            p1 = [(p.dot(u), p.dot(v)) for p in pts1]
            p2 = [(p.dot(u), p.dot(v)) for p in pts2]
            area = poly_area_2d(clip_poly_2d(p1, p2))
            if area >= 0.005:
                ctr = sum(pts1, Vector()) / len(pts1)
                if ctr.z > 0.01:
                    overlaps.append({
                        "a": f"{o1}:{m1}", "b": f"{o2}:{m2}",
                        "area_m2": round(area, 4), "delta_mm": round(abs(d1 - d2) * 1000.0, 2),
                        "center": [round(ctr.x, 2), round(ctr.y, 2), round(ctr.z, 2)],
                    })

# Blocked glazing check against all non-glass opaque meshes
opaque_verts, opaque_polys = [], []
for o in objs:
    if o.type != 'MESH':
        continue
    m0 = o.data.materials[0].name if o.data.materials and o.data.materials[0] else ""
    if "Glass" in m0:
        continue
    base = len(opaque_verts)
    mw = o.matrix_world
    opaque_verts.extend([mw @ v.co for v in o.data.vertices])
    for p in o.data.polygons:
        if len(p.vertices) >= 3:
            for k in range(1, len(p.vertices) - 1):
                opaque_polys.append((base + p.vertices[0], base + p.vertices[k], base + p.vertices[k + 1]))
bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)

glazing_checked = 0
blocked = []
for o in objs:
    if o.type != 'MESH':
        continue
    m0 = o.data.materials[0].name if o.data.materials and o.data.materials[0] else ""
    if "Glass" not in m0 or "Backboard" in m0:
        continue
    mw = o.matrix_world
    nm = mw.to_3x3().inverted().transposed()
    for p in o.data.polygons:
        if p.area < 0.20:
            continue
        glazing_checked += 1
        c = mw @ p.center
        n = (nm @ p.normal).normalized()
        for sign in (1.0, -1.0):
            hit = bvh.ray_cast(c + n * (0.04 * sign), n * sign, 0.22)
            if hit[0] is not None:
                blocked.append({"obj": o.name, "mat": m0, "center": [round(c.x, 2), round(c.y, 2), round(c.z, 2)], "dist": round(hit[3], 4)})
                break

pair_cnt = Counter(tuple(sorted([x["a"], x["b"]])) for x in overlaps)
rep = {
    "asset_sha256": digest,
    "object_count": len(objs),
    "mesh_count": mesh_cnt,
    "light_count": len(lights),
    "bad_visible_lights": bad_lights,
    "stray_objects": stray,
    "cameras": cams,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(mn.x, 4), round(mn.y, 4), round(mn.z, 4)],
    "bounds_max": [round(mx.x, 4), round(mx.y, 4), round(mx.z, 4)],
    "packed_images": packed,
    "unpacked_images": unpacked,
    "external_libraries": ext_libs,
    "external_fonts": ext_fonts,
    "non_ground_diff_mat_coplanar_total": len(overlaps),
    "non_ground_diff_mat_coplanar_top": {f"{a} vs {b}": c for (a, b), c in pair_cnt.most_common(10)},
    "coplanar_samples": overlaps[:10],
    "glazing_checked": glazing_checked,
    "blocked_glazing_count": len(blocked),
    "blocked_glazing_sample": blocked[:10],
}
with open(OUT_JSON, "w") as f:
    json.dump(rep, f, indent=2)
print(json.dumps(rep, indent=2))
