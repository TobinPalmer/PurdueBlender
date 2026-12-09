import json, math, os, re, urllib.request, urllib.parse
from PIL import Image, ImageDraw
import io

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
print(f"KDR Center: XY=({CX:.2f}, {CY:.2f}) -> LatLon=({CLAT:.6f}, {CLON:.6f})")

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

def fetch(url, data=None, headers=None, timeout=25):
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

# 1. Esri World Imagery z20 3x3 mosaic
def latlon_to_tile(lat, lon, z):
    n = 2 ** z
    xt = (lon + 180.0) / 360.0 * n
    lr = math.radians(lat)
    yt = (1.0 - math.log(math.tan(lr) + 1.0 / math.cos(lr)) / math.pi) / 2.0 * n
    return xt, yt

z = 20
xtf, ytf = latlon_to_tile(CLAT, CLON, z)
tx0, ty0 = int(xtf), int(ytf)
mosaic = Image.new("RGB", (768, 768))
for dx in (-1, 0, 1):
    for dy in (-1, 0, 1):
        u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty0+dy}/{tx0+dx}"
        raw = fetch(u)
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        mosaic.paste(im, ((dx + 1) * 256, (dy + 1) * 256))
mosaic.save(f"{SRC_DIR}/esri_world_imagery_fid801_z20_mosaic.jpg", quality=95)
print("Saved esri_world_imagery_fid801_z20_mosaic.jpg")

# Also zoom 19 context
z19 = 19
x19, y19 = latlon_to_tile(CLAT, CLON, z19)
tx19, ty19 = int(x19), int(y19)
m19 = Image.new("RGB", (768, 768))
for dx in (-1, 0, 1):
    for dy in (-1, 0, 1):
        u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z19}/{ty19+dy}/{tx19+dx}"
        im = Image.open(io.BytesIO(fetch(u))).convert("RGB")
        m19.paste(im, ((dx + 1) * 256, (dy + 1) * 256))
m19.save(f"{SRC_DIR}/esri_world_imagery_fid801_z19_context.jpg", quality=95)
print("Saved esri_world_imagery_fid801_z19_context.jpg")

# 2. OSM Overpass for way 1089876362
try:
    q = "[out:json];way(1089876362);(._;>;);out body;"
    osm_raw = fetch("https://overpass-api.de/api/interpreter", data=urllib.parse.urlencode({"data": q}).encode())
    with open(f"{SRC_DIR}/osm_way_1089876362.json", "wb") as f:
        f.write(osm_raw)
    oj = json.loads(osm_raw)
    for el in oj.get("elements", []):
        if el.get("type") == "way":
            print("OSM way tags:", el.get("tags"))
except Exception as e:
    print("OSM fetch warn:", e)

# 3. IndianaMap 2018 3DEP LiDAR DSM & DTM height query!
def query_lidar_grid(service_url, lats, lons):
    vals = []
    for la in lats:
        row = []
        for lo in lons:
            params = urllib.parse.urlencode({
                "geometry": json.dumps({"x": lo, "y": la, "spatialReference": {"wkid": 4326}}),
                "geometryType": "esriGeometryPoint",
                "returnGeometry": "false",
                "returnCatalogItems": "false",
                "f": "json",
            })
            try:
                res = json.loads(fetch(f"{service_url}/identify?{params}", timeout=15))
                v = res.get("value")
                row.append(float(v) if v not in (None, "NoData") else None)
            except Exception:
                row.append(None)
        vals.append(row)
    return vals

# Test IndianaMap DSM & DEM ImageServers (feet or meters; inspect service metadata!)
for tag, svc in [
    ("dsm_2018", "https://gisdata.in.gov/server/rest/services/Hosted/DSM_2016_2020_5ft/ImageServer"),
    ("dem_2018", "https://gisdata.in.gov/server/rest/services/Hosted/DEM_2016_2020_5ft/ImageServer"),
    ("usgs_dsm", "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer"),
]:
    try:
        meta = json.loads(fetch(f"{svc}?f=json", timeout=12))
        print(f"LIDAR SVC {tag}: name={meta.get('name')} units={meta.get('spatialReference')} px=({meta.get('pixelSizeX')},{meta.get('pixelSizeY')})")
    except Exception as e:
        print(f"LIDAR SVC {tag} unavailable: {e}")

# 4. Google Street View Panoid Discovery around KDR (Northwestern Ave is WEST or EAST? Check!)
def discover_gsv(lat, lon, radius=55):
    url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = [
        ["apiv3"],
        [[None, None, lat, lon], radius],
        [None, ["en", "US"], None, None, None, None, None, None, None, None, [1]],
        [[1, 2, 3, 4, 8, 6]],
    ]
    raw = fetch(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json+protobuf"},
        timeout=15,
    ).decode("utf-8", errors="ignore")
    # Parse panoid + lat + lon + date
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

# Probe ring of points around KDR (center XY = -92.84, 1020.24)
# Note: Northwestern Ave runs ~NNW-SSE just WEST of KDR (check offsets in all directions!)
probes = [
    ("W_front",   CX - 25, CY),
    ("WNW_front", CX - 22, CY + 15),
    ("WSW_front", CX - 22, CY - 15),
    ("NW_far",    CX - 28, CY + 30),
    ("SW_far",    CX - 28, CY - 30),
    ("N_side",    CX,      CY + 28),
    ("S_side",    CX,      CY - 28),
    ("E_back",    CX + 25, CY),
    ("NE_back",   CX + 22, CY + 20),
    ("SE_back",   CX + 22, CY - 20),
    ("E_alley",   CX + 45, CY),
    ("S_st",      CX - 15, CY - 45),
    ("N_st",      CX - 15, CY + 45),
]
panos = {}
for lbl, px, py in probes:
    la, lo = xy_to_latlon(px, py)
    info = discover_gsv(la, lo, radius=45)
    if info:
        pid = info["panoid"]
        px2, py2 = latlon_to_xy(info["lat"], info["lon"])
        dx, dy = CX - px2, CY - py2
        dist = math.hypot(dx, dy)
        # Yaw from pano looking at KDR center: 0=North (+Y), 90=East (+X)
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

# Download images from each unique panoid within 80m looking directly at KDR!
saved = []
for idx, (pid, inf) in enumerate(sorted(panos.items(), key=lambda kv: kv[1]["dist_m"])):
    if inf["dist_m"] > 85:
        continue
    yaw = inf["yaw_to_kdr"]
    fov = 62 if inf["dist_m"] < 28 else (50 if inf["dist_m"] < 45 else 38)
    pitch = 6 if inf["dist_m"] < 28 else 4
    url = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={yaw}&thumbfov={fov}"
    fn = f"gsv_{idx+1:02d}_{inf['probes'][0]}_{inf['date']}_d{int(inf['dist_m'])}m_y{int(yaw)}.jpg"
    try:
        raw = fetch(url, timeout=20)
        if len(raw) > 5000:
            with open(f"{SRC_DIR}/{fn}", "wb") as f:
                f.write(raw)
            saved.append(fn)
            print(f"  SAVED {fn} ({len(raw)} B)")
    except Exception as e:
        print(f"  FAIL {fn}: {e}")
print(f"Done. Saved {len(saved)} GSV views.")
