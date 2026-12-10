#!/usr/bin/env python3
"""Fetch & archive all primary visual, Esri aerial, 2018 Indiana 5-ft 3DEP LiDAR NDHM,
and 360-degree Google Street View sources for Rank 88: Jerry S. Rawls Hall (rawls_hall,
RAWL, Daniels School of Business, 100 S. Grant St., West Lafayette, IN 47907)."""

import hashlib
import json
import math
import os
import re
import urllib.request
from io import BytesIO
import numpy as np
from PIL import Image, ImageDraw

BID = "rawls_hall"
SRC_DIR = f"/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/{BID}/second_pass/sources"
os.makedirs(SRC_DIR, exist_ok=True)

ORIG_LAT = 40.4274
ORIG_LON = -86.9137
LAT_M = 111040.0
LON_M = 111412.84 * math.cos(math.radians(ORIG_LAT))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

# Exact manifest placement_origin_xy_m (local (0, 0) -> world (OX, OY))
OX, OY = 323.6582336425781, -409.62242126464844

# Exact 29-vertex Purdue GIS FID 69 local footprint ring from baseline RAWL_Footprint_Reference_Wire
RING_LOCAL = [
    (-29.526, 11.620), (-21.301, 11.710), (-21.325, 13.869), (-21.084, 13.871),
    (-21.132, 18.290), (-21.373, 18.288), (-21.394, 20.193), (33.333, 20.790),
    (33.333, 20.764), (33.536, 20.767), (33.552, 19.319), (40.203, 19.391),
    (41.116, 19.401), (41.126, 18.487), (41.050, 18.486), (41.096, 14.313),
    (48.387, 13.793), (48.502, 3.225), (41.176, 3.145), (43.185, -3.181),
    (0.749, -16.670), (-0.695, -12.119), (-3.212, -12.919), (-3.088, -24.302),
    (-12.708, -24.407), (-12.718, -23.454), (-16.297, -23.493), (-16.513, -3.733),
    (-29.357, -3.873),
]
RING_WORLD = [[round(OX + x, 4), round(OY + y, 4)] for x, y in RING_LOCAL]

# Center of building envelope in world XY
CX = OX + 9.5
CY = OY - 1.5
CLAT = ORIG_LAT + CY / LAT_M
CLON = ORIG_LON + CX / LON_M


def xy_to_latlon(x, y):
    return ORIG_LAT + y / LAT_M, ORIG_LON + x / LON_M


def latlon_to_xy(lat, lon):
    return (lon - ORIG_LON) * LON_M, (lat - ORIG_LAT) * LAT_M


def fetch(url, data=None, headers=None, timeout=30):
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


frame = {
    "building_id": BID,
    "name": "Jerry S. Rawls Hall",
    "code": "RAWL",
    "address": "100 S. Grant St., West Lafayette, IN 47907",
    "placement_origin_xy_m": [OX, OY],
    "center_world_xy": [round(CX, 4), round(CY, 4)],
    "center_latlon": [round(CLAT, 7), round(CLON, 7)],
    "local_x_bounds": [min(p[0] for p in RING_LOCAL), max(p[0] for p in RING_LOCAL)],
    "local_y_bounds": [min(p[1] for p in RING_LOCAL), max(p[1] for p in RING_LOCAL)],
    "ring_local_xy": RING_LOCAL,
    "ring_world_xy": RING_WORLD,
}
with open(os.path.join(SRC_DIR, "rawls_frame.json"), "w", encoding="utf-8") as f:
    json.dump(frame, f, indent=2)
print(f"RAWLS Frame: origin=({OX:.2f}, {OY:.2f}), center=({CLAT:.6f}, {CLON:.6f})")


# 1. Esri World Imagery z19 & z20 aerial mosaics + labeled 29-vertex polygon overlay
def latlon_to_tile_f(lat, lon, z):
    n = 2 ** z
    xt = (lon + 180.0) / 360.0 * n
    lr = math.radians(lat)
    yt = (1.0 - math.log(math.tan(lr) + 1.0 / math.cos(lr)) / math.pi) / 2.0 * n
    return xt, yt


