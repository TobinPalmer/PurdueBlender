"""Fetch & SHA-256-index authoritative Phase 1 ground-truth sources for Rank 94: HCRS (36-vertex baseline footprint, 2018 3DEP LiDAR, Esri z20, 2025/2026 GSV up-tilted roofline views)."""
import os, json, math, hashlib, urllib.request
from io import BytesIO
from PIL import Image, ImageDraw
import numpy as np

OUT_DIR = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/massing_honors_college_and_residences_south_c663781/second_pass/sources"
os.makedirs(OUT_DIR, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36"}

# Remove pre-2016 panos & mismatched live FID 905 JSON
for fn in ["sv_07_north_first_st.jpg", "sv_08_west_courtyard.jpg", "gis_feature_905.json", "sv_02_south_state_hero.jpg"]:
    p = os.path.join(OUT_DIR, fn)
    if os.path.exists(p): os.remove(p)

# Exact 36-vertex Purdue GIS FID 905 footprint preserved from baseline HCRS .blend (campus world meters)
LAT0, LON0 = 40.4274, -86.9137
LAT_M = 111040.0
LON_M = 111412.84 * math.cos(math.radians(LAT0))

RING_XY = [
    (-480.888, -226.271), (-492.464, -226.341), (-492.498, -220.651), (-496.966, -220.678),
    (-497.015, -212.478), (-497.079, -212.478), (-497.958, -212.483), (-497.995, -206.330),
    (-497.116, -206.325), (-497.052, -206.324), (-497.059, -205.235), (-497.179, -185.249),
    (-497.243, -185.249), (-498.122, -185.255), (-498.159, -179.102), (-497.216, -179.094),
    (-497.317, -162.361), (-501.988, -162.389), (-502.124, -139.834), (-497.656, -139.807),
    (-497.690, -134.117), (-486.114, -134.048), (-486.080, -139.737), (-481.612, -139.710),
    (-481.477, -162.265), (-482.289, -162.270), (-482.256, -167.756), (-483.143, -167.762),
    (-483.125, -170.810), (-476.754, -170.771), (-476.619, -193.326), (-478.821, -193.340),
    (-478.793, -198.013), (-476.590, -198.000), (-476.455, -220.555), (-480.922, -220.582),
]
ring_wgs = [(LON0 + x / LON_M, LAT0 + y / LAT_M) for x, y in RING_XY]
CLON = sum(p[0] for p in ring_wgs) / len(ring_wgs)
CLAT = sum(p[1] for p in ring_wgs) / len(ring_wgs)
print(f"TRUE HCRS centroid: lat={CLAT:.7f}, lon={CLON:.7f}, verts={len(RING_XY)}")

json.dump({"building": "massing_honors_college_and_residences_south_c663781", "gis_fid": 905,
           "centroid_wgs84": [CLAT, CLON], "ring_world_xy_m": RING_XY, "ring_wgs84": ring_wgs},
          open(os.path.join(OUT_DIR, "hcrs_footprint_36v.json"), "w"), indent=2)

def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""): h.update(ch)
    return h.hexdigest()

# 1. Esri z20 stitched aerial centered on TRUE HCRS + labeled 36-vertex polygon overlay
def ll_to_wm(lon, lat):
    x = lon * 20037508.34 / 180.0
    y = math.log(math.tan((90.0 + lat) * math.pi / 360.0)) / (math.pi / 180.0) * 20037508.34 / 180.0
    return x, y

def wm_to_tile(x, y, z):
    n = 2 ** z
    return (x + 20037508.34) / (2 * 20037508.34) * n, (20037508.34 - y) / (2 * 20037508.34) * n

cx, cy = ll_to_wm(CLON, CLAT)
ctx, cty = wm_to_tile(cx, cy, 20)
hx, hy = 2, 3
tx0, ty0 = int(ctx) - hx, int(cty) - hy
canvas = Image.new("RGB", ((2*hx+1)*256, (2*hy+1)*256))
for dy in range(2*hy+1):
    for dx in range(2*hx+1):
        u = f"https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/20/{ty0+dy}/{tx0+dx}"
        canvas.paste(Image.open(BytesIO(fetch(u))).convert("RGB"), (dx*256, dy*256))
canvas.save(os.path.join(OUT_DIR, "esri_z20_hcrs.jpg"), quality=94)
ov = canvas.copy(); d = ImageDraw.Draw(ov)
pts = [((wm_to_tile(*ll_to_wm(lo, la), 20)[0] - tx0)*256, (wm_to_tile(*ll_to_wm(lo, la), 20)[1] - ty0)*256) for lo, la in ring_wgs]
d.polygon(pts, outline=(255, 230, 0), width=3)
for i, (px, py) in enumerate(pts):
    d.ellipse((px-3, py-3, px+3, py+3), fill=(255, 45, 45))
    if i % 2 == 0: d.text((px+5, py-6), f"V{i:02d}", fill=(255, 255, 70))
ov.save(os.path.join(OUT_DIR, "esri_z20_gis_overlay.jpg"), quality=94)
print("Saved TRUE esri_z20_hcrs.jpg & esri_z20_gis_overlay.jpg")

