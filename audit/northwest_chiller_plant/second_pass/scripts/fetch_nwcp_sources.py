"""Fetch all primary ground-truth visual, GIS, aerial, 6-inch ortho, 3DEP LiDAR NDHM & Google Street View sources for NWCP (1254 3rd Street, FID 74)."""
import os, sys, json, math, hashlib, shutil, struct, urllib.request, urllib.parse
from PIL import Image, ImageDraw, ImageFont

ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
SRC_DIR = f"{ROOT}/audit/northwest_chiller_plant/second_pass/sources"
os.makedirs(SRC_DIR, exist_ok=True)

# Authoritative Purdue GIS FID 74 polygon (lon, lat) from audit/build_batch_a2/northwest_chiller_plant_gis_feature.json
GIS_SRC = f"{ROOT}/audit/build_batch_a2/northwest_chiller_plant_gis_feature.json"
shutil.copy2(GIS_SRC, f"{SRC_DIR}/gis_feature_74.json")
gis = json.load(open(GIS_SRC))
RING_LL = gis["geometry"]["rings"][0][:-1]  # 6 unique vertices

# Exact local coords from existing northwest_chiller_plant_official_GIS_shell
LOCAL_RING = [
    (20.4937, -18.5665),  # V0: SE
    (-17.0048, -18.4994), # V1: SW
    (-16.9335, 21.4540),  # V2: NW
    (10.7130, 21.4046),   # V3: N-East
    (10.6823, 4.2351),    # V4: Inner notch
    (20.4309, 4.2177),    # V5: East step
]

LAT_C = sum(p[1] for p in RING_LL) / len(RING_LL)
LON_C = sum(p[0] for p in RING_LL) / len(RING_LL)
print(f"NWCP Centroid: lat={LAT_C:.7f}, lon={LON_C:.7f}")

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"}

def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def ll_to_wm(lon, lat):
    x = lon * 20037508.34 / 180.0
    y = math.log(math.tan((90.0 + lat) * math.pi / 360.0)) / (math.pi / 180.0) * 20037508.34 / 180.0
    return x, y

def wm_to_tile(x, y, z):
    n = 2 ** z
    tx = (x + 20037508.34) / (2 * 20037508.34) * n
    ty = (20037508.34 - y) / (2 * 20037508.34) * n
    return tx, ty

def fetch_esri_mosaic(z, half_tiles, out_clean, out_overlay=None):
    cx, cy = ll_to_wm(LON_C, LAT_C)
    txc, tyc = wm_to_tile(cx, cy, z)
    tx0, ty0 = int(txc) - half_tiles, int(tyc) - half_tiles
    nt = 2 * half_tiles + 1
    img = Image.new("RGB", (nt * 256, nt * 256))
    for dx in range(nt):
        for dy in range(nt):
            u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty0+dy}/{tx0+dx}"
            data = fetch(u)
            from io import BytesIO
            tile = Image.open(BytesIO(data)).convert("RGB")
            img.paste(tile, (dx * 256, dy * 256))
    img.save(out_clean)
    if out_overlay:
        ov = img.copy()
        draw = ImageDraw.Draw(ov)
        pts = []
        for lon, lat in RING_LL:
            wx, wy = ll_to_wm(lon, lat)
            tx, ty = wm_to_tile(wx, wy, z)
            pts.append(((tx - tx0) * 256, (ty - ty0) * 256))
        draw.polygon(pts, outline=(255, 220, 0), width=3)
        for i, (px, py) in enumerate(pts):
            draw.ellipse((px - 5, py - 5, px + 5, py + 5), fill=(255, 50, 50), outline=(255, 255, 255))
            draw.text((px + 8, py - 8), f"V{i} ({LOCAL_RING[i][0]:.1f},{LOCAL_RING[i][1]:.1f})", fill=(255, 255, 0))
        ov.save(out_overlay)
    print(f"Saved Esri z{z}: {out_clean}")

# 1. Esri World Imagery z19 & z20
fetch_esri_mosaic(19, 1, f"{SRC_DIR}/esri_z19_clean.png", f"{SRC_DIR}/esri_z19_gis_overlay.png")
fetch_esri_mosaic(20, 1, f"{SRC_DIR}/esri_z20_clean.png", f"{SRC_DIR}/esri_z20_gis_overlay.png")

