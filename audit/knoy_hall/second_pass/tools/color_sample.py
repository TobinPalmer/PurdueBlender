"""Mean colour of rectangles in an image (PIL).

    python color_sample.py IMG x0,y0,x1,y1 [x0,y0,x1,y1 ...]

Coordinates in pixels; values < 1.5 are treated as fractions of the image size.
Prints mean sRGB, the linear-light equivalent and HSV for each rectangle.
"""
import colorsys
import sys

from PIL import Image


def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def main(argv):
    im = Image.open(argv[0]).convert("RGB")
    W, H = im.size
    print(argv[0], im.size)
    for spec in argv[1:]:
        v = [float(t) for t in spec.split(",")]
        if max(v) <= 1.5:
            v = [v[0] * W, v[1] * H, v[2] * W, v[3] * H]
        box = tuple(int(round(t)) for t in v)
        px = list(im.crop(box).getdata())
        n = float(len(px))
        m = [sum(p[i] for p in px) / n for i in range(3)]
        h, s, val = colorsys.rgb_to_hsv(*[t / 255.0 for t in m])
        print("%-28s srgb (%5.1f %5.1f %5.1f)  lin (%.3f %.3f %.3f)  hsv (%3.0f %.2f %.2f)" % (
            spec, m[0], m[1], m[2], lin(m[0]), lin(m[1]), lin(m[2]), h * 360, s, val))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
