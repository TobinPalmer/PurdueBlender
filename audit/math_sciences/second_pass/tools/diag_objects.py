# Diagnostics for math_sciences: meshes below ground, meshes near the NW ground corner, hidden meshes (with bounds),
# excluded layer collections, emissive materials and the objects using them. Read-only (never saves).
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


def emis(mat):
    if mat is None or not mat.use_nodes or mat.node_tree is None:
        return None
    res = []
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            s, c = n.inputs.get("Emission Strength"), n.inputs.get("Emission Color")
            if s is None or c is None:
                continue
            col_ = None if c.is_linked else [round(v, 3) for v in tuple(c.default_value)[:3]]
            st = "linked" if s.is_linked else round(s.default_value, 4)
            if s.is_linked or c.is_linked or (st != 0 and max(col_) > 0):
                res.append(["principled", st, col_ if col_ else "linked"])
        elif n.type == "EMISSION":
            s, c = n.inputs.get("Strength"), n.inputs.get("Color")
            res.append(["emission", "linked" if s.is_linked else round(s.default_value, 4),
                        "linked" if c.is_linked else [round(v, 3) for v in tuple(c.default_value)[:3]]])
    return res or None


res = {"below": [], "nw_corner": [], "hidden": [], "hidden_bounds": {}, "excluded_collections": [],
       "child_collections": [], "emissive": {}}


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
        res["hidden_bounds"][o.name] = [[round(v, 2) for v in mn], [round(v, 2) for v in mx]]
    for s in o.material_slots:
        e = emis(s.material)
        if not e:
            continue
        d = res["emissive"].setdefault(s.material.name, {"nodes": e, "objects": 0, "visible_objects": 0, "names": [],
                                                         "min": [1e9] * 3, "max": [-1e9] * 3})
        d["objects"] += 1
        if not o.hide_render:
            d["visible_objects"] += 1
            d["min"] = [round(min(a, b), 2) for a, b in zip(d["min"], mn)]
            d["max"] = [round(max(a, b), 2) for a, b in zip(d["max"], mx)]
        if len(d["names"]) < 8:
            d["names"].append(o.name)
# light objects (any collection) and light-like meshes in the asset (fixtures that can blow out behind glazing)
res["lights"], res["lightlike"] = [], []
anames = {o.name for o in col.all_objects}
for o in bpy.data.objects:
    if o.type != "LIGHT":
        continue
    L = o.data
    res["lights"].append({"name": o.name, "light_type": L.type, "energy": round(L.energy, 3),
                          "color": [round(c, 3) for c in L.color], "loc": [round(v, 2) for v in o.matrix_world.translation],
                          "size": round(getattr(L, "size", 0.0) or getattr(L, "shadow_soft_size", 0.0), 3),
                          "hide_render": o.hide_render, "hide_viewport": o.hide_viewport,
                          "visible_camera": getattr(o, "visible_camera", None), "in_asset": o.name in anames,
                          "collections": [c.name for c in o.users_collection]})
import re as _re
for o in col.all_objects:
    if o.type == "MESH" and _re.search(r"(?i)light|lamp|fixture|luminaire|downlight|led_|troffer", o.name):
        mn, mx = bb(o)
        res["lightlike"].append({"name": o.name, "min": [round(v, 2) for v in mn], "max": [round(v, 2) for v in mx],
                                 "materials": [s.material.name if s.material else None for s in o.material_slots][:3],
                                 "hide_render": o.hide_render})
w = bpy.data.scenes["Building_math_sciences"].world
res["world"] = None if w is None else {"name": w.name, "use_nodes": w.use_nodes}
json.dump(res, open(out, "w"), indent=1)
print("DIAG_OK", len(res["below"]), len(res["nw_corner"]), len(res["hidden"]), len(res["emissive"]))
