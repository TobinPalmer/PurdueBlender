import json, math, os, urllib.request
import numpy as np
from PIL import Image

BID = "massing_house_1089876362_14ecd2c"
SRC_DIR = f"audit/{BID}/second_pass/sources"

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

# 1. Re-shoot best GSV panoids aimed UP at the hilltop house (pitch=11..15) so ENTIRE roof + ridge + chimney + facades show!
with open(f"{SRC_DIR}/gsv_panos_discovered.json") as f:
    panos = json.load(f)

shots = [
    # (panoid, tag, yaw_offset, pitch, fov)
    ("8Cpb58_q5b1EiHSTfANlng", "west_front_full",      0.0, 12, 34),
    ("8Cpb58_q5b1EiHSTfANlng", "west_front_upper",     0.0, 16, 22),
    ("aC_6ALmzmVMGONrCZda5bQ", "sw_oblique_full",      0.0, 11, 36),
    ("aC_6ALmzmVMGONrCZda5bQ", "sw_turret_entry",      1.5, 13, 22),
    ("FqaNknwYrzlUiw662HwDhA", "ssw_south_wing",       0.0, 10, 34),
    ("lVyQDZANnsUxpSpiie40hQ", "ssw_far_south_gable",  0.0, 10, 30),
    ("XJ3WUHCJMVL0elk68DEq_w", "nw_oblique_full",      0.0, 10, 38),
    ("XJ3WUHCJMVL0elk68DEq_w", "nw_gable_turret",     -1.5, 13, 24),
    ("rUDnnkuDZSDQIO0pJK4_0A", "wnw_front_full",       0.0, 10, 32),
    ("w9CvqoZpMs3YdGnbXL_Z3A", "north_gable_full",     0.0,  9, 34),
    ("O4eLo4DlA3iG64UPAFVTGw", "east_rear_check",      0.0, 10, 36),
]

pmap = {p["panoid"]: p for p in panos}
for pid, tag, dyaw, pitch, fov in shots:
    p = pmap.get(pid)
    if not p:
        continue
    yaw = (p["yaw_to_kdr"] + dyaw) % 360.0
    url = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={yaw:.1f}&thumbfov={fov}"
    fn = f"gsv_hero_{tag}_{p['date']}_p{pitch}_f{fov}.jpg"
    try:
        raw = fetch(url)
        with open(f"{SRC_DIR}/{fn}", "wb") as f:
            f.write(raw)
        print(f"SAVED {fn} ({len(raw)} B)")
    except Exception as e:
        print(f"FAIL {fn}: {e}")

# 2. Sample 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF directly across KDR FID 801 footprint!
ORIG_LAT = 40.4274; ORIG_LON = -86.9137
LAT_M = 111040.0; LON_M = 84810.60416539927
FT_TO_M = 0.3048006096012192

def xy_to_epsg2966(x, y):
    lat = ORIG_LAT + y / LAT_M
    lon = ORIG_LON + x / LON_M
    a = 6378137.0; f = 1.0 / 298.257222101; e2 = 2*f - f*f; ep2 = e2 / (1 - e2)
    lon0 = math.radians(-87.0 - 5.0/60.0); lat0 = math.radians(37.5); k0 = 1.0 - 1.0/30000.0
    def m_arc(phi):
        return a * ((1 - e2/4 - 3*e2**2/64 - 5*e2**3/256)*phi
                    - (3*e2/8 + 3*e2**2/32 + 45*e2**3/1024)*math.sin(2*phi)
                    + (15*e2**2/256 + 45*e2**3/1024)*math.sin(4*phi)
                    - (35*e2**3/3072)*math.sin(6*phi))
    phi = math.radians(lat); lam = math.radians(lon)
    N = a / math.sqrt(1 - e2 * math.sin(phi)**2)
    T = math.tan(phi)**2; C = ep2 * math.cos(phi)**2; A = math.cos(phi)*(lam - lon0)
    M = m_arc(phi); M0 = m_arc(lat0)
    xm = 900000.0 + k0 * N * (A + (1-T+C)*A**3/6 + (5-18*T+T**2+72*C-58*ep2)*A**5/120)
    ym = 250000.0 + k0 * (M - M0 + N*math.tan(phi)*(A**2/2 + (5-T+9*C+4*C**2)*A**4/24))
    return xm * 3937.0 / 1200.0, ym * 3937.0 / 1200.0

tif_path = f"{SRC_DIR}/in2018_29951885_12_ndhm.tif"
im = Image.open(tif_path)
arr = np.array(im, dtype=np.float32)
# Read GeoTIFF ModelPixelScaleTag (33550) & ModelTiepointTag (33922)
tags = im.tag_v2
scale = tags.get(33550)
tie = tags.get(33922)
print(f"NDHM shape={arr.shape}, scale={scale}, tie={tie}")
sx, sy = float(scale[0]), float(scale[1])
x0, y0 = float(tie[3]), float(tie[4])

