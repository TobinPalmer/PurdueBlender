"""Dump every object in Asset_math_sciences with parent, collections, visibility, world bounds,
materials, vertex/face counts and custom properties.

run_blender.py --building math_sciences -- <asset.blend> --python dump_objects.py -- <out.json>
"""
import json
import sys

import bpy
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1:][0]
coll = bpy.data.collections["Asset_math_sciences"]
rows = []
for o in coll.all_objects:
    r = {
        "name": o.name, "type": o.type,
        "parent": o.parent.name if o.parent else None,
        "collections": [c.name for c in o.users_collection],
        "hide_render": o.hide_render, "hide_viewport": o.hide_viewport,
        "hide_get": o.hide_get() if hasattr(o, "hide_get") else None,
        "loc": [round(v, 3) for v in o.matrix_world.translation],
        "is_identity": o.matrix_world == o.matrix_world.Identity(4),
    }
    if o.type == "MESH":
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        r["bounds"] = [[round(min(p[i] for p in pts), 3), round(max(p[i] for p in pts), 3)] for i in range(3)]
        r["verts"] = len(o.data.vertices)
        r["faces"] = len(o.data.polygons)
        r["mesh"] = o.data.name
        r["mesh_users"] = o.data.users
        r["materials"] = [m.name if m else None for m in o.data.materials]
        r["modifiers"] = [m.type for m in o.modifiers]
    elif o.type == "LIGHT":
        r["light"] = {"type": o.data.type, "energy": o.data.energy}
    elif o.type == "FONT":
        r["text"] = o.data.body
    props = {k: (o[k] if isinstance(o[k], (int, float, str)) else str(o[k])) for k in o.keys() if not k.startswith("_")}
    if props:
        r["props"] = props
    rows.append(r)
scn = bpy.context.scene
meta = {
    "scenes": [s.name for s in bpy.data.scenes],
    "render_filepath": scn.render.filepath,
    "engine": scn.render.engine,
    "world": scn.world.name if scn.world else None,
    "cameras": [o.name for o in bpy.data.objects if o.type == "CAMERA"],
    "objects_total_in_file": len(bpy.data.objects),
    "objects_not_in_asset": [o.name for o in bpy.data.objects if o.name not in coll.all_objects],
    "images": [(i.name, i.source, i.filepath, i.packed_file is not None) for i in bpy.data.images],
    "texts": [t.name for t in bpy.data.texts],
    "collections": {c.name: [ch.name for ch in c.children] for c in bpy.data.collections},
    "scene_collection_children": [c.name for c in scn.collection.children],
}
json.dump({"meta": meta, "objects": rows}, open(out, "w"), indent=1)
print("dumped", len(rows))
