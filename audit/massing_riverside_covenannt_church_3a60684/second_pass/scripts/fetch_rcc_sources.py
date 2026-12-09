"""Fetch & archive all primary visual, Esri aerial, 3DEP LiDAR NDHM, and Google Street View
sources for Rank 225: Riverside Covenant Church (massing_riverside_covenannt_church_3a60684,
1850 Woodland Ave, West Lafayette, IN 47906)."""
import hashlib
import json
import math
import os
import re
import urllib.request
from io import BytesIO
import numpy as np
from PIL import Image, ImageDraw

BID = "massing_riverside_covenannt_church_3a60684"
SRC_DIR = f"audit/{BID}/second_pass/sources"
os.makedirs(SRC_DIR, exist_ok=True)

ORIG_LAT = 40.4274
ORIG_LON = -86.9137
LAT_M = 111040.0
LON_M = 111412.84 * math.cos(math.radians(ORIG_LAT))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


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


# 1. Calibrated exact 4-corner main footprint from baseline .blend & manifest (CCW)
ring_xy = [
    [-157.0014, 2000.9630],  # V0 SW
    [-124.5868, 2000.5743],  # V1 SE
    [-124.4256, 2013.9103],  # V2 NE
    [-156.8403, 2014.2878],  # V3 NW
]
xs = [p[0] for p in ring_xy]
ys = [p[1] for p in ring_xy]
CX = sum(xs) / 4.0
CY = sum(ys) / 4.0
CLAT, CLON = xy_to_latlon(CX, CY)
THETA = math.atan2(ring_xy[1][1] - ring_xy[0][1], ring_xy[1][0] - ring_xy[0][0])
THETA_DEG = math.degrees(THETA)
UX, UY = math.cos(THETA), math.sin(THETA)
VX, VY = -math.sin(THETA), math.cos(THETA)
ring_uv = [[round((x - CX) * UX + (y - CY) * UY, 4), round((x - CX) * VX + (y - CY) * VY, 4)] for x, y in ring_xy]
W_M = math.hypot(ring_xy[1][0] - ring_xy[0][0], ring_xy[1][1] - ring_xy[0][1])
D_M = math.hypot(ring_xy[3][0] - ring_xy[0][0], ring_xy[3][1] - ring_xy[0][1])

frame = {
    "building_id": BID,
    "name": "Riverside Covenant Church",
    "address": "1850 Woodland Ave, West Lafayette, IN 47906",
    "cx": round(CX, 4), "cy": round(CY, 4),
    "clat": round(CLAT, 7), "clon": round(CLON, 7),
    "theta_deg": round(THETA_DEG, 4),
    "ux": UX, "uy": UY, "vx": VX, "vy": VY,
    "width_u_m": round(W_M, 4), "depth_v_m": round(D_M, 4),
    "area_m2": round(W_M * D_M, 2),
    "ring_xy": ring_xy,
    "ring_uv": ring_uv,
}
with open(os.path.join(SRC_DIR, "rcc_frame.json"), "w", encoding="utf-8") as f:
    json.dump(frame, f, indent=2)
print(f"RCC Frame: CX={CX:.2f}, CY={CY:.2f} ({CLAT:.6f}, {CLON:.6f}), theta={THETA_DEG:.3f} deg, {W_M:.2f} x {D_M:.2f} m ({frame['area_m2']} m2)")


# 2. Esri World Imagery z19 & z20 aerial mosaics + labeled footprint overlay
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
    half = 440 if z == 20 else 380
    crop = canvas.crop((cx_px - half, cy_px - half, cx_px + half, cy_px + half))
    crop.save(os.path.join(SRC_DIR, out_raw), quality=94)
    print(f"  SAVED {out_raw} ({crop.size})")
    if out_overlay:
        ov = crop.copy()
        dr = ImageDraw.Draw(ov)
        pts = []
        for idx, (x, y) in enumerate(ring_xy):
            la, lo = xy_to_latlon(x, y)
            xt, yt = latlon_to_tile_f(la, lo, z)
            px = (xt - tx0) * 256 - (cx_px - half)
            py = (yt - ty0) * 256 - (cy_px - half)
            pts.append((px, py))
        dr.polygon(pts, outline=(255, 220, 40), width=3)
        for idx, (px, py) in enumerate(pts):
            dr.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(255, 60, 60))
            dr.text((px + 6, py - 8), f"V{idx}", fill=(255, 255, 120))
        ov.save(os.path.join(SRC_DIR, out_overlay), quality=94)
        print(f"  SAVED {out_overlay}")