# 2. Indiana IGIO 2023 6-inch ortho via ArcGIS ImageServer exportImage
try:
    cx, cy = ll_to_wm(LON_C, LAT_C)
    pad = 58.0
    bbox = f"{cx-pad},{cy-pad},{cx+pad},{cy+pad}"
    u_ortho = (
        "https://imagery.geospatial.in.gov/arcgis/rest/services/Indiana_Imagery/BestAvailable_2022_2024/ImageServer/exportImage"
        f"?bbox={bbox}&bboxSR=3857&imageSR=3857&size=1200,1200&format=jpg&f=image"
    )
    d = fetch(u_ortho, timeout=25)
    if d[:2] == b"\xff\xd8" or d[:4] == b"\x89PNG":
        open(f"{SRC_DIR}/indiana_ortho_6in.jpg", "wb").write(d)
        print("Saved Indiana 6-inch ortho:", len(d), "bytes")
except Exception as e:
    print("Indiana ortho attempt 1 failed:", e)
    try:
        u_ortho2 = (
            "https://gisdata.in.gov/server/rest/services/Hosted/Indiana_Best_Available_Imagery/ImageServer/exportImage"
            f"?bbox={bbox}&bboxSR=3857&imageSR=3857&size=1200,1200&format=jpg&f=image"
        )
        d = fetch(u_ortho2, timeout=25)
        if len(d) > 5000:
            open(f"{SRC_DIR}/indiana_ortho_6in.jpg", "wb").write(d)
            print("Saved Indiana ortho alt:", len(d), "bytes")
    except Exception as e2:
        print("Indiana ortho alt failed:", e2)

# 3. Google Street View search around all sides of NWCP (1254 3rd Street)
# Sample points around South (3rd St), West (McCormick Rd), East (service drive/Russell), North (Stadium Ave / lot)
probes = [
    ("south_3rd_se",   40.42885, -86.92500),
    ("south_3rd_mid",  40.42885, -86.92542),
    ("south_3rd_sw",   40.42885, -86.92595),
    ("west_mccormick_s", 40.42900, -86.92615),
    ("west_mccormick_m", 40.42925, -86.92615),
    ("west_mccormick_n", 40.42965, -86.92615),
    ("east_drive_s",   40.42905, -86.92480),
    ("east_drive_n",   40.42945, -86.92480),
    ("north_stadium",  40.42985, -86.92540),
    ("north_ne",       40.42985, -86.92485),
    ("north_nw",       40.42985, -86.92600),
]

import re
found_panos = {}
for name, plat, plon in probes:
    u = f"https://maps.googleapis.com/maps/api/js/GeoPhotoService.SingleImageSearch?pb=!1m5!1sapiv3!5sUS!11m2!1m1!1b0!2m4!1m2!3d{plat}!4d{plon}!2d120!3m10!2m2!1sen!2sUS!9m1!1e2!11m4!1m3!1e2!2b1!3e2!4m10!1e1!1e2!1e3!1e4!1e8!1e6!5m1!1e2!6m1!1e2&callback=cb"
    try:
        txt = fetch(u, timeout=15).decode("utf-8", "ignore")
        # Extract pano id and actual lat/lon
        m_id = re.search(r'\["([A-Za-z0-9_\-]{20,64})"\]', txt)
        m_ll = re.findall(r'\[null,null,(40\.42[0-9]+),(-86\.92[0-9]+)\]', txt)
        if m_id and m_ll:
            pid = m_id.group(1)
            alat, alon = float(m_ll[0][0]), float(m_ll[0][1])
            dist = math.hypot((alat - LAT_C) * 111111, (alon - LON_C) * 84700)
            if pid not in found_panos and dist < 160:
                found_panos[pid] = (name, alat, alon, dist)
                print(f"PANO {name:18s}: {pid} @ ({alat:.6f}, {alon:.6f}) dist={dist:.1f}m")
    except Exception as e:
        print(f"Probe {name} err:", e)

