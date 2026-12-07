"""List the objects of a building library with type, collection, bounds and material names (read-only).

blender -b <asset> --python list_objects.py -- <ABSOLUTE out.json> [name_prefix ...]
"""
import json
import sys

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
OUT, PRE = a[0], tuple(a[1:])
coll = bpy.data.collections["Asset_mechanical_engineering"]
rows = []
for ob in coll.all_objects:
    if PRE and not ob.name.startswith(PRE):
        continue
    r = {"name": ob.name, "type": ob.type, "collections": [c.name for c in ob.users_collection],
         "hide_render": ob.hide_render}
    if ob.type == "MESH":
        vs = [ob.matrix_world @ v.co for v in ob.data.vertices]
        if vs:
            r["bounds"] = [[round(min(p[i] for p in vs), 2), round(max(p[i] for p in vs), 2)] for i in range(3)]
        r["verts"] = len(vs)
        r["faces"] = len(ob.data.polygons)
        r["materials"] = [m.name for m in ob.data.materials if m]
    rows.append(r)
json.dump(rows, open(OUT, "w"), indent=1)
for r in rows:
    print("OBJ", r["name"], r["type"], r.get("bounds"), r.get("faces"), r.get("materials"))
print("LIST_DONE", len(rows))
