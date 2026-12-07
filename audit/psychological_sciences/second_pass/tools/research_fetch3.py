"""Third, targeted reference discovery pass for psychological_sciences (PSYC).

Documented public sources only, descriptive User-Agent, polite delays, backoff on HTTP 429:
  commons3 : Wikimedia Commons MediaWiki API: categories of the two known PSYC files (Mickrine 2014),
             the photographer's other uploads (same 2014-04-01 walk), and text searches (namespace 6)
             for PSYC and its neighbours (Peirce Hall, Class of 1950, Stanley Coulter, Elliott, Third St).
  hhs      : images used on the official Purdue HHS Psychological Sciences department page
  earch3   : Purdue e-Archives CONTENTdm IIIF image of pbuildings/2615 (Bell Tower aerial, 2007-10-30)
Raw output -> cache folder; compact summary -> audit/.../research/fetch3_summary.json
Usage: python research_fetch3.py [sections...]
"""
import json
import math
import re
import sys
import time
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageOps

WC = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences\research")
OUT = WC / "audit/psychological_sciences/second_pass/research"
for d in (CACHE, CACHE / "commons3_thumbs", CACHE / "hhs", CACHE / "earch3", CACHE / "sheets", OUT):
    d.mkdir(parents=True, exist_ok=True)

UA = ("PurdueBlenderSecondPass/1.0 (non-commercial Purdue campus 3D model research; "
      "reference discovery for one building; python-requests)")
