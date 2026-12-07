"""Mean colour of named boxes in an image, in linear RGB (inverse sRGB), with chromaticity
and per-channel ratios between boxes (illumination-invariant when the boxes share a face).
usage: python colour_compare.py <image> name=x0,y0,x1,y1 [name=...] [--ratio a/b ...]
Prints one JSON object."""
import sys
import json
import numpy as np
from PIL import Image


def lin(c):
    c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


img = np.asarray(Image.open(sys.argv[1]).convert('RGB'), dtype=float)
boxes, ratios, out = {}, [], {'image': sys.argv[1], 'size': [img.shape[1], img.shape[0]], 'boxes': {}}
args = sys.argv[2:]
i = 0
while i < len(args):
    if args[i] == '--ratio':
        ratios.append(args[i + 1])
        i += 2
        continue
    name, spec = args[i].split('=')
    x0, y0, x1, y1 = map(int, spec.split(','))
    if not (0 <= x0 < x1 <= img.shape[1] and 0 <= y0 < y1 <= img.shape[0]):
        raise SystemExit('box %s out of image %s' % (args[i], img.shape))
    px = lin(img[y0:y1, x0:x1].reshape(-1, 3))
    m = px.mean(0)
    boxes[name] = m
    out['boxes'][name] = {'box': [x0, y0, x1, y1], 'n': int(px.shape[0]),
                          'lin_rgb': [round(float(v), 4) for v in m],
                          'chroma': [round(float(v), 3) for v in m / m.sum()],
                          'lin_std': [round(float(v), 4) for v in px.std(0)]}
    i += 1
out['ratios'] = {}
for r in ratios:
    a, b = r.split('/')
    out['ratios'][r] = [round(float(v), 3) for v in boxes[a] / boxes[b]]
print(json.dumps(out))
