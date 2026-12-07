"""Registered MSEE roof specification from the 2018 Indiana LiDAR clip.

Applies the measured LiDAR->GIS registration shift (x-0.76, y+1.25, local metres),
then works in the GIS building frame: u=(-0.632,0.775) toward the NW end (Physics side),
v=(0.775,0.632) toward the NE face (Northwestern Ave). Heights are relative to the SW
terrace / first-floor datum 191.13 m NAVD88. Writes roof_spec.json.

usage: python lidar_roof_spec.py <msee_lidar_local.npz> <out roof_spec.json>
"""
import json
import sys
from collections import deque

import numpy as np

src, out_path = sys.argv[1], sys.argv[2]
d = np.load(src)
x = d["x"] - 0.76
y = d["y"] + 1.25
z = d["z"]
cls = d["cls"]
U = np.array([-0.632097234588726, 0.7748890798206445])
V = np.array([0.7748890798206444, 0.632097234588726])
O = np.array([0.0025, 0.0])
u = (x - O[0]) * U[0] + (y - O[1]) * U[1]
v = (x - O[0]) * V[0] + (y - O[1]) * V[1]
Z0 = 191.13
h = z - Z0
ng = cls != 2
HL, HW = 37.5715, 17.3357  # GIS half length / half width

cell = 0.5
u0, u1, v0, v1 = -42.0, 42.0, -22.0, 22.0
nu = int((u1 - u0) / cell)
nv = int((v1 - v0) / cell)
H = np.full((nv, nu), np.nan)
sel = ng & (u > u0) & (u < u1) & (v > v0) & (v < v1)
iu = ((u[sel] - u0) / cell).astype(int)
iv = ((v[sel] - v0) / cell).astype(int)
hs = h[sel]
order = np.argsort(hs)
for a, b, c in zip(iv[order], iu[order], hs[order]):
    H[a, b] = c  # last write = max
uc = u0 + (np.arange(nu) + 0.5) * cell
vc = v0 + (np.arange(nv) + 0.5) * cell
UU, VV = np.meshgrid(uc, vc)
res = {"frame": {"u_axis_local": U.tolist(), "v_axis_local": V.tolist(), "origin_local": O.tolist(),
                 "registration_shift_local_m": [-0.76, 1.25], "datum_navd88_m": Z0,
                 "gis_half_length_u": HL, "gis_half_width_v": HW},
       "cell_m": cell}


def prof(axis, lo, hi, band):
    """Median of per-cell max height across a band, as a function of the perpendicular coordinate."""
    rows = []
    if axis == "v":  # profile along v, averaging over u in band
        m_u = (uc > band[0]) & (uc < band[1])
        for i, vv in enumerate(vc):
            if lo <= vv <= hi:
                vals = H[i, m_u]
                vals = vals[~np.isnan(vals)]
                if len(vals) > 3:
                    rows.append([round(float(vv), 2), round(float(np.median(vals)), 2), len(vals)])
    else:
        m_v = (vc > band[0]) & (vc < band[1])
        for j, uu in enumerate(uc):
            if lo <= uu <= hi:
                vals = H[m_v, j]
                vals = vals[~np.isnan(vals)]
                if len(vals) > 3:
                    rows.append([round(float(uu), 2), round(float(np.median(vals)), 2), len(vals)])
    return rows


res["profile_SW_side_v"] = prof("v", -21, 0, (-25, 25))
res["profile_NE_side_v"] = prof("v", 0, 21, (-25, 25))
res["profile_SE_end_u"] = prof("u", -41, -20, (-6, 6))
res["profile_NW_end_u"] = prof("u", 20, 41, (-6, 6))


def eave_edge(rows, outward_sign):
    """Outermost coordinate whose median height exceeds 12 m."""
    cand = [r[0] for r in rows if r[1] > 12.0]
    if not cand:
        return None
    return max(cand) if outward_sign > 0 else min(cand)


def ridge(rows):
    best = max(rows, key=lambda r: r[1])
    return best


res["eave_outer_edge"] = {
    "SW_v": eave_edge(res["profile_SW_side_v"], -1),
    "NE_v": eave_edge(res["profile_NE_side_v"], +1),
    "SE_u": eave_edge(res["profile_SE_end_u"], -1),
    "NW_u": eave_edge(res["profile_NW_end_u"], +1),
}
res["ridge_peak"] = {
    "SW": ridge(res["profile_SW_side_v"]), "NE": ridge(res["profile_NE_side_v"]),
    "SE": ridge(res["profile_SE_end_u"]), "NW": ridge(res["profile_NW_end_u"]),
}

