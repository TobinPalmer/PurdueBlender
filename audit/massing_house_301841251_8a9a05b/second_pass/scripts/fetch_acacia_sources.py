import os, re, json, math, shutil, hashlib, urllib.request
from io import BytesIO
from PIL import Image, ImageDraw
import numpy as np

ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
BID = "massing_house_301841251_8a9a05b"
SRC_DIR = os.path.join(ROOT, "audit", BID, "second_pass", "sources")
OLD_SRC = os.path.join(ROOT, "audit", "acacia", "sources")
os.makedirs(SRC_DIR, exist_ok=True)

# Exact Purdue Campus <-> WGS84 Transform & Acacia placement origin from modular/manifest.json
LON0, LAT0 = -86.9137, 40.4274
SX, SY = 84810.60416539927, 111040.0
OX, OY = -325.72923278808594, 363.0310821533203

def wgs_to_campus(lon, lat): return ((lon - LON0) * SX, (lat - LAT0) * SY)
def campus_to_wgs(x, y): return (LON0 + x / SX, LAT0 + y / SY)
def sha256_bytes(b): return hashlib.sha256(b).hexdigest()

def fetch_bytes(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def save_file(name, data):
    p = os.path.join(SRC_DIR, name)
    with open(p, "wb") as f: f.write(data)
    return p, sha256_bytes(data), len(data)

def lonlat_to_tile_px(lon, lat, z):
    n = 2 ** z
    x = (lon + 180.0) / 360.0 * n
    lr = math.radians(lat)
    y = (1.0 - math.asinh(math.tan(lr)) / math.pi) / 2.0 * n
    return x, y

def fetch_esri_patch(cx, cy, z=20, half_tiles=2):
    clon, clat = campus_to_wgs(cx, cy)
    tx, ty = lonlat_to_tile_px(clon, clat, z)
    itx, ity = int(tx), int(ty)
    grid = 2 * half_tiles + 1
    canvas = Image.new("RGB", (grid * 256, grid * 256))
    for dy in range(-half_tiles, half_tiles + 1):
        for dx in range(-half_tiles, half_tiles + 1):
            u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ity+dy}/{itx+dx}"
            tile = Image.open(BytesIO(fetch_bytes(u))).convert("RGB")
            canvas.paste(tile, ((dx + half_tiles) * 256, (dy + half_tiles) * 256))
    px_c = int((tx - (itx - half_tiles)) * 256)
    py_c = int((ty - (ity - half_tiles)) * 256)
    hw = 380
    return canvas.crop((px_c - hw, py_c - hw, px_c + hw, py_c + hw)), (itx - half_tiles, ity - half_tiles, px_c - hw, py_c - hw, z)

def find_gsv_pano(lat, lon, rad=45):
    u = f"https://maps.googleapis.com/maps/api/js/GeoPhotoService.SingleImageSearch?pb=!1m5!1sapiv3!5sUS!11m2!1m1!1b0!2m4!1m2!3d{lat:.6f}!4d{lon:.6f}!2d{rad}!3m10!2m2!1sen!2sUS!9m1!1e2!11m4!1m3!1e2!2b1!3e2!4m10!1e1!1e2!1e3!1e4!1e8!1e6!5m1!1e2!6m1!1e2&callback=cb"
    txt = fetch_bytes(u).decode("utf-8", errors="ignore")
    pids = re.findall(r'"([A-Za-z0-9_-]{22})"', txt)
    coords = re.findall(r'\[null,null,(40\.\d+),(-86\.\d+)\]', txt)
    if pids and coords:
        return pids[0], float(coords[0][0]), float(coords[0][1])
    return None

