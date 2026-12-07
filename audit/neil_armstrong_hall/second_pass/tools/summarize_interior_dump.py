"""Compact summary of an object dump (dump_objects.py output) for the interior objects.

python summarize_interior_dump.py <dump.json> [out.txt]
Groups objects by base name (trailing numbers stripped) and prints count, parents, rotations,
scales, union world bbox, materials and mesh sharing. Second-pass shell objects (ARMS_SP_*) are
only counted.
"""
import json, re, sys
from collections import OrderedDict

d = json.load(open(sys.argv[1]))
objs = d["objects"]
lines = []
P = lines.append
P(f"file={d.get('file')} n_objects={d.get('n_objects')} n_meshes={d.get('n_meshes')} n_materials={d.get('n_materials')}")
P(f"libraries={d.get('libraries')} images={len(d.get('images', []))}")

sp = [o for o in objs if o["name"].startswith("ARMS_SP_")]
rest = [o for o in objs if not o["name"].startswith("ARMS_SP_")]
P(f"second-pass shell objects (ARMS_SP_*): {len(sp)}; other objects: {len(rest)}")

def base(n):
    n = re.sub(r"\.\d+$", "", n)
    for _ in range(3):
        n2 = re.sub(r"[_ ]?\d+$", "", n)
        n2 = re.sub(r"_(L|R|N|S|E|W|NE|NW|SE|SW)$", "", n2)
        if n2 == n:
            break
        n = n2
    return n

groups = OrderedDict()
for o in rest:
    groups.setdefault(base(o["name"]), []).append(o)

def r(v, k=2):
    return tuple(round(x, k) for x in v)

for g, L in groups.items():
    types = sorted({o["type"] for o in L})
    parents = sorted({str(o["parent"]) for o in L})
    rots = sorted({r(o["rot"], 3) for o in L})
    scs = sorted({r(o["scale"], 3) for o in L})
    mats = sorted({m for o in L for m in (o.get("mats") or []) if m})
    datas = {o.get("data") for o in L}
    mn = [min(o["bb_min"][i] for o in L if "bb_min" in o) for i in range(3)] if any("bb_min" in o for o in L) else None
    mx = [max(o["bb_max"][i] for o in L if "bb_max" in o) for i in range(3)] if any("bb_max" in o for o in L) else None
    locs = [o["loc"] for o in L]
    lmn = [round(min(v[i] for v in locs), 2) for i in range(3)]
    lmx = [round(max(v[i] for v in locs), 2) for i in range(3)]
    verts = sum(o.get("verts", 0) for o in L)
    P(f"\n[{g}] n={len(L)} types={types} parents={parents[:3]}{'...' if len(parents) > 3 else ''} data_unique={len(datas)} verts={verts}")
    P(f"   loc {lmn}..{lmx}  rot={rots[:3]}{'...' if len(rots) > 3 else ''} scale={scs[:2]}{'...' if len(scs) > 2 else ''}")
    if mn:
        P(f"   bb  {[round(x, 2) for x in mn]}..{[round(x, 2) for x in mx]}")
    if mats:
        P(f"   mats={mats[:5]}{'...' if len(mats) > 5 else ''}")
    hid = [o["name"] for o in L if o.get("hide_render")]
    if hid:
        P(f"   hide_render: {hid[:4]}")
    mods = sorted({m for o in L for m in o.get("mods", [])})
    if mods:
        P(f"   mods={mods}")

# parent tree (first two levels)
kids = {}
for o in objs:
    kids.setdefault(o["parent"], []).append(o["name"])
P("\nroots (parent None): " + ", ".join(kids.get(None, [])[:10]))
for rt in kids.get(None, []):
    ch = kids.get(rt, [])
    P(f"children of {rt}: {len(ch)}")
nested = [(p, len(c)) for p, c in kids.items() if p and p not in kids.get(None, [])]
P("nested parents (non-root): " + ", ".join(f"{p}:{n}" for p, n in nested[:30]))

txt = "\n".join(lines)
if len(sys.argv) > 2:
    open(sys.argv[2], "w", encoding="utf-8").write(txt)
print(txt)
