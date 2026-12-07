# Probe faces and camera rays around a region of math_sciences (read-only; never saves).
# Usage (via run_blender.py): -- <blend> --python probe_faces.py -- <ABS out json>
import bpy, sys, json
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[-1]
dg = bpy.context.evaluated_depsgraph_get()
col = bpy.data.collections["Asset_math_sciences"]
res = {"faces_y13_35": [], "faces_x_m5_55": [], "rays": []}


def mname(o, i):
    ms = o.material_slots
    return ms[i].material.name if i < len(ms) and ms[i].material else None

for o in col.all_objects:
    if o.type != "MESH" or o.hide_render:
        continue
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    M = oe.matrix_world
    N3 = M.to_3x3().inverted().transposed()
    for p in me.polygons:
        c = M @ p.center
        n = (N3 @ p.normal).normalized()
        mat = mname(o, p.material_index)
        rec = {"obj": o.name, "mat": mat, "c": [round(v, 3) for v in c], "n": [round(v, 2) for v in n], "area": round(p.area, 3)}
        if abs(c.y - 13.35) < 0.03 and -5.7 < c.x < -2.3 and c.z < 3.3:
            res["faces_y13_35"].append(rec)
        if abs(c.x + 5.55) < 0.03 and 11.8 < c.y < 13.5 and c.z < 3.3:
            res["faces_x_m5_55"].append(rec)
    oe.to_mesh_clear()
cam = Vector((-12.0, 20.0, 1.7))
for tx in (-5.3, -4.8, -4.0, -3.2, -2.7):
    for tz in (0.8, 2.0):
        t = Vector((tx, 13.35, tz))
        d = (t - cam).normalized()
        hit, loc, nor, idx, ob, mw = bpy.context.scene.ray_cast(dg, cam, d)
        r = {"target": [tx, 13.35, tz], "hit": hit}
        if hit:
            mat = None
            try:
                oe = ob.evaluated_get(dg)
                pm = oe.data.polygons[idx].material_index
                mat = mname(ob, pm)
            except Exception as e:
                mat = "err %s" % e
            r.update({"obj": ob.name, "loc": [round(v, 3) for v in loc], "nor": [round(v, 2) for v in nor], "mat": mat,
                      "facing_cam": (nor.dot(-d) > 0)})
        res["rays"].append(r)
json.dump(res, open(out, "w"), indent=1)
print("PROBE_OK", len(res["faces_y13_35"]), len(res["faces_x_m5_55"]))
