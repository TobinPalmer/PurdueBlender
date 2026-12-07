"""Crop + upscale regions of an image into one sheet for close reading (cache-only use).
Usage: python zoom.py <in> <out.jpg> <scale> x0,y0,x1,y1 [x0,y0,x1,y1 ...]   (fractions 0-1 or pixels)"""
import sys

from PIL import Image, ImageOps


def main():
    src, out, sc = sys.argv[1], sys.argv[2], float(sys.argv[3])
    im = Image.open(src).convert("RGB")
    W, H = im.size
    tiles = []
    for spec in sys.argv[4:]:
        v = [float(t) for t in spec.split(",")]
        if max(v) <= 1.0:
            v = [v[0] * W, v[1] * H, v[2] * W, v[3] * H]
        c = im.crop(tuple(int(round(t)) for t in v))
        c = c.resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS)
        tiles.append(ImageOps.autocontrast(c, cutoff=0.5))
    w = max(t.width for t in tiles)
    h = sum(t.height for t in tiles) + 8 * len(tiles)
    sh = Image.new("RGB", (w, h), (255, 255, 255))
    y = 0
    for t in tiles:
        sh.paste(t, (0, y))
        y += t.height + 8
    if sh.width > 1600:
        sh = sh.resize((1600, int(sh.height * 1600 / sh.width)), Image.LANCZOS)
    sh.save(out, quality=90)
    print(out, sh.size)


if __name__ == "__main__":
    main()