S = requests.Session()
S.headers.update({"User-Agent": UA})
IMG_EXT = (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp")


def get(url, params=None, timeout=60, delay=2.0, tries=4, stream=False):
    r = None
    for k in range(tries):
        time.sleep(delay)
        try:
            r = S.get(url, params=params, timeout=timeout, stream=stream)
        except requests.RequestException as e:
            print("  request error", type(e).__name__, str(e)[:120])
            time.sleep(10 * (k + 1))
            continue
        if r.status_code in (429, 503, 504):
            ra = r.headers.get("Retry-After")
            wait = int(ra) if (ra and ra.isdigit()) else 20 * (k + 1)
            wait = min(wait, 90)
            print("  HTTP %d, waiting %ds" % (r.status_code, wait))
            time.sleep(wait)
            continue
        return r
    return r


def make_sheet(items, out_path, cols=6, tw=260, th=200, cap_h=34):
    rows = max(1, math.ceil(len(items) / cols))
    sheet = Image.new("RGB", (cols * (tw + 4), rows * (th + cap_h + 4)), (30, 30, 30))
    dr = ImageDraw.Draw(sheet)
    for k, (p, cap) in enumerate(items):
        x = (k % cols) * (tw + 4)
        y = (k // cols) * (th + cap_h + 4)
        try:
            im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
            im.thumbnail((tw, th))
            sheet.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
        except Exception:
            dr.text((x + 4, y + 4), "load error", fill=(255, 80, 80))
        for li, t in enumerate([cap[i:i + 42] for i in range(0, min(len(cap), 84), 42)]):
            dr.text((x + 2, y + th + 2 + li * 15), t, fill=(240, 240, 120))
    sheet.save(out_path, quality=85)


def commons(params):
    p = {"format": "json", "formatversion": "2"}
    p.update(params)
    r = get("https://commons.wikimedia.org/w/api.php", p, delay=2.0)
    r.raise_for_status()
    return r.json()


def strip_html(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()


def section_commons3(summary):
    known = ["File:Psychological Sciences Building Door.JPG", "File:Purdue Psychological Sciences Sign.JPG"]
    titles = {}
    cats = []
    try:
        js = commons({"action": "query", "prop": "categories", "titles": "|".join(known), "cllimit": "50"})
        for pg in js.get("query", {}).get("pages", []):
            for c in pg.get("categories", []) or []:
                cats.append(c["title"])
    except Exception as e:
        print("categories error", e)
    cats = sorted(set(cats))
    print("categories of known PSYC files:", cats)
    for c in cats:
        if re.search(r"Purdue|Lafayette|Psycholog|Peirce", c, re.I) and not re.search(r"Files by|license|CC-BY|GFDL|Self-published|uploaded", c, re.I):
            try:
                js = commons({"action": "query", "list": "categorymembers", "cmtitle": c, "cmtype": "file", "cmlimit": "200"})
                mem = [m["title"] for m in js.get("query", {}).get("categorymembers", [])]
                print("  cat", c, len(mem))
                for t in mem:
                    if re.search(r"Psycholog|Peirce|Coulter|1950|Elliott|Third|Mickrine", t, re.I):
                        titles.setdefault(t, {"via": "cat:" + c})
            except Exception as e:
                print("  catmembers error", c, e)
    # the photographer's other uploads
    try:
        js = commons({"action": "query", "list": "allimages", "aiuser": "Mickrine", "aisort": "timestamp", "ailimit": "200"})
        ups = [a["title"] for a in js.get("query", {}).get("allimages", [])]
        print("Mickrine uploads:", len(ups))
        for t in ups:
            titles.setdefault(t, {"via": "user:Mickrine"})
    except Exception as e:
        print("allimages error", e)
    queries = ["Psychological Sciences Purdue", "Psychological Sciences Building", "Purdue psychology building",
               "Peirce Hall Purdue", "Class of 1950 Lecture Hall", "Stanley Coulter Hall",
               "Elliott Hall of Music", "Purdue Third Street", "Purdue Memorial Mall west", "Purdue Lilly Hall"]
    for q in queries:
        try:
            js = commons({"action": "query", "list": "search", "srsearch": q, "srnamespace": "6", "srlimit": "40"})
            hits = [s["title"] for s in js.get("query", {}).get("search", [])]
            keep = [t for t in hits if t.lower().endswith(IMG_EXT)]
            print("search %-32s %d hits, %d images" % (q, len(hits), len(keep)))
            for t in keep:
                titles.setdefault(t, {"via": "search:" + q})
        except Exception as e:
            print("search error", q, e)
    # drop the obvious non-building files
    drop = re.compile(r"logo|seal|map\b|\.svg|portrait|headshot|basketball|football|team|concert|orchestra", re.I)
    names = [t for t in titles if not drop.search(t)]
    print("candidate titles:", len(names))
    info = []
    for i in range(0, len(names), 40):
        chunk = names[i:i + 40]
        try:
            js = commons({"action": "query", "prop": "imageinfo", "titles": "|".join(chunk),
                          "iiprop": "url|size|extmetadata", "iiurlwidth": "330"})
            for pg in js.get("query", {}).get("pages", []):
                ii = (pg.get("imageinfo") or [{}])[0]
                em = ii.get("extmetadata", {})
                info.append({
                    "title": pg["title"], "via": titles.get(pg["title"], {}).get("via"),
                    "url": ii.get("url"), "thumb": ii.get("thumburl"), "page": ii.get("descriptionurl"),
                    "w": ii.get("width"), "h": ii.get("height"),
                    "artist": strip_html(em.get("Artist", {}).get("value"))[:80],
                    "license": em.get("LicenseShortName", {}).get("value"),
                    "date": strip_html(em.get("DateTimeOriginal", {}).get("value"))[:40],
                    "desc": strip_html(em.get("ImageDescription", {}).get("value"))[:300],
                })
        except Exception as e:
            print("imageinfo error", e)
    items = []
    for k, it in enumerate(info):
        it["idx"] = "d%03d" % k
        if not it.get("thumb"):
            continue
        p = CACHE / "commons3_thumbs" / ("%s.jpg" % it["idx"])
        if not p.exists():
            r = get(it["thumb"], delay=1.0)
            if r is not None and r.status_code == 200:
                p.write_bytes(r.content)
        if p.exists():
            items.append((p, "%s %s" % (it["idx"], it["title"][5:70])))
    (CACHE / "commons3_candidates.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    nsheets = 0
    for s in range(0, len(items), 36):
        make_sheet(items[s:s + 36], CACHE / "sheets" / ("commons3_%02d.jpg" % (s // 36)))
        nsheets += 1
    summary["commons3"] = {"categories": cats, "titles": len(names), "with_info": len(info), "thumbs": len(items), "sheets": nsheets}
    print("commons3 done:", summary["commons3"])


HHS = [
    "https://hhs.purdue.edu/wp-content/uploads/2021/11/Hero_CFJ7328-FullRes-3x1-1.png",
    "https://hhs.purdue.edu/wp-content/uploads/2021/11/Background_CFJ6985-FullRes-16x4-1.png",
    "https://hhs.purdue.edu/wp-content/uploads/2021/11/UndergradPrograms_AAD4198-3x2-1.png",
    "https://hhs.purdue.edu/wp-content/uploads/2021/11/GradPrograms_CFJ7096-FullRes-3x2-1.png",
    "https://hhs.purdue.edu/wp-content/uploads/2021/11/DepartmentReseartch_AAT0315-3x2-1.png",
    "https://hhs.purdue.edu/wp-content/uploads/2021/11/CommunityEngagement_RJM2995-3x2-1.png",
    "https://hhs.purdue.edu/wp-content/uploads/2021/11/ConnectWithUs-16x4-1.png",
]


def section_hhs(summary):
    items, got = [], []
    for u in HHS:
        name = u.rsplit("/", 1)[1]
        p = CACHE / "hhs" / name
        if not p.exists():
            r = get(u, delay=1.5)
            if r is None or r.status_code != 200:
                print("hhs fail", r.status_code if r is not None else None, name)
                continue
            p.write_bytes(r.content)
        try:
            im = Image.open(p)
            got.append({"url": u, "file": str(p), "size": im.size})
            items.append((p, name[:60]))
        except Exception as e:
            print("hhs open error", name, e)
    if items:
        make_sheet(items, CACHE / "sheets" / "hhs_00.jpg", cols=4, tw=380, th=250)
    summary["hhs"] = got
    print("hhs done:", len(got))


def section_earch3(summary):
    got = []
    for alias, ptr in (("pbuildings", 2615),):
        p = CACHE / "earch3" / ("%s_%d_1600.jpg" % (alias, ptr))
        if not p.exists():
            for url in ("https://e-archives.lib.purdue.edu/digital/iiif/%s/%d/full/1600,/0/default.jpg" % (alias, ptr),
                        "https://e-archives.lib.purdue.edu/utils/ajaxhelper/?CISOROOT=%s&CISOPTR=%d&action=2&DMSCALE=100&DMWIDTH=1600&DMHEIGHT=1600" % (alias, ptr)):
                r = get(url, delay=2.0)
                if r is not None and r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
                    p.write_bytes(r.content)
                    break
                print("earch3 try failed", r.status_code if r is not None else None, url[:100])
        if p.exists():
            got.append({"alias": alias, "ptr": ptr, "file": str(p), "size": Image.open(p).size})
    summary["earch3"] = got
    print("earch3 done:", got)


if __name__ == "__main__":
    secs = sys.argv[1:] or ["hhs", "earch3", "commons3"]
    summary = {"retrieved": time.strftime("%Y-%m-%d"), "user_agent": UA}
    for s in secs:
        t0 = time.time()
        try:
            globals()["section_" + s](summary)
        except Exception as e:
            print("SECTION FAILED", s, type(e).__name__, e)
            summary[s] = {"error": str(e)[:300]}
        print("== %s %.0fs" % (s, time.time() - t0))
    (OUT / "fetch3_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
