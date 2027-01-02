"""BCC hall 127: 102 seats in six columns (14,16,18,18,18,18) as the first-floor plan draws them, facing the east stage.
usage: python patch_hall_seats.py in.blend out.blend"""
import sys, bpy
from mathutils import Vector, Matrix
src, dst = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=src, load_ui=False)
seats = [o for o in bpy.data.objects if "Hall seat" in o.name]
s = seats[0]; P = [s.matrix_world @ Vector(c) for c in s.bound_box]
c0 = Vector((sum(p.x for p in P)/8, sum(p.y for p in P)/8, 0)); base = s.matrix_world.copy(); new = []
for i, n in enumerate((14, 16, 18, 18, 18, 18)):
    for j in range(n):
        # plan column/row positions; whole block 0.45 m east so column A clears the modelled west wall
        x = -15.98 + (664.3 + 20.3*i - 163)*.0478 + .45
        y = 13.4 - (83.4 + 11.43*j - 40)*.0478
        o = s.copy(); s.users_collection[0].objects.link(o)
        o.matrix_world = Matrix.Translation(Vector((x, y, 0)) - c0) @ base
        new.append((o, f"BCC \u2022 Hall seat {'ABCDEF'[i]}{j+1}"))
for o in seats: bpy.data.objects.remove(o)
for o, name in new: o.name = name
bpy.ops.wm.save_as_mainfile(filepath=dst, copy=True, compress=True)
print("seats", len(new))
