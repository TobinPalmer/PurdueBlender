"""List base-asset objects at the plan extremes, footprint-like objects, the R205 vignette and the collection tree.

blender -b <base.blend> --python inspect_base_extents.py -- <out.json>
"""
import json
import re
import sys

import bpy
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
coll = bpy.data.collections["Asset_potter_engineering"]
res = {"children": [c.name for c in coll.children_recursive], "extreme": [], "footprint_like": [], "vignette": [],
       "root": None, "scenes": {s.name: [c.name for c in s.collection.children] for s in bpy.data.scenes}}
root = bpy.data.objects.get("AssetRoot_potter_engineering")
if root:
    res["root"] = {"type": root.type, "props": {k: str(root[k]) for k in root.keys()}, "parent": root.parent.name if root.parent else None,
                   "users_collection": [c.name for c in root.users_collection]}
pat = re.compile(r"^(POTR_Historic2016_Lab205_|POTR_R205_)")
for o in coll.all_objects:
    if o.type not in {"MESH", "CURVE", "FONT"}:
        continue
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    mn = [min(p[i] for p in pts) for i in range(3)]
    mx = [max(p[i] for p in pts) for i in range(3)]
    rec = {"name": o.name, "min": [round(v, 3) for v in mn], "max": [round(v, 3) for v in mx]}
    if mn[0] < 0.4 or mn[1] < -7.55 or mx[0] > 58.35 or mx[1] > 59.3 or mx[2] > 15.0:
        res["extreme"].append(rec)
    if re.search(r"foot|gis|outline|site|ground|terrace|plaza|ramp|step", o.name, re.I):
        res["footprint_like"].append(rec)
    if pat.match(o.name):
        rec["parent"] = o.parent.name if o.parent else None
        rec["materials"] = [m.name for m in o.data.materials if m] if hasattr(o.data, "materials") else []
        res["vignette"].append(rec)
res["n_vignette"] = len(res["vignette"])
open(out, "w").write(json.dumps(res, indent=1))
print("WROTE", out, len(res["extreme"]), len(res["footprint_like"]), res["n_vignette"])
