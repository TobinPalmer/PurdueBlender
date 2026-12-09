"""Reviewer helper: contact sheet from a list of image paths. usage: sheet.py out.jpg width cols path1 path2 ..."""
import sys
from PIL import Image, ImageDraw
out, W, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
paths = sys.argv[4:]
cw = W // cols
tiles = []
for p in paths:
    im = Image.open(p).convert("RGB")
    h = int(im.height * cw / im.width)
    im = im.resize((cw, h))
    d = ImageDraw.Draw(im)
    lab = p.replace("\\", "/").split("/")[-1]
    d.rectangle([0, 0, 7 * len(lab) + 6, 14], fill=(0, 0, 0))
    d.text((3, 1), lab, fill=(255, 255, 255))
    tiles.append(im)
rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
H = sum(max(t.height for t in r) for r in rows)
S = Image.new("RGB", (W, H), (30, 30, 30))
y = 0
for r in rows:
    x = 0
    for t in r:
        S.paste(t, (x, y))
        x += cw
    y += max(t.height for t in r)
S.save(out, quality=85)
print(out, S.size)
