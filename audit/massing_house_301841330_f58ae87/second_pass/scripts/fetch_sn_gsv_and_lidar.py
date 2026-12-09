import json, math, os, re, shutil, urllib.request
import numpy as np
from PIL import Image

BID = "massing_house_301841330_f58ae87"
SRC_DIR = f"audit/{BID}/second_pass/sources"
os.makedirs(SRC_DIR, exist_ok=True)

# Copy all verified real Beta Zeta newsletter interior/exterior photos & county assessor record into owned sources/
for fn in (
    "beta_zeta_spring_2022_page_0_900.jpg",
    "beta_zeta_spring_2022_page_2_900.jpg",
    "tippecanoe_assessor_parcel_79-06-13-478-002.000-029.json",
):
    src = os.path.join("audit", "sigma_nu", "sources", fn)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(SRC_DIR, fn))

ORIG_LAT = 40.4274
ORIG_LON = -86.9137
LAT_M = 111040.0
LON_M = 84810.60416539927

def xy_to_latlon(x, y):
    return ORIG_LAT + y / LAT_M, ORIG_LON + x / LON_M

def latlon_to_xy(lat, lon):
    return (lon - ORIG_LON) * LON_M, (lat - ORIG_LAT) * LAT_M

frame = json.load(open(f"{SRC_DIR}/sn_fid758_frame.json"))
CX, CY = frame["cx"], frame["cy"]
CLAT, CLON = frame["clat"], frame["clon"]
UX, UY, VX, VY = frame["ux"], frame["uy"], frame["vx"], frame["vy"]
RING_XY = frame["ring_xy"]
RING_UV = frame["ring_uv"]
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

def fetch(url, data=None, headers=None, timeout=30):
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

# 1. Google Street View Panoid Discovery via exact working protobuf JSON RPC!
def discover_gsv(lat, lon, radius=65):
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

# Tower Drive curves right along the NORTH side (~25-45m north) and West/East of 1301 Tower Dr!
probes = [
    ("tower_n_center", CX - 5,  CY + 32),
    ("tower_nw_1",     CX - 25, CY + 25),
    ("tower_nw_2",     CX - 48, CY + 22),
    ("tower_ne_1",     CX + 22, CY + 42),
    ("tower_ne_2",     CX + 45, CY + 52),
    ("tower_w_lot",    CX - 42, CY - 5),
    ("tower_sw_lot",   CX - 45, CY - 35),
    ("tower_e_hill",   CX + 58, CY + 25),
]
panos = {}
for lbl, px, py in probes:
    la, lo = xy_to_latlon(px, py)
    try:
        info = discover_gsv(la, lo, radius=55)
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
            info.update({"x": round(px2, 2), "y": round(py2, 2), "dist_m": round(dist, 1), "yaw": round(yaw, 1), "probes": [lbl]})
            panos[pid] = info
        else:
            panos[pid]["probes"].append(lbl)

print(f"Discovered {len(panos)} unique GSV panoids along Tower Dr:")
for pid, inf in sorted(panos.items(), key=lambda kv: kv[1]["dist_m"]):
    print(f"  {pid} date={inf['date']} dist={inf['dist_m']}m yaw={inf['yaw']}° probes={inf['probes']}")

with open(f"{SRC_DIR}/gsv_panos_discovered.json", "w") as f:
    json.dump(list(panos.values()), f, indent=2)

