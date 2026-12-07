"""r02 evidence: frieze belts, corner blocks and keystones near corner B in S05 (spoint_02), with a z ruler from the
S05 camera fit (research_spoint02_fit.json), plus a pixel-ruled zoom of the S03 tablet end. Column profiles list the dark
shadow lines (belt edges) with their fitted heights. Writes JPEGs into the cache dev folder; prints a JSON summary.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

WC = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CA = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\american_railway_building")
OUTD = CA / "dev"
fit = json.loads((WC / "audit/american_railway_building/second_pass/research_spoint02_fit.json").read_text())
cam = fit["camera"]
S = fit["view_scale"]
f = cam["focal_px_view"]
cx, cy = cam["principal_px_view"]
h = cam["location_local_m"][2]
psi = math.radians(cam["heading_deg_math"])
fwd = np.array([math.cos(psi), math.sin(psi)])
right = np.array([fwd[1], -fwd[0]])
P = np.array(cam["location_local_m"][:2])
A = np.array([3.024857, 7.573456]); B = np.array([8.275253, 1.16824]); C = np.array([-3.981125, -8.889172])
L = float(np.linalg.norm(B - C)); e_se = (B - C) / L
e_ne = (A - B) / float(np.linalg.norm(A - B))


def proj(xy, z):
    d = np.asarray(xy) - P
    dep = d @ fwd
    t = (d @ right) / dep
    return (cx + f * t) * S, (cy - f * (z - h) / dep) * S, dep


def u_of_xsrc(xs):   # SE-face u for a source column
    tt = (xs / S - cx) / f
    ray = fwd + tt * right
    Mm = np.array([[ray[0], -e_se[0]], [ray[1], -e_se[1]]])
    s, u = np.linalg.solve(Mm, C - P)
    return float(u)


im = Image.open(sorted((CA / "sources").glob("spoint_02_*"))[0]).convert("RGB")
a = np.asarray(im).astype(float)
lum = a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11
summary = {"corner_B_src": [round(v, 1) for v in proj(B, 7.0)[:2]], "L": L}

# --- column profiles on the SE face near corner B
prof = {}
for xs in (1336, 1352, 1368, 1384, 1400, 1416, 1432):
    u = u_of_xsrc(xs)
    dep = (C + u * e_se - P) @ fwd
    col = lum[0:240, xs - 3:xs + 4].mean(axis=1)
    sm = np.convolve(col, np.ones(3) / 3, mode="same")
    mins = []
    for y in range(3, 237):
        if sm[y] < 95 and sm[y] <= sm[y - 1] and sm[y] <= sm[y + 1] and sm[y] == sm[max(0, y - 4):y + 5].min():
            mins.append([y, round(float(sm[y])), round(float(h - (y / S - cy) * dep / f), 3)])
    prof[xs] = {"u": round(u, 3), "m_per_src_px": round(float(dep / f / S), 5), "dark_rows_y_lum_z": mins}
summary["se_column_dark_lines"] = prof

# --- bright (stone) run along the corner-block columns
blk = {}
for xs in (1446, 1456, 1466, 1474):
    u = min(u_of_xsrc(xs), L)
    dep = (C + u * e_se - P) @ fwd
    col = lum[60:240, xs - 1:xs + 2].mean(axis=1)
    br = np.where(col > 175)[0]
    if len(br):
        y0, y1 = 60 + int(br.min()), 60 + int(br.max())
        blk[xs] = {"u": round(u, 3), "bright_y": [y0, y1],
                   "z": [round(float(h - (y1 / S - cy) * dep / f), 3), round(float(h - (y0 / S - cy) * dep / f), 3)]}
summary["corner_block_bright_runs"] = blk


def zoom(img, box, k, name, ticks=None):
    x0, y0, x1, y1 = box
    z = img.crop(box).resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS)
    dr = ImageDraw.Draw(z)
    if ticks:
        for (xs, ys, lab, major) in ticks:
            X, Y = (xs - x0) * k, (ys - y0) * k
            dr.line([(X - (14 if major else 7), Y), (X + (14 if major else 7), Y)], fill=(0, 255, 255), width=2)
            if major:
                dr.text((X + 16, Y - 6), lab, fill=(0, 255, 255))
    else:
        for xs in range(x0 - x0 % 10 + 10, x1, 10):
            dr.line([((xs - x0) * k, 0), ((xs - x0) * k, 8 if xs % 50 else 18)], fill=(255, 255, 0), width=1)
        for ys in range(y0 - y0 % 10 + 10, y1, 10):
            dr.line([(0, (ys - y0) * k), (8 if ys % 50 else 18, (ys - y0) * k)], fill=(255, 255, 0), width=1)
            if ys % 50 == 0:
                dr.text((20, (ys - y0) * k - 6), str(ys), fill=(255, 255, 0))
    z.save(OUTD / name, quality=90)


ticks = []
for uu, face in ((L - 1.10, "se"), (L - 0.02, "se"), (0.20, "ne")):
    xy = C + uu * e_se if face == "se" else B + uu * e_ne
    for zz in np.arange(6.40, 8.01, 0.05):
        xs, ys, _ = proj(xy, zz)
        major = abs((zz * 10) - round(zz * 10)) < 1e-6
        ticks.append((xs, ys, "%.1f" % zz, major))
zoom(im, (1340, 20, 1500, 210), 5, "zs5_frieze_zruler.jpg", ticks)
zoom(im, (1340, 20, 1500, 210), 5, "zs5_frieze_px.jpg")
s3 = Image.open(CA / "sources" / "emerg_Rail-Building-1.jpg").convert("RGB")
zoom(s3, (590, 30, 760, 225), 5, "zs3_tablet_end_px.jpg")
zoom(s3, (300, 120, 470, 330), 5, "zs3_keystone_px.jpg")
print(json.dumps(summary, indent=1))
