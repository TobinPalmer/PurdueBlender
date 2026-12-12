import sys
import bpy, json
from mathutils import Vector

s = bpy.context.scene
d = bpy.context.evaluated_depsgraph_get()
cam = Vector((-21, 100, 24))
rows = []
for x in (-1, 1, 3, 5, 7):
    for y in (35.65, 35.5, 35.3, 35.1, 34.9):
        target = Vector((x, y, 8.92))
        v = target - cam
        hit, loc, n, idx, obj, m = s.ray_cast(
            d, cam, v.normalized(), distance=v.length + 2
        )
        rows.append(
            {
                "target": [x, y, 8.92],
                "hit": obj.name if hit else None,
                "location": [round(k, 3) for k in loc] if hit else None,
            }
        )
open(sys.argv[sys.argv.index("--") + 1], "w").write(json.dumps(rows, indent=2))
print(json.dumps(rows))
