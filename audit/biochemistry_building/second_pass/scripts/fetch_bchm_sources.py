import os, json, math, re, hashlib, urllib.request
import numpy as np
from PIL import Image, ImageDraw

ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
BID = "biochemistry_building"
SRC_DIR = os.path.join(ROOT, "audit", BID, "second_pass", "sources")
os.makedirs(SRC_DIR, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

ORIG_WX, ORIG_WY = -233.02125685161437, -509.4598104037796
LON0, LAT0 = -86.9137, 40.4274
SX, SY = 84810.60416539927, 111040.0

LOCAL_RING = [
    (-7.4354, 28.6690), (-7.3053, 36.3071), (4.6809, 36.0406), (4.6735, 36.9215),
    (23.2480, 36.4048), (22.7644, 20.6656), (23.5321, 20.6733), (22.7111, -7.5285),
    (21.8643, -7.5361), (21.4599, -23.2601), (9.4222, -22.9081), (9.4554, -26.2793),
    (-0.5934, -26.0348), (-0.4896, -22.6608), (-12.7068, -22.1836), (-12.6524, -20.8364),
    (-14.8761, -20.8444), (-14.8800, -22.9110), (-36.3237, -22.2731), (-36.0381, -14.5774),
    (-40.9390, -14.4035), (-40.7741, -10.9352), (-35.9402, -11.1089), (-35.6338, 1.1832),
    (-14.3148, 0.5761), (-14.4784, -6.9919), (-12.2760, -7.0082), (-12.2887, -5.6183),
    (-4.7440, -5.9770), (-4.6089, 4.2855), (3.7188, 4.0107), (4.4380, 28.3692),
    (-2.9456, 28.5721), (-3.1801, 28.5786),
]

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

# 0. Save exact local frame JSON
CLAT, CLON = local_to_ll(-8.0, 5.0)
frame_data = {
    "building_id": BID, "fid": 238, "placement_origin_xy_m": [ORIG_WX, ORIG_WY],
    "center_latlon": [CLAT, CLON], "local_ring_34": LOCAL_RING,
    "bounds_local_xy": [[-40.9390, 23.5321], [-26.2793, 36.9215]],
}
open(os.path.join(SRC_DIR, "bchm_fid238_frame.json"), "w").write(json.dumps(frame_data, indent=2))

# 1. Stitch Esri World_Imagery z19 & z20 aerials + labeled V0..V33 overlay!
def ll_to_tile_f(lat, lon, z):
    n = 2 ** z
    tx = (lon + 180.0) / 360.0 * n
    lr = math.radians(lat)
    ty = (1.0 - math.log(math.tan(lr) + 1.0 / math.cos(lr)) / math.pi) / 2.0 * n
    return tx, ty

for z, name, pad_tiles in [(19, "esri_z19_bchm_aerial.jpg", 1), (20, "esri_z20_bchm_aerial.jpg", 2)]:
    cx, cy = ll_to_tile_f(CLAT, CLON, z)
    tx0, ty0 = int(cx) - pad_tiles, int(cy) - pad_tiles
    nt = 2 * pad_tiles + 1
    canvas = Image.new("RGB", (nt * 256, nt * 256))
    for dy in range(nt):
        for dx in range(nt):
            u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty0+dy}/{tx0+dx}"
            try:
                from io import BytesIO
                t_im = Image.open(BytesIO(fetch(u, timeout=20))).convert("RGB")
                canvas.paste(t_im, (dx * 256, dy * 256))
            except Exception as e:
                print(f"tile err z{z}:", e)
    canvas.save(os.path.join(SRC_DIR, name), quality=92)
    print(f"SAVED {name} ({canvas.size})")
    if z == 20:
        ov = canvas.copy(); dr = ImageDraw.Draw(ov)
        pts_px = []
        for lx, ly in LOCAL_RING:
            la, lo = local_to_ll(lx, ly)
            fx, fy = ll_to_tile_f(la, lo, z)
            pts_px.append(((fx - tx0) * 256.0, (fy - ty0) * 256.0))
        dr.polygon(pts_px, outline=(255, 220, 40), width=3)
        for i, (px, py) in enumerate(pts_px):
            dr.ellipse([px-4, py-4, px+4, py+4], fill=(255, 50, 40))
            if i in (0, 1, 3, 4, 6, 7, 9, 10, 11, 12, 13, 14, 17, 18, 20, 21, 23, 24, 28, 29, 30, 31):
                dr.text((px + 5, py - 8), f"V{i}", fill=(255, 255, 0))
        ov.save(os.path.join(SRC_DIR, "gis_footprint_overlay_z20.jpg"), quality=92)
        print("SAVED gis_footprint_overlay_z20.jpg")

