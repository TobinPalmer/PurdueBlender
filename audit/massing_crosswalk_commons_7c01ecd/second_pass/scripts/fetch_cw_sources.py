"""Fetch & archive all primary GIS/OSM footprint, Esri z19/z20 aerial, Indiana 6-inch ortho,
2018 3DEP LiDAR NDHM height map, Google Street View multi-angle photos, and official
crosswalkcommons.com exterior/interior gallery photos for Rank 205: Crosswalk Commons (925 Hilltop Dr).
"""

import hashlib
import json
import math
import os
import re
import urllib.parse
import urllib.request
from io import BytesIO
import numpy as np
from PIL import Image, ImageDraw

BID = "massing_crosswalk_commons_7c01ecd"
ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
SRC_DIR = os.path.join(ROOT, "audit", BID, "second_pass", "sources")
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


# 1. Load baseline blend bounds & query OSM map API for exact Crosswalk Commons building polygon!
base = json.load(open(os.path.join(SRC_DIR, "baseline_blend_info.json"), encoding="utf-8"))
wb = base["world_bounds"]
CX = 0.5 * (wb["x"][0] + wb["x"][1])
CY = 0.5 * (wb["y"][0] + wb["y"][1])
CLAT, CLON = xy_to_latlon(CX, CY)
print(f"Baseline center: world=({CX:.2f}, {CY:.2f}) -> latlon=({CLAT:.6f}, {CLON:.6f})")

# Query OSM 0.6 map bbox around Crosswalk Commons
osm_url = f"https://api.openstreetmap.org/api/0.6/map.json?bbox={CLON-0.0012:.6f},{CLAT-0.0010:.6f},{CLON+0.0012:.6f},{CLAT+0.0010:.6f}"
ring_xy, ring_ll, osm_way_id, osm_tags = None, None, None, {}
try:
    osm_raw = json.loads(fetch(osm_url, timeout=25).decode("utf-8"))
    nodes = {el["id"]: (el["lat"], el["lon"]) for el in osm_raw["elements"] if el["type"] == "node"}
    best_d = 1e9
    for el in osm_raw["elements"]:
        if el["type"] == "way" and "building" in el.get("tags", {}):
            pts_ll = [nodes[nid] for nid in el["nodes"] if nid in nodes]
            if len(pts_ll) < 4:
                continue
            pts_xy = [latlon_to_xy(la, lo) for la, lo in pts_ll]
            mx = sum(p[0] for p in pts_xy) / len(pts_xy)
            my = sum(p[1] for p in pts_xy) / len(pts_xy)
            d = math.hypot(mx - CX, my - CY)
            if d < best_d:
                best_d = d
                osm_way_id = el["id"]
                osm_tags = el.get("tags", {})
                ring_ll = pts_ll[:-1] if pts_ll[0] == pts_ll[-1] else pts_ll
                ring_xy = [list(latlon_to_xy(la, lo)) for la, lo in ring_ll]
    if ring_xy:
        open(os.path.join(SRC_DIR, f"osm_way_{osm_way_id}_raw.json"), "w", encoding="utf-8").write(
            json.dumps({"way_id": osm_way_id, "tags": osm_tags, "pts_latlon": ring_ll, "pts_world": ring_xy}, indent=2))
        print(f"OSM way {osm_way_id}: {len(ring_xy)} verts, dist={best_d:.2f}m, tags={osm_tags}")
except Exception as e:
    print("OSM fetch warning:", e)

if not ring_xy:
    # Fallback to baseline blend bbox
    ring_xy = [[wb["x"][0], wb["y"][0]], [wb["x"][1], wb["y"][0]], [wb["x"][1], wb["y"][1]], [wb["x"][0], wb["y"][1]]]
    ring_ll = [list(xy_to_latlon(x, y)) for x, y in ring_xy]

# Ensure CCW orientation
area2 = sum(ring_xy[i][0] * ring_xy[(i + 1) % len(ring_xy)][1] - ring_xy[(i + 1) % len(ring_xy)][0] * ring_xy[i][1]
            for i in range(len(ring_xy)))
if area2 < 0:
    ring_xy.reverse()
    ring_ll.reverse()

