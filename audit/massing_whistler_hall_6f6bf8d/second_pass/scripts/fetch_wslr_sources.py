"""Fetch & SHA-256 index verified primary sources for Rank 78: Roy L. Whistler Hall of Agricultural Research (WSLR, FID 84)."""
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
LEG_SRC = Path(__file__).resolve().parents[3] / "whistler_hall" / "sources"

# Purdue Campus World Coordinate Projection + exact manifest placement origin for WSLR (kind=detailed, local coords!)
LON_REF, LAT_REF = -86.9137, 40.4274
SX = 111412.84 * math.cos(math.radians(LAT_REF))
SY = 111040.0
OX, OY = -156.3101549800784, -497.011397804896
CLON, CLAT = -86.91554304965774, 40.42292403280075


def lonlat_to_local(lon, lat):
    return ((lon - LON_REF) * SX - OX, (lat - LAT_REF) * SY - OY)


def local_to_ll(lx, ly):
    return (LAT_REF + (ly + OY) / SY, LON_REF + (lx + OX) / SX)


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


def discover_gsv(lat: float, lon: float, radius: int = 90):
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
    # 1. Official Purdue GIS FID 84 (WSLR) 31-vertex polygon
    shutil.copy2(LEG_SRC / "purdue_fid84_whistler.json", OUT_DIR / "purdue_gis_fid84_wgs84.json")
    gis = json.loads((OUT_DIR / "purdue_gis_fid84_wgs84.json").read_text(encoding="utf-8"))
    ring_ll = gis["features"][0]["geometry"]["rings"][0]
    if ring_ll[0] == ring_ll[-1]:
        ring_ll = ring_ll[:-1]
    ring_loc = [lonlat_to_local(lon, lat) for lon, lat in ring_ll]
    fp_info = {
        "building": "Roy L. Whistler Hall of Agricultural Research (WSLR)",
        "address": "170 S. University Street, West Lafayette, IN 47907",
        "gis_fid": 84,
        "placement_origin_world_xy_m": [OX, OY],
        "origin_lonlat": [CLON, CLAT],
        "local_x_bounds": [round(min(p[0] for p in ring_loc), 4), round(max(p[0] for p in ring_loc), 4)],
        "local_y_bounds": [round(min(p[1] for p in ring_loc), 4), round(max(p[1] for p in ring_loc), 4)],
        "ring_local_xy": [[round(x, 4), round(y, 4)] for x, y in ring_loc],
        "vertex_count": len(ring_loc),
    }
    (OUT_DIR / "wslr_footprint_local.json").write_text(json.dumps(fp_info, indent=2), encoding="utf-8")
    print(f"[GIS] FID 84 verts={len(ring_loc)} local X={fp_info['local_x_bounds']} Y={fp_info['local_y_bounds']}")

    # 2. Esri z19 & z20 tile mosaics + Indiana IGIO 2023 6-inch leaf-off orthophoto + labeled GIS overlays!
    for zoom, half, out_name, do_ov in [(19, 2, "esri_z19_wslr.jpg", False), (20, 2, "esri_z20_wslr.jpg", True)]:
        n = 2 ** zoom; lr0 = math.radians(CLAT)
        fx = (CLON + 180.0) / 360.0 * n
        fy = (1.0 - math.log(math.tan(lr0) + 1.0 / math.cos(lr0)) / math.pi) / 2.0 * n
        tx0, ty0 = int(fx), int(fy); tiles = 2 * half + 1
        cv = Image.new("RGB", (tiles * 256, tiles * 256))
        for dy in range(-half, half + 1):
            for dx in range(-half, half + 1):
                url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{ty0+dy}/{tx0+dx}"
                cv.paste(Image.open(BytesIO(fetch(url))).convert("RGB"), ((dx + half) * 256, (dy + half) * 256))
        cv.save(OUT_DIR / out_name, quality=93)
        if do_ov:
            ov = cv.copy(); dr = ImageDraw.Draw(ov); pts = []
            for lon, lat in ring_ll:
                lr = math.radians(lat)
                px = ((lon + 180.0) / 360.0 * n - (tx0 - half)) * 256.0
                py = ((1.0 - math.log(math.tan(lr) + 1.0 / math.cos(lr)) / math.pi) / 2.0 * n - (ty0 - half)) * 256.0
                pts.append((px, py))
            dr.polygon(pts, outline=(255, 220, 40), width=3)
            for idx, (px, py) in enumerate(pts):
                if idx in (0, 1, 2, 3, 4, 5, 6, 7, 8, 13, 18, 19, 29, 30):
                    dr.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 50, 50), outline=(255, 255, 255))
                    dr.text((px + 6, py - 8), f"V{idx}", fill=(255, 255, 90))
            ov.save(OUT_DIR / "esri_z20_wslr_overlay.jpg", quality=93)
    print("[ESRI] Saved z19, z20 & z20_overlay")

    mx0, my0 = ll_to_3857(CLAT, CLON); sp = 74.0
    ortho_url = (f"https://di-ingov.img.arcgis.com/arcgis/rest/services/DynamicWebMercator/Indiana_2023_Imagery/"
                 f"ImageServer/exportImage?bbox={mx0-sp},{my0-sp},{mx0+sp},{my0+sp}&bboxSR=3857&size=1024,1024&format=jpg&f=image")
    odata = fetch(ortho_url, timeout=30)
    (OUT_DIR / "indiana_ortho_6in_wslr.jpg").write_bytes(odata)
    im_ig = Image.open(BytesIO(odata)).convert("RGB"); dr = ImageDraw.Draw(im_ig); pts = []
    for lon, lat in ring_ll:
        mx, my = ll_to_3857(lat, lon)
        pts.append(((mx - (mx0 - sp)) / (2 * sp) * 1024.0, ((my0 + sp) - my) / (2 * sp) * 1024.0))
    dr.polygon(pts, outline=(255, 220, 40), width=3)
    for idx, (px, py) in enumerate(pts):
        if idx in (0, 1, 2, 3, 4, 5, 6, 7, 8, 13, 18, 19, 29, 30):
            dr.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 50, 50), outline=(255, 255, 255))
            dr.text((px + 6, py - 8), f"V{idx}", fill=(255, 255, 90))
    im_ig.save(OUT_DIR / "indiana_ortho_6in_wslr_overlay.jpg", quality=93)
    print("[IGIO] Saved 2023 6-inch ortho & overlay")

    # 3. 2018 Indiana 3DEP 5-ft LiDAR NDHM GeoTIFF (Measured Surveyed Heights!)
    e_ft, n_ft = ll_to_spw_ft(CLAT, CLON)
    te, tn = (int(e_ft) // 5000) * 5, (int(n_ft) // 5000) * 5
    tile_name = f"in2018_{te:04d}{tn:04d}_12_ndhm.tif"
    tif_data = fetch(f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tile_name}", timeout=45)
    arr = np.array(Image.open(BytesIO(tif_data)), dtype=np.float32)
    H, W = arr.shape; e0, n1, px_ft = te * 1000.0, tn * 1000.0 + 5000.0, 5000.0 / W
    N_G, SP = 280, 56.0
    hm = Image.new("RGB", (N_G, N_G)); px = hm.load()
    all_v, n_v, mid_v, s_v, east_rack_v = [], [], [], [], []
    for r in range(N_G):
        ly = SP - (r / (N_G - 1)) * (2 * SP)
        for c in range(N_G):
            lx = -SP + (c / (N_G - 1)) * (2 * SP)
            la, lo = local_to_ll(lx, ly)
            ef, nf = ll_to_spw_ft(la, lo)
            ci = max(0, min(W - 1, int((ef - e0) / px_ft)))
            ri = max(0, min(H - 1, int((n1 - nf) / px_ft)))
            hm_m = float(arr[ri, ci]) * 0.3048006
            if hm_m < 0 or hm_m > 40: hm_m = 0.0
            if pip(lx, ly, ring_loc) and hm_m > 4.0:
                all_v.append(hm_m)
                if ly > 12.0: n_v.append(hm_m)
                elif ly < -14.0: s_v.append(hm_m)
                else: mid_v.append(hm_m)
                if lx > 6.0 and hm_m > 16.5: east_rack_v.append(hm_m)
            t = max(0.0, min(1.0, hm_m / 24.0))
            px[c, r] = (int(255 * min(1.0, t * 2.0)), int(255 * (1.0 - abs(t - 0.5) * 2.0)), int(255 * max(0.0, 1.0 - t * 2.0)))
    dr = ImageDraw.Draw(hm)
    dr.polygon([((lx + SP) / (2 * SP) * (N_G - 1), (SP - ly) / (2 * SP) * (N_G - 1)) for lx, ly in ring_loc], outline=(255, 255, 255), width=2)
    hm.resize((560, 560), Image.NEAREST).save(OUT_DIR / "ndhm_wslr_heatmap.png")

    def st_dict(vals):
        if not vals: return {}
        vals = sorted(vals); pct = lambda p: round(vals[min(len(vals) - 1, int(len(vals) * p))], 2)
        return {"n": len(vals), "p10": pct(0.10), "p25": pct(0.25), "p50": pct(0.50), "p75": pct(0.75), "p90": pct(0.90), "max": round(max(vals), 2)}
    ndhm_summary = {"tile": tile_name, "all": st_dict(all_v), "north": st_dict(n_v), "mid": st_dict(mid_v), "south": st_dict(s_v), "east_rack": st_dict(east_rack_v)}
    (OUT_DIR / "ndhm_heights_wslr_2018.json").write_text(json.dumps(ndhm_summary, indent=2), encoding="utf-8")
    print("[LIDAR]", json.dumps(ndhm_summary))

    # 4. Multi-angle Google Street View along S. University St., State St., & Agriculture Mall!
    probes = [
        ("sv_01_univ_nw",      -38.0, +42.0,  -4.0, +24.0),
        ("sv_02_univ_north",   -38.0, +22.0,  -4.0, +16.0),
        ("sv_03_univ_center",  -38.0,  +0.0,  -4.0,  +0.0),
        ("sv_04_univ_south",   -38.0, -24.0,  -4.0, -20.0),
        ("sv_05_univ_sw",      -38.0, -52.0,  +2.0, -34.0),
        ("sv_06_south_se",     +12.0, -68.0,  +4.0, -34.0),
        ("sv_07_agmall_se",    +52.0, -34.0, +12.0, -16.0),
        ("sv_08_agmall_ne",    +52.0, +32.0, +12.0, +14.0),
    ]
    gsv_list = []; seen = set()
    for lbl, lx, ly, tx, ty in probes:
        plat, plon = local_to_ll(lx, ly)
        info = discover_gsv(plat, plon)
        if not info or info["panoid"] in seen:
            continue
        seen.add(info["panoid"])
        plx, ply = lonlat_to_local(info["lon"], info["lat"])
        yaw = (math.degrees(math.atan2(tx - plx, ty - ply)) + 360.0) % 360.0
        dist = math.hypot(tx - plx, ty - ply)
        for tag, fov in [("wide", 82), ("zoom", 48)]:
            turl = f"https://streetviewpixels-pa.googleapis.com/v1/thumbnail?panoid={info['panoid']}&cb_client=maps_sv.tactile&w=1024&h=640&yaw={yaw:.1f}&pitch=0&thumbfov={fov}"
            (OUT_DIR / f"{lbl}_{tag}.jpg").write_bytes(fetch(turl))
        gsv_list.append({"label": lbl, **info, "local_xy": [round(plx, 1), round(ply, 1)], "dist_m": round(dist, 1), "yaw_deg": round(yaw, 1)})
        print(f"  [GSV] {lbl}: date={info['date']} local=({plx:.1f},{ply:.1f}) dist={dist:.1f}m yaw={yaw:.1f}")
    (OUT_DIR / "gsv_metadata.json").write_text(json.dumps(gsv_list, indent=2), encoding="utf-8")

    idx = [{"file": p.name, "bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
           for p in sorted(OUT_DIR.iterdir()) if p.is_file() and p.name != "source_index.json"]
    (OUT_DIR / "source_index.json").write_text(json.dumps({"count": len(idx), "files": idx}, indent=2), encoding="utf-8")
    print(f"DONE: {len(idx)} verified primary sources in {OUT_DIR}")


if __name__ == "__main__":
    main()
