"""LiDAR roof-level screening map for Lawson Hall (plain Python: laspy, pyproj, numpy, PIL).

python audit/lawson_hall/second_pass/tools/lidar_roof.py <laz file or folder> <out_prefix> [cell_m=0.5]

Reads the retained Indiana 3DEP 2018 clip, converts XY to the project's local frame
(campus X=(lon+86.9137)*111412.84*cos(40.4274deg), Y=(lat-40.4274)*111040, minus the
placement origin (-282.5, 44.0)), fits a ground plane to Class 2 returns and writes:
  <out_prefix>_heightmap.png   local-XY north-up map of max height above ground per cell, GIS ring, 5 m grid
  <out_prefix>_stats.json      histogram peaks, banded connected components (bbox, area, mean height)
and prints a 1 m ASCII map (X across, north at top) plus the component table.
Heights are screening values from sparse, unclassified Class 1 returns; they are not a survey.
"""
import json
import math
import sys
from pathlib import Path

import laspy
import numpy as np
from PIL import Image, ImageDraw
from pyproj import CRS, Transformer

KX = 111412.84 * math.cos(math.radians(40.4274))
KY = 111040.0
ORIGIN = (-282.5, 44.0)
USFT = 1200.0 / 3937.0
REPO = Path(__file__).resolve().parents[4]

src = Path(sys.argv[1])
out = sys.argv[2]
cell = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
files = sorted(list(src.glob("*.laz")) + list(src.glob("*.las"))) if src.is_dir() else [src]
if not files:
    sys.exit("no laz/las files in %s" % src)

xs, ys, zs, cls = [], [], [], []
crs_used = None
for f in files:
    las = laspy.read(f)
    try:
        crs = las.header.parse_crs()
    except Exception:
        crs = None
    if crs is None:
        crs = CRS.from_epsg(2968)  # NAD83(HARN) / Indiana West (ftUS), per the dossier metadata
    hcrs = crs.sub_crs_list[0] if crs.is_compound else crs
    unit = (hcrs.axis_info[0].unit_name or "").lower()
    zscale = USFT if "foot" in unit or "feet" in unit else 1.0
    tr = Transformer.from_crs(hcrs, "EPSG:4326", always_xy=True)
    lon, lat = tr.transform(np.asarray(las.x), np.asarray(las.y))
    xs.append((np.asarray(lon) + 86.9137) * KX - ORIGIN[0])
    ys.append((np.asarray(lat) - 40.4274) * KY - ORIGIN[1])
    zs.append(np.asarray(las.z) * zscale)
    cls.append(np.asarray(las.classification))
    crs_used = {"file": str(f), "crs": hcrs.name, "unit": unit, "z_scale": zscale, "points": int(len(las.x))}
X = np.concatenate(xs); Y = np.concatenate(ys); Z = np.concatenate(zs); C = np.concatenate(cls)

# GIS ring (local)
ring = None
tg = REPO / "modular/buildings/target_buildings_gis.json"
if tg.exists():
    try:
        poly = json.loads(tg.read_text(encoding="utf8"))["LWSN"]["world_polygon"]
        ring = [(float(x) - ORIGIN[0], float(y) - ORIGIN[1]) for x, y in poly]
        if ring[0] == ring[-1]:
            ring = ring[:-1]
    except Exception as e:
        print("ring read failed:", e)


def inside(px, py, poly):
    res = np.zeros(px.shape, bool)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        cond = (y1 > py) != (y2 > py)
        with np.errstate(divide="ignore", invalid="ignore"):
            xint = (x2 - x1) * (py - y1) / (y2 - y1 + 1e-12) + x1
        res ^= cond & (px < xint)
    return res


g = C == 2
if g.sum() < 10:
    sys.exit("too few ground points")
A = np.c_[np.ones(g.sum()), X[g], Y[g]]
coef, *_ = np.linalg.lstsq(A, Z[g], rcond=None)
resid = Z[g] - A @ coef
H = Z - (coef[0] + coef[1] * X + coef[2] * Y)
nong = ~np.isin(C, [2, 7, 18])
print("crs", crs_used)
print("ground plane z=%.3f%+.4f*x%+.4f*y  resid_std=%.3f m  n_ground=%d" % (coef[0], coef[1], coef[2], resid.std(), g.sum()))
ground_at_origin = float(coef[0])

