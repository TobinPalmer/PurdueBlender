"""Make a downscaled contact sheet from a list of images.

python contact_sheet.py out.jpg width cols img1 [img2 ...]
Each tile is labelled with the file name.
"""
import sys
from PIL import Image, ImageDraw

out, W, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
paths = sys.argv[4:]
tw = W // cols
tiles = []
for p in paths:
    im = Image.open(p).convert("RGB")
    r = tw / im.width
    im = im.resize((tw, max(1, int(im.height * r))), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    lab = p.replace("\\", "/").split("/")[-1]
    d.rectangle([0, 0, min(tw, 8 + 7 * len(lab)), 16], fill=(0, 0, 0))
    d.text((4, 2), lab, fill=(255, 255, 0))
    tiles.append(im)
rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
H = sum(max(t.height for t in r) for r in rows)
sheet = Image.new("RGB", (W, H), (40, 40, 40))
y = 0
for r in rows:
    x = 0
    for t in r:
        sheet.paste(t, (x, y)); x += tw
    y += max(t.height for t in r)
sheet.save(out, quality=88)
print(out, sheet.size)