# Compute exact dominant orientation angle (UX, UY) & local UV frame
ang_w = {}
for i in range(len(ring_xy)):
    p0, p1 = ring_xy[i], ring_xy[(i + 1) % len(ring_xy)]
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L > 2.0:
        ang = math.degrees(math.atan2(dy, dx)) % 90.0
        k = round(ang, 1)
        ang_w[k] = ang_w.get(k, 0.0) + L
best_ang = max(ang_w, key=ang_w.get) if ang_w else 0.0
if best_ang > 45.0:
    best_ang -= 90.0
theta = math.radians(best_ang)
UX, UY = math.cos(theta), math.sin(theta)
VX, VY = -math.sin(theta), math.cos(theta)
ring_uv = [[round((x - CX) * UX + (y - CY) * UY, 4), round((x - CX) * VX + (y - CY) * VY, 4)] for x, y in ring_xy]
fp_data = {
    "osm_way_id": osm_way_id, "tags": osm_tags, "vertex_count": len(ring_xy),
    "area_m2": round(abs(area2) * 0.5, 2),
    "origin_world": [round(CX, 4), round(CY, 4)], "theta_deg": round(best_ang, 4),
    "u_axis": [round(UX, 6), round(UY, 6)], "v_axis": [round(VX, 6), round(VY, 6)],
    "world_bbox": {"x": [round(min(p[0] for p in ring_xy), 4), round(max(p[0] for p in ring_xy), 4)],
                   "y": [round(min(p[1] for p in ring_xy), 4), round(max(p[1] for p in ring_xy), 4)]},
    "uv_bbox": {"u": [min(p[0] for p in ring_uv), max(p[0] for p in ring_uv)],
                "v": [min(p[1] for p in ring_uv), max(p[1] for p in ring_uv)]},
    "pts_world": [[round(x, 4), round(y, 4)] for x, y in ring_xy],
    "pts_uv": ring_uv,
}
open(os.path.join(SRC_DIR, "cw_footprint_calibrated.json"), "w", encoding="utf-8").write(json.dumps(fp_data, indent=2))
print(f"Footprint calibrated: area={fp_data['area_m2']}m2 theta={best_ang:.3f}deg uv_bbox={fp_data['uv_bbox']}")


# 2. Esri z19 & z20 aerial mosaics + GIS/OSM vertex overlay!
def latlon_to_tile_f(lat, lon, z):
    n = 2.0 ** z
    xt = (lon + 180.0) / 360.0 * n
    lr = math.radians(lat)
    yt = (1.0 - math.log(math.tan(lr) + 1.0 / math.cos(lr)) / math.pi) / 2.0 * n
    return xt, yt


def fetch_esri_mosaic(z, rad, out_raw, out_overlay=None):
    xf, yf = latlon_to_tile_f(CLAT, CLON, z)
    txc, tyc = int(xf), int(yf)
    tx0, ty0 = txc - rad, tyc - rad
    cnt = 2 * rad + 1
    canvas = Image.new("RGB", (cnt * 256, cnt * 256))
    for dy in range(cnt):
        for dx in range(cnt):
            u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty0+dy}/{tx0+dx}"
            im = Image.open(BytesIO(fetch(u, timeout=20))).convert("RGB")
            canvas.paste(im, (dx * 256, dy * 256))
    cx_px, cy_px = int((xf - tx0) * 256), int((yf - ty0) * 256)
    half = 420 if z == 20 else 360
    crop = canvas.crop((cx_px - half, cy_px - half, cx_px + half, cy_px + half))
    crop.save(os.path.join(SRC_DIR, out_raw), quality=94)
    print(f"SAVED {out_raw} {crop.size}")
    if out_overlay:
        ov = crop.copy()
        dr = ImageDraw.Draw(ov)
        pts = []
        for x, y in ring_xy:
            la, lo = xy_to_latlon(x, y)
            xt, yt = latlon_to_tile_f(la, lo, z)
            pts.append(((xt - tx0) * 256 - (cx_px - half), (yt - ty0) * 256 - (cy_px - half)))
        dr.polygon(pts, outline=(255, 220, 40), width=3)
        for idx, (px, py) in enumerate(pts):
            dr.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 60, 60))
            dr.text((px + 5, py - 8), f"V{idx}", fill=(255, 255, 120))
        ov.save(os.path.join(SRC_DIR, out_overlay), quality=94)
        print(f"SAVED {out_overlay}")


