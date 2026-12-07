"""Print a LiDAR height grid (p90 of first-return heights above grade, metres) for a
ring-corrected window of the research-local frame. Usage:
  python lidar_probe.py x0 x1 y0 y1 [cell]
LiDAR x is shifted by -0.6 m to match the GIS ring (see lidar_roof_heights.json)."""
import sys
import numpy as np

NPZ = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_union_club_hotel_0d22460\tmp\lidar_points_local.npz"
d = np.load(NPZ)
x = d['x'] - 0.6
y = d['y']
h = d['hg']
x0, x1, y0, y1 = map(float, sys.argv[1:5])
cell = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
xs = np.arange(x0, x1, cell)
ys = np.arange(y1 - cell, y0 - 1e-9, -cell)
print('y\\x  ' + ' '.join(f'{v:5.1f}' for v in xs))
for yy in ys:
    row = []
    for xx in xs:
        m = (x >= xx) & (x < xx + cell) & (y >= yy) & (y < yy + cell)
        row.append(f'{np.percentile(h[m], 90):5.1f}' if m.sum() else '    .')
    print(f'{yy:5.1f} ' + ' '.join(row))
