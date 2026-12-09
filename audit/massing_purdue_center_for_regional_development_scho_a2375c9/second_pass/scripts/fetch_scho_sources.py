"""Fetch & SHA-256 index GSV, 2018 5-ft Indiana LiDAR NDHM & rotated (u,v) GIS geometry for Schowe House (R219)."""
import hashlib
import json
import math
import os
import re
import urllib.request
import numpy as np
from PIL import Image

REPO = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
BID = "massing_purdue_center_for_regional_development_scho_a2375c9"
SRC_DIR = os.path.join(REPO, "audit", BID, "second_pass", "sources")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

ORIG_LAT = 40.4274
ORIG_LON = -86.9137
LAT_M = 111040.0
LON_M = 111412.84 * math.cos(math.radians(ORIG_LAT))
ORIGIN_X = -393.0964813232422
ORIGIN_Y = 1320.2908325195312


def fetch(url, data=None, headers=None, timeout=30):
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def lonlat_to_campus(lon, lat):
    return (lon - ORIG_LON) * LON_M, (lat - ORIG_LAT) * LAT_M


def campus_to_lonlat(x, y):
    return ORIG_LON + x / LON_M, ORIG_LAT + y / LAT_M


def discover_gsv(lat, lon, radius=55):
    url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = [
        ["apiv3"], [[None, None, lat, lon], radius],
        [None, ["en", "US"], None, None, None, None, None, None, [2], None, [[[2, True, 2]]]],
        [[1, 2, 3, 4, 8, 6]],
    ]
    raw = fetch(url, data=json.dumps(payload).encode(),
                headers={"Content-Type": "application/json+protobuf"}, timeout=15).decode("utf-8", errors="ignore")
    m_id = re.search(r'"([A-Za-z0-9_-]{22})"', raw)
    coords = re.findall(r'\[\s*null\s*,\s*null\s*,\s*(40\.\d+)\s*,\s*(-86\.\d+)\s*\]', raw)
    dates = re.findall(r'\[(20\d{2})\s*,\s*(\d{1,2})\]', raw)
    if m_id and coords:
        return {
            "panoid": m_id.group(1),
            "lat": float(coords[0][0]), "lon": float(coords[0][1]),
            "date": f"{dates[0][0]}-{int(dates[0][1]):02d}" if dates else "unknown",
        }
    return None


