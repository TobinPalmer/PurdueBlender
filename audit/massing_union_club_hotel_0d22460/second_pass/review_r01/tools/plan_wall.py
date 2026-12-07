"""Reviewer tool: cut a wall strip from the 2019 BOT L02 sheet (img_13.jpg, north = +sheet x,
east = +sheet y) with a tick ruler (sheet px and model y via y = Y0 + (sx - SX0) / S).

  python plan_wall.py OUT.jpg name:orient:c:a0:a1 [...]
orient h: wall along sheet x (N-S wall in reality) at sheet y = c, from sheet x a0 to a1.
orient v: wall along sheet y (E-W wall in reality) at sheet x = c, from sheet y a0 to a1.
Each strip is drawn horizontally, scaled x3, ticks every 10 px, labels every 50 px with model coords.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
SHEET = (r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache"
         r"\massing_union_club_hotel_0d22460\bot\\" + os.environ.get("PLAN_IMG", "img_13.jpg"))
SX0, Y0, S = 1700.0, 44.3, 18.25      # oriel centre <-> model y 44.3; 18.25 px/m (reviewer calibration)
HALF, K = 32, 3
FONT = ImageFont.load_default()

im = Image.open(SHEET).convert("RGB")
rows = []
for spec in sys.argv[2:]:
    name, orient, c, a0, a1 = spec.split(":")
    c, a0, a1 = int(c), int(a0), int(a1)
    if orient == "h":
        s = im.crop((a0, c - HALF, a1, c + HALF))
    else:
        s = im.crop((c - HALF, a0, c + HALF, a1)).rotate(90, expand=True)  # left = a0 (west), top = north
    s = s.resize((s.size[0] * K, s.size[1] * K), Image.LANCZOS)
    lab = Image.new("RGB", (s.size[0] + 10, s.size[1] + 40), (255, 255, 255))
    lab.paste(s, (5, 22))
    d = ImageDraw.Draw(lab)
    d.text((5, 2), name, fill=(200, 0, 0), font=FONT)
    for v in range(a0, a1 + 1):
        x = 5 + (v - a0) * K
        if v % 10 == 0:
            d.line([(x, 22 + s.size[1]), (x, 22 + s.size[1] + (10 if v % 50 == 0 else 4))], fill=(0, 90, 255))
        if v % 50 == 0:
            m = (Y0 + (v - SX0) / S) if orient == "h" else (v - 0.0)
            d.text((x - 10, 22 + s.size[1] + 12), "%d|%.1f" % (v, m) if orient == "h" else "%d" % v,
                   fill=(0, 90, 255), font=FONT)
    rows.append(lab)
W = max(r.size[0] for r in rows)
H = sum(r.size[1] for r in rows)
out = Image.new("RGB", (W, H), (235, 235, 235))
y = 0
for r in rows:
    out.paste(r, (0, y))
    y += r.size[1]
out.save(sys.argv[1], quality=90)
print("WALL", sys.argv[1], out.size)
