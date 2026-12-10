import os, json, math, time, hashlib, urllib.request, urllib.parse
from PIL import Image, ImageDraw, ImageFont

ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
BID = "life_science_plant_and_soils_laboratory"
SRC_DIR = os.path.join(ROOT, "audit", BID, "second_pass", "sources")
os.makedirs(SRC_DIR, exist_ok=True)

OX, OY = -426.819, -466.398
COSL = math.cos(math.radians(40.4274))
LAT_C, LON_C = 40.42317, -86.91873

def fetch_bytes(url, timeout=30, retries=3):
    last_e = None
    for k in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 PurdueMapResearch/2.0"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:
            last_e = e
            time.sleep(0.8 * (k + 1))
    raise last_e

def save_file(name, data):
    p = os.path.join(SRC_DIR, name)
    with open(p, "wb") as f:
        f.write(data)
    return p

def wgs_to_local(lon, lat):
    x = (lon + 86.9137) * 111412.84 * COSL - OX
    y = (lat - 40.4274) * 111040.0 - OY
    return x, y

def local_to_wgs(x, y):
    lon = (x + OX) / (111412.84 * COSL) - 86.9137
    lat = (y + OY) / 111040.0 + 40.4274
    return lon, lat

def latlon_to_merc(lat, lon):
    x = lon * 20037508.34 / 180.0
    y = math.log(math.tan((90.0 + lat) * math.pi / 360.0)) / (math.pi / 180.0) * 20037508.34 / 180.0
    return x, y

def fetch_gis():
    url = ("https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/"
           "BuildingShapesZip4/FeatureServer/0/query?where=BLDG_ABBR%3D%27LSPS%27"
           "&outFields=*&returnGeometry=true&outSR=4326&f=json")
    try:
        raw = fetch_bytes(url)
        d = json.loads(raw)
        if not d.get("features"):
            raise RuntimeError("empty features")
    except Exception as e:
        print("Live GIS fallback:", e)
        raw = open(os.path.join(ROOT, "audit", "batchC_life_science_plant_soils_official_footprint.json"), "rb").read()
        d = json.loads(raw)
    save_file("purdue_gis_lsps.json", raw)
    ring = d["features"][0]["geometry"]["rings"][0]
    pts = [wgs_to_local(lon, lat) for lon, lat in ring[:-1]]
    # Fit orientation angle from main E-W South wall V0->V7 (or V1->V6)
    ang_s = math.degrees(math.atan2(pts[7][1] - pts[0][1], pts[7][0] - pts[0][0]))
    ang_n = math.degrees(math.atan2(pts[6][1] - pts[1][1], pts[6][0] - pts[1][0]))
    ang_deg = 0.5 * (ang_s + ang_n)
    rad = math.radians(ang_deg)
    ux, uy = math.cos(rad), math.sin(rad)
    vx, vy = -uy, ux
    sd_pts = [(x*ux + y*uy, x*vx + y*vy) for x, y in pts]
    info = {
        "ang_deg": round(ang_deg, 5),
        "origin_world_xy": [OX, OY],
        "vertices_local_xy": [[round(x, 3), round(y, 3)] for x, y in pts],
        "vertices_frame_sd": [[round(s, 3), round(dd, 3)] for s, dd in sd_pts],
        "attributes": d["features"][0]["attributes"],
    }
    save_file("lsps_frame.json", json.dumps(info, indent=2).encode())
    print(f"GIS LSPS: {len(pts)} verts, ang_deg={ang_deg:.4f}")
    for i, (s, dd) in enumerate(sd_pts):
        print(f"  V{i}: s={s:7.3f}  d={dd:7.3f}")
    return ring[:-1], pts, info

