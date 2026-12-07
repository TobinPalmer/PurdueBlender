"""Stitch Esri World Imagery tiles into a north-up image in the Lawson local frame, with GIS ring and grid.

python audit/lawson_hall/second_pass/tools/aerial_mosaic.py <tiles_dir> <out.jpg> [res_m=0.1] [xmin ymin xmax ymax]

<tiles_dir> is the output of audit/second_pass_rossen_next30/tools/tiles.py (tiles.json + esri_<z>_<tx>_<ty>.jpg).
The local box defaults to x[-24,24] y[-50,50] m (placement origin (-282.5, 44.0) in campus XY).
Grid lines every 5 m (white at 0), labels every 10 m; cyan = GIS FID 59 ring from target_buildings_gis.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

KX = 111412.84 * math.cos(math.radians(40.4274))
KY = 111040.0
ORIGIN = (-282.5, 44.0)
REPO = Path(__file__).resolve().parents[4]

tdir = Path(sys.argv[1]); out = sys.argv[2]
res = float(sys.argv[3]) if len(sys.argv) > 3 else 0.1
box = [float(v) for v in sys.argv[4:8]] if len(sys.argv) > 7 else [-24.0, -50.0, 24.0, 50.0]
meta = json.loads((tdir / "tiles.json").read_text())
z = int(meta["zoom"])
tiles = {}
for t in meta["tiles"]:
    parts = Path(t["file"]).stem.split("_")
    tiles[(int(parts[2]), int(parts[3]))] = tdir / t["file"]
txs = [k[0] for k in tiles]; tys = [k[1] for k in tiles]
tx0, ty0 = min(txs), min(tys)
W = (max(txs) - tx0 + 1) * 256; H = (max(tys) - ty0 + 1) * 256
mosaic = np.zeros((H, W, 3), np.float32)
for (tx, ty), f in tiles.items():
    im = Image.open(f).convert("RGB")
    if im.size != (256, 256):
        im = im.resize((256, 256), Image.LANCZOS)
    mosaic[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = np.asarray(im, np.float32)

xmin, ymin, xmax, ymax = box
nx = int(round((xmax - xmin) / res)); ny = int(round((ymax - ymin) / res))
LX, LY = np.meshgrid(xmin + (np.arange(nx) + 0.5) * res, ymax - (np.arange(ny) + 0.5) * res)
lat = 40.4274 + (LY + ORIGIN[1]) / KY
lon = -86.9137 + (LX + ORIGIN[0]) / KX
n = 2 ** z
gx = (lon + 180.0) / 360.0 * n * 256 - tx0 * 256 - 0.5
gy = (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n * 256 - ty0 * 256 - 0.5
x0 = np.clip(np.floor(gx).astype(int), 0, W - 2); y0 = np.clip(np.floor(gy).astype(int), 0, H - 2)
fx = np.clip(gx - x0, 0, 1)[..., None]; fy = np.clip(gy - y0, 0, 1)[..., None]
img = (mosaic[y0, x0] * (1 - fx) * (1 - fy) + mosaic[y0, x0 + 1] * fx * (1 - fy)
       + mosaic[y0 + 1, x0] * (1 - fx) * fy + mosaic[y0 + 1, x0 + 1] * fx * fy)
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
d = ImageDraw.Draw(im)


def to_px(x, y):
    return ((x - xmin) / res, (ymax - y) / res)


for gxv in np.arange(math.ceil(xmin / 5) * 5, xmax + 0.01, 5.0):
    u = to_px(gxv, 0)[0]
    d.line([(u, 0), (u, ny)], fill=(255, 255, 255) if abs(gxv) < 1e-6 else (255, 255, 0), width=1)
    if abs(gxv % 10) < 1e-6:
        d.text((u + 2, 2), "x%d" % gxv, fill=(255, 255, 0))
for gyv in np.arange(math.ceil(ymin / 5) * 5, ymax + 0.01, 5.0):
    v = to_px(0, gyv)[1]
    d.line([(0, v), (nx, v)], fill=(255, 255, 255) if abs(gyv) < 1e-6 else (255, 255, 0), width=1)
    if abs(gyv % 10) < 1e-6:
        d.text((2, v + 2), "y%d" % gyv, fill=(255, 255, 0))
tg = REPO / "modular/buildings/target_buildings_gis.json"
if tg.exists() and "--noring" not in sys.argv:
    poly = json.loads(tg.read_text(encoding="utf8"))["LWSN"]["world_polygon"]
    pts = [to_px(float(x) - ORIGIN[0], float(y) - ORIGIN[1]) for x, y in poly]
    d.line(pts + [pts[0]], fill=(0, 255, 255), width=1)
im.save(out, quality=90)
print("wrote", out, im.size, "res", res, "box", box, "tiles", len(tiles), "zoom", z)