fetch_esri_mosaic(20, 2, "esri_z20_rcc_raw.jpg", "esri_z20_rcc_overlay.jpg")
fetch_esri_mosaic(19, 2, "esri_z19_rcc_context.jpg")


# 3. 2018 Indiana 5-ft 3DEP LiDAR NDHM height sampling & colorized roof heatmap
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

GRID_N = 280
SPAN_M = 34.0
hm = Image.new("RGB", (GRID_N, GRID_N))
hm_px = hm.load()
for r in range(GRID_N):
    wy = CY + SPAN_M - (r / (GRID_N - 1)) * (2 * SPAN_M)
    for c in range(GRID_N):
        wx = CX - SPAN_M + (c / (GRID_N - 1)) * (2 * SPAN_M)
        la, lo = xy_to_latlon(wx, wy)
        ef, nf = ll_to_spw_ft(la, lo)
        col = int((ef - e0) / px_ft); row = int((n1 - nf) / px_ft)
        hm_m = max(0.0, float(arr[row, col]) * 0.3048) if (0 <= row < H and 0 <= col < W) else 0.0
        t = min(1.0, hm_m / 12.0)
        if t < 0.25:
            u = t / 0.25; col_rgb = (int(15 + 10 * u), int(25 + 110 * u), int(70 + 110 * u))
        elif t < 0.50:
            u = (t - 0.25) / 0.25; col_rgb = (int(25 + 35 * u), int(135 + 85 * u), int(180 - 110 * u))
        elif t < 0.75:
            u = (t - 0.50) / 0.25; col_rgb = (int(60 + 195 * u), int(220 + 25 * u), int(70 - 40 * u))
        else:
            u = (t - 0.75) / 0.25; col_rgb = (255, int(245 - 190 * u), int(30 - 20 * u))
        hm_px[c, r] = col_rgb

hm = hm.resize((560, 560), Image.NEAREST)
dr = ImageDraw.Draw(hm)
pts_hm = [((x - (CX - SPAN_M)) / (2 * SPAN_M) * 560, ((CY + SPAN_M) - y) / (2 * SPAN_M) * 560) for x, y in ring_xy]
dr.polygon(pts_hm, outline=(255, 255, 255), width=3)

all_h = []
grid_samples = []
for u_s in np.linspace(-15.5, 15.5, 9):
    for v_s in np.linspace(-6.0, 6.0, 5):
        gx = CX + u_s * UX + v_s * VX
        gy = CY + u_s * UY + v_s * VY
        la, lo = xy_to_latlon(gx, gy)
        ef, nf = ll_to_spw_ft(la, lo)
        col = int((ef - e0) / px_ft); row = int((n1 - nf) / px_ft)
        if 0 <= row < H and 0 <= col < W:
            hm_m = float(arr[row, col]) * 0.3048
            if 0.5 < hm_m < 35.0:
                all_h.append(hm_m)
                grid_samples.append({"u": round(float(u_s), 1), "v": round(float(v_s), 1), "h_m": round(hm_m, 2)})
                px = (gx - (CX - SPAN_M)) / (2 * SPAN_M) * 560
                py = ((CY + SPAN_M) - gy) / (2 * SPAN_M) * 560
                dr.text((px - 12, py - 6), f"{hm_m:.1f}", fill=(0, 0, 0))
                dr.text((px - 13, py - 7), f"{hm_m:.1f}", fill=(255, 255, 255))

