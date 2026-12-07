"""LiDAR edge / section analysis for math_sciences (local asset frame, metres).

python lidar_edges.py <clip.laz> <footprint_local.json> <out.txt>

Same transform and ground reference as lidar_heightmap.py. Reports:
- best-fit horizontal shift of the LiDAR against the GIS ring, fitted on the low north wing (trapezoid, ~5.9 m roof)
  and the south projection (~7 m roof), whose roofs have no relief issues;
- tower roof outline per bin (west/east/south/north edges of returns above 25 m), raw and shifted;
- west/east cross-sections (0.25 m x bins) of returns above 20 m;
- penthouse extents (returns above 39 m) per 1 m y bin;
- low (3.3-5.5 m) returns just outside the tower faces (canopies / ground-storey roofs);
- neck profile per 0.5 m y bin.
"""
import json
import math
import sys

import laspy
import numpy as np
from pyproj import Transformer
from shapely.geometry import Point, Polygon
from shapely import vectorized

FT = 0.304800609601219
KX = 111412.84 * math.cos(math.radians(40.4274))
KY = 111040.0
ORIGIN = (-181.12, -126.905)

laz, fp_json, out_txt = sys.argv[1], sys.argv[2], sys.argv[3]
ring = [tuple(p) for p in json.load(open(fp_json))["ring_local"]]
fp = Polygon(ring)
las = laspy.read(laz)
X = np.asarray(las.x); Y = np.asarray(las.y); Z = np.asarray(las.z) * FT
C = np.asarray(las.classification)
tr = Transformer.from_crs("EPSG:2968", "EPSG:4326", always_xy=True)
lon, lat = tr.transform(X, Y)
lx = (lon + 86.9137) * KX - ORIGIN[0]
ly = (lat - 40.4274) * KY - ORIGIN[1]
inside = vectorized.contains(fp, lx, ly)
g = (C == 2) & (~inside)
d = np.array([fp.exterior.distance(Point(a, b)) for a, b in zip(lx[g], ly[g])])
gz = Z[g]
g0 = float(np.median(gz[(d > 6) & (d < 25)]))
H = Z - g0
out = []
P = out.append
P(f"g0 NAVD88 m {g0:.3f}; points {len(H)}")

# ---------------------------------------------------------------- shift fit on low roofs
trap = Polygon([(-1.85, 20.325), (1.998, 33.805), (10.677, 33.801), (14.375, 20.379)])
sproj = Polygon([(12.829, -28.398), (12.922, -33.961), (-2.303, -33.774), (-2.454, -28.275)])
mt = (H > 5.4) & (H < 6.4) & (ly > 17) & (ly < 38) & (lx > -6) & (lx < 19)
ms = (H > 6.4) & (H < 7.9) & (ly > -38) & (ly < -27) & (lx > -6) & (lx < 16)
best = None
for dx in np.arange(-2.5, 2.51, 0.1):
    for dy in np.arange(-2.5, 2.51, 0.1):
        it = vectorized.contains(trap, lx[mt] - dx, ly[mt] - dy).sum()
        isp = vectorized.contains(sproj, lx[ms] - dx, ly[ms] - dy).sum()
        sc = (2 * it - mt.sum()) + (2 * isp - ms.sum())
        if best is None or sc > best[0]:
            best = (sc, dx, dy, it, isp)
sc, DX, DY, it, isp = best
P(f"shift fit (lidar = gis + d): dx {DX:+.1f} dy {DY:+.1f}; trapezoid pts in {it}/{mt.sum()}, south-proj pts in {isp}/{ms.sum()}")
for dx, dy in [(0, 0), (DX, DY)]:
    it = vectorized.contains(trap, lx[mt] - dx, ly[mt] - dy).sum()
    isp = vectorized.contains(sproj, lx[ms] - dx, ly[ms] - dy).sum()
    P(f"  check d=({dx:+.1f},{dy:+.1f}): trap {it}/{mt.sum()} sproj {isp}/{ms.sum()}")
sx = lx - DX; sy = ly - DY   # lidar in GIS frame
P("All coordinates below are SHIFTED into the GIS frame (x - dx, y - dy).")

hi = H > 25
P("\n# west / east edges of returns > 25 m per 0.5 m y bin  (x_min_west, x_max_east, n)")
for y0 in np.arange(-31, 16, 0.5):
    m = hi & (sy >= y0) & (sy < y0 + 0.5)
    if m.sum() == 0:
        P(f"y {y0:6.1f}: none"); continue
    xs = sx[m]
    P(f"y {y0:6.1f}: west {xs.min():6.2f}  east {xs.max():6.2f}  n {m.sum():3d}")

P("\n# south / north edges of returns > 25 m per 1 m x bin")
for x0 in np.arange(-9, 20, 1.0):
    m = hi & (sx >= x0) & (sx < x0 + 1)
    if m.sum() == 0:
        P(f"x {x0:5.1f}: none"); continue
    P(f"x {x0:5.1f}: south {sy[m].min():7.2f}  north {sy[m].max():6.2f}  n {m.sum():3d}")


