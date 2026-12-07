"""Analyse the MSEE LiDAR crop (local metres) in a building-aligned frame.

python lidar_analyze.py <lidar_dir> <out_dir>
Writes lidar_analysis.json, profile tables and height rasters (PNG) to out_dir.
"""
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ld = Path(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
d = np.load(ld / "msee_lidar_local.npz")
x, y, z, cls, rn, nr = d["x"], d["y"], d["z"], d["cls"], d["rn"], d["nr"]
keep = cls != 7  # drop low noise
x, y, z, cls, rn, nr = x[keep], y[keep], z[keep], cls[keep], rn[keep], nr[keep]

ring = np.array([[-37.09, 18.05], [-10.31, 40.06], [37.09, -18.04], [10.32, -40.07]])
c = ring.mean(axis=0)
u_ax = ring[0] - ring[3]
u_ax /= np.linalg.norm(u_ax)  # along long axis, towards NW
v_ax = ring[1] - ring[0]
v_ax /= np.linalg.norm(v_ax)  # across, towards NE
# re-orthogonalise v against u
v_ax = v_ax - u_ax * (v_ax @ u_ax)
v_ax /= np.linalg.norm(v_ax)
P = np.stack([x - c[0], y - c[1]], axis=1)
u = P @ u_ax
v = P @ v_ax
ru = (ring - c) @ u_ax
rv = (ring - c) @ v_ax
half_len = float((np.abs(ru)).max())
half_wid = float((np.abs(rv)).max())

res = {"ring_local": ring.tolist(), "frame_origin_local": c.tolist(), "u_axis_local": u_ax.tolist(),
       "v_axis_local": v_ax.tolist(), "ring_u": ru.tolist(), "ring_v": rv.tolist(),
       "ring_half_length_u_m": half_len, "ring_half_width_v_m": half_wid,
       "u_bearing_deg_from_north": float(np.degrees(np.arctan2(u_ax[0], u_ax[1]))),
       "points_used": int(len(x))}

inside = (np.abs(u) <= half_len) & (np.abs(v) <= half_wid)
g = cls == 2
# ground rings around each face
ground = {}
for name, m in {
    "all_outside_3_to_25m": g & ~((np.abs(u) <= half_len + 3) & (np.abs(v) <= half_wid + 3)) & (np.abs(u) <= half_len + 25) & (np.abs(v) <= half_wid + 25),
    "SW_face_band_v_-30_-20": g & (v < -half_wid - 2) & (v > -half_wid - 12) & (np.abs(u) < 30),
    "NE_face_band_v_20_30": g & (v > half_wid + 2) & (v < half_wid + 12) & (np.abs(u) < 30),
    "NW_end_band": g & (u > half_len + 2) & (u < half_len + 12) & (np.abs(v) < 15),
    "SE_end_band": g & (u < -half_len - 2) & (u > -half_len - 12) & (np.abs(v) < 15),
}.items():
    zz = z[m]
    ground[name] = {"n": int(m.sum()), "median_m": float(np.median(zz)) if len(zz) else None,
                    "p10": float(np.percentile(zz, 10)) if len(zz) else None,
                    "p90": float(np.percentile(zz, 90)) if len(zz) else None}
G = ground["all_outside_3_to_25m"]["median_m"]
res["ground_navd88_m"] = ground
res["ground_reference_m"] = G
res["ground_reference_ft"] = G / 0.30480060960121924
h = z - G

# building-frame raster (max height per 0.5 m cell)
cell = 0.5
U0, U1, V0, V1 = -48.0, 48.0, -30.0, 30.0
nu, nv = int((U1 - U0) / cell), int((V1 - V0) / cell)
iu = ((u - U0) / cell).astype(int)
iv = ((v - V0) / cell).astype(int)
ok = (iu >= 0) & (iu < nu) & (iv >= 0) & (iv < nv)
hmax = np.full((nv, nu), np.nan)
cnt = np.zeros((nv, nu), int)
for a, b, hh in zip(iv[ok], iu[ok], h[ok]):
    cnt[a, b] += 1
    if not (hmax[a, b] >= hh):
        hmax[a, b] = hh
np.save(out / "hmax_building_frame.npy", hmax)


def colour(hv, lo=-1.0, hi=22.0):
    if np.isnan(hv):
        return (0, 0, 0)
    t = min(max((hv - lo) / (hi - lo), 0.0), 1.0)
    # blue -> cyan -> green -> yellow -> red -> white
    stops = [(0, (20, 30, 140)), (0.2, (0, 160, 220)), (0.45, (40, 200, 60)), (0.65, (240, 230, 40)),
             (0.85, (230, 60, 30)), (1.0, (255, 255, 255))]
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0)
            return tuple(int(c0[i] + k * (c1[i] - c0[i])) for i in range(3))
    return stops[-1][1]


