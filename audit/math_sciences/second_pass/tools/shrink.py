"""Downscale images for viewing / contact sheets.

python shrink.py <out.jpg> <maxw> <img1> [<img2> ...]   -> horizontal/vertical grid contact sheet
"""
import math
import sys

from PIL import Image, ImageDraw

out, maxw = sys.argv[1], int(sys.argv[2])
paths = sys.argv[3:]
ims = [Image.open(p).convert("RGB") for p in paths]
if len(ims) == 1:
    im = ims[0]
    s = min(1.0, maxw / im.width)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    im.save(out, quality=88)
    print(out, im.size)
    sys.exit()
cols = math.ceil(math.sqrt(len(ims)))
rows = math.ceil(len(ims) / cols)
cw = maxw // cols
cells = []
for im, p in zip(ims, paths):
    s = cw / im.width
    cells.append((im.resize((cw, int(im.height * s)), Image.LANCZOS), p))
ch = max(c[0].height for c in cells)
sheet = Image.new("RGB", (cw * cols, (ch + 18) * rows), "white")
d = ImageDraw.Draw(sheet)
for k, (im, p) in enumerate(cells):
    x, y = (k % cols) * cw, (k // cols) * (ch + 18)
    sheet.paste(im, (x, y + 18))
    d.text((x + 4, y + 3), p.replace("\\", "/").split("/")[-1], fill="black")
sheet.save(out, quality=86)
print(out, sheet.size)
