"""Mosaic Esri tiles (tools/tiles.py output) and draw the GIS ring + local grid with PIL (no Blender).

python aerial_mosaic.py <tiles_dir> <footprint_local.json> <out_overlay.jpg> <out_clean.jpg> [crop_local=xmin,ymin,xmax,ymax]
Campus XY = local + placement origin (-181.12, -126.905). North up.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ORIGIN = (-181.12, -126.905)
tdir = Path(sys.argv[1])
ring = [tuple(p) for p in json.load(open(sys.argv[2]))["ring_local"]]
out_ov, out_clean = sys.argv[3], sys.argv[4]
crop = [float(v) for v in sys.argv[5].split("=")[1].split(",")] if len(sys.argv) > 5 else None
meta = json.load(open(tdir / "tiles.json"))
tiles = meta["tiles"]
tw = sum(t["x_max"] - t["x_min"] for t in tiles) / len(tiles)
th = sum(t["y_max"] - t["y_min"] for t in tiles) / len(tiles)
ppm_x, ppm_y = 256 / tw, 256 / th
X0 = min(t["x_min"] for t in tiles)
Y1 = max(t["y_max"] for t in tiles)
W = int(round((max(t["x_max"] for t in tiles) - X0) * ppm_x))
H = int(round((Y1 - min(t["y_min"] for t in tiles)) * ppm_y))
canvas = Image.new("RGB", (W, H))
for t in tiles:
    im = Image.open(tdir / t["file"]).convert("RGB")
    w = int(round((t["x_max"] - t["x_min"]) * ppm_x))
    h = int(round((t["y_max"] - t["y_min"]) * ppm_y))
    canvas.paste(im.resize((w, h), Image.LANCZOS), (int(round((t["x_min"] - X0) * ppm_x)), int(round((Y1 - t["y_max"]) * ppm_y))))


def to_px(lx, ly):
    cx, cy = lx + ORIGIN[0], ly + ORIGIN[1]
    return (cx - X0) * ppm_x, (Y1 - cy) * ppm_y


if crop:
    a = to_px(crop[0], crop[3])
    b = to_px(crop[2], crop[1])
    box = (int(a[0]), int(a[1]), int(b[0]), int(b[1]))
else:
    box = (0, 0, W, H)
clean = canvas.crop(box)
clean.save(out_clean, quality=90)
ov = canvas.copy()
dr = ImageDraw.Draw(ov)
pts = [to_px(*p) for p in ring]
dr.line(pts + [pts[0]], fill=(255, 40, 40), width=1)
for i, p in enumerate(pts):
    dr.ellipse([p[0] - 1.5, p[1] - 1.5, p[0] + 1.5, p[1] + 1.5], outline=(255, 255, 0))
for g in range(-40, 41, 10):
    p0, p1 = to_px(g, -50), to_px(g, 50)
    dr.line([p0, p1], fill=(0, 255, 255), width=1)
    dr.text((p0[0] + 2, to_px(g, 38)[1]), f"x{g}", fill=(0, 255, 255))
    q0, q1 = to_px(-40, g), to_px(40, g)
    dr.line([q0, q1], fill=(0, 255, 255), width=1)
    dr.text((to_px(-30, g)[0], q0[1] + 2), f"y{g}", fill=(0, 255, 255))
ov = ov.crop(box)
ov.save(out_ov, quality=90)
print("scale px/m", round(ppm_x, 3), round(ppm_y, 3), "canvas", W, H, "crop", box, "->", clean.size)
