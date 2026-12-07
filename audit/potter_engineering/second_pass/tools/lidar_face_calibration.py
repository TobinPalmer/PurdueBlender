"""Discrepancy item 19 (east face line): roof-level LiDAR edges of every clean face, calibrated on the brick D towers.

Method (read-only; writes ../lidar_face_calibration.json):
- LAZ 2018 clip, same EPSG:2968 -> lon/lat -> local transform as tools/lidar_edges.py (and the research height map).
- Roof-level points: not ground (2), not noise (7), 12.5 m < H < 15.0 m, H = z - median ground z.
- For each face: per-band outermost return ("edge max", 0.5 m bands) and a fitted edge: maximum-likelihood fit of
  'uniform roof up to edge e, blurred by Gaussian position noise sigma' to the signed distances of the points
  within +/-2 m of the GIS line (density = ref * Phi((e - d) / sigma)); e is where the density falls to 50%.
- Bands are restricted to stretches without trees next to the face (checked on the research height map).
- The D towers (GIS x 48.2-52.7) give the blooming/shift calibration: their GIS width is 4.5 m on both sides.
"""
import json
import os

import laspy
import numpy as np
from pyproj import Transformer

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
LAZ = os.path.join(WC, r"research\second_pass\buildings\potter_engineering\data\lidar\in2018_30001885_12.potter_engineering_clip.laz")
FT = 0.30480060960121924
las = laspy.read(LAZ)
x, y, z = np.asarray(las.x), np.asarray(las.y), np.asarray(las.z) * FT
cls = np.asarray(las.classification)
lon, lat = Transformer.from_crs("EPSG:2968", "EPSG:4326", always_xy=True).transform(x, y)
X = (lon + 86.9137) * 111412.84 * np.cos(np.radians(40.4274)) - 77.4
Y = (lat - 40.4274) * 111040 + 10.0
g = float(np.median(z[cls == 2]))
H = z - g
roof = (cls != 2) & (cls != 7) & (H > 12.5) & (H < 15.0)
out = {"laz": os.path.relpath(LAZ, WC), "ground_median_z_m": round(g, 2), "roof_points": int(roof.sum()), "faces": {}}


def phi(v):
    """Standard normal CDF (Abramowitz-Stegun 7.1.26 erf, |error| < 2e-7)."""
    u = np.abs(v) / np.sqrt(2.0)
    t = 1.0 / (1.0 + 0.3275911 * u)
    p = t * (0.254829592 + t * (-0.284496736 + t * (1.421413741 + t * (-1.453152027 + t * 1.061405429))))
    erf = 1.0 - p * np.exp(-u * u)
    return 0.5 * (1.0 + np.sign(v) * erf)


def fit_edge(d, w=2.0):
    d = d[(d > -w) & (d < w)]
    tt = np.arange(-w, w + 1e-9, 0.01)
    best = (-np.inf, None, None)
    for s in np.arange(0.05, 0.801, 0.025):
        for e in np.arange(-1.5, 1.501, 0.02):
            z_norm = np.trapezoid(phi((e - tt) / s), tt)
            ll = np.sum(np.log(np.maximum(phi((e - d) / s), 1e-12))) - len(d) * np.log(z_norm)
            if ll > best[0]:
                best = (ll, e, s)
    return round(float(best[1]), 2), round(float(best[2]), 3), int(len(d))


