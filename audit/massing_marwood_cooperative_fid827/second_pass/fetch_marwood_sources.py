import os, json, math, shutil, hashlib, re, urllib.request
from io import BytesIO
from PIL import Image, ImageDraw

SRC_DIR = os.path.abspath(os.path.join("audit", "massing_marwood_cooperative_fid827", "second_pass", "sources"))
os.makedirs(SRC_DIR, exist_ok=True)
LEGACY_SRC = os.path.abspath(os.path.join("audit", "marwood_fid827", "sources"))

# 1. Copy verified GIS FID 827 JSON & official house photo into second_pass/sources/
for src_name, dst_name in [
    ("purdue_gis_fid827_2026-10-28_4326.json", "fid827_4326.json"),
    ("marwood_official_house_photo.jpg", "official_house_front_photo.jpg"),
    ("marwood_official_homepage_2026-10-28.html", "marwood_homepage.html"),
    ("marwood_official_about_2026-10-28.html", "marwood_about.html"),
]:
    sp = os.path.join(LEGACY_SRC, src_name)
    dp = os.path.join(SRC_DIR, dst_name)
    if os.path.exists(sp):
        shutil.copy2(sp, dp)

gis = json.load(open(os.path.join(SRC_DIR, "fid827_4326.json"), encoding="utf-8"))
ring = gis["features"][0]["geometry"]["rings"][0]
lons = [p[0] for p in ring[:-1]]
lats = [p[1] for p in ring[:-1]]
lon_c = sum(lons) / len(lons)
lat_c = sum(lats) / len(lats)
print(f"FID 827 centroid: lat={lat_c:.7f}, lon={lon_c:.7f}, verts={len(ring)-1}")

# Compute exact project campus XY coords for every GIS vertex
def lonlat_to_campus(lon, lat):
    x = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274))
    y = (lat - 40.4274) * 111040.0
    return x, y

pts_xy = [lonlat_to_campus(lon, lat) for lon, lat in ring[:-1]]
for idx, (x, y) in enumerate(pts_xy):
    nx, ny = pts_xy[(idx + 1) % len(pts_xy)]
    dx, dy = nx - x, ny - y
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx))
    print(f"  V{idx:02d}: ({x:.3f}, {y:.3f}) -> len={L:.3f} m, ang={ang:.2f} deg")

# 2. Stitch 3x3 Esri World Imagery z19 tiles centered on FID 827 + draw GIS polygon overlay!
def deg2tile_f(lat_deg, lon_deg, zoom):
    lat_rad = math.radians(lat_deg)
    n = 2.0 ** zoom
    xt = (lon_deg + 180.0) / 360.0 * n
    yt = (1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n
    return xt, yt

zoom = 19
xt_c, yt_c = deg2tile_f(lat_c, lon_c, zoom)
tx0, ty0 = int(xt_c), int(yt_c)
canvas = Image.new("RGB", (768, 768))
headers = {"User-Agent": "Mozilla/5.0"}
for dy in (-1, 0, 1):
    for dx in (-1, 0, 1):
        url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{ty0+dy}/{tx0+dx}"
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as r:
            tile = Image.open(BytesIO(r.read())).convert("RGB")
            canvas.paste(tile, ((dx + 1) * 256, (dy + 1) * 256))
canvas.save(os.path.join(SRC_DIR, "esri_aerial_marwood_z19.jpg"), quality=94)

# Crop centered tightly on Marwood + draw cyan GIS FID 827 ring overlay!
px_c = (xt_c - (tx0 - 1)) * 256.0
py_c = (yt_c - (ty0 - 1)) * 256.0
half = 170
box = (int(px_c - half), int(py_c - half), int(px_c + half), int(py_c + half))
crop = canvas.crop(box)
crop.save(os.path.join(SRC_DIR, "esri_aerial_marwood_crop.jpg"), quality=95)

ov = crop.copy()
draw = ImageDraw.Draw(ov)
poly_px = []
for lon, lat in ring:
    xt, yt = deg2tile_f(lat, lon, zoom)
    poly_px.append(((xt - (tx0 - 1)) * 256.0 - box[0], (yt - (ty0 - 1)) * 256.0 - box[1]))
draw.line(poly_px, fill=(0, 255, 255), width=2)
for i, (px, py) in enumerate(poly_px[:-1]):
    draw.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(255, 255, 0))
    draw.text((px + 4, py - 6), f"V{i}", fill=(255, 255, 0))
