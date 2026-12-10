"""Phase 1 Ground-Truth Source Fetcher for Rank 100: Our Saviour Lutheran Church (massing_our_saviour_lutheran_church_118afa2).
Archives: 9-vertex OSM/baseline WORLD footprint, Esri z19/z20 aerials + overlay, 2018 Indiana 5-ft 3DEP LiDAR NDHM stats/heatmap,
4 official OSLC exterior+sanctuary interior photos, and multi-angle Google Street View captures around all 4 facades."""
import os, re, json, math, shutil, hashlib, urllib.request
from io import BytesIO
from PIL import Image, ImageDraw
import numpy as np

BID = "massing_our_saviour_lutheran_church_118afa2"
OUT = f"/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/{BID}/second_pass/sources"
LEGACY_SRC = f"/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/{BID}/sources"
os.makedirs(OUT, exist_ok=True)

def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()

# Authoritative 9-vertex WORLD campus polygon from baseline .blend & OSM way 860901797
RING_W = [
    (430.999, 62.738),  # V0 NW corner
    (430.736, 47.825),  # V1 W wall -> SW narthex north shoulder
    (426.631, 44.705),  # V2 SW diagonal narthex W corner
    (431.805, 37.942),  # V3 SW diagonal narthex S corner
    (435.299, 40.596),  # V4 SW narthex E return -> S wall
    (441.193, 40.496),  # V5 Inner courtyard corner (Sanctuary W wall)
    (441.075, 33.601),  # V6 Sanctuary SW corner
    (453.440, 33.390),  # V7 Sanctuary SE corner (corner Fowler & Salisbury/Grant)
    (453.932, 62.349),  # V8 NE corner
]
LON0, LAT0 = -86.9137, 40.4274
COS_LAT0 = math.cos(math.radians(LAT0))
def xy_to_ll(x, y):
    return LAT0 + y / 111040.0, LON0 + x / (111412.84 * COS_LAT0)

RING_LL = [xy_to_ll(x, y) for x, y in RING_W]
CLAT = sum(p[0] for p in RING_LL) / len(RING_LL)
CLON = sum(p[1] for p in RING_LL) / len(RING_LL)
print(f"OSLC centroid WGS84: lat={CLAT:.7f}, lon={CLON:.7f}")

with open(os.path.join(OUT, "oslc_footprint_9v.json"), "w") as f:
    json.dump({"osm_way": 860901797, "centroid_wgs84": [CLAT, CLON], "ring_world_xy": RING_W, "ring_wgs84_latlon": RING_LL}, f, indent=2)

# 1. Copy 4 official OSLC exterior + sanctuary interior photographs
for fn in ["oslc_photo_2020_0405_110e3.png", "oslc_photo_2020_0420_115e.jpg", "oslc_photo_2020_0920_02.jpg", "oslc_photo_2023_0716_105.jpg"]:
    src = os.path.join(LEGACY_SRC, fn)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(OUT, fn))
        print("Archived official photo:", fn)

# 2. Fetch Esri World Imagery z19 & z20 + OSM 9v overlay
def ll_to_tile_xy(lat, lon, z):
    n = 2 ** z
    xt = (lon + 180.0) / 360.0 * n
    lr = math.radians(lat)
    yt = (1.0 - math.asinh(math.tan(lr)) / math.pi) / 2.0 * n
    return xt, yt

def fetch_esri_patch(lat, lon, z, grid=4, out_name="esri.jpg", overlay_ll=None):
    xt, yt = ll_to_tile_xy(lat, lon, z)
    tx0, ty0 = int(xt) - grid // 2, int(yt) - grid // 2
    canvas = Image.new("RGB", (grid * 256, grid * 256))
    for dy in range(grid):
        for dx in range(grid):
            url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty0+dy}/{tx0+dx}"
            tile = Image.open(BytesIO(fetch(url, timeout=20))).convert("RGB")
            canvas.paste(tile, (dx * 256, dy * 256))
    cx, cy, hw = int((xt - tx0) * 256), int((yt - ty0) * 256), 340
    crop = canvas.crop((cx - hw, cy - hw, cx + hw, cy + hw))
    crop.save(os.path.join(OUT, out_name), quality=94)
    print(f"Saved {out_name} ({crop.size})")
    if overlay_ll:
        ov = crop.copy()
        d = ImageDraw.Draw(ov)
        pts = [((ll_to_tile_xy(plat, plon, z)[0] - tx0)*256 - (cx - hw),
                (ll_to_tile_xy(plat, plon, z)[1] - ty0)*256 - (cy - hw)) for plat, plon in overlay_ll]
        d.polygon(pts, outline=(255, 225, 45), width=3)
        for i, (px, py) in enumerate(pts):
            d.ellipse((px-4, py-4, px+4, py+4), fill=(255, 50, 40), outline=(255, 255, 255))
            d.text((px+6, py-6), f"V{i}", fill=(255, 255, 110))
        ov.save(os.path.join(OUT, "esri_z20_osm_overlay.jpg"), quality=94)
        print("Saved esri_z20_osm_overlay.jpg")

