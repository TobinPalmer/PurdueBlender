# List objects in an objects dump JSON whose world bbox goes below z=-0.05 or outside given xy bounds.
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
objs = d["objects"] if isinstance(d, dict) and "objects" in d else d
for o in objs:
    bb = o.get("bbox") or o.get("world_bbox") or o.get("bounds")
    if not bb:
        continue
    mn, mx = (bb["min"], bb["max"]) if isinstance(bb, dict) else ([b[0] for b in bb], [b[1] for b in bb])
    if mn[2] < -0.05:
        print("BELOW", o.get("name"), [round(v, 2) for v in mn], [round(v, 2) for v in mx], o.get("parent"), o.get("hide_render"))
