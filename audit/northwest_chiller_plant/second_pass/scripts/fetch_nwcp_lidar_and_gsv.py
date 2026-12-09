"""Download 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF & Google Street View photos for NWCP (1254 3rd Street, FID 74)."""
import os, json, math, hashlib, struct, urllib.request
from PIL import Image, ImageDraw
import numpy as np

ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
SRC_DIR = f"{ROOT}/audit/northwest_chiller_plant/second_pass/sources"
os.makedirs(SRC_DIR, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"}

gis = json.load(open(f"{SRC_DIR}/gis_feature_74.json"))
RING_LL = gis["geometry"]["rings"][0][:-1]
LAT_C = sum(p[1] for p in RING_LL) / len(RING_LL)
LON_C = sum(p[0] for p in RING_LL) / len(RING_LL)

# 1. Google Street View via MapsJsInternalService/SingleImageSearch RPC (exact working endpoint)
def search_gsv(lat, lon, rad=120):
    url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = json.dumps([
        ["apiv3"],
        [[None, None, lat, lon], rad],
        [None, ["en", "US"], None, None, None, None, None, None, [2], None, [[[2, True, 2]]]],
        [[1, 2, 3, 4, 8, 6]],
    ]).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={
        "Content-Type": "application/json+protobuf",
        "User-Agent": UA["User-Agent"],
    })
    raw = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "ignore")
    data = json.loads(raw)
    try:
        node = data[1]
        pid = node[1][1]
        plat = node[5][0][1][0][2]
        plon = node[5][0][1][0][3]
        date = None
        if len(node) > 6 and node[6]:
            date = "-".join(str(x) for x in node[6][:2])
        return pid, plat, plon, date
    except Exception:
        return None

probes = [
    ("south_3rd_mid",      40.42882, -86.92540, 120),
    ("south_3rd_se",       40.42882, -86.92495, 120),
    ("south_3rd_sw",       40.42882, -86.92588, 120),
    ("south_3rd_far_se",   40.42882, -86.92455, 120),
    ("west_mccormick_sw",  40.42895, -86.92615, 120),
    ("west_mccormick_mid", 40.42925, -86.92615, 120),
    ("west_mccormick_nw",  40.42965, -86.92615, 120),
    ("east_drive_s",       40.42900, -86.92465, 120),
    ("east_drive_n",       40.42950, -86.92465, 120),
    ("north_stadium_nw",   40.42990, -86.92585, 150),
    ("north_stadium_ne",   40.42990, -86.92485, 150),
]

panos = {}
for label, lat, lon, rad in probes:
    try:
        res = search_gsv(lat, lon, rad)
        if res:
            pid, plat, plon, dt = res
            dist = math.hypot((plat - LAT_C) * 111111.0, (plon - LON_C) * 84700.0)
            if pid not in panos and dist < 240:
                panos[pid] = {"label": label, "lat": plat, "lon": plon, "date": dt, "dist_m": round(dist, 1)}
                print(f"GSV {label:18s}: pid={pid} date={dt} dist={dist:.1f}m @ ({plat:.6f},{plon:.6f})")
    except Exception as e:
        print(f"GSV err {label}: {e}")

json.dump(panos, open(f"{SRC_DIR}/gsv_panos_discovered.json", "w"), indent=2)

# Download crisp 1200x800 GSV photos aiming directly at NWCP center
sv_records = []
for idx, (pid, info) in enumerate(sorted(panos.items(), key=lambda kv: kv[1]["dist_m"]), 1):
    dy = (LAT_C - info["lat"]) * 111111.0
    dx = (LON_C - info["lon"]) * 84700.0
    yaw = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
    pitch = 8 if info["dist_m"] < 55 else 5
    fov = 65 if info["dist_m"] < 55 else 52
    u = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={yaw:.1f}&thumbfov={fov}"
    fn = f"sv_{idx:02d}_{info['label']}.jpg"
    try:
        d = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20).read()
        if len(d) > 10000:
            open(f"{SRC_DIR}/{fn}", "wb").write(d)
            sv_records.append((fn, u, info, yaw, pitch, fov))
            print(f"  Saved {fn}: {len(d)} B (yaw={yaw:.1f}°, pitch={pitch}°, fov={fov})")
    except Exception as e:
        print(f"  DL err {fn}: {e}")