fetch_esri_mosaic(20, 2, "esri_z20_cw_raw.jpg", "esri_z20_cw_overlay.jpg")
fetch_esri_mosaic(19, 2, "esri_z19_cw_context.jpg")

# 3. Indiana IGIO 2023 6-inch Leaf-Off Orthophoto!
def ll_to_3857(lat, lon):
    x = lon * 20037508.34 / 180.0
    y = math.log(math.tan((90.0 + lat) * math.pi / 360.0)) / (math.pi / 180.0) * 20037508.34 / 180.0
    return x, y

try:
    mx0, my0 = ll_to_3857(CLAT, CLON)
    sp = 62.0
    ortho_url = (f"https://di-ingov.img.arcgis.com/arcgis/rest/services/DynamicWebMercator/Indiana_2023_Imagery/"
                 f"ImageServer/exportImage?bbox={mx0-sp},{my0-sp},{mx0+sp},{my0+sp}&bboxSR=3857&size=1024,1024&format=jpg&f=image")
    open(os.path.join(SRC_DIR, "indiana_ortho_6in_cw.jpg"), "wb").write(fetch(ortho_url, timeout=30))
    print("SAVED indiana_ortho_6in_cw.jpg")
except Exception as e:
    print("Indiana ortho warning:", e)

# 4. 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF height sampling & heatmap!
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
te, tn = (int(e_ft) // 5000) * 5, (int(n_ft) // 5000) * 5
tile_name = f"in2018_{te:04d}{tn:04d}_12_ndhm.tif"
tile_url = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tile_name}"
tif_path = os.path.join(SRC_DIR, tile_name)
open(tif_path, "wb").write(fetch(tile_url, timeout=45))
arr = np.array(Image.open(tif_path), dtype=np.float32)
H, W = arr.shape
e0, n1, px_ft = te * 1000.0, tn * 1000.0 + 5000.0, 5000.0 / W

