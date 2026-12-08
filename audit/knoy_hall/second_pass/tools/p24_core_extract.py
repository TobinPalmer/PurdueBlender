"""Extract p24 (Gateway 2018 massing study, typical plan L2-L4) vectors and room labels in asset-local metres.

Calibration: the same 4-anchor similarity fit as the research lead's
cache/knoy_hall/refs/measure_p24_openings.py (v26, v25, v14, v15 matched to the extreme plan vertices).
Writes JSON + gridded zoom images to <out>. Read-only on the repo. Usage:
  python p24_core_extract.py <out_dir>
"""
import json, math, os, sys
import numpy as np
import fitz
from PIL import Image, ImageDraw

WC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(WC, "modular", "buildings"))
import build_knoy_hall_geometry as G  # noqa: E402

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
doc = fitz.open(os.path.join(WC, "audit", "complete_knoy", "2018-05-31_knoy_massing_studies.pdf"))
pg = doc[23]
segs = []
for d in pg.get_drawings():
    r = d["rect"]
    if r.x1 < 270 or r.x0 > 505 or r.y1 < 130 or r.y0 > 605:
        continue
    col = d.get("color")
    if col and len(col) == 3 and ((col[0] > 0.6 and col[1] < 0.3) or (col[1] > 0.5 and col[0] < 0.4)):
        continue
    for it in d["items"]:
        if it[0] == "l":
            segs.append((it[1].x, it[1].y, it[2].x, it[2].y, d.get("width") or 0.0))
        elif it[0] == "re":
            q = it[1]
            for (a, b, c, e) in ((q.x0, q.y0, q.x1, q.y0), (q.x1, q.y0, q.x1, q.y1),
                                 (q.x1, q.y1, q.x0, q.y1), (q.x0, q.y1, q.x0, q.y0)):
                segs.append((a, b, c, e, d.get("width") or 0.0))
pts = [(x, y) for s in segs for (x, y) in ((s[0], s[1]), (s[2], s[3])) if not (x < 301.5 or (y > 430 and x > 466))]
anchors = [("v26", min([p for p in pts if p[1] > 595], key=lambda p: p[0])),
           ("v25", max([p for p in pts if p[1] > 595], key=lambda p: p[0])),
           ("v14", min(pts, key=lambda p: p[1])),
           ("v15", max([p for p in pts if p[1] < 180], key=lambda p: p[0]))]
A, B = [], []
for nm, (px, py) in anchors:
    gx, gy = G.P[nm]
    A += [[px, py, 1, 0], [-py, px, 0, 1]]
    B += [gx, gy]
(a, b, tx, ty), *_ = np.linalg.lstsq(np.array(A, float), np.array(B, float), rcond=None)


def T(px, py):                      # same map as measure_p24_openings.pdf_to_gis (qy = -py)
    return (a * px + b * py + tx, b * px - a * py + ty)


info = {"scale_m_per_pt": math.hypot(a, b), "rot_deg": math.degrees(math.atan2(b, a)), "residuals": {}}
for nm, p in anchors:
    e = T(*p)
    info["residuals"][nm] = round(math.hypot(e[0] - G.P[nm][0], e[1] - G.P[nm][1]), 3)
words = []
for x0, y0, x1, y1, w, *_ in pg.get_text("words"):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if 260 < cx < 515 and 120 < cy < 615:
        lx, ly = T(cx, cy)
        words.append({"w": w, "x": round(lx, 2), "y": round(ly, 2)})
L = []
for (x1, y1, x2, y2, lw) in segs:
    p, q = T(x1, y1), T(x2, y2)
    L.append([round(p[0], 3), round(p[1], 3), round(q[0], 3), round(q[1], 3), round(lw, 3)])
json.dump({"calibration": info, "words": words, "segs": L}, open(os.path.join(out, "p24_local.json"), "w"))
print("calibration", info, "words", len(words), "segs", len(L))
ring = [G.P["v%d" % i] for i in range(29)]


def zoom(name, x0, y0, x1, y1, s=55, marks=()):
    W, H = int((x1 - x0) * s) + 80, int((y1 - y0) * s) + 60
    im = Image.new("RGB", (W, H), (255, 255, 255))
    dr = ImageDraw.Draw(im)

    def P(x, y):
        return (40 + (x - x0) * s, 20 + (y1 - y) * s)
    for gx in range(int(math.floor(x0)), int(math.ceil(x1)) + 1):
        dr.line([P(gx, y0), P(gx, y1)], fill=(205, 225, 255) if gx % 2 else (150, 190, 255), width=1)
        if gx % 2 == 0:
            dr.text((P(gx, y0)[0] - 8, H - 18), str(gx), fill=(0, 60, 200))
    for gy in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
        dr.line([P(x0, gy), P(x1, gy)], fill=(205, 225, 255) if gy % 2 else (150, 190, 255), width=1)
        if gy % 2 == 0:
            dr.text((2, P(x0, gy)[1] - 6), str(gy), fill=(0, 60, 200))
    dr.line([P(*ring[i]) for i in range(29)] + [P(*ring[0])], fill=(60, 200, 60), width=2)
    for (ax, ay, bx, by, lw) in L:
        if max(ax, bx) < x0 or min(ax, bx) > x1 or max(ay, by) < y0 or min(ay, by) > y1:
            continue
        dr.line([P(ax, ay), P(bx, by)], fill=(30, 30, 30), width=2 if lw >= 0.5 else 1)
    for (rx0, ry0, rx1, ry1, col) in marks:
        dr.rectangle([P(rx0, ry1), P(rx1, ry0)], outline=col, width=2)
    for wd in words:
        if x0 <= wd["x"] <= x1 and y0 <= wd["y"] <= y1:
            dr.text(P(wd["x"], wd["y"]), wd["w"], fill=(200, 0, 160))
    im.save(os.path.join(out, name), quality=90)


red, orange = (230, 30, 30), (255, 140, 0)
zoom("zoom_core.jpg", -19, -17, -3, 8, marks=[(-14.35, -5.84, -11.81, -1.36, red), (-9.5, -5.8, -7.7, -3.6, red)])
zoom("zoom_tower.jpg", -18, 21, -3, 37, marks=[])
zoom("zoom_south.jpg", -18, -48, 18, -14, s=30, marks=[])
zoom("zoom_north.jpg", -18, -16, 18, 48, s=22, marks=[])
