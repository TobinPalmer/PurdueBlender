import os, json, math, re, hashlib, urllib.request
import numpy as np
from PIL import Image, ImageDraw

ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
BID = "massing_house_301841256_1cc7641"
SRC_DIR = os.path.join(ROOT, "audit", BID, "second_pass", "sources")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

ORIG_WX, ORIG_WY = -1057.421769, 496.563548
LON0, LAT0 = -86.9137, 40.4274
SX, SY = 84810.60416539927, 111040.0

frame = json.load(open(os.path.join(SRC_DIR, "du_fid751_frame.json")))
CLAT, CLON = frame["center_latlon"]
RING_LOC = frame["vertices_local"]
RING_LL = frame["vertices_lonlat"]

def local_to_ll(lx, ly):
    return LAT0 + (ly + ORIG_WY) / SY, LON0 + (lx + ORIG_WX) / SX

def ll_to_local(lat, lon):
    return (lon - LON0) * SX - ORIG_WX, (lat - LAT0) * SY - ORIG_WY

def fetch(url, data=None, headers=None, timeout=30):
    h = dict(UA)
    if headers: h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

# 1. Google Street View Panoid Discovery via working MapsJsInternalService/SingleImageSearch
def discover_gsv(lat, lon, radius=65):
    url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = [
        ["apiv3"],
        [[None, None, lat, lon], radius],
        [None, ["en", "US"], None, None, None, None, None, None, [2], None, [[[2, True, 2]]]],
        [[1, 2, 3, 4, 8, 6]],
    ]
    raw = fetch(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json+protobuf"}, timeout=15).decode("utf-8", errors="ignore")
    m_id = re.search(r'"([A-Za-z0-9_-]{22})"', raw)
    coords = re.findall(r'\[\s*null\s*,\s*null\s*,\s*(40\.\d+)\s*,\s*(-86\.\d+)\s*\]', raw)
    dates = re.findall(r'\[(20\d{2})\s*,\s*(\d{1,2})\]', raw)
    if m_id and coords:
        return {"panoid": m_id.group(1), "lat": float(coords[0][0]), "lon": float(coords[0][1]),
                "date": f"{dates[0][0]}-{int(dates[0][1]):02d}" if dates else "unk"}
    return None

# Probe W Stadium Ave right along South front (~35-55m South) & SW/SE/West/East approaches!
probes = [
    ("stadium_s_center",    0.0, -40.0),
    ("stadium_sw_near",   -22.0, -40.0),
    ("stadium_sw_far",    -44.0, -40.0),
    ("stadium_se_near",    22.0, -40.0),
    ("stadium_se_far",     45.0, -40.0),
    ("stadium_w_drive",   -42.0, -15.0),
    ("stadium_e_far",      65.0, -35.0),
    ("north_rear_probe",    0.0,  55.0),
]
panos = {}
for lbl, lx, ly in probes:
    la, lo = local_to_ll(lx, ly)
    try:
        info = discover_gsv(la, lo, radius=45)
    except Exception as e:
        print(f"probe {lbl} err: {e}"); continue
    if info:
        pid = info["panoid"]
        px2, py2 = ll_to_local(info["lat"], info["lon"])
        dx, dy = 0.0 - px2, 0.0 - py2
        dist = math.hypot(dx, dy)
        yaw = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
        if pid not in panos:
            info.update({"lx": round(px2, 2), "ly": round(py2, 2), "dist_m": round(dist, 1), "yaw": round(yaw, 1), "probes": [lbl]})
            panos[pid] = info
        else:
            panos[pid]["probes"].append(lbl)

print(f"Discovered {len(panos)} unique GSV panoids around 1300 W Stadium Ave:")
for pid, inf in sorted(panos.items(), key=lambda kv: kv[1]["dist_m"]):
    print(f"  {pid} date={inf['date']} dist={inf['dist_m']}m yaw={inf['yaw']}° loc=({inf['lx']},{inf['ly']}) probes={inf['probes']}")

with open(os.path.join(SRC_DIR, "gsv_panos_discovered.json"), "w") as f:
    json.dump(list(panos.values()), f, indent=2)

for idx, (pid, inf) in enumerate(sorted(panos.items(), key=lambda kv: kv[1]["dist_m"])[:7]):
    yaw = inf["yaw"]
    fov_w = 78 if inf["dist_m"] < 46 else 56
    for suffix, fov, pitch in [("wide", fov_w, -6), ("zoom", 38, -8)]:
        url = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={yaw}&thumbfov={fov}"
        fn = f"gsv_{idx+1:02d}_{inf['probes'][0]}_{inf['date']}_{suffix}.jpg"
        try:
            raw = fetch(url, timeout=20)
            if len(raw) > 5000:
                open(os.path.join(SRC_DIR, fn), "wb").write(raw)
                print(f"  SAVED {fn} ({len(raw)} B)")
        except Exception as e:
            print(f"  FAIL {fn}: {e}")

# 2. Download 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF directly from Indiana S3 & parse exact per-wing heights!
a = 6378137.0; f_ell = 1.0 / 298.257222101; e2 = 2*f_ell - f_ell**2; ep2 = e2 / (1 - e2)
lon0_r = math.radians(-87.0 - 5.0 / 60.0); lat0_r = math.radians(37.5); k0 = 1.0 - 1.0 / 30000.0
def m_arc(phi):
    return a * ((1 - e2/4 - 3*e2**2/64 - 5*e2**3/256)*phi
                - (3*e2/8 + 3*e2**2/32 + 45*e2**3/1024)*math.sin(2*phi)
                + (15*e2**2/256 + 45*e2**3/1024)*math.sin(4*phi)
                - (35*e2**3/3072)*math.sin(6*phi))
def ll_to_spw_ft(lat, lon):
    phi = math.radians(lat); lam = math.radians(lon)
    N = a / math.sqrt(1 - e2 * math.sin(phi)**2)
    T = math.tan(phi)**2; C = ep2 * math.cos(phi)**2; A = math.cos(phi) * (lam - lon0_r)
    M = m_arc(phi); M0 = m_arc(lat0_r)
    xm = 900000.0 + k0 * N * (A + (1 - T + C)*A**3/6 + (5 - 18*T + T**2 + 72*C - 58*ep2)*A**5/120)
    ym = 250000.0 + k0 * (M - M0 + N * math.tan(phi) * (A**2/2 + (5 - T + 9*C + 4*C**2)*A**4/24))
    return xm * 3937.0 / 1200.0, ym * 3937.0 / 1200.0

e_ft, n_ft = ll_to_spw_ft(CLAT, CLON)
te, tn = (int(e_ft) // 5000) * 5, (int(n_ft) // 5000) * 5
tile_name = f"in2018_{te:04d}{tn:04d}_12_ndhm.tif"
tile_url = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tile_name}"
tif_path = os.path.join(SRC_DIR, tile_name)
print(f"SPW ftUS: E={e_ft:.2f}, N={n_ft:.2f} -> tile {tile_name}")
if not os.path.exists(tif_path):
    raw = fetch(tile_url, timeout=45)
    open(tif_path, "wb").write(raw)
    print(f"SAVED {tif_path} ({len(raw)} B)")

arr = np.array(Image.open(tif_path), dtype=np.float32)
H, W = arr.shape
e0 = te * 1000.0; n1 = tn * 1000.0 + 5000.0
px_ft = 5000.0 / W

def pt_in_poly(px, py, poly):
    inside = False; j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside

# Sample 1-ft grid across local bounds [-26..26] x [-13..12]
inside_m, west_w, center_w, east_w, entry_p = [], [], [], [], []
hm_grid = np.zeros((100, 160), dtype=np.float32)
for iy in range(100):
    ly = 13.0 - iy * 0.28
    for ix in range(160):
        lx = -28.0 + ix * 0.35
        la, lo = local_to_ll(lx, ly)
        ef, nf = ll_to_spw_ft(la, lo)
        cc = int(round((ef - e0) / px_ft))
        rr = int(round((n1 - nf) / px_ft))
        if 0 <= rr < H and 0 <= cc < W:
            h_m = float(arr[rr, cc]) * 0.3048006096
            hm_grid[iy, ix] = max(0.0, h_m)
            if pt_in_poly(lx, ly, RING_LOC) and h_m > 1.5:
                inside_m.append(h_m)
                if lx < -3.0: west_w.append(h_m)
                elif lx > 8.0: east_w.append(h_m)
                else:
                    center_w.append(h_m)
                    if ly < -2.0: entry_p.append(h_m)

def stats(v):
    if not v: return {}
    a = np.array(v)
    return {k: round(float(val), 2) for k, val in [
        ("n", len(a)), ("min", a.min()), ("p10", np.percentile(a, 10)),
        ("p25", np.percentile(a, 25)), ("p50", np.percentile(a, 50)),
        ("p75", np.percentile(a, 75)), ("p90", np.percentile(a, 90)),
        ("p95", np.percentile(a, 95)), ("max", a.max())
    ]}

lres = {"tile": tile_name, "all_inside_m": stats(inside_m),
        "west_wing_m": stats(west_w), "center_core_m": stats(center_w),
        "entry_pavilion_m": stats(entry_p), "east_wing_m": stats(east_w)}
with open(os.path.join(SRC_DIR, "lidar_ndhm_heights.json"), "w") as f:
    json.dump(lres, f, indent=2)
print("LIDAR NDHM STATS:", json.dumps(lres, indent=2))

# Render labeled heatmap PNG
norm = np.clip(hm_grid / 15.0, 0, 1)
rgb = np.zeros((100, 160, 3), dtype=np.uint8)
rgb[..., 0] = (np.clip(norm * 2.0 - 0.5, 0, 1) * 255).astype(np.uint8)
rgb[..., 1] = (np.clip(1.0 - np.abs(norm - 0.5) * 2.0, 0, 1) * 255).astype(np.uint8)
rgb[..., 2] = (np.clip(1.0 - norm * 2.0, 0, 1) * 255).astype(np.uint8)
im_h = Image.fromarray(rgb).resize((640, 400), Image.NEAREST)
dr = ImageDraw.Draw(im_h)
pts_h = [((lx + 28.0) / 0.35 * 4.0, (13.0 - ly) / 0.28 * 4.0) for lx, ly in RING_LOC]
dr.polygon(pts_h, outline=(255, 255, 255), width=3)
im_h.save(os.path.join(SRC_DIR, "ndhm_du_heatmap.png"))

# 3. Rebuild complete SHA-256 source index (excluding raw 4MB .tif if kept or include all!)
idx = {"building_id": BID, "files": []}
for fn in sorted(os.listdir(SRC_DIR)):
    if fn == "source_index.json": continue
    fp = os.path.join(SRC_DIR, fn)
    if os.path.isfile(fp):
        idx["files"].append({"file": fn, "bytes": os.path.getsize(fp), "sha256": hashlib.sha256(open(fp, "rb").read()).hexdigest()})
with open(os.path.join(SRC_DIR, "source_index.json"), "w") as f:
    json.dump(idx, f, indent=2)
print(f"DONE: {len(idx['files'])} indexed primary sources in {SRC_DIR}")
