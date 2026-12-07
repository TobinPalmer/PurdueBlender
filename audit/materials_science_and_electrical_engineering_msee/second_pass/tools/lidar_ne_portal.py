"""r02: profile LiDAR points just outside the NE wall to test the 1987 design drawing's projecting
stepped entrance portal (pb315). Frame as lidar_entrance_grid.py: u = -X'' (toward NW), v = Y' (NE)."""
import numpy as np
d = np.load(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\materials_science_and_electrical_engineering_msee\lidar\msee_lidar_local.npz")
x, y, z, c = d['x'], d['y'], d['z'], d['cls']
U = np.array([-0.632097, 0.774889]); V = np.array([0.774889, 0.632097])
xs = x - 0.76; ys = y + 1.25
u = xs * U[0] + ys * U[1]; v = xs * V[0] + ys * V[1]
X = -u
print('classes present:', {int(k): int((c == k).sum()) for k in np.unique(c)})
g = (c == 2) & (v > 17.5) & (v < 24) & (np.abs(X) < 14)
print('NE ground near wall: n=%d z10/50/90=%s' % (g.sum(), np.round(np.percentile(z[g], [10, 50, 90]), 2) if g.sum() else None))


def grid(title, sel, stat, xs_, vs_, dx, dv):
    print(title)
    print('  X\'\'  ' + ' '.join('%6.1f' % a for a in xs_))
    for vv in vs_[::-1]:
        row = []
        for xx in xs_:
            m = sel & (np.abs(X - xx) < dx) & (np.abs(v - vv) < dv)
            row.append('%6.2f' % stat(z[m]) if m.sum() else '   -  ')
        print('v=%5.2f ' % vv + ' '.join(row))


xs_ = np.arange(-12, 12.1, 1.0)
vs_ = np.arange(16.0, 23.6, 0.5)
nong = c != 2
grid('NE side: max z of non-ground points (bin 1.0 x 0.5 m)', nong, np.max, xs_, vs_, 0.5, 0.25)
grid('NE side: count of non-ground points with 2.0<z<8.0', nong & (z > 2.0) & (z < 8.0), lambda a: float(len(a)), xs_, vs_, 0.5, 0.25)
b6 = c == 6
if b6.sum():
    grid('NE side: max z of class-6 (building) points', b6, np.max, xs_, vs_, 0.5, 0.25)
# SW comparison (known entrance zone with stair / piers)
vs2 = np.arange(-23.5, -15.9, 0.5)
grid('SW side: max z of non-ground points', nong, np.max, xs_, vs2, 0.5, 0.25)
# Wall-face detection: for each X'' column, the outermost v where non-ground points with 3<z<7 exist
print('NE outermost v (non-ground, 3<z<7) per X\'\' column, 0.5 m bins:')
out = []
for xx in np.arange(-12, 12.1, 0.5):
    m = nong & (np.abs(X - xx) < 0.25) & (z > 3) & (z < 7) & (v > 16.5) & (v < 25)
    out.append('%5.1f:%s' % (xx, ('%.2f' % np.percentile(v[m], 95)) if m.sum() >= 3 else '-'))
print('  ' + '  '.join(out))
print('NE z profile, points 17.5<v<20.5, |X\'\'|<9, non-ground, z histogram (0.5 m bins):')
m = nong & (v > 17.5) & (v < 20.5) & (np.abs(X) < 9)
h, e = np.histogram(z[m], bins=np.arange(0, 16.1, 0.5))
print('  ' + ' '.join('%g:%d' % (e[i], h[i]) for i in range(len(h)) if h[i]))
m2 = nong & (v > 17.5) & (v < 20.5) & (np.abs(X) > 12) & (np.abs(X) < 30)
h, e = np.histogram(z[m2], bins=np.arange(0, 16.1, 0.5))
print('  control |X\'\'| 12-30: ' + ' '.join('%g:%d' % (e[i], h[i]) for i in range(len(h)) if h[i]))
