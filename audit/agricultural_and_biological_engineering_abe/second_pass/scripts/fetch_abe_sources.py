"""Phase 1 Ground-Truth Research Fetcher for Rank 80:
Purdue Agricultural & Biological Engineering (`agricultural_and_biological_engineering_abe`, `ABE`, 225 S University St).
Fetches:
  1. High-res 2023/2025 Indiana IGIO 6-inch orthophoto + Esri z19 & z20 aerials + exact labeled 22-vertex footprint overlay
  2. Official Flad Architects / Education Snapshots / Pepper Construction / Farm Progress / Purdue ABE exterior & interior photos
  3. SHA-256 indexed `source_index.json`
"""

import hashlib, html, json, math, os, re, urllib.request
from io import BytesIO
from PIL import Image, ImageDraw

REPO = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
SRC_DIR = f"{REPO}/audit/agricultural_and_biological_engineering_abe/second_pass/sources"
os.makedirs(SRC_DIR, exist_ok=True)
GALLERY_DIR = f"{SRC_DIR}/official_gallery"
os.makedirs(GALLERY_DIR, exist_ok=True)

# Exact manifest campus CRS origin & ABE placement_origin_xy_m
LAT0, LON0 = 40.4274, -86.9137
M_PER_LAT = 111040.0
M_PER_LON = 84810.60416539927
OX, OY = -246.71846085020562, -632.8773862787382

CLAT = LAT0 + OY / M_PER_LAT
CLON = LON0 + OX / M_PER_LON
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36"}


def fetch_bytes(url, timeout=25):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def local_xy_to_wgs84(lx, ly):
    wx, wy = OX + lx, OY + ly
    return (LON0 + wx / M_PER_LON, LAT0 + wy / M_PER_LAT)


def wgs84_to_merc(lon, lat):
    x = lon * 20037508.34 / 180.0
    y = math.log(math.tan((90.0 + lat) * math.pi / 360.0)) / (math.pi / 180.0) * 20037508.34 / 180.0
    return (x, y)


def fetch_esri_mosaic(zoom, span_tiles, out_raw, out_overlay=None, pts_local=None):
    def deg2num(lat_deg, lon_deg, z):
        lat_rad = math.radians(lat_deg)
        n = 2.0 ** z
        xt = (lon_deg + 180.0) / 360.0 * n
        yt = (1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n
        return xt, yt

    cx, cy = deg2num(CLAT, CLON, zoom)
    ix0, iy0 = int(cx) - span_tiles, int(cy) - span_tiles
    size = (2 * span_tiles + 1) * 256
    canvas = Image.new("RGB", (size, size))
    for dx in range(2 * span_tiles + 1):
        for dy in range(2 * span_tiles + 1):
            tx, ty = ix0 + dx, iy0 + dy
            url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{ty}/{tx}"
            im = Image.open(BytesIO(fetch_bytes(url))).convert("RGB")
            canvas.paste(im, (dx * 256, dy * 256))
    # Crop centered around CLAT/CLON
    px_c = (cx - ix0) * 256
    py_c = (cy - iy0) * 256
    half = 480 if zoom >= 20 else 440
    x0, y0 = int(px_c - half), int(py_c - half)
    cropped = canvas.crop((x0, y0, x0 + 2 * half, y0 + 2 * half))
    cropped.save(out_raw, quality=94)

    if out_overlay and pts_local:
        ov = cropped.copy()
        d = ImageDraw.Draw(ov)
        poly_px = []
        for lx, ly in pts_local:
            lon, lat = local_xy_to_wgs84(lx, ly)
            tx, ty = deg2num(lat, lon, zoom)
            poly_px.append(((tx - ix0) * 256 - x0, (ty - iy0) * 256 - y0))
        for i in range(len(poly_px)):
            p0, p1 = poly_px[i], poly_px[(i + 1) % len(poly_px)]
            d.line([p0, p1], fill=(255, 225, 40), width=3)
        for i, (px, py) in enumerate(poly_px):
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 50, 50), outline=(255, 255, 255))
            d.text((px + 5, py - 8), f"V{i:02d}", fill=(255, 255, 180))
        ov.save(out_overlay, quality=94)


def fetch_indiana_ortho(pts_local):
    mx, my = wgs84_to_merc(CLON, CLAT)
    hw = 95.0
    bbox = f"{mx-hw},{my-hw},{mx+hw},{my+hw}"
    urls = [
        ("indiana_ortho_2025", f"https://gisdata.in.gov/server/rest/services/Hosted/Statewide_Imagery_2025/ImageServer/exportImage?bbox={bbox}&bboxSR=3857&size=1200,1200&imageSR=3857&format=jpg&f=image"),
        ("indiana_ortho_2023", f"https://gisdata.in.gov/server/rest/services/Hosted/Statewide_Imagery_2023/ImageServer/exportImage?bbox={bbox}&bboxSR=3857&size=1200,1200&imageSR=3857&format=jpg&f=image"),
        ("indiana_ortho_best", f"https://gisdata.in.gov/server/rest/services/Hosted/Indiana_Imagery_Best_Available/ImageServer/exportImage?bbox={bbox}&bboxSR=3857&size=1200,1200&imageSR=3857&format=jpg&f=image"),
    ]
    for name, u in urls:
        try:
            raw = fetch_bytes(u, timeout=25)
            im = Image.open(BytesIO(raw)).convert("RGB")
            out_r = f"{SRC_DIR}/{name}_raw.jpg"
            im.save(out_r, quality=94)
            ov = im.copy()
            d = ImageDraw.Draw(ov)
            poly_px = []
            for lx, ly in pts_local:
                lon, lat = local_xy_to_wgs84(lx, ly)
                pxm, pym = wgs84_to_merc(lon, lat)
                px = (pxm - (mx - hw)) / (2 * hw) * 1200.0
                py = (1.0 - (pym - (my - hw)) / (2 * hw)) * 1200.0
                poly_px.append((px, py))
            for i in range(len(poly_px)):
                d.line([poly_px[i], poly_px[(i + 1) % len(poly_px)]], fill=(255, 225, 40), width=3)
            for i, (px, py) in enumerate(poly_px):
                d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 45, 45), outline=(255, 255, 255))
                d.text((px + 6, py - 8), f"V{i:02d}", fill=(255, 255, 190))
            ov.save(f"{SRC_DIR}/{name}_overlay.jpg", quality=94)
            print(f"[ORTHO] Saved {name} raw + overlay!")
            return name
        except Exception as e:
            print(f"[ORTHO] {name} skip: {e}")
    return None