def sample_ndhm_pil(tif_path, ring_wgs):
    """Sample Indiana State Plane West (EPSG:2966, US survey ft) 5-ft NDHM GeoTIFF directly using PIL + exact Transverse Mercator."""
    # Exact Indiana State Plane West NAD83 (ftUS) -> lon0=-87.0833333333, lat0=37.5, k0=0.9999666667, E0=2952750.0 ftUS
    im = Image.open(tif_path)
    tags = im.tag_v2
    sx, sy = tags[33550][0], tags[33550][1]
    _, _, _, x0, y0, _ = tags[33922]
    arr = np.array(im, dtype=np.float32)

    def wgs_to_in_spw_ft(lon, lat):
        a = 6378137.0; f = 1 / 298.257222101; e2 = 2*f - f*f; ep2 = e2 / (1 - e2)
        k0 = 1.0 - 1.0 / 30000.0; lon0 = math.radians(-87.08333333333333); lat0 = math.radians(37.5)
        phi = math.radians(lat); lam = math.radians(lon)
        def M(p):
            return a * ((1 - e2/4 - 3*e2**2/64 - 5*e2**3/256)*p - (3*e2/8 + 3*e2**2/32 + 45*e2**3/1024)*math.sin(2*p)
                        + (15*e2**2/256 + 45*e2**3/1024)*math.sin(4*p) - (35*e2**3/3072)*math.sin(6*p))
        N = a / math.sqrt(1 - e2 * math.sin(phi)**2)
        T = math.tan(phi)**2; C = ep2 * math.cos(phi)**2; A = math.cos(phi) * (lam - lon0)
        E_m = 900000.0 + k0 * N * (A + (1 - T + C)*A**3/6 + (5 - 18*T + T**2 + 72*C - 58*ep2)*A**5/120)
        N_m = 250000.0 + k0 * (M(phi) - M(lat0) + N * math.tan(phi) * (A**2/2 + (5 - T + 9*C + 4*C**2)*A**4/24))
        ft_per_m = 3937.0 / 1200.0
        return E_m * ft_per_m, N_m * ft_per_m

    pts_ft = [wgs_to_in_spw_ft(lon, lat) for lon, lat in ring_wgs]
    cols = [(e - x0) / sx for e, _ in pts_ft]
    rows = [(y0 - n) / sy for _, n in pts_ft]
    c0, c1 = max(0, int(min(cols)) - 6), min(arr.shape[1], int(max(cols)) + 7)
    r0, r1 = max(0, int(min(rows)) - 6), min(arr.shape[0], int(max(rows)) + 7)
    sub = arr[r0:r1, c0:c1] * 0.3048
    # Point-in-polygon over sub
    poly = list(zip(cols, rows))
    def pip(x, y):
        inside = False; n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]; x2, y2 = poly[(i+1) % n]
            if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1):
                inside = not inside
        return inside
    vals = []
    for rr in range(r0, r1):
        for cc in range(c0, c1):
            v = float(arr[rr, cc]) * 0.3048
            if 0.5 < v < 40.0 and pip(cc + 0.5, rr + 0.5):
                vals.append(v)
    return vals, sub, (c0, r0, cols, rows)

