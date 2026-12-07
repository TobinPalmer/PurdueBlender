"""Search Wikimedia Commons (MediaWiki API) for Lawson Hall images and list metadata.

python commons_search.py "<search terms>" [limit]
"""
import sys, json, requests

UA = "PurdueBlender-research/1.0 (second-pass exterior research; contact gotsevrossen via GitHub)"
q = sys.argv[1]
lim = int(sys.argv[2]) if len(sys.argv) > 2 else 30
s = requests.Session(); s.headers["User-Agent"] = UA
r = s.get("https://commons.wikimedia.org/w/api.php", params={
    "action": "query", "format": "json", "list": "search", "srsearch": q, "srnamespace": 6, "srlimit": lim}, timeout=60)
hits = [h["title"] for h in r.json().get("query", {}).get("search", [])]
out = []
for i in range(0, len(hits), 20):
    chunk = hits[i:i + 20]
    r = s.get("https://commons.wikimedia.org/w/api.php", params={
        "action": "query", "format": "json", "titles": "|".join(chunk), "prop": "imageinfo",
        "iiprop": "url|size|extmetadata|timestamp|user", "iiurlwidth": 1600}, timeout=60)
    for p in r.json()["query"]["pages"].values():
        ii = (p.get("imageinfo") or [{}])[0]
        em = ii.get("extmetadata", {})
        out.append({
            "title": p["title"], "url": ii.get("url"), "thumb": ii.get("thumburl"), "w": ii.get("width"), "h": ii.get("height"),
            "page": ii.get("descriptionurl"), "user": ii.get("user"),
            "date": em.get("DateTimeOriginal", {}).get("value"), "license": em.get("LicenseShortName", {}).get("value"),
            "artist": em.get("Artist", {}).get("value"), "desc": (em.get("ImageDescription", {}).get("value") or "")[:200],
            "gps": [em.get("GPSLatitude", {}).get("value"), em.get("GPSLongitude", {}).get("value")],
        })
for o in out:
    print(json.dumps(o))
