"""Fetch authoritative Phase 1 primary sources for Rank 195: Delta Zeta (825 Hilltop Dr, GIS FID 752)."""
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
SRC_DIR = REPO_ROOT / "audit" / "massing_house_301841601_7ae6159" / "second_pass" / "sources"
SRC_DIR.mkdir(parents=True, exist_ok=True)
LEGACY_GIS = REPO_ROOT / "audit" / "delta_zeta_fid752" / "sources" / "purdue_gis_fid752_2026-10-28_3857.json"

MANIFEST = json.loads((REPO_ROOT / "modular" / "manifest.json").read_text(encoding="utf-8"))
ORIG_LAT = float(MANIFEST["origin"]["lat"])
ORIG_LON = float(MANIFEST["origin"]["lon"])
KY = float(MANIFEST["origin"].get("latitude_to_meters", 111040.0))
KX = float(MANIFEST["origin"].get("longitude_to_meters", 84810.60))

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
HDR = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def fetch_bytes(url, data=None, headers=None, timeout=25):
    h = dict(HDR)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, context=CTX, timeout=timeout) as r:
        return r.read()


def save_src(records, fname, data, url, note):
    (SRC_DIR / fname).write_bytes(data)
    sha = hashlib.sha256(data).hexdigest()
    records[fname] = {"file": fname, "bytes": len(data), "sha256": sha, "url": url, "note": note}
    print(f"  SAVED {fname:42s} ({len(data):>9,} B) sha={sha[:12]}")


def merc3857_to_lonlat(mx, my):
    R = 6378137.0
    lon = math.degrees(mx / R)
    lat = math.degrees(2.0 * math.atan(math.exp(my / R)) - math.pi * 0.5)
    return lon, lat


def lonlat_to_campus(lon, lat):
    return (lon - ORIG_LON) * KX, (lat - ORIG_LAT) * KY


def campus_to_lonlat(wx, wy):
    return ORIG_LON + wx / KX, ORIG_LAT + wy / KY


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


def discover_gsv(lat, lon, radius=80):
    url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = [
        ["apiv3"],
        [[None, None, lat, lon], radius],
        [None, ["en", "US"], None, None, None, None, None, None, [2], None, [[[2, True, 2]]]],
        [[1, 2, 3, 4, 8, 6]],
    ]
    raw = fetch_bytes(url, data=json.dumps(payload).encode(),
                      headers={"Content-Type": "application/json+protobuf"}, timeout=15).decode("utf-8", errors="ignore")
    m_id = re.search(r'"([A-Za-z0-9_-]{22})"', raw)
    coords = re.findall(r'\[\s*null\s*,\s*null\s*,\s*(40\.\d+)\s*,\s*(-86\.\d+)\s*\]', raw)
    dates = re.findall(r'\[(20\d{2})\s*,\s*(\d{1,2})\]', raw)
    if m_id and coords:
        return {
            "panoid": m_id.group(1),
            "lat": float(coords[0][0]),
            "lon": float(coords[0][1]),
            "date": f"{dates[0][0]}-{int(dates[0][1]):02d}" if dates else "unknown",
        }
    return None