# Fetch crisp upward-pitched (negative pitch = tilt UP!) full-color GSV hero shots!
saved_gsv = []
for idx, (pid, inf) in enumerate(sorted(panos.items(), key=lambda kv: kv[1]["dist_m"])[:7]):
    yaw = inf["yaw"]
    # Wide view & zoomed building facade close-up
    fov_w = 72 if inf["dist_m"] < 42 else 54
    for suffix, fov, pitch in [("wide", fov_w, -6), ("zoom", 36, -8)]:
        url = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={yaw}&thumbfov={fov}"
        fn = f"gsv_{idx+1:02d}_{inf['probes'][0]}_{inf['date']}_{suffix}.jpg"
        try:
            raw = fetch(url, timeout=20)
            if len(raw) > 5000:
                with open(f"{SRC_DIR}/{fn}", "wb") as f:
                    f.write(raw)
                saved_gsv.append(fn)
                print(f"  SAVED {fn} ({len(raw)} B)")
        except Exception as e:
            print(f"  FAIL {fn}: {e}")

# 2. Download 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF directly from Indiana S3 bucket & sample exact roof heights!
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
tif_path = f"{SRC_DIR}/{tile_name}"
print(f"SPW ftUS: E={e_ft:.2f}, N={n_ft:.2f} -> tile {tile_name}")
if not os.path.exists(tif_path):
    raw = fetch(tile_url, timeout=45)
    with open(tif_path, "wb") as f:
        f.write(raw)
    print(f"SAVED {tif_path} ({len(raw)} B)")

# Parse GeoTIFF height values strictly inside FID 758 footprint & per wing!
im = Image.open(tif_path)
arr = np.array(im, dtype=np.float32)
# Tile covers [te*1000, te*1000+5000] x [tn*1000, tn*1000+5000] at 5ft/px (1000x1000)
H, W = arr.shape
e0 = te * 1000.0; n1 = tn * 1000.0 + 5000.0
px_ft = 5000.0 / W

def point_in_poly(px, py, poly):
    inside = False; j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside

def sample_zone(u0, u1, v0, v1, name):
    vals = []
    for iu in range(25):
        for iv in range(25):
            u = u0 + (u1 - u0) * iu / 24.0
            v = v0 + (v1 - v0) * iv / 24.0
            if not point_in_poly(u, v, RING_UV):
                continue
            wx = CX + u * UX + v * VX; wy = CY + u * UY + v * VY
            la, lo = xy_to_latlon(wx, wy)
            ef, nf = ll_to_spw_ft(la, lo)
            col = int((ef - e0) / px_ft); row = int((n1 - nf) / px_ft)
            if 0 <= row < H and 0 <= col < W:
                h_ft = float(arr[row, col])
                if 0.0 < h_ft < 120.0:
                    vals.append(h_ft * 0.3048)
    vals.sort()
    if not vals:
        return {"zone": name, "n": 0}
    return {
        "zone": name, "n": len(vals),
        "p25_m": round(vals[len(vals)//4], 2),
        "median_m": round(vals[len(vals)//2], 2),
        "p75_m": round(vals[3*len(vals)//4], 2),
        "p90_m": round(vals[int(len(vals)*0.9)], 2),
        "max_m": round(vals[-1], 2),
    }

zones = [
    sample_zone(-16.5, 14.5, -8.5, 13.6, "ALL_FOOTPRINT"),
    sample_zone(-16.4, -6.5, -8.2, 6.7,  "WEST_WING"),
    sample_zone( -6.5,  4.3, -3.7, 6.7,  "CENTER_MAIN"),
    sample_zone(  4.3, 14.3, -8.3, 13.5, "EAST_CROSS_WING"),
    sample_zone(  4.3, 14.3,  6.7, 13.5, "EAST_NORTH_PROJ"),
    sample_zone( -6.5,  4.3, -8.3, -3.7, "SOUTH_COURTYARD_DECK"),
]
for z in zones:
    print("  LIDAR", z)
with open(f"{SRC_DIR}/lidar_2018_ndhm_sn_fid758.json", "w") as f:
    json.dump({"tile": tile_name, "url": tile_url, "zones": zones}, f, indent=2)
# Remove bulky 3MB raw GeoTIFF after extracting verified JSON summary (keep repo lean!)
os.remove(tif_path)
print("Removed temporary raw GeoTIFF after extracting exact NDHM stats.")
