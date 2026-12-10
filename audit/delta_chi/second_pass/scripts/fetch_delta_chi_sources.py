"""Fetch & SHA-256 index second-pass sources for Rank 118 Delta Chi (501 N Russell St).

Sources: Indiana 2018 footprint (copied from first-pass audit), Esri World Imagery
z19/z20 aerials with footprint overlay, multi-angle Google Street View thumbnails
around the parcel, and the 2018 Indiana 5-ft NDHM (normalized digital height model)
tile sampled on a 1 m grid over the footprint.
"""
from __future__ import annotations

import hashlib
import io
import json
import math
import re
import shutil
import sys
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
BID = "delta_chi"
SRC_DIR = REPO / "audit" / BID / "second_pass" / "sources"
SRC_DIR.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
ORIG_LAT, ORIG_LON = 40.4274, -86.9137
LAT_M, LON_M = 111040.0, 84810.60416539927


def fetch(url, data=None, headers=None, timeout=30):
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def ll2xy(lon, lat):
    return (lon - ORIG_LON) * LON_M, (lat - ORIG_LAT) * LAT_M


def xy2ll(x, y):
    return ORIG_LON + x / LON_M, ORIG_LAT + y / LAT_M


def discover_gsv(lat, lon, radius=40):
    url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = [["apiv3"], [[None, None, lat, lon], radius],
               [None, ["en", "US"], None, None, None, None, None, None, [2], None, [[[2, True, 2]]]],
               [[1, 2, 3, 4, 8, 6]]]
    raw = fetch(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json+protobuf"}, timeout=15).decode("utf-8", "ignore")
    m_id = re.search(r'"([A-Za-z0-9_-]{22})"', raw)
    coords = re.findall(r'\[\s*null\s*,\s*null\s*,\s*(40\.\d+)\s*,\s*(-86\.\d+)\s*\]', raw)
    dates = re.findall(r'\[(20\d{2})\s*,\s*(\d{1,2})\]', raw)
    if m_id and coords:
        return {"panoid": m_id.group(1), "lat": float(coords[0][0]), "lon": float(coords[0][1]),
                "date": f"{dates[0][0]}-{int(dates[0][1]):02d}" if dates else "unknown"}
    return None


def stitch_esri(clat, clon, zoom, half, pts_ll, out_name, overlay=False, crop_half=None):
    n = 2 ** zoom
    lr = math.radians(clat)
    tx_f = (clon + 180.0) / 360.0 * n
    ty_f = (1.0 - math.log(math.tan(lr) + 1.0 / math.cos(lr)) / math.pi) / 2.0 * n
    tx0, ty0 = int(tx_f) - half, int(ty_f) - half
    g = 2 * half + 1
    canvas = Image.new("RGB", (g * 256, g * 256))
    for dy in range(g):
        for dx in range(g):
            u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{ty0 + dy}/{tx0 + dx}"
            canvas.paste(Image.open(io.BytesIO(fetch(u, timeout=20))).convert("RGB"), (dx * 256, dy * 256))
    if overlay:
        d = ImageDraw.Draw(canvas)
        pp = []
        for lon, lat in pts_ll:
            r = math.radians(lat)
            pp.append((((lon + 180.0) / 360.0 * n - tx0) * 256.0,
                       ((1.0 - math.log(math.tan(r) + 1.0 / math.cos(r)) / math.pi) / 2.0 * n - ty0) * 256.0))
        d.polygon(pp, outline=(255, 225, 30), width=2)
        for i, (px, py) in enumerate(pp):
            d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(255, 50, 30))
            d.text((px + 5, py - 5), f"V{i}", fill=(255, 255, 0))
    cx, cy = (tx_f - tx0) * 256.0, (ty_f - ty0) * 256.0
    ch = crop_half or (260 if zoom == 19 else 420)
    canvas.crop((max(0, int(cx - ch)), max(0, int(cy - ch)), min(canvas.width, int(cx + ch)), min(canvas.height, int(cy + ch)))).save(SRC_DIR / out_name, quality=94)
    print("SAVED", out_name)


def ll_to_spw_ft(lat, lon):
    a = 6378137.0; f = 1.0 / 298.257222101; e2 = 2 * f - f * f; ep2 = e2 / (1 - e2)
    lon0 = math.radians(-87.0 - 5.0 / 60.0); lat0 = math.radians(37.5); k0 = 1.0 - 1.0 / 30000.0

    def M(p):
        return a * ((1 - e2 / 4 - 3 * e2**2 / 64 - 5 * e2**3 / 256) * p - (3 * e2 / 8 + 3 * e2**2 / 32 + 45 * e2**3 / 1024) * math.sin(2 * p)
                    + (15 * e2**2 / 256 + 45 * e2**3 / 1024) * math.sin(4 * p) - (35 * e2**3 / 3072) * math.sin(6 * p))
    phi = math.radians(lat); lam = math.radians(lon)
    N = a / math.sqrt(1 - e2 * math.sin(phi) ** 2); T = math.tan(phi) ** 2; C = ep2 * math.cos(phi) ** 2; A = math.cos(phi) * (lam - lon0)
    xm = 900000.0 + k0 * N * (A + (1 - T + C) * A**3 / 6 + (5 - 18 * T + T**2 + 72 * C - 58 * ep2) * A**5 / 120)
    ym = 250000.0 + k0 * (M(phi) - M(lat0) + N * math.tan(phi) * (A**2 / 2 + (5 - T + 9 * C + 4 * C**2) * A**4 / 24))
    return xm * 3937.0 / 1200.0, ym * 3937.0 / 1200.0


