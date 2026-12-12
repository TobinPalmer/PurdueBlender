"""Probe the saved north opening and the adjoining studio threshold."""
from collections import Counter
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Vector

scene = bpy.context.scene
graph = bpy.context.evaluated_depsgraph_get()
probes = []
for x in (.80, 1.0, 1.2, 1.4, 1.60):
    for z in (9.6, 10.0, 10.7, 11.15):
        origin = Vector((x, -13.7, z))
        hit, point, _, _, obj, _ = scene.ray_cast(graph, origin, Vector((0,-1,0)), distance=1.0)
        probes.append({"from_m": list(origin), "clear": not hit, "object": obj.name if hit else None})
floors = []
for x in (.8, 1.2, 1.6):
    for y in (-13.7, -14.06, -14.55, -15.3):
        origin = Vector((x, y, 9.58))
        hit, point, _, _, obj, _ = scene.ray_cast(graph, origin, Vector((0,0,-1)), distance=1.0)
        floors.append({"xy_m":[x,y], "z_m": round(point.z, 3) if hit else None, "object": obj.name if hit else None})
(Path(__file__).parent/"studio_entry.json").write_text(json.dumps({
    "asset_sha256": hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
    "threshold_probes": probes, "floor_probes": floors,
}, indent=2)+"\n")
print("Doorway", Counter(p["object"] for p in probes))
print("Floor", Counter(p["z_m"] for p in floors))