fetch_esri_patch(CLAT, CLON, 19, grid=4, out_name="esri_z19_context.jpg")
fetch_esri_patch(CLAT, CLON, 20, grid=4, out_name="esri_z20_oslc.jpg", overlay_ll=RING_LL)

# 3. 2018 Indiana 5-ft 3DEP LiDAR NDHM (EPSG:2966 Indiana West StatePlane ftUS)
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
print(f"OSLC NDHM tile: {tcode} (E={e_ft:.1f}, N={n_ft:.1f})")
if not os.path.exists(tpath) or os.path.getsize(tpath) < 100000:
    open(tpath, "wb").write(fetch(turl, timeout=60))
im_tif = Image.open(tpath)
arr = np.array(im_tif, dtype=np.float32)
tags = im_tif.tag_v2
px_x, px_y = tags.get(33550)[:2]
x0_ft, y0_ft = tags.get(33922)[3:5]
r_c = int(round((y0_ft - n_ft) / px_y))
c_c = int(round((e_ft - x0_ft) / px_x))
hr, hc = 24, 24
sub = arr[r_c-hr:r_c+hr, c_c-hc:c_c+hc] * 0.3048
ring_ft = [ll_to_inwest_ft(lon, lat) for lat, lon in RING_LL]
poly_px = [((ef - x0_ft)/px_x - (c_c - hc), (y0_ft - nf)/px_y - (r_c - hr)) for ef, nf in ring_ft]
mask = Image.new("L", (2*hc, 2*hr), 0)
ImageDraw.Draw(mask).polygon(poly_px, fill=255)
m_arr = np.array(mask) > 0
vals = sub[m_arr & np.isfinite(sub) & (sub > 2.5) & (sub < 26.0)]

def st(v):
    if len(v) == 0: return {}
    return {"n": int(len(v)), "min": round(float(np.min(v)), 2), "p15": round(float(np.percentile(v,15)),2),
            "p25": round(float(np.percentile(v,25)),2), "med": round(float(np.median(v)),2),
            "p75": round(float(np.percentile(v,75)),2), "p90": round(float(np.percentile(v,90)),2),
            "p95": round(float(np.percentile(v,95)),2), "max": round(float(np.max(v)),2)}

# Split East Sanctuary (col >= hc-1) vs West Education/Fellowship Wing (col < hc-1)
stats = {
    "tile": tcode, "url": turl,
    "all_roof": st(vals),
    "east_sanctuary_half": st(sub[:, hc:][m_arr[:, hc:] & np.isfinite(sub[:, hc:]) & (sub[:, hc:] > 2.5)]),
    "west_wing_half":      st(sub[:, :hc][m_arr[:, :hc] & np.isfinite(sub[:, :hc]) & (sub[:, :hc] > 2.5)]),
    "south_sanctuary_peak": st(sub[hr:, hc:][m_arr[hr:, hc:] & np.isfinite(sub[hr:, hc:]) & (sub[hr:, hc:] > 2.5)]),
    "north_sanctuary_half": st(sub[:hr, hc:][m_arr[:hr, hc:] & np.isfinite(sub[:hr, hc:]) & (sub[:hr, hc:] > 2.5)]),
}
with open(os.path.join(OUT, "oslc_lidar_stats.json"), "w") as f:
    json.dump(stats, f, indent=2)
print("SURVEYED 2018 LIDAR STATS:", json.dumps(stats, indent=2))

