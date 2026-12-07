"""Contact sheet (plain Python + PIL): tiles images with filename labels into one JPEG.

usage: python contact_sheet.py <out.jpg> [--width 1600] [--cols 3] [--quality 88] <img or glob> [...]
"""
import argparse
import glob
import os

from PIL import Image, ImageDraw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("imgs", nargs="+")
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--quality", type=int, default=88)
    a = ap.parse_args()
    paths = []
    for g in a.imgs:
        hits = sorted(glob.glob(g))
        paths.extend(hits if hits else ([g] if os.path.exists(g) else []))
    if not paths:
        raise SystemExit("no images")
    tw = a.width // a.cols
    tiles = []
    for p in paths:
        im = Image.open(p).convert("RGB")
        th = round(im.height * tw / im.width)
        tiles.append((os.path.basename(p), im.resize((tw, th), Image.LANCZOS)))
    rows = [tiles[i:i + a.cols] for i in range(0, len(tiles), a.cols)]
    hs = [max(t[1].height for t in r) + 18 for r in rows]
    sheet = Image.new("RGB", (tw * a.cols, sum(hs)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    y = 0
    for r, h in zip(rows, hs):
        for j, (name, im) in enumerate(r):
            sheet.paste(im, (j * tw, y + 18))
            d.text((j * tw + 4, y + 3), name, fill=(0, 0, 0))
        y += h
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    sheet.save(a.out, quality=a.quality)
    print(f"contact_sheet: {len(paths)} images -> {a.out} {sheet.size}")


if __name__ == "__main__":
    main()
