"""Stitch Esri tiles fetched by tools/tiles.py and overlay GIS rings (PIL only, no Blender/EEVEE).

python aerial_stitch.py <tiles_dir> <out.jpg> [--box xmin ymin xmax ymax] [--ring file.json:color ...]
         [--grid 10] [--scale 1.0] [--origin ox oy]

Rings are Esri feature JSON (wkid 4326) converted to campus XY with the project conversion
(X=(lon+86.9137)*111412.84*cos(40.4274deg), Y=(lat-40.4274)*111040).
--origin draws local-frame grid labels relative to the asset placement origin.
"""
import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

KX = 111412.84 * math.cos(math.radians(40.4274))
KY = 111040.0


def ll_to_xy(lat, lon):
    return (lon + 86.9137) * KX, (lat - 40.4274) * KY


ap = argparse.ArgumentParser()
ap.add_argument("tiles_dir")
ap.add_argument("out")
ap.add_argument("--box", nargs=4, type=float)
ap.add_argument("--ring", nargs="*", default=[])
ap.add_argument("--grid", type=float, default=0)
ap.add_argument("--scale", type=float, default=1.0)
ap.add_argument("--origin", nargs=2, type=float, default=[0.0, 0.0])
a = ap.parse_args()

meta = json.loads((Path(a.tiles_dir) / "tiles.json").read_text())
tiles = meta["tiles"]
# tile grid from file names esri_z_tx_ty.jpg
parsed = []
for t in tiles:
    _, z, tx, ty = Path(t["file"]).stem.split("_")
    parsed.append((int(tx), int(ty), t))
tx0 = min(p[0] for p in parsed)
ty0 = min(p[1] for p in parsed)
tx1 = max(p[0] for p in parsed)
ty1 = max(p[1] for p in parsed)
W = (tx1 - tx0 + 1) * 256
H = (ty1 - ty0 + 1) * 256
mosaic = Image.new("RGB", (W, H))
for tx, ty, t in parsed:
    im = Image.open(Path(a.tiles_dir) / t["file"]).convert("RGB")
    mosaic.paste(im, ((tx - tx0) * 256, (ty - ty0) * 256))
# campus XY extent of mosaic (approx linear)
tl = [t for tx, ty, t in parsed if tx == tx0 and ty == ty0][0]
br = [t for tx, ty, t in parsed if tx == tx1 and ty == ty1][0]
X0, X1 = tl["x_min"], br["x_max"]
Y1, Y0 = tl["y_max"], br["y_min"]


def to_px(x, y):
    return (x - X0) / (X1 - X0) * W, (Y1 - y) / (Y1 - Y0) * H


d = ImageDraw.Draw(mosaic)
try:
    font = ImageFont.truetype("arial.ttf", 14)
except Exception:
    font = ImageFont.load_default()
if a.grid:
    ox, oy = a.origin
    gx = math.floor((X0 - ox) / a.grid) * a.grid
    while gx + ox < X1:
        px, _ = to_px(gx + ox, 0)
        d.line([(px, 0), (px, H)], fill=(255, 255, 0) if abs(gx) < 1e-6 else (200, 200, 200), width=1)
        d.text((px + 2, 2), f"{gx:.0f}", fill=(255, 255, 0), font=font)
        gx += a.grid
    gy = math.floor((Y0 - oy) / a.grid) * a.grid
    while gy + oy < Y1:
        _, py = to_px(0, gy + oy)
        d.line([(0, py), (W, py)], fill=(255, 255, 0) if abs(gy) < 1e-6 else (200, 200, 200), width=1)
        d.text((2, py + 2), f"{gy:.0f}", fill=(255, 255, 0), font=font)
        gy += a.grid
for spec in a.ring:
    path, color = spec.split(":")
    fj = json.loads(Path(path).read_text())
    for f in fj["features"]:
        for ring in f["geometry"]["rings"]:
            pts = [to_px(*ll_to_xy(lat, lon)) for lon, lat in ring]
            d.line(pts + [pts[0]], fill=color, width=2)
if a.box:
    xmin, ymin, xmax, ymax = a.box
    p0 = to_px(xmin, ymax)
    p1 = to_px(xmax, ymin)
    mosaic = mosaic.crop((int(p0[0]), int(p0[1]), int(p1[0]), int(p1[1])))
if a.scale != 1.0:
    mosaic = mosaic.resize((int(mosaic.width * a.scale), int(mosaic.height * a.scale)), Image.LANCZOS)
mosaic.save(a.out, quality=90)
print(a.out, mosaic.size, "m/px", (X1 - X0) / W / a.scale)
