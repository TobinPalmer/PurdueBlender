#!/usr/bin/env python3
"""Fetch & archive all primary visual, aerial & web sources for The Pete Dye Clubhouse (R217)."""
import hashlib
import json
import math
import re
import shutil
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
BID = "massing_the_pete_dye_clubhouse_a3a9641"
OLD_SRC = ROOT / "audit" / BID / "sources"
SRC_DIR = ROOT / "audit" / BID / "second_pass" / "sources"
SRC_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36"}

# Exact OSM way/1319175917 4-vertex ring (lat, lon)
OSM_NODES = [
    (40.4385837, -86.9258324),  # V0 (SE)
    (40.4387181, -86.9257261),  # V1 (NE)
    (40.4389055, -86.9261354),  # V2 (NW)
    (40.4387712, -86.9262416),  # V3 (SW)
]
LAT_C = sum(p[0] for p in OSM_NODES) / len(OSM_NODES)
LON_C = sum(p[1] for p in OSM_NODES) / len(OSM_NODES)


def latlon_to_world(lat, lon):
    x = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274))
    y = (lat - 40.4274) * 111040.0
    return (x, y)


def fetch_url(url, timeout=20):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def fetch_esri_mosaic(zoom, grid_rad, out_name):
    def deg2num(lat, lon, z):
        lr = math.radians(lat)
        n = 2.0 ** z
        xt = (lon + 180.0) / 360.0 * n
        yt = (1.0 - math.asinh(math.tan(lr)) / math.pi) / 2.0 * n
        return xt, yt

    xc, yc = deg2num(LAT_C, LON_C, zoom)
    ix0, iy0 = int(xc), int(yc)
    span = 2 * grid_rad + 1
    mosaic = Image.new("RGB", (span * 256, span * 256))
    for dx in range(-grid_rad, grid_rad + 1):
        for dy in range(-grid_rad, grid_rad + 1):
            tx, ty = ix0 + dx, iy0 + dy
            url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{ty}/{tx}"
            try:
                data = fetch_url(url, timeout=15)
                from io import BytesIO
                tile = Image.open(BytesIO(data)).convert("RGB")
                mosaic.paste(tile, ((dx + grid_rad) * 256, (dy + grid_rad) * 256))
            except Exception as e:
                print(f"  tile err z{zoom} {tx},{ty}: {e}")
    out_p = SRC_DIR / out_name
    mosaic.save(out_p, "PNG")
    print(f"  Saved {out_name} {mosaic.size}")
    return mosaic, ix0 - grid_rad, iy0 - grid_rad, deg2num


def make_overlay(mosaic, tx0, ty0, zoom, deg2num):
    ov = mosaic.copy()
    dr = ImageDraw.Draw(ov)
    pts = []
    for lat, lon in OSM_NODES:
        xf, yf = deg2num(lat, lon, zoom)
        pts.append(((xf - tx0) * 256.0, (yf - ty0) * 256.0))
    dr.polygon(pts, outline=(255, 220, 40), width=4)
    for i, (px, py) in enumerate(pts):
        dr.ellipse((px - 7, py - 7, px + 7, py + 7), fill=(255, 60, 40), outline=(255, 255, 255), width=2)
        dr.text((px + 10, py - 10), f"V{i}", fill=(255, 255, 0))
    # Draw edge midpoints & cardinal labels
    for i in range(4):
        j = (i + 1) % 4
        mx, my = 0.5 * (pts[i][0] + pts[j][0]), 0.5 * (pts[i][1] + pts[j][1])
        dr.text((mx - 16, my - 8), f"E{i}", fill=(80, 255, 255))
    ov.save(SRC_DIR / "esri_z19_footprint_overlay.png", "PNG")
    print("  Saved esri_z19_footprint_overlay.png")


