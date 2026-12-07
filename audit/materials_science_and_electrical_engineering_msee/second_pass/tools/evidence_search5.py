"""MSEE evidence search round 5: Purdue e-Archives (CONTENTdm dmwebservices + IIIF/ajaxhelper image
service, both documented by OCLC). Finish the pbuildings title browse (records > 1024), fetch item info
and larger images for MSEE candidates (pbuildings 1137 'Materials and Electrical Engineering', 315/311
'Electrical Engineering, addition', 2481/2488), and locate the matching pages inside the compound
objects hit by the exact phrase 'MSEE building' (docptr search). Images stay cache-only.
Usage: python evidence_search5.py <outdir>"""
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
KW = ("material", "msee", "electrical", "geoscience", "aerial", "skywalk", "bridge", "northwestern",
      "engineering mall", "max w", "wang", "e.e.", "physics", "kettelhut")


def q(path):
    r = S.get(DM + path, timeout=60)
    return r.json()


def sstr(term, field="CISOSEARCHALL", mode="all"):
    return field + "^" + urllib.parse.quote(term).replace("%20", "+") + "^" + mode + "^and"


def get_image(al, ptr, px=1400):
    urls = ["%s/iiif/2/%s:%s/full/!%d,%d/0/default.jpg" % (BASE, al, ptr, px, px),
            "%s/digital/iiif/2/%s:%s/full/!%d,%d/0/default.jpg" % (BASE, al, ptr, px, px),
            "%s/utils/ajaxhelper/?CISOROOT=%s&CISOPTR=%s&action=2&DMSCALE=100&DMWIDTH=%d&DMHEIGHT=%d&DMX=0&DMY=0"
            % (BASE, al, ptr, px, px)]
    for u in urls:
        try:
            r = S.get(u, timeout=60)
            if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
                return Image.open(io.BytesIO(r.content)).convert("RGB"), u
        except Exception:  # noqa: BLE001
            pass
        time.sleep(0.5)
    return None, None


def item_info(al, ptr):
    try:
        js = q("dmGetItemInfo/%s/%s/json" % (al, ptr))
    except Exception as e:  # noqa: BLE001
        return {"error": repr(e)}
    keep = {}
    for k, v in js.items():
        if isinstance(v, str) and v and k not in ("full", "transc"):
            keep[k] = v[:600]
    return keep


