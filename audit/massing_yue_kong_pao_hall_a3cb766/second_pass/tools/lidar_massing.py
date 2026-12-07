"""Massing map of the cropped 2018 QL2 LiDAR in the building's rotated grid (numpy + PIL).

python lidar_massing.py <pao_lidar_cropped.npz> <gis_raw.json> [theta_deg] [ox oy]

1. Fits the building grid angle from the long straight edges of the GIS FID72 ring.
2. Prints the simplified ring (local x,y and rotated u,v).
3. Prints a 1 m character map of max height above grade (ground 187.334 m NAVD88)
   in the rotated frame: u east-ish (columns), v north-ish (rows, top = north).
Legend: . <1  , 1-3  c 3-7  l 9.5-11.2  p 11.2-13.0  C 13.0-14.2  n 14.2-15.25  M 15.25-15.95
        P 15.95-17  R 17-20.5  A 20.5-21.2  a 21.2-22.8  F 22.8-24.1  f >=24.1  ? no points  - other
"""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_footprint import gis_ring

d = np.load(sys.argv[1])
x, y, z, c = d['x'], d['y'], d['z_m'], d['cls']
h = z - 187.334
ring = gis_ring(sys.argv[2])

# fit grid angle: length-weighted mean of edge angles mod 90 deg (edges > 3 m)
num = den = 0.0
for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 3:
        continue
    a = math.atan2(y1 - y0, x1 - x0) * 4  # mod 90 via 4x angle
    num += L * math.sin(a); den += L * math.cos(a)
fit = math.degrees(math.atan2(num, den) / 4)
th = float(sys.argv[3]) if len(sys.argv) > 3 else fit
ox, oy = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (14.0, -570.0)
print('fitted grid angle %.3f deg; using %.3f; origin (%.2f, %.2f)' % (fit, th, ox, oy))
t = math.radians(th)
eu = (math.cos(t), math.sin(t)); ev = (-math.sin(t), math.cos(t))
def to_uv(px, py):
    return ((px - ox) * eu[0] + (py - oy) * eu[1], (px - ox) * ev[0] + (py - oy) * ev[1])

# simplified ring (Douglas-Peucker 0.12 m)
def dp(pts, tol):
    if len(pts) < 3:
        return pts
    (ax, ay), (bx, by) = pts[0], pts[-1]
    L = math.hypot(bx - ax, by - ay) or 1e-9
    dm, im = -1, 0
    for i, (px, py) in enumerate(pts[1:-1], 1):
        dd = abs((bx - ax) * (ay - py) - (ax - px) * (by - ay)) / L
        if dd > dm:
            dm, im = dd, i
    if dm > tol:
        return dp(pts[:im + 1], tol)[:-1] + dp(pts[im:], tol)
    return [pts[0], pts[-1]]
k0 = min(range(len(ring)), key=lambda i: ring[i][0] + ring[i][1])
rr = ring[k0:] + ring[:k0]
k1 = max(range(len(rr)), key=lambda i: math.dist(rr[0], rr[i]))  # split closed ring at farthest vertex
simp = dp(rr[:k1 + 1], 0.12)[:-1] + dp(rr[k1:] + [rr[0]], 0.12)[:-1]
print('ring: %d vertices -> %d simplified' % (len(ring), len(simp)))
for i, (px, py) in enumerate(simp):
    u, v = to_uv(px, py)
    print('%3d  x %7.2f y %8.2f   u %6.2f v %6.2f' % (i, px, py, u, v))

# character map
U, V = to_uv(x, y)
u0, u1, v0, v1 = -3, 99, -4, 66
nu, nv = u1 - u0, v1 - v0
iu = np.floor(U - u0).astype(int); iv = np.floor(V - v0).astype(int)
ok = (iu >= 0) & (iu < nu) & (iv >= 0) & (iv < nv)
mx = np.full((nv, nu), np.nan)
o = np.argsort(h[ok])
mx[iv[ok][o], iu[ok][o]] = h[ok][o]
bins = [(-9, 1, '.'), (1, 3, ','), (3, 7, 'c'), (9.5, 11.2, 'l'), (11.2, 13.0, 'p'), (13.0, 14.2, 'C'),
        (14.2, 15.25, 'n'), (15.25, 15.95, 'M'), (15.95, 17, 'P'), (17, 20.5, 'R'), (20.5, 21.2, 'A'),
        (21.2, 22.8, 'a'), (22.8, 24.1, 'F'), (24.1, 99, 'f')]
def ch(vv):
    if np.isnan(vv):
        return '?'
    for a, b, s in bins:
        if a <= vv < b:
            return s
    return '-'
hdr = ''.join(str((u0 + i) // 10 % 10) if (u0 + i) % 10 == 0 else ' ' for i in range(nu))
print('\nu ->   ' + hdr)
for j in range(nv - 1, -1, -1):
    print('v%4d  ' % (v0 + j) + ''.join(ch(mx[j, i]) for i in range(nu)))
print('u ->   ' + hdr)

# transition profiles in the rotated frame (0.25 m steps, 0.5 m square window, max h;
# a class must persist 2 steps before it is reported)
def trans(fixed_axis, fval, lo, hi):
    steps = []  # (class, position) for steps that have points
    for s in np.arange(lo, hi + 1e-6, 0.25):
        if fixed_axis == 'u':
            m = (np.abs(U - fval) < 0.35) & (np.abs(V - s) < 0.25)
        else:
            m = (np.abs(V - fval) < 0.35) & (np.abs(U - s) < 0.25)
        if m.any():
            steps.append((ch(h[m].max()), s))
    runs = []  # [class, start, n]
    for k, s in steps:
        if runs and runs[-1][0] == k:
            runs[-1][2] += 1
        else:
            runs.append([k, s, 1])
    runs = [r for r in runs if r[2] >= 2]  # drop single-step blips
    merged = []
    for r in runs:
        if merged and merged[-1][0] == r[0]:
            continue
        merged.append(r)
    return ' '.join('%s@%.2f' % (r[0], r[1]) for r in merged)
if '--trans' in sys.argv:
    print('\nN-S transitions (u fixed), v from -3 to 66:')
    for uf in (-1, 1, 4, 10, 15, 20, 25, 30, 35, 45, 52, 58, 62, 66, 71, 76, 82, 86, 89, 92, 94):
        print('u=%5.1f  %s' % (uf, trans('u', uf, -3, 66)))
    print('\nE-W transitions (v fixed), u from -3 to 99:')
    for vf in (2, 4, 6, 9, 12, 16, 20, 23, 26, 28, 33, 38, 39.5, 41, 45, 50, 53, 56, 58.5, 60.5, 62, 64):
        print('v=%5.1f  %s' % (vf, trans('v', vf, -3, 99)))
