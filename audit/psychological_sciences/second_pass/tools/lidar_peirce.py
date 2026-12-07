"""Registration check for PSYC reference photos: LiDAR heights over the attached Peirce Hall block.

Question: do the 2014 Commons sign photo (PSYC-V2) and the Purdue Events Peirce photo (P1) show
PSYC's own west face, or Peirce Hall's west/north faces (OSM Peirce polygon, convex NW corner at
about (-28.0, -24.9))?  Measurements only; interpretation goes to discrepancy_checklist.md.

Input : cache/psychological_sciences/lidar/psyc_lidar_local.npz (Indiana 3DEP 2018, local frame)
        research/second_pass/buildings/psychological_sciences/sources/current_world_imagery.jpg
Output: audit/psychological_sciences/second_pass/research/lidar_peirce_{map.txt,stats.json}
        cache/psychological_sciences/research/ortho_peirce_crop.jpg (grid overlay, for inspection)
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

WC = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences")
OUT = WC / "audit/psychological_sciences/second_pass/research"
ORTHO = WC / "research/second_pass/buildings/psychological_sciences/sources/current_world_imagery.jpg"
CH = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"

PEIRCE_OSM = [(-28.0, -24.9), (-27.6, -43.8), (-27.6, -45.6), (-27.5, -50.5), (-11.9, -50.2), (-4.4, -50.0),
              (-4.5, -43.9), (11.6, -43.6), (11.2, -24.3), (-3.2, -24.5), (-12.8, -24.7)]


def main():
    rep = json.loads((OUT / "lidar_analysis.json").read_text())
    z0 = rep["z0_ground_median_m_navd88"]
    d = np.load(CACHE / "lidar/psyc_lidar_local.npz")
    x, y, z, cls, nr = d["x"], d["y"], d["z"], d["cls"], d["nr"]
    h = z - z0
    stats = {"z0": z0, "extent": [float(x.min()), float(x.max()), float(y.min()), float(y.max())]}
    print("extent x %.1f..%.1f  y %.1f..%.1f  n=%d" % (x.min(), x.max(), y.min(), y.max(), len(x)))
    bld = (cls == 1) & (nr == 1)
    veg = (cls == 1) & (nr > 1)
    gnd = cls == 2

    # 1 m ASCII map, building proxy max height
    X0, X1, Y0, Y1 = -46, 22, -66, -2
    lines = ["Single-return (building proxy) DSM, 1 m cells, max height above z0=%.2f m, rounded." % z0,
             "0-9 digits, A=10 B=11 C=12 D=13 E=14 F=15 G=16 H=17 I=18; ' ' none; '*' veg>8 m; '.' ground only.",
             "Row label = cell south edge y; col k covers x in [%d+k, %d+k)." % (X0, X0 + 1),
             "       " + "".join(("|" if xx % 10 == 0 else ("+" if xx % 2 == 0 else " ")) for xx in range(X0, X1))]
    ix = np.floor(x).astype(int)
    iy = np.floor(y).astype(int)
    for yy in range(Y1 - 1, Y0 - 1, -1):
        row = ""
        sel_y = iy == yy
        for xx in range(X0, X1):
            m = sel_y & (ix == xx)
            if not m.any():
                row += "?"
                continue
            mb = m & bld
            if mb.any():
                v = int(round(max(0.0, h[mb].max())))
                if v <= 1 and (m & veg).any() and h[m & veg].max() > 8:
                    row += "*"
                else:
                    row += CH[min(v, 35)]
            elif (m & veg).any() and h[m & veg].max() > 8:
                row += "*"
            else:
                row += "."
        lines.append("%5d %s%s|" % (yy, "|" if yy % 10 == 0 else " ", row))
    txt = "\n".join(lines)
    (OUT / "lidar_peirce_map.txt").write_text(txt, encoding="utf-8")
    print(txt)

    # box statistics (building proxy, roof-level percentiles)
    boxes = {
        "peirce_west_part_x-27.5..-13_y-50..-25.5": (-27.5, -13.0, -50.0, -25.5),
        "peirce_nw_quarter_x-27.5..-20_y-33..-25.5": (-27.5, -20.0, -33.0, -25.5),
        "peirce_west_strip_x-27.5..-24_y-50..-25.5": (-27.5, -24.0, -50.0, -25.5),
        "peirce_middle_x-12.5..-4.5_y-50..-25": (-12.5, -4.5, -50.0, -25.0),
        "peirce_east_part_x-4..11_y-43..-25": (-4.0, 11.0, -43.0, -25.0),
        "open_area_west_of_stem_x-30..-16_y-23..-8": (-30.0, -16.0, -23.0, -8.0),
        "open_area_east_of_stem_x0..11_y-23..-5": (0.0, 11.0, -23.0, -5.0),
        "south_of_peirce_x-28..11_y-62..-51": (-28.0, 11.0, -62.0, -51.0),
        "psyc_stem_x-12.5..-4.5_y-23.5..-7": (-12.5, -4.5, -23.5, -7.0),
    }
    stats["boxes"] = {}
    for k, (a, b, c, e) in boxes.items():
        m = (x >= a) & (x < b) & (y >= c) & (y < e)
        hb = h[m & bld]
        hg = h[m & gnd]
        rec = {"n_bld": int(hb.size), "n_gnd": int(hg.size), "n_veg": int((m & veg).sum())}
        if hb.size:
            rec.update({q: round(float(np.percentile(hb, p)), 2) for q, p in
                        (("p10", 10), ("p50", 50), ("p90", 90), ("p99", 99))})
            hist, edges = np.histogram(hb, bins=np.arange(-1, 26, 1))
            rec["hist_1m_from_-1"] = [int(v) for v in hist]
        if hg.size:
            rec["ground_p50"] = round(float(np.median(hg)), 2)
        stats["boxes"][k] = rec
        print(k, rec)

    # west-face profile of Peirce: for each y (1 m), the westmost x where building proxy > 9 m
    prof = []
    for yy in range(-60, -4):
        m = (iy == yy) & bld & (h > 9.0) & (x > -45) & (x < -10)
        prof.append([yy, round(float(x[m].min()), 2) if m.any() else None])
    stats["west_edge_x_of_h_gt_9m_by_y"] = prof
    prof2 = []
    for xx in range(-34, 14):
        m = (ix == xx) & bld & (h > 9.0) & (y > -40) & (y < -5)
        prof2.append([xx, round(float(y[m].max()), 2) if m.any() else None])
    stats["north_edge_y_of_h_gt_9m_by_x_(y<-5)"] = prof2
    (OUT / "lidar_peirce_stats.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")

    # ortho crop with 5 m grid and the OSM Peirce outline
    im = Image.open(ORTHO).convert("RGB")
    W, H = im.size
    print("ortho size", W, H)

    def px(xl, yl):
        return 621 + xl / 0.1696, 493 - yl / 0.222

    l, t = px(-48, 2)
    r, b = px(24, -68)
    l, t, r, b = max(0, int(l)), max(0, int(t)), min(W, int(r)), min(H, int(b))
    crop = im.crop((l, t, r, b))
    sc = 3
    crop = crop.resize((crop.width * sc, crop.height * sc), Image.LANCZOS)
    dr = ImageDraw.Draw(crop)
    for gx in range(-45, 25, 5):
        X = (px(gx, 0)[0] - l) * sc
        dr.line([(X, 0), (X, crop.height)], fill=(255, 255, 0) if gx % 10 == 0 else (120, 120, 0), width=1)
        if gx % 10 == 0:
            dr.text((X + 2, 2), str(gx), fill=(255, 255, 0))
    for gy in range(-65, 5, 5):
        Y = (px(0, gy)[1] - t) * sc
        dr.line([(0, Y), (crop.width, Y)], fill=(0, 255, 255) if gy % 10 == 0 else (0, 120, 120), width=1)
        if gy % 10 == 0:
            dr.text((2, Y + 2), str(gy), fill=(0, 255, 255))
    pts = [((px(a, c)[0] - l) * sc, (px(a, c)[1] - t) * sc) for a, c in PEIRCE_OSM]
    dr.line(pts + [pts[0]], fill=(255, 0, 255), width=2)
    crop.save(CACHE / "research/ortho_peirce_crop.jpg", quality=88)
    print("crop", crop.size)


if __name__ == "__main__":
    main()
