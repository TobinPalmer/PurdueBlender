"""Fetch authoritative primary sources for Rank 209: Alpha Sigma Phi (951 David Ross Rd, SOASF, FID 763)."""
import hashlib
import json
import math
import pathlib
import re
import ssl
import urllib.parse
import urllib.request
from io import BytesIO
import numpy as np
from PIL import Image, ImageDraw

REPO = pathlib.Path(__file__).resolve().parents[4]
ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "sources"
SRC_DIR.mkdir(parents=True, exist_ok=True)

MANIFEST = json.loads((REPO / "modular" / "manifest.json").read_text(encoding="utf-8"))
ORIG_LAT = float(MANIFEST["origin"]["lat"])
ORIG_LON = float(MANIFEST["origin"]["lon"])
PLACE_X, PLACE_Y = -1021.3538818359375, 852.5899047851562
# Exact PurdueMap projection (matches manifest origin & legacy GIS polygon to <= 0.01 m)
KY = 111132.92 - 559.82 * math.cos(2 * math.radians(ORIG_LAT))
KX = 111412.84 * math.cos(math.radians(ORIG_LAT)) - 93.5 * math.cos(3 * math.radians(ORIG_LAT))

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def fetch(url: str, data=None, headers=None, timeout: int = 30) -> bytes:
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, context=CTX, timeout=timeout) as r:
        return r.read()


def ll_to_world(lat: float, lon: float):
    return (lon - ORIG_LON) * KX, (lat - ORIG_LAT) * KY


def ll_to_local(lat: float, lon: float):
    wx, wy = ll_to_world(lat, lon)
    return wx - PLACE_X, wy - PLACE_Y


def world_to_ll(wx: float, wy: float):
    return ORIG_LAT + wy / KY, ORIG_LON + wx / KX


def ll_to_3857(lat: float, lon: float):
    x = lon * 20037508.34 / 180.0
    y = math.log(math.tan((90.0 + lat) * math.pi / 360.0)) / (math.pi / 180.0) * 20037508.34 / 180.0
    return x, y


def fetch_gis_soasf():
    base = "https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query"
    params = urllib.parse.urlencode({"where": "BLDG_ABBR='SOASF'", "outFields": "*", "outSR": "4326", "f": "json"})
    raw = fetch(f"{base}?{params}")
    j = json.loads(raw.decode("utf-8"))
    if not j.get("features"):
        # Fallback to exact archived GIS ring from Purdue BuildingShapesZip4 FID 763
        raw = (REPO / "audit" / "alpha_sigma_phi" / "sources" / "arcgis_fid763_feature.json").read_bytes()
        j = json.loads(raw.decode("utf-8"))
    (SRC_DIR / "purdue_gis_soasf_wgs84.json").write_bytes(raw)
    feat = j["features"][0]
    ring_ll = feat["geometry"]["rings"][0]
    if ring_ll[0] == ring_ll[-1]:
        ring_ll = ring_ll[:-1]
    ring_local = [list(ll_to_local(lat, lon)) for lon, lat in ring_ll]
    ring_world = [list(ll_to_world(lat, lon)) for lon, lat in ring_ll]
    c_lon = sum(p[0] for p in ring_ll) / len(ring_ll)
    c_lat = sum(p[1] for p in ring_ll) / len(ring_ll)

    # Compute exact dominant orthogonal building axes (theta!)
    ang_w = {}
    for i in range(len(ring_local)):
        p0, p1 = ring_local[i], ring_local[(i + 1) % len(ring_local)]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L > 3.0:
            a = math.degrees(math.atan2(dy, dx)) % 90.0
            ang_w[round(a, 2)] = ang_w.get(round(a, 2), 0.0) + L
    theta_deg = max(ang_w, key=ang_w.get)
    th = math.radians(theta_deg)
    ct, st = math.cos(th), math.sin(th)
    ring_uv = [[round(x * ct + y * st, 4), round(-x * st + y * ct, 4)] for x, y in ring_local]

    poly_info = {
        "building": feat["attributes"].get("BUILDING_N"),
        "abbr": feat["attributes"].get("BLDG_ABBR"),
        "address": feat["attributes"].get("ADDRESS"),
        "placement_origin_xy_m": [PLACE_X, PLACE_Y],
        "center_latlon": [round(c_lat, 7), round(c_lon, 7)],
        "dominant_theta_deg": theta_deg,
        "ring_lonlat": ring_ll,
        "ring_local_xy": [[round(x, 4), round(y, 4)] for x, y in ring_local],
        "ring_world_xy": [[round(x, 4), round(y, 4)] for x, y in ring_world],
        "ring_uv_m": ring_uv,
        "local_x_bounds": [round(min(p[0] for p in ring_local), 4), round(max(p[0] for p in ring_local), 4)],
        "local_y_bounds": [round(min(p[1] for p in ring_local), 4), round(max(p[1] for p in ring_local), 4)],
        "uv_u_bounds": [round(min(p[0] for p in ring_uv), 4), round(max(p[0] for p in ring_uv), 4)],
        "uv_v_bounds": [round(min(p[1] for p in ring_uv), 4), round(max(p[1] for p in ring_uv), 4)],
    }
    (SRC_DIR / "asp_footprint_local.json").write_text(json.dumps(poly_info, indent=2) + "\n")
    print(f"[GIS] SOASF {poly_info['building']} | {poly_info['address']} | theta={theta_deg:.2f} deg")
    print(f"  local X={poly_info['local_x_bounds']} Y={poly_info['local_y_bounds']}")
    print(f"  UV    U={poly_info['uv_u_bounds']} V={poly_info['uv_v_bounds']}")
    for i, (u, v) in enumerate(ring_uv):
        print(f"  V{i}: local=({ring_local[i][0]:+.3f}, {ring_local[i][1]:+.3f})  UV=({u:+.3f}, {v:+.3f})")
    return ring_ll, ring_world, c_lat, c_lon, theta_deg


