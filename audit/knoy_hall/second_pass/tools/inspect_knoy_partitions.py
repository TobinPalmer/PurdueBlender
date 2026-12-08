"""Read-only inspection (express lane): dump every partition component of a Knoy asset.

Usage: run_blender.py --building knoy_hall -- <asset.blend> --python inspect_knoy_partitions.py -- <out.json>
For each KNOY_Ground_TracePartition* and KNOY_L*_TypicalPlan_InteriorPartitions object it writes one
record per connected mesh component: vertex count, world z range, world xy bbox, and the principal-axis
segment a-b with its thickness t (PCA of the xy vertices). Never saves the .blend.
"""
import json
import sys

import bpy
import numpy as np


def components(me):
    n = len(me.vertices)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for e in me.edges:
        a, b = find(e.vertices[0]), find(e.vertices[1])
        if a != b:
            parent[a] = b
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())


def r3(v):
    return [round(float(x), 3) for x in v]


out_path = sys.argv[sys.argv.index("--") + 1]
res = {"blend": bpy.data.filepath, "objects": {}}
for ob in sorted(bpy.data.objects, key=lambda o: o.name):
    if ob.type != "MESH":
        continue
    if not (ob.name.startswith("KNOY_Ground_TracePartition") or "TypicalPlan_InteriorPartitions" in ob.name):
        continue
    me = ob.data
    M = np.array(ob.matrix_world, dtype=float)
    co = np.array([tuple(v.co) for v in me.vertices], dtype=float)
    W = co @ M[:3, :3].T + M[:3, 3]
    items = []
    for g in components(me):
        P = W[g]
        xy = P[:, :2]
        c = xy.mean(axis=0)
        rec = {"n": len(g), "z": r3([P[:, 2].min(), P[:, 2].max()]),
               "bb": r3([xy[:, 0].min(), xy[:, 1].min(), xy[:, 0].max(), xy[:, 1].max()])}
        if len(g) >= 2:
            _, _, vt = np.linalg.svd(xy - c, full_matrices=False)
            d = vt[0]
            t = (xy - c) @ d
            nrm = np.array([-d[1], d[0]])
            w = (xy - c) @ nrm
            rec["a"] = r3(c + d * t.min())
            rec["b"] = r3(c + d * t.max())
            rec["t"] = round(float(w.max() - w.min()), 3)
        items.append(rec)
    res["objects"][ob.name] = items
with open(out_path, "w") as f:
    json.dump(res, f, indent=0)
print("inspect_knoy_partitions: %d objects -> %s" % (len(res["objects"]), out_path))
