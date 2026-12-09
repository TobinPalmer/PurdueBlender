import hashlib, json, math, os, re, shutil, urllib.parse, urllib.request
from PIL import Image, ImageDraw

ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
BID = "massing_provenance_apartments_005_960f6b0"
OLD_SRC = os.path.join(ROOT, "audit", BID, "sources")
OUT_DIR = os.path.join(ROOT, "audit", BID, "second_pass", "sources")
os.makedirs(OUT_DIR, exist_ok=True)
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"

def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def merc_to_ll(mx, my):
    lon = mx * 180.0 / 20037508.34
    lat = math.degrees(2.0 * math.atan(math.exp(my * math.pi / 20037508.34)) - math.pi * 0.5)
    return lat, lon

# 1. Load FID 506 exact coordinates & copy key archival first-pass evidence cleanly
fid = json.load(open(os.path.join(OLD_SRC, "official_purdue_fid506.json"), "r", encoding="utf-8"))
ring_m = fid["feature"]["geometry"]["rings"][0]
ring_ll = [merc_to_ll(x, y) for x, y in ring_m]
clat = sum(p[0] for p in ring_ll) / len(ring_ll)
clon = sum(p[1] for p in ring_ll) / len(ring_ll)
print(f"FID 506 center lat={clat:.6f}, lon={clon:.6f}, verts={len(ring_m)}")

for fn in [
    "official_purdue_fid506.json",
    "indiana_current_orthophoto_2025_raw.jpg",
    "county_plan_sheet_C1_4_apartment_cluster.png",
    "studio_m_photo_1.jpg",
    "studio_m_photo_2.jpg",
    "studio_m_photo_poi26.jpg",
]:
    src = os.path.join(OLD_SRC, fn)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(OUT_DIR, fn))
ov_old = os.path.join(ROOT, "audit", BID, "indiana_current_orthophoto_2025_fid506_overlay.jpg")
if os.path.exists(ov_old):
    shutil.copy2(ov_old, os.path.join(OUT_DIR, "indiana_2025_fid506_overlay.jpg"))

# 2. Fetch Esri z19 & z20 aerials around FID 506
def fetch_esri(zoom, fname, pad_tiles=1):
    n = 2 ** zoom
    lat_r = math.radians(clat)
    fx = (clon + 180.0) / 360.0 * n
    fy = (1.0 - math.log(math.tan(lat_r) + 1.0 / math.cos(lat_r)) / math.pi) / 2.0 * n
    tx0, ty0 = int(fx), int(fy)
    ts = 256
    W = (2 * pad_tiles + 1) * ts
    im = Image.new("RGB", (W, W))
    for dx in range(-pad_tiles, pad_tiles + 1):
        for dy in range(-pad_tiles, pad_tiles + 1):
            u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{ty0+dy}/{tx0+dx}"
            try:
                raw = fetch(u, timeout=15)
                import io
                t = Image.open(io.BytesIO(raw)).convert("RGB")
                im.paste(t, ((dx + pad_tiles) * ts, (dy + pad_tiles) * ts))
            except Exception as e:
                print("tile err", u, e)
    out_p = os.path.join(OUT_DIR, fname)
    im.save(out_p, quality=92)
    # Also draw red FID 506 overlay for z20
    if zoom == 20:
        ov = im.copy()
        dr = ImageDraw.Draw(ov)
        pts = []
        for la, lo in ring_ll:
            px = ((lo + 180.0) / 360.0 * n - (tx0 - pad_tiles)) * ts
            lr = math.radians(la)
            py = ((1.0 - math.log(math.tan(lr) + 1.0 / math.cos(lr)) / math.pi) / 2.0 * n - (ty0 - pad_tiles)) * ts
            pts.append((px, py))
        dr.polygon(pts, outline=(255, 40, 40), width=3)
        ov.save(os.path.join(OUT_DIR, "esri_z20_prov005_overlay.jpg"), quality=92)
    print("Saved", fname)

