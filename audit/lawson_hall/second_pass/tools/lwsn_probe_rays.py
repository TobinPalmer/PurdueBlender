# lawson_hall probe (express lane, read-only, never saves): ray hits and region object lists used to diagnose
# r02 review findings before the r03 edits.
# run_blender.py --building lawson_hall --quick -- --python <this> -- <ABS asset.blend> <ABS out.json>
import sys, json
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
scene = bpy.context.scene
col = bpy.data.collections["Asset_lawson_hall"]
dg = bpy.context.evaluated_depsgraph_get()

def hit(o, d):
    r = scene.ray_cast(dg, Vector(o), Vector(d))
    if not r[0]:
        return None
    ob = r[4]; mat = None
    try:
        oe = ob.evaluated_get(dg); mi = oe.data.polygons[r[3]].material_index
        mat = oe.material_slots[mi].material.name if oe.material_slots and oe.material_slots[mi].material else None
    except Exception:
        pass
    return {"obj": ob.name, "mat": mat, "loc": [round(v, 3) for v in r[1]], "nrm": [round(v, 2) for v in r[2]]}

def wbb(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [round(min(c.x for c in cs), 3), round(max(c.x for c in cs), 3), round(min(c.y for c in cs), 3),
            round(max(c.y for c in cs), 3), round(min(c.z for c in cs), 3), round(max(c.z for c in cs), 3)]

def region(x0, x1, y0, y1, z0, z1):
    out = []
    for o in col.all_objects:
        if o.type not in {"MESH", "CURVE", "FONT"}:
            continue
        b = wbb(o)
        if b[0] < x1 and b[1] > x0 and b[2] < y1 and b[3] > y0 and b[4] < z1 and b[5] > z0:
            out.append({"name": o.name, "bb": b, "hide_render": o.hide_render, "hide_viewport": o.hide_viewport,
                        "parent": o.parent.name if o.parent else None, "nverts": len(o.data.vertices) if o.type == "MESH" else None})
    return out

res = {"asset": argv[0]}
# A: SE terrace, rays straight down
A = []
for i in range(13):
    for j in range(13):
        x, y = 4.0 + i * 1.0, -43.0 + j * 1.0
        h = hit((x, y, 60.0), (0, 0, -1))
        A.append([x, y, h["obj"] if h else None, h["mat"] if h else None, h["loc"][2] if h else None, h["nrm"][2] if h else None])
res["A_terrace_down"] = A
# B: north bump, rays from the north toward -y
B = {}
for i in range(25):
    for k in range(57):
        x, z = -4.0 + i * 0.25, 2.0 + k * 0.25
        h = hit((x, 60.0, z), (0, -1, 0))
        if h is None:
            continue
        key = h["obj"] + " | " + str(h["mat"])
        e = B.setdefault(key, {"n": 0, "x": [99, -99], "y": [99, -99], "z": [99, -99]})
        e["n"] += 1
        for a, v in (("x", x), ("y", h["loc"][1]), ("z", z)):
            e[a][0] = round(min(e[a][0], v), 3); e[a][1] = round(max(e[a][1], v), 3)
res["B_north_bump_from_north"] = B
# C/D/E: objects in regions
res["C_north_bump_objects"] = region(-3.6, 1.6, 40.2, 44.0, 0.5, 16.5)
res["D_commons_L2_objects"] = region(8.0, 17.5, -19.6, -0.7, 4.3, 6.6)
res["E_terrace_objects"] = region(4.6, 15.0, -42.5, -32.3, 9.0, 11.5)
with open(argv[1], "w") as f:
    json.dump(res, f, indent=0)
print("LWSN_PROBE_RAYS_OK", len(res["C_north_bump_objects"]), len(res["D_commons_L2_objects"]), len(res["E_terrace_objects"]))