def fetch_esri_and_igio(c_lat: float, c_lon: float, ring_ll):
    for zoom, half, out_name, do_ov in [(19, 1, "esri_z19_asp.jpg", False), (20, 1, "esri_z20_asp.jpg", True)]:
        n = 2 ** zoom
        lat_r = math.radians(c_lat)
        fx = (c_lon + 180.0) / 360.0 * n
        fy = (1.0 - math.log(math.tan(lat_r) + 1.0 / math.cos(lat_r)) / math.pi) / 2.0 * n
        cx, cy = int(fx), int(fy)
        tiles = 2 * half + 1
        canvas = Image.new("RGB", (tiles * 256, tiles * 256))
        for dy in range(-half, half + 1):
            for dx in range(-half, half + 1):
                url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{cy+dy}/{cx+dx}"
                im = Image.open(BytesIO(fetch(url))).convert("RGB")
                canvas.paste(im, ((dx + half) * 256, (dy + half) * 256))
        canvas.save(SRC_DIR / out_name, quality=93)
        print(f"[ESRI] Saved {out_name}")
        if do_ov:
            ov = canvas.copy(); dr = ImageDraw.Draw(ov); pts = []
            for lon, lat in ring_ll:
                lr = math.radians(lat)
                px = ((lon + 180.0) / 360.0 * n - (cx - half)) * 256.0
                py = ((1.0 - math.log(math.tan(lr) + 1.0 / math.cos(lr)) / math.pi) / 2.0 * n - (cy - half)) * 256.0
                pts.append((px, py))
            dr.polygon(pts, outline=(255, 60, 60), width=3)
            for idx, (px, py) in enumerate(pts):
                dr.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(255, 220, 40), outline=(0, 0, 0))
                dr.text((px + 7, py - 8), f"V{idx}", fill=(255, 255, 0))
            ov.save(SRC_DIR / "esri_z20_asp_gis_overlay.jpg", quality=93)
            print("[ESRI] Saved esri_z20_asp_gis_overlay.jpg")

    # Indiana IGIO 2023 6-inch Leaf-Off Orthophoto!
    mx0, my0 = ll_to_3857(c_lat, c_lon)
    sp = 46.0
    ortho_url = (f"https://di-ingov.img.arcgis.com/arcgis/rest/services/DynamicWebMercator/Indiana_2023_Imagery/"
                 f"ImageServer/exportImage?bbox={mx0-sp},{my0-sp},{mx0+sp},{my0+sp}&bboxSR=3857&size=1024,1024&format=jpg&f=image")
    data = fetch(ortho_url, timeout=30)
    (SRC_DIR / "indiana_ortho_6in_asp.jpg").write_bytes(data)
    print(f"[IGIO] Saved indiana_ortho_6in_asp.jpg ({len(data)} bytes)")
    # Overlay GIS ring on crisp 6-inch leaf-off orthophoto!
    im_ig = Image.open(BytesIO(data)).convert("RGB")
    dr = ImageDraw.Draw(im_ig)
    pts = []
    for lon, lat in ring_ll:
        mx, my = ll_to_3857(lat, lon)
        px = (mx - (mx0 - sp)) / (2 * sp) * 1024.0
        py = ((my0 + sp) - my) / (2 * sp) * 1024.0
        pts.append((px, py))
    dr.polygon(pts, outline=(255, 220, 40), width=3)
    for idx, (px, py) in enumerate(pts):
        dr.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(255, 50, 50), outline=(255, 255, 255))
        dr.text((px + 8, py - 8), f"V{idx}", fill=(255, 255, 80))
    im_ig.save(SRC_DIR / "indiana_ortho_6in_asp_overlay.jpg", quality=93)
    print("[IGIO] Saved indiana_ortho_6in_asp_overlay.jpg")


