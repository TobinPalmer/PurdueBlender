"""Plot the Purdue GIS FID 72 ring in the repo's campus-local frame (plain Python + PIL).

python plot_footprint.py <gis_raw.json> <out.png> [inspect_detail.json]
Prints the local ring (index, x, y) and draws it with vertex indices; optionally overlays
world-space XY bboxes of asset objects whose names contain 'wall' or 'roof'.
"""
import json, math, sys
from PIL import Image, ImageDraw

R = 6378137.0
def merc_to_ll(x, y):
    lon = x / R * 180 / math.pi
    lat = (2 * math.atan(math.exp(y / R)) - math.pi / 2) * 180 / math.pi
    return lon, lat

def ll_to_local(lon, lat):
    return (lon + 86.9137) * 84810.6041654, (lat - 40.4274) * 111040.0

def gis_ring(path):
    d = json.load(open(path))
    ring = d['feature']['geometry']['rings'][0]
    pts = [ll_to_local(*merc_to_ll(x, y)) for x, y in ring]
    if math.dist(pts[0], pts[-1]) < 1e-6:
        pts = pts[:-1]
    return pts

if __name__ == '__main__':
    pts = gis_ring(sys.argv[1])
    out = sys.argv[2]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    print('n', len(pts), 'bbox', min(xs), max(xs), min(ys), max(ys))
    for i, (x, y) in enumerate(pts):
        print('%3d %8.2f %8.2f' % (i, x, y))
    S = 14.0; pad = 40
    W = int((max(xs) - min(xs)) * S) + 2 * pad; H = int((max(ys) - min(ys)) * S) + 2 * pad
    im = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(im)
    def tp(x, y):
        return (pad + (x - min(xs)) * S, pad + (max(ys) - y) * S)
    for gx in range(int(min(xs)) // 10 * 10, int(max(xs)) + 10, 10):
        dr.line([tp(gx, min(ys) - 2), tp(gx, max(ys) + 2)], fill=(225, 225, 225))
        dr.text(tp(gx, min(ys) - 2), str(gx), fill=(120, 120, 120))
    for gy in range(int(min(ys)) // 10 * 10, int(max(ys)) + 10, 10):
        dr.line([tp(min(xs) - 2, gy), tp(max(xs) + 2, gy)], fill=(225, 225, 225))
        dr.text(tp(min(xs) - 2, gy), str(gy), fill=(120, 120, 120))
    if len(sys.argv) > 3:
        info = json.load(open(sys.argv[3], encoding='utf-8'))
        for o in info['objects']:
            if 'bb_min' not in o:
                continue
            n = o['name'].lower()
            if 'roof slab' in n or 'penthouse |' in n:
                a = tp(o['bb_min'][0], o['bb_max'][1]); b = tp(o['bb_max'][0], o['bb_min'][1])
                dr.rectangle([a, b], outline=(0, 150, 0))
    dr.line([tp(*p) for p in pts + pts[:1]], fill=(200, 0, 0), width=2)
    for i, p in enumerate(pts):
        if i % 2 == 0:
            dr.text(tp(*p), str(i), fill=(0, 0, 200))
    im.save(out)
    print('saved', out, im.size)
