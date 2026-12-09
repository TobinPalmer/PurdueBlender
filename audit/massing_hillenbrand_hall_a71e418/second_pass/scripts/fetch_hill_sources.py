"""Fetch & SHA-256 index Purdue GIS, Esri z19 aerial, 2018 3DEP LiDAR, and official photos for R185 Hillenbrand Hall."""
import hashlib
import json
import math
import os
import re
import ssl
import urllib.parse
import urllib.request
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageDraw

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


def save_file(name, data, meta_list, url, note):
    p = OUT_DIR / name
    p.write_bytes(data)
    sha = hashlib.sha256(data).hexdigest()
    meta_list.append({"file": name, "bytes": len(data), "sha256": sha, "url": url, "note": note})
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


def main():
    meta = []
    # 1. Print exact manifest entry for Hillenbrand Hall
    manifest = json.loads((ROOT / "modular" / "manifest.json").read_text(encoding="utf-8"))
    for key in ("buildings", "assets", "detailed_assets", "massing_assets"):
        arr = manifest.get(key)
        if isinstance(arr, list):
            for it in arr:
                if isinstance(it, dict) and ASSET_ID in json.dumps(it):
                    print("MANIFEST_MATCH:", key, json.dumps(it, indent=2))
                    save_file("manifest_entry.json", json.dumps(it, indent=2).encode("utf-8"), meta,
                              "modular/manifest.json", "Manifest entry for massing_hillenbrand_hall_a71e418")

    # 2. Query Purdue Campus GIS Layer 0 for Hillenbrand Hall
    gis_url = (
        "https://mapsweb.lib.purdue.edu/arcgis/rest/services/Purdue/campus/MapServer/0/query?"
        + urllib.parse.urlencode({
            "where": "UPPER(Name) LIKE '%HILLENBRAND%' OR UPPER(ABBR) LIKE '%HILL%'",
            "outFields": "*",
            "returnGeometry": "true",
            "outSR": "4326",
            "f": "geojson",
        })
    )
    gis_data, _ = fetch_bytes(gis_url)
    gis = json.loads(gis_data.decode("utf-8"))
    save_file("purdue_gis_hill.geojson", gis_data, meta, gis_url,
              "Authoritative Purdue Campus GIS Layer 0 feature(s) for Hillenbrand Hall")

    feats = gis.get("features", [])
    print(f"GIS features found: {len(feats)}")
    target = None
    for f in feats:
        pr = f.get("properties", {})
        print("  FEAT:", pr.get("OBJECTID"), pr.get("ABBR"), pr.get("Name"), pr.get("SquareFootage"))
        if "HILLENBRAND" in str(pr.get("Name", "")).upper() and "SOUTH" not in str(pr.get("Name", "")).upper():
            target = f
    if target is None and feats:
        target = feats[0]

    rings = target["geometry"]["coordinates"]
    # Handle Polygon or MultiPolygon
    if isinstance(rings[0][0][0], (list, tuple)):
        ring = rings[0][0]
    else:
        ring = rings[0]
    pts_xy = [lonlat_to_campus(lon, lat) for lon, lat in ring[:-1]]
    xs = [p[0] for p in pts_xy]
    ys = [p[1] for p in pts_xy]
    cx, cy = 0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys))
    lon_c, lat_c = campus_to_lonlat(cx, cy)
    print(f"HILLENBRAND GIS: verts={len(pts_xy)} X=[{min(xs):.3f}, {max(xs):.3f}] ({max(xs)-min(xs):.2f}m) "
          f"Y=[{min(ys):.3f}, {max(ys):.3f}] ({max(ys)-min(ys):.2f}m) center=({cx:.3f}, {cy:.3f}) lat/lon=({lat_c:.6f}, {lon_c:.6f})")
    for i, (x, y) in enumerate(pts_xy):
        nx, ny = pts_xy[(i + 1) % len(pts_xy)]
        L = math.hypot(nx - x, ny - y)
        ang = math.degrees(math.atan2(ny - y, nx - x))
        print(f"  V{i:02d}: ({x:.3f}, {y:.3f}) -> len={L:.2f}m ang={ang:.2f}deg")

    # 3. Stitch Esri World Imagery z19 aerial (4x4 tiles) + registered cyan GIS overlay!
    zoom = 19
    xt_c, yt_c = deg2tile_f(lat_c, lon_c, zoom)
    tx0, ty0 = int(xt_c), int(yt_c)
    canvas = Image.new("RGB", (1024, 1024))
    for dy in (-2, -1, 0, 1):
        for dx in (-2, -1, 0, 1):
            u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{ty0+dy}/{tx0+dx}"
            td, _ = fetch_bytes(u)
            tile = Image.open(BytesIO(td)).convert("RGB")
            canvas.paste(tile, ((dx + 2) * 256, (dy + 2) * 256))
    px_c = (xt_c - (tx0 - 2)) * 256.0
    py_c = (yt_c - (ty0 - 2)) * 256.0
    half = 280
    box = (max(0, int(px_c - half)), max(0, int(py_c - half)), min(1024, int(px_c + half)), min(1024, int(py_c + half)))
    crop = canvas.crop(box)
    buf = BytesIO()
    crop.save(buf, format="JPEG", quality=95)
    save_file("esri_z19_hill_aerial.jpg", buf.getvalue(), meta,
              "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer",
              "Esri World Imagery z19 high-res aerial of Hillenbrand Hall roof & courtyard")

    ov = crop.copy()
    draw = ImageDraw.Draw(ov)
    poly_px = [((deg2tile_f(lat, lon, zoom)[0] - (tx0 - 2)) * 256.0 - box[0],
                (deg2tile_f(lat, lon, zoom)[1] - (ty0 - 2)) * 256.0 - box[1]) for lon, lat in ring]
    draw.line(poly_px, fill=(0, 255, 255), width=2)
    for i, (px, py) in enumerate(poly_px[:-1]):
        draw.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(255, 255, 0))
        if i % 2 == 0 or len(poly_px) <= 32:
            draw.text((px + 4, py - 6), f"V{i}", fill=(255, 255, 0))
    buf2 = BytesIO()
    ov.save(buf2, format="JPEG", quality=95)
    save_file("esri_z19_hill_gis_overlay.jpg", buf2.getvalue(), meta,
              "Esri World Imagery z19 + Purdue GIS",
              "Exact Purdue GIS footprint polygon registered over Esri z19 aerial of Hillenbrand Hall")

    # 4. Sample 2018 Indiana 3DEP 1m LiDAR DSM & DEM across a 7x7 grid spanning Hillenbrand Hall + grade!
    dsm_url = "https://gisdata.in.gov/server/rest/services/Hosted/DSM_2018_3DEP_1m/ImageServer/identify"
    dem_url = "https://gisdata.in.gov/server/rest/services/Hosted/DEM_2018_3DEP_1m/ImageServer/identify"
    lidar_grid = []
    span_x = max(xs) - min(xs)
    span_y = max(ys) - min(ys)
    for iy in range(7):
        gy = min(ys) - 8.0 + (span_y + 16.0) * iy / 6.0
        for ix in range(7):
            gx = min(xs) - 8.0 + (span_x + 16.0) * ix / 6.0
            lon, lat = campus_to_lonlat(gx, gy)
            geom = json.dumps({"x": lon, "y": lat, "spatialReference": {"wkid": 4326}})
            rec = {"ix": ix, "iy": iy, "x": round(gx, 2), "y": round(gy, 2), "dx": round(gx - cx, 1), "dy": round(gy - cy, 1)}
            for k, base in (("dsm", dsm_url), ("dem", dem_url)):
                q = urllib.parse.urlencode({"geometry": geom, "geometryType": "esriGeometryPoint", "returnGeometry": "false", "returnCatalogItems": "false", "f": "json"})
                try:
                    d, _ = fetch_bytes(f"{base}?{q}", timeout=15)
                    val = json.loads(d.decode("utf-8", errors="ignore")).get("value")
                    if val not in (None, "NoData"):
                        rec[k + "_raw"] = float(val)
                except Exception:
                    pass
            if "dsm_raw" in rec and "dem_raw" in rec:
                sf = 0.3048 if rec["dem_raw"] > 400.0 else 1.0
                rec["agl_m"] = round((rec["dsm_raw"] - rec["dem_raw"]) * sf, 2)
                rec["dem_m"] = round(rec["dem_raw"] * sf, 2)
            lidar_grid.append(rec)
    save_file("lidar_2018_3dep_grid.json", json.dumps(lidar_grid, indent=2).encode("utf-8"), meta, dsm_url,
              "2018 Indiana 3DEP 1m LiDAR 7x7 DSM/DEM height grid across Hillenbrand Hall & surrounding grade")
    # Print readable ASCII height map
    print("LIDAR AGL HEIGHT MAP (North at top, West at left):")
    for iy in range(6, -1, -1):
        row = [r for r in lidar_grid if r["iy"] == iy]
        print(f"  dy={row[0]['dy']:+5.1f}m: " + " ".join(f"{r.get('agl_m', -1):5.1f}" for r in row))

    # 5. Scrape official Purdue Housing & Dining pages for real exterior & interior photos
    pages = [
        ("housing", "https://www.purdue.edu/housing/options/residence-halls/hillenbrand.html"),
        ("dining", "https://dining.purdue.edu/ResidentialDining/locations/hillenbrand.html"),
        ("scholer", "https://www.scholer.com/projects/"),
    ]
    seen = set()
    img_count = 0
    for tag, purl in pages:
        try:
            html_b, _ = fetch_bytes(purl, timeout=20)
            html = html_b.decode("utf-8", errors="ignore")
            save_file(f"page_{tag}.html", html_b, meta, purl, f"Official HTML page ({tag}) for Hillenbrand Hall")
            imgs = re.findall(r'["\']([^"\']+\.(?:jpg|jpeg|png|webp))["\']', html, re.I)
            for src in imgs:
                full = urllib.parse.urljoin(purl, src)
                if full in seen or any(k in full.lower() for k in ("logo", "icon", "sprite", "footer", "facebook", "twitter")):
                    continue
                if tag == "scholer" and "hillenbrand" not in full.lower():
                    continue
                seen.add(full)
                try:
                    ib, ct = fetch_bytes(full, timeout=15)
                    if len(ib) > 18000 and ("image" in ct.lower() or ib[:2] == b"\xff\xd8" or ib[:4] == b"\x89PNG"):
                        img_count += 1
                        ext = ".png" if ib[:4] == b"\x89PNG" else ".jpg"
                        save_file(f"official_{tag}_{img_count:02d}{ext}", ib, meta, full, f"Official {tag} photograph of Hillenbrand Hall")
                        if img_count >= 12:
                            break
                except Exception:
                    pass
        except Exception as e:
            print(f"  WARN page {tag}: {e}")

    (OUT_DIR / "source_index.json").write_text(json.dumps({"asset_id": ASSET_ID, "source_count": len(meta), "sources": meta}, indent=2), encoding="utf-8")
    print(f"DONE: {len(meta)} primary sources saved to {OUT_DIR}")


if __name__ == "__main__":
    main()
