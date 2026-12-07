"""MSEE evidence search round 3: Purdue e-Archives (CONTENTdm dmwebservices, documented by OCLC) and
OpenStreetMap Overpass (building tags, image links).  Usage: python evidence_search3.py <outdir>"""
import io
import json
import os
import sys
import time
import urllib.parse

import requests
from PIL import Image, ImageDraw

UA = ("PurdueBlender-second-pass/1.0 (research for a Purdue campus 3D model; "
      "contact via github.com/gotse) python-requests")
S = requests.Session()
S.headers["User-Agent"] = UA
BASE = "https://earchives.lib.purdue.edu"
TERMS = ["Materials and Electrical Engineering", "MSEE", "Engineering and Geoscience",
         "Electrical Engineering Building", "Northwestern Avenue", "aerial campus engineering",
         "skywalk", "pedestrian bridge physics", "Max W. Brown", "Kettelhut"]


def dmquery(term, out):
    s = "CISOSEARCHALL^" + urllib.parse.quote_plus(term).replace("%2B", "+") + "^all^and"
    url = (BASE + "/digital/bl/dmwebservices/index.php?q=dmQuery/all/" + s +
           "/title!descri!date!subjec/title/60/1/0/0/0/0/0/0/json")
    try:
        r = S.get(url, timeout=60)
    except Exception as e:  # noqa: BLE001
        return {"term": term, "error": repr(e)}
    rec = {"term": term, "http": r.status_code, "url": url}
    if r.status_code != 200:
        rec["body"] = r.text[:200]
        return rec
    try:
        js = r.json()
    except Exception:  # noqa: BLE001
        rec["body"] = r.text[:200]
        return rec
    rec["total"] = js.get("pager", {}).get("total")
    rec["records"] = [{"collection": x.get("collection"), "pointer": x.get("pointer"),
                       "title": x.get("title"), "date": x.get("date"),
                       "descri": (x.get("descri") or "")[:160] if isinstance(x.get("descri"), str) else ""}
                      for x in js.get("records", [])]
    return rec


def overpass():
    q = ('[out:json][timeout:60];(way["building"](40.4286,-86.9136,40.4300,-86.9116);'
         'relation["building"](40.4286,-86.9136,40.4300,-86.9116););out tags center;')
    try:
        r = S.post("https://overpass-api.de/api/interpreter", data={"data": q}, timeout=90)
        js = r.json()
        return [{"id": e.get("id"), "type": e.get("type"), "tags": e.get("tags"),
                 "center": e.get("center")} for e in js.get("elements", [])]
    except Exception as e:  # noqa: BLE001
        return [{"error": repr(e)}]


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    res = {"earchives": [], "overpass": overpass()}
    for el in res["overpass"]:
        t = el.get("tags") or {}
        print("OSM", el.get("type"), el.get("id"), t.get("name"), t.get("building"),
              {k: v for k, v in t.items() if k in ("image", "wikimedia_commons", "wikidata",
                                                    "building:levels", "roof:shape", "height",
                                                    "building:colour", "roof:colour")})
    blocked = False
    for term in TERMS:
        rec = dmquery(term, out)
        res["earchives"].append(rec)
        print("EA", repr(term), rec.get("http"), "total", rec.get("total"), rec.get("error", ""),
              rec.get("body", "")[:120].replace("\n", " "))
        if rec.get("http") in (401, 403, 429) or rec.get("error"):
            blocked = True
            break
        time.sleep(1.0)
    seen, tiles = set(), []
    if not blocked:
        for rec in res["earchives"]:
            for x in rec.get("records", [])[:25]:
                key = (x["collection"], x["pointer"])
                if key in seen:
                    continue
                seen.add(key)
                print("   ", x["collection"], x["pointer"], "|", (x["title"] or "")[:90], "|", x["date"])
        kw = ("material", "msee", "geoscience", "electrical", "aerial", "skywalk", "bridge",
              "northwestern", "brown", "construction")
        cand = []
        for rec in res["earchives"]:
            for x in rec.get("records", []):
                t = (x.get("title") or "").lower() + " " + (x.get("descri") or "").lower()
                if any(k in t for k in kw) and (x["collection"], x["pointer"]) not in [c[:2] for c in cand]:
                    cand.append((x["collection"], x["pointer"], x["title"]))
        for coll, ptr, title in cand[:32]:
            alias = coll.strip("/")
            url = "%s/utils/getthumbnail/collection/%s/id/%s" % (BASE, alias, ptr)
            try:
                r = S.get(url, timeout=40)
                im = Image.open(io.BytesIO(r.content)).convert("RGB")
                im.thumbnail((360, 260))
                tiles.append(("%s/%s %s" % (alias, ptr, (title or "")[:44]), im))
            except Exception as e:  # noqa: BLE001
                print("  thumb fail", alias, ptr, e)
            time.sleep(0.5)
    if tiles:
        cols = 4
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 370, rows * 290), (255, 255, 255))
        d = ImageDraw.Draw(sheet)
        for k, (lab, im) in enumerate(tiles):
            x, y = (k % cols) * 370, (k // cols) * 290
            sheet.paste(im, (x + 5, y + 24))
            d.text((x + 5, y + 4), "%d %s" % (k, lab), fill=(0, 0, 0))
        if sheet.width > 1600:
            sheet = sheet.resize((1600, int(sheet.height * 1600 / sheet.width)))
        sheet.save(os.path.join(out, "contact_earchives.jpg"), quality=85)
        print("sheet", len(tiles))
    with open(os.path.join(out, "evidence_search3.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    print("done")


if __name__ == "__main__":
    main()
