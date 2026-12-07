"""Look for more public Hicks Library exterior photos (single pass, polite).

1. Wikimedia Commons API file search ("Hicks Undergraduate Library", "Hicks Library Purdue").
2. Purdue Libraries 2017 news post (west-entrance photo) - page HTML, then its images.
Downloads go to the cache folder; prints a summary and writes a contact sheet.

python fetch_more_refs.py <cache_dir>
"""
import json
import re
import sys
import time
from io import BytesIO
from pathlib import Path

import requests
from PIL import Image, ImageDraw

UA = "PurdueBlenderResearch/1.0 (hicks_library second-pass exterior research; contact gotsevrossen via GitHub)"
S = requests.Session()
S.headers["User-Agent"] = UA

cache = Path(sys.argv[1])
out_c = cache / "photos" / "commons"
out_b = cache / "photos" / "lib2017"
out_c.mkdir(parents=True, exist_ok=True)
out_b.mkdir(parents=True, exist_ok=True)
log = {"commons": [], "blog": []}


def get(url, **kw):
    time.sleep(1.0)
    return S.get(url, timeout=60, **kw)


# ---- 1. Commons
API = "https://commons.wikimedia.org/w/api.php"
titles = []
for q in ["Hicks Undergraduate Library", "Hicks Library Purdue", "John W. Hicks Undergraduate Library",
          "Purdue Hicks library"]:
    try:
        r = get(API, params={"action": "query", "list": "search", "srsearch": q, "srnamespace": 6,
                             "format": "json", "srlimit": 30})
        for it in r.json().get("query", {}).get("search", []):
            if it["title"] not in titles:
                titles.append(it["title"])
    except Exception as e:  # noqa
        print("commons search fail", q, e)
print("commons titles:", len(titles))
for t in titles:
    print("  T", t)
keep = [t for t in titles if re.search(r"hicks", t, re.I)]
for t in keep[:20]:
    try:
        r = get(API, params={"action": "query", "titles": t, "prop": "imageinfo", "format": "json",
                             "iiprop": "url|size|extmetadata", "iiurlwidth": 1600})
        pages = r.json()["query"]["pages"]
        for p in pages.values():
            ii = p.get("imageinfo", [{}])[0]
            md = ii.get("extmetadata", {})
            rec = {"title": t, "url": ii.get("descriptionurl"), "file_url": ii.get("url"),
                   "thumb": ii.get("thumburl"), "w": ii.get("width"), "h": ii.get("height"),
                   "license": md.get("LicenseShortName", {}).get("value"),
                   "artist": re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "")),
                   "date": md.get("DateTimeOriginal", {}).get("value"),
                   "desc": re.sub("<[^>]+>", "", md.get("ImageDescription", {}).get("value", ""))[:300]}
            if rec["thumb"]:
                im = get(rec["thumb"])
                fn = out_c / (re.sub(r"[^A-Za-z0-9_.-]+", "_", t.replace("File:", ""))[:90])
                if not fn.suffix.lower() in (".jpg", ".jpeg", ".png"):
                    fn = fn.with_suffix(".jpg")
                fn.write_bytes(im.content)
                rec["local"] = str(fn)
                rec["bytes"] = len(im.content)
            log["commons"].append(rec)
            print("  C", json.dumps(rec)[:400])
    except Exception as e:  # noqa
        print("commons info fail", t, e)

# ---- 2. Purdue Libraries 2017 post
BLOG = "https://blogs.lib.purdue.edu/news/2017/10/13/hicks-hours/"
try:
    r = get(BLOG)
    (out_b / "hicks-hours.html").write_bytes(r.content)
    print("blog", r.status_code, len(r.content))
    txt = r.text
    imgs = sorted(set(re.findall(r"https?://[^\s\"'<>]+?\.(?:jpe?g|png|webp)", txt, flags=re.I)))
    for u in imgs:
        print("  IMG", u)
    for m in re.finditer(r"(?is)<img[^>]+>", txt):
        tag = m.group(0)
        if re.search(r"hicks|entrance|IMG_", tag, re.I):
            print("  TAG", tag[:300])
    cand = [u for u in imgs if re.search(r"IMG_2087|hicks|entrance", u, re.I)]
    # prefer the largest variant (strip -WxH suffix)
    full = []
    for u in cand:
        full.append(re.sub(r"-\d{2,4}x\d{2,4}(?=\.(?:jpe?g|png|webp)$)", "", u, flags=re.I))
        full.append(u)
    seen = set()
    for u in full:
        if u in seen:
            continue
        seen.add(u)
        try:
            im = get(u)
            fn = out_b / re.sub(r"[^A-Za-z0-9_.-]+", "_", u.split("/")[-1])
            fn.write_bytes(im.content)
            dims = None
            try:
                dims = Image.open(BytesIO(im.content)).size
            except Exception:  # noqa
                pass
            rec = {"url": u, "status": im.status_code, "ct": im.headers.get("content-type"),
                   "bytes": len(im.content), "dims": dims, "local": str(fn)}
            log["blog"].append(rec)
            print("  B", rec)
        except Exception as e:  # noqa
            print("blog img fail", u, e)
except Exception as e:  # noqa
    print("blog fail", e)

(cache / "scratch" / "more_refs_log.json").write_text(json.dumps(log, indent=1))

# ---- contact sheet
ims = []
for rec in log["commons"] + log["blog"]:
    p = rec.get("local")
    if not p:
        continue
    try:
        im = Image.open(p).convert("RGB")
        if min(im.size) < 200:
            continue
        ims.append((Path(p).name[:40], im))
    except Exception:  # noqa
        pass
if ims:
    tw = 520
    rows = []
    for name, im in ims:
        h = int(im.height * tw / im.width)
        rows.append((name, im.resize((tw, h))))
    cols = 3
    cells = [rows[i:i + cols] for i in range(0, len(rows), cols)]
    H = sum(max(r[1].height for r in c) + 22 for c in cells)
    sheet = Image.new("RGB", (cols * (tw + 8), H), "white")
    y = 0
    d = ImageDraw.Draw(sheet)
    for c in cells:
        x = 0
        for name, im in c:
            sheet.paste(im, (x, y + 20))
            d.text((x + 2, y + 4), name, fill="black")
            x += tw + 8
        y += max(r[1].height for r in c) + 22
    sheet.save(cache / "scratch" / "more_refs_contact.jpg", quality=85)
    print("contact", sheet.size)
else:
    print("no images for contact sheet")
