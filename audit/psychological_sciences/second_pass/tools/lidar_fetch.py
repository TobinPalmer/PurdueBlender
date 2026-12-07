"""Fetch Indiana statewide 3DEP (QL2) COPC points around PSYC and save a local-frame crop.

python lidar_fetch.py <cache_dir>
Adapted (copy) from audit/materials_science_and_electrical_engineering_msee/second_pass/tools/lidar_fetch.py.
- queries the Indiana_Statewide_3DEP_Lidar_Dates tile index (gisdata.in.gov, public ArcGIS REST) for the PSYC envelope
- reads each intersecting COPC tile over HTTP (laspy CopcReader.query) from the public giselevationingov S3 bucket
- saves a numpy crop in local building metres (x east, y north, origin = manifest placement origin)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import requests
import laspy
from laspy.copc import Bounds
from pyproj import CRS, Transformer

UA = "PurdueBlender-second-pass-research/1.0 (Psychological Sciences building model; contact via Purdue campus model repo)"
KX = 111412.84 * math.cos(math.radians(40.4274))
KY = 111040.0
ORIGIN = (-106.6966, -48.275)  # manifest placement origin, campus XY metres
HALF = 75.0  # metres around origin for the analysis crop

cache = Path(sys.argv[1])
cache.mkdir(parents=True, exist_ok=True)


def xy_to_ll(x, y):
    return 40.4274 + y / KY, -86.9137 + x / KX


def ll_to_xy(lat, lon):
    return (lon + 86.9137) * KX, (lat - 40.4274) * KY


lat0, lon0 = xy_to_ll(ORIGIN[0] - HALF, ORIGIN[1] - HALF)
lat1, lon1 = xy_to_ll(ORIGIN[0] + HALF, ORIGIN[1] + HALF)
idx_url = "https://gisdata.in.gov/server/rest/services/Indiana_Statewide_3DEP_Lidar_Dates/MapServer/4/query"
params = {
    "geometry": f"{lon0},{lat0},{lon1},{lat1}",
    "geometryType": "esriGeometryEnvelope",
    "inSR": "4326",
    "spatialRel": "esriSpatialRelIntersects",
    "outFields": "*",
    "returnGeometry": "false",
    "f": "json",
}
r = requests.get(idx_url, params=params, headers={"User-Agent": UA}, timeout=60)
r.raise_for_status()
idx = r.json()
(cache / "lidar_tile_index_query.json").write_text(json.dumps({"url": r.url, "response": idx}, indent=1))
feats = idx.get("features", [])
print("tiles:", [f["attributes"] for f in feats])

all_parts = []
meta = []
for f in feats:
    a = f["attributes"]
    stem = a.get("Text") or a.get("TEXT")
    year = str(a.get("Project") or "2018")
    url = f"https://giselevationingov.s3.amazonaws.com/copc/statewide/{year}/SPW/ql2/{stem}.copc.laz"
    try:
        rdr = laspy.CopcReader.open(url, http_num_threads=4)
    except Exception as e:  # noqa
        print("open failed", url, e)
        meta.append({"stem": stem, "url": url, "error": str(e)})
        continue
    hdr = rdr.header
    crs = hdr.parse_crs()
    crs2d = CRS(crs.sub_crs_list[0]) if crs.is_compound else crs
    t_fwd = Transformer.from_crs("EPSG:4326", crs2d, always_xy=True)
    t_inv = Transformer.from_crs(crs2d, "EPSG:4326", always_xy=True)
    xs, ys = t_fwd.transform([lon0, lon1, lon0, lon1], [lat0, lat0, lat1, lat1])
    b = Bounds(mins=np.array([min(xs), min(ys)]), maxs=np.array([max(xs), max(ys)]))
    pts = rdr.query(b)
    n = len(pts)
    print(stem, "points in crop:", n)
    if n == 0:
        meta.append({"stem": stem, "url": url, "points": 0})
        continue
    X = np.asarray(pts.x)
    Y = np.asarray(pts.y)
    Z = np.asarray(pts.z)
    lon, lat = t_inv.transform(X, Y)
    cx, cy = ll_to_xy(np.asarray(lat), np.asarray(lon))
    lx = cx - ORIGIN[0]
    ly = cy - ORIGIN[1]
    units = [ax.unit_name for ax in crs.axis_info]
    zf = 0.30480060960121924 if any("US survey foot" in u for u in units[2:] or units) else 1.0
    rec = {
        "stem": stem, "url": url, "year": year, "attributes": a, "points": n,
        "crs_name": crs.name, "axis_units": units, "z_factor_to_m": zf,
        "point_format": hdr.point_format.id, "version": str(hdr.version),
        "scales": list(map(float, hdr.scales)), "offsets": list(map(float, hdr.offsets)),
    }
    meta.append(rec)
    part = {
        "x": lx, "y": ly, "z": Z * zf,
        "cls": np.asarray(pts.classification), "rn": np.asarray(pts.return_number),
        "nr": np.asarray(pts.number_of_returns), "inten": np.asarray(pts.intensity),
        "gps": np.asarray(pts.gps_time) if "gps_time" in pts.point_format.dimension_names else np.zeros(n),
    }
    all_parts.append(part)

if all_parts:
    keys = all_parts[0].keys()
    merged = {k: np.concatenate([p[k] for p in all_parts]) for k in keys}
    np.savez_compressed(cache / "psyc_lidar_local.npz", **merged)
    print("total points", len(merged["x"]))
(cache / "lidar_fetch_meta.json").write_text(json.dumps(meta, indent=1, default=str))
print(json.dumps(meta, indent=1, default=str)[:3000])
