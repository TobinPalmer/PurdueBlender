"""Exact 2D polygon-clipped coplanar different-material z-fighting & blocked-glass audit
for Beering Hall. Uses true Sutherland-Hodgman 2D polygon clipping in the shared plane
so rotated adjacent non-overlapping quads are NEVER false-positives."""
import os
import math
from collections import defaultdict
import bpy
from mathutils import Vector

ASSET_PATH = os.path.join("modular", "buildings", "beering_hall.blend")
bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)

sc = bpy.context.scene
col = bpy.data.collections.get("Asset_beering_hall")
all_objs = list(sc.objects)
col_objs = list(col.all_objects) if col else []
cams_lights = [o.name for o in all_objs if o.type in ("CAMERA", "LIGHT")]
print(f"Scene: {sc.name} | total_objs={len(all_objs)} | col_objs={len(col_objs)} | cams_lights={cams_lights}")

def plane_basis(n):
    ref = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    u = n.cross(ref).normalized()
    v = n.cross(u).normalized()
    return u, v

def poly_area_2d(poly):
    if len(poly) < 3:
        return 0.0
    a = 0.0
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return 0.5 * abs(a)

def ensure_ccw(poly):
    a = 0.0
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return poly if a >= 0 else list(reversed(poly))

def clip_poly(subject, clip):
    out = list(subject)
    if not out:
        return []
    m = len(clip)
    for i in range(m):
        ax, ay = clip[i]
        bx, by = clip[(i + 1) % m]
        ex, ey = bx - ax, by - ay
        inp = out
        out = []
        if not inp:
            break
        sx, sy = inp[-1]
        s_in = ex * (sy - ay) - ey * (sx - ax) >= -1e-9
        for px, py in inp:
            p_in = ex * (py - ay) - ey * (px - ax) >= -1e-9
            if p_in:
                if not s_in:
                    # intersection
                    dx, dy = px - sx, py - sy
                    denom = ex * dy - ey * dx
                    if abs(denom) > 1e-12:
                        t = ((ax - sx) * ey - (ay - sy) * ex) / (-denom)
                        out.append((sx + t * dx, sy + t * dy))
                out.append((px, py))
            elif s_in:
                dx, dy = px - sx, py - sy
                denom = ex * dy - ey * dx
                if abs(denom) > 1e-12:
                    t = ((ax - sx) * ey - (ay - sy) * ex) / (-denom)
                    out.append((sx + t * dx, sy + t * dy))
            sx, sy, s_in = px, py, p_in
    return out

def qnorm(n):
    return (round(n.x, 2), round(n.y, 2), round(n.z, 2))

buckets = defaultdict(list)
glass_faces = []
meshes = [o for o in col_objs if o.type == "MESH"]

for o in meshes:
    me = o.data
    mw = o.matrix_world
    nmat = mw.to_3x3().inverted_safe().transposed()
    mats = [m.name if m else "NONE" for m in me.materials]
    vw = [mw @ v.co for v in me.vertices]
    for p in me.polygons:
        if p.area < 1e-4:
            continue
        mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        n = (nmat @ p.normal).normalized()
        pts = [vw[vi] for vi in p.vertices]
        c = sum(pts, Vector()) / len(pts)
        d = n.dot(c)
        xs = [q.x for q in pts]; ys = [q.y for q in pts]; zs = [q.z for q in pts]
        bb = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
        qn = qnorm(n)
        dbin = int(round(d / 0.004))
        buckets[(qn, dbin)].append((o.name, mat, n, d, c, bb, pts))
        if "Glass" in mat and o.name.startswith("BRNG_Ext_"):
            glass_faces.append((o.name, c, n, p.area))

overlaps_by_pair = defaultdict(int)
overlaps_by_obj = defaultdict(int)
samples = defaultdict(list)
total_overlaps = 0

