"""Downscaled labelled contact sheet (<= 1600 px wide) from PNG/JPEG renders.

python contact_sheet.py --out <sheet.jpg> [--cols 3] [--width 1600] img1.png img2.png ...
"""
import argparse
import os

from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True)
ap.add_argument('--cols', type=int, default=3)
ap.add_argument('--width', type=int, default=1600)
ap.add_argument('imgs', nargs='+')
a = ap.parse_args()
imgs = [p for p in a.imgs if os.path.exists(p)]
cw = a.width // a.cols
tiles = []
for p in imgs:
    im = Image.open(p).convert('RGB')
    h = int(im.height * cw / im.width)
    im = im.resize((cw, h), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    lab = os.path.splitext(os.path.basename(p))[0]
    d.rectangle([0, 0, 7 * len(lab) + 8, 16], fill=(0, 0, 0))
    d.text((4, 2), lab, fill=(255, 255, 0))
    tiles.append(im)
rows = [tiles[i:i + a.cols] for i in range(0, len(tiles), a.cols)]
H = sum(max(t.height for t in r) for r in rows)
sheet = Image.new('RGB', (cw * a.cols, H), (30, 30, 30))
y = 0
for r in rows:
    for j, t in enumerate(r):
        sheet.paste(t, (j * cw, y))
    y += max(t.height for t in r)
sheet.save(a.out, quality=85)
print('SHEET', a.out, sheet.size, len(tiles))