# 2. Download 2023 Indiana 6-inch Leaf-Off Orthophoto (IGIO ImageServer)!
def lonlat_to_3857(lon, lat):
    x = lon * 20037508.34 / 180.0
    y = math.log(math.tan((90.0 + lat) * math.pi / 360.0)) / (math.pi / 180.0) * 20037508.34 / 180.0
    return x, y
la0, lo0 = local_to_ll(-56.0, -40.0); la1, lo1 = local_to_ll(38.0, 50.0)
bx0, by0 = lonlat_to_3857(lo0, la0); bx1, by1 = lonlat_to_3857(lo1, la1)
in_u = f"https://gisdata.in.gov/server/rest/services/Hosted/Statewide_Imagery_2023/ImageServer/exportImage?bbox={bx0},{by0},{bx1},{by1}&bboxSR=3857&imageSR=3857&size=1200,1200&format=jpg&f=image"
try:
    raw_in = fetch(in_u, timeout=40)
    if len(raw_in) > 15000:
        open(os.path.join(SRC_DIR, "indiana_2023_ortho_6in.jpg"), "wb").write(raw_in)
        print(f"SAVED indiana_2023_ortho_6in.jpg ({len(raw_in)} B)")
except Exception as e:
    print("Indiana 2023 ortho note:", e)

