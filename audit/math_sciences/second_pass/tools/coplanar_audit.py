# Coplanar-overlap audit for math_sciences (read-only; never saves). Overlapping coplanar faces render black in
# Cycles (secondary rays from one face hit the other at t~0). Reports axis-aligned face pairs (any objects) on the same
# plane (1 mm) whose rectangles overlap by more than MIN_AREA.
# Usage (via run_blender.py): -- <blend> --python coplanar_audit.py -- [min_area_m2] <ABS out json>
import bpy, sys, json
from collections import defaultdict

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[-1]
MIN_AREA = float(argv[0]) if len(argv) > 1 else 0.01
dg = bpy.context.evaluated_depsgraph_get()
col = bpy.data.collections["Asset_math_sciences"]
groups = defaultdict(list)  # (axis, plane_mm) -> [(u0,u1,v0,v1,obj,mat,sign)]
nf = 0
for o in col.all_objects:
    if o.type != "MESH" or o.hide_render:
        continue
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    M = oe.matrix_world
    N3 = M.to_3x3().inverted().transposed()
    vw = [M @ v.co for v in me.vertices]
    ms = o.material_slots
    for p in me.polygons:
        n = (N3 @ p.normal)
        if n.length < 1e-9:
            continue
        n.normalize()
        ax = max(range(3), key=lambda i: abs(n[i]))
        if abs(abs(n[ax]) - 1.0) > 1e-3:
            continue
        pts = [vw[i] for i in p.vertices]
        a, b = [i for i in range(3) if i != ax]
        u = [q[a] for q in pts]
        v = [q[b] for q in pts]
        if p.area < MIN_AREA:
            continue
        pl = round(sum(q[ax] for q in pts) / len(pts) * 1000)
        mat = ms[p.material_index].material.name if p.material_index < len(ms) and ms[p.material_index].material else None
        groups[(ax, pl)].append((min(u), max(u), min(v), max(v), o.name, mat, 1 if n[ax] > 0 else -1, p.area))
        nf += 1
    oe.to_mesh_clear()
pairs = []
for (ax, pl), fs in groups.items():
    if len(fs) < 2:
        continue
    fs.sort(key=lambda f: f[0])
    for i in range(len(fs)):
        fi = fs[i]
        for j in range(i + 1, len(fs)):
            fj = fs[j]
            if fj[0] >= fi[1] - 1e-4:
                break
            du = min(fi[1], fj[1]) - max(fi[0], fj[0])
            dv = min(fi[3], fj[3]) - max(fi[2], fj[2])
            if du > 1e-3 and dv > 1e-3 and du * dv > MIN_AREA:
                # rectangles' bbox overlap; only trust when both faces are near-rectangular (area ~ bbox area)
                ri = fi[7] / max(1e-9, (fi[1] - fi[0]) * (fi[3] - fi[2]))
                rj = fj[7] / max(1e-9, (fj[1] - fj[0]) * (fj[3] - fj[2]))
                pairs.append({"axis": "xyz"[ax], "plane": pl / 1000.0, "overlap_m2": round(du * dv, 3),
                              "a": [fi[4], fi[5], fi[6], [round(x, 3) for x in fi[:4]], round(ri, 2)],
                              "b": [fj[4], fj[5], fj[6], [round(x, 3) for x in fj[:4]], round(rj, 2)]})
pairs.sort(key=lambda p: -p["overlap_m2"])
summ = defaultdict(float)
for p in pairs:
    summ[" | ".join(sorted([p["a"][0], p["b"][0]]))] += p["overlap_m2"]
json.dump({"faces": nf, "pairs_total": len(pairs), "by_object_pair": dict(sorted(summ.items(), key=lambda kv: -kv[1])),
           "pairs": pairs[:400]}, open(out, "w"), indent=1)
print("COPLANAR_OK faces", nf, "pairs", len(pairs))
