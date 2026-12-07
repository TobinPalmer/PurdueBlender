"""Small research helper for public, documented APIs (Wikimedia Commons MediaWiki API, plain page/image fetch).

python research_fetch.py catmembers "<Category name without prefix>"          -> list files/subcats
python research_fetch.py fileinfo "<File:Title.jpg>"                           -> url, size, author, license, date, coords
python research_fetch.py get <url> <out_path>                                  -> download (descriptive UA)
"""
import json
import sys
import time

import requests

UA = {"User-Agent": "PurdueBlenderResearch/1.0 (Purdue campus model second-pass exterior research; gotsevrossen@github)"}
API = "https://commons.wikimedia.org/w/api.php"


def api(params):
    params = dict(params, format="json")
    for attempt in range(3):
        r = requests.get(API, params=params, headers=UA, timeout=40)
        if r.status_code == 200 and r.text.strip().startswith("{"):
            return r.json()
        time.sleep(3 + attempt * 5)
    raise SystemExit(f"API error {r.status_code}: {r.text[:300]}")


cmd = sys.argv[1]
if cmd == "catmembers":
    cat = sys.argv[2]
    cont = {}
    while True:
        d = api(dict({"action": "query", "list": "categorymembers", "cmtitle": "Category:" + cat, "cmlimit": 500,
                      "cmtype": "file|subcat"}, **cont))
        for m in d["query"]["categorymembers"]:
            print(m["title"])
        if "continue" in d:
            cont = d["continue"]
        else:
            break
elif cmd == "fileinfo":
    for title in sys.argv[2:]:
        d = api({"action": "query", "titles": title, "prop": "imageinfo|coordinates", "iiprop": "url|size|extmetadata|timestamp",
                 "iiurlwidth": 1600, "coprop": "type|name|dim|country|region|globe", "coprimary": "all"})
        for p in d["query"]["pages"].values():
            ii = (p.get("imageinfo") or [{}])[0]
            em = ii.get("extmetadata", {})
            g = lambda k: em.get(k, {}).get("value")
            print(json.dumps({"title": p.get("title"), "url": ii.get("url"), "thumb": ii.get("thumburl"), "w": ii.get("width"),
                              "h": ii.get("height"), "artist": g("Artist"), "license": g("LicenseShortName"),
                              "date": g("DateTimeOriginal"), "desc": (g("ImageDescription") or "")[:400],
                              "gps": [g("GPSLatitude"), g("GPSLongitude")], "coords": p.get("coordinates")}, indent=1))
elif cmd == "get":
    url, out = sys.argv[2], sys.argv[3]
    r = requests.get(url, headers=UA, timeout=60)
    r.raise_for_status()
    open(out, "wb").write(r.content)
    print(out, len(r.content), r.headers.get("content-type"))
else:
    raise SystemExit("unknown command")
