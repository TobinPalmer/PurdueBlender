"""r02 evidence pass (read-only on the repo; writes only into the cache):
  A. LiDAR: roof-equipment heights near x -13 / the stack, projection and wing zones.
  B. Aerial (three Esri World Imagery exports): window-mark bands and bay centres on the south-facing walls
     (notch north wall y -6.5, main south wall y -7.0, projection south y -9.0), roof membrane colour, zoom crops.
python aerial_lidar_r02.py
"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
C = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\peirce_hall\r02_evidence"
os.makedirs(C, exist_ok=True)
S = os.path.join(WC, "research", "second_pass", "buildings")
OX, OY = -115.170644, -85.321301
KX, KY = 111412.84 * math.cos(math.radians(40.4274)), 111040.0
RM = 20037508.342789244
OUT = {}

# ---------------- A. LiDAR ----------------
import laspy
from pyproj import Transformer

FT = 0.304800609601219
LAZ = os.path.join(S, "peirce_hall", "data", "lidar", "in2018_29951885_12.peirce_hall_clip.laz")
las = laspy.read(LAZ)
lon, lat = Transformer.from_crs("EPSG:2968", "EPSG:4326", always_xy=True).transform(np.asarray(las.x), np.asarray(las.y))
X = (lon + 86.9137) * KX - OX
Y = (lat - 40.4274) * KY - OY
Z = np.asarray(las.z) * FT
CL = np.asarray(las.classification)
g = (CL == 2) & (np.abs(X) < 35) & (np.abs(Y) < 30) & ~((np.abs(X) < 20) & (np.abs(Y) < 13))
G0 = float(np.median(Z[g]))
H = Z - G0
OUT["lidar_ground_ref"] = round(G0, 3)


def zone(x0, x1, y0, y1):
    m = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
    if m.sum() == 0:
        return None
    return {"n": int(m.sum()), "p10": round(float(np.percentile(H[m], 10)), 2), "p50": round(float(np.median(H[m])), 2),
            "p90": round(float(np.percentile(H[m], 90)), 2), "max": round(float(H[m].max()), 2)}


OUT["zones"] = {
    "projection_inner": zone(-9.5, -4.0, -8.6, -7.4), "main_roof_north_of_proj": zone(-9.5, -4.0, -6.0, -4.5),
    "proj_south_edge": zone(-9.6, -3.9, -9.2, -8.8), "wing_roof": zone(-3.0, 3.2, -12.3, -9.4),
    "south_of_wing_0_1m": zone(-3.0, 3.2, -13.7, -12.8), "south_of_wing_2_4m": zone(-3.0, 3.2, -16.7, -14.7),
    "low_zone": zone(-18.5, -11.0, -12.2, -7.6), "main_roof_ref": zone(-5.0, 15.0, 0.0, 10.0),
    "notch_low_element": zone(6.5, 11.5, -9.2, -7.5)}


def grid(x0, x1, y0, y1, cell=0.5):
    nx, ny = int(round((x1 - x0) / cell)), int(round((y1 - y0) / cell))
    G = np.full((ny, nx), np.nan)
    m = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
    ix = ((X[m] - x0) / cell).astype(int)
    iy = ((Y[m] - y0) / cell).astype(int)
    for i, j, z in zip(iy, ix, H[m]):
        if np.isnan(G[i, j]) or z > G[i, j]:
            G[i, j] = z
    return G


def print_grid(title, x0, x1, y0, y1, cell=0.5, base=10.81):
    G = grid(x0, x1, y0, y1, cell)
    print("== LiDAR %s: decimetres above %.2f (max per %.1f m cell; '.' < 0.2 m, ' ' no data); x %.1f..%.1f"
          % (title, base, cell, x0, x1))
    for i in range(G.shape[0] - 1, -1, -1):
        row = ""
        for v in G[i]:
            if np.isnan(v):
                row += "  "
            else:
                d = int(round((v - base) * 10))
                row += " ." if d < 2 else ("%2d" % min(d, 99))
        print("y%6.2f %s" % (y0 + (i + 0.5) * cell, row))


print_grid("roof element / stack", -17.0, -7.0, -6.0, 12.5)
print_grid("east roof unit", 2.0, 7.0, 6.0, 11.5)

# ---------------- B. Aerial ----------------


def ll(x, y):
    return (x + OX) / KX - 86.9137, (y + OY) / KY + 40.4274


def merc(lo, la):
    return lo * RM / 180.0, math.log(math.tan((90 + la) * math.pi / 360.0)) * RM / math.pi


def load_merc(png, ej):
    e = json.load(open(ej))["extent"]
    im = np.asarray(Image.open(png).convert("RGB")).astype(float)
    h, w = im.shape[:2]

    def topx(x, y):
        mx, my = merc(*ll(x, y))
        return (mx - e["xmin"]) / (e["xmax"] - e["xmin"]) * w, (e["ymax"] - my) / (e["ymax"] - e["ymin"]) * h
    return im, topx


def load_ll(path, ext):
    west, north, east, south = ext
    im = np.asarray(Image.open(path).convert("RGB")).astype(float)
    h, w = im.shape[:2]

    def topx(x, y):
        lo, la = ll(x, y)
        return (lo - west) / (east - west) * w, (north - la) / (north - south) * h
    return im, topx


def affine(topx):
    p0 = np.array(topx(0.0, 0.0)); px = (np.array(topx(10.0, 0.0)) - p0) / 10; py = (np.array(topx(0.0, 10.0)) - p0) / 10
    return lambda Xl, Yl: (p0[0] + px[0] * Xl + py[0] * Yl, p0[1] + px[1] * Xl + py[1] * Yl)


def sample(im, Xl, Yl, A):
    u, v = A(Xl, Yl)
    fu = np.clip(u - 0.5, 0, im.shape[1] - 1.001); fv = np.clip(v - 0.5, 0, im.shape[0] - 1.001)
    i0 = np.floor(fu).astype(int); j0 = np.floor(fv).astype(int)
    du = (fu - i0)[..., None]; dv = (fv - j0)[..., None]
    return (im[j0, i0] * (1 - du) * (1 - dv) + im[j0, i0 + 1] * du * (1 - dv) + im[j0 + 1, i0] * (1 - du) * dv
            + im[j0 + 1, i0 + 1] * du * dv)


def whiteness(rgb):
    mx = rgb.max(-1); mn = rgb.min(-1)
    return mx * (1.0 - (mx - mn) / np.maximum(mx, 1.0))


def runs(xs, P, frac=0.45, min_gap=0.5):
    med, top = np.median(P), P.max()
    thr = med + frac * (top - med)
    out, start = [], None
    for i, v in enumerate(P):
        if v > thr and start is None:
            start = i
        if (v <= thr or i == len(P) - 1) and start is not None:
            seg = slice(start, i + 1 if v > thr else i)
            w = P[seg] - thr
            c = float((xs[seg] * w).sum() / w.sum())
            out.append((round(c, 2), round(float(xs[seg][-1] - xs[seg][0]), 2), round(float(P[seg].max()), 1)))
            start = None
    merged = []
    for r in out:
        if merged and r[0] - merged[-1][0] < min_gap:
            continue
        merged.append(r)
    return merged, round(float(thr), 1)


TILES = {
    "cl50_wide": load_merc(os.path.join(S, "class_of_1950", "sources", "aerial_world_imagery.png"),
                           os.path.join(S, "class_of_1950", "sources", "aerial_export_wide.json")),
    "sc_wide": load_merc(os.path.join(S, "stanley_coulter_hall", "sources", "aerial_world_imagery.png"),
                         os.path.join(S, "stanley_coulter_hall", "sources", "aerial_export_wide.json")),
    "psyc_4326": load_ll(os.path.join(S, "psychological_sciences", "sources", "current_world_imagery.jpg"),
                         (-86.9162, 40.4279, -86.9134, 40.4262)),
}
WALLS = {"NotchN": (4.0, 19.5, -6.5), "MainS": (-19.5, -10.2, -7.0), "ProjS": (-9.8, -3.7, -9.0)}
STEP = 0.05
OUT["aerial"] = {}
for tn, (im, topx) in TILES.items():
    A = affine(topx)
    mpp = 10.0 / math.hypot(*(np.array(topx(10, 0)) - np.array(topx(0, 0))))
    res = {"m_per_px": round(mpp, 3)}
    for wk, (xa, xb, y0) in WALLS.items():
        xs = np.arange(xa, xb, STEP)
        ys = np.arange(y0 - 0.6, y0 + 4.0, STEP)
        XX, YY = np.meshgrid(xs, ys)
        Wt = whiteness(sample(im, XX, YY, A))
        rowp = Wt.mean(1)
        # top-row band: brightest 0.4 m row band between y0+1.8 and y0+3.3; middle band between y0+0.6 and y0+1.8
        def band(lo, hi):
            sel = (ys >= y0 + lo) & (ys <= y0 + hi)
            k = np.argmax(np.convolve(rowp, np.ones(8) / 8, mode="same") * sel)
            return max(0, k - 4), min(len(ys), k + 4)
        info = {"row_profile_y": [round(float(y), 2) for y in ys[::4]],
                "row_profile_w": [round(float(v), 1) for v in rowp[::4]]}
        for bn, (lo, hi) in (("top", (1.8, 3.3)), ("middle", (0.6, 1.8))):
            b0, b1 = band(lo, hi)
            P = np.convolve(Wt[b0:b1].mean(0), np.ones(5) / 5, mode="same")
            r, thr = runs(xs, P)
            info[bn] = {"band_y": [round(float(ys[b0]), 2), round(float(ys[b1 - 1]), 2)], "threshold": thr,
                        "runs_centre_width_peak": r, "profile_0p2m": [round(float(v)) for v in P[::4]]}
        res[wk] = info
    # roof membrane colour (image-frame patches, clear of units)
    for pn, (xa, xb, ya, yb) in (("roof_patch_east", (6, 16, 4, 9.5)), ("roof_patch_mid", (-8, -1, 3, 9))):
        XX, YY = np.meshgrid(np.arange(xa, xb, 0.2), np.arange(ya, yb, 0.2))
        rgb = sample(im, XX, YY, A).reshape(-1, 3)
        res[pn] = {"median": [round(float(v)) for v in np.median(rgb, 0)], "mean": [round(float(v)) for v in rgb.mean(0)]}
    OUT["aerial"][tn] = res

    # zoom crops (image frame, 0.025 m/px) with 1 m ticks
    def crop(name, xa, xb, ya, yb, mpx=0.025, tick=1.0):
        xs = np.arange(xa, xb, mpx); ys = np.arange(yb, ya, -mpx)
        XX, YY = np.meshgrid(xs, ys)
        img = Image.fromarray(np.clip(sample(im, XX, YY, A), 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        for t in np.arange(math.ceil(xa / tick) * tick, xb, tick):
            u = (t - xa) / mpx
            d.line([(u, 0), (u, 14 if abs(t - round(t / 5) * 5) < 1e-6 else 7)], fill=(255, 255, 0))
            d.text((u + 2, 14), "%g" % t, fill=(255, 255, 0))
        for t in np.arange(math.ceil(ya / tick) * tick, yb, tick):
            v = (yb - t) / mpx
            d.line([(0, v), (8, v)], fill=(0, 255, 255))
            d.text((10, v - 6), "%g" % t, fill=(0, 255, 255))
        img.save(os.path.join(C, "%s_%s.png" % (tn, name)))
    crop("notch_strip", 2.0, 20.6, -7.6, -2.4)
    crop("mains_proj_strip", -20.2, -2.0, -10.0, -3.0)
    crop("roof_units", -17.0, -6.0, -6.0, 17.0, mpx=0.03)

with open(os.path.join(C, "aerial_lidar_r02.json"), "w") as f:
    json.dump(OUT, f, indent=1)
print("== zones", json.dumps(OUT["zones"]))
for tn, res in OUT["aerial"].items():
    print("== aerial", tn, "m/px", res["m_per_px"], "roof", res["roof_patch_east"], res["roof_patch_mid"])
    for wk in WALLS:
        for bn in ("top", "middle"):
            b = res[wk][bn]
            print("  %-6s %-6s band y %s thr %s runs %s" % (wk, bn, b["band_y"], b["threshold"], b["runs_centre_width_peak"]))
print("wrote", os.path.join(C, "aerial_lidar_r02.json"))
