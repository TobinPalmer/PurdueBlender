"""Fetch authoritative Phase 1 primary sources for Rank 193: Benjamin Harrison Hall (HARR, GIS FID 85)."""
import hashlib
import io
import json
import math
import re
import ssl
import urllib.parse
import urllib.request
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[4]
SRC_DIR = REPO_ROOT / "audit" / "benjamin_harrison_hall" / "second_pass" / "sources"
SRC_DIR.mkdir(parents=True, exist_ok=True)
ARCH_DIR = REPO_ROOT / "audit" / "benjamin_harrison_hall"

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
HDR = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

MANIFEST = json.loads((REPO_ROOT / "modular" / "manifest.json").read_text(encoding="utf-8"))
ORIGIN_LAT = float(MANIFEST["origin"]["lat"])
ORIGIN_LON = float(MANIFEST["origin"]["lon"])
PLACE_X, PLACE_Y = -1110.0, -260.0
KX = 111412.84 * math.cos(math.radians(ORIGIN_LAT))
KY = 111040.0


def fetch_bytes(url, timeout=25):
    req = urllib.request.Request(url, headers=HDR)
    with urllib.request.urlopen(req, context=CTX, timeout=timeout) as r:
        return r.read()


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def lonlat_to_campus(lon, lat):
    return (lon - ORIGIN_LON) * KX, (lat - ORIGIN_LAT) * KY


def campus_to_lonlat(wx, wy):
    return ORIGIN_LON + wx / KX, ORIGIN_LAT + wy / KY


def lonlat_to_local(lon, lat):
    wx, wy = lonlat_to_campus(lon, lat)
    return wx - PLACE_X, wy - PLACE_Y


def local_to_lonlat(lx, ly):
    return campus_to_lonlat(lx + PLACE_X, ly + PLACE_Y)


def lonlat_to_epsg2966(lon_deg, lat_deg):
    """Exact NAD83 / Indiana West (ftUS, EPSG:2966) Transverse Mercator forward projection."""
    a, f = 6378137.0, 1.0 / 298.257222101
    e2 = 2.0 * f - f * f
    ep2 = e2 / (1.0 - e2)
    k0 = 0.9999666666666667
    lat0, lon0 = math.radians(37.5), math.radians(-87.08333333333333)
    fe_m, fn_m, usft = 900000.0, 250000.0, 1200.0 / 3937.0

    def m_arc(phi):
        e4, e6 = e2 * e2, e2 * e2 * e2
        return a * (
            (1.0 - e2 / 4.0 - 3.0 * e4 / 64.0 - 5.0 * e6 / 256.0) * phi
            - (3.0 * e2 / 8.0 + 3.0 * e4 / 32.0 + 45.0 * e6 / 1024.0) * math.sin(2.0 * phi)
            + (15.0 * e4 / 256.0 + 45.0 * e6 / 1024.0) * math.sin(4.0 * phi)
            - (35.0 * e6 / 3072.0) * math.sin(6.0 * phi)
        )

    phi, lam = math.radians(lat_deg), math.radians(lon_deg)
    sinp, cosp, tanp = math.sin(phi), math.cos(phi), math.tan(phi)
    N = a / math.sqrt(1.0 - e2 * sinp * sinp)
    T, C, A = tanp * tanp, ep2 * cosp * cosp, (lam - lon0) * cosp
    M, M0 = m_arc(phi), m_arc(lat0)
    xm = fe_m + k0 * N * (
        A + (1.0 - T + C) * A**3 / 6.0 + (5.0 - 18.0 * T + T * T + 72.0 * C - 58.0 * ep2) * A**5 / 120.0
    )
    ym = fn_m + k0 * (
        M - M0 + N * tanp * (
            A * A / 2.0 + (5.0 - T + 9.0 * C + 4.0 * C * C) * A**4 / 24.0
            + (61.0 - 58.0 * T + T * T + 600.0 * C - 330.0 * ep2) * A**6 / 720.0
        )
    )
    return xm / usft, ym / usft


def save_src(records, fname, data, url, note):
    (SRC_DIR / fname).write_bytes(data)
    sha = sha256_bytes(data)
    records[fname] = {"file": fname, "bytes": len(data), "sha256": sha, "url": url, "note": note}
    print(f"  SAVED {fname:42s} ({len(data):>9,} B) sha={sha[:12]}")


