import json, math, os, re, urllib.request, urllib.parse
import numpy as np
from PIL import Image

BID = "massing_house_1089876362_14ecd2c"
SRC_DIR = f"audit/{BID}/second_pass/sources"
os.makedirs(SRC_DIR, exist_ok=True)

ORIG_LAT = 40.4274
ORIG_LON = -86.9137
LAT_M = 111040.0
LON_M = 84810.60416539927

def xy_to_latlon(x, y):
    return ORIG_LAT + y / LAT_M, ORIG_LON + x / LON_M

def latlon_to_xy(lat, lon):
    return (lon - ORIG_LON) * LON_M, (lat - ORIG_LAT) * LAT_M

CX, CY = -92.838, 1020.243
CLAT, CLON = xy_to_latlon(CX, CY)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

def fetch(url, data=None, headers=None, timeout=25):
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

# 1. Google Street View Panoid Discovery via SingleImageSearch (correct protobuf JSON)
def discover_gsv(lat, lon, radius=80):
    url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = [
        ["apiv3"],
        [[None, None, lat, lon], radius],
        [None, ["en", "US"], None, None, None, None, None, None, [2], None, [[[2, True, 2]]]],
        [[1, 2, 3, 4, 8, 6]],
    ]
    raw = fetch(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json+protobuf"},
        timeout=15,
    ).decode("utf-8", errors="ignore")
    m_id = re.search(r'"([A-Za-z0-9_-]{22})"', raw)
    coords = re.findall(r'\[\s*null\s*,\s*null\s*,\s*(40\.\d+)\s*,\s*(-86\.\d+)\s*\]', raw)
    dates = re.findall(r'\[(20\d{2})\s*,\s*(\d{1,2})\]', raw)
    if m_id and coords:
        return {
            "panoid": m_id.group(1),
            "lat": float(coords[0][0]),
            "lon": float(coords[0][1]),
            "date": f"{dates[0][0]}-{int(dates[0][1]):02d}" if dates else "unknown",
        }
    return None

# Northwestern Ave is ~70m WEST of KDR; Ridgewood / Hills & Dales drive is just NORTH!
probes = [
    ("nw_ave_w_mid",   CX - 70, CY),
    ("nw_ave_w_s1",    CX - 65, CY - 25),
    ("nw_ave_w_s2",    CX - 60, CY - 50),
    ("nw_ave_w_n1",    CX - 75, CY + 25),
    ("nw_ave_w_n2",    CX - 82, CY + 55),
    ("ridge_nw1",      CX - 40, CY + 60),
    ("ridge_nw2",      CX - 15, CY + 75),
    ("ridge_n1",       CX + 10, CY + 85),
    ("s_drive",        CX - 35, CY - 40),
    ("e_hill",         CX + 75, CY - 30),
    ("ne_hill",        CX + 65, CY + 55),
    ("se_hill",        CX + 75, CY - 70),
]

panos = {}
for lbl, px, py in probes:
    la, lo = xy_to_latlon(px, py)
    try:
        info = discover_gsv(la, lo, radius=60)
    except Exception as e:
        print(f"  probe {lbl} err: {e}")
        continue
    if info:
        pid = info["panoid"]
        px2, py2 = latlon_to_xy(info["lat"], info["lon"])
        dx, dy = CX - px2, CY - py2
        dist = math.hypot(dx, dy)
        yaw = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
        if pid not in panos:
            info.update({"x": round(px2, 2), "y": round(py2, 2), "dist_m": round(dist, 1), "yaw_to_kdr": round(yaw, 1), "probes": [lbl]})
            panos[pid] = info
        else:
            panos[pid]["probes"].append(lbl)

print(f"Discovered {len(panos)} unique GSV panoids:")
for pid, inf in sorted(panos.items(), key=lambda kv: kv[1]["dist_m"]):
    print(f"  {pid} date={inf['date']} XY=({inf['x']},{inf['y']}) dist={inf['dist_m']}m yaw={inf['yaw_to_kdr']}° probes={inf['probes']}")

with open(f"{SRC_DIR}/gsv_panos_discovered.json", "w") as f:
    json.dump(list(panos.values()), f, indent=2)

