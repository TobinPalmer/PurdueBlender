# lawson_hall probe (express lane, read-only): which objects of Asset_lawson_hall reach below z = 0 after a fresh
# open, measured three ways (evaluated bound box as sp_render does, original bound box as fresh_open_check does,
# evaluated mesh vertices). Never saves.
# run_blender.py --building lawson_hall --quick -- --python <this> -- <ABS asset.blend> <ABS out.json>
import sys, json
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
col = bpy.data.collections["Asset_lawson_hall"]
dg = bpy.context.evaluated_depsgraph_get()
rows = []
for o in col.all_objects:
    if o.type not in {"MESH", "CURVE", "FONT"}:
        continue
    oe = o.evaluated_get(dg)
    ze = min((oe.matrix_world @ Vector(c)).z for c in oe.bound_box)
    zo = min((o.matrix_world @ Vector(c)).z for c in o.bound_box)
    zv = None
    if o.type == "MESH":
        me = oe.to_mesh()
        if len(me.vertices):
            zv = min((oe.matrix_world @ v.co).z for v in me.vertices)
        oe.to_mesh_clear()
    if ze < -1e-4 or zo < -1e-4 or (zv is not None and zv < -1e-4):
        rows.append({"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
                     "z_eval_bbox": round(ze, 4), "z_orig_bbox": round(zo, 4), "z_eval_verts": None if zv is None else round(zv, 4),
                     "loc": [round(v, 3) for v in o.location], "dims": [round(v, 3) for v in o.dimensions],
                     "modifiers": [m.type for m in o.modifiers], "hide_render": o.hide_render, "hide_viewport": o.hide_viewport,
                     "users_collection": [c.name for c in o.users_collection]})
res = {"context_scene": bpy.context.scene.name, "scenes": [s.name for s in bpy.data.scenes],
       "n_checked": len(col.all_objects), "below": rows}
with open(argv[1], "w") as f:
    json.dump(res, f, indent=1)
print("LWSN_PROBE", len(rows))
