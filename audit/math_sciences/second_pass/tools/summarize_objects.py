"""Compact summary of an objects JSON written by dump_objects.py (grouped by name stem).

python summarize_objects.py <objects.json>
Groups objects by name with trailing numeric tokens removed; prints count, union world bounds
(x, y, z), parents, first materials and hidden-render count. Also prints z ranges of floor/slab/
ceiling/roof objects and the names of objects without a parent.
"""
import json
import re
import sys
from collections import OrderedDict

d = json.load(open(sys.argv[1]))
objs = d["objects"]


def stem(n):
    n = re.sub(r"\.\d{3}$", "", n)
    return re.sub(r"(_-?\d+(\.\d+)?)+$", "", n)


groups = OrderedDict()
for o in objs:
    g = groups.setdefault(stem(o["name"]), {"n": 0, "b": None, "par": set(), "mats": [], "hid": 0, "types": set()})
    g["n"] += 1
    g["par"].add(str(o.get("parent")))
    g["types"].add(o["type"])
    if o.get("hide_render"):
        g["hid"] += 1
    for m in o.get("materials", []):
        if m and m not in g["mats"]:
            g["mats"].append(m)
    b = o.get("bounds")
    if b:
        if g["b"] is None:
            g["b"] = [list(b[0]), list(b[1]), list(b[2])]
        else:
            for i in range(3):
                g["b"][i][0] = min(g["b"][i][0], b[i][0])
                g["b"][i][1] = max(g["b"][i][1], b[i][1])

print(f"{len(objs)} objects, {len(groups)} groups")
for k, g in groups.items():
    b = g["b"]
    bs = " ".join(f"{b[i][0]:.1f}..{b[i][1]:.1f}" for i in range(3)) if b else "-"
    print(f"{g['n']:3d} {k[:46]:46s} {bs:40s} par={','.join(sorted(g['par']))[:28]:28s} "
          f"t={''.join(sorted(t[0] for t in g['types']))} hid={g['hid']} mats={','.join(g['mats'][:3])[:70]}")

print("\n# floor/slab/ceiling/roof objects (z ranges)")
for o in objs:
    if re.search(r"Floor|Slab|Ceiling|Roof|Deck", o["name"]) and o.get("bounds"):
        b = o["bounds"]
        print(f"  {o['name'][:52]:52s} x {b[0][0]:.2f}..{b[0][1]:.2f} y {b[1][0]:.2f}..{b[1][1]:.2f} z {b[2][0]:.2f}..{b[2][1]:.2f}")

print("\n# no parent:", ", ".join(o["name"] for o in objs if not o.get("parent")))
