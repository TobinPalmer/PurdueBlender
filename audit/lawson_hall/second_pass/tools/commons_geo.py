"""Wikimedia Commons geosearch for files near Lawson Hall, plus category listing.

python commons_geo.py <radius_m>
"""
import sys, json, math, requests

UA = "PurdueBlender-research/1.0 (second-pass exterior research; contact gotsevrossen via GitHub)"
# centre of the aerial export (Web Mercator) of FID 59
x, y = (-9675651.1085159928 + -9675466.2960590292) / 2, (4928212.0163850021 + 4928396.8288419656) / 2
lon = x / 6378137.0 * 180 / math.pi
lat = (2 * math.atan(math.exp(y / 6378137.0)) - math.pi / 2) * 180 / math.pi
print("centre", lat, lon)
rad = int(sys.argv[1]) if len(sys.argv) > 1 else 250
s = requests.Session(); s.headers["User-Agent"] = UA
r = s.get("https://commons.wikimedia.org/w/api.php", params={
    "action": "query", "format": "json", "list": "geosearch", "gscoord": f"{lat}|{lon}", "gsradius": rad,
    "gsnamespace": 6, "gslimit": 200}, timeout=60)
hits = r.json().get("query", {}).get("geosearch", [])
print("geosearch hits", len(hits))
titles = [h["title"] for h in hits]
dist = {h["title"]: h["dist"] for h in hits}
out = []
for i in range(0, len(titles), 20):
    chunk = titles[i:i + 20]
    r = s.get("https://commons.wikimedia.org/w/api.php", params={
        "action": "query", "format": "json", "titles": "|".join(chunk), "prop": "imageinfo|coordinates",
        "iiprop": "url|size|extmetadata", "iiurlwidth": 1600, "coprop": "type|dim|heading"}, timeout=60)
    for p in r.json()["query"]["pages"].values():
        ii = (p.get("imageinfo") or [{}])[0]
        em = ii.get("extmetadata", {})
        co = (p.get("coordinates") or [{}])[0]
        out.append({"title": p["title"], "dist": dist.get(p["title"]), "w": ii.get("width"), "h": ii.get("height"),
                    "date": (em.get("DateTimeOriginal", {}).get("value") or "")[:19], "license": em.get("LicenseShortName", {}).get("value"),
                    "lat": co.get("lat"), "lon": co.get("lon"), "heading": co.get("heading"),
                    "thumb": ii.get("thumburl"), "url": ii.get("url"), "page": ii.get("descriptionurl"),
                    "artist": (em.get("Artist", {}).get("value") or "")[:120]})
out.sort(key=lambda o: o["dist"] or 1e9)
json.dump(out, open(sys.argv[2] if len(sys.argv) > 2 else "commons_geo.json", "w"), indent=1)
for o in out:
    print(round(o["dist"] or -1), o["title"][:90], o["date"], o["license"], o["heading"])
