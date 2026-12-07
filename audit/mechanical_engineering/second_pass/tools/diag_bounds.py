"""List objects of Asset_mechanical_engineering that stick out of the expected bounds (z < 0, manifest x/y, tall).

blender -b <asset> --python diag_bounds.py -- <ABSOLUTE out.json>
"""
import json
import sys

import bpy
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1]
O = Vector((-33.664155767518345, 13.689118456048618))
U = Vector((0.7733475922121757, 0.6339822565495271))
V = Vector((0.6339822565495271, -0.7733475922121757))
LIM = {"xmin": -54.35, "xmax": 62.85, "ymin": -34.08, "ymax": 58.05, "zmin": -0.005, "zmax": 19.0}
coll = bpy.data.collections["Asset_mechanical_engineering"]
res = {"objects": []}
for ob in coll.all_objects:
    if ob.type != "MESH":
        continue
    vs = [ob.matrix_world @ v.co for v in ob.data.vertices]
    if not vs:
        continue
    bb = {"xmin": min(p.x for p in vs), "xmax": max(p.x for p in vs), "ymin": min(p.y for p in vs),
          "ymax": max(p.y for p in vs), "zmin": min(p.z for p in vs), "zmax": max(p.z for p in vs)}
    bad = {}
    for k, lim in LIM.items():
        if (k.endswith("min") and bb[k] < lim) or (k.endswith("max") and bb[k] > lim):
            sel = [p for p in vs if (p[("xyz".index(k[0]))] < lim if k.endswith("min") else
                                    p[("xyz".index(k[0]))] > lim)]
            c = sum((Vector((p.x, p.y)) for p in sel), Vector((0, 0))) / len(sel)
            d = c - O
            zs = sorted(set(round(p.z, 2) for p in sel))
            bad[k] = {"value": round(bb[k], 3), "n_verts": len(sel), "centroid_uv": [round(d.dot(U), 2),
                      round(d.dot(V), 2)], "z_values": zs[:8]}
    if bad:
        res["objects"].append({"name": ob.name, "hidden": ob.hide_render, "out": bad})
json.dump(res, open(OUT, "w"), indent=1)
counts = {}
for o in res["objects"]:
    for k in o["out"]:
        counts[k] = counts.get(k, 0) + 1
    if "zmin" in o["out"]:
        print("DIAG_ZMIN", o["name"], o["hidden"], o["out"]["zmin"]["value"], o["out"]["zmin"]["centroid_uv"])
print("DIAG_DONE", len(res["objects"]), counts)
