import os, sys, json, math, time, hashlib, shutil, urllib.request, re
from io import BytesIO
from PIL import Image, ImageDraw

ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
BID = "massing_house_301841256_1cc7641"
SRC_DIR = os.path.join(ROOT, "audit", BID, "second_pass", "sources")
os.makedirs(SRC_DIR, exist_ok=True)

ORIG_WX, ORIG_WY = -1057.421769, 496.563548  # manifest placement_origin_xy_m (kind=detailed LOCAL coords!)
LON0, LAT0 = -86.9137, 40.4274
SX, SY = 84810.60416539927, 111040.0

def ll_to_local(lon, lat):
    return (lon - LON0) * SX - ORIG_WX, (lat - LAT0) * SY - ORIG_WY

def fetch_bytes(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

# 1. Copy official Purdue GIS FID 751 polygon + official 2023 chapter photo
fid_src = os.path.join(ROOT, "audit", "delta_upsilon", "official_fid_751_summary.json")
fid_data = json.load(open(fid_src))
shutil.copy2(fid_src, os.path.join(SRC_DIR, "purdue_gis_fid751.json"))
shutil.copy2(os.path.join(ROOT, "audit", "delta_upsilon", "official_du_house_2023.jpg"),
             os.path.join(SRC_DIR, "official_du_house_2023.jpg"))

ring_ll = fid_data["coordinates"][:-1]  # 9 unique vertices
ring_loc = [ll_to_local(lon, lat) for lon, lat in ring_ll]
area2 = sum(ring_loc[i][0]*ring_loc[(i+1)%len(ring_loc)][1] - ring_loc[(i+1)%len(ring_loc)][0]*ring_loc[i][1] for i in range(len(ring_loc)))
if area2 < 0:
    ring_ll = list(reversed(ring_ll))
    ring_loc = list(reversed(ring_loc))

cx_ll = sum(p[0] for p in ring_ll) / len(ring_ll)
cy_ll = sum(p[1] for p in ring_ll) / len(ring_ll)
print(f"FID 751: {len(ring_loc)} verts, area={abs(area2)*0.5:.2f} m2, center_ll=({cy_ll:.6f}, {cx_ll:.6f})")
for i, (lx, ly) in enumerate(ring_loc):
    nx, ny = ring_loc[(i+1)%len(ring_loc)]
    dx, dy = nx - lx, ny - ly
    print(f"  V{i}: ({lx:8.3f}, {ly:8.3f}) -> V{(i+1)%len(ring_loc)} len={math.hypot(dx, dy):6.3f}m ang={math.degrees(math.atan2(dy, dx)):7.2f}deg")

with open(os.path.join(SRC_DIR, "du_fid751_frame.json"), "w") as f:
    json.dump({
        "bid": BID, "fid": 751, "placement_origin_xy_m": [ORIG_WX, ORIG_WY],
        "center_latlon": [cy_ll, cx_ll], "area_m2": round(abs(area2) * 0.5, 3),
        "vertices_local": [[round(x, 4), round(y, 4)] for x, y in ring_loc],
        "vertices_lonlat": ring_ll,
    }, f, indent=2)

# 2. Fetch Esri World Imagery z19 & z20 aerials + labeled V0..V8 GIS overlay
def ll_to_tile(lat, lon, z):
    lat_r = math.radians(lat); n = 2 ** z
    return (lon + 180.0) / 360.0 * n, (1.0 - math.log(math.tan(lat_r) + 1.0 / math.cos(lat_r)) / math.pi) / 2.0 * n

def fetch_esri(z, name, draw_overlay=False):
    xt, yt = ll_to_tile(cy_ll, cx_ll, z)
    tx0, ty0 = int(xt) - 1, int(yt) - 1
    canvas = Image.new("RGB", (768, 768))
    for dx in range(3):
        for dy in range(3):
            url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty0+dy}/{tx0+dx}"
            try:
                tile = Image.open(BytesIO(fetch_bytes(url))).convert("RGB")
                canvas.paste(tile, (dx * 256, dy * 256))
            except Exception as e:
                print("Esri err:", z, dx, dy, e)
    canvas.save(os.path.join(SRC_DIR, name), quality=94)
    if draw_overlay:
        ov = canvas.copy(); dr = ImageDraw.Draw(ov)
        pts_px = [((ll_to_tile(lat, lon, z)[0] - tx0)*256.0, (ll_to_tile(lat, lon, z)[1] - ty0)*256.0) for lon, lat in ring_ll]
        dr.polygon(pts_px, outline=(255, 220, 40), width=3)
        for i, (px, py) in enumerate(pts_px):
            dr.ellipse([px-5, py-5, px+5, py+5], fill=(255, 40, 40), outline=(255, 255, 255), width=2)
            dr.text((px + 7, py - 8), f"V{i}", fill=(255, 255, 80))
        ov.save(os.path.join(SRC_DIR, f"gis_footprint_overlay_z{z}.jpg"), quality=94)
    print(f"Saved {name}")

