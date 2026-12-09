"""Fetch all primary ground-truth OSM, Esri z19/z20 aerials, 2018 3DEP LiDAR NDHM & Google Street View sources for Joyful Journey (600 Lindberg Rd)."""
import os, json, math, hashlib, urllib.request
from io import BytesIO
from PIL import Image, ImageDraw
import numpy as np

ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
SRC_DIR = f"{ROOT}/audit/massing_joyful_journeys_abaf5c3/second_pass/sources"
os.makedirs(SRC_DIR, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"}

# Exact 12-vertex world ring extracted directly from existing massing_joyful_journeys_abaf5c3.blend!
WORLD_RING = [
    (-104.0456, 2066.0103),
    (-99.7373,  2067.3982),
    (-101.1875, 2071.8621),
    (-91.0696,  2075.1267),
    (-89.9077,  2071.5623),
    (-69.6974,  2078.0803),
    (-65.9148,  2066.4321),
    (-74.0481,  2063.8118),
    (-73.3188,  2061.5686),
    (-89.8484,  2056.2388),
    (-91.0611,  2059.9807),
    (-101.0349, 2056.7605),
]
WX_C = sum(p[0] for p in WORLD_RING) / len(WORLD_RING)
WY_C = sum(p[1] for p in WORLD_RING) / len(WORLD_RING)

# Campus origin (verify via Purdue GIS calibration: Harrison Hall / NWCP exact affine!)
# NWCP origin (-994.953, 200.167) -> lat=40.4292240, lon=-86.9253757
# Exact campus origin (0, 0) in PurdueMap: lat0 = 40.427421, lon0 = -86.913640 (check via Overpass OSM query!)
LAT_APPROX = 40.427421 + WY_C / 111111.0
LON_APPROX = -86.913640 + WX_C / (111111.0 * math.cos(math.radians(40.446)))
print(f"Approx centroid: lat={LAT_APPROX:.6f}, lon={LON_APPROX:.6f}")

def fetch(url, data=None, headers=None, timeout=25):
    h = dict(UA)
    if headers: h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

# 1. Query OpenStreetMap Overpass around (LAT_APPROX, LON_APPROX) for exact Joyful Journey building way!
overpass_q = f"""[out:json][timeout:20];
(
  way["building"](around:120,{LAT_APPROX:.6f},{LON_APPROX:.6f});
);
out body; >; out skel qt;"""
osm_ring = None
try:
    raw = fetch("https://overpass-api.de/api/interpreter", data=overpass_q.encode("utf-8"), timeout=25)
    od = json.loads(raw.decode("utf-8"))
    nodes = {el["id"]: (el["lon"], el["lat"]) for el in od["elements"] if el["type"] == "node"}
    ways = [el for el in od["elements"] if el["type"] == "way"]
    best = None
    for w in ways:
        tags = w.get("tags", {})
        pts = [nodes[nid] for nid in w["nodes"][:-1] if nid in nodes]
        if not pts: continue
        clat = sum(p[1] for p in pts)/len(pts)
        clon = sum(p[0] for p in pts)/len(pts)
        d = math.hypot((clat - LAT_APPROX)*111111, (clon - LON_APPROX)*84700)
        nm = tags.get("name", "")
        if "joyful" in nm.lower() or len(pts) == 12 or d < 35:
            print(f"OSM WAY {w['id']} n={len(pts)} d={d:.1f}m tags={tags}")
        if "joyful" in nm.lower() or (len(pts) == 12 and d < 60):
            best = (w, pts, clat, clon)
    if best:
        w, osm_ring, LAT_C, LON_C = best
        json.dump({"way_id": w["id"], "tags": w.get("tags", {}), "ring_lonlat": osm_ring},
                  open(f"{SRC_DIR}/osm_joyful_journey.json", "w"), indent=2)
        print(f"MATCHED OSM WAY {w['id']} ({len(osm_ring)} verts) @ ({LAT_C:.7f}, {LON_C:.7f})")
    else:
        LAT_C, LON_C = LAT_APPROX, LON_APPROX
except Exception as e:
    print("Overpass err:", e)
    LAT_C, LON_C = LAT_APPROX, LON_APPROX

# 2. Esri World Imagery z19 & z20 + labeled V0..V11 overlay
def ll_to_wm(lon, lat):
    x = lon * 20037508.34 / 180.0
    y = math.log(math.tan((90.0 + lat) * math.pi / 360.0)) / (math.pi / 180.0) * 20037508.34 / 180.0
    return x, y

def wm_to_tile(x, y, z):
    n = 2 ** z
    return (x + 20037508.34) / (2 * 20037508.34) * n, (20037508.34 - y) / (2 * 20037508.34) * n

def fetch_esri(z, half_t, out_clean, out_ov):
    cx, cy = ll_to_wm(LON_C, LAT_C)
    txc, tyc = wm_to_tile(cx, cy, z)
    tx0, ty0 = int(txc) - half_t, int(tyc) - half_t
    nt = 2 * half_t + 1
    img = Image.new("RGB", (nt * 256, nt * 256))
    for dx in range(nt):
        for dy in range(nt):
            u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty0+dy}/{tx0+dx}"
            img.paste(Image.open(BytesIO(fetch(u))).convert("RGB"), (dx * 256, dy * 256))
    img.save(out_clean)
    if osm_ring and out_ov:
        ov = img.copy()
        draw = ImageDraw.Draw(ov)
        pts = [((wm_to_tile(*ll_to_wm(lo, la), z)[0] - tx0) * 256, (wm_to_tile(*ll_to_wm(lo, la), z)[1] - ty0) * 256) for lo, la in osm_ring]
        draw.polygon(pts, outline=(255, 220, 0), width=3)
        for i, (px, py) in enumerate(pts):
            draw.ellipse((px-4, py-4, px+4, py+4), fill=(255, 50, 50), outline=(255, 255, 255))
            draw.text((px+6, py-8), f"V{i}", fill=(255, 255, 0))
        ov.save(out_ov)
    print(f"Saved Esri z{z}")

