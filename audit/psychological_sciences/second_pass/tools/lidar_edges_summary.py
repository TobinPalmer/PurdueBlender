"""Summarise research/lidar_fine_edges.json (0.5 m strips, building-proxy returns) into edge segments,
and compare the 3-storey (>10.5 m) edges with the GIS ring to estimate the LiDAR-vs-ring offset.
Measurements only; writes research/lidar_edges_summary.json. Usage: python <this>
"""
import json
from pathlib import Path

import numpy as np

WC = Path(__file__).resolve().parents[4]
R = WC / "audit/psychological_sciences/second_pass/research"
E = json.loads((R / "lidar_fine_edges.json").read_text())


def segs(pts, rng=None, tol=0.75):
    if not pts:
        return []
    a = np.array(pts)
    if rng:
        a = a[(a[:, 0] >= rng[0]) & (a[:, 0] <= rng[1])]
    out, s0 = [], 0
    for k in range(1, len(a) + 1):
        if k == len(a) or abs(a[k, 1] - a[s0, 1]) > tol or abs(a[k, 0] - a[k - 1, 0]) > 0.6:
            seg = a[s0:k]
            out.append([round(float(seg[0, 0]), 2), round(float(seg[-1, 0]), 2), round(float(np.median(seg[:, 1])), 2),
                        round(float(seg[:, 1].min()), 2), round(float(seg[:, 1].max()), 2), int(len(seg))])
            s0 = k
    return out


res = {}
for k, v in E.items():
    if k.endswith("_by_x") or k.endswith("_by_y"):
        res[k] = segs(v)
        print(k)
        for s in res[k]:
            if s[5] >= 2:
                print("   %7.2f..%7.2f  med %7.2f  [%6.2f, %6.2f]  n=%d" % tuple(s))
# ring comparison for the 3-storey edges (expected ring values)
chk = {"F3_north_edge_y_by_x": ((-11, 31), 24.08), "F3_south_edge_y_by_x": ((0, 34), -3.29),
       "F3_east_edge_x_by_y": ((-3, 16), 35.37), "F3_west_edge_x_by_y": ((-3, 20), -12.96),
       "stem_east_edge_x_by_y": ((-15.5, -7), -3.90), "stem_west_edge_x_by_y": ((-24, -4), -13.0)}
off = {}
for k, (rng, ring) in chk.items():
    a = np.array(E.get(k) or [])
    if a.size == 0:
        continue
    a = a[(a[:, 0] >= rng[0]) & (a[:, 0] <= rng[1])]
    if len(a):
        off[k] = {"ring": ring, "lidar_median": round(float(np.median(a[:, 1])), 2),
                  "delta": round(float(np.median(a[:, 1]) - ring), 2), "n": int(len(a))}
print("OFFSETS", json.dumps(off, indent=0))
for k in E.get("boxes", {}):
    b = E["boxes"][k]
    print("BOX %-20s %s bld=%s" % (k, b["box"], b.get("bld")))
(R / "lidar_edges_summary.json").write_text(json.dumps({"segments": res, "ring_offsets": off}, indent=0), encoding="utf-8")
print("WROTE", R / "lidar_edges_summary.json")