def main(steps):
    fp_src = REPO / "audit" / BID / "indiana_building_footprint_objectid_409891.json"
    shutil.copy(fp_src, SRC_DIR / "indiana_footprint_oid409891.json")
    ring = json.loads(fp_src.read_text(encoding="utf-8-sig"))["features"][0]["geometry"]["rings"][0][:-1]
    xy = [ll2xy(lon, lat) for lon, lat in ring]
    # area centroid (= manifest/asset origin)
    a2 = sx = sy = 0.0
    for i, (x1, y1) in enumerate(xy):
        x2, y2 = xy[(i + 1) % len(xy)]; c = x1 * y2 - x2 * y1; a2 += c; sx += (x1 + x2) * c; sy += (y1 + y2) * c
    ox, oy = sx / (3 * a2), sy / (3 * a2)
    clon, clat = xy2ll(ox, oy)
    local = [(round(x - ox, 3), round(y - oy, 3)) for x, y in xy]
    print("origin", ox, oy, "local verts", local)
    (SRC_DIR / "footprint_local_frame.json").write_text(json.dumps({"origin_xy": [ox, oy], "origin_lonlat": [clon, clat], "local_vertices": local}, indent=2))

    if "aerial" in steps:
        stitch_esri(clat, clon, 19, 1, ring, "esri_z19_context.jpg")
        stitch_esri(clat, clon, 19, 1, ring, "esri_z19_overlay.jpg", overlay=True)
        stitch_esri(clat, clon, 20, 1, ring, "esri_z20_tight.jpg", crop_half=300)
        stitch_esri(clat, clon, 20, 1, ring, "esri_z20_overlay.jpg", overlay=True, crop_half=300)

    if "gsv" in steps:
        probes = [("russell_ne", 30, 25), ("russell_e", 28, 0), ("russell_se", 30, -22), ("se_corner", 20, -30),
                  ("south_mid", 0, -32), ("sw_corner", -25, -30), ("west_alley", -32, 0), ("north", 0, 35),
                  ("russell_far_n", 30, 45), ("russell_far_s", 30, -45)]
        panos = {}
        for lbl, px, py in probes:
            lo, la = xy2ll(ox + px, oy + py)
            try:
                inf = discover_gsv(la, lo, radius=30)
            except Exception as e:  # noqa
                print("probe err", lbl, e); continue
            if inf and inf["panoid"] not in panos:
                x2, y2 = ll2xy(inf["lon"], inf["lat"])
                dx, dy = ox - x2, oy - y2
                inf.update({"x_local": round(x2 - ox, 2), "y_local": round(y2 - oy, 2), "dist_m": round(math.hypot(dx, dy), 1),
                            "yaw": round((math.degrees(math.atan2(dx, dy)) + 360) % 360, 1), "label": lbl})
                panos[inf["panoid"]] = inf
        log = []
        for idx, (pid, inf) in enumerate(sorted(panos.items(), key=lambda kv: kv[1]["dist_m"])):
            fov = 60 if inf["dist_m"] < 30 else 48
            for tag, yaw_off in (("c", 0), ("l", -35), ("r", 35)):
                yaw = (inf["yaw"] + yaw_off) % 360
                url = (f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch=4"
                       f"&panoid={pid}&yaw={yaw}&thumbfov={fov}")
                try:
                    raw = fetch(url, timeout=20)
                except Exception as e:  # noqa
                    print("thumb err", e); continue
                if len(raw) > 5000:
                    fn = f"gsv_{idx + 1:02d}{tag}_{inf['label']}_{inf['date']}.jpg"
                    (SRC_DIR / fn).write_bytes(raw)
                    log.append(dict(inf, file=fn, view_yaw=yaw, fov=fov))
                    print("SAVED", fn, inf["date"], inf["dist_m"], yaw)
        (SRC_DIR / "gsv_log.json").write_text(json.dumps(log, indent=2))

    if "zoom" in steps:
        # Targeted views from known panoramas (pano local xy recorded by probe grid) toward named facade targets.
        targets = [
            ("z01_east_pavilion", "1TxzZk4iekxpJaN4f01oJA", (30.1, 10.0), (7.5, 10.5, 4.5), 34),
            ("z02_east_north_bays", "3cL9Sw1VBti99c-q69Jq6g", (29.9, 20.0), (7.0, 16.0, 4.0), 40),
            ("z03_east_dormers", "4tJspnsapm_rCPKrXMhUww", (30.2, 0.0), (3.0, 8.0, 9.0), 40),
            ("z04_south_wing_east_gable", "wUHcTRvNnZin-b-hZqgCrQ", (30.3, -10.0), (12.1, -9.0, 5.5), 50),
            ("z05_north_face_ne", "xxKe6p75IgZN-WiDWxGUeA", (29.6, 50.3), (0.0, 21.0, 5.0), 50),
            ("z06_north_face_nne", "nwr0bqRppKTX0541xCTq5Q", (29.6, 40.1), (0.0, 21.0, 5.0), 55),
            ("z07_west_2007_north_wing", "Ky1waPA_M5xG5e02rFHj5Q", (-28.9, 7.0), (-6.4, 7.0, 4.5), 70),
            ("z08_west_2007_mid", "t9N-r2ymH3Mk5F_F_mKNkQ", (-28.7, -3.5), (-9.0, -6.0, 4.5), 70),
            ("z09_west_gable_2007", "zl6NaRaBGmWEQ9XZktv7Vw", (-28.6, -13.2), (-13.2, -9.5, 5.0), 60),
            ("z10_sw_corner_2007", "04556yl0rfG2zrQna3a_og", (-28.6, -23.7), (-5.0, -15.5, 4.0), 70),
            ("z11_nw_2007", "ijWe4x_483ta9OE9zmqFRQ", (-29.2, 27.4), (-3.0, 18.0, 4.5), 70),
            ("z12_north_lot_2007", "kW5eIM5pAD7L7m5DD79g_Q", (-29.3, 59.0), (0.0, 21.0, 4.5), 50),
            ("z13_se_south_facade", "mYVV0WeIOegmKQaNO6CIXw", (30.3, -20.3), (0.0, -15.5, 4.0), 45),
            ("z14_s_far_south_facade", "f7rX5KT9rt49_v-zvFSSow", (30.3, -40.3), (-2.0, -15.5, 4.0), 40),
        ]
        zlog = []
        for name, pid, (px_, py_), (tx, ty, tz), fov in targets:
            dx, dy = tx - px_, ty - py_
            yaw = (math.degrees(math.atan2(dx, dy)) + 360) % 360
            pitch = math.degrees(math.atan2(tz - 2.5, math.hypot(dx, dy)))
            url = (f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1600&h=1000"
                   f"&pitch={pitch:.1f}&panoid={pid}&yaw={yaw:.1f}&thumbfov={fov}")
            try:
                raw = fetch(url, timeout=25)
            except Exception as e:  # noqa
                print("zoom err", name, e); continue
            if len(raw) > 5000:
                fn = f"gsv_{name}.jpg"; (SRC_DIR / fn).write_bytes(raw)
                zlog.append({"file": fn, "panoid": pid, "pano_local_xy": [px_, py_], "target_local": [tx, ty, tz], "yaw": round(yaw, 1), "pitch": round(pitch, 1), "fov": fov,
                             "dist_m": round(math.hypot(dx, dy), 1)})
                print("SAVED", fn, round(yaw, 1), round(pitch, 1))
        (SRC_DIR / "gsv_zoom_log.json").write_text(json.dumps(zlog, indent=2))

    if "lidar" in steps:
        e_ft, n_ft = ll_to_spw_ft(clat, clon)
        te = (int(e_ft) // 5000) * 5; tn = (int(n_ft) // 5000) * 5
        name = f"in2018_{te:04d}{tn:04d}_12_ndhm.tif"
        tif = SRC_DIR / name
        if not tif.exists():
            tif.write_bytes(fetch(f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{name}", timeout=60))
        arr = np.array(Image.open(tif), dtype=np.float32)
        H, W = arr.shape; e0 = te * 1000.0; n1 = tn * 1000.0 + 5000.0; px = 5000.0 / W
        rows = []
        for vy in range(22, -23, -1):
            row = []
            for ux in range(-18, 19):
                lo, la = xy2ll(ox + ux, oy + vy); ef, nf = ll_to_spw_ft(la, lo)
                c = int((ef - e0) / px); r = int((n1 - nf) / px)
                row.append(round(float(arr[r, c]) * 0.3048, 2) if 0 <= r < H and 0 <= c < W else None)
            rows.append({"y": vy, "z_m": row})
            print(f"y={vy:+3d} " + " ".join(f"{z:4.1f}" if z is not None else "  - " for z in row))
        (SRC_DIR / "lidar_ndhm_delta_chi.json").write_text(json.dumps({"tile": name, "units": "m (source ft*0.3048), height above ground",
                                                                        "grid_x_local": list(range(-18, 19)), "rows": rows}, indent=2))

    idx = [{"file": f.name, "bytes": f.stat().st_size, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}
           for f in sorted(SRC_DIR.iterdir()) if f.is_file() and f.name != "source_index.json"]
    (SRC_DIR / "source_index.json").write_text(json.dumps({"asset_id": BID, "sources": idx}, indent=2))
    print("indexed", len(idx))


if __name__ == "__main__":
    main(sys.argv[1:] or ["aerial", "gsv", "lidar"])
