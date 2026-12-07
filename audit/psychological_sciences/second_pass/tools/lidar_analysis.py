"""LiDAR roof/height analysis for psychological_sciences (PSYC), second pass.

Input : cache/psychological_sciences/lidar/psyc_lidar_local.npz  (made by lidar_fetch.py;
        Indiana statewide 3DEP QL2 2018 tile in2018_29951885_12, x/y already in the
        project's local frame for this building, z in metres NAVD88).
        GIS ring: research/second_pass/buildings/psychological_sciences/sources/live_feature_239_2026-10-30.geojson
Output: audit/psychological_sciences/second_pass/research/lidar_*.{json,jpg,txt}

Everything printed here is a measurement from the point cloud (heights relative to a
locally measured ground reference); interpretation lives in the dossier.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

WC = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences")
OUT = WC / "audit/psychological_sciences/second_pass/research"
OUT.mkdir(parents=True, exist_ok=True)

ORIGIN = (-106.6966, -48.275)  # campus XY of the local origin (manifest placement)


def lonlat_to_local(lon, lat):
    X = (lon + 86.9137) * 84810.604
    Y = (lat - 40.4274) * 111040.0
    return X - ORIGIN[0], Y - ORIGIN[1]


def load_ring():
    p = WC / "research/second_pass/buildings/psychological_sciences/sources/live_feature_239_2026-10-30.geojson"
    gj = json.loads(p.read_text(encoding="utf-8"))
    feats = gj.get("features") or [gj]
    geom = feats[0]["geometry"]
    coords = geom["coordinates"]
    if geom["type"] == "MultiPolygon":
        coords = coords[0]
    ring = coords[0]
    return [lonlat_to_local(lon, lat) for lon, lat in ring]


def point_in_poly(px, py, poly):
    inside = np.zeros(px.shape, dtype=bool)
    n = len(poly)
    for i in range(n - 1):
        x1, y1 = poly[i]
        x2, y2 = poly[i + 1]
        cond = ((y1 > py) != (y2 > py))
        xint = (x2 - x1) * (py - y1) / ((y2 - y1) if y2 != y1 else 1e-12) + x1
        inside ^= cond & (px < xint)
    return inside


def main():
    d = np.load(CACHE / "lidar/psyc_lidar_local.npz")
    x, y, z, cls = d["x"], d["y"], d["z"], d["cls"]
    rn, nr = d["rn"], d["nr"]
    ring = load_ring()
    rx = [p[0] for p in ring]
    ry = [p[1] for p in ring]
    report = {"n_points": int(x.size), "classes": {int(c): int((cls == c).sum()) for c in np.unique(cls)},
              "ring_local_bounds": [min(rx), max(rx), min(ry), max(ry)], "ring_local": [[round(a, 3), round(b, 3)] for a, b in ring]}
    valid = ~np.isin(cls, [7, 18])
    inside = point_in_poly(x, y, ring)

    # ground reference: class-2 points in bands 3..15 m outside the ring bounds, per side
    g = (cls == 2)
    xmin, xmax, ymin, ymax = min(rx), max(rx), min(ry), max(ry)
    sides = {
        "north": g & (y > ymax + 3) & (y < ymax + 15) & (x > xmin) & (x < xmax),
        "south": g & (y < ymin - 3) & (y > ymin - 15) & (x > xmin) & (x < xmax),
        "east": g & (x > xmax + 3) & (x < xmax + 15) & (y > ymin) & (y < ymax),
        "west": g & (x < xmin - 3) & (x > xmin - 15) & (y > ymin) & (y < ymax),
    }
    gref = {}
    for k, m in sides.items():
        gref[k] = {"n": int(m.sum()), "median_z": float(np.median(z[m])) if m.any() else None,
                   "p10": float(np.percentile(z[m], 10)) if m.any() else None,
                   "p90": float(np.percentile(z[m], 90)) if m.any() else None}
    allg = [v["median_z"] for v in gref.values() if v["median_z"] is not None]
    z0 = float(np.median(allg))
    report["ground_reference"] = gref
    report["z0_ground_median_m_navd88"] = z0

    # DSM at 0.5 m: max z of valid points
    res = 0.5
    gx0, gx1, gy0, gy1 = -60.0, 60.0, -50.0, 45.0
    nxc = int((gx1 - gx0) / res)
    nyc = int((gy1 - gy0) / res)
    ix = ((x - gx0) / res).astype(int)
    iy = ((y - gy0) / res).astype(int)
    ok = valid & (ix >= 0) & (ix < nxc) & (iy >= 0) & (iy < nyc)
    dsm = np.full((nyc, nxc), np.nan)
    flat = iy[ok] * nxc + ix[ok]
    zz = z[ok]
    order = np.argsort(zz)
    tmp = np.full(nyc * nxc, np.nan)
    tmp[flat[order]] = zz[order]  # last write = max
    dsm = tmp.reshape(nyc, nxc) - z0
    np.save(CACHE / "lidar/psyc_dsm_0p5m_rel.npy", dsm)

    # height histogram of points inside ring (first returns, valid)
    ins = inside & valid & (rn == 1)
    h = z[ins] - z0
    hist, edges = np.histogram(h, bins=np.arange(-2, 30.5, 0.5))
    report["inside_ring_first_return_height_hist_0p5m"] = [[float(edges[i]), int(hist[i])] for i in range(len(hist)) if hist[i] > 0]

    # ASCII map at 2 m cells (max of DSM)
    lines = []
    c = 2.0
    xs = np.arange(-46, 46, c)
    ys = np.arange(32, -34, -c)
    lines.append("ASCII DSM, 2 m cells, max height above z0=%.2f m; rows north->south y=%g..%g, cols west->east x=%g..%g" % (z0, ys[0], ys[-1], xs[0], xs[-1]))
    lines.append("legend: ' ' no data, '.' <2, 'a' 2-4, 'b' 4-6, 'c' 6-8, 'd' 8-10, 'e' 10-12, 'f' 12-14, 'g' 14-16, 'h' 16-18, 'i' 18-20, 'j' 20-22, 'k' >22 ; '#' marks ring vertices nearby not drawn")
    for yy in ys:
        row = ""
        for xx in xs:
            i0 = int((xx - gx0) / res); i1 = int((xx + c - gx0) / res)
            j0 = int((yy - c - gy0) / res); j1 = int((yy - gy0) / res)
            blk = dsm[j0:j1, i0:i1]
            if np.all(np.isnan(blk)):
                row += " "
                continue
            v = np.nanmax(blk)
            if v < 2: ch = "."
            elif v > 22: ch = "k"
            else: ch = "abcdefghij"[int((v - 2) // 2)]
            row += ch
        lines.append("%6.1f |%s|" % (yy, row))
    (OUT / "lidar_ascii_dsm.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))

    # colour height image with ring outline, 4 px per metre, north up
    sc = 4
    W = int((gx1 - gx0) * sc); H = int((gy1 - gy0) * sc)
    big = np.kron(np.nan_to_num(dsm, nan=-5.0), np.ones((sc // 2, sc // 2)))  # 0.5 m cells -> 2 px each
    big = np.flipud(big)
    v = np.clip((big + 1) / 22.0, 0, 1)
    # simple colour ramp: dark blue -> green -> yellow -> red -> white
    stops = np.array([[10, 10, 60], [30, 120, 60], [220, 220, 40], [220, 60, 30], [255, 255, 255]], dtype=float)
    pos = v * (len(stops) - 1)
    i0 = np.clip(pos.astype(int), 0, len(stops) - 2)
    f = (pos - i0)[..., None]
    rgb = stops[i0] * (1 - f) + stops[i0 + 1] * f
    img = Image.fromarray(rgb.astype(np.uint8))
    dr = ImageDraw.Draw(img)
    pts = [((px - gx0) * sc, (gy1 - py) * sc) for px, py in ring]
    dr.line(pts, fill=(255, 0, 255), width=2)
    for gx in range(-60, 61, 10):
        dr.line([((gx - gx0) * sc, 0), ((gx - gx0) * sc, H)], fill=(90, 90, 90), width=1)
    for gy in range(-50, 46, 10):
        dr.line([(0, (gy1 - gy) * sc), (W, (gy1 - gy) * sc)], fill=(90, 90, 90), width=1)
    img.save(OUT / "lidar_dsm_heightmap.jpg", quality=88)

    # roof zone sampling helper: print median/p90 heights in named boxes passed via argv json
    if len(sys.argv) > 1:
        boxes = json.loads(Path(sys.argv[1]).read_text())
        zres = {}
        for name, (bx0, bx1, by0, by1) in boxes.items():
            m = valid & (x > bx0) & (x < bx1) & (y > by0) & (y < by1)
            hh = z[m] - z0
            zres[name] = {"n": int(m.sum()), "p10": float(np.percentile(hh, 10)) if m.any() else None,
                          "median": float(np.median(hh)) if m.any() else None,
                          "p90": float(np.percentile(hh, 90)) if m.any() else None,
                          "max": float(hh.max()) if m.any() else None}
        report["boxes"] = zres
        for k, vv in zres.items():
            print(k, vv)
    (OUT / "lidar_analysis.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("z0", z0, "classes", report["classes"])
    print("hist (h>=2):", [(a, n) for a, n in report["inside_ring_first_return_height_hist_0p5m"] if a >= 2])


if __name__ == "__main__":
    main()
