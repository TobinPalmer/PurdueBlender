"""Compare a model DSM (model_dsm.py) with the 2018 Indiana 3DEP LiDAR on the same local grid.
    python lidar_compare.py <model_dsm.npy> <out_prefix>
Writes <out_prefix>_lidar.npy (once), a 4-panel PNG (LiDAR | model | model-LiDAR | aerial) and stats JSON.
LiDAR heights are above the local class-2 ground median (622.6 ftUS NAVD88); 2018 data predates the 2023-25
renovation and includes tree returns, so differences outside the roof plan or under canopy are not model errors."""
import sys, os, json, math, numpy as np, laspy, pyproj
from PIL import Image, ImageDraw
from shapely.geometry import Polygon, Point
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.normpath(os.path.join(HERE, '../../../research/second_pass/buildings/mechanical_engineering')) + os.sep
ORIG = (66.30000114440918, 86.5)
res, x0, x1, y0, y1 = 0.5, -60, 70, -40, 65
xs = np.arange(x0 + res / 2, x1, res); ys = np.arange(y1 - res / 2, y0, -res)
model = np.load(sys.argv[1]); pre = sys.argv[2]
lp = pre + '_lidar.npy'
if os.path.exists(lp):
    L = np.load(lp)
else:
    las = laspy.read(R + 'data/lidar/in2018_30001885_12.mechanical_engineering_clip.laz')
    X, Y, Z, C = np.asarray(las.x), np.asarray(las.y), np.asarray(las.z), np.asarray(las.classification)
    ft = 0.30480060960121924
    lon, lat = pyproj.Transformer.from_crs('EPSG:2968', 'EPSG:4326', always_xy=True).transform(X, Y)
    lx = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)) - ORIG[0]
    ly = (lat - 40.4274) * 111040.0 - ORIG[1]
    h = Z * ft - np.median(Z[C == 2]) * ft
    L = np.full(model.shape, np.nan)
    j = ((lx - x0) / res).astype(int); i = ((y1 - ly) / res).astype(int)
    ok = (C != 2) & (i >= 0) & (i < L.shape[0]) & (j >= 0) & (j < L.shape[1])
    order = np.argsort(h[ok])
    L[i[ok][order], j[ok][order]] = h[ok][order]
    # fill single-cell gaps with the 3x3 median
    F = L.copy()
    for a in range(1, L.shape[0] - 1):
        for b in range(1, L.shape[1] - 1):
            if np.isnan(L[a, b]):
                w = L[a - 1:a + 2, b - 1:b + 2]
                if np.sum(~np.isnan(w)) >= 4:
                    F[a, b] = np.nanmedian(w)
    L = F
    np.save(lp, L)
fp = json.load(open(R + 'sources/purdue_footprint.json'))['features']
ring = [((p[0] + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)) - ORIG[0], (p[1] - 40.4274) * 111040.0 - ORIG[1])
        for p in [f for f in fp if f['attributes']['FID'] == 857][0]['geometry']['rings'][0]]
poly = Polygon(ring).buffer(-1.0)
mask = np.zeros(model.shape, bool)
for a, y in enumerate(ys):
    for b, x in enumerate(xs):
        mask[a, b] = poly.contains(Point(x, y))
d = model - L
dm = d[mask & ~np.isnan(d)]
stats = dict(cells=int(mask.sum()), compared=int(dm.size), mean=float(np.mean(dm)), median=float(np.median(dm)),
             mae=float(np.mean(np.abs(dm))), p90_abs=float(np.percentile(np.abs(dm), 90)),
             within_0p5=float(np.mean(np.abs(dm) < 0.5)), within_1=float(np.mean(np.abs(dm) < 1.0)))
json.dump(stats, open(pre + '_stats.json', 'w'), indent=1)
print(json.dumps(stats))


def hcol(v):
    if np.isnan(v):
        return (0, 0, 0)
    t = np.clip(v / 24, 0, 1)
    return (int(255 * t), int(255 * (1 - abs(t - 0.5) * 2)), int(255 * (1 - t)))


def dcol(v, m):
    if np.isnan(v) or not m:
        return (40, 40, 40)
    t = np.clip(v / 3.0, -1, 1)
    return (255, int(255 * (1 - t)), int(255 * (1 - t))) if t > 0 else (int(255 * (1 + t)), int(255 * (1 + t)), 255)


H, W = model.shape
K = 3
panels = []
for kind in ('lidar', 'model', 'diff'):
    im = np.zeros((H, W, 3), np.uint8)
    for a in range(H):
        for b in range(W):
            im[a, b] = hcol(L[a, b]) if kind == 'lidar' else hcol(model[a, b]) if kind == 'model' else dcol(d[a, b], mask[a, b])
    panels.append(Image.fromarray(im).resize((W * K, H * K), Image.NEAREST))
ae = os.path.join(os.path.dirname(pre), 'aerial_local.png')
if os.path.exists(ae):
    panels.append(Image.open(ae).convert('RGB').resize((W * K, H * K)))
out = Image.new('RGB', (W * K * len(panels) + 10 * (len(panels) - 1), H * K + 24), (255, 255, 255))
for k, p in enumerate(panels):
    dd = ImageDraw.Draw(p)
    pts = [((x - x0) / res * K, (y1 - y) / res * K) for x, y in ring]
    dd.line(pts + [pts[0]], fill=(255, 255, 255), width=1)
    for gx in range(-60, 71, 10):
        dd.line([((gx - x0) / res * K, 0), ((gx - x0) / res * K, H * K)], fill=(90, 90, 90))
    for gy in range(-40, 66, 10):
        dd.line([(0, (y1 - gy) / res * K), (W * K, (y1 - gy) / res * K)], fill=(90, 90, 90))
    out.paste(p, (k * (W * K + 10), 24))
ImageDraw.Draw(out).text((5, 5), 'LiDAR 2018 (0-24 m) | model | model minus LiDAR (blue -3 .. red +3 m, inside FID857) | Esri aerial', fill=(0, 0, 0))
out.save(pre + '_compare.png')