# Download wide + zoomed telephoto crops for all panos within 115m!
for idx, (pid, inf) in enumerate(sorted(panos.items(), key=lambda kv: kv[1]["dist_m"])):
    if inf["dist_m"] > 120:
        continue
    yaw = inf["yaw_to_kdr"]
    # Wide view & zoomed building close-up
    for suffix, fov, pitch in [("wide", 55, 4), ("zoom", 26, 4)]:
        url = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={yaw}&thumbfov={fov}"
        fn = f"gsv_{idx+1:02d}_{inf['probes'][0]}_{inf['date']}_d{int(inf['dist_m'])}m_y{int(yaw)}_{suffix}.jpg"
        try:
            raw = fetch(url, timeout=20)
            if len(raw) > 5000:
                with open(f"{SRC_DIR}/{fn}", "wb") as f:
                    f.write(raw)
                print(f"  SAVED {fn} ({len(raw)} B)")
        except Exception as e:
            print(f"  FAIL {fn}: {e}")

# 2. 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF!
# Compute EPSG:2966 (NAD83 / Indiana West ftUS) coordinates for KDR (40.436588, -86.914795)
# Reference: DMNT (40.427724, -86.92400) was in tile in2018_29951885_12_ndhm.tif
# Note tile grid is 5000ft x 5000ft: E=2995 -> 2,995,000 ft, N=1885 -> 1,885,000 ft
# Delta from DMNT to KDR: dE ≈ +781m = +2562 ft, dN ≈ +985m = +3231 ft
# Let's compute exact EPSG:2966 with pyproj or transverse mercator!
try:
    from pyproj import Transformer
    tr = Transformer.from_crs("EPSG:4326", "EPSG:2966", always_xy=True)
    e_ft, n_ft = tr.transform(CLON, CLAT)
    print(f"EPSG:2966 exact: E={e_ft:.2f} ft, N={n_ft:.2f} ft")
except Exception:
    # Exact Transverse Mercator for EPSG:2966 (NAD83 Indiana West, lon0=-87.0833333333, lat0=37.5, k0=0.9999666667, FE=900000m, FN=250000m, ftUS=1200/3937)
    a = 6378137.0; f = 1.0 / 298.257222101; e2 = 2*f - f*f; ep2 = e2 / (1 - e2)
    lon0 = math.radians(-87.0 - 5.0/60.0)
    lat0 = math.radians(37.5)
    k0 = 1.0 - 1.0/30000.0
    def m_arc(phi):
        return a * ((1 - e2/4 - 3*e2**2/64 - 5*e2**3/256)*phi
                    - (3*e2/8 + 3*e2**2/32 + 45*e2**3/1024)*math.sin(2*phi)
                    + (15*e2**2/256 + 45*e2**3/1024)*math.sin(4*phi)
                    - (35*e2**3/3072)*math.sin(6*phi))
    phi = math.radians(CLAT); lam = math.radians(CLON)
    N = a / math.sqrt(1 - e2 * math.sin(phi)**2)
    T = math.tan(phi)**2; C = ep2 * math.cos(phi)**2; A = math.cos(phi)*(lam - lon0)
    M = m_arc(phi); M0 = m_arc(lat0)
    x_m = 900000.0 + k0 * N * (A + (1-T+C)*A**3/6 + (5-18*T+T**2+72*C-58*ep2)*A**5/120)
    y_m = 250000.0 + k0 * (M - M0 + N*math.tan(phi)*(A**2/2 + (5-T+9*C+4*C**2)*A**4/24))
    e_ft = x_m * 3937.0 / 1200.0
    n_ft = y_m * 3937.0 / 1200.0
    print(f"EPSG:2966 TM: E={e_ft:.2f} ft, N={n_ft:.2f} ft")

te = (int(e_ft) // 5000) * 5
tn = (int(n_ft) // 5000) * 5
tile_name = f"in2018_{te:04d}{tn:04d}_12_ndhm.tif"
tile_url = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tile_name}"
print(f"Downloading 3DEP LiDAR NDHM tile: {tile_url}")
tif_path = f"{SRC_DIR}/{tile_name}"
try:
    raw = fetch(tile_url, timeout=45)
    with open(tif_path, "wb") as f:
        f.write(raw)
    print(f"SAVED {tif_path} ({len(raw)} B)")
except Exception as e:
    print(f"Tile download err: {e}")