def fetch_lidar_ndhm(c_lat: float, c_lon: float, ring_world):
    a = 6378137.0; f_ell = 1.0 / 298.257222101; e2 = 2 * f_ell - f_ell * f_ell; ep2 = e2 / (1 - e2)
    lon0 = math.radians(-87.0 - 5.0 / 60.0); lat0 = math.radians(37.5); k0 = 1.0 - 1.0 / 30000.0
    def m_arc(phi):
        return a * ((1 - e2 / 4 - 3 * e2**2 / 64 - 5 * e2**3 / 256) * phi
                    - (3 * e2 / 8 + 3 * e2**2 / 32 + 45 * e2**3 / 1024) * math.sin(2 * phi)
                    + (15 * e2**2 / 256 + 45 * e2**3 / 1024) * math.sin(4 * phi)
                    - (35 * e2**3 / 3072) * math.sin(6 * phi))
    def ll_to_spw_ft(lat, lon):
        phi = math.radians(lat); lam = math.radians(lon)
        N = a / math.sqrt(1 - e2 * math.sin(phi)**2)
        T = math.tan(phi)**2; C = ep2 * math.cos(phi)**2; A = math.cos(phi) * (lam - lon0)
        M = m_arc(phi); M0 = m_arc(lat0)
        xm = 900000.0 + k0 * N * (A + (1 - T + C) * A**3 / 6 + (5 - 18 * T + T**2 + 72 * C - 58 * ep2) * A**5 / 120)
        ym = 250000.0 + k0 * (M - M0 + N * math.tan(phi) * (A**2 / 2 + (5 - T + 9 * C + 4 * C**2) * A**4 / 24))
        return xm * 3937.0 / 1200.0, ym * 3937.0 / 1200.0

    e_ft, n_ft = ll_to_spw_ft(c_lat, c_lon)
    te, tn = (int(e_ft) // 5000) * 5, (int(n_ft) // 5000) * 5
    tile_name = f"in2018_{te:04d}{tn:04d}_12_ndhm.tif"
    tile_url = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tile_name}"
    tif_data = fetch(tile_url, timeout=45)
    arr = np.array(Image.open(BytesIO(tif_data)), dtype=np.float32)
    H, W = arr.shape
    e0, n1, px_ft = te * 1000.0, tn * 1000.0 + 5000.0, 5000.0 / W

    def pip(x, y, poly):
        ins = False; j = len(poly) - 1
        for i in range(len(poly)):
            xi, yi = poly[i]; xj, yj = poly[j]
            if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
                ins = not ins
            j = i
        return ins

    cx_w = sum(p[0] for p in ring_world) / len(ring_world)
    cy_w = sum(p[1] for p in ring_world) / len(ring_world)
    N_G, SP = 280, 32.0
    hm = Image.new("RGB", (N_G, N_G)); px = hm.load()
    vals = []
    for r in range(N_G):
        wy = cy_w + SP - (r / (N_G - 1)) * (2 * SP)
        for c in range(N_G):
            wx = cx_w - SP + (c / (N_G - 1)) * (2 * SP)
            la, lo = world_to_ll(wx, wy)
            ef, nf = ll_to_spw_ft(la, lo)
            ci = max(0, min(W - 1, int((ef - e0) / px_ft)))
            ri = max(0, min(H - 1, int((n1 - nf) / px_ft)))
            hm_m = float(arr[ri, ci]) * 0.3048006
            if hm_m < 0 or hm_m > 40: hm_m = 0.0
            if pip(wx, wy, ring_world) and hm_m > 1.5:
                vals.append(hm_m)
            t = max(0.0, min(1.0, hm_m / 13.0))
            px[c, r] = (int(255 * min(1.0, t * 2.0)), int(255 * (1.0 - abs(t - 0.5) * 2.0)), int(255 * max(0.0, 1.0 - t * 2.0)))
    dr = ImageDraw.Draw(hm)
    pts = [((wx - (cx_w - SP)) / (2 * SP) * (N_G - 1), ((cy_w + SP) - wy) / (2 * SP) * (N_G - 1)) for wx, wy in ring_world]
    dr.polygon(pts, outline=(255, 255, 255), width=2)
    hm.resize((560, 560), Image.NEAREST).save(SRC_DIR / "ndhm_asp_heatmap.png")
    vals.sort()
    pct = lambda p: round(vals[min(len(vals) - 1, int(len(vals) * p))], 2) if vals else 0.0
    summary = {
        "tile": tile_name, "samples_inside": len(vals),
        "p10_m": pct(0.10), "p25_m": pct(0.25), "p50_m": pct(0.50),
        "p75_m": pct(0.75), "p90_m": pct(0.90), "p95_m": pct(0.95), "max_m": round(max(vals), 2) if vals else 0.0,
    }
    (SRC_DIR / "ndhm_heights_asp_2018.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"[LIDAR] {tile_name} | p10={summary['p10_m']} p50={summary['p50_m']} p75={summary['p75_m']} p90={summary['p90_m']} p95={summary['p95_m']} max={summary['max_m']}")


def discover_gsv(lat: float, lon: float, radius: int = 85):
    url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = [
        ["apiv3"],
        [[None, None, lat, lon], radius],
        [None, ["en", "US"], None, None, None, None, None, None, [2], None, [[[2, True, 2]]]],
        [[1, 2, 3, 4, 8, 6]],
    ]
    raw = fetch(url, data=json.dumps(payload).encode(),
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


def bearing_deg(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0


def fetch_gsv_all(c_lat: float, c_lon: float):
    # Probe David Ross Rd directly SE/S/E of 951 David Ross Rd (lon ~ -86.9255..-86.9248, lat ~ 40.4344..40.4355)
    probes = [
        ("dr_sw1", 40.43445, -86.92565),
        ("dr_s1",  40.43460, -86.92545),
        ("dr_s2",  40.43475, -86.92530),
        ("dr_se1", 40.43485, -86.92522),
        ("dr_se2", 40.43496, -86.92512),
        ("dr_e1",  40.43508, -86.92504),
        ("dr_ne1", 40.43522, -86.92495),
        ("dr_ne2", 40.43536, -86.92490),
        ("dr_n1",  40.43550, -86.92515),
        ("dr_w1",  40.43510, -86.92630),
    ]
    seen = {}
    for tag, plat, plon in probes:
        try:
            info = discover_gsv(plat, plon, radius=65)
            if info and info["panoid"] not in seen:
                seen[info["panoid"]] = info
        except Exception as e:
            print(f"[GSV] probe {tag}: {e}")

    meta = []
    idx = 1
    for pid, info in seen.items():
        hdg = bearing_deg(info["lat"], info["lon"], c_lat, c_lon)
        dist = math.hypot((info["lat"] - c_lat) * 111132.0, (info["lon"] - c_lon) * 84800.0)
        for suf, fov, pitch in [("wide", 80, -4), ("zoom", 46, -6)]:
            fname = f"sv_{idx:02d}_{suf}.jpg"
            url = f"https://streetviewpixels-pa.googleapis.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={hdg:.1f}&fov={fov}"
            try:
                img = fetch(url, timeout=25)
                if len(img) > 5000:
                    (SRC_DIR / fname).write_bytes(img)
                    meta.append({
                        "file": fname, "panoid": pid, "date": info["date"],
                        "cam_lat": info["lat"], "cam_lon": info["lon"],
                        "yaw": round(hdg, 1), "pitch": pitch, "fov": fov, "dist_m": round(dist, 1),
                    })
                    print(f"[GSV] Saved {fname} | date={info['date']} dist={dist:.1f}m yaw={hdg:.1f} fov={fov}")
            except Exception as e:
                print(f"[GSV] dl {fname}: {e}")
        idx += 1
    (SRC_DIR / "gsv_metadata.json").write_text(json.dumps(meta, indent=2) + "\n")


def main():
    # Clean any stale wrong-FID files first
    for old in ("purdue_gis_fid763_wgs84.json", "purdue_gis_fid763_3857.json"):
        p = SRC_DIR / old
        if p.exists():
            p.unlink()
    ring_ll, ring_world, c_lat, c_lon, _ = fetch_gis_soasf()
    fetch_esri_and_igio(c_lat, c_lon, ring_ll)
    fetch_lidar_ndhm(c_lat, c_lon, ring_world)
    fetch_gsv_all(c_lat, c_lon)
    idx = []
    for f in sorted(SRC_DIR.glob("*")):
        if f.is_file() and f.name != "source_index.json":
            idx.append({"file": f.name, "bytes": f.stat().st_size, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()})
    (SRC_DIR / "source_index.json").write_text(json.dumps(idx, indent=2) + "\n")
    print(f"[DONE] Indexed {len(idx)} primary sources in {SRC_DIR}")


if __name__ == "__main__":
    main()
