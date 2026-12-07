"""MSEE evidence search round 4: Purdue e-Archives (CONTENTdm dmwebservices, documented by OCLC).
Browse the 'pbuildings' collection titles and run exact-phrase searches; thumbnail sheet of candidates.
Usage: python evidence_search4.py <outdir>"""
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
DM = BASE + "/digital/bl/dmwebservices/index.php?q="


def q(path):
    r = S.get(DM + path, timeout=60)
    return r.json()


def search(alias, term, mode="all", maxrecs=200, start=1):
    s = "CISOSEARCHALL^" + urllib.parse.quote(term).replace("%20", "+") + "^" + mode + "^and"
    return q("dmQuery/%s/%s/title!descri!date!subjec/title/%d/%d/0/0/0/0/0/0/json" % (alias, s, maxrecs, start))


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    res = {}
    # 1. collection info for pbuildings
    try:
        res["pbuildings_info"] = q("dmGetCollectionParameters/pbuildings/json")
    except Exception as e:  # noqa: BLE001
        res["pbuildings_info"] = repr(e)
    # 2. browse all pbuildings titles
    titles, start = [], 1
    while True:
        js = q("dmQuery/pbuildings/0/title!descri!date/title/1024/%d/0/0/0/0/0/0/json" % start)
        recs = js.get("records", [])
        titles += [{"pointer": x.get("pointer"), "title": x.get("title"), "date": x.get("date"),
                    "descri": x.get("descri") if isinstance(x.get("descri"), str) else ""} for x in recs]
        tot = int(js.get("pager", {}).get("total", 0) or 0)
        start += 1024
        if start > tot or not recs:
            break
        time.sleep(1)
    res["pbuildings_titles"] = titles
    print("pbuildings total", len(titles))
    kw = ("material", "msee", "electrical", "geoscience", "physics", "aerial", "skywalk", "bridge",
          "northwestern", "engineering mall", "brown", "wang", "e.e.")
    cand = [("pbuildings", t["pointer"], t["title"], t["date"]) for t in titles
            if any(k in ((t["title"] or "") + " " + (t["descri"] or "")).lower() for k in kw)]
    for c in cand:
        print("  PB", c[1], "|", (c[2] or "")[:100], "|", c[3])
    # 3. exact phrases across all collections
    for term in ("Materials and Electrical Engineering Building", "MSEE building", "Engineering and Geoscience",
                 "Materials and Electrical Engineering"):
        try:
            js = search("all", term, mode="exact", maxrecs=100)
        except Exception as e:  # noqa: BLE001
            print("EX fail", term, e)
            continue
        recs = js.get("records", [])
        print("EX", repr(term), js.get("pager", {}).get("total"))
        res.setdefault("exact", {})[term] = [{"collection": x.get("collection"), "pointer": x.get("pointer"),
                                               "title": x.get("title"), "date": x.get("date")} for x in recs]
        for x in recs[:40]:
            print("    ", x.get("collection"), x.get("pointer"), "|", (x.get("title") or "")[:80], "|", x.get("date"))
            al = (x.get("collection") or "").strip("/")
            if al not in ("bot",) and (al, x.get("pointer")) not in [(c[0], c[1]) for c in cand]:
                cand.append((al, x.get("pointer"), x.get("title"), x.get("date")))
        time.sleep(1)
    res["candidates"] = cand
    tiles = []
    for al, ptr, title, date in cand[:40]:
        url = "%s/utils/getthumbnail/collection/%s/id/%s" % (BASE, al, ptr)
        try:
            r = S.get(url, timeout=40)
            im = Image.open(io.BytesIO(r.content)).convert("RGB")
            im.thumbnail((360, 260))
            tiles.append(("%s/%s %s %s" % (al, ptr, (title or "")[:36], date or ""), im))
        except Exception as e:  # noqa: BLE001
            print("  thumb fail", al, ptr, e)
        time.sleep(0.4)
    if tiles:
        cols = 4
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 370, rows * 290), (255, 255, 255))
        d = ImageDraw.Draw(sheet)
        for k, (lab, im) in enumerate(tiles):
            x, y = (k % cols) * 370, (k // cols) * 290
            sheet.paste(im, (x + 5, y + 24))
            d.text((x + 5, y + 4), "%d %s" % (k, lab[:58]), fill=(0, 0, 0))
        if sheet.width > 1600:
            sheet = sheet.resize((1600, int(sheet.height * 1600 / sheet.width)))
        sheet.save(os.path.join(out, "contact_earchives4.jpg"), quality=85)
        print("sheet", len(tiles))
    with open(os.path.join(out, "evidence_search4.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    print("done")


if __name__ == "__main__":
    main()