# 2. Download 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF (in2018_29951885_12_ndhm.tif)
tif_url = "https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/in2018_29951885_12_ndhm.tif"
tif_path = "/tmp/in2018_29951885_12_ndhm.tif"
if not os.path.exists(tif_path) or os.path.getsize(tif_path) < 100000:
    print("Downloading 2018 NDHM GeoTIFF...")
    d = urllib.request.urlopen(urllib.request.Request(tif_url, headers=UA), timeout=60).read()
    open(tif_path, "wb").write(d)
    print("Downloaded NDHM:", len(d), "bytes")

# Read GeoTIFF using PIL (or rasterio/tifffile if available, else PIL float32 TIFF!)
im_tif = Image.open(tif_path)
arr = np.array(im_tif, dtype=np.float32)
# Extract GeoTIFF ModelPixelScaleTag (33550) & ModelTiepointTag (33922)
tags = im_tif.tag_v2
scale = tags.get(33550)
tie = tags.get(33922)
px_x, px_y = scale[0], scale[1]
x0_ft, y0_ft = tie[3], tie[4]
print(f"NDHM shape={arr.shape} origin=({x0_ft},{y0_ft}) px=({px_x},{px_y})")

def ll_to_inwest_ft(lon_deg, lat_deg):
    a = 6378137.0
    f = 1.0 / 298.257222101
    e2 = 2 * f - f * f
    ep2 = e2 / (1.0 - e2)
    k0 = 0.999966667
    lon0 = math.radians(-87.08333333333333)
    lat0 = math.radians(37.5)
    FE, FN = 900000.0, 250000.0
    lat, lon = math.radians(lat_deg), math.radians(lon_deg)
    def mer(phi):
        return a * ((1 - e2/4 - 3*e2**2/64 - 5*e2**3/256)*phi
                    - (3*e2/8 + 3*e2**2/32 + 45*e2**3/1024)*math.sin(2*phi)
                    + (15*e2**2/256 + 45*e2**3/1024)*math.sin(4*phi)
                    - (35*e2**3/3072)*math.sin(6*phi))
    N = a / math.sqrt(1 - e2 * math.sin(lat)**2)
    T = math.tan(lat)**2
    C = ep2 * math.cos(lat)**2
    A = (lon - lon0) * math.cos(lat)
    M, M0 = mer(lat), mer(lat0)
    E_m = FE + k0 * N * (A + (1 - T + C)*A**3/6 + (5 - 18*T + T**2 + 72*C - 58*ep2)*A**5/120)
    N_m = FN + k0 * (M - M0 + N * math.tan(lat) * (A**2/2 + (5 - T + 9*C + 4*C**2)*A**4/24 + (61 - 58*T + T**2 + 600*C - 330*ep2)*A**6/720))
    ft = 3937.0 / 1200.0
    return E_m * ft, N_m * ft

# Convert local (lx, ly) around NWCP origin to (E_ft, N_ft) using exact GIS polygon affine fit
LOCAL_RING = [
    (20.4937, -18.5665),
    (-17.0048, -18.4994),
    (-16.9335, 21.4540),
    (10.7130, 21.4046),
    (10.6823, 4.2351),
    (20.4309, 4.2177),
]
ring_ft = [ll_to_inwest_ft(lon, lat) for lon, lat in RING_LL]
# Least-squares affine: [lx, ly, 1] -> [E_ft, N_ft]
A_mat = np.array([[x, y, 1.0] for x, y in LOCAL_RING])
B_mat = np.array(ring_ft)
coef, *_ = np.linalg.lstsq(A_mat, B_mat, rcond=None)
resid = np.max(np.abs(A_mat @ coef - B_mat))
print(f"Affine local->EPSG2966 max residual: {resid:.4f} ft ({resid*0.3048:.4f} m)")