def face(name, along, bands, gis, sign, across_lim):
    """sign +1: face looks to +x/+y; -1: to -x/-y. across_lim: (lo, hi) window of the across coordinate."""
    A, C = (Y, X) if along == "y" else (X, Y)
    sel = np.zeros(len(X), bool)
    L = 0.0
    maxes = []
    for a0, a1 in bands:
        b = roof & (A >= a0) & (A < a1) & (C > across_lim[0]) & (C < across_lim[1])
        sel |= b
        L += a1 - a0
        for s0 in np.arange(a0, a1 - 1e-9, 0.5):
            c = C[b & (A >= s0) & (A < s0 + 0.5)]
            if len(c):
                maxes.append(float(((c - gis) * sign).max()))
    d = (C[sel] - gis) * sign
    edges = np.arange(-2.0, 2.0001, 0.1)
    cnt, _ = np.histogram(d, bins=edges)
    dens = cnt / (L * 0.1)
    mids = (edges[:-1] + edges[1:]) / 2
    ref = float(dens[(mids > -2.0) & (mids < -0.5)].mean())
    e50, sig, n_fit = fit_edge(d)
    mx = np.array(maxes) if maxes else np.array([np.nan])
    out["faces"][name] = {
        "gis_line": gis, "outward": ("+" if sign > 0 else "-") + ("x" if along == "y" else "y"), "bands": bands,
        "band_length_m": L, "ref_density_pts_m2": round(ref, 2), "edge_fit_m": e50, "sigma_fit_m": sig,
        "n_fit_points": n_fit,
        "edge_max_m_p10_p50_p90": [round(float(np.nanpercentile(mx, q)), 2) for q in (10, 50, 90)],
        "n_bands_0p5m": int(len(maxes)),
        "density_profile_pts_m2": {"%+.2f" % m: round(float(v), 2) for m, v in zip(mids, dens) if -1.0 < m < 1.6},
    }
    print("%-34s GIS %7.2f  ref %5.2f pts/m2  fit edge %+.2f sigma %.3f (n %d)  edge max p10/p50/p90 %s  (%d bands)" % (
        name, gis, ref, e50, sig, n_fit, out["faces"][name]["edge_max_m_p10_p50_p90"], len(maxes)))


# main block, clean stretches only (west: trees at y 6-10, 12-16, 24-34; east: tree at y 34-36)
face("main east face (x 58.3)", "y", [(4, 34), (36, 40)], 58.3, +1, (53.0, 62.0))
face("main west face (x 8.7)", "y", [(2, 6), (10, 12), (16, 24), (34, 42)], 8.7, -1, (5.0, 16.0))
face("NW block west face (x 18.3)", "y", [(43, 51)], 18.3, -1, (14.0, 24.0))
face("main north face (y 51.75)", "x", [(26, 32)], 51.75, +1, (45.0, 55.0))
# brick D towers: straight sides x 48.2 / 52.7 (GIS), away from the main parapet and the curved ends
face("NE tower west side (x 48.2)", "y", [(52.5, 57.0)], 48.2, -1, (45.5, 50.45))
face("NE tower east side (x 52.7)", "y", [(52.5, 57.0)], 52.7, +1, (50.45, 55.5))
face("SE tower west side (x 48.2)", "y", [(-3.5, 1.0)], 48.2, -1, (45.5, 50.45))
face("SE tower east side (x 52.7)", "y", [(-3.5, 1.0)], 52.7, +1, (50.45, 55.5))
F = out["faces"]
for t in ("NE", "SE"):
    w, e = F["%s tower west side (x 48.2)" % t], F["%s tower east side (x 52.7)" % t]
    out["%s_tower_fit" % t] = {"width_minus_gis_m": round(w["edge_fit_m"] + e["edge_fit_m"], 2),
                               "east_shift_m": round((e["edge_fit_m"] - w["edge_fit_m"]) / 2, 2)}
e, w = F["main east face (x 58.3)"], F["main west face (x 8.7)"]
out["main_block_fit"] = {"width_minus_gis_m": round(e["edge_fit_m"] + w["edge_fit_m"], 2),
                         "east_shift_m": round((e["edge_fit_m"] - w["edge_fit_m"]) / 2, 2)}
for k in ("NE_tower_fit", "SE_tower_fit", "main_block_fit"):
    print(k, out.get(k))
json.dump(out, open(os.path.join(HERE, "..", "lidar_face_calibration.json"), "w"), indent=1)
