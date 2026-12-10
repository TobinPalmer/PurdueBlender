"""Fetch & SHA-256 index Purdue GIS FID 785, 2018 5-ft Indiana LiDAR NDHM, Esri z19/z20 aerials, NRHP #02000197 photos & multi-angle GSV for Rank 104: Alpha Tau Omega (314 N. Russell St.)."""
from __future__ import annotations

import hashlib
import io
import json
import math
import re
import shutil
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
BID = "massing_house_301840870_c45a5f4"
SRC_DIR = REPO / "audit" / BID / "second_pass" / "sources"
SRC_DIR.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

ORIG_LAT, ORIG_LON = 40.4274, -86.9137
LAT_M, LON_M = 111040.0, 84810.60416539927


def fetch(url: str, data: bytes | None = None, headers: dict | None = None, timeout: int = 30) -> bytes:
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def lonlat_to_campus(lon: float, lat: float) -> tuple[float, float]:
    return (lon - ORIG_LON) * LON_M, (lat - ORIG_LAT) * LAT_M


def campus_to_lonlat(x: float, y: float) -> tuple[float, float]:
    return ORIG_LON + x / LON_M, ORIG_LAT + y / LAT_M


def discover_gsv(lat: float, lon: float, radius: int = 45) -> dict | None:
    url = "https://maps.googleapis.com/$rpc/google.internal.maps.mapsjs.v1.MapsJsInternalService/SingleImageSearch"
    payload = [
        ["apiv3"], [[None, None, lat, lon], radius],
        [None, ["en", "US"], None, None, None, None, None, None, [2], None, [[[2, True, 2]]]],
        [[1, 2, 3, 4, 8, 6]],
    ]
    raw = fetch(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json+protobuf"}, timeout=15).decode("utf-8", "ignore")
    m_id = re.search(r'"([A-Za-z0-9_-]{22})"', raw)
    coords = re.findall(r'\[\s*null\s*,\s*null\s*,\s*(40\.\d+)\s*,\s*(-86\.\d+)\s*\]', raw)
    dates = re.findall(r'\[(20\d{2})\s*,\s*(\d{1,2})\]', raw)
    if m_id and coords:
        return {
            "panoid": m_id.group(1),
            "lat": float(coords[0][0]),
            "lon": float(coords[0][1]),
            "date": f"{dates[0][0]}-{int(dates[0][1]):02d}" if dates else "unknown",
        }
    return None


def stitch_esri_aerial(clat: float, clon: float, zoom: int, half_tiles: int, pts_ll: list[list[float]], out_name: str, draw_overlay: bool = False) -> None:
    n = 2 ** zoom
    lat_r = math.radians(clat)
    tx_f = (clon + 180.0) / 360.0 * n
    ty_f = (1.0 - math.log(math.tan(lat_r) + 1.0 / math.cos(lat_r)) / math.pi) / 2.0 * n
    tx0, ty0 = int(math.floor(tx_f)) - half_tiles, int(math.floor(ty_f)) - half_tiles
    grid = 2 * half_tiles + 1
    canvas = Image.new("RGB", (grid * 256, grid * 256))
    for dy in range(grid):
        for dx in range(grid):
            u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{ty0 + dy}/{tx0 + dx}"
            tile = Image.open(io.BytesIO(fetch(u, timeout=20))).convert("RGB")
            canvas.paste(tile, (dx * 256, dy * 256))
    if draw_overlay:
        draw = ImageDraw.Draw(canvas)
        poly_px = []
        for lon, lat in pts_ll:
            lr = math.radians(lat)
            px = ((lon + 180.0) / 360.0 * n - tx0) * 256.0
            py = ((1.0 - math.log(math.tan(lr) + 1.0 / math.cos(lr)) / math.pi) / 2.0 * n - ty0) * 256.0
            poly_px.append((px, py))
        draw.polygon(poly_px, outline=(255, 225, 30), width=3)
        for i, (px, py) in enumerate(poly_px):
            draw.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(255, 50, 30))
            draw.text((px + 5, py - 6), f"V{i}", fill=(255, 255, 0))
    cx_px = (tx_f - tx0) * 256.0
    cy_px = (ty_f - ty0) * 256.0
    crop_half = 260 if zoom == 19 else 380
    box = (max(0, int(cx_px - crop_half)), max(0, int(cy_px - crop_half)), min(canvas.width, int(cx_px + crop_half)), min(canvas.height, int(cy_px + crop_half)))
    canvas.crop(box).save(SRC_DIR / out_name, quality=94)
    print(f"SAVED {out_name}")


