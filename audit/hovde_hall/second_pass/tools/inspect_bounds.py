"""Per-group world-space extents of Asset_hovde_hall in the building frame (u, v, z), from mesh vertices.

blender -b <asset.blend> --python inspect_bounds.py -- <out.json>
Groups = object name without a numeric suffix, cut to its first three '_' fields. Also lists meshes below z = 0.
"""
import json
import re
import sys

import bpy

U = (-0.6334, 0.7738)
V = (0.7738, 0.6334)
out = sys.argv[sys.argv.index("--") + 1:][0]
coll = bpy.data.collections["Asset_hovde_hall"]
groups, low, tot = {}, [], [1e9, -1e9, 1e9, -1e9, 1e9, -1e9]
for o in coll.all_objects:
    if o.type != "MESH" or not len(o.data.vertices):
        continue
    mw = o.matrix_world
    pts = [mw @ v.co for v in o.data.vertices]
    us = [p.x * U[0] + p.y * U[1] for p in pts]
    vs = [p.x * V[0] + p.y * V[1] for p in pts]
    zs = [p.z for p in pts]
    e = [min(us), max(us), min(vs), max(vs), min(zs), max(zs)]
    key = "_".join(re.sub(r"[_.]?\d+$", "", o.name).split("_")[:3])
    g = groups.setdefault(key, [1e9, -1e9, 1e9, -1e9, 1e9, -1e9, 0])
    for i in range(6):
        g[i] = min(g[i], e[i]) if i % 2 == 0 else max(g[i], e[i])
        tot[i] = min(tot[i], e[i]) if i % 2 == 0 else max(tot[i], e[i])
    g[6] += 1
    if e[4] < -0.001:
        zl = sorted(set(round(z, 3) for z in zs if z < -0.001))[:6]
        low.append({"name": o.name, "zmin": round(e[4], 3), "below_zero_levels": zl,
                    "uv": [round(x, 2) for x in e[:4]]})
res = {"asset": bpy.data.filepath, "total_uvz": [round(x, 3) for x in tot],
       "groups": {k: [round(x, 3) for x in g[:6]] + [g[6]] for k, g in sorted(groups.items())}, "below_zero": low}
with open(out, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1)
print("INSPECT total_uvz", res["total_uvz"], "below_zero", len(low))
