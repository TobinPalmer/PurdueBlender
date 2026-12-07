"""Peirce Hall second pass: LiDAR profile/heightmap checks for the r01 massing (plain Python).

Usage: python lidar_profiles.py <WC> <out_dir>
Reads research/second_pass/buildings/peirce_hall/data/lidar/in2018_29951885_12.peirce_hall_clip.laz
(public IndianaMap 2018 QL2 COPC clip), converts to the Peirce local frame (m, ground ref 189.87 m NAVD88)
and prints run-length profiles (p90 height per 0.5 m bin) plus writes a labelled south-zone heightmap.
"""
import json
import math
import os
import sys

import laspy
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer

WC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
LAZ = os.path.join(WC, r'research\second_pass\buildings\peirce_hall\data\lidar\in2018_29951885_12.peirce_hall_clip.laz')
ORIGIN = (-115.170644, -85.321301)
KX, KY = 111412.84 * math.cos(math.radians(40.4274)), 111040.0
FT = 0.3048006096
G = 189.87
las = laspy.read(LAZ)
tr = Transformer.from_crs('EPSG:2968', 'EPSG:4326', always_xy=True)
lon, lat = tr.transform(np.asarray(las.x), np.asarray(las.y))
X = (lon + 86.9137) * KX - ORIGIN[0]
Y = (lat - 40.4274) * KY - ORIGIN[1]
Z = np.asarray(las.z) * FT - G
C = np.asarray(las.classification)
k = (C != 7) & (C != 18)
X, Y, Z, C = X[k], Y[k], Z[k], C[k]
res = {'n_points': int(len(X)), 'profiles': {}}


def runs(vals, pos, tol=0.4):
    out, cur = [], None
    for p, v in zip(pos, vals):
        if v is None:
            continue
        if cur and abs(v - cur['m']) <= tol:
            cur['vals'].append(v)
            cur['b'] = p
            cur['m'] = float(np.median(cur['vals']))
        else:
            if cur:
                out.append(cur)
            cur = {'a': p, 'b': p, 'vals': [v], 'm': v}
    if cur:
        out.append(cur)
    return [(round(r['a'], 2), round(r['b'], 2), round(r['m'], 2), len(r['vals'])) for r in out]


def prof(name, axis, fixed, half, lo, hi, step=0.5, q=90):
    if axis == 'x':
        band, V = np.abs(Y - fixed) <= half, X
    else:
        band, V = np.abs(X - fixed) <= half, Y
    pos = list(np.round(np.arange(lo, hi + 1e-6, step), 3))
    vals = []
    for v in pos:
        m = band & (np.abs(V - v) <= step / 2)
        vals.append(float(np.percentile(Z[m], q)) if m.sum() else None)
    rr = runs(vals, pos)
    res['profiles'][name] = {'axis': axis, 'fixed': fixed, 'half': half, 'step': step,
                             'bins': [[p, None if v is None else round(v, 2)] for p, v in zip(pos, vals)], 'runs': rr}
    print(name + ': ' + ' | '.join('[%g..%g] %.2f (%d)' % r for r in rr))


P = [
    ('x_at_y-7.6', 'x', -7.6, 0.2, -23, 23, 0.5), ('x_at_y-8.3', 'x', -8.3, 0.25, -23, 23, 0.5),
    ('x_at_y-9.5', 'x', -9.5, 0.3, -23, 23, 0.5), ('x_at_y-11.0', 'x', -11.0, 0.3, -23, 23, 0.5),
    ('x_at_y-12.3', 'x', -12.3, 0.2, -23, 23, 0.5),
    ('y_at_x-17', 'y', -17.0, 0.4, -15, 16, 0.25), ('y_at_x-8', 'y', -8.0, 0.4, -15, -4, 0.25),
    ('y_at_x-5', 'y', -5.0, 0.4, -15, -4, 0.25), ('y_at_x-1', 'y', -1.0, 0.4, -15, -4, 0.25),
    ('y_at_x2.5', 'y', 2.5, 0.4, -15, -4, 0.25), ('y_at_x10', 'y', 10.0, 0.4, -15, -4, 0.25),
    ('y_at_x16', 'y', 16.0, 0.4, -15, -4, 0.25),
    ('y_at_x22.25', 'y', 22.25, 0.6, -16, 16, 0.5), ('y_at_x20.6', 'y', 20.6, 0.3, -16, 16, 0.5),
    ('x_at_y3', 'x', 3.0, 0.5, -27, 28, 0.5), ('x_at_y9', 'x', 9.0, 0.5, -27, 28, 0.5),
    ('y_at_x-20.8', 'y', -20.8, 0.4, -16, 16, 0.5), ('x_at_y13.6', 'x', 13.6, 0.4, -24, 24, 0.5),
    ('x_at_y-6.0', 'x', -6.0, 0.25, -23, 23, 0.5),
]
for p in P:
    prof(*p)

