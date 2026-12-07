"""Reference fetch helper for the Union Club Hotel second pass (plain Python 3.14).

Uses only the documented Wikimedia Commons MediaWiki API with a descriptive
User-Agent and polite pacing. Full-size/thumbnail downloads go to the cache
folder (outside git); metadata is appended to <cache>/refs/meta.json.

Usage:
  python fetch_refs.py category "Category:Purdue Memorial Union"      # list files
  python fetch_refs.py search "Union Club Hotel Purdue"               # file search
  python fetch_refs.py fetch --width 1600 "File:A.jpg" "File:B.jpg"   # download thumbs
  python fetch_refs.py url <url> <out_name>                           # plain download
"""
import json
import os
import sys
import time

import requests

CACHE = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_union_club_hotel_0d22460"
REFS = os.path.join(CACHE, "refs")
API = "https://commons.wikimedia.org/w/api.php"
UA = ("PurdueBlenderResearch/1.0 (Purdue campus 3D model second-pass research; "
      "contact via github.com/gotse; python-requests)")
S = requests.Session()
S.headers.update({"User-Agent": UA})


def api(params):
    params = dict(params)
    params.setdefault("format", "json")
    params.setdefault("formatversion", "2")
    for attempt in range(4):
        r = S.get(API, params=params, timeout=60)
        if r.status_code == 200:
            try:
                return r.json()
            except ValueError:
                pass
        time.sleep(3 + attempt * 4)
    raise RuntimeError("API failed: %s %s" % (r.status_code, r.text[:200]))


def category(cat):
    out = []
    cont = {}
    while True:
        p = {"action": "query", "list": "categorymembers", "cmtitle": cat,
             "cmlimit": "200", "cmtype": "file|subcat"}
        p.update(cont)
        d = api(p)
        for m in d["query"]["categorymembers"]:
            out.append(m["title"])
        if "continue" in d:
            cont = d["continue"]
            time.sleep(1)
        else:
            break
    for t in out:
        print(t)


def search(q):
    d = api({"action": "query", "list": "search", "srsearch": q, "srnamespace": "6",
             "srlimit": "50"})
    for m in d["query"]["search"]:
        print(m["title"])


def strip_html(s):
    if not s:
        return s
    try:
        from bs4 import BeautifulSoup
        return BeautifulSoup(s, "html.parser").get_text(" ", strip=True)
    except Exception:
        return s


def fetch(titles, width):
    os.makedirs(REFS, exist_ok=True)
    meta_path = os.path.join(REFS, "meta.json")
    meta = {}
    if os.path.exists(meta_path):
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
    for i in range(0, len(titles), 4):
        batch = titles[i:i + 4]
        d = api({"action": "query", "titles": "|".join(batch), "prop": "imageinfo|coordinates",
                 "iiprop": "url|size|extmetadata|timestamp|user",
                 "iiurlwidth": str(width)})
        for page in d["query"]["pages"]:
            title = page["title"]
            if "imageinfo" not in page:
                print("MISSING", title)
                continue
            ii = page["imageinfo"][0]
            em = ii.get("extmetadata", {})
            g = lambda k: strip_html(em.get(k, {}).get("value"))
            thumb = ii.get("thumburl") or ii["url"]
            safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in title[5:])
            local = os.path.join(REFS, safe)
            if not os.path.exists(local):
                r = S.get(thumb, timeout=120)
                r.raise_for_status()
                with open(local, "wb") as f:
                    f.write(r.content)
                time.sleep(1.5)
            rec = {
                "title": title,
                "page_url": "https://commons.wikimedia.org/wiki/" + title.replace(" ", "_"),
                "file_url": ii["url"], "thumb_url": thumb,
                "orig_w": ii.get("width"), "orig_h": ii.get("height"),
                "author": g("Artist"), "license": g("LicenseShortName"),
                "date": g("DateTimeOriginal") or g("DateTime"),
                "description": g("ImageDescription"),
                "coords": page.get("coordinates"),
                "local": local,
                "retrieved": time.strftime("%Y-%m-%d"),
            }
            meta[title] = rec
            print(json.dumps({k: rec[k] for k in ("title", "author", "license", "date", "orig_w", "orig_h")}))
        time.sleep(1)
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1)


def url(u, name):
    os.makedirs(REFS, exist_ok=True)
    r = S.get(u, timeout=120)
    r.raise_for_status()
    p = os.path.join(REFS, name)
    with open(p, "wb") as f:
        f.write(r.content)
    print(p, len(r.content))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        sys.exit(1)
    if a[0] == "category":
        category(a[1])
    elif a[0] == "search":
        search(" ".join(a[1:]))
    elif a[0] == "fetch":
        w = 1600
        rest = a[1:]
        if rest and rest[0] == "--width":
            w = int(rest[1])
            rest = rest[2:]
        fetch(rest, w)
    elif a[0] == "url":
        url(a[1], a[2])
