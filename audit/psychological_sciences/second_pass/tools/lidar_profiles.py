"""LiDAR section profiles across PSYC faces (Indiana 3DEP 2018, cached local-frame npz).

Purpose: locate face lines and parapet/roof steps independently of the (offset) Esri imagery, so the
z20 ortho features (cream band south of the main block, NE stair block, west-wing south band) can be
classified as roof or facade.  Measurements only.

Output: audit/psychological_sciences/second_pass/research/lidar_profiles.txt
Each profile: 0.5 m bins along the section, value = max single-return height above z0 within a
1.0 m wide swath (or '-' when no single-return point, '.' ground-only).
"""
import json
from pathlib import Path

import numpy as np

WC = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences")
OUT = WC / "audit/psychological_sciences/second_pass/research"


def main():
    rep = json.loads((OUT / "lidar_analysis.json").read_text())
    z0 = rep["z0_ground_median_m_navd88"]
    d = np.load(CACHE / "lidar/psyc_lidar_local.npz")
    x, y, z, cls, nr = d["x"], d["y"], d["z"], d["cls"], d["nr"]
    h = z - z0
    single = (nr == 1) & (cls != 2)
    gnd = cls == 2
    lines = ["LiDAR section profiles, z0=%.2f m. Bin 0.5 m, swath 1.0 m. Value = max single-return non-ground height (m);"
             " '.' ground-only bin; '-' no points." % z0, ""]

    def prof(label, axis, fixed, a0, a1, step=0.5, half=0.5):
        lines.append("== %s (%s fixed=%.1f, %s %.1f..%.1f)" % (label, "x" if axis == "y" else "y", fixed, axis, a0, a1))
        if axis == "y":
            sw = (x >= fixed - half) & (x < fixed + half)
            coord = y
        else:
            sw = (y >= fixed - half) & (y < fixed + half)
            coord = x
        out = []
        a = a0
        while a < a1 - 1e-9:
            m = sw & (coord >= a) & (coord < a + step)
            mb = m & single
            if mb.any():
                v = "%.1f" % float(h[mb].max())
            elif (m & gnd).any():
                v = "."
            else:
                v = "-"
            out.append("%6.1f:%s" % (a, v))
            a += step
        for i in range(0, len(out), 10):
            lines.append("  " + "  ".join(out[i:i + 10]))
        lines.append("")

    # N-S sections through the main block south face / cream band and the F4 step
    for xf in (-30.0, -22.0, -8.0, 0.0, 8.0, 16.0, 24.0, 31.0, 34.0):
        prof("NS x=%.0f" % xf, "y", xf, -10.0, 28.0)
    # E-W sections: east face of east strip, NE stair block, west face of west wing
    for yf in (-1.0, 5.0, 12.0, 18.0, 21.5, 23.0):
        prof("EW y=%.1f" % yf, "x", yf, 24.0, 44.0)
    for yf in (-1.0, 8.0, 18.0):
        prof("EW-west y=%.1f" % yf, "x", yf, -44.0, -28.0)
    # penthouse / F4 section across x at y=3
    prof("EW-mid y=3.0", "x", 3.0, -16.0, 30.0)
    (OUT / "lidar_profiles.txt").write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUT / "lidar_profiles.txt", len(lines), "lines")


if __name__ == "__main__":
    main()
