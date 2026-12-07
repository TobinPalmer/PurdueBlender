"""LiDAR segmentation for Hicks Library (second-pass exterior research).

python audit/hicks_library/second_pass/tools/lidar_hicks.py <clip.laz> <out_dir>

Input: 2018 Indiana statewide 3DEP clip (NAD83(HARN) / Indiana West ftUS = EPSG:2968,
NAVD88 height ftUS). Converts to the Hicks local frame with the same lon/lat -> local
mapping as aerial_overlay_pil.py (manifest placement origin), then measures:
  * local ground plane from Class 2 returns outside the GIS ring
  * flat-roof plane height and its rectangle (minimum rotated rectangle of roof returns)
  * corner-berm surface fits (h = top - tan(slope) * d) per face
  * notch (recess) floor heights
Writes lidar_analysis.json, heightmap.png and sections.png into <out_dir>.
All results are measurements of the 2018 point cloud and carry its accuracy limits
(QL2 nominal: ~10 cm RMSE vertical, ~0.35-0.5 m point spacing here).
"""
import json
import math
import sys
from pathlib import Path

import laspy
import numpy as np
from PIL import Image, ImageDraw
from pyproj import Transformer
from shapely.geometry import MultiPoint, Point, Polygon

FT = 0.30480060960121924
KX = 111412.84 * math.cos(math.radians(40.4274))
KY = 111040.0
ORIGIN = (88.25, -317.24000549316406)
RING_LL = [[-86.9127625310547, 40.4246219184872], [-86.91276086787, 40.4245978424789], [-86.9125598316027, 40.4245988634171], [-86.912558623957, 40.4246218919133], [-86.912474539144, 40.4246220148059], [-86.9124744489164, 40.4245867142314], [-86.9125081043361, 40.4245866540558], [-86.9125074778488, 40.4245219813369], [-86.9124752228869, 40.4245221258443], [-86.9124747097664, 40.4244552023859], [-86.9126170186416, 40.4244545891401], [-86.9126194014345, 40.424478254399], [-86.9127030556146, 40.4244778288576], [-86.9127006045737, 40.4244527910081], [-86.912838998512, 40.4244521717112], [-86.9128395443313, 40.4245204402313], [-86.9128087623488, 40.4245205870038], [-86.9128092478194, 40.424584353622], [-86.9128423289121, 40.4245841005007], [-86.9128428098147, 40.424621295696]]


def ll_to_local(lon, lat):
    return (lon + 86.9137) * KX - ORIGIN[0], (lat - 40.4274) * KY - ORIGIN[1]


def pct(a, q):
    return float(np.percentile(a, q)) if len(a) else None


