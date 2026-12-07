"""Reviewer's own Wikimedia Commons geosearch (MediaWiki API) around the Union Club Hotel.

Writes a JSON list of nearby files with coordinates, bearing hints and thumbnail URLs to the
review cache folder, then downloads <=1280 px thumbnails of the candidates for inspection.
"""
import json
import math
import os
import sys
import time

import requests
from pyproj import Transformer

UA = {"User-Agent": "PurdueBlender-second-pass-reviewer/1.0 (research; contact via repo)"}
API = "https://commons.wikimedia.org/w/api.php"
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

# GIS ring centre (EPSG:26916) -> WGS84
t = Transformer.from_crs(26916, 4326, always_xy=True)
lon, lat = t.transform((507556.422 + 507597.241) / 2, (4474915.288 + 4475034.684) / 2)
print("centre", lat, lon)

res = []
for radius in (250,):
    p = dict(action="query", list="geosearch", gscoord=f"{lat}|{lon}", gsradius=radius,
             gslimit=100, gsnamespace=6, format="json")
    r = requests.get(API, params=p, headers=UA, timeout=30).json()
    res = r.get("query", {}).get("geosearch", [])
print("found", len(res))
titles = [g["title"] for g in res]
info = {}
for i in range(0, len(titles), 40):
    p = dict(action="query", titles="|".join(titles[i:i + 40]), prop="imageinfo|coordinates",
             iiprop="url|extmetadata|size", iiurlwidth=1280, format="json", coprop="type|name|dim|country|region|globe")
    r = requests.get(API, params=p, headers=UA, timeout=30).json()
    for pg in r.get("query", {}).get("pages", {}).values():
        ii = (pg.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        info[pg["title"]] = dict(thumb=ii.get("thumburl"), url=ii.get("descriptionurl"),
                                 date=md.get("DateTimeOriginal", {}).get("value"),
                                 author=md.get("Artist", {}).get("value", "")[:120],
                                 license=md.get("LicenseShortName", {}).get("value"),
                                 desc=md.get("ImageDescription", {}).get("value", "")[:200])
    time.sleep(1)
rows = []
for g in res:
    d = info.get(g["title"], {})
    # local offset of camera from ring centre (approx metres)
    dx = (g["lon"] - lon) * 111320 * math.cos(math.radians(lat))
    dy = (g["lat"] - lat) * 110540
    rows.append(dict(title=g["title"], dist=g["dist"], dx=round(dx, 1), dy=round(dy, 1), **d))
json.dump(rows, open(os.path.join(OUT, "commons_geosearch.json"), "w"), indent=1)
for r_ in rows:
    print(f"{r_['dist']:6.0f} dx{r_['dx']:7.1f} dy{r_['dy']:7.1f} {r_['title'][5:80]} | {r_.get('date')}")
