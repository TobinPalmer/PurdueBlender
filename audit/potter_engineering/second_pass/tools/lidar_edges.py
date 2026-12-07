"""Where are the upper-storey (roof/coping) edges of each precast face in the 2018 LiDAR? (Rossen second pass)

Compares the outermost high returns (H > 11 m: coping/parapet/roof edge at 13.2-14.3 m) with the GIS ground
outline (base line + F1 pier bumps + corner returns). Calibrated against the brick D towers (no overhang).
Same local transform as the research height map (cache scratch lidar_map.py).
"""
import json
import os

import laspy
import numpy as np
from pyproj import Transformer

WC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
LAZ = os.path.join(WC, r"research\second_pass\buildings\potter_engineering\data\lidar\in2018_30001885_12.potter_engineering_clip.laz")
FT = 0.30480060960121924
las = laspy.read(LAZ)
x, y, z = np.asarray(las.x), np.asarray(las.y), np.asarray(las.z) * FT
cls = np.asarray(las.classification)
lon, lat = Transformer.from_crs("EPSG:2968", "EPSG:4326", always_xy=True).transform(x, y)
X = (lon + 86.9137) * 111412.84 * np.cos(np.radians(40.4274)) - 77.4
Y = (lat - 40.4274) * 111040 + 10.0
g = np.median(z[(cls == 2)])
H = z - g
ok = (cls != 7) & (cls != 2)
out = {}


def edge(name, sel, coord, outward):
    v = coord[sel]
    if len(v) == 0:
        out[name] = None
        return
    v = np.sort(v * outward) * outward
    out[name] = {"n": int(len(v)), "outer_p100": round(float(v[-1] if outward > 0 else v[0]), 2),
                 "outer_p97": round(float(np.percentile(coord[sel], 97 if outward > 0 else 3)), 2),
                 "outer_p90": round(float(np.percentile(coord[sel], 90 if outward > 0 else 10)), 2)}


hi = ok & (H > 11.0)
# precast faces (strip away from corners/towers)
edge("east_face_x (GIS base 58.3, piers 58.5, corners 58.8)", hi & (Y > 6) & (Y < 47) & (X > 55), X, +1)
edge("north_face_y (GIS base 51.74, piers 51.94)", hi & (X > 24) & (X < 46) & (Y > 48), Y, +1)
edge("south_face_y (GIS base 2.15, piers 1.95)", hi & (X > 27) & (X < 46) & (Y < 6), Y, -1)
edge("west_precast_x (GIS 8.7)", hi & (Y > -3) & (Y < 18) & (X < 12), X, -1)
edge("south_proj_y (GIS -7.5, strip returns -8.03)", hi & (X > 9.5) & (X < 25) & (Y < -4), Y, -1)
edge("south_proj_strip_y x18.4-22.5", hi & (X > 18.4) & (X < 22.5) & (Y < -4), Y, -1)
# calibration: brick D towers (GIS NE tower top y 59.395, x 48.2-52.7; SE tower bottom y -5.46)
edge("NE_tower_y_max (GIS 59.395)", hi & (X > 48.5) & (X < 52.4) & (Y > 54), Y, +1)
edge("NE_tower_x_max (GIS 52.7)", hi & (Y > 53) & (Y < 57) & (X > 50.5) & (X < 54.5), X, +1)
edge("NE_tower_x_min (GIS 48.2)", hi & (Y > 53) & (Y < 57) & (X > 46.5) & (X < 50.5), X, -1)
edge("SE_tower_y_min (GIS -5.46)", hi & (X > 48.6) & (X < 52.4) & (Y < -1), Y, -1)
edge("SE_tower_x_max (GIS 52.7)", hi & (Y > -3) & (Y < 1.5) & (X > 50.5) & (X < 54.5), X, +1)
# point density near the east face
sel = hi & (Y > 6) & (Y < 47) & (X > 56)
hist = np.histogram(X[sel], bins=np.arange(56.0, 60.01, 0.25))
out["east_high_x_hist_0.25m"] = {f"{a:.2f}": int(c) for a, c in zip(hist[1][:-1], hist[0])}
sel = hi & (X > 24) & (X < 46) & (Y > 49)
hist = np.histogram(Y[sel], bins=np.arange(49.0, 53.51, 0.25))
out["north_high_y_hist_0.25m"] = {f"{a:.2f}": int(c) for a, c in zip(hist[1][:-1], hist[0])}
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lidar_edges.json"), "w"), indent=1)
