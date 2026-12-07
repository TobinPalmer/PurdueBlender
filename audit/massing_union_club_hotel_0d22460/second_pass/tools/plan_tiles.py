"""Crop the 2019 Purdue BOT level plans around the Union Club Hotel, rotate north-up and tile them.

  python plan_tiles.py LEVEL x0 y0 x1 y1 ntiles [grid]
  LEVEL: L01..L05 (cache bot/ images; the sheets have north to the RIGHT).
  The crop box is in full-resolution sheet pixels (before rotation).
  Output: cache tmp/plan_<LEVEL>_t<k>.jpg, north up, tiles split south (k=0) to north.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
CACHE = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_union_club_hotel_0d22460"
FILES = {"L01": "img_9.png", "L02": "img_13.jpg", "L03": "img_17.jpg", "L04": "img_22.png", "L05": "img_27.png"}
FONT = ImageFont.load_default()

lev = sys.argv[1]
x0, y0, x1, y1, nt = (int(v) for v in sys.argv[2:7])
grid = int(sys.argv[7]) if len(sys.argv) > 7 else 0
im = Image.open(os.path.join(CACHE, "bot", FILES[lev])).convert("RGB")
c = im.crop((x0, y0, x1, y1))
if grid:
    d = ImageDraw.Draw(c)
    gx = (x0 // grid + 1) * grid
    while gx < x1:
        d.line([(gx - x0, 0), (gx - x0, c.size[1])], fill=(0, 140, 255), width=1)
        gx += grid
    gy = (y0 // grid + 1) * grid
    while gy < y1:
        d.line([(0, gy - y0), (c.size[0], gy - y0)], fill=(255, 60, 0), width=1)
        gy += grid
r = c.rotate(90, expand=True)  # sheet right (north) -> up
W, H = r.size
if grid:
    # label sheet coordinates on the rotated tile: rotated x = sheet y - y0 ; rotated y = (x1 - sheet x)
    d = ImageDraw.Draw(r)
    gx = (x0 // grid + 1) * grid
    while gx < x1:
        d.text((2, (x1 - gx) + 1), "sx%d" % gx, fill=(0, 90, 255), font=FONT)
        gx += grid
    gy = (y0 // grid + 1) * grid
    while gy < y1:
        d.text(((gy - y0) + 2, 2), "sy%d" % gy, fill=(255, 60, 0), font=FONT)
        gy += grid
step = H / nt
for k in range(nt):
    top = int(H - (k + 1) * step)
    t = r.crop((0, max(0, top - 20), W, int(H - k * step)))
    out = os.path.join(CACHE, "tmp", "plan_%s_t%d.jpg" % (lev, k))
    t.save(out, quality=90)
    print("TILE", out, t.size)
