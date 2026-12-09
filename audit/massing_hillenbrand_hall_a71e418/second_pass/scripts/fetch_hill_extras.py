"""Fetch 2018 3DEP NDHM roof heights, official Purdue Housing Hillenbrand photos, and Google Street View views."""
import hashlib
import json
import math
import re
import ssl
import struct
import urllib.parse
import urllib.request
from io import BytesIO
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
ASSET_ID = "massing_hillenbrand_hall_a71e418"
OUT_DIR = ROOT / "audit" / ASSET_ID / "second_pass" / "sources"
OUT_DIR.mkdir(parents=True, exist_ok=True)

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
HDR = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

ORIGIN_LAT, ORIGIN_LON = 40.4274, -86.9137
KX = 111412.84 * math.cos(math.radians(ORIGIN_LAT))
KY = 111040.0


def fetch_bytes(url, timeout=25):
    req = urllib.request.Request(url, headers=HDR)
    with urllib.request.urlopen(req, context=CTX, timeout=timeout) as r:
        return r.read(), r.headers.get("Content-Type", "")


def campus_to_lonlat(x, y):
    return ORIGIN_LON + x / KX, ORIGIN_LAT + y / KY


def lonlat_to_campus(lon, lat):
    return (lon - ORIGIN_LON) * KX, (lat - ORIGIN_LAT) * KY


def add_index(records, name, data, url, note):
    (OUT_DIR / name).write_bytes(data)
    sha = hashlib.sha256(data).hexdigest()
    records[name] = {"file": name, "bytes": len(data), "sha256": sha, "url": url, "note": note}
    print(f"  SAVED {name} ({len(data):,} B) sha={sha[:12]}")


