"""Extract Peirce Hall (FID 216) and neighbour GIS rings in campus XY and Peirce-local XY.

python gis_rings.py <out.json>
"""
import json
import math
import sys

KX = 111412.84 * math.cos(math.radians(40.4274))
KY = 111040.0
ORIGIN = (-115.170644, -85.321301)


def ll_to_xy(lat, lon):
    return (lon + 86.9137) * KX, (lat - 40.4274) * KY


d = json.load(open("audit/official_purdue_buildings_wgs84.json"))
out = {"source": "audit/official_purdue_buildings_wgs84.json (Purdue campus FeatureServer snapshot)",
       "campus_xy": "X=(lon+86.9137)*111412.84*cos(40.4274deg), Y=(lat-40.4274)*111040",
       "peirce_origin_campus_xy": ORIGIN, "features": {}}
for f in d["features"]:
    p = f["attributes"]
    if p.get("BLDG_ABBR") in ("PRCE", "PSYC", "CL50", "SC", "SCHM", "UNIV"):
        rings = []
        for r in f["geometry"]["rings"]:
            ring = []
            for lon, lat in r:
                x, y = ll_to_xy(lat, lon)
                ring.append([round(x - ORIGIN[0], 3), round(y - ORIGIN[1], 3)])
            rings.append(ring)
        out["features"][p["BLDG_ABBR"]] = {"FID": p["FID"], "name": p["BUILDING_N"], "levels": p["NUM_LEVELS"],
                                           "address": p["ADDRESS"], "extrution": p["Extrution"],
                                           "area": p["Shape__Area"], "local_rings": rings}
json.dump(out, open(sys.argv[1], "w"), indent=1)
pr = out["features"]["PRCE"]["local_rings"][0]
print("PRCE local ring:")
for i, (x, y) in enumerate(pr):
    print(i, x, y)
for i in range(len(pr) - 1):
    (x0, y0), (x1, y1) = pr[i], pr[i + 1]
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    print(f"edge {i}: len {L:.2f} m, dir {ang:.1f} deg")
