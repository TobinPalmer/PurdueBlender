"""Reviewer driver for knoy_hall r01 (independent review; never saves any .blend).

Blender is started by run_blender.py with the cache COPY as the file argument, so
step 1 is a genuine fresh open.  Steps:
  1. fresh_open_check.py (unchanged batch tool) on the startup-opened copy;
  2. inventory: objects, materials, level/slab/ceiling stats, custom-property tags;
  3. through-glazing ray casts at every scheduled opening (geometry_dump.json from
     build_knoy_hall_geometry.py --dump): first non-glass hit behind the glass plane;
  4. renders via render_knoy_extra.py (copied unchanged) for the requested groups.
args after '--': <out_dir> <viewfile> <geometry_dump.json> <groups or -> [views or -]

Queue note: the shared Blender queue was ~20 jobs deep, so the planned separate exterior
job was merged into this one.  If tools/render_order.txt exists, its comma-separated view
names are rendered first, in that order, and its optional second line lists extra groups
to add to the CLI groups (every view is still rendered once, from the same cache copy).
"""
import json
import math
import os
import runpy
import sys
from collections import Counter, defaultdict

import bpy
from mathutils import Vector

ARGV = sys.argv[sys.argv.index("--") + 1:]
OUT, VIEWFILE, GEOM = ARGV[0], ARGV[1], ARGV[2]
GROUPS = ARGV[3] if len(ARGV) > 3 and ARGV[3] != "-" else ""
VIEWS = ARGV[4] if len(ARGV) > 4 and ARGV[4] != "-" else ""
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
BLEND = bpy.data.filepath
os.makedirs(OUT, exist_ok=True)
SAVED = list(sys.argv)

# ---------------------------------------------------------------- 0. single-run lock
# A backup ticket (a second run_blender call with a longer --wait, queued behind this one in
# case the first ticket's 4 h slot wait expires) runs this same script; whichever Blender
# starts first creates the lock in the cache folder, the other exits at once without work.
_LOCK = os.path.join(os.path.dirname(os.path.abspath(GEOM)), "render_lock.json")
try:
    _fd = os.open(_LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
except FileExistsError:
    print("REVIEW_DRIVER: lock %s exists (another run already started); exiting without work" % _LOCK)
    sys.exit(0)
with os.fdopen(_fd, "w", encoding="utf-8") as _f:
    json.dump({"pid": os.getpid(), "argv": SAVED}, _f)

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
def is_glass(obj, index):
    try:
        me = obj.evaluated_get(dg).data
        poly = me.polygons[index]
        m = me.materials[poly.material_index] if me.materials else None
    except Exception:
        m = None
    names = (obj.name + " " + (m.name if m else "")).lower()
    return "glass" in names or "glaz" in names


rc = {"note": "for each scheduled opening, rays cast inward along the face normal from 1 m outside the "
              "outer wall line at mid-height of the opening; glass hits are skipped; reported: first "
              "non-glass hit (object, distance behind the outer wall line).", "openings": []}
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
        hits = []
        for fr in (0.1, 0.3, 0.5, 0.7, 0.9):
            u = op["u0"] + fr * (op["u1"] - op["u0"])
            z = op["z0"] + 0.5 * (op["z1"] - op["z0"])
            p = A + t * u + n_out * 1.0
            p.z = z
            d = -n_out
            origin = p.copy()
            travelled = 0.0
            rec = None
            for _ in range(12):
                ok, loc, nor, idx, ob, mw = sc.ray_cast(dg, origin, d, distance=200.0)
                if not ok:
                    rec = {"hit": None}
                    break
                travelled += (loc - origin).length
                depth = travelled - 1.0
                if is_glass(ob, idx) or depth < 0.45:
                    origin = loc + d * 0.002
                    travelled += 0.002
                    continue
                rec = {"hit": ob.name, "depth": round(depth, 2)}
                break
            hits.append(rec or {"hit": "max_iter"})
        rc["openings"].append({"face": op["face"], "k": op["k"], "kind": op["kind"], "n": op["n"],
                               "u0": op["u0"], "u1": op["u1"], "z0": op["z0"], "z1": op["z1"], "hits": hits})
except Exception as e:  # pragma: no cover
    rc["error"] = repr(e)
with open(os.path.join(OUT, "raycast_glazing_review.json"), "w", encoding="utf-8") as f:
    json.dump(rc, f, indent=0)
print("raycast openings:", len(rc["openings"]), rc.get("error", ""))

# ---------------------------------------------------------------- 4. renders
_order = os.path.join(HERE, "render_order.txt")
if os.path.exists(_order):
    _lines = [ln.strip() for ln in open(_order, encoding="utf-8").read().splitlines() if ln.strip()]
    if _lines:
        VIEWS = ",".join([v for v in _lines[0].split(",") if v] + [v for v in VIEWS.split(",") if v])
    if len(_lines) > 1:
        GROUPS = ",".join([g for g in GROUPS.split(",") if g] + [g for g in _lines[1].split(",") if g])
    print("render_order.txt: %d priority views; groups %s" % (len(VIEWS.split(",")), GROUPS))
if GROUPS or VIEWS:
    sys.argv = [SAVED[0], "--", BLEND, os.path.join(OUT, "renders"), "--viewfile", VIEWFILE]
    if GROUPS:
        sys.argv += ["--groups", GROUPS]
    if VIEWS:
        sys.argv += ["--views", VIEWS]
    runpy.run_path(os.path.join(HERE, "render_knoy_extra.py"), run_name="__main__")
    sys.argv = SAVED
print("REVIEW_DRIVER DONE")
