"""Classify the baseline objects of Asset_math_sciences into delete / interior / keep / unknown.

python classify_objects.py <objects.json>
The DELETE patterns are the first-pass exterior shell (replaced by the second-pass MATH_SP_ builder).
Everything else is printed as one line per name stem with union world bounds so the interior
fixes in the builder can be checked against the second-pass envelope.
"""
import json
import re
import sys
from collections import OrderedDict

DELETE = [
    r"^MATH_Ground_Slab", r"^MATH_Corner_Tower", r"^MATH_End_(Glass|Mullion|Wall)", r"^MATH_Pilotis",
    r"^MATH_Ground_Curtain", r"^MATH_Entrance_Canopy", r"^MATH_Fin_", r"^MATH_Rooftop_Penthouse",
    r"^MATH_Penthouse_", r"^MATH_Communications_Mast", r"^MATH_Antenna", r"^MATH_West_Plaza",
    r"^MATH_Lantern", r"^MATH_Corrected_GIS_", r"^MATH_2026_Perforated_Brick", r"^MATH_2026_Recessed_Facade",
    r"^MATH_2026_Limestone_Window", r"^MATH_2026_Aluminum_Mullion", r"^MATH_2026_East_Entrance", r"^MATH_SP_",
]


def stem(n):
    n = re.sub(r"\.\d{3}$", "", n)
    return re.sub(r"(_-?\d+(\.\d+)?)+$", "", n)


def main():
    d = json.load(open(sys.argv[1]))
    groups = OrderedDict()
    for o in d["objects"]:
        k = stem(o["name"])
        g = groups.setdefault(k, {"n": 0, "b": None, "hid": 0, "t": set(), "par": set(), "names": []})
        g["n"] += 1
        g["names"].append(o["name"])
        g["t"].add(o["type"][0])
        g["par"].add((o.get("parent") or "None")[:14])
        g["hid"] += 1 if o.get("hide_render") else 0
        b = o.get("bounds")
        if b:
            if g["b"] is None:
                g["b"] = [list(b[0]), list(b[1]), list(b[2])]
            else:
                for i in range(3):
                    g["b"][i][0] = min(g["b"][i][0], b[i][0])
                    g["b"][i][1] = max(g["b"][i][1], b[i][1])
    dels, rest = [], []
    for k, g in groups.items():
        (dels if any(re.search(p, k) for p in DELETE) else rest).append((k, g))
    print("DELETE", sum(g["n"] for _, g in dels), "objects:", ", ".join(f"{k}({g['n']})" for k, g in dels))
    print("\nREST", sum(g["n"] for _, g in rest), "objects in", len(rest), "stems")
    for k, g in rest:
        b = g["b"]
        bs = " ".join(f"{b[i][0]:.1f}..{b[i][1]:.1f}" for i in range(3)) if b else "-"
        print(f"{g['n']:3d} {k[:44]:44s} {bs:38s} {''.join(sorted(g['t']))} h{g['hid']} p={','.join(sorted(g['par']))[:30]}")
    meta = d.get("meta", {})
    print("\nscene children:", meta.get("scene_collection_children"))
    print("images:", meta.get("images"))
    print("render_filepath:", meta.get("render_filepath"))
    props = [(o["name"], o["props"]) for o in d["objects"] if o.get("props")]
    print("objects with props:", len(props))
    for n, p in props[:12]:
        print("  ", n, str(p)[:160])


if __name__ == "__main__":
    main()
