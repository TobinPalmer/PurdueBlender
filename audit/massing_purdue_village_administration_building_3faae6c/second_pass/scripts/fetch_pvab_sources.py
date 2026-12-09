"""Fetch & SHA-256 index Purdue GIS FID 524, Esri z19 aerial + Wayback, 2018 3DEP LiDAR NDHM, and GSV views for R189 PVAB."""
import hashlib
import json
import math
import shutil
import ssl
import urllib.request
from io import BytesIO
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
ASSET_ID = "massing_purdue_village_administration_building_3faae6c"
LEGACY_SRC = ROOT / "audit" / ASSET_ID / "sources"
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


def save_file(name, data, records, url, note):
    (OUT_DIR / name).write_bytes(data)
    sha = hashlib.sha256(data).hexdigest()
    records[name] = {"file": name, "bytes": len(data), "sha256": sha, "url": url, "note": note}
    print(f"  SAVED {name} ({len(data):,} B) sha={sha[:12]}")


def lonlat_to_campus(lon, lat):
    return (lon - ORIGIN_LON) * KX, (lat - ORIGIN_LAT) * KY


def campus_to_lonlat(x, y):
    return ORIGIN_LON + x / KX, ORIGIN_LAT + y / KY


def deg2tile_f(lat_deg, lon_deg, zoom):
    lat_rad = math.radians(lat_deg)
    n = 2.0 ** zoom
    xt = (lon_deg + 180.0) / 360.0 * n
    yt = (1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n
    return xt, yt


def lonlat_to_epsg2966(lon_deg, lat_deg):
    a = 6378137.0
    f = 1.0 / 298.257222101
    e2 = 2.0 * f - f * f
    ep2 = e2 / (1.0 - e2)
    k0 = 0.9999666666666667
    lat0 = math.radians(37.5)
    lon0 = math.radians(-87.08333333333333)
    fe_m, fn_m = 900000.0, 250000.0
    usft = 1200.0 / 3937.0

    def meridian_arc(phi):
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
    M, M0 = meridian_arc(phi), meridian_arc(lat0)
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


def fetch_aerial(ring, lat_c, lon_c, records, prefix, tile_url_tpl, note_base):
    zoom = 19
    xt_c, yt_c = deg2tile_f(lat_c, lon_c, zoom)
    tx0, ty0 = int(xt_c), int(yt_c)
    canvas = Image.new("RGB", (1024, 1024))
    for dy in (-2, -1, 0, 1):
        for dx in (-2, -1, 0, 1):
            u = tile_url_tpl.format(z=zoom, y=ty0 + dy, x=tx0 + dx)
            td, _ = fetch_bytes(u)
            canvas.paste(Image.open(BytesIO(td)).convert("RGB"), ((dx + 2) * 256, (dy + 2) * 256))
    px_c = (xt_c - (tx0 - 2)) * 256.0
    py_c = (yt_c - (ty0 - 2)) * 256.0
    half = 280
    box = (max(0, int(px_c - half)), max(0, int(py_c - half)), min(1024, int(px_c + half)), min(1024, int(py_c + half)))
    crop = canvas.crop(box)
    buf = BytesIO()
    crop.save(buf, format="JPEG", quality=95)
    save_file(f"{prefix}.jpg", buf.getvalue(), records, tile_url_tpl, f"{note_base} clean")

    ov = crop.copy()
    draw = ImageDraw.Draw(ov)
    poly_px = [((deg2tile_f(lat, lon, zoom)[0] - (tx0 - 2)) * 256.0 - box[0],
                (deg2tile_f(lat, lon, zoom)[1] - (ty0 - 2)) * 256.0 - box[1]) for lon, lat in ring]
    draw.line(poly_px, fill=(0, 255, 255), width=2)
    for i, (px, py) in enumerate(poly_px[:-1]):
        draw.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(255, 255, 0))
        draw.text((px + 5, py - 6), f"V{i}", fill=(255, 255, 0))
    buf2 = BytesIO()
    ov.save(buf2, format="JPEG", quality=95)
    save_file(f"{prefix}_gis_overlay.jpg", buf2.getvalue(), records, tile_url_tpl, f"{note_base} + FID 524 V0..V13 overlay")


