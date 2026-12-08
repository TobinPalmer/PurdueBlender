"""Wall-line profiles on the registered Liu Fig. 3.19(d) L1 plan.

For a strip in the local frame (axis-aligned 'xy' or 45-degree 'uv': u = (x + y)/sqrt2,
v = (y - x)/sqrt2) the plan is sampled every 0.05 m along one axis; at each position the MEDIAN
neutral darkness across the strip is taken (255 - max(R, G, B): Liu's red/blue walking trace and
blue scatter do not count, black room dots do not fill a median).  Peaks = wall lines crossing the
whole strip.  Registration as liu_l1_zoom.py (4 ring corners, rms 0.15 m).  Read-only on the repo.
usage: python liu_l1_profiles.py <strips.json> <out.txt>
strips.json: [{"name", "frame": "xy"|"uv", "along": "x"|"y"|"u"|"v", "a0", "a1", "c0", "c1"}]
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

WC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(WC, "modular", "buildings"))
import build_knoy_hall_geometry as G  # noqa: E402

SRC = os.path.join(WC, "audit", "knoy_hall", "second_pass", "sources", "liu_dissertation_fig3_19d_knoy_ground_plan.jpg")
PIX = {"v26": (365.3, 151.3), "v25": (364.5, 414.0), "v14": (1112.0, 328.3), "v24": (572.5, 414.0)}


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
c, R, t = similarity(np.array([G.P[n] for n in names]), np.array([PIX[n] for n in names]) * np.array([1, -1]))
arr = np.asarray(Image.open(SRC).convert("RGB"), dtype=np.float64)
MX, MN = arr.max(axis=2), arr.min(axis=2)
SAT = (MX - MN) / (MX + 1.0)
DARK = (255.0 - MX) * (1.0 - SAT) ** 2       # neutral (black/grey) ink only
if os.environ.get("LIU_INK") == "red":       # Liu's red walking trajectory instead of wall ink
    DARK = np.clip(arr[:, :, 0] - np.maximum(arr[:, :, 1], arr[:, :, 2]), 0, 255)
H, W = DARK.shape


def sample(x, y):
    q = c * (R @ np.vstack([x.ravel(), y.ravel()])) + t[:, None]
    px, py = q[0], -q[1]
    x0 = np.clip(np.floor(px).astype(int), 0, W - 2)
    y0 = np.clip(np.floor(py).astype(int), 0, H - 2)
    fx, fy = np.clip(px - x0, 0, 1), np.clip(py - y0, 0, 1)
    v = (DARK[y0, x0] * (1 - fx) * (1 - fy) + DARK[y0, x0 + 1] * fx * (1 - fy)
         + DARK[y0 + 1, x0] * (1 - fx) * fy + DARK[y0 + 1, x0 + 1] * fx * fy)
    return v.reshape(x.shape)


def profile(st, step=0.05):
    a = np.arange(st["a0"], st["a1"] + 1e-9, step)
    cc = np.arange(st["c0"], st["c1"] + 1e-9, 0.1)
    A, C = np.meshgrid(a, cc, indexing="ij")
    k = math.sqrt(0.5)
    if st["frame"] == "xy":
        X, Y = (A, C) if st["along"] == "x" else (C, A)
    else:
        U, V = (A, C) if st["along"] == "u" else (C, A)
        X, Y = k * (U - V), k * (U + V)
    return a, np.median(sample(X, Y), axis=1)


def peaks(a, p, thr):
    out = []
    i = 1
    while i < len(p) - 1:
        if p[i] >= thr and p[i] >= p[i - 1] and p[i] >= p[i + 1]:
            j0, j1 = i, i
            half = 0.5 * p[i]
            while j0 > 0 and p[j0 - 1] >= half:
                j0 -= 1
            while j1 < len(p) - 1 and p[j1 + 1] >= half:
                j1 += 1
            out.append((round(float(a[i]), 2), int(p[i]), round(float(a[j1] - a[j0]), 2)))
            i = j1 + 1
        else:
            i += 1
    return out


def dots(thr=110):
    """Room dots: local maxima of the 5x5 box-blurred neutral darkness, mapped to the local frame."""
    k = 5
    pad = np.pad(DARK, k // 2, mode="edge")
    cs = pad.cumsum(0).cumsum(1)
    cs = np.pad(cs, ((1, 0), (1, 0)))
    B = (cs[k:, k:] - cs[:-k, k:] - cs[k:, :-k] + cs[:-k, :-k]) / (k * k)
    out = []
    for y in range(4, H - 4):
        row = B[y]
        for x in range(4, W - 4):
            v = row[x]
            if v < thr or v < B[y - 3:y + 4, x - 3:x + 4].max():
                continue
            q = np.array([x, -y], float) - t
            lx, ly = (R.T @ q) / c
            if G.point_in_poly((lx, ly), [G.P["v%d" % i] for i in range(29)]):
                out.append((round(float(lx), 2), round(float(ly), 2), int(v)))
    return out


strips = json.load(open(sys.argv[1]))
lines = ["scale %.3f px/m; peak = (position m, median darkness 0-255, half-max width m)" % c]
for st in strips:
    a, p = profile(st)
    thr = st.get("thr", float(os.environ.get("LIU_THR", "40")))
    lines.append("%s [%s along %s %.2f..%.2f, across %.2f..%.2f] thr %d:" % (
        st["name"], st["frame"], st["along"], st["a0"], st["a1"], st["c0"], st["c1"], thr))
    lines.append("   " + "  ".join("%.2f(%d,%.2f)" % pk for pk in peaks(a, p, thr)))
if os.environ.get("LIU_DOTS"):
    ds = dots(float(os.environ["LIU_DOTS"]))
    lines.append("dots (x, y, blurred darkness), %d:" % len(ds))
    for i in range(0, len(ds), 8):
        lines.append("   " + "  ".join("(%.2f,%.2f,%d)" % d for d in ds[i:i + 8]))
open(sys.argv[2], "w").write("\n".join(lines) + "\n")
print("wrote", sys.argv[2], len(strips), "strips")
