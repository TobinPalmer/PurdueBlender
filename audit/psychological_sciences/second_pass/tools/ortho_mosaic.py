"""Mosaic Esri World Imagery tiles (tools/tiles.py output) into the PSYC local frame and cut inspection crops.

Usage: python ortho_mosaic.py <zoom>
Input : cache/psychological_sciences/ortho/z<zoom>/tiles.json + tiles
Output: cache/psychological_sciences/ortho/mosaic_z<zoom>.jpg (+ .json with the local-frame affine)
        cache/psychological_sciences/ortho/crops_z<zoom>/*.jpg (grid + GIS ring overlay, facade-lean strips)
Local frame = campus XY - manifest placement origin (-106.6966, -48.275).
Note: the imagery is not a true ortho; roofs lean north (away from a camera south of nadir), so south faces
show as thin strips north of their footprint line. Strips are cut so those leaning faces can be inspected.
"""
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences\ortho")
ORIGIN = (-106.6966, -48.275)
RING = [(-38.85, 0.969), (-35.346, 0.962), (-35.309, 20.927), (-12.22, 20.883), (-12.219, 21.404), (-11.382, 21.402),
        (-11.376, 24.121), (31.629, 24.039), (31.629, 24.344), (32.391, 24.342), (32.384, 20.761), (38.858, 20.749),
        (38.85, 16.53), (35.395, 16.537), (35.357, -3.324), (-3.913, -3.249), (-3.876, -6.319), (-3.938, -16.115),
        (-1.095, -16.12), (-1.106, -21.912), (-3.796, -21.906), (-3.801, -24.345), (-13.144, -24.327),
        (-13.139, -21.889), (-15.829, -21.883), (-15.818, -16.092), (-12.976, -16.098), (-12.958, -6.573),
        (-14.024, -6.571), (-14.024, -6.394), (-31.047, -6.361), (-31.047, -6.666), (-31.809, -6.665),
        (-31.802, -3.208), (-38.858, -3.195)]


def main():
    z = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    d = CACHE / ("z%d" % z)
    meta = json.loads((d / "tiles.json").read_text())
    tiles = meta["tiles"]
    for t in tiles:
        p = t["file"].split("_")
        t["tx"], t["ty"] = int(p[2]), int(p[3].split(".")[0])
    tx0 = min(t["tx"] for t in tiles); tx1 = max(t["tx"] for t in tiles)
    ty0 = min(t["ty"] for t in tiles); ty1 = max(t["ty"] for t in tiles)
    W, H = (tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256
    mos = Image.new("RGB", (W, H))
    for t in tiles:
        try:
            im = Image.open(d / t["file"]).convert("RGB")
        except Exception:
            continue
        mos.paste(im, ((t["tx"] - tx0) * 256, (t["ty"] - ty0) * 256))
    nw = [t for t in tiles if t["tx"] == tx0 and t["ty"] == ty0][0]
    se = [t for t in tiles if t["tx"] == tx1 and t["ty"] == ty1][0]
    X0, Y0 = nw["x_min"] - ORIGIN[0], nw["y_max"] - ORIGIN[1]   # local coords of mosaic pixel (0,0)
    X1, Y1 = se["x_max"] - ORIGIN[0], se["y_min"] - ORIGIN[1]
    sx, sy = W / (X1 - X0), H / (Y0 - Y1)                      # px per metre
    aff = {"zoom": z, "X0": X0, "Y0": Y0, "sx_px_per_m": sx, "sy_px_per_m": sy, "W": W, "H": H,
           "provider": meta["provider"]}
    (CACHE / ("mosaic_z%d.json" % z)).write_text(json.dumps(aff, indent=1))
    mos.save(CACHE / ("mosaic_z%d.jpg" % z), quality=92)
    print("mosaic", W, H, "m/px %.3f %.3f" % (1 / sx, 1 / sy))

    def px(x, y):
        return (x - X0) * sx, (Y0 - y) * sy

    out = CACHE / ("crops_z%d" % z)
    out.mkdir(exist_ok=True)

    def crop(name, x0, x1, y0, y1, scale, grid=5, ring=True, label_every=10):
        l, t = px(x0, y1); r, b = px(x1, y0)
        c = mos.crop((int(l), int(t), int(r), int(b)))
        c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
        dr = ImageDraw.Draw(c)
        if grid:
            for gx in range(int(math.ceil(x0 / grid)) * grid, int(x1) + 1, grid):
                X = (px(gx, 0)[0] - int(l)) * scale
                dr.line([(X, 0), (X, 6)], fill=(255, 255, 0), width=1)
                dr.line([(X, c.height - 6), (X, c.height)], fill=(255, 255, 0), width=1)
                if gx % label_every == 0:
                    dr.text((X + 2, 6), "x%d" % gx, fill=(255, 255, 0))
            for gy in range(int(math.ceil(y0 / grid)) * grid, int(y1) + 1, grid):
                Y = (px(0, gy)[1] - int(t)) * scale
                dr.line([(0, Y), (6, Y)], fill=(0, 255, 255), width=1)
                dr.line([(c.width - 6, Y), (c.width, Y)], fill=(0, 255, 255), width=1)
                if gy % label_every == 0:
                    dr.text((8, Y - 6), "y%d" % gy, fill=(0, 255, 255))
        if ring:
            pts = [((px(a, bb)[0] - int(l)) * scale, (px(a, bb)[1] - int(t)) * scale) for a, bb in RING]
            dr.line(pts + [pts[0]], fill=(255, 0, 255), width=1)
        c.save(out / (name + ".jpg"), quality=90)
        print(name, c.size)

    crop("psyc_full", -46, 46, -32, 30, 1.6 if z == 20 else 0.8)
    # south-facing faces lean north in this imagery: cut strips from the footprint line to ~4.5 m north
    crop("south_face_main_block", -6, 37, -5, 2.5, 4 if z == 20 else 2, grid=1, ring=True, label_every=5)
    crop("south_face_west_wing", -40, -12, -8, -1, 4 if z == 20 else 2, grid=1, ring=True, label_every=5)
    crop("stem_and_vestibules", -18, 2, -26, -2, 4 if z == 20 else 2, grid=1, ring=True, label_every=5)
    crop("north_strip_roof", -14, 40, 14, 30, 3 if z == 20 else 1.5, grid=1, ring=True, label_every=5)
    crop("east_end", 24, 46, -6, 28, 3 if z == 20 else 1.5, grid=1, ring=True, label_every=5)


if __name__ == "__main__":
    main()
