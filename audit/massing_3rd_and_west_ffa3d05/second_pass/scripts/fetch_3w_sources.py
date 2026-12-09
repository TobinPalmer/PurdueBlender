#!/usr/bin/env python3
"""Fetch and archive primary architectural, aerial, GIS, and GSV sources for 3rd & West (R201)."""
import hashlib
import json
import math
import os
import re
import shutil
import urllib.parse
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
SRC_DIR = ROOT / "audit/massing_3rd_and_west_ffa3d05/second_pass/sources"
SRC_DIR.mkdir(parents=True, exist_ok=True)
LEGACY_SRC = ROOT / "audit/massing_3rd_and_west_ffa3d05/sources"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0.0.0 Safari/537.36"

DPD_URLS = {
    "dpd_drone_01_0034.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/07/DJI_20250623184835_0034_D-06-25-2025-scaled.jpg",
    "dpd_drone_02_0038.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/07/DJI_20250623185045_0038_D-06-25-2025-1-scaled.jpg",
    "dpd_drone_03_0048.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/07/DJI_20250623185246_0048_D-06-25-2025-1-scaled.jpg",
    "dpd_drone_04_0055.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/07/DJI_20250623185355_0055_D-06-25-2025-scaled.jpg",
    "dpd_drone_05_0061.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/07/DJI_20250623185657_0061_D-06-25-2025-1-scaled.jpg",
    "dpd_ext_east_elev.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/07/Ext-East-Elev-03-26-2025.jpg",
    "dpd_ext_north_elev.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/07/North-Elevation-01-22-2025-scaled.jpg",
    "dpd_ext_hero2.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/08/3rdWestHero2.jpg",
    "dpd_ext_signage_courtyard.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/08/ExteriorSignageCourtyard.jpg",
    "dpd_ext_exterior.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/08/Exterior.jpg",
    "dpd_ext_courtyard.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/08/Courtyard.jpg",
    "dpd_ext_landscape.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/08/LandscapeFeature.jpg",
    "dpd_int_lobby1.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/08/Lobby.jpg",
    "dpd_int_lobby2.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/08/Lobby2-scaled.jpg",
    "dpd_int_mosaic_floor.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/07/3rdAndWestMosaicFloor.jpeg",
    "dpd_int_common_area.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/08/CommonArea.jpg",
    "dpd_int_common_area2.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/07/3rdAndWestCommonArea2.jpeg",
    "dpd_int_booths.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/08/Booths-scaled.jpg",
    "dpd_int_study.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/08/InteriorStudy-scaled.jpg",
    "dpd_int_meeting.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/08/Meeting-scaled.jpg",
    "dpd_int_mail.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/08/Mail-scaled.jpg",
    "dpd_int_unit_beds.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/08/UnitBeds-scaled.jpg",
    "dpd_int_unit_kitchen.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/08/UnitKitchen-scaled.jpg",
    "dpd_int_amenity_bar.jpg": "https://discoveryparkdistrict.com/wp-content/uploads/2025/07/zAmen1-06-25-2025.jpg",
}


def fetch_bytes(url: str, timeout: int = 25) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def download_dpd_photos():
    print("=== [1/5] Downloading Discovery Park District official exterior, drone & interior photos ===")
    if (LEGACY_SRC / "purdue_3rd_west_exterior.png").exists():
        shutil.copy2(LEGACY_SRC / "purdue_3rd_west_exterior.png", SRC_DIR / "purdue_3rd_west_exterior.png")
    if (LEGACY_SRC / "osm_way_1324500897_snapshot.json").exists():
        shutil.copy2(LEGACY_SRC / "osm_way_1324500897_snapshot.json", SRC_DIR / "osm_way_1324500897_snapshot.json")
    for fn, url in DPD_URLS.items():
        out = SRC_DIR / fn
        if out.exists() and out.stat().st_size > 10000:
            continue
        try:
            data = fetch_bytes(url)
            out.write_bytes(data)
            # Downscale huge >1600px images cleanly to keep repo lean while preserving 100% crisp architectural detail
            with Image.open(out) as im:
                im = im.convert("RGB")
                if max(im.size) > 1600:
                    im.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
                    im.save(out, "JPEG", quality=88, optimize=True)
            print(f"  OK {fn}: {out.stat().st_size:,} B")
        except Exception as e:
            print(f"  FAIL {fn}: {e}")


