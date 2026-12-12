import bpy, json, hashlib, sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector

p = bpy.data.filepath
c = bpy.data.collections.get("Asset_potter_engineering")
objs = list(c.all_objects)


def sig(o):
    d = {
        "type": o.type,
        "matrix": [[round(v, 6) for v in row] for row in o.matrix_world],
        "materials": [m.name if m else None for m in o.data.materials]
        if o.type == "MESH"
        else [],
    }
    if o.type == "MESH":
        d.update(
            vertices=[tuple(round(x, 6) for x in v.co) for v in o.data.vertices],
            polygons=[list(q.vertices) for q in o.data.polygons],
        )
    return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()


new = [o for o in objs if o.name.startswith("POTR_r08_254_")]


def bounds(o):
    pts = [o.matrix_world @ Vector(x) for x in o.bound_box]
    return [(min(p[i] for p in pts), max(p[i] for p in pts)) for i in range(3)]


def intersects(a, b):
    return all(x[0] <= y[1] and y[0] <= x[1] for x, y in zip(a, b))


clashes = []
for n in new:
    for o in objs:
        if o == n or o.type != "MESH" or not intersects(bounds(n), bounds(o)):
            continue
        try:
            a = BVHTree.FromPolygons(
                [n.matrix_world @ v.co for v in n.data.vertices],
                [p.vertices[:] for p in n.data.polygons],
                epsilon=0.00001,
            )
            b = BVHTree.FromPolygons(
                [o.matrix_world @ v.co for v in o.data.vertices],
                [p.vertices[:] for p in o.data.polygons],
                epsilon=0.00001,
            )
            hits = a.overlap(b)
            if hits:
                clashes.append(
                    {"pipe": n.name, "object": o.name, "triangle_overlaps": len(hits)}
                )
        except Exception as e:
            clashes.append({"pipe": n.name, "object": o.name, "error": str(e)})
res = {
    "file": p,
    "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(),
    "version": bpy.app.version_string,
    "collection": c.name,
    "objects": len(objs),
    "roots": [o.name for o in c.objects if o.type == "EMPTY"],
    "libraries": [l.filepath for l in bpy.data.libraries],
    "external_images": [
        i.filepath
        for i in bpy.data.images
        if i.source == "FILE" and i.filepath and not i.packed_file
    ],
    "signatures": {o.name: sig(o) for o in objs},
    "clashes": clashes,
}
out = Path(sys.argv[sys.argv.index("--") + 1])
out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
