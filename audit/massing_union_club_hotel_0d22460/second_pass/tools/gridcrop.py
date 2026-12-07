"""Crop a photo region, upscale, and draw a labelled pixel grid (original coordinates).

usage: python gridcrop.py <photo> <x0> <y0> <x1> <y1> <scale> <step> <out.jpg>
"""
import sys

from PIL import Image, ImageDraw


def main():
    src, x0, y0, x1, y1, sc, step, out = sys.argv[1:9]
    x0, y0, x1, y1, step = int(x0), int(y0), int(x1), int(y1), int(step)
    sc = float(sc)
    im = Image.open(src).convert('RGB').crop((x0, y0, x1, y1))
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    dr = ImageDraw.Draw(im)
    gx = (x0 // step + 1) * step
    while gx < x1:
        X = (gx - x0) * sc
        dr.line((X, 0, X, im.height), fill=(0, 255, 255), width=1)
        dr.text((X + 2, 2), str(gx), fill=(255, 255, 0))
        gx += step
    gy = (y0 // step + 1) * step
    while gy < y1:
        Y = (gy - y0) * sc
        dr.line((0, Y, im.width, Y), fill=(0, 255, 255), width=1)
        dr.text((2, Y + 2), str(gy), fill=(255, 255, 0))
        gy += step
    im.save(out, quality=90)


if __name__ == '__main__':
    main()