def fetch_ndhm_heights(records):
    """Sample 2018 Indiana 5-ft 3DEP NDHM GeoTIFF for exact roof elevations of every Hillenbrand Hall zone."""
    import numpy as np
    try:
        from pyproj import Transformer
    except ImportError:
        Transformer = None
    try:
        import tifffile
    except ImportError:
        tifffile = None

    # Check if tile already downloaded in /tmp or fetch from Indiana S3
    tif_url = "https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/in2018_29951885_12_ndhm.tif"
    tif_cache = Path("/tmp/in2018_29951885_12_ndhm.tif")
    if not tif_cache.exists():
        print("  Downloading 2018 Indiana 5-ft NDHM tile...")
        data, _ = fetch_bytes(tif_url, timeout=45)
        tif_cache.write_bytes(data)
    print(f"  NDHM tile ready: {tif_cache.stat().st_size:,} B")

    # Read GeoTIFF using rasterio or GDAL or PIL/tifffile
    try:
        import rasterio
        with rasterio.open(str(tif_cache)) as src:
            arr = src.read(1)
            tr_inv = ~src.transform
            crs = src.crs
            tf = Transformer.from_crs("EPSG:4326", crs, always_xy=True)

            def sample_zone(xc, yc, r_m=4.0):
                vals = []
                for dx in (-r_m, -r_m * 0.5, 0.0, r_m * 0.5, r_m):
                    for dy in (-r_m, -r_m * 0.5, 0.0, r_m * 0.5, r_m):
                        lon, lat = campus_to_lonlat(xc + dx, yc + dy)
                        ex, ey = tf.transform(lon, lat)
                        col, row = tr_inv * (ex, ey)
                        c, r = int(round(col)), int(round(row))
                        if 0 <= r < arr.shape[0] and 0 <= c < arr.shape[1]:
                            v = float(arr[r, c])
                            if -5.0 < v < 300.0:
                                vals.append(v * 0.3048)  # SPW 5ft NDHM values are in US survey feet!
                if not vals:
                    return None
                vals.sort()
                n = len(vals)
                return {
                    "n": n,
                    "p10_m": round(vals[int(0.10 * (n - 1))], 2),
                    "med_m": round(vals[n // 2], 2),
                    "p90_m": round(vals[int(0.90 * (n - 1))], 2),
                    "max_m": round(vals[-1], 2),
                }

            zones_def = {
                "NW_Tower_NorthWing": (-1123.0, -35.0, 5.0),
                "NW_Tower_WestWing": (-1144.0, -58.0, 5.0),
                "NW_Tower_CornerCore": (-1123.0, -58.0, 5.0),
                "NW_Tower_NorthEndStair": (-1124.0, -22.0, 3.0),
                "NW_Tower_WestEndStair": (-1158.0, -58.0, 3.0),
                "SE_Tower_SouthWing": (-1082.0, -118.0, 5.0),
                "SE_Tower_EastWing": (-1061.0, -98.0, 5.0),
                "SE_Tower_CornerCore": (-1082.0, -98.0, 5.0),
                "SE_Tower_SouthEndStair": (-1084.0, -134.0, 3.0),
                "SE_Tower_EastEndStair": (-1047.0, -98.0, 3.0),
                "NE_Octagon_NW": (-1094.0, -48.0, 6.0),
                "NE_Octagon_NE": (-1072.0, -48.0, 6.0),
                "NE_Octagon_SE": (-1072.0, -70.0, 6.0),
                "NE_Dining_FlatDeck": (-1088.0, -64.0, 5.0),
                "SW_Diagonal_FlatRoof": (-1134.0, -92.0, 6.0),
                "SW_Diagonal_PitchedRidge": (-1126.0, -102.0, 5.0),
                "SW_Octagon_SouthLobby": (-1121.0, -122.0, 6.0),
                "SW_Service_EntryGable": (-1141.0, -118.0, 4.0),
            }
            out = {"tile": tif_cache.name, "source_url": tif_url, "crs": str(crs), "zones": {}}
            for zn, (zx, zy, zr) in zones_def.items():
                st = sample_zone(zx, zy, zr)
                out["zones"][zn] = st
                print(f"  NDHM {zn:26s}: {st}")
            add_index(records, "ndhm_heights_hillenbrand_2018.json",
                      json.dumps(out, indent=2).encode("utf-8"), tif_url,
                      "2018 Indiana 5-ft 3DEP LiDAR NDHM per-zone roof elevations for Hillenbrand Hall")
            return
    except Exception as e:
        print(f"  NDHM rasterio fallback notice: {e}")

    # Pure-Python fallback via GDAL/osgeo or PIL + ModelTiepointTag if rasterio unavailable
    try:
        img = Image.open(str(tif_cache))
        tags = img.tag_v2
        scale = tags.get(33550)   # ModelPixelScaleTag (sx, sy, sz)
        tie = tags.get(33922)     # ModelTiepointTag (i, j, k, x, y, z)
        arr = np.array(img, dtype=np.float32)
        print(f"  PIL GeoTIFF shape={arr.shape}, scale={scale}, tie={tie}")
        if Transformer is not None and scale and tie:
            tf = Transformer.from_crs("EPSG:4326", "EPSG:2966", always_xy=True)
            x0, y0 = tie[3], tie[4]
            sx, sy = scale[0], scale[1]

            def sample_z(xc, yc, r_m=4.0):
                vals = []
                for dx in (-r_m, -r_m * 0.5, 0.0, r_m * 0.5, r_m):
                    for dy in (-r_m, -r_m * 0.5, 0.0, r_m * 0.5, r_m):
                        lon, lat = campus_to_lonlat(xc + dx, yc + dy)
                        ex, ey = tf.transform(lon, lat)
                        c = int(round((ex - x0) / sx))
                        r = int(round((y0 - ey) / sy))
                        if 0 <= r < arr.shape[0] and 0 <= c < arr.shape[1]:
                            v = float(arr[r, c])
                            if -5.0 < v < 300.0:
                                vals.append(v * 0.3048)
                if not vals:
                    return None
                vals.sort()
                n = len(vals)
                return {"n": n, "p10_m": round(vals[int(0.1 * (n - 1))], 2),
                        "med_m": round(vals[n // 2], 2),
                        "p90_m": round(vals[int(0.9 * (n - 1))], 2),
                        "max_m": round(vals[-1], 2)}

            zones_def = {
                "NW_Tower_NorthWing": (-1123.0, -35.0, 5.0),
                "NW_Tower_WestWing": (-1144.0, -58.0, 5.0),
                "NW_Tower_CornerCore": (-1123.0, -58.0, 5.0),
                "NW_Tower_NorthEndStair": (-1124.0, -22.0, 3.0),
                "NW_Tower_WestEndStair": (-1158.0, -58.0, 3.0),
                "SE_Tower_SouthWing": (-1082.0, -118.0, 5.0),
                "SE_Tower_EastWing": (-1061.0, -98.0, 5.0),
                "SE_Tower_CornerCore": (-1082.0, -98.0, 5.0),
                "SE_Tower_SouthEndStair": (-1084.0, -134.0, 3.0),
                "SE_Tower_EastEndStair": (-1047.0, -98.0, 3.0),
                "NE_Octagon_NW": (-1094.0, -48.0, 6.0),
                "NE_Octagon_NE": (-1072.0, -48.0, 6.0),
                "NE_Octagon_SE": (-1072.0, -70.0, 6.0),
                "NE_Dining_FlatDeck": (-1088.0, -64.0, 5.0),
                "SW_Diagonal_FlatRoof": (-1134.0, -92.0, 6.0),
                "SW_Diagonal_PitchedRidge": (-1126.0, -102.0, 5.0),
                "SW_Octagon_SouthLobby": (-1121.0, -122.0, 6.0),
                "SW_Service_EntryGable": (-1141.0, -118.0, 4.0),
            }
            out = {"tile": tif_cache.name, "source_url": tif_url, "crs": "EPSG:2966", "zones": {}}
            for zn, (zx, zy, zr) in zones_def.items():
                st = sample_z(zx, zy, zr)
                out["zones"][zn] = st
                print(f"  NDHM {zn:26s}: {st}")
            add_index(records, "ndhm_heights_hillenbrand_2018.json",
                      json.dumps(out, indent=2).encode("utf-8"), tif_url,
                      "2018 Indiana 5-ft 3DEP LiDAR NDHM per-zone roof elevations for Hillenbrand Hall")
    except Exception as e:
        print(f"  NDHM PIL fallback error: {e}")


def fetch_purdue_housing(records):
    """Fetch official Purdue University Residences Hillenbrand Hall page & photos."""
    urls = [
        "https://housing.purdue.edu/my-housing/options/residence-halls/hillenbrand.html",
        "https://www.housing.purdue.edu/my-housing/options/residence-halls/hillenbrand.html",
    ]
    seen = set()
    for purl in urls:
        try:
            hb, _ = fetch_bytes(purl, timeout=20)
            html = hb.decode("utf-8", errors="ignore")
            add_index(records, "purdue_hillenbrand_housing.html", hb, purl, "Official Purdue University Residences Hillenbrand Hall page")
            imgs = re.findall(r'["\']([^"\']+\.(?:jpg|jpeg|png))["\']', html, re.I)
            cnt = 0
            for src in imgs:
                full = urllib.parse.urljoin(purl, src)
                if full in seen or any(k in full.lower() for k in ("logo", "icon", "sprite", "footer")):
                    continue
                seen.add(full)
                try:
                    ib, ct = fetch_bytes(full, timeout=15)
                    if len(ib) > 15000 and ("image" in ct.lower() or ib[:2] == b"\xff\xd8" or ib[:4] == b"\x89PNG"):
                        cnt += 1
                        ext = ".png" if ib[:4] == b"\x89PNG" else ".jpg"
                        slug = re.sub(r"[^a-z0-9]+", "_", Path(urllib.parse.urlparse(full).path).stem.lower()).strip("_")[:32]
                        add_index(records, f"purdue_hill_{cnt:02d}_{slug}{ext}", ib, full, f"Official Purdue Housing Hillenbrand Hall photo ({slug})")
                except Exception:
                    pass
            break
        except Exception as e:
            print(f"  WARN {purl}: {e}")


def fetch_gsv_panos(records):
    """Discover nearby Google Street View panoramas around Hillenbrand Hall and stitch rectilinear views."""
    import numpy as np
    # Sample street points around all 4 sides of Hillenbrand Hall (Third St N, McCormick Rd W, First St S, MacArthur E)
    probes = [
        ("sv_01_north_dining_octagons",   (-1084.0,   -2.0), (-1084.0,  -55.0), 10.0, 76.0),
        ("sv_02_nw_tower_north_3rd",      (-1135.0,   -2.0), (-1128.0,  -45.0), 15.0, 76.0),
        ("sv_03_ne_plaza_from_3rd",       (-1042.0,   -2.0), (-1082.0,  -62.0), 10.0, 76.0),
        ("sv_04_west_tower_mccormick",    (-1192.0,  -58.0), (-1140.0,  -60.0), 15.0, 78.0),
        ("sv_05_sw_diagonal_mccormick",   (-1192.0, -118.0), (-1128.0, -104.0), 10.0, 78.0),
        ("sv_06_south_entry_octagon",     (-1125.0, -162.0), (-1118.0, -115.0), 10.0, 78.0),
        ("sv_07_se_tower_south",          (-1062.0, -162.0), (-1078.0, -112.0), 15.0, 78.0),
        ("sv_08_east_tower_and_dining",   (-1018.0,  -78.0), (-1075.0,  -78.0), 12.0, 78.0),
    ]
    gsv_meta = []
    for name, (px, py), (tx, ty), pitch_deg, fov_deg in probes:
        lon, lat = campus_to_lonlat(px, py)
        # Google Street View GeoPhotoService metadata query
        meta_url = (
            "https://maps.googleapis.com/maps/api/js/GeoPhotoService.SingleImageSearch?"
            f"pb=!1m5!1sapiv3!5sUS!11m2!1m1!1b0!2m4!1m2!3d{lat:.7f}!4d{lon:.7f}!2d60!3m10!2m2!1sen!2sUS!9m1!1e2!11m4!1m3!1e2!2b1!3e2!4m10!1e1!1e2!1e3!1e4!1e8!1e6!5m1!1e2!6m1!1e2&callback=_xdc_._0"
        )
        try:
            raw, _ = fetch_bytes(meta_url, timeout=15)
            txt = raw.decode("utf-8", errors="ignore")
            m_pid = re.search(r'"([A-Za-z0-9_-]{22})"', txt)
            m_ll = re.findall(r'\[null,null,(40\.42[0-9]+),(-86\.92[0-9]+)\]', txt)
            m_yaw = re.search(r'\[([0-9]+\.[0-9]+),([0-9]+\.[0-9]+),([0-9]+\.[0-9]+)\]', txt)
            if not m_pid or not m_ll:
                print(f"  GSV {name}: no pano found near ({lat:.5f},{lon:.5f})")
                continue
            pid = m_pid.group(1)
            plat, plon = float(m_ll[0][0]), float(m_ll[0][1])
            pano_yaw = float(m_yaw.group(1)) if m_yaw else 0.0
            rx, ry = lonlat_to_campus(plon, plat)
            hdg = (math.degrees(math.atan2(tx - rx, ty - ry)) + 360.0) % 360.0
            # Fetch zoom=3 (8x4 tiles = 4096x2048 equirectangular) or zoom=2 (4x2 tiles = 2048x1024)
            z = 3
            cols, rows = 8, 4
            pano = Image.new("RGB", (cols * 512, rows * 512))
            ok_tiles = 0
            for ty_i in range(rows):
                for tx_i in range(cols):
                    tu = f"https://cbk0.google.com/cbk?output=tile&panoid={pid}&zoom={z}&x={tx_i}&y={ty_i}"
                    try:
                        tb, _ = fetch_bytes(tu, timeout=12)
                        im = Image.open(BytesIO(tb)).convert("RGB")
                        pano.paste(im, (tx_i * 512, ty_i * 512))
                        ok_tiles += 1
                    except Exception:
                        pass
            if ok_tiles < 16:
                print(f"  GSV {name}: only {ok_tiles} tiles for {pid}")
                continue
            # Rectilinear gnomonic projection from equirectangular pano
            W, H = 960, 640
            pano_arr = np.asarray(pano)
            ph, pw = pano_arr.shape[:2]
            rel_yaw = math.radians(hdg - pano_yaw)
            pitch = math.radians(pitch_deg)
            f = (W * 0.5) / math.tan(math.radians(fov_deg * 0.5))
            u_grid, v_grid = np.meshgrid(np.arange(W) - W * 0.5, (H * 0.5) - np.arange(H))
            # Camera local ray: +z forward, +x right, +y up
            x_c = u_grid
            y_c = v_grid
            z_c = np.full_like(x_c, f)
            # Pitch up around +x
            cp, sp = math.cos(pitch), math.sin(pitch)
            y_1 = y_c * cp + z_c * sp
            z_1 = -y_c * sp + z_c * cp
            x_1 = x_c
            # Yaw right around +y
            cy, sy = math.cos(rel_yaw), math.sin(rel_yaw)
            x_w = x_1 * cy + z_1 * sy
            z_w = -x_1 * sy + z_1 * cy
            y_w = y_1
            lon_r = np.arctan2(x_w, z_w)
            lat_r = np.arctan2(y_w, np.hypot(x_w, z_w))
            px_i = ((lon_r / (2.0 * math.pi) + 0.5) * pw).astype(np.int32) % pw
            py_i = np.clip(((0.5 - lat_r / math.pi) * ph).astype(np.int32), 0, ph - 1)
            out_img = Image.fromarray(pano_arr[py_i, px_i])
            buf = BytesIO()
            out_img.save(buf, format="JPEG", quality=90)
            add_index(records, f"{name}.jpg", buf.getvalue(),
                      f"Google Street View pano {pid}",
                      f"GSV rectilinear capture {name} (hdg={hdg:.1f}, pitch={pitch_deg}, pano_yaw={pano_yaw:.1f})")
            gsv_meta.append({"name": name, "pano_id": pid, "lat": plat, "lon": plon, "xy": [round(rx, 2), round(ry, 2)],
                             "pano_yaw": round(pano_yaw, 2), "heading": round(hdg, 1), "pitch": pitch_deg, "fov": fov_deg})
        except Exception as e:
            print(f"  GSV {name} warn: {e}")
    if gsv_meta:
        add_index(records, "gsv_shots_meta.json", json.dumps(gsv_meta, indent=2).encode("utf-8"),
                  "Google Street View", "Metadata for all Hillenbrand Hall GSV rectilinear captures")


def main():
    idx_path = OUT_DIR / "source_index.json"
    existing = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.exists() else {"sources": []}
    records = {s["file"]: s for s in existing.get("sources", [])}
    fetch_ndhm_heights(records)
    fetch_purdue_housing(records)
    fetch_gsv_panos(records)
    idx_path.write_text(json.dumps({
        "asset_id": ASSET_ID,
        "source_count": len(records),
        "sources": [records[k] for k in sorted(records.keys())],
    }, indent=2), encoding="utf-8")
    print(f"ALL DONE: {len(records)} total indexed primary sources.")


if __name__ == "__main__":
    main()
