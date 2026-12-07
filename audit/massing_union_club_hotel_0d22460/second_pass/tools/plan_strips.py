"""Wall strips from the 2019 BOT level plans, for counting window openings per face.

  python plan_strips.py LEVEL OUT.jpg scale  name:orient:c:a0:a1 ...
  orient 'v' = N-S wall at sheet y = c, running sheet x from a0 to a1 (north = larger sheet x);
  orient 'h' = E-W wall at sheet x = c, running sheet y from a0 to a1 (east = larger sheet y).
Each strip is cut +-HALF px around the wall line, oriented so that the strip runs top->bottom
= north->south (v) or west->east (h, rotated), upscaled and labelled with sheet coords every 50 px.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
CACHE = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_union_club_hotel_0d22460"
FILES = {"L01": "img_9.png", "L02": "img_13.jpg", "L03": "img_17.jpg", "L04": "img_22.png", "L05": "img_27.png"}
FONT = ImageFont.load_default()
HALF = 28

lev, out, scale = sys.argv[1], sys.argv[2], float(sys.argv[3])
im = Image.open(os.path.join(CACHE, "bot", FILES[lev])).convert("RGB")
strips = []
for spec in sys.argv[4:]:
    name, orient, c, a0, a1 = spec.split(":")
    c, a0, a1 = int(c), int(a0), int(a1)
    if orient == "v":
        s = im.crop((a0, c - HALF, a1, c + HALF))  # x along, y across
        s = s.rotate(90, expand=True)  # now vertical; top = larger sheet x (north)
        along = list(range(a1, a0, -1))
    else:
        s = im.crop((c - HALF, a0, c + HALF, a1))  # vertical strip already; top = smaller sheet y (west)
        along = list(range(a0, a1))
    s = s.resize((int(s.size[0] * scale), int(s.size[1] * scale)), Image.LANCZOS)
    lab = Image.new("RGB", (s.size[0] + 46, s.size[1] + 16), (255, 255, 255))
    lab.paste(s, (46, 16))
    d = ImageDraw.Draw(lab)
    d.text((2, 2), name[:14], fill=(200, 0, 0), font=FONT)
    for i, v in enumerate(along):
        if v % 50 == 0:
            y = 16 + int(i * scale)
            d.line([(36, y), (46, y)], fill=(0, 90, 255))
            d.text((0, y - 5), str(v), fill=(0, 90, 255), font=FONT)
    strips.append(lab)
W = sum(s.size[0] for s in strips) + 6 * len(strips)
H = max(s.size[1] for s in strips)
S = Image.new("RGB", (W, H), (235, 235, 235))
x = 0
for s in strips:
    S.paste(s, (x, 0))
    x += s.size[0] + 6
S.save(out, quality=88)
print("STRIPS", out, S.size)