def section(xa, xb, ya, yb, step=0.25, hmin=20):
    P(f"\n# section x[{xa},{xb}] y[{ya},{yb}] returns > {hmin} m: x bin -> n, p10, p50, p90, max")
    for x0 in np.arange(xa, xb, step):
        m = (H > hmin) & (sx >= x0) & (sx < x0 + step) & (sy >= ya) & (sy < yb)
        if m.sum() == 0:
            P(f"x {x0:6.2f}: -"); continue
        h = H[m]
        P(f"x {x0:6.2f}: n {m.sum():3d} p10 {np.percentile(h,10):5.1f} p50 {np.percentile(h,50):5.1f} p90 {np.percentile(h,90):5.1f} max {h.max():5.1f}")


section(-8.5, -1.0, -22, 8)
section(12.0, 19.0, -26, 10)
section(-8.5, 19.0, -26, 10, step=0.5, hmin=30)

P("\n# south end section (returns > 20 m), y bins 0.25 m for x in [-5,15]")
for y0 in np.arange(-31, -25, 0.25):
    m = (H > 20) & (sy >= y0) & (sy < y0 + 0.25) & (sx > -5) & (sx < 15)
    if m.sum() == 0:
        P(f"y {y0:6.2f}: -"); continue
    h = H[m]
    P(f"y {y0:6.2f}: n {m.sum():3d} p50 {np.percentile(h,50):5.1f} p90 {np.percentile(h,90):5.1f} max {h.max():5.1f}")
P("\n# north end section (returns > 20 m), y bins 0.25 m for x in [-5,15]")
for y0 in np.arange(10, 16, 0.25):
    m = (H > 20) & (sy >= y0) & (sy < y0 + 0.25) & (sx > -5) & (sx < 17)
    if m.sum() == 0:
        P(f"y {y0:6.2f}: -"); continue
    h = H[m]
    P(f"y {y0:6.2f}: n {m.sum():3d} p50 {np.percentile(h,50):5.1f} p90 {np.percentile(h,90):5.1f} max {h.max():5.1f} xmin {sx[m].min():5.1f} xmax {sx[m].max():5.1f}")

P("\n# penthouse (returns > 38.8 m) per 1 m y bin: x min/max, n, p50")
for y0 in np.arange(-30, 15, 1.0):
    m = (H > 38.8) & (sy >= y0) & (sy < y0 + 1)
    if m.sum() == 0:
        P(f"y {y0:5.1f}: -"); continue
    P(f"y {y0:5.1f}: x {sx[m].min():5.2f}..{sx[m].max():5.2f} n {m.sum():3d} p50 {np.percentile(H[m],50):5.2f} max {H[m].max():5.2f}")

P("\n# low returns 3.3-5.5 m just outside tower faces, per 2 m y bin: west x[-11,-6.4] / east x[17.5,21]")
for y0 in np.arange(-30, 16, 2.0):
    mw = (H > 3.3) & (H < 5.5) & (sx > -11) & (sx < -6.4) & (sy >= y0) & (sy < y0 + 2)
    me = (H > 3.3) & (H < 5.5) & (sx > 17.5) & (sx < 21) & (sy >= y0) & (sy < y0 + 2)
    sw = f"n {mw.sum():3d} x {sx[mw].min():6.2f}..{sx[mw].max():6.2f} p50h {np.percentile(H[mw],50):4.2f}" if mw.sum() else "-"
    se = f"n {me.sum():3d} x {sx[me].min():6.2f}..{sx[me].max():6.2f} p50h {np.percentile(H[me],50):4.2f}" if me.sum() else "-"
    P(f"y {y0:5.1f}: W {sw} | E {se}")

P("\n# neck / breezeway profile x[-2,14], 0.5 m y bins: n, p10, p50, p90 of all non-ground returns")
for y0 in np.arange(11, 21, 0.5):
    m = (C != 2) & (H > 1.0) & (sx > -2) & (sx < 14) & (sy >= y0) & (sy < y0 + 0.5)
    if m.sum() == 0:
        P(f"y {y0:5.1f}: -"); continue
    h = H[m]
    P(f"y {y0:5.1f}: n {m.sum():3d} p10 {np.percentile(h,10):5.1f} p50 {np.percentile(h,50):5.1f} p90 {np.percentile(h,90):5.1f}")

P("\n# west low wings / projections: SW x[-19,-7] y[-29,-21], NW x[-11,-5.5] y[8.5,12.5]: 1 m bins p90")
for name, (xa, xb, ya, yb) in {"SW": (-19, -7, -29, -21), "NW": (-11, -5.5, 8.5, 12.5)}.items():
    for x0 in np.arange(xa, xb, 1.0):
        row = []
        for y0 in np.arange(ya, yb, 1.0):
            m = (C != 2) & (H > 1.0) & (sx >= x0) & (sx < x0 + 1) & (sy >= y0) & (sy < y0 + 1)
            row.append(f"{np.percentile(H[m],90):4.1f}" if m.sum() else "  - ")
        P(f"{name} x {x0:5.1f}: " + " ".join(row))

open(out_txt, "w").write("\n".join(out) + "\n")
print("\n".join(out[:6]))
print("wrote", out_txt)
