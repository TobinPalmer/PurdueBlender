"""Find the MSEE->EE skybridge in the 2018 LiDAR clip, just beyond the SE end wall.
Building frame: u=(-0.632,0.775) (NW), v=(0.775,0.632) (NE); SE wall at u=-37.57.
Heights reported relative to the SW terrace datum 191.13 m NAVD88."""
import numpy as np, sys
C = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\materials_science_and_electrical_engineering_msee"
d = np.load(C + r"\lidar\msee_lidar_local.npz")
x = d["x"] - 0.76; y = d["y"] + 1.25; z = d["z"]; cls = d["cls"]
u = -0.632 * x + 0.775 * y
v = 0.775 * x + 0.632 * y
Z0 = 191.13
sel = (u < -37.8) & (u > -60) & (v > -25) & (v < 25)
print("points in box", sel.sum())
# grid 1 m: max height of non-ground points
for vv in range(24, -26, -2):
    row = []
    for uu in range(-38, -60, -1):
        m = sel & (u <= uu) & (u > uu - 1) & (v <= vv) & (v > vv - 2)
        if m.sum() == 0:
            row.append("  . ")
            continue
        hz = z[m].max() - Z0
        ng = (cls[m] != 2).sum()
        row.append("%4.1f" % hz if ng else "  g ")
    print("v=%+3d " % vv + " ".join(row))
print("u columns from -38 to -59 (1 m each, decreasing)")
# profile of a likely bridge strip: report points with height 3..13 m above datum, non-ground
m = sel & (cls != 2) & (z - Z0 > 2.5) & (z - Z0 < 14)
if m.sum():
    print("non-ground 2.5-14 m points:", m.sum())
    vs = v[m]; us = u[m]; zs = z[m] - Z0
    for lo in range(-24, 24, 2):
        mm = (vs >= lo) & (vs < lo + 2)
        if mm.sum():
            print("v[%+d,%+d): n=%d u %.1f..%.1f z p10 %.2f p50 %.2f p90 %.2f" % (lo, lo + 2, mm.sum(), us[mm].min(), us[mm].max(), np.percentile(zs[mm], 10), np.percentile(zs[mm], 50), np.percentile(zs[mm], 90)))