# labelled heightmap of the south zone, 0.25 m cells, max z
x0, x1, y0, y1, cs = -23.0, 23.0, -16.0, -3.0, 0.25
nx, ny = int((x1 - x0) / cs), int((y1 - y0) / cs)
H = np.full((ny, nx), np.nan)
m = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
ix = ((X[m] - x0) / cs).astype(int)
iy = ((y1 - Y[m]) / cs).astype(int)
for a, b, z in zip(iy, ix, Z[m]):
    if np.isnan(H[a, b]) or z > H[a, b]:
        H[a, b] = z
S = 8
img = Image.new('RGB', (nx * S, ny * S + 30), (0, 0, 0))
px = img.load()
def col(z):
    if np.isnan(z):
        return (0, 0, 0)
    if z < 0.5:
        return (30, 30, 120)
    if z < 2.0:
        return (40, 140, 200)
    if z < 4.0:
        return (230, 160, 40)
    if z < 9.0:
        return (200, 60, 200)
    if z < 11.1:
        return (90, 200, 90)
    if z < 11.6:
        return (240, 240, 240)
    return (255, 60, 60)
for a in range(ny):
    for b in range(nx):
        c = col(H[a, b])
        for u in range(S):
            for v in range(S):
                px[b * S + u, a * S + v] = c
d = ImageDraw.Draw(img)
try:
    f = ImageFont.truetype('arial.ttf', 14)
except Exception:
    f = ImageFont.load_default()
for xv in range(-22, 23, 2):
    u = int((xv - x0) / cs * S)
    d.line([(u, 0), (u, ny * S)], fill=(120, 120, 120) if xv % 10 else (255, 255, 0))
    d.text((u + 2, ny * S + 2), str(xv), fill=(255, 255, 0), font=f)
for yv in range(-16, -2, 1):
    v = int((y1 - yv) / cs * S)
    d.line([(0, v), (nx * S, v)], fill=(120, 120, 120) if yv % 5 else (255, 255, 0))
    d.text((2, v + 1), str(yv), fill=(255, 255, 0), font=f)
ring = [(-19.649, 12.748), (19.649, 12.673), (19.612, -6.53), (3.747, -6.499), (3.735, -12.748),
        (-18.802, -12.705), (-18.8, -11.976), (-19.644, -11.969), (-19.649, 12.748)]
d.line([(int((x - x0) / cs * S), int((y1 - y) / cs * S)) for x, y in ring], fill=(255, 0, 0), width=2)
d.text((nx * S - 520, ny * S + 14), 'navy<0.5 cyan<2 orange<4 magenta<9 green<11.1 white<11.6 red>11.6 (m)', fill=(255, 255, 255), font=f)
img = img.resize((img.size[0] * 3 // 4, img.size[1] * 3 // 4), Image.NEAREST)
img.save(os.path.join(OUT, 'lidar_south_zone_heightmap.png'))
json.dump(res, open(os.path.join(OUT, 'lidar_profiles.json'), 'w'), indent=0)
print('wrote', os.path.join(OUT, 'lidar_south_zone_heightmap.png'), img.size)
