"""Record world-space geometry hashes and exterior material shader signatures."""

import hashlib
import json
from pathlib import Path
import sys

import bpy

asset = Path(bpy.data.filepath)
target = Path(sys.argv[sys.argv.index("--") + 1])
hashes = {}
for name in ("ATO_Exterior_Glass", "ATO_Exterior_Shell", "ATO_Exterior_Trim", "ATO_Site_Ground", "ATO_Site_Foliage"):
    obj = bpy.data.objects[name]
    vertices = [tuple(round(v, 6) for v in obj.matrix_world @ vertex.co) for vertex in obj.data.vertices]
    faces = [(tuple(poly.vertices), poly.material_index) for poly in obj.data.polygons]
    materials = []
    for material in obj.data.materials:
        values = [material.name]
        for node in material.node_tree.nodes if material.node_tree else []:
            vals = []
            for socket in node.inputs:
                value = getattr(socket, "default_value", None)
                if value is None:
                    continue
                if isinstance(value, (int, float, str, bool)):
                    vals.append((socket.name, value))
                else:
                    try:
                        vals.append((socket.name, tuple(value)))
                    except TypeError:
                        continue
            values.append((node.name, node.type, vals))
        materials.append(values)
    hashes[name] = hashlib.sha256(repr((vertices, faces, materials)).encode()).hexdigest()
report = {"sha256": hashlib.sha256(asset.read_bytes()).hexdigest(), "mesh_fingerprints": hashes}
target.write_text(json.dumps(report, indent=2) + "\n")
