import bpy, json, sys, re
from collections import Counter, defaultdict
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]
info = {}
info["scenes"] = [(s.name, s.collection.name, [c.name for c in s.collection.children]) for s in bpy.data.scenes]
info["collections"] = [(c.name, len(c.objects), [ch.name for ch in c.children]) for c in bpy.data.collections]
info["libraries"] = [l.filepath for l in bpy.data.libraries]
info["images"] = [(i.name, i.filepath, i.source, i.packed_file is not None) for i in bpy.data.images]
coll = bpy.data.collections.get("Asset_materials_science_and_electrical_engineering_msee")
objs = list(coll.all_objects) if coll else list(bpy.data.objects)
groups = defaultdict(list)
for o in objs:
    key = re.sub(r"[_.]?[-\d]+(\.\d+)?$", "", o.name)
    key = re.sub(r"(_[-\d]+)+$", "", key)
    groups[key].append(o)
gl = []
for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    pts = [o.matrix_world @ Vector(c) for o in v if o.type == "MESH" for c in o.bound_box]
    if pts:
        bb = [[round(min(p[i] for p in pts), 2), round(max(p[i] for p in pts), 2)] for i in range(3)]
    else:
        bb = None
    mats = sorted({m.name for o in v for m in getattr(o.data, "materials", []) if m})
    gl.append({"group": k, "n": len(v), "types": dict(Counter(o.type for o in v)), "bbox": bb, "mats": mats[:6],
               "verts": sum(len(o.data.vertices) for o in v if o.type == "MESH")})
info["groups"] = gl
root = bpy.data.objects.get("AssetRoot")
info["root"] = None if not root else {"name": root.name, "type": root.type, "matrix": [list(r) for r in root.matrix_world]}
info["parent_counts"] = dict(Counter((o.parent.name if o.parent else None) for o in objs))
info["n_objects"] = len(objs)
info["n_meshes"] = sum(1 for o in objs if o.type == "MESH")
info["total_verts"] = sum(len(o.data.vertices) for o in objs if o.type == "MESH")
info["materials"] = []
for m in bpy.data.materials:
    d = {"name": m.name, "users": m.users}
    if m.use_nodes and m.node_tree:
        bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf:
            try:
                d["base"] = [round(x, 3) for x in bsdf.inputs["Base Color"].default_value]
                d["rough"] = round(bsdf.inputs["Roughness"].default_value, 3)
                d["transmission"] = round(bsdf.inputs["Transmission Weight"].default_value, 3)
                d["alpha"] = round(bsdf.inputs["Alpha"].default_value, 3)
            except Exception as e:
                d["err"] = str(e)
        d["nodes"] = [n.type for n in m.node_tree.nodes][:12]
    info["materials"].append(d)
info["cameras"] = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
info["lights"] = [(o.name, o.data.type, o.data.energy) for o in bpy.data.objects if o.type == "LIGHT"]
info["world"] = bpy.context.scene.world.name if bpy.context.scene.world else None
json.dump(info, open(out, "w"), indent=1)
print("WROTE", out, info["n_objects"], info["n_meshes"], info["total_verts"])
