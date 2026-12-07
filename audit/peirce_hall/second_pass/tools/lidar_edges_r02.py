"""r02 evidence: LiDAR parapet/coping heights along every outer edge + a grid around the small roof item near (5, -1).
Read-only on the repo; writes only into cache/peirce_hall/r02_evidence/lidar_edges_r02.json.
Heights are above the median ground of a ring 0..15 m outside the building (as aerial_lidar_r02.py) and above the
local ground (ground-class points 1..6 m outside each edge).
python lidar_edges_r02.py
"""
import json
import math
import os

import numpy as np
import laspy
from pyproj import Transformer

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
C = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\peirce_hall\r02_evidence"
os.makedirs(C, exist_ok=True)
OX, OY = -115.170644, -85.321301
KX, KY = 111412.84 * math.cos(math.radians(40.4274)), 111040.0
FT = 0.304800609601219
LAZ = os.path.join(WC, "research", "second_pass", "buildings", "peirce_hall", "data", "lidar",
                   "in2018_29951885_12.peirce_hall_clip.laz")
las = laspy.read(LAZ)
lon, lat = Transformer.from_crs("EPSG:2968", "EPSG:4326", always_xy=True).transform(np.asarray(las.x), np.asarray(las.y))
X = (lon + 86.9137) * KX - OX
Y = (lat - 40.4274) * KY - OY
Z = np.asarray(las.z) * FT
CL = np.asarray(las.classification)
g = (CL == 2) & (np.abs(X) < 35) & (np.abs(Y) < 30) & ~((np.abs(X) < 20) & (np.abs(Y) < 13))
G0 = float(np.median(Z[g]))
H = Z - G0
GR = CL == 2

# edge: (axis, c, outward n, a0, a1); strip = 0.65 m inward from the outer face (+0.08 outside)
EDGES = {
    "N": ("x", 12.71, +1, -19.65, 19.63), "E": ("y", 19.63, +1, -6.50, 12.71),
    "NotchN": ("x", -6.50, -1, 3.74, 19.63), "WingE": ("y", 3.74, +1, -12.71, -6.50),
    "WingS": ("x", -12.71, -1, -3.50, 3.74), "WingW": ("y", -3.50, -1, -12.71, -9.00),
    "ProjS": ("x", -9.00, -1, -10.00, -3.50), "ProjW": ("y", -10.00, -1, -9.00, -7.00),
    "MainS": ("x", -7.00, -1, -19.65, -10.00), "W": ("y", -19.65, -1, -7.00, 12.71),
}
OUT = {"ground_ref": round(G0, 3), "edges": {}}
for k, (ax, c, n, a0, a1) in EDGES.items():
    A = X if ax == "x" else Y          # along
    D = (Y if ax == "x" else X) - c    # signed offset from the outer face
    inward = -n * D                    # >0 inside
    strip = (A > a0 + 0.3) & (A < a1 - 0.3) & (inward > -0.08) & (inward < 0.65)
    inner = (A > a0 + 0.3) & (A < a1 - 0.3) & (inward > 1.0) & (inward < 2.5)
    outg = GR & (A > a0) & (A < a1) & (inward < -1.0) & (inward > -6.0)
    lg = float(np.median(H[outg])) if outg.sum() > 5 else None
    steps = []
    for s in np.arange(a0 + 0.5, a1 - 0.49, 1.0):
        m = strip & (np.abs(A - s) <= 0.5)
        steps.append(round(float(H[m].max()), 2) if m.sum() else None)
    vals = [v for v in steps if v is not None]
    e = {"local_ground": None if lg is None else round(lg, 2),
         "strip_n": int(strip.sum()),
         "strip_p50": round(float(np.median(H[strip])), 2) if strip.sum() else None,
         "strip_p90": round(float(np.percentile(H[strip], 90)), 2) if strip.sum() else None,
         "step_max_median": round(float(np.median(vals)), 2) if vals else None,
         "inner_p50": round(float(np.median(H[inner])), 2) if inner.sum() else None,
         "steps_1m_from_a0": steps}
    OUT["edges"][k] = e
    print("%-6s ground %5s strip p50 %5s p90 %5s stepmax-med %5s inner p50 %5s | %s" % (
        k, e["local_ground"], e["strip_p50"], e["strip_p90"], e["step_max_median"], e["inner_p50"],
        " ".join("--" if v is None else "%.2f" % v for v in steps)))

# grid around the small item near (5, -1): max per 0.5 m cell, decimetres above 10.81
x0, x1, y0, y1, cell = 2.0, 8.0, -4.0, 2.0, 0.5
nx, ny = int((x1 - x0) / cell), int((y1 - y0) / cell)
G = np.full((ny, nx), np.nan)
m = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
for i, j, z in zip(((Y[m] - y0) / cell).astype(int), ((X[m] - x0) / cell).astype(int), H[m]):
    if np.isnan(G[i, j]) or z > G[i, j]:
        G[i, j] = z
print("== grid x %.1f..%.1f (0.5 m), dm above 10.81" % (x0, x1))
rows = []
for i in range(ny - 1, -1, -1):
    r = "".join("  " if np.isnan(v) else (" ." if (v - 10.81) < 0.2 else "%2d" % min(99, int(round((v - 10.81) * 10))))
                for v in G[i])
    rows.append("y%6.2f %s" % (y0 + (i + 0.5) * cell, r))
    print(rows[-1])
OUT["grid_5_m1"] = rows
with open(os.path.join(C, "lidar_edges_r02.json"), "w") as f:
    json.dump(OUT, f, indent=1)
print("wrote", os.path.join(C, "lidar_edges_r02.json"))
