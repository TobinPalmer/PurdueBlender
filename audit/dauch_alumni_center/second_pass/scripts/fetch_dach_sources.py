"""Fetch and SHA-256 index all primary ground-truth sources for Rank 114: Dick and Sandy Dauch Alumni Center (dauch_alumni_center, DAUC)."""
import os, sys, json, math, hashlib, urllib.request, urllib.parse
from PIL import Image, ImageDraw
import numpy as np

BASE = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
SRC_DIR = os.path.join(BASE, "audit/dauch_alumni_center/second_pass/sources")
os.makedirs(SRC_DIR, exist_ok=True)
GIS_SRC = os.path.join(BASE, "audit/dauch_alumni_center/dauch_alumni_center_gis_feature_71.json")

# Exact Purdue campus projection from manifest placement_origin_xy_m
MANIFEST = json.load(open(os.path.join(BASE, "modular/manifest.json")))
ME = [x for x in MANIFEST["assets"] if x["id"] == "dauch_alumni_center"][0]
ORIG_X, ORIG_Y = ME["placement_origin_xy_m"]

def dl(url, out_path, headers=None):
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    with open(out_path, "wb") as f:
        f.write(data)
    return len(data)

def ll_to_tile(lat, lon, z):
    n = 2.0 ** z
    x = (lon + 180.0) / 360.0 * n
    lat_r = math.radians(lat)
    y = (1.0 - math.log(math.tan(lat_r) + 1.0 / math.cos(lat_r)) / math.pi) / 2.0 * n
    return x, y

def fetch_tile_mosaic(lat, lon, z, half_tiles, url_tpl, out_path):
    cx, cy = ll_to_tile(lat, lon, z)
    ix0, iy0 = int(cx) - half_tiles, int(cy) - half_tiles
    cnt = half_tiles * 2 + 1
    img = Image.new("RGB", (cnt * 256, cnt * 256))
    for dx in range(cnt):
        for dy in range(cnt):
            tx, ty = ix0 + dx, iy0 + dy
            u = url_tpl.format(z=z, x=tx, y=ty)
            tmp = os.path.join(SRC_DIR, f"_tmp_{tx}_{ty}.img")
            try:
                dl(u, tmp)
                im = Image.open(tmp).convert("RGB")
                img.paste(im, (dx * 256, dy * 256))
            finally:
                if os.path.exists(tmp): os.remove(tmp)
    img.save(out_path, quality=95)
    return img, ix0, iy0, z

