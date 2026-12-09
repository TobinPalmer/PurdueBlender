"""Discover & download real multi-angle Google Street View photos around Benjamin Harrison Hall (107 MacArthur Dr)."""
import hashlib
import json
import math
import re
import ssl
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
SRC_DIR = REPO_ROOT / "audit" / "benjamin_harrison_hall" / "second_pass" / "sources"
SRC_DIR.mkdir(parents=True, exist_ok=True)

MANIFEST = json.loads((REPO_ROOT / "modular" / "manifest.json").read_text(encoding="utf-8"))
ORIG_LAT = float(MANIFEST["origin"]["lat"])
ORIG_LON = float(MANIFEST["origin"]["lon"])
PLACE_X, PLACE_Y = -1110.0, -260.0
KX = 111412.84 * math.cos(math.radians(ORIG_LAT))
KY = 111040.0

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def local_to_latlon(lx, ly):
    return ORIG_LAT + (ly + PLACE_Y) / KY, ORIG_LON + (lx + PLACE_X) / KX


def latlon_to_local(lat, lon):
    return (lon - ORIG_LON) * KX - PLACE_X, (lat - ORIG_LAT) * KY - PLACE_Y


def fetch(url, data=None, headers=None, timeout=25):
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, context=CTX, timeout=timeout) as r:
        return r.read()


def discover_gsv(lat, lon, radius=75):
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
        return {
            "panoid": m_id.group(1),
            "lat": float(coords[0][0]),
            "lon": float(coords[0][1]),
            "date": f"{dates[0][0]}-{int(dates[0][1]):02d}" if dates else "unknown",
        }
    return None


# Local coordinates around Benjamin Harrison Hall:
# East = MacArthur Dr (X ~ +85..+95), South = State St (Y ~ -78..-90),
# North = First St / walkway (Y ~ +85..+105), West = service lot (X ~ -60..-90)
probes = [
    ("east_macarthur_center",   ( 88,   0), ( 22,   0), 8, 65),
    ("east_macarthur_ne",       ( 88,  42), ( 20,  26), 10, 68),
    ("east_macarthur_se",       ( 88, -42), ( 20, -26), 10, 68),
    ("south_state_se",          ( 55, -82), (  8, -36), 12, 68),
    ("south_state_center",      (  0, -82), (  0, -36), 12, 70),
    ("south_state_sw",          (-52, -82), ( -8, -36), 12, 68),
    ("west_service_lot",        (-62,   0), (-20,   0), 8, 72),
    ("west_service_nw",         (-62,  48), (-12,  32), 12, 70),
    ("north_first_st_nw",       (-25, 108), (  0,  36), 10, 65),
    ("north_first_st_ne",       ( 45, 108), (  8,  36), 10, 65),
]

idx_path = SRC_DIR / "source_index.json"
idx_data = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.exists() else {"asset_id": "benjamin_harrison_hall", "sources": []}
records = {s["file"]: s for s in idx_data.get("sources", [])}

# Also add ndhm_harrison_heatmap.png to index!
hm = SRC_DIR / "ndhm_harrison_heatmap.png"
if hm.exists():
    b = hm.read_bytes()
    records[hm.name] = {"file": hm.name, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(),
                        "url": "derived from in2018_29951885_12_ndhm.tif",
                        "note": "2018 Indiana 5-ft 3DEP LiDAR NDHM heightmap over Harrison Hall w/ GIS FID 85 polygon"}

seen_pids = set()
meta_list = []
for i, (lbl, (px, py), (tx, ty), pitch, fov) in enumerate(probes):
    la, lo = local_to_latlon(px, py)
    try:
        info = discover_gsv(la, lo, radius=65)
    except Exception as e:
        print(f"  probe {lbl} err: {e}")
        continue
    if not info:
        print(f"  probe {lbl}: no pano")
        continue
    pid = info["panoid"]
    rx, ry = latlon_to_local(info["lat"], info["lon"])
    dist = math.hypot(rx, ry)
    if dist > 155 or pid in seen_pids:
        continue
    seen_pids.add(pid)
    yaw = (math.degrees(math.atan2(tx - rx, ty - ry)) + 360.0) % 360.0
    url = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={yaw:.1f}&thumbfov={fov}"
    fn = f"sv_{len(meta_list)+1:02d}_{lbl}.jpg"
    try:
        raw = fetch(url, timeout=20)
        if len(raw) > 5000:
            (SRC_DIR / fn).write_bytes(raw)
            sha = hashlib.sha256(raw).hexdigest()
            records[fn] = {"file": fn, "bytes": len(raw), "sha256": sha, "url": url,
                           "note": f"GSV {lbl} (date={info['date']}, local_xy=({rx:.1f},{ry:.1f}), yaw={yaw:.1f}°, pitch={pitch}°)"}
            meta_list.append({"file": fn, "label": lbl, "panoid": pid, "date": info["date"],
                              "local_xy": [round(rx, 1), round(ry, 1)], "yaw": round(yaw, 1), "pitch": pitch})
            print(f"  SAVED {fn:34s} ({len(raw):>7,} B) date={info['date']} local=({rx:.1f},{ry:.1f}) yaw={yaw:.1f}")
    except Exception as e:
        print(f"  FAIL {fn}: {e}")

if meta_list:
    raw_m = json.dumps(meta_list, indent=2).encode("utf-8")
    (SRC_DIR / "gsv_panos_discovered.json").write_bytes(raw_m)
    records["gsv_panos_discovered.json"] = {
        "file": "gsv_panos_discovered.json", "bytes": len(raw_m),
        "sha256": hashlib.sha256(raw_m).hexdigest(), "url": "Google Street View SingleImageSearch",
        "note": "Discovered GSV panoramas surrounding Benjamin Harrison Hall (107 MacArthur Dr)"
    }

idx_path.write_text(json.dumps({
    "asset_id": "benjamin_harrison_hall",
    "source_count": len(records),
    "sources": [records[k] for k in sorted(records.keys())],
}, indent=2), encoding="utf-8")
print(f"TOTAL INDEXED SOURCES: {len(records)}")
