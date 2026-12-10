"""Fetch & SHA-256-index all primary ground-truth sources for Rank 92: Kappa Kappa Gamma (massing_house_301840871_5d1bc06, 325 Waldron St., Purdue GIS FID 782)."""
import hashlib, json, math, os, shutil, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
SRC_DIR = ROOT / "audit" / "massing_house_301840871_5d1bc06" / "second_pass" / "sources"
SRC_DIR.mkdir(parents=True, exist_ok=True)

ORIGIN_LAT, ORIGIN_LON = 40.4274, -86.9137
COS_LAT = math.cos(math.radians(ORIGIN_LAT))
M_PER_LON = 111412.84 * COS_LAT
M_PER_LAT = 111040.0


def ll_to_xy(lon, lat):
    return (lon - ORIGIN_LON) * M_PER_LON, (lat - ORIGIN_LAT) * M_PER_LAT


def xy_to_ll(x, y):
    return ORIGIN_LON + x / M_PER_LON, ORIGIN_LAT + y / M_PER_LAT


def dl(url, dest: Path, headers=None):
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "Mozilla/5.0 PurdueMapResearch/2.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    dest.write_bytes(data)
    return len(data)


def fetch_gis():
    url = "https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=BLDG_ABBR%3D%27SOKKG%27&outFields=*&returnGeometry=true&outSR=4326&f=pjson"
    p = SRC_DIR / "purdue_gis_fid782.json"
    ok = False
    try:
        dl(url, p)
        d = json.loads(p.read_text(encoding="utf-8"))
        if d.get("features") and d["features"][0]["attributes"].get("BLDG_ABBR") == "SOKKG":
            ok = True
    except Exception:
        pass
    if not ok:
        shutil.copy2(ROOT / "audit/kappa_kappa_gamma_fid782/source_fid_782_raw.json", p)
        d = json.loads(p.read_text(encoding="utf-8"))
    ring = d["features"][0]["geometry"]["rings"][0][:-1]
    pts_xy = [ll_to_xy(lon, lat) for lon, lat in ring]
    xs, ys = [q[0] for q in pts_xy], [q[1] for q in pts_xy]
    # Compute planar area & principal axis angle
    area = 0.5 * abs(sum(pts_xy[i][0] * pts_xy[(i + 1) % len(pts_xy)][1] - pts_xy[(i + 1) % len(pts_xy)][0] * pts_xy[i][1] for i in range(len(pts_xy))))
    # Longest West edge angle (V0->V1)
    dx, dy = pts_xy[1][0] - pts_xy[0][0], pts_xy[1][1] - pts_xy[0][1]
    theta_deg = math.degrees(math.atan2(dy, dx)) - 90.0
    geom = {
        "fid": 782, "abbr": "SOKKG", "name": "Kappa Kappa Gamma", "address": "325 Waldron St",
        "vertex_count": len(pts_xy),
        "bounds_xy_m": {"x": [round(min(xs), 4), round(max(xs), 4)], "y": [round(min(ys), 4), round(max(ys), 4)]},
        "dims_m": {"ew": round(max(xs) - min(xs), 3), "ns": round(max(ys) - min(ys), 3)},
        "area_m2": round(area, 2),
        "west_wall_rotation_deg": round(theta_deg, 4),
        "vertices_ll": [[round(lon, 7), round(lat, 7)] for lon, lat in ring],
        "vertices_xy": [[round(x, 4), round(y, 4)] for x, y in pts_xy],
    }
    (SRC_DIR / "kkg_footprint_geometry.json").write_text(json.dumps(geom, indent=2), encoding="utf-8")
    print(f"GIS FID 782: {len(pts_xy)} verts, area={area:.2f} m², dims={geom['dims_m']}, rot={theta_deg:.4f}°")
    return ring, pts_xy


