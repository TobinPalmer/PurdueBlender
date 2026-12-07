"""MSEE evidence search round 6: full-resolution copies of Purdue e-Archives pbuildings/315 ('Addition To
Electrical Engineering Building', 1987 architect's elevations = MSEE) and pbuildings/1137 (view out through the
MSEE fanlight to Hovde Hall), via documented CONTENTdm services (dmwebservices dmGetItemInfo /
dmGetCompoundObjectInfo / dmGetImageInfo, IIIF Image API, utils/getfile).  Also exact-phrase searches for
more drawings.  Cache-only (Purdue copyright).  Usage: python evidence_search6.py <outdir> [architect terms...]"""
import io
import json
import os
import sys
import time
import urllib.parse

import requests
from PIL import Image

UA = ("PurdueBlender-second-pass/1.0 (research for a Purdue campus 3D model; "
      "contact via github.com/gotse) python-requests")
S = requests.Session()
S.headers["User-Agent"] = UA
BASE = "https://earchives.lib.purdue.edu"
DM = BASE + "/digital/bl/dmwebservices/index.php?q="


def q(path):
    r = S.get(DM + path, timeout=60)
    try:
        return r.json()
    except Exception:  # noqa: BLE001
        return {"_raw": r.text[:400]}


def fetch(urls):
    for u in urls:
        try:
            r = S.get(u, timeout=90)
            ct = r.headers.get("content-type", "")
            if r.status_code == 200 and (ct.startswith("image") or r.content[:3] == b"\xff\xd8\xff"):
                return Image.open(io.BytesIO(r.content)).convert("RGB"), u
            print("   x", r.status_code, ct[:30], u[:110])
        except Exception as e:  # noqa: BLE001
            print("   x", repr(e)[:80], u[:110])
        time.sleep(0.6)
    return None, None


def grab(al, ptr, out, tag):
    info = q("dmGetImageInfo/%s/%s/json" % (al, ptr))
    w, h = int(info.get("width", 0) or 0), int(info.get("height", 0) or 0)
    print(" imageinfo", al, ptr, w, h, info.get("filename"))
    urls = ["%s/iiif/2/%s:%s/full/full/0/default.jpg" % (BASE, al, ptr),
            "%s/utils/getfile/collection/%s/id/%s/filename/%s.jpg" % (BASE, al, ptr, ptr)]
    if w and h:
        urls.append("%s/utils/ajaxhelper/?CISOROOT=%s&CISOPTR=%s&action=2&DMSCALE=100&DMWIDTH=%d&DMHEIGHT=%d&DMX=0&DMY=0"
                    % (BASE, al, ptr, w, h))
    im, u = fetch(urls)
    if im:
        p = os.path.join(out, "%s_%s_%s_full.jpg" % (tag, al, ptr))
        im.save(p, quality=92)
        print(" saved", p, im.size, u[:90])
    return {"pointer": ptr, "imageinfo": info, "size": (im.size if im else None), "url": u}


def main():
    out = sys.argv[1]
    terms = sys.argv[2:]
    os.makedirs(out, exist_ok=True)
    res = {"retrieved": time.strftime("%Y-%m-%dT%H:%M:%S")}
    for ptr in (315, 1137, 311):
        info = q("dmGetItemInfo/pbuildings/%d/json" % ptr)
        keep = {k: v for k, v in info.items() if isinstance(v, str) and v}
        print("ITEM", ptr, json.dumps(keep)[:900])
        res["item_%d" % ptr] = keep
        cpd = q("dmGetCompoundObjectInfo/pbuildings/%d/json" % ptr)
        pages = []
        if isinstance(cpd, dict) and cpd.get("page"):
            pg = cpd["page"]
            pg = pg if isinstance(pg, list) else [pg]
            pages = [(p.get("pagetitle"), p.get("pageptr")) for p in pg]
        print(" compound pages", pages[:20])
        res["pages_%d" % ptr] = pages
        targets = [int(p[1]) for p in pages] if pages else [ptr]
        res["grab_%d" % ptr] = [grab("pbuildings", t, out, "pb%d" % ptr) for t in targets[:8]]
        time.sleep(1)
    # more drawings / photos: exact phrases across all collections
    phrases = ["Addition to Electrical Engineering", "Electrical Engineering addition", "Electrical Engineering Building addition",
               "Materials Science and Electrical Engineering"] + terms
    for t in phrases:
        s = "CISOSEARCHALL^" + urllib.parse.quote(t).replace("%20", "+") + "^exact^and"
        js = q("dmQuery/all/%s/title!descri!date/title/60/1/1/0/0/0/0/0/json" % s)
        recs = js.get("records", []) if isinstance(js, dict) else []
        print("EX", repr(t), (js.get("pager", {}) or {}).get("total") if isinstance(js, dict) else None)
        for x in recs[:30]:
            print("    ", x.get("collection"), x.get("pointer"), "|", (x.get("title") or "")[:70], "|",
                  (x.get("descri") if isinstance(x.get("descri"), str) else "")[:90], "|", x.get("date"))
        res["ex_" + t] = [{"c": x.get("collection"), "p": x.get("pointer"), "t": x.get("title"), "d": x.get("date")}
                          for x in recs]
        time.sleep(1)
    with open(os.path.join(out, "evidence_search6.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    print("done")


if __name__ == "__main__":
    main()
