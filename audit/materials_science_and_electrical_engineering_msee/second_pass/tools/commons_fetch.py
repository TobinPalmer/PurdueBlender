"""Fetch Commons imageinfo + 640px thumbnails for candidate titles; write meta JSON and a contact sheet."""
import json
import sys
import time
from pathlib import Path

import requests
from PIL import Image, ImageDraw

UA = "PurdueBlenderResearch/1.0 (campus model research; contact: gotse@users.noreply.github.com) python-requests"
API = "https://commons.wikimedia.org/w/api.php"
out = Path(sys.argv[1])
titles = [t.strip() for t in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines() if t.strip()]
width = int(sys.argv[3]) if len(sys.argv) > 3 else 640
out.mkdir(parents=True, exist_ok=True)
S = requests.Session()
S.headers["User-Agent"] = UA
meta = {}
for i in range(0, len(titles), 20):
    chunk = titles[i:i + 20]
    r = S.get(API, params={"action": "query", "titles": "|".join(chunk), "prop": "imageinfo|categories|coordinates",
                           "iiprop": "url|size|extmetadata|timestamp|user", "iiurlwidth": width, "cllimit": 50,
                           "format": "json"}, timeout=60)
    for p in r.json()["query"]["pages"].values():
        ii = (p.get("imageinfo") or [{}])[0]
        em = ii.get("extmetadata", {})
        meta[p["title"]] = {
            "url": ii.get("url"), "thumb": ii.get("thumburl"), "w": ii.get("width"), "h": ii.get("height"),
            "page": ii.get("descriptionurl"), "uploader": ii.get("user"), "upload_ts": ii.get("timestamp"),
            "artist": em.get("Artist", {}).get("value"), "license": em.get("LicenseShortName", {}).get("value"),
            "date": em.get("DateTimeOriginal", {}).get("value"), "desc": (em.get("ImageDescription", {}).get("value") or "")[:300],
            "categories": [c["title"] for c in p.get("categories", [])], "coords": p.get("coordinates"),
        }
    time.sleep(1)
thumbs = []
for t, m in meta.items():
    if not m["thumb"]:
        continue
    fn = out / ("thumb_" + "".join(ch if ch.isalnum() else "_" for ch in t[5:])[:80] + ".jpg")
    if not fn.exists():
        rr = S.get(m["thumb"], timeout=60)
        fn.write_bytes(rr.content)
        time.sleep(0.5)
    m["thumb_file"] = str(fn)
    thumbs.append((t, fn))
(out / "commons_candidates_meta.json").write_text(json.dumps(meta, indent=1))
# contact sheet
cw = 400
ims = []
for t, fn in thumbs:
    try:
        im = Image.open(fn).convert("RGB")
    except Exception:
        continue
    im = im.resize((cw, int(im.height * cw / im.width)))
    ims.append((t, im))
cols = 4
ch = max(im.height for _, im in ims) if ims else 1
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cw, rows * (ch + 16)), "white")
d = ImageDraw.Draw(sheet)
for k, (t, im) in enumerate(ims):
    x, y = (k % cols) * cw, (k // cols) * (ch + 16)
    sheet.paste(im, (x, y + 16))
    d.text((x + 3, y + 2), f"{k}: {t[5:60]}", fill="black")
sheet.save(out / "commons_candidates_sheet.jpg", quality=85)
for k, (t, im) in enumerate(ims):
    m = meta[t]
    print(k, t, m["w"], m["h"], m["license"], (m["date"] or "")[:25], (m["artist"] or "")[:60].replace("\n", " "))
