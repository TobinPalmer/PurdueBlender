"""Reviewer inspection for knoy_hall r01 (express lane; no rendering; never saves any .blend).

Blender is started by run_blender.py with the cache COPY as the file argument, so step 1
is a genuine fresh open.  Same steps 1-3 as review_driver.py (the render job repeats them):
  1. fresh_open_check.py (unchanged batch tool) on the startup-opened copy;
  2. inventory: objects, materials, bounds, custom-property tags, images, libraries;
  3. through-glazing ray casts at every scheduled opening of geometry_dump.json
     (build_knoy_hall_geometry.py --dump): for each sample, the FIRST hit (is it glass, i.e.
     does the opening exist in the asset?) and the first non-glass hit behind the glass.
args after '--': <out_dir> <geometry_dump.json>
"""
import json
import os
import runpy
import sys
from collections import Counter

import bpy
from mathutils import Vector

ARGV = sys.argv[sys.argv.index("--") + 1:]
OUT, GEOM = ARGV[0], ARGV[1]
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
BLEND = bpy.data.filepath
os.makedirs(OUT, exist_ok=True)
SAVED = list(sys.argv)

# ---------------------------------------------------------------- 1. fresh open
sys.argv = [SAVED[0], "--", "Asset_knoy_hall", "Building_knoy_hall", "AssetRoot_knoy_hall",
            os.path.join(OUT, "fresh_open_review.json"), "KNOY_Footprint_Reference_Wire"]
runpy.run_path(os.path.join(REPO, "audit", "second_pass_rossen_next30", "tools", "fresh_open_check.py"),
               run_name="__main__")
sys.argv = SAVED

# ---------------------------------------------------------------- 2. inventory
dg = bpy.context.evaluated_depsgraph_get()
col = bpy.data.collections.get("Asset_knoy_hall")
objs = list(col.all_objects) if col else []
inv = {"blend": BLEND, "scenes": [s.name for s in bpy.data.scenes],
       "collections": {c.name: len(c.all_objects) for c in bpy.data.collections},
       "objects": [], "materials": {}}
for o in objs:
    rec = {"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
           "hide_render": o.hide_render, "data": o.data.name if o.data else None}
    if o.type in {"MESH", "CURVE", "FONT"}:
        oe = o.evaluated_get(dg)
        cs = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
        rec["bmin"] = [round(min(c[i] for c in cs), 3) for i in range(3)]
        rec["bmax"] = [round(max(c[i] for c in cs), 3) for i in range(3)]
        rec["mats"] = [m.name for m in o.data.materials if m] if hasattr(o.data, "materials") else []
        if o.type == "MESH":
            rec["verts"] = len(o.data.vertices)
            rec["polys"] = len(o.data.polygons)
            rec["modifiers"] = [m.type for m in o.modifiers]
    props = {}
    for k in o.keys():
        if k.startswith("_"):
            continue
        v = o[k]
        props[k] = v if isinstance(v, (int, float)) else str(v)[:160]
    if props:
        rec["props"] = props
    inv["objects"].append(rec)
for m in bpy.data.materials:
    r = {"users": m.users}
    if m.use_nodes and m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                def gv(name):
                    s = n.inputs.get(name)
                    if s is None or not hasattr(s, "default_value"):
                        return None
                    v = s.default_value
                    try:
                        return [round(x, 3) for x in v]
                    except TypeError:
                        return round(float(v), 3)
                r.update({"base": gv("Base Color"), "rough": gv("Roughness"), "metal": gv("Metallic"),
                          "transmission": gv("Transmission Weight") if n.inputs.get("Transmission Weight")
                          else gv("Transmission"), "alpha": gv("Alpha"),
                          "emit_strength": gv("Emission Strength"),
                          "base_linked": bool(n.inputs["Base Color"].is_linked)})
                break
        r["node_types"] = sorted(Counter(n.type for n in m.node_tree.nodes).keys())
    inv["materials"][m.name] = r
inv["images"] = [{"name": i.name, "source": i.source, "filepath": i.filepath, "packed": bool(i.packed_file)}
                 for i in bpy.data.images]
inv["libraries"] = [l.filepath for l in bpy.data.libraries]
with open(os.path.join(OUT, "inventory_review.json"), "w", encoding="utf-8") as f:
    json.dump(inv, f, indent=0)
print("inventory:", len(inv["objects"]), "objects,", len(inv["materials"]), "materials")


# ---------------------------------------------------------------- 3. through-glazing ray casts
def mat_name(obj, index):
    try:
        me = obj.evaluated_get(dg).data
        poly = me.polygons[index]
        m = me.materials[poly.material_index] if me.materials else None
    except Exception:
        m = None
    return m.name if m else ""


def is_glass(obj, index):
    names = (obj.name + " " + mat_name(obj, index)).lower()
    return "glass" in names or "glaz" in names


rc = {"note": "for each scheduled opening, rays cast inward along the face normal from 1 m outside the "
              "outer wall line at mid-height of the opening (u fractions 0.1/0.3/0.5/0.7/0.9). 'first' = "
              "first hit of any kind (object, material, depth behind the outer wall line, glass?) - shows "
              "whether the opening exists in the asset; 'behind' = first non-glass hit deeper than 0.45 m.",
      "openings": []}
try:
    G = json.load(open(GEOM, encoding="utf-8"))
    PTS = G["points"]
    sc = bpy.context.scene
    for op in G["openings"]:
        a, b = G["faces"][op["face"]]["line"]
        A = Vector((PTS[a][0], PTS[a][1], 0.0))
        B = Vector((PTS[b][0], PTS[b][1], 0.0))
        t = (B - A).normalized()
        n_out = Vector((-t.y, t.x, 0.0))
        samples = []
        for fr in (0.1, 0.3, 0.5, 0.7, 0.9):
            u = op["u0"] + fr * (op["u1"] - op["u0"])
            z = op["z0"] + 0.5 * (op["z1"] - op["z0"])
            p = A + t * u + n_out * 1.0
            p.z = z
            d = -n_out
            origin = p.copy()
            travelled = 0.0
            first = None
            behind = None
            for _ in range(14):
                ok, loc, nor, idx, ob, mw = sc.ray_cast(dg, origin, d, distance=200.0)
                if not ok:
                    behind = {"hit": None}
                    break
                travelled += (loc - origin).length
                depth = travelled - 1.0
                g = is_glass(ob, idx)
                if first is None:
                    first = {"obj": ob.name, "mat": mat_name(ob, idx), "depth": round(depth, 3), "glass": g}
                if g or depth < 0.45:
                    origin = loc + d * 0.002
                    travelled += 0.002
                    continue
                behind = {"hit": ob.name, "mat": mat_name(ob, idx), "depth": round(depth, 2)}
                break
            samples.append({"u": round(u, 3), "first": first, "behind": behind or {"hit": "max_iter"}})
        rc["openings"].append({"face": op["face"], "k": op["k"], "kind": op["kind"], "n": op["n"],
                               "u0": op["u0"], "u1": op["u1"], "z0": op["z0"], "z1": op["z1"],
                               "samples": samples})
except Exception as e:  # pragma: no cover
    rc["error"] = repr(e)
with open(os.path.join(OUT, "raycast_glazing_inspect.json"), "w", encoding="utf-8") as f:
    json.dump(rc, f, indent=0)
print("raycast openings:", len(rc["openings"]), rc.get("error", ""))
print("INSPECT_REVIEW DONE")
