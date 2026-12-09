import json, math, os, re, shutil, urllib.parse, urllib.request
from PIL import Image, ImageDraw

BID = "massing_house_301841330_f58ae87"
SRC_DIR = os.path.join("audit", BID, "second_pass", "sources")
os.makedirs(SRC_DIR, exist_ok=True)

ORIG_LAT = 40.4274
ORIG_LON = -86.9137
LAT_M = 111040.0
LON_M = 84810.60416539927

def ll_to_xy(lon, lat):
    return ((lon - ORIG_LON) * LON_M, (lat - ORIG_LAT) * LAT_M)

def xy_to_ll(x, y):
    return (ORIG_LON + x / LON_M, ORIG_LAT + y / LAT_M)

def fetch_url(url, out_path=None, timeout=30):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36",
        "Accept": "*/*",
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    if out_path:
        with open(out_path, "wb") as f:
            f.write(data)
    return data

# 1. Copy & parse authoritative Purdue GIS FID 758 (10-vertex ring)
legacy_gis = os.path.join("audit", "sigma_nu", "sources", "purdue_gis_fid_758.json")
local_gis = os.path.join(SRC_DIR, "purdue_gis_fid_758.json")
shutil.copy2(legacy_gis, local_gis)
for extra in ("beta_zeta_fall_2019_newsletter_page2_900.jpg",):
    src_e = os.path.join("audit", "sigma_nu", "sources", extra)
    if os.path.exists(src_e):
        shutil.copy2(src_e, os.path.join(SRC_DIR, extra))

gis = json.load(open(local_gis))
ring_ll = [(p[0], p[1]) for p in gis["geometry"]["rings"][0][:-1]]
ring_xy = [ll_to_xy(lo, la) for lo, la in ring_ll]
n = len(ring_xy)
print(f"Purdue GIS FID 758: {n} vertices, attrs={gis['attributes']['BLDG_ABBR']} {gis['attributes']['ADDRESS']} Extrution={gis['attributes']['Extrution']}ft")

edges = []
for i in range(n):
    x0, y0 = ring_xy[i]; x1, y1 = ring_xy[(i + 1) % n]
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    edges.append((i, L, ang, (x0, y0), (x1, y1)))
    print(f"  edge {i:02d}->{((i+1)%n):02d}: L={L:6.3f}m ang={ang:+7.2f}deg")

# Choose longest nearly-E-W edge as +u axis (ux > 0, v = (-uy, ux) points roughly North)
ew_edges = [e for e in edges if abs(math.cos(math.radians(e[2]))) > 0.7]
best_e = max(ew_edges, key=lambda e: e[1])
dx = best_e[4][0] - best_e[3][0]; dy = best_e[4][1] - best_e[3][1]
if dx < 0:
    dx, dy = -dx, -dy
L_b = math.hypot(dx, dy)
ux, uy = dx / L_b, dy / L_b
vx, vy = -uy, ux
theta_deg = math.degrees(math.atan2(uy, ux))
cx = sum(p[0] for p in ring_xy) / n
cy = sum(p[1] for p in ring_xy) / n
ring_uv = [((x - cx) * ux + (y - cy) * uy, (x - cx) * vx + (y - cy) * vy) for x, y in ring_xy]
clon, clat = xy_to_ll(cx, cy)

frame = {
    "bid": BID, "gis_fid": 758, "osm_way": 301841330,
    "address": "1301 Tower Dr, West Lafayette, IN 47906",
    "cx": cx, "cy": cy, "clon": clon, "clat": clat,
    "theta_deg": theta_deg, "ux": ux, "uy": uy, "vx": vx, "vy": vy,
    "ring_ll": ring_ll, "ring_xy": ring_xy, "ring_uv": ring_uv,
}
with open(os.path.join(SRC_DIR, "sn_fid758_frame.json"), "w") as f:
    json.dump(frame, f, indent=2)
print(f"FRAME: center=({cx:.3f},{cy:.3f}) ll=({clat:.6f},{clon:.6f}) theta={theta_deg:+.3f}deg")
for i, (u, v) in enumerate(ring_uv):
    print(f"  v{i:02d}: uv=({u:+7.3f}, {v:+7.3f})  xy=({ring_xy[i][0]:.3f}, {ring_xy[i][1]:.3f})")

