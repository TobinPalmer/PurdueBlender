"""Fresh-open gate check for a saved building library.

blender -b <asset.blend> --factory-startup --python fresh_open_check.py -- <collection> <scene> <root> <out.json> [footprint_object]
"""
import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

a = sys.argv[sys.argv.index("--") + 1:]
coll_name, scene_name, root_name, out = a[:4]
fp_name = a[4] if len(a) > 4 else None
path = Path(bpy.data.filepath)
coll = bpy.data.collections.get(coll_name)
root = bpy.data.objects.get(root_name)
res = {
    "asset": str(path), "asset_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    "blender": bpy.app.version_string,
    "scene_present": scene_name in bpy.data.scenes, "collection_present": coll is not None,
    "root_present": root is not None,
    "root_is_identity": bool(root and root.matrix_world == Matrix.Identity(4)),
    "object_count": len(coll.all_objects) if coll else 0,
    "mesh_count": sum(1 for o in coll.all_objects if o.type == "MESH") if coll else 0,
    "linked_libraries": [l.filepath for l in bpy.data.libraries],
    "external_images": [i.filepath for i in bpy.data.images if i.source == "FILE" and not i.packed_file],
    "objects_without_material": sorted(o.name for o in coll.all_objects if o.type == "MESH" and not any(o.data.materials)) if coll else [],
}
pts = [o.matrix_world @ Vector(c) for o in coll.all_objects if o.type == "MESH" for c in o.bound_box]
res["world_bounds"] = [[round(min(p[i] for p in pts), 3), round(max(p[i] for p in pts), 3)] for i in range(3)]
if fp_name and fp_name in bpy.data.objects:
    ob = bpy.data.objects[fp_name]
    vs = sorted((round((ob.matrix_world @ v.co).x, 4), round((ob.matrix_world @ v.co).y, 4), round((ob.matrix_world @ v.co).z, 4)) for v in ob.data.vertices)
    res["footprint_object"] = fp_name
    res["footprint_vertex_digest"] = hashlib.sha256(json.dumps(vs).encode()).hexdigest()
    res["footprint_vertex_count"] = len(vs)
ev = {}
for o in coll.all_objects:
    if "hans_sp_evidence" in o.keys() or any(k.endswith("_sp_evidence") for k in o.keys()):
        k = next(k for k in o.keys() if k.endswith("_sp_evidence"))
        ev[o[k]] = ev.get(o[k], 0) + 1
res["evidence_tag_counts"] = ev
Path(out).write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