fetch_esri(19, "esri_z19_prov005_context.jpg", pad_tiles=1)
fetch_esri(20, "esri_z20_prov005_raw.jpg", pad_tiles=1)

# 3. Probe Google Street View panoids around Building F (South road, North lot, West & East streets)
probes = [
    ("south_center", clat - 0.00028, clon),
    ("south_west",   clat - 0.00028, clon - 0.00035),
    ("south_east",   clat - 0.00028, clon + 0.00035),
    ("south_far_w",  clat - 0.00032, clon - 0.00075),
    ("south_far_e",  clat - 0.00032, clon + 0.00075),
    ("north_center", clat + 0.00028, clon),
    ("north_west",   clat + 0.00028, clon - 0.00045),
    ("north_east",   clat + 0.00028, clon + 0.00045),
    ("state_st_sw",  clat - 0.00070, clon - 0.00080),
    ("state_st_se",  clat - 0.00070, clon + 0.00080),
]

panos = {}
for tag, la, lo in probes:
    u = f"https://maps.googleapis.com/maps/api/js/GeoPhotoService.SingleImageSearch?pb=!1m5!1sapiv3!5sUS!11m2!1m1!1b0!2m4!1m2!3d{la:.6f}!4d{lo:.6f}!2d85!3m10!2m2!1sen!2sUS!9m1!1e2!11m4!1m3!1e2!2b1!3e2!4m10!1e1!1e2!1e3!1e4!1e8!1e6!5m1!1e2!6m1!1e2&callback=cb"
    try:
        txt = fetch(u, timeout=15).decode("utf-8", errors="ignore")
        m_id = re.search(r'\["([A-Za-z0-9_-]{22})"', txt)
        m_ll = re.search(r'\[null,null,(40\.\d+),(-86\.\d+)\]', txt)
        m_dt = re.search(r'\[(202[0-6]),(\d{1,2})\]', txt)
        if m_id and m_ll:
            pid = m_id.group(1)
            pla, plo = float(m_ll.group(1)), float(m_ll.group(2))
            dist = math.hypot((pla - clat) * 111320.0, (plo - clon) * 84800.0)
            if pid not in panos and dist < 160.0:
                dy = (clat - pla) * 111320.0
                dx = (clon - plo) * 84800.0
                hdg = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
                panos[pid] = {
                    "panoid": pid, "tag": tag, "lat": pla, "lon": plo,
                    "dist_m": round(dist, 1), "hdg_to_bldg": round(hdg, 1),
                    "date": f"{m_dt.group(1)}-{int(m_dt.group(2)):02d}" if m_dt else "unknown",
                }
    except Exception as e:
        print("gsv probe err", tag, e)

pano_list = sorted(panos.values(), key=lambda x: x["dist_m"])
with open(os.path.join(OUT_DIR, "gsv_panos_discovered.json"), "w") as f:
    json.dump(pano_list, f, indent=2)
print(f"Discovered {len(pano_list)} GSV panoids:", [(p["tag"], p["dist_m"], p["date"], p["hdg_to_bldg"]) for p in pano_list])

gsv_imgs = []
for idx, p in enumerate(pano_list[:8], 1):
    for suf, dh in [("a", 0), ("b", -22), ("c", 22)]:
        if suf != "a" and idx > 4:
            continue
        hdg = (p["hdg_to_bldg"] + dh) % 360.0
        u = f"https://streetviewpixels-pa.googleapis.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch=6&panoid={p['panoid']}&yaw={hdg:.1f}&fov=80"
        fn = f"gsv_{idx:02d}_{p['tag']}_{suf}.jpg"
        try:
            raw = fetch(u, timeout=15)
            if len(raw) > 8000:
                op = os.path.join(OUT_DIR, fn)
                open(op, "wb").write(raw)
                gsv_imgs.append(op)
        except Exception as e:
            print("gsv dl err", fn, e)

