"""Knoy Hall r02 checks (read-only; never saves): asset min z, vertices of every object
inside the W_N alcove, porch and ENT/SED recess volumes, and the first ray hits into them.
Usage (through run_blender):
    --python inspect_r02_checks.py -- <blend> <dir of build_knoy_hall_geometry.py> <out.json>
"""
import hashlib
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
blend, gdir, out = argv[:3]
bpy.ops.wm.open_mainfile(filepath=blend)
sys.path.insert(0, gdir)
import build_knoy_hall_geometry as G  # noqa: E402

coll = bpy.data.collections["Asset_knoy_hall"]
obs = [o for o in coll.all_objects if o.type == "MESH"]


def axes(face):
    a, b = G.FACE_LINES[face]
    A, B = G.P[a], G.P[b]
    L = math.hypot(B[0] - A[0], B[1] - A[1])
    d = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
    return A, d, (d[1], -d[0]), L


W = {}
zmin = ["", 1e9]
for o in obs:
    me = o.data
    n = len(me.vertices)
    if n == 0:
        continue
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    M = np.array(o.matrix_world)
    w = co @ M[:3, :3].T + M[:3, 3]
    W[o.name] = w
    z = float(w[:, 2].min())
    if z < zmin[1]:
        zmin = [o.name, round(z, 4)]

ent = next(o for o in G.openings() if o["kind"] == "entrance")
f1 = G.FFL[1]
zs = G.FASCIA_Z[0]
vols = {
    "alcove_W_N": ("W_N", ent["u0"] + 0.05, ent["u1"] - 0.05, 0.05, G.ALCOVE_DEP - 0.05,
                   f1 + 0.05, G.ALCOVE_HEAD_Z - 0.05),
    "porch_ENT": ("ENT", G.PORCH_U0 + 0.35, 10.7, 0.05, G.STORE_DEP - 0.08, f1 + 0.05, zs - 0.05),
    "recess_SED": ("SED", G.RECESS_SED_U0 + 0.05, axes("SED")[3] - 0.6, 0.05, G.RECESS_DEP - 0.05,
                   0.05, zs - 0.05),
    "recess_ENT": ("ENT", 0.6, G.RECESS_ENT_U1 - 0.05, 0.05, G.RECESS_DEP - 0.05, 0.05, zs - 0.05),
}
inside = {}
for key, (face, u0, u1, d0, d1, z0, z1) in vols.items():
    A, d, ni, _ = axes(face)
    res = {}
    for nm, w in W.items():
        px, py = w[:, 0] - A[0], w[:, 1] - A[1]
        u = px * d[0] + py * d[1]
        dp = px * ni[0] + py * ni[1]
        m = (u > u0) & (u < u1) & (dp > d0) & (dp < d1) & (w[:, 2] > z0) & (w[:, 2] < z1)
        k = int(m.sum())
        if k:
            res[nm] = k
    inside[key] = dict(sorted(res.items(), key=lambda kv: -kv[1]))

sc = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()


def ray(face, u, z, start=-8.0):
    A, d, ni, _ = axes(face)
    o = Vector((A[0] + d[0] * u + ni[0] * start, A[1] + d[1] * u + ni[1] * start, z))
    ok, loc, nor, idx, ob, mw = sc.ray_cast(dg, o, Vector((ni[0], ni[1], 0.0)))
    if not ok:
        return {"u": u, "z": z, "hit": None}
    oe = ob.evaluated_get(dg)
    mi = oe.data.polygons[idx].material_index
    mat = oe.material_slots[mi].material.name if mi < len(oe.material_slots) and oe.material_slots[mi].material else None
    dep = (loc.x - A[0]) * ni[0] + (loc.y - A[1]) * ni[1]
    return {"u": u, "z": z, "hit": ob.name, "mat": mat, "depth": round(dep, 3)}


rays = {
    "alcove_W_N": [ray("W_N", ent["u0"] + (ent["u1"] - ent["u0"]) * t, z)
                   for t in (0.1, 0.3, 0.5, 0.7, 0.9) for z in (0.8, 1.6, 2.4)],
    "porch_ENT": [ray("ENT", u, z) for u in (6.3, 7.4, 8.5, 9.6, 10.5) for z in (1.3, 2.2, 3.1)],
    "recess_SED": [ray("SED", u, z) for u in (3.5, 6.5, 9.5, 12.5) for z in (1.2, 2.5)],
    "recess_ENT": [ray("ENT", u, z) for u in (0.8, 2.0, 3.3) for z in (1.2, 2.5)],
}
h = hashlib.sha256()
with open(blend, "rb") as f:
    for chunk in iter(lambda: f.read(1 << 20), b""):
        h.update(chunk)
res = {"blend": blend, "sha256": h.hexdigest(), "bytes": os.path.getsize(blend),
       "objects": len(list(coll.all_objects)), "mesh_objects": len(obs), "min_z": zmin,
       "volumes": {k: list(v) for k, v in vols.items()}, "inside": inside, "rays": rays}
with open(out, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1)
print("INSPECT_R02 min_z", zmin, "objects", res["objects"], "->", out)
