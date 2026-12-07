"""Print objects (name, type, parent, bounds, verts/faces, materials, props) whose names match a regex.

python query_objects.py <objects.json> <regex> [max_props_chars]
"""
import json
import re
import sys

d = json.load(open(sys.argv[1]))
rx = re.compile(sys.argv[2])
mx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
for o in d["objects"]:
    if not rx.search(o["name"]):
        continue
    b = o.get("bounds")
    bs = " ".join(f"{b[i][0]:.2f}..{b[i][1]:.2f}" for i in range(3)) if b else "-"
    print(f"{o['name'][:48]:48s} {o['type'][:4]} par={str(o.get('parent'))[:16]:16s} {bs} v={o.get('verts')} f={o.get('faces')} "
          f"hr={int(bool(o.get('hide_render')))} mats={','.join(str(m) for m in o.get('materials', []))[:60]} loc={o.get('loc')}")
    if mx and o.get("props"):
        print("     props:", json.dumps(o["props"])[:mx])
