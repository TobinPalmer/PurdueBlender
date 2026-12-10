"""Fetch & SHA-256-index all Phase 1 ground-truth sources for Rank 84: Bechtel Innovation Design Center (BIDC, GIS FID 912)."""
import os, sys, json, math, time, shutil, hashlib, urllib.request, urllib.parse
from PIL import Image, ImageDraw
import numpy as np

ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
SRC_OLD = os.path.join(ROOT, "audit", "bechtel_innovation_design_center_bidc", "sources")
OUT_DIR = os.path.join(ROOT, "audit", "bechtel_innovation_design_center_bidc", "second_pass", "sources")
os.makedirs(OUT_DIR, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36"}

# Exact 24-vertex local GIS FID 912 ring from baseline .blend
RING_LOCAL = [
    (-17.5418, -8.8020), (-18.0698, -8.8010), (-18.0346, 10.1526), (-16.8973, 10.1505),
    (-16.8868, 15.8097), ( 17.6388, 15.7453), ( 17.5788,-16.4417), ( 13.3748,-16.4339),
    ( 13.3724,-17.7293), ( 12.9155,-17.7285), ( 12.9191,-15.7879), (  2.5360,-15.7685),
    (  2.5337,-17.0385), (  2.0107,-17.0376), (  2.0132,-15.7422), (-12.5760,-14.1808),
    (-12.6225,-14.5973), (-13.0134,-14.5559), (-13.0180,-17.0096), (-17.3844,-17.0014),
    (-17.3727,-10.6819), (-18.6115,-10.6796), (-18.6107,-10.2224), (-17.5444,-10.2243),
]

def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()

# 1. Extract exact WGS84 ring from gis_feature_912.json
gis = json.load(open(os.path.join(SRC_OLD, "gis_feature_912.json")))
ring_wgs = gis["feature"]["geometry"]["rings"][0]
lons = [p[0] for p in ring_wgs[:-1]]
lats = [p[1] for p in ring_wgs[:-1]]
CLON = sum(lons) / len(lons)
CLAT = sum(lats) / len(lats)
print(f"BIDC WGS84 centroid: lat={CLAT:.7f}, lon={CLON:.7f}, ring_pts={len(ring_wgs)}")

# Copy authoritative legacy archive plans & GIS JSON into self-contained second_pass/sources/
for fn in ["gis_feature_912.json", "first_floor_plan.png", "second_floor_plan.png", "basement_plan.png", "architect_photo.jpg"]:
    shutil.copy2(os.path.join(SRC_OLD, fn), os.path.join(OUT_DIR, fn))

# 2. Download all 8 official Shive-Hattery & Purdue BIDC architectural photographs!
OFFICIAL_PHOTOS = [
    ("shive_n17.jpg", "https://www.shive-hattery.com/wp-content/uploads/2023/04/7151300_N17_1200X800.jpg"),
    ("shive_n20.jpg", "https://www.shive-hattery.com/wp-content/uploads/2023/04/7151300_N20_1200X800.jpg"),
    ("shive_n22.jpg", "https://www.shive-hattery.com/wp-content/uploads/2023/04/7151300_N22_1200X800.jpg"),
    ("shive_n29.jpg", "https://www.shive-hattery.com/wp-content/uploads/2023/04/7151300_N29_1200X800.jpg"),
    ("shive_n33.jpg", "https://www.shive-hattery.com/wp-content/uploads/2023/04/7151300_N33_1200X800.jpg"),
    ("purdue_about_photo.jpg", "https://www.purdue.edu/bidc/wp-content/uploads/2020/04/bechtel-about.jpg"),
    ("purdue_engr_2018.jpg", "https://engineering.purdue.edu/Engr/AboutUs/News/Spotlights/2018/bidc-already-serving-large-number-of-students/Bechtel-Innovation-Design-Center-web.jpg"),
]
for fn, url in OFFICIAL_PHOTOS:
    try:
        data = fetch(url)
        open(os.path.join(OUT_DIR, fn), "wb").write(data)
        print(f"Downloaded {fn} ({len(data):,} bytes)")
    except Exception as e:
        print(f"WARN {fn}: {e}")

# 3. Esri z19 & z20 aerials + labeled V00..V23 polygon overlay
def ll_to_wm(lon, lat):
    x = lon * 20037508.34 / 180.0
    y = math.log(math.tan((90.0 + lat) * math.pi / 360.0)) / (math.pi / 180.0) * 20037508.34 / 180.0
    return x, y

def wm_to_tile(x, y, z):
    n = 2 ** z
    tx = (x + 20037508.34) / (2 * 20037508.34) * n
    ty = (20037508.34 - y) / (2 * 20037508.34) * n
    return tx, ty

def fetch_esri(z, half_t, out_clean, out_ov=None):
    cx, cy = ll_to_wm(CLON, CLAT)
    ctx, cty = wm_to_tile(cx, cy, z)
    tx0, ty0 = int(ctx) - half_t, int(cty) - half_t
    sz = (2 * half_t + 1) * 256
    canvas = Image.new("RGB", (sz, sz))
    for dy in range(2 * half_t + 1):
        for dx in range(2 * half_t + 1):
            url = f"https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty0+dy}/{tx0+dx}"
            data = fetch(url)
            from io import BytesIO
            tile = Image.open(BytesIO(data)).convert("RGB")
            canvas.paste(tile, (dx * 256, dy * 256))
    canvas.save(os.path.join(OUT_DIR, out_clean), quality=95)
    print(f"Saved {out_clean} ({sz}x{sz})")
    if out_ov:
        ov = canvas.copy()
        d = ImageDraw.Draw(ov)
        pts = []
        for lon, lat in ring_wgs[:-1]:
            wx, wy = ll_to_wm(lon, lat)
            tx, ty = wm_to_tile(wx, wy, z)
            pts.append(((tx - tx0) * 256, (ty - ty0) * 256))
        d.polygon(pts, outline=(255, 230, 0), width=3)
        for i, (px, py) in enumerate(pts):
            d.ellipse((px-4, py-4, px+4, py+4), fill=(255, 40, 40))
            d.text((px+6, py-6), f"V{i:02d}", fill=(255, 255, 0))
        ov.save(os.path.join(OUT_DIR, out_ov), quality=95)
        print(f"Saved {out_ov}")

fetch_esri(19, 1, "esri_z19.jpg")
fetch_esri(20, 2, "esri_z20.jpg", "esri_z20_gis_overlay.jpg")

# 4. 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF via S3 (exact surveyed roof heights!)
def ll_to_inwest_ft(lon_deg, lat_deg):
    a, f = 6378137.0, 1.0 / 298.257222101
    e2 = 2*f - f*f; ep2 = e2 / (1 - e2); k0 = 0.999966667
    lon0, lat0 = math.radians(-87.08333333333333), math.radians(37.5)
    FE, FN = 900000.0, 250000.0
    lat, lon = math.radians(lat_deg), math.radians(lon_deg)
    def mer(phi):
        return a * ((1 - e2/4 - 3*e2**2/64 - 5*e2**3/256)*phi - (3*e2/8 + 3*e2**2/32 + 45*e2**3/1024)*math.sin(2*phi)
                    + (15*e2**2/256 + 45*e2**3/1024)*math.sin(4*phi) - (35*e2**3/3072)*math.sin(6*phi))
    N = a / math.sqrt(1 - e2*math.sin(lat)**2); T = math.tan(lat)**2; C = ep2*math.cos(lat)**2; A = (lon - lon0)*math.cos(lat)
    E_m = FE + k0*N*(A + (1-T+C)*A**3/6 + (5-18*T+T**2+72*C-58*ep2)*A**5/120)
    N_m = FN + k0*(mer(lat)-mer(lat0) + N*math.tan(lat)*(A**2/2 + (5-T+9*C+4*C**2)*A**4/24 + (61-58*T+T**2+600*C-330*ep2)*A**6/720))
    ft = 3937.0 / 1200.0
    return E_m * ft, N_m * ft

e_ft, n_ft = ll_to_inwest_ft(CLON, CLAT)
te, tn = int(e_ft // 5000) * 5000, int(n_ft // 5000) * 5000
tcode = f"in2018_{te//1000:04d}{tn//1000:04d}_12_ndhm.tif"
turl = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tcode}"
tpath = f"/tmp/{tcode}"
print(f"NDHM tile: {tcode} (E={e_ft:.1f}, N={n_ft:.1f})")
try:
    if not os.path.exists(tpath) or os.path.getsize(tpath) < 100000:
        d = fetch(turl, timeout=60)
        open(tpath, "wb").write(d)
    im_tif = Image.open(tpath)
    arr = np.array(im_tif, dtype=np.float32)
    tags = im_tif.tag_v2
    px_x, px_y = tags.get(33550)[:2]
    x0_ft, y0_ft = tags.get(33922)[3:5]
    # Crop 160x160 ft centered on BIDC & compute per-zone heights
    r_c = int(round((y0_ft - n_ft) / px_y))
    c_c = int(round((e_ft - x0_ft) / px_x))
    hr = 22
    sub = arr[r_c-hr:r_c+hr, c_c-hr:c_c+hr] * 0.3048
    # Project ring_wgs into sub pixel coords
    ring_ft = [ll_to_inwest_ft(lon, lat) for lon, lat in ring_wgs[:-1]]
    poly_px = [((ef - x0_ft)/px_x - (c_c - hr), (y0_ft - nf)/px_y - (r_c - hr)) for ef, nf in ring_ft]
    mask = Image.new("L", (2*hr, 2*hr), 0)
    ImageDraw.Draw(mask).polygon(poly_px, fill=255)
    m_arr = np.array(mask) > 0
    vals = sub[m_arr & np.isfinite(sub) & (sub > 2.0) & (sub < 35.0)]
    stats = {
        "tile": tcode, "url": turl, "n_pixels": int(len(vals)),
        "p10_m": round(float(np.percentile(vals, 10)), 2),
        "p25_m": round(float(np.percentile(vals, 25)), 2),
        "p50_m": round(float(np.percentile(vals, 50)), 2),
        "p75_m": round(float(np.percentile(vals, 75)), 2),
        "p90_m": round(float(np.percentile(vals, 90)), 2),
        "max_m": round(float(np.max(vals)), 2),
    }
    for qn, ys, xs in [("NW_HighBay", slice(0, hr), slice(0, hr)), ("NE_Mech", slice(0, hr), slice(hr, 2*hr)),
                       ("SW_Atrium", slice(hr, 2*hr), slice(0, hr)), ("SE_Offices", slice(hr, 2*hr), slice(hr, 2*hr))]:
        qv = sub[ys, xs][m_arr[ys, xs] & np.isfinite(sub[ys, xs]) & (sub[ys, xs] > 2.0)]
        if len(qv):
            stats[qn] = {"p10": round(float(np.percentile(qv, 10)), 2), "med": round(float(np.median(qv)), 2), "p90": round(float(np.percentile(qv, 90)), 2), "max": round(float(np.max(qv)), 2)}
    json.dump(stats, open(os.path.join(OUT_DIR, "bidc_lidar_stats.json"), "w"), indent=2)
    print("LIDAR STATS:", json.dumps(stats))
    # Save colorized NDHM heatmap (upscaled 10x for crystal-clear reading)
    norm = np.clip((sub - 0.0) / 14.0, 0.0, 1.0)
    rgb = np.zeros((2*hr, 2*hr, 3), dtype=np.uint8)
    rgb[..., 0] = np.clip(norm * 2.0 - 0.5, 0, 1) * 255
    rgb[..., 1] = np.clip(1.0 - np.abs(norm - 0.5) * 2.0, 0, 1) * 255
    rgb[..., 2] = np.clip(1.0 - norm * 1.8, 0, 1) * 255
    hm = Image.fromarray(rgb).resize((440, 440), Image.NEAREST)
    ImageDraw.Draw(hm).polygon([(x*10, y*10) for x, y in poly_px], outline=(255, 255, 255), width=3)
    hm.save(os.path.join(OUT_DIR, "bidc_ndhm_heatmap.png"))
    # Remove invalid HTML file if present
    bad_tif = os.path.join(OUT_DIR, "bidc_2018_ndhm.tif")
    if os.path.exists(bad_tif): os.remove(bad_tif)
except Exception as e:
    print("WARN LiDAR:", e)

# 5. Google Street View 360-deg coverage around 1090 W. Third St (South) & N. Russell St (West)!
def search_gsv(lat, lon, rad=90):
    u = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = json.dumps([["apiv3"], [[None, None, lat, lon], rad],
                          [None, ["en", "US"], None, None, None, None, None, None, [2], None, [[[2, True, 2]]]],
                          [[1, 2, 3, 4, 8, 6]]]).encode("utf-8")
    req = urllib.request.Request(u, data=payload, headers={**HEADERS, "Content-Type": "application/json+protobuf"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.loads(r.read().decode("utf-8", errors="ignore"))
    try:
        n = data[1]
        return n[1][1], n[5][0][1][0][2], n[5][0][1][0][3]
    except Exception:
        return None

GSV_PROBES = [
    ("sv_01_south_3rd_mid.jpg",    CLAT - 0.00026, CLON + 0.00002),
    ("sv_02_sw_3rd_russell.jpg",   CLAT - 0.00028, CLON - 0.00042),
    ("sv_03_se_3rd_east.jpg",      CLAT - 0.00026, CLON + 0.00045),
    ("sv_04_west_russell_mid.jpg", CLAT + 0.00002, CLON - 0.00038),
    ("sv_05_nw_russell_north.jpg", CLAT + 0.00030, CLON - 0.00038),
    ("sv_06_east_alley.jpg",       CLAT + 0.00005, CLON + 0.00038),
    ("sv_07_north_drive.jpg",      CLAT + 0.00032, CLON + 0.00000),
]
seen_panos = {}
for fn, plat, plon in GSV_PROBES:
    try:
        res = search_gsv(plat, plon, rad=65)
        if not res:
            print(f"No pano for {fn}")
            continue
        pid, rlat, rlon = res
        dy = (CLAT - rlat) * 111111.0
        dx = (CLON - rlon) * 84700.0
        dist = math.hypot(dx, dy)
        yaw = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
        key = (pid, round(yaw / 12))
        if key in seen_panos:
            print(f"Skip dup pano {fn} -> {seen_panos[key]}")
            continue
        seen_panos[key] = fn
        u = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch=8&panoid={pid}&yaw={yaw:.1f}&thumbfov=76"
        img_d = fetch(u)
        if len(img_d) > 8000:
            open(os.path.join(OUT_DIR, fn), "wb").write(img_d)
            print(f"Saved {fn} (pano={pid}, yaw={yaw:.1f}, dist={dist:.1f}m, {len(img_d):,}B)")
    except Exception as e:
        print(f"WARN {fn}: {e}")

# 6. Write SHA-256 source index
idx = {}
for fn in sorted(os.listdir(OUT_DIR)):
    p = os.path.join(OUT_DIR, fn)
    if os.path.isfile(p) and fn != "source_index.json":
        idx[fn] = {"bytes": os.path.getsize(p), "sha256": sha256_file(p)}
json.dump({"building": "bechtel_innovation_design_center_bidc", "centroid_wgs84": [CLAT, CLON], "sources": idx},
          open(os.path.join(OUT_DIR, "source_index.json"), "w"), indent=2)
print(f"TOTAL ARCHIVED SOURCES: {len(idx)}")