ov.save(os.path.join(SRC_DIR, "esri_aerial_gis_overlay.jpg"), quality=95)
print("Saved Esri z19 aerial + crop + GIS overlay.")

# 3. Extract any additional real photos from marwoodcooperative.org gallery / homepage HTML!
for page_url, fname in [
    ("https://www.marwoodcooperative.org/gallery", "marwood_gallery.html"),
]:
    try:
        req = urllib.request.Request(page_url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as r:
            html = r.read().decode("utf-8", errors="ignore")
        with open(os.path.join(SRC_DIR, fname), "w", encoding="utf-8") as f:
            f.write(html)
        print(f"Fetched {page_url}: {len(html)} bytes")
    except Exception as e:
        print(f"Gallery fetch warning: {e}")

all_html = ""
for fn in ("marwood_homepage.html", "marwood_about.html", "marwood_gallery.html"):
    p = os.path.join(SRC_DIR, fn)
    if os.path.exists(p):
        all_html += open(p, encoding="utf-8", errors="ignore").read()

urls = sorted(set(re.findall(r"https://static\.wixstatic\.com/media/[A-Za-z0-9_~-]+\.(?:jpg|jpeg|png)", all_html)))
print(f"Found {len(urls)} wixstatic media URLs:")
dl_idx = 0
for u in urls[:12]:
    if "d1c9c7_ac607255dd844d78aca331fe74bc8045" in u:
        continue
    try:
        req = urllib.request.Request(u, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as r:
            data = r.read()
        if len(data) < 25000:
            continue
        ext = os.path.splitext(u)[1].lower()
        dl_idx += 1
        out_p = os.path.join(SRC_DIR, f"gallery_{dl_idx:02d}{ext}")
        with open(out_p, "wb") as f:
            f.write(data)
        im = Image.open(BytesIO(data))
        print(f"  Saved gallery_{dl_idx:02d}{ext}: {im.size}, {len(data)} bytes ({u})")
        if dl_idx >= 6:
            break
    except Exception as e:
        print(f"  Skip {u}: {e}")

# 4. Query Indiana 2018 3DEP LiDAR DSM vs Bare-Earth DEM ImageServer for exact ridge/eave heights!
lidar_pts = {}
# Test IndianaMap / USGS Elevation Point Query Service for ground elevation + building roof DSM if available
try:
    epqs_url = f"https://epqs.nationalmap.gov/v1/json?x={lon_c}&y={lat_c}&wkid=4326&units=Meters"
    with urllib.request.urlopen(urllib.request.Request(epqs_url, headers=headers), timeout=15) as r:
        lidar_pts["usgs_epqs_bare_earth_m"] = json.loads(r.read().decode())
except Exception as e:
    lidar_pts["usgs_epqs_error"] = str(e)

# Query IndianaMap 2018 DSM & DEM ImageServers (standard Indiana statewide 5-ft LiDAR!)
for svc_name, base_url in [
    ("in2018_dsm", "https://gisdata.in.gov/server/rest/services/Hosted/DSM_2018/ImageServer/identify"),
    ("in2018_dem", "https://gisdata.in.gov/server/rest/services/Hosted/DEM_2018/ImageServer/identify"),
]:
    samples = []
    for label, lon, lat in [
        ("centroid", lon_c, lat_c),
        ("north_wing", lon_c + 0.00003, lat_c + 0.00009),
        ("south_wing", lon_c - 0.00005, lat_c - 0.00007),
        ("lawn_w", lon_c - 0.00022, lat_c),
    ]:
        try:
            q = f"{base_url}?geometry={lon},{lat}&geometryType=esriGeometryPoint&sr=4326&returnGeometry=false&returnCatalogItems=false&f=json"
            with urllib.request.urlopen(urllib.request.Request(q, headers=headers), timeout=15) as r:
                val = json.loads(r.read().decode())
            samples.append({"label": label, "lon": lon, "lat": lat, "value": val.get("value")})
        except Exception as e:
            samples.append({"label": label, "error": str(e)})
    lidar_pts[svc_name] = samples

with open(os.path.join(SRC_DIR, "lidar_elevation_samples.json"), "w", encoding="utf-8") as f:
    json.dump(lidar_pts, f, indent=2)
print("LiDAR check:", json.dumps(lidar_pts, indent=2)[:800])