def scrape_official_photos():
    pages = [
        ("edusnap", "https://educationsnapshots.com/projects/purdue-university-agriculture-and-biological-engineering-building/"),
        ("pepper", "https://www.pepperconstruction.com/project/purdue-university-agriculture-and-biological-engineering-renovation-addition"),
        ("farmprog1", "https://www.farmprogress.com/farm-life/take-virtual-tour-through-purdue-s-new-ag-engineering-building"),
        ("msktd", "https://www.msktd.com/projects/purdue-university-agricultural-and-biological-engineering-building/"),
        ("purdue_abe", "https://engineering.purdue.edu/ABE/BldgHistory"),
    ]
    saved = []
    seen = set()
    for tag, url in pages:
        try:
            body = fetch_bytes(url, timeout=20).decode("utf-8", errors="ignore")
            urls = re.findall(r'https?://[^\s"\'<>]+\.(?:jpg|jpeg|png|webp)(?:\?[^\s"\'<>]*)?', body, re.I)
            # Also handle srcset / relative paths on edusnap/pepper
            cnt = 0
            for iu in urls:
                iu = html.unescape(iu).split("?")[0] if "educationsnapshots" in iu or "pepperconstruction" in iu else html.unescape(iu)
                if iu in seen:
                    continue
                low = iu.lower()
                if any(b in low for b in ("logo", "icon", "avatar", "thumb", "150x", "300x", "favicon", "spinner", "placeholder", "banner-ad")):
                    continue
                if tag == "edusnap" and "wp-content/uploads" not in low:
                    continue
                if tag == "pepper" and "files" not in low and "upload" not in low and "media" not in low:
                    continue
                seen.add(iu)
                try:
                    raw = fetch_bytes(iu, timeout=15)
                    if len(raw) < 28000:
                        continue
                    im = Image.open(BytesIO(raw)).convert("RGB")
                    if min(im.size) < 380:
                        continue
                    cnt += 1
                    fn = f"{tag}_{cnt:02d}.jpg"
                    im.save(f"{GALLERY_DIR}/{fn}", quality=92)
                    saved.append((fn, iu, im.size))
                    print(f"[PHOTO] {fn} {im.size} <- {iu[:90]}")
                    if cnt >= 14:
                        break
                except Exception:
                    pass
        except Exception as e:
            print(f"[PAGE] {tag} failed: {e}")

    # Build visual contact sheet of downloaded architectural photos!
    if saved:
        cols = 4
        tw, th = 420, 280
        rows = (len(saved) + cols - 1) // cols
        sh = Image.new("RGB", (cols * tw, rows * th), (18, 20, 24))
        d = ImageDraw.Draw(sh)
        for i, (fn, _, _) in enumerate(saved):
            im = Image.open(f"{GALLERY_DIR}/{fn}").convert("RGB")
            im.thumbnail((tw, th), Image.Resampling.LANCZOS)
            r, c = divmod(i, cols)
            ox = c * tw + (tw - im.width) // 2
            oy = r * th + (th - im.height) // 2
            sh.paste(im, (ox, oy))
            d.rectangle([c * tw, r * th, c * tw + 150, r * th + 22], fill=(0, 0, 0))
            d.text((c * tw + 6, r * th + 4), fn, fill=(255, 255, 255))
        sh.save(f"{SRC_DIR}/official_gallery_sheet.jpg", quality=88)
    return saved


def build_index():
    idx = {}
    for root, _, files in os.walk(SRC_DIR):
        for fn in sorted(files):
            if fn == "source_index.json":
                continue
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, SRC_DIR).replace("\\", "/")
            idx[rel] = {"bytes": os.path.getsize(p), "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest()}
    json.dump(idx, open(f"{SRC_DIR}/source_index.json", "w"), indent=2)
    print(f"[INDEX] Indexed {len(idx)} primary sources in source_index.json")


if __name__ == "__main__":
    fp = json.load(open(f"{SRC_DIR}/baseline_footprint_local.json"))
    pts = fp["pts_local_xy"]
    print(f"[ABE] Center WGS84 = ({CLAT:.7f}, {CLON:.7f}) | Footprint verts = {len(pts)}")
    fetch_esri_mosaic(19, 2, f"{SRC_DIR}/esri_z19_abe_context.jpg")
    fetch_esri_mosaic(20, 2, f"{SRC_DIR}/esri_z20_abe_raw.jpg", f"{SRC_DIR}/esri_z20_abe_overlay.jpg", pts)
    fetch_indiana_ortho(pts)
    scrape_official_photos()
    build_index()