# grid
x0, x1, y0, y1 = -24.0, 24.0, -50.0, 50.0
nx = int(round((x1 - x0) / cell)); ny = int(round((y1 - y0) / cell))
hmax = np.full((ny, nx), np.nan)
cnt = np.zeros((ny, nx), int)
ix = ((X - x0) / cell).astype(int); iy = ((y1 - Y) / cell).astype(int)
ok = nong & (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
for i, j, h in zip(iy[ok], ix[ok], H[ok]):
    cnt[i, j] += 1
    if not (hmax[i, j] >= h):
        hmax[i, j] = h

# histogram of heights inside the ring
stats = {"crs": crs_used, "ground_plane": [float(c) for c in coef], "ground_resid_std": float(resid.std()), "cell_m": cell}
if ring:
    ins = inside(X, Y, ring) & nong
    hist, edges = np.histogram(H[ins], bins=np.arange(0, 25.01, 0.2))
    peaks = [(round(float(edges[k] + 0.1), 2), int(hist[k])) for k in range(1, len(hist) - 1)
             if hist[k] >= hist[k - 1] and hist[k] >= hist[k + 1] and hist[k] >= 15]
    stats["inside_points"] = int(ins.sum())
    stats["histogram_peaks_m_count"] = peaks
    print("inside non-ground points", int(ins.sum()))
    print("histogram peaks (height m, count):", peaks)

# banded connected components
bands = [(3.0, 9.0), (9.0, 12.5), (12.5, 13.9), (13.9, 15.6), (15.6, 17.4), (17.4, 20.0), (20.0, 40.0)]
comps = []
for lo, hi in bands:
    m = (hmax >= lo) & (hmax < hi)
    seen = np.zeros_like(m)
    for si in range(ny):
        for sj in range(nx):
            if m[si, sj] and not seen[si, sj]:
                stack = [(si, sj)]; seen[si, sj] = True; cells = []
                while stack:
                    a, b = stack.pop(); cells.append((a, b))
                    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        u, v = a + da, b + db
                        if 0 <= u < ny and 0 <= v < nx and m[u, v] and not seen[u, v]:
                            seen[u, v] = True; stack.append((u, v))
                if len(cells) >= 6:
                    ii = np.array([c[0] for c in cells]); jj = np.array([c[1] for c in cells])
                    hs = hmax[ii, jj]
                    comps.append({"band_m": [lo, hi], "cells": len(cells), "area_m2": round(len(cells) * cell * cell, 1),
                                  "x_min": round(x0 + jj.min() * cell, 1), "x_max": round(x0 + (jj.max() + 1) * cell, 1),
                                  "y_min": round(y1 - (ii.max() + 1) * cell, 1), "y_max": round(y1 - ii.min() * cell, 1),
                                  "h_mean": round(float(np.mean(hs)), 2), "h_p10": round(float(np.percentile(hs, 10)), 2),
                                  "h_p90": round(float(np.percentile(hs, 90)), 2)})
comps.sort(key=lambda c: (-c["area_m2"]))
stats["components"] = comps
print("components (band, area, bbox x, bbox y, h_mean p10 p90):")
for c in comps[:40]:
    print("  %5.1f-%5.1f  %7.1f m2  x[%6.1f,%6.1f] y[%6.1f,%6.1f]  h %.2f (%.2f-%.2f)" % (
        c["band_m"][0], c["band_m"][1], c["area_m2"], c["x_min"], c["x_max"], c["y_min"], c["y_max"], c["h_mean"], c["h_p10"], c["h_p90"]))

# ASCII map at 1 m
step = max(1, int(round(1.0 / cell)))
chars = []
legend = "' '=no return  .=<3m  l=3-9  k=9-12.5  c=12.5-13.9  m=13.9-15.6  u=15.6-17.4  H=17.4-20  #=>20"
for i in range(0, ny, step):
    row = ""
    for j in range(0, nx, step):
        blk = hmax[i:i + step, j:j + step]
        v = np.nanmax(blk) if np.any(~np.isnan(blk)) else np.nan
        if np.isnan(v):
            ch = " "
        elif v < 3: ch = "."
        elif v < 9: ch = "l"
        elif v < 12.5: ch = "k"
        elif v < 13.9: ch = "c"
        elif v < 15.6: ch = "m"
        elif v < 17.4: ch = "u"
        elif v < 20: ch = "H"
        else: ch = "#"
        row += ch
    yv = y1 - i * cell
    chars.append("%6.1f |%s|" % (yv, row))
hdr = "       " + "".join(("|" if abs((x0 + j * cell) % 10) < 1e-6 else " ") for j in range(0, nx, step))
print("ASCII 1 m map, x from %.0f to %.0f ('|' every 10 m in header at x=-20,-10,0,10,20); %s" % (x0, x1, legend))
print(hdr)
print("\n".join(chars))
stats["ascii_legend"] = legend

# image
scale = 6
img = Image.new("RGB", (nx * scale, ny * scale), (20, 20, 20))
px = img.load()


def colour(h):
    if h < 3: return (90, 90, 90)
    stops = [(3, (40, 60, 160)), (9, (40, 150, 200)), (12.5, (60, 180, 90)), (14.3, (200, 200, 60)),
             (15.6, (240, 150, 40)), (17.4, (230, 70, 40)), (19.5, (200, 40, 160)), (25, (255, 255, 255))]
    for k in range(len(stops) - 1):
        a, ca = stops[k]; b, cb = stops[k + 1]
        if h <= b:
            t = (h - a) / (b - a)
            return tuple(int(ca[q] + t * (cb[q] - ca[q])) for q in range(3))
    return (255, 255, 255)


for i in range(ny):
    for j in range(nx):
        if not np.isnan(hmax[i, j]):
            col = colour(hmax[i, j])
            for a in range(scale):
                for b in range(scale):
                    px[j * scale + b, i * scale + a] = col
d = ImageDraw.Draw(img)
for gx in np.arange(x0, x1 + 0.01, 5.0):
    u = (gx - x0) / cell * scale
    d.line([(u, 0), (u, ny * scale)], fill=(255, 255, 255) if abs(gx) < 1e-6 else (110, 110, 110), width=1)
    if abs(gx % 10) < 1e-6:
        d.text((u + 2, 2), "%d" % gx, fill=(255, 255, 255))
for gy in np.arange(y0, y1 + 0.01, 5.0):
    v = (y1 - gy) / cell * scale
    d.line([(0, v), (nx * scale, v)], fill=(255, 255, 255) if abs(gy) < 1e-6 else (110, 110, 110), width=1)
    if abs(gy % 10) < 1e-6:
        d.text((2, v + 2), "%d" % gy, fill=(255, 255, 255))
if ring:
    pts = [((x - x0) / cell * scale, (y1 - y) / cell * scale) for x, y in ring]
    d.line(pts + [pts[0]], fill=(0, 255, 255), width=2)
img.save(out + "_heightmap.png")
Path(out + "_stats.json").write_text(json.dumps(stats, indent=1))
print("wrote", out + "_heightmap.png", out + "_stats.json")