def main():
    records = {}

    # 1. Purdue GIS FID 752 Polygon & Orthonormal Building Frame
    raw_gis = LEGACY_GIS.read_bytes()
    save_src(records, "purdue_gis_fid752_3857.json", raw_gis,
             "https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?objectIds=752",
             "Purdue GIS BuildingShapesZip4 FID 752 (Delta Zeta, SODZ, 825 Hilltop Dr, 11 vertices, WKID 3857)")
    gis = json.loads(raw_gis.decode("utf-8"))
    feat = gis["features"][0]
    attrs = feat["attributes"]
    ring_3857 = feat["geometry"]["rings"][0]
    ring_ll = [merc3857_to_lonlat(x, y) for x, y in ring_3857]
    ring_xy = [lonlat_to_campus(lon, lat) for lon, lat in ring_ll]
    c_lon = sum(p[0] for p in ring_ll[:-1]) / (len(ring_ll) - 1)
    c_lat = sum(p[1] for p in ring_ll[:-1]) / (len(ring_ll) - 1)
    cx = sum(p[0] for p in ring_xy[:-1]) / (len(ring_xy) - 1)
    cy = sum(p[1] for p in ring_xy[:-1]) / (len(ring_xy) - 1)

    # Principal axis from longest South edge v0 -> v1 (or v1 -> v0 so +U points East-SE along Hilltop Dr!)
    dx0 = ring_xy[0][0] - ring_xy[1][0]
    dy0 = ring_xy[0][1] - ring_xy[1][1]
    theta = math.atan2(dy0, dx0)
    ct, st = math.cos(theta), math.sin(theta)
    uv_ring = []
    for x, y in ring_xy[:-1]:
        rx, ry = x - cx, y - cy
        u = rx * ct + ry * st
        v = -rx * st + ry * ct
        uv_ring.append([round(u, 4), round(v, 4)])

    xs = [p[0] for p in ring_xy[:-1]]
    ys = [p[1] for p in ring_xy[:-1]]
    print(f"Delta Zeta FID 752 ({attrs['ADDRESS']}): centroid=({c_lat:.6f}, {c_lon:.6f}) | world=({cx:.2f}, {cy:.2f})")
    print(f"  World X=[{min(xs):.4f}, {max(xs):.4f}] ({max(xs)-min(xs):.2f}m), Y=[{min(ys):.4f}, {max(ys):.4f}] ({max(ys)-min(ys):.2f}m)")
    print(f"  Principal axis theta={math.degrees(theta):.4f} deg ({theta:.6f} rad)")
    for i, ((wx, wy), (u, v)) in enumerate(zip(ring_xy[:-1], uv_ring)):
        nxt = uv_ring[(i + 1) % len(uv_ring)]
        el = math.hypot(nxt[0] - u, nxt[1] - v)
        print(f"  v{i:02d}: world=({wx:8.3f}, {wy:7.3f}) | uv=({u:7.3f}, {v:7.3f}) | edge_len={el:6.3f} m")

    poly_doc = {
        "fid": 752, "bldg_abbr": attrs["BLDG_ABBR"], "name": attrs["BUILDING_N"], "address": attrs["ADDRESS"],
        "centroid_latlon": [round(c_lat, 6), round(c_lon, 6)],
        "origin_world_xy": [round(cx, 4), round(cy, 4)],
        "theta_rad": round(theta, 6), "theta_deg": round(math.degrees(theta), 4),
        "world_bounds_x": [round(min(xs), 4), round(max(xs), 4)],
        "world_bounds_y": [round(min(ys), 4), round(max(ys), 4)],
        "world_ring": [[round(x, 4), round(y, 4)] for x, y in ring_xy[:-1]],
        "uv_ring": uv_ring,
    }
    save_src(records, "dz_world_polygon.json", json.dumps(poly_doc, indent=2).encode("utf-8"),
             "derived from purdue_gis_fid752_3857.json",
             "11-vertex Delta Zeta footprint in campus world XY and principal-axis UV meters")

    # 2. Esri World Imagery z19 clean aerial + GIS overlay
    def deg2num_f(lat_d, lon_d, z):
        lr = math.radians(lat_d)
        n = 2.0 ** z
        return (lon_d + 180.0) / 360.0 * n, (1.0 - math.asinh(math.tan(lr)) / math.pi) / 2.0 * n

    for zoom, tag, half_px in [(19, "z19", 360), (20, "z20", 420)]:
        try:
            cx_t, cy_t = deg2num_f(c_lat, c_lon, zoom)
            tx0, ty0, grid = int(cx_t) - 2, int(cy_t) - 2, 5
            canvas = Image.new("RGB", (grid * 256, grid * 256))
            for dx in range(grid):
                for dy in range(grid):
                    tb = fetch_bytes(f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{ty0+dy}/{tx0+dx}", timeout=15)
                    canvas.paste(Image.open(io.BytesIO(tb)).convert("RGB"), (dx * 256, dy * 256))
            px_c, py_c = (cx_t - tx0) * 256, (cy_t - ty0) * 256
            box = (int(px_c - half_px), int(py_c - half_px), int(px_c + half_px), int(py_c + half_px))
            clean = canvas.crop(box)
            buf = io.BytesIO()
            clean.save(buf, format="JPEG", quality=94)
            save_src(records, f"esri_{tag}_dz_clean.jpg", buf.getvalue(),
                     "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer",
                     f"Esri World Imagery {tag} clean aerial centered on Delta Zeta (825 Hilltop Dr)")
            if zoom == 19:
                ov = clean.copy()
                dr = ImageDraw.Draw(ov)
                pts_px = [((deg2num_f(lat, lon, zoom)[0] - tx0) * 256 - box[0],
                           (deg2num_f(lat, lon, zoom)[1] - ty0) * 256 - box[1]) for lon, lat in ring_ll]
                dr.line(pts_px, fill=(255, 230, 0), width=3)
                for idx_v, (x, y) in enumerate(pts_px[:-1]):
                    dr.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 40, 40))
                    dr.text((x + 6, y - 6), f"v{idx_v}", fill=(255, 255, 0))
                buf2 = io.BytesIO()
                ov.save(buf2, format="JPEG", quality=94)
                save_src(records, "esri_z19_dz_gis_overlay.jpg", buf2.getvalue(),
                         "Esri World Imagery z19 + Purdue GIS FID 752",
                         "Esri z19 aerial with labeled 11-vertex Purdue GIS FID 752 footprint overlay")
        except Exception as e:
            print(f"  Esri {tag} warn: {e}")

    # 3. 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF + heightmap + per-zone statistics
    ex_c, ey_c = lonlat_to_epsg2966(c_lon, c_lat)
    te = int(ex_c // 5000) * 5000
    tn = int(ey_c // 5000) * 5000
    print(f"DZ EPSG:2966 center: E={ex_c:.1f} ft, N={ey_c:.1f} ft -> tile ({te}, {tn})")
    tiles = []
    for de in (0, -5000, 5000):
        for dn in (0, -5000, 5000):
            if (de != 0 or dn != 0) and (abs(ex_c - (te + de + 2500)) > 2900 or abs(ey_c - (tn + dn + 2500)) > 2900):
                continue
            e5, n5 = (te + de) // 1000, (tn + dn) // 1000
            tname = f"in2018_{e5:04d}{n5:04d}_12_ndhm.tif"
            tp = Path("/tmp") / tname
            tu = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tname}"
            if not tp.exists():
                try:
                    tp.write_bytes(fetch_bytes(tu, timeout=35))
                except Exception as e:
                    print(f"  NDHM {tname} skip: {e}")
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

    if tiles:
        # Render 320x320 UV-aligned NDHM heightmap (-40..+40 m in U, -30..+30 m in V) + GIS outline!
        W_hm, H_hm = 360, 280
        u_vals = np.linspace(-38.0, 38.0, W_hm)
        v_vals = np.linspace(30.0, -30.0, H_hm)
        grid_h = np.zeros((H_hm, W_hm), dtype=np.float32)
        for ri, vv in enumerate(v_vals):
            for ci, uu in enumerate(u_vals):
                wx = cx + uu * ct - vv * st
                wy = cy + uu * st + vv * ct
                lon, lat = campus_to_lonlat(wx, wy)
                val = q_ndhm_m(*lonlat_to_epsg2966(lon, lat))
                grid_h[ri, ci] = val if val is not None else 0.0
        # Color ramp 0..15 m
        rgb = np.zeros((H_hm, W_hm, 3), dtype=np.uint8)
        t_n = np.clip(grid_h / 14.0, 0.0, 1.0)
        rgb[:, :, 0] = (np.clip(2.0 * t_n - 0.5, 0, 1) * 255).astype(np.uint8)
        rgb[:, :, 1] = (np.clip(1.0 - np.abs(2.0 * t_n - 1.0), 0, 1) * 255).astype(np.uint8)
        rgb[:, :, 2] = (np.clip(1.0 - 2.0 * t_n, 0, 1) * 255).astype(np.uint8)
        hm_img = Image.fromarray(rgb).resize((W_hm * 2, H_hm * 2), Image.NEAREST)
        dr = ImageDraw.Draw(hm_img)
        def uv_to_hm(u, v):
            return ((u + 38.0) / 76.0 * (W_hm * 2), (30.0 - v) / 60.0 * (H_hm * 2))
        pts_hm = [uv_to_hm(u, v) for u, v in uv_ring] + [uv_to_hm(uv_ring[0][0], uv_ring[0][1])]
        dr.line(pts_hm, fill=(255, 255, 255), width=3)
        # Annotate sampled heights on grid every 6 m
        for uu in range(-28, 30, 8):
            for vv in range(-14, 24, 6):
                ci = int((uu + 38.0) / 76.0 * (W_hm - 1))
                ri = int((30.0 - vv) / 60.0 * (H_hm - 1))
                hv = grid_h[ri, ci]
                if hv > 1.5:
                    px, py = uv_to_hm(uu, vv)
                    dr.text((px - 10, py - 5), f"{hv:.1f}", fill=(0, 0, 0))
                    dr.text((px - 11, py - 6), f"{hv:.1f}", fill=(255, 255, 255))
        buf_hm = io.BytesIO()
        hm_img.save(buf_hm, format="PNG")
        save_src(records, "ndhm_dz_heatmap.png", buf_hm.getvalue(), tiles[0][6],
                 "2018 Indiana 5-ft 3DEP LiDAR NDHM heightmap (meters above ground) in UV building space w/ GIS FID 752 outline")

        # Per-zone UV sampling
        u_min = min(p[0] for p in uv_ring); u_max = max(p[0] for p in uv_ring)
        v_min = min(p[1] for p in uv_ring); v_max = max(p[1] for p in uv_ring)
        zones = {
            "West_Wing_FarWest":   (u_min + 6.0,   v_min + 8.0, 4.0),
            "West_Wing_Center":    (u_min + 17.0,  v_min + 8.0, 4.5),
            "Center_Front_Entry":  (0.0,           v_min + 5.0, 4.0),
            "East_Corner_South":   (u_max - 8.0,   v_min + 8.0, 4.0),
            "North_Wing_Mid":      (u_max - 8.0,   v_max - 15.0, 4.5),
            "North_Wing_NorthEnd": (u_max - 8.0,   v_max - 6.0, 4.0),
            "Grade_South_Hilltop": (0.0,           v_min - 14.0, 3.0),
            "Grade_North_Lot":     (-12.0,         v_max - 6.0, 3.0),
        }
        ndhm_out = {"crs": "EPSG:2966", "tiles": [t[0] for t in tiles], "uv_bounds": {"u": [u_min, u_max], "v": [v_min, v_max]}, "zones": {}}
        for zn, (zu, zv, zr) in zones.items():
            vals = []
            for du in np.linspace(-zr, zr, 9):
                for dv in np.linspace(-zr, zr, 9):
                    wx = cx + (zu + du) * ct - (zv + dv) * st
                    wy = cy + (zu + du) * st + (zv + dv) * ct
                    lon, lat = campus_to_lonlat(wx, wy)
                    v = q_ndhm_m(*lonlat_to_epsg2966(lon, lat))
                    if v is not None:
                        vals.append(v)
            if vals:
                vals.sort()
                n = len(vals)
                st_d = {"n": n, "p10_m": round(vals[int(0.1 * (n - 1))], 2), "med_m": round(vals[n // 2], 2),
                        "p90_m": round(vals[int(0.9 * (n - 1))], 2), "max_m": round(vals[-1], 2)}
                ndhm_out["zones"][zn] = st_d
                print(f"  NDHM {zn:22s}: p10={st_d['p10_m']:5.2f} med={st_d['med_m']:5.2f} p90={st_d['p90_m']:5.2f} max={st_d['max_m']:5.2f} m")
        save_src(records, "ndhm_heights_dz_2018.json", json.dumps(ndhm_out, indent=2).encode("utf-8"),
                 tiles[0][6], "2018 Indiana 5-ft 3DEP LiDAR NDHM per-zone heights over Delta Zeta")

    # 4. Multi-angle Google Street View captures around 825 Hilltop Dr (all streets/angles!)
    probes = [
        ("south_hilltop_center",   (  0.0, -34.0), (  0.0,  -4.0), 8, 68),
        ("south_hilltop_entry",    ( 10.0, -32.0), (  8.0,  -6.0), 8, 60),
        ("sw_hilltop_oblique",     (-26.0, -34.0), ( -6.0,  -4.0), 8, 68),
        ("far_sw_hilltop",         (-46.0, -28.0), (-12.0,  -4.0), 8, 66),
        ("se_hilltop_oblique",     ( 30.0, -32.0), ( 12.0,  -2.0), 8, 68),
        ("east_drive_south",       ( 44.0, -10.0), ( 14.0,   4.0), 8, 68),
        ("east_drive_north",       ( 44.0,  22.0), ( 14.0,  10.0), 8, 68),
        ("north_rear_lot",         (-10.0,  40.0), (  0.0,   6.0), 8, 70),
        ("west_side_drive",        (-48.0,  10.0), (-14.0,   0.0), 8, 70),
    ]
    seen_pids = set()
    gsv_meta = []
    for lbl, (pu, pv), (tu, tv), pitch, fov in probes:
        wx = cx + pu * ct - pv * st
        wy = cy + pu * st + pv * ct
        lon, lat = campus_to_lonlat(wx, wy)
        try:
            info = discover_gsv(lat, lon, radius=85)
        except Exception as e:
            print(f"  GSV probe {lbl} err: {e}")
            continue
        if not info:
            print(f"  GSV probe {lbl}: none")
            continue
        pid = info["panoid"]
        rx, ry = lonlat_to_campus(info["lon"], info["lat"])
        dist = math.hypot(rx - cx, ry - cy)
        if dist > 120 or pid in seen_pids:
            continue
        seen_pids.add(pid)
        twx = cx + tu * ct - tv * st
        twy = cy + tu * st + tv * ct
        yaw = (math.degrees(math.atan2(twx - rx, twy - ry)) + 360.0) % 360.0
        url = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={yaw:.1f}&thumbfov={fov}"
        fn = f"sv_{len(gsv_meta)+1:02d}_{lbl}.jpg"
        try:
            raw = fetch_bytes(url, timeout=20)
            if len(raw) > 5000:
                save_src(records, fn, raw, url,
                         f"GSV {lbl} (date={info['date']}, world_xy=({rx:.1f},{ry:.1f}), yaw={yaw:.1f}, pitch={pitch})")
                gsv_meta.append({"file": fn, "label": lbl, "panoid": pid, "date": info["date"],
                                 "world_xy": [round(rx, 1), round(ry, 1)], "yaw": round(yaw, 1), "pitch": pitch})
        except Exception as e:
            print(f"  GSV download {fn} err: {e}")
    if gsv_meta:
        save_src(records, "gsv_panos_discovered.json", json.dumps(gsv_meta, indent=2).encode("utf-8"),
                 "Google Street View SingleImageSearch", "Discovered GSV panoramas surrounding Delta Zeta (825 Hilltop Dr)")

    # 5. Official Delta Zeta Xi Omega website & Purdue FSCL pages/photos
    for pg_name, pg_url in [
        ("dzxiomega_home.html", "https://www.dzxiomega.org/"),
        ("dzxiomega_house.html", "https://www.dzxiomega.org/xi-omega"),
    ]:
        try:
            hb = fetch_bytes(pg_url, timeout=20)
            save_src(records, pg_name, hb, pg_url, f"Official Delta Zeta Xi Omega chapter page ({pg_url})")
            ht = hb.decode("utf-8", errors="ignore")
            imgs = sorted(set(re.findall(r'https://static\.wixstatic\.com/media/[A-Za-z0-9_~.-]+\.(?:jpg|jpeg|png)', ht)))
            for idx_i, iu in enumerate(imgs[:6]):
                try:
                    ib = fetch_bytes(iu, timeout=15)
                    if len(ib) > 12000:
                        ext = Path(urllib.parse.urlparse(iu).path).suffix or ".jpg"
                        save_src(records, f"dz_chapter_photo_{pg_name[:12]}_{idx_i+1:02d}{ext}", ib, iu,
                                 f"Official Delta Zeta Xi Omega photo from {pg_url}")
                except Exception:
                    pass
        except Exception as e:
            print(f"  Web {pg_name} warn: {e}")

    idx_doc = {"asset_id": "massing_house_301841601_7ae6159", "source_count": len(records),
               "sources": [records[k] for k in sorted(records.keys())]}
    (SRC_DIR / "source_index.json").write_text(json.dumps(idx_doc, indent=2), encoding="utf-8")
    print(f"DONE! Total indexed sources: {len(records)}")


if __name__ == "__main__":
    main()
