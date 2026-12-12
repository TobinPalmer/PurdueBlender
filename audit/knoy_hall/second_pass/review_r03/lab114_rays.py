"""Identify the saved objects matching two detached panels in the Lab 114 image."""
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Vector

origin = Vector((5.2, -18.2, 2.1))
target = Vector((2.3, -30.5, 1.62))
rotation = (target - origin).to_track_quat("-Z", "Y")
graph = bpy.context.evaluated_depsgraph_get()
asset_hash = hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
sides = {"left": [(x, 270) for x in (280, 281, 282, 283, 284, 285, 286)],
         "right": [(x, 270) for x in (550, 557, 567, 575, 585)]}
data = []
for group, pixels in sides.items():
    for x, y in pixels:
        direction = (rotation @ Vector(((x + 0.5 - 360) * 36 / (720 * 17),
                                        (245 - y - 0.5) * 36 / (720 * 17), -1))).normalized()
        hit, position, _, face, obj, _ = bpy.context.scene.ray_cast(graph, origin, direction)
        result = {"image_panel": group, "pixel": [x, y], "object": obj.name if hit else None,
                  "xyz_m": [round(v, 4) for v in position] if hit else None, "polygon_index": face}
        if hit and "Door" in obj.name and face < len(obj.data.polygons):
            seen = set(obj.data.polygons[face].vertices)
            count = 0
            while count != len(seen):
                count = len(seen)
                for edge in obj.data.edges:
                    a, b = edge.vertices
                    if a in seen or b in seen:
                        seen.update((a, b))
            points = [obj.matrix_world @ obj.data.vertices[i].co for i in seen]
            result["shell_bounds_m"] = [[round(min(v[i] for v in points), 4), round(max(v[i] for v in points), 4)]
                                         for i in range(3)]
        data.append(result)
(Path(__file__).parent / ("lab114_" + asset_hash[:8] + ".json")).write_text(json.dumps(data, indent=2) + "\n")
for item in data:
    print(item)