fetch_esri(19, "esri_z19_du_aerial.jpg", False)
fetch_esri(20, "esri_z20_du_aerial.jpg", True)

# 3. 2018 Indiana 5-ft 3DEP LiDAR NDHM height extraction
def extract_lidar():
    try:
        import numpy as np, rasterio
        from pyproj import Transformer
        from matplotlib.path import Path as MplPath
    except Exception as e:
        print("LiDAR libs missing:", e); return
    tr = Transformer.from_crs("EPSG:4326", "EPSG:2966", always_xy=True)
    ex, ny = tr.transform(cx_ll, cy_ll)
    tx, ty = int(ex // 5000) * 5000, int(ny // 5000) * 5000
    tile_name = f"in2018_{tx//100:04d}{ty//100:04d}_12_ndhm.tif"
    print(f"Target LiDAR tile: {tile_name} (IN West ftUS: E={ex:.1f}, N={ny:.1f})")
    tif_path = os.path.join(SRC_DIR, tile_name)
    sn_cand = os.path.join(ROOT, "audit", "massing_house_301841330_f58ae87", "second_pass", "sources", tile_name)
    if os.path.exists(sn_cand) and not os.path.exists(tif_path):
        shutil.copy2(sn_cand, tif_path)
        print("Reused sibling LiDAR tile:", tile_name)
    elif not os.path.exists(tif_path):
        for url in [
            f"https://lidar.s3.amazonaws.com/2018/tippecanoe/ndhm/{tile_name}",
            f"https://indiana-lidar-2018.s3.amazonaws.com/ndhm/{tile_name}",
            f"https://gisdata.in.gov/data/lidar/2018/ndhm/{tile_name}",
        ]:
            try:
                data = fetch_bytes(url, timeout=45)
                if len(data) > 50000:
                    open(tif_path, "wb").write(data); print("Downloaded LiDAR:", url, len(data)); break
            except Exception as e:
                print("LiDAR URL miss:", url, e)
    if not os.path.exists(tif_path):
        return
    with rasterio.open(tif_path) as ds:
        ring_in = [tr.transform(lon, lat) for lon, lat in ring_ll]
        xs = [p[0] for p in ring_in]; ys = [p[1] for p in ring_in]
        pad = 25.0
        r0, c0 = ds.index(min(xs)-pad, max(ys)+pad)
        r1, c1 = ds.index(max(xs)+pad, min(ys)-pad)
        r0, r1 = max(0, min(r0, r1)), min(ds.height, max(r0, r1)+1)
        c0, c1 = max(0, min(c0, c1)), min(ds.width, max(c0, c1)+1)
        arr_m = ds.read(1)[r0:r1, c0:c1].astype(float) * 0.3048006096
        poly = MplPath(ring_in)
        inside_m, west_w, center_p, east_w = [], [], [], []
        for rr in range(arr_m.shape[0]):
            for cc in range(arr_m.shape[1]):
                px, py = ds.xy(r0 + rr, c0 + cc)
                if poly.contains_point((px, py)):
                    h = float(arr_m[rr, cc])
                    if h > 1.0:
                        inside_m.append(h)
                        lx_a = (px - ex) * 0.3048006096
                        if lx_a < -5.0: west_w.append(h)
                        elif lx_a > 5.0: east_w.append(h)
                        else: center_p.append(h)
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
                "west_wing_m": stats(west_w), "center_pav_m": stats(center_p), "east_wing_m": stats(east_w)}
        with open(os.path.join(SRC_DIR, "lidar_ndhm_heights.json"), "w") as f:
            json.dump(lres, f, indent=2)
        print("LIDAR STATS:", json.dumps(lres, indent=2))
        norm = np.clip(arr_m / 15.0, 0, 1)
        rgb = np.zeros((arr_m.shape[0], arr_m.shape[1], 3), dtype=np.uint8)
        rgb[..., 0] = (np.clip(norm * 2.0 - 0.5, 0, 1) * 255).astype(np.uint8)
        rgb[..., 1] = (np.clip(1.0 - np.abs(norm - 0.5) * 2.0, 0, 1) * 255).astype(np.uint8)
        rgb[..., 2] = (np.clip(1.0 - norm * 2.0, 0, 1) * 255).astype(np.uint8)
        im_h = Image.fromarray(rgb).resize((arr_m.shape[1]*10, arr_m.shape[0]*10), Image.NEAREST)
        dr = ImageDraw.Draw(im_h)
        p_px = [((ds.index(px, py)[1] - c0 + 0.5)*10, (ds.index(px, py)[0] - r0 + 0.5)*10) for px, py in ring_in]
        dr.polygon(p_px, outline=(255, 255, 255), width=3)
        im_h.save(os.path.join(SRC_DIR, "ndhm_du_heatmap.png"))

