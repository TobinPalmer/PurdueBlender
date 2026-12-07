"""Detailed inspection of the AGAD asset (read-only; never saves).

run_blender.py --building agricultural_administration_building -- <asset.blend> --python inspect_detail.py -- <out.json>
"""
import bpy, json, sys, hashlib
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]
res = {"file": bpy.data.filepath,
       "sha256": hashlib.sha256(open(bpy.data.filepath, 'rb').read()).hexdigest(),
       "blender": bpy.app.version_string,
       "scenes": [], "collections": {}, "objects": [], "materials": {}, "images": [], "libraries": [l.filepath for l in bpy.data.libraries]}
for s in bpy.data.scenes:
    res["scenes"].append({"name": s.name, "render_filepath": s.render.filepath, "engine": s.render.engine,
                          "camera": s.camera.name if s.camera else None, "world": s.world.name if s.world else None,
                          "root_children": [c.name for c in s.collection.children], "root_objects": [o.name for o in s.collection.objects]})
for c in bpy.data.collections:
    res["collections"][c.name] = {"children": [x.name for x in c.children], "objects": len(c.objects), "all_objects": len(c.all_objects)}
for o in bpy.data.objects:
    d = {"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
         "collections": [c.name for c in o.users_collection], "matrix_identity": o.matrix_world == o.matrix_world.Identity(4),
         "loc": [round(x, 3) for x in o.matrix_world.translation], "hide_render": o.hide_render}
    if o.type == 'MESH':
        me = o.data
        d.update({"verts": len(me.vertices), "faces": len(me.polygons), "mesh": me.name,
                  "materials": [m.name if m else None for m in me.materials],
                  "modifiers": [m.type for m in o.modifiers]})
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        d["bbox"] = [[round(min(p[i] for p in pts), 3), round(max(p[i] for p in pts), 3)] for i in range(3)]
        # material usage by face count
        cnt = {}
        for p in me.polygons:
            cnt[p.material_index] = cnt.get(p.material_index, 0) + 1
        d["faces_per_mat_index"] = cnt
    for k in o.keys():
        try:
            d.setdefault("props", {})[k] = str(o[k])[:200]
        except Exception:
            pass
    res["objects"].append(d)
for m in bpy.data.materials:
    info = {"users": m.users, "diffuse": [round(x, 3) for x in m.diffuse_color]}
    if m.use_nodes and m.node_tree:
        info["nodes"] = [n.bl_idname for n in m.node_tree.nodes]
        p = m.node_tree.nodes.get('Principled BSDF')
        if p:
            bc = p.inputs['Base Color']
            info["base_color"] = [round(x, 3) for x in bc.default_value] if not bc.is_linked else "linked"
            info["roughness"] = round(p.inputs['Roughness'].default_value, 3)
            for nm in ('Transmission Weight', 'Alpha', 'Metallic'):
                if nm in p.inputs:
                    info[nm] = round(p.inputs[nm].default_value, 3)
    res["materials"][m.name] = info
for i in bpy.data.images:
    res["images"].append({"name": i.name, "filepath": i.filepath, "source": i.source, "packed": i.packed_file is not None, "users": i.users})
open(out, 'w').write(json.dumps(res, indent=1))
print("WROTE", out, len(res["objects"]), "objects")
