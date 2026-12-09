import bpy
from mathutils import Vector
from collections import Counter

X0, X1, Y0, Y1 = -1500.0, -700.0, 380.0, 1200.0

cols = [c.name for c in bpy.data.collections if not c.library]
libs = [(l.name, l.filepath) for l in bpy.data.libraries]
local_mats = [m.name for m in bpy.data.materials if not m.library]
linked_mats = [m.name for m in bpy.data.materials if m.library]

print("COLS:", cols)
print("LIBS:", libs)
print("LOCAL_MATS:", local_mats)
print("LINKED_MATS_COUNT:", len(linked_mats))

total_faces = 0
mesh_oob = []
inst_oob = []
inst_counts = Counter()
bad_inst_local = []
zs_inst = []

for o in sorted([o for o in bpy.data.objects if not o.library], key=lambda x: x.name):
    if o.type == "MESH" and o.data:
        faces = len(o.data.polygons)
        total_faces += faces
        mw = o.matrix_world
        pts = [mw @ Vector(c) for c in o.bound_box]
        xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
        if min(xs) < X0 - 0.05 or max(xs) > X1 + 0.05 or min(ys) < Y0 - 0.05 or max(ys) > Y1 + 0.05:
            mesh_oob.append((o.name, round(min(xs),3), round(max(xs),3), round(min(ys),3), round(max(ys),3)))
        print(f"MESH {o.name:44s} faces={faces:6d} X=[{min(xs):8.2f},{max(xs):8.2f}] Y=[{min(ys):7.2f},{max(ys):7.2f}] Z=[{min(zs):6.3f},{max(zs):6.3f}]")
    elif o.type == "EMPTY" and o.instance_type == "COLLECTION":
        cname = o.instance_collection.name if o.instance_collection else "NONE"
        is_linked = bool(o.instance_collection and o.instance_collection.library)
        if not is_linked:
            bad_inst_local.append((o.name, cname))
        inst_counts[cname] += 1
        p = o.matrix_world.translation
        zs_inst.append(p.z)
        if p.x < X0 or p.x >= X1 or p.y < Y0 or p.y >= Y1:
            inst_oob.append((o.name, round(p.x,3), round(p.y,3)))

print("TOTAL_STATIC_FACES:", total_faces)
print("TOTAL_INSTANCES:", sum(inst_counts.values()))
print("INST_Z_RANGE:", (round(min(zs_inst), 3), round(max(zs_inst), 3)) if zs_inst else None)
print("MESH_OOB:", mesh_oob)
print("INST_OOB_COUNT:", len(inst_oob), inst_oob[:10])
print("BAD_LOCAL_INST:", bad_inst_local[:10])