def local_to_rc(lx, ly):
    e, n = np.array([lx, ly, 1.0]) @ coef
    c = (e - x0_ft) / px_x
    r = (y0_ft - n) / px_y
    return r, c

def sample_zone(x0, x1, y0, y1, step=1.5):
    vals = []
    xs = np.arange(x0, x1 + 0.01, step)
    ys = np.arange(y0, y1 + 0.01, step)
    for lx in xs:
        for ly in ys:
            r, c = local_to_rc(lx, ly)
            ri, ci = int(round(r)), int(round(c))
            if 0 <= ri < arr.shape[0] and 0 <= ci < arr.shape[1]:
                v = float(arr[ri, ci])
                if -5 < v < 300:
                    vals.append(v * 0.3048)  # ft -> m
    vals = sorted(vals)
    if not vals: return {}
    return {
        "n": len(vals),
        "min_m": round(vals[0], 2),
        "p10_m": round(float(np.percentile(vals, 10)), 2),
        "med_m": round(float(np.median(vals)), 2),
        "p90_m": round(float(np.percentile(vals, 90)), 2),
        "max_m": round(vals[-1], 2),
    }

zones = {
    "SouthHall_SouthEdge_Y-17_-12": sample_zone(-15, 18, -17, -12),
    "SouthHall_Mid_Y-10_-2":        sample_zone(-15, 18, -10, -2),
    "SouthHall_NorthEdge_Y-1_3":    sample_zone(-15, 18, -1, 3),
    "NorthWing_South_Y6_12":        sample_zone(-15, 9, 6, 12),
    "NorthWing_North_Y14_20":       sample_zone(-15, 9, 14, 20),
    "NE_Notch_OutdoorPad_Y6_19":    sample_zone(12, 19, 6, 19),
    "NorthSubstation_Yard_Y24_36":  sample_zone(-14, 8, 24, 36),
    "East_CoolingTower_South":      sample_zone(30, 56, -16, -2),
    "South_Lawn_Y-25_-20":          sample_zone(-14, 16, -25, -20),
}
out_ndhm = {"crs": "EPSG:2966", "tile": "in2018_29951885_12_ndhm.tif", "url": tif_url, "zones": zones}
json.dump(out_ndhm, open(f"{SRC_DIR}/ndhm_heights_nwcp_2018.json", "w"), indent=2)
print("NDHM ZONES:")
for k, v in zones.items():
    print(f"  {k:30s}: {v}")

# Render crisp 400x400 NDHM heatmap with GIS polygon & height contours
W, H = 420, 420
hm = Image.new("RGB", (W, H))
draw = ImageDraw.Draw(hm)
# Map local X=[-28, 36], Y=[-26, 38] (64m x 64m)
for py in range(H):
    ly = 38.0 - (py / (H - 1)) * 64.0
    for px in range(W):
        lx = -28.0 + (px / (W - 1)) * 64.0
        r, c = local_to_rc(lx, ly)
        ri, ci = int(round(r)), int(round(c))
        v = float(arr[ri, ci]) * 0.3048 if (0 <= ri < arr.shape[0] and 0 <= ci < arr.shape[1]) else 0.0
        t = max(0.0, min(1.0, v / 16.0))
        if t < 0.25:
            col = (int(20 + 60*t*4), int(30 + 140*t*4), int(90 + 140*t*4))
        elif t < 0.5:
            u = (t - 0.25) * 4
            col = (int(80 + 100*u), int(170 + 70*u), int(230 - 150*u))
        elif t < 0.75:
            u = (t - 0.5) * 4
            col = (int(180 + 75*u), int(240 - 80*u), int(80 - 60*u))
        else:
            u = (t - 0.75) * 4
            col = (255, int(160 - 130*u), int(20 + 180*u))
        hm.putpixel((px, py), col)

poly_px = [((x + 28.0) / 64.0 * (W - 1), (38.0 - y) / 64.0 * (H - 1)) for x, y in LOCAL_RING]
draw.polygon(poly_px, outline=(255, 255, 255), width=2)
hm.save(f"{SRC_DIR}/ndhm_nwcp_heatmap.png")
print("Saved ndhm_nwcp_heatmap.png")