def _deg2num(lat_deg, lon_deg, zoom):
    lat_rad = math.radians(lat_deg)
    n = 2.0 ** zoom
    xtile = (lon_deg + 180.0) / 360.0 * n
    ytile = (1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n
    return xtile, ytile


def fetch_aerials_and_overlay(ring, pts_xy):
    lons, lats = [p[0] for p in ring], [p[1] for p in ring]
    cx, cy = 0.5 * (min(lons) + max(lons)), 0.5 * (min(lats) + max(lats))
    # Stitch crisp 4x4 Esri World Imagery z19 tiles centered on KKG!
    zoom = 19
    tx_f, ty_f = _deg2num(cy, cx, zoom)
    tx0, ty0 = int(tx_f) - 1, int(ty_f) - 1
    mosaic = Image.new("RGB", (256 * 3, 256 * 3))
    from io import BytesIO
    for dx in range(3):
        for dy in range(3):
            u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{ty0 + dy}/{tx0 + dx}"
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 PurdueMapResearch/2.0"})
            data = urllib.request.urlopen(req, timeout=20).read()
            tile = Image.open(BytesIO(data)).convert("RGB")
            mosaic.paste(tile, (dx * 256, dy * 256))
    p_esri = SRC_DIR / "esri_z19_kkg_aerial.png"
    mosaic.save(p_esri)
    print(f"  Esri z19 stitched aerial saved ({p_esri.stat().st_size} B)")

    # Indiana IGIO 2023 6-inch leaf-off orthophoto!
    pad_lon, pad_lat = 0.00055, 0.00042
    bbox = f"{cx-pad_lon},{cy-pad_lat},{cx+pad_lon},{cy+pad_lat}"
    igio_url = f"https://gisdata.in.gov/server/rest/services/Hosted/Indiana_2023_Imagery/ImageServer/exportImage?bbox={bbox}&bboxSR=4326&size=1024,1024&imageSR=4326&format=png&f=image"
    p_igio = SRC_DIR / "indiana_2023_6in_ortho.png"
    try:
        dl(igio_url, p_igio)
        if p_igio.stat().st_size < 10000:
            p_igio.unlink(missing_ok=True)
        else:
            print(f"  Indiana 2023 6-in ortho saved ({p_igio.stat().st_size} B)")
    except Exception as e:
        print(f"  IGIO 2023 skipped: {e}")

    # Labeled V0..V11 footprint overlay on Esri z19 aerial
    im = mosaic.convert("RGBA")
    dr = ImageDraw.Draw(im)
    def ll_px(lon, lat):
        fx, fy = _deg2num(lat, lon, zoom)
        return ((fx - tx0) * 256.0, (fy - ty0) * 256.0)
    pxs = [ll_px(lon, lat) for lon, lat in ring]
    dr.polygon(pxs, outline=(255, 220, 40, 255), width=3)
    for idx, ((u, v), (x, y)) in enumerate(zip(pxs, pts_xy)):
        dr.ellipse((u - 5, v - 5, u + 5, v + 5), fill=(220, 30, 30, 255), outline=(255, 255, 255, 255), width=2)
        dr.text((u + 7, v - 7), f"V{idx}({x:.1f},{y:.1f})", fill=(255, 255, 120, 255))
    im.save(SRC_DIR / "esri_z19_kkg_overlay.png")
    print("  Labeled V0..V11 overlay saved!")


def fetch_flickr_photo():
    dest = SRC_DIR / "purdue_student_life_2017.jpg"
    src_local = ROOT / "audit/kappa_kappa_gamma_fid782/source_purdue_student_life_2017.jpg"
    if src_local.exists():
        shutil.copy2(src_local, dest)
        print(f"  Copied official Purdue Student Life 2017 photo ({dest.stat().st_size} B)")


def _ll_to_inwest_ft(lon_deg, lat_deg):
    """NAD83 / Indiana West (EPSG:2966) Transverse Mercator -> (E_ftUS, N_ftUS)."""
    a = 6378137.0
    f = 1.0 / 298.257222101
    e2 = 2 * f - f * f
    ep2 = e2 / (1.0 - e2)
    k0 = 0.999966667
    lat0 = math.radians(37.5)
    lon0 = math.radians(-87.08333333333333)
    fe, fn = 900000.0, 250000.0
    def M(phi):
        return a * ((1 - e2/4 - 3*e2**2/64 - 5*e2**3/256)*phi
                    - (3*e2/8 + 3*e2**2/32 + 45*e2**3/1024)*math.sin(2*phi)
                    + (15*e2**2/256 + 45*e2**3/1024)*math.sin(4*phi)
                    - (35*e2**3/3072)*math.sin(6*phi))
    phi, lam = math.radians(lat_deg), math.radians(lon_deg)
    N = a / math.sqrt(1 - e2 * math.sin(phi)**2)
    T = math.tan(phi)**2
    C = ep2 * math.cos(phi)**2
    A = math.cos(phi) * (lam - lon0)
    east_m = fe + k0 * N * (A + (1 - T + C)*A**3/6 + (5 - 18*T + T**2 + 72*C - 58*ep2)*A**5/120)
    north_m = fn + k0 * (M(phi) - M(lat0) + N * math.tan(phi) * (A**2/2 + (5 - T + 9*C + 4*C**2)*A**4/24 + (61 - 58*T + T**2 + 600*C - 330*ep2)*A**6/720))
    ft = 3937.0 / 1200.0
    return east_m * ft, north_m * ft


def sample_lidar(ring, pts_xy):
    """Copy Indiana 2018 5-ft 3DEP LiDAR NDHM GeoTIFF & sample exact KKG height matrix via PIL."""
    tile_name = "in2018_29951885_12_ndhm.tif"
    dest_tif = SRC_DIR / tile_name
    if not dest_tif.exists():
        found = list((ROOT / "audit").rglob(tile_name))
        if found:
            shutil.copy2(found[0], dest_tif)
    if not dest_tif.exists():
        print(f"  LiDAR tile {tile_name} not found.")
        return

    im = Image.open(dest_tif)
    tags = dict(im.tag_v2)
    sx, sy = tags[33550][0], tags[33550][1]
    ox, oy = tags[33922][3], tags[33922][4]
    W, H = im.size
    ft_to_m = 1200.0 / 3937.0

    xs, ys = [p[0] for p in pts_xy], [p[1] for p in pts_xy]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)

    def sample_m(xx, yy):
        lo, la = xy_to_ll(xx, yy)
        ef, nf = _ll_to_inwest_ft(lo, la)
        c = int(round((ef - ox) / sx))
        r = int(round((oy - nf) / sy))
        if 0 <= c < W and 0 <= r < H:
            return float(im.getpixel((c, r))) * ft_to_m
        return 0.0

    vals = []
    wings = {"north_wing": [], "central_spine": [], "south_wing": [], "courtyard": []}
    grid_rows = []
    for yy in range(int(y1), int(y0) - 1, -2):
        row = []
        for xx in range(int(x0), int(x1) + 1, 2):
            v = sample_m(xx, yy)
            if 0.5 < v < 30.0:
                vals.append(v)
                row.append(round(v, 1))
                if yy >= 72:
                    wings["north_wing"].append(v)
                elif yy <= 55:
                    wings["south_wing"].append(v)
                elif xx <= -391:
                    wings["central_spine"].append(v)
                else:
                    wings["courtyard"].append(v)
            else:
                row.append(0.0)
        grid_rows.append((yy, row))

    def pct(arr, p):
        if not arr:
            return 0.0
        s = sorted(arr)
        idx = min(len(s) - 1, max(0, int(round((len(s) - 1) * p / 100.0))))
        return round(s[idx], 2)

    wing_stats = {k: {"n": len(v), "p50_m": pct(v, 50), "p80_m": pct(v, 80), "max_m": round(max(v), 2) if v else 0.0} for k, v in wings.items()}
    summary = {
        "tile": tile_name, "crs": "NAD83(HARN)/Indiana West ftUS (EPSG:2966)",
        "samples_gt_0_5m": len(vals),
        "min_m": round(min(vals), 2) if vals else 0,
        "p50_m": pct(vals, 50), "p80_m": pct(vals, 80), "p95_m": pct(vals, 95),
        "max_m": round(max(vals), 2) if vals else 0,
        "wings": wing_stats,
        "x_cols_m": list(range(int(x0), int(x1) + 1, 2)),
        "grid_2m": [{"y": y, "z_m": r} for y, r in grid_rows],
    }
    (SRC_DIR / "kkg_lidar_heights.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"  LiDAR KKG overall: p50={summary['p50_m']}m, p80={summary['p80_m']}m, p95={summary['p95_m']}m, max={summary['max_m']}m")
    for wk, wv in wing_stats.items():
        print(f"    {wk}: n={wv['n']}, p50={wv['p50_m']}m, p80={wv['p80_m']}m, max={wv['max_m']}m")


def fetch_gsv_panos():
    """Fetch 360° Google Street View perspectives around 325 Waldron St."""
    import re, urllib.parse
    probes = [
        ("gsv_01_east_courtyard_hero", 40.42797, -86.91798, 270, 6, 82),
        ("gsv_02_se_waldron_oblique",  40.42772, -86.91798, 315, 6, 82),
        ("gsv_03_ne_waldron_4th",      40.42826, -86.91798, 225, 4, 82),
        ("gsv_04_north_4th_st",        40.42828, -86.91832, 180, 6, 82),
        ("gsv_05_nw_4th_alley",        40.42828, -86.91865, 140, 4, 82),
        ("gsv_06_west_rear_alley",     40.42797, -86.91866,  90, 6, 82),
        ("gsv_07_sw_rear_corner",      40.42770, -86.91865,  45, 4, 82),
        ("gsv_08_south_waldron_view",  40.42760, -86.91800, 325, 4, 82),
    ]
    fetched = []
    for name, lat, lon, yaw, pitch, fov in probes:
        pb = f"!1m5!1sapiv3!5sUS!11m2!1m1!1b0!2m4!1m2!3d{lat}!4d{lon}!2d80!3m10!2m2!1sen!2sUS!9m1!1e2!11m4!1m3!1e2!2b1!3e2!4m10!1e1!1e2!1e3!1e4!1e8!1e6!5m1!1e2!6m1!1e2"
        meta_url = "https://maps.googleapis.com/maps/api/js/GeoPhotoService.SingleImageSearch?pb=" + urllib.parse.quote(pb, safe="!*") + "&callback=_xdc_"
        try:
            req = urllib.request.Request(meta_url, headers={"User-Agent": "Mozilla/5.0"})
            txt = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")
            m = re.search(r'"([A-Za-z0-9_-]{22})"', txt)
            if not m:
                continue
            pid = m.group(1)
            dm = re.search(r'\[(20\d\d),(\d{1,2})\]', txt)
            pdate = f"{dm.group(1)}-{int(dm.group(2)):02d}" if dm else "unknown"
            # Also parse exact pano lat/lon from response to compute exact yaw toward KKG!
            ll_m = re.search(r'\[\s*null\s*,\s*null\s*,\s*(40\.\d+)\s*,\s*(-86\.\d+)\s*\]', txt)
            if ll_m:
                plat, plon = float(ll_m.group(1)), float(ll_m.group(2))
                dlon = (-86.91832 - plon) * COS_LAT
                dlat = 40.42797 - plat
                aim_yaw = (math.degrees(math.atan2(dlon, dlat)) + 360.0) % 360.0
            else:
                plat, plon, aim_yaw = lat, lon, float(yaw)
            thumb_url = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1024&h=640&pitch={-pitch}&panoid={pid}&yaw={aim_yaw:.1f}&thumbfov={fov}"
            dest = SRC_DIR / f"{name}.jpg"
            sz = dl(thumb_url, dest)
            if sz > 12000:
                fetched.append({"file": dest.name, "panoid": pid, "date": pdate, "lat": plat, "lon": plon, "yaw": round(aim_yaw, 1)})
                print(f"  GSV {dest.name}: pid={pid[:12]} date={pdate} yaw={aim_yaw:.1f}° ({sz} B)")
            else:
                dest.unlink(missing_ok=True)
        except Exception as e:
            print(f"  GSV {name} skipped: {e}")
    return fetched


def write_index():
    items = []
    for p in sorted(SRC_DIR.iterdir()):
        if p.name == "source_index.json" or not p.is_file():
            continue
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        items.append({"file": p.name, "bytes": p.stat().st_size, "sha256": sha})
    (SRC_DIR / "source_index.json").write_text(json.dumps({"asset_id": "massing_house_301840871_5d1bc06", "count": len(items), "sources": items}, indent=2), encoding="utf-8")
    print(f"INDEXED {len(items)} primary sources into source_index.json!")


def main():
    ring, pts_xy = fetch_gis()
    fetch_aerials_and_overlay(ring, pts_xy)
    fetch_flickr_photo()
    sample_lidar(ring, pts_xy)
    fetch_gsv_panos()
    write_index()


if __name__ == "__main__":
    main()
