"""Fetch & archive verified primary sources for Rank 110:
Purdue Winifred Parker Residence Hall (`winifred_parker_hall`, `PKRW`, fmr. Third Street Suites / Griffin South,
1196 W. Third Street, West Lafayette, IN 47907, Purdue GIS FID 879).
"""
import hashlib
import json
import math
import re
import shutil
import urllib.request
from io import BytesIO
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

OUT_DIR = Path(__file__).resolve().parents[1] / "sources"
GAL_DIR = OUT_DIR / "official_gallery"
OUT_DIR.mkdir(parents=True, exist_ok=True)
GAL_DIR.mkdir(parents=True, exist_ok=True)

LEGACY_DIR = Path(__file__).resolve().parents[2]
OX, OY = -544.25, 42.42499923706055

LON0, LAT0 = -86.9137, 40.4274
SX = 84810.60416539927
SY = 111040.0


def lonlat_to_world(lon, lat):
    return ((lon - LON0) * SX, (lat - LAT0) * SY)


def world_to_ll(wx, wy):
    return (LAT0 + wy / SY, LON0 + wx / SX)


def ll_to_3857(lat, lon):
    x = lon * 20037508.34 / 180.0
    y = math.log(math.tan((90.0 + lat) * math.pi / 360.0)) / (math.pi / 180.0) * 20037508.34 / 180.0
    return (x, y)


