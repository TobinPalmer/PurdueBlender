"""Overlay the local frame (X east, Y north, metres) on the 2018 IGIO nadir ortho to read roof-unit positions.

usage: python ortho_overlay.py <ortho.jpg> <out_dir> [x_px_w x_px_e y_px_n y_px_s]
The four optional numbers are the pixel columns of the west (x -19.65) and east (x +19.63) roof edges and the pixel
rows of the north (y +12.71) and wing-south (y -12.71) edges, in the image's own pixels. Without them the script
writes a pixel-grid crop so the edges can be read first.
Writes: grid_px.jpg (pixel grid) or overlay_full.jpg + zoom crops with a 1 m local grid, the r02 unit footprints
(red) and the research positions (cyan).
"""
import json
import os
import sys

from PIL import Image, ImageDraw

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
im = Image.open(src).convert("RGB")
W, H = im.size
print("size", W, H)

if len(sys.argv) < 7:
    z = 2
    g = im.resize((W * z, H * z), Image.LANCZOS)
    d = ImageDraw.Draw(g)
    for x in range(0, W, 25):
        d.line([(x * z, 0), (x * z, H * z)], fill=(255, 255, 0) if x % 100 == 0 else (120, 120, 0), width=1)
        if x % 100 == 0:
            d.text((x * z + 2, 2), str(x), fill=(255, 255, 0))
    for y in range(0, H, 25):
        d.line([(0, y * z), (W * z, y * z)], fill=(255, 255, 0) if y % 100 == 0 else (120, 120, 0), width=1)
        if y % 100 == 0:
            d.text((2, y * z + 2), str(y), fill=(255, 255, 0))
    g.save(os.path.join(out, "grid_px.jpg"), quality=90)
    sys.exit(0)

xw, xe, yn, ys = (float(v) for v in sys.argv[3:7])
sx = (xe - xw) / (19.63 + 19.65)
sy = (ys - yn) / (12.71 + 12.71)


def P(x, y):
    return (xw + (x + 19.65) * sx, yn + (12.71 - y) * sy)


def inv(px, py):
    return (round((px - xw) / sx - 19.65, 2), round(12.71 - (py - yn) / sy, 2))


R02 = {"AHU": (-14.0, -12.5, 8.2, 9.8), "AHU curb": (-14.1, -12.4, 8.1, 9.9), "S unit": (-14.1, -12.6, 3.6, 5.6),
       "S curb": (-14.2, -12.5, 3.5, 5.7), "duct": (-13.75, -12.95, 5.55, 8.25), "NE unit": (4.0, 5.0, 8.5, 9.5),
       "fan curb": (-11.35, -10.15, -3.2, -2.0), "pipe": (-10.86, -10.74, -6.58, -3.15),
       "vent": (5.05, 5.45, 0.25, 0.65)}
RES = {"chain": (-14.05, -12.55, 4.4, 10.6), "fan": (-11.5, -10.1, -3.1, -1.7), "NE": (3.15, 4.45, 8.4, 10.0),
       "vent": (4.95, 5.55, 0.05, 0.65)}
z = 4
g = im.resize((W * z, H * z), Image.LANCZOS)
d = ImageDraw.Draw(g)


def Z(p):
    return (p[0] * z, p[1] * z)


for xi in range(-20, 21):
    a, b = Z(P(xi, 13.5)), Z(P(xi, -13.5))
    d.line([a, b], fill=(255, 255, 0) if xi % 5 == 0 else (90, 90, 0), width=1)
for yi in range(-13, 14):
    a, b = Z(P(-20.5, yi)), Z(P(20.5, yi))
    d.line([a, b], fill=(255, 255, 0) if yi % 5 == 0 else (90, 90, 0), width=1)
for xi in range(-20, 21, 5):
    for yi in range(-10, 14, 5):
        d.text(Z(P(xi + 0.05, yi - 0.05)), "%d,%d" % (xi, yi), fill=(255, 255, 0))
for k, (x0, x1, y0, y1) in R02.items():
    d.rectangle([Z(P(x0, y1)), Z(P(x1, y0))], outline=(255, 40, 40), width=2)
for k, (x0, x1, y0, y1) in RES.items():
    d.rectangle([Z(P(x0, y1)), Z(P(x1, y0))], outline=(0, 230, 255), width=2)
g.save(os.path.join(out, "overlay_full.jpg"), quality=88)
crops = {"nw_chain": (-17.0, -9.0, 2.0, 12.5), "fan_pipe": (-14.0, -7.5, -8.0, 0.0), "ne_vent": (1.0, 8.5, -1.5, 11.0)}
for k, (x0, x1, y0, y1) in crops.items():
    a, b = Z(P(x0, y1)), Z(P(x1, y0))
    g.crop((int(a[0]), int(a[1]), int(b[0]), int(b[1]))).save(os.path.join(out, "zoom_%s.jpg" % k), quality=90)
print(json.dumps({"scale_px_per_m": [round(sx, 3), round(sy, 3)], "corner_check": {"(0,0)": P(0, 0)}}))
