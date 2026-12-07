"""Project model points through a fitted camera (camfit2 *_fit.json) and mark them on the photo.

usage: python projpts.py <fit.json> <W> <H> <points.json> [--overlay <photo> <out.jpg>]
points.json: [[X, Y, Z, "label"], ...]  (research-local metres)
Prints u, v for each point (same projection as camfit2.py).
"""
import json
import math
import sys

import numpy as np


def project(fit, P, W, H):
    b = math.radians(fit['heading'])
    F = np.array([math.sin(b), math.cos(b), 0.0])
    R = np.array([math.cos(b), -math.sin(b), 0.0])
    d = P - np.array([fit['x'], fit['y'], fit['z']])
    zc = d @ F
    xc = d @ R
    yc = d[:, 2]
    f = fit['f']
    return np.stack([W / 2 + f * xc / zc, H / 2 + fit['shift_y'] * W - f * yc / zc], 1)


def main():
    fit = json.load(open(sys.argv[1], encoding='utf-8'))
    W, H = int(sys.argv[2]), int(sys.argv[3])
    pts = json.load(open(sys.argv[4], encoding='utf-8'))
    P = np.array([p[:3] for p in pts], float)
    uv = project(fit, P, W, H)
    for p, q in zip(pts, uv):
        print('%-28s (%7.2f %7.2f %6.2f) -> u %7.1f v %7.1f' % (p[3], p[0], p[1], p[2], q[0], q[1]))
    if '--overlay' in sys.argv:
        i = sys.argv.index('--overlay')
        from PIL import Image, ImageDraw
        im = Image.open(sys.argv[i + 1]).convert('RGB')
        sx, sy = im.width / W, im.height / H
        dr = ImageDraw.Draw(im)
        for p, q in zip(pts, uv):
            x, y = q[0] * sx, q[1] * sy
            dr.ellipse([x - 5, y - 5, x + 5, y + 5], outline=(255, 0, 255), width=2)
            dr.text((x + 7, y - 6), p[3], fill=(255, 255, 0))
        im.save(sys.argv[i + 2], quality=90)


if __name__ == '__main__':
    main()