def fetch(url: str, headers=None, data=None, timeout=30) -> bytes:
    req = urllib.request.Request(url, data=data, headers=headers or {"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def ll_to_spw_ft(lat, lon):
    a = 6378137.0; f_ell = 1.0 / 298.257222101; e2 = 2 * f_ell - f_ell * f_ell; ep2 = e2 / (1 - e2)
    lon0 = math.radians(-87.0 - 5.0 / 60.0); lat0 = math.radians(37.5); k0 = 1.0 - 1.0 / 30000.0
    def m_arc(phi):
        return a * ((1 - e2 / 4 - 3 * e2**2 / 64 - 5 * e2**3 / 256) * phi
                    - (3 * e2 / 8 + 3 * e2**2 / 32 + 45 * e2**3 / 1024) * math.sin(2 * phi)
                    + (15 * e2**2 / 256 + 45 * e2**3 / 1024) * math.sin(4 * phi)
                    - (35 * e2**3 / 3072) * math.sin(6 * phi))
    phi = math.radians(lat); lam = math.radians(lon)
    N = a / math.sqrt(1 - e2 * math.sin(phi)**2)
    T = math.tan(phi)**2; C = ep2 * math.cos(phi)**2; A = math.cos(phi) * (lam - lon0)
    M = m_arc(phi); M0 = m_arc(lat0)
    xm = 900000.0 + k0 * N * (A + (1 - T + C) * A**3 / 6 + (5 - 18 * T + T**2 + 72 * C - 58 * ep2) * A**5 / 120)
    ym = 250000.0 + k0 * (M - M0 + N * math.tan(phi) * (A**2 / 2 + (5 - T + 9 * C + 4 * C**2) * A**4 / 24))
    return xm * 3937.0 / 1200.0, ym * 3937.0 / 1200.0


def pip(x, y, poly):
    ins = False; j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
            ins = not ins
        j = i
    return ins


def discover_gsv(lat: float, lon: float, radius: int = 85):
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
            "panoid": m_id.group(1), "lat": float(coords[0][0]), "lon": float(coords[0][1]),
            "date": f"{dates[0][0]}-{int(dates[0][1]):02d}" if dates else "unknown",
        }
    return None


def main():
    # 1. Copy verified Purdue GIS FID 879 raw feature & compute exact local/world footprint!
    fid_src = LEGACY_DIR / "gis_feature_879_raw.json"
    fid_dst = OUT_DIR / "purdue_gis_fid879_wgs84.json"
    shutil.copy2(fid_src, fid_dst)
    gis = json.loads(fid_dst.read_text())
    ring_ll = gis["features"][0]["geometry"]["rings"][0]
    if ring_ll[0] == ring_ll[-1]:
        ring_ll = ring_ll[:-1]
    ring_w = [lonlat_to_world(lon, lat) for lon, lat in ring_ll]
    ring_l = [(x - OX, y - OY) for x, y in ring_w]
    xs = [p[0] for p in ring_w]; ys = [p[1] for p in ring_w]
    lxs = [p[0] for p in ring_l]; lys = [p[1] for p in ring_l]
    cx, cy = 0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys))
    clat, clon = world_to_ll(cx, cy)
    print(f"[GIS FID 879] {len(ring_w)} verts | WORLD X=[{min(xs):.3f}, {max(xs):.3f}] ({max(xs)-min(xs):.2f}m) "
          f"Y=[{min(ys):.3f}, {max(ys):.3f}] ({max(ys)-min(ys):.2f}m)")
    print(f"              LOCAL X=[{min(lxs):.3f}, {max(lxs):.3f}] Y=[{min(lys):.3f}, {max(lys):.3f}] | Center=({clat:.7f}, {clon:.7f})")

    (OUT_DIR / "pkrw_footprint_local.json").write_text(json.dumps({
        "fid": 879, "bldg_abbr": "PKRW", "name": "Winifred Parker Residence Hall (fmr. Third Street Suites / Griffin South)",
        "address": "1196 W. Third Street, West Lafayette, IN 47907",
        "placement_origin_xy_m": [OX, OY],
        "center_world_xy": [round(cx, 4), round(cy, 4)],
        "center_ll": [round(clat, 7), round(clon, 7)],
        "world_bounds": {"x": [round(min(xs), 4), round(max(xs), 4)], "y": [round(min(ys), 4), round(max(ys), 4)]},
        "local_bounds": {"x": [round(min(lxs), 4), round(max(lxs), 4)], "y": [round(min(lys), 4), round(max(lys), 4)]},
        "ring_local": [[round(x, 4), round(y, 4)] for x, y in ring_l],
        "ring_world": [[round(x, 4), round(y, 4)] for x, y in ring_w],
        "ring_ll": [[round(lon, 7), round(lat, 7)] for lon, lat in ring_ll],
    }, indent=2))

    # 2. Esri World Imagery z19 & z20 + FID 879 overlay
    for z, name, pad in [(19, "esri_z19_pkrw", 1), (20, "esri_z20_pkrw", 2)]:
        n = 2 ** z
        xf = (clon + 180.0) / 360.0 * n
        yf = (1.0 - math.asinh(math.tan(math.radians(clat))) / math.pi) / 2.0 * n
        tx0, ty0 = int(xf), int(yf)
        canvas = Image.new("RGB", ((2 * pad + 1) * 256, (2 * pad + 1) * 256))
        for dy in range(-pad, pad + 1):
            for dx in range(-pad, pad + 1):
                url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty0+dy}/{tx0+dx}"
                tile = Image.open(BytesIO(fetch(url)))
                canvas.paste(tile, ((dx + pad) * 256, (dy + pad) * 256))
        canvas.save(OUT_DIR / f"{name}.jpg", quality=92)
        if z == 20:
            ov = canvas.copy(); dr = ImageDraw.Draw(ov)
            pts = [(((lon + 180.0) / 360.0 * n - (tx0 - pad)) * 256.0,
                    ((1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * n - (ty0 - pad)) * 256.0)
                   for lon, lat in ring_ll]
            dr.polygon(pts, outline=(255, 220, 40), width=3)
            ov.save(OUT_DIR / f"{name}_overlay.jpg", quality=92)
        print(f"  Saved {name}.jpg")

    # 3. 2023 Indiana IGIO 6-inch Leaf-Off Orthophoto + FID 879 overlay
    x3857, y3857 = ll_to_3857(clat, clon)
    half_m = 62.0
    bb = f"{x3857-half_m},{y3857-half_m},{x3857+half_m},{y3857+half_m}"
    ortho_url = (f"https://di-ingov.img.arcgis.com/arcgis/rest/services/DynamicWebMercator/Indiana_2023_Imagery/"
                 f"ImageServer/exportImage?bbox={bb}&bboxSR=3857&size=1200,1200&format=jpg&f=image")
    try:
        o_bytes = fetch(ortho_url)
        (OUT_DIR / "indiana_ortho_6in_pkrw.jpg").write_bytes(o_bytes)
        im_o = Image.open(BytesIO(o_bytes)).convert("RGB"); dr = ImageDraw.Draw(im_o)
        pts = [((ll_to_3857(lat, lon)[0] - (x3857 - half_m)) / (2 * half_m) * 1200.0,
                ((y3857 + half_m) - ll_to_3857(lat, lon)[1]) / (2 * half_m) * 1200.0)
               for lon, lat in ring_ll]
        dr.polygon(pts, outline=(255, 210, 30), width=3)
        im_o.save(OUT_DIR / "indiana_ortho_6in_pkrw_overlay.jpg", quality=92)
        print("  Saved indiana_ortho_6in_pkrw.jpg & overlay")
    except Exception as e:
        print("  Ortho warn:", e)

    # 4. 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF (PKRW opened 2014 -> fully surveyed!)
    try:
        ex_ft, ny_ft = ll_to_spw_ft(clat, clon)
        te, tn = (int(ex_ft) // 5000) * 5, (int(ny_ft) // 5000) * 5
        tname = f"in2018_{te:04d}{tn:04d}_12_ndhm.tif"
        turl = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tname}"
        print(f"  Fetching 3DEP LiDAR NDHM {tname}...")
        tif_bytes = fetch(turl, timeout=45)
        arr = np.array(Image.open(BytesIO(tif_bytes)), dtype=np.float32)
        H, W = arr.shape; e0, n1, px_ft = te * 1000.0, tn * 1000.0 + 5000.0, 5000.0 / W
        N_G, SP = 260, 50.0
        hm = Image.new("RGB", (N_G, N_G)); pxl = hm.load()
        z_all, z_south, z_east, z_north, z_west, z_high = [], [], [], [], [], []
        for r in range(N_G):
            wy = cy + SP - (r / (N_G - 1)) * (2 * SP)
            for c in range(N_G):
                wx = cx - SP + (c / (N_G - 1)) * (2 * SP)
                la, lo = world_to_ll(wx, wy)
                ef, nf = ll_to_spw_ft(la, lo)
                ci = max(0, min(W - 1, int((ef - e0) / px_ft)))
                ri = max(0, min(H - 1, int((n1 - nf) / px_ft)))
                h_m = max(0.0, float(arr[ri, ci]) * 0.3048)
                norm = min(1.0, h_m / 25.0)
                pxl[c, r] = (int(norm * 255), int((1.0 - abs(norm - 0.5) * 2.0) * 220), int((1.0 - norm) * 200))
                if h_m > 3.0 and pip(wx, wy, ring_w):
                    z_all.append(h_m)
                    lx, ly = wx - OX, wy - OY
                    if ly < -10.0: z_south.append(h_m)
                    elif ly > 25.0: z_north.append(h_m)
                    if lx > -12.0: z_east.append(h_m)
                    elif lx < -28.0: z_west.append(h_m)
                    if h_m > 21.5: z_high.append((round(lx, 1), round(ly, 1), round(h_m, 2)))
        def stats(vs):
            if not vs: return {}
            a = np.array(vs)
            return {"n": len(vs), "p10": round(float(np.percentile(a, 10)), 2),
                    "p25": round(float(np.percentile(a, 25)), 2), "p50": round(float(np.percentile(a, 50)), 2),
                    "p75": round(float(np.percentile(a, 75)), 2), "p90": round(float(np.percentile(a, 90)), 2),
                    "p95": round(float(np.percentile(a, 95)), 2), "p98": round(float(np.percentile(a, 98)), 2),
                    "max": round(float(a.max()), 2)}
        ndhm_rep = {"tile": tname, "all": stats(z_all), "south_wing": stats(z_south),
                    "east_spine": stats(z_east), "north_wing": stats(z_north), "west_wing": stats(z_west),
                    "high_gt_21_5m_count": len(z_high), "high_sample": z_high[:30]}
        (OUT_DIR / "ndhm_heights_pkrw_2018.json").write_text(json.dumps(ndhm_rep, indent=2))
        print("  NDHM STATS:", json.dumps({k: v for k, v in ndhm_rep.items() if k != "high_sample"}, indent=2))
        hm.resize((720, 720), Image.NEAREST).save(OUT_DIR / "ndhm_pkrw_heatmap.png")
    except Exception as e:
        print("  NDHM warn:", e)

    # 5. Multi-angle Google Street View captures around PKRW (Third St., Martin Jischke/Krach, Russell/Quad, Wiley!)
    probes = [
        ("sv_01_south_third_mid",    *world_to_ll(-564.0,  -4.0), -564.0, 22.0),
        ("sv_02_sw_third_starbucks", *world_to_ll(-595.0,  -4.0), -578.0, 24.0),
        ("sv_03_se_third_quad",      *world_to_ll(-526.0,  -4.0), -548.0, 32.0),
        ("sv_04_west_krach_plaza",   *world_to_ll(-606.0,  55.0), -576.0, 52.0),
        ("sv_05_north_wiley_alley",  *world_to_ll(-562.0, 102.0), -564.0, 72.0),
        ("sv_06_east_russell_far",   *world_to_ll(-465.0,  42.0), -550.0, 48.0),
        ("sv_07_south_third_west",   *world_to_ll(-615.0,  -8.0), -576.0, 30.0),
    ]
    gsv_meta = []
    seen = set()
    for tag, plat, plon, tx, ty in probes:
        info = discover_gsv(plat, plon, radius=75)
        if not info or info["panoid"] in seen:
            continue
        seen.add(info["panoid"])
        tlat, tlon = world_to_ll(tx, ty)
        dlon = (tlon - info["lon"]) * math.cos(math.radians(tlat))
        dlat = tlat - info["lat"]
        yaw = (math.degrees(math.atan2(dlon, dlat)) + 360.0) % 360.0
        for suffix, fov, pitch in [("wide", 85, 8), ("zoom", 48, 10)]:
            u = (f"https://streetviewpixels-pa.googleapis.com/v1/thumbnail?panoid={info['panoid']}"
                 f"&cb_client=maps_sv.tactile&w=1200&h=800&yaw={yaw:.1f}&pitch={-pitch}&thumbfov={fov}")
            try:
                jpg = fetch(u, timeout=20)
                fname = f"{tag}_{suffix}.jpg"
                (OUT_DIR / fname).write_bytes(jpg)
                gsv_meta.append({"file": fname, "panoid": info["panoid"], "date": info["date"],
                                 "lat": info["lat"], "lon": info["lon"], "yaw": round(yaw, 1), "fov": fov})
                print(f"  Saved {fname} (pano={info['panoid']} date={info['date']} yaw={yaw:.1f})")
            except Exception as e:
                print(f"  GSV err {tag}: {e}")
    (OUT_DIR / "gsv_manifest.json").write_text(json.dumps(gsv_meta, indent=2))

    # 6. Official Purdue exterior & interior photos
    official = [
        ("purdue_vpsl_2021_hero.jpg", "https://www.purdue.edu/vpsl/news/perspectives-stories/fall-2021/_images/winifred-parker-hall.jpg"),
        ("purdue_housing_parker_south.jpg", "https://housing.purdue.edu/my-housing/options/residence-halls/_images/parker-south-ext.jpg"),
    ]
    for fn, url in official:
        try:
            b = fetch(url, timeout=25)
            if len(b) > 8000:
                (GAL_DIR / fn).write_bytes(b)
                print(f"  Saved official_gallery/{fn} ({len(b)} B)")
        except Exception as e:
            print(f"  Official warn {fn}: {e}")

    # 7. Write SHA-256 source_index.json
    entries = []
    for p in sorted(OUT_DIR.rglob("*")):
        if p.is_file() and p.name != "source_index.json":
            rel = p.relative_to(OUT_DIR).as_posix()
            entries.append({"file": rel, "bytes": p.stat().st_size,
                            "sha256": hashlib.sha256(p.read_bytes()).hexdigest()})
    (OUT_DIR / "source_index.json").write_text(json.dumps({"asset_id": "winifred_parker_hall", "count": len(entries), "files": entries}, indent=2))
    print(f"[DONE] Indexed {len(entries)} primary sources in {OUT_DIR / 'source_index.json'}")


if __name__ == "__main__":
    main()
