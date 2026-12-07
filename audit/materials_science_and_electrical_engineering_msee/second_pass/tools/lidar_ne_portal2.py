"""r02: fine check of LiDAR returns just beyond the NE eave line (z is absolute elevation, ground ~191.0)."""
import numpy as np
d = np.load(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\materials_science_and_electrical_engineering_msee\lidar\msee_lidar_local.npz")
print('npz keys:', list(d.keys()))
x, y, z, c = d['x'], d['y'], d['z'], d['cls']
U = np.array([-0.632097, 0.774889]); V = np.array([0.774889, 0.632097])
xs = x - 0.76; ys = y + 1.25
u = xs * U[0] + ys * U[1]; v = xs * V[0] + ys * V[1]
X = -u
for side, sg in (('NE', 1), ('SW', -1)):
    print('==', side)
    m = (sg * v > 17.0) & (sg * v < 20.0) & (np.abs(X) < 36)
    # eave edge: outermost |v| of points above 204 per 2 m X'' bin
    edges = []
    for xx in np.arange(-34, 34.1, 2.0):
        mm = m & (np.abs(X - xx) < 1.0) & (z > 204)
        edges.append('%g:%.2f' % (xx, np.max(sg * v[mm])) if mm.sum() else '%g:-' % xx)
    print('eave outer edge |v| per X\'\':', ' '.join(edges))
    # all-class point density in the strip just beyond the eave
    mm = (sg * v > 18.3) & (sg * v < 19.3) & (np.abs(X) < 9)
    print('points in strip |v| 18.3-19.3, |X\'\'|<9: n=%d (area 18 m2) classes %s' % (mm.sum(), {int(k): int((c[mm] == k).sum()) for k in np.unique(c[mm])}))
    hi = (sg * v > 17.9) & (sg * v < 20.0) & (np.abs(X) < 12) & (z > 191.8) & (z < 204)
    idx = np.argsort(X[hi])
    print('elevated returns (191.8<z<204) with |v| 17.9-20, |X\'\'|<12: n=%d' % hi.sum())
    for i in idx[:60]:
        print('   X\'\'=%6.2f v=%6.2f z=%7.2f (h=%5.2f) cls=%d' % (X[hi][i], v[hi][i], z[hi][i], z[hi][i] - 191.05, c[hi][i]))
# NE ground profile perpendicular to the wall at the centre and at the ends
for xx in (-30, -15, -5.5, 0, 5.5, 15, 30):
    row = []
    for vv in np.arange(18.5, 30.1, 1.5):
        mm = (c == 2) & (np.abs(X - xx) < 1.5) & (np.abs(v - vv) < 0.75)
        row.append('%.2f' % np.median(z[mm]) if mm.sum() else '-')
    print('NE ground X\'\'=%g: v18.5..30 ' % xx + ' '.join(row))
