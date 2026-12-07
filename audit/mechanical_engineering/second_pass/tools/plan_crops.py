"""Crop the 2025 evacuation plans (p12 G .. p15 F3) around a BAR-frame (u, v) window and tile them side by side.
usage: python plan_crops.py <out.jpg> <u0> <u1> <v0> <v1> [scale] [pages e.g. 13,14]
Calibration (page px): X = x0 - s*u, Y = yc - s*(v - 19.55)  (same CAL as plan_overlay.py)."""
import sys
from PIL import Image, ImageDraw

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
CAL = {12: (610, 6.81, 500), 13: (615, 7.03, 492), 14: (620, 7.17, 492), 15: (618, 7.14, 492)}
out, u0, u1, v0, v1 = sys.argv[1], *map(float, sys.argv[2:6])
k = float(sys.argv[6]) if len(sys.argv) > 6 else 4.0
pages = [int(p) for p in sys.argv[7].split(",")] if len(sys.argv) > 7 else list(CAL)
tiles = []
for pg, (x0, s, yc) in [(p, CAL[p]) for p in pages]:
    im = Image.open(rf"{WC}\audit\complete_me\me_safety2025_page_{pg}.png").convert("RGB")
    X = sorted((x0 - s * u0, x0 - s * u1))
    Y = sorted((yc - s * (v0 - 19.55), yc - s * (v1 - 19.55)))
    box = (int(X[0]), int(Y[0]), int(X[1]) + 1, int(Y[1]) + 1)
    c = im.crop(box).resize((int((box[2] - box[0]) * k), int((box[3] - box[1]) * k)), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    # u ticks every 2 m along the top, v ticks every 2 m along the left (labels in BAR metres)
    for u in range(int(u0) - int(u0) % 2, int(u1) + 1, 2):
        x = (x0 - s * u - box[0]) * k
        d.line([(x, 0), (x, 10)], fill=(255, 0, 0), width=2)
        d.text((x + 2, 10), str(u), fill=(255, 0, 0))
    for v in range(int(v0) - int(v0) % 2, int(v1) + 1, 2):
        y = (yc - s * (v - 19.55) - box[1]) * k
        d.line([(0, y), (10, y)], fill=(0, 0, 255), width=2)
        d.text((12, y - 5), str(v), fill=(0, 0, 255))
    d.text((5, c.size[1] - 14), f"p{pg}", fill=(0, 128, 0))
    tiles.append(c)
W = sum(t.size[0] for t in tiles) + 10 * (len(tiles) - 1)
H = max(t.size[1] for t in tiles)
sheet = Image.new("RGB", (W, H), (255, 255, 255))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.size[0] + 10
if sheet.size[0] > 1600:
    sheet = sheet.resize((1600, int(H * 1600 / W)), Image.LANCZOS)
sheet.save(out, quality=88)
print("saved", out, sheet.size)