def fetch_esri_and_overlay():
    print("=== [2/5] Downloading Esri z19 aerial & drawing labeled 14-vertex OSM overlay ===")
    osm = json.loads((SRC_DIR / "osm_way_1324500897_snapshot.json").read_text())
    nmap = {n["id"]: (n["lat"], n["lon"]) for n in osm["nodes"]}
    ring_ll = [nmap[nid] for nid in osm["way"]["nodes"][:-1]]
    clat = sum(p[0] for p in ring_ll) / len(ring_ll)
    clon = sum(p[1] for p in ring_ll) / len(ring_ll)

    # Campus world coordinate calibration from manifest.json origin
    manifest = json.loads((ROOT / "modular/manifest.json").read_text())
    orig = manifest["origin"]
    lat0, lon0 = orig["lat"], orig["lon"]
    m_lat = 111132.92 - 559.82 * math.cos(2 * math.radians(lat0)) + 1.175 * math.cos(4 * math.radians(lat0))
    m_lon = 111412.84 * math.cos(math.radians(lat0)) - 93.5 * math.cos(3 * math.radians(lat0))
    verts_xy = []
    for idx, (lat, lon) in enumerate(ring_ll):
        x = (lon - lon0) * m_lon
        y = (lat - lat0) * m_lat
        verts_xy.append({"idx": idx, "lat": lat, "lon": lon, "x": round(x, 4), "y": round(y, 4)})
    edges = []
    for i in range(len(verts_xy)):
        a, b = verts_xy[i], verts_xy[(i + 1) % len(verts_xy)]
        dx, dy = b["x"] - a["x"], b["y"] - a["y"]
        L = math.hypot(dx, dy)
        ang = math.degrees(math.atan2(dy, dx))
        edges.append({"edge": f"V{i}-V{(i+1)%len(verts_xy)}", "len_m": round(L, 3), "angle_deg": round(ang, 2)})
    geom_info = {
        "origin_lat": lat0, "origin_lon": lon0,
        "center_lat": clat, "center_lon": clon,
        "vertices_world": verts_xy, "edges": edges,
    }
    (SRC_DIR / "osm_way_1324500897_geometry.json").write_text(json.dumps(geom_info, indent=2))
    print(f"  Calibrated {len(verts_xy)} vertices; X=[{min(v['x'] for v in verts_xy):.2f}, {max(v['x'] for v in verts_xy):.2f}] Y=[{min(v['y'] for v in verts_xy):.2f}, {max(v['y'] for v in verts_xy):.2f}]")

    # Esri World Imagery z19 tiles (3x3 around building center)
    z = 19
    def ll_to_tile(lat, lon, zoom):
        n = 2 ** zoom
        tx = (lon + 180.0) / 360.0 * n
        lr = math.radians(lat)
        ty = (1.0 - math.asinh(math.tan(lr)) / math.pi) / 2.0 * n
        return tx, ty

    cx, cy = ll_to_tile(clat, clon, z)
    tx0, ty0 = int(cx) - 1, int(cy) - 1
    mosaic = Image.new("RGB", (768, 768))
    for dx in range(3):
        for dy in range(3):
            u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty0+dy}/{tx0+dx}"
            try:
                raw = fetch_bytes(u)
                tmp = SRC_DIR / "_tile.jpg"
                tmp.write_bytes(raw)
                with Image.open(tmp) as tim:
                    mosaic.paste(tim.convert("RGB"), (dx * 256, dy * 256))
                tmp.unlink(missing_ok=True)
            except Exception as e:
                print(f"  Tile fail {dx},{dy}: {e}")
    mosaic.save(SRC_DIR / "esri_z19_3rd_and_west.jpg", "JPEG", quality=92)

    # Overlay V0..V13 polygon
    ov = mosaic.copy()
    dr = ImageDraw.Draw(ov)
    pts = []
    for lat, lon in ring_ll:
        tx, ty = ll_to_tile(lat, lon, z)
        pts.append(((tx - tx0) * 256.0, (ty - ty0) * 256.0))
    dr.polygon(pts, outline=(255, 220, 40), width=3)
    for idx, (px, py) in enumerate(pts):
        dr.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(255, 60, 40), outline=(255, 255, 255))
        dr.text((px + 6, py - 6), f"V{idx}", fill=(255, 255, 100))
    ov.save(SRC_DIR / "esri_z19_3rd_and_west_osm_overlay.jpg", "JPEG", quality=92)
    print("  Saved esri_z19_3rd_and_west.jpg & overlay")


