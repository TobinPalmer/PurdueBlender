"""Wikimedia Commons searches for MSEE photos (geosearch + text search). Writes JSON to the cache."""
import json
import sys
import time
from pathlib import Path

import requests

UA = "PurdueBlenderResearch/1.0 (campus model research; contact: gotse@users.noreply.github.com) python-requests"
API = "https://commons.wikimedia.org/w/api.php"
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
S = requests.Session()
S.headers["User-Agent"] = UA
res = {}

# MSEE centre (manifest origin converted with the project formula)
lat, lon = 40.429345, -86.912669
for radius in (120, 250):
    r = S.get(API, params={"action": "query", "list": "geosearch", "gscoord": f"{lat}|{lon}", "gsradius": radius,
                           "gsnamespace": 6, "gslimit": 200, "format": "json"}, timeout=60)
    res[f"geosearch_{radius}"] = r.json().get("query", {}).get("geosearch", [])
    time.sleep(1)
for q in ["MSEE Purdue", "Materials and Electrical Engineering Building Purdue", "Electrical Engineering Building Purdue",
          "Purdue Materials Science Electrical Engineering", "Purdue engineering mall fountain", "Northwestern Avenue Purdue",
          "Purdue Physics Building", "Purdue Engineering Fountain", "Max W. Brown atrium", "Purdue Electrical Engineering"]:
    r = S.get(API, params={"action": "query", "list": "search", "srsearch": q, "srnamespace": 6, "srlimit": 50,
                           "format": "json"}, timeout=60)
    res["search:" + q] = [h["title"] for h in r.json().get("query", {}).get("search", [])]
    time.sleep(1)
(out / "commons_search.json").write_text(json.dumps(res, indent=1))
for k, v in res.items():
    if k.startswith("geosearch"):
        print(k, len(v))
        for g in v:
            print("  %.0f m  %s  (%.5f, %.5f)" % (g["dist"], g["title"], g["lat"], g["lon"]))
    else:
        print(k, v[:25])
