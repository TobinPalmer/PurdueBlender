"""Check modeled floor continuity at the two ends of connector 1023."""
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Vector

scene = bpy.context.scene
depsgraph = bpy.context.evaluated_depsgraph_get()
origin = Vector((-33.664155767518345, 13.689118456048618, 0))
u = Vector((0.7733475922121757, 0.6339822565495271, 0))
v = Vector((0.6339822565495271, -0.7733475922121757, 0))
up = Vector((0, 0, 1))

def sample(a, b, z, direction, distance):
    p = origin + a * u + b * v + z * up
    hit, location, _normal, _face, obj, _matrix = scene.ray_cast(depsgraph, p, direction, distance=distance)
    return {"z": round(location.z, 3), "object": obj.name} if hit else None

samples = []
for b in (11.7, 12.6, 13.3, 14.2, 14.9, 15.8, 18.9, 19.7, 20.5):
    floor = sample(42.35, b, 5.9, -up, 2.7)
    samples.append({"v": b, "floor": floor})
assert all(row["floor"] is not None for row in samples)
heights = [row["floor"]["z"] for row in samples]
assert all(a <= b for a, b in zip(heights, heights[1:]))
assert 1.50 < heights[-1] - heights[0] < 1.60

seam = [{"u": a, "v": b, "floor": sample(a, b, 5.9, -up, 2.7)}
        for a in (40.8, 42.35, 42.95) for b in (19.40, 19.48, 19.52, 19.55, 19.58, 19.62)]

opening = [{"u": a, "z": z, "collision": sample(a, 19.3, z, v, .6)}
           for a in (40.8, 42.4, 42.95) for z in (5.4, 6.35, 6.90)]
assert all(row["collision"] is None for row in opening)
out = {"asset_sha256": hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
       "modeled_rise_m": round(heights[-1] - heights[0], 3), "floor_samples": samples,
       "opening_rays": opening, "doorway_seam_samples": seam}
Path(__file__).with_name("connector_probe.json").write_text(json.dumps(out, indent=2))
