"""Deep inspection of the Lawson Hall asset (read-only; never saves).

run_blender.py --building lawson_hall -- <asset.blend> --python deep_inspect.py -- <out.json>
"""
import bpy, json, sys, re
from collections import Counter, defaultdict
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1:][0]
res = {}
res["scenes"] = []
for s in bpy.data.scenes:
    res["scenes"].append({
        "name": s.name, "render_filepath": s.render.filepath, "camera": s.camera.name if s.camera else None,
        "engine": s.render.engine, "collection_children": [c.name for c in s.collection.children],
        "objects_direct": len(s.collection.objects), "world": s.world.name if s.world else None,
    })
res["collections"] = {c.name: {"objects": len(c.objects), "children": [x.name for x in c.children]} for c in bpy.data.collections}
res["images"] = [{"name": i.name, "filepath": i.filepath, "source": i.source, "packed": i.packed_file is not None, "users": i.users} for i in bpy.data.images]
res["libraries"] = [l.filepath for l in bpy.data.libraries]
res["texts"] = [t.name for t in bpy.data.texts]
res["cameras"] = [c.name for c in bpy.data.cameras]
res["lights"] = [l.name for l in bpy.data.lights]
res["worlds"] = [w.name for w in bpy.data.worlds]
coll = bpy.data.collections.get("Asset_lawson_hall")
objs = list(coll.all_objects)
roots = [o for o in objs if o.parent is None]
res["roots"] = [{"name": o.name, "type": o.type, "matrix_identity": o.matrix_world == o.matrix_world.Identity(4), "children": len(o.children)} for o in roots]
# object table
rows = []
for o in objs:
    d = {"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
         "colls": [c.name for c in o.users_collection], "hide_render": o.hide_render, "hide_viewport": o.hide_viewport}
    if o.type == "MESH":
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        d["bmin"] = [round(min(p[i] for p in bb), 2) for i in range(3)]
        d["bmax"] = [round(max(p[i] for p in bb), 2) for i in range(3)]
        d["verts"] = len(o.data.vertices); d["faces"] = len(o.data.polygons)
        d["mesh"] = o.data.name
        d["mats"] = [m.name if m else None for m in o.data.materials]
        d["mods"] = [m.type for m in o.modifiers]
    rows.append(d)
res["objects"] = rows
pref = Counter(re.sub(r"[._]\d+$", "", re.sub(r"(_\d+)+$", "", o.name)) for o in objs)
res["prefixes"] = dict(pref.most_common())
# materials
mats = {}
for m in bpy.data.materials:
    info = {"users": m.users}
    if m.use_nodes and m.node_tree:
        p = m.node_tree.nodes.get("Principled BSDF")
        if p:
            try:
                info["base"] = [round(x, 3) for x in p.inputs["Base Color"].default_value]
                info["rough"] = round(p.inputs["Roughness"].default_value, 3)
                info["metal"] = round(p.inputs["Metallic"].default_value, 3)
                info["transmission"] = round(p.inputs["Transmission Weight"].default_value, 3)
                info["alpha"] = round(p.inputs["Alpha"].default_value, 3)
                info["emission_strength"] = round(p.inputs["Emission Strength"].default_value, 3)
            except Exception as e:
                info["err"] = str(e)
        info["nodes"] = sorted(Counter(n.type for n in m.node_tree.nodes).items())
    mats[m.name] = info
res["materials"] = mats
res["custom_props_root"] = {}
for o in roots:
    res["custom_props_root"][o.name] = {k: str(o[k])[:200] for k in o.keys()}
res["scene_custom_props"] = {s.name: {k: str(s[k])[:300] for k in s.keys()} for s in bpy.data.scenes}
res["coll_custom_props"] = {k: str(coll[k])[:300] for k in coll.keys()}
json.dump(res, open(out, "w"), indent=1)
print("objects", len(objs), "roots", [r["name"] for r in res["roots"]])
print("scenes", res["scenes"])
print("images", res["images"])
