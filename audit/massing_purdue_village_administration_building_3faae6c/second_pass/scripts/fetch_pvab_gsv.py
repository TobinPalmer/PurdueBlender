"""Discover & download real multi-angle Google Street View photos around R189 PVAB (250 Harrison St)."""
import hashlib
import json
import math
import re
import ssl
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
ASSET_ID = "massing_purdue_village_administration_building_3faae6c"
SRC_DIR = ROOT / "audit" / ASSET_ID / "second_pass" / "sources"
SRC_DIR.mkdir(parents=True, exist_ok=True)

ORIG_LAT, ORIG_LON = 40.4274, -86.9137
KX = 111412.84 * math.cos(math.radians(ORIG_LAT))
KY = 111040.0
CX, CY = -869.669, -797.178

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def xy_to_latlon(x, y):
    return ORIG_LAT + y / KY, ORIG_LON + x / KX


def latlon_to_xy(lat, lon):
    return (lon - ORIG_LON) * KX, (lat - ORIG_LAT) * KY


def fetch(url, data=None, headers=None, timeout=25):
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, context=CTX, timeout=timeout) as r:
        return r.read()


def discover_gsv(lat, lon, radius=80):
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


probes = [
    ("north_lot_w",    -884, -748, (-873, -772)),
    ("north_lot_e",    -845, -745, (-865, -778)),
    ("ne_harrison",    -810, -765, (-852, -782)),
    ("east_harrison",  -808, -805, (-856, -794)),
    ("se_harrison_1",  -825, -834, (-862, -802)),
    ("se_harrison_2",  -855, -856, (-872, -808)),
    ("south_harrison", -888, -875, (-884, -818)),
    ("airport_sw",     -932, -832, (-888, -812)),
    ("airport_w",      -932, -792, (-878, -790)),
    ("airport_nw",     -932, -752, (-882, -776)),
]

panos = {}
for lbl, px, py, tgt in probes:
    la, lo = xy_to_latlon(px, py)
    try:
        info = discover_gsv(la, lo, radius=55)
    except Exception as e:
        print(f"  probe {lbl} err: {e}")
        continue
    if info:
        pid = info["panoid"]
        rx, ry = latlon_to_xy(info["lat"], info["lon"])
        dx, dy = tgt[0] - rx, tgt[1] - ry
        dist = math.hypot(CX - rx, CY - ry)
        yaw = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
        if pid not in panos:
            info.update({"x": round(rx, 2), "y": round(ry, 2), "dist_m": round(dist, 1),
                         "yaw": round(yaw, 1), "label": lbl})
            panos[pid] = info

print(f"Discovered {len(panos)} unique GSV panoids:")
idx_path = SRC_DIR / "source_index.json"
idx_data = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.exists() else {"asset_id": ASSET_ID, "sources": []}
records = {s["file"]: s for s in idx_data.get("sources", [])}

meta_list = []
for i, (pid, inf) in enumerate(sorted(panos.items(), key=lambda kv: kv[1]["dist_m"])):
    print(f"  [{i+1:02d}] {inf['label']:15s} pid={pid} date={inf['date']} xy=({inf['x']},{inf['y']}) dist={inf['dist_m']}m yaw={inf['yaw']}°")
    if inf["dist_m"] > 130:
        continue
    for suffix, fov, pitch in [("wide", 62, 2), ("zoom", 32, 3)]:
        url = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={inf['yaw']}&thumbfov={fov}"
        fn = f"sv_{i+1:02d}_{inf['label']}_{suffix}.jpg"
        try:
            raw = fetch(url, timeout=20)
            if len(raw) > 5000:
                (SRC_DIR / fn).write_bytes(raw)
                sha = hashlib.sha256(raw).hexdigest()
                records[fn] = {"file": fn, "bytes": len(raw), "sha256": sha, "url": url,
                               "note": f"GSV {inf['label']} ({suffix}, date={inf['date']}, dist={inf['dist_m']}m, yaw={inf['yaw']}°)"}
                print(f"    SAVED {fn} ({len(raw):,} B)")
        except Exception as e:
            print(f"    FAIL {fn}: {e}")
    meta_list.append(inf)

if meta_list:
    raw_m = json.dumps(meta_list, indent=2).encode("utf-8")
    (SRC_DIR / "gsv_panos_discovered.json").write_bytes(raw_m)
    records["gsv_panos_discovered.json"] = {
        "file": "gsv_panos_discovered.json", "bytes": len(raw_m),
        "sha256": hashlib.sha256(raw_m).hexdigest(), "url": "Google Street View SingleImageSearch",
        "note": "Discovered GSV panoramas surrounding PVAB (250 Harrison St)"
    }

idx_path.write_text(json.dumps({
    "asset_id": ASSET_ID,
    "source_count": len(records),
    "sources": [records[k] for k in sorted(records.keys())],
}, indent=2), encoding="utf-8")
print(f"TOTAL INDEXED SOURCES: {len(records)}")
