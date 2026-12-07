"""Convert the Purdue GIS FID 227 ring (EPSG:4326) to campus XY and to the asset's local frame.

Campus XY follows the project conversion (modular/AGENTS.md / tools/tiles.py):
  X = (lon + 86.9137) * 111412.84 * cos(40.4274 deg),  Y = (lat - 40.4274) * 111040
Asset local = campus XY - placement_origin_xy_m (buildings.json: [-181.12, -126.905]).

python footprint_local.py <geojson> <out.json>
"""
import json
import math
import sys

KX = 111412.84 * math.cos(math.radians(40.4274))
KY = 111040.0
ORIGIN = (-181.12, -126.905)

src, out = sys.argv[1], sys.argv[2]
g = json.load(open(src))
ring = g["features"][0]["geometry"]["coordinates"][0]
campus = [((lon + 86.9137) * KX, (lat - 40.4274) * KY) for lon, lat in ring]
local = [(round(x - ORIGIN[0], 3), round(y - ORIGIN[1], 3)) for x, y in campus]
if local[0] == local[-1]:
    local = local[:-1]
area = 0.0
for i in range(len(local)):
    x0, y0 = local[i]
    x1, y1 = local[(i + 1) % len(local)]
    area += x0 * y1 - x1 * y0
area /= 2
xs = [p[0] for p in local]
ys = [p[1] for p in local]
res = {
    "source": src,
    "conversion": "campus XY per modular/AGENTS.md; local = campus - placement_origin_xy_m [-181.12, -126.905]",
    "vertex_count": len(local),
    "signed_area_m2": round(area, 2),
    "orientation": "CCW" if area > 0 else "CW",
    "bounds_local": [min(xs), min(ys), max(xs), max(ys)],
    "ring_local": local,
    "ring_campus": [(round(x, 3), round(y, 3)) for x, y in campus[:-1]],
}
json.dump(res, open(out, "w"), indent=1)
for i, p in enumerate(local):
    q = local[(i + 1) % len(local)]
    print(i, p, "len %.2f" % math.dist(p, q))
print("area", round(area, 2), "bounds", res["bounds_local"])
