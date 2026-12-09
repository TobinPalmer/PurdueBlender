"""Reviewer r03 inspection (read-only; never saves). Run on the reviewer's cache copy.
args after --: <gis_ring.json> <out.json>
"""
import bpy, json, sys, hashlib
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index("--") + 1:]
ring = json.load(open(a[0]))["ring"]
out_p = a[1]
coll = bpy.data.collections["Asset_lambertus_hall"]
objs = list(coll.all_objects)
res = {"file": bpy.data.filepath,
       "sha256": hashlib.sha256(open(bpy.data.filepath, "rb").read()).hexdigest(),
       "file_saved_version": list(bpy.data.version), "blender": bpy.app.version_string,
       "scenes": [s.name for s in bpy.data.scenes], "libraries": [l.filepath for l in bpy.data.libraries],
       "images": [(i.name, i.source, bool(i.packed_file)) for i in bpy.data.images],
       "n_objects": len(objs), "n_mesh": sum(o.type == "MESH" for o in objs),
       "n_materials": len(bpy.data.materials)}
root = bpy.data.objects.get("AssetRoot")
res["root_identity"] = bool(root and root.matrix_world == Matrix.Identity(4))
res["root_in_coll"] = bool(root and root.name in coll.all_objects)
res["unparented_non_root"] = [o.name for o in objs if o.parent is None and o.name != "AssetRoot"][:20]
# per-object world bbox and z_min
rows = []
zmin = 1e9
for o in objs:
    if o.type != "MESH":
        continue
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    zmin = min(zmin, lo[2])
    rows.append((o.name, [round(v, 2) for v in lo], [round(v, 2) for v in hi],
                 [m.name for m in o.data.materials if m][:4], len(o.data.polygons), o.data.users))
res["z_min"] = zmin
res["below_zero"] = [r[0] for r in rows if r[1][2] < -0.001]
res["objects"] = rows
# footprint: shell vertices vs GIS ring (2D nearest-edge distance for shell verts at z~0)
shell = bpy.data.objects.get("Lambertus Hall | GIS perimeter shell")
def seg_d(p, a_, b_):
    ax, ay = a_; bx, by = b_; px, py = p
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return ((px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2) ** 0.5
if shell:
    ds = []
    for v in shell.data.vertices:
        w = shell.matrix_world @ v.co
        d = min(seg_d((w.x, w.y), ring[i], ring[(i + 1) % len(ring)]) for i in range(len(ring)))
        ds.append(d)
    rv = []
    for q in ring:
        best = 1e9
        for v in shell.data.vertices:
            w = shell.matrix_world @ v.co
            best = min(best, ((w.x - q[0]) ** 2 + (w.y - q[1]) ** 2) ** 0.5)
        rv.append(best)
    ds.sort()
    res["shell_vs_ring"] = {"n_verts": len(ds), "median_d": ds[len(ds) // 2], "p95_d": ds[int(len(ds) * 0.95)],
                            "max_d": ds[-1], "ring_vertex_to_nearest_shell_vertex_max": max(rv)}
# materials: glass and brick settings
mats = {}
for m in bpy.data.materials:
    d = {"users": m.users}
    if m.use_nodes and m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                def g(k):
                    try:
                        v = n.inputs[k].default_value
                        return [round(x, 3) for x in v] if hasattr(v, "__len__") else round(v, 3)
                    except Exception:
                        return None
                d.update({"base": g("Base Color"), "rough": g("Roughness"), "metal": g("Metallic"),
                          "transm": g("Transmission Weight"), "alpha": g("Alpha"), "emis": g("Emission Strength"),
                          "linked_base": n.inputs["Base Color"].is_linked})
        d["node_types"] = sorted({n.type for n in m.node_tree.nodes})
    mats[m.name] = d
res["materials"] = mats
json.dump(res, open(out_p, "w"), indent=1)
print("RVI done", res["n_objects"], res["file_saved_version"], res["z_min"], res.get("shell_vs_ring"))
