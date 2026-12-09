"""Supplemental ground-truth fetcher for Rank 197 NISW:
- Queries IndianaMap / gisdata.in.gov 3DEP LiDAR DSM & DEM ImageServers for exact roof elevations
- Queries Google Street View via live MapsJsService SingleImageSearch RPC along Aviation Dr
- Removes stale invalid lidar_3dep_2018_ndhm.tif if present
"""

import io
import json
import math
import os
import re
import ssl
import urllib.parse
import urllib.request
from PIL import Image, ImageDraw

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.abspath(os.path.join(THIS_DIR, "..", "sources"))

ORIGIN_LAT, ORIGIN_LON = 40.4274, -86.9137
M_PER_LAT, M_PER_LON = 111040.0, 84810.60416539927
PLACE_X, PLACE_Y = -1325.0, -1229.5

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36"


def fetch(url, timeout=30, data=None, headers=None):
    hdrs = {"User-Agent": UA}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
        return r.read()


def local_to_ll(lx, ly):
    return (ORIGIN_LAT + (ly + PLACE_Y) / M_PER_LAT, ORIGIN_LON + (lx + PLACE_X) / M_PER_LON)


def ll_to_wm(lat, lon):
    x = lon * 20037508.34 / 180.0
    y = math.log(math.tan((90.0 + lat) * math.pi / 360.0)) / (math.pi / 180.0) * 20037508.34 / 180.0
    return x, y


