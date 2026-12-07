"""Knoy Hall second pass: comparison sheets (plain Python + PIL, no bpy).

  python make_sheets.py match <views.json> <sources_dir> <renders_dir> <out_dir> [--h 560] [--tag r01]
      reference | render pairs for every view in views.json that names a "ref".
  python make_sheets.py beforeafter <before_dir> <after_dir> <out_dir> [--views a,b]
                        [--h 520] [--before r00] [--after r01]
      before | after pairs (default: the 13 sp_render views) plus one combined
      grid before_after_all.jpg.
All outputs are JPEG (quality 88) and at most 1600 px wide.
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

SP_VIEWS = ["north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest",
            "roof", "eye_south", "eye_north", "eye_east", "eye_west"]
MAXW = 1600
BAR = 30
GAP = 12


def font(sz):
    for f in ("arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except Exception:
            pass
    return ImageFont.load_default()


def find(d, name):
    for ext in (".jpg", ".png", ".jpeg"):
        p = os.path.join(d, name + ext)
        if os.path.exists(p):
            return p
    return None


def fit_h(im, h):
    w = max(1, int(round(im.width * h / im.height)))
    return im.resize((w, h), Image.LANCZOS)


def pair(a, b, la, lb, h):
    a = a.convert("RGB")
    b = b.convert("RGB")
    wa = a.width * h / a.height
    wb = b.width * h / b.height
    if wa + wb + GAP > MAXW:
        h = int(h * (MAXW - GAP) / (wa + wb))
    a = fit_h(a, h)
    b = fit_h(b, h)
    sheet = Image.new("RGB", (a.width + b.width + GAP, h + BAR), (24, 24, 24))
    sheet.paste(a, (0, BAR))
    sheet.paste(b, (a.width + GAP, BAR))
    d = ImageDraw.Draw(sheet)
    f = font(17)
    d.text((6, 6), la, fill=(255, 220, 80), font=f)
    d.text((a.width + GAP + 6, 6), lb, fill=(255, 220, 80), font=f)
    return sheet


def save(im, p):
    im.save(p, "JPEG", quality=88, optimize=True)
    print("wrote", p, im.size)


def do_match(a):
    with open(a.views, "r", encoding="utf-8") as f:
        V = json.load(f)["views"]
    os.makedirs(a.out, exist_ok=True)
    n = 0
    for name, v in V.items():
        ref = v.get("ref")
        if not ref:
            continue
        sp = os.path.join(a.sources, ref)
        rp = find(a.renders, name)
        if not (os.path.exists(sp) and rp):
            print("skip", name, "ref" if not os.path.exists(sp) else "render", "missing")
            continue
        s = pair(Image.open(sp), Image.open(rp), "reference: " + ref,
                 "model %s: %s" % (a.tag, name), a.h)
        save(s, os.path.join(a.out, "cmp_%s.jpg" % name))
        n += 1
    print("match sheets:", n)


def do_ba(a):
    os.makedirs(a.out, exist_ok=True)
    views = [v for v in a.views.split(",") if v] or SP_VIEWS
    pairs = []
    for v in views:
        bp, ap = find(a.before, v), find(a.after, v)
        if not (bp and ap):
            print("skip", v)
            continue
        ib, ia = Image.open(bp), Image.open(ap)
        save(pair(ib, ia, "%s %s" % (a.before_tag, v), "%s %s" % (a.after_tag, v), a.h),
             os.path.join(a.out, "ba_%s.jpg" % v))
        pairs.append((v, ib, ia))
    if not pairs:
        return
    # combined grid: 2 pair-columns, small tiles
    th = 170
    tiles = [pair(ib, ia, "%s %s" % (a.before_tag, v), a.after_tag, th) for v, ib, ia in pairs]
    cols = 2
    tw = max(t.width for t in tiles)
    rows = (len(tiles) + cols - 1) // cols
    grid = Image.new("RGB", (cols * tw + (cols - 1) * GAP, rows * (th + BAR + GAP)), (12, 12, 12))
    for i, t in enumerate(tiles):
        grid.paste(t, ((i % cols) * (tw + GAP), (i // cols) * (th + BAR + GAP)))
    if grid.width > MAXW:
        grid = grid.resize((MAXW, int(grid.height * MAXW / grid.width)), Image.LANCZOS)
    save(grid, os.path.join(a.out, "before_after_all.jpg"))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("match")
    m.add_argument("views")
    m.add_argument("sources")
    m.add_argument("renders")
    m.add_argument("out")
    m.add_argument("--h", type=int, default=560)
    m.add_argument("--tag", default="")
    b = sub.add_parser("beforeafter")
    b.add_argument("before")
    b.add_argument("after")
    b.add_argument("out")
    b.add_argument("--views", default="")
    b.add_argument("--h", type=int, default=520)
    b.add_argument("--before", dest="before_tag", default="before")
    b.add_argument("--after", dest="after_tag", default="after")
    a = ap.parse_args()
    if a.mode == "match":
        do_match(a)
    else:
        do_ba(a)


if __name__ == "__main__":
    sys.exit(main())