# 2. Fetch 2018 Indiana 5-ft 3DEP LiDAR NDHM height grid over the footprint!
def point_in_poly(px, py, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside

ndhm_pts = []
u_min = min(p[0] for p in ring_uv); u_max = max(p[0] for p in ring_uv)
v_min = min(p[1] for p in ring_uv); v_max = max(p[1] for p in ring_uv)
for iu in range(13):
    for iv in range(13):
        u = u_min + (u_max - u_min) * iu / 12.0
        v = v_min + (v_max - v_min) * iv / 12.0
        if not point_in_poly(u, v, ring_uv):
            continue
        wx = cx + u * ux + v * vx
        wy = cy + u * uy + v * vy
        wlo, wla = xy_to_ll(wx, wy)
        try:
            q = (
                "https://gisdata.in.gov/server/rest/services/Hosted/NDHM_2018/ImageServer/identify"
                f"?geometry=%7B%22x%22%3A{wlo}%2C%22y%22%3A{wla}%2C%22spatialReference%22%3A%7B%22wkid%22%3A4326%7D%7D"
                "&geometryType=esriGeometryPoint&returnGeometry=false&returnCatalogItems=false&f=json"
            )
            d = json.loads(fetch_url(q, timeout=15))
            val = float(d.get("value", "nan"))
            if not math.isnan(val) and 0.0 <= val < 200.0:
                ndhm_pts.append({"u": round(u, 2), "v": round(v, 2), "h_ft": round(val, 2), "h_m": round(val * 0.3048, 3)})
        except Exception:
            pass

hs = sorted(p["h_m"] for p in ndhm_pts)
lidar_summary = {
    "service": "gisdata.in.gov Hosted/NDHM_2018 (feet -> meters)",
    "samples_inside_footprint": len(hs),
    "min_m": hs[0] if hs else None,
    "p25_m": hs[len(hs) // 4] if hs else None,
    "median_m": hs[len(hs) // 2] if hs else None,
    "p75_m": hs[3 * len(hs) // 4] if hs else None,
    "p90_m": hs[int(len(hs) * 0.9)] if hs else None,
    "max_m": hs[-1] if hs else None,
    "points": ndhm_pts,
}
with open(os.path.join(SRC_DIR, "lidar_2018_ndhm_sn_fid758.json"), "w") as f:
    json.dump(lidar_summary, f, indent=2)
print("LIDAR NDHM SUMMARY:", {k: v for k, v in lidar_summary.items() if k != "points"})

# 3. Fetch Esri World Imagery z20 & z19 + GIS overlay + 2023 Indiana IGIO 6-inch orthophoto!
def fetch_esri_patch(zoom, span_tiles, out_name, draw_overlay=False):
    n_t = 2 ** zoom
    tx_f = (clon + 180.0) / 360.0 * n_t
    lat_r = math.radians(clat)
    ty_f = (1.0 - math.log(math.tan(lat_r) + 1.0 / math.cos(lat_r)) / math.pi) / 2.0 * n_t
    tx0 = int(tx_f) - span_tiles // 2
    ty0 = int(ty_f) - span_tiles // 2
    canvas = Image.new("RGB", (span_tiles * 256, span_tiles * 256))
    for dx_i in range(span_tiles):
        for dy_i in range(span_tiles):
            url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{ty0 + dy_i}/{tx0 + dx_i}"
            tmp = os.path.join(SRC_DIR, "_tmp_tile.jpg")
            fetch_url(url, tmp)
            canvas.paste(Image.open(tmp), (dx_i * 256, dy_i * 256))
    if os.path.exists(os.path.join(SRC_DIR, "_tmp_tile.jpg")):
        os.remove(os.path.join(SRC_DIR, "_tmp_tile.jpg"))
    canvas.save(os.path.join(SRC_DIR, out_name), quality=95)
    if draw_overlay:
        dr = ImageDraw.Draw(canvas)
        pts_px = []
        for lo, la in ring_ll:
            px = ((lo + 180.0) / 360.0 * n_t - tx0) * 256.0
            lr = math.radians(la)
            py = ((1.0 - math.log(math.tan(lr) + 1.0 / math.cos(lr)) / math.pi) / 2.0 * n_t - ty0) * 256.0
            pts_px.append((px, py))
        dr.polygon(pts_px, outline=(255, 220, 0), width=3)
        for i, (px, py) in enumerate(pts_px):
            dr.ellipse((px - 5, py - 5, px + 5, py + 5), fill=(255, 60, 0))
            dr.text((px + 7, py - 7), f"v{i}", fill=(255, 255, 0))
        canvas.save(os.path.join(SRC_DIR, "gis_footprint_overlay_z20.jpg"), quality=95)

fetch_esri_patch(20, 3, "esri_z20_sn_aerial.jpg", draw_overlay=True)
fetch_esri_patch(19, 3, "esri_z19_sn_context.jpg", draw_overlay=False)
print("Saved Esri z20, z19 & GIS footprint overlay!")

pad_lo = 0.00055; pad_la = 0.00042
bbox = f"{clon - pad_lo},{clat - pad_la},{clon + pad_lo},{clat + pad_la}"
ortho_url = (
    "https://gisdata.in.gov/server/rest/services/Hosted/Indiana_2023_Orthophoto/ImageServer/exportImage"
    f"?bbox={bbox}&bboxSR=4326&size=1200,1200&imageSR=4326&format=png&f=image"
)
try:
    fetch_url(ortho_url, os.path.join(SRC_DIR, "indiana_2023_orthophoto_sn_crop.png"), timeout=30)
    print("Saved 2023 Indiana IGIO 6-inch orthophoto!")
except Exception as e:
    print("Ortho note:", e)

# 4. Discover real Google Street View panoramas around 1301 Tower Dr & fetch upward-pitched hero shots!
def discover_gsv(lat, lon, radius=65):
    u = f"https://maps.googleapis.com/maps/api/js/GeoPhotoService.SingleImageSearch?pb=!1m5!1sapiv3!5sUS!11m2!1m1!1b0!2m4!1m2!3d{lat}!4d{lon}!2d{radius}!3m10!2m2!1sen!2sUS!9m1!1e2!11m4!1m3!1e2!2b1!3e2!4m10!1e1!1e2!1e3!1e4!1e8!1e6!5m1!1e2!6m1!1e2&callback=_cb"
    txt = fetch_url(u, timeout=20).decode("utf-8", errors="ignore")
    m_id = re.search(r'"([A-Za-z0-9_-]{22})"', txt)
    m_ll = re.search(r'\[\s*null\s*,\s*null\s*,\s*(40\.\d+)\s*,\s*(-86\.\d+)\s*\]', txt)
    if not m_id:
        return None
    plat, plon = (float(m_ll.group(1)), float(m_ll.group(2))) if m_ll else (lat, lon)
    return (m_id.group(1), plat, plon)

def bearing_deg(la1, lo1, la2, lo2):
    dx_b = (lo2 - lo1) * LON_M
    dy_b = (la2 - la1) * LAT_M
    return (math.degrees(math.atan2(dx_b, dy_b)) + 360.0) % 360.0

probes = [
    ("north_center", clat + 0.00038, clon - 0.00010),
    ("nw_corner",    clat + 0.00032, clon - 0.00048),
    ("ne_corner",    clat + 0.00048, clon + 0.00035),
    ("west_road",    clat + 0.00005, clon - 0.00060),
    ("sw_road",      clat - 0.00028, clon - 0.00055),
    ("east_road",    clat + 0.00020, clon + 0.00055),
    ("se_road",      clat - 0.00032, clon + 0.00048),
    ("south_road",   clat - 0.00042, clon - 0.00005),
]
seen = {}
gsv_meta = []
for lbl, plat, plon in probes:
    try:
        res = discover_gsv(plat, plon)
        if not res:
            continue
        pid, la, lo = res
        if pid in seen:
            continue
        seen[pid] = lbl
        yaw = bearing_deg(la, lo, clat, clon)
        dist = math.hypot((lo - clon) * LON_M, (la - clat) * LAT_M)
        idx = len(gsv_meta) + 1
        fn = f"gsv_{idx:02d}_{lbl}.jpg"
        # Negative pitch tilts UP toward 3-story hilltop facade!
        url = f"https://streetviewpixels-pa.googleapis.com/v1/thumbnail?panoid={pid}&cb_client=maps_sv.tactile&w=1024&h=640&yaw={yaw:.1f}&pitch=-7&thumbfov=82"
        fetch_url(url, os.path.join(SRC_DIR, fn), timeout=25)
        gsv_meta.append({"file": fn, "panoid": pid, "lat": la, "lon": lo, "yaw": round(yaw, 1), "dist_m": round(dist, 1)})
        print(f"  GSV {fn}: panoid={pid} yaw={yaw:.1f} dist={dist:.1f}m")
    except Exception as e:
        print(f"  GSV probe {lbl} err: {e}")

with open(os.path.join(SRC_DIR, "gsv_manifest.json"), "w") as f:
    json.dump(gsv_meta, f, indent=2)
print(f"DONE! Total GSV views saved: {len(gsv_meta)}")