def fetch_esri_mosaic(z, rad_tiles, out_raw, out_overlay=None):
    xf, yf = latlon_to_tile_f(CLAT, CLON, z)
    tx0, ty0 = int(xf) - rad_tiles, int(yf) - rad_tiles
    sz = (2 * rad_tiles + 1) * 256
    canvas = Image.new("RGB", (sz, sz))
    for dx in range(2 * rad_tiles + 1):
        for dy in range(2 * rad_tiles + 1):
            url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty0 + dy}/{tx0 + dx}"
            tile = Image.open(BytesIO(fetch(url, timeout=20))).convert("RGB")
            canvas.paste(tile, (dx * 256, dy * 256))
    cx_px = int((xf - tx0) * 256)
    cy_px = int((yf - ty0) * 256)
    half = 480 if z == 20 else 420
    crop = canvas.crop((cx_px - half, cy_px - half, cx_px + half, cy_px + half))
    crop.save(os.path.join(SRC_DIR, out_raw), quality=94)
    print(f"  SAVED {out_raw} ({crop.size})")
    if out_overlay:
        ov = crop.copy()
        dr = ImageDraw.Draw(ov)
        pts = []
        for x, y in RING_WORLD:
            la, lo = xy_to_latlon(x, y)
            xt, yt = latlon_to_tile_f(la, lo, z)
            px = (xt - tx0) * 256 - (cx_px - half)
            py = (yt - ty0) * 256 - (cy_px - half)
            pts.append((px, py))
        dr.polygon(pts, outline=(255, 220, 40), width=3)
        for idx, (px, py) in enumerate(pts):
            if idx in (0, 1, 6, 7, 16, 17, 19, 20, 23, 24, 27, 28):
                dr.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 60, 60))
                dr.text((px + 5, py - 8), f"V{idx}", fill=(255, 255, 120))
        ov.save(os.path.join(SRC_DIR, out_overlay), quality=94)
        print(f"  SAVED {out_overlay}")


fetch_esri_mosaic(20, 3, "esri_z20_rawls_raw.jpg", "esri_z20_rawls_overlay.jpg")
fetch_esri_mosaic(19, 2, "esri_z19_rawls_context.jpg")


# 2. 2018 Indiana 5-ft 3DEP LiDAR NDHM height sampling & colorized roof heatmap
a = 6378137.0; f_ell = 1.0 / 298.257222101; e2 = 2 * f_ell - f_ell * f_ell; ep2 = e2 / (1 - e2)
lon0 = math.radians(-87.0 - 5.0 / 60.0); lat0 = math.radians(37.5); k0 = 1.0 - 1.0 / 30000.0


def m_arc(phi):
    return a * ((1 - e2 / 4 - 3 * e2**2 / 64 - 5 * e2**3 / 256) * phi
                - (3 * e2 / 8 + 3 * e2**2 / 32 + 45 * e2**3 / 1024) * math.sin(2 * phi)
                + (15 * e2**2 / 256 + 45 * e2**3 / 1024) * math.sin(4 * phi)
                - (35 * e2**3 / 3072) * math.sin(6 * phi))


def ll_to_spw_ft(lat, lon):
    phi = math.radians(lat); lam = math.radians(lon)
    N = a / math.sqrt(1 - e2 * math.sin(phi)**2)
    T = math.tan(phi)**2; C = ep2 * math.cos(phi)**2; A = math.cos(phi) * (lam - lon0)
    M = m_arc(phi); M0 = m_arc(lat0)
    xm = 900000.0 + k0 * N * (A + (1 - T + C) * A**3 / 6 + (5 - 18 * T + T**2 + 72 * C - 58 * ep2) * A**5 / 120)
    ym = 250000.0 + k0 * (M - M0 + N * math.tan(phi) * (A**2 / 2 + (5 - T + 9 * C + 4 * C**2) * A**4 / 24))
    return xm * 3937.0 / 1200.0, ym * 3937.0 / 1200.0


