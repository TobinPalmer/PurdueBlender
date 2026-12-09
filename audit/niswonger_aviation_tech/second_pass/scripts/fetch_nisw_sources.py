"""Authoritative Ground-Truth Source Fetcher for Rank 197:
Niswonger Aviation Technology Building (`niswonger_aviation_tech`, 1401 Aviation Dr, Purdue University Airport).

Fetches & archives:
1. OSM way 256667242 + Purdue/Tippecanoe GIS footprint converted into exact LOCAL (x, y)
   relative to manifest placement_origin_xy_m = (-1325.0, -1229.5).
2. Esri World Imagery z19 & z20 mosaics + labeled local-XY polygon overlay.
3. 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF + false-color heightmap + per-zone height stats.
4. Multi-angle Google Street View exterior captures around 1401 Aviation Dr + gsv_metadata.json.
5. Official MSKTD & Associates project page + exterior/interior architectural photographs
   + contact sheet + Purdue BoT 2019 Airport HVAC/Window/Door PDF.
"""

import hashlib
import io
import json
import math
import os
import re
import ssl
import struct
import urllib.parse
import urllib.request
from PIL import Image, ImageDraw

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.abspath(os.path.join(THIS_DIR, "..", "sources"))
os.makedirs(OUT_DIR, exist_ok=True)

ORIGIN_LAT = 40.4274
ORIGIN_LON = -86.9137
M_PER_LAT = 111040.0
M_PER_LON = 84810.60416539927
PLACE_X = -1325.0
PLACE_Y = -1229.5

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36"


def fetch_bytes(url, timeout=30, data=None, headers=None):
    hdrs = {"User-Agent": UA}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
        return r.read()


def ll_to_local(lat, lon):
    wx = (lon - ORIGIN_LON) * M_PER_LON
    wy = (lat - ORIGIN_LAT) * M_PER_LAT
    return (wx - PLACE_X, wy - PLACE_Y)


def local_to_ll(lx, ly):
    wx = lx + PLACE_X
    wy = ly + PLACE_Y
    return (ORIGIN_LAT + wy / M_PER_LAT, ORIGIN_LON + wx / M_PER_LON)


def fetch_osm_way():
    print("[1/5] Fetching OSM way 256667242...")
    url = "https://api.openstreetmap.org/api/0.6/way/256667242/full.json"
    raw = fetch_bytes(url, timeout=45, headers={"Accept": "application/json"})
    p = os.path.join(OUT_DIR, "osm_way_256667242_raw.json")
    open(p, "wb").write(raw)
    obj = json.loads(raw.decode("utf-8"))
    way = next(e for e in obj["elements"] if e["type"] == "way" and e["id"] == 256667242)
    nodes = {e["id"]: (e["lat"], e["lon"]) for e in obj["elements"] if e["type"] == "node"}
    pts_ll = [nodes[nid] for nid in way["nodes"][:-1]]
    pts_loc = [ll_to_local(la, lo) for la, lo in pts_ll]
    area = sum(pts_loc[i][0] * pts_loc[(i + 1) % len(pts_loc)][1] - pts_loc[(i + 1) % len(pts_loc)][0] * pts_loc[i][1]
               for i in range(len(pts_loc))) * 0.5
    if area < 0:
        pts_loc.reverse()
        pts_ll.reverse()
        area = -area
    xs = [p[0] for p in pts_loc]
    ys = [p[1] for p in pts_loc]
    meta = {
        "way_id": 256667242,
        "tags": way.get("tags", {}),
        "vertex_count": len(pts_loc),
        "area_m2": round(area, 2),
        "local_bbox": {"x": [round(min(xs), 3), round(max(xs), 3)], "y": [round(min(ys), 3), round(max(ys), 3)]},
        "pts_local": [[round(x, 4), round(y, 4)] for x, y in pts_loc],
        "pts_latlon": [[round(la, 7), round(lo, 7)] for la, lo in pts_ll],
    }
    open(os.path.join(OUT_DIR, "nisw_footprint_local.json"), "w", encoding="utf-8").write(json.dumps(meta, indent=2))
    print(f"  OSM way 256667242: {len(pts_loc)} verts, area={area:.1f} m2, X=[{min(xs):.2f},{max(xs):.2f}], Y=[{min(ys):.2f},{max(ys):.2f}]")
    return pts_loc, pts_ll


