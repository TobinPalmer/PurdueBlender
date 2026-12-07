"""Express-lane API probe for the PGSC second-pass builder (read-only: saves nothing).

  run_blender.py --building <id> -- --python pgsc_api_probe.py -- <ABS builder.py> <ABS out.json>

Loads the builder's functions with runpy under a non-main name (so it neither builds nor saves),
then calls each distinct bpy API path of the builder once, in memory: scene setup (factory reset),
all materials (Principled inputs; brick, noise, ramp, mix and bump nodes), one mesh through MB/emit
(UVs, material indices, validate), one text object (font curve -> mesh), one first-pass cube
(bevel + weighted-normal modifiers), parenting and bounds.  Writes a JSON report.
"""
import bpy
import json
import runpy
import sys
import traceback
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
builder, out = a[0], a[1]
rep = {"builder": builder, "blender": bpy.app.version_string, "steps": {}}
ctx = {}


def step(name, fn):
    try:
        rep["steps"][name] = {"ok": True, "info": fn()}
    except Exception:
        rep["steps"][name] = {"ok": False, "error": traceback.format_exc()}


def load():
    ctx["g"] = runpy.run_path(builder, run_name="pgsc_api_probe")
    return sorted(k for k in ctx["g"] if k.startswith("build_"))


def scene():
    g = ctx["g"]
    sc = g["setup_scene"]("probe", (0.0, 0.0))
    coll = bpy.data.collections.new(g["COLLECTION_NAME"])
    sc.collection.children.link(coll)
    ctx["coll"] = coll
    return {"scene": sc.name, "view_transform": sc.view_settings.view_transform}


def materials():
    M = ctx["g"]["make_materials"]()
    ctx["M"] = M
    mixes = []
    for n in M["brick"].node_tree.nodes:
        if n.type == "MIX":
            mixes.append({"data_type": n.data_type, "blend": n.blend_type,
                          "linked_inputs": [s.identifier for s in n.inputs if s.is_linked],
                          "linked_outputs": [s.identifier for s in n.outputs if s.is_linked]})
    p = M["brick"].node_tree.nodes
    bc = next(n for n in p if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    return {"count": len(M), "brick_mix_nodes": mixes, "brick_base_color_linked": bc.is_linked}


def mesh():
    g, M = ctx["g"], ctx["M"]
    mb = g["MB"]()
    mb.box(0.0, 1.0, 0.0, 1.0, 0.0, 1.0, M["brick"], zref=g["BRICK_ZREF"])
    mb.box(0.0, 1.0, 0.0, 0.2, 1.0, 1.2, [M["soldier"], M["header"], None, M["coping"]], skip_bot=True)
    ob = g["emit"]("PGSC probe mesh", mb, ctx["coll"], "probe", "probe")
    return {"verts": len(ob.data.vertices), "faces": len(ob.data.polygons),
            "uv_layers": len(ob.data.uv_layers), "materials": len(ob.data.materials)}


def text():
    g, M = ctx["g"], ctx["M"]
    ob = g["text_obj"]("PGSC probe text", "PURDUE GRADUATE", ctx["coll"], M["letters"], Vector((0, 0, 1)),
                       g["EU"], -g["EN"], 0.2, length=1.5, depth=0.025, standoff=0.02)
    xs = [v.co for v in ob.data.vertices]
    return {"verts": len(xs), "faces": len(ob.data.polygons),
            "zmin": min(c.z for c in xs), "zmax": max(c.z for c in xs), "scale": list(ob["pgsc_text_scale_xy"])}


def cube():
    g, M = ctx["g"], ctx["M"]
    ob = g["cube"]("PGSC probe cube", (3.0, 0.0, 0.5), (1.0, 2.0, 1.0), M["i_furn"], ctx["coll"], 0.0, 0.025)
    return {"dims": list(ob.dimensions), "modifiers": [m.type for m in ob.modifiers],
            "collections": [c.name for c in ob.users_collection]}


def parent():
    g, coll = ctx["g"], ctx["coll"]
    root = bpy.data.objects.new(g["ROOT_NAME"], None)
    coll.objects.link(root)
    for ob in coll.all_objects:
        if ob is not root:
            ob.parent = root
    bpy.context.view_layer.update()
    geo = [o for o in coll.all_objects if o.type == "MESH"]
    cs = [o.matrix_world @ Vector(c) for o in geo for c in o.bound_box]
    return {"objects": len(coll.all_objects), "bmin": [min(c[i] for c in cs) for i in range(3)],
            "bmax": [max(c[i] for c in cs) for i in range(3)]}


for nm, fn in (("load", load), ("scene", scene), ("materials", materials), ("mesh", mesh),
               ("text", text), ("cube", cube), ("parent", parent)):
    step(nm, fn)
    if not rep["steps"][nm]["ok"] and nm in ("load", "scene", "materials"):
        break
rep["ok"] = all(s["ok"] for s in rep["steps"].values()) and len(rep["steps"]) == 7
with open(out, "w", encoding="utf-8") as f:
    json.dump(rep, f, indent=1, default=str)
print(json.dumps(rep, indent=1, default=str))
print("PGSC_PROBE_OK" if rep["ok"] else "PGSC_PROBE_FAIL")
