"""LiDAR height map and zone statistics for math_sciences in the asset's local frame.

python lidar_heightmap.py <clip.laz> <footprint_local.json> <out_dir>

- Source CRS: EPSG:2968 NAD83(HARN) / Indiana West (ftUS) + NAVD88 (ftUS); heights converted to metres.
- Horizontal: EPSG:2968 -> EPSG:4326 (pyproj) -> campus XY (modular/AGENTS.md) -> local (minus placement origin).
- Ground reference: median class-2 return within 6-25 m outside the footprint, also reported per side.
Writes lidar_heightmap.png (max non-ground height per 0.5 m cell, ring overlaid), lidar_zones.json.
"""
import json
import math
import sys
from pathlib import Path

import laspy
import numpy as np
from PIL import Image, ImageDraw
from pyproj import Transformer
from shapely.geometry import Point, Polygon

FT = 0.304800609601219
KX = 111412.84 * math.cos(math.radians(40.4274))
KY = 111040.0
ORIGIN = (-181.12, -126.905)

laz, fp_json, out_dir = sys.argv[1], sys.argv[2], Path(sys.argv[3])
out_dir.mkdir(parents=True, exist_ok=True)
ring = [tuple(p) for p in json.load(open(fp_json))["ring_local"]]
fp = Polygon(ring)

las = laspy.read(laz)
X = np.asarray(las.x)
Y = np.asarray(las.y)
Z = np.asarray(las.z) * FT
C = np.asarray(las.classification)
tr = Transformer.from_crs("EPSG:2968", "EPSG:4326", always_xy=True)
lon, lat = tr.transform(X, Y)
lx = (lon + 86.9137) * KX - ORIGIN[0]
ly = (lat - 40.4274) * KY - ORIGIN[1]

# ground reference
inside = np.array([fp.contains(Point(a, b)) for a, b in zip(lx, ly)])
dist = np.array([fp.exterior.distance(Point(a, b)) if not ins else 0.0 for a, b, ins in zip(lx, ly, inside)])
g = (C == 2) & (~inside)
ring_band = g & (dist > 6) & (dist < 25)
g0 = float(np.median(Z[ring_band])) if ring_band.any() else float(np.median(Z[g]))
sides = {}
for name, m in {
    "west(x<-8)": ring_band & (lx < -8) & (ly > -30) & (ly < 14),
    "east(x>18)": ring_band & (lx > 18) & (ly > -30) & (ly < 14),
    "north(y>34 or neck sides)": ring_band & (ly > 14),
    "south(y<-34)": ring_band & (ly < -29),
}.items():
    sides[name] = {"n": int(m.sum()), "median_m_rel_g0": round(float(np.median(Z[m]) - g0), 2) if m.any() else None}
H = Z - g0

zones = {
    "tower_main x[-7,17.3] y[-28.4,12]": Polygon([(-7.0, -28.4), (17.3, -28.4), (17.3, 12.0), (-7.0, 12.0)]),
    "tower_core x[-5,15] y[-26,10] (eroded)": Polygon([(-5.0, -26.0), (15.0, -26.0), (15.0, 10.0), (-5.0, 10.0)]),
    "neck x[-2.6,15] y[12,20.3]": Polygon([(-2.6, 12.0), (15.0, 12.0), (15.0, 20.3), (-2.6, 20.3)]),
    "trapezoid y[20.3,33.8]": Polygon([(-1.85, 20.3), (14.38, 20.4), (10.68, 33.8), (2.0, 33.8)]),
    "nw_projection x[-10.75,-5.8] y[9,11.9]": Polygon([(-10.75, 9.0), (-5.8, 9.0), (-5.8, 11.9), (-10.75, 11.9)]),
    "sw_projection x[-18.8,-7.1] y[-28.4,-21.5]": Polygon([(-18.8, -28.4), (-7.1, -28.4), (-7.1, -21.5), (-18.8, -21.5)]),
    "south_projection x[-2.3,12.9] y[-34,-28.4]": Polygon([(-2.3, -34.0), (12.9, -34.0), (12.9, -28.4), (-2.3, -28.4)]),
    "west_strip_inside x[-7,-3] y[-21,9]": Polygon([(-7.0, -21.0), (-3.0, -21.0), (-3.0, 9.0), (-7.0, 9.0)]),
    "east_strip_inside x[13.5,17] y[-27,11]": Polygon([(13.5, -27.0), (17.0, -27.0), (17.0, 11.0), (13.5, 11.0)]),
    "roof_center_strip x[2,8] y[-26,10]": Polygon([(2.0, -26.0), (8.0, -26.0), (8.0, 10.0), (2.0, 10.0)]),
}
nong = (C != 2) & (H > 1.5)
res = {"g0_navd88_m": round(g0, 3), "g0_ftUS": round(g0 / FT, 2), "ground_sides": sides, "n_points": int(len(Z)), "zones": {}}
for name, poly in zones.items():
    m = nong & np.array([poly.contains(Point(a, b)) for a, b in zip(lx, ly)])
    h = H[m]
    if len(h) == 0:
        res["zones"][name] = {"n": 0}
        continue
    hist = np.histogram(h, bins=np.arange(0, 48, 1.0))
    res["zones"][name] = {
        "n": int(len(h)),
        "pct": {str(p): round(float(np.percentile(h, p)), 2) for p in (5, 10, 25, 50, 75, 90, 95, 99)},
        "max": round(float(h.max()), 2),
        "hist_1m": {f"{int(b)}": int(c) for b, c in zip(hist[1][:-1], hist[0]) if c > 0},
    }

