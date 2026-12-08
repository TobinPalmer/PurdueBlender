import numpy as np
d = np.load(r'..\refs\helper_geo\pao_lidar_cropped.npz')
x, y, z = d['x'], d['y'], d['z_m'] - 187.48
dx, dy = x - 14.0, y + 570.0
u = 0.99941 * dx - 0.03434 * dy
v = 0.03434 * dx + 0.99941 * dy
print('pts', len(x), 'cls', np.unique(d['cls']))
ub = np.arange(10.0, 22.01, 0.5)
for v0, v1 in [(24.5, 26.5), (28, 30), (32, 34), (36, 38), (39, 41)]:
    row = []
    for a in ub:
        m = (u >= a) & (u < a + 0.5) & (v >= v0) & (v < v1)
        row.append('%5.1f' % np.percentile(z[m], 90) if m.sum() >= 2 else '   . ')
    print('v %4.1f-%4.1f' % (v0, v1), ' '.join(row))
print('u bins    ', ' '.join('%5.1f' % a for a in ub))
