"""Fine LiDAR roof-edge analysis for psychological_sciences (PSYC), second pass.

Input : cache/psychological_sciences/lidar/psyc_lidar_local.npz (lidar_fetch.py; Indiana 3DEP QL2 2018,
        x/y in the project's local frame, z NAVD88), z0 from audit/.../research/lidar_analysis.json
Output: audit/psychological_sciences/second_pass/research/lidar_fine_{map.txt,heightmap.jpg,edges.json}
Measurements only. The tile has no building class, so 'building' = unclassified single-return points
(class 1, number_of_returns == 1) and 'vegetation' = multi-return points. Interpretation lives in the dossier.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

WC = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences")
OUT = WC / "audit/psychological_sciences/second_pass/research"
CH = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def main():
    rep = json.loads((OUT / "lidar_analysis.json").read_text())
    z0 = rep["z0_ground_median_m_navd88"]
    ring = rep["ring_local"]
    d = np.load(CACHE / "lidar/psyc_lidar_local.npz")
    x, y, z, cls = d["x"], d["y"], d["z"], d["cls"]
    h = z - z0
    out = {"z0": z0, "classes": {int(c): int((cls == c).sum()) for c in np.unique(cls)}}
    print("classes", out["classes"])
    # this tile carries only classes 1 (unclassified), 2 (ground), 7 (noise): no building class.
    # Proxy: building/roof = unclassified single-return points (nr == 1); vegetation = multi-return points.
    nr = d["nr"]
    bld = (cls == 1) & (nr == 1)
    veg = (cls == 1) & (nr > 1)
    out["building_proxy"] = "class 1 with number_of_returns == 1 (tile has no class 6); vegetation proxy = class 1 with nr > 1"
    res = 0.5
    gx0, gx1, gy0, gy1 = -44.0, 44.0, -30.0, 30.0
    nx, ny = int((gx1 - gx0) / res), int((gy1 - gy0) / res)

    def grid(mask, red="max"):
        ix = ((x - gx0) / res).astype(int)
        iy = ((y - gy0) / res).astype(int)
        ok = mask & (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
        g = np.full(nx * ny, np.nan)
        f = iy[ok] * nx + ix[ok]
        hh = h[ok]
        o = np.argsort(hh)
        g[f[o]] = hh[o]
        return g.reshape(ny, nx)

    B = grid(bld)
    V = grid(veg)
    A = grid(~np.isin(cls, [7, 18]))
    np.save(CACHE / "lidar/psyc_dsm_bld_0p5m_rel.npy", B)

    # 1 m ASCII map (max of building-class returns), heights rounded to whole metres
    lines = ["Single-return (building proxy) DSM, 1 m cells, max height above z0=%.2f m, rounded to whole metres." % z0,
             "Char = height: 0-9 digits, A=10 B=11 C=12 D=13 E=14 F=15 G=16 H=17 I=18 J=19 K=20 L=21 M=22 ...",
             "' ' = no building return in cell; '*' = vegetation >8 m with no building return. Row label = cell's south edge y; col k covers x in [-42+k, -41+k).",
             "        " + "".join(("|" if (xx % 10 == 0) else ("+" if xx % 2 == 0 else " ")) for xx in range(-42, 42))]
    for yy in range(28, -28, -1):
        row = ""
        for xx in range(-42, 42):
            i0 = int((xx - gx0) / res); j0 = int((yy - gy0) / res)
            blk = B[j0:j0 + 2, i0:i0 + 2]
            vb = V[j0:j0 + 2, i0:i0 + 2]
            if np.all(np.isnan(blk)):
                row += "*" if (not np.all(np.isnan(vb)) and np.nanmax(vb) > 8) else " "
            else:
                v = int(round(max(0.0, np.nanmax(blk))))
                row += CH[min(v, 35)]
        lines.append("%5d %s|%s|" % (yy, "|" if yy % 10 == 0 else " ", row))
    (OUT / "lidar_fine_map.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))

    # edges: per 0.5 m strip, the extreme cell centre where building height > threshold
    xc = gx0 + (np.arange(nx) + 0.5) * res
    yc = gy0 + (np.arange(ny) + 0.5) * res

    def edge_y(th, xa, xb, side, ylo=-30, yhi=30):
        res_ = []
        for i in range(nx):
            if not (xa <= xc[i] <= xb):
                continue
            col = B[:, i]
            m = (col > th) & (yc >= ylo) & (yc <= yhi)
            if m.any():
                js = np.where(m)[0]
                res_.append([float(xc[i]), float(yc[js.max()] + res / 2) if side == "N" else float(yc[js.min()] - res / 2)])
        return res_

    def edge_x(th, ya, yb, side, xlo=-44, xhi=44):
        res_ = []
        for j in range(ny):
            if not (ya <= yc[j] <= yb):
                continue
            row = B[j, :]
            m = (row > th) & (xc >= xlo) & (xc <= xhi)
            if m.any():
                ii = np.where(m)[0]
                res_.append([float(yc[j]), float(xc[ii.max()] + res / 2) if side == "E" else float(xc[ii.min()] - res / 2)])
        return res_

    def summarize(name, pts):
        if not pts:
            out[name] = None
            print(name, "none")
            return
        arr = np.array(pts)
        out[name] = pts
        # run-length summary of the edge coordinate in 0.5 m steps
        segs = []
        s0 = 0
        for k in range(1, len(arr) + 1):
            if k == len(arr) or abs(arr[k, 1] - arr[s0, 1]) > 0.75 or abs(arr[k, 0] - arr[k - 1, 0]) > 0.6:
                seg = arr[s0:k]
                segs.append("%.1f..%.1f -> %.2f (sd %.2f)" % (seg[0, 0], seg[-1, 0], np.median(seg[:, 1]), seg[:, 1].std()))
                s0 = k
        print(name + ":", "; ".join(segs))

    # 4th floor (> 15 m)
    summarize("F4_north_edge_y_by_x", edge_y(15.0, -14, 40, "N"))
    summarize("F4_south_edge_y_by_x", edge_y(15.0, -14, 40, "S", ylo=-12))
    summarize("F4_west_edge_x_by_y", edge_x(15.0, -12, 26, "W"))
    summarize("F4_east_edge_x_by_y", edge_x(15.0, -12, 26, "E"))
    # 3-storey parapet (> 10.5 m)
    summarize("F3_north_edge_y_by_x", edge_y(10.5, -14, 40, "N", ylo=-3))
    summarize("F3_south_edge_y_by_x", edge_y(10.5, 0, 40, "S", ylo=-12))
    summarize("F3_east_edge_x_by_y", edge_x(10.5, -4, 26, "E"))
    summarize("F3_west_edge_x_by_y", edge_x(10.5, -26, 26, "W", xlo=-20))
    summarize("stem_east_edge_x_by_y", edge_x(10.5, -24, -4, "E", xhi=0))
    summarize("stem_west_edge_x_by_y", edge_x(10.5, -24, -4, "W", xlo=-20))
    # tall central element (> 19 m)
    summarize("T_north_edge_y_by_x", edge_y(19.0, -14, 40, "N"))
    summarize("T_south_edge_y_by_x", edge_y(19.0, -14, 40, "S"))
    summarize("T_west_edge_x_by_y", edge_x(19.0, -14, 26, "W"))
    summarize("T_east_edge_x_by_y", edge_x(19.0, -14, 26, "E"))
    # west wing (> 2.5 m) west and north edges
    summarize("WW_west_edge_x_by_y", edge_x(2.5, -8, 24, "W", xhi=-14))
    summarize("WW_north_edge_y_by_x", edge_y(2.5, -40, -13, "N"))
    summarize("WW_south_edge_y_by_x", edge_y(2.5, -40, -13, "S", ylo=-12))

    # box stats, building class
    boxes = {
        "west_wing_core": (-34, -14, -4, 19), "west_wing_parapet_W": (-35.6, -34.4, -5, 20),
        "SW_bump": (-38.5, -32.5, -2.8, 0.5),
        "main_south_strip": (-10, 30, -3, -0.5), "main_east_strip": (31, 35, 0, 15), "main_north_strip_E": (15, 32, 21, 23.8),
        "main_north_strip_W": (-2, 5, 21.5, 23.8), "F4_core": (0, 28, 4, 18), "F4_north_bay": (7, 13, 21.5, 23.8),
        "NE_projection": (32.8, 38.5, 17, 20.4), "NE_strip": (28, 32, 17, 20.4),
        "central_tall": (-7.5, -2.5, -1, 7), "stem_north": (-12.5, -4.5, -8, -2), "stem_mid": (-12.5, -4.5, -16, -9),
        "stem_south": (-12.5, -4.5, -23.5, -17), "vest_W": (-15.5, -13.3, -21.5, -16.5), "vest_E": (-3.6, -1.4, -21.5, -16.5),
        "south_anomaly": (-2, 22, -6.2, -3.6), "peirce": (-20, 10, -29, -25),
    }
    bs = {}
    for name, (bx0, bx1, by0, by1) in boxes.items():
        m = (x > bx0) & (x < bx1) & (y > by0) & (y < by1)
        r = {}
        for lab, mm in (("bld", m & bld), ("veg", m & veg), ("all", m & ~np.isin(cls, [7, 18]))):
            hh = h[mm]
            r[lab] = None if hh.size == 0 else {"n": int(hh.size), "p10": round(float(np.percentile(hh, 10)), 2),
                                                 "p50": round(float(np.median(hh)), 2), "p90": round(float(np.percentile(hh, 90)), 2),
                                                 "max": round(float(hh.max()), 2)}
        bs[name] = r
        print("BOX %-20s bld %s | veg %s" % (name, r["bld"], (r["veg"] or {}).get("n")))
    out["boxes"] = {k: {"box": boxes[k], **v} for k, v in bs.items()}

    # colour heightmap, 8 px per metre, building returns in colour, vegetation-only cells in dark green
    sc = 8
    Wd, Hd = int((gx1 - gx0) * sc), int((gy1 - gy0) * sc)
    big = np.kron(np.flipud(np.nan_to_num(B, nan=-9.0)), np.ones((sc // 2, sc // 2)))
    vbig = np.kron(np.flipud(np.nan_to_num(V, nan=-9.0)), np.ones((sc // 2, sc // 2)))
    v = np.clip(big / 22.0, 0, 1)
    stops = np.array([[20, 20, 90], [30, 140, 160], [80, 200, 60], [230, 220, 40], [230, 90, 30], [255, 255, 255]], float)
    pos = v * (len(stops) - 1)
    i0 = np.clip(pos.astype(int), 0, len(stops) - 2)
    f = (pos - i0)[..., None]
    rgb = stops[i0] * (1 - f) + stops[i0 + 1] * f
    nob = big < -5
    rgb[nob] = [0, 0, 0]
    rgb[nob & (vbig > 6)] = [0, 70, 0]
    img = Image.fromarray(rgb.astype(np.uint8))
    dr = ImageDraw.Draw(img)
    for gx in range(-44, 45, 2):
        dr.line([((gx - gx0) * sc, 0), ((gx - gx0) * sc, Hd)], fill=(70, 70, 70) if gx % 10 else (150, 150, 150), width=1)
    for gy in range(-30, 31, 2):
        dr.line([(0, (gy1 - gy) * sc), (Wd, (gy1 - gy) * sc)], fill=(70, 70, 70) if gy % 10 else (150, 150, 150), width=1)
    dr.line([((px - gx0) * sc, (gy1 - py) * sc) for px, py in ring], fill=(255, 0, 255), width=2)
    for gx in range(-40, 45, 10):
        dr.text(((gx - gx0) * sc + 2, 2), "x%d" % gx, fill=(255, 255, 255))
    for gy in range(-30, 31, 10):
        dr.text((2, (gy1 - gy) * sc + 2), "y%d" % gy, fill=(255, 255, 255))
    leg = "class-6 height: blue 0, teal 4.4, green 8.8, yellow 13.2, orange 17.6, white 22 m; dark green = trees >6 m; magenta = GIS ring"
    dr.rectangle([0, Hd - 14, Wd, Hd], fill=(0, 0, 0))
    dr.text((4, Hd - 13), leg, fill=(255, 255, 255))
    img.save(OUT / "lidar_fine_heightmap.jpg", quality=90)
    (OUT / "lidar_fine_edges.json").write_text(json.dumps(out, indent=0), encoding="utf-8")
    print("wrote", OUT / "lidar_fine_heightmap.jpg")


if __name__ == "__main__":
    main()