fetch_esri(19, 1, f"{SRC_DIR}/esri_z19_clean.png", f"{SRC_DIR}/esri_z19_overlay.png")
fetch_esri(20, 1, f"{SRC_DIR}/esri_z20_clean.png", f"{SRC_DIR}/esri_z20_overlay.png")

# 3. Google Street View captures along Lindberg Rd (South), Salisbury St (East/West), & surrounding drives!
def search_gsv(lat, lon, rad=120):
    u = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = json.dumps([["apiv3"], [[None, None, lat, lon], rad],
                          [None, ["en", "US"], None, None, None, None, None, None, [2], None, [[[2, True, 2]]]],
                          [[1, 2, 3, 4, 8, 6]]]).encode("utf-8")
    raw = fetch(u, data=payload, headers={"Content-Type": "application/json+protobuf"}, timeout=15).decode("utf-8", "ignore")
    data = json.loads(raw)
    try:
        n = data[1]
        return n[1][1], n[5][0][1][0][2], n[5][0][1][0][3], ("-".join(str(x) for x in n[6][:2]) if len(n) > 6 and n[6] else None)
    except Exception:
        return None

probes = [
    ("south_lindberg_mid", LAT_C - 0.00038, LON_C + 0.00000),
    ("south_lindberg_se",  LAT_C - 0.00038, LON_C + 0.00045),
    ("south_lindberg_sw",  LAT_C - 0.00038, LON_C - 0.00045),
    ("south_lindberg_far_e", LAT_C - 0.00038, LON_C + 0.00085),
    ("south_lindberg_far_w", LAT_C - 0.00038, LON_C - 0.00085),
    ("east_road_mid",      LAT_C + 0.00005, LON_C + 0.00065),
    ("east_road_ne",       LAT_C + 0.00045, LON_C + 0.00065),
    ("west_road_mid",      LAT_C + 0.00005, LON_C - 0.00065),
    ("north_drive",        LAT_C + 0.00065, LON_C + 0.00000),
]
panos = {}
for lbl, lat, lon in probes:
    try:
        res = search_gsv(lat, lon, 120)
        if res:
            pid, plat, plon, dt = res
            dist = math.hypot((plat - LAT_C)*111111, (plon - LON_C)*84700)
            if pid not in panos and dist < 180:
                panos[pid] = {"label": lbl, "lat": plat, "lon": plon, "date": dt, "dist_m": round(dist, 1)}
                print(f"GSV {lbl:20s}: pid={pid} dist={dist:.1f}m @ ({plat:.6f},{plon:.6f})")
    except Exception as e:
        print(f"GSV err {lbl}: {e}")

