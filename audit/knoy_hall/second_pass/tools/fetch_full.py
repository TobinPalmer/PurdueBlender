"""Knoy Hall second pass: fetch full-size versions of selected research2 images.

  python fetch_full.py <research2_dir> <n,n,n...> [--sheet-cols 2] [--tw 780]

Reads <research2_dir>/research2.json (written by research_more.py), downloads the
selected image_index entries at the largest available size (also tries the WordPress
original without the -WxH suffix), saves them to <research2_dir>/full/NN.<ext>,
prints page titles + Knoy snippets for the pages involved, and writes labelled
contact sheets <research2_dir>/full/sheet_full_NN.jpg (2 per row, larger thumbs).
Public pages only, descriptive User-Agent, polite delay.
"""
import argparse
import io
import json
import os
import re
import sys
import time

import requests
from PIL import Image, ImageDraw, ImageFont

UA = ("PurdueBlender-research/1.0 (campus 3D model reference research; "
      "Rossen second-pass knoy_hall agent; contact via Purdue student project)")
S = requests.Session()
S.headers.update({"User-Agent": UA})


def font(sz):
    for f in ("arial.ttf", "segoeui.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except Exception:
            pass
    return ImageFont.load_default()


def fetch(u):
    time.sleep(0.7)
    r = S.get(u, timeout=30)
    if r.status_code != 200:
        return None, r.status_code
    try:
        im = Image.open(io.BytesIO(r.content))
        im.load()
    except Exception:
        return None, "notimage"
    return (r.content, im), 200


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("ns")
    ap.add_argument("--cols", type=int, default=2)
    ap.add_argument("--tw", type=int, default=780)
    a = ap.parse_args()
    data = json.load(open(os.path.join(a.dir, "research2.json"), encoding="utf-8"))
    idx = {e["n"]: e for e in data.get("image_index", [])}
    want = [int(x) for x in a.ns.split(",") if x.strip()]
    out = os.path.join(a.dir, "full")
    os.makedirs(out, exist_ok=True)
    pages_used = set()
    items = []
    meta = []
    for n in want:
        e = idx.get(n)
        if not e:
            print("no index", n)
            continue
        pages_used.add(e.get("page"))
        urls = [e["url"]]
        m = re.search(r"-\d{2,4}x\d{2,4}(\.(jpe?g|png|webp))", e["url"], re.I)
        if m:
            urls.insert(0, e["url"][:m.start()] + m.group(1) + e["url"][m.end():])
        best = None
        for u in urls:
            try:
                res, st = fetch(u)
            except Exception as ex:
                res, st = None, str(ex)[:60]
            if res is None:
                print("  fail", n, st, u[:140])
                continue
            if best is None or res[1].size[0] > best[1][1].size[0]:
                best = (u, res)
        if best is None:
            continue
        u, (raw, im) = best
        ext = (im.format or "JPEG").lower().replace("jpeg", "jpg")
        p = os.path.join(out, "%02d.%s" % (n, ext))
        with open(p, "wb") as f:
            f.write(raw)
        print("SAVED %02d %s %s | %s" % (n, im.size, u[:150], (e.get("page") or "")[:90]))
        meta.append({"n": n, "url": u, "page": e.get("page"), "size": im.size, "path": p})
        items.append(("%02d %s" % (n, (e.get("page") or "")[8:60]), im))
    for ent in data.get("pages", []):
        if ent.get("final_url") in pages_used:
            print("PAGE", ent.get("final_url"), "|", (ent.get("title") or "")[:100])
            for s in ent.get("knoy_snippets", [])[:6]:
                print("   K:", s[:340].replace("\n", " "))
            print("   ALTS:", " || ".join(ent.get("img_alts", [])[:30])[:1200])
    json.dump(meta, open(os.path.join(out, "full_index.json"), "w"), indent=1)
    tw = a.tw
    th = int(tw * 0.66)
    f = font(16)
    per = a.cols * 3
    for s in range(0, len(items), per):
        chunk = items[s:s + per]
        rows = (len(chunk) + a.cols - 1) // a.cols
        sh = Image.new("RGB", (a.cols * tw, rows * (th + 24)), (20, 20, 20))
        d = ImageDraw.Draw(sh)
        for i, (lab, im) in enumerate(chunk):
            im = im.convert("RGB")
            im.thumbnail((tw - 4, th - 2))
            x, y = (i % a.cols) * tw, (i // a.cols) * (th + 24)
            sh.paste(im, (x + 2, y + 22))
            d.text((x + 4, y + 2), lab[:80], fill=(255, 220, 80), font=f)
        p = os.path.join(out, "sheet_full_%02d.jpg" % (s // per))
        sh.save(p, "JPEG", quality=86)
        print("SHEET", p)


if __name__ == "__main__":
    sys.exit(main())
