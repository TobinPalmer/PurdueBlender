import os, json, math, bpy
from mathutils import Vector

BLEND_PATH = os.path.abspath(os.path.join(os.getcwd(), "modular", "buildings", "massing_delta_tau_delta_e06b0b5.blend"))
OUT_PATH = os.path.abspath(os.path.join(os.getcwd(), "audit", "massing_delta_tau_delta_e06b0b5", "second_pass", "review_r06", "coplanar_sat_audit.json"))

bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
col = bpy.data.collections.get("Asset_massing_delta_tau_delta_e06b0b5")
meshes = [o for o in col.all_objects if o.type == "MESH"]

def project_poly_2d(pts, n):
    ref = Vector((1, 0, 0)) if abs(n.x) < 0.9 else Vector((0, 1, 0))
    u = n.cross(ref).normalized()
    v = n.cross(u).normalized()
    return [(p.dot(u), p.dot(v)) for p in pts]

def sat_overlap_2d(poly_a, poly_b, eps=0.006):
    for poly in (poly_a, poly_b):
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % n]
            ex, ey = x2 - x1, y2 - y1
            L = math.hypot(ex, ey)
            if L < 1e-6:
                continue
            ax, ay = -ey / L, ex / L
            pa = [p[0] * ax + p[1] * ay for p in poly_a]
            pb = [p[0] * ax + p[1] * ay for p in poly_b]
            if min(max(pa), max(pb)) - max(min(pa), min(pb)) <= eps:
                return False
    return True

buckets = {}
for o in meshes:
    mw = o.matrix_world
    nm = mw.to_3x3().inverted_safe().transposed()
    me = o.data
    mats = [m.name if m else "NONE" for m in me.materials]
    verts = me.vertices
    for p in me.polygons:
        if p.area < 0.005:
            continue
        n = (nm @ p.normal).normalized()
        c = mw @ p.center
        # Skip buried ground-plane bottom faces at Z<=0.01 facing straight down
        if c.z <= 0.015 and n.z < -0.95:
            continue
        d = n.dot(c)
        mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        pts = [mw @ verts[vi].co for vi in p.vertices]
        key = (round(n.x, 1), round(n.y, 1), round(n.z, 1), round(d * 100.0))
        buckets.setdefault(key, []).append((o.name, mname, c, n, pts))

diff_pairs = []
for items in buckets.values():
    if len(items) < 2 or len(items) > 400:
        continue
    for i in range(len(items)):
        oa, ma, ca, na, ptsa = items[i]
        for j in range(i + 1, len(items)):
            ob, mb, cb, nb, ptsb = items[j]
            if oa == ob or ma == mb:
                continue
            if na.dot(nb) < 0.998:
                continue
            if abs((cb - ca).dot(na)) > 0.004:
                continue
            p2a = project_poly_2d(ptsa, na)
            p2b = project_poly_2d(ptsb, na)
            if sat_overlap_2d(p2a, p2b):
                diff_pairs.append(f"{oa}[{ma}] vs {ob}[{mb}] @ ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f}) n=({na.x:.1f},{na.y:.1f},{na.z:.1f})")

res = {"visible_true_2d_sat_diff_overlaps": len(diff_pairs), "samples": diff_pairs[:40]}
with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=2)
print("SAT_AUDIT:", json.dumps(res, indent=2))