def sheet(tiles, path, cols=2, w=780, h=560):
    rows = (len(tiles) + cols - 1) // cols
    sh = Image.new("RGB", (cols * (w + 10), rows * (h + 30)), (255, 255, 255))
    d = ImageDraw.Draw(sh)
    for k, (lab, im) in enumerate(tiles):
        im = im.copy()
        im.thumbnail((w, h))
        x, y = (k % cols) * (w + 10), (k // cols) * (h + 30)
        sh.paste(im, (x + 5, y + 24))
        d.text((x + 5, y + 4), "%d %s" % (k, lab[:110]), fill=(0, 0, 0))
    if sh.width > 1600:
        sh = sh.resize((1600, int(sh.height * 1600 / sh.width)))
    sh.save(path, quality=86)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    res = {"retrieved": time.strftime("%Y-%m-%dT%H:%M:%S"), "browse_more": [], "items": {}, "docptr_hits": {}}
    # 1. continue the pbuildings browse beyond the first 1024 records (ignore the capped pager)
    start = 1025
    while start < 6000:
        try:
            js = q("dmQuery/pbuildings/0/title!descri!date/title/1024/%d/0/0/0/0/0/0/json" % start)
        except Exception as e:  # noqa: BLE001
            print("browse fail", start, e)
            break
        recs = js.get("records", [])
        print("browse start", start, "recs", len(recs), "pager", js.get("pager", {}).get("total"))
        if not recs:
            break
        for x in recs:
            t = (x.get("title") or "") + " " + (x.get("descri") if isinstance(x.get("descri"), str) else "")
            if any(k in t.lower() for k in KW):
                res["browse_more"].append({"pointer": x.get("pointer"), "title": x.get("title"), "date": x.get("date")})
                print("  PB", x.get("pointer"), "|", (x.get("title") or "")[:100], "|", x.get("date"))
        start += 1024
        time.sleep(1)
    # 2. targeted pbuildings searches
    for term in ("Materials", "MSEE", "Max W. Brown", "Northwestern", "addition"):
        try:
            js = q("dmQuery/pbuildings/%s/title!descri!date/title/200/1/0/0/0/0/0/0/json" % sstr(term))
            for x in js.get("records", []):
                print("  PBQ", repr(term), x.get("pointer"), "|", (x.get("title") or "")[:90], "|", x.get("date"))
                res.setdefault("pb_search", {}).setdefault(term, []).append(
                    {"pointer": x.get("pointer"), "title": x.get("title"), "date": x.get("date")})
        except Exception as e:  # noqa: BLE001
            print("PBQ fail", term, e)
        time.sleep(1)
    cands = [("pbuildings", p) for p in (1137, 315, 311, 2481, 2488)]
    for b in res["browse_more"]:
        tl = (b["title"] or "").lower()
        if ("material" in tl or "msee" in tl or "max w" in tl) and ("pbuildings", b["pointer"]) not in cands:
            cands.append(("pbuildings", b["pointer"]))
    for term, lst in res.get("pb_search", {}).items():
        for b in lst:
            tl = (b["title"] or "").lower()
            if ("material" in tl or "msee" in tl) and ("pbuildings", b["pointer"]) not in cands:
                cands.append(("pbuildings", b["pointer"]))
    # 3. pages inside compound objects hit by 'MSEE building' / 'Materials and Electrical Engineering'
    pages = []
    for al, parent, term in (("debris", 57048, "MSEE"), ("debris", 59909, "MSEE"), ("debris", 62195, "MSEE"),
                             ("ua8", 9538, "Materials"), ("ua8", 9274, "Materials"), ("ua8", 9196, "Materials"),
                             ("ua180", 11704, "MSEE"), ("ua180", 11927, "MSEE"), ("ua35", 101, "Materials")):
        try:
            js = q("dmQuery/%s/%s/title/title/50/1/0/%d/0/0/0/0/json" % (al, sstr(term), parent))
            hits = [x.get("pointer") for x in js.get("records", [])]
        except Exception as e:  # noqa: BLE001
            hits = ["ERR " + repr(e)[:80]]
        print("DOCPTR", al, parent, term, hits[:8])
        res["docptr_hits"]["%s/%s" % (al, parent)] = hits
        good = [h for h in hits if isinstance(h, int) or (isinstance(h, str) and h.isdigit())]
        pages += [(al, int(h)) for h in good[:3]] if good else [(al, parent)]
        time.sleep(1)
    # 4. item info + images
    tiles_pb, tiles_pg = [], []
    for al, ptr in cands + pages:
        info = item_info(al, ptr)
        res["items"]["%s/%s" % (al, ptr)] = info
        im, u = get_image(al, ptr, 1600 if al == "pbuildings" else 1400)
        lab = "%s/%s %s %s" % (al, ptr, info.get("title", "")[:50], info.get("date", ""))
        print("ITEM", lab, "| img", (im.size if im else None), "|", (u or "")[:70])
        print("   descri:", info.get("descri", "")[:300].replace("\n", " "))
        print("   rights:", (info.get("rights", "") or info.get("righta", ""))[:160].replace("\n", " "))
        if im:
            im.save(os.path.join(out, "%s_%s.jpg" % (al, ptr)), quality=90)
            (tiles_pb if al == "pbuildings" else tiles_pg).append((lab, im))
        time.sleep(0.6)
    if tiles_pb:
        sheet(tiles_pb, os.path.join(out, "sheet_pb.jpg"))
    if tiles_pg:
        sheet(tiles_pg, os.path.join(out, "sheet_pages.jpg"), cols=3, w=520, h=700)
    with open(os.path.join(out, "evidence_search5.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    print("done", len(tiles_pb), len(tiles_pg))


if __name__ == "__main__":
    main()
