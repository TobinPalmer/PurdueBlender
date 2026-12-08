"""Resample the Liu dissertation Fig. 3.19(d) Knoy 1st-floor plan into the local frame (north up)
with a 1 m grid, the footprint ring (green), the first-pass L1 trace (red, parts JSON from
inspect_knoy_partitions.py) and optional proposed walls (blue, JSON list [ax, ay, bx, by]).

Registration: the 4 ring corners hand-picked by the r01 reviewer (review_r01/tools/liu_l1_pix.json:
v26, v25, v14, v24), least-squares similarity, rms printed.  Read-only on the repo.
usage: python liu_l1_zoom.py <parts.json> <out_dir> [proposed.json]
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageOps

WC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(WC, "modular", "buildings"))
import build_knoy_hall_geometry as G  # noqa: E402

SRC = os.path.join(WC, "audit", "knoy_hall", "second_pass", "sources", "liu_dissertation_fig3_19d_knoy_ground_plan.jpg")
PIX = {"v26": (365.3, 151.3), "v25": (364.5, 414.0), "v14": (1112.0, 328.3), "v24": (572.5, 414.0)}

parts = json.load(open(sys.argv[1]))
out = sys.argv[2]
prop = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else []
SHOW_TRACE = os.environ.get("LIU_TRACE", "1") == "1"
os.makedirs(out, exist_ok=True)
L1 = []
for name, items in parts["objects"].items():
    if name.startswith("KNOY_Ground_TracePartition") and SHOW_TRACE:
        L1 += [it for it in items if "a" in it]


def similarity(src, dst):
    mu_s, mu_d = src.mean(0), dst.mean(0)
    s0, d0 = src - mu_s, dst - mu_d
    U, S, Vt = np.linalg.svd(d0.T @ s0 / len(src))
    D = np.eye(2)
    if np.linalg.det(U @ Vt) < 0:
        D[1, 1] = -1
    R = U @ D @ Vt
    c = np.trace(np.diag(S) @ D) / (s0 ** 2).sum(1).mean()
    return c, R, mu_d - c * R @ mu_s


names = sorted(PIX)
src = np.array([G.P[n] for n in names])
dst = np.array([PIX[n] for n in names]) * np.array([1, -1])
c, R, t = similarity(src, dst)
res = np.hypot(*(((c * (R @ src.T)).T + t) - dst).T) / c
print("scale %.3f px/m rot %.2f deg rms %.2f m max %.2f m" % (
    c, math.degrees(math.atan2(R[1, 0], R[0, 0])), float(np.sqrt((res ** 2).mean())), float(res.max())))
img = Image.open(SRC).convert("RGB")
ring = [G.P["v%d" % i] for i in range(29)]


def zoom(name, x0, y0, x1, y1, s=28):
    W, H = int((x1 - x0) * s) + 60, int((y1 - y0) * s) + 40
    # output pixel (X, Y) -> local (x, y) -> source pixel (px, py)
    ax, ay = 1.0 / s, -1.0 / s
    bx, by = x0 - 40.0 / s, y1 + 20.0 / s
    a00, a01, a10, a11 = c * R[0, 0], c * R[0, 1], -c * R[1, 0], -c * R[1, 1]
    coef = (a00 * ax, a01 * ay, a00 * bx + a01 * by + t[0],
            a10 * ax, a11 * ay, a10 * bx + a11 * by - t[1])
    im = img.transform((W, H), Image.AFFINE, coef, resample=Image.BICUBIC, fillcolor=(255, 255, 255))
    if os.environ.get("LIU_COLOR") == "1":   # keep Liu's red trajectory / blue scatter distinguishable
        im = ImageOps.autocontrast(im, cutoff=1).point(lambda g: int(255 * (g / 255.0) ** 1.6))
    else:
        im = ImageOps.autocontrast(im.convert("L"), cutoff=1).point(lambda g: int(255 * (g / 255.0) ** 2.2)).convert("RGB")
    grid = Image.new("RGB", (W, H), (255, 255, 255))
    dr = ImageDraw.Draw(grid)

    def P(x, y):
        return (40 + (x - x0) * s, 20 + (y1 - y) * s)
    for gx in range(int(math.floor(x0)), int(math.ceil(x1)) + 1):
        dr.line([P(gx, y0), P(gx, y1)], fill=(140, 185, 255) if gx % 2 == 0 else (205, 225, 255), width=1)
    for gy in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
        dr.line([P(x0, gy), P(x1, gy)], fill=(140, 185, 255) if gy % 2 == 0 else (205, 225, 255), width=1)
    im = ImageChops.multiply(im, grid)
    dr = ImageDraw.Draw(im)
    for gx in range(int(math.floor(x0)), int(math.ceil(x1)) + 1):
        if gx % 2 == 0:
            dr.text((P(gx, y0)[0] - 8, H - 16), str(gx), fill=(0, 60, 200))
            dr.text((P(gx, y1)[0] - 8, 4), str(gx), fill=(0, 60, 200))
    for gy in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
        if gy % 2 == 0:
            dr.text((2, P(x0, gy)[1] - 6), str(gy), fill=(0, 60, 200))
            dr.text((W - 22, P(x0, gy)[1] - 6), str(gy), fill=(0, 60, 200))
    dr.line([P(*ring[i]) for i in range(29)] + [P(*ring[0])], fill=(40, 170, 40), width=1)
    for it in L1:
        dr.line([P(*it["a"]), P(*it["b"])], fill=(230, 30, 30), width=1)
    for (pax, pay, pbx, pby) in prop:
        dr.line([P(pax, pay), P(pbx, pby)], fill=(20, 40, 230), width=2)
    im.save(os.path.join(out, name), quality=90)
    print("wrote", name, W, H)


if os.environ.get("LIU_CROPS"):   # "name:x0:y0:x1:y1:s;..."
    for spec in os.environ["LIU_CROPS"].split(";"):
        f = spec.split(":")
        zoom(f[0], float(f[1]), float(f[2]), float(f[3]), float(f[4]), s=int(f[5]))
else:
    zoom("liu_sw.jpg", -24, -48, -4, -12)
    zoom("liu_se.jpg", -6, -48, 18, -12)
    zoom("liu_mid.jpg", -24, -14, 4, 14)
    zoom("liu_ne.jpg", -16, -4, 24, 48, s=20)