def main():
    # Clean stale bogus FID85 file from first test if present
    for old in ("purdue_gis_fid85.json", "lidar_3dep_heights.json", "sources_index.json"):
        p = SRC_DIR / old
        if p.exists():
            p.unlink()
    records = {}

    # 1. Authoritative Purdue GIS HARR FID 85 polygon
    raw_gis_bytes = (ARCH_DIR / "sources" / "benjamin_harrison_hall_gis_feature_85_raw.json").read_bytes()
    save_src(records, "purdue_gis_harr_fid85.json", raw_gis_bytes,
             "https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=BLDG_ABBR%3D%27HARR%27",
             "Purdue official ArcGIS BuildingShapesZip4 polygon for HARR (FID 85, 28 vertices, 107 MacArthur Dr)")
    gis = json.loads(raw_gis_bytes.decode("utf-8"))
    feat = gis["features"][0]
    attrs = feat["attributes"]
    ring = feat["geometry"]["rings"][0]
    lons = [p[0] for p in ring[:-1]]
    lats = [p[1] for p in ring[:-1]]
    c_lon, c_lat = sum(lons) / len(lons), sum(lats) / len(lats)
    local_ring = [[round(v, 4) for v in lonlat_to_local(p[0], p[1])] for p in ring]
    lx = [p[0] for p in local_ring]
    ly = [p[1] for p in local_ring]
    print(f"HARR GIS: {attrs['BUILDING_N']} ({attrs['BLDG_ABBR']}) @ {attrs['ADDRESS']} | verts={len(ring)-1}")
    print(f"  Centroid lat={c_lat:.6f}, lon={c_lon:.6f}")
    print(f"  Local bounds X=[{min(lx):.3f}, {max(lx):.3f}] ({max(lx)-min(lx):.2f}m), Y=[{min(ly):.3f}, {max(ly):.3f}] ({max(ly)-min(ly):.2f}m)")
    poly_doc = {
        "attributes": {k: attrs[k] for k in ("FID", "BLDG_ABBR", "BUILDING_N", "ADDRESS", "NUM_LEVELS", "F01", "F02", "F03", "F04", "F05", "F06", "F07", "F08", "R", "Shape__Area", "Shape__Length")},
        "centroid_latlon": [round(c_lat, 6), round(c_lon, 6)],
        "placement_origin_xy": [PLACE_X, PLACE_Y],
        "local_bounds_x": [min(lx), max(lx)],
        "local_bounds_y": [min(ly), max(ly)],
        "local_ring": local_ring,
    }
    save_src(records, "harr_local_polygon.json", json.dumps(poly_doc, indent=2).encode("utf-8"),
             "derived from purdue_gis_harr_fid85.json", "28-vertex HARR footprint in manifest local meters")

    # 2. Esri World Imagery z19 stitched aerial + registered GIS polygon overlay
    zoom = 19
    def deg2num_f(lat_d, lon_d, z):
        lr = math.radians(lat_d)
        n = 2.0 ** z
        return (lon_d + 180.0) / 360.0 * n, (1.0 - math.asinh(math.tan(lr)) / math.pi) / 2.0 * n

    cx_t, cy_t = deg2num_f(c_lat, c_lon, zoom)
    tx0, ty0, grid = int(cx_t) - 2, int(cy_t) - 2, 5
    canvas = Image.new("RGB", (grid * 256, grid * 256))
    for dx in range(grid):
        for dy in range(grid):
            tb = fetch_bytes(f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{ty0+dy}/{tx0+dx}")
            canvas.paste(Image.open(io.BytesIO(tb)).convert("RGB"), (dx * 256, dy * 256))
    px_c, py_c = (cx_t - tx0) * 256, (cy_t - ty0) * 256
    box = (int(px_c - 420), int(py_c - 420), int(px_c + 420), int(py_c + 420))
    clean_img = canvas.crop(box)
    buf = io.BytesIO()
    clean_img.save(buf, format="JPEG", quality=94)
    save_src(records, "esri_z19_harrison_clean.jpg", buf.getvalue(),
             "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer",
             "Esri World Imagery z19 clean aerial centered on Benjamin Harrison Hall")

    ov = clean_img.copy()
    dr = ImageDraw.Draw(ov)
    pts_px = [((deg2num_f(lat, lon, zoom)[0] - tx0) * 256 - box[0], (deg2num_f(lat, lon, zoom)[1] - ty0) * 256 - box[1]) for lon, lat in ring]
    dr.line(pts_px, fill=(255, 230, 0), width=3)
    for x, y in pts_px[:-1]:
        dr.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 40, 40))
    buf2 = io.BytesIO()
    ov.save(buf2, format="JPEG", quality=94)
    save_src(records, "esri_z19_harrison_gis_overlay.jpg", buf2.getvalue(),
             "Esri World Imagery z19 + Purdue GIS FID 85",
             "Esri z19 aerial with registered 28-vertex Purdue GIS FID 85 footprint overlay")

    # 3. 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF sampling across ALL roof & site zones
    ex_c, ey_c = lonlat_to_epsg2966(c_lon, c_lat)
    te = int(ex_c // 5000) * 5000
    tn = int(ey_c // 5000) * 5000
    print(f"HARR EPSG:2966 center: E={ex_c:.1f} ft, N={ey_c:.1f} ft -> tile base ({te}, {tn})")
    tiles = []
    for de in (0, -5000, 5000):
        for dn in (0, -5000, 5000):
            e5, n5 = (te + de) // 1000, (tn + dn) // 1000
            tname = f"in2018_{e5:04d}{n5:04d}_12_ndhm.tif"
            tp = Path("/tmp") / tname
            tu = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tname}"
            if de != 0 or dn != 0:
                # Only load neighbor tiles if within 500ft of boundary
                if abs(ex_c - (te + de + 2500)) > 3000 or abs(ey_c - (tn + dn + 2500)) > 3000:
                    continue
            if not tp.exists():
                try:
                    tp.write_bytes(fetch_bytes(tu, timeout=35))
                except Exception as e:
                    print(f"  NDHM tile {tname} skip: {e}")
                    continue
            im = Image.open(str(tp))
            tags = im.tag_v2
            tiles.append((tname, np.array(im, dtype=np.float32), tags[33922][3], tags[33922][4], tags[33550][0], tags[33550][1], tu))
            print(f"  Loaded NDHM {tname}: x0={tags[33922][3]}, y0={tags[33922][4]}")

    def q_ndhm_m(ex, ey):
        for _, arr, x0, y0, sx, sy, _ in tiles:
            c = int(round((ex - x0) / sx))
            r = int(round((y0 - ey) / sy))
            if 0 <= r < arr.shape[0] and 0 <= c < arr.shape[1]:
                v = float(arr[r, c])
                if -5.0 < v < 300.0:
                    return v * 0.3048
        return None

    zones = {
        "NorthTower_Roof_West":      (-18.0,  36.8, 3.0),
        "NorthTower_Roof_East":      ( 22.0,  36.8, 3.0),
        "NorthTower_Penthouse":      (  3.0,  36.8, 3.0),
        "SouthTower_Roof_West":      (-18.0, -36.8, 3.0),
        "SouthTower_Roof_East":      ( 22.0, -36.8, 3.0),
        "SouthTower_Penthouse":      (  3.0, -36.8, 3.0),
        "Center_Roof_Main":          (  4.0,   0.0, 5.0),
        "Center_Roof_WestScreen":    (-16.0,   5.0, 4.0),
        "Center_Roof_SW_Wing":       (-20.0, -11.0, 3.5),
        "Center_Roof_MechScreen":    (  3.0,  14.0, 3.0),
        "Center_Roof_NorthNeck":     (  4.0,  25.0, 3.0),
        "Center_Roof_SouthNeck":     (  4.0, -25.0, 3.0),
        "Center_Roof_East":          ( 22.0,   0.0, 3.5),
        "West_Entry_Canopy":         (-34.0,  -7.0, 2.0),
        "Grade_West_Plaza":          (-48.0,   0.0, 3.0),
        "Grade_East_Lawn":           ( 48.0,   0.0, 3.0),
    }
    ndhm_out = {"crs": "EPSG:2966", "tiles": [t[0] for t in tiles], "zones": {}}
    for zn, (zx, zy, zr) in zones.items():
        vals = []
        for dx in np.linspace(-zr, zr, 7):
            for dy in np.linspace(-zr, zr, 7):
                lon, lat = local_to_lonlat(zx + dx, zy + dy)
                v = q_ndhm_m(*lonlat_to_epsg2966(lon, lat))
                if v is not None:
                    vals.append(v)
        if vals:
            vals.sort()
            n = len(vals)
            st = {"n": n, "p10_m": round(vals[int(0.1 * (n - 1))], 2), "med_m": round(vals[n // 2], 2),
                  "p90_m": round(vals[int(0.9 * (n - 1))], 2), "max_m": round(vals[-1], 2)}
            ndhm_out["zones"][zn] = st
            print(f"  NDHM {zn:24s}: p10={st['p10_m']:5.2f} med={st['med_m']:5.2f} p90={st['p90_m']:5.2f} max={st['max_m']:5.2f} m")
    save_src(records, "ndhm_heights_harrison_2018.json", json.dumps(ndhm_out, indent=2).encode("utf-8"),
             tiles[0][6] if tiles else "Indiana 2018 5ft NDHM",
             "2018 Indiana 5-ft 3DEP LiDAR NDHM verified per-zone roof heights for Harrison Hall")

    # 4. Multi-angle Google Street View captures around Harrison Hall (MacArthur Dr West, State St South, First St North, East drive)
    gsv_probes = [
        ("sv_01_west_macarthur_entrance",   (-72.0,  -4.0), ( -8.0,  -2.0), 10.0, 78.0),
        ("sv_02_west_macarthur_sw_tower",   (-72.0, -48.0), ( -6.0, -34.0), 16.0, 78.0),
        ("sv_03_west_macarthur_nw_tower",   (-72.0,  46.0), ( -6.0,  34.0), 16.0, 78.0),
        ("sv_04_south_state_st_tower",      (  5.0, -95.0), (  5.0, -36.0), 14.0, 78.0),
        ("sv_05_se_corner_state_st",        ( 65.0, -85.0), ( 10.0, -25.0), 12.0, 78.0),
        ("sv_06_north_first_st_tower",      (  5.0,  95.0), (  5.0,  36.0), 14.0, 78.0),
        ("sv_07_east_drive_center",         ( 85.0,   0.0), ( 15.0,   0.0), 12.0, 78.0),
        ("sv_08_ne_corner_tower",           ( 75.0,  55.0), ( 12.0,  28.0), 14.0, 78.0),
    ]
    gsv_meta = []
    for name, (px, py), (tx, ty), pitch_deg, fov_deg in gsv_probes:
        lon, lat = local_to_lonlat(px, py)
        try:
            j = json.loads(fetch_bytes(f"https://cbks0.google.com/cbk?output=json&ll={lat:.6f},{lon:.6f}&radius=110", timeout=15).decode("utf-8", errors="ignore"))
            loc, proj = j.get("Location", {}), j.get("Projection", {})
            pid = loc.get("panoId")
            if not pid:
                continue
            plat, plon = float(loc["lat"]), float(loc["lng"])
            pano_yaw = float(proj.get("pano_yaw_deg", 0.0))
            rx, ry = lonlat_to_local(plon, plat)
            hdg = (math.degrees(math.atan2(tx - rx, ty - ry)) + 360.0) % 360.0
            pano = Image.new("RGB", (8 * 512, 4 * 512))
            ok = 0
            for ty_i in range(4):
                for tx_i in range(8):
                    try:
                        tb = fetch_bytes(f"https://cbk0.google.com/cbk?output=tile&panoid={pid}&zoom=3&x={tx_i}&y={ty_i}", timeout=10)
                        pano.paste(Image.open(io.BytesIO(tb)).convert("RGB"), (tx_i * 512, ty_i * 512))
                        ok += 1
                    except Exception:
                        pass
            if ok < 16:
                continue
            W, H = 960, 640
            arr = np.asarray(pano)
            ph, pw = arr.shape[:2]
            ryaw, pit = math.radians(hdg - pano_yaw), math.radians(pitch_deg)
            f = (W * 0.5) / math.tan(math.radians(fov_deg * 0.5))
            ug, vg = np.meshgrid(np.arange(W) - W * 0.5, (H * 0.5) - np.arange(H))
            zc = np.full_like(ug, f)
            cp, sp = math.cos(pit), math.sin(pit)
            y1, z1 = vg * cp + zc * sp, -vg * sp + zc * cp
            cy, sy = math.cos(ryaw), math.sin(ryaw)
            xw, zw = ug * cy + z1 * sy, -ug * sy + z1 * cy
            lon_r, lat_r = np.arctan2(xw, zw), np.arctan2(y1, np.hypot(xw, zw))
            px_i = ((lon_r / (2.0 * math.pi) + 0.5) * pw).astype(np.int32) % pw
            py_i = np.clip(((0.5 - lat_r / math.pi) * ph).astype(np.int32), 0, ph - 1)
            out_b = io.BytesIO()
            Image.fromarray(arr[py_i, px_i]).save(out_b, format="JPEG", quality=90)
            save_src(records, f"{name}.jpg", out_b.getvalue(), f"Google Street View pano {pid}",
                     f"GSV {name} (date={j.get('Data',{}).get('image_date')}, local_xy=({rx:.1f},{ry:.1f}), hdg={hdg:.1f}, pitch={pitch_deg})")
            gsv_meta.append({"name": name, "pano_id": pid, "date": j.get("Data", {}).get("image_date"),
                             "local_xy": [round(rx, 2), round(ry, 2)], "heading": round(hdg, 1), "pitch": pitch_deg})
        except Exception as e:
            print(f"  GSV {name} warn: {e}")
    if gsv_meta:
        save_src(records, "gsv_shots_meta.json", json.dumps(gsv_meta, indent=2).encode("utf-8"),
                 "Google Street View", "Metadata for Harrison Hall multi-angle Street View captures")

    # 5. Copy verified official Purdue photos & fetch current Purdue Housing Harrison page + room photos
    for sp, dn, note in [
        (ARCH_DIR / "sources" / "purdue_harrison_hall_exterior_hero.jpg", "purdue_harrison_exterior_hero.jpg",
         "Official Purdue Housing hero photo showing breeze-block solar screen, entrance plaza & brick towers"),
        (ARCH_DIR / "harrison_arch_photo.jpg", "purdue_harrison_entrance_and_tower.jpg",
         "Official Purdue photo showing glazed entrance pavilion, steps, HARRISON HALL brick lettering & blue spandrel bay"),
        (ARCH_DIR / "harrison_historic_photo.jpg", "purdue_harrison_facade_window_detail.jpg",
         "Close-up architectural photo showing variegated Purdue brick, sky-blue enamel spandrels & 3-tier awning windows"),
        (ARCH_DIR / "sources" / "purdue_oep_harrison_emergency_plan_2026-10-25.html", "purdue_oep_harr.html",
         "Purdue OEP HARR building emergency plan confirming 8-story N/S wings & 2-story center section"),
    ]:
        if sp.exists():
            save_src(records, dn, sp.read_bytes(), "Purdue University official archive", note)

    try:
        hurl = "https://www.purdue.edu/housing/housing-options/residence-halls/harrison.html"
        hbytes = fetch_bytes(hurl, timeout=20)
        save_src(records, "purdue_housing_harrison_live.html", hbytes, hurl, "Official Purdue Housing Harrison Hall page")
        htxt = hbytes.decode("utf-8", errors="ignore")
        img_urls = sorted(set(re.findall(r'src="([^"]*(?:harrison|Harrison)[^"]*\.(?:jpg|jpeg|png|webp))"', htxt)))
        for idx_i, rel in enumerate(img_urls[:8]):
            fu = urllib.parse.urljoin(hurl, rel)
            try:
                ib = fetch_bytes(fu, timeout=20)
                if len(ib) > 8000:
                    ext = Path(urllib.parse.urlparse(fu).path).suffix or ".jpg"
                    save_src(records, f"purdue_housing_photo_{idx_i+1:02d}{ext}", ib, fu, f"Official Purdue Housing Harrison photo ({rel})")
            except Exception as e:
                print(f"  Photo skip {fu}: {e}")
    except Exception as e:
        print(f"  Housing HTML warn: {e}")

    idx_doc = {"asset_id": "benjamin_harrison_hall", "source_count": len(records), "sources": [records[k] for k in sorted(records.keys())]}
    (SRC_DIR / "source_index.json").write_text(json.dumps(idx_doc, indent=2), encoding="utf-8")
    print(f"DONE! Total indexed sources: {len(records)}")


if __name__ == "__main__":
    main()