if gsv_imgs:
    cols = 3
    tw, th = 560, 374
    rows = (len(gsv_imgs) + cols - 1) // cols
    sh = Image.new("RGB", (cols * tw, rows * th), (20, 20, 24))
    dr = ImageDraw.Draw(sh)
    for i, p in enumerate(gsv_imgs):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(i, cols)
        sh.paste(im, (c * tw, r * th))
        lbl = os.path.basename(p)
        dr.rectangle([c * tw + 4, r * th + 4, c * tw + 4 + len(lbl) * 7 + 10, r * th + 24], fill=(10, 10, 14))
        dr.text((c * tw + 9, r * th + 8), lbl, fill=(255, 240, 140))
    sh.save(os.path.join(OUT_DIR, "gsv_contact_sheet.jpg"), quality=88)
    print(f"Saved gsv_contact_sheet.jpg ({len(gsv_imgs)} captures)")

# 4. Scrape official provenanceapartments.com/gallery exterior & interior photos!
gal_dir = os.path.join(OUT_DIR, "official_gallery")
os.makedirs(gal_dir, exist_ok=True)
gal_imgs = []
for page_url in ["https://www.provenanceapartments.com/gallery", "https://provenanceapartments.com/gallery", "https://www.provenanceapartments.com/"]:
    try:
        html = fetch(page_url, timeout=15).decode("utf-8", errors="ignore")
        urls = re.findall(r'https?://[^\s"\'<>]+\.(?:jpg|jpeg|webp|png)(?:\?[^\s"\'<>]*)?', html, re.I)
        seen = set()
        for u in urls:
            u_clean = u.replace("\\/", "/")
            if any(k in u_clean.lower() for k in ["icon", "logo", "favicon", "avatar", "spinner", "pixel", "badge"]):
                continue
            if u_clean in seen:
                continue
            seen.add(u_clean)
            if len(gal_imgs) >= 18:
                break
            try:
                raw = fetch(u_clean, timeout=12)
                if len(raw) > 25000:
                    import io
                    im = Image.open(io.BytesIO(raw)).convert("RGB")
                    if im.width >= 500 and im.height >= 320:
                        fn = f"prov_web_{len(gal_imgs)+1:02d}.jpg"
                        op = os.path.join(gal_dir, fn)
                        im.save(op, quality=90)
                        gal_imgs.append(op)
            except Exception:
                pass
        if gal_imgs:
            break
    except Exception as e:
        print("gallery err", page_url, e)

if gal_imgs:
    cols = 3
    tw, th = 520, 346
    rows = (len(gal_imgs) + cols - 1) // cols
    sh = Image.new("RGB", (cols * tw, rows * th), (20, 20, 24))
    dr = ImageDraw.Draw(sh)
    for i, p in enumerate(gal_imgs):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(i, cols)
        sh.paste(im, (c * tw, r * th))
        lbl = os.path.basename(p)
        dr.rectangle([c * tw + 4, r * th + 4, c * tw + 4 + len(lbl) * 7 + 10, r * th + 24], fill=(10, 10, 14))
        dr.text((c * tw + 9, r * th + 8), lbl, fill=(255, 240, 140))
    sh.save(os.path.join(OUT_DIR, "official_gallery_sheet.jpg"), quality=88)
    print(f"Saved official_gallery_sheet.jpg ({len(gal_imgs)} photos)")

# 5. Write SHA-256 source_index.json
idx_entries = []
for root_d, _, files in os.walk(OUT_DIR):
    for fn in sorted(files):
        if fn == "source_index.json":
            continue
        fp = os.path.join(root_d, fn)
        rel = os.path.relpath(fp, OUT_DIR).replace("\\", "/")
        sha = hashlib.sha256(open(fp, "rb").read()).hexdigest()
        idx_entries.append({"file": rel, "bytes": os.path.getsize(fp), "sha256": sha})
with open(os.path.join(OUT_DIR, "source_index.json"), "w") as f:
    json.dump({"asset_id": BID, "fid": 506, "building": "Building F / 143 (1509)", "sources": idx_entries}, f, indent=2)
print(f"Indexed {len(idx_entries)} SHA-256 primary sources in source_index.json")