extract_lidar()

# 4. Discover & download Google Street View captures from ALL sides around 1300 W Stadium Ave
def find_pano(lat, lon, radius=60):
    url = (
        "https://maps.googleapis.com/maps/api/js/GeoPhotoService.SingleImageSearch"
        f"?pb=!1m5!1sapiv3!5sUS!11m2!1m1!1b0!2m4!1m2!3d{lat:.6f}!4d{lon:.6f}!2d{radius}!3m10!2m2!1sen!2sUS!9m1!1e2!11m4!1m3!1e2!2b1!3e2!4m10!1e1!1e2!1e3!1e4!1e8!1e6!5m1!1e2!6m1!1e2&callback=cb"
    )
    txt = fetch_bytes(url).decode("utf-8", errors="ignore")
    m = re.search(r'\["([A-Za-z0-9_-]{20,24})"\].*?\[null,null,(-?\d+\.\d+),(-?\d+\.\d+)\]', txt)
    if not m: return None
    pid, plat, plon = m.group(1), float(m.group(2)), float(m.group(3))
    dm = re.search(r'\[(\d{4}),(\d{1,2})\]', txt)
    dt = f"{dm.group(1)}-{int(dm.group(2)):02d}" if dm else "unk"
    return pid, plat, plon, dt

def bearing_deg(lat1, lon1, lat2, lon2):
    d_lon = math.radians(lon2 - lon1)
    y = math.sin(d_lon) * math.cos(math.radians(lat2))
    x = math.cos(math.radians(lat1))*math.sin(math.radians(lat2)) - math.sin(math.radians(lat1))*math.cos(math.radians(lat2))*math.cos(d_lon)
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0

probes = [
    ("gsv_01_south_front_center", 40.43146, -86.92616, 45),
    ("gsv_02_sw_oblique",         40.43146, -86.92662, 45),
    ("gsv_03_se_oblique",         40.43146, -86.92568, 45),
    ("gsv_04_east_side",          40.43185, -86.92542, 55),
    ("gsv_05_west_side",          40.43182, -86.92695, 55),
    ("gsv_06_north_rear",         40.43235, -86.92615, 70),
]
seen_pids = set()
gsv_meta = []
for tag, plat_q, plon_q, rad in probes:
    res = find_pano(plat_q, plon_q, radius=rad)
    if not res:
        print(f"No pano for {tag}"); continue
    pid, plat, plon, dt = res
    dist = math.hypot((plon - cx_ll) * SX, (plat - cy_ll) * SY)
    hdg = bearing_deg(plat, plon, cy_ll, cx_ll)
    if pid in seen_pids:
        print(f"Duplicate pano {pid} for {tag} (dist={dist:.1f}m)"); continue
    seen_pids.add(pid)
    for suf, fov, pitch in [("wide", 88, 7), ("zoom", 52, 8)]:
        fn = f"{tag}_{dt}_{suf}.jpg"
        u = f"https://streetviewpixels-pa.googleapis.com/v1/thumbnail?panoid={pid}&cb_client=maps_sv.tactile&w=1200&h=800&yaw={hdg:.1f}&pitch={-pitch}&thumbfov={fov}"
        try:
            b = fetch_bytes(u)
            if len(b) > 8000:
                open(os.path.join(SRC_DIR, fn), "wb").write(b)
                gsv_meta.append({"file": fn, "panoid": pid, "lat": plat, "lon": plon, "date": dt, "dist_m": round(dist, 1), "yaw": round(hdg, 1), "fov": fov})
                print(f"Saved {fn} ({len(b)} bytes, dist={dist:.1f}m, yaw={hdg:.1f})")
        except Exception as e:
            print("GSV err:", fn, e)

# 5. Build SHA-256 source index
idx = {"building_id": BID, "gsv_captures": gsv_meta, "files": []}
for fn in sorted(os.listdir(SRC_DIR)):
    if fn == "source_index.json": continue
    fp = os.path.join(SRC_DIR, fn)
    if os.path.isfile(fp):
        idx["files"].append({"file": fn, "bytes": os.path.getsize(fp), "sha256": hashlib.sha256(open(fp, "rb").read()).hexdigest()})
with open(os.path.join(SRC_DIR, "source_index.json"), "w") as f:
    json.dump(idx, f, indent=2)
print(f"DONE: {len(idx['files'])} indexed primary sources in {SRC_DIR}")