# Download crisp 1024x768 Street View thumbnails pointing directly at NWCP center (and slight offsets)
sv_idx = 0
for pid, (name, alat, alon, dist) in sorted(found_panos.items(), key=lambda kv: kv[1][3]):
    # Bearing from pano (alat, alon) to building center (LAT_C, LON_C)
    dy = (LAT_C - alat) * 111111.0
    dx = (LON_C - alon) * 84700.0
    yaw = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
    sv_idx += 1
    out_p = f"{SRC_DIR}/sv_{sv_idx:02d}_{name}.jpg"
    u = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1024&h=640&pitch=94&panoid={pid}&yaw={yaw:.1f}"
    try:
        d = fetch(u, timeout=20)
        if len(d) > 8000:
            open(out_p, "wb").write(d)
            print(f"Saved {os.path.basename(out_p)} (yaw={yaw:.1f}°, dist={dist:.1f}m, {len(d)} B)")
    except Exception as e:
        print(f"SV download err {pid}:", e)

# 4. Compute NAD83 / Indiana West (EPSG:2966) US survey ft coordinates for 2018 3DEP LiDAR NDHM tile lookup
# Transverse Mercator params for EPSG:2966 (NAD83 Indiana West, US ft)
def ll_to_inwest_ft(lon_deg, lat_deg):
    a = 6378137.0
    f = 1.0 / 298.257222101
    e2 = 2 * f - f * f
    ep2 = e2 / (1.0 - e2)
    k0 = 0.999966667
    lon0 = math.radians(-87.08333333333333)
    lat0 = math.radians(37.5)
    FE = 900000.0
    FN = 250000.0
    lat = math.radians(lat_deg)
    lon = math.radians(lon_deg)
    def mer(phi):
        return a * ((1 - e2/4 - 3*e2**2/64 - 5*e2**3/256)*phi
                    - (3*e2/8 + 3*e2**2/32 + 45*e2**3/1024)*math.sin(2*phi)
                    + (15*e2**2/256 + 45*e2**3/1024)*math.sin(4*phi)
                    - (35*e2**3/3072)*math.sin(6*phi))
    N = a / math.sqrt(1 - e2 * math.sin(lat)**2)
    T = math.tan(lat)**2
    C = ep2 * math.cos(lat)**2
    A = (lon - lon0) * math.cos(lat)
    M = mer(lat)
    M0 = mer(lat0)
    E_m = FE + k0 * N * (A + (1 - T + C)*A**3/6 + (5 - 18*T + T**2 + 72*C - 58*ep2)*A**5/120)
    N_m = FN + k0 * (M - M0 + N * math.tan(lat) * (A**2/2 + (5 - T + 9*C + 4*C**2)*A**4/24 + (61 - 58*T + T**2 + 600*C - 330*ep2)*A**6/720))
    ft = 3937.0 / 1200.0
    return E_m * ft, N_m * ft

e_ft, n_ft = ll_to_inwest_ft(LON_C, LAT_C)
tile_e = int(e_ft // 5000) * 5000
tile_n = int(n_ft // 5000) * 5000
tile_code = f"in2018_{tile_e//1000:04d}{tile_n//1000:04d}_12_ndhm.tif"
print(f"IN West ft: E={e_ft:.1f}, N={n_ft:.1f} -> tile={tile_code}")

# Try downloading 2018 Indiana NDHM tile from statewide S3 bucket
s3_url = f"https://lidar.s3.amazonaws.com/2018_Indiana_NDHM/tiffs/{tile_code}"
tif_path = f"/tmp/{tile_code}"
# Also check exact Indiana LiDAR S3 URL pattern used for Tippecanoe County (in2018_29951885_12_ndhm.tif)
for u_tif in [
    f"https://indiana-lidar-2018.s3.amazonaws.com/NDHM/{tile_code}",
    f"https://gis.in.gov/data/lidar/2018/tippecanoe/ndhm/{tile_code}",
    f"https://lidar.digital.in.gov/2018/tippecanoe/ndhm/{tile_code}",
]:
    try:
        d = fetch(u_tif, timeout=12)
        if len(d) > 10000:
            open(tif_path, "wb").write(d)
            print("Downloaded NDHM:", u_tif, len(d))
            break
    except Exception:
        pass
print("FETCH DONE")
