"""Reviewer probe: which geometry sits outside the west/east notch glazing (in the open notch volume)
at upper levels. Read-only; never saves. Writes JSON to argv[-1]."""
import bpy, sys, json
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
dg = bpy.context.evaluated_depsgraph_get()
# west notch y-ranges (between segments) and the probe band x (open notch volume, west of glazing)
boxes = {
    "west_notch_S": ((-4.6, -2.40), (-14.6, -10.5), (4.5, 20.0)),
    "west_notch_N": ((-4.6, -2.40), (9.3, 13.4), (4.5, 20.0)),
}
res = {}
for name, (xr, yr, zr) in boxes.items():
    hits = {}
    for ob in bpy.data.objects:
        if ob.type != "MESH":
            continue
        e = ob.evaluated_get(dg)
        me = e.to_mesh()
        mw = ob.matrix_world
        n = 0
        zs = []
        xs = []
        for v in me.vertices:
            p = mw @ v.co
            if xr[0] < p.x < xr[1] and yr[0] < p.y < yr[1] and zr[0] < p.z < zr[1]:
                n += 1
                zs.append(round(p.z, 2)); xs.append(round(p.x, 2))
        e.to_mesh_clear()
        if n:
            hits[ob.name] = {"n": n, "z": sorted(set(zs))[:30], "x": [min(xs), max(xs)],
                             "mats": [s.material.name for s in ob.material_slots if s.material][:4]}
    res[name] = hits
# glazing x positions in the notch: ray from far west at mid notch
sc = bpy.context.scene
for name, y in (("ray_S", -12.5), ("ray_N", 11.3)):
    rows = []
    for z in (6.0, 8.3, 8.5, 10.0, 12.3, 12.5, 14.0, 16.2, 16.4, 18.0):
        hit, loc, nor, idx, ob, mx = sc.ray_cast(dg, Vector((-20, y, z)), Vector((1, 0, 0)))
        rows.append([z, round(loc.x, 3) if hit else None, ob.name if hit else None])
    res[name] = rows
json.dump(res, open(out, "w"), indent=1)
print("PROBE done", out)
