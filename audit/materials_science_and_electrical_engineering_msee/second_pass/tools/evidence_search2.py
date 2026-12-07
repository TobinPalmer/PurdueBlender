"""MSEE r02 evidence search, round 2 (documented public APIs only).

1. Panoramax federated STAC API (api.panoramax.xyz/api/search, bbox) for open
   street-level imagery around MSEE.
2. Wikimedia Commons full-text file search (list=search, srnamespace=6) for
   non-geotagged photos that might show the NE (Northwestern Ave) face or the
   SE / NW end walls.
3. Commons category listing for a few likely categories.

Usage: python evidence_search2.py <outdir>
Writes <outdir>/evidence_search2.json and thumbnails of candidate files plus
<outdir>/contact_evidence2.jpg (title-labelled thumbnails).
"""
import io
import json
import os
import sys
import time

import requests
from PIL import Image, ImageDraw

UA = ("PurdueBlender-second-pass/1.0 (research for a Purdue campus 3D model; "
      "contact via github.com/gotse) python-requests")
S = requests.Session()
S.headers["User-Agent"] = UA
API = "https://commons.wikimedia.org/w/api.php"

BBOX = (-86.9140, 40.4283, -86.9112, 40.4303)  # MSEE + streets around it

QUERIES = [
    "MSEE Purdue", "Materials and Electrical Engineering Purdue",
    "Materials Science and Electrical Engineering Purdue",
    "Northwestern Avenue West Lafayette", "Wang Hall Purdue",
    "Purdue Electrical Engineering Building", "Purdue Physics Building",
    "Purdue skywalk", "Purdue pedestrian bridge engineering",
    "Northwestern Avenue parking garage Purdue", "Purdue Hayes",
    "Purdue Research Park Wang", "Brown Atrium Purdue", "Purdue ECE",
    "Purdue Mall engineering buildings", "Stadium Avenue Purdue",
]
CATS = [
    "Category:Purdue University buildings",
    "Category:Buildings of Purdue University",
    "Category:Purdue University campus",
    "Category:Purdue University West Lafayette campus",
]


def get(params, tries=3):
    params = dict(params, format="json", formatversion=2)
    for i in range(tries):
        try:
            r = S.get(API, params=params, timeout=40)
            return r.json()
        except Exception as e:  # noqa: BLE001
            print("  retry", i, e)
            time.sleep(3)
    return {}


def panoramax(out):
    url = "https://api.panoramax.xyz/api/search"
    res = {"url": url, "bbox": BBOX, "items": [], "error": None}
    try:
        r = S.get(url, params={"bbox": ",".join(str(v) for v in BBOX),
                               "limit": 100}, timeout=60)
        res["http"] = r.status_code
        js = r.json()
        for f in js.get("features", []):
            p = f.get("properties", {})
            g = f.get("geometry", {}).get("coordinates")
            assets = f.get("assets", {})
            res["items"].append({
                "id": f.get("id"), "coords": g,
                "datetime": p.get("datetime"),
                "heading": p.get("view:azimuth"),
                "license": p.get("license"),
                "provider": [x.get("name") for x in f.get("providers", [])],
                "thumb": (assets.get("thumb") or {}).get("href"),
                "sd": (assets.get("sd") or {}).get("href"),
                "hd": (assets.get("hd") or {}).get("href"),
            })
    except Exception as e:  # noqa: BLE001
        res["error"] = repr(e)
    print("panoramax:", res.get("http"), "items", len(res["items"]),
          "error", res["error"])
    for it in res["items"][:40]:
        print("  ", it["id"], it["coords"], it["datetime"], it["heading"],
              it["license"])
    return res


