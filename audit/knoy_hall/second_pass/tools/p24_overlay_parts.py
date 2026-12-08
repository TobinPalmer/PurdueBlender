"""Check the first-pass partition trace against the calibrated p24 typical plan (L2-L4).

Draws p24 vectors (p24_core_extract.py JSON) in black, the first-pass L2 partition components
(inspect_knoy_partitions.py JSON, PCA centre lines) in red, the footprint ring in green and optional
proposed rects in blue. Read-only on the repo. Usage:
  python p24_overlay_parts.py <p24_local.json> <parts.json> <out_dir>
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

WC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(WC, "modular", "buildings"))
import build_knoy_hall_geometry as G  # noqa: E402

p24 = json.load(open(sys.argv[1]))
parts = json.load(open(sys.argv[2]))
out = sys.argv[3]
os.makedirs(out, exist_ok=True)
L = p24["segs"]
L2 = []
for name, items in parts["objects"].items():
    if "L2_TypicalPlan" in name:
        L2 += [it for it in items if "a" in it]
ring = [G.P["v%d" % i] for i in range(29)]
print("p24 segs", len(L), "L2 components", len(L2))


def zoom(name, x0, y0, x1, y1, s=55, marks=()):
    W, H = int((x1 - x0) * s) + 80, int((y1 - y0) * s) + 60
    im = Image.new("RGB", (W, H), (255, 255, 255))
    dr = ImageDraw.Draw(im)

    def P(x, y):
        return (40 + (x - x0) * s, 20 + (y1 - y) * s)
    step = 1 if s >= 20 else 5
    for gx in range(int(math.floor(x0)), int(math.ceil(x1)) + 1):
        if gx % step:
            continue
        dr.line([P(gx, y0), P(gx, y1)], fill=(205, 225, 255) if (gx // step) % 2 else (150, 190, 255), width=1)
        if (gx // step) % 2 == 0:
            dr.text((P(gx, y0)[0] - 8, H - 18), str(gx), fill=(0, 60, 200))
    for gy in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
        if gy % step:
            continue
        dr.line([P(x0, gy), P(x1, gy)], fill=(205, 225, 255) if (gy // step) % 2 else (150, 190, 255), width=1)
        if (gy // step) % 2 == 0:
            dr.text((2, P(x0, gy)[1] - 6), str(gy), fill=(0, 60, 200))
    dr.line([P(*ring[i]) for i in range(29)] + [P(*ring[0])], fill=(60, 200, 60), width=2)
    for (ax, ay, bx, by, lw) in L:
        if max(ax, bx) < x0 or min(ax, bx) > x1 or max(ay, by) < y0 or min(ay, by) > y1:
            continue
        dr.line([P(ax, ay), P(bx, by)], fill=(30, 30, 30), width=2 if lw >= 0.5 else 1)
    for it in L2:
        (ax, ay), (bx, by) = it["a"], it["b"]
        if max(ax, bx) < x0 or min(ax, bx) > x1 or max(ay, by) < y0 or min(ay, by) > y1:
            continue
        dr.line([P(ax, ay), P(bx, by)], fill=(230, 30, 30), width=2)
    for (rx0, ry0, rx1, ry1, col) in marks:
        dr.rectangle([P(rx0, ry1), P(rx1, ry0)], outline=col, width=2)
    im.save(os.path.join(out, name), quality=90)


blue = (20, 60, 230)
prop = [(-16.55, -2.25, -12.1, 5.0, blue), (-9.1, -1.0, -6.9, 2.15, blue)]
zoom("ovl_core.jpg", -19, -17, -3, 8, marks=prop)
zoom("ovl_tower.jpg", -18, 21, -3, 37)
zoom("ovl_south.jpg", -18, -48, 18, -14, s=30)
zoom("ovl_north.jpg", -18, -16, 18, 48, s=22)
zoom("ovl_all.jpg", -30, -55, 30, 55, s=12)