# Slope fits on each side between eave+1 m and ridge-0.5 m
def slope_fit(rows, edge, peak, sign):
    pts = [(abs(r[0] - edge), r[1]) for r in rows
           if (sign < 0 and edge + 0.8 <= r[0] <= peak - 0.6) or (sign > 0 and peak + 0.6 <= r[0] <= edge - 0.8)]
    if len(pts) < 3:
        return None
    a = np.array(pts)
    k, b = np.polyfit(a[:, 0], a[:, 1], 1)
    return {"slope_deg": round(float(np.degrees(np.arctan(k))), 2), "h_at_edge": round(float(b), 2), "n": len(pts)}


e = res["eave_outer_edge"]
res["slope_fit"] = {
    "SW": slope_fit(res["profile_SW_side_v"], e["SW_v"], res["ridge_peak"]["SW"][0], -1),
    "NE": slope_fit(res["profile_NE_side_v"], e["NE_v"], res["ridge_peak"]["NE"][0], +1),
    "SE": slope_fit(res["profile_SE_end_u"], e["SE_u"], res["ridge_peak"]["SE"][0], -1),
    "NW": slope_fit(res["profile_NW_end_u"], e["NW_u"], res["ridge_peak"]["NW"][0], +1),
}

# Inner deck: cells well inside the ridge ring
inner = (np.abs(VV) < 9.0) & (np.abs(UU) < 29.0)
dk = inner & (H > 13.5) & (H < 16.6)
res["deck_h_p10_p50_p90"] = [round(float(np.nanpercentile(H[dk], p)), 2) for p in (10, 50, 90)]
deck = res["deck_h_p10_p50_p90"][1]

# Ridge ring inner edge: from the deck outward, first cell exceeding deck+2.0
def inner_edge(rows, sign):
    rr = sorted(rows, key=lambda r: r[0], reverse=(sign < 0))
    for r in rr:
        if r[1] > deck + 2.0:
            return r[0]
    return None


res["ring_inner_edge"] = {
    "SW_v": inner_edge(res["profile_SW_side_v"], -1), "NE_v": inner_edge(res["profile_NE_side_v"], +1),
    "SE_u": inner_edge(res["profile_SE_end_u"], -1), "NW_u": inner_edge(res["profile_NW_end_u"], +1),
}


def components(mask, min_cells):
    lab = np.zeros(mask.shape, int)
    comps = []
    k = 0
    for i in range(mask.shape[0]):
        for j in range(mask.shape[1]):
            if mask[i, j] and lab[i, j] == 0:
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
                            if 0 <= x2 < mask.shape[0] and 0 <= y2 < mask.shape[1] and mask[x2, y2] and lab[x2, y2] == 0:
                                lab[x2, y2] = k
                                q.append((x2, y2))
                if len(cells) < min_cells:
                    continue
                ii = np.array([c[0] for c in cells])
                jj = np.array([c[1] for c in cells])
                hh = H[ii, jj]
                comps.append({"cells": len(cells), "area_m2": len(cells) * cell * cell,
                              "u_min": round(float(uc[jj].min() - cell / 2), 2), "u_max": round(float(uc[jj].max() + cell / 2), 2),
                              "v_min": round(float(vc[ii].min() - cell / 2), 2), "v_max": round(float(vc[ii].max() + cell / 2), 2),
                              "h_p50": round(float(np.median(hh)), 2), "h_max": round(float(hh.max()), 2)})
    comps.sort(key=lambda c: -c["cells"])
    return comps


deck_zone = (np.abs(VV) < 10.0) & (np.abs(UU) < 30.5)
res["penthouses_gt_18p2"] = components(deck_zone & (H > 18.2), 6)
res["equipment_deck_plus_0p7_to_18p2"] = components(deck_zone & (H > deck + 0.7) & (H <= 18.2), 3)[:20]
json.dump(res, open(out_path, "w"), indent=1)
print("eave", res["eave_outer_edge"])
print("ridge", res["ridge_peak"])
print("slope", res["slope_fit"])
print("ring inner edge", res["ring_inner_edge"])
print("deck", res["deck_h_p10_p50_p90"])
for c in res["penthouses_gt_18p2"]:
    print("PH", c)
for c in res["equipment_deck_plus_0p7_to_18p2"]:
    print("EQ", c)
