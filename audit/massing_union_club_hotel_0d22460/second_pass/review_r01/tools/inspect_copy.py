"""Reviewer inspection of the copied asset (read-only; never saves).

blender -b <copy.blend> --python inspect_copy.py -- <out.json>
"""
import json
import sys

import bpy
from mathutils import Matrix, Vector

out = sys.argv[sys.argv.index("--") + 1]
COL = "Asset_massing_union_club_hotel_0d22460"
col = bpy.data.collections.get(COL)
root = bpy.data.objects.get("AssetRoot")
res = {"scenes": [s.name for s in bpy.data.scenes],
       "collections": {c.name: [o.name for o in c.objects][:5] + (["..."] if len(c.objects) > 5 else [])
                       for c in bpy.data.collections},
       "children_of_asset": [c.name for c in col.children] if col else None,
       "libraries": [l.filepath for l in bpy.data.libraries],
       "images": [(i.name, i.source, bool(i.packed_file), i.filepath) for i in bpy.data.images],
       "root_matrix_identity": bool(root and root.matrix_world == Matrix.Identity(4)),
       "root_parent": root.parent.name if root and root.parent else None}
objs = []
not_under_root = []
for o in col.all_objects:
    p = o
    while p.parent is not None:
        p = p.parent
    if o.name != "AssetRoot" and p.name != "AssetRoot":
        not_under_root.append(o.name)
    rec = {"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None}
    if o.type == "MESH":
        me = o.data
        ws = [o.matrix_world @ Vector(c) for c in o.bound_box]
        rec.update(v=len(me.vertices), f=len(me.polygons),
                   mats=[m.name if m else None for m in me.materials],
                   bmin=[round(min(w[i] for w in ws), 2) for i in range(3)],
                   bmax=[round(max(w[i] for w in ws), 2) for i in range(3)],
                   props={k: str(o[k])[:60] for k in o.keys() if not k.startswith("_")})
    objs.append(rec)
res["not_under_root"] = not_under_root
res["objects"] = objs
mats = {}
for m in bpy.data.materials:
    if m.users == 0:
        continue
    d = {"users": m.users}
    if m.node_tree:
        d["nodes"] = sorted({n.bl_idname for n in m.node_tree.nodes})
        bs = next((n for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"), None)
        if bs:
            bc = bs.inputs["Base Color"]
            d["base"] = [round(x, 3) for x in bc.default_value][:3] if not bc.is_linked else "linked"
            d["rough"] = round(bs.inputs["Roughness"].default_value, 3)
            for k in ("Transmission Weight", "Metallic", "Alpha"):
                if k in bs.inputs:
                    d[k] = round(bs.inputs[k].default_value, 3)
    mats[m.name] = d
res["materials"] = mats
res["counts"] = {"objects": len(col.all_objects), "meshes": sum(1 for o in col.all_objects if o.type == "MESH"),
                 "tris": sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col.all_objects if o.type == "MESH")}
json.dump(res, open(out, "w"), indent=1)
print("INSPECT_OK", res["counts"], "not_under_root", len(not_under_root), "libs", res["libraries"])
