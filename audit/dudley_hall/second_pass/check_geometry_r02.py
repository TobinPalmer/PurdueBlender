"""
Fast automated geometry audit (same-facing coplanar Z-fighting + blocked-glass check)
on modular/buildings/dudley_hall.blend before launching revision r02 renders.
"""
import collections
import os
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

bpy.ops.wm.open_mainfile(filepath=os.path.abspath("modular/buildings/dudley_hall.blend"))
col = bpy.data.collections["Asset_dudley_hall"]

# Collect all mesh polygons with world-space centers, normals, bounds, and material names
faces_data = []
bvh_by_obj = {}
deps = bpy.context.evaluated_depsgraph_get()

for obj in col.objects:
    if obj.type != 'MESH':
        continue
    me = obj.data
    mw = obj.matrix_world
    mats = [m.name if m else "NONE" for m in me.materials]
    bvh_by_obj[obj.name] = (BVHTree.FromObject(obj, deps), obj, mats)
    for p in me.polygons:
        if p.area < 1e-4:
            continue
        mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        vs = [mw @ me.vertices[vi].co for vi in p.vertices]
        xs = [v.x for v in vs]
        ys = [v.y for v in vs]
        zs = [v.z for v in vs]
        c = mw @ p.center
        n = (mw.to_3x3() @ p.normal).normalized()
        faces_data.append((obj.name, mname, c, n, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)), p.area))

# 1. Check same-facing coplanar different-material overlaps (< 4 mm plane distance)
zfight_pairs = collections.Counter()
zfight_samples = []
# Bucket faces by quantized normal direction (axis-aligned fast path + general)
buckets = collections.defaultdict(list)
for idx, f in enumerate(faces_data):
    n = f[3]
    key = (round(n.x, 1), round(n.y, 1), round(n.z, 1))
    buckets[key].append(idx)

for key, idxs in buckets.items():
    # Sort by plane offset d = c . n
    n_ref = faces_data[idxs[0]][3]
    ds = sorted([(faces_data[i][2].dot(n_ref), i) for i in idxs], key=lambda x: x[0])
    m = len(ds)
    for a in range(m):
        da, ia = ds[a]
        oa, ma, ca, na, ba, area_a = faces_data[ia]
        for b in range(a + 1, m):
            db, ib = ds[b]
            if db - da > 0.004:
                break
            ob, mb, cb, nb, bb, area_b = faces_data[ib]
            if ma == mb:
                continue
            if na.dot(nb) < 0.995:
                continue
            # Check 3D AABB overlap (strict > 5 mm along non-normal axes)
            ox = min(ba[1], bb[1]) - max(ba[0], bb[0])
            oy = min(ba[3], bb[3]) - max(ba[2], bb[2])
            oz = min(ba[5], bb[5]) - max(ba[4], bb[4])
            # Ignore touching edge slivers (require >= 2 axes overlapping > 0.02 m)
            ov_axes = sum(1 for v in (ox, oy, oz) if v > 0.02)
            if ov_axes >= 2 and ox > -0.004 and oy > -0.004 and oz > -0.004:
                pair = " <-> ".join(sorted([ma, mb]))
                zfight_pairs[pair] += 1
                if len(zfight_samples) < 25:
                    zfight_samples.append((pair, oa, ob, round((db - da) * 1000, 1),
                                           [round(ca.x, 2), round(ca.y, 2), round(ca.z, 2)]))

# 2. Check glass faces for close opaque intersections (< 45 mm along +-normal, excluding curtainwall frames)
glass_checked = 0
blocked_glass = []
for obj_name, mname, c, n, bb, area in faces_data:
    if "Glass" not in mname or "Spandrel" in mname:
        continue
    glass_checked += 1
    hit_found = None
    for sign in (1.0, -1.0):
        origin = c + n * (sign * 0.004)
        direction = n * sign
        for oname, (bvh, o, omats) in bvh_by_obj.items():
            loc, norm, fidx, dist = bvh.ray_cast(origin, direction, 0.042)
            if loc is not None:
                hmat = omats[o.data.polygons[fidx].material_index]
                if "Glass" not in hmat and "Frame" not in hmat:
                    hit_found = (obj_name, [round(c.x, 2), round(c.y, 2), round(c.z, 2)], oname, hmat, round(dist * 1000, 1))
                    break
        if hit_found:
            break
    if hit_found:
        blocked_glass.append(hit_found)

print(f"ZFIGHT_TOTAL: {sum(zfight_pairs.values())}")
for k, v in zfight_pairs.most_common(15):
    print(f"  {k}: {v}")
for s in zfight_samples[:15]:
    print(f"  SAMPLE: {s}")
print(f"GLASS_CHECKED: {glass_checked} | BLOCKED_GLASS: {len(blocked_glass)}")
for bg in blocked_glass[:20]:
    print(f"  BLOCKED: {bg}")
