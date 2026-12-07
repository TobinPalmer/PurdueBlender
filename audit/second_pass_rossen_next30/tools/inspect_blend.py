"""Summarize a building library: scenes, collections, object-name prefixes, materials, root transform.

blender -b <asset.blend> --python inspect_blend.py -- <collection> [out.json]
"""
import json
import re
import sys
from collections import Counter

import bpy

a = sys.argv[sys.argv.index("--") + 1:]
coll = bpy.data.collections[a[0]]
prefixes = Counter(re.sub(r"[_.]?\d+(\.\d+)?$", "", re.sub(r"_(L\d|N|S|E|W)?\d*$", "", o.name)) for o in coll.all_objects)
info = {
    "scenes": [s.name for s in bpy.data.scenes],
    "collection": coll.name,
    "child_collections": [c.name for c in coll.children_recursive],
    "object_count": len(coll.all_objects),
    "types": dict(Counter(o.type for o in coll.all_objects)),
    "prefixes": dict(prefixes.most_common()),
    "materials": sorted({m.name for o in coll.all_objects for m in getattr(o.data, "materials", []) if m}),
    "roots": [(o.name, o.type, list(o.matrix_world.translation)) for o in coll.all_objects if o.parent is None][:8],
    "parented": sum(1 for o in coll.all_objects if o.parent is not None),
    "images": [(i.name, i.filepath, i.packed_file is not None) for i in bpy.data.images],
    "libraries": [l.filepath for l in bpy.data.libraries],
}
txt = json.dumps(info, indent=1)
if len(a) > 1:
    open(a[1], "w").write(txt)
print(txt)
