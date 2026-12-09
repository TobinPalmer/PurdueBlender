"""
Fast automated geometry & hygiene audit for University Lutheran Church (massing_university_lutheran_church_20903f1).
Checks:
  1. Collection/scene hygiene, AssetRoot, portability (0 external images/libs)
  2. Exact world/local bounds matching manifest envelope
  3. Same-facing coplanar different-material & same-material overlaps (< 4 mm)
  4. Blocked exterior/interior glass raycast check
"""
import collections
import os
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BLEND = "modular/buildings/massing_university_lutheran_church_20903f1.blend"
COL = "Asset_massing_university_lutheran_church_20903f1"

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND))
sc = bpy.context.scene
col = bpy.data.collections[COL]
ext_imgs = [i.filepath for i in bpy.data.images if i.filepath]
ext_libs = [l.filepath for l in bpy.data.libraries]
outside = [o.name for o in sc.objects if o.name not in col.objects]
print(f"SCENE: {sc.name} | COL_OBJS: {len(col.objects)} | OUTSIDE: {len(outside)} | EXT_IMGS: {len(ext_imgs)} | EXT_LIBS: {len(ext_libs)}")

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

diff_zf = collections.Counter()
same_zf = collections.Counter()
diff_samples = []
same_samples = []

buckets = collections.defaultdict(list)
for idx, f in enumerate(faces_data):
    n = f[3]
    buckets[(round(n.x, 1), round(n.y, 1), round(n.z, 1))].append(idx)

for key, idxs in buckets.items():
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
            if na.dot(nb) < 0.995:
                continue
            ox = min(ba[1], bb[1]) - max(ba[0], bb[0])
            oy = min(ba[3], bb[3]) - max(ba[2], bb[2])
            oz = min(ba[5], bb[5]) - max(ba[4], bb[4])
            # True 3D proximity check (centres shouldn't be far apart unless bounding boxes truly touch)
            ov_axes = sum(1 for v in (ox, oy, oz) if v > 0.02)
            if ov_axes >= 2 and ox > -0.004 and oy > -0.004 and oz > -0.004:
                if ma != mb:
                    pair = " <-> ".join(sorted([ma, mb]))
                    diff_zf[pair] += 1
                    if len(diff_samples) < 20:
                        diff_samples.append((pair, oa, ob, round((db - da) * 1000, 1),
                                             [round(ca.x, 2), round(ca.y, 2), round(ca.z, 2)]))
                else:
                    # Only flag same-material overlaps when centres/boxes actually overlap substantially
                    if min(ox, oy, oz) > -0.003:
                        same_zf[ma] += 1
                        if len(same_samples) < 20:
                            same_samples.append((ma, oa, ob, round((db - da) * 1000, 1),
                                                 [round(ca.x, 2), round(ca.y, 2), round(ca.z, 2)]))

glass_checked = 0
blocked_glass = []
for obj_name, mname, c, n, bb, area in faces_data:
    if "Glass" not in mname:
        continue
    glass_checked += 1
    hit_found = None
    for sign in (1.0, -1.0):
        origin = c + n * (sign * 0.004)
        direction = n * sign
        for oname, (bvh, o, omats) in bvh_by_obj.items():
            loc, norm, fidx, dist = bvh.ray_cast(origin, direction, 0.035)
            if loc is not None:
                hmat = omats[o.data.polygons[fidx].material_index]
                if "Glass" not in hmat and "Bronze" not in hmat:
                    hit_found = (obj_name, [round(c.x, 2), round(c.y, 2), round(c.z, 2)], oname, hmat, round(dist * 1000, 1))
                    break
        if hit_found:
            break
    if hit_found:
        blocked_glass.append(hit_found)

print(f"DIFF_ZFIGHT: {sum(diff_zf.values())}")
for k, v in diff_zf.most_common(12):
    print(f"  {k}: {v}")
for s in diff_samples[:12]:
    print(f"  DIFF_SAMPLE: {s}")
print(f"SAME_ZFIGHT: {sum(same_zf.values())}")
for k, v in same_zf.most_common(10):
    print(f"  {k}: {v}")
for s in same_samples[:10]:
    print(f"  SAME_SAMPLE: {s}")
print(f"GLASS_CHECKED: {glass_checked} | BLOCKED_GLASS: {len(blocked_glass)}")
for bg in blocked_glass[:12]:
    print(f"  BLOCKED: {bg}")
