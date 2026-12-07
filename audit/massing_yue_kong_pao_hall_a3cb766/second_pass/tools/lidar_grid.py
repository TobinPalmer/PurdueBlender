"""lidar_grid.py <npz> u0 u1 v0 v1 [step]
Print a (u,v) grid of max first-return heights above grade (187.334 m NAVD88) in step-m cells.
Frame: local = O + u e_u + v e_v, O=(14,-570), t=-1.968 deg (modeler_measurements.md section 1)."""
import sys, math
import numpy as np
d = np.load(sys.argv[1])
x, y, z = d['x'], d['y'], d['z_m']
u0, u1, v0, v1 = [float(a) for a in sys.argv[2:6]]
step = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
t = math.radians(-1.968)
dx, dy = x - 14.0, y + 570.0
u = dx * math.cos(t) + dy * math.sin(t)
v = -dx * math.sin(t) + dy * math.cos(t)
h = z - 187.334
nu = int(round((u1 - u0) / step)); nv = int(round((v1 - v0) / step))
iu = np.floor((u - u0) / step).astype(int); iv = np.floor((v - v0) / step).astype(int)
m = (iu >= 0) & (iu < nu) & (iv >= 0) & (iv < nv)
grid = np.full((nv, nu), np.nan)
for a, b, c in zip(iv[m], iu[m], h[m]):
    if np.isnan(grid[a, b]) or c > grid[a, b]:
        grid[a, b] = c
print('u cols from %.1f step %.1f; rows v from top (high v) down' % (u0, step))
print('      ' + ''.join('%5.0f' % (u0 + (k + .5) * step) for k in range(nu)))
for a in range(nv - 1, -1, -1):
    row = ''.join('   . ' if np.isnan(g) else '%5.1f' % g for g in grid[a])
    print('%5.1f ' % (v0 + (a + .5) * step) + row)
