"""Find raised rooftop objects (penthouses, equipment) on the MSEE flat deck from the hmax raster."""
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np

a = Path(sys.argv[1])
H = np.load(a / "hmax_building_frame.npy")
res = json.load(open(a / "lidar_analysis.json"))
cell = 0.5
U0, V0 = -48.0, -30.0
nv, nu = H.shape
uc = U0 + (np.arange(nu) + 0.5) * cell
vc = V0 + (np.arange(nv) + 0.5) * cell
UU, VV = np.meshgrid(uc, vc)
deck = (np.abs(VV) < 10.2) & (UU > -32.0) & (UU < 28.8)
out = {}
for thr_name, thr in {"penthouse_gt_18.5": 18.5, "equipment_gt_16.35": 16.35}.items():
    m = deck & (H > thr)
    lab = np.zeros(H.shape, int)
    comps = []
    k = 0
    for i in range(nv):
        for j in range(nu):
            if m[i, j] and lab[i, j] == 0:
                k += 1
                q = deque([(i, j)])
                lab[i, j] = k
                cells = []
                while q:
                    a1, b1 = q.popleft()
                    cells.append((a1, b1))
                    for da in (-1, 0, 1):
                        for db in (-1, 0, 1):
                            x2, y2 = a1 + da, b1 + db
                            if 0 <= x2 < nv and 0 <= y2 < nu and m[x2, y2] and lab[x2, y2] == 0:
                                lab[x2, y2] = k
                                q.append((x2, y2))
                if len(cells) < 2:
                    continue
                ii = np.array([c[0] for c in cells])
                jj = np.array([c[1] for c in cells])
                hs = H[ii, jj]
                comps.append({
                    "cells": len(cells), "area_m2": len(cells) * cell * cell,
                    "u_min": float(uc[jj].min() - cell / 2), "u_max": float(uc[jj].max() + cell / 2),
                    "v_min": float(vc[ii].min() - cell / 2), "v_max": float(vc[ii].max() + cell / 2),
                    "h_p50": float(np.median(hs)), "h_max": float(hs.max()),
                })
    comps.sort(key=lambda c: -c["cells"])
    out[thr_name] = comps[:25]
# deck level statistics
dk = deck & (H < 16.3) & (H > 15.5)
out["deck_level_p10_p50_p90"] = [float(np.nanpercentile(H[dk], p)) for p in (10, 50, 90)]
# convert key boxes to local x,y corners
c0 = np.array(res["frame_origin_local"])
ua = np.array(res["u_axis_local"])
va = np.array(res["v_axis_local"])
for comp in out["penthouse_gt_18.5"][:4]:
    corners = []
    for uu, vv in ((comp["u_min"], comp["v_min"]), (comp["u_max"], comp["v_min"]), (comp["u_max"], comp["v_max"]), (comp["u_min"], comp["v_max"])):
        p = c0 + uu * ua + vv * va
        corners.append([round(float(p[0]), 2), round(float(p[1]), 2)])
    comp["local_xy_corners"] = corners
json.dump(out, open(a / "rooftop_objects.json", "w"), indent=1)
print(json.dumps(out["penthouse_gt_18.5"][:4], indent=0))
print("equipment:")
for c in out["equipment_gt_16.35"][:20]:
    print(c["cells"], round(c["u_min"], 1), round(c["u_max"], 1), round(c["v_min"], 1), round(c["v_max"], 1), round(c["h_p50"], 2), round(c["h_max"], 2))
print("deck", out["deck_level_p10_p50_p90"])
