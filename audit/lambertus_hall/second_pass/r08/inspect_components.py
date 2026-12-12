import sys
import bpy, bmesh, json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter

D = bpy.context.evaluated_depsgraph_get()


def parts(name):
    o = bpy.data.objects[name].evaluated_get(D)
    m = o.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(m)
    bm.verts.ensure_lookup_table()
    seen = set()
    out = []
    for v in bm.verts:
        if v.index in seen:
            continue
        stack = [v]
        seen.add(v.index)
        vs = []
        fs = set()
        while stack:
            a = stack.pop()
            vs.append(a)
            fs.update(a.link_faces)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen:
                    seen.add(b.index)
                    stack.append(b)
        coords = [o.matrix_world @ x.co for x in vs]
        idx = {v.index: i for i, v in enumerate(vs)}
        poly = [[idx[v.index] for v in f.verts] for f in fs]
        if poly:
            bounds = [
                [round(min(p[i] for p in coords), 4) for i in range(3)],
                [round(max(p[i] for p in coords), 4) for i in range(3)],
            ]
            out.append((bounds, BVHTree.FromPolygons(coords, poly)))
    bm.free()
    o.to_mesh_clear()
    return out


rib = parts("High-bay | exposed deck ribs")
pend = parts("High-bay | round high-bay pendants")
beam = parts("High-bay | exposed roof beams")
res = {}
for label, ps in [("pendants", pend), ("beams", beam)]:
    hits = []
    for i, (a, t) in enumerate(rib):
        for j, (b, u) in enumerate(ps):
            if all(a[0][k] <= b[1][k] and b[0][k] <= a[1][k] for k in range(3)):
                n = len(t.overlap(u))
                if n:
                    hits.append(
                        {
                            "rib": i,
                            "component": j,
                            "faces": n,
                            "rib_bounds": a,
                            "other_bounds": b,
                        }
                    )
    res[label] = {
        "component_count": len(ps),
        "intersecting_component_pairs": len(hits),
        "surface_pairs": sum(x["faces"] for x in hits),
        "hits": hits,
    }
res["rib_component_count"] = len(rib)
open(sys.argv[sys.argv.index("--") + 1], "w").write(json.dumps(res, indent=2))
print(
    "COUNTS",
    len(rib),
    [
        (k, v["intersecting_component_pairs"], v["surface_pairs"])
        for k, v in res.items()
        if isinstance(v, dict)
    ],
)