# raster
cell = 0.5
x0, x1, y0, y1 = -32.0, 32.0, -46.0, 46.0
nx, ny = int((x1 - x0) / cell), int((y1 - y0) / cell)
grid = np.full((ny, nx), np.nan)
for a, b, h, c in zip(lx, ly, H, C):
    i, j = int((y1 - b) / cell), int((a - x0) / cell)
    if 0 <= i < ny and 0 <= j < nx:
        v = h if c != 2 else min(h, 0.5)
        if np.isnan(grid[i, j]) or v > grid[i, j]:
            grid[i, j] = v
# profiles: max height per 1 m along y for x in [2,8] and along x for several y bands
prof_y = {}
for yy in np.arange(-44, 44, 1.0):
    m = nong & (lx > -1) & (lx < 11) & (ly >= yy) & (ly < yy + 1)
    prof_y[f"{yy:.0f}"] = round(float(np.percentile(H[m], 90)), 1) if m.sum() >= 3 else None
prof_x = {}
for band in ((-20, -10), (-5, 5), (14, 19), (22, 30)):
    row = {}
    for xx in np.arange(-30, 30, 1.0):
        m = nong & (ly > band[0]) & (ly < band[1]) & (lx >= xx) & (lx < xx + 1)
        row[f"{xx:.0f}"] = round(float(np.percentile(H[m], 90)), 1) if m.sum() >= 3 else None
    prof_x[f"y{band[0]}..{band[1]}"] = row
res["profile_y_p90_x-1..11"] = prof_y
res["profile_x_p90"] = prof_x

scale = 8
img = Image.new("RGB", (nx * scale, ny * scale), (30, 30, 30))
px = img.load()
def colour(h):
    if np.isnan(h):
        return (25, 25, 25)
    t = max(0.0, min(1.0, h / 42.0))
    stops = [(0, (40, 60, 160)), (0.25, (40, 170, 200)), (0.5, (60, 200, 80)), (0.75, (240, 220, 40)), (0.88, (240, 120, 30)), (1.0, (230, 30, 30))]
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            f = (t - t0) / (t1 - t0)
            return tuple(int(c0[k] + f * (c1[k] - c0[k])) for k in range(3))
    return stops[-1][1]
dr = ImageDraw.Draw(img)
for i in range(ny):
    for j in range(nx):
        dr.rectangle([j * scale, i * scale, j * scale + scale - 1, i * scale + scale - 1], fill=colour(grid[i, j]))
pts = [((a - x0) / cell * scale, (y1 - b) / cell * scale) for a, b in ring]
dr.line(pts + [pts[0]], fill=(255, 255, 255), width=2)
for gx in range(int(x0), int(x1) + 1, 10):
    dr.line([((gx - x0) / cell * scale, 0), ((gx - x0) / cell * scale, ny * scale)], fill=(90, 90, 90), width=1)
    dr.text(((gx - x0) / cell * scale + 2, 2), f"x{gx}", fill=(220, 220, 220))
for gy in range(int(y0), int(y1) + 1, 10):
    dr.line([(0, (y1 - gy) / cell * scale), (nx * scale, (y1 - gy) / cell * scale)], fill=(90, 90, 90), width=1)
    dr.text((2, (y1 - gy) / cell * scale + 2), f"y{gy}", fill=(220, 220, 220))
# legend
for k in range(0, 43, 3):
    dr.rectangle([nx * scale - 60, 20 + k * 8, nx * scale - 40, 28 + k * 8], fill=colour(float(k)))
    dr.text((nx * scale - 36, 18 + k * 8), f"{k} m", fill=(230, 230, 230))
img.save(out_dir / "lidar_heightmap.png")
json.dump(res, open(out_dir / "lidar_zones.json", "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ("profile_x_p90",)}, indent=0)[:6000])
