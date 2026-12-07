"""Coplanar overlapping-face check (same plane, same facing, overlapping area) for Asset_peirce_hall.

Coincident coplanar faces render as black / speckled patches in Cycles (shadow rays hit the twin face).
Two modes in one file:
  * inside Blender (via run_blender.py, read-only, never saves):
        <asset.blend> --python coplanar_check.py -- export <faces.json>
  * system Python (shapely):
        python coplanar_check.py analyze <faces.json> <report.json>
"""
import json
import sys

try:
    import bpy  # noqa: F401
    IN_BLENDER = True
except ImportError:
    IN_BLENDER = False


def export(out):
    import bpy
    col = bpy.data.collections["Asset_peirce_hall"]
    dg = bpy.context.evaluated_depsgraph_get()
    data = []
    for o in col.all_objects:
        if o.type != "MESH" or o.hide_render:
            continue
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        mw = oe.matrix_world
        nm = mw.to_3x3().inverted().transposed()
        vs = [mw @ v.co for v in me.vertices]
        mats = [m.name if m else None for m in me.materials]
        for p in me.polygons:
            n = (nm @ p.normal).normalized()
            data.append([o.name, [round(c, 4) for c in n],
                         [[round(vs[i].x, 4), round(vs[i].y, 4), round(vs[i].z, 4)] for i in p.vertices],
                         mats[p.material_index] if mats else None])
        oe.to_mesh_clear()
    with open(out, "w") as f:
        json.dump(data, f)
    print("FACES", len(data))


def analyze(src, out):
    from collections import defaultdict
    from shapely.geometry import Polygon
    from shapely.strtree import STRtree
    data = json.load(open(src))
    groups = defaultdict(list)
    for obj, n, vs, mat in data:
        if len(vs) < 3:
            continue
        d = sum(n[i] * vs[0][i] for i in range(3))
        key = (round(n[0], 2), round(n[1], 2), round(n[2], 2), round(d, 3))
        groups[key].append((obj, vs, mat))
    hits = []
    for key, faces in groups.items():
        if len(faces) < 2:
            continue
        ax = max(range(3), key=lambda i: abs(key[i]))
        keep = [i for i in range(3) if i != ax]
        polys = []
        for obj, vs, mat in faces:
            pg = Polygon([(v[keep[0]], v[keep[1]]) for v in vs])
            if not pg.is_valid:
                pg = pg.buffer(0)
            polys.append(pg)
        tree = STRtree(polys)
        for i, pg in enumerate(polys):
            if pg.area < 1e-6:
                continue
            for j in tree.query(pg):
                j = int(j)
                if j <= i or polys[j].area < 1e-6:
                    continue
                try:
                    a = pg.intersection(polys[j]).area
                except Exception:
                    continue
                if a > 1e-4:
                    c = pg.intersection(polys[j]).centroid
                    cen = [0.0, 0.0, 0.0]
                    cen[keep[0]], cen[keep[1]] = round(c.x, 3), round(c.y, 3)
                    cen[ax] = round(key[3] / key[ax], 3) if abs(key[ax]) > 1e-6 else None
                    hits.append({"objects": [faces[i][0], faces[j][0]], "materials": [faces[i][2], faces[j][2]],
                                 "area_m2": round(a, 5), "normal": list(key[:3]), "centroid": cen})
    hits.sort(key=lambda h: -h["area_m2"])
    ext = [h for h in hits if any(o.startswith("Peirce2") for o in h["objects"])]
    summ = defaultdict(lambda: [0, 0.0])
    for h in ext:
        k = " | ".join(sorted(set(h["objects"])))
        summ[k][0] += 1
        summ[k][1] += h["area_m2"]
    rep = {"faces": len(data), "hits_total": len(hits), "hits_exterior": len(ext),
           "exterior_by_object_pair": {k: {"count": v[0], "area_m2": round(v[1], 4)} for k, v in
                                       sorted(summ.items(), key=lambda kv: -kv[1][1])},
           "exterior_hits": ext[:400], "interior_only_hits_sample": [h for h in hits if h not in ext][:60]}
    with open(out, "w") as f:
        json.dump(rep, f, indent=1)
    print("FACES", len(data), "HITS", len(hits), "EXTERIOR_HITS", len(ext))
    for k, v in list(rep["exterior_by_object_pair"].items())[:40]:
        print("PAIR", v["count"], v["area_m2"], k)
    for h in ext[:40]:
        print("HIT", h["area_m2"], h["normal"], h["centroid"], h["objects"], h["materials"])


if IN_BLENDER:
    argv = sys.argv[sys.argv.index("--") + 1:]
    export(argv[1])
else:
    if sys.argv[1] == "analyze":
        analyze(sys.argv[2], sys.argv[3])
