"""LiDAR checks for review_r01 findings (dormer / gable-bay positions on the mansard slopes,
tower parapet form, N_proj roof form). Plain Python; reads the cached point cloud.

For each mansard slope the expected roof height is z(d) = z_eave + (z_top - z_eave) * d / run,
where d is the horizontal distance inward from the eave line (clamped to the run). Points in the
slope band are reduced to residuals r = h - z(d); a 0.5 m profile along the slope shows the
dormers and gable bays (residual > ~0.5 m) with their extent in y.
LiDAR x is shifted by -0.6 m to match the GIS ring (lidar_roof_heights.json).
"""
import numpy as np

NPZ = (r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache"
       r"\massing_union_club_hotel_0d22460\tmp\lidar_points_local.npz")
d = np.load(NPZ)
X = d['x'] - 0.6
Y = d['y']
H = d['hg']

# name, eave x, inward sign (+1 = roof rises toward +x), z_eave, z_top, run, y0, y1
SLOPES = [
    ("S_body east", 21.35, -1, 10.2, 12.4, 2.15, 8.8, 40.8),
    ("S_body west", 5.22, +1, 10.2, 12.4, 2.15, 8.8, 41.5),
    ("Middle east", 30.62, -1, 10.4, 12.8, 2.15, 47.4, 76.9),
    ("Middle west", 14.16, +1, 10.4, 12.8, 2.15, 41.0, 76.9),
]


def slope_profile(name, xe, sgn, ze, zt, run, y0, y1, step=0.5):
    dist = (X - xe) * sgn                      # inward distance from the eave line
    m = (dist > -0.4) & (dist < run + 0.2) & (Y >= y0) & (Y < y1)
    dd = np.clip(dist[m], 0, run)
    r = H[m] - (ze + (zt - ze) * dd / run)
    yy, xx = Y[m], X[m]
    print("\n== %s (eave x %.2f, %d pts): y-bin  n  max_res  p90_res  x-range(res>0.5)" % (name, xe, m.sum()))
    for b in np.arange(y0, y1, step):
        k = (yy >= b) & (yy < b + step)
        if not k.any():
            print("  %5.1f   0" % b)
            continue
        hi = k & (r > 0.5)
        xr = ("%.1f..%.1f" % (xx[hi].min(), xx[hi].max())) if hi.any() else ""
        bar = "#" * int(max(0, min(30, np.percentile(r[k], 90) * 10)))
        print("  %5.1f %3d  %5.2f  %5.2f  %-11s %s" % (b, k.sum(), r[k].max(), np.percentile(r[k], 90), xr, bar))


def tower_perimeter():
    # tower outline (research-local): x 24.5..30.67, y 40.85..47.3; parapet band 0.5 m inside
    print("\n== Tower parapet: points within 0.6 m inside the outline, h > 13.0 (s = perimeter metres)")
    x0, x1, y0, y1 = 24.5, 30.67, 40.85, 47.3
    m = (X > x0 - 0.2) & (X < x1 + 0.2) & (Y > y0 - 0.2) & (Y < y1 + 0.2) & (H > 13.0)
    xs, ys, hs = X[m], Y[m], H[m]
    inner = (xs > x0 + 0.6) & (xs < x1 - 0.6) & (ys > y0 + 0.6) & (ys < y1 - 0.6)
    print("  interior (deck) points: n %d, median %.2f" % (inner.sum(), np.median(hs[inner]) if inner.any() else -1))
    e = ~inner
    xs, ys, hs = xs[e], ys[e], hs[e]
    # perimeter coordinate: S (W->E), E (S->N), N (E->W), W (N->S)
    side = np.argmin(np.stack([np.abs(ys - y0), np.abs(xs - x1), np.abs(ys - y1), np.abs(xs - x0)]), axis=0)
    names = "SENW"
    for s in range(4):
        k = side == s
        coord = [xs, ys, xs, ys][s][k]
        h = hs[k]
        o = np.argsort(coord)
        print("  %s face: n %d" % (names[s], k.sum()))
        for b in np.arange(coord.min() if k.any() else 0, (coord.max() if k.any() else 0) + 0.01, 0.5):
            q = (coord >= b) & (coord < b + 0.5)
            if q.any():
                print("    %5.1f  n %2d  max %5.2f  med %5.2f" % (b, q.sum(), h[q].max(), np.median(h[q])))


def grid(name, x0, x1, y0, y1, cell=0.5):
    print("\n== %s grid (p90 h, cell %.2f)" % (name, cell))
    xs = np.arange(x0, x1, cell)
    print("y\\x  " + " ".join("%5.1f" % v for v in xs))
    for yy in np.arange(y1 - cell, y0 - 1e-9, -cell):
        row = []
        for xx in xs:
            m = (X >= xx) & (X < xx + cell) & (Y >= yy) & (Y < yy + cell)
            row.append("%5.1f" % np.percentile(H[m], 90) if m.sum() else "    .")
        print("%5.1f " % yy + " ".join(row))


if __name__ == "__main__":
    for s in SLOPES:
        slope_profile(*s)
    tower_perimeter()
    grid("N_proj + NE corner", 29.5, 35.5, 104.0, 120.0)
    grid("Stepped section north of the tower (x 24-31, y 47-50)", 23.0, 31.5, 46.0, 51.0, cell=0.5)
