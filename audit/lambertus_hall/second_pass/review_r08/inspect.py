import bpy, bmesh, json, sys, hashlib
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter

out = sys.argv[sys.argv.index("--") + 1]
dg = bpy.context.evaluated_depsgraph_get()


def components(name):
    o = bpy.data.objects[name].evaluated_get(dg)
    m = o.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(m)
    bm.verts.ensure_lookup_table()
    seen = set()
    arr = []
    for v in bm.verts:
        if v.index in seen:
            continue
        stack = [v]
        seen.add(v.index)
        vs = []
        fs = set()
        edges = set()
        while stack:
            a = stack.pop()
            vs.append(a)
            fs.update(a.link_faces)
            edges.update(a.link_edges)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen:
                    seen.add(b.index)
                    stack.append(b)
        if not fs:
            continue
        coords = [o.matrix_world @ v.co for v in vs]
        idx = {v.index: i for i, v in enumerate(vs)}
        polys = [[idx[v.index] for v in f.verts] for f in fs]
        bounds = [
            [min(p[i] for p in coords) for i in range(3)],
            [max(p[i] for p in coords) for i in range(3)],
        ]
        arr.append(
            {
                "bounds": bounds,
                "tree": BVHTree.FromPolygons(coords, polys),
                "closed": all(len(e.link_faces) == 2 for e in edges),
                "coords": coords,
            }
        )
    bm.free()
    o.to_mesh_clear()
    return arr


def box_contains(a, b):
    return all(
        a[0][k] - 1e-6 <= b[0][k] and a[1][k] + 1e-6 >= b[1][k] for k in range(3)
    )


def in_mesh(point, tree):
    direction = Vector((1, 0.137, 0.071)).normalized()
    p = point.copy()
    n = 0
    for i in range(1000):
        hit, _, _, dist = tree.ray_cast(p, direction)
        if hit is None:
            return bool(n % 2)
        n += 1
        p = hit + direction * 1e-5
    return None


ribs = components("High-bay | exposed deck ribs")
pend = components("High-bay | round high-bay pendants")
beams = components("High-bay | exposed roof beams")
result = {
    "asset": bpy.data.filepath,
    "sha256": hashlib.sha256(open(bpy.data.filepath, "rb").read()).hexdigest(),
    "version": bpy.app.version_string,
    "collection_exists": "Asset_lambertus_hall" in bpy.data.collections,
    "libraries": [x.filepath for x in bpy.data.libraries],
    "external_images": [
        x.filepath for x in bpy.data.images if x.source == "FILE" and not x.packed_file
    ],
    "counts": {"ribs": len(ribs), "pendants": len(pend), "beams": len(beams)},
    "closed": {
        "ribs": sum(x["closed"] for x in ribs),
        "pendants": sum(x["closed"] for x in pend),
        "beams": sum(x["closed"] for x in beams),
    },
}
for label, others in [("pendants", pend), ("beams", beams)]:
    pairs = []
    candidates = []
    for i, a in enumerate(ribs):
        for j, b in enumerate(others):
            if not all(
                a["bounds"][0][k] <= b["bounds"][1][k] + 1e-7
                and b["bounds"][0][k] <= a["bounds"][1][k] + 1e-7
                for k in range(3)
            ):
                continue
            hits = a["tree"].overlap(b["tree"])
            if hits:
                pairs.append(
                    {
                        "rib": i,
                        "component": j,
                        "face_pairs": len(hits),
                        "rib_bounds": a["bounds"],
                        "other_bounds": b["bounds"],
                    }
                )
            elif box_contains(a["bounds"], b["bounds"]) or box_contains(
                b["bounds"], a["bounds"]
            ):
                big, small = (
                    ("rib", "other")
                    if box_contains(a["bounds"], b["bounds"])
                    else ("other", "rib")
                )
                outer, inner = (a, b) if big == "rib" else (b, a)
                candidates.append(
                    {
                        "rib": i,
                        "component": j,
                        "outer": big,
                        "outer_closed": outer["closed"],
                        "test_inside": in_mesh(inner["coords"][0], outer["tree"])
                        if outer["closed"]
                        else None,
                    }
                )
    result[label] = {
        "surface_component_pairs": len(pairs),
        "face_pairs": sum(p["face_pairs"] for p in pairs),
        "hits": pairs,
        "containment_candidates": candidates,
    }
open(out, "w").write(json.dumps(result, indent=2))
