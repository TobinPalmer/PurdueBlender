"""Blender: export world-space polygons of a collection for the coplanar-overlap QA check.

usage: run_blender.py --building potter_engineering -- <asset.blend> --python coplanar_export.py -- <out.json> [collection]
Cycles skips only the primitive just hit when it spawns shadow/bounce rays, so two exactly coplanar,
overlapping faces that face the same way shadow each other and render as black patches. This dumps the
faces; coplanar_analyze.py (plain Python + shapely) finds the overlaps. Never saves anything.
"""
import json
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
out = argv[0]
cname = argv[1] if len(argv) > 1 else "Asset_potter_engineering"
coll = bpy.data.collections[cname]
objs, faces = [], []
for ob in coll.all_objects:
    if ob.type != "MESH" or ob.hide_render:
        continue
    oi = len(objs)
    objs.append({"name": ob.name, "mats": [(s.material.name if s.material else "") for s in ob.material_slots]})
    mw = ob.matrix_world
    nm = mw.to_3x3().inverted_safe().transposed()
    vs = [mw @ v.co for v in ob.data.vertices]
    for p in ob.data.polygons:
        n = nm @ p.normal
        if n.length < 1e-9:
            continue
        n.normalize()
        pts = [vs[i] for i in p.vertices]
        c = sum(pts, Vector()) / len(pts)
        faces.append([oi, p.material_index, round(n.x, 5), round(n.y, 5), round(n.z, 5), round(n.dot(c), 5),
                      [[round(q.x, 4), round(q.y, 4), round(q.z, 4)] for q in pts]])
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
with open(out, "w") as fh:
    json.dump({"collection": cname, "objects": objs, "faces": faces}, fh)
print(f"coplanar_export: {len(objs)} objects, {len(faces)} faces -> {out}")
