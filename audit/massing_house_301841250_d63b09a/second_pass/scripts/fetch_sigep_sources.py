"""Fetch & archive primary visual + 2018 3DEP LiDAR elevation sources for
Rank 112: Sigma Phi Epsilon (massing_house_301841250_d63b09a, 690 Waldron St., West Lafayette, IN)."""

import hashlib
import io
import json
import math
import os
import re
import urllib.request
import numpy as np
from PIL import Image, ImageDraw

OUT_DIR = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/massing_house_301841250_d63b09a/second_pass/sources"
os.makedirs(OUT_DIR, exist_ok=True)

OLAT = 40.4274
OLON = -86.9137
LAT_TO_M = 111040.0
LON_TO_M = 84810.60416539927

VERTS_XY = [
    (-315.4361, 416.6998), (-315.4022, 400.6323), (-312.1285, 400.6323),
    (-312.1115, 391.6381), (-314.5032, 391.6381), (-314.4862, 385.5420),
    (-313.4600, 385.5420), (-313.4430, 380.9671), (-316.2248, 380.9560),
    (-316.2079, 376.4811), (-322.4839, 376.4700), (-322.4923, 380.9671),
    (-326.5039, 380.9560), (-326.5293, 391.8046), (-330.5239, 391.7935),
    (-330.5493, 400.4435), (-327.5894, 400.4547), (-327.5979, 404.3077),
    (-327.6064, 408.2274), (-330.6172, 408.2163), (-330.6257, 416.6776),
]

CX = 0.5 * (min(x for x, _ in VERTS_XY) + max(x for x, _ in VERTS_XY))
CY = 0.5 * (min(y for _, y in VERTS_XY) + max(y for _, y in VERTS_XY))


def xy_to_latlon(x, y):
    return OLAT + y / LAT_TO_M, OLON + x / LON_TO_M


def latlon_to_xy(lat, lon):
    return (lon - OLON) * LON_TO_M, (lat - OLAT) * LAT_TO_M