json.dump(panos, open(f"{SRC_DIR}/gsv_panos.json", "w"), indent=2)
for idx, (pid, info) in enumerate(sorted(panos.items(), key=lambda kv: kv[1]["dist_m"]), 1):
    dy = (LAT_C - info["lat"]) * 111111.0
    dx = (LON_C - info["lon"]) * 84700.0
    yaw = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
    pitch = 6 if info["dist_m"] < 50 else 4
    fov = 65 if info["dist_m"] < 50 else 52
    u = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={yaw:.1f}&thumbfov={fov}"
    fn = f"sv_{idx:02d}_{info['label']}.jpg"
    try:
        d = fetch(u, timeout=20)
        if len(d) > 10000:
            open(f"{SRC_DIR}/{fn}", "wb").write(d)
            print(f"  Saved {fn}: {len(d)} B (yaw={yaw:.1f}°, dist={info['dist_m']}m)")
    except Exception as e:
        print(f"  DL err {fn}: {e}")

# 4. 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF lookup (EPSG:2966)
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

e_ft, n_ft = ll_to_inwest_ft(LON_C, LAT_C)
te, tn = int(e_ft // 5000) * 5000, int(n_ft // 5000) * 5000
tcode = f"in2018_{te//1000:04d}{tn//1000:04d}_12_ndhm.tif"
turl = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tcode}"
tpath = f"/tmp/{tcode}"
print(f"NDHM tile: {tcode} (E={e_ft:.1f}, N={n_ft:.1f})")
try:
    if not os.path.exists(tpath) or os.path.getsize(tpath) < 100000:
        d = fetch(turl, timeout=60)
        open(tpath, "wb").write(d)
    im = Image.open(tpath)
    arr = np.array(im, dtype=np.float32)
    tags = im.tag_v2
    px_x, px_y = tags.get(33550)[:2]
    x0_ft, y0_ft = tags.get(33922)[3:5]
    # Sample building interior & roof ridge heights
    vals = []
    for de in np.arange(-60, 65, 5):
        for dn in np.arange(-40, 45, 5):
            c = int(round((e_ft + de - x0_ft) / px_x))
            r = int(round((y0_ft - (n_ft + dn)) / px_y))
            if 0 <= r < arr.shape[0] and 0 <= c < arr.shape[1]:
                v = float(arr[r, c]) * 0.3048
                if 2.0 < v < 20.0: vals.append(v)
    vals.sort()
    stats = {"tile": tcode, "url": turl, "n_bldg": len(vals),
             "p10_m": round(float(np.percentile(vals, 10)), 2) if vals else 0,
             "med_m": round(float(np.median(vals)), 2) if vals else 0,
             "p90_m": round(float(np.percentile(vals, 90)), 2) if vals else 0,
             "max_m": round(vals[-1], 2) if vals else 0}
    json.dump(stats, open(f"{SRC_DIR}/ndhm_heights_jj_2018.json", "w"), indent=2)
    print("NDHM STATS:", stats)
except Exception as e:
    print("NDHM err:", e)
print("JJ FETCH DONE!")
