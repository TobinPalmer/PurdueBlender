"""r02 evidence: LiDAR cross-section profiles across the outer walls (registration + coping check).
For each edge, points within the along-range are binned by signed inward distance from the modelled outer face
(0.2 m bins, -1.6..+2.4 m); per bin: point count, p75 and max height above the ground ref.
Read-only on the repo; writes cache/peirce_hall/r02_evidence/lidar_profiles_r02.json.
"""
import json
import math
import os

import numpy as np
import laspy
from pyproj import Transformer

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
C = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\peirce_hall\r02_evidence"
OX, OY = -115.170644, -85.321301
KX, KY = 111412.84 * math.cos(math.radians(40.4274)), 111040.0
FT = 0.304800609601219
las = laspy.read(os.path.join(WC, "research", "second_pass", "buildings", "peirce_hall", "data", "lidar",
                              "in2018_29951885_12.peirce_hall_clip.laz"))
lon, lat = Transformer.from_crs("EPSG:2968", "EPSG:4326", always_xy=True).transform(np.asarray(las.x), np.asarray(las.y))
X = (lon + 86.9137) * KX - OX
Y = (lat - 40.4274) * KY - OY
Z = np.asarray(las.z) * FT
CL = np.asarray(las.classification)
g = (CL == 2) & (np.abs(X) < 35) & (np.abs(Y) < 30) & ~((np.abs(X) < 20) & (np.abs(Y) < 13))
H = Z - float(np.median(Z[g]))

# (axis, c, outward n, along range used)
EDGES = {
    "W_mid": ("y", -19.65, -1, (-5.0, 11.0)), "E_mid": ("y", 19.63, +1, (-5.0, 11.0)),
    "N_west": ("x", 12.71, +1, (-18.5, -6.0)), "N_east": ("x", 12.71, +1, (7.0, 18.5)),
    "NotchN": ("x", -6.50, -1, (5.0, 18.5)), "WingE": ("y", 3.74, +1, (-12.0, -7.0)),
    "WingW": ("y", -3.50, -1, (-12.2, -9.6)), "MainS": ("x", -7.00, -1, (-18.5, -10.8)),
    "ProjS": ("x", -9.00, -1, (-9.4, -4.2)), "ProjW": ("y", -10.00, -1, (-8.7, -7.3)),
    "WingS": ("x", -12.71, -1, (-3.0, 3.2)),
}
bins = np.round(np.arange(-1.6, 2.41, 0.2), 2)
OUT = {}
for k, (ax, c, n, (a0, a1)) in EDGES.items():
    A = X if ax == "x" else Y
    inward = -n * ((Y if ax == "x" else X) - c)
    sel = (A > a0) & (A < a1) & (inward > -1.6) & (inward < 2.4)
    idx = np.floor((inward[sel] + 1.6) / 0.2).astype(int)
    hs = H[sel]
    rows = []
    for b in range(len(bins) - 1):
        v = hs[idx == b]
        rows.append([float(bins[b]), int(v.size), round(float(np.percentile(v, 75)), 2) if v.size else None,
                     round(float(v.max()), 2) if v.size else None])
    OUT[k] = rows
    print("== %s (inward d from the modelled face; n / p75 / max)" % k)
    print("  " + " ".join("%5.1f" % r[0] for r in rows))
    print("  " + " ".join("%5d" % r[1] for r in rows))
    print("  " + " ".join("  -  " if r[2] is None else "%5.2f" % r[2] for r in rows))
    print("  " + " ".join("  -  " if r[3] is None else "%5.2f" % r[3] for r in rows))
with open(os.path.join(C, "lidar_profiles_r02.json"), "w") as f:
    json.dump(OUT, f, indent=1)
print("wrote", os.path.join(C, "lidar_profiles_r02.json"))
