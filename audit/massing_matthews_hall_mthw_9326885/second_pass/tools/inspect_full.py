"""Detailed inspection of the Matthews Hall asset (read-only; never saves).

run_blender.py --building massing_matthews_hall_mthw_9326885 -- <asset.blend> --python <this> -- <out.json>
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import bpy
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1:][0]
path = Path(bpy.data.filepath)
res = {
    "asset": str(path),
    "asset_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    "file_size": path.stat().st_size,
    "blender": bpy.app.version_string,
    "scenes": [],
    "collections": [],
    "objects": [],
    "materials": [],
    "libraries": [l.filepath for l in bpy.data.libraries],
    "images": [(i.name, i.filepath, i.source, i.packed_file is not None) for i in bpy.data.images],
    "worlds": [w.name for w in bpy.data.worlds],
}
for s in bpy.data.scenes:
    res["scenes"].append({
        "name": s.name,
        "camera": s.camera.name if s.camera else None,
        "objects": len(s.objects),
        "root_collection_children": [c.name for c in s.collection.children],
        "root_collection_objects": [o.name for o in s.collection.objects],
        "unit_system": s.unit_settings.system, "scale_length": s.unit_settings.scale_length,
    })
for c in bpy.data.collections:
    res["collections"].append({"name": c.name, "objects": [o.name for o in c.objects],
                               "children": [x.name for x in c.children]})
for o in bpy.data.objects:
    d = {"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
         "collections": [c.name for c in o.users_collection],
         "location": list(o.location), "rotation": list(o.rotation_euler), "scale": list(o.scale),
         "matrix_world_translation": list(o.matrix_world.translation),
         "hide_render": o.hide_render, "hide_viewport": o.hide_viewport,
         "modifiers": [m.type for m in o.modifiers],
         "custom_props": {k: str(o[k])[:200] for k in o.keys() if not k.startswith("_")}}
    if o.type == "MESH":
        me = o.data
        d["mesh"] = me.name
        d["verts"] = len(me.vertices); d["faces"] = len(me.polygons)
        d["materials"] = [m.name if m else None for m in me.materials]
        mi = Counter(p.material_index for p in me.polygons)
        d["faces_per_material_index"] = dict(mi)
        ws = [o.matrix_world @ v.co for v in me.vertices]
        if ws:
            d["world_bounds"] = [[min(p[i] for p in ws), max(p[i] for p in ws)] for i in range(3)]
            zs = Counter(round(p.z, 3) for p in ws)
            d["z_levels_top"] = sorted(zs.items(), key=lambda kv: -kv[1])[:30]
            # footprint: verts at z==0 that belong to faces with material 0 (brick walls)
            fp = set()
            for p in me.polygons:
                if p.material_index == 0:
                    for vi in p.vertices:
                        v = o.matrix_world @ me.vertices[vi].co
                        if abs(v.z) < 1e-4:
                            fp.add((round(v.x, 4), round(v.y, 4)))
            d["brick_ground_verts"] = sorted(fp)
    res["objects"].append(d)
for m in bpy.data.materials:
    md = {"name": m.name, "users": m.users, "use_nodes": m.use_nodes,
          "diffuse": list(m.diffuse_color)}
    if m.use_nodes and m.node_tree:
        p = m.node_tree.nodes.get("Principled BSDF")
        if p:
            md["base_color"] = list(p.inputs["Base Color"].default_value)
            md["roughness"] = p.inputs["Roughness"].default_value
        md["nodes"] = [n.type for n in m.node_tree.nodes]
    res["materials"].append(md)
Path(out).write_text(json.dumps(res, indent=1))
print("INSPECT_DONE", out)
