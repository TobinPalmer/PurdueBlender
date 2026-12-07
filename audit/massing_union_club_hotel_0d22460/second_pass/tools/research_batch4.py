"""Union Club Hotel second pass, research batch 4 (plain Python; cache outputs only).

Goal: find photographs of the faces the r01 review flagged as unphotographed (west faces,
north face of the 1955 north block, north courtyard faces).

Parts (run all by default, or name them on the command line):
  ecoll    Purdue e-Archives (CONTENTdm public web services): collection list
  earch    e-Archives dmQuery over all collections for Union terms (title/subject/description),
           thumbnails of image records -> cache/earchives2/, cache/tmp/contact_ear2_*.jpg
  commons  Wikimedia Commons (MediaWiki API): Category:Purdue Memorial Union (+ subcats) and a
           file search; thumbnails -> cache/commons4/, cache/tmp/contact_cm4_*.jpg
"""
import json
import os
import re
import sys
import time

import requests
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fetch_refs as FR  # noqa: E402

CACHE = FR.CACHE
TMP = os.path.join(CACHE, "tmp")
EAR = os.path.join(CACHE, "earchives2")
CM = os.path.join(CACHE, "commons4")
BASE = "https://earchives.lib.purdue.edu"
API = "https://commons.wikimedia.org/w/api.php"
FONT = ImageFont.load_default()
S = requests.Session()
S.headers.update({"User-Agent": FR.UA})


