import bpy, json, os, sys, collections, hashlib

out = sys.argv[sys.argv.index("--") + 1]
D = {
    "version": bpy.app.version_string,
    "filepath": bpy.data.filepath,
    "objects": {},
    "images": [(i.name, bool(i.packed_file), i.filepath) for i in bpy.data.images],
    "libraries": [l.filepath for l in bpy.data.libraries],
    "collections": list(bpy.data.collections.keys()),
}
for o in bpy.data.objects:
    d = {
        "type": o.type,
        "matrix": [[round(x, 6) for x in row] for row in o.matrix_world],
        "parent": o.parent.name if o.parent else None,
    }
    if o.type == "MESH":
        m = o.data
        fs = []
        for p in m.polygons:
            pts = sorted(
                [tuple(round(x, 5) for x in m.vertices[i].co) for i in p.vertices]
            )
            mat = (
                m.materials[p.material_index].name
                if p.material_index < len(m.materials) and m.materials[p.material_index]
                else None
            )
            fs.append([mat, pts])
        d.update(
            faces=fs,
            verts=len(m.vertices),
            materials=[x.name if x else None for x in m.materials],
            modifiers=[(x.name, x.type) for x in o.modifiers],
        )
    D["objects"][o.name] = d
with open(out, "w") as f:
    json.dump(D, f)