def point_in_poly(x, y, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside

GRID_N, SPAN_M = 320, 44.0
hm = Image.new("RGB", (GRID_N, GRID_N))
hm_px = hm.load()
for r in range(GRID_N):
    wy = CY + SPAN_M - (r / (GRID_N - 1)) * (2 * SPAN_M)
    for c in range(GRID_N):
        wx = CX - SPAN_M + (c / (GRID_N - 1)) * (2 * SPAN_M)
        la, lo = xy_to_latlon(wx, wy)
        ef, nf = ll_to_spw_ft(la, lo)
        col, row = int((ef - e0) / px_ft), int((n1 - nf) / px_ft)
        hm_m = max(0.0, float(arr[row, col]) * 0.3048) if (0 <= row < H and 0 <= col < W) else 0.0
        t = min(1.0, hm_m / 18.0)
        if t < 0.25:
            u = t / 0.25; col_rgb = (int(15 + 10 * u), int(25 + 110 * u), int(70 + 110 * u))
        elif t < 0.50:
            u = (t - 0.25) / 0.25; col_rgb = (int(25 + 35 * u), int(135 + 85 * u), int(180 - 110 * u))
        elif t < 0.75:
            u = (t - 0.50) / 0.25; col_rgb = (int(60 + 195 * u), int(220 + 25 * u), int(70 - 40 * u))
        else:
            u = (t - 0.75) / 0.25; col_rgb = (255, int(245 - 190 * u), int(30 - 20 * u))
        hm_px[c, r] = col_rgb

hm = hm.resize((640, 640), Image.NEAREST)
dr = ImageDraw.Draw(hm)
pts_hm = [((x - (CX - SPAN_M)) / (2 * SPAN_M) * 640, ((CY + SPAN_M) - y) / (2 * SPAN_M) * 640) for x, y in ring_xy]
dr.polygon(pts_hm, outline=(255, 255, 255), width=2)

all_h, grid_samples = [], []
for gy in np.arange(wb["y"][0] - 2.0, wb["y"][1] + 2.0, 4.0):
    for gx in np.arange(wb["x"][0] - 2.0, wb["x"][1] + 2.0, 4.0):
        if not point_in_poly(gx, gy, ring_xy):
            continue
        la, lo = xy_to_latlon(gx, gy)
        ef, nf = ll_to_spw_ft(la, lo)
        col, row = int((ef - e0) / px_ft), int((n1 - nf) / px_ft)
        if 0 <= row < H and 0 <= col < W:
            hm_m = float(arr[row, col]) * 0.3048
            if 1.0 < hm_m < 40.0:
                all_h.append(hm_m)
                grid_samples.append({"x": round(float(gx), 1), "y": round(float(gy), 1),
                                     "u": round(float((gx - CX) * UX + (gy - CY) * UY), 1),
                                     "v": round(float((gx - CX) * VX + (gy - CY) * VY), 1),
                                     "h_m": round(hm_m, 2)})
                px = (gx - (CX - SPAN_M)) / (2 * SPAN_M) * 640
                py = ((CY + SPAN_M) - gy) / (2 * SPAN_M) * 640
                dr.text((px - 14, py - 6), f"{hm_m:.1f}", fill=(0, 0, 0))
                dr.text((px - 15, py - 7), f"{hm_m:.1f}", fill=(255, 255, 255))

hm.save(os.path.join(SRC_DIR, "ndhm_cw_heatmap.png"))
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
open(os.path.join(SRC_DIR, "lidar_2018_ndhm_cw.json"), "w", encoding="utf-8").write(json.dumps(lidar_summary, indent=2))
os.remove(tif_path)
print(f"LIDAR: min={lidar_summary['min_m']} med={lidar_summary['median_m']} p75={lidar_summary['p75_m']} p90={lidar_summary['p90_m']} max={lidar_summary['max_m']}")

# 5. Discover & download ALL Google Street View panoids around 925 Hilltop Drive!
def discover_gsv(lat, lon, radius=75):
    url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = [
        ["apiv3"], [[None, None, lat, lon], radius],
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
    ("south", CX, CY - 32), ("se", CX + 40, CY - 28), ("sw", CX - 40, CY - 28),
    ("east", CX + 50, CY), ("ne", CX + 45, CY + 32), ("north", CX, CY + 35),
    ("nw", CX - 45, CY + 32), ("west", CX - 50, CY),
    ("far_se", CX + 65, CY - 45), ("far_sw", CX - 65, CY - 45),
    ("far_ne", CX + 65, CY + 45), ("far_nw", CX - 65, CY + 45),
]
panos = {}
for lbl, px, py in probes:
    la, lo = xy_to_latlon(px, py)
    try:
        info = discover_gsv(la, lo, radius=70)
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

print(f"Discovered {len(panos)} unique GSV panoids around 925 Hilltop Dr:")
gsv_files = []
for idx, (pid, inf) in enumerate(sorted(panos.items(), key=lambda kv: kv[1]["dist_m"])[:8]):
    print(f"  {pid} date={inf['date']} dist={inf['dist_m']}m yaw={inf['yaw']} pos=({inf['x']},{inf['y']}) probes={inf['probes']}")
    fov_w = 76 if inf["dist_m"] < 52 else 58
    for suffix, fov, pitch in [("wide", fov_w, -6), ("zoom", 40, -7)]:
        url = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={inf['yaw']}&thumbfov={fov}"
        fn = f"gsv_{idx+1:02d}_{inf['probes'][0]}_{inf['date']}_{suffix}.jpg"
        try:
            raw = fetch(url, timeout=20)
            if len(raw) > 5000:
                open(os.path.join(SRC_DIR, fn), "wb").write(raw)
                gsv_files.append(fn)
        except Exception as e:
            print("  GSV dl err:", fn, e)

open(os.path.join(SRC_DIR, "gsv_panos_discovered.json"), "w", encoding="utf-8").write(json.dumps(list(panos.values()), indent=2))

# Build compact GSV contact sheet for rapid visual inspection!
if gsv_files:
    cols = 4
    rows = math.ceil(len(gsv_files) / cols)
    tw, th = 420, 280
    sh = Image.new("RGB", (cols * tw, rows * th), (20, 20, 24))
    dr = ImageDraw.Draw(sh)
    for i, fn in enumerate(gsv_files):
        r, c = divmod(i, cols)
        im = Image.open(os.path.join(SRC_DIR, fn)).convert("RGB").resize((tw, th), Image.BILINEAR)
        sh.paste(im, (c * tw, r * th))
        dr.rectangle([c * tw, r * th, c * tw + 340, r * th + 20], fill=(15, 15, 18))
        dr.text((c * tw + 6, r * th + 4), fn[:-4], fill=(255, 240, 120))
    sh.save(os.path.join(SRC_DIR, "gsv_contact_sheet.jpg"), "JPEG", quality=84)
    print(f"SAVED gsv_contact_sheet.jpg ({len(gsv_files)} captures)")

# 6. Fetch official crosswalkcommons.com homepage & gallery images!
gal_dir = os.path.join(SRC_DIR, "official_gallery")
os.makedirs(gal_dir, exist_ok=True)
gal_urls = []
for page_url in ["https://www.crosswalkcommons.com/", "https://www.crosswalkcommons.com/gallery",
                 "https://www.crosswalkcommons.com/floor-plans", "https://www.crosswalkcommons.com/amenities"]:
    try:
        html = fetch(page_url, timeout=20).decode("utf-8", errors="ignore")
        fn_h = "cw_page_" + (page_url.rstrip("/").split("/")[-1] or "home") + ".html"
        open(os.path.join(SRC_DIR, fn_h), "w", encoding="utf-8").write(html)
        for m in re.findall(r'https?://[^\s"\'<>]+\.(?:jpg|jpeg|png|webp)', html, re.I):
            if any(k in m.lower() for k in ("logo", "icon", "favicon", "sprite", "svg")):
                continue
            if m not in gal_urls:
                gal_urls.append(m)
    except Exception as e:
        print("CW page warn:", page_url, e)

print(f"Found {len(gal_urls)} candidate image URLs on crosswalkcommons.com")
saved_gal = []
for i, u in enumerate(gal_urls[:24]):
    try:
        raw = fetch(u, timeout=15)
        if len(raw) < 12000:
            continue
        im = Image.open(BytesIO(raw)).convert("RGB")
        if im.width < 400 or im.height < 260:
            continue
        fn = f"cw_web_{len(saved_gal)+1:02d}.jpg"
        im.save(os.path.join(gal_dir, fn), "JPEG", quality=90)
        saved_gal.append({"file": fn, "url": u, "size": [im.width, im.height]})
    except Exception:
        pass
open(os.path.join(SRC_DIR, "official_gallery_index.json"), "w", encoding="utf-8").write(json.dumps(saved_gal, indent=2))
print(f"Saved {len(saved_gal)} official crosswalkcommons.com images!")
if saved_gal:
    cols = 4
    rows = math.ceil(len(saved_gal) / cols)
    tw, th = 400, 270
    sh = Image.new("RGB", (cols * tw, rows * th), (20, 20, 24))
    dr = ImageDraw.Draw(sh)
    for i, rec in enumerate(saved_gal):
        r, c = divmod(i, cols)
        im = Image.open(os.path.join(gal_dir, rec["file"])).convert("RGB").resize((tw, th), Image.BILINEAR)
        sh.paste(im, (c * tw, r * th))
        dr.rectangle([c * tw, r * th, c * tw + 180, r * th + 20], fill=(15, 15, 18))
        dr.text((c * tw + 6, r * th + 4), rec["file"][:-4], fill=(255, 240, 120))
    sh.save(os.path.join(SRC_DIR, "official_gallery_sheet.jpg"), "JPEG", quality=84)
    print("SAVED official_gallery_sheet.jpg")

# Write SHA-256 source index
idx_out = []
for root_d, _, fns in os.walk(SRC_DIR):
    for fn in sorted(fns):
        if fn == "source_index.json":
            continue
        p = os.path.join(root_d, fn)
        rel = os.path.relpath(p, SRC_DIR)
        idx_out.append({"file": rel, "bytes": os.path.getsize(p),
                        "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest()})
open(os.path.join(SRC_DIR, "source_index.json"), "w", encoding="utf-8").write(json.dumps(idx_out, indent=2))
print(f"DONE: {len(idx_out)} indexed primary sources in {SRC_DIR}")
