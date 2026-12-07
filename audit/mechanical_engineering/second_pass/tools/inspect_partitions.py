"""Inspect first-pass partition objects in the saved asset (read-only; never saves)."""
import bpy

rows = []
for ob in bpy.data.objects:
    if not ob.name.startswith(("ME_Slide12_Partition", "ME_Official_")):
        continue
    vs = [ob.matrix_world @ v.co for v in ob.data.vertices] if ob.type == "MESH" else []
    zmin = round(min(v.z for v in vs), 3) if vs else None
    rows.append((ob.name, [c.name for c in ob.users_collection], ob.parent.name if ob.parent else None,
                 tuple(round(x, 3) for x in ob.location), tuple(round(x, 3) for x in ob.delta_location),
                 [c.type for c in ob.constraints], bool(ob.animation_data), [m.type for m in ob.modifiers],
                 round(ob.matrix_world.translation.z, 3), zmin, ob.data.name if ob.data else None,
                 ob.data.users if ob.data else None))
for r in sorted(rows)[:12] + sorted(rows)[-6:]:
    print("PART", r)
print("PART_COUNT", len(rows))
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
low = []
for ob in bpy.data.objects:
    if ob.name.startswith("ME_Slide12_Partition") and ob.type == "MESH":
        e = ob.evaluated_get(dg)
        z = min((e.matrix_world @ v.co).z for v in ob.data.vertices)
        if z < -1e-4:
            low.append((ob.name, round(z, 3), round(ob.matrix_world.translation.z, 3)))
print("PART_LOW_AFTER_UPDATE", len(low), low[:4])
