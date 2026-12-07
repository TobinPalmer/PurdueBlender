"""Per-object inventory of a PSYC .blend (read-only; never saves).

Usage (through the throttled wrapper):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building psychological_sciences -- <abs asset.blend> \
      --python audit/psychological_sciences/second_pass/tools/inspect_objects.py -- <abs out.jsonl>
Writes one JSON record per line: name, type, parent, collections, hide flags, transform, world bbox,
materials, mesh size (and world vertices for small meshes), text body for FONT objects.
"""
import json
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
out = argv[0]
lines = []
sc = bpy.context.scene
lines.append(json.dumps({"_file": bpy.data.filepath, "scenes": [s.name for s in bpy.data.scenes],
                         "render_filepath": sc.render.filepath,
                         "collections": {c.name: len(c.all_objects) for c in bpy.data.collections},
                         "n_objects": len(bpy.data.objects)}))
for o in sorted(bpy.data.objects, key=lambda q: q.name):
    corners = [o.matrix_world @ Vector(c) for c in o.bound_box]
    rec = {"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
           "cols": [c.name for c in o.users_collection],
           "hide": [o.hide_render, o.hide_viewport, o.hide_get() if hasattr(o, "hide_get") else None],
           "loc": [round(v, 3) for v in o.location], "rot": [round(v, 4) for v in o.rotation_euler],
           "scl": [round(v, 4) for v in o.scale],
           "mw_t": [round(v, 3) for v in o.matrix_world.translation],
           "mats": [s.material.name if s.material else None for s in o.material_slots],
           "bbox": [[round(min(c[i] for c in corners), 3), round(max(c[i] for c in corners), 3)] for i in range(3)]}
    if o.type == "MESH":
        me = o.data
        rec["nv"] = len(me.vertices)
        rec["np"] = len(me.polygons)
        if len(me.vertices) <= 24:
            rec["verts"] = [[round(v, 3) for v in (o.matrix_world @ vv.co)] for vv in me.vertices]
    elif o.type == "FONT":
        rec["body"] = o.data.body[:80]
    lines.append(json.dumps(rec))
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print("inspect_objects wrote", out, len(lines) - 1, "objects")
