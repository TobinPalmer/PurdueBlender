"""Extract interior partitions from the registered 2016 Potter plan rasters (plain Python).

usage: python extract_partitions.py <out_json> [<debug_dir>]

Per floor: render the plan in the asset-local frame (40 px/m), blank the PDF text words, threshold dark ink,
apply a 3x3 morphological opening (drops door swings, hatching and thin fixture lines), then find
horizontal and vertical wall runs and merge them into axis-aligned rectangles. Rectangles near the
exterior envelope are dropped (the exterior walls are modelled separately). Output is asset-local metres.
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

from plan_raster import local_raster, words_local

PXM = 40.0
X0, X1, Y0, Y1 = -1.0, 60.0, -9.0, 61.0

# Envelope polygons (asset-local) used to discard exterior walls; inset by EDGE metres.
MAIN = box(8.7, 2.15, 58.3, 51.75)
SOUTHPROJ = box(8.7, -7.5, 25.4, 2.15)
NE_TOWER = box(48.2, 51.75, 52.7, 59.37)
SE_TOWER = box(48.35, -5.46, 52.7, 2.15)
WEST_BSMT = box(0.42, 19.3, 8.7, 45.4)
NW_NOTCH = box(8.7, 42.0, 18.3, 51.75)
ENVELOPE = {
    "basement": unary_union([MAIN, SOUTHPROJ, NE_TOWER, SE_TOWER, WEST_BSMT]),
    "mezzanine": unary_union([MAIN, SOUTHPROJ]),
    "first": unary_union([MAIN, SOUTHPROJ, NE_TOWER, SE_TOWER]).difference(NW_NOTCH),
    "second": unary_union([MAIN, SOUTHPROJ, NE_TOWER, SE_TOWER]).difference(NW_NOTCH),
    "third": unary_union([MAIN, SOUTHPROJ, NE_TOWER, SE_TOWER]).difference(NW_NOTCH),
    "penthouse": unary_union([box(27.3, 11.0, 39.9, 43.0), box(15.0, 31.0, 27.3, 39.0)]),
}
EDGE = 0.55
MINLEN = 0.75  # metres
MIN_T, MAX_T = 0.06, 0.55


def shift_and(m, k=1):
    out = m.copy()
    for dy in (-k, 0, k):
        for dx in (-k, 0, k):
            out &= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


def shift_or(m, k=1):
    out = m.copy()
    for dy in (-k, 0, k):
        for dx in (-k, 0, k):
            out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


def row_runs(mask, minlen):
    """dict row -> list of (c0, c1) runs with length >= minlen."""
    res = {}
    for r in range(mask.shape[0]):
        row = mask[r]
        if not row.any():
            continue
        d = np.diff(np.concatenate(([0], row.astype(np.int8), [0])))
        starts = np.where(d == 1)[0]
        ends = np.where(d == -1)[0]
        keep = [(a, b) for a, b in zip(starts, ends) if b - a >= minlen]
        if keep:
            res[r] = keep
    return res


def merge_runs(runs):
    """Merge runs in consecutive rows whose extents overlap strongly -> rectangles (r0, r1, c0, c1)."""
    active = []  # [r0, rlast, c0, c1]
    done = []
    for r in sorted(runs):
        new_active = []
        used = set()
        for a in active:
            if a[1] != r - 1:
                done.append(a)
                continue
            matched = False
            for i, (c0, c1) in enumerate(runs[r]):
                if i in used:
                    continue
                ov = min(c1, a[3]) - max(c0, a[2])
                if ov > 0.7 * min(c1 - c0, a[3] - a[2]):
                    used.add(i)
                    new_active.append([a[0], r, min(a[2], c0), max(a[3], c1)])
                    matched = True
                    break
            if not matched:
                done.append(a)
        for i, (c0, c1) in enumerate(runs[r]):
            if i not in used:
                new_active.append([r, r, c0, c1])
        active = new_active
    done.extend(active)
    return done


def extract(floor, debug_dir=None):
    im = local_raster(floor, X0, X1, Y0, Y1, PXM)
    im = im.copy()
    H, W = im.shape[:2]
    labels = []
    for (wx0, wy0, wx1, wy1, txt) in words_local(floor):
        c0 = int((wx0 - X0) * PXM) - 2
        c1 = int((wx1 - X0) * PXM) + 2
        r0 = int((Y1 - wy1) * PXM) - 2
        r1 = int((Y1 - wy0) * PXM) + 2
        if c1 < 0 or r1 < 0 or c0 >= W or r0 >= H:
            continue
        im[max(r0, 0):min(r1, H), max(c0, 0):min(c1, W)] = 255
        labels.append([txt, round((wx0 + wx1) / 2, 2), round((wy0 + wy1) / 2, 2)])
    dark = im.max(axis=2) < 100
    opened = shift_or(shift_and(dark, 1), 1)
    env = ENVELOPE[floor].buffer(-EDGE)
    rects = []
    minpx = int(MINLEN * PXM)
    # horizontal walls (runs along x)
    for r0, r1, c0, c1 in merge_runs(row_runs(opened, minpx)):
        t = (r1 - r0 + 1) / PXM
        if MIN_T <= t <= MAX_T:
            xa, xb = X0 + c0 / PXM, X0 + c1 / PXM
            yb, ya = Y1 - r0 / PXM, Y1 - (r1 + 1) / PXM
            rects.append(("h", xa, ya, xb, yb))
    # vertical walls (runs along y): transpose
    for c0, c1, r0, r1 in merge_runs(row_runs(opened.T, minpx)):
        t = (c1 - c0 + 1) / PXM
        if MIN_T <= t <= MAX_T:
            xa, xb = X0 + c0 / PXM, X0 + (c1 + 1) / PXM
            yb, ya = Y1 - r0 / PXM, Y1 - r1 / PXM
            rects.append(("v", xa, ya, xb, yb))
    walls = []
    for o, xa, ya, xb, yb in rects:
        g = box(xa, ya, xb, yb)
        inside = g.intersection(env).area / max(g.area, 1e-9)
        if inside < 0.6:
            continue
        clipped = g.intersection(ENVELOPE[floor].buffer(-0.25))
        if clipped.is_empty:
            continue
        bx = clipped.bounds
        walls.append([o] + [round(v, 3) for v in bx])
    if debug_dir:
        os.makedirs(debug_dir, exist_ok=True)
        vis = np.full((H, W, 3), 255, np.uint8)
        vis[dark] = (200, 200, 200)
        for o, xa, ya, xb, yb in walls:
            c0, c1 = int((xa - X0) * PXM), int((xb - X0) * PXM)
            r0, r1 = int((Y1 - yb) * PXM), int((Y1 - ya) * PXM)
            vis[r0:r1 + 1, c0:c1 + 1] = (220, 30, 30) if o == "h" else (30, 60, 220)
        Image.fromarray(vis).resize((W // 2, H // 2)).save(os.path.join(debug_dir, "partitions_%s.jpg" % floor), quality=85)
    return {"walls": walls, "labels": labels}


def main():
    out = sys.argv[1]
    dbg = sys.argv[2] if len(sys.argv) > 2 else None
    res = {"frame": "asset-local metres", "pxm": PXM, "edge_drop_m": EDGE, "min_len_m": MINLEN, "floors": {}}
    for floor in ("basement", "mezzanine", "first", "second", "third", "penthouse"):
        res["floors"][floor] = extract(floor, dbg)
        print(floor, "walls", len(res["floors"][floor]["walls"]), "labels", len(res["floors"][floor]["labels"]))
    json.dump(res, open(out, "w"), indent=0)


if __name__ == "__main__":
    main()
