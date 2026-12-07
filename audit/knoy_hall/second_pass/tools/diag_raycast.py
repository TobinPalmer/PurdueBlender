"""Ray-cast diagnostic: which object/material is seen at given screen points of a knoy_views.json view.
Usage (through run_blender):  <blend> --python diag_raycast.py -- <blend> <viewfile> <view> <out.json> sx,sy [sx,sy ...]
sx, sy are normalized screen coords from the top-left corner (0..1). Never saves.
"""
import bpy, sys, json, math
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:]
blend, viewfile, view, out = argv[:4]
pts = [tuple(float(x) for x in a.split(",")) for a in argv[4:]]
V = json.load(open(viewfile, encoding="utf-8"))
v = V["views"][view]
d = V.get("defaults", {})
sc = bpy.context.scene
res = v.get("res", d.get("res", 1100))
aspect = v.get("aspect", d.get("aspect", 0.62))
sc.render.resolution_x, sc.render.resolution_y = (res, int(round(res * aspect))) if aspect <= 1 else (int(round(res / aspect)), res)
cd = bpy.data.cameras.new("SP_DiagCam")
if v.get("ortho"):
    cd.type = "ORTHO"
    cd.ortho_scale = v["ortho"]
else:
    cd.lens = v.get("lens", 35)
cd.shift_x = v.get("shift_x", 0.0)
cd.shift_y = v.get("shift_y", 0.0)
c = bpy.data.objects.new("SP_DiagCam", cd)
sc.collection.objects.link(c)
c.location = v["loc"]
if "rot" in v:
    c.rotation_euler = Euler([math.radians(x) for x in v["rot"]], "XYZ")
else:
    c.rotation_euler = (Vector(v["target"]) - Vector(v["loc"])).to_track_quat("-Z", "Y").to_euler()
sc.camera = c
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
tr, br, bl, tl = [Vector(p) for p in cd.view_frame(scene=sc)]
M = c.matrix_world
res_list = []
for sx, sy in pts:
    p = tl + (tr - tl) * sx + (bl - tl) * sy
    if cd.type == "ORTHO":
        origin = M @ Vector((p.x, p.y, 0.0))
        direc = (M.to_3x3() @ Vector((0, 0, -1))).normalized()
    else:
        origin = M.translation.copy()
        direc = (M.to_3x3() @ p).normalized()
    hits = []
    o0 = origin
    for _ in range(3):
        ok, loc, nor, idx, obj, mw = sc.ray_cast(dg, o0, direc)
        if not ok:
            break
        mat = None
        try:
            oe = obj.evaluated_get(dg)
            mi = oe.data.polygons[idx].material_index
            mat = oe.material_slots[mi].material.name if oe.material_slots and oe.material_slots[mi].material else None
        except Exception as e:
            mat = "?%s" % e
        hits.append({"obj": obj.name, "mat": mat, "loc": [round(x, 3) for x in loc], "normal": [round(x, 3) for x in nor],
                     "dist": round((loc - origin).length, 3)})
        o0 = loc + direc * 0.01
    res_list.append({"sx": sx, "sy": sy, "hits": hits})
    print("DIAG", sx, sy, hits[:1])
json.dump({"view": view, "blend": blend, "points": res_list}, open(out, "w"), indent=1)
print("wrote", out)
