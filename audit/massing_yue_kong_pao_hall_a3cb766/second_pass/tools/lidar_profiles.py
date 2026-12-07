"""Height analysis of the cropped 2018 Indiana 3DEP QL2 LiDAR points (plain Python, numpy + PIL).

python lidar_profiles.py <pao_lidar_cropped.npz> <gis_raw.json> <out_prefix> [ground_navd88_m]

The npz (made by the research lead's helper) holds local x, y (campus frame, metres),
z_m (NAVD88 metres) and cls (LAS class). Heights are printed above grade.
Writes <out_prefix>_max.png (max-z raster, 12 px/m, GIS ring + 5 m grid) and prints:
  - a ground cross-check (median of class-2 points)
  - per-rectangle stats (p50 roof, p95, max) for the roof-plan blocks
  - 1 m step max-height profiles along fixed lines
"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_footprint import gis_ring

npz, gis, outp = sys.argv[1], sys.argv[2], sys.argv[3]
d = np.load(npz)
x, y, z, c = d['x'], d['y'], d['z_m'], d['cls']
g2 = np.median(z[c == 2])
G = float(sys.argv[4]) if len(sys.argv) > 4 else 187.334
print('ground: class2 median %.3f, using %.3f' % (g2, G))
h = z - G
X0, X1, Y0, Y1 = 5.0, 120.0, -580.0, -500.0

# ---- max raster image
S = 12.0
cell = 0.8
nx, ny = int((X1 - X0) / cell), int((Y1 - Y0) / cell)
ix = np.clip(((x - X0) / cell).astype(int), 0, nx - 1)
iy = np.clip(((Y1 - y) / cell).astype(int), 0, ny - 1)
mx = np.full((ny, nx), np.nan)
order = np.argsort(h)
mx[iy[order], ix[order]] = h[order]  # last write = max
stops = [(0, (40, 40, 120)), (4, (0, 120, 255)), (9, (0, 200, 200)), (11, (60, 200, 60)),
         (14, (230, 230, 0)), (16.5, (255, 150, 0)), (20, (230, 40, 40)), (24, (255, 255, 255))]
def col(v):
    if np.isnan(v):
        return (0, 0, 0)
    if v <= stops[0][0]:
        return stops[0][1]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if v <= b:
            t = (v - a) / (b - a)
            return tuple(int(ca[k] + t * (cb[k] - ca[k])) for k in range(3))
    return stops[-1][1]
rgb = np.zeros((ny, nx, 3), np.uint8)
for j in range(ny):
    for i in range(nx):
        rgb[j, i] = col(mx[j, i])
W, H = int((X1 - X0) * S), int((Y1 - Y0) * S)
im = Image.fromarray(rgb).resize((W, H), Image.NEAREST)
dr = ImageDraw.Draw(im)
def P(px, py):
    return ((px - X0) * S, (Y1 - py) * S)
for gx in range(5, 121, 5):
    dr.line([P(gx, Y0), P(gx, Y1)], fill=(90, 90, 90) if gx % 10 else (160, 160, 160), width=1)
    if gx % 10 == 0:
        dr.text(P(gx + 0.2, -500.5), str(gx), fill=(255, 255, 255))
for gy in range(-580, -499, 5):
    dr.line([P(X0, gy), P(X1, gy)], fill=(90, 90, 90) if gy % 10 else (160, 160, 160), width=1)
    if gy % 10 == 0:
        dr.text(P(5.3, gy + 0.9), str(gy), fill=(255, 255, 255))
ring = gis_ring(gis)
dr.line([P(*p) for p in ring + [ring[0]]], fill=(255, 0, 255), width=2)
for k, (v, cc) in enumerate(stops):
    dr.rectangle([W - 90, 10 + 16 * k, W - 74, 24 + 16 * k], fill=cc)
    dr.text((W - 70, 12 + 16 * k), '%g m' % v, fill=(255, 255, 255))
im.save(outp + '_max.png')
print('wrote', outp + '_max.png', im.size)

# ---- rectangle stats (inset 0.75 m)
R = {
    'NW_block': (15.3, 24.9, -517.5, -508.6), 'NE_block_W': (66.9, 91.3, -518.0, -512.5),
    'NE_block_E': (91.5, 108.8, -518.0, -509.2), 'main_band_W': (20.5, 32.5, -528.0, -519.0),
    'main_band_mid': (33.0, 66.0, -531.5, -520.0), 'main_band_E': (66.0, 103.0, -531.5, -519.0),
    'boxA_W': (32.8, 47.9, -543.5, -528.2), 'boxA_E': (47.9, 76.1, -543.5, -532.4),
    'boxB_fly': (76.1, 102.2, -545.6, -532.6), 'W_narrow': (15.1, 20.4, -540.0, -529.0),
    'E_narrow': (103.3, 108.3, -543.7, -531.9), 'south_wing_W': (21.0, 46.0, -563.0, -546.0),
    'south_wing_mid': (46.0, 77.0, -563.0, -546.0), 'boxC': (77.9, 99.7, -563.8, -546.2),
    'W_strip_main': (14.5, 20.4, -528.5, -509.0),
}
print('\nrect                 n    p05    p50    p95    max')
for k, (a, b, e, f) in R.items():
    m = (x > a + .75) & (x < b - .75) & (y > e + .75) & (y < f - .75) & (c != 2)
    if m.sum() == 0:
        print('%-16s none' % k); continue
    q = np.percentile(h[m], [5, 50, 95])
    print('%-16s %5d %6.2f %6.2f %6.2f %6.2f' % (k, m.sum(), q[0], q[1], q[2], h[m].max()))

# ---- profiles: 1 m steps, band half-width 0.6 m, max height (nan -> '  . ')
def prof(axis, const, lo, hi):
    vals = []
    for s in np.arange(lo, hi + 0.01, 1.0):
        if axis == 'x':  # N-S line at x=const, stepping y
            m = (np.abs(x - const) < 0.6) & (np.abs(y - s) < 0.5)
        else:
            m = (np.abs(y - const) < 0.6) & (np.abs(x - s) < 0.5)
        vals.append('%4.1f' % h[m].max() if m.any() else '  . ')
    return vals
print('\nN-S profiles (x fixed), y from -505 (left) to -572 (right), 1 m steps; max h')
for xc in (17, 20, 23, 29, 40, 52, 59, 70, 80, 88, 97, 105):
    v = prof('x', xc, -572, -505)[::-1]
    print('x=%3d|' % xc + ' '.join(v))
print('\nE-W profiles (y fixed), x from 10 (left) to 112 (right), 1 m steps; max h')
for yc in (-511, -515, -524, -530, -537, -541, -549, -555, -561, -565):
    v = prof('y', yc, 10, 112)
    print('y=%4d|' % yc + ' '.join(v))
