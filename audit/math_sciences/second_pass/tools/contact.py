"""Labelled contact sheet with PIL.

python contact.py <out.jpg> <sheet_width_px> <cols> <img1> [img2 ...]
Each image is scaled to the column width and labelled with its file name.
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

out, W, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
files = sys.argv[4:]
cw = W // cols
ims = []
for f in files:
    im = Image.open(f).convert("RGB")
    s = cw / im.width
    ims.append(im.resize((cw, max(1, int(im.height * s))), Image.LANCZOS))
rows = math.ceil(len(ims) / cols)
rh = [max(im.height for im in ims[r * cols:(r + 1) * cols]) + 16 for r in range(rows)]
sheet = Image.new("RGB", (cw * cols, sum(rh)), "white")
dr = ImageDraw.Draw(sheet)
y = 0
for r in range(rows):
    for c in range(cols):
        i = r * cols + c
        if i >= len(ims):
            break
        sheet.paste(ims[i], (c * cw, y + 16))
        dr.text((c * cw + 4, y + 2), Path(files[i]).name[:70], fill="black")
    y += rh[r]
sheet.save(out, quality=88)
print(out, sheet.size)