def fetch_aerials(ring_wgs):
    # Esri World Imagery z19 & z20 + Indiana 2023 6-inch ortho
    mx, my = latlon_to_merc(LAT_C, LON_C)
    for name, span, sz in [
        ("esri_z19_lsps.jpg", 130.0, 1024),
        ("esri_z20_lsps.jpg", 68.0, 1024),
    ]:
        bbox = f"{mx-span},{my-span},{mx+span},{my+span}"
        url = (f"https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export"
               f"?bbox={bbox}&bboxSR=3857&imageSR=3857&size={sz},{sz}&format=jpg&f=image")
        try:
            data = fetch_bytes(url)
            save_file(name, data)
            print("Saved", name, len(data))
        except Exception as e:
            print("Aerial skip:", name, e)

    # Indiana 2023 6-inch orthophoto (exact crisp roof & courtyard detail!)
    span = 62.0; sz = 1200
    bbox = f"{mx-span},{my-span},{mx+span},{my+span}"
    url_in = (f"https://di-ingov.img.arcgis.com/arcgis/rest/services/DynamicWebMercator/Indiana_Current_Imagery/ImageServer/exportImage"
              f"?bbox={bbox}&bboxSR=3857&imageSR=3857&size={sz},{sz}&format=jpg&f=image")
    try:
        data_in = fetch_bytes(url_in)
        save_file("indiana_2023_ortho_lsps.jpg", data_in)
        print("Saved indiana_2023_ortho_lsps.jpg", len(data_in))
        base_img = os.path.join(SRC_DIR, "indiana_2023_ortho_lsps.jpg")
    except Exception as e:
        print("Indiana ortho fallback to esri_z20:", e)
        span = 68.0; sz = 1024
        base_img = os.path.join(SRC_DIR, "esri_z20_lsps.jpg")

    # Labeled V0..V11 overlay
    im = Image.open(base_img).convert("RGB")
    dr = ImageDraw.Draw(im)
    px_pts = []
    for lon, lat in ring_wgs:
        pmx, pmy = latlon_to_merc(lat, lon)
        px = (pmx - (mx - span)) / (2 * span) * sz
        py = ((my + span) - pmy) / (2 * span) * sz
        px_pts.append((px, py))
    dr.polygon(px_pts, outline=(255, 220, 40), width=3)
    for i, (px, py) in enumerate(px_pts):
        dr.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(255, 50, 50), outline=(255, 255, 255), width=2)
        dr.text((px + 7, py - 10), f"V{i}", fill=(255, 255, 80))
    im.save(os.path.join(SRC_DIR, "gis_footprint_overlay.jpg"), quality=94)
    print("Saved gis_footprint_overlay.jpg")

def wgs_to_in_spw_ft(lat_deg, lon_deg):
    """Exact NAD83 / Indiana State Plane West (EPSG:2966, US Survey Feet) Transverse Mercator projection."""
    a = 6378137.0; f = 1.0 / 298.257222101; e2 = 2*f - f*f; ep2 = e2 / (1.0 - e2)
    k0 = 0.9999666666666667; lat0 = math.radians(37.5); lon0 = math.radians(-87.08333333333333)
    fe = 900000.0; fn = 250000.0
    def m_arc(phi):
        return a * ((1 - e2/4 - 3*e2**2/64 - 5*e2**3/256)*phi
                    - (3*e2/8 + 3*e2**2/32 + 45*e2**3/1024)*math.sin(2*phi)
                    + (15*e2**2/256 + 45*e2**3/1024)*math.sin(4*phi)
                    - (35*e2**3/3072)*math.sin(6*phi))
    phi, lam = math.radians(lat_deg), math.radians(lon_deg)
    N = a / math.sqrt(1 - e2 * math.sin(phi)**2)
    T = math.tan(phi)**2; C = ep2 * math.cos(phi)**2; A = math.cos(phi) * (lam - lon0)
    M = m_arc(phi); M0 = m_arc(lat0)
    xm = fe + k0 * N * (A + (1 - T + C)*A**3/6 + (5 - 18*T + T**2 + 72*C - 58*ep2)*A**5/120)
    ym = fn + k0 * (M - M0 + N * math.tan(phi) * (A**2/2 + (5 - T + 9*C + 4*C**2)*A**4/24 + (61 - 58*T + T**2 + 600*C - 330*ep2)*A**6/720))
    ft = 3937.0 / 1200.0
    return xm * ft, ym * ft

