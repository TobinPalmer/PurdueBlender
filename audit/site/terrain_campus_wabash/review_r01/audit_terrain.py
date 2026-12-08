import bpy, json
from mathutils import Vector

cols = [c.name for c in bpy.data.collections if not c.library]
libs = [(l.name, l.filepath) for l in bpy.data.libraries]
local_mats = [m.name for m in bpy.data.materials if not m.library]
linked_mats = [(m.name, m.library.filepath) for m in bpy.data.materials if m.library]

print("COLS:", cols)
print("LIBS:", libs)
print("LOCAL_MATS:", local_mats)
print("LINKED_MATS_COUNT:", len(linked_mats))

total_faces = 0
for o in sorted([o for o in bpy.data.objects if not o.library], key=lambda x: x.name):
    if o.type == "MESH" and o.data:
        faces = len(o.data.polygons)
        total_faces += faces
        mw = o.matrix_world
        pts = [mw @ Vector(c) for c in o.bound_box]
        xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
        mats = [m.name + ("(L)" if m and m.library else "(LOCAL)") for m in o.data.materials]
        print(f"OBJ {o.name:34s} faces={faces:6d} X=[{min(xs):7.1f},{max(xs):7.1f}] Y=[{min(ys):7.1f},{max(ys):7.1f}] Z=[{min(zs):6.2f},{max(zs):6.2f}] mats={mats}")
print("TOTAL_FACES:", total_faces)