def commons_search():
    hits = {}
    for q in QUERIES:
        js = get({"action": "query", "list": "search", "srsearch": q,
                  "srnamespace": 6, "srlimit": 30})
        titles = [h["title"] for h in js.get("query", {}).get("search", [])]
        print("Q", repr(q), len(titles))
        for t in titles:
            hits.setdefault(t, []).append(q)
        time.sleep(0.5)
    for c in CATS:
        js = get({"action": "query", "list": "categorymembers", "cmtitle": c,
                  "cmlimit": 200, "cmtype": "file|subcat"})
        mem = [m["title"] for m in js.get("query", {}).get("categorymembers", [])]
        print("C", c, len(mem))
        for t in mem:
            hits.setdefault(t, []).append(c)
        time.sleep(0.5)
    return hits


KEYS = ("msee", "material", "electrical", "northwestern", "wang", "physics",
        "skywalk", "bridge", "atrium", "ece", "engineering", "hayes",
        "garage", "stadium")


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    res = {"panoramax": panoramax(out)}
    hits = commons_search()
    files = sorted(t for t in hits if t.startswith("File:"))
    subcats = sorted(t for t in hits if t.startswith("Category:"))
    res["commons_files"] = {t: hits[t] for t in files}
    res["commons_subcats"] = subcats
    print("files", len(files), "subcats", len(subcats))
    for c in subcats:
        print("  SUBCAT", c)
    cand = [t for t in files if any(k in t.lower() for k in KEYS)]
    print("candidates", len(cand))
    for t in cand:
        print("  ", t, "|", ";".join(hits[t])[:80])
    # thumbnails of candidates (max 40) for a contact sheet
    thumbs = []
    for i in range(0, min(len(cand), 40), 10):
        chunk = cand[i:i + 10]
        js = get({"action": "query", "titles": "|".join(chunk),
                  "prop": "imageinfo", "iiprop": "url|size|extmetadata",
                  "iiurlwidth": 360})
        for p in js.get("query", {}).get("pages", []):
            ii = (p.get("imageinfo") or [{}])[0]
            em = ii.get("extmetadata", {})
            rec = {"title": p.get("title"), "thumb": ii.get("thumburl"),
                   "url": ii.get("url"), "w": ii.get("width"),
                   "h": ii.get("height"),
                   "license": em.get("LicenseShortName", {}).get("value"),
                   "artist": em.get("Artist", {}).get("value", "")[:120],
                   "date": em.get("DateTimeOriginal", {}).get("value", "")[:40]}
            thumbs.append(rec)
    res["candidates"] = thumbs
    tiles = []
    for k, rec in enumerate(thumbs):
        if not rec.get("thumb"):
            continue
        try:
            r = S.get(rec["thumb"], timeout=40)
            im = Image.open(io.BytesIO(r.content)).convert("RGB")
            im.thumbnail((360, 260))
            fn = os.path.join(out, "cand_%02d.jpg" % k)
            im.save(fn, quality=85)
            rec["local_thumb"] = fn
            tiles.append((rec, im))
        except Exception as e:  # noqa: BLE001
            print("  thumb fail", rec["title"], e)
        time.sleep(0.3)
    for it in res["panoramax"]["items"][:12]:
        if not it.get("thumb"):
            continue
        try:
            r = S.get(it["thumb"], timeout=40)
            im = Image.open(io.BytesIO(r.content)).convert("RGB")
            im.thumbnail((360, 260))
            tiles.append(({"title": "PANORAMAX %s hd%s" % (it["id"][:8], it["heading"])}, im))
        except Exception as e:  # noqa: BLE001
            print("  pmx thumb fail", e)
    if tiles:
        cols = 4
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 370, rows * 290), (255, 255, 255))
        d = ImageDraw.Draw(sheet)
        for k, (rec, im) in enumerate(tiles):
            x, y = (k % cols) * 370, (k // cols) * 290
            sheet.paste(im, (x + 5, y + 24))
            d.text((x + 5, y + 4), ("%d " % k) + rec["title"][5:60], fill=(0, 0, 0))
        if sheet.width > 1600:
            sheet = sheet.resize((1600, int(sheet.height * 1600 / sheet.width)))
        sheet.save(os.path.join(out, "contact_evidence2.jpg"), quality=85)
        print("sheet", len(tiles))
    with open(os.path.join(out, "evidence_search2.json"), "w",
              encoding="utf-8") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
