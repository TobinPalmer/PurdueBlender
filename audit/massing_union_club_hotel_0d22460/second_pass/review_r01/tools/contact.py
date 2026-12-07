"""Labelled contact sheet of rendered views.

python contact.py <out.jpg> <cols> <tile_w> <img1> [<img2> ...]
"""
import os
import sys

from PIL import Image, ImageDraw

out, cols, tw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
paths = sys.argv[4:]
tiles = []
for p in paths:
    im = Image.open(p).convert('RGB')
    th = int(im.height * tw / im.width)
    tiles.append((os.path.splitext(os.path.basename(p))[0], im.resize((tw, th), Image.LANCZOS)))
rows = (len(tiles) + cols - 1) // cols
rh = [max(t[1].height for t in tiles[r * cols:(r + 1) * cols]) + 18 for r in range(rows)]
sheet = Image.new('RGB', (cols * (tw + 4), sum(rh)), (245, 245, 245))
d = ImageDraw.Draw(sheet)
y = 0
for r in range(rows):
    for c, (name, im) in enumerate(tiles[r * cols:(r + 1) * cols]):
        x = c * (tw + 4)
        d.text((x + 3, y + 3), name, fill=(0, 0, 0))
        sheet.paste(im, (x, y + 18))
    y += rh[r]
sheet.save(out, quality=86)
print('wrote', out, sheet.size, os.path.getsize(out))
