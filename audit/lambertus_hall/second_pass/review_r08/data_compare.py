import bpy, sys, json, hashlib
from pathlib import Path

p, q, out = sys.argv[sys.argv.index("--") + 1 :]


def digest(x):
    return hashlib.sha256(
        json.dumps(x, sort_keys=True, default=str).encode()
    ).hexdigest()


def collect(path):
    bpy.ops.wm.open_mainfile(filepath=path)
    col = bpy.data.collections["Asset_lambertus_hall"]
    result = {}
    for o in col.all_objects:
        d = {
            "type": o.type,
            "matrix": [list(r) for r in o.matrix_world],
            "hide_render": o.hide_render,
            "parent": o.parent.name if o.parent else None,
            "modifiers": [(m.name, m.type) for m in o.modifiers],
        }
        if o.type == "MESH":
            d["polygon_material_indices"] = [p.material_index for p in o.data.polygons]
        if o.type == "LIGHT":
            d["light"] = [
                o.data.type,
                o.data.energy,
                list(o.data.color),
                o.data.shape if o.data.type == "AREA" else None,
            ]
        result[o.name] = digest(d)
    mats = {}
    for m in bpy.data.materials:
        d = {
            "diffuse": list(m.diffuse_color),
            "metallic": m.metallic,
            "roughness": m.roughness,
            "use_nodes": m.use_nodes,
        }
        if m.use_nodes:
            d["nodes"] = [
                (
                    n.name,
                    n.bl_idname,
                    [
                        (s.name, str(s.default_value))
                        for s in n.inputs
                        if hasattr(s, "default_value")
                    ],
                )
                for n in m.node_tree.nodes
            ]
            d["links"] = [
                (l.from_node.name, l.from_socket.name, l.to_node.name, l.to_socket.name)
                for l in m.node_tree.links
            ]
        mats[m.name] = digest(d)
    return result, mats


x, ma = collect(p)
y, mb = collect(q)
report = {
    "object_added": sorted(y.keys() - x.keys()),
    "object_removed": sorted(x.keys() - y.keys()),
    "object_metadata_or_polygon_assignment_changed": sorted(
        k for k in x.keys() & y.keys() if x[k] != y[k]
    ),
    "material_added": sorted(mb.keys() - ma.keys()),
    "material_removed": sorted(ma.keys() - mb.keys()),
    "material_nodes_or_basic_properties_changed": sorted(
        k for k in ma.keys() & mb.keys() if ma[k] != mb[k]
    ),
    "limits": "Partial fingerprints; modifier parameters, cameras, world, textures and other settings not fully compared.",
}
Path(out).write_text(json.dumps(report, indent=2))
