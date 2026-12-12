import bpy, json, hashlib, struct, os, sys

c = bpy.data.collections["Asset_mechanical_engineering"]
d = {}
for o in sorted(c.all_objects, key=lambda x: x.name):
    h = hashlib.sha256()
    if o.type == "MESH":
        for v in o.data.vertices:
            h.update(struct.pack("3f", *v.co))
        for p in o.data.polygons:
            h.update(struct.pack("i", len(p.vertices)))
            h.update(bytes(str(list(p.vertices)), "ascii"))
    d[o.name] = {
        "type": o.type,
        "matrix": [[round(v, 6) for v in row] for row in o.matrix_world],
        "mesh_hash": h.hexdigest(),
        "dims": list(o.dimensions),
        "loc": list(o.location),
        "materials": [m.name if m else None for m in o.data.materials]
        if o.type == "MESH"
        else [],
    }
r = {
    "version": bpy.app.version_string,
    "objects": d,
    "libraries": [x.filepath for x in bpy.data.libraries],
    "external_images": [
        i.filepath
        for i in bpy.data.images
        if i.source == "FILE" and i.filepath and not i.packed_file
    ],
    "roots": [o.name for o in c.all_objects if not o.parent],
}
p = sys.argv[sys.argv.index("--") + 1]
with open(p, "w") as f:
    json.dump(r, f, indent=1)
