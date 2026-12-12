"""Summarize south-approach class-2 heights from the retained 2018 Indiana LAZ clip.

Run python survey_south_grade.py INPUT.laz OUTPUT.json with laspy[lazrs], numpy and pyproj installed.
"""
import hashlib
import json
import sys
from math import cos, radians
from pathlib import Path

import laspy
import numpy as np
from pyproj import Transformer

source, output = map(Path, sys.argv[1:3])
cloud = laspy.read(source)
lon, lat = Transformer.from_crs(2968, 4326, always_xy=True).transform(
    np.asarray(cloud.x), np.asarray(cloud.y))
x = (lon + 86.9137) * 111412.84 * cos(radians(40.4274)) - 77.4
y = (lat - 40.4274) * 111040.0 + 10.0
z = (np.asarray(cloud.z) - 622.11) * 0.30480060960121924
ground = np.asarray(cloud.classification) == 2

rects = {
    "south_terrace_lower_band": (30, 38, -8, -6),
    "south_terrace_upper_band": (30, 38, -4, -2),
    "west_side_of_SE_approach": (47, 55, -9, -7),
    "east_side_SE_roadway": (58, 59, -9, -6),
}
samples = {}
for name, (x0, x1, y0, y1) in rects.items():
    mask = ground & (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
    samples[name] = {
        "rectangle_xy_m": [x0, x1, y0, y1],
        "count": int(mask.sum()),
        "min_p10_median_p90_max_m": [round(float(v), 3)
                                     for v in np.quantile(z[mask], [0, 0.1, 0.5, 0.9, 1])],
    }
report = {
    "source_tile": "in2018_30001885_12",
    "source_url": "https://giselevationingov.s3.amazonaws.com/copc/statewide/2018/SPW/ql2/in2018_30001885_12.copc.laz",
    "source_provider": "State of Indiana, Indiana Geographic Information Office",
    "capture_date": "2018-04-20",
    "original_retrieval_date": "2026-12-08",
    "analysis_date": "2026-12-11",
    "clip_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "source_crs": "EPSG:2968 horizontal + EPSG:6360 NAVD88 vertical, US survey feet",
    "method": ("Transform EPSG:2968 to EPSG:4326, project with repository local approximation "
               "and subtract Potter placement origin 77.4,-10 m. For height subtract the 622.11 ft US "
               "non-building ground median previously estimated from this clip, then convert to meters. "
               "Summarize class-2 ground returns within fixed local windows."),
    "selected_area_statistics": samples,
    "limitation": ("Class-2 hits contain a mixture of walks and adjacent grade within each window. "
                   "Canopy, occlusion, point density and platform differences preclude a surveyed "
                   "stair/datum fit. The reported grade is relative to the dossier median ground."),
}
output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
