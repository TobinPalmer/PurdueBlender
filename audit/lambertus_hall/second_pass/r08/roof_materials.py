import sys
import bpy, json
from mathutils import Vector

s = bpy.context.scene
d = bpy.context.evaluated_depsgraph_get()
cam = Vector((-21, 100, 24))
rows = []
for x in (-1, 1, 3, 5, 7):
    for y in (35.65, 35.5, 35.3, 35.1, 34.9, 34.7, 34.5):
        target = Vector((x, y, 8.92))
        v = target - cam
        hit, loc, n, idx, obj, m = s.ray_cast(
            d, cam, v.normalized(), distance=v.length + 2
        )
        if hit:
            eo = obj.evaluated_get(d)
            mesh = eo.to_mesh()
            face = mesh.polygons[idx]
            mat = (
                mesh.materials[face.material_index]
                if face.material_index < len(mesh.materials)
                else None
            )
            rows.append(
                [x, y, obj.name, mat.name if mat else None, [round(k, 3) for k in loc]]
            )
            eo.to_mesh_clear()
open(sys.argv[sys.argv.index("--") + 1], "w").write(json.dumps(rows, indent=2))
print(json.dumps(rows))
