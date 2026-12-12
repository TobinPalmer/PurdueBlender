import bpy, json, hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

p = Path(bpy.data.filepath)
c = bpy.data.collections["Asset_potter_engineering"]
dg = bpy.context.evaluated_depsgraph_get()


def mesh(o):
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    vs = [e.matrix_world @ v.co for v in m.vertices]
    fs = [list(f.vertices) for f in m.polygons]
    e.to_mesh_clear()
    return vs, fs


def tree(v, f):
    return BVHTree.FromPolygons(v, f, epsilon=0)


def bounds(v):
    return [(min(p[i] for p in v), max(p[i] for p in v)) for i in range(3)]


def boxhit(a, b):
    return all(x[0] <= y[1] and y[0] <= x[1] for x, y in zip(a, b))


cross = bpy.data.objects["POTR_r08_254_cross_pipe"]
cv, cf = mesh(cross)
ct = tree(cv, cf)
cb = bounds(cv)
hits = []
pairs = {}
for o in c.all_objects:
    if o == cross or o.type != "MESH":
        continue
    v, f = mesh(o)
    if not v or not f:
        continue
    bb = bounds(v)
    if boxhit(cb, bb):
        t = tree(v, f)
        overlap = ct.overlap(t)
        if overlap:
            hits.append({"object": o.name, "triangle_pairs": len(overlap)})
    if o.name in (
        "POTR_r08_254_dark_main",
        "POTR_r08_254_pale_main",
        "POTR_r08_254_conduit",
    ):
        t = tree(v, f)
        d = min(
            min(t.find_nearest(x)[3] for x in cv), min(ct.find_nearest(x)[3] for x in v)
        )
        pairs[o.name] = {
            "vertical_aabb_gap_m": round(
                max(bb[2][0] - cb[2][1], cb[2][0] - bb[2][1], 0), 6
            ),
            "sampled_vertex_surface_distance_m": round(d, 6),
            "triangle_intersections": len(ct.overlap(t)),
        }
external = [
    i.filepath
    for i in bpy.data.images
    if i.source == "FILE" and i.filepath and not i.packed_file
]
roots = [
    {"name": o.name, "matrix": [list(row) for row in o.matrix_world]}
    for o in c.objects
    if o.type == "EMPTY"
]
report = {
    "file": str(p),
    "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
    "blender": bpy.app.version_string,
    "collection": c.name,
    "objects": len(c.all_objects),
    "roots": roots,
    "libraries": [l.filepath for l in bpy.data.libraries],
    "external_images": external,
    "cross_bounds": cb,
    "cross_intersections": hits,
    "service_clearance": pairs,
    "method": "Evaluated world meshes, triangle intersections with all overlapping AABBs; separate vertical AABB gap proves disjoint crossing versus named services. Vertex-to-surface values are samples, not global minimum distances.",
}
Path(__file__).with_name("fresh_open.json").write_text(json.dumps(report, indent=2))
assert not hits, hits
assert all(
    x["vertical_aabb_gap_m"] > 0 and x["triangle_intersections"] == 0
    for x in pairs.values()
)
assert len(pairs) == 3 and not external and not bpy.data.libraries