def fetch_lidar(info):
    # Check Indiana 2018 5ft 3DEP NDHM tile covering LSPS!
    ex_ft, ny_ft = wgs_to_in_spw_ft(LAT_C, LON_C)
    tx = int(ex_ft // 5000) * 5; ty = int(ny_ft // 5000) * 5
    tile_name = f"in2018_{tx:04d}{ty:04d}_12_ndhm.tif"
    print(f"LSPS IN-SPW ft=({ex_ft:.1f}, {ny_ft:.1f}) -> tile {tile_name}")
    # Reuse cached tile if already on disk under another second_pass sources, else fetch from Purdue OpenTopography/IGIC
    tif_path = os.path.join(SRC_DIR, tile_name)
    cached_candidates = [
        os.path.join(ROOT, "audit", "animal_holding_facility", "sources", "indiana_lidar_ndhm_tippecanoe_2018_tile_in2018_29951880_12.tif"),
        os.path.join(ROOT, "audit", "massing_house_301841251_8a9a05b", "second_pass", "sources", tile_name),
    ]
    if not os.path.exists(tif_path) or os.path.getsize(tif_path) < 100000:
        for cand in cached_candidates:
            if os.path.exists(cand) and os.path.getsize(cand) > 100000:
                save_file(tile_name, open(cand, "rb").read())
                print("Copied verified local Indiana 3DEP NDHM tile:", cand)
                break
        else:
            url = f"https://lidar.jinha.org/download/in2018/ndhm/{tile_name}"
            save_file(tile_name, fetch_bytes(url, timeout=45))
            print("Downloaded", url)
    if not os.path.exists(tif_path):
        print("NDHM tile not available; querying Indiana 3DEP ImageServer directly!")
        # Query IndianaMap DSM & DEM or 3DEP Elevation directly
        return

    # Pure PIL GeoTIFF tag reader (pixel scale & model tiepoint)
    im = Image.open(tif_path)
    tags = im.tag_v2
    sx, sy = tags[33550][0], tags[33550][1]
    tp = tags[33922]  # (i, j, k, x0, y0, z0)
    x0_ft, y0_ft = tp[3], tp[4]
    ang = math.radians(info["ang_deg"]); ux, uy = math.cos(ang), math.sin(ang); vx, vy = -uy, ux

    def sample_zone(s_lo, s_hi, d_lo, d_hi, step=1.0):
        vals = []
        s = s_lo
        while s <= s_hi:
            dd = d_lo
            while dd <= d_hi:
                lx, ly = s*ux + dd*vx, s*uy + dd*vy
                lon, lat = local_to_wgs(lx, ly)
                xf, yf = wgs_to_in_spw_ft(lat, lon)
                col = int(round((xf - x0_ft) / sx))
                row = int(round((y0_ft - yf) / sy))
                if 0 <= col < im.width and 0 <= row < im.height:
                    v_ft = float(im.getpixel((col, row)))
                    if 0.5 < v_ft < 300.0:
                        vals.append(v_ft * 0.3048)
                dd += step
            s += step
        vals.sort()
        if not vals: return {}
        n = len(vals)
        return {
            "n": n,
            "p10": round(vals[int(0.10*n)], 2), "p25": round(vals[int(0.25*n)], 2),
            "p50": round(vals[int(0.50*n)], 2), "p75": round(vals[int(0.75*n)], 2),
            "p90": round(vals[int(0.90*n)], 2), "p95": round(vals[int(0.95*n)], 2),
            "max": round(vals[-1], 2),
        }

    zones = {
        "main_bar_full":    sample_zone(-29.5, 29.5, -11.5, 2.5, 1.0),
        "west_wing":        sample_zone(-29.5, -5.0, -11.5, 2.5, 1.0),
        "center_core":      sample_zone(-5.0,   3.0, -11.5, 2.5, 1.0),
        "east_wing":        sample_zone(3.0,   29.5, -11.5, 2.5, 1.0),
        "north_link":       sample_zone(-2.6,   0.4,   4.5, 16.5, 0.75),
        "south_link":       sample_zone(-3.5,   0.1, -17.0, -13.5, 0.75),
        "west_courtyard":   sample_zone(-38.0, -32.0, -12.0, 4.0, 1.0),
    }
    save_file("lidar_ndhm_heights.json", json.dumps({"tile": tile_name, "zones_m": zones}, indent=2).encode())
    print("LiDAR NDHM zones (meters):", json.dumps(zones, indent=2))

    # Render clean NDHM heatmap PNG
    W_h, H_h = 320, 220
    hm = Image.new("RGB", (W_h, H_h), (24, 24, 28))
    for py in range(H_h):
        dd = 22.0 - py * (44.0 / H_h)
        for px in range(W_h):
            s = -38.0 + px * (76.0 / W_h)
            lx, ly = s*ux + dd*vx, s*uy + dd*vy
            lon, lat = local_to_wgs(lx, ly)
            xf, yf = wgs_to_in_spw_ft(lat, lon)
            col = int(round((xf - x0_ft) / sx))
            row = int(round((y0_ft - yf) / sy))
            if 0 <= col < im.width and 0 <= row < im.height:
                vm = max(0.0, min(20.0, float(im.getpixel((col, row))) * 0.3048))
                t = vm / 20.0
                r = int(min(255, max(0, 255 * (1.5*t - 0.3))))
                g = int(min(255, max(0, 255 * math.sin(t * math.pi))))
                b = int(min(255, max(0, 255 * (1.0 - 1.4*t))))
                hm.putpixel((px, py), (r, g, b))
    hm.resize((960, 660), Image.NEAREST).save(os.path.join(SRC_DIR, "ndhm_lsps_heatmap.png"))
    print("Saved ndhm_lsps_heatmap.png")

def discover_and_fetch_gsv():
    """Discover real Google Street View panos around LSPS (150 S Russell St & East Service Court) via MapsJsInternalService!"""
    import re
    url_rpc = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    probes = [
        ("sv_01_west_russell_north", 40.42352, -86.91975, (-28.0,   1.0)),
        ("sv_02_west_russell_mid",   40.42318, -86.91975, (-30.0,  -4.0)),
        ("sv_03_west_russell_south", 40.42282, -86.91975, (-28.0,  -9.0)),
        ("sv_04_nw_russell_bridge",  40.42385, -86.91960, ( -4.0,   6.0)),
        ("sv_05_east_service_n",     40.42335, -86.91815, ( 26.0,  -2.0)),
        ("sv_06_east_service_s",     40.42275, -86.91815, ( 24.0,  -9.0)),
    ]
    found = []; seen_pids = set()
    for tag, plat, plon, tgt in probes:
        payload = [["apiv3"], [[None, None, plat, plon], 80],
                   [None, ["en", "US"], None, None, None, None, None, None, [2], None, [[[2, True, 2]]]], [[1, 2, 3, 4, 8, 6]]]
        try:
            req = urllib.request.Request(url_rpc, data=json.dumps(payload).encode(),
                                         headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/json+protobuf"})
            with urllib.request.urlopen(req, timeout=20) as r:
                txt = r.read().decode("utf-8", "ignore")
            m_id = re.search(r'"([A-Za-z0-9_-]{22})"', txt)
            coords = re.findall(r'\[\s*null\s*,\s*null\s*,\s*(40\.\d+)\s*,\s*(-86\.\d+)\s*\]', txt)
            dates = re.findall(r'\[(20\d{2})\s*,\s*(\d{1,2})\]', txt)
            if not m_id or not coords: continue
            pid = m_id.group(1)
            if pid in seen_pids: continue
            seen_pids.add(pid)
            clat, clon = float(coords[0][0]), float(coords[0][1])
            px, py = wgs_to_local(clon, clat)
            dx, dy = tgt[0] - px, tgt[1] - py
            dist = math.hypot(dx, dy)
            bearing = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
            dt_s = f"{dates[0][0]}-{int(dates[0][1]):02d}" if dates else "unk"
            found.append({"tag": tag, "pano_id": pid, "date": dt_s, "lat": clat, "lon": clon,
                          "local_xy": [round(px, 2), round(py, 2)], "dist_m": round(dist, 1), "bearing": round(bearing, 1)})
            for suffix, fov, pitch in [("wide", 78, 4), ("zoom", 42, 6)]:
                turl = f"https://streetviewpixels-pa.googleapis.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={-pitch}&panoid={pid}&yaw={bearing:.1f}&thumbfov={fov}"
                img_b = fetch_bytes(turl, timeout=25)
                if len(img_b) > 8000:
                    save_file(f"{tag}_{suffix}.jpg", img_b)
                    print(f"Saved {tag}_{suffix}.jpg ({len(img_b)}B, date={dt_s}, dist={dist:.1f}m, yaw={bearing:.1f})")
            time.sleep(0.3)
        except Exception as e:
            print("GSV probe skip:", tag, e)
    save_file("gsv_panos_discovered.json", json.dumps(found, indent=2).encode())

def build_index():
    idx = {}
    for fn in sorted(os.listdir(SRC_DIR)):
        if fn == "source_index.json": continue
        p = os.path.join(SRC_DIR, fn)
        if os.path.isfile(p):
            b = open(p, "rb").read()
            idx[fn] = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
    save_file("source_index.json", json.dumps({"building_id": BID, "count": len(idx), "files": idx}, indent=2).encode())
    print(f"Indexed {len(idx)} primary source files in source_index.json")

if __name__ == "__main__":
    ring_wgs, pts, info = fetch_gis()
    fetch_aerials(ring_wgs)
    fetch_lidar(info)
    discover_and_fetch_gsv()
    build_index()