def main():
    index = []
    # 1. Query Purdue GIS FeatureServer for Acacia (BLDG_ABBR='SOA', 608 Waldron St, legacy FID 791!)
    gis_url = "https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=BLDG_ABBR%3D%27SOA%27&outFields=*&returnGeometry=true&outSR=4326&f=pjson"
    gis_raw = fetch_bytes(gis_url)
    gj = json.loads(gis_raw.decode("utf-8"))
    if not gj.get("features"):
        gis_raw = open(os.path.join(OLD_SRC, "purdue_gis_fid791_2026-10-26_wgs84.json"), "rb").read()
        gj = json.loads(gis_raw.decode("utf-8"))
    _, h, sz = save_file("purdue_gis_fid791.json", gis_raw)
    index.append({"file": "purdue_gis_fid791.json", "sha256": h, "bytes": sz, "source": gis_url})
    feat = gj["features"][0]
    props = feat["attributes"]
    ring_wgs = feat["geometry"]["rings"][0][:-1]
    ring_world = [wgs_to_campus(lon, lat) for lon, lat in ring_wgs]
    ring_local = [(round(x - OX, 4), round(y - OY, 4)) for x, y in ring_world]
    cx_w = sum(x for x, _ in ring_world) / len(ring_world)
    cy_w = sum(y for _, y in ring_world) / len(ring_world)
    frame_info = {
        "fid": 791, "attributes": {k: props[k] for k in ("FID", "BLDG_ABBR", "BUILDING_N", "ADDRESS", "OWNER", "Shape__Area") if k in props},
        "placement_origin_xy_m": [OX, OY],
        "centroid_world_xy": [round(cx_w, 3), round(cy_w, 3)],
        "centroid_wgs84": [round(c, 7) for c in campus_to_wgs(cx_w, cy_w)],
        "ring_local_xy": ring_local,
        "local_x_range": [min(p[0] for p in ring_local), max(p[0] for p in ring_local)],
        "local_y_range": [min(p[1] for p in ring_local), max(p[1] for p in ring_local)],
    }
    raw = json.dumps(frame_info, indent=2).encode()
    _, h, sz = save_file("acacia_fid791_frame.json", raw)
    index.append({"file": "acacia_fid791_frame.json", "sha256": h, "bytes": sz, "source": "derived from Purdue GIS FID 791"})
    print(f"FID 791: {props.get('BUILDING_N')} ({props.get('BLDG_ABBR')}) @ {props.get('ADDRESS')} | n={len(ring_local)} local_X={frame_info['local_x_range']} local_Y={frame_info['local_y_range']}")
    for i, (lx, ly) in enumerate(ring_local):
        print(f"  V{i:02d}: ({lx:8.4f}, {ly:8.4f})")

    # 2. Esri z19 & z20 aerials + labeled V0..V13 GIS footprint overlay!
    for z in (19, 20):
        img, meta = fetch_esri_patch(cx_w, cy_w, z=z, half_tiles=2)
        buf = BytesIO(); img.save(buf, format="JPEG", quality=93)
        _, h, sz = save_file(f"esri_z{z}_acacia_aerial.jpg", buf.getvalue())
        index.append({"file": f"esri_z{z}_acacia_aerial.jpg", "sha256": h, "bytes": sz, "source": f"Esri World_Imagery z={z}"})
        if z == 20:
            ov = img.copy(); dr = ImageDraw.Draw(ov)
            t0x, t0y, x_off, y_off, _ = meta
            pts = []
            for xw, yw in ring_world:
                lon, lat = campus_to_wgs(xw, yw)
                tx, ty = lonlat_to_tile_px(lon, lat, z)
                pts.append(((tx - t0x) * 256 - x_off, (ty - t0y) * 256 - y_off))
            dr.polygon(pts, outline=(255, 220, 40), width=3)
            for i, (px, py) in enumerate(pts):
                dr.ellipse([px-4, py-4, px+4, py+4], fill=(255, 60, 40))
                dr.text((px+5, py-8), f"V{i}", fill=(255, 255, 80))
            buf = BytesIO(); ov.save(buf, format="JPEG", quality=93)
            _, h, sz = save_file("gis_footprint_overlay_z20.jpg", buf.getvalue())
            index.append({"file": "gis_footprint_overlay_z20.jpg", "sha256": h, "bytes": sz, "source": "Esri z20 + FID 791 overlay"})

    # 3. 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF (already saved in SRC_DIR!)
    ndhm_local = os.path.join(SRC_DIR, "in2018_29951885_12_ndhm.tif")
    ndhm_url = "https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/in2018_29951885_12_ndhm.tif"
    if not os.path.exists(ndhm_local):
        nd_bytes = fetch_bytes(ndhm_url)
        _, h, sz = save_file("in2018_29951885_12_ndhm.tif", nd_bytes)
    else:
        nd_bytes = open(ndhm_local, "rb").read()
        h, sz = sha256_bytes(nd_bytes), len(nd_bytes)
    index.append({"file": "in2018_29951885_12_ndhm.tif", "sha256": h, "bytes": sz, "source": ndhm_url})

    vals, sub, _ = sample_ndhm_pil(ndhm_local, ring_wgs)
    if vals:
        stats = {
            "n_samples": len(vals),
            "p25_m": round(float(np.percentile(vals, 25)), 2),
            "p50_m": round(float(np.percentile(vals, 50)), 2),
            "p75_m": round(float(np.percentile(vals, 75)), 2),
            "p90_m": round(float(np.percentile(vals, 90)), 2),
            "p95_m": round(float(np.percentile(vals, 95)), 2),
            "max_m": round(float(np.max(vals)), 2),
        }
        raw_s = json.dumps(stats, indent=2).encode()
        _, h, sz = save_file("lidar_ndhm_heights.json", raw_s)
        index.append({"file": "lidar_ndhm_heights.json", "sha256": h, "bytes": sz, "source": "2018 5ft NDHM over FID 791"})
        print("LIDAR HEIGHTS (m):", stats)
        hm = np.clip(np.nan_to_num(sub, nan=0.0) / 16.0, 0, 1)
        rgb = np.stack([np.clip(hm*2.2,0,1), np.clip(1.5-abs(hm-0.5)*3,0,1), np.clip(1-hm*2,0,1)], axis=-1)
        im_hm = Image.fromarray((rgb * 255).astype(np.uint8)).resize((512, 512), Image.NEAREST)
        buf = BytesIO(); im_hm.save(buf, format="PNG")
        _, h, sz = save_file("ndhm_acacia_heatmap.png", buf.getvalue())
        index.append({"file": "ndhm_acacia_heatmap.png", "sha256": h, "bytes": sz, "source": "2018 5ft NDHM heatmap"})

    # 4. Real Google Street View panos along Waldron Street (West/SW/NW) & Tower/5th St (South/East)!
    probes = [
        ("waldron_west", cx_w - 22, cy_w - 2),
        ("waldron_sw",   cx_w - 22, cy_w - 22),
        ("waldron_nw",   cx_w - 22, cy_w + 18),
        ("south_road",   cx_w + 2,  cy_w - 28),
    ]
    panos = {}; seen = set()
    for tag, px, py in probes:
        lon, lat = campus_to_wgs(px, py)
        res = find_gsv_pano(lat, lon, rad=45)
        if res and res[0] not in seen:
            pid, plat, plon = res; seen.add(pid)
            px_c, py_c = wgs_to_campus(plon, plat)
            panos[tag] = {"panoid": pid, "lat": plat, "lon": plon, "campus_xy": [round(px_c,2), round(py_c,2)]}
            print(f"GSV {tag}: {pid} @ ({plat:.6f}, {plon:.6f}) local=({px_c-OX:.1f}, {py_c-OY:.1f})")
    raw_p = json.dumps(panos, indent=2).encode()
    _, h, sz = save_file("gsv_panos_discovered.json", raw_p)
    index.append({"file": "gsv_panos_discovered.json", "sha256": h, "bytes": sz, "source": "Google GeoPhotoService"})

    for i, (tag, info) in enumerate(panos.items(), 1):
        pid = info["panoid"]
        pano = Image.new("RGB", (4 * 512, 2 * 512))
        for ry in range(2):
            for rx in range(4):
                u = f"https://streetviewpixels-pa.googleapis.com/v1/tile?cb_client=maps_sv.tactile&panoid={pid}&x={rx}&y={ry}&zoom=2&nbt=1&fover=2"
                try:
                    t = Image.open(BytesIO(fetch_bytes(u))).convert("RGB")
                    pano.paste(t, (rx * 512, ry * 512))
                except Exception:
                    pass
        pano_c = pano.crop((0, 140, 2048, 780))
        buf = BytesIO(); pano_c.save(buf, format="JPEG", quality=92)
        fn = f"sv_{i:02d}_{tag}_360.jpg"
        _, h, sz = save_file(fn, buf.getvalue())
        index.append({"file": fn, "sha256": h, "bytes": sz, "source": f"Google Street View panoid={pid}"})

    # 5. Archive official Purdue Acacia chapter porch photo & Renew Acacia architectural elevations/floorplans!
    for fn in ("acacia_front_porch.jpg", "acacia_plan_gallery_1.jpeg", "acacia_plan_gallery_2.jpeg",
               "acacia_plan_gallery_3.jpeg", "acacia_plan_gallery_4.jpeg", "acacia_plan_gallery_5.jpeg"):
        sp = os.path.join(OLD_SRC, fn)
        if os.path.exists(sp):
            data = open(sp, "rb").read()
            _, h, sz = save_file(fn, data)
            index.append({"file": fn, "sha256": h, "bytes": sz, "source": f"Purdue Acacia Chapter / Renew Acacia ({fn})"})

    # Clean old wrong geojson if present
    bad_gj = os.path.join(SRC_DIR, "purdue_gis_fid791.geojson")
    if os.path.exists(bad_gj): os.remove(bad_gj)

    with open(os.path.join(SRC_DIR, "source_index.json"), "w") as f:
        json.dump({"building_id": BID, "sources": index}, f, indent=2)
    print(f"Saved {len(index)} primary sources to {SRC_DIR}")

if __name__ == "__main__":
    main()
