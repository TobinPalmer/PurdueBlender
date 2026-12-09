"""Fetch & SHA-256 index primary sources for Rank 213: Phi Kappa Tau (416 N Chauncey Ave, FID 820):
- Esri z19 World Imagery aerial + labeled FID 820 vertex overlay (V0..V5)
- 2018 Indiana 5-ft 3DEP LiDAR NDHM roof height stats across all zones
- Multi-angle Google Street View captures around 416 N Chauncey Ave (West/NW/SW/North/South/East)
- Official chapter exterior photos, Purdue GIS FID 820 & Tippecanoe County Assessor record."""
import hashlib
import io
import json
import math
import os
import re
import shutil
import urllib.request
import numpy as np
from PIL import Image, ImageDraw

BASE = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
OUT_DIR = os.path.join(BASE, "audit", "massing_phi_kappa_tau_139b9d7", "second_pass", "sources")
OLD_DIR = os.path.join(BASE, "audit", "phi_kappa_tau")
os.makedirs(OUT_DIR, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

ORIG_LAT = 40.4274
ORIG_LON = -86.9137
LAT_M = 111040.0
LON_M = 111412.84 * math.cos(math.radians(ORIG_LAT))


def fetch(url, data=None, headers=None, timeout=30):
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def webmerc_to_lonlat(x, y):
    lon = (x / 20037508.34) * 180.0
    lat = math.degrees(2.0 * math.atan(math.exp((y / 20037508.34) * math.pi)) - 0.5 * math.pi)
    return lon, lat


def lonlat_to_campus(lon, lat):
    return (lon - ORIG_LON) * LON_M, (lat - ORIG_LAT) * LAT_M


def campus_to_lonlat(x, y):
    return ORIG_LON + x / LON_M, ORIG_LAT + y / LAT_M


def deg2num(lat, lon, z):
    lat_r = math.radians(lat)
    n = 2.0 ** z
    xt = (lon + 180.0) / 360.0 * n
    yt = (1.0 - math.asinh(math.tan(lat_r)) / math.pi) / 2.0 * n
    return xt, yt


def main():
    # Clean any stale 62-byte failed file
    bad = os.path.join(OUT_DIR, "indiana_ortho_6in_pkt.jpg")
    if os.path.exists(bad) and os.path.getsize(bad) < 1000:
        os.remove(bad)

    for fn in ("fid820_arcgis_snapshot.json", "county_parcel_416_chauncey.json",
               "pkt_house_416_chauncey.png", "new_letters_at_416_chauncey.jpg"):
        src = os.path.join(OLD_DIR, fn)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(OUT_DIR, fn))

    with open(os.path.join(OUT_DIR, "fid820_arcgis_snapshot.json"), "r", encoding="utf-8") as f:
        g = json.load(f)
    ring_3857 = g["features"][0]["geometry"]["rings"][0][:-1]
    ring_ll = [webmerc_to_lonlat(x, y) for x, y in ring_3857]
    ring_xy = [lonlat_to_campus(lon, lat) for lon, lat in ring_ll]
    cx = sum(p[0] for p in ring_xy) / len(ring_xy)
    cy = sum(p[1] for p in ring_xy) / len(ring_xy)
    clon, clat = campus_to_lonlat(cx, cy)

    # 1. Stitch 3x3 Esri z19 World Imagery aerial & draw exact FID 820 overlay!
    z = 19
    tx_c, ty_c = deg2num(clat, clon, z)
    ix_c, iy_c = int(tx_c), int(ty_c)
    mosaic = Image.new("RGB", (768, 768))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{iy_c+dy}/{ix_c+dx}"
            raw = fetch(url, timeout=25)
            tile = Image.open(io.BytesIO(raw)).convert("RGB")
            mosaic.paste(tile, ((dx + 1) * 256, (dy + 1) * 256))
    # Crop 512x512 centered on building
    px_c = (tx_c - (ix_c - 1)) * 256.0
    py_c = (ty_c - (iy_c - 1)) * 256.0
    x0_c, y0_c = int(px_c - 200), int(py_c - 200)
    crop = mosaic.crop((x0_c, y0_c, x0_c + 400, y0_c + 400)).resize((800, 800), Image.LANCZOS)
    crop.save(os.path.join(OUT_DIR, "esri_z19_pkt_aerial.jpg"), quality=95)
    print("Saved esri_z19_pkt_aerial.jpg")

    ov = crop.copy()
    d = ImageDraw.Draw(ov)
    pts_px = []
    for lon, lat in ring_ll:
        tx, ty = deg2num(lat, lon, z)
        px = ((tx - (ix_c - 1)) * 256.0 - x0_c) * 2.0
        py = ((ty - (iy_c - 1)) * 256.0 - y0_c) * 2.0
        pts_px.append((px, py))
    for i in range(len(pts_px)):
        d.line([pts_px[i], pts_px[(i + 1) % len(pts_px)]], fill=(255, 225, 40), width=4)
    for i, (px, py) in enumerate(pts_px):
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(255, 50, 40), outline=(255, 255, 255), width=2)
        d.text((px + 10, py - 10), f"V{i}", fill=(255, 255, 70))
    ov.save(os.path.join(OUT_DIR, "pkt_gis_fid820_overlay.jpg"), quality=95)
    print("Saved pkt_gis_fid820_overlay.jpg")

    # 2. Multi-angle Google Street View discovery & captures around 416 N Chauncey Ave
    def discover_gsv(lat, lon, radius=50):
        url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
        payload = [
            ["apiv3"], [[None, None, lat, lon], radius],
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
                "lat": float(coords[0][0]), "lon": float(coords[0][1]),
                "date": f"{dates[0][0]}-{int(dates[0][1]):02d}" if dates else "unknown",
            }
        return None

    probes = [
        ("west_front", cx - 18, cy),
        ("nw_chauncey", cx - 18, cy + 20),
        ("sw_chauncey", cx - 18, cy - 20),
        ("north_st", cx, cy + 32),
        ("south_st", cx, cy - 32),
        ("east_alley", cx + 22, cy),
        ("ne_alley", cx + 22, cy + 20),
        ("se_alley", cx + 22, cy - 20),
    ]
    panos = {}
    for lbl, px, py in probes:
        lo, la = campus_to_lonlat(px, py)
        try:
            inf = discover_gsv(la, lo, radius=40)
            if inf and inf["panoid"] not in panos:
                px2, py2 = lonlat_to_campus(inf["lon"], inf["lat"])
                dx, dy = cx - px2, cy - py2
                dist = math.hypot(dx, dy)
                yaw = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
                inf.update({"x": round(px2, 2), "y": round(py2, 2), "dist_m": round(dist, 1), "yaw": round(yaw, 1), "label": lbl})
                panos[inf["panoid"]] = inf
        except Exception as e:
            print("GSV probe err", lbl, e)
    print(f"Discovered {len(panos)} GSV panos:")
    for idx, (pid, inf) in enumerate(sorted(panos.items(), key=lambda kv: kv[1]["dist_m"])[:6]):
        print(" ", inf["label"], pid, inf["date"], f"dist={inf['dist_m']}m yaw={inf['yaw']}°")
        fov = 74 if inf["dist_m"] < 26 else 56
        url = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch=-8&panoid={pid}&yaw={inf['yaw']}&thumbfov={fov}"
        fn = f"gsv_{idx+1:02d}_{inf['label']}_{inf['date']}.jpg"
        try:
            raw = fetch(url, timeout=20)
            if len(raw) > 5000:
                open(os.path.join(OUT_DIR, fn), "wb").write(raw)
                print("  SAVED", fn, len(raw))
        except Exception as e:
            print("  FAIL", fn, e)

    # 3. Download 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF & sample exact roof heights!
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

    e_ft, n_ft = ll_to_spw_ft(clat, clon)
    te = (int(e_ft) // 5000) * 5
    tn = (int(n_ft) // 5000) * 5
    tile_name = f"in2018_{te:04d}{tn:04d}_12_ndhm.tif"
    tile_url = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tile_name}"
    tif_path = os.path.join(OUT_DIR, tile_name)
    raw = fetch(tile_url, timeout=45)
    open(tif_path, "wb").write(raw)
    arr = np.array(Image.open(tif_path), dtype=np.float32)
    H, W = arr.shape
    e0 = te * 1000.0; n1 = tn * 1000.0 + 5000.0; px_ft = 5000.0 / W

    def point_in_poly(px, py, poly):
        inside = False; j = len(poly) - 1
        for i in range(len(poly)):
            xi, yi = poly[i]; xj, yj = poly[j]
            if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
                inside = not inside
            j = i
        return inside

    def sample_box(x0, x1, y0, y1, name):
        vals = []
        for ix in range(25):
            for iy in range(25):
                wx = x0 + (x1 - x0) * ix / 24.0
                wy = y0 + (y1 - y0) * iy / 24.0
                if not point_in_poly(wx, wy, ring_xy):
                    continue
                lo, la = campus_to_lonlat(wx, wy)
                ef, nf = ll_to_spw_ft(la, lo)
                col = int((ef - e0) / px_ft); row = int((n1 - nf) / px_ft)
                if 0 <= row < H and 0 <= col < W:
                    hf = float(arr[row, col])
                    if 0.5 < hf < 80.0:
                        vals.append(hf * 0.3048)
        vals.sort()
        if not vals:
            return {"zone": name, "n": 0}
        return {"zone": name, "n": len(vals), "p25_m": round(vals[len(vals)//4], 2),
                "median_m": round(vals[len(vals)//2], 2), "p75_m": round(vals[3*len(vals)//4], 2),
                "p90_m": round(vals[int(len(vals)*0.9)], 2), "max_m": round(vals[-1], 2)}

    zones = [
        sample_box(587.8, 600.7, 78.7, 108.4, "ALL_FOOTPRINT"),
        sample_box(587.8, 600.7, 98.0, 108.4, "NORTH_THIRD"),
        sample_box(587.8, 600.7, 88.0, 98.0, "CENTER_PORTICO_MAIN"),
        sample_box(587.8, 600.7, 78.7, 88.0, "SOUTH_THIRD_STEP"),
        sample_box(592.5, 596.0, 82.0, 105.0, "CENTER_RIDGE_LINE"),
        sample_box(587.8, 591.0, 84.0, 105.0, "WEST_EAVE_EDGE"),
        sample_box(597.5, 600.7, 86.0, 106.0, "EAST_EAVE_EDGE"),
    ]
    for zinfo in zones:
        print("LIDAR:", zinfo)
    with open(os.path.join(OUT_DIR, "lidar_ndhm_pkt.json"), "w", encoding="utf-8") as f:
        json.dump({"tile": tile_name, "url": tile_url, "zones": zones}, f, indent=2)
    os.remove(tif_path)

    # 4. Update SHA-256 index
    idx = {}
    for fn in sorted(os.listdir(OUT_DIR)):
        fp = os.path.join(OUT_DIR, fn)
        if os.path.isfile(fp) and fn != "source_index.json":
            idx[fn] = {"bytes": os.path.getsize(fp), "sha256": hashlib.sha256(open(fp, "rb").read()).hexdigest()}
    with open(os.path.join(OUT_DIR, "source_index.json"), "w", encoding="utf-8") as f:
        json.dump(idx, f, indent=2)
    print("Indexed", len(idx), "primary sources!")


if __name__ == "__main__":
    main()
