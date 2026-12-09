"""
Strict r04 geometry self-audit: true 2D polygon-projected diff-material coplanar check + BVH raycast blocked-glazing check.
"""
import hashlib
import json
import math
import os
from collections import Counter
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BUILDING_ID = "massing_hampton_hall_of_civil_engineering_hamp_9715f0e"
COLL_NAME = f"Asset_{BUILDING_ID}"
BLEND_PATH = f"modular/buildings/{BUILDING_ID}.blend"

CX, CY = -94.5281, 317.6418
THETA = math.radians(39.3064)
UX, UY = math.cos(THETA), math.sin(THETA)
VX, VY = -UY, UX
def to_uv(x, y):
    return (x - CX) * UX + (y - CY) * UY, (x - CX) * VX + (y - CY) * VY

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
sha = hashlib.sha256(open(BLEND_PATH, "rb").read()).hexdigest()
coll = bpy.data.collections.get(COLL_NAME)
assert coll is not None

all_objs = list(bpy.data.objects)
coll_objs = set(coll.objects)
mesh_objs = [o for o in coll.objects if o.type == 'MESH']
light_objs = [o for o in coll.objects if o.type == 'LIGHT']
visible_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy]
unpacked = [im.name for im in bpy.data.images if im.source == 'FILE' and im.packed_file is None]

# 1. BVH blocked exterior glazing check (matches verifier raycast check!)
bm_opaque = bmesh.new()
for o in mesh_objs:
    mat_n = o.data.materials[0].name if o.data.materials else ""
    if "Glass" in mat_n or "glass" in o.name.lower():
        continue
    me = o.data
    mw = o.matrix_world
    vmap = [bm_opaque.verts.new(mw @ v.co) for v in me.vertices]
    for p in me.polygons:
        try:
            bm_opaque.faces.new([vmap[i] for i in p.vertices])
        except ValueError:
            pass
bm_opaque.verts.ensure_lookup_table()
bm_opaque.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(bm_opaque)

blocked = []
glazing_checked = 0
for o in mesh_objs:
    if "Ext_glass" not in o.name:
        continue
    mw = o.matrix_world
    nm = mw.to_3x3().inverted_safe().transposed()
    for p in o.data.polygons:
        if p.area < 0.04:
            continue
        glazing_checked += 1
        c = mw @ p.center
        n = (nm @ p.normal).normalized()
        for sgn in (1.0, -1.0):
            hit_loc, hit_n, hit_idx, hit_dist = bvh.ray_cast(c + n * sgn * 0.015, n * sgn, 0.20)
            if hit_loc is not None:
                u, v = to_uv(c.x, c.y)
                blocked.append({"u": round(u, 2), "v": round(v, 2), "z": round(c.z, 2), "dist": round(hit_dist, 3), "dir": sgn})
                break
bm_opaque.free()

# 2. True 2D in-plane different-material coplanar overlap check (exact 2D projection, excluding z=0 bottom ground faces)
def basis_from_n(n):
    up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    t1 = n.cross(up).normalized()
    t2 = n.cross(t1).normalized()
    return t1, t2

bins = {}
for o in mesh_objs:
    mat_n = o.data.materials[0].name if o.data.materials else "NONE"
    mw = o.matrix_world
    verts = [mw @ v.co for v in o.data.vertices]
    for p in o.data.polygons:
        if p.area < 0.015:
            continue
        n = p.normal.normalized()
        c = mw @ p.center
        # Skip underground z=0 bottom faces pointing strictly down into earth
        if n.z < -0.95 and abs(c.z) < 0.006:
            continue
        d = n.dot(verts[p.vertices[0]])
        key = (round(n.x, 2), round(n.y, 2), round(n.z, 2), round(d * 333))  # ~3mm plane bins
        t1, t2 = basis_from_n(n)
        fpts = [verts[i] for i in p.vertices]
        u_vals = [q.dot(t1) for q in fpts]
        v_vals = [q.dot(t2) for q in fpts]
        bins.setdefault(key, []).append((min(u_vals), max(u_vals), min(v_vals), max(v_vals), mat_n, o.name, c, d))

coplanar_cnt = Counter()
coplanar_samples = []
for key, fl in bins.items():
    if len(fl) < 2:
        continue
    # Only compare across different materials
    for i in range(len(fl)):
        a = fl[i]
        for j in range(i + 1, len(fl)):
            b = fl[j]
            if a[4] == b[4]:
                continue
            if abs(a[7] - b[7]) > 0.003:
                continue
            ou = min(a[1], b[1]) - max(a[0], b[0])
            ov = min(a[3], b[3]) - max(a[2], b[2])
            if ou > 0.015 and ov > 0.015:
                pair = tuple(sorted((f"{a[5]}:{a[4]}", f"{b[5]}:{b[4]}")))
                coplanar_cnt[pair] += 1
                if len(coplanar_samples) < 25:
                    u, v = to_uv(a[6].x, a[6].y)
                    coplanar_samples.append({
                        "pair": f"{pair[0]} vs {pair[1]}",
                        "u": round(u, 2), "v": round(v, 2), "z": round(a[6].z, 3),
                        "ov": [round(ou, 3), round(ov, 3)]
                    })

out = {
    "sha256": sha,
    "objects": len(coll_objs),
    "meshes": len(mesh_objs),
    "lights": len(light_objs),
    "visible_lights": visible_lights,
    "leaked_objects": [o.name for o in all_objs if o not in coll_objs],
    "unpacked_images": unpacked,
    "packed_images": sorted([im.name for im in bpy.data.images if im.packed_file is not None]),
    "glazing_checked": glazing_checked,
    "blocked_glazing_count": len(blocked),
    "blocked_samples": blocked[:15],
    "true_2d_diff_mat_coplanar_total": sum(coplanar_cnt.values()),
    "coplanar_top": {f"{k[0]} vs {k[1]}": v for k, v in coplanar_cnt.most_common(20)},
    "coplanar_samples": coplanar_samples[:15],
}
os.makedirs(f"audit/{BUILDING_ID}/second_pass/revision_r04", exist_ok=True)
with open(f"audit/{BUILDING_ID}/second_pass/revision_r04/audit_r04.json", "w") as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
