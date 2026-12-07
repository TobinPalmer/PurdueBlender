"""Overlay the GIS FID72 ring and a campus-local metre grid on a georeferenced orthophoto (plain Python + PIL).

python ortho_overlay.py <ortho.png> <export.json (EPSG:3857 extent)> <gis_raw.json> <out.jpg> [x0 x1 y0 y1 zoom]
Optional crop window in campus-local metres with an integer zoom factor. Grid: 5 m lines, labels every 10 m.
Local frame: x = (lon + 86.9137) * 84810.6041654, y = (lat - 40.4274) * 111040 (repo transform).
"""
import json, math, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, __import__("os").path.dirname(__file__))
from plot_footprint import gis_ring

R = 6378137.0


def local_to_merc(x, y):
    lon = x / 84810.6041654 - 86.9137
    lat = y / 111040.0 + 40.4274
    return R * math.radians(lon), R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def main():
    a = sys.argv
    im = Image.open(a[1]).convert("RGB")
    ext = json.load(open(a[2]))["extent"]
    ring = gis_ring(a[3])
    W, H = im.size

    def px(x, y):
        X, Y = local_to_merc(x, y)
        return ((X - ext["xmin"]) / (ext["xmax"] - ext["xmin"]) * W, (ext["ymax"] - Y) / (ext["ymax"] - ext["ymin"]) * H)

    zoom = 1
    if len(a) > 5:
        x0, x1, y0, y1, zoom = float(a[5]), float(a[6]), float(a[7]), float(a[8]), int(a[9])
        p0 = px(x0, y1); p1 = px(x1, y0)
        box = (int(p0[0]), int(p0[1]), int(p1[0]), int(p1[1]))
        im = im.crop(box).resize(((box[2] - box[0]) * zoom, (box[3] - box[1]) * zoom), Image.LANCZOS)
        off = box
    else:
        x0, x1, y0, y1 = 0, 125, -580, -495
        off = (0, 0, W, H)

    def tp(x, y):
        u, v = px(x, y)
        return ((u - off[0]) * zoom, (v - off[1]) * zoom)

    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype("arial.ttf", 12 if zoom == 1 else 14)
    except OSError:
        f = ImageFont.load_default()
    for gx in range(int(x0) // 5 * 5, int(x1) + 5, 5):
        c = (255, 255, 0) if gx % 10 == 0 else (120, 200, 255)
        d.line([tp(gx, y0), tp(gx, y1)], fill=c, width=1)
        if gx % 10 == 0:
            d.text(tp(gx, y1), str(gx), fill=(255, 255, 0), font=f)
    for gy in range(int(y0) // 5 * 5, int(y1) + 5, 5):
        c = (255, 255, 0) if gy % 10 == 0 else (120, 200, 255)
        d.line([tp(x0, gy), tp(x1, gy)], fill=c, width=1)
        if gy % 10 == 0:
            d.text(tp(x0, gy), str(gy), fill=(255, 255, 0), font=f)
    d.line([tp(*p) for p in ring + ring[:1]], fill=(255, 0, 0), width=2)
    if im.width > 1600:
        im = im.resize((1600, int(im.height * 1600 / im.width)), Image.LANCZOS)
    im.save(a[4], quality=88)
    print("saved", a[4], im.size)


if __name__ == "__main__":
    main()