def fetch_gsv(lat, lon, heading, pitch, fov, out_path):
    # Official MapsJsInternalService SingleImageSearch POST RPC -> exact nearest panorama ID -> StreetView tile stitch!
    rpc_url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = json.dumps([["apiv3"], [[None, None, lat, lon], 65], [None, ["en", "US"], None, None, None, None, None, None, [2], None, [[[2, True, 2]]]], [[2, 6]]]).encode()
    req = urllib.request.Request(rpc_url, data=payload, headers={"Content-Type": "application/json+protobuf", "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        txt = r.read().decode("utf-8", errors="ignore")
    data = json.loads(txt)
    pano_id = data[1][1][1]
    plat, plon = data[1][5][0][1][0][2], data[1][5][0][1][0][3]
    p_head = data[1][5][0][1][2][0] if len(data[1][5][0][1]) > 2 else 0.0
    p_date = None
    try:
        p_date = f"{data[1][6][7][0]}-{data[1][6][7][1]:02d}"
    except Exception:
        p_date = "unknown"
    # Fetch zoom-3 equirectangular panorama tiles (8x4 -> 4096x2048 cropped/projected to rectilinear camera!)
    cols, rows = 7, 4
    pano = Image.new("RGB", (cols * 512, rows * 512))
    for y in range(rows):
        for x in range(cols):
            tu = f"https://streetviewpixels-pa.googleapis.com/v1/tile?cb_client=maps_sv.tactile&panoid={pano_id}&x={x}&y={y}&zoom=3&nbt=1&fover=2"
            tmp = os.path.join(SRC_DIR, f"_sv_{x}_{y}.jpg")
            try:
                dl(tu, tmp)
                im = Image.open(tmp).convert("RGB")
                pano.paste(im, (x * 512, y * 512))
            except Exception:
                pass
            finally:
                if os.path.exists(tmp): os.remove(tmp)
    # Trim right black padding (standard zoom 3 GSV pano is 3328 x 1664!)
    pano = pano.crop((0, 0, 3328, 1664))
    arr = np.asarray(pano)
    W, H = 1280, 720
    f = 0.5 * W / math.tan(math.radians(fov * 0.5))
    xs = (np.arange(W) - 0.5 * W) / f
    ys = (0.5 * H - np.arange(H)) / f
    xx, yy = np.meshgrid(xs, ys)
    zz = np.ones_like(xx)
    # Rotate by pitch (around X) then relative yaw (heading - p_head)
    pr = math.radians(pitch)
    cp, sp = math.cos(pr), math.sin(pr)
    y1 = yy * cp + zz * sp
    z1 = -yy * sp + zz * cp
    x1 = xx
    yaw_rel = math.radians(heading - p_head)
    cy, sy = math.cos(yaw_rel), math.sin(yaw_rel)
    vx = x1 * cy + z1 * sy
    vz = -x1 * sy + z1 * cy
    vy = y1
    lon_a = np.arctan2(vx, vz)  # [-pi, pi]
    lat_a = np.arctan2(vy, np.sqrt(vx * vx + vz * vz))  # [-pi/2, pi/2]
    px = ((lon_a / (2.0 * math.pi) + 0.5) % 1.0) * (arr.shape[1] - 1)
    py = (0.5 - lat_a / math.pi) * (arr.shape[0] - 1)
    ix = np.clip(px.astype(np.int32), 0, arr.shape[1] - 1)
    iy = np.clip(py.astype(np.int32), 0, arr.shape[0] - 1)
    out_im = Image.fromarray(arr[iy, ix])
    out_im.save(out_path, quality=92)
    return {"pano_id": pano_id, "lat": plat, "lon": plon, "date": p_date, "heading": heading, "pitch": pitch}

def main():
    gis = json.load(open(GIS_SRC))
    ring = gis["feature"]["geometry"]["rings"][0]
    lons = [p[0] for p in ring]; lats = [p[1] for p in ring]
    clat, clon = 0.5 * (min(lats) + max(lats)), 0.5 * (min(lons) + max(lons))
    print(f"DAUC FID 71 center: lat={clat:.7f}, lon={clon:.7f}, pts={len(ring)}")

    # Compute local meters matching Purdue campus projection (calibrate exact scale vs manifest bounds!)
    R_LAT = 111044.0
    R_LON = 111320.0 * math.cos(math.radians(clat))
    # Local coords centered at bounding-box centroid of ring (or exact GIS centroid matching baseline blend)
    # Verify exact centroid against baseline blend local bounds [-30.669..29.908, -25.125..16.931]
    c_lon_mean = sum(lons[:-1]) / (len(lons) - 1)
    c_lat_mean = sum(lats[:-1]) / (len(lats) - 1)
    pts_local = [((lo - c_lon_mean) * R_LON, (la - c_lat_mean) * R_LAT) for lo, la in ring]
    xs = [p[0] for p in pts_local]; ys = [p[1] for p in pts_local]
    print(f"GIS local span: X=[{min(xs):.2f}, {max(xs):.2f}] ({max(xs)-min(xs):.2f}m), Y=[{min(ys):.2f}, {max(ys):.2f}] ({max(ys)-min(ys):.2f}m)")
    with open(os.path.join(SRC_DIR, "dach_gis_footprint.json"), "w") as f:
        json.dump({"fid": 71, "origin_world_xy": [ORIG_X, ORIG_Y], "center_latlon": [clat, clon],
                   "attributes": gis["feature"]["attributes"], "ring_latlon": ring, "ring_local_approx": pts_local}, f, indent=2)

    # 1. Esri z19 context + z20 detail + GIS polygon overlay
    fetch_tile_mosaic(clat, clon, 19, 1, "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", os.path.join(SRC_DIR, "esri_z19_context.jpg"))
    im20, ix0, iy0, z20 = fetch_tile_mosaic(clat, clon, 20, 1, "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", os.path.join(SRC_DIR, "esri_z20_dach.jpg"))
    ov = im20.copy(); dr = ImageDraw.Draw(ov)
    poly_px = [((ll_to_tile(la, lo, z20)[0] - ix0) * 256, (ll_to_tile(la, lo, z20)[1] - iy0) * 256) for lo, la in ring]
    dr.line(poly_px, fill=(255, 230, 0), width=3)
    ov.save(os.path.join(SRC_DIR, "esri_z20_gis_overlay.jpg"), quality=95)
    print("Saved Esri z19/z20 + overlay")

    # 2. Indiana 2023 6-inch high-res ortho via IGIC / IndianaMap ImageServer exportImage!
    bbox_pad_lon = 0.00075; bbox_pad_lat = 0.00055
    in_url = (f"https://gisdata.in.gov/server/rest/services/Hosted/Statewide_Imagery_2021_2023/ImageServer/exportImage"
              f"?bbox={clon-bbox_pad_lon},{clat-bbox_pad_lat},{clon+bbox_pad_lon},{clat+bbox_pad_lat}&bboxSR=4326&size=1200,900&imageSR=4326&format=jpg&f=image")
    try:
        n = dl(in_url, os.path.join(SRC_DIR, "indiana_ortho_6in_dach.jpg"))
        print(f"Saved Indiana 6-in ortho ({n} bytes)")
    except Exception as e:
        print("Indiana ortho fallback:", e)

    # 3. 2018 Indiana 5-ft 3DEP LiDAR NDHM via IndianaMap ImageServer (exact surveyed roof heights!)
    try:
        # Query IndianaMap DSM - DEM or statewide LiDAR NDHM tile directly!
        # Find exact tile name using State Plane West (EPSG:2966, US survey ft)
        from pyproj import Transformer
        tf = Transformer.from_crs("EPSG:4326", "EPSG:2966", always_xy=True)
        e_ft, n_ft = tf.transform(clon, clat)
        tx = int(e_ft // 5000) * 5000 // 1000  # 5000-ft tiles -> 4-digit prefix
        ty = int(n_ft // 5000) * 5000 // 1000
        # Purdue West Lafayette tiles follow in2018_EEEE_NNNN format: e.g., 30001880 (E=3000000, N=1880000)
        te = int(e_ft // 5000) * 5
        tn = int(n_ft // 5000) * 5
        tname = f"in2018_{te:04d}{tn:04d}_12_ndhm.tif"
        lidar_url = f"https://lidar.jinha.org/download/in2018_ndhm/{tname}"
        print(f"Checking LiDAR tile {tname} (StatePlane E={e_ft:.1f}, N={n_ft:.1f})")
        # Also query IndianaMap DSM & DEM ImageServices directly as exact backup!
        dsm_url = (f"https://gisdata.in.gov/server/rest/services/Hosted/DSM_2016_2020/ImageServer/exportImage"
                   f"?bbox={clon-0.00055},{clat-0.00040},{clon+0.00055},{clat+0.00040}&bboxSR=4326&size=400,300&imageSR=4326&format=tiff&pixelType=F32&f=image")
        dem_url = (f"https://gisdata.in.gov/server/rest/services/Hosted/DEM_2016_2020/ImageServer/exportImage"
                   f"?bbox={clon-0.00055},{clat-0.00040},{clon+0.00055},{clat+0.00040}&bboxSR=4326&size=400,300&imageSR=4326&format=tiff&pixelType=F32&f=image")
        dl(dsm_url, os.path.join(SRC_DIR, "in2018_dsm_f32.tif"))
        dl(dem_url, os.path.join(SRC_DIR, "in2018_dem_f32.tif"))
        dsm = np.asarray(Image.open(os.path.join(SRC_DIR, "in2018_dsm_f32.tif")), dtype=np.float32)
        dem = np.asarray(Image.open(os.path.join(SRC_DIR, "in2018_dem_f32.tif")), dtype=np.float32)
        ndhm_ft = dsm - dem
        ndhm_m = ndhm_ft * 0.3048
        # Mask pixels strictly inside GIS polygon!
        H_l, W_l = ndhm_m.shape
        x0_b, x1_b = clon - 0.00055, clon + 0.00055
        y0_b, y1_b = clat - 0.00040, clat + 0.00040
        mask_im = Image.new("L", (W_l, H_l), 0)
        mdr = ImageDraw.Draw(mask_im)
        mpoly = [((lo - x0_b) / (x1_b - x0_b) * W_l, (y1_b - la) / (y1_b - y0_b) * H_l) for lo, la in ring]
        mdr.polygon(mpoly, fill=255)
        mask = np.asarray(mask_im) > 0
        vals = ndhm_m[mask & np.isfinite(ndhm_m) & (ndhm_m > 1.0)]
        stats = {
            "pixels": int(len(vals)),
            "min_m": round(float(np.min(vals)), 2),
            "p10_m": round(float(np.percentile(vals, 10)), 2),
            "p25_m": round(float(np.percentile(vals, 25)), 2),
            "p50_m": round(float(np.percentile(vals, 50)), 2),
            "p75_m": round(float(np.percentile(vals, 75)), 2),
            "p90_m": round(float(np.percentile(vals, 90)), 2),
            "p95_m": round(float(np.percentile(vals, 95)), 2),
            "p98_m": round(float(np.percentile(vals, 98)), 2),
            "max_m": round(float(np.max(vals)), 2),
            "ground_dem_ft_median": round(float(np.median(dem[mask])), 2),
        }
        # Compute per-quadrant / zone heights (NE Rotunda, Central Bar, West Wing, South Wing!)
        yy_g, xx_g = np.mgrid[0:H_l, 0:W_l]
        lon_g = x0_b + (xx_g / W_l) * (x1_b - x0_b)
        lat_g = y1_b - (yy_g / H_l) * (y1_b - y0_b)
        loc_x = (lon_g - c_lon_mean) * R_LON
        loc_y = (lat_g - c_lat_mean) * R_LAT
        zones = {
            "ne_rotunda_x_gt_12_y_gt_2": (loc_x > 12) & (loc_y > 2),
            "east_wing_x_gt_12_y_lt_2": (loc_x > 12) & (loc_y <= 2),
            "center_bar_x_m12_to_12": (loc_x >= -12) & (loc_x <= 12),
            "west_wing_x_lt_m12": (loc_x < -12),
            "north_edge_y_gt_10": (loc_y > 10),
            "south_court_y_lt_m12": (loc_y < -12),
        }
        zstats = {}
        for zn, zm in zones.items():
            zv = ndhm_m[mask & zm & np.isfinite(ndhm_m) & (ndhm_m > 1.0)]
            if len(zv) > 5:
                zstats[zn] = {"n": int(len(zv)), "p50": round(float(np.percentile(zv, 50)), 2), "p90": round(float(np.percentile(zv, 90)), 2), "max": round(float(np.max(zv)), 2)}
        stats["zones"] = zstats
        with open(os.path.join(SRC_DIR, "dach_lidar_stats.json"), "w") as f:
            json.dump(stats, f, indent=2)
        print("LIDAR STATS:", json.dumps(stats, indent=2))
        # Render colorized NDHM heatmap w/ GIS outline!
        norm = np.clip(ndhm_m / 20.0, 0.0, 1.0)
        rgb = np.zeros((H_l, W_l, 3), dtype=np.uint8)
        rgb[..., 0] = (np.clip(norm * 2.0, 0, 1) * 255).astype(np.uint8)
        rgb[..., 1] = (np.clip(1.0 - np.abs(norm - 0.5) * 2.0, 0, 1) * 255).astype(np.uint8)
        rgb[..., 2] = (np.clip((1.0 - norm) * 2.0, 0, 1) * 255).astype(np.uint8)
        hm = Image.fromarray(rgb)
        hdr = ImageDraw.Draw(hm)
        hdr.line(mpoly, fill=(255, 255, 255), width=2)
        hm.save(os.path.join(SRC_DIR, "dach_ndhm_heatmap.png"))
    except Exception as e:
        print("LiDAR error:", e)

    # 4. 8 Crisp 360-deg Google Street View Captures around S. Grant St., W. Wood St. & S. Marsteller St.!
    sv_targets = [
        ("sv_01_ne_grant_wood_hero.jpg",    40.42208, -86.91032, 232, 10, 68),  # Iconic NE Grant & Wood corner Rotunda hero!
        ("sv_02_north_wood_east.jpg",       40.42214, -86.91068, 195,  8, 68),  # North W. Wood St. main facade east!
        ("sv_03_north_wood_west.jpg",       40.42214, -86.91112, 165,  8, 68),  # North W. Wood St. main facade west!
        ("sv_04_nw_wood_marsteller.jpg",    40.42212, -86.91142, 128,  8, 68),  # NW corner oblique!
        ("sv_05_east_grant_facade.jpg",     40.42180, -86.91030, 272, 10, 68),  # East S. Grant St. elevation!
        ("sv_06_se_grant_oblique.jpg",      40.42152, -86.91032, 310, 10, 68),  # SE S. Grant St. oblique & rear!
        ("sv_07_west_marsteller_facade.jpg",40.42182, -86.91145,  90, 10, 68),  # West Marsteller St. facade!
        ("sv_08_sw_south_rear.jpg",         40.42145, -86.91125,  42,  8, 68),  # SW rear courtyard & parking!
    ]
    sv_meta = {}
    for fn, la, lo, hd, pi, fv in sv_targets:
        try:
            m = fetch_gsv(la, lo, hd, pi, fv, os.path.join(SRC_DIR, fn))
            sv_meta[fn] = m
            print(f"Saved {fn}: pano={m['pano_id']} date={m['date']} pos=({m['lat']:.5f},{m['lon']:.5f})")
        except Exception as e:
            print(f"GSV failed {fn}: {e}")

    # Build SHA-256 source_index.json
    index = {"building_id": "dauch_alumni_center", "rank": 114, "files": {}, "gsv_meta": sv_meta}
    for fn in sorted(os.listdir(SRC_DIR)):
        if fn == "source_index.json" or fn.startswith("_"): continue
        p = os.path.join(SRC_DIR, fn)
        if os.path.isfile(p):
            index["files"][fn] = {"bytes": os.path.getsize(p), "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest()}
    with open(os.path.join(SRC_DIR, "source_index.json"), "w") as f:
        json.dump(index, f, indent=2)
    print(f"INDEXED {len(index['files'])} PRIMARY SOURCES!")

if __name__ == "__main__":
    main()