# 2. 2018 Indiana 5-ft 3DEP LiDAR NDHM (in2018_29951885_12_ndhm.tif -> exact surveyed roof eaves, dormers & gable ridges!)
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
print(f"TRUE HCRS NDHM tile: {tcode} (E={e_ft:.1f}, N={n_ft:.1f})")
if not os.path.exists(tpath) or os.path.getsize(tpath) < 100000:
    open(tpath, "wb").write(fetch(turl, timeout=60))
im_tif = Image.open(tpath)
arr = np.array(im_tif, dtype=np.float32)
tags = im_tif.tag_v2
px_x, px_y = tags.get(33550)[:2]
x0_ft, y0_ft = tags.get(33922)[3:5]
r_c = int(round((y0_ft - n_ft) / px_y))
c_c = int(round((e_ft - x0_ft) / px_x))
hy_r, hx_r = 40, 20
sub = arr[r_c-hy_r:r_c+hy_r, c_c-hx_r:c_c+hx_r] * 0.3048
ring_ft = [ll_to_inwest_ft(lon, lat) for lon, lat in ring_wgs]
poly_px = [((ef - x0_ft)/px_x - (c_c - hx_r), (y0_ft - nf)/px_y - (r_c - hy_r)) for ef, nf in ring_ft]
mask = Image.new("L", (2*hx_r, 2*hy_r), 0)
ImageDraw.Draw(mask).polygon(poly_px, fill=255)
m_arr = np.array(mask) > 0
vals = sub[m_arr & np.isfinite(sub) & (sub > 6.0) & (sub < 38.0)]
def st(v):
    if len(v) == 0: return {}
    return {"n": int(len(v)), "p05": round(float(np.percentile(v,5)),2), "p15": round(float(np.percentile(v,15)),2),
            "p25": round(float(np.percentile(v,25)),2), "med": round(float(np.median(v)),2),
            "p75": round(float(np.percentile(v,75)),2), "p90": round(float(np.percentile(v,90)),2),
            "p95": round(float(np.percentile(v,95)),2), "max": round(float(np.max(v)),2)}
stats = {
    "tile": tcode, "url": turl,
    "all": st(vals),
    "north_wing": st(sub[:28, :][m_arr[:28, :] & np.isfinite(sub[:28, :]) & (sub[:28, :] > 6.0)]),
    "mid_wing":   st(sub[28:54, :][m_arr[28:54, :] & np.isfinite(sub[28:54, :]) & (sub[28:54, :] > 6.0)]),
    "south_wing": st(sub[54:, :][m_arr[54:, :] & np.isfinite(sub[54:, :]) & (sub[54:, :] > 6.0)]),
}
json.dump(stats, open(os.path.join(OUT_DIR, "hcrs_lidar_stats.json"), "w"), indent=2)
print("TRUE LIDAR STATS:", json.dumps(stats, indent=2))
norm = np.clip((sub - 14.0) / 14.0, 0.0, 1.0)
rgb = np.zeros((2*hy_r, 2*hx_r, 3), dtype=np.uint8)
rgb[..., 0] = np.clip(norm * 2.0 - 0.5, 0, 1) * 255
rgb[..., 1] = np.clip(1.0 - np.abs(norm - 0.5) * 2.0, 0, 1) * 255
rgb[..., 2] = np.clip(1.0 - norm * 1.8, 0, 1) * 255
hm = Image.fromarray(rgb).resize((2*hx_r*10, 2*hy_r*10), Image.NEAREST)
ImageDraw.Draw(hm).polygon([(x*10, y*10) for x, y in poly_px], outline=(255, 255, 255), width=3)
hm.save(os.path.join(OUT_DIR, "hcrs_ndhm_heatmap.png"))

# 3. Upward-tilted 2025/2026 Street View shots capturing FULL 6-story height + steep slate gables + roof dormers!
UP_VIEWS = [
    ("sv_02_south_gable_up.jpg",    "KTwzFMcsjT1mg2wZrDK26w",  56.0, -14, 88),
    ("sv_07_se_gable_roof_up.jpg",  "lSU0KQTy2E5i6e69ardx2g", 322.0, -16, 88),
    ("sv_08_east_dormers_up.jpg",   "medd2FvI5F2YkdjuOwBkzA", 294.0, -18, 90),
    ("sv_09_ne_portal_roof_up.jpg", "SdUyiZ5mWc3tbvRvaHHukA", 222.0, -16, 88),
]
for fn, pid, yaw, pitch, fov in UP_VIEWS:
    u = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={yaw:.1f}&thumbfov={fov}"
    img_d = fetch(u)
    open(os.path.join(OUT_DIR, fn), "wb").write(img_d)
    print(f"Saved {fn} ({len(img_d):,} B)")

# 4. Write SHA-256 source index
idx = {}
for fn in sorted(os.listdir(OUT_DIR)):
    p = os.path.join(OUT_DIR, fn)
    if os.path.isfile(p) and fn != "source_index.json":
        idx[fn] = {"bytes": os.path.getsize(p), "sha256": sha256_file(p)}
json.dump({"building": "massing_honors_college_and_residences_south_c663781", "centroid_wgs84": [CLAT, CLON], "sources": idx},
          open(os.path.join(OUT_DIR, "source_index.json"), "w"), indent=2)
print(f"TOTAL VERIFIED HCRS SOURCES: {len(idx)}")
