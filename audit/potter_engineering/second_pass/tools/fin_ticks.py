"""Detect precast fin ticks (and F1 pier projections) along each exterior wall from the registered 2016 plans.
usage: python fin_ticks.py <out.json>
Prints, per face and floor, the centres of dark tick runs found just outside the wall line.
"""
import json
import sys

import numpy as np

from plan_raster import local_raster

PXM = 40.0
# name: (axis along which the face runs, fixed coord, a0, a1, outward sign)
FACES = {
    "north": ("x", 51.75, 17.5, 49.0, +1),
    "east": ("y", 58.3, 1.5, 52.5, +1),
    "south": ("x", 2.15, 24.5, 49.0, -1),
    "west": ("y", 8.7, -8.0, 43.0, -1),
    "southproj_south": ("x", -7.5, 8.0, 26.0, -1),
    "north_westpart": ("x", 42.0, 8.0, 19.0, +1),
}


def band(floor, axis, c, a0, a1, sign):
    lo, hi = c - 1.2, c + 1.2
    if axis == "x":
        im = local_raster(floor, a0, a1, lo, hi, PXM)  # rows north->south
        dark = (im.max(axis=2) < 110)
        prof_rows = dark  # rows = across wall (y), cols = along wall (x)
        offs = hi - (np.arange(dark.shape[0]) + 0.5) / PXM  # y of each row
    else:
        im = local_raster(floor, lo, hi, a0, a1, PXM)  # cols west->east
        dark = (im.max(axis=2) < 110).T  # rows = across (x), cols = along (y, north->south)
        dark = dark[:, ::-1]  # cols south->north (increasing y)
        prof_rows = dark
        offs = lo + (np.arange(dark.shape[0]) + 0.5) / PXM
    return prof_rows, offs


def runs(v, minlen=2):
    out = []
    i = 0
    n = len(v)
    while i < n:
        if v[i]:
            j = i
            while j < n and v[j]:
                j += 1
            if j - i >= minlen:
                out.append((i, j))
            i = j
        else:
            i += 1
    return out


def main():
    res = {}
    for name, (axis, c, a0, a1, sign) in FACES.items():
        res[name] = {}
        for floor in ("first", "second", "third"):
            d, offs = band(floor, axis, c, a0, a1, sign)
            frac = d.mean(axis=1)
            wall_rows = np.where(frac > 0.45)[0]
            if len(wall_rows) == 0:
                res[name][floor] = {"error": "no wall line"}
                continue
            # outer edge of the wall line (farthest row in outward direction among wall rows near c)
            near = [r for r in wall_rows if abs(offs[r] - c) < 0.9]
            if not near:
                res[name][floor] = {"error": "wall line not near nominal"}
                continue
            outer = max(near, key=lambda r: sign * offs[r])
            outer_coord = float(offs[outer])
            step = 1 if sign * (offs[min(outer + 1, len(offs) - 1)] - offs[outer]) > 0 else -1
            rows = [outer + step * k for k in range(2, int(0.45 * PXM)) if 0 <= outer + step * k < len(offs)]
            prof = d[rows, :].mean(axis=0) > 0.25
            rr = runs(prof, 3)
            centres = [round(a0 + (i + j) / 2 / PXM, 2) for i, j in rr]
            widths = [round((j - i) / PXM, 2) for i, j in rr]
            res[name][floor] = {"outer_edge": round(outer_coord, 2), "tick_centres": centres, "tick_widths": widths}
            sp = np.diff(centres) if len(centres) > 1 else []
            print(name, floor, "edge %.2f" % outer_coord, "n=%d" % len(centres), "first/last", centres[:1], centres[-1:],
                  "median spacing", (round(float(np.median(sp)), 3) if len(sp) else None))
    json.dump(res, open(sys.argv[1], "w"), indent=1)


if __name__ == "__main__":
    main()