def latlon_to_tile_xy(lat, lon, z):
    n = 2.0 ** z
    tx = (lon + 180.0) / 360.0 * n
    lr = math.radians(lat)
    ty = (1.0 - math.log(math.tan(lr) + 1.0 / math.cos(lr)) / math.pi) / 2.0 * n
    return tx, ty


def fetch_esri_mosaic(pts_loc, pts_ll, zoom=20):
    print(f"[2/5] Fetching Esri World Imagery z{zoom} mosaic + registered local-XY overlay...")
    clat = sum(p[0] for p in pts_ll) / len(pts_ll)
    clon = sum(p[1] for p in pts_ll) / len(pts_ll)
    cx, cy = latlon_to_tile_xy(clat, clon, zoom)
    ix0, iy0 = int(cx) - 2, int(cy) - 2
    grid = 5
    canvas = Image.new("RGB", (grid * 256, grid * 256))
    for gx in range(grid):
        for gy in range(grid):
            url = f"https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{iy0 + gy}/{ix0 + gx}"
            im = Image.open(io.BytesIO(fetch_bytes(url, timeout=25))).convert("RGB")
            canvas.paste(im, (gx * 256, gy * 256))
    p_raw = os.path.join(OUT_DIR, f"esri_z{zoom}_nisw_aerial.jpg")
    canvas.save(p_raw, quality=92)

    ov = canvas.copy()
    dr = ImageDraw.Draw(ov)

    def ll_to_px(lat, lon):
        tx, ty = latlon_to_tile_xy(lat, lon, zoom)
        return ((tx - ix0) * 256.0, (ty - iy0) * 256.0)

    # Local XY 10m grid lines
    for gx in range(-60, 61, 10):
        a = ll_to_px(*local_to_ll(gx, -70))
        b = ll_to_px(*local_to_ll(gx, 70))
        dr.line([a, b], fill=(80, 220, 255), width=1)
        dr.text((a[0] + 2, 12), f"X={gx}", fill=(120, 240, 255))
    for gy in range(-70, 71, 10):
        a = ll_to_px(*local_to_ll(-60, gy))
        b = ll_to_px(*local_to_ll(60, gy))
        dr.line([a, b], fill=(80, 220, 255), width=1)
        dr.text((10, a[1] + 2), f"Y={gy}", fill=(120, 240, 255))

    poly_px = [ll_to_px(la, lo) for la, lo in pts_ll]
    for i in range(len(poly_px)):
        p1, p2 = poly_px[i], poly_px[(i + 1) % len(poly_px)]
        dr.line([p1, p2], fill=(255, 60, 40), width=3)
    for i, (px, py) in enumerate(poly_px):
        dr.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 235, 0), outline=(0, 0, 0))
        dr.text((px + 5, py - 10), f"{i}({pts_loc[i][0]:.0f},{pts_loc[i][1]:.0f})", fill=(255, 240, 80))
    # Origin marker (0,0)
    ox, oy = ll_to_px(*local_to_ll(0, 0))
    dr.ellipse([ox - 6, oy - 6, ox + 6, oy + 6], fill=(0, 255, 120), outline=(0, 0, 0))
    dr.text((ox + 8, oy - 8), "LOCAL (0,0)", fill=(0, 255, 120))
    p_ov = os.path.join(OUT_DIR, f"esri_z{zoom}_nisw_overlay.jpg")
    ov.save(p_ov, quality=92)
    print(f"  Saved {p_raw} & {p_ov}")


