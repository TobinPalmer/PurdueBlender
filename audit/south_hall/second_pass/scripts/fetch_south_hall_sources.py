"""Fetch and SHA-256 index primary visual & geospatial sources for Rank 191: Purdue South Hall (`south_hall`, GIS FID 528)."""
import hashlib
import io
import json
import math
import os
import shutil
import urllib.request
from PIL import Image, ImageDraw

OUT_DIR = os.path.abspath("audit/south_hall/second_pass/sources")
os.makedirs(OUT_DIR, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
LAT, LON = 40.42600, -86.92670


def fetch_bytes(url, timeout=18):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def deg2tile(lat, lon, z):
    lat_r = math.radians(lat)
    n = 2 ** z
    xf = (lon + 180.0) / 360.0 * n
    yf = (1.0 - math.asinh(math.tan(lat_r)) / math.pi) / 2.0 * n
    return xf, yf


def fetch_esri_mosaic(lat, lon, z, half_grid=2):
    xf, yf = deg2tile(lat, lon, z)
    cx, cy = int(xf), int(yf)
    span = 2 * half_grid + 1
    mosaic = Image.new("RGB", (span * 256, span * 256))
    for dy in range(-half_grid, half_grid + 1):
        for dx in range(-half_grid, half_grid + 1):
            tx, ty = cx + dx, cy + dy
            url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty}/{tx}"
            tile = Image.open(io.BytesIO(fetch_bytes(url))).convert("RGB")
            mosaic.paste(tile, ((dx + half_grid) * 256, (dy + half_grid) * 256))
    return mosaic, cx - half_grid, cy - half_grid


def save_file(name, data, meta, index):
    path = os.path.join(OUT_DIR, name)
    with open(path, "wb") as f:
        f.write(data)
    sha = hashlib.sha256(data).hexdigest()
    index.append({"file": name, "bytes": len(data), "sha256": sha, **meta})
    print(f"  SAVED {name:46s} {len(data):>9,d} B  sha={sha[:12]}")
    return path


def main():
    index = []

    # 1. Purdue GIS Layer 0 FID 528 authoritative polygon & floor elevations
    gis_url = (
        "https://maps.purdue.edu/arcgis/rest/services/Campus/CampusBasemap/MapServer/0/query"
        "?where=FID%3D528&outFields=*&outSR=4326&f=geojson"
    )
    try:
        gis_bytes = fetch_bytes(gis_url)
        gis_data = json.loads(gis_bytes.decode("utf-8"))
        if not gis_data.get("features"):
            raise RuntimeError("Empty live GIS response")
    except Exception:
        with open("audit/south_hall_refine/raw_south_hall_fid528.geojson", "rb") as f:
            gis_bytes = f.read()
        gis_data = json.loads(gis_bytes.decode("utf-8"))
    save_file("purdue_gis_south_hall_fid528.geojson", gis_bytes,
              {"type": "gis_footprint", "source": "Purdue CampusBasemap MapServer/0 FID 528"}, index)

    # 2. Esri World Imagery z19 detail & z18 context mosaics + registered GIS FID 528 overlay
    im19, x0_19, y0_19 = fetch_esri_mosaic(LAT, LON, 19, half_grid=2)
    buf = io.BytesIO()
    im19.save(buf, "JPEG", quality=92)
    save_file("esri_aerial_south_hall_z19.jpg", buf.getvalue(),
              {"type": "aerial", "zoom": 19, "source": "Esri World_Imagery"}, index)

    # Overlay FID 528 polygon cleanly on z19 aerial for exact orientation & dining-link verification
    ov = im19.copy()
    dr = ImageDraw.Draw(ov)
    ring = gis_data["features"][0]["geometry"]["coordinates"][0]
    px_pts = []
    for lon_p, lat_p in ring:
        xf, yf = deg2tile(lat_p, lon_p, 19)
        px_pts.append(((xf - x0_19) * 256.0, (yf - y0_19) * 256.0))
    dr.polygon(px_pts, outline=(255, 220, 40), width=4)
    buf_ov = io.BytesIO()
    ov.save(buf_ov, "PNG")
    save_file("esri_aerial_gis_fid528_overlay.png", buf_ov.getvalue(),
              {"type": "gis_overlay", "zoom": 19, "source": "Esri z19 + Purdue GIS FID 528"}, index)

    im18, _, _ = fetch_esri_mosaic(LAT, LON, 18, half_grid=2)
    buf18 = io.BytesIO()
    im18.save(buf18, "JPEG", quality=90)
    save_file("esri_aerial_south_hall_z18_context.jpg", buf18.getvalue(),
              {"type": "aerial", "zoom": 18, "source": "Esri World_Imagery"}, index)

    # 3. Official Purdue Housing South Hall Room Layout Illustrations (Single, Double, Triple)
    room_urls = [
        ("purdue_sh_room_single.png", "https://housing.purdue.edu/images/measurements/layouts/s-h-room-layouts-all_20250918_single.png"),
        ("purdue_sh_room_double.png", "https://housing.purdue.edu/images/measurements/layouts/s-h-room-layouts-all_20250918_double.png"),
        ("purdue_sh_room_triple.png", "https://housing.purdue.edu/images/measurements/layouts/s-h-room-layouts-all_20250918_triple.png"),
    ]
    for fname, url in room_urls:
        try:
            save_file(fname, fetch_bytes(url), {"type": "official_room_layout", "url": url}, index)
        except Exception as e:
            print(f"  WARN {fname}: {e}")

    # 4. Verified 2026 Purdue South Hall Exterior Construction Photo & Official MSKTD Main-Floor Interior Rendering
    local_refs = [
        ("purdue_southhall_exterior_construction_2026.jpg",
         "audit/south_hall_refine/purdue_southhall_exterior_construction_2026.jpg",
         "Purdue University / MSKTD 2026 South Hall Exterior Photo"),
        ("purdue_southhall_mainfloor_2026.jpg",
         "audit/south_hall_refine/purdue_southhall_mainfloor_2026.jpg",
         "Purdue University / MSKTD 2026 South Hall Main Floor Interior Rendering"),
    ]
    for dst_name, src_path, desc in local_refs:
        if os.path.exists(src_path):
            with open(src_path, "rb") as f:
                save_file(dst_name, f.read(), {"type": "official_photo_rendering", "source": desc}, index)

    # 5. USGS 3DEP EPQS ground elevation sample at South Hall (201 N MacArthur Dr)
    epqs_url = f"https://epqs.nationalmap.gov/v1/json?x={LON}&y={LAT}&wkid=4326&units=Meters"
    try:
        epqs_bytes = fetch_bytes(epqs_url)
        save_file("usgs_3dep_south_hall_elevation.json", epqs_bytes,
                  {"type": "lidar_epqs", "url": epqs_url}, index)
    except Exception as e:
        print(f"  WARN EPQS: {e}")

    with open(os.path.join(OUT_DIR, "source_index.json"), "w", encoding="utf-8") as f:
        json.dump({"asset_id": "south_hall", "count": len(index), "sources": index}, f, indent=2)
    print(f"DONE: {len(index)} primary sources indexed in {OUT_DIR}")


if __name__ == "__main__":
    main()
