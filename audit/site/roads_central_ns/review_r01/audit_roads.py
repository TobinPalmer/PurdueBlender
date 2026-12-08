import bpy
from mathutils import Vector
from collections import Counter

cols = [c.name for c in bpy.data.collections if not c.library]
libs = [(l.name, l.filepath) for l in bpy.data.libraries]
local_mats = [m.name for m in bpy.data.materials if not m.library]
linked_mats = [m.name for m in bpy.data.materials if m.library]

print("COLS:", cols)
print("LIBS:", libs)
print("LOCAL_MATS:", local_mats)
print("LINKED_MATS_COUNT:", len(linked_mats))

total_faces = 0
inst_counts = Counter()
inst_z_range = {}
raw_non_mesh = 0
for o in sorted([o for o in bpy.data.objects if not o.library], key=lambda x: x.name):
    if o.type == "MESH" and o.data:
        faces = len(o.data.polygons)
        total_faces += faces
        mw = o.matrix_world
        pts = [mw @ Vector(c) for c in o.bound_box]
        zs = [p.z for p in pts]
        mats = [m.name + ("(L)" if m and m.library else "(LOCAL)") for m in o.data.materials]
        print(f"MESH {o.name:34s} faces={faces:6d} Z=[{min(zs):7.4f},{max(zs):7.4f}] mats={mats}")
    elif o.type == "EMPTY" and o.instance_type == "COLLECTION":
        cname = o.instance_collection.name if o.instance_collection else "NONE"
        is_linked = bool(o.instance_collection and o.instance_collection.library)
        key = f"{cname}({'L' if is_linked else 'LOCAL'})"
        inst_counts[key] += 1
        z = round(o.matrix_world.translation.z, 4)
        lo, hi = inst_z_range.get(key, (z, z))
        inst_z_range[key] = (min(lo, z), max(hi, z))
print("TOTAL_STATIC_FACES:", total_faces)
print("TOTAL_INSTANCES:", sum(inst_counts.values()))
for k, cnt in sorted(inst_counts.items()):
    print(f"INST {k:38s} count={cnt:4d} Z_range={inst_z_range[k]}")