e_ft, n_ft = ll_to_spw_ft(CLAT, CLON)
te = (int(e_ft) // 5000) * 5
tn = (int(n_ft) // 5000) * 5
tile_name = f"in2018_{te:04d}{tn:04d}_12_ndhm.tif"
tile_url = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tile_name}"
tif_path = os.path.join(SRC_DIR, tile_name)
print(f"Downloading 3DEP LiDAR NDHM {tile_name}...")
with open(tif_path, "wb") as f:
    f.write(fetch(tile_url, timeout=45))

im_tif = Image.open(tif_path)
arr = np.array(im_tif, dtype=np.float32)
H, W = arr.shape
e0 = te * 1000.0; n1 = tn * 1000.0 + 5000.0
px_ft = 5000.0 / W


def sample_ndhm_local(lx, ly):
    la, lo = xy_to_latlon(OX + lx, OY + ly)
    ef, nf = ll_to_spw_ft(la, lo)
    col = int((ef - e0) / px_ft); row = int((n1 - nf) / px_ft)
    if 0 <= row < H and 0 <= col < W:
        return max(0.0, float(arr[row, col]) * 0.3048)
    return 0.0


GRID_W, GRID_H = 320, 220
X0, X1 = -56.0, 56.0
Y0, Y1 = -34.0, 32.0
hm = Image.new("RGB", (GRID_W, GRID_H))
hm_px = hm.load()
for r in range(GRID_H):
    ly = Y1 - (r / (GRID_H - 1)) * (Y1 - Y0)
    for c in range(GRID_W):
        lx = X0 + (c / (GRID_W - 1)) * (X1 - X0)
        hm_m = sample_ndhm_local(lx, ly)
        t = min(1.0, hm_m / 30.0)
        if t < 0.25:
            u = t / 0.25; col_rgb = (int(15 + 10 * u), int(25 + 110 * u), int(70 + 110 * u))
        elif t < 0.50:
            u = (t - 0.25) / 0.25; col_rgb = (int(25 + 35 * u), int(135 + 85 * u), int(180 - 110 * u))
        elif t < 0.75:
            u = (t - 0.50) / 0.25; col_rgb = (int(60 + 195 * u), int(220 + 25 * u), int(70 - 40 * u))
        else:
            u = (t - 0.75) / 0.25; col_rgb = (255, int(245 - 190 * u), int(30 - 20 * u))
        hm_px[c, r] = col_rgb

hm = hm.resize((640, 440), Image.NEAREST)
dr = ImageDraw.Draw(hm)
pts_hm = [((x - X0) / (X1 - X0) * 640, (Y1 - y) / (Y1 - Y0) * 440) for x, y in RING_LOCAL]
dr.polygon(pts_hm, outline=(255, 255, 255), width=2)

# Named feature LiDAR probes!
named_probes = {
    "NW_Rotunda_Center": (-24.5, 16.5),
    "North_Main_Roof_W": (-10.0, 14.0),
    "North_Main_Roof_Mid": (10.0, 14.0),
    "North_Main_Roof_E": (30.0, 14.0),
    "East_Wing_Roof": (44.0, 8.5),
    "Center_Vault_W": (2.0, 2.0),
    "Center_Vault_Mid": (10.0, 0.0),
    "Center_Vault_E": (18.0, -1.0),
    "SW_Wing_Roof": (-9.5, -14.0),
    "SE_Diag_Roof": (22.0, -4.0),
    "Skywalk_South_Y-2": (-38.0, -2.0),
    "Skywalk_Mid_Y0": (-38.0, 0.0),
    "Skywalk_North_Y+4": (-38.0, 4.0),
    "Mech_West": (-12.0, 6.0),
    "Mech_East": (30.0, 10.0),
}
named_res = {}
for k, (lx, ly) in named_probes.items():
    h = round(sample_ndhm_local(lx, ly), 2)
    named_res[k] = {"x": lx, "y": ly, "h_m": h}
    px = (lx - X0) / (X1 - X0) * 640
    py = (Y1 - ly) / (Y1 - Y0) * 440
    dr.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(0, 0, 0))
    dr.text((px + 4, py - 6), f"{h:.1f}", fill=(0, 0, 0))
    dr.text((px + 3, py - 7), f"{h:.1f}", fill=(255, 255, 255))

# Dense grid across main body
all_h = []
grid_samples = []
for lx in np.linspace(-28.0, 46.0, 13):
    for ly in np.linspace(-22.0, 19.0, 8):
        h = sample_ndhm_local(lx, ly)
        if h > 10.0:
            all_h.append(h)
            grid_samples.append({"x": round(float(lx), 1), "y": round(float(ly), 1), "h_m": round(h, 2)})

