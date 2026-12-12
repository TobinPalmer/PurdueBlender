"""Locate the connected partition shell that still interrupts the studio."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Vector

origin = Vector((0.6, -16.4, 11.05))
graph = bpy.context.evaluated_depsgraph_get()
output = []
for x in (-1.45, -0.6, 0.25):
    direction = (Vector((x, -19.87, 10.65)) - origin).normalized()
    hit, point, _, index, obj, _ = bpy.context.scene.ray_cast(graph, origin, direction)
    if not hit:
        continue
    record = {"x_on_backdrop_m": x, "hit_object": obj.name, "hit_xyz_m": list(point), "distance_m": (point - origin).length}
    if obj.name == "KNOY_L3_TypicalPlan_InteriorPartitions":
        adjacency = defaultdict(list)
        for edge in obj.data.edges:
            a, b = edge.vertices
            adjacency[a].append(b)
            adjacency[b].append(a)
        pending = list(obj.data.polygons[index].vertices)
        seen = set(pending)
        while pending:
            for idx in adjacency[pending.pop()]:
                if idx not in seen:
                    seen.add(idx)
                    pending.append(idx)
        points = [obj.matrix_world @ obj.data.vertices[i].co for i in seen]
        record["component_vertex_count"] = len(points)
        record["component_bounds_m"] = [[min(v[i] for v in points), max(v[i] for v in points)] for i in range(3)]
        record["component_center_m"] = [sum(v[i] for v in points) / len(points) for i in range(3)]
    output.append(record)
asset = Path(bpy.data.filepath)
(Path(__file__).parent / "studio_wall_components.json").write_text(json.dumps({
    "asset_sha256": hashlib.sha256(asset.read_bytes()).hexdigest(),
    "probes": output,
}, indent=2) + "\n")
