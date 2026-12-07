"""Find exactly coplanar, same-facing, overlapping faces (black-patch risk in Cycles).

usage: python coplanar_analyze.py <faces.json from coplanar_export.py> <report.json> [--ground -0.02,-4.38]
The optional ground planes are the render scripts' ground planes (upward faces), so upward asset faces
lying exactly on them are reported too.
"""
import collections
import json
import math
import sys

from shapely.geometry import Polygon
from shapely.strtree import STRtree

src, dst = sys.argv[1], sys.argv[2]
grounds = []
if "--ground" in sys.argv:
    grounds = [float(v) for v in sys.argv[sys.argv.index("--ground") + 1].split(",")]
d = json.load(open(src))
objs, faces = d["objects"], d["faces"]
for gz in grounds:
    objs.append({"name": f"GROUND({gz})", "mats": ["ground"]})
    faces.append([len(objs) - 1, 0, 0.0, 0.0, 1.0, gz,
                  [[-200, -200, gz], [300, -200, gz], [300, 300, gz], [-200, 300, gz]]])


def basis(n):
    a = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
    u = (n[1] * a[2] - n[2] * a[1], n[2] * a[0] - n[0] * a[2], n[0] * a[1] - n[1] * a[0])
    lu = math.sqrt(sum(x * x for x in u))
    u = tuple(x / lu for x in u)
    v = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
    return u, v


groups = collections.defaultdict(list)
for i, f in enumerate(faces):
    groups[(round(f[2], 3), round(f[3], 3), round(f[4], 3))].append(i)
pairs = collections.defaultdict(lambda: {"count": 0, "area": 0.0, "max_area": 0.0, "at": None})
tol = 2e-4
for key, idx in groups.items():
    if len(idx) < 2:
        continue
    idx.sort(key=lambda i: faces[i][5])
    clusters, cur = [], [idx[0]]
    for i in idx[1:]:
        if faces[i][5] - faces[cur[-1]][5] <= tol:
            cur.append(i)
        else:
            clusters.append(cur)
            cur = [i]
    clusters.append(cur)
    u, v = basis(key)
    for cl in clusters:
        if len(cl) < 2:
            continue
        polys, ids = [], []
        for i in cl:
            pts = [(p[0] * u[0] + p[1] * u[1] + p[2] * u[2], p[0] * v[0] + p[1] * v[1] + p[2] * v[2]) for p in faces[i][6]]
            if len(pts) < 3:
                continue
            pg = Polygon(pts)
            if not pg.is_valid:
                pg = pg.buffer(0)
            if pg.area < 1e-6:
                continue
            polys.append(pg)
            ids.append(i)
        if len(polys) < 2:
            continue
        tree = STRtree(polys)
        for a, pa in enumerate(polys):
            for b in tree.query(pa):
                b = int(b)
                if b <= a:
                    continue
                inter = pa.intersection(polys[b])
                ar = inter.area
                if ar < 1e-4:
                    continue
                fa, fb = faces[ids[a]], faces[ids[b]]
                ka = (objs[fa[0]]["name"], (objs[fa[0]]["mats"] or [""])[min(fa[1], max(0, len(objs[fa[0]]["mats"]) - 1))] if objs[fa[0]]["mats"] else "")
                kb = (objs[fb[0]]["name"], (objs[fb[0]]["mats"] or [""])[min(fb[1], max(0, len(objs[fb[0]]["mats"]) - 1))] if objs[fb[0]]["mats"] else "")
                k = tuple(sorted([ka, kb]))
                rec = pairs[k]
                rec["count"] += 1
                rec["area"] += ar
                if ar > rec["max_area"]:
                    c = inter.centroid
                    off = fa[5]
                    p3 = [round(c.x * u[j] + c.y * v[j] + off * key[j], 3) for j in range(3)]
                    rec["max_area"], rec["at"], rec["normal"] = ar, p3, list(key)
out = sorted(({"a": k[0], "b": k[1], **r} for k, r in pairs.items()), key=lambda r: -r["area"])
json.dump({"source": src, "n_faces": len(faces), "pairs": out}, open(dst, "w"), indent=1)
print(f"faces {len(faces)}; overlapping coplanar pairs (by object/material): {len(out)}")
for r in out[:70]:
    print(f"{r['area']:9.3f} m2 n={r['count']:5d}  {r['a'][0]}[{r['a'][1]}]  <>  {r['b'][0]}[{r['b'][1]}]  at {r['at']} n{r['normal']}")