scale = 8
img = Image.new("RGB", (nu * scale, nv * scale))
px = img.load()
for a in range(nv):
    for b in range(nu):
        col = colour(hmax[a, b])
        for dy in range(scale):
            for dx in range(scale):
                px[b * scale + dx, (nv - 1 - a) * scale + dy] = col
dr = ImageDraw.Draw(img)
# ring outline: u from -hl..hl, v -hw..hw ; image x = (u-U0)/cell*scale, y = (V1-v)/cell*scale


def to_img(uu, vv):
    return ((uu - U0) / cell * scale, (V1 - vv) / cell * scale)


corners = [to_img(-half_len, -half_wid), to_img(half_len, -half_wid), to_img(half_len, half_wid), to_img(-half_len, half_wid)]
dr.polygon(corners, outline=(255, 0, 255))
for k in range(-45, 46, 5):
    xx, _ = to_img(k, 0)
    dr.line([(xx, 0), (xx, 6)], fill=(255, 255, 255))
    dr.text((xx + 2, 8), str(k), fill=(255, 255, 255))
for k in range(-30, 31, 5):
    _, yy = to_img(0, k)
    dr.line([(0, yy), (6, yy)], fill=(255, 255, 255))
    dr.text((8, yy - 5), str(k), fill=(255, 255, 255))
dr.text((10, img.height - 30), "u (m) along long axis -> NW end (Physics side); v (m) up = NE (Northwestern Ave). magenta = GIS ring. colour = max height above ground, blue -1 m .. white 22 m", fill=(255, 255, 255))
img.save(out / "lidar_hmax_building_frame.png")

# cross sections across width (v), excluding hip ends
prof_v = []
m = (np.abs(u) < 22)
for vb in np.arange(-30, 30, 0.5):
    mm = m & (v >= vb) & (v < vb + 0.5)
    hh = h[mm]
    if len(hh) < 3:
        prof_v.append([float(vb), int(len(hh)), None, None, None])
        continue
    prof_v.append([float(vb), int(len(hh)), float(np.percentile(hh, 50)), float(np.percentile(hh, 90)), float(hh.max())])
res["cross_section_v_|u|<22"] = prof_v
prof_u = []
m = (np.abs(v) < 4)
for ub in np.arange(-48, 48, 0.5):
    mm = m & (u >= ub) & (u < ub + 0.5)
    hh = h[mm]
    if len(hh) < 3:
        prof_u.append([float(ub), int(len(hh)), None, None, None])
        continue
    prof_u.append([float(ub), int(len(hh)), float(np.percentile(hh, 50)), float(np.percentile(hh, 90)), float(hh.max())])
res["long_section_u_|v|<4"] = prof_u
# offset long sections near each long face (eave detection)
for name, (va, vb2) in {"near_SW_v_-19_-15": (-19, -15), "near_NE_v_15_19": (15, 19)}.items():
    rows = []
    for ub in np.arange(-48, 48, 1.0):
        mm = (v >= va) & (v < vb2) & (u >= ub) & (u < ub + 1.0)
        hh = h[mm]
        rows.append([float(ub), int(len(hh)), float(np.percentile(hh, 50)) if len(hh) > 2 else None, float(hh.max()) if len(hh) else None])
    res["long_section_" + name] = rows

# histogram of roof heights inside ring (first returns)
hin = h[inside & (rn == 1)]
hist, edges = np.histogram(hin, bins=np.arange(-2, 26, 0.25))
peaks = sorted([(int(hist[i]), float(edges[i])) for i in range(len(hist))], reverse=True)[:12]
res["inside_first_return_height_hist_top_bins"] = peaks

json.dump(res, open(out / "lidar_analysis.json", "w"), indent=1)


def fmt(rows, w=5):
    return "\n".join(" ".join("%7s" % ("-" if vv is None else (("%.2f" % vv) if isinstance(vv, float) else str(vv))) for vv in r) for r in rows)


(out / "profiles.txt").write_text(
    "ground (m NAVD88): %s\n\ncross-section across width (v bin start, n, p50, p90, max) |u|<22\n%s\n\nlong section (u bin start, n, p50, p90, max) |v|<4\n%s\n" % (
        json.dumps(ground), fmt(prof_v), fmt(prof_u)))
print("ground", G, "half_len", half_len, "half_wid", half_wid)
print("hist peaks", peaks)
