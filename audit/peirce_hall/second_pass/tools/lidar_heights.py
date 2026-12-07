"""Peirce Hall second pass: LiDAR height analysis from repo LAZ clips (IndianaMap 2018 QL2).

Usage: python lidar_heights.py <repo_root> <laz>... --out <dir>
Converts points (EPSG:2968 ftUS + NAVD88 ftUS) to the Peirce local frame (metres), then
writes zone statistics (json) and a max-Z height map (png) with the GIS rings overlaid.
"""
import argparse
import json
import math
import os

import laspy
import numpy as np
from PIL import Image, ImageDraw
from pyproj import Transformer

ap = argparse.ArgumentParser()
ap.add_argument('repo')
ap.add_argument('laz', nargs='+')
ap.add_argument('--out', required=True)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
FT = 0.304800609601219
ORIGIN = (-115.170644, -85.321301)
KX, KY = 111412.84 * math.cos(math.radians(40.4274)), 111040.0
tr = Transformer.from_crs('EPSG:2968', 'EPSG:4326', always_xy=True)

xs, ys, zs, cs = [], [], [], []
for p in a.laz:
    las = laspy.read(p)
    lon, lat = tr.transform(np.asarray(las.x), np.asarray(las.y))
    xs.append((lon + 86.9137) * KX - ORIGIN[0])
    ys.append((lat - 40.4274) * KY - ORIGIN[1])
    zs.append(np.asarray(las.z) * FT)
    cs.append(np.asarray(las.classification))
    print(os.path.basename(p), len(las.x), 'local x %.1f..%.1f y %.1f..%.1f' % (xs[-1].min(), xs[-1].max(), ys[-1].min(), ys[-1].max()))
X, Y, Z, C = map(np.concatenate, (xs, ys, zs, cs))

rings = json.load(open(os.path.join(a.repo, 'audit/peirce_hall/second_pass/gis_rings_local.json')))['features']


def inside(px, py, ring):
    r = np.asarray(ring)
    n = len(r)
    ins = np.zeros(px.shape, bool)
    j = n - 1
    for i in range(n):
        xi, yi = r[i]
        xj, yj = r[j]
        cond = ((yi > py) != (yj > py)) & (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi)
        ins ^= cond
        j = i
    return ins


ground = C == 2
res = {'sources': [os.path.basename(p) for p in a.laz], 'n_points': int(len(X)), 'zones': {}}


def zone(name, mask):
    z = Z[mask]
    d = {'n': int(mask.sum())}
    if len(z):
        d.update({k: round(float(np.percentile(z, q)), 2) for k, q in (('p05', 5), ('p25', 25), ('p50', 50), ('p75', 75), ('p95', 95), ('p99', 99))})
        d['max'] = round(float(z.max()), 2)
    res['zones'][name] = d
    print(name, d)


def box(x0, x1, y0, y1):
    return (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)


prce = inside(X, Y, rings['PRCE']['local_rings'][0])
zone('ground_class2_within_15m', ground & box(-35, 35, -30, 30) & ~prce)
zone('ground_west_lawn', ground & box(-32, -21, -12, 13))
zone('ground_east_walk', ground & box(20.5, 30, -12, 13))
zone('ground_north_court', ground & box(-19, 19, 13, 30))
zone('ground_notch', ground & box(5, 19, -12.5, -7.5))
zone('prce_all_nonground', prce & ~ground)
zone('main_roof_core', box(-17, 17, -4.5, 10.5) & ~ground)
zone('main_roof_west_half', box(-17, -5, -4.5, 10.5) & ~ground)
zone('main_roof_east_half', box(5, 17, -4.5, 10.5) & ~ground)
zone('parapet_band_north', box(-19.6, 19.6, 11.9, 12.7) & ~ground)
zone('parapet_band_west', box(-19.6, -18.8, -5.5, 12.5) & ~ground)
zone('parapet_band_east', box(18.8, 19.6, -5.5, 12.5) & ~ground)
zone('sw_zone', box(-18.3, -4.0, -12.2, -7.3))
zone('central_wing', box(-2.0, 3.0, -12.2, -7.3))
zone('notch_area', box(4.5, 19.0, -12.5, -7.3))
zone('cl50_north_strip', box(-18, 18, -18, -13.5) & ~ground)
zone('psyc_connector', box(-4.0, 4.0, 13.5, 20.0) & ~ground)

