"""Align the LiDAR height raster and the 2023 Esri aerial export to the GIS footprint (local frame).

python audit/lawson_hall/second_pass/tools/align_maps.py <out_dir>

Outputs (in <out_dir>):
  align_stats.json      best LiDAR offset (dx, dy) vs the GIS ring, aligned components, level stats per zone
  aerial_local.jpg      north-up local-frame crop of the aerial (0.1 m/px), GIS ring (cyan), aligned LiDAR
                        band outlines (magenta >=17.4 m, orange 15.6-17.4, green 9-12.5, blue 3-9), 5 m grid
  lidar_aligned.png     aligned height map with the ring
Prints the offset, an aligned 1 m ASCII map and the component table.
"""
import json, math, sys
from pathlib import Path
import numpy as np
import laspy
from PIL import Image, ImageDraw
from pyproj import CRS, Transformer

REPO = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
RS = REPO / "research/second_pass/buildings/lawson_hall"
KX = 111412.84 * math.cos(math.radians(40.4274)); KY = 111040.0
ORIGIN = (-282.5, 44.0)
USFT = 1200.0 / 3937.0
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)

poly = json.loads((REPO / "modular/buildings/target_buildings_gis.json").read_text(encoding="utf8"))["LWSN"]["world_polygon"]
ring = [(float(x) - ORIGIN[0], float(y) - ORIGIN[1]) for x, y in poly]
if ring[0] == ring[-1]:
    ring = ring[:-1]


def inside(px, py, poly):
    res = np.zeros(np.shape(px), bool)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        cond = (y1 > py) != (y2 > py)
        with np.errstate(divide="ignore", invalid="ignore"):
            xint = (x2 - x1) * (py - y1) / (y2 - y1 + 1e-12) + x1
        res ^= cond & (px < xint)
    return res


# ---------------- LiDAR
las = laspy.read(next((RS / "data/lidar").glob("*.laz")))
crs = las.header.parse_crs() or CRS.from_epsg(2968)
hcrs = crs.sub_crs_list[0] if crs.is_compound else crs
tr = Transformer.from_crs(hcrs, "EPSG:4326", always_xy=True)
lon, lat = tr.transform(np.asarray(las.x), np.asarray(las.y))
X = (np.asarray(lon) + 86.9137) * KX - ORIGIN[0]
Y = (np.asarray(lat) - 40.4274) * KY - ORIGIN[1]
Z = np.asarray(las.z) * USFT
C = np.asarray(las.classification)
g = C == 2
A = np.c_[np.ones(g.sum()), X[g], Y[g]]
coef, *_ = np.linalg.lstsq(A, Z[g], rcond=None)
H = Z - (coef[0] + coef[1] * X + coef[2] * Y)
nong = ~np.isin(C, [2, 7, 18])
print("ground plane z0=%.3f m (NAVD88) slope x %.4f y %.4f" % (coef[0], coef[1], coef[2]))
# ground near faces
for name, (xa, xb, ya, yb) in {"S plaza": (-15, 15, -48, -43), "SE entry": (8, 20, -46, -38), "E walk": (17, 22, -30, 30),
                               "W lot": (-22, -16, -30, 30), "N": (-12, 14, 43, 48)}.items():
    m = g & (X > xa) & (X < xb) & (Y > ya) & (Y < yb)
    if m.sum():
        print("ground %-9s n=%3d  mean rel %.2f m" % (name, m.sum(), float(np.mean(Z[m] - coef[0] - coef[1] * X[m] - coef[2] * Y[m])) + 0.0))

cell = 0.5
x0, x1, y0, y1 = -26.0, 26.0, -52.0, 52.0
nx = int((x1 - x0) / cell); ny = int((y1 - y0) / cell)


