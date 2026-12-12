"""Compare exact saved building meshes, materials, transforms, and light properties."""

import hashlib
import json
import sys
from pathlib import Path

import bpy


def snapshot():
    collection = bpy.data.collections["Asset_potter_engineering"]
    objects = {}
    for obj in collection.all_objects:
        attributes = {"type": obj.type, "transform": [list(row) for row in obj.matrix_world]}
        if obj.type == "MESH":
            digest = hashlib.sha256()
            digest.update(repr([tuple(v.co) for v in obj.data.vertices]).encode())
            digest.update(repr([(tuple(p.vertices), p.material_index) for p in obj.data.polygons]).encode())
            attributes["mesh"] = digest.hexdigest()
            attributes["material_slots"] = [slot.material.name if slot.material else None for slot in obj.material_slots]
        elif obj.type == "LIGHT":
            attributes["light"] = [obj.data.type, obj.data.energy, list(obj.data.color)]
        objects[obj.name] = attributes
    materials = {}
    for material in bpy.data.materials:
        tree = material.node_tree
        if tree is None:
            materials[material.name] = None
            continue
        nodes = []
        for node in tree.nodes:
            inputs = []
            for socket in node.inputs:
                if hasattr(socket, "default_value"):
                    value = socket.default_value
                    inputs.append((socket.identifier, repr(tuple(value) if hasattr(value, "__iter__") and not isinstance(value, str) else value)))
            nodes.append((node.name, node.bl_idname, inputs))
        links = [(link.from_node.name, link.from_socket.identifier, link.to_node.name, link.to_socket.identifier) for link in tree.links]
        materials[material.name] = (nodes, links)
    return hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(), objects, materials


candidate_hash, candidate_objects, candidate_materials = snapshot()
baseline = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=baseline)
baseline_hash, baseline_objects, baseline_materials = snapshot()
different = sorted(name for name in candidate_objects.keys() | baseline_objects.keys()
                   if candidate_objects.get(name) != baseline_objects.get(name))
materials = sorted(name for name in candidate_materials.keys() | baseline_materials.keys()
                   if candidate_materials.get(name) != baseline_materials.get(name))
(Path(__file__).parent / "compare_to_r06.json").write_text(json.dumps({
    "candidate_sha256": candidate_hash,
    "baseline_sha256": baseline_hash,
    "different_objects": different,
    "different_materials": materials,
}, indent=2) + "\n", encoding="utf-8")
