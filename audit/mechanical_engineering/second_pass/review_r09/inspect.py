import bpy, gzip, json, hashlib, sys
from pathlib import Path

out = Path(sys.argv[sys.argv.index("--") + 1])
D = {
    "file": bpy.data.filepath,
    "objects": {},
    "collections": sorted(c.name for c in bpy.data.collections),
    "libraries": [x.filepath for x in bpy.data.libraries],
    "unpacked_images": [
        (i.name, i.filepath)
        for i in bpy.data.images
        if i.source == "FILE" and not i.packed_file
    ],
}


def H(x):
    return hashlib.sha256(repr(x).encode()).hexdigest()


for o in bpy.data.objects:
    d = {
        "type": o.type,
        "matrix": list(sum((list(r) for r in o.matrix_world), [])),
        "parent": o.parent.name if o.parent else None,
        "modifiers": [
            (m.name, m.type, str(m.show_render), str(m.show_viewport))
            for m in o.modifiers
        ],
        "visibility": (o.hide_render, o.hide_viewport),
        "slots": [m.name if m else None for m in o.data.materials]
        if o.type == "MESH"
        else [],
    }
    if o.type == "MESH":
        m = o.data
        d["geometry"] = H(
            (
                [(tuple(v.co), tuple(v.normal)) for v in m.vertices],
                [(tuple(p.vertices), p.loop_start, p.loop_total) for p in m.polygons],
                [(e.vertices[:]) for e in m.edges],
            )
        )
        d["poly_materials"] = [p.material_index for p in m.polygons]
        d["uv"] = H([(l.name, [tuple(x.uv) for x in l.data]) for l in m.uv_layers])
        d["polys"] = [
            (p.index, p.material_index, round(p.center.z, 3)) for p in m.polygons
        ]
    D["objects"][o.name] = d
D["materials"] = {
    m.name: {
        "diffuse": list(m.diffuse_color),
        "nodes": [
            (
                n.name,
                n.bl_idname,
                [
                    (i.name, str(i.default_value))
                    for i in n.inputs
                    if hasattr(i, "default_value")
                ],
            )
            for n in m.node_tree.nodes
        ]
        if m.use_nodes
        else [],
        "links": [
            (l.from_node.name, l.from_socket.name, l.to_node.name, l.to_socket.name)
            for l in m.node_tree.links
        ]
        if m.use_nodes
        else [],
    }
    for m in bpy.data.materials
}
out.write_bytes(gzip.compress((json.dumps(D, indent=2) + "\n").encode(), mtime=0))
