import numpy as np, math
d = np.load(r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_yue_kong_pao_hall_a3cb766\refs\helper_geo\pao_lidar_cropped.npz')
x, y, z = d['x'], d['y'], d['z_m'] - 187.48
t = math.radians(-1.968); c, s = math.cos(t), math.sin(t)
dx, dy = x - 14.0, y + 570.0
u = c*dx + s*dy; v = -s*dx + c*dy
for u0 in [-0.5, 1.0, 2.5, 3.5, 6, 10, 14, 17, 20, 25, 30]:
    row = []
    for v0 in np.arange(22.0, 46.0, 1.0):
        m = (abs(u - u0) < 0.5) & (v >= v0) & (v < v0 + 1)
        row.append('%5.1f' % z[m].max() if m.any() else '  -  ')
    print('u%5.1f' % u0, ' '.join(row))
print('v     ', ' '.join('%5.0f' % v0 for v0 in np.arange(22.0, 46.0, 1.0)))