def test_pair(a, b):
    if a[1] == b[1]:
        return 0.0
    if a[2].dot(b[2]) < 0.998:
        return 0.0
    if abs(a[3] - b[3]) > 0.003:
        return 0.0
    ba, bb = a[5], b[5]
    if ba[1] < bb[0] - 0.004 or bb[1] < ba[0] - 0.004: return 0.0
    if ba[3] < bb[2] - 0.004 or bb[3] < ba[2] - 0.004: return 0.0
    if ba[5] < bb[4] - 0.004 or bb[5] < ba[4] - 0.004: return 0.0
    u, v = plane_basis(a[2])
    pa = ensure_ccw([(q.dot(u), q.dot(v)) for q in a[6]])
    pb = ensure_ccw([(q.dot(u), q.dot(v)) for q in b[6]])
    inter = clip_poly(pa, pb)
    return poly_area_2d(inter)

for (qn, dbin), recs in buckets.items():
    nr = len(recs)
    for i in range(nr):
        a = recs[i]
        for j in range(i + 1, nr):
            b = recs[j]
            area = test_pair(a, b)
            if area > 1e-4:
                total_overlaps += 1
                mp = tuple(sorted((a[1], b[1])))
                op = tuple(sorted((a[0], b[0])))
                overlaps_by_pair[mp] += 1
                overlaps_by_obj[op] += 1
                if len(samples[mp]) < 4:
                    samples[mp].append({
                        "objs": op,
                        "c_a": [round(a[4].x, 2), round(a[4].y, 2), round(a[4].z, 2)],
                        "c_b": [round(b[4].x, 2), round(b[4].y, 2), round(b[4].z, 2)],
                        "n": [round(a[2].x, 2), round(a[2].y, 2), round(a[2].z, 2)],
                        "area": round(area, 4),
                    })
    nxt = buckets.get((qn, dbin + 1))
    if nxt:
        for a in recs:
            for b in nxt:
                area = test_pair(a, b)
                if area > 1e-4:
                    total_overlaps += 1
                    mp = tuple(sorted((a[1], b[1])))
                    op = tuple(sorted((a[0], b[0])))
                    overlaps_by_pair[mp] += 1
                    overlaps_by_obj[op] += 1
                    if len(samples[mp]) < 4:
                        samples[mp].append({
                            "objs": op,
                            "c_a": [round(a[4].x, 2), round(a[4].y, 2), round(a[4].z, 2)],
                            "c_b": [round(b[4].x, 2), round(b[4].y, 2), round(b[4].z, 2)],
                            "n": [round(a[2].x, 2), round(a[2].y, 2), round(a[2].z, 2)],
                            "area": round(area, 4),
                        })

print(f"\nTRUE GEOMETRIC COPLANAR DIFFERENT-MATERIAL OVERLAPS (area > 1cm^2): {total_overlaps}")
print("\nBy material pair:")
for mp, cnt in sorted(overlaps_by_pair.items(), key=lambda kv: -kv[1])[:30]:
    print(f"  {cnt:5d}  {mp[0]} <-> {mp[1]}")
    for s in samples[mp][:3]:
        print(f"         objs={s['objs']} ca={s['c_a']} cb={s['c_b']} n={s['n']} area={s['area']}")

print("\nBy object pair:")
for op, cnt in sorted(overlaps_by_obj.items(), key=lambda kv: -kv[1])[:15]:
    print(f"  {cnt:5d}  {op[0]} <-> {op[1]}")

dg = bpy.context.evaluated_depsgraph_get()
blocked = []
checked_glass = 0
for oname, c, n, area in glass_faces:
    if area < 0.05:
        continue
    checked_glass += 1
    hit, loc, hn, fi, ho, _ = sc.ray_cast(dg, c - n * 0.08, -n, distance=0.40)
    if hit and ho is not None:
        hmat = ho.data.materials[ho.data.polygons[fi].material_index].name if ho.data.materials else "NONE"
        if "Glass" not in hmat and "Frame" not in hmat:
            blocked.append((oname, [round(c.x, 2), round(c.y, 2), round(c.z, 2)], ho.name, hmat))
print(f"\nGlass panes checked: {checked_glass} | Blocked: {len(blocked)}")
for b in blocked:
    print("  BLOCKED:", b)
