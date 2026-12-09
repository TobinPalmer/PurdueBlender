"""Fetch & SHA-256 index primary visual, GIS, aerial, and 2018 3DEP LiDAR sources for R179 Kozuch FPC (FID 1202)."""
import hashlib
import json
import math
import os
import re
import shutil
import ssl
import urllib.parse
import urllib.request

ASSET_ID = "massing_purdue_football_performance_complex_f106c29"
OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/sources")
os.makedirs(OUT_DIR, exist_ok=True)

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
HDR = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def fetch_bytes(url, timeout=25):
    req = urllib.request.Request(url, headers=HDR)
    with urllib.request.urlopen(req, context=CTX, timeout=timeout) as r:
        return r.read(), r.headers.get("Content-Type", "")


def save_file(name, data, meta_list, url, note):
    p = os.path.join(OUT_DIR, name)
    with open(p, "wb") as f:
        f.write(data)
    sha = hashlib.sha256(data).hexdigest()
    meta_list.append({"file": name, "bytes": len(data), "sha256": sha, "url": url, "note": note})
    print(f"  SAVED {name} ({len(data):,} B) sha={sha[:12]}")


def main():
    meta = []
    # 1. Copy authoritative Purdue GIS FID 1202 GeoJSON + legacy verified exterior photos into our owned second_pass/sources/
    legacy_dir = os.path.abspath("audit/purdue_football_performance_complex/sources")
    for src_name, dst_name, url, note in [
        ("purdue_gis_fpc_fid1202_2026-10-26.geojson", "purdue_gis_fpc_fid1202.geojson",
         "https://mapsweb.lib.purdue.edu/arcgis/rest/services/Purdue/campus/MapServer/0/query?where=OBJECTID%3D1202&outFields=*&returnGeometry=true&outSR=4326&f=geojson",
         "Authoritative Purdue GIS Layer 0 FID 1202 (FPC, 22 vertices, 115,053 sq ft)"),
        ("frp_kfpc_entrance_photo.jpg", "frp_kfpc_entrance_photo.jpg",
         "https://frpinc.com/projects/purdue-university-football-performance-complex/",
         "FRP Inc. main entrance hero photo showing champagne gold wing canopy, 5 splayed stainless columns, Motion P & 1228"),
        ("purdue_athletics_kfpc_exterior.jpg", "purdue_athletics_kfpc_exterior.jpg",
         "https://purduesports.com/facilities/kozuch-football-performance-complex",
         "Purdue Athletics official exterior angle of cantilevered wing canopy, giant black Motion P & 1228 corner"),
    ]:
        sp = os.path.join(legacy_dir, src_name)
        if os.path.exists(sp):
            save_file(dst_name, open(sp, "rb").read(), meta, url, note)

    # 2. Fetch high-res Esri World Imagery aerials (tight z19 roof detail + z18 Ross-Ade/Mollenkopf/practice fields context)
    esri_urls = [
        ("esri_aerial_kfpc_z19_detail.jpg",
         "https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-86.9182,40.4357,-86.9154,40.4369&bboxSR=4326&imageSR=4326&size=1800,1100&format=jpg&f=image",
         "Esri World Imagery tight roof & footprint detail of Kozuch FPC"),
        ("esri_aerial_kfpc_z18_context.jpg",
         "https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-86.9195,40.4342,-86.9145,40.4380&bboxSR=4326&imageSR=4326&size=1600,1200&format=jpg&f=image",
         "Esri World Imagery wider athletics context (Ross-Ade, Mollenkopf, outdoor practice fields, John R Wooden Dr)"),
    ]
    for fn, url, note in esri_urls:
        try:
            d, _ = fetch_bytes(url)
            if len(d) > 8000:
                save_file(fn, d, meta, url, note)
        except Exception as e:
            print(f"  WARN {fn}: {e}")

    # 3. Fetch official Populous project photography (Christy Radecic + Welcome/Training interior & exterior shots!)
    pop_urls = [
        ("populous_01_ext_hero_radecic.jpg", "https://populous.com/uploads/2018/01/PUTF_0301_ChristyRadecic.jpg", "Populous official hero photograph (Christy Radecic)"),
        ("populous_02_radecic_0248.jpg", "https://populous.com/uploads/2018/01/PUTF_0248_ChristyRadecic-1200x900-c-center.jpg", "Populous official architectural photograph PUTF_0248 (Christy Radecic)"),
        ("populous_03_welcome_lobby.jpg", "https://populous.com/uploads/2018/01/Purdue_Football_Complex_Welcome-1200x900-c-center.jpg", "Populous official Blake Lobby welcome interior photo"),
        ("populous_04_training_1.jpg", "https://populous.com/uploads/2018/01/Purdue_Training_Populous_1-1200x900-c-center.jpeg", "Populous official weight room / training interior photo 1"),
        ("populous_05_training_2.jpg", "https://populous.com/uploads/2018/01/Purdue_Training_Populous-2-1200x900-c-center.jpeg", "Populous official training / locker interior photo 2"),
        ("populous_06_mobile_hero.jpg", "https://populous.com/uploads/2018/01/PurdueFootballComplex_Populous_mobile.jpg", "Populous official exterior/interior view"),
    ]
    for fn, url, note in pop_urls:
        try:
            d, ct = fetch_bytes(url)
            if len(d) > 8000 and ("image" in ct.lower() or d[:2] == b"\xff\xd8" or d[:4] == b"\x89PNG"):
                save_file(fn, d, meta, url, note)
            else:
                print(f"  SKIP {fn}: ct={ct} len={len(d)}")
        except Exception as e:
            print(f"  WARN {fn}: {e}")

    # 4. Scrape additional official partner pages for real exterior/interior photos (SAF, Firefly LED, Salas O'Brien, Purdue News, Weddle Bros)
    partner_pages = [
        ("saf", "https://www.saf.com/case-study/purdue-university-football-performance-complex/"),
        ("firefly", "https://fireflyled.com/case-study/purdue-university-football-performance-complex/"),
        ("salas", "https://salasobrien.com/project/purdue-university-kozuch-football-performance-complex/"),
        ("weddle", "https://www.weddlebros.com/projects/purdue-university-football-performance-complex"),
        ("purdue_news", "https://www.purdue.edu/newsroom/releases/2017/Q3/purdue-dedicates-kozuch-football-performance-complex.html"),
    ]
    seen_urls = set(u for _, u, _ in pop_urls)
    for tag, purl in partner_pages:
        try:
            raw, _ = fetch_bytes(purl, timeout=18)
            txt = raw.decode("utf-8", errors="ignore")
            imgs = sorted(set(re.findall(r'https?://[^\s"\'<>]+?\.(?:jpg|jpeg|png)(?:\?[^\s"\'<>]*)?', txt, re.I)))
            got = 0
            for iu in imgs:
                il = iu.lower()
                if iu in seen_urls or any(bad in il for bad in ("logo", "icon", "avatar", "sprite", "150x150", "300x", "favicon", "gravatar")):
                    continue
                if any(good in il for good in ("purdue", "football", "kozuch", "fpc", "column", "lobby", "weight", "locker", "upload", "media", "wp-content")):
                    try:
                        d, ct = fetch_bytes(iu, timeout=18)
                        if len(d) > 25000 and (d[:2] == b"\xff\xd8" or d[:4] == b"\x89PNG"):
                            ext = ".png" if d[:4] == b"\x89PNG" else ".jpg"
                            got += 1
                            save_file(f"partner_{tag}_{got:02d}{ext}", d, meta, iu, f"Partner page ({tag}) photo from {purl}")
                            seen_urls.add(iu)
                            if got >= 4:
                                break
                    except Exception:
                        pass
            print(f"  Partner {tag}: downloaded {got} photos")
        except Exception as e:
            print(f"  Partner {tag} skip: {e}")

    # 5. Query 2018 Indiana 3DEP LiDAR DSM & DEM (IndianaMap ImageServer!) across all 3 wings + ground!
    geo = json.load(open(os.path.join(OUT_DIR, "purdue_gis_fpc_fid1202.geojson")))
    ring = geo["features"][0]["geometry"]["coordinates"][0]
    ORIGIN_LAT, ORIGIN_LON = 40.4274, -86.9137
    # Helper to convert our local (x_gis, y_gis) relative to GIS centroid (-261.044676, 982.336821) back to lon/lat
    OX_GIS, OY_GIS = -261.0446763075753, 982.3368211826471
    def xy_to_lonlat(lx, ly):
        cx = OX_GIS + lx
        cy = OY_GIS + ly
        lat = ORIGIN_LAT + cy / 111040.0
        lon = ORIGIN_LON + cx / (111412.84 * math.cos(math.radians(ORIGIN_LAT)))
        return lon, lat

    # Sample key roof & ground points across West bar, Center link, East wing, SE Canopy, & surrounding grade!
    sample_pts = [
        ("west_bar_w", -70.0, 5.0),
        ("west_bar_mid", -52.0, 6.0),
        ("west_bar_e", -35.0, 7.0),
        ("center_link_w", -15.0, 12.0),
        ("center_link_mid", 0.0, 13.0),
        ("center_link_n_bump", 10.0, 22.0),
        ("center_link_e", 20.0, 10.0),
        ("east_wing_nw", 42.0, 14.0),
        ("east_wing_ne", 70.0, 14.0),
        ("east_wing_mid", 56.0, 0.0),
        ("east_wing_sw", 42.0, -16.0),
        ("east_wing_se", 70.0, -16.0),
        ("east_wing_se_canopy", 74.0, -25.0),
        ("east_wing_e_edge", 82.0, -10.0),
        ("mollenkopf_south", 0.0, -35.0),
        ("grade_north_field", -40.0, 35.0),
        ("grade_west_plaza", -92.0, 5.0),
        ("grade_se_parking", 56.0, -38.0),
        ("grade_east_street", 94.0, 0.0),
    ]
    lidar = {}
    dsm_url = "https://gisdata.in.gov/server/rest/services/Hosted/DSM_2018_3DEP_1m/ImageServer/identify"
    dem_url = "https://gisdata.in.gov/server/rest/services/Hosted/DEM_2018_3DEP_1m/ImageServer/identify"
    for label, lx, ly in sample_pts:
        lon, lat = xy_to_lonlat(lx, ly)
        geom = json.dumps({"x": lon, "y": lat, "spatialReference": {"wkid": 4326}})
        rec = {"gis_local_xy": [lx, ly], "lon": round(lon, 7), "lat": round(lat, 7)}
        for k, base in [("dsm", dsm_url), ("dem", dem_url)]:
            q = urllib.parse.urlencode({"geometry": geom, "geometryType": "esriGeometryPoint", "returnGeometry": "false", "returnCatalogItems": "false", "f": "json"})
            try:
                d, _ = fetch_bytes(f"{base}?{q}", timeout=15)
                j = json.loads(d.decode("utf-8", errors="ignore"))
                val = j.get("value")
                rec[k + "_raw"] = val
                if val not in (None, "NoData"):
                    rec[k + "_ft_or_m"] = float(val)
            except Exception as e:
                rec[k + "_err"] = str(e)[:80]
        if "dsm_ft_or_m" in rec and "dem_ft_or_m" in rec:
            diff = rec["dsm_ft_or_m"] - rec["dem_ft_or_m"]
            # IndianaMap 3DEP 1m services are in US survey feet (~600-700 ft at Purdue!) or meters (~185-215 m)
            is_ft = rec["dem_ft_or_m"] > 400.0
            rec["agl_m"] = round(diff * (0.3048 if is_ft else 1.0), 2)
            rec["dsm_m"] = round(rec["dsm_ft_or_m"] * (0.3048 if is_ft else 1.0), 2)
            rec["dem_m"] = round(rec["dem_ft_or_m"] * (0.3048 if is_ft else 1.0), 2)
        lidar[label] = rec
        print(f"  LIDAR {label:22s}: dsm={rec.get('dsm_m')}m dem={rec.get('dem_m')}m agl={rec.get('agl_m')}m (raw={rec.get('dsm_raw')}/{rec.get('dem_raw')})")

    save_file("lidar_2018_3dep_samples.json", json.dumps(lidar, indent=2).encode("utf-8"), meta, dsm_url,
              "2018 Indiana 3DEP 1m LiDAR DSM & DEM roof/grade elevation samples across all wings of Kozuch FPC")
    with open(os.path.join(OUT_DIR, "source_index.json"), "w") as f:
        json.dump({"asset_id": ASSET_ID, "source_count": len(meta), "sources": meta}, f, indent=2)
    print(f"DONE: {len(meta)} sources indexed in {OUT_DIR}/source_index.json")


if __name__ == "__main__":
    main()
