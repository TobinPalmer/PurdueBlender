"""Fetch & archive verified primary sources for Rank 221: Zeta Beta Tau (900 David Ross Rd, FID 762, massing_house_301841332_9b3bd1f)."""
import hashlib
import json
import math
import re
import shutil
import urllib.request
from io import BytesIO
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

OUT_DIR = Path(__file__).resolve().parents[1] / "sources"
OUT_DIR.mkdir(parents=True, exist_ok=True)
LEGACY_DIR = Path(__file__).resolve().parents[4] / "audit" / "zeta_beta_tau" / "sources"

# Purdue Campus World Coordinate Projection (exact manifest convention!)
LON0, LAT0 = -86.9137, 40.4274
SX = 111412.84 * math.cos(math.radians(LAT0))
SY = 111040.0


def lonlat_to_world(lon, lat):
    return ((lon - LON0) * SX, (lat - LAT0) * SY)


def world_to_ll(wx, wy):
    return (LAT0 + wy / SY, LON0 + wx / SX)


def ll_to_3857(lat, lon):
    x = lon * 20037508.34 / 180.0
    y = math.log(math.tan((90.0 + lat) * math.pi / 360.0)) / (math.pi / 180.0) * 20037508.34 / 180.0
    return (x, y)


def fetch(url: str, headers=None, data=None, timeout=30) -> bytes:
    req = urllib.request.Request(url, data=data, headers=headers or {"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def ll_to_spw_ft(lat, lon):
    a = 6378137.0; f_ell = 1.0 / 298.257222101; e2 = 2 * f_ell - f_ell * f_ell; ep2 = e2 / (1 - e2)
    lon0 = math.radians(-87.0 - 5.0 / 60.0); lat0 = math.radians(37.5); k0 = 1.0 - 1.0 / 30000.0
    def m_arc(phi):
        return a * ((1 - e2 / 4 - 3 * e2**2 / 64 - 5 * e2**3 / 256) * phi
                    - (3 * e2 / 8 + 3 * e2**2 / 32 + 45 * e2**3 / 1024) * math.sin(2 * phi)
                    + (15 * e2**2 / 256 + 45 * e2**3 / 1024) * math.sin(4 * phi)
                    - (35 * e2**3 / 3072) * math.sin(6 * phi))
    phi = math.radians(lat); lam = math.radians(lon)
    N = a / math.sqrt(1 - e2 * math.sin(phi)**2)
    T = math.tan(phi)**2; C = ep2 * math.cos(phi)**2; A = math.cos(phi) * (lam - lon0)
    M = m_arc(phi); M0 = m_arc(lat0)
    xm = 900000.0 + k0 * N * (A + (1 - T + C) * A**3 / 6 + (5 - 18 * T + T**2 + 72 * C - 58 * ep2) * A**5 / 120)
    ym = 250000.0 + k0 * (M - M0 + N * math.tan(phi) * (A**2 / 2 + (5 - T + 9 * C + 4 * C**2) * A**4 / 24))
    return xm * 3937.0 / 1200.0, ym * 3937.0 / 1200.0


def pip(x, y, poly):
    ins = False; j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
            ins = not ins
        j = i
    return ins


def discover_gsv(lat: float, lon: float, radius: int = 85):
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
            "panoid": m_id.group(1), "lat": float(coords[0][0]), "lon": float(coords[0][1]),
            "date": f"{dates[0][0]}-{int(dates[0][1]):02d}" if dates else "unknown",
        }
    return None


def main():
    # 1. Copy archived Purdue GIS FID 762 JSON & official ZBT chapter house photo
    shutil.copy2(LEGACY_DIR / "purdue_gis_fid762_2026-10-26_wgs84.json", OUT_DIR / "purdue_gis_fid762_wgs84.json")
    if (LEGACY_DIR / "zbt_alpha_alpha_chapter_house_photo.jpg").exists():
        shutil.copy2(LEGACY_DIR / "zbt_alpha_alpha_chapter_house_photo.jpg", OUT_DIR / "zbt_official_chapter_house_photo.jpg")

    gis = json.loads((OUT_DIR / "purdue_gis_fid762_wgs84.json").read_text(encoding="utf-8"))
    ring_ll = gis["features"][0]["geometry"]["rings"][0][:-1]
    ring_w = [lonlat_to_world(lon, lat) for lon, lat in ring_ll]

    # Dominant axis +U along SE long bar (V7 -> V6), +V pointing NW toward David Ross Rd!
    x7, y7 = ring_w[7]; x6, y6 = ring_w[6]
    theta_deg = math.degrees(math.atan2(y6 - y7, x6 - x7))
    th = math.radians(theta_deg); ct, st = math.cos(th), math.sin(th)
    cx = sum(p[0] for p in ring_w) / len(ring_w)
    cy = sum(p[1] for p in ring_w) / len(ring_w)
    clon = sum(p[0] for p in ring_ll) / len(ring_ll)
    clat = sum(p[1] for p in ring_ll) / len(ring_ll)
    ring_uv = [((x - cx) * ct + (y - cy) * st, -(x - cx) * st + (y - cy) * ct) for x, y in ring_w]
    edges = [math.hypot(ring_w[(i + 1) % 12][0] - ring_w[i][0], ring_w[(i + 1) % 12][1] - ring_w[i][1]) for i in range(12)]

    fp_meta = {
        "building": "Zeta Beta Tau Fraternity (Alpha Alpha Chapter)",
        "address": "900 David Ross Road, West Lafayette, IN 47906",
        "gis_fid": 762,
        "center_world_xy": [round(cx, 4), round(cy, 4)],
        "center_lonlat": [round(clon, 7), round(clat, 7)],
        "theta_deg": round(theta_deg, 4),
        "world_x_bounds": [round(min(p[0] for p in ring_w), 4), round(max(p[0] for p in ring_w), 4)],
        "world_y_bounds": [round(min(p[1] for p in ring_w), 4), round(max(p[1] for p in ring_w), 4)],
        "ring_world_xy": [[round(x, 4), round(y, 4)] for x, y in ring_w],
        "ring_uv_m": [[round(u, 4), round(v, 4)] for u, v in ring_uv],
        "edge_lengths_m": [round(L, 3) for L in edges],
    }
    (OUT_DIR / "zbt_footprint_world.json").write_text(json.dumps(fp_meta, indent=2), encoding="utf-8")
    print(f"[GIS] 12 verts | theta={theta_deg:.4f} deg | center=({cx:.3f}, {cy:.3f})")
    for i, (u, v) in enumerate(ring_uv):
        print(f"  V{i:02d}: UV=({u:+7.3f}, {v:+7.3f})  W=({ring_w[i][0]:.3f}, {ring_w[i][1]:.3f})  L={edges[i]:.3f}m")

    # 2. Fetch Esri z19 & z20 tile mosaics + Indiana IGIO 2023 6-inch leaf-off orthophoto + labeled GIS overlays!
    for zoom, half, out_name, do_ov in [(19, 1, "esri_z19_zbt.jpg", False), (20, 1, "esri_z20_zbt.jpg", True)]:
        n = 2 ** zoom; lr0 = math.radians(clat)
        fx = (clon + 180.0) / 360.0 * n
        fy = (1.0 - math.log(math.tan(lr0) + 1.0 / math.cos(lr0)) / math.pi) / 2.0 * n
        tx0, ty0 = int(fx), int(fy)
        tiles = 2 * half + 1
        cv = Image.new("RGB", (tiles * 256, tiles * 256))
        for dy in range(-half, half + 1):
            for dx in range(-half, half + 1):
                url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{ty0+dy}/{tx0+dx}"
                cv.paste(Image.open(BytesIO(fetch(url))).convert("RGB"), ((dx + half) * 256, (dy + half) * 256))
        cv.save(OUT_DIR / out_name, quality=93)
        print(f"[ESRI] Saved {out_name}")
        if do_ov:
            ov = cv.copy(); dr = ImageDraw.Draw(ov); pts = []
            for lon, lat in ring_ll:
                lr = math.radians(lat)
                px = ((lon + 180.0) / 360.0 * n - (tx0 - half)) * 256.0
                py = ((1.0 - math.log(math.tan(lr) + 1.0 / math.cos(lr)) / math.pi) / 2.0 * n - (ty0 - half)) * 256.0
                pts.append((px, py))
            dr.polygon(pts, outline=(255, 50, 50), width=3)
            for idx, (px, py) in enumerate(pts):
                dr.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(255, 225, 40), outline=(0, 0, 0))
                dr.text((px + 7, py - 8), f"V{idx}", fill=(255, 255, 80))
            ov.save(OUT_DIR / "esri_z20_zbt_overlay.jpg", quality=93)

    mx0, my0 = ll_to_3857(clat, clon); sp = 48.0
    ortho_url = (f"https://di-ingov.img.arcgis.com/arcgis/rest/services/DynamicWebMercator/Indiana_2023_Imagery/"
                 f"ImageServer/exportImage?bbox={mx0-sp},{my0-sp},{mx0+sp},{my0+sp}&bboxSR=3857&size=1024,1024&format=jpg&f=image")
    odata = fetch(ortho_url, timeout=30)
    (OUT_DIR / "indiana_ortho_6in_zbt.jpg").write_bytes(odata)
    im_ig = Image.open(BytesIO(odata)).convert("RGB"); dr = ImageDraw.Draw(im_ig); pts = []
    for lon, lat in ring_ll:
        mx, my = ll_to_3857(lat, lon)
        pts.append(((mx - (mx0 - sp)) / (2 * sp) * 1024.0, ((my0 + sp) - my) / (2 * sp) * 1024.0))
    dr.polygon(pts, outline=(255, 220, 40), width=3)
    for idx, (px, py) in enumerate(pts):
        dr.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(255, 50, 50), outline=(255, 255, 255))
        dr.text((px + 7, py - 8), f"V{idx}", fill=(255, 255, 80))
    im_ig.save(OUT_DIR / "indiana_ortho_6in_zbt_overlay.jpg", quality=93)
    print(f"[IGIO] Saved indiana_ortho_6in_zbt.jpg + overlay")

    # 3. 2018 Indiana 3DEP 5-ft LiDAR NDHM heightmap & per-wing stats!
    e_ft, n_ft = ll_to_spw_ft(clat, clon)
    te, tn = (int(e_ft) // 5000) * 5, (int(n_ft) // 5000) * 5
    tile_name = f"in2018_{te:04d}{tn:04d}_12_ndhm.tif"
    tif_data = fetch(f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tile_name}", timeout=45)
    arr = np.array(Image.open(BytesIO(tif_data)), dtype=np.float32)
    H, W = arr.shape; e0, n1, px_ft = te * 1000.0, tn * 1000.0 + 5000.0, 5000.0 / W
    N_G, SP = 280, 36.0
    hm = Image.new("RGB", (N_G, N_G)); px = hm.load()
    all_v, nw_v, conn_v, se_v = [], [], [], []
    for r in range(N_G):
        wy = cy + SP - (r / (N_G - 1)) * (2 * SP)
        for c in range(N_G):
            wx = cx - SP + (c / (N_G - 1)) * (2 * SP)
            la, lo = world_to_ll(wx, wy)
            ef, nf = ll_to_spw_ft(la, lo)
            ci = max(0, min(W - 1, int((ef - e0) / px_ft)))
            ri = max(0, min(H - 1, int((n1 - nf) / px_ft)))
            hm_m = float(arr[ri, ci]) * 0.3048006
            if hm_m < 0 or hm_m > 40: hm_m = 0.0
            if pip(wx, wy, ring_w) and hm_m > 1.5:
                all_v.append(hm_m)
                vv = -(wx - cx) * st + (wy - cy) * ct
                if vv > 4.0: nw_v.append(hm_m)
                elif vv < -2.0: se_v.append(hm_m)
                else: conn_v.append(hm_m)
            t = max(0.0, min(1.0, hm_m / 13.0))
            px[c, r] = (int(255 * min(1.0, t * 2.0)), int(255 * (1.0 - abs(t - 0.5) * 2.0)), int(255 * max(0.0, 1.0 - t * 2.0)))
    dr = ImageDraw.Draw(hm)
    dr.polygon([((wx - (cx - SP)) / (2 * SP) * (N_G - 1), ((cy + SP) - wy) / (2 * SP) * (N_G - 1)) for wx, wy in ring_w], outline=(255, 255, 255), width=2)
    hm.resize((560, 560), Image.NEAREST).save(OUT_DIR / "ndhm_zbt_heatmap.png")

    def st_dict(vals):
        if not vals: return {}
        vals = sorted(vals); pct = lambda p: round(vals[min(len(vals) - 1, int(len(vals) * p))], 2)
        return {"n": len(vals), "p10": pct(0.10), "p25": pct(0.25), "p50": pct(0.50), "p75": pct(0.75), "p90": pct(0.90), "max": round(max(vals), 2)}
    ndhm_summary = {"tile": tile_name, "all": st_dict(all_v), "nw_block": st_dict(nw_v), "connector": st_dict(conn_v), "se_bar": st_dict(se_v)}
    (OUT_DIR / "ndhm_heights_zbt_2018.json").write_text(json.dumps(ndhm_summary, indent=2), encoding="utf-8")
    print("[LIDAR]", json.dumps(ndhm_summary))

    # 4. Multi-angle Google Street View along David Ross Rd & Tower Dr!
    probes = [
        ("sv_01_david_ross_sw",  40.43420, -86.92582),
        ("sv_02_david_ross_w",   40.43435, -86.92565),
        ("sv_03_david_ross_nw",  40.43450, -86.92548),
        ("sv_04_david_ross_n",   40.43465, -86.92530),
        ("sv_05_david_ross_ne",  40.43480, -86.92512),
        ("sv_06_tower_dr_s",     40.43350, -86.92545),
        ("sv_07_tower_dr_se",    40.43358, -86.92510),
        ("sv_08_tower_dr_e",     40.43375, -86.92475),
    ]
    gsv_list = []; seen = set()
    for lbl, plat, plon in probes:
        info = discover_gsv(plat, plon)
        if not info or info["panoid"] in seen:
            continue
        seen.add(info["panoid"])
        dlon = (clon - info["lon"]) * math.cos(math.radians(info["lat"]))
        dlat = clat - info["lat"]
        dist = math.hypot(dlon * 111320.0, dlat * 111040.0)
        yaw = (math.degrees(math.atan2(dlon, dlat)) + 360.0) % 360.0
        for tag, fov in [("wide", 80), ("zoom", 46)]:
            turl = f"https://streetviewpixels-pa.googleapis.com/v1/thumbnail?panoid={info['panoid']}&cb_client=maps_sv.tactile&w=1024&h=640&yaw={yaw:.1f}&pitch=0&thumbfov={fov}"
            (OUT_DIR / f"{lbl}_{tag}.jpg").write_bytes(fetch(turl))
        gsv_list.append({"label": lbl, **info, "dist_m": round(dist, 1), "yaw_deg": round(yaw, 1)})
        print(f"  [GSV] {lbl}: date={info['date']} dist={dist:.1f}m yaw={yaw:.1f}")
    (OUT_DIR / "gsv_metadata.json").write_text(json.dumps(gsv_list, indent=2), encoding="utf-8")

    # 5. SHA-256 index
    idx = [{"file": p.name, "bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
           for p in sorted(OUT_DIR.iterdir()) if p.is_file() and p.name != "source_index.json"]
    (OUT_DIR / "source_index.json").write_text(json.dumps({"count": len(idx), "files": idx}, indent=2), encoding="utf-8")
    print(f"DONE: {len(idx)} verified primary sources in {OUT_DIR}")


if __name__ == "__main__":
    main()
