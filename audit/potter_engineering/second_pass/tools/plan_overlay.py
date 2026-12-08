"""plan_overlay.py - draw the model's int_b wall lines (SPECS[level]) and exterior edges
on a registered 2016 plan image.  usage: python plan_overlay.py <wc> <level> <plan.jpg> <out.png> [scale] [x0 x1 y0 y1]
mapping x = (px-48)/12, y = 60-(py-24)/12 (all registered plans share it; checked 2026-12-08 00:08Z)."""
import re
import sys
from PIL import Image, ImageDraw

wc, lv, plan, out = sys.argv[1:5]
S = float(sys.argv[5]) if len(sys.argv) > 5 else 1.3
win = list(map(float, sys.argv[6:10])) if len(sys.argv) > 9 else None
src = open(wc + r"\modular\buildings\second_pass\build_potter_engineering_int_b.py", encoding="utf-8").read()
a = src.index("def X(")
b = src.index("WALLS = {}")
ns = {"Z1": 4.67, "ZB": -0.0, "FULL_B": 4.0, "math": __import__("math")}
exec(src[a:b], ns)
SPECS, EH, EV = ns["SPECS"], ns["EDGES_H"], ns["EDGES_V"]

im = Image.open(plan).convert("RGB")
if win:
    x0, x1, y0, y1 = win
    box = (int(48 + 12 * x0), int(24 + 12 * (60 - y1)), int(48 + 12 * x1), int(24 + 12 * (60 - y0)))
else:
    box = (0, 0, im.size[0], im.size[1])
im = im.crop(box)
im = im.resize((int(im.size[0] * S), int(im.size[1] * S)), Image.LANCZOS)
d = ImageDraw.Draw(im)


def P(x, y):
    return ((48 + 12 * x - box[0]) * S, (24 + 12 * (60 - y) - box[1]) * S)


for (y, lo, hi, inw, kind) in EH:
    d.line([P(lo, y), P(hi, y)], fill=(0, 90, 255), width=2)
for (x, lo, hi, inw, kind) in EV:
    d.line([P(x, lo), P(x, hi)], fill=(0, 90, 255), width=2)
for (ax, c, lo, hi, doors, s, h) in SPECS[lv]:
    if ax == "x":
        d.line([P(c, lo), P(c, hi)], fill=(230, 0, 0), width=2)
        for dd in doors:
            d.ellipse([P(c, dd)[0] - 3, P(c, dd)[1] - 3, P(c, dd)[0] + 3, P(c, dd)[1] + 3], outline=(0, 170, 0), width=2)
    else:
        d.line([P(lo, c), P(hi, c)], fill=(230, 0, 0), width=2)
        for dd in doors:
            d.ellipse([P(dd, c)[0] - 3, P(dd, c)[1] - 3, P(dd, c)[0] + 3, P(dd, c)[1] + 3], outline=(0, 170, 0), width=2)
im.save(out)
print("wrote", out, im.size, len(SPECS[lv]), "walls")