def main():
    geom = json.load(open(os.path.join(SRC_DIR, "fid295_geometry_summary.json")))
    clon, clat = geom["center_lonlat"]
    cx, cy = ORIGIN_X, ORIGIN_Y
    verts_l = geom["vertices_local"]

    # 1. Project all 40 local vertices into exact rotated (u, v) frame (THETA = 20.04 deg CCW!)
    th = math.radians(20.04)
    ct, st = math.cos(th), math.sin(th)
    uv_pts = []
    for v in verts_l:
        u = v["lx"] * ct + v["ly"] * st
        w = -v["lx"] * st + v["ly"] * ct
        uv_pts.append({"id": v["id"], "u": round(u, 3), "v": round(w, 3)})
    print("ROTATED (u, v) BOUNDS:",
          f"u=[{min(p['u'] for p in uv_pts):.3f}, {max(p['u'] for p in uv_pts):.3f}]",
          f"v=[{min(p['v'] for p in uv_pts):.3f}, {max(p['v'] for p in uv_pts):.3f}]")
    geom["theta_deg"] = 20.04
    geom["vertices_uv"] = uv_pts
    with open(os.path.join(SRC_DIR, "fid295_geometry_summary.json"), "w") as f:
        json.dump(geom, f, indent=2)

    # 2. Multi-angle Google Street View along Northwestern Ave (East/NE!) & Cherry Lane (South/SW!)
    probes = [
        ("east_northwestern_drive", cx + 42, cy + 28),
        ("east_northwestern_mid", cx + 52, cy + 5),
        ("se_northwestern_corner", cx + 62, cy - 28),
        ("south_cherry_east", cx + 30, cy - 55),
        ("south_cherry_mid", cx, cy - 58),
        ("sw_cherry_west", cx - 35, cy - 58),
        ("ne_northwestern_north", cx + 32, cy + 55),
    ]
    panos = {}
    for lbl, px, py in probes:
        lo, la = campus_to_lonlat(px, py)
        try:
            inf = discover_gsv(la, lo, radius=45)
            if inf and inf["panoid"] not in panos:
                px2, py2 = lonlat_to_campus(inf["lon"], inf["lat"])
                dx, dy = cx - px2, cy - py2
                dist = math.hypot(dx, dy)
                yaw = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
                inf.update({"x": round(px2, 2), "y": round(py2, 2), "dist_m": round(dist, 1), "yaw": round(yaw, 1), "label": lbl})
                panos[inf["panoid"]] = inf
        except Exception as e:
            print("GSV probe err", lbl, e)
    print(f"Discovered {len(panos)} GSV panos:")
    for idx, (pid, inf) in enumerate(sorted(panos.items(), key=lambda kv: kv[1]["dist_m"])[:7]):
        print(" ", inf["label"], pid, inf["date"], f"dist={inf['dist_m']}m yaw={inf['yaw']}°")
        fov = 48 if inf["dist_m"] > 48 else 58
        url = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch=-2&panoid={pid}&yaw={inf['yaw']}&thumbfov={fov}"
        fn = f"gsv_{idx+1:02d}_{inf['label']}_{inf['date']}.jpg"
        try:
            raw = fetch(url, timeout=20)
            if len(raw) > 5000:
                open(os.path.join(SRC_DIR, fn), "wb").write(raw)
                print("  SAVED", fn, len(raw))
        except Exception as e:
            print("  FAIL", fn, e)

    # 3. 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF exact roof heights!
    a = 6378137.0; f_ell = 1.0 / 298.257222101; e2 = 2 * f_ell - f_ell * f_ell; ep2 = e2 / (1 - e2)
    lon0 = math.radians(-87.0 - 5.0 / 60.0); lat0 = math.radians(37.5); k0 = 1.0 - 1.0 / 30000.0
    def m_arc(phi):
        return a * ((1 - e2 / 4 - 3 * e2**2 / 64 - 5 * e2**3 / 256) * phi
                    - (3 * e2 / 8 + 3 * e2**2 / 32 + 45 * e2**3 / 1024) * math.sin(2 * phi)
                    + (15 * e2**2 / 256 + 45 * e2**3 / 1024) * math.sin(4 * phi)
                    - (35 * e2**3 / 3072) * math.sin(6 * phi))
    def ll_to_spw_ft(lat, lon):
        phi = math.radians(lat); lam = math.radians(lon)
        N = a / math.sqrt(1 - e2 * math.sin(phi)**2)
        T = math.tan(phi)**2; C = ep2 * math.cos(phi)**2; A = math.cos(phi) * (lam - lon0)
        M = m_arc(phi); M0 = m_arc(lat0)
        xm = 900000.0 + k0 * N * (A + (1 - T + C) * A**3 / 6 + (5 - 18 * T + T**2 + 72 * C - 58 * ep2) * A**5 / 120)
        ym = 250000.0 + k0 * (M - M0 + N * math.tan(phi) * (A**2 / 2 + (5 - T + 9 * C + 4 * C**2) * A**4 / 24))
        return xm * 3937.0 / 1200.0, ym * 3937.0 / 1200.0

    e_ft, n_ft = ll_to_spw_ft(clat, clon)
    te = (int(e_ft) // 5000) * 5
    tn = (int(n_ft) // 5000) * 5
    tile_name = f"in2018_{te:04d}{tn:04d}_12_ndhm.tif"
    tile_url = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tile_name}"
    tif_path = os.path.join(SRC_DIR, tile_name)
    raw = fetch(tile_url, timeout=45)
    open(tif_path, "wb").write(raw)
    arr = np.array(Image.open(tif_path), dtype=np.float32)
    H, W = arr.shape
    e0 = te * 1000.0; n1 = tn * 1000.0 + 5000.0; px_ft = 5000.0 / W

    poly_uv = [(p["u"], p["v"]) for p in uv_pts]
    def pt_in(px, py, poly):
        inside = False; j = len(poly) - 1
        for i in range(len(poly)):
            xi, yi = poly[i]; xj, yj = poly[j]
            if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
                inside = not inside
            j = i
        return inside

    def sample_uv(u0, u1, v0, v1, name):
        vals = []
        for iu in range(25):
            for iv in range(25):
                u = u0 + (u1 - u0) * iu / 24.0
                v = v0 + (v1 - v0) * iv / 24.0
                if not pt_in(u, v, poly_uv):
                    continue
                lx = u * ct - v * st
                ly = u * st + v * ct
                lo, la = campus_to_lonlat(ORIGIN_X + lx, ORIGIN_Y + ly)
                ef, nf = ll_to_spw_ft(la, lo)
                col = int((ef - e0) / px_ft); row = int((n1 - nf) / px_ft)
                if 0 <= row < H and 0 <= col < W:
                    hf = float(arr[row, col])
                    if 0.5 < hf < 60.0:
                        vals.append(hf * 0.3048)
        vals.sort()
        if not vals:
            return {"zone": name, "n": 0}
        return {"zone": name, "n": len(vals), "p25_m": round(vals[len(vals)//4], 2),
                "median_m": round(vals[len(vals)//2], 2), "p75_m": round(vals[3*len(vals)//4], 2),
                "p90_m": round(vals[int(len(vals)*0.9)], 2), "max_m": round(vals[-1], 2)}

    zones = [
        sample_uv(-10.5, 13.0, -11.5, 9.0, "ALL_FOOTPRINT"),
        sample_uv(-10.5, 0.0, 0.0, 9.0, "WEST_WING_1990"),
        sample_uv(0.0, 12.0, 0.0, 8.5, "NORTH_EAST_MAIN_HOUSE"),
        sample_uv(-1.5, 13.0, -11.5, 0.0, "SOUTH_CROSS_WING"),
        sample_uv(5.0, 13.0, -6.0, 4.0, "EAST_BAY_NORTHWESTERN"),
    ]
    for zi in zones:
        print("LIDAR:", zi)
    with open(os.path.join(SRC_DIR, "lidar_ndhm_scho.json"), "w") as f:
        json.dump({"tile": tile_name, "url": tile_url, "zones": zones}, f, indent=2)
    os.remove(tif_path)

    # 4. Update SHA-256 index
    idx = {}
    for fn in sorted(os.listdir(SRC_DIR)):
        fp = os.path.join(SRC_DIR, fn)
        if os.path.isfile(fp) and fn != "source_index.json":
            idx[fn] = {"bytes": os.path.getsize(fp), "sha256": hashlib.sha256(open(fp, "rb").read()).hexdigest()}
    with open(os.path.join(SRC_DIR, "source_index.json"), "w") as f:
        json.dump(idx, f, indent=2)
    print(f"Indexed {len(idx)} primary sources!")


if __name__ == "__main__":
    main()
