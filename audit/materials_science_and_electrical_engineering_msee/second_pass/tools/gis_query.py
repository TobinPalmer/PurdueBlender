"""Query current Purdue GIS records for MSEE: building shape attributes, accessible entries, and the campus-map photo."""
import json
import math

import requests

UA = {"User-Agent": "PurdueBlenderResearch/1.0 (campus model research; contact: gotse@users.noreply.github.com) python-requests"}
OUT = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\materials_science_and_electrical_engineering_msee\refs\gis"
import os
os.makedirs(OUT, exist_ok=True)
u = "https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query"
r = requests.get(u, params={"where": "BLDG_ABBR='MSEE'", "outFields": "*", "returnGeometry": "true", "outSR": "4326", "f": "json"}, headers=UA, timeout=30).json()
json.dump(r, open(OUT + r"\buildingshapes_MSEE_current.json", "w"), indent=1)
for f in r.get("features", []):
    a = f["attributes"]
    print({k: v for k, v in a.items() if v not in (0, " ", None)})
    print(f["geometry"])

# accessible entries near MSEE (envelope around the building)
lat0, lon0 = 40.42934, -86.91267
dlat, dlon = 0.0009, 0.0012
ae = "https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BldgAccessibleEntry_view/FeatureServer/0/query"
r2 = requests.get(ae, params={"where": "1=1", "geometry": f"{lon0-dlon},{lat0-dlat},{lon0+dlon},{lat0+dlat}", "geometryType": "esriGeometryEnvelope",
                              "inSR": "4326", "spatialRel": "esriSpatialRelIntersects", "outFields": "*", "returnGeometry": "true", "outSR": "4326", "f": "json"},
                  headers=UA, timeout=30).json()
json.dump(r2, open(OUT + r"\accessible_entries_near_MSEE.json", "w"), indent=1)
# local frame: placement origin campus XY -> use local tangent at ring centre
ring = [(-86.9131066, 40.4295078), (-86.9127908, 40.4297059), (-86.9122319, 40.4291827), (-86.9125476, 40.4289843)]
clon = sum(p[0] for p in ring) / 4
clat = sum(p[1] for p in ring) / 4
mx = 111320.0 * math.cos(math.radians(clat))
my = 110574.0
U = (-0.632097, 0.774889)
V = (0.774889, 0.632097)
for f in r2.get("features", []):
    g = f["geometry"]
    x = (g["x"] - clon) * mx
    y = (g["y"] - clat) * my
    uu = x * U[0] + y * U[1]
    vv = x * V[0] + y * V[1]
    print("entry", f["attributes"], "lonlat", round(g["x"], 7), round(g["y"], 7), "local xy %.1f %.1f  u %.1f v %.1f" % (x, y, uu, vv))

# campus-map building photo
p = requests.get("https://www.purdue.edu/campus-map/campus-buildings/MSEE.jpg", headers=UA, timeout=30)
print("photo", p.status_code, p.headers.get("content-type"), len(p.content))
if p.status_code == 200 and p.headers.get("content-type", "").startswith("image"):
    open(OUT + r"\campus_map_MSEE.jpg", "wb").write(p.content)
    for k in ("last-modified", "etag"):
        print(k, p.headers.get(k))
