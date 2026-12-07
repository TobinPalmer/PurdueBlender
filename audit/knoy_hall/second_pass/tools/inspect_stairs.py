"""Read-only: list the mesh components (world bboxes) of the Knoy stair objects.

Usage: run_blender.py --building knoy_hall -- <asset.blend> --python inspect_stairs.py -- <out.json>
Never saves the .blend.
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


def main():
    out = sys.argv[sys.argv.index("--") + 1]
    res = {}
    for ob in sorted(bpy.data.objects, key=lambda o: o.name):
        if not ob.name.startswith("KNOY_Stair_") or ob.type != "MESH":
            continue
        me = ob.data
        M = np.array(ob.matrix_world, dtype=np.float64)
        co = np.array([tuple(v.co) for v in me.vertices], dtype=np.float64) @ M[:3, :3].T + M[:3, 3]
        comps = []
        for g in components(me):
            c = co[g]
            comps.append([[round(float(v), 3) for v in c.min(0)], [round(float(v), 3) for v in c.max(0)],
                          len(g)])
        comps.sort(key=lambda b: (b[0][2], b[0][0], b[0][1]))
        res[ob.name] = {"mesh": me.name, "materials": [m.name for m in me.materials if m],
                        "n_components": len(comps), "components": comps}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    print("inspect_stairs: %d stair objects -> %s" % (len(res), out))


main()
