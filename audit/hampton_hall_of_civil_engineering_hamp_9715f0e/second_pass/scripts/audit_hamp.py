"""
Reopen verification + portability + GIS footprint + coplanar z-fighting audit for Hampton Hall (HAMP).
Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
    --background --threads 2 \
    --python audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/scripts/audit_hamp.py \
    < /dev/null
"""
import hashlib
import json
import math
import os
import bpy
from mathutils import Vector

BUILDING_ID = "massing_hampton_hall_of_civil_engineering_hamp_9715f0e"
COLL_NAME = f"Asset_{BUILDING_ID}"
BLEND_PATH = f"modular/buildings/{BUILDING_ID}.blend"

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))

sha = hashlib.sha256(open(BLEND_PATH, "rb").read()).hexdigest()
coll = bpy.data.collections.get(COLL_NAME)
assert coll is not None, f"Missing collection {COLL_NAME}"

# Check for leaked non-asset collections or objects
all_colls = [c.name for c in bpy.data.collections]
all_objs = list(bpy.data.objects)
coll_objs = set(coll.objects)
leaked_objs = [o.name for o in all_objs if o not in coll_objs]
leaked_cams = [o.name for o in all_objs if o.type == 'CAMERA']

# Check portability (packed images, zero external missing files, zero font dependencies)
unpacked_imgs = []
for im in bpy.data.images:
    if im.source == 'FILE' and im.packed_file is None:
        unpacked_imgs.append(im.name)
font_objs = [o.name for o in all_objs if o.type == 'FONT']

mesh_objs = [o for o in coll.objects if o.type == 'MESH']
light_objs = [o for o in coll.objects if o.type == 'LIGHT']
pts = [o.matrix_world @ Vector(c) for o in mesh_objs for c in o.bound_box]
bmin = [min(p[i] for p in pts) for i in range(3)]
bmax = [max(p[i] for p in pts) for i in range(3)]

# Check GIS FID 272 vertex coverage: measure distance from each of 36 GIS vertices to nearest brick/limestone wall vertex at z in [0, 8]
with open("audit/official_building_references.json") as f:
    refs = json.load(f)
hamp = [r for r in refs["buildings"] if r.get("code") == "HAMP"][0]
ring = hamp["rings_xy_m"][0]
if ring[0] == ring[-1]:
    ring = ring[:-1]

wall_xy = []
for o in mesh_objs:
    if any(k in o.name for k in ("Ext_brick", "Ext_limestone", "Ext_alum_bronze")):
        mw = o.matrix_world
        for v in o.data.vertices:
            wp = mw @ v.co
            if -0.1 <= wp.z <= 8.5:
                wall_xy.append((wp.x, wp.y))

gis_errs = []
for i, (gx, gy) in enumerate(ring):
    dmin = min(math.hypot(gx - wx, gy - wy) for (wx, wy) in wall_xy)
    gis_errs.append((i, dmin))
max_gis_err = max(e for _, e in gis_errs)
mean_gis_err = sum(e for _, e in gis_errs) / len(gis_errs)

# Coplanar same-facing overlap check across different materials (samples faces of exterior & interior meshes)
# Group planar faces by rounded (normal_quantized, plane_d_mm) and check 2D bbox overlap between different materials
face_planes = {}
for o in mesh_objs:
    mat_name = o.data.materials[0].name if o.data.materials else "NONE"
    mw = o.matrix_world
    verts = [mw @ v.co for v in o.data.vertices]
    for p in o.data.polygons:
        if p.area < 0.02:
            continue
        n = p.normal.normalized()
        v0 = verts[p.vertices[0]]
        d = n.dot(v0)
        key = (round(n.x, 2), round(n.y, 2), round(n.z, 2), round(d * 200))  # 5mm bins!
        # Store projected 3D AABB
        fpts = [verts[idx] for idx in p.vertices]
        fb = (
            min(q.x for q in fpts), max(q.x for q in fpts),
            min(q.y for q in fpts), max(q.y for q in fpts),
            min(q.z for q in fpts), max(q.z for q in fpts),
            mat_name, o.name
        )
        face_planes.setdefault(key, []).append(fb)

coplanar_hits = []
for key, flist in face_planes.items():
    if len(flist) < 2 or len(flist) > 120:
        continue
    for i in range(len(flist)):
        a = flist[i]
        for j in range(i + 1, len(flist)):
            b = flist[j]
            if a[6] == b[6]:
                continue
            ox = min(a[1], b[1]) - max(a[0], b[0])
            oy = min(a[3], b[3]) - max(a[2], b[2])
            oz = min(a[5], b[5]) - max(a[4], b[4])
            # Count dimensions with meaningful overlap (> 3 cm)
            ov_dims = sum(1 for v in (ox, oy, oz) if v > 0.03)
            if ov_dims >= 2 and ox > -0.01 and oy > -0.01 and oz > -0.01:
                coplanar_hits.append((a[7], a[6], b[7], b[6], key))

report = {
    "asset_path": BLEND_PATH,
    "sha256": sha,
    "collection": COLL_NAME,
    "collections_in_file": all_colls,
    "mesh_objects": len(mesh_objs),
    "native_lights": len(light_objs),
    "leaked_objects": leaked_objs,
    "leaked_cameras": leaked_cams,
    "unpacked_images": unpacked_imgs,
    "font_objects": font_objs,
    "portable": (len(unpacked_imgs) == 0 and len(font_objs) == 0 and len(leaked_objs) == 0 and len(leaked_cams) == 0),
    "bounds_min": [round(x, 3) for x in bmin],
    "bounds_max": [round(x, 3) for x in bmax],
    "size_m": [round(bmax[i] - bmin[i], 3) for i in range(3)],
    "gis_vertex_mean_err_m": round(mean_gis_err, 4),
    "gis_vertex_max_err_m": round(max_gis_err, 4),
    "gis_worst_vertices": [(i, round(e, 3)) for i, e in sorted(gis_errs, key=lambda x: -x[1])[:5]],
    "coplanar_diff_mat_hits": len(coplanar_hits),
    "coplanar_samples": coplanar_hits[:10],
}
print(json.dumps(report, indent=2))
