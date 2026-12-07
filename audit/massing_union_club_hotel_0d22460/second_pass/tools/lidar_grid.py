"""Print LiDAR (Indiana 2018 QL2, cached points in local metres) height grids for a region.

  python lidar_grid.py x0 x1 y0 y1 [cell] [stat]
  stat: max (default) | p90 | min ; heights are metres above local grade (h field).
Rows are printed north (top) to south; '.' = no return in the cell.
"""
import os
import sys

import numpy as np

CACHE = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_union_club_hotel_0d22460"
z = np.load(os.path.join(CACHE, "tmp", "lidar_points_local.npz"))
X, Y, H = z["x"], z["y"], z["h"]
x0, x1, y0, y1 = (float(v) for v in sys.argv[1:5])
cell = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
stat = sys.argv[6] if len(sys.argv) > 6 else "max"
xs = np.arange(x0, x1, cell)
ys = np.arange(y0, y1, cell)
print("x:   " + " ".join("%5.0f" % x if abs(x - round(x)) < 1e-6 else "%5.1f" % x for x in xs))
for y in ys[::-1]:
    row = []
    for x in xs:
        m = (X >= x) & (X < x + cell) & (Y >= y) & (Y < y + cell)
        if not m.any():
            row.append("    .")
            continue
        v = H[m]
        val = v.max() if stat == "max" else (np.percentile(v, 90) if stat == "p90" else v.min())
        row.append("%5.1f" % val)
    print("%5.1f" % y + " " + " ".join(row))
