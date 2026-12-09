"""Fetch multi-angle Google Street View captures around Hillenbrand Hall (FID 210)
and inspect baseline .blend SHA-256 + GIS geometry details."""
import hashlib
import io
import json
import math
import os
import re
import urllib.request
from PIL import Image

BASE = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
SRC_DIR = os.path.join(BASE, "audit/massing_hillenbrand_hall_a71e418/second_pass/sources")
BLEND_PATH = os.path.join(BASE, "modular/buildings/massing_hillenbrand_hall_a71e418.blend")
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126.0"}


def http_get(url, timeout=20):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def find_pano(lat, lon, radius=80):
    url = (
        "https://maps.googleapis.com/maps/api/js/GeoPhotoService.SingleImageSearch"
        f"?pb=!1m5!1sapiv3!5sUS!11m2!1m1!1b0!2m4!1m2!3d{lat:.6f}!4d{lon:.6f}"
        f"!2d{radius}!3m10!2m2!1sen!2sUS!9m1!1e2!11m4!1m3!1e2!2b1!3e2"
        "!4m10!1e1!1e2!1e3!1e4!1e8!1e6!5m1!1e2!6m1!1e2&callback=cb"
    )
    txt = http_get(url).decode("utf-8", errors="replace")
    m_id = re.search(r'"([A-Za-z0-9_-]{22})"', txt)
    if not m_id:
        return None
    panoid = m_id.group(1)
    # Extract pano lat/lon and yaw
    m_ll = re.search(r'\[\[null,null,(40\.\d+),(-86\.\d+)\]', txt)
    plat, plon = (float(m_ll.group(1)), float(m_ll.group(2))) if m_ll else (lat, lon)
    m_yaw = re.search(r'\[\d+\.\d+,\s*(\d+\.\d+),\s*-?\d+\.\d+\]', txt)
    # Look for camera heading pattern [heading, pitch, roll] after lat/lon
    yaw = 0.0
    for mm in re.finditer(r'\[(\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)\]', txt):
        h, p, r_ = float(mm.group(1)), float(mm.group(2)), float(mm.group(3))
        if 0.0 <= h <= 360.0 and 70.0 <= p <= 110.0:
            yaw = h
            break
    return {"panoid": panoid, "lat": plat, "lon": plon, "pano_yaw": yaw}


def bearing_deg(lat1, lon1, lat2, lon2):
    dlat = lat2 - lat1
    dlon = (lon2 - lon1) * math.cos(math.radians((lat1 + lat2) * 0.5))
    return (math.degrees(math.atan2(dlon, dlat)) + 360.0) % 360.0


def fetch_pano_crop(panoid, pano_yaw, target_heading, fov_deg=92.0, zoom=3):
    # Zoom 3 Street View equirectangular grid is 8 cols x 4 rows of 512px tiles = 4096 x 2048
    # Actually zoom 3 is 7x4 or 8x4; let's fetch zoom 3 tiles dynamically (cols 0..7, rows 0..3)
    # Standard GSV zoom 3 = 8x4 (width 4096, height 2048) or 6.5x3.25
    # Test tile (0,0) and assemble full strip around target heading
    # Horizontal offset in equirectangular: center of panorama is pano_yaw
    rel_deg = ((target_heading - pano_yaw + 180.0) % 360.0) - 180.0
    # Full equirectangular at zoom=3 is 3328 x 1664 (6.5 x 3.25 tiles) or 4096x2048
    # Use zoom=2 (4x2 tiles = 2048x1024, crisp 1664x832 effective) or zoom=3 (8x4)
    cols, rows = 8, 4
    canvas = Image.new("RGB", (cols * 512, rows * 512))
    max_x_valid = 0
    max_y_valid = 0
    for y in range(rows):
        for x in range(cols):
            u = f"https://streetviewpixels-pa.googleapis.com/v1/tile?cb_client=maps_sv.tactile&panoid={panoid}&x={x}&y={y}&zoom={zoom}&nbt=1&fover=2"
            try:
                raw = http_get(u, timeout=15)
                im = Image.open(io.BytesIO(raw)).convert("RGB")
                canvas.paste(im, (x * 512, y * 512))
                # detect non-black extent
                bbox = im.getbbox()
                if bbox:
                    max_x_valid = max(max_x_valid, x * 512 + bbox[2])
                    max_y_valid = max(max_y_valid, y * 512 + bbox[3])
            except Exception:
                pass
    if max_x_valid < 512 or max_y_valid < 256:
        return None
    eq = canvas.crop((0, 0, max_x_valid, max_y_valid))
    W, H = eq.size
    # Center of equirectangular (W/2) corresponds to pano_yaw
    cx = int(((0.5 + rel_deg / 360.0) % 1.0) * W)
    crop_w = int((fov_deg / 360.0) * W)
    # Build wrapped horizontal crop
    x0 = cx - crop_w // 2
    out = Image.new("RGB", (crop_w, H))
    for dx in range(0, crop_w):
        pass
    # Fast paste with wrap
    if x0 < 0:
        left_part = eq.crop((W + x0, 0, W, H))
        right_part = eq.crop((0, 0, x0 + crop_w, H))
        out.paste(left_part, (0, 0))
        out.paste(right_part, (-x0, 0))
    elif x0 + crop_w > W:
        left_part = eq.crop((x0, 0, W, H))
        right_part = eq.crop((0, 0, x0 + crop_w - W, H))
        out.paste(left_part, (0, 0))
        out.paste(right_part, (W - x0, 0))
    else:
        out = eq.crop((x0, 0, x0 + crop_w, H))
    # Crop vertically to eye-to-sky band (22% to 68% of equirectangular height)
    y0 = int(H * 0.20)
    y1 = int(H * 0.66)
    return out.crop((0, y0, out.width, y1))


