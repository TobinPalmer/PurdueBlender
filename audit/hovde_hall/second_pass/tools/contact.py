"""Generic contact sheet: python contact.py <img_dir> <out_prefix> [--cols 3] [--w 540] [--per 9] [--match substr]
Writes <out_prefix>_N.jpg grids of the PNG/JPG files in <img_dir> (sorted by name), each tile labelled.
Used for quick looks at test renders (outputs go to the cache folder, not git)."""
import argparse
import os

from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("dir")
ap.add_argument("out")
ap.add_argument("--cols", type=int, default=3)
ap.add_argument("--w", type=int, default=540)
ap.add_argument("--per", type=int, default=9)
ap.add_argument("--match", default="")
o = ap.parse_args()
try:
    fnt = ImageFont.truetype("arial.ttf", 15)
except OSError:
    fnt = ImageFont.load_default()
files = sorted(f for f in os.listdir(o.dir) if f.lower().endswith((".png", ".jpg")) and o.match in f)
for k in range(0, len(files), o.per):
    tiles = []
    for f in files[k:k + o.per]:
        im = Image.open(os.path.join(o.dir, f)).convert("RGB")
        im = im.resize((o.w, max(1, round(im.height * o.w / im.width))), Image.LANCZOS)
        t = Image.new("RGB", (o.w, im.height + 22), (25, 25, 25))
        t.paste(im, (0, 22))
        ImageDraw.Draw(t).text((5, 3), f, fill=(235, 235, 235), font=fnt)
        tiles.append(t)
    rows = [tiles[i:i + o.cols] for i in range(0, len(tiles), o.cols)]
    W = o.cols * o.w + (o.cols - 1) * 6
    H = sum(max(t.height for t in r) for r in rows) + 6 * (len(rows) - 1)
    sheet = Image.new("RGB", (W, H), (255, 255, 255))
    y = 0
    for r in rows:
        for i, t in enumerate(r):
            sheet.paste(t, (i * (o.w + 6), y))
        y += max(t.height for t in r) + 6
    p = "%s_%d.jpg" % (o.out, k // o.per + 1)
    sheet.save(p, "JPEG", quality=86)
    print("wrote", p, sheet.size, ", ".join(files[k:k + o.per]))