def sheet(items, out, cols=6, cw=300, ch=260):
    """items: list of (path, label)."""
    if not items:
        print("SHEET none ->", out)
        return
    rows = (len(items) + cols - 1) // cols
    W = Image.new("RGB", (cols * cw, rows * (ch + 24)), (255, 255, 255))
    d = ImageDraw.Draw(W)
    for i, (p, lab) in enumerate(items):
        try:
            im = Image.open(p).convert("RGB")
        except Exception:  # noqa: BLE001
            continue
        im.thumbnail((cw - 6, ch - 6))
        x, y = (i % cols) * cw, (i // cols) * (ch + 24)
        W.paste(im, (x + 3, y + 3))
        d.text((x + 3, y + ch), lab[:48], fill=(0, 0, 0), font=FONT)
        d.text((x + 3, y + ch + 11), lab[48:96], fill=(0, 0, 0), font=FONT)
    W.save(out, quality=85)
    print("SHEET", len(items), "->", out)


def get_json(u):
    try:
        r = S.get(u, timeout=60)
    except Exception as e:  # noqa: BLE001
        print("GET error", u[:100], e)
        return None
    if r.status_code != 200:
        print("GET", r.status_code, u[:120])
        return None
    try:
        return r.json()
    except ValueError:
        print("not json", u[:100], r.text[:120].replace("\n", " "))
        return None


def part_ecoll():
    d = get_json(BASE + "/digital/bl/dmwebservices/index.php?q=dmGetCollectionList/json")
    os.makedirs(EAR, exist_ok=True)
    if d is None:
        return
    json.dump(d, open(os.path.join(EAR, "collections.json"), "w", encoding="utf-8"), indent=1)
    for c in d:
        print("COLL %-16s %s" % (c.get("alias", "").strip("/"), c.get("name", "")[:90]))


def part_earch():
    os.makedirs(EAR, exist_ok=True)
    terms = ["memorial union", "union club", "union building", "union hotel", "union addition",
             "union north", "union aerial", "union construction", "memorial union aerial",
             "union west", "union terrace", "union parking"]
    found = {}
    for term in terms:
        t = term.replace(" ", "+")
        for start in (1, 201):
            u = (BASE + "/digital/bl/dmwebservices/index.php?q=dmQuery/all/CISOSEARCHALL^%s^all^and/"
                 "title!subjec!descri!date/title/200/%d/0/0/0/0/0/json" % (t, start))
            d = get_json(u)
            if not d:
                break
            recs = d.get("records") or []
            tot = (d.get("pager") or {}).get("total")
            print("EAR %-24s start %d: %d records (total %s)" % (term, start, len(recs), tot))
            for rec in recs:
                key = "%s/%s" % (rec.get("collection", "").strip("/"), rec.get("pointer"))
                if key not in found:
                    found[key] = {"alias": rec.get("collection", "").strip("/"), "ptr": rec.get("pointer"),
                                  "filetype": rec.get("filetype"), "title": rec.get("title") or "",
                                  "subjec": (rec.get("subjec") or "")[:200],
                                  "descri": (rec.get("descri") or "")[:300], "date": rec.get("date") or "",
                                  "terms": [term]}
                elif term not in found[key]["terms"]:
                    found[key]["terms"].append(term)
            if not tot or int(tot) <= start + 199:
                break
            time.sleep(1)
        time.sleep(1)
    json.dump(found, open(os.path.join(EAR, "search.json"), "w", encoding="utf-8"), indent=1)
    by = {}
    for f in found.values():
        by.setdefault(f["alias"], []).append(f)
    for a, L in sorted(by.items(), key=lambda kv: -len(kv[1])):
        fts = {}
        for f in L:
            fts[f["filetype"]] = fts.get(f["filetype"], 0) + 1
        print("ALIAS %-16s %4d %s" % (a, len(L), fts))
    img = [f for f in found.values() if (f["filetype"] or "").lower() in ("jpg", "jp2", "tif", "png", "cpd")
           and re.search(r"union", f["title"] + " " + f["subjec"] + " " + f["descri"], re.I)
           and not re.search(r"debris|pharmac|exponent|newsletter|catalog|minutes", f["alias"], re.I)]
    print("EAR image-like union records:", len(img))
    items = []
    for f in img[:240]:
        p = os.path.join(EAR, "%s_%s.jpg" % (f["alias"], f["ptr"]))
        if not os.path.exists(p):
            for u in (BASE + "/digital/api/singleitem/collection/%s/id/%s/thumbnail" % (f["alias"], f["ptr"]),
                      BASE + "/utils/getthumbnail/collection/%s/id/%s" % (f["alias"], f["ptr"])):
                try:
                    r = S.get(u, timeout=60)
                except Exception:  # noqa: BLE001
                    continue
                if r.status_code == 200 and r.headers.get("Content-Type", "").startswith("image"):
                    open(p, "wb").write(r.content)
                    break
            time.sleep(0.4)
        if os.path.exists(p):
            items.append((p, "%s/%s %s %s" % (f["alias"], f["ptr"], f["date"][:10], f["title"][:70])))
        print("  %s/%s [%s] %s | %s | %s" % (f["alias"], f["ptr"], f["filetype"], f["title"][:70],
                                            f["date"][:12], f["descri"][:90].replace("\n", " ")))
    for k in range(0, len(items), 48):
        sheet(items[k:k + 48], os.path.join(TMP, "contact_ear2_%02d.jpg" % (k // 48)))


def cm_query(params):
    params = dict(params, format="json", formatversion="2")
    d = get_json(API + "?" + "&".join("%s=%s" % (k, requests.utils.quote(str(v), safe="|:")) for k, v in params.items()))
    time.sleep(0.5)
    return d or {}


def part_commons():
    os.makedirs(CM, exist_ok=True)
    titles, cats, seen = [], ["Category:Purdue Memorial Union"], set()
    while cats and len(seen) < 12:
        c = cats.pop(0)
        if c in seen:
            continue
        seen.add(c)
        d = cm_query({"action": "query", "list": "categorymembers", "cmtitle": c, "cmtype": "file|subcat",
                      "cmlimit": 500})
        for m in (d.get("query") or {}).get("categorymembers", []):
            if m["ns"] == 14:
                cats.append(m["title"])
            elif m["ns"] == 6 and m["title"] not in titles:
                titles.append(m["title"])
        print("CM", c, "->", len(titles), "files so far")
    for q in ("Union Club Hotel Purdue", "Purdue Memorial Union north", "Purdue Memorial Union west",
              "Purdue Memorial Union Grant Street"):
        d = cm_query({"action": "query", "list": "search", "srsearch": q, "srnamespace": 6, "srlimit": 100})
        n0 = len(titles)
        for m in (d.get("query") or {}).get("search", []):
            if m["title"] not in titles:
                titles.append(m["title"])
        print("CM search", q, "+%d" % (len(titles) - n0))
    info = {}
    for k in range(0, len(titles), 40):
        d = cm_query({"action": "query", "titles": "|".join(titles[k:k + 40]), "prop": "imageinfo",
                      "iiprop": "url|extmetadata|size", "iiurlwidth": 320})
        for pg in (d.get("query") or {}).get("pages", []):
            ii = (pg.get("imageinfo") or [{}])[0]
            em = ii.get("extmetadata") or {}
            desc = re.sub(r"<[^>]+>", "", (em.get("ImageDescription") or {}).get("value", ""))[:200]
            info[pg["title"]] = {"thumb": ii.get("thumburl"), "url": ii.get("url"), "w": ii.get("width"),
                                 "h": ii.get("height"), "desc": desc,
                                 "date": re.sub(r"<[^>]+>", "", (em.get("DateTimeOriginal") or {}).get("value", ""))[:20],
                                 "artist": re.sub(r"<[^>]+>", "", (em.get("Artist") or {}).get("value", ""))[:60],
                                 "license": (em.get("LicenseShortName") or {}).get("value", "")}
    json.dump(info, open(os.path.join(CM, "files.json"), "w", encoding="utf-8"), indent=1)
    items = []
    for i, (t, f) in enumerate(info.items()):
        p = os.path.join(CM, "f%03d.jpg" % i)
        if f["thumb"] and not os.path.exists(p):
            try:
                r = S.get(f["thumb"], timeout=60)
                if r.status_code == 200:
                    open(p, "wb").write(r.content)
            except Exception:  # noqa: BLE001
                pass
            time.sleep(0.3)
        print("  f%03d %s | %s | %s | %s" % (i, t[5:80], f["date"], f["w"], f["desc"][:100].replace("\n", " ")))
        if os.path.exists(p):
            items.append((p, "f%03d %s" % (i, t[5:90])))
    for k in range(0, len(items), 48):
        sheet(items[k:k + 48], os.path.join(TMP, "contact_cm4_%02d.jpg" % (k // 48)))


if __name__ == "__main__":
    parts = sys.argv[1:] or ["ecoll", "earch", "commons"]
    for p in parts:
        print("=== part", p)
        globals()["part_" + p]()