def main():
    # 1. Baseline .blend hash
    blend_info = {
        "path": BLEND_PATH,
        "bytes": os.path.getsize(BLEND_PATH),
        "sha256": sha256_file(BLEND_PATH),
    }
    print("BASELINE_BLEND:", json.dumps(blend_info))

    # 2. Building center: (40.426695, -86.926702)
    b_lat, b_lon = 40.426695, -86.926702
    # Sample street viewpoints around all 4 sides of Hillenbrand Hall:
    # North: Third St (40.42750, -86.92640) & NE (40.42748, -86.92555)
    # East: MacArthur Dr (40.42670, -86.92550) & SE (40.42595, -86.92560)
    # South: First St / Stadium-area south drive (40.42585, -86.92675) & SW (40.42595, -86.92775)
    # West: McCormick Rd (40.42670, -86.92795) & NW (40.42745, -86.92775)
    spots = [
        ("sv_01_north_3rd_st.jpg", 40.42742, -86.92655, 40.42675, -86.92660, "North facade & dining court from 3rd Street"),
        ("sv_02_ne_dining_court.jpg", 40.42740, -86.92555, 40.42685, -86.92625, "NE triple-octagon Dining Court & entrance plaza from 3rd St / MacArthur Dr"),
        ("sv_03_east_macarthur.jpg", 40.42655, -86.92555, 40.42655, -86.92650, "East facade of SE Tower & NE Dining Court from MacArthur Dr"),
        ("sv_04_se_corner.jpg", 40.42585, -86.92565, 40.42655, -86.92645, "SE corner L-tower from First St / MacArthur Dr"),
        ("sv_05_south_rotunda.jpg", 40.42595, -86.92690, 40.42655, -86.92675, "South facade & SW diagonal/rotunda from First St"),
        ("sv_06_sw_mccormick.jpg", 40.42600, -86.92785, 40.42665, -86.92685, "SW diagonal bar, rotunda & west wing from McCormick Rd"),
        ("sv_07_west_mccormick.jpg", 40.42680, -86.92790, 40.42675, -86.92685, "West facade of NW Tower from McCormick Rd"),
        ("sv_08_nw_corner.jpg", 40.42742, -86.92765, 40.42685, -86.92695, "NW corner L-tower from 3rd St / McCormick Rd"),
    ]

    idx_path = os.path.join(SRC_DIR, "source_index.json")
    idx = json.load(open(idx_path))
    existing = {s["file"]: s for s in idx["sources"]}
    seen_panos = set()
    saved = []

    for fname, lat, lon, tlat, tlon, note in spots:
        info = find_pano(lat, lon, radius=90)
        if not info:
            print(f"MISS {fname} at ({lat},{lon})")
            continue
        hdg = bearing_deg(info["lat"], info["lon"], tlat, tlon)
        print(f"FOUND {fname}: pano={info['panoid']} at ({info['lat']:.6f},{info['lon']:.6f}) yaw={info['pano_yaw']:.1f} -> hdg={hdg:.1f}")
        im = fetch_pano_crop(info["panoid"], info["pano_yaw"], hdg, fov_deg=100.0, zoom=3)
        if im is None:
            print(f"FAIL crop {fname}")
            continue
        out_path = os.path.join(SRC_DIR, fname)
        im.save(out_path, "JPEG", quality=92)
        h = sha256_file(out_path)
        sz = os.path.getsize(out_path)
        existing[fname] = {
            "file": fname,
            "bytes": sz,
            "sha256": h,
            "url": f"https://www.google.com/maps/@{info['lat']:.6f},{info['lon']:.6f},3a,75y,{hdg:.1f}h,95t/data=!3m1!1e1 (panoid={info['panoid']})",
            "note": f"Google Street View capture: {note}",
        }
        saved.append(fname)

    # Save updated source_index.json + baseline_blend_info.json
    with open(os.path.join(SRC_DIR, "baseline_blend_info.json"), "w") as f:
        json.dump(blend_info, f, indent=2)
    existing["baseline_blend_info.json"] = {
        "file": "baseline_blend_info.json",
        "bytes": os.path.getsize(os.path.join(SRC_DIR, "baseline_blend_info.json")),
        "sha256": sha256_file(os.path.join(SRC_DIR, "baseline_blend_info.json")),
        "url": "modular/buildings/massing_hillenbrand_hall_a71e418.blend",
        "note": "Baseline .blend file size and SHA-256 prior to second-pass rebuild",
    }

    idx["sources"] = sorted(existing.values(), key=lambda x: x["file"])
    idx["source_count"] = len(idx["sources"])
    with open(idx_path, "w") as f:
        json.dump(idx, f, indent=2)
    print(f"SAVED {len(saved)} streetview images; total sources = {idx['source_count']}")


if __name__ == "__main__":
    main()
