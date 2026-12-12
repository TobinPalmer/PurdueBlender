"""Reviewer r03 inspection (read-only; never saves). blender -b <copy.blend> --python rv_inspect_r05.py -- <out directory>"""
import bpy, hashlib, json, sys
from pathlib import Path
from mathutils import Vector

out = Path(sys.argv[sys.argv.index("--") + 1]) / "fresh_open.json"
r = {"asset_sha256": hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(), "file": bpy.data.filepath, "file_version": list(bpy.data.version), "blender": bpy.app.version_string}
r["scenes"] = [s.name for s in bpy.data.scenes]
c = bpy.data.collections.get("Asset_massing_windsor_halls_80aeb51")
r["collection_present"] = c is not None
roots = [o for o in bpy.data.objects if o.name.startswith("AssetRoot")]
r["roots"] = []
for o in roots:
    r["roots"].append({"name": o.name, "identity": all(abs(o.matrix_world[i][j] - (1.0 if i == j else 0.0)) < 1e-6 for i in range(4) for j in range(4)),
                       "parent": o.parent.name if o.parent else None, "in_collection": c is not None and o.name in c.all_objects})
objs = list(c.all_objects) if c else []
r["object_count"] = len(objs)
r["mesh_count"] = sum(1 for o in objs if o.type == "MESH")
r["types"] = {}
for o in objs:
    r["types"][o.type] = r["types"].get(o.type, 0) + 1
root = roots[0] if roots else None
def top(o):
    while o.parent:
        o = o.parent
    return o
r["not_under_root"] = [o.name for o in objs if root and top(o) != root and o != root]
r["linked_libraries"] = [l.filepath for l in bpy.data.libraries]
r["external_images"] = [i.name + ":" + i.filepath for i in bpy.data.images if i.source == "FILE" and not i.packed_file]
r["no_material"] = [o.name for o in objs if o.type == "MESH" and (len(o.data.materials) == 0 or all(m is None for m in o.data.materials))]
mn = Vector((1e9, 1e9, 1e9)); mx = -mn
below = []
nverts = 0; nfaces = 0
for o in objs:
    if o.type != "MESH" or o.hide_render:
        continue
    mw = o.matrix_world
    nverts += len(o.data.vertices); nfaces += len(o.data.polygons)
    zlo = 1e9
    for v in o.data.vertices:
        p = mw @ v.co
        mn = Vector((min(mn.x, p.x), min(mn.y, p.y), min(mn.z, p.z)))
        mx = Vector((max(mx.x, p.x), max(mx.y, p.y), max(mx.z, p.z)))
        zlo = min(zlo, p.z)
    if zlo < -0.01:
        below.append((o.name, round(zlo, 3)))
r["world_bounds"] = [[round(mn.x, 3), round(mx.x, 3)], [round(mn.y, 3), round(mx.y, 3)], [round(mn.z, 3), round(mx.z, 3)]]
r["below_grade"] = below
r["verts"] = nverts; r["faces"] = nfaces
r["hidden_render"] = [o.name for o in objs if o.hide_render]
r["materials"] = sorted({m.name for o in objs if o.type == "MESH" for m in o.data.materials if m})
r["text_objects"] = [(o.name, o.data.body) for o in objs if o.type == "FONT"]
r["groups"] = {}
for o in objs:
    k = o.name.split("_")[2] if o.name.count("_") >= 2 else o.name
    r["groups"][k] = r["groups"].get(k, 0) + 1
r["names"] = sorted(o.name for o in objs)
json.dump(r, open(out, "w"), indent=1)
print("RV_INSPECT_DONE", r["object_count"], r["world_bounds"])
