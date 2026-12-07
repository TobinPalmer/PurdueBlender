# Diagnostics for math_sciences: meshes below ground, meshes near the NW ground corner, hidden meshes,
# excluded layer collections. Read-only (never saves).
# Usage (via run_blender.py): -- <blend> --python diag_objects.py -- <ABS out json>
import bpy, sys, json
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[-1]
col = bpy.data.collections["Asset_math_sciences"]
dg = bpy.context.evaluated_depsgraph_get()


def bb(o):
    oe = o.evaluated_get(dg)
    ws = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
    return [min(w[i] for w in ws) for i in range(3)], [max(w[i] for w in ws) for i in range(3)]


def info(o):
    mn, mx = bb(o)
    return {"name": o.name, "type": o.type, "min": [round(v, 3) for v in mn], "max": [round(v, 3) for v in mx],
            "hide_render": o.hide_render, "hide_viewport": o.hide_viewport,
            "collections": [c.name for c in o.users_collection], "parent": o.parent.name if o.parent else None,
            "materials": [s.material.name if s.material else None for s in o.material_slots]}


res = {"below": [], "nw_corner": [], "hidden": [], "excluded_collections": [], "child_collections": []}


def walk(lc, depth=0):
    if lc.exclude:
        res["excluded_collections"].append(lc.name)
    for c in lc.children:
        walk(c, depth + 1)


for sc in bpy.data.scenes:
    for vl in sc.view_layers:
        walk(vl.layer_collection)
res["child_collections"] = [c.name + " (%d objs)" % len(c.all_objects) for c in col.children_recursive]
for o in col.all_objects:
    if o.type not in {"MESH", "CURVE", "FONT"}:
        continue
    mn, mx = bb(o)
    if mn[2] < -0.05:
        res["below"].append(info(o))
    if mx[0] > -7.5 and mn[0] < -4.0 and mx[1] > 8.5 and mn[1] < 14.0 and mn[2] < 3.5:
        res["nw_corner"].append(info(o))
    if o.hide_render:
        res["hidden"].append(o.name)
json.dump(res, open(out, "w"), indent=1)
print("DIAG_OK", len(res["below"]), len(res["nw_corner"]), len(res["hidden"]))
