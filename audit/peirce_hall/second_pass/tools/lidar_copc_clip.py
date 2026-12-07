"""Peirce Hall second pass: clip the public IndianaMap 2018 QL2 COPC tile to the Peirce area.

Usage: python lidar_copc_clip.py <cache_dir> <out_clip.laz> <out_summary.json>
Tries an HTTP range query (laspy CopcReader); falls back to a one-off full download of the
public tile into <cache_dir>. Writes only points inside the Peirce local box
x -40..45, y -30..40 m (EPSG:2968 ftUS + NAVD88 ftUS kept as in the source).
"""
import datetime
import hashlib
import json
import math
import os
import sys
import urllib.request

import laspy
import numpy as np
from pyproj import Transformer

URL = 'https://giselevationingov.s3.amazonaws.com/copc/statewide/2018/SPW/ql2/in2018_29951885_12.copc.laz'
cache, out_laz, out_json = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(cache, exist_ok=True)
os.makedirs(os.path.dirname(out_laz), exist_ok=True)
ORIGIN = (-115.170644, -85.321301)
KX, KY = 111412.84 * math.cos(math.radians(40.4274)), 111040.0
tr = Transformer.from_crs('EPSG:4326', 'EPSG:2968', always_xy=True)
cx, cy = [], []
for x, y in ((-40, -30), (45, -30), (45, 40), (-40, 40)):
    lon = (x + ORIGIN[0]) / KX - 86.9137
    lat = (y + ORIGIN[1]) / KY + 40.4274
    e, n = tr.transform(lon, lat)
    cx.append(e)
    cy.append(n)
bounds = laspy.Bounds(mins=np.array([min(cx), min(cy)]), maxs=np.array([max(cx), max(cy)]))
method, err = None, None
try:
    with laspy.CopcReader.open(URL) as r:
        pts = r.query(bounds=bounds)
        hdr = r.header
    method = 'copc_http_range_query'
except Exception as e:  # requests missing or range reads refused
    err = repr(e)
    print('http range query failed:', err)
    local = os.path.join(cache, 'in2018_29951885_12.copc.laz')
    if not os.path.exists(local):
        urllib.request.urlretrieve(URL, local)
    with laspy.CopcReader.open(local) as r:
        pts = r.query(bounds=bounds)
        hdr = r.header
    method = 'full_public_download_then_local_query'
print('method', method, 'points', len(pts))
nh = laspy.LasHeader(point_format=hdr.point_format, version=hdr.version)
nh.offsets = hdr.offsets
nh.scales = hdr.scales
try:
    nh.add_crs(hdr.parse_crs())
except Exception as e:
    print('crs copy failed', e)
las = laspy.LasData(nh)
las.points = pts
las.write(out_laz)
h = hashlib.sha256(open(out_laz, 'rb').read()).hexdigest()
summ = {
    'source_tile': 'in2018_29951885_12', 'source_url': URL, 'acquisition_date_from_state_index': '2018-04-20',
    'provider': 'IndianaMap / Indiana Statewide LiDAR 2018 (QL2), public S3 COPC',
    'crs': 'EPSG:2968 NAD83(HARN) / Indiana West (ftUS) + NAVD88 height Geoid12B (ftUS)',
    'clip_box_local_m': {'x': [-40, 45], 'y': [-30, 40]}, 'clip_bounds_ftUS': [list(bounds.mins), list(bounds.maxs)],
    'method': method, 'http_error': err, 'point_count': int(len(pts)),
    'classes': {str(int(k)): int(v) for k, v in zip(*np.unique(np.asarray(las.classification), return_counts=True))},
    'clip_file': os.path.basename(out_laz), 'clip_sha256': h, 'clip_bytes': os.path.getsize(out_laz),
    'retrieved_utc': datetime.datetime.utcnow().isoformat(timespec='seconds') + 'Z',
}
json.dump(summ, open(out_json, 'w'), indent=1)
print(json.dumps(summ, indent=1))
