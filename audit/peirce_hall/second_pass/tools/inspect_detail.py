"""Detailed inspection of a Peirce Hall asset (read-only; never saves).

blender -b <asset.blend> --python inspect_detail.py -- <collection> <out.json>
"""
import json
import re
import sys
from collections import Counter, defaultdict

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
coll = bpy.data.collections[a[0]]
out = a[1]


def bbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [[round(min(p[i] for p in pts), 3), round(max(p[i] for p in pts), 3)] for i in range(3)]


def tree(c, depth=0):
    rows = [("  " * depth) + f"{c.name} objs={len(c.objects)} all={len(c.all_objects)}"]
    for ch in c.children:
        rows += tree(ch, depth + 1)
    return rows


objs = []
for o in coll.all_objects:
    rec = {
        "name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
        "collections": [c.name for c in o.users_collection],
        "hide_render": o.hide_render, "hide_viewport": o.hide_viewport,
    }
    if o.type == "MESH":
        rec["bbox"] = bbox(o)
        rec["verts"] = len(o.data.vertices)
        rec["mesh"] = o.data.name
        rec["mats"] = [m.name for m in o.data.materials if m]
        rec["mods"] = [m.type for m in o.modifiers]
    else:
        rec["loc"] = [round(x, 4) for x in o.matrix_world.translation]
        rec["scale"] = [round(x, 4) for x in o.matrix_world.to_scale()]
    objs.append(rec)

prefix = Counter(re.sub(r"[_.]?\d+(\.\d+)?$", "", o["name"]) for o in objs)
by_coll = defaultdict(Counter)
for o in objs:
    for c in o["collections"]:
        by_coll[c][re.sub(r"[_.]?\d+(\.\d+)?$", "", o["name"])] += 1

info = {
    "file": bpy.data.filepath,
    "scenes": [(s.name, s.render.filepath, s.render.engine, s.camera.name if s.camera else None) for s in bpy.data.scenes],
    "collection_tree": tree(coll),
    "top_level_scene_collections": {s.name: [c.name for c in s.collection.children] for s in bpy.data.scenes},
    "object_count": len(objs),
    "types": dict(Counter(o["type"] for o in objs)),
    "non_mesh": [o for o in objs if o["type"] != "MESH"],
    "parentless": [o["name"] for o in objs if o["parent"] is None],
    "prefix_counts": dict(prefix.most_common()),
    "by_collection": {k: dict(v.most_common()) for k, v in by_coll.items()},
    "materials": sorted({m.name for m in bpy.data.materials}),
    "images": [(i.name, i.source, i.filepath, i.packed_file is not None, i.users) for i in bpy.data.images],
    "libraries": [l.filepath for l in bpy.data.libraries],
    "worlds": [w.name for w in bpy.data.worlds],
    "cameras": [c.name for c in bpy.data.objects if c.type == "CAMERA"],
    "lights": [c.name for c in bpy.data.objects if c.type == "LIGHT"],
    "all_objects_in_file": len(bpy.data.objects),
    "objects_not_in_asset": [o.name for o in bpy.data.objects if o.name not in coll.all_objects],
}
json.dump({"info": info, "objects": objs}, open(out, "w"), indent=1)
print(json.dumps(info, indent=1)[:6000])