hm.save(os.path.join(SRC_DIR, "ndhm_rcc_heatmap.png"))
all_h.sort()
lidar_summary = {
    "tile": tile_name, "url": tile_url, "n_samples": len(all_h),
    "min_m": round(all_h[0], 2) if all_h else None,
    "p25_m": round(all_h[len(all_h)//4], 2) if all_h else None,
    "median_m": round(all_h[len(all_h)//2], 2) if all_h else None,
    "p75_m": round(all_h[3*len(all_h)//4], 2) if all_h else None,
    "p90_m": round(all_h[int(len(all_h)*0.9)], 2) if all_h else None,
    "max_m": round(all_h[-1], 2) if all_h else None,
    "grid_samples": grid_samples,
}
with open(os.path.join(SRC_DIR, "lidar_2018_ndhm_rcc.json"), "w", encoding="utf-8") as f:
    json.dump(lidar_summary, f, indent=2)
os.remove(tif_path)
print(f"LIDAR SUMMARY: min={lidar_summary['min_m']}m p25={lidar_summary['p25_m']}m med={lidar_summary['median_m']}m p75={lidar_summary['p75_m']}m p90={lidar_summary['p90_m']}m max={lidar_summary['max_m']}m")


# 4. Discover ALL Google Street View panoids around Riverside Covenant Church (Woodland Ave & Lindberg Rd)!
def discover_gsv(lat, lon, radius=65):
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
    ("south_road",   CX,      CY - 35),
    ("sw_road",      CX - 35, CY - 30),
    ("se_road",      CX + 35, CY - 30),
    ("west_road",    CX - 45, CY),
    ("nw_road",      CX - 38, CY + 35),
    ("north_road",   CX,      CY + 40),
    ("ne_road",      CX + 38, CY + 35),
    ("east_road",    CX + 45, CY),
    ("far_west",     CX - 65, CY + 10),
    ("far_nw",       CX - 55, CY + 55),
    ("far_sw",       CX - 55, CY - 45),
    ("far_se",       CX + 55, CY - 45),
]
panos = {}
for lbl, px, py in probes:
    la, lo = xy_to_latlon(px, py)
    try:
        info = discover_gsv(la, lo, radius=65)
    except Exception:
        continue
    if info:
        pid = info["panoid"]
        px2, py2 = latlon_to_xy(info["lat"], info["lon"])
        dx, dy = CX - px2, CY - py2
        dist = math.hypot(dx, dy)
        yaw = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
        if pid not in panos:
            info.update({"x": round(px2, 2), "y": round(py2, 2), "dist_m": round(dist, 1),
                         "yaw": round(yaw, 1), "probes": [lbl]})
            panos[pid] = info
        else:
            panos[pid]["probes"].append(lbl)

print(f"Discovered {len(panos)} unique GSV panoids around Riverside Covenant Church:")
for pid, inf in sorted(panos.items(), key=lambda kv: kv[1]["dist_m"]):
    print(f"  {pid} date={inf['date']} dist={inf['dist_m']}m yaw={inf['yaw']} deg pos=({inf['x']},{inf['y']}) probes={inf['probes']}")

with open(os.path.join(SRC_DIR, "gsv_panos_discovered.json"), "w", encoding="utf-8") as f:
    json.dump(list(panos.values()), f, indent=2)

for idx, (pid, inf) in enumerate(sorted(panos.items(), key=lambda kv: kv[1]["dist_m"])[:8]):
    yaw = inf["yaw"]
    fov_w = 72 if inf["dist_m"] < 55 else 54
    for suffix, fov, pitch in [("wide", fov_w, -3), ("zoom", 34, -4)]:
        url = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={yaw}&thumbfov={fov}"
        fn = f"gsv_{idx+1:02d}_{inf['probes'][0]}_{inf['date']}_{suffix}.jpg"
        try:
            raw = fetch(url, timeout=20)
            if len(raw) > 5000:
                with open(os.path.join(SRC_DIR, fn), "wb") as f:
                    f.write(raw)
                print(f"  SAVED {fn} ({len(raw)} B)")
        except Exception as e:
            print(f"  FAIL {fn}: {e}")

# 5. Build SHA-256 source index
index = []
for fn in sorted(os.listdir(SRC_DIR)):
    if fn == "source_index.json":
        continue
    p = os.path.join(SRC_DIR, fn)
    if os.path.isfile(p):
        with open(p, "rb") as f:
            b = f.read()
        index.append({"file": fn, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()})
with open(os.path.join(SRC_DIR, "source_index.json"), "w", encoding="utf-8") as f:
    json.dump({"building_id": BID, "count": len(index), "files": index}, f, indent=2)
print(f"DONE: Archived {len(index)} primary sources in {SRC_DIR}/")