def fetch_lidar_ndhm(pts_loc):
    print("[3/5] Fetching 2018 Indiana 5-ft 3DEP LiDAR NDHM...")
    la_s, lo_w = local_to_ll(-65, -75)
    la_n, lo_e = local_to_ll(65, 75)

    def ll_to_wm(lat, lon):
        x = lon * 20037508.34 / 180.0
        y = math.log(math.tan((90.0 + lat) * math.pi / 360.0)) / (math.pi / 180.0) * 20037508.34 / 180.0
        return x, y

    x0, y0 = ll_to_wm(la_s, lo_w)
    x1, y1 = ll_to_wm(la_n, lo_e)
    w, h = 260, 300
    params = urllib.parse.urlencode({
        "bbox": f"{x0:.2f},{y0:.2f},{x1:.2f},{y1:.2f}",
        "bboxSR": "3857",
        "imageSR": "3857",
        "size": f"{w},{h}",
        "format": "tiff",
        "pixelType": "F32",
        "noDataInterpretation": "esriNoDataMatchAny",
        "interpolation": "RSP_BilinearInterpolation",
        "f": "image",
    })
    url = f"https://gisdata.in.gov/server/rest/services/Elevation/IN_3DEP_2018_5ft_NDHM/ImageServer/exportImage?{params}"
    try:
        raw = fetch_bytes(url, timeout=45)
        tif_path = os.path.join(OUT_DIR, "lidar_3dep_2018_ndhm.tif")
        open(tif_path, "wb").write(raw)
        im = Image.open(io.BytesIO(raw))
        # NDHM values in Indiana 5-ft service are in FEET above ground -> convert to METERS (* 0.3048)!
        px = im.load()
        vis = Image.new("RGB", (w, h))
        vpx = vis.load()
        vals_all = []
        # Sample grid of local (x, y) in 10m cells
        grid_stats = {}
        for j in range(h):
            ly = 75.0 - (j + 0.5) / h * 150.0
            for i in range(w):
                lx = -65.0 + (i + 0.5) / w * 130.0
                v_ft = float(px[i, j])
                if not math.isfinite(v_ft) or v_ft < -5 or v_ft > 200:
                    v_m = 0.0
                else:
                    v_m = v_ft * 0.3048
                vals_all.append(v_m)
                t = max(0.0, min(1.0, v_m / 13.0))
                r = int(min(255, max(0, (t - 0.3) * 380)))
                g = int(min(255, max(0, (1.0 - abs(t - 0.5) * 2.0) * 255)))
                b = int(min(255, max(0, (0.6 - t) * 400)))
                vpx[i, j] = (r, g, b)
                if -45 <= lx <= 40 and -45 <= ly <= 50 and v_m > 2.5:
                    ck = f"{int(lx // 10) * 10}_{int(ly // 10) * 10}"
                    grid_stats.setdefault(ck, []).append(v_m)
        summary = {}
        for k, arr in sorted(grid_stats.items()):
            arr.sort()
            if len(arr) >= 6:
                summary[k] = {
                    "n": len(arr),
                    "p50_m": round(arr[len(arr) // 2], 2),
                    "p90_m": round(arr[int(len(arr) * 0.90)], 2),
                    "max_m": round(arr[-1], 2),
                }
        # Draw polygon & height labels on upscaled heightmap
        vis_big = vis.resize((w * 3, h * 3), Image.NEAREST)
        dr = ImageDraw.Draw(vis_big)
        def loc_to_vpx(lx, ly):
            return ((lx + 65.0) / 130.0 * w * 3, (75.0 - ly) / 150.0 * h * 3)
        ppx = [loc_to_vpx(x, y) for x, y in pts_loc]
        for i in range(len(ppx)):
            dr.line([ppx[i], ppx[(i + 1) % len(ppx)]], fill=(255, 255, 255), width=2)
        for k, st in summary.items():
            gx, gy = [int(z) for z in k.split("_")]
            px0, py0 = loc_to_vpx(gx + 5, gy + 5)
            dr.text((px0 - 16, py0 - 6), f"{st['p50_m']:.1f}m", fill=(255, 255, 255))
        vis_big.save(os.path.join(OUT_DIR, "lidar_ndhm_overlay.jpg"), quality=92)
        open(os.path.join(OUT_DIR, "lidar_heights.json"), "w", encoding="utf-8").write(json.dumps(summary, indent=2))
        print(f"  LiDAR NDHM saved ({len(summary)} 10m building cells, max={max(vals_all):.2f} m)")
    except Exception as e:
        print(f"  LiDAR NDHM warning: {e}")


def fetch_gsv():
    print("[4/5] Fetching multi-angle Google Street View exterior captures around 1401 Aviation Dr...")
    # Target building center in local coords ~ (-8, 8)
    tgt_lat, tgt_lon = local_to_ll(-8.0, 8.0)
    probes = [
        ("sv_01_north_main_entrance",  local_to_ll(-2.0,  62.0)),
        ("sv_02_ne_aviation_dr",       local_to_ll(36.0,  60.0)),
        ("sv_03_nw_aviation_dr",       local_to_ll(-42.0, 62.0)),
        ("sv_04_east_entry_drive",     local_to_ll(46.0,  22.0)),
        ("sv_05_se_corner_road",       local_to_ll(44.0, -28.0)),
        ("sv_06_west_hangar_drive",    local_to_ll(-62.0, 24.0)),
        ("sv_07_far_ne_approach",      local_to_ll(68.0,  62.0)),
        ("sv_08_far_nw_approach",      local_to_ll(-72.0, 62.0)),
    ]
    meta = {}
    seen_panos = set()
    for name, (plat, plon) in probes:
        qurl = (
            "https://maps.googleapis.com/maps/api/js/GeoPhotoService.SingleImageSearch"
            f"?pb=!1m5!1sapiv3!5sUS!11m2!1m1!1b0!2m4!1m2!3d{plat:.6f}!4d{plon:.6f}!2d90!3m10!2m2!1sen!2sUS"
            "!9m1!1e2!11m4!1m3!1e2!2b1!3e2!4m10!1e1!1e2!1e3!1e4!1e8!1e6!5m1!1e2!6m1!1e2&callback=cb"
        )
        try:
            txt = fetch_bytes(qurl, timeout=20).decode("utf-8", "ignore")
            m = re.search(r'"([A-Za-z0-9_-]{22})"', txt)
            if not m:
                print(f"  {name}: no pano found")
                continue
            pid = m.group(1)
            coords = re.findall(r'\[null,null,(40\.4[0-9]+),(-86\.9[0-9]+)\]', txt)
            if coords:
                p_lat, p_lon = float(coords[0][0]), float(coords[0][1])
            else:
                p_lat, p_lon = plat, plon
            dm = re.search(r'\[20(1[0-9]|2[0-6]),([0-9]{1,2})\]', txt)
            date_s = f"20{dm.group(1)}-{int(dm.group(2)):02d}" if dm else "unknown"
            if pid in seen_panos:
                continue
            seen_panos.add(pid)
            dx = (tgt_lon - p_lon) * M_PER_LON
            dy = (tgt_lat - p_lat) * M_PER_LAT
            yaw = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
            img_url = f"https://streetviewpixels-pa.googleapis.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1024&h=640&pitch=4&panoid={pid}&yaw={yaw:.1f}&fov=75"
            jpg = fetch_bytes(img_url, timeout=25)
            out_p = os.path.join(OUT_DIR, f"{name}.jpg")
            open(out_p, "wb").write(jpg)
            meta[name] = {"pano": pid, "lat": p_lat, "lon": p_lon, "date": date_s, "yaw": round(yaw, 1), "bytes": len(jpg)}
            print(f"  {name}: pano={pid} date={date_s} yaw={yaw:.1f} ({len(jpg)} bytes)")
        except Exception as e:
            print(f"  {name} error: {e}")
    open(os.path.join(OUT_DIR, "gsv_metadata.json"), "w", encoding="utf-8").write(json.dumps(meta, indent=2))


def fetch_msktd_and_bot():
    print("[5/5] Fetching official MSKTD project page + photos & Purdue BoT 2019 PDF...")
    msktd_dir = os.path.join(OUT_DIR, "msktd_images")
    os.makedirs(msktd_dir, exist_ok=True)
    try:
        html = fetch_bytes("https://msktd.com/project/purdue-university-niswonger-aviation-technology/", timeout=30).decode("utf-8", "ignore")
        open(os.path.join(OUT_DIR, "msktd_project_page.html"), "w", encoding="utf-8").write(html)
        urls = sorted(set(re.findall(r'https://[^"\'\s<>]+(?:niswonger|aviation|purdue)[^"\'\s<>]*\.(?:jpg|jpeg|png|webp)', html, re.I)))
        if not urls:
            urls = sorted(set(re.findall(r'https://msktd\.com/wp-content/uploads/[^"\'\s<>]+\.(?:jpg|jpeg|png|webp)', html, re.I)))
        # Filter out thumbnails (-150x150, -300x200 etc.) when full-res exists
        clean_urls = [u for u in urls if not re.search(r'-\d+x\d+\.', u) and "logo" not in u.lower()]
        if not clean_urls:
            clean_urls = urls[:16]
        saved = []
        for idx, u in enumerate(clean_urls[:14]):
            try:
                b = fetch_bytes(u, timeout=25)
                if len(b) < 8000:
                    continue
                im = Image.open(io.BytesIO(b)).convert("RGB")
                if im.width < 320:
                    continue
                fn = f"msktd_{idx+1:02d}_{hashlib.md5(u.encode()).hexdigest()[:8]}.jpg"
                im.save(os.path.join(msktd_dir, fn), quality=90)
                saved.append((fn, u, im.size))
                print(f"  MSKTD photo {fn} ({im.size})")
            except Exception:
                pass
        if saved:
            tw, th = 420, 280
            cols = 3
            rows = (len(saved) + cols - 1) // cols
            sh = Image.new("RGB", (tw * cols, th * rows), (24, 24, 28))
            dr = ImageDraw.Draw(sh)
            for i, (fn, _, _) in enumerate(saved):
                im = Image.open(os.path.join(msktd_dir, fn)).resize((tw, th), Image.BILINEAR)
                x, y = (i % cols) * tw, (i // cols) * th
                sh.paste(im, (x, y))
                dr.rectangle([x, y, x + 210, y + 20], fill=(0, 0, 0))
                dr.text((x + 5, y + 4), fn, fill=(255, 255, 0))
            sh.save(os.path.join(OUT_DIR, "msktd_contact_sheet.jpg"), quality=88)
        open(os.path.join(OUT_DIR, "msktd_photo_index.json"), "w", encoding="utf-8").write(json.dumps(saved, indent=2))
    except Exception as e:
        print(f"  MSKTD fetch warning: {e}")

    try:
        pdf = fetch_bytes("https://www.purdue.edu/bot/meetings/past-meetings/2019/06.%20aug/pfc/508_Airport-HVAC-Window-Overhead-Door.pdf", timeout=30)
        open(os.path.join(OUT_DIR, "purdue_bot_2019_airport_hvac.pdf"), "wb").write(pdf)
        print(f"  Saved Purdue BoT 2019 PDF ({len(pdf)} bytes)")
    except Exception as e:
        print(f"  Purdue BoT PDF warning: {e}")


if __name__ == "__main__":
    pts_loc, pts_ll = fetch_osm_way()
    fetch_esri_mosaic(pts_loc, pts_ll, zoom=19)
    fetch_esri_mosaic(pts_loc, pts_ll, zoom=20)
    fetch_lidar_ndhm(pts_loc)
    fetch_gsv()
    fetch_msktd_and_bot()
    print("[NISW SOURCES] Complete!")