def sample_ndhm_m(x, y):
    ef, nf = xy_to_epsg2966(x, y)
    col = int(round((ef - x0) / sx))
    row = int(round((y0 - nf) / sy))
    if 0 <= row < arr.shape[0] and 0 <= col < arr.shape[1]:
        v = float(arr[row, col])
        if -10.0 < v < 300.0:
            return v * FT_TO_M
    return None

# Sample fine grid across KDR footprint (X in [-101, -85], Y in [1005, 1036])
print("\n2018 3DEP LiDAR NDHM Elevation Map across KDR (meters AGL, rows=North->South, cols=West->East):")
xs = np.linspace(-100.5, -85.5, 11)
ys = np.linspace(1035.0, 1006.0, 16)
header = "  Y\\X  " + " ".join(f"{x:6.1f}" for x in xs)
print(header)
lidar_grid = []
for y in ys:
    vals = [sample_ndhm_m(x, y) for x in xs]
    lidar_grid.append({"y": round(float(y), 2), "vals_m": [round(v, 2) if v is not None else None for v in vals]})
    row_str = f"{y:6.1f} " + " ".join(f"{v:6.2f}" if v is not None else "   N/A" for v in vals)
    print(row_str)

# Zone statistics (ridge, west eave, east eave, NW turret, SW turret, South wing, North wing, Chimney, Front lawn)
zones = {
    "main_ridge_center":   (-93.8, -91.5, 1012.5, 1029.5),
    "chimney_area":        (-94.0, -91.8, 1020.0, 1023.0),
    "west_slope_dormers":  (-98.0, -95.0, 1015.5, 1026.5),
    "east_slope_dormers":  (-90.5, -87.0, 1013.0, 1029.0),
    "nw_turret":           (-99.7, -97.8, 1026.5, 1030.5),
    "sw_turret":           (-98.8, -96.8, 1011.5, 1015.5),
    "south_wing":          (-96.0, -89.5, 1006.5, 1010.5),
    "north_wing":          (-96.0, -89.5, 1031.5, 1034.0),
    "west_lawn_grade":     (-106.0, -101.0, 1015.0, 1027.0),
}
zstats = {}
for name, (x1, x2, y1, y2) in zones.items():
    pts = []
    for gx in np.linspace(x1, x2, 12):
        for gy in np.linspace(y1, y2, 12):
            v = sample_ndhm_m(gx, gy)
            if v is not None:
                pts.append(v)
    if pts:
        zstats[name] = {
            "n": len(pts),
            "min_m": round(float(np.min(pts)), 2),
            "p25_m": round(float(np.percentile(pts, 25)), 2),
            "median_m": round(float(np.median(pts)), 2),
            "p75_m": round(float(np.percentile(pts, 75)), 2),
            "p90_m": round(float(np.percentile(pts, 90)), 2),
            "max_m": round(float(np.max(pts)), 2),
        }
        print(f"ZONE {name:20s}: med={zstats[name]['median_m']:5.2f}m  p90={zstats[name]['p90_m']:5.2f}m  max={zstats[name]['max_m']:5.2f}m")

with open(f"{SRC_DIR}/lidar_2018_ndhm_kdr_fid801.json", "w") as f:
    json.dump({"tile": "in2018_29951885_12_ndhm.tif", "zones": zstats, "grid_x": [round(float(x), 2) for x in xs], "grid": lidar_grid}, f, indent=2)

# 3. Extract Kappa Delta Rho text from Hills & Dales NRHP PDF!
pdf_path = "audit/kappa_delta_rho/sources/hills_dales_national_register_nomination.pdf"
try:
    import subprocess
    txt = subprocess.check_output(["pdftotext", pdf_path, "-"], stderr=subprocess.DEVNULL).decode("utf-8", errors="ignore")
    matches = []
    lines = txt.splitlines()
    for i, ln in enumerate(lines):
        if any(k in ln.lower() for k in ("1134", "kappa delta rho", "kdr")):
            snippet = "\n".join(lines[max(0, i-4):min(len(lines), i+12)])
            matches.append((i, snippet))
    print(f"\nHills & Dales NRHP PDF matches ({len(matches)}):")
    for idx, sn in matches[:8]:
        print(f"--- line {idx} ---\n{sn}")
    with open(f"{SRC_DIR}/nrhp_hills_dales_kdr_excerpt.txt", "w") as f:
        for idx, sn in matches:
            f.write(f"=== line {idx} ===\n{sn}\n\n")
except Exception as e:
    print("pdftotext warn:", e)