hm.save(os.path.join(SRC_DIR, "ndhm_rawls_heatmap.png"))
all_h.sort()
lidar_summary = {
    "tile": tile_name, "url": tile_url, "n_samples": len(all_h),
    "min_m": round(all_h[0], 2) if all_h else None,
    "p25_m": round(all_h[len(all_h)//4], 2) if all_h else None,
    "median_m": round(all_h[len(all_h)//2], 2) if all_h else None,
    "p75_m": round(all_h[3*len(all_h)//4], 2) if all_h else None,
    "p90_m": round(all_h[int(len(all_h)*0.9)], 2) if all_h else None,
    "max_m": round(all_h[-1], 2) if all_h else None,
    "named_probes": named_res,
    "grid_samples": grid_samples,
}
with open(os.path.join(SRC_DIR, "lidar_2018_ndhm_rawls.json"), "w", encoding="utf-8") as f:
    json.dump(lidar_summary, f, indent=2)
os.remove(tif_path)
print("LIDAR NAMED PROBES:")
for k, v in named_res.items():
    print(f"  {k:22s} ({v['x']:5.1f},{v['y']:5.1f}) -> {v['h_m']:.2f} m")
print(f"LIDAR SUMMARY: p25={lidar_summary['p25_m']}m med={lidar_summary['median_m']}m p75={lidar_summary['p75_m']}m p90={lidar_summary['p90_m']}m max={lidar_summary['max_m']}m")


# 3. 360-degree Google Street View survey around Rawls Hall (State St, Grant St, Wood St, East)
def discover_gsv(lat, lon, radius=55):
    url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = [
        ["apiv3"],
        [[None, None, lat, lon], radius],
        [None, ["en", "US"], None, None, None, None, None, None, [2], None, [[[2, True, 2]]]],
        [[1, 2, 3, 4, 8, 6]],
    ]
    raw = fetch(url, data=json.dumps(payload).encode(),
                headers={"Content-Type": "application/json+protobuf"}, timeout=15).decode("utf-8", errors="ignore")
    m_id = re.search(r'"([A-Za-z0-9_-]{22})"', raw)
    coords = re.findall(r'\[\s*null\s*,\s*null\s*,\s*(40\.\d+)\s*,\s*(-86\.\d+)\s*\]', raw)
    dates = re.findall(r'\[(20\d{2})\s*,\s*(\d{1,2})\]', raw)
    if m_id and coords:
        return {"panoid": m_id.group(1), "lat": float(coords[0][0]), "lon": float(coords[0][1]),
                "date": f"{dates[0][0]}-{int(dates[0][1]):02d}" if dates else "unknown"}
    return None


probes = [
    ("nw_state_grant",    -42.0,  34.0, -18.0,  12.0),
    ("north_state_w",     -12.0,  36.0,   4.0,  12.0),
    ("north_state_e",      28.0,  36.0,  20.0,  12.0),
    ("ne_state_sheetz",    58.0,  34.0,  32.0,  10.0),
    ("west_grant_skywalk",-40.0, -12.0, -25.0,   4.0),
    ("sw_grant_wood",     -40.0, -34.0, -10.0, -12.0),
    ("south_wood_mid",      6.0, -36.0,  12.0,  -8.0),
    ("se_courtyard",       44.0, -32.0,  24.0,  -6.0),
    ("east_plaza",         62.0,   4.0,  38.0,   4.0),
]
seen = {}
panos = []
for lbl, plx, ply, tlx, tly in probes:
    la, lo = xy_to_latlon(OX + plx, OY + ply)
    info = discover_gsv(la, lo, radius=45)
    if info and info["panoid"] not in seen:
        seen[info["panoid"]] = True
        px, py = latlon_to_xy(info["lat"], info["lon"])
        tx, ty = OX + tlx, OY + tly
        yaw = (math.degrees(math.atan2(tx - px, ty - py)) + 360.0) % 360.0
        dist = math.hypot(tx - px, ty - py)
        info.update({"label": lbl, "yaw": round(yaw, 1), "dist_m": round(dist, 1)})
        panos.append(info)
        print(f"  GSV {lbl:20s} {info['panoid']} {info['date']} yaw={yaw:5.1f} dist={dist:4.1f}m")

with open(os.path.join(SRC_DIR, "gsv_panos_discovered.json"), "w", encoding="utf-8") as f:
    json.dump(panos, f, indent=2)

for idx, p in enumerate(panos, 1):
    for tag, fov, pitch in (("wide", 78, 14), ("zoom", 46, 16)):
        url = (f"https://streetviewpixels-pa.googleapis.com/v1/thumbnail"
               f"?panoid={p['panoid']}&cb_client=maps_sv.tactile&w=1200&h=800"
               f"&yaw={p['yaw']}&pitch={pitch}&thumbfov={fov}")
        out = f"gsv_{idx:02d}_{p['label']}_{p['date']}_{tag}.jpg"
        try:
            data = fetch(url, timeout=20)
            with open(os.path.join(SRC_DIR, out), "wb") as f:
                f.write(data)
            print(f"  SAVED {out} ({len(data)} bytes)")
        except Exception as e:
            print(f"  WARN {out}: {e}")

# 4. Write SHA-256 source_index.json
files = sorted(f for f in os.listdir(SRC_DIR) if f != "source_index.json")
entries = []
for fn in files:
    fp = os.path.join(SRC_DIR, fn)
    if os.path.isfile(fp):
        raw = open(fp, "rb").read()
        entries.append({"file": fn, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
with open(os.path.join(SRC_DIR, "source_index.json"), "w", encoding="utf-8") as f:
    json.dump({"building_id": BID, "count": len(entries), "files": entries}, f, indent=2)
print(f"INDEXED {len(entries)} files in source_index.json")