def main():
    records = {}

    # 1. Copy authoritative first-pass archival & GIS sources into second_pass/sources/
    for fn, url, note in [
        ("arcgis_fid524_raw.json", "Purdue ArcGIS FID 524", "Authoritative Purdue Campus GIS FID 524 14-vertex footprint for PVAB"),
        ("osm_way_283274993_raw.json", "https://www.openstreetmap.org/way/283274993", "OSM way 283274993 footprint corroboration"),
        ("historic_database_record74_payload.json", "https://collections.lib.purdue.edu/campus/buildings/74", "Official Purdue Archives historic database record 74 (1980, 23,360 sq ft)"),
        ("purdue_archives_building74.jpeg", "https://collections.lib.purdue.edu/campus/images/buildings/74-purdue-village-administration-building.jpeg", "Official Purdue Archives exterior entrance photograph of PVAB"),
    ]:
        p = LEGACY_SRC / fn
        if p.exists():
            save_file(fn, p.read_bytes(), records, url, note)

    # 2. Analyze exact 14-vertex FID 524 geometry & local rotated frame
    gis = json.loads((LEGACY_SRC / "arcgis_fid524_raw.json").read_text(encoding="utf-8"))
    ring = gis["features"][0]["geometry"]["rings"][0]
    pts = [lonlat_to_campus(lon, lat) for lon, lat in ring[:-1]]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cx, cy = 0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys))
    lon_c, lat_c = campus_to_lonlat(cx, cy)
    print(f"PVAB FID 524: verts={len(pts)} X=[{min(xs):.3f}, {max(xs):.3f}] Y=[{min(ys):.3f}, {max(ys):.3f}] center=({cx:.3f}, {cy:.3f}) lat/lon=({lat_c:.6f}, {lon_c:.6f})")
    verts_info = []
    for i, (x, y) in enumerate(pts):
        nx, ny = pts[(i + 1) % len(pts)]
        L = math.hypot(nx - x, ny - y)
        ang = math.degrees(math.atan2(ny - y, nx - x))
        verts_info.append({"v": i, "x": round(x, 4), "y": round(y, 4), "edge_len_m": round(L, 3), "edge_ang_deg": round(ang, 2)})
        print(f"  V{i:02d}: ({x:9.3f}, {y:9.3f}) -> V{(i+1)%len(pts):02d} len={L:6.2f}m ang={ang:7.2f}deg")
    save_file("pvab_gis_vertices_analysis.json", json.dumps({"center_xy": [round(cx, 4), round(cy, 4)], "center_latlon": [round(lat_c, 6), round(lon_c, 6)], "vertices": verts_info}, indent=2).encode(), records, "Derived from arcgis_fid524_raw.json", "Exact 14-vertex campus coordinate and edge-angle breakdown")

    # 3. Fetch Esri World Imagery z19 (current) + Esri Wayback 2019 (release 11135) so we see both current & pre-redevelopment roof!
    fetch_aerial(ring, lat_c, lon_c, records, "esri_z19_pvab_current",
                 "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
                 "Esri World Imagery z19 current")
    try:
        fetch_aerial(ring, lat_c, lon_c, records, "esri_z19_pvab_wayback_2019",
                     "https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/11135/{z}/{y}/{x}",
                     "Esri Wayback 2019 z19")
    except Exception as e:
        print(f"  Wayback warn: {e}")

    # 4. Exact 2018 Indiana 5-ft 3DEP LiDAR NDHM sampling across the ENTIRE PVAB footprint + heatmap!
    ex_c, ey_c = lonlat_to_epsg2966(lon_c, lat_c)
    te = int(ex_c // 5000) * 5000
    tn = int(ey_c // 5000) * 5000
    print(f"PVAB EPSG:2966 center: E={ex_c:.1f} ft, N={ey_c:.1f} ft -> base tile {te//1000:04d}{tn//1000:04d}")
    tiles = []
    for de in (0, -5000, 5000):
        for dn in (0, -5000, 5000):
            tcode = f"{(te+de)//1000:04d}{(tn+dn)//1000:04d}"
            tname = f"in2018_{tcode}_12_ndhm.tif"
            tp = Path(f"/tmp/{tname}")
            tu = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tname}"
            if not tp.exists():
                if de != 0 or dn != 0:
                    continue
                try:
                    d, _ = fetch_bytes(tu, timeout=40)
                    tp.write_bytes(d)
                except Exception as e:
                    print(f"  NDHM tile {tname} fail: {e}")
                    continue
            im = Image.open(str(tp))
            tags = im.tag_v2
            sx, sy = tags[33550][0], tags[33550][1]
            x0, y0 = tags[33922][3], tags[33922][4]
            arr = np.array(im, dtype=np.float32)
            tiles.append((tname, tu, arr, x0, y0, sx, sy))
            print(f"  Loaded NDHM {tname}: x0={x0}, y0={y0}, shape={arr.shape}")

    if tiles:
        def q_ndhm(x_c, y_c):
            lo, la = campus_to_lonlat(x_c, y_c)
            ex, ey = lonlat_to_epsg2966(lo, la)
            for _, _, arr, x0, y0, sx, sy in tiles:
                c = int(round((ex - x0) / sx))
                r = int(round((y0 - ey) / sy))
                if 0 <= r < arr.shape[0] and 0 <= c < arr.shape[1]:
                    v = float(arr[r, c])
                    if -5.0 < v < 200.0:
                        return v * 0.3048
            return None

        # Sample dense 1m grid over bbox + generate visual NDHM heightmap PNG with GIS overlay!
        gx0, gx1 = min(xs) - 10.0, max(xs) + 10.0
        gy0, gy1 = min(ys) - 10.0, max(ys) + 10.0
        W_h, H_h = int(gx1 - gx0), int(gy1 - gy0)
        grid = np.zeros((H_h, W_h), dtype=np.float32)
        for j in range(H_h):
            yy = gy1 - j
            for i in range(W_h):
                xx = gx0 + i
                val = q_ndhm(xx, yy)
                grid[j, i] = val if val is not None else 0.0
        # Render colorized NDHM heightmap (0..10m) with GIS polygon overlay
        norm = np.clip(grid / 10.0, 0.0, 1.0)
        rgb = np.zeros((H_h, W_h, 3), dtype=np.uint8)
        rgb[..., 0] = (np.clip(norm * 2.0 - 0.5, 0, 1) * 255).astype(np.uint8)
        rgb[..., 1] = (np.clip(1.0 - np.abs(norm - 0.5) * 2.0, 0, 1) * 255).astype(np.uint8)
        rgb[..., 2] = (np.clip(1.0 - norm * 2.0, 0, 1) * 255).astype(np.uint8)
        hm = Image.fromarray(rgb).resize((W_h * 6, H_h * 6), Image.NEAREST)
        dr = ImageDraw.Draw(hm)
        p_hm = [((x - gx0) * 6.0, (gy1 - y) * 6.0) for x, y in pts + [pts[0]]]
        dr.line(p_hm, fill=(255, 255, 255), width=3)
        for i, (px, py) in enumerate(p_hm[:-1]):
            dr.text((px + 4, py - 6), f"V{i}", fill=(255, 255, 0))
        buf_h = BytesIO()
        hm.save(buf_h, format="PNG")
        save_file("ndhm_2018_pvab_heightmap.png", buf_h.getvalue(), records, tiles[0][1], "2018 Indiana 5-ft 3DEP NDHM heightmap (0-10m) with GIS FID 524 polygon")

        # Sample named zones inside the footprint
        zones = {
            "NW_Office_Wing_Center": (-880.0, -778.0, 4.0),
            "NW_Entry_Notch_Area": (-871.0, -781.0, 3.0),
            "NE_Main_Hall_North": (-852.0, -779.0, 5.0),
            "NE_Main_Hall_East": (-846.0, -792.0, 5.0),
            "Center_Core": (-865.0, -796.0, 5.0),
            "SW_Shops_Wing_Mid": (-880.0, -808.0, 5.0),
            "SW_Shops_Wing_End": (-891.0, -818.0, 4.0),
            "SW_Dock_Projection": (-896.0, -823.0, 2.5),
            "SE_Edge_Mid": (-863.0, -813.0, 4.0),
            "Grade_North_Lot": (-855.0, -752.0, 4.0),
            "Grade_South_Harrison": (-848.0, -836.0, 4.0),
            "Grade_West_Yard": (-912.0, -800.0, 4.0),
        }
        ndhm_out = {"tile": tiles[0][0], "crs": "EPSG:2966", "zones": {}}
        for zn, (zx, zy, zr) in zones.items():
            vals = []
            for dx in np.linspace(-zr, zr, 7):
                for dy in np.linspace(-zr, zr, 7):
                    v = q_ndhm(zx + dx, zy + dy)
                    if v is not None:
                        vals.append(v)
            if vals:
                vals.sort()
                n = len(vals)
                st = {"n": n, "p10_m": round(vals[int(0.1 * (n - 1))], 2), "med_m": round(vals[n // 2], 2),
                      "p90_m": round(vals[int(0.9 * (n - 1))], 2), "max_m": round(vals[-1], 2)}
                ndhm_out["zones"][zn] = st
                print(f"  NDHM {zn:24s}: p10={st['p10_m']:5.2f} med={st['med_m']:5.2f} p90={st['p90_m']:5.2f} max={st['max_m']:5.2f} m")
        save_file("ndhm_heights_pvab_2018.json", json.dumps(ndhm_out, indent=2).encode(), records, tiles[0][1], "Per-zone 2018 3DEP LiDAR NDHM heights for PVAB")

    # 5. Probe Google Street View all around PVAB (Harrison St, Nimitz Dr, Airport Rd, NW/NE/SE/SW!)
    probes = [
        ("sv_01_north_lot_entry",      (-864.0, -748.0), (-868.0, -786.0), 4.0, 74.0),
        ("sv_02_ne_corner",            (-820.0, -765.0), (-858.0, -792.0), 4.0, 74.0),
        ("sv_03_east_harrison",        (-818.0, -812.0), (-860.0, -798.0), 4.0, 76.0),
        ("sv_04_se_harrison_facade",   (-852.0, -844.0), (-868.0, -802.0), 4.0, 78.0),
        ("sv_05_south_harrison_sw",    (-888.0, -858.0), (-882.0, -812.0), 4.0, 78.0),
        ("sv_06_sw_service_yard",      (-926.0, -834.0), (-886.0, -812.0), 4.0, 76.0),
        ("sv_07_west_wing",            (-926.0, -782.0), (-880.0, -786.0), 4.0, 76.0),
        ("sv_08_nw_corner",            (-904.0, -750.0), (-878.0, -780.0), 4.0, 76.0),
    ]
    seen_pids = set()
    gsv_meta = []
    for name, (px, py), (tx, ty), pitch_deg, fov_deg in probes:
        lon, lat = campus_to_lonlat(px, py)
        url = f"https://cbks0.google.com/cbk?output=json&ll={lat:.6f},{lon:.6f}&radius=160"
        try:
            raw, _ = fetch_bytes(url, timeout=15)
            j = json.loads(raw.decode("utf-8", errors="ignore"))
            loc = j.get("Location", {})
            proj = j.get("Projection", {})
            pid = loc.get("panoId")
            if not pid:
                print(f"  GSV {name}: no pano within 160m")
                continue
            plat, plon = float(loc["lat"]), float(loc["lng"])
            rx, ry = lonlat_to_campus(plon, plat)
            dist = math.hypot(rx - cx, ry - cy)
            print(f"  GSV {name}: pid={pid} date={j.get('Data',{}).get('image_date')} xy=({rx:.1f},{ry:.1f}) dist={dist:.1f}m")
            if pid in seen_pids and dist > 60:
                continue
            seen_pids.add(pid)
            pano_yaw = float(proj.get("pano_yaw_deg", 0.0))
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
                        pano.paste(Image.open(BytesIO(tb)).convert("RGB"), (tx_i * 512, ty_i * 512))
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
            y1, z1 = vg * cp + zc * sp, -vg * sp + zc * cp
            cy_r, sy_r = math.cos(rel_yaw), math.sin(rel_yaw)
            xw, zw = ug * cy_r + z1 * sy_r, -ug * sy_r + z1 * cy_r
            lon_r = np.arctan2(xw, zw)
            lat_r = np.arctan2(y1, np.hypot(xw, zw))
            px_i = ((lon_r / (2.0 * math.pi) + 0.5) * pw).astype(np.int32) % pw
            py_i = np.clip(((0.5 - lat_r / math.pi) * ph).astype(np.int32), 0, ph - 1)
            buf = BytesIO()
            Image.fromarray(arr[py_i, px_i]).save(buf, format="JPEG", quality=90)
            save_file(f"{name}.jpg", buf.getvalue(), records, f"GSV pano {pid}",
                      f"GSV {name} date={j.get('Data',{}).get('image_date')} dist={dist:.1f}m hdg={hdg:.1f}")
            gsv_meta.append({"name": name, "pano_id": pid, "date": j.get("Data", {}).get("image_date"),
                             "xy": [round(rx, 2), round(ry, 2)], "dist_m": round(dist, 1), "heading": round(hdg, 1)})
        except Exception as e:
            print(f"  GSV {name} warn: {e}")

    if gsv_meta:
        save_file("gsv_shots_meta.json", json.dumps(gsv_meta, indent=2).encode(), records, "Google Street View", "GSV capture metadata for PVAB")

    (OUT_DIR / "source_index.json").write_text(json.dumps({
        "asset_id": ASSET_ID,
        "source_count": len(records),
        "sources": [records[k] for k in sorted(records.keys())],
    }, indent=2), encoding="utf-8")
    print(f"DONE! TOTAL INDEXED SOURCES: {len(records)}")


if __name__ == "__main__":
    main()