def fetch_lidar():
    print("[1/2] Querying IndianaMap 3DEP 2018 LiDAR DSM/DEM...")
    bad_tif = os.path.join(OUT_DIR, "lidar_3dep_2018_ndhm.tif")
    if os.path.exists(bad_tif) and os.path.getsize(bad_tif) < 5000:
        os.remove(bad_tif)

    # Probe exact IndianaMap ImageServer roots
    roots = [
        "https://gisdata.in.gov/server/rest/services/IndianaMap/Elevation_DSM_2018/ImageServer",
        "https://gisdata.in.gov/server/rest/services/IndianaMap/Elevation_DEM_2018/ImageServer",
    ]
    dsm_url, dem_url = None, None
    try:
        top = json.loads(fetch("https://gisdata.in.gov/server/rest/services?f=pjson", timeout=20).decode())
        folders = top.get("folders", [])
        print("  gisdata.in.gov folders:", folders)
        all_svcs = list(top.get("services", []))
        for fl in folders:
            if any(k in fl.lower() for k in ("elev", "lidar", "indiana", "imagery")):
                sub = json.loads(fetch(f"https://gisdata.in.gov/server/rest/services/{fl}?f=pjson", timeout=20).decode())
                all_svcs.extend(sub.get("services", []))
        img_svcs = [s["name"] for s in all_svcs if s.get("type") == "ImageServer"]
        print("  ImageServers:", img_svcs[:25])
        dsm_s = next((s for s in img_svcs if "DSM" in s.upper() and ("2018" in s or "3DEP" in s.upper() or "STATE" in s.upper())), None)
        dem_s = next((s for s in img_svcs if "DEM" in s.upper() and ("2018" in s or "3DEP" in s.upper() or "STATE" in s.upper())), None)
        if dsm_s:
            dsm_url = f"https://gisdata.in.gov/server/rest/services/{dsm_s}/ImageServer"
        if dem_s:
            dem_url = f"https://gisdata.in.gov/server/rest/services/{dem_s}/ImageServer"
    except Exception as e:
        print("  Discovery err:", e)

    # Fallback: OpenTopography / Indiana Geospatial Data Portal standard 2018 3DEP DSM/DEM
    if not (dsm_url and dem_url):
        try:
            top2 = json.loads(fetch("https://imagery.geology.iu.edu/arcgis/rest/services/Indiana?f=pjson", timeout=20).decode())
            svcs2 = [s["name"] for s in top2.get("services", []) if s.get("type") == "ImageServer"]
            print("  IU ImageServers:", svcs2[:20])
        except Exception:
            pass
    if not (dsm_url and dem_url):
        print("  Could not auto-match DSM/DEM ImageServer")
        return

    print(f"  Using DSM={dsm_url} | DEM={dem_url}")
    la_s, lo_w = local_to_ll(-55, -45)
    la_n, lo_e = local_to_ll(35, 55)
    x0, y0 = ll_to_wm(la_s, lo_w)
    x1, y1 = ll_to_wm(la_n, lo_e)
    w, h = 180, 200

    def get_grid(base_url):
        p = urllib.parse.urlencode({
            "bbox": f"{x0:.2f},{y0:.2f},{x1:.2f},{y1:.2f}",
            "bboxSR": "3857", "imageSR": "3857", "size": f"{w},{h}",
            "format": "tiff", "pixelType": "F32", "f": "image",
        })
        raw = fetch(f"{base_url}/exportImage?{p}", timeout=45)
        return Image.open(io.BytesIO(raw)), raw

    im_dsm, raw_dsm = get_grid(dsm_url)
    im_dem, raw_dem = get_grid(dem_url)
    open(os.path.join(OUT_DIR, "lidar_3dep_dsm.tif"), "wb").write(raw_dsm)
    open(os.path.join(OUT_DIR, "lidar_3dep_dem.tif"), "wb").write(raw_dem)
    p1, p2 = im_dsm.load(), im_dem.load()
    sample_z = float(p2[w // 2, h // 2])
    scale = 0.3048 if sample_z > 350.0 else 1.0
    print(f"  DEM center={sample_z:.1f} -> scale={scale}")
    vals = [[max(0.0, (float(p1[i, j]) - float(p2[i, j])) * scale) for i in range(w)] for j in range(h)]

    zones = {
        "nw_brick_wing":        (-34, -18, 22, 41),
        "north_center_wing":    (-18,   4, 22, 41),
        "ne_hvac_service_wing": (  5,  19, 10, 42),
        "diag_atrium_west":     (-37, -24, 10, 19),
        "diag_atrium_center":   (-24,  -8,  8, 16),
        "diag_atrium_east":     ( -8,   4,  8, 13),
        "south_historic_core":  (-24,   6,-22,  5),
        "south_east_wing":      (  6,  16,-28,  5),
        "south_beacon_tower":   (-16,  -5,-29,-22),
        "west_apron_ground":    (-52, -42,-25,  0),
    }
    zstats = {}
    for zname, (ax0, ax1, ay0, ay1) in zones.items():
        arr = []
        for j in range(h):
            ly = 55.0 - (j + 0.5) / h * 100.0
            if not (ay0 <= ly <= ay1):
                continue
            for i in range(w):
                lx = -55.0 + (i + 0.5) / w * 90.0
                if ax0 <= lx <= ax1:
                    v = vals[j][i]
                    if math.isfinite(v) and 0.0 <= v < 60.0:
                        arr.append(v)
        arr.sort()
        if arr:
            zstats[zname] = {
                "n": len(arr),
                "p25_m": round(arr[len(arr) // 4], 2),
                "p50_m": round(arr[len(arr) // 2], 2),
                "p90_m": round(arr[int(len(arr) * 0.90)], 2),
                "max_m": round(arr[-1], 2),
            }
    print("  LiDAR Zone Heights (m):", json.dumps(zstats, indent=2))
    open(os.path.join(OUT_DIR, "lidar_heights.json"), "w").write(json.dumps(zstats, indent=2))

    fp = json.load(open(os.path.join(OUT_DIR, "nisw_footprint_local.json")))["pts_local"]
    vis = Image.new("RGB", (w, h))
    vpx = vis.load()
    for j in range(h):
        for i in range(w):
            v = vals[j][i]
            t = max(0.0, min(1.0, v / 12.0))
            vpx[i, j] = (int(min(255, max(0, (t - 0.25) * 360))),
                         int(min(255, max(0, (1.0 - abs(t - 0.5) * 2.0) * 255))),
                         int(min(255, max(0, (0.65 - t) * 380))))
    big = vis.resize((w * 4, h * 4), Image.NEAREST)
    dr = ImageDraw.Draw(big)
    def to_px(lx, ly):
        return ((lx + 55.0) / 90.0 * w * 4, (55.0 - ly) / 100.0 * h * 4)
    ppx = [to_px(x, y) for x, y in fp]
    for i in range(len(ppx)):
        dr.line([ppx[i], ppx[(i + 1) % len(ppx)]], fill=(255, 255, 255), width=2)
    for zname, (ax0, ax1, ay0, ay1) in zones.items():
        if zname in zstats:
            px0, py0 = to_px(0.5 * (ax0 + ax1), 0.5 * (ay0 + ay1))
            st = zstats[zname]
            dr.text((px0 - 24, py0 - 8), f"{st['p50_m']:.1f}m (max {st['max_m']:.1f})", fill=(255, 255, 100))
    big.save(os.path.join(OUT_DIR, "lidar_ndhm_overlay.jpg"), quality=92)


def fetch_gsv_rpc():
    print("[2/2] Fetching Google Street View panoramas via MapsJsService RPC...")
    rpc_url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsService/SingleImageSearch"
    probes = [
        ("sv_01_north_aviation_dr_c",  local_to_ll(-12.0, 56.0), local_to_ll(-12.0, 20.0)),
        ("sv_02_nw_dropoff_entry",     local_to_ll(-48.0, 40.0), local_to_ll(-24.0, 22.0)),
        ("sv_03_nw_aviation_dr",       local_to_ll(-38.0, 58.0), local_to_ll(-18.0, 20.0)),
        ("sv_04_ne_aviation_dr",       local_to_ll( 22.0, 56.0), local_to_ll( -4.0, 22.0)),
        ("sv_05_far_ne_aviation_dr",   local_to_ll( 55.0, 56.0), local_to_ll(  4.0, 18.0)),
        ("sv_06_west_parking_drive",   local_to_ll(-66.0, 52.0), local_to_ll(-26.0, 20.0)),
    ]
    meta = {}
    seen = set()
    for name, (plat, plon), (tlat, tlon) in probes:
        payload = json.dumps([
            ["apiv3"],
            [[None, None, plat, plon], 120],
            [[None, None, None, None, None, None, None, None, None, None, [None, None]],
             None, None, None, None, None, None, None, [1], None, [[[2, True, 2]]]],
            [[2, 6]]
        ]).encode("utf-8")
        try:
            txt = fetch(rpc_url, timeout=20, data=payload,
                        headers={"Content-Type": "application/json+protobuf"}).decode("utf-8", "ignore")
            m = re.search(r'"([A-Za-z0-9_-]{22})"', txt)
            if not m:
                print(f"  {name}: no pano (len={len(txt)})")
                continue
            pid = m.group(1)
            coords = re.findall(r'\[null,null,(40\.4[0-9]+),(-86\.9[0-9]+)\]', txt)
            p_lat, p_lon = (float(coords[0][0]), float(coords[0][1])) if coords else (plat, plon)
            dm = re.search(r'\[20(1[0-9]|2[0-6]),([0-9]{1,2})\]', txt)
            date_s = f"20{dm.group(1)}-{int(dm.group(2)):02d}" if dm else "unknown"
            if pid in seen:
                continue
            seen.add(pid)
            dx = (tlon - p_lon) * M_PER_LON
            dy = (tlat - p_lat) * M_PER_LAT
            yaw = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
            img_url = f"https://streetviewpixels-pa.googleapis.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1024&h=640&pitch=4&panoid={pid}&yaw={yaw:.1f}&fov=75"
            jpg = fetch(img_url, timeout=25)
            open(os.path.join(OUT_DIR, f"{name}.jpg"), "wb").write(jpg)
            meta[name] = {"pano": pid, "lat": p_lat, "lon": p_lon, "date": date_s, "yaw": round(yaw, 1), "bytes": len(jpg)}
            print(f"  {name}: pano={pid} date={date_s} yaw={yaw:.1f} ({len(jpg)} B)")
        except Exception as e:
            print(f"  {name} err:", e)
    open(os.path.join(OUT_DIR, "gsv_metadata.json"), "w").write(json.dumps(meta, indent=2))


if __name__ == "__main__":
    fetch_lidar()
    fetch_gsv_rpc()