def fetch(url, data=None, headers=None, timeout=20):
    hdrs = {"User-Agent": "Mozilla/5.0 PurdueMapResearch/2.0"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


# 1. 2018 Indiana 5-ft 3DEP LiDAR NDHM height sampling (pure Python + PIL + numpy!)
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


def run_lidar():
    clat, clon = xy_to_latlon(CX, CY)
    e_ft, n_ft = ll_to_spw_ft(clat, clon)
    te = (int(e_ft) // 5000) * 5
    tn = (int(n_ft) // 5000) * 5
    tile_name = f"in2018_{te:04d}{tn:04d}_12_ndhm.tif"
    local_acacia = f"/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/massing_house_301841251_8a9a05b/second_pass/sources/{tile_name}"
    if os.path.exists(local_acacia):
        tif_path = local_acacia
        cleanup = False
    else:
        url = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tile_name}"
        tif_path = os.path.join(OUT_DIR, tile_name)
        with open(tif_path, "wb") as f:
            f.write(fetch(url, timeout=45))
        cleanup = True

    arr = np.array(Image.open(tif_path), dtype=np.float32)
    H, W = arr.shape
    e0 = te * 1000.0; n1 = tn * 1000.0 + 5000.0
    px_ft = 5000.0 / W

    def sample_xy(wx, wy):
        la, lo = xy_to_latlon(wx, wy)
        ef, nf = ll_to_spw_ft(la, lo)
        col = int((ef - e0) / px_ft); row = int((n1 - nf) / px_ft)
        if 0 <= row < H and 0 <= col < W:
            return max(0.0, float(arr[row, col]) * 0.3048)
        return 0.0

    X0, X1 = -342.0, -304.0
    Y0, Y1 = 372.0, 424.0
    GW, GH = 190, 260
    hm = Image.new("RGB", (GW, GH))
    px = hm.load()
    for r in range(GH):
        wy = Y1 - (r / (GH - 1)) * (Y1 - Y0)
        for c in range(GW):
            wx = X0 + (c / (GW - 1)) * (X1 - X0)
            h = sample_xy(wx, wy)
            t = min(1.0, h / 16.0)
            if t < 0.25:
                u = t / 0.25; col_rgb = (int(15 + 10 * u), int(25 + 110 * u), int(70 + 110 * u))
            elif t < 0.50:
                u = (t - 0.25) / 0.25; col_rgb = (int(25 + 35 * u), int(135 + 85 * u), int(180 - 110 * u))
            elif t < 0.75:
                u = (t - 0.50) / 0.25; col_rgb = (int(60 + 195 * u), int(220 + 25 * u), int(70 - 40 * u))
            else:
                u = (t - 0.75) / 0.25; col_rgb = (255, int(245 - 190 * u), int(30 - 20 * u))
            px[c, r] = col_rgb

    hm = hm.resize((380, 520), Image.NEAREST)
    dr = ImageDraw.Draw(hm)
    pts_hm = [((x - X0) / (X1 - X0) * 380, (Y1 - y) / (Y1 - Y0) * 520) for x, y in VERTS_XY]
    dr.polygon(pts_hm, outline=(255, 255, 255), width=2)

    probes = {
        "North_Patio_Y420": (-323.0, 420.5),
        "North_Ridge_Y412": (-322.5, 412.0),
        "North_WestBay_Y412": (-329.0, 412.5),
        "North_EastEave_Y412": (-316.0, 412.0),
        "West_EntryCourtyard_Y404": (-329.0, 404.0),
        "Main_Ridge_Y404": (-322.0, 404.0),
        "Center_WestGable_Y396": (-328.5, 396.0),
        "Center_Ridge_Y396": (-322.0, 396.0),
        "East_Wing_Y396": (-313.5, 396.0),
        "GreenSkylight_Ridge_Y388": (-321.0, 388.0),
        "GreenSkylight_West_Y388": (-324.8, 388.0),
        "GreenSkylight_East_Y388": (-316.5, 388.0),
        "South_Tail_Y378": (-319.5, 378.5),
    }
    res = {}
    for k, (wx, wy) in probes.items():
        h = round(sample_xy(wx, wy), 2)
        res[k] = {"x": wx, "y": wy, "h_m": h}
        ppx = (wx - X0) / (X1 - X0) * 380
        ppy = (Y1 - wy) / (Y1 - Y0) * 520
        dr.ellipse([ppx - 3, ppy - 3, ppx + 3, ppy + 3], fill=(0, 0, 0))
        dr.text((ppx + 4, ppy - 6), f"{h:.1f}", fill=(255, 255, 255))

    all_h = []
    for wx in np.linspace(-330.0, -312.5, 18):
        for wy in np.linspace(377.0, 416.2, 36):
            h = sample_xy(float(wx), float(wy))
            if h > 4.0:
                all_h.append(h)
    all_h.sort()
    summary = {
        "tile": tile_name, "n_samples": len(all_h),
        "p25_m": round(all_h[len(all_h)//4], 2),
        "median_m": round(all_h[len(all_h)//2], 2),
        "p75_m": round(all_h[3*len(all_h)//4], 2),
        "p90_m": round(all_h[int(len(all_h)*0.9)], 2),
        "max_m": round(all_h[-1], 2),
        "named_probes": res,
    }
    hm.save(os.path.join(OUT_DIR, "ndhm_sigep_heatmap.png"))
    with open(os.path.join(OUT_DIR, "lidar_2018_ndhm_sigep.json"), "w") as f:
        json.dump(summary, f, indent=2)
    if cleanup and os.path.exists(tif_path):
        os.remove(tif_path)
    print("LIDAR PROBES:")
    for k, v in res.items():
        print(f"  {k:28s} -> {v['h_m']:.2f} m")
    print(f"LIDAR STATS: p25={summary['p25_m']} med={summary['median_m']} p75={summary['p75_m']} p90={summary['p90_m']} max={summary['max_m']}")


def discover_gsv(lat, lon, radius=55):
    url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = [
        ["apiv3"],
        [[None, None, lat, lon], radius],
        [None, ["en", "US"], None, None, None, None, None, None, [2], None, [[[2, True, 2]]]],
        [[1, 2, 3, 4, 8, 6]],
    ]
    raw = fetch(url, data=json.dumps(payload).encode(),
                headers={"Content-Type": "application/json+protobuf"}, timeout=15).decode("utf-8", errors="ignore")
    m_id = re.search(r'"([A-Za-z0-9_-]{22})"', raw)
    coords = re.findall(r'\[\s*null\s*,\s*null\s*,\s*(40\.\d+)\s*,\s*(-86\.\d+)\s*\]', raw)
    dates = re.findall(r'\[(20\d{2})\s*,\s*(\d{1,2})\]', raw)
    if m_id and coords:
        return {"panoid": m_id.group(1), "lat": float(coords[0][0]), "lon": float(coords[0][1]),
                "date": f"{dates[0][0]}-{int(dates[0][1]):02d}" if dates else "unknown"}
    return None


def fetch_gsv():
    probes = [
        ("nw_waldron_stadium", -346.0, 429.0, -323.0, 408.0),
        ("west_waldron_n",     -344.0, 412.0, -325.0, 405.0),
        ("west_waldron_entry", -344.0, 396.0, -324.0, 398.0),
        ("sw_waldron_s",       -344.0, 378.0, -323.0, 390.0),
        ("north_stadium_w",    -328.0, 434.0, -322.5, 412.0),
        ("north_stadium_e",    -312.0, 434.0, -321.0, 410.0),
        ("ne_stadium_alley",   -302.0, 432.0, -317.0, 404.0),
    ]
    seen = {}
    panos = []
    for lbl, px, py, tx, ty in probes:
        la, lo = xy_to_latlon(px, py)
        info = discover_gsv(la, lo, radius=45)
        if info and info["panoid"] not in seen:
            seen[info["panoid"]] = True
            gx, gy = latlon_to_xy(info["lat"], info["lon"])
            yaw = (math.degrees(math.atan2(tx - gx, ty - gy)) + 360.0) % 360.0
            dist = math.hypot(tx - gx, ty - gy)
            info.update({"label": lbl, "yaw": round(yaw, 1), "dist_m": round(dist, 1)})
            panos.append(info)
            print(f"  GSV {lbl:20s} {info['panoid']} {info['date']} yaw={yaw:5.1f} dist={dist:4.1f}m")
    with open(os.path.join(OUT_DIR, "gsv_panos_discovered.json"), "w") as f:
        json.dump(panos, f, indent=2)
    for idx, p in enumerate(panos, 1):
        # Negative pitch tilts camera UP to show full roofline, gables, dormers & chimneys!
        for tag, fov, pitch in (("wide", 78, -14), ("zoom", 48, -12)):
            url = (f"https://streetviewpixels-pa.googleapis.com/v1/thumbnail"
                   f"?panoid={p['panoid']}&cb_client=maps_sv.tactile&w=1200&h=800"
                   f"&yaw={p['yaw']}&pitch={pitch}&thumbfov={fov}")
            out = f"gsv_{idx:02d}_{p['label']}_{p['date']}_{tag}.jpg"
            try:
                data = fetch(url, timeout=20)
                with open(os.path.join(OUT_DIR, out), "wb") as f:
                    f.write(data)
                print(f"  SAVED {out} ({len(data)} bytes)")
            except Exception as e:
                print(f"  WARN {out}: {e}")


def write_index():
    entries = []
    for fn in sorted(os.listdir(OUT_DIR)):
        if fn == "source_index.json":
            continue
        p = os.path.join(OUT_DIR, fn)
        with open(p, "rb") as f:
            sha = hashlib.sha256(f.read()).hexdigest()
        entries.append({"file": fn, "bytes": os.path.getsize(p), "sha256": sha})
    with open(os.path.join(OUT_DIR, "source_index.json"), "w") as f:
        json.dump({"building_id": "massing_house_301841250_d63b09a", "count": len(entries), "sources": entries}, f, indent=2)
    print(f"INDEXED {len(entries)} sources in source_index.json")


if __name__ == "__main__":
    run_lidar()
    fetch_gsv()
    write_index()
