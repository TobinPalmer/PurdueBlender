"""Sample the modeled surface in front of the two elevator thresholds."""

import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Vector


scene = bpy.context.scene
graph = bpy.context.evaluated_depsgraph_get()
asset_hash = hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
levels = {"F1": 0.08, "F2": 4.57}
samples = {}
for floor, level in levels.items():
    probes = []
    for x in (-760.0, -760.2, -760.5, -760.8, -761.2):
        for y in (-473.9, -473.68, -473.48, -473.28, -473.06):
            hit, point, normal, _, obj, _ = scene.ray_cast(
                graph, Vector((x, y, level + 0.18)), Vector((0, 0, -1)), distance=7.5,
            )
            probes.append({"xy_m": [x, y], "surface_z_m": round(point.z, 3) if hit else None,
                           "object": obj.name if hit else None,
                           "near_threshold_elevation": bool(hit and abs(point.z - level) < 0.08 and normal.z > 0.9)})
    samples[floor] = probes

(Path(__file__).parent / "elevator_approach.json").write_text(json.dumps({
    "asset_sha256": asset_hash,
    "review_note": "Faces of the west elevator door are around x = -759.84 m. Samples extend 0.16–1.36 m in front of it across the leaf width.",
    "floor_threshold_z_m": levels,
    "probes": samples,
}, indent=2) + "\n", encoding="utf-8")