def scrape_images(page_url, prefix, max_imgs=10):
    saved = []
    try:
        html = fetch_url(page_url, timeout=20).decode("utf-8", errors="ignore")
    except Exception as e:
        print(f"  Page fetch fail {page_url}: {e}")
        return saved
    urls = re.findall(r'https?://[^\s"\'<>]+\.(?:jpg|jpeg|png|webp)', html, flags=re.I)
    seen = set()
    idx = 0
    for u in urls:
        lu = u.lower()
        if any(bad in lu for bad in ("logo", "icon", "favicon", "avatar", "sprite", "150x150", "300x", "thumb", "svg")):
            continue
        if u in seen:
            continue
        seen.add(u)
        try:
            data = fetch_url(u, timeout=15)
            if len(data) < 28000:
                continue
            ext = Path(u.split("?")[0]).suffix.lower() or ".jpg"
            idx += 1
            fn = f"{prefix}_{idx:02d}{ext}"
            (SRC_DIR / fn).write_bytes(data)
            saved.append((fn, u, len(data)))
            print(f"  DL {fn} ({len(data)//1024} KB) <- {u[:90]}")
            if idx >= max_imgs:
                break
        except Exception:
            continue
    return saved


def main():
    # 1. Copy verified existing primary sources
    for fn in ("exterior_04.webp", "exterior_08.webp", "exterior_13.webp", "exterior_37.webp", "golf_complex_09.webp", "osm_way_1319175917.json"):
        src = OLD_SRC / fn
        if src.exists():
            shutil.copy2(src, SRC_DIR / fn)
            print(f"  Copied {fn}")

    # 2. Compute exact world footprint & edge lengths
    wpts = [latlon_to_world(lat, lon) for lat, lon in OSM_NODES]
    edges = []
    for i in range(4):
        j = (i + 1) % 4
        dx, dy = wpts[j][0] - wpts[i][0], wpts[j][1] - wpts[i][1]
        L = math.hypot(dx, dy)
        ang = math.degrees(math.atan2(dy, dx))
        edges.append({"edge": f"V{i}->V{j}", "len_m": round(L, 4), "angle_deg": round(ang, 3)})
    geom_info = {
        "osm_way_id": 1319175917,
        "centroid_latlon": [round(LAT_C, 7), round(LON_C, 7)],
        "world_vertices_ccw": [[round(x, 6), round(y, 6)] for x, y in wpts],
        "edges": edges,
    }
    (SRC_DIR / "osm_footprint_geometry.json").write_text(json.dumps(geom_info, indent=2))
    print(json.dumps(geom_info, indent=2))

    # 3. Fetch Esri z19 aerial + labeled overlay & z18 context
    m19, tx0, ty0, deg2num = fetch_esri_mosaic(19, 2, "esri_z19_aerial.png")
    make_overlay(m19, tx0, ty0, 19, deg2num)
    fetch_esri_mosaic(18, 1, "esri_z18_golf_context.png")

    # 4. Scrape official Boilerhouse Prime, KTGY, CE Solutions & Purdue Golf pages for interior & exterior photos!
    pages = [
        ("https://www.boilerhouseprime.com/", "bhp_web", 8),
        ("https://www.boilerhouseprime.com/private-dining", "bhp_pdr", 6),
        ("https://www.cesolutionsinc.com/pete-dye-clubhouse", "ces_web", 8),
        ("https://ktgy.com/work/boilerhouse-prime/", "ktgy_bhp", 10),
        ("https://purduegolf.com/clubhouse/", "pgolf_web", 6),
    ]
    url_log = {}
    for url, pref, lim in pages:
        print(f"Scraping {url} ...")
        for fn, u, sz in scrape_images(url, pref, lim):
            url_log[fn] = u

    # 5. Build SHA-256 source index
    entries = []
    for p in sorted(SRC_DIR.iterdir()):
        if p.is_file() and p.name != "source_index.json":
            entries.append({
                "file": p.name,
                "bytes": p.stat().st_size,
                "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                "source_url": url_log.get(p.name, "local/osm/esri/ce_solutions"),
            })
    (SRC_DIR / "source_index.json").write_text(json.dumps({"count": len(entries), "sources": entries}, indent=2))
    print(f"TOTAL ARCHIVED SOURCES: {len(entries)}")


if __name__ == "__main__":
    main()
