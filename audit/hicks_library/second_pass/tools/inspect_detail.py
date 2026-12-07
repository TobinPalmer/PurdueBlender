"""Detailed read-only inspection of the Hicks Library asset (never saves).

run_blender.py --building hicks_library -- <asset.blend> --python inspect_detail.py -- <out.json>
Dumps scenes, collections (tree), every object (type, parent, collection, world bbox,
materials, vertex/face counts, custom props), materials (node summary), images, libraries,
world, render settings.
"""
import bpy, sys, json, hashlib
from pathlib import Path
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]
path = Path(bpy.data.filepath)
res = {"asset": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
       "size": path.stat().st_size, "blender": bpy.app.version_string}
res["scenes"] = []
for s in bpy.data.scenes:
    res["scenes"].append({"name": s.name, "camera": s.camera.name if s.camera else None,
                          "engine": s.render.engine, "filepath": s.render.filepath,
                          "world": s.world.name if s.world else None,
                          "objects": len(s.objects)})


def ctree(c, depth=0):
    return {"name": c.name, "objects": len(c.objects), "all_objects": len(c.all_objects),
            "hide_render": c.hide_render, "children": [ctree(ch, depth + 1) for ch in c.children]}


res["scene_collection_trees"] = {s.name: ctree(s.collection) for s in bpy.data.scenes}
res["orphan_collections"] = [c.name for c in bpy.data.collections if c.users == 0]
objs = []
for o in bpy.data.objects:
    d = {"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
         "collections": [c.name for c in o.users_collection],
         "hide_render": o.hide_render, "hide_viewport": o.hide_viewport,
         "loc": [round(x, 4) for x in o.location], "rot": [round(x, 4) for x in o.rotation_euler],
         "scale": [round(x, 4) for x in o.scale]}
    if o.type in {"MESH", "CURVE", "FONT"}:
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        d["wbb"] = [[round(min(p[i] for p in pts), 3), round(max(p[i] for p in pts), 3)] for i in range(3)]
    if o.type == "MESH":
        d["data"] = o.data.name
        d["v"] = len(o.data.vertices)
        d["f"] = len(o.data.polygons)
        d["mats"] = [m.name if m else None for m in o.data.materials]
        d["mods"] = [(m.type, m.name) for m in o.modifiers]
    if o.type == "EMPTY":
        d["empty"] = o.empty_display_type
        if o.instance_collection:
            d["instance_collection"] = o.instance_collection.name
    if o.type == "LIGHT":
        d["light"] = [o.data.type, o.data.energy]
    props = {k: (o[k] if isinstance(o[k], (int, float, str)) else str(o[k])) for k in o.keys() if not k.startswith("_")}
    if props:
        d["props"] = props
    objs.append(d)
res["objects"] = objs
mats = []
for m in bpy.data.materials:
    md = {"name": m.name, "users": m.users, "diffuse": [round(x, 3) for x in m.diffuse_color]}
    if m.node_tree:
        md["nodes"] = sorted({n.bl_idname for n in m.node_tree.nodes})
        for n in m.node_tree.nodes:
            if n.bl_idname == "ShaderNodeBsdfPrincipled":
                bc = n.inputs["Base Color"]
                md["principled"] = {"base": [round(x, 3) for x in bc.default_value] if not bc.is_linked else "linked",
                                    "rough": round(n.inputs["Roughness"].default_value, 3),
                                    "metal": round(n.inputs["Metallic"].default_value, 3)}
                for nm in ("Transmission Weight", "Alpha"):
                    if nm in n.inputs:
                        md["principled"][nm] = round(n.inputs[nm].default_value, 3)
            if n.bl_idname == "ShaderNodeTexImage" and n.image:
                md.setdefault("images", []).append(n.image.name)
    mats.append(md)
res["materials"] = mats
res["images"] = [{"name": i.name, "filepath": i.filepath, "source": i.source, "packed": i.packed_file is not None,
                  "users": i.users} for i in bpy.data.images]
res["libraries"] = [l.filepath for l in bpy.data.libraries]
res["worlds"] = [w.name for w in bpy.data.worlds]
res["cameras"] = [c.name for c in bpy.data.cameras]
res["texts"] = [t.name for t in bpy.data.texts]
res["node_groups"] = [g.name for g in bpy.data.node_groups]
Path(out).write_text(json.dumps(res, indent=1))
print("objects", len(objs), "materials", len(mats), "images", len(res["images"]), "libs", res["libraries"])
