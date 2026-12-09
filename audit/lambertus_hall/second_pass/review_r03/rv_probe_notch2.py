"""Reviewer probe 2: vertical ray stacks through the open west-notch volume (outside the glazing) to find
any geometry that occupies it (e.g. slab or shelf edges). Read-only; never saves. JSON to argv[-1]."""
import bpy, sys, json
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
dg = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene
res = {}
PTS = [(nm, y, x) for nm, y in (("S", -12.5), ("S2", -14.0), ("M_N", 11.3), ("N2", 9.8)) for x in (-4.0, -3.5, -3.0, -2.6, -2.45)]
PTS += [(nm, y, x) for nm, y in (("ES", -12.5), ("EN", 11.3)) for x in (18.7, 18.8, 18.9, 19.0, 19.3, 20.0)]
for nm, y, x in PTS:
    if True:
        hits = []
        o = Vector((x, y, 25.0))
        for _ in range(40):
            h, loc, nor, idx, ob, mx = sc.ray_cast(dg, o, Vector((0, 0, -1)))
            if not h:
                break
            hits.append([round(loc.z, 3), ob.name, ob.material_slots[0].material.name if ob.material_slots and ob.material_slots[0].material else None])
            o = loc + Vector((0, 0, -0.002))
        res[f"{nm} x{x}"] = hits
json.dump(res, open(out, "w"), indent=1)
print("PROBE2 done")

