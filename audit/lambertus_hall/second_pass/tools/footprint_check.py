"""Lambertus Hall: footprint check (plain Python, no Blender).

Converts the official Purdue GIS ring (FID 433, audit/lambertus_hall/sources/purdue_fid433.json)
with the same local approximation as the builders and prints its extents, the extreme vertices
and the comparison with buildings.json local_bounds_m (the first-pass asset bounds).

Run from the working-copy root:  python audit/lambertus_hall/second_pass/tools/footprint_check.py [out.json]
"""
import json
import math
import os
import sys

LON0, LAT0 = (-86.9117600, 40.4276100)
X_SCALE = 111412.84 * math.cos(math.radians(40.4274))
Y_SCALE = 111040.0


def main():
    root = os.getcwd()
    src = os.path.join(root, "audit", "lambertus_hall", "sources", "purdue_fid433.json")
    feat = json.load(open(src, encoding="utf-8"))["features"][0]
    ring = [((q[0] - LON0) * X_SCALE, (q[1] - LAT0) * Y_SCALE) for q in feat["geometry"]["rings"][0]]
    if abs(ring[0][0] - ring[-1][0]) < 1e-9 and abs(ring[0][1] - ring[-1][1]) < 1e-9:
        ring.pop()
    xs = [p[0] for p in ring]
    ys = [p[1] for p in ring]
    reg = json.load(open(os.path.join(root, "audit", "second_pass_rossen_next30", "buildings.json"), encoding="utf-8"))
    ent = None
    for b in reg.get("buildings", reg if isinstance(reg, list) else []):
        if isinstance(b, dict) and b.get("building_id") == "lambertus_hall":
            ent = b
    a2 = 0.0
    for i in range(len(ring)):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % len(ring)]
        a2 += x0 * y1 - x1 * y0
    out = {
        "source": "audit/lambertus_hall/sources/purdue_fid433.json (FID 433, LMBS)",
        "vertices": len(ring),
        "area_m2": abs(a2) / 2.0,
        "ring_bounds_m": {"x": [min(xs), max(xs)], "y": [min(ys), max(ys)]},
        "extreme_vertices": {
            "west": [xs.index(min(xs)), ring[xs.index(min(xs))]],
            "east": [xs.index(max(xs)), ring[xs.index(max(xs))]],
            "south": [ys.index(min(ys)), ring[ys.index(min(ys))]],
            "north": [ys.index(max(ys)), ring[ys.index(max(ys))]],
        },
        "registry_local_bounds_m": ent.get("local_bounds_m") if ent else None,
        "ring": [[round(p[0], 4), round(p[1], 4)] for p in ring],
    }
    s = json.dumps(out, indent=1)
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf-8") as f:
            f.write(s)
    print(json.dumps({k: v for k, v in out.items() if k != "ring"}, indent=1))


if __name__ == "__main__":
    main()
