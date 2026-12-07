"""Download Esri World Imagery tiles covering a campus-XY box and record each tile's campus-XY corners.

python -I tiles.py <out_dir> <xmin> <ymin> <xmax> <ymax> [zoom=20]
Campus XY uses the project conversion (modular/AGENTS.md): X=(lon+86.9137)*111412.84*cos(40.4274deg), Y=(lat-40.4274)*111040.
"""
import json
import math
import sys
import urllib.request
from pathlib import Path

KX = 111412.84 * math.cos(math.radians(40.4274))
KY = 111040.0


def xy_to_ll(x, y):
    return 40.4274 + y / KY, -86.9137 + x / KX


def ll_to_xy(lat, lon):
    return (lon + 86.9137) * KX, (lat - 40.4274) * KY


def ll_to_tile(lat, lon, z):
    n = 2 ** z
    tx = (lon + 180) / 360 * n
    ty = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return tx, ty


def tile_to_ll(tx, ty, z):
    n = 2 ** z
    lon = tx / n * 360 - 180
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * ty / n))))
    return lat, lon


out = Path(sys.argv[1])
xmin, ymin, xmax, ymax = map(float, sys.argv[2:6])
z = int(sys.argv[6]) if len(sys.argv) > 6 else 20
out.mkdir(parents=True, exist_ok=True)
lat0, lon0 = xy_to_ll(xmin, ymin)
lat1, lon1 = xy_to_ll(xmax, ymax)
tx0, ty1 = ll_to_tile(lat0, lon0, z)
tx1, ty0 = ll_to_tile(lat1, lon1, z)
tiles = []
for tx in range(int(tx0), int(tx1) + 1):
    for ty in range(int(ty0), int(ty1) + 1):
        f = out / f"esri_{z}_{tx}_{ty}.jpg"
        url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty}/{tx}"
        if not f.exists():
            f.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "PurdueBlenderResearch/1.0"}), timeout=60).read())
        nw = ll_to_xy(*tile_to_ll(tx, ty, z))
        se = ll_to_xy(*tile_to_ll(tx + 1, ty + 1, z))
        tiles.append({"file": f.name, "url": url, "x_min": nw[0], "x_max": se[0], "y_min": se[1], "y_max": nw[1]})
meta = {"provider": "Esri World Imagery (Maxar/Earthstar Geographics and the GIS User Community)", "zoom": z,
        "crs": "Web Mercator tiles reprojected to project campus XY with the documented local approximation",
        "box_campus_xy": [xmin, ymin, xmax, ymax], "tiles": tiles}
(out / "tiles.json").write_text(json.dumps(meta, indent=1))
print(len(tiles), "tiles")