def main():
    clip, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    las = laspy.read(str(clip))
    X = np.asarray(las.x, dtype=float); Y = np.asarray(las.y, dtype=float); Z = np.asarray(las.z, dtype=float) * FT
    cls = np.asarray(las.classification, dtype=int)
    tr = Transformer.from_crs("EPSG:2968", "EPSG:4326", always_xy=True)
    lon, lat = tr.transform(X, Y)  # EPSG:2968 axis unit is ftUS; pyproj handles it
    lx, ly = ll_to_local(np.asarray(lon), np.asarray(lat))
    ring = [ll_to_local(a, b) for a, b in RING_LL]
    poly = Polygon(ring)
    inside = np.array([poly.contains(Point(x, y)) for x, y in zip(lx, ly)])
    res = {"clip": str(clip).replace("\\", "/"), "n_points": int(len(Z)),
           "classes": {str(k): int(v) for k, v in zip(*np.unique(cls, return_counts=True))},
           "crs_in": "EPSG:2968 (NAD83(HARN) / Indiana West ftUS) + NAVD88 ftUS; datum shift to WGS84 treated as null (pyproj ballpark), so expect up to ~1 m absolute offset vs the GIS ring; the ring fit below estimates it",
           "ring_local": [[round(x, 3), round(y, 3)] for x, y in ring]}

    # --- ground plane from Class 2 outside the ring
    g = (cls == 2) & (~inside)
    A = np.c_[lx[g], ly[g], np.ones(g.sum())]
    coef, *_ = np.linalg.lstsq(A, Z[g], rcond=None)
    for _ in range(3):
        r = Z[g] - A @ coef
        keep = np.abs(r) < max(0.15, 2.5 * np.median(np.abs(r)))
        coef, *_ = np.linalg.lstsq(A[keep], Z[g][keep], rcond=None)
    gz = lambda x, y: coef[0] * x + coef[1] * y + coef[2]
    H = Z - gz(lx, ly)
    res["ground"] = {"n_class2_outside": int(g.sum()), "plane_dz_dx": float(coef[0]), "plane_dz_dy": float(coef[1]),
                     "z_at_origin_m_navd88": float(coef[2]), "z_at_origin_ft_navd88": float(coef[2] / FT),
                     "residual_p50_abs_m": float(np.median(np.abs(Z[g] - gz(lx[g], ly[g]))))}

    # --- roof returns
    cand = (H > 3.0) & (H < 6.5) & (cls != 2)
    hroof = float(np.median(H[cand]))
    roofm = cand & (np.abs(H - hroof) < 0.6)
    pts = np.c_[lx[roofm], ly[roofm]]
    # drop isolated returns (trees/noise): need >=4 roof neighbours within 1.0 m
    keep = np.zeros(len(pts), bool)
    for i, p in enumerate(pts):
        keep[i] = (np.hypot(*(pts - p).T) < 1.0).sum() >= 5
    pts = pts[keep]
    rect = MultiPoint([tuple(p) for p in pts]).minimum_rotated_rectangle
    rc = list(rect.exterior.coords)[:4]
    # orientation of the long side
    e = [(rc[(i + 1) % 4][0] - rc[i][0], rc[(i + 1) % 4][1] - rc[i][1]) for i in range(4)]
    L = [math.hypot(*v) for v in e]
    il = int(np.argmax(L))
    ang = math.degrees(math.atan2(e[il][1], e[il][0]))
    ang = (ang + 90) % 180 - 90
    # axis-aligned robust edges (rotation is tiny); percentiles of roof returns near each edge
    rx, ry = pts[:, 0], pts[:, 1]
    xc, yc = float(np.median(rx)), float(np.median(ry))
    midy = np.abs(ry - yc) < 4.0
    midx = np.abs(rx - xc) < 9.0
    edges = {"west_p0.5": pct(rx[midy], 0.5), "west_min": float(rx[midy].min()),
             "east_p99.5": pct(rx[midy], 99.5), "east_max": float(rx[midy].max()),
             "south_p0.5": pct(ry[midx], 0.5), "south_min": float(ry[midx].min()),
             "north_p99.5": pct(ry[midx], 99.5), "north_max": float(ry[midx].max())}
    hr = H[roofm][keep]
    # parapet / edge vs field
    xw, xe, ys, yn = edges["west_min"], edges["east_max"], edges["south_min"], edges["north_max"]
    dedge = np.minimum.reduce([rx - xw, xe - rx, ry - ys, yn - ry])
    res["roof"] = {"n": int(len(pts)), "h_median": float(np.median(hr)), "h_p05": pct(hr, 5), "h_p95": pct(hr, 95),
                   "h_max": float(hr.max()), "h_edge_band_0_0p8m_median": pct(hr[dedge < 0.8], 50),
                   "h_field_gt2m_median": pct(hr[dedge > 2.0], 50),
                   "min_rot_rect": [[round(a, 3), round(b, 3)] for a, b in rc], "rect_side_lengths": [round(v, 3) for v in L],
                   "long_axis_deg_from_east": round(ang, 3), "edges_axis_aligned": {k: round(v, 3) for k, v in edges.items()},
                   "note": "Point spacing ~0.4 m: true wall faces lie ~0.1-0.3 m outside the outermost roof returns."}
    # anything above the roof (equipment, parapet peaks, trees)
    hi = (H > hroof + 0.35) & (H < 12) & inside
    res["above_roof_returns"] = {"n": int(hi.sum()), "xy_h": [[round(float(a), 2), round(float(b), 2), round(float(c), 2)] for a, b, c in zip(lx[hi][:60], ly[hi][:60], H[hi][:60])]}

    # --- berms: inside ring, outside roof rectangle grown 0.25 m, 0.1 < h < roof-0.4
    g2 = 0.25
    out_box = ~((lx > xw - g2) & (lx < xe + g2) & (ly > ys - g2) & (ly < yn + g2))
    bm = inside & out_box & (H > -0.3) & (H < hroof - 0.4)
    berm = {}
    faces = {
        "N_of_NW": (lambda x, y: (y > yn) & (x < -9.2) & (x > xw + 0.6), lambda x, y: y - yn),
        "N_of_NE": (lambda x, y: (y > yn) & (x > 9.1) & (x < xe - 0.6), lambda x, y: y - yn),
        "S_of_SW": (lambda x, y: (y < ys) & (x < -4.2) & (x > xw + 0.6), lambda x, y: ys - y),
        "S_of_SE": (lambda x, y: (y < ys) & (x > 4.1) & (x < xe - 0.6), lambda x, y: ys - y),
        "W_of_NW": (lambda x, y: (x < xw) & (y > 5.1) & (y < yn - 0.6), lambda x, y: xw - x),
        "W_of_SW": (lambda x, y: (x < xw) & (y < -3.0) & (y > ys + 0.6), lambda x, y: xw - x),
        "E_of_NE": (lambda x, y: (x > xe) & (y > 5.4) & (y < yn - 0.6), lambda x, y: x - xe),
        "E_of_SE": (lambda x, y: (x > xe) & (y < -2.9) & (y > ys + 0.6), lambda x, y: x - xe),
    }
    for nm, (sel, dist) in faces.items():
        m = bm & sel(lx, ly)
        d = dist(lx[m], ly[m]); h = H[m]
        ent = {"n": int(m.sum())}
        if m.sum() >= 6:
            ok = np.ones(len(d), bool)
            for _ in range(3):
                p = np.polyfit(d[ok], h[ok], 1)
                r = h - np.polyval(p, d)
                ok = np.abs(r) < max(0.12, 2.5 * np.median(np.abs(r[ok])))
            ent.update({"slope_deg": round(math.degrees(math.atan(-p[0])), 2), "h_at_face": round(float(p[1]), 3),
                        "toe_dist_from_face": round(float(-p[1] / p[0]), 3) if p[0] < 0 else None,
                        "d_range": [round(float(d.min()), 2), round(float(d.max()), 2)],
                        "h_range": [round(float(h.min()), 2), round(float(h.max()), 2)],
                        "inliers": int(ok.sum()), "resid_p50": round(float(np.median(np.abs(r[ok]))), 3)})
        berm[nm] = ent
    res["berms"] = berm

    # --- notches (outside ring) heights
    notch = {"N": (np.abs(lx) < 8.0) & (ly > yn + 0.2) & (ly < 8.6),
             "S": (np.abs(lx) < 3.2) & (ly < ys - 0.2) & (ly > -9.9),
             "E": (lx > xe + 0.2) & (lx < 15.5) & (ly > -2.0) & (ly < 4.5),
             "W": (lx < xw - 0.2) & (lx > -15.1) & (ly > -2.2) & (ly < 4.3)}
    res["notches"] = {}
    for k, m in notch.items():
        m2 = m
        res["notches"][k] = {"n": int(m2.sum()), "h_p10": pct(H[m2], 10), "h_p50": pct(H[m2], 50), "h_p90": pct(H[m2], 90),
                             "class2_share": float((cls[m2] == 2).mean()) if m2.sum() else None}

    # --- ring fit: outermost building returns (h > 0.25) vs ring edges (diagnostic)
    bld = (H > 0.25) & (H < hroof + 0.8) & (cls != 2)
    bx, by = lx[bld], ly[bld]
    res["building_return_extent"] = {"x": [pct(bx, 0.5), pct(bx, 99.5)], "y": [pct(by, 0.5), pct(by, 99.5)],
                                     "ring_x": [min(p[0] for p in ring), max(p[0] for p in ring)],
                                     "ring_y": [min(p[1] for p in ring), max(p[1] for p in ring)]}

    (out / "lidar_analysis.json").write_text(json.dumps(res, indent=1))

    # --- height map image (local frame, 20 px/m)
    S = 20; x0, x1, y0, y1 = -18.0, 18.0, -12.5, 11.0
    W, Hh = int((x1 - x0) * S), int((y1 - y0) * S)
    img = Image.new("RGB", (W, Hh), (25, 25, 25)); dr = ImageDraw.Draw(img)
    P = lambda x, y: ((x - x0) * S, (y1 - y) * S)
    for x, y, h, c in zip(lx, ly, H, cls):
        if c == 2:
            col = (40, 110, 40)
        else:
            t = max(0.0, min(1.0, h / 4.8))
            col = (int(60 + 195 * t), int(30 + 200 * t * t), int(200 * (1 - t) + 55 * t))
        px, py = P(x, y)
        dr.ellipse([px - 3, py - 3, px + 3, py + 3], fill=col)
    dr.line([P(*p) for p in ring] + [P(*ring[0])], fill=(255, 230, 0), width=2)
    dr.line([P(xw, ys), P(xe, ys), P(xe, yn), P(xw, yn), P(xw, ys)], fill=(0, 230, 255), width=2)
    for gx in range(-15, 16, 5):
        dr.line([P(gx, y0), P(gx, y0 + 0.6)], fill=(200, 200, 200)); dr.text(P(gx + 0.1, y0 + 1.4), str(gx), fill=(220, 220, 220))
    for gy in range(-10, 11, 5):
        dr.line([P(x0, gy), P(x0 + 0.6, gy)], fill=(200, 200, 200)); dr.text(P(x0 + 0.7, gy + 0.4), str(gy), fill=(220, 220, 220))
    dr.text((6, 6), "Hicks 2018 3DEP returns, local frame (m). colour = height above fitted ground (blue 0 -> white 4.8 m); green = Class 2 ground", fill=(255, 255, 255))
    dr.text((6, 20), "yellow = Purdue GIS FID 197 ring; cyan = roof-return extent", fill=(255, 255, 255))
    img.save(out / "heightmap.png")

    # --- sections
    secs = [("E-W through roof centre (|y-%.1f|<0.8)" % yc, lambda: np.abs(ly - yc) < 0.8, lx, (x0, x1)),
            ("N-S through roof centre (|x-%.1f|<0.8)" % xc, lambda: np.abs(lx - xc) < 0.8, ly, (y0, y1)),
            ("E-W north berm band (|y-%.1f|<0.6)" % ((yn + 8.7) / 2), lambda: np.abs(ly - (yn + 8.7) / 2) < 0.6, lx, (x0, x1)),
            ("N-S east berm band (|x-%.1f|<0.6)" % ((xe + 15.65) / 2), lambda: np.abs(lx - (xe + 15.65) / 2) < 0.6, ly, (y0, y1)),
            ("E-W south berm band (|y-%.1f|<0.6)" % ((ys - 9.9) / 2), lambda: np.abs(ly - (ys - 9.9) / 2) < 0.6, lx, (x0, x1)),
            ("N-S west berm band (|x-%.1f|<0.6)" % ((xw - 15.4) / 2), lambda: np.abs(lx - (xw - 15.4) / 2) < 0.6, ly, (y0, y1))]
    SW, SH, sc = 760, 170, 20
    sheet = Image.new("RGB", (SW, SH * len(secs)), (250, 250, 250)); d2 = ImageDraw.Draw(sheet)
    for i, (title, mk, axis, (a0, a1)) in enumerate(secs):
        m = mk(); oy = i * SH
        Q = lambda u, h: (20 + (u - a0) * sc * (SW - 40) / ((a1 - a0) * sc), oy + SH - 25 - h * 26)
        d2.line([Q(a0, 0), Q(a1, 0)], fill=(120, 120, 120))
        for hh in (1, 2, 3, 4, 5):
            d2.line([Q(a0, hh), Q(a0 + 0.4, hh)], fill=(120, 120, 120)); d2.text(Q(a0 + 0.5, hh + 0.25), "%d m" % hh, fill=(90, 90, 90))
        for u in range(int(a0), int(a1) + 1, 5):
            d2.text(Q(u, -0.55), str(u), fill=(90, 90, 90))
        for u, h, c in zip(axis[m], H[m], cls[m]):
            px, py = Q(u, h)
            d2.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(30, 140, 30) if c == 2 else (180, 40, 40))
        d2.text((22, oy + 4), title + "  (red = non-ground return, green = Class 2; vertical scale exaggerated 1.3x)", fill=(0, 0, 0))
    sheet.save(out / "sections.png")
    print(json.dumps({k: res[k] for k in ("ground", "roof", "berms", "notches", "building_return_extent")}, indent=1))


if __name__ == "__main__":
    main()
