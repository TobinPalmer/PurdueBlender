"""Small research helper for public, documented APIs (Wikimedia Commons MediaWiki API, plain page/image fetch).

python research_fetch.py catmembers "<Category name without prefix>"          -> list files/subcats
python research_fetch.py fileinfo "<File:Title.jpg>"                           -> url, size, author, license, date, coords
python research_fetch.py get <url> <out_path>                                  -> download (descriptive UA)
python research_fetch.py geosearch <lat> <lon> [radius_m]                       -> Commons files near a point
python research_fetch.py search "<query>" ["<query>" ...]                       -> Commons File: full-text search
python research_fetch.py cdmquery <alias|all> "<terms>"                         -> Purdue e-Archives CONTENTdm dmQuery (documented API)
python research_fetch.py cdminfo <alias> <pointer>                              -> CONTENTdm dmGetItemInfo
python research_fetch.py iiif <alias> <pointer> <out.jpg> [width]               -> Purdue e-Archives IIIF image download
python research_fetch.py imgs <page_url> [...]                                  -> list <img> src/alt on a public page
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
elif cmd == "geosearch":
    lat, lon, rad = sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "400"
    d = api({"action": "query", "list": "geosearch", "gscoord": f"{lat}|{lon}", "gsradius": rad, "gsnamespace": 6,
             "gslimit": 500, "gsprop": "type|name|dim"})
    for m in d["query"]["geosearch"]:
        print(f"{m['dist']:7.1f} m  {m['lat']:.6f},{m['lon']:.6f}  {m['title']}")
elif cmd == "search":
    for q in sys.argv[2:]:
        d = api({"action": "query", "list": "search", "srsearch": q, "srnamespace": 6, "srlimit": 100})
        print("#", q, d["query"]["searchinfo"].get("totalhits"))
        for m in d["query"]["search"]:
            print("  ", m["title"])
elif cmd == "get":
    url, out = sys.argv[2], sys.argv[3]
    r = requests.get(url, headers=UA, timeout=60)
    r.raise_for_status()
    open(out, "wb").write(r.content)
    print(out, len(r.content), r.headers.get("content-type"))
elif cmd == "cdmquery":
    alias, term = sys.argv[2], sys.argv[3]
    host = "https://earchives.lib.purdue.edu"
    q = requests.utils.quote(term)
    url = (f"{host}/digital/bl/dmwebservices/index.php?q=dmQuery/{alias}/CISOSEARCHALL^{q}^all^and/"
           f"title!date!descri!subjec/nosort/200/1/0/0/0/0/0/0/json")
    r = requests.get(url, headers=UA, timeout=60)
    print("#", r.status_code, url)
    try:
        d = r.json()
        print("total", d.get("pager", {}).get("total"))
        for rec in d.get("records", []):
            print(rec.get("collection"), rec.get("pointer"), "|", rec.get("title"), "|", rec.get("date"), "|",
                  str(rec.get("descri") or "")[:160].replace("\n", " "))
    except Exception as e:
        print("non-json", type(e).__name__, r.text[:400])
elif cmd == "cdminfo":
    alias, ptr = sys.argv[2], sys.argv[3]
    url = f"https://earchives.lib.purdue.edu/digital/bl/dmwebservices/index.php?q=dmGetItemInfo/{alias}/{ptr}/json"
    r = requests.get(url, headers=UA, timeout=60)
    print("#", r.status_code, url)
    try:
        d = r.json()
        print(json.dumps({k: v for k, v in d.items() if v not in ({}, "", None)}, indent=1)[:3000])
    except Exception as e:
        print("non-json", type(e).__name__, r.text[:400])
elif cmd == "iiif":
    alias, ptr, out = sys.argv[2], sys.argv[3], sys.argv[4]
    w = sys.argv[5] if len(sys.argv) > 5 else "1600"
    url = f"https://earchives.lib.purdue.edu/iiif/2/{alias}:{ptr}/full/{w},/0/default.jpg"
    r = requests.get(url, headers=UA, timeout=90)
    print("#", r.status_code, url, len(r.content), r.headers.get("content-type"))
    if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
        open(out, "wb").write(r.content)
elif cmd == "imgs":
    from bs4 import BeautifulSoup
    for url in sys.argv[2:]:
        r = requests.get(url, headers=UA, timeout=60)
        s = BeautifulSoup(r.text, "html.parser")
        print("#", url, r.status_code)
        for im in s.find_all("img"):
            print("  ", im.get("src"), "|", (im.get("alt") or "")[:100])
else:
    raise SystemExit("unknown command")
