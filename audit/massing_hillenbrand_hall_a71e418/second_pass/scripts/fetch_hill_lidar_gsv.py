"""Compute exact 2018 3DEP NDHM heights (pure-Python EPSG:2966) and fetch multi-angle GSV views for Hillenbrand Hall."""
import hashlib
import json
import math
import re
import ssl
import urllib.request
from io import BytesIO
from pathlib import Path
import numpy as np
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


def fetch_bytes(url, timeout=20):
    req = urllib.request.Request(url, headers=HDR)
    with urllib.request.urlopen(req, context=CTX, timeout=timeout) as r:
        return r.read(), r.headers.get("Content-Type", "")


def campus_to_lonlat(x, y):
    return ORIGIN_LON + x / KX, ORIGIN_LAT + y / KY


def lonlat_to_campus(lon, lat):
    return (lon - ORIGIN_LON) * KX, (lat - ORIGIN_LAT) * KY


def lonlat_to_epsg2966(lon_deg, lat_deg):
    """Exact NAD83 / Indiana West (ftUS, EPSG:2966) Transverse Mercator forward projection."""
    a = 6378137.0
    f = 1.0 / 298.257222101
    e2 = 2.0 * f - f * f
    ep2 = e2 / (1.0 - e2)
    k0 = 0.9999666666666667
    lat0 = math.radians(37.5)
    lon0 = math.radians(-87.08333333333333)
    fe_m = 900000.0
    fn_m = 250000.0
    usft = 1200.0 / 3937.0

    def meridian_arc(phi):
        e4 = e2 * e2
        e6 = e4 * e2
        return a * (
            (1.0 - e2 / 4.0 - 3.0 * e4 / 64.0 - 5.0 * e6 / 256.0) * phi
            - (3.0 * e2 / 8.0 + 3.0 * e4 / 32.0 + 45.0 * e6 / 1024.0) * math.sin(2.0 * phi)
            + (15.0 * e4 / 256.0 + 45.0 * e6 / 1024.0) * math.sin(4.0 * phi)
            - (35.0 * e6 / 3072.0) * math.sin(6.0 * phi)
        )

    phi = math.radians(lat_deg)
    lam = math.radians(lon_deg)
    sinp, cosp, tanp = math.sin(phi), math.cos(phi), math.tan(phi)
    N = a / math.sqrt(1.0 - e2 * sinp * sinp)
    T = tanp * tanp
    C = ep2 * cosp * cosp
    A = (lam - lon0) * cosp
    M = meridian_arc(phi)
    M0 = meridian_arc(lat0)
    x_m = fe_m + k0 * N * (
        A + (1.0 - T + C) * A**3 / 6.0 + (5.0 - 18.0 * T + T * T + 72.0 * C - 58.0 * ep2) * A**5 / 120.0
    )
    y_m = fn_m + k0 * (
        M - M0 + N * tanp * (
            A * A / 2.0 + (5.0 - T + 9.0 * C + 4.0 * C * C) * A**4 / 24.0
            + (61.0 - 58.0 * T + T * T + 600.0 * C - 330.0 * ep2) * A**6 / 720.0
        )
    )
    return x_m / usft, y_m / usft


def add_index(records, name, data, url, note):
    (OUT_DIR / name).write_bytes(data)
    sha = hashlib.sha256(data).hexdigest()
    records[name] = {"file": name, "bytes": len(data), "sha256": sha, "url": url, "note": note}
    print(f"  SAVED {name} ({len(data):,} B) sha={sha[:12]}")


