"""Fetch & archive verified primary sources for Rank 102: Windsor Halls (Warren FID 63, Wood FID 64, Vawter FID 65, Dining Court FID 66)."""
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

REPO_ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = Path(__file__).resolve().parents[1] / "sources"
OUT_DIR.mkdir(parents=True, exist_ok=True)
LEGACY_GJ = REPO_ROOT / "audit" / "windsor_halls" / "sources" / "purdue_gis_windsor_fids_63_66_277_278_2026-10-26.geojson"

LON0, LAT0 = -86.9137, 40.4274
SX = 111412.84 * math.cos(math.radians(LAT0))
SY = 111040.0
PX, PY = -617.8, -96.6  # Exact manifest placement_origin_xy_m!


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
    # 1. Copy authoritative Purdue GIS GeoJSON (FIDs 63, 64, 65, 66 + excluded 277 Shealy, 278 Duhme)
    gj_dst = OUT_DIR / "purdue_gis_windsor_fids_63_66_277_278.geojson"
    shutil.copy2(LEGACY_GJ, gj_dst)
    gj = json.loads(gj_dst.read_text())
    names = {63: "Warren (FID 63)", 64: "Wood (FID 64)", 65: "Vawter (FID 65)",
             66: "Windsor Dining Court (FID 66)", 277: "Shealy (EXCL 277)", 278: "Duhme (EXCL 278)"}
    colors = {63: (255, 220, 40), 64: (80, 235, 255), 65: (120, 255, 110),
              66: (255, 130, 60), 277: (255, 80, 140), 278: (200, 120, 255)}
    rings_ll, rings_w, rings_loc, centers_ll = {}, {}, {}, {}
    for feat in gj["features"]:
        fid = int(feat["properties"]["FID"])
        ring = feat["geometry"]["coordinates"][0]
        if ring[0] == ring[-1]: ring = ring[:-1]
        rings_ll[fid] = ring
        rw = [lonlat_to_world(lo, la) for lo, la in ring]
        rl = [(wx - PX, wy - PY) for wx, wy in rw]
        rings_w[fid] = rw; rings_loc[fid] = rl
        cx_w = 0.5 * (min(p[0] for p in rw) + max(p[0] for p in rw))
        cy_w = 0.5 * (min(p[1] for p in rw) + max(p[1] for p in rw))
        centers_ll[fid] = world_to_ll(cx_w, cy_w)
        print(f"  {names[fid]:30s} | n={len(rl):2d} | local X=[{min(p[0] for p in rl):6.2f},{max(p[0] for p in rl):6.2f}] "
              f"Y=[{min(p[1] for p in rl):6.2f},{max(p[1] for p in rl):6.2f}] | ctr_ll={tuple(round(v,6) for v in centers_ll[fid])}")

    # Save exact structured ring table for builder & audit!
    (OUT_DIR / "windsor_gis_rings.json").write_text(json.dumps({
        "placement_origin_xy_m": [PX, PY],
        "components": {
            str(fid): {
                "name": names[fid], "included": fid in (63, 64, 65, 66),
                "ring_local": [[round(x, 4), round(y, 4)] for x, y in rings_loc[fid]],
                "ring_world": [[round(x, 4), round(y, 4)] for x, y in rings_w[fid]],
                "center_ll": [round(centers_ll[fid][0], 7), round(centers_ll[fid][1], 7)],
            } for fid in (63, 64, 65, 66, 277, 278)
        }
    }, indent=2))

    clat, clon = world_to_ll(PX, PY)

    # 2. Esri World Imagery z19 (wide Windsor context) & z20 + FID overlay
    for z, name, pad in [(19, "esri_z19_windsor", 2), (20, "esri_z20_windsor", 2)]:
        n = 2 ** z
        xf = (clon + 180.0) / 360.0 * n
        yf = (1.0 - math.asinh(math.tan(math.radians(clat))) / math.pi) / 2.0 * n
        tx0, ty0 = int(xf), int(yf)
        canvas = Image.new("RGB", ((2 * pad + 1) * 256, (2 * pad + 1) * 256))
        for dy in range(-pad, pad + 1):
            for dx in range(-pad, pad + 1):
                url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty0+dy}/{tx0+dx}"
                canvas.paste(Image.open(BytesIO(fetch(url))), ((dx + pad) * 256, (dy + pad) * 256))
        canvas.save(OUT_DIR / f"{name}.jpg", quality=90)
        if z == 19:
            ov = canvas.copy(); dr = ImageDraw.Draw(ov)
            for fid in (63, 64, 65, 66, 277):
                pts = [(((lo + 180.0) / 360.0 * n - (tx0 - pad)) * 256.0,
                        ((1.0 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2.0 * n - (ty0 - pad)) * 256.0)
                       for lo, la in rings_ll[fid]]
                dr.polygon(pts, outline=colors[fid], width=3)
                cxp = sum(p[0] for p in pts) / len(pts); cyp = sum(p[1] for p in pts) / len(pts)
                dr.text((cxp - 40, cyp - 6), names[fid], fill=colors[fid])
            ov.save(OUT_DIR / f"{name}_overlay.jpg", quality=90)
        print(f"  Saved {name}.jpg")

    # 3. 2023 Indiana IGIO 6-inch Leaf-Off Orthophoto (1280x1280, +-95 m around Windsor origin!) + Overlay
    x3857, y3857 = ll_to_3857(clat, clon)
    half_m = 105.0
    bb = f"{x3857-half_m},{y3857-half_m},{x3857+half_m},{y3857+half_m}"
    ortho_url = (f"https://di-ingov.img.arcgis.com/arcgis/rest/services/DynamicWebMercator/Indiana_2023_Imagery/"
                 f"ImageServer/exportImage?bbox={bb}&bboxSR=3857&size=1280,1280&format=jpg&f=image")
    try:
        o_bytes = fetch(ortho_url)
        (OUT_DIR / "indiana_2023_6in_windsor.jpg").write_bytes(o_bytes)
        im_o = Image.open(BytesIO(o_bytes)).convert("RGB"); dr = ImageDraw.Draw(im_o)
        for fid in (63, 64, 65, 66, 277):
            pts = []
            for lo, la in rings_ll[fid]:
                ox, oy = ll_to_3857(la, lo)
                pts.append(((ox - (x3857 - half_m)) / (2 * half_m) * 1280.0,
                            ((y3857 + half_m) - oy) / (2 * half_m) * 1280.0))
            dr.polygon(pts, outline=colors[fid], width=3)
            cxp = sum(p[0] for p in pts) / len(pts); cyp = sum(p[1] for p in pts) / len(pts)
            dr.text((cxp - 45, cyp - 6), names[fid], fill=colors[fid])
        im_o.save(OUT_DIR / "indiana_2023_6in_windsor_overlay.jpg", quality=92)
        print("  Saved indiana_2023_6in_windsor.jpg & overlay")
    except Exception as e:
        print("  Ortho warn:", e)

    # 4. 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF -> Per-Building Roof/Eave/Ridge/Courtyard Stats!
    try:
        ex_ft, ny_ft = ll_to_spw_ft(clat, clon)
        te, tn = (int(ex_ft) // 5000) * 5, (int(ny_ft) // 5000) * 5
        tname = f"in2018_{te:04d}{tn:04d}_12_ndhm.tif"
        turl = f"https://giselevationingov.s3.us-east-2.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/{tname}"
        print(f"  Fetching 3DEP LiDAR NDHM {tname}...")
        tif_bytes = fetch(turl, timeout=45)
        arr = np.array(Image.open(BytesIO(tif_bytes)), dtype=np.float32)
        H, W = arr.shape; e0, n1, px_ft = te * 1000.0, tn * 1000.0 + 5000.0, 5000.0 / W
        N_G, SP = 260, 82.0
        hm = Image.new("RGB", (N_G, N_G)); pxl = hm.load()
        per_fid = {fid: [] for fid in (63, 64, 65, 66, 277)}
        for r in range(N_G):
            wy = PY + SP - (r / (N_G - 1)) * (2 * SP)
            for c in range(N_G):
                wx = PX - SP + (c / (N_G - 1)) * (2 * SP)
                la, lo = world_to_ll(wx, wy)
                ef, nf = ll_to_spw_ft(la, lo)
                ci = max(0, min(W - 1, int((ef - e0) / px_ft)))
                ri = max(0, min(H - 1, int((n1 - nf) / px_ft)))
                h_m = max(0.0, float(arr[ri, ci]) * 0.3048)
                norm = min(1.0, h_m / 20.0)
                pxl[c, r] = (int(norm * 255), int((1.0 - abs(norm - 0.5) * 2.0) * 220), int((1.0 - norm) * 200))
                for fid in (63, 64, 65, 66, 277):
                    if pip(wx, wy, rings_w[fid]):
                        per_fid[fid].append(h_m)
        def stats(vs):
            pos = [v for v in vs if v > 1.0]
            if not pos: return {"n_all": len(vs), "n_pos": 0}
            a = np.array(pos); aa = np.array(vs)
            return {"n_all": len(vs), "n_pos": len(pos), "p10": round(float(np.percentile(a, 10)), 2),
                    "p25": round(float(np.percentile(a, 25)), 2), "p50": round(float(np.percentile(a, 50)), 2),
                    "p75": round(float(np.percentile(a, 75)), 2), "p90": round(float(np.percentile(a, 90)), 2),
                    "p95": round(float(np.percentile(a, 95)), 2), "max": round(float(a.max()), 2),
                    "all_p50": round(float(np.percentile(aa, 50)), 2)}
        ndhm_rep = {"tile": tname, "halls": {names[fid]: stats(per_fid[fid]) for fid in (63, 64, 65, 66, 277)}}
        (OUT_DIR / "ndhm_heights_windsor_2018.json").write_text(json.dumps(ndhm_rep, indent=2))
        print("  NDHM STATS:", json.dumps(ndhm_rep, indent=2))
        hm.resize((720, 720), Image.NEAREST).save(OUT_DIR / "ndhm_windsor_heatmap.png")
    except Exception as e:
        print("  NDHM warn:", e)

    # 5. Multi-angle Google Street View captures aimed specifically at Warren, Wood, Vawter & Dining Court!
    probes = [
        ("sv_01_warren_south_3rd",  world_to_ll(PX + 21.6, PY - 25.0), centers_ll[63]),  # 3rd St looking North at Warren Front!
        ("sv_02_warren_east_russ",  world_to_ll(PX + 70.0, PY + 6.0),  centers_ll[63]),  # N Russell St looking West at Warren!
        ("sv_03_vawter_east_russ",  world_to_ll(PX + 70.0, PY + 52.0), centers_ll[65]),  # N Russell St looking West at Vawter!
        ("sv_04_vawter_north_4th",  world_to_ll(PX + 21.8, PY + 84.0), centers_ll[65]),  # 4th St looking South at Vawter Front!
        ("sv_05_vawter_nw",         world_to_ll(PX - 22.0, PY + 82.0), centers_ll[65]),  # NW corner looking SE at Vawter/Courtyard!
        ("sv_06_wood_sw_entry",     world_to_ll(PX - 62.0, PY - 78.0), world_to_ll(PX - 40.5, PY - 65.1)),  # Wood Central Stone Gable!
        ("sv_07_wood_west_3rd",     world_to_ll(PX - 70.0, PY - 25.0), centers_ll[64]),  # West of Wood looking East!
        ("sv_08_wood_nw_wing",      world_to_ll(PX - 68.0, PY + 28.0), world_to_ll(PX - 38.0, PY + 0.0)),   # NW corner of Wood & Dining Court!
        ("sv_09_russell_mid_ctyd",  world_to_ll(PX + 70.0, PY + 28.0), centers_ll[66]),  # Russell St looking into Warren/Vawter Courtyard!
    ]
    gsv_meta = []; seen = set()
    for tag, (plat, plon), (tlat, tlon) in probes:
        info = discover_gsv(plat, plon, radius=75)
        if not info or info["panoid"] in seen:
            continue
        seen.add(info["panoid"])
        dlon = (tlon - info["lon"]) * math.cos(math.radians(tlat))
        dlat = tlat - info["lat"]
        yaw = (math.degrees(math.atan2(dlon, dlat)) + 360.0) % 360.0
        for suffix, fov, pitch in [("wide", 82, 8), ("zoom", 48, 10)]:
            u = (f"https://streetviewpixels-pa.googleapis.com/v1/thumbnail?panoid={info['panoid']}"
                 f"&cb_client=maps_sv.tactile&w=1200&h=800&yaw={yaw:.1f}&pitch={-pitch}&thumbfov={fov}")
            try:
                jpg = fetch(u, timeout=20)
                (OUT_DIR / f"{tag}_{suffix}.jpg").write_bytes(jpg)
                print(f"  Saved {tag}_{suffix}.jpg (pano={info['panoid']} date={info['date']} yaw={yaw:.1f})")
            except Exception as e:
                print(f"  GSV err {tag}_{suffix}:", e)
        info["tag"] = tag; info["yaw"] = round(yaw, 1); gsv_meta.append(info)
    (OUT_DIR / "gsv_metadata.json").write_text(json.dumps(gsv_meta, indent=2))

    # 6. Official Purdue Housing Windsor exterior photo (archived URL from legacy audit)
    for fname, url in [
        ("purdue_housing_windsor_hero.jpg",
         "https://purdue.starrezhousing.com/StarRezPortalXConference/File/GetImage?dateCreatedTicks=638309106832699833&hash=3B0DB762&imageName=52483840151_ea5f2e6ade_k.jpg&tableID=13617&tableName=PortalPageWidget"),
    ]:
        try:
            (OUT_DIR / fname).write_bytes(fetch(url, timeout=20))
            print(f"  Saved {fname}")
        except Exception as e:
            print(f"  Official photo warn {fname}:", e)

    # 7. SHA-256 Index
    idx = {}
    for p in sorted(OUT_DIR.iterdir()):
        if p.is_file() and p.name != "source_index.json":
            idx[p.name] = {"bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    (OUT_DIR / "source_index.json").write_text(json.dumps({"count": len(idx), "files": idx}, indent=2))
    print(f"[DONE] Archived {len(idx)} primary sources for Rank 102: Windsor Halls (FIDs 63, 64, 65, 66)!")


if __name__ == "__main__":
    main()