def raster(dx, dy):
    hm = np.full((ny, nx), np.nan)
    ix = ((X - dx - x0) / cell).astype(int); iy = ((y1 - (Y - dy)) / cell).astype(int)
    ok = nong & (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
    order = np.argsort(H[ok])
    hm[iy[ok][order], ix[ok][order]] = H[ok][order]  # max wins (last write)
    return hm


gx, gy = np.meshgrid(x0 + (np.arange(nx) + 0.5) * cell, y1 - (np.arange(ny) + 0.5) * cell)
ringmask = inside(gx, gy, ring)
best = None
for dx in np.arange(-4.0, 4.01, 0.25):
    for dy in np.arange(-3.0, 3.01, 0.25):
        hm = raster(dx, dy)
        roof = np.nan_to_num(hm, nan=-1) > 12.0
        # fill isolated gaps: count only cells with data
        has = ~np.isnan(hm)
        tp = (roof & ringmask).sum(); fp = (roof & ~ringmask).sum(); fn = (ringmask & has & ~roof).sum()
        iou = tp / max(1, tp + fp + fn)
        if best is None or iou > best[0]:
            best = (iou, dx, dy)
iou, DX, DY = best
print("best offset LiDAR->GIS: subtract dx=%.2f dy=%.2f  IoU %.3f" % (DX, DY, iou))
hm = raster(DX, DY)

# components on aligned raster
bands = [(3.0, 9.0), (9.0, 12.5), (12.5, 13.9), (13.9, 15.6), (15.6, 17.4), (17.4, 20.0), (20.0, 40.0)]
comps = []
for lo, hi in bands:
    m = (hm >= lo) & (hm < hi)
    seen = np.zeros_like(m)
    for si in range(ny):
        for sj in range(nx):
            if m[si, sj] and not seen[si, sj]:
                stack = [(si, sj)]; seen[si, sj] = True; cells = []
                while stack:
                    a, b = stack.pop(); cells.append((a, b))
                    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                        u, v = a + da, b + db
                        if 0 <= u < ny and 0 <= v < nx and m[u, v] and not seen[u, v]:
                            seen[u, v] = True; stack.append((u, v))
                if len(cells) >= 6:
                    ii = np.array([c[0] for c in cells]); jj = np.array([c[1] for c in cells])
                    hs = hm[ii, jj]
                    comps.append({"band": [lo, hi], "area": round(len(cells) * cell * cell, 1),
                                  "x": [round(x0 + jj.min() * cell, 1), round(x0 + (jj.max() + 1) * cell, 1)],
                                  "y": [round(y1 - (ii.max() + 1) * cell, 1), round(y1 - ii.min() * cell, 1)],
                                  "h_mean": round(float(np.mean(hs)), 2), "p10": round(float(np.percentile(hs, 10)), 2),
                                  "p90": round(float(np.percentile(hs, 90)), 2)})
comps.sort(key=lambda c: -c["area"])
for c in comps[:45]:
    print("  %5.1f-%5.1f %7.1f m2 x[%6.1f,%6.1f] y[%6.1f,%6.1f] h %.2f (%.2f-%.2f)" % (c["band"][0], c["band"][1], c["area"], *c["x"], *c["y"], c["h_mean"], c["p10"], c["p90"]))

# ASCII aligned map (1 m)
rows = []
for i in range(0, ny, 2):
    r = ""
    for j in range(0, nx, 2):
        blk = hm[i:i + 2, j:j + 2]
        v = np.nanmax(blk) if np.any(~np.isnan(blk)) else np.nan
        r += " " if np.isnan(v) else (".lkcmuH#"[0 if v < 3 else 1 if v < 9 else 2 if v < 12.5 else 3 if v < 13.9 else 4 if v < 15.6 else 5 if v < 17.4 else 6 if v < 20 else 7])
    rows.append("%6.1f |%s|" % (y1 - i * cell, r))
print("aligned ASCII (x %.0f..%.0f, 1 m/char; .<3 l3-9 k9-12.5 c12.5-13.9 m13.9-15.6 u15.6-17.4 H17.4-20)" % (x0, x1))
print("\n".join(rows[14:196]))

# ---------------- aerial export to local frame
meta = json.loads((RS / "sources/aerial_export_wide.json").read_text())
ext = meta["extent"]; W, Hh = meta["width"], meta["height"]
img = Image.open(RS / "sources/aerial_world_imagery.png").convert("RGB")
a = np.asarray(img)
R = 6378137.0
res = 0.1
ax0, ax1, ay0, ay1 = -25.0, 25.0, -50.0, 50.0
ow = int((ax1 - ax0) / res); oh = int((ay1 - ay0) / res)
ux, uy = np.meshgrid(ax0 + (np.arange(ow) + 0.5) * res, ay1 - (np.arange(oh) + 0.5) * res)
lon_ = (ux + ORIGIN[0]) / KX - 86.9137
lat_ = (uy + ORIGIN[1]) / KY + 40.4274
mx = np.radians(lon_) * R
my = np.log(np.tan(np.pi / 4 + np.radians(lat_) / 2)) * R
px = (mx - ext["xmin"]) / (ext["xmax"] - ext["xmin"]) * W
py = (ext["ymax"] - my) / (ext["ymax"] - ext["ymin"]) * Hh
pxi = np.clip(px.astype(int), 0, W - 1); pyi = np.clip(py.astype(int), 0, Hh - 1)
loc = Image.fromarray(a[pyi, pxi])
d = ImageDraw.Draw(loc)


def tp(x, y):
    return ((x - ax0) / res, (ay1 - y) / res)


for gxv in np.arange(ax0, ax1 + 0.01, 5):
    d.line([tp(gxv, ay0), tp(gxv, ay1)], fill=(255, 255, 255) if abs(gxv) < 1e-6 else (150, 150, 150), width=1)
    d.text(tp(gxv + 0.2, ay1 - 0.2), "%d" % gxv, fill=(255, 255, 0))
for gyv in np.arange(ay0, ay1 + 0.01, 5):
    d.line([tp(ax0, gyv), tp(ax1, gyv)], fill=(255, 255, 255) if abs(gyv) < 1e-6 else (150, 150, 150), width=1)
    d.text(tp(ax0 + 0.2, gyv + 1.2), "%d" % gyv, fill=(255, 255, 0))
d.line([tp(*p) for p in ring] + [tp(*ring[0])], fill=(0, 255, 255), width=2)
loc.save(out / "aerial_local_plain.jpg", quality=90)
# band outlines from aligned raster
cols = {(17.4, 40): (255, 0, 255), (15.6, 17.4): (255, 140, 0), (9.0, 12.5): (0, 255, 0), (3.0, 9.0): (60, 120, 255)}
for (lo, hi), col in cols.items():
    m = (hm >= lo) & (hm < hi)
    for i in range(ny):
        for j in range(nx):
            if m[i, j]:
                xx = x0 + j * cell; yy = y1 - i * cell
                for (di, dj, seg) in ((-1, 0, ((xx, yy), (xx + cell, yy))), (1, 0, ((xx, yy - cell), (xx + cell, yy - cell))),
                                      (0, -1, ((xx, yy), (xx, yy - cell))), (0, 1, ((xx + cell, yy), (xx + cell, yy - cell)))):
                    u, v = i + di, j + dj
                    if not (0 <= u < ny and 0 <= v < nx) or not m[u, v]:
                        d.line([tp(*seg[0]), tp(*seg[1])], fill=col, width=1)
loc.save(out / "aerial_local.jpg", quality=90)
# aligned heightmap png
sc = 6
him = Image.new("RGB", (nx * sc, ny * sc), (20, 20, 20)); hp = him.load()
for i in range(ny):
    for j in range(nx):
        v = hm[i, j]
        if not np.isnan(v):
            t = min(1, max(0, (v - 3) / 17))
            col = (int(40 + 215 * t), int(200 - 150 * abs(t - 0.6)), int(220 - 200 * t)) if v >= 3 else (90, 90, 90)
            for q in range(sc):
                for r in range(sc):
                    hp[j * sc + r, i * sc + q] = col
hd = ImageDraw.Draw(him)
hd.line([((x - x0) / cell * sc, (y1 - y) / cell * sc) for x, y in ring + [ring[0]]], fill=(0, 255, 255), width=2)
for gxv in np.arange(x0, x1 + 0.01, 5):
    hd.line([((gxv - x0) / cell * sc, 0), ((gxv - x0) / cell * sc, ny * sc)], fill=(110, 110, 110))
for gyv in np.arange(y0, y1 + 0.01, 5):
    hd.line([(0, (y1 - gyv) / cell * sc), (nx * sc, (y1 - gyv) / cell * sc)], fill=(110, 110, 110))
him.save(out / "lidar_aligned.png")
json.dump({"offset_subtract_dx_dy": [DX, DY], "iou": iou, "ground_plane": [float(c) for c in coef], "components": comps},
          open(out / "align_stats.json", "w"), indent=1)
print("wrote", out)