# Render high-contrast NDHM height heatmap w/ 9v footprint overlay + height labels
norm = np.clip((sub - 3.0) / 14.0, 0.0, 1.0)
rgb = np.zeros((2*hr, 2*hc, 3), dtype=np.uint8)
rgb[..., 0] = np.clip(norm * 2.0 - 0.4, 0, 1) * 255
rgb[..., 1] = np.clip(1.0 - np.abs(norm - 0.5) * 2.0, 0, 1) * 255
rgb[..., 2] = np.clip(1.0 - norm * 1.8, 0, 1) * 255
hm = Image.fromarray(rgb).resize((2*hc*14, 2*hr*14), Image.NEAREST)
dhm = ImageDraw.Draw(hm)
dhm.polygon([(x*14, y*14) for x, y in poly_px], outline=(255, 255, 255), width=3)
# Print meter values inside building mask every 2 cells
for r in range(0, 2*hr, 2):
    for c in range(0, 2*hc, 2):
        if m_arr[r, c] and np.isfinite(sub[r, c]) and sub[r, c] > 2.0:
            dhm.text((c*14 + 2, r*14 + 2), f"{sub[r,c]:.1f}", fill=(255, 255, 255))
hm.save(os.path.join(OUT, "oslc_ndhm_heatmap.png"))
print("Saved oslc_ndhm_heatmap.png")

# 4. Discover & download crisp Google Street View captures from ALL 4 sides!
def find_pano(lat, lon, rad=70):
    u = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = json.dumps([["apiv3"], [[None, None, lat, lon], rad],
                          [None, ["en", "US"], None, None, None, None, None, None, [2], None, [[[2, True, 2]]]],
                          [[1, 2, 3, 4, 8, 6]]]).encode("utf-8")
    req = urllib.request.Request(u, data=payload, headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/json+protobuf"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.loads(r.read().decode("utf-8", errors="ignore"))
    try:
        n = data[1]
        return n[1][1], n[5][0][1][0][2], n[5][0][1][0][3]
    except Exception:
        return None, lat, lon

def bearing_deg(lat1, lon1, lat2, lon2):
    dlon = math.radians(lon2 - lon1)
    y = math.sin(dlon) * math.cos(math.radians(lat2))
    x = math.cos(math.radians(lat1))*math.sin(math.radians(lat2)) - math.sin(math.radians(lat1))*math.cos(math.radians(lat2))*math.cos(dlon)
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0

SV_PROBES = [
    ("sv_01_south_fowler_hero.jpg",    40.42755, -86.90845, -14, 92),  # W Fowler Ave directly South looking North at Sanctuary gable!
    ("sv_02_sw_fowler_narthex.jpg",    40.42755, -86.90875, -12, 90),  # SW Fowler Ave looking NE at diagonal Narthex + Sanctuary!
    ("sv_03_se_fowler_corner.jpg",     40.42756, -86.90812, -14, 90),  # SE corner Fowler & Salisbury/Grant looking NW!
    ("sv_04_east_salisbury_side.jpg",  40.42785, -86.90808, -12, 92),  # East street looking West at full East Sanctuary flank!
    ("sv_05_ne_salisbury_rear.jpg",    40.42815, -86.90810, -12, 92),  # NE corner looking SW at North Sanctuary rear + East flank!
    ("sv_06_west_parking_side.jpg",    40.42785, -86.90888, -10, 90),  # West side looking East at teal West gable!
    ("sv_07_nw_rear_wing.jpg",         40.42818, -86.90878, -10, 90),  # NW corner looking SE at rear/north wing!
]
seen_pids = set()
sv_meta = []
for fn, qlat, qlon, pitch, fov in SV_PROBES:
    try:
        pid, plat, plon = find_pano(qlat, qlon)
        if not pid:
            print("No pano near", fn); continue
        yaw = bearing_deg(plat, plon, CLAT, CLON)
        u = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={yaw:.1f}&thumbfov={fov}"
        data = fetch(u, timeout=20)
        if len(data) > 15000:
            open(os.path.join(OUT, fn), "wb").write(data)
            sv_meta.append({"file": fn, "panoid": pid, "pano_lat": plat, "pano_lon": plon, "yaw": round(yaw, 1), "pitch": pitch, "bytes": len(data)})
            print(f"Saved {fn} (pid={pid}, yaw={yaw:.1f}°, {len(data):,} B)")
    except Exception as e:
        print(f"WARN {fn}: {e}")

with open(os.path.join(OUT, "sv_captures.json"), "w") as f:
    json.dump(sv_meta, f, indent=2)

# 5. Write SHA-256 source index
idx = {}
for fn in sorted(os.listdir(OUT)):
    p = os.path.join(OUT, fn)
    if os.path.isfile(p) and fn != "source_index.json":
        idx[fn] = {"bytes": os.path.getsize(p), "sha256": sha256_file(p)}
with open(os.path.join(OUT, "source_index.json"), "w") as f:
    json.dump({"building": BID, "centroid_wgs84": [CLAT, CLON], "sources": idx}, f, indent=2)
print(f"TOTAL VERIFIED OSLC SOURCES: {len(idx)}")