def sample_ndhm(records):
    tif_url = "https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/in2018_29951885_12_ndhm.tif"
    tif_cache = Path("/tmp/in2018_29951885_12_ndhm.tif")
    # Also check West adjacent tile 29901885 just in case Hillenbrand crosses X=2995000 ft!
    lon_c, lat_c = campus_to_lonlat(-1103.0, -78.0)
    ex_c, ey_c = lonlat_to_epsg2966(lon_c, lat_c)
    print(f"  Hillenbrand EPSG:2966 center: E={ex_c:.1f} ft, N={ey_c:.1f} ft")

    tiles = []
    for tname in ("in2018_29951885_12_ndhm.tif", "in2018_29901885_12_ndhm.tif"):
        tp = Path(f"/tmp/{tname}")
        tu = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tname}"
        if not tp.exists():
            try:
                d, _ = fetch_bytes(tu, timeout=35)
                tp.write_bytes(d)
            except Exception as e:
                print(f"  Tile {tname} skip: {e}")
                continue
        im = Image.open(str(tp))
        tags = im.tag_v2
        sx, sy = tags[33550][0], tags[33550][1]
        x0, y0 = tags[33922][3], tags[33922][4]
        arr = np.array(im, dtype=np.float32)
        tiles.append((tname, arr, x0, y0, sx, sy))
        print(f"  Loaded {tname}: x0={x0}, y0={y0}, shape={arr.shape}")

    def query_ft(ex, ey):
        for _, arr, x0, y0, sx, sy in tiles:
            c = int(round((ex - x0) / sx))
            r = int(round((y0 - ey) / sy))
            if 0 <= r < arr.shape[0] and 0 <= c < arr.shape[1]:
                v = float(arr[r, c])
                if -5.0 < v < 300.0:
                    return v * 0.3048
        return None

    zones_def = {
        "NW_Tower_NorthWing": (-1123.0, -35.0, 5.0),
        "NW_Tower_WestWing": (-1144.0, -58.0, 5.0),
        "NW_Tower_CornerCore": (-1123.0, -58.0, 4.0),
        "NW_Tower_NorthEndStair": (-1124.0, -22.0, 2.5),
        "NW_Tower_WestEndStair": (-1158.0, -58.0, 2.5),
        "SE_Tower_SouthWing": (-1082.0, -118.0, 5.0),
        "SE_Tower_EastWing": (-1061.0, -98.0, 5.0),
        "SE_Tower_CornerCore": (-1082.0, -98.0, 4.0),
        "SE_Tower_SouthEndStair": (-1084.0, -134.0, 2.5),
        "SE_Tower_EastEndStair": (-1047.0, -98.0, 2.5),
        "NE_Octagon_NW": (-1094.0, -48.0, 6.0),
        "NE_Octagon_NE": (-1072.0, -48.0, 6.0),
        "NE_Octagon_SE": (-1072.0, -70.0, 6.0),
        "NE_Dining_FlatDeck": (-1088.0, -64.0, 4.5),
        "SW_Diagonal_FlatRoof": (-1134.0, -92.0, 5.5),
        "SW_Diagonal_PitchedRidge": (-1126.0, -102.0, 5.0),
        "SW_Octagon_SouthLobby": (-1121.0, -122.0, 6.0),
        "SW_Service_EntryGable": (-1141.0, -118.0, 4.0),
        "Grade_North_Plaza": (-1083.0, -30.0, 3.0),
        "Grade_South_Drive": (-1105.0, -145.0, 3.0),
    }
    out = {"crs": "EPSG:2966", "zones": {}}
    for zn, (zx, zy, zr) in zones_def.items():
        vals = []
        for dx in np.linspace(-zr, zr, 7):
            for dy in np.linspace(-zr, zr, 7):
                lon, lat = campus_to_lonlat(zx + dx, zy + dy)
                ex, ey = lonlat_to_epsg2966(lon, lat)
                v = query_ft(ex, ey)
                if v is not None:
                    vals.append(v)
        if vals:
            vals.sort()
            n = len(vals)
            st = {"n": n, "p10_m": round(vals[int(0.1 * (n - 1))], 2),
                  "med_m": round(vals[n // 2], 2),
                  "p90_m": round(vals[int(0.9 * (n - 1))], 2),
                  "max_m": round(vals[-1], 2)}
            out["zones"][zn] = st
            print(f"  NDHM {zn:26s}: p10={st['p10_m']:5.2f} med={st['med_m']:5.2f} p90={st['p90_m']:5.2f} max={st['max_m']:5.2f} m")
    add_index(records, "ndhm_heights_hillenbrand_2018.json", json.dumps(out, indent=2).encode("utf-8"),
              tif_url, "2018 Indiana 5-ft 3DEP LiDAR NDHM verified per-zone roof elevations for Hillenbrand Hall")


def fetch_gsv(records):
    """Fetch real Google Street View rectilinear views around Hillenbrand Hall (3rd St, McCormick Rd, 1st St, MacArthur)."""
    probes = [
        ("sv_01_north_dining_3rd_st",     (-1084.0,   12.0), (-1084.0,  -55.0),  8.0, 76.0),
        ("sv_02_nw_tower_3rd_st",         (-1145.0,   12.0), (-1130.0,  -45.0), 14.0, 76.0),
        ("sv_03_ne_plaza_3rd_st",         (-1035.0,   12.0), (-1078.0,  -62.0), 10.0, 76.0),
        ("sv_04_west_tower_mccormick",    (-1198.0,  -58.0), (-1135.0,  -58.0), 14.0, 78.0),
        ("sv_05_sw_diagonal_mccormick",   (-1198.0, -118.0), (-1130.0, -102.0), 10.0, 78.0),
        ("sv_06_south_entry_loop",        (-1125.0, -172.0), (-1118.0, -115.0), 10.0, 78.0),
        ("sv_07_se_tower_south",          (-1060.0, -172.0), (-1078.0, -112.0), 14.0, 78.0),
        ("sv_08_east_macarthur_dr",       (-1008.0,  -78.0), (-1075.0,  -78.0), 12.0, 78.0),
    ]
    gsv_meta = []
    for name, (px, py), (tx, ty), pitch_deg, fov_deg in probes:
        lon, lat = campus_to_lonlat(px, py)
        url = f"https://cbks0.google.com/cbk?output=json&ll={lat:.6f},{lon:.6f}&radius=120"
        try:
            raw, _ = fetch_bytes(url, timeout=15)
            j = json.loads(raw.decode("utf-8", errors="ignore"))
            loc = j.get("Location", {})
            proj = j.get("Projection", {})
            pid = loc.get("panoId")
            if not pid:
                print(f"  GSV {name}: no panoId in cbk json")
                continue
            plat, plon = float(loc["lat"]), float(loc["lng"])
            pano_yaw = float(proj.get("pano_yaw_deg", 0.0))
            rx, ry = lonlat_to_campus(plon, plat)
            hdg = (math.degrees(math.atan2(tx - rx, ty - ry)) + 360.0) % 360.0
            z = 3
            cols, rows = 8, 4
            pano = Image.new("RGB", (cols * 512, rows * 512))
            ok = 0
            for ty_i in range(rows):
                for tx_i in range(cols):
                    tu = f"https://cbk0.google.com/cbk?output=tile&panoid={pid}&zoom={z}&x={tx_i}&y={ty_i}"
                    try:
                        tb, _ = fetch_bytes(tu, timeout=10)
                        im = Image.open(BytesIO(tb)).convert("RGB")
                        pano.paste(im, (tx_i * 512, ty_i * 512))
                        ok += 1
                    except Exception:
                        pass
            if ok < 16:
                continue
            W, H = 960, 640
            arr = np.asarray(pano)
            ph, pw = arr.shape[:2]
            rel_yaw = math.radians(hdg - pano_yaw)
            pitch = math.radians(pitch_deg)
            f = (W * 0.5) / math.tan(math.radians(fov_deg * 0.5))
            ug, vg = np.meshgrid(np.arange(W) - W * 0.5, (H * 0.5) - np.arange(H))
            zc = np.full_like(ug, f)
            cp, sp = math.cos(pitch), math.sin(pitch)
            y1 = vg * cp + zc * sp
            z1 = -vg * sp + zc * cp
            cy, sy = math.cos(rel_yaw), math.sin(rel_yaw)
            xw = ug * cy + z1 * sy
            zw = -ug * sy + z1 * cy
            lon_r = np.arctan2(xw, zw)
            lat_r = np.arctan2(y1, np.hypot(xw, zw))
            px_i = ((lon_r / (2.0 * math.pi) + 0.5) * pw).astype(np.int32) % pw
            py_i = np.clip(((0.5 - lat_r / math.pi) * ph).astype(np.int32), 0, ph - 1)
            out_img = Image.fromarray(arr[py_i, px_i])
            buf = BytesIO()
            out_img.save(buf, format="JPEG", quality=90)
            add_index(records, f"{name}.jpg", buf.getvalue(), f"Google Street View pano {pid}",
                      f"GSV {name} (date={j.get('Data',{}).get('image_date')}, hdg={hdg:.1f}, pitch={pitch_deg})")
            gsv_meta.append({"name": name, "pano_id": pid, "date": j.get("Data", {}).get("image_date"),
                             "lat": plat, "lon": plon, "xy": [round(rx, 2), round(ry, 2)],
                             "pano_yaw": round(pano_yaw, 2), "heading": round(hdg, 1), "pitch": pitch_deg})
        except Exception as e:
            print(f"  GSV {name} warn: {e}")
    if gsv_meta:
        add_index(records, "gsv_shots_meta.json", json.dumps(gsv_meta, indent=2).encode("utf-8"),
                  "Google Street View", "Metadata for Hillenbrand Hall GSV captures")


def main():
    idx_path = OUT_DIR / "source_index.json"
    existing = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.exists() else {"sources": []}
    records = {s["file"]: s for s in existing.get("sources", [])}
    sample_ndhm(records)
    fetch_gsv(records)
    idx_path.write_text(json.dumps({
        "asset_id": ASSET_ID,
        "source_count": len(records),
        "sources": [records[k] for k in sorted(records.keys())],
    }, indent=2), encoding="utf-8")
    print(f"TOTAL INDEXED SOURCES: {len(records)}")


if __name__ == "__main__":
    main()
