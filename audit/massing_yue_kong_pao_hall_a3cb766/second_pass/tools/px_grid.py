"""px_grid.py <img> <out.png> <x0> <y0> <x1> <y1> [scale] [step]
Crop a photo to the box (x0, y0)-(x1, y1) in source pixels, upscale by `scale` (bicubic, default fit to
1400 px wide), and draw a labelled grid every `step` source pixels (default 50), so feature positions can be read
in source-pixel coordinates (used to pick camera-fit correspondences; read-only on the source image).
"""
import sys

from PIL import Image, ImageDraw

src, out = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = (int(a) for a in sys.argv[3:7])
im = Image.open(src).convert('RGB')
x1, y1 = min(x1, im.width), min(y1, im.height)
crop = im.crop((x0, y0, x1, y1))
scale = float(sys.argv[7]) if len(sys.argv) > 7 else 1400.0 / crop.width
step = int(sys.argv[8]) if len(sys.argv) > 8 else 50
big = crop.resize((int(crop.width * scale), int(crop.height * scale)), Image.BICUBIC)
dr = ImageDraw.Draw(big)
for gx in range((x0 // step + 1) * step, x1, step):
    X = (gx - x0) * scale
    dr.line([(X, 0), (X, big.height)], fill=(255, 255, 0) if gx % (step * 2) == 0 else (0, 255, 255), width=1)
    dr.text((X + 2, 2), str(gx), fill=(255, 255, 0))
    dr.text((X + 2, big.height - 12), str(gx), fill=(255, 255, 0))
for gy in range((y0 // step + 1) * step, y1, step):
    Y = (gy - y0) * scale
    dr.line([(0, Y), (big.width, Y)], fill=(255, 255, 0) if gy % (step * 2) == 0 else (0, 255, 255), width=1)
    dr.text((2, Y + 2), str(gy), fill=(255, 255, 0))
    dr.text((big.width - 30, Y + 2), str(gy), fill=(255, 255, 0))
big.save(out)
print('px_grid', out, big.size, 'scale', round(scale, 3), 'step', step)