def query_purdue_gis():
    print("=== [3/5] Querying Purdue ArcGIS Campus_Buildings ===")
    params = urllib.parse.urlencode({
        "geometry": "-86.9310,40.4260,-86.9285,40.4278",
        "geometryType": "esriGeometryEnvelope",
        "inSR": "4326", "outSR": "4326",
        "spatialRel": "esriSpatialRelIntersects",
        "outFields": "*", "f": "json",
    })
    url = f"https://services1.arcgis.com/mLNdMKiKsj5Z5YMN/arcgis/rest/services/Purdue_Campus_Buildings/FeatureServer/0/query?{params}"
    try:
        raw = fetch_bytes(url, timeout=20)
        data = json.loads(raw)
        (SRC_DIR / "purdue_gis_query.json").write_text(json.dumps(data, indent=2))
        feats = data.get("features", [])
        print(f"  Purdue GIS features found: {len(feats)}")
        for f in feats:
            a = f.get("attributes", {})
            print("   ", a.get("OBJECTID"), a.get("BldgName") or a.get("NAME") or a.get("Building_Name"))
    except Exception as e:
        print(f"  Purdue GIS query skipped/failed: {e}")


def fetch_gsv():
    print("=== [4/5] Discovering & downloading multi-angle Google Street View captures ===")
    # Probe 6 road points around 3rd St (North) & McCormick Rd (East) & South/West
    probes = [
        ("sv_01_ne_corner_3rd_mccormick", 40.42738, -86.92885, 230, 8),
        ("sv_02_north_3rd_st_mid",        40.42742, -86.92965, 190, 6),
        ("sv_03_nw_3rd_st",               40.42742, -86.93065, 145, 6),
        ("sv_04_east_mccormick_mid",      40.42685, -86.92885, 265, 8),
        ("sv_05_se_mccormick",            40.42628, -86.92888, 305, 8),
        ("sv_06_south_access",            40.42615, -86.92980, 5,   8),
    ]
    found = []
    for name, lat, lon, yaw, pitch in probes:
        pb = f"!1m5!1sapiv3!5sUS!11m2!1m1!1b0!2m4!1m2!3d{lat}!4d{lon}!2d60!3m10!2m2!1sen!2sUS!9m1!1e2!11m4!1m3!1e2!2b1!3e2!4m10!1e1!1e2!1e3!1e4!1e8!1e6!5m1!1e2!6m1!1e2"
        url = "https://maps.googleapis.com/maps/api/js/GeoPhotoService.SingleImageSearch?pb=" + urllib.parse.quote(pb, safe="!*") + "&callback=_xdc_"
        try:
            txt = fetch_bytes(url, timeout=15).decode("utf-8", errors="ignore")
            m = re.search(r'"([A-Za-z0-9_-]{22})"', txt)
            if not m:
                print(f"  No pano for {name}")
                continue
            pid = m.group(1)
            # Extract pano date if present
            dm = re.search(r'\[(20\d\d),(\d{1,2})\]', txt)
            pdate = f"{dm.group(1)}-{int(dm.group(2)):02d}" if dm else "unknown"
            thumb = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1024&h=640&pitch={-pitch}&panoid={pid}&yaw={yaw}&thumbfov=82"
            img = fetch_bytes(thumb, timeout=20)
            out = SRC_DIR / f"{name}.jpg"
            out.write_bytes(img)
            found.append({"name": name, "panoid": pid, "date": pdate, "lat": lat, "lon": lon, "yaw": yaw, "bytes": len(img)})
            print(f"  OK {name}.jpg (pano={pid}, date={pdate}, {len(img):,} B)")
        except Exception as e:
            print(f"  FAIL {name}: {e}")
    (SRC_DIR / "gsv_panos_discovered.json").write_text(json.dumps(found, indent=2))


def write_index():
    print("=== [5/5] Writing SHA-256 source_index.json ===")
    idx = {}
    for p in sorted(SRC_DIR.iterdir()):
        if p.is_file() and p.name != "source_index.json":
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            idx[p.name] = {"bytes": p.stat().st_size, "sha256": h}
    (SRC_DIR / "source_index.json").write_text(json.dumps(idx, indent=2))
    print(f"  Indexed {len(idx)} primary sources in {SRC_DIR}")


if __name__ == "__main__":
    download_dpd_photos()
    fetch_esri_and_overlay()
    query_purdue_gis()
    fetch_gsv()
    write_index()