# max-Z raster, 0.5 m cells
x0, x1, y0, y1, cell = -32.0, 34.0, -24.0, 26.0, 0.5
nx, ny = int((x1 - x0) / cell), int((y1 - y0) / cell)
grid = np.full((ny, nx), np.nan)
m = box(x0, x1 - 1e-6, y0, y1 - 1e-6)
ix = ((X[m] - x0) / cell).astype(int)
iy = ((y1 - Y[m]) / cell).astype(int)
for i, j, z in zip(iy, ix, Z[m]):
    if np.isnan(grid[i, j]) or z > grid[i, j]:
        grid[i, j] = z
g0 = res['zones']['ground_class2_within_15m'].get('p50', float(np.nanmin(grid)))
res['ground_ref_m'] = g0
img = np.zeros((ny, nx, 3), np.uint8)
rel = grid - g0
norm = np.clip(np.nan_to_num(rel, nan=0.0) / 20.0, 0, 1)
nan = np.isnan(rel)
img[..., 0] = np.where(nan, 0, norm * 255).astype(np.uint8)
img[..., 1] = np.where(nan, 0, (1 - np.abs(norm - 0.5) * 2) * 255).astype(np.uint8)
img[..., 2] = np.where(nan, 40, (1 - norm) * 255).astype(np.uint8)
S = 8
im = Image.fromarray(img).resize((nx * S, ny * S), Image.NEAREST)
d = ImageDraw.Draw(im)
for k, f in rings.items():
    for r in f['local_rings']:
        pts = [((px - x0) / cell * S, (y1 - py) / cell * S) for px, py in r]
        d.line(pts + [pts[0]], fill=(255, 255, 255), width=2)
for gx in range(int(x0), int(x1) + 1, 5):
    d.text(((gx - x0) / cell * S + 2, 2), str(gx), fill=(255, 255, 0))
for gy in range(int(y0), int(y1) + 1, 5):
    d.text((2, (y1 - gy) / cell * S + 2), str(gy), fill=(255, 255, 0))
im.save(os.path.join(a.out, 'lidar_maxz_heightmap.png'))
prof = {}
for nm, (axis, val) in {'NS_at_x_-12': ('x', -12.0), 'NS_at_x_0': ('x', 0.0), 'NS_at_x_12': ('x', 12.0),
                        'EW_at_y_3': ('y', 3.0), 'EW_at_y_-9': ('y', -9.0)}.items():
    rows = []
    if axis == 'x':
        j = int((val - x0) / cell)
        for i in range(ny):
            v = grid[i, j - 1:j + 2]
            v = v[~np.isnan(v)]
            rows.append([round(y1 - (i + 0.5) * cell, 2), round(float(v.max() - g0), 2) if len(v) else None])
    else:
        i = int((y1 - val) / cell)
        for j in range(nx):
            v = grid[i - 1:i + 2, j]
            v = v[~np.isnan(v)]
            rows.append([round(x0 + (j + 0.5) * cell, 2), round(float(v.max() - g0), 2) if len(v) else None])
    prof[nm] = rows
res['profiles_rel_ground'] = prof
json.dump(res, open(os.path.join(a.out, 'lidar_zone_stats.json'), 'w'), indent=1)
print('ground ref (m NAVD88)', g0)
for nm, rows in prof.items():
    print(nm, ' '.join('%s:%s' % (r[0], r[1]) for r in rows[::2]))