def main() -> None:
    leg_src = REPO / "audit/alpha_tau_omega/sources"
    leg_prev = REPO / "audit/alpha_tau_omega/previews"
    copies = [
        (leg_src / "purdue_gis_fid785_2026-10-26.json", SRC_DIR / "purdue_gis_fid785.json"),
        (leg_src / "national_register_nomination.pdf", SRC_DIR / "nrhp_02000197_nomination.pdf"),
        (leg_src / "west_lafayette_2022_review.pdf", SRC_DIR / "west_lafayette_2022_historic_review.pdf"),
        (leg_prev / "nps-photos-19.png", SRC_DIR / "nrhp_photo_01_west_front_tower.png"),
        (leg_prev / "nps-photos-21.png", SRC_DIR / "nrhp_photo_02_north_chimney_oriel.png"),
        (leg_prev / "nps-photos-23.png", SRC_DIR / "nrhp_photo_03_east_rear_addition.png"),
        (leg_prev / "nps-photos-25.png", SRC_DIR / "nrhp_photo_04_int_living_inglenook.png"),
        (leg_prev / "nps-photos-27.png", SRC_DIR / "nrhp_photo_05_int_foyer_flagstone.png"),
        (leg_prev / "nps-photos-29.png", SRC_DIR / "nrhp_photo_06_int_oak_stair_paddles.png"),
        (leg_prev / "nps-photos-31.png", SRC_DIR / "nrhp_photo_07_int_ashlar_fireplace.png"),
        (leg_prev / "city-review-06.png", SRC_DIR / "wl_2022_historic_district_map.png"),
    ]
    for s, d in copies:
        if s.exists():
            shutil.copy2(s, d)

    fid = json.loads((SRC_DIR / "purdue_gis_fid785.json").read_text(encoding="utf-8"))
    feat = fid["features"][0]
    ring = feat["geometry"]["rings"][0]
    pts_ll = ring[:-1] if ring[0] == ring[-1] else ring
    pts_xy = [lonlat_to_campus(lon, lat) for lon, lat in pts_ll]
    xs, ys = [p[0] for p in pts_xy], [p[1] for p in pts_xy]
    ox, oy = 0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys))
    clon, clat = campus_to_lonlat(ox, oy)
    print(f"FID 785 ({len(pts_xy)} verts): X=[{min(xs):.3f}, {max(xs):.3f}] (W={max(xs)-min(xs):.2f}m), Y=[{min(ys):.3f}, {max(ys):.3f}] (H={max(ys)-min(ys):.2f}m)")
    print(f"CENTER: world=({ox:.4f}, {oy:.4f}), lonlat=({clon:.6f}, {clat:.6f})")

    angs = []
    for i in range(len(pts_xy)):
        x0, y0 = pts_xy[i]
        x1, y1 = pts_xy[(i + 1) % len(pts_xy)]
        L = math.hypot(x1 - x0, y1 - y0)
        if L > 4.0:
            a = math.degrees(math.atan2(y1 - y0, x1 - x0)) % 90.0
            if a > 45.0:
                a -= 90.0
            angs.append((L, a))
    theta_deg = sum(L * a for L, a in angs) / sum(L for L, _ in angs) if angs else 0.0
    print(f"DOMINANT ANGLE THETA_DEG = {theta_deg:.4f}°")
    th = math.radians(theta_deg)
    ct, st = math.cos(th), math.sin(th)
    uv_pts = []
    for i, (x, y) in enumerate(pts_xy):
        dx, dy = x - ox, y - oy
        u = dx * ct + dy * st
        v = -dx * st + dy * ct
        uv_pts.append({"id": i, "x": round(x, 3), "y": round(y, 3), "u": round(u, 3), "v": round(v, 3)})
    for p in uv_pts:
        print(f"  V{p['id']:02d}: u={p['u']:+7.3f}  v={p['v']:+7.3f}  (world {p['x']:.3f}, {p['y']:.3f})")

    # 2. Esri z19 & z20 aerials + overlay
    stitch_esri_aerial(clat, clon, 19, 1, pts_ll, "esri_z19_context.jpg", draw_overlay=False)
    stitch_esri_aerial(clat, clon, 20, 2, pts_ll, "esri_z20_tight.jpg", draw_overlay=False)
    stitch_esri_aerial(clat, clon, 20, 2, pts_ll, "esri_z20_overlay.jpg", draw_overlay=True)

    # 3. Multi-angle Google Street View captures around 314 N. Russell St. & W. 4th St.
    probes = [
        ("west_russell_mid", ox - 24, oy + 0, 56, 8),
        ("west_russell_nw", ox - 24, oy + 24, 54, 8),
        ("west_russell_sw", ox - 24, oy - 24, 54, 8),
        ("north_4th_w", ox - 10, oy + 36, 52, 6),
        ("north_4th_e", ox + 14, oy + 36, 52, 6),
        ("south_3rd_w", ox - 16, oy - 34, 52, 6),
    ]
    panos = {}
    for lbl, px, py, fov, pitch in probes:
        lo, la = campus_to_lonlat(px, py)
        try:
            inf = discover_gsv(la, lo, radius=32)
            if inf and inf["panoid"] not in panos:
                px2, py2 = lonlat_to_campus(inf["lon"], inf["lat"])
                dx, dy = ox - px2, oy - py2
                dist = math.hypot(dx, dy)
                yaw = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
                inf.update({"x": round(px2, 2), "y": round(py2, 2), "dist_m": round(dist, 1), "yaw": round(yaw, 1), "label": lbl, "fov": fov, "pitch": pitch})
                panos[inf["panoid"]] = inf
        except Exception as e:
            print("GSV probe err", lbl, e)

    gsv_meta = []
    for idx, (pid, inf) in enumerate(sorted(panos.items(), key=lambda kv: kv[1]["dist_m"])[:6]):
        url = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={inf['pitch']}&panoid={pid}&yaw={inf['yaw']}&thumbfov={inf['fov']}"
        fn = f"gsv_{idx+1:02d}_{inf['label']}_{inf['date']}.jpg"
        try:
            raw = fetch(url, timeout=20)
            if len(raw) > 5000:
                (SRC_DIR / fn).write_bytes(raw)
                inf["file"] = fn
                gsv_meta.append(inf)
                print(f"SAVED {fn} ({inf['date']}, dist={inf['dist_m']}m)")
        except Exception as e:
            print("GSV dl err", fn, e)

    # 4. 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF exact roof, tower & chimney heights!
    a = 6378137.0
    f_ell = 1.0 / 298.257222101
    e2 = 2 * f_ell - f_ell * f_ell
    ep2 = e2 / (1 - e2)
    lon0 = math.radians(-87.0 - 5.0 / 60.0)
    lat0 = math.radians(37.5)
    k0 = 1.0 - 1.0 / 30000.0

    def m_arc(phi: float) -> float:
        return a * (
            (1 - e2 / 4 - 3 * e2**2 / 64 - 5 * e2**3 / 256) * phi
            - (3 * e2 / 8 + 3 * e2**2 / 32 + 45 * e2**3 / 1024) * math.sin(2 * phi)
            + (15 * e2**2 / 256 + 45 * e2**3 / 1024) * math.sin(4 * phi)
            - (35 * e2**3 / 3072) * math.sin(6 * phi)
        )

    def ll_to_spw_ft(lat: float, lon: float) -> tuple[float, float]:
        phi = math.radians(lat)
        lam = math.radians(lon)
        N = a / math.sqrt(1 - e2 * math.sin(phi) ** 2)
        T = math.tan(phi) ** 2
        C = ep2 * math.cos(phi) ** 2
        A = math.cos(phi) * (lam - lon0)
        M = m_arc(phi)
        M0 = m_arc(lat0)
        xm = 900000.0 + k0 * N * (A + (1 - T + C) * A**3 / 6 + (5 - 18 * T + T**2 + 72 * C - 58 * ep2) * A**5 / 120)
        ym = 250000.0 + k0 * (M - M0 + N * math.tan(phi) * (A**2 / 2 + (5 - T + 9 * C + 4 * C**2) * A**4 / 24))
        return xm * 3937.0 / 1200.0, ym * 3937.0 / 1200.0

    e_ft, n_ft = ll_to_spw_ft(clat, clon)
    te = (int(e_ft) // 5000) * 5
    tn = (int(n_ft) // 5000) * 5
    tile_name = f"in2018_{te:04d}{tn:04d}_12_ndhm.tif"
    tif_path = SRC_DIR / tile_name
    local_tile = REPO / "audit/baptist_student_foundation/sources" / tile_name
    if local_tile.exists():
        shutil.copy2(local_tile, tif_path)
    else:
        tile_url = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tile_name}"
        tif_path.write_bytes(fetch(tile_url, timeout=45))

    arr = np.array(Image.open(tif_path), dtype=np.float32)
    H, W = arr.shape
    e0 = te * 1000.0
    n1 = tn * 1000.0 + 5000.0
    px_ft = 5000.0 / W

    grid_rows = []
    all_zs = []
    for v_i in range(20, -21, -1):
        row = []
        for u_i in range(-12, 13, 1):
            wx = ox + u_i * ct - v_i * st
            wy = oy + u_i * st + v_i * ct
            lo, la = campus_to_lonlat(wx, wy)
            ef, nf = ll_to_spw_ft(la, lo)
            col = int((ef - e0) / px_ft)
            rw = int((n1 - nf) / px_ft)
            h_m = float(arr[rw, col]) * 0.3048 if (0 <= rw < H and 0 <= col < W) else 0.0
            row.append(round(h_m, 2))
            if h_m > 3.0:
                all_zs.append(h_m)
        grid_rows.append((v_i, row))

    print("2018 3DEP LiDAR NDHM HEIGHT GRID (meters, v=+20..-20, u=-12..+12):")
    for v_i, row in grid_rows:
        print(f"v={v_i:+3d}: " + " ".join(f"{z:4.1f}" for z in row))

    summary = {
        "asset_id": BID,
        "building_name": "Alpha Tau Omega Fraternity House (Maltese Manor, NRHP #02000197)",
        "address": "314 N. Russell Street, West Lafayette, IN 47906",
        "gis_fid": 785,
        "tile": tile_name,
        "origin_world_xy": [round(ox, 4), round(oy, 4)],
        "theta_deg": round(theta_deg, 4),
        "vertices_uv": uv_pts,
        "gsv_captures": gsv_meta,
        "lidar_stats_m": {
            "p50": round(float(np.percentile(all_zs, 50)), 2) if all_zs else 0.0,
            "p90": round(float(np.percentile(all_zs, 90)), 2) if all_zs else 0.0,
            "max": round(float(max(all_zs)), 2) if all_zs else 0.0,
        },
        "grid_u": list(range(-12, 13)),
        "grid_rows": [{"v": v_i, "z_m": row} for v_i, row in grid_rows],
    }
    (SRC_DIR / "ato_geometry_lidar_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    index = []
    for f in sorted(SRC_DIR.iterdir()):
        if f.is_file() and f.name != "source_index.json":
            index.append({"file": f.name, "bytes": f.stat().st_size, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()})
    (SRC_DIR / "source_index.json").write_text(json.dumps({"asset_id": BID, "count": len(index), "sources": index}, indent=2), encoding="utf-8")
    print(f"Indexed {len(index)} primary sources -> {SRC_DIR / 'source_index.json'}")


if __name__ == "__main__":
    main()
