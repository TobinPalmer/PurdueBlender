"""Union Club Hotel second pass, research batch 2 (plain Python, cache outputs only).

- downloads the Shiel Sexton project images (public project page) to cache/web/
- contact sheets: BOT 2019 PDF images, Shiel Sexton images, z20 aerial crops
- prints the de-duplicated Commons candidate list
"""
import json
import os
import sys

import requests
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fetch_refs as FR  # noqa: E402

CACHE = FR.CACHE
TMP = os.path.join(CACHE, "tmp")
WEB = os.path.join(CACHE, "web")
BOT = os.path.join(CACHE, "bot")
FONT = ImageFont.load_default()


def sheet(paths, out, cols=3, cw=620, ch=440, labels=None):
    ims = [p for p in paths if os.path.exists(p)]
    rows = max(1, (len(ims) + cols - 1) // cols)
    S = Image.new("RGB", (cols * cw, rows * ch), (255, 255, 255))
    d = ImageDraw.Draw(S)
    for k, p in enumerate(ims):
        try:
            im = Image.open(p).convert("RGB")
        except Exception as e:  # noqa: BLE001
            print("bad image", p, e)
            continue
        w0, h0 = im.size
        im.thumbnail((cw - 6, ch - 22))
        x = (k % cols) * cw; y = (k // cols) * ch
        S.paste(im, (x + 3, y + 3))
        lab = (labels[k] if labels else os.path.basename(p)) + " %dx%d" % (w0, h0)
        d.text((x + 6, y + ch - 18), "%d %s" % (k, lab[:90]), fill=(0, 0, 0), font=FONT)
    S.save(out, quality=86)
    print("SHEET", out, len(ims), S.size)


def main():
    os.makedirs(WEB, exist_ok=True)
    s = requests.Session()
    s.headers.update({"User-Agent": FR.UA})
    urls = [
        "https://www.shielsexton.com/wp-content/uploads/2024/01/union-club-hotel-at-purdue-ext-2.jpg",
        "https://www.shielsexton.com/wp-content/uploads/2024/01/union-club-hotel-at-purdue-ext.jpg",
        "https://www.shielsexton.com/wp-content/uploads/2024/01/union-club-hotel-at-purdue-ext-1024x427.jpg",
        "https://www.shielsexton.com/wp-content/uploads/2024/01/union-club-hotel-at-purdue-ext-768x600.jpg",
        "https://www.shielsexton.com/wp-content/uploads/2024/01/union-club-hotel-at-purdue-ext-2-768x600.jpg",
    ]
    got = []
    for u in urls:
        fn = os.path.join(WEB, "shiel_" + u.rsplit("/", 1)[1])
        if not os.path.exists(fn):
            try:
                r = s.get(u, timeout=60)
                print("GET", r.status_code, u, len(r.content), r.headers.get("Content-Type"))
                if r.status_code == 200 and r.headers.get("Content-Type", "").startswith("image"):
                    open(fn, "wb").write(r.content)
            except Exception as e:  # noqa: BLE001
                print("GET error", u, e)
        if os.path.exists(fn):
            got.append(fn)
    sheet(got, os.path.join(TMP, "contact_shiel.jpg"), cols=2, cw=800, ch=560)
    # hospitalitydesign page images
    hd = os.path.join(WEB, "page_01.html.images.txt")
    if os.path.exists(hd):
        print("HD images:", open(hd, encoding="utf-8").read().split("\n"))
    # shiel page: other images on the project page
    sp = os.path.join(WEB, "page_00.html.images.txt")
    if os.path.exists(sp):
        print("SHIEL page images:", [x for x in open(sp, encoding="utf-8").read().split("\n") if "union" in x.lower()])
    # BOT images
    bots = sorted(os.path.join(BOT, f) for f in os.listdir(BOT)) if os.path.isdir(BOT) else []
    sheet(bots, os.path.join(TMP, "contact_bot.jpg"), cols=3, cw=620, ch=460)
    # commons candidate list
    L = json.load(open(os.path.join(TMP, "commons_lists.json"), encoding="utf-8"))
    seen = []
    for k, v in L.items():
        for t in v:
            if t not in seen:
                seen.append(t)
    keep = [t for t in seen if any(w in t.lower() for w in ("union", "grant", "purdue memorial", "hotel", "club"))]
    print("COMMONS unique=%d relevant=%d" % (len(seen), len(keep)))
    for t in keep:
        print("  ", t)
    others = [t for t in seen if t not in keep]
    print("COMMONS other titles (first 60):")
    for t in others[:60]:
        print("  ", t)


if __name__ == "__main__":
    main()
