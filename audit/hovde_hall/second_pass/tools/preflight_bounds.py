"""Pre-flight for the r01 builder: manifest bounds and first-pass family extents in the building (u, v) frame.

Plain Python (no Blender). Reads cache/hovde_hall/baseline/objects.json and modular/manifest.json; prints only.
"""
import json
import os
import re

WC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
CACHE = os.path.join(os.path.dirname(WC), "cache", "hovde_hall")
U = (-0.6334, 0.7738)
V = (0.7738, 0.6334)


def uv(x, y):
    return (x * U[0] + y * U[1], x * V[0] + y * V[1])


def main():
    man = json.load(open(os.path.join(WC, "modular", "manifest.json"), encoding="utf-8"))
    items = man.get("buildings", man) if isinstance(man, dict) else man
    ent = None
    if isinstance(items, dict):
        ent = items.get("hovde_hall")
    else:
        for it in items:
            if isinstance(it, dict) and (it.get("id") == "hovde_hall" or it.get("building_id") == "hovde_hall"):
                ent = it
    if ent is None and isinstance(man, dict):
        for k, val in man.items():
            if isinstance(val, list):
                for it in val:
                    if isinstance(it, dict) and "hovde_hall" in (it.get("id"), it.get("building_id")):
                        ent = it
    print("MANIFEST keys:", sorted(ent.keys()) if ent else None)
    if ent:
        for k in ("local_bounds_m", "object_count", "accuracy_status", "placement", "footprint_area_m2"):
            if k in ent:
                print(" ", k, "=", json.dumps(ent[k])[:400])
    data = json.load(open(os.path.join(CACHE, "baseline", "objects.json"), encoding="utf-8"))
    objs = data.get("objects", data) if isinstance(data, dict) else data
    if isinstance(objs, dict):
        objs = [dict(name=k, **v) if isinstance(v, dict) else {"name": k} for k, v in objs.items()]
    print("OBJECT keys:", sorted(objs[0].keys()))
    kmin = next(k for k in objs[0] if "min" in k.lower())
    kmax = next(k for k in objs[0] if "max" in k.lower())
    fams = {
        "site_stair": r"HOVD_Grand_Step|HOVD_Balustrade|HOVD_Urn|HOVD_Lantern",
        "site_plaza": r"HOVD_Plaza|HOVD_Planter|HOVD_Bench|HOVD_Bike",
        "roof": r"HOVD_Roof|HOVD_Inferred_Hipped_Roof|HOVD_R10_Roof",
        "portico": r"HOVD_Portico|HOVD_Col_|HOVD_Classical_Column|HOVD_Column_",
        "walls": r"HOVD_Wall_",
    }
    allb = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]
    nonsite = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]
    famb = {f: [1e9, 1e9, 1e9, -1e9, -1e9, -1e9] for f in fams}
    roots = {}
    for o in objs:
        if o.get("type") not in (None, "MESH"):
            if o.get("type") == "EMPTY":
                roots[o["name"]] = (o.get("parent"), o.get("loc"))
            continue
        mn, mx = o.get(kmin), o.get(kmax)
        if not mn or not mx:
            continue
        cs = [uv(x, y) for x in (mn[0], mx[0]) for y in (mn[1], mx[1])]
        b = [min(c[0] for c in cs), min(c[1] for c in cs), mn[2], max(c[0] for c in cs), max(c[1] for c in cs), mx[2]]
        tgt = [allb]
        site = False
        for f, pat in fams.items():
            if re.match(pat, o["name"]):
                tgt.append(famb[f])
                site = site or f.startswith("site")
        if not site:
            tgt.append(nonsite)
        for t in tgt:
            for i in range(3):
                t[i] = min(t[i], b[i])
                t[i + 3] = max(t[i + 3], b[i + 3])
        if o["name"].startswith("HOVD_Grand_Step") and o["name"][-1:] in "0123456789":
            pass
    f = lambda b: "u %.2f..%.2f v %.2f..%.2f z %.2f..%.2f" % (b[0], b[3], b[1], b[4], b[2], b[5])
    print("ALL meshes (uv AABB of per-object AABBs):", f(allb))
    print("NON-SITE meshes:", f(nonsite))
    for k, b in famb.items():
        print("FAMILY", k, f(b) if b[0] < 1e8 else "none")
    print("EMPTIES:", json.dumps(roots)[:600])
    steps = sorted([o for o in objs if o["name"].startswith("HOVD_Grand_Step")], key=lambda o: o["name"])
    for o in steps[:40]:
        mn, mx = o[kmin], o[kmax]
        cs = [uv(x, y) for x in (mn[0], mx[0]) for y in (mn[1], mx[1])]
        print("  STEP %-28s v %.2f..%.2f u %.2f..%.2f z %.2f..%.2f" % (
            o["name"], min(c[1] for c in cs), max(c[1] for c in cs), min(c[0] for c in cs), max(c[0] for c in cs),
            mn[2], mx[2]))


if __name__ == "__main__":
    main()