# 3. Discover & Download Google Street View Panoramas all around 175 S. University St!
def discover_gsv(lat, lon, radius=60):
    url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = [["apiv3"], [[None, None, lat, lon], radius],
               [None, ["en", "US"], None, None, None, None, None, None, [2], None, [[[2, True, 2]]]], [[1, 2, 3, 4, 8, 6]]]
    raw = fetch(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json+protobuf"}, timeout=15).decode("utf-8", errors="ignore")
    m_id = re.search(r'"([A-Za-z0-9_-]{22})"', raw)
    coords = re.findall(r'\[\s*null\s*,\s*null\s*,\s*(40\.\d+)\s*,\s*(-86\.\d+)\s*\]', raw)
    dates = re.findall(r'\[(20\d{2})\s*,\s*(\d{1,2})\]', raw)
    if m_id and coords:
        return {"panoid": m_id.group(1), "lat": float(coords[0][0]), "lon": float(coords[0][1]),
                "date": f"{dates[0][0]}-{int(dates[0][1]):02d}" if dates else "unk"}
    return None

probes = [
    ("south_portico",     5.0, -45.0, (  5.0, -23.0)),  # Directly south of 1938 historic South Portico!
    ("se_corner",        38.0, -38.0, ( 15.0, -12.0)),  # SE Marsteller / Ag Mall
    ("sw_wing",         -30.0, -45.0, (-22.0, -15.0)),  # SW 1981 wing / S. University
    ("west_univ_s",     -55.0, -12.0, (-25.0,  -8.0)),  # West S. University St (south)
    ("west_univ_n",     -50.0,  22.0, ( -8.0,  16.0)),  # West S. University St (north)
    ("east_marst_s",     45.0,  -5.0, ( 20.0,  -2.0)),  # East Marsteller St (south)
    ("east_marst_n",     45.0,  28.0, ( 16.0,  22.0)),  # East Marsteller St (north)
    ("ne_state",         35.0,  58.0, ( 12.0,  32.0)),  # NE State St
    ("north_state",       2.0,  58.0, (  4.0,  32.0)),  # North State St
]
panos = {}
for lbl, lx, ly, tgt in probes:
    la, lo = local_to_ll(lx, ly)
    try:
        info = discover_gsv(la, lo, radius=45)
    except Exception as e:
        print(f"probe {lbl} err:", e); continue
    if info:
        pid = info["panoid"]
        px2, py2 = ll_to_local(info["lat"], info["lon"])
        dx, dy = tgt[0] - px2, tgt[1] - py2
        dist = math.hypot(dx, dy)
        yaw = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
        if pid not in panos:
            info.update({"lx": round(px2, 2), "ly": round(py2, 2), "dist_m": round(dist, 1), "yaw": round(yaw, 1), "tag": lbl})
            panos[pid] = info
            print(f"  PANO {lbl:14s}: {pid} date={info['date']} dist={dist:.1f}m yaw={yaw:.1f}° loc=({px2:.1f},{py2:.1f})")

open(os.path.join(SRC_DIR, "gsv_panos_discovered.json"), "w").write(json.dumps(list(panos.values()), indent=2))
for idx, (pid, inf) in enumerate(panos.values() if False else sorted(panos.items(), key=lambda kv: kv[1]["tag"])):
    yaw = inf["yaw"]; fov_w = 82 if inf["dist_m"] < 42 else 62
    for suffix, fov, pitch in [("wide", fov_w, -10), ("zoom", 42, -12)]:
        url = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={yaw}&thumbfov={fov}"
        fn = f"sv_{idx+1:02d}_{inf['tag']}_{inf['date']}_{suffix}.jpg"
        try:
            raw = fetch(url, timeout=20)
            if len(raw) > 5000:
                open(os.path.join(SRC_DIR, fn), "wb").write(raw)
                print(f"  SAVED {fn} ({len(raw)} B)")
        except Exception as e:
            print(f"  FAIL {fn}:", e)

# 4. Download 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF & compute EXACT per-wing heights!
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
    print(f"SAVED {tile_name} ({len(raw)} B)")

arr = np.array(Image.open(tif_path), dtype=np.float32)
H, W = arr.shape
e0 = te * 1000.0; n1 = tn * 1000.0 + 5000.0; px_ft = 5000.0 / W

def pt_in_poly(px, py, poly):
    inside = False; j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside

# Sample across local [-44..26] x [-28..39]
zones = {"all": [], "south_east_1938": [], "south_portico": [], "west_1981_wing": [], "west_link_nose": [],
         "east_north_1952_wing": [], "nw_north_cap": [], "central_connector": []}
hm_grid = np.zeros((134, 140), dtype=np.float32)
for iy in range(134):
    ly = 39.0 - iy * 0.5
    for ix in range(140):
        lx = -44.0 + ix * 0.5
        la, lo = local_to_ll(lx, ly)
        ef, nf = ll_to_spw_ft(la, lo)
        cc = int(round((ef - e0) / px_ft)); rr = int(round((n1 - nf) / px_ft))
        if 0 <= rr < H and 0 <= cc < W:
            h_m = float(arr[rr, cc]) * 0.3048006096
            hm_grid[iy, ix] = max(0.0, h_m)
            if pt_in_poly(lx, ly, LOCAL_RING) and h_m > 1.5:
                zones["all"].append(h_m)
                if ly < -22.8 and -1.0 <= lx <= 10.0: zones["south_portico"].append(h_m)
                elif lx < -36.0: zones["west_link_nose"].append(h_m)
                elif lx < -14.5: zones["west_1981_wing"].append(h_m)
                elif ly < -5.0 and lx >= -14.5: zones["south_east_1938"].append(h_m)
                elif ly > 28.0 and lx < 4.5: zones["nw_north_cap"].append(h_m)
                elif ly >= 4.0 and lx >= 3.5: zones["east_north_1952_wing"].append(h_m)
                else: zones["central_connector"].append(h_m)

def stats(v):
    if not v: return {}
    a = np.array(v)
    return {k: round(float(val), 2) for k, val in [
        ("n", len(a)), ("p10", np.percentile(a, 10)), ("p25", np.percentile(a, 25)),
        ("p50", np.percentile(a, 50)), ("p75", np.percentile(a, 75)),
        ("p90", np.percentile(a, 90)), ("p95", np.percentile(a, 95)), ("max", a.max())
    ]}

lres = {"tile": tile_name, **{k: stats(v) for k, v in zones.items()}}
open(os.path.join(SRC_DIR, "lidar_ndhm_heights.json"), "w").write(json.dumps(lres, indent=2))
print("LIDAR NDHM PER-WING STATS:\n", json.dumps(lres, indent=2))

# Save crisp heatmap PNG
norm = np.clip(hm_grid / 25.0, 0, 1)
rgb = np.zeros((134, 140, 3), dtype=np.uint8)
rgb[..., 0] = (np.clip(norm * 2.0 - 0.5, 0, 1) * 255).astype(np.uint8)
rgb[..., 1] = (np.clip(1.0 - np.abs(norm - 0.5) * 2.0, 0, 1) * 255).astype(np.uint8)
rgb[..., 2] = (np.clip(1.0 - norm * 2.0, 0, 1) * 255).astype(np.uint8)
im_h = Image.fromarray(rgb).resize((560, 536), Image.NEAREST)
dr = ImageDraw.Draw(im_h)
pts_h = [((lx + 44.0) / 0.5 * 4.0, (39.0 - ly) / 0.5 * 4.0) for lx, ly in LOCAL_RING]
dr.polygon(pts_h, outline=(255, 255, 255), width=3)
im_h.save(os.path.join(SRC_DIR, "ndhm_bchm_heatmap.png"))

# 5. Build SHA-256 source_index.json
idx = {"building_id": BID, "files": []}
for fn in sorted(os.listdir(SRC_DIR)):
    if fn == "source_index.json": continue
    fp = os.path.join(SRC_DIR, fn)
    if os.path.isfile(fp):
        idx["files"].append({"file": fn, "bytes": os.path.getsize(fp), "sha256": hashlib.sha256(open(fp, "rb").read()).hexdigest()})
open(os.path.join(SRC_DIR, "source_index.json"), "w").write(json.dumps(idx, indent=2))
print(f"DONE: {len(idx['files'])} indexed primary sources in {SRC_DIR}")
