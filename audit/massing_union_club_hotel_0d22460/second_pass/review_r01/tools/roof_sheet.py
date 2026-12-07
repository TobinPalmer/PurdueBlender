"""Reviewer roof comparison: Esri z20 aerial (upscaled 2x) | reviewer roof_ortho render | 50% overlay,
with a local-coordinate grid (5 m lines, labels every 10 m). Local x0/y0 at aerial px (57, 1108), 8.9 px/m.

python roof_sheet.py <aerial.jpg> <roof_ortho.png> <out_prefix> [y0 y1 tag]...
Writes <out_prefix>_<tag>.jpg for each y-range (local metres) plus <out_prefix>_full.jpg.
"""
import sys
from PIL import Image, ImageDraw, ImageFont

S = 17.8          # px per metre at 2x
X0, Y0 = 114, 2216


def px(x, y):
    return X0 + S * x, Y0 - S * y


def grid(im):
    d = ImageDraw.Draw(im, 'RGBA')
    try:
        f = ImageFont.truetype('arial.ttf', 16)
    except Exception:
        f = ImageFont.load_default()
    for xm in range(-5, 50, 5):
        x, _ = px(xm, 0)
        d.line([(x, 0), (x, im.height)], fill=(255, 255, 0, 110 if xm % 10 == 0 else 55), width=1)
        if xm % 10 == 0:
            for yl in range(-10, 130, 20):
                _, yy = px(0, yl)
                d.text((x + 2, yy + 2), 'x%d' % xm, fill=(255, 255, 0, 230), font=f)
    for ym in range(-10, 130, 5):
        _, y = px(0, ym)
        d.line([(0, y), (im.width, y)], fill=(0, 255, 255, 110 if ym % 10 == 0 else 55), width=1)
        if ym % 10 == 0:
            d.text((2, y - 18), 'y%d' % ym, fill=(0, 255, 255, 230), font=f)
            d.text((im.width - 50, y - 18), 'y%d' % ym, fill=(0, 255, 255, 230), font=f)
    return im


def main():
    a = Image.open(sys.argv[1]).convert('RGB')
    a = a.resize((a.width * 2, a.height * 2), Image.LANCZOS)
    r = Image.open(sys.argv[2]).convert('RGB')
    if r.size != a.size:
        r = r.resize(a.size, Image.LANCZOS)
    o = Image.blend(a, r, 0.5)
    panels = [grid(a.copy()), grid(r.copy()), grid(o)]
    pre = sys.argv[3]
    rest = sys.argv[4:]
    jobs = [(float(rest[i]), float(rest[i + 1]), rest[i + 2]) for i in range(0, len(rest), 3)]
    jobs.append((-6.0, 124.0, 'full'))
    for y0, y1, tag in jobs:
        xa, ya = px(-5, y1)
        xb, yb = px(46, y0)
        box = (int(max(0, xa)), int(max(0, ya)), int(min(a.width, xb)), int(min(a.height, yb)))
        crops = [p.crop(box) for p in panels]
        w, h = crops[0].size
        sheet = Image.new('RGB', (w * 3 + 20, h + 30), (255, 255, 255))
        d = ImageDraw.Draw(sheet)
        for k, (c, lab) in enumerate(zip(crops, ['Esri z20 aerial (ref)', 'model r01 roof ortho', '50% overlay'])):
            sheet.paste(c, (k * (w + 10), 30))
            d.text((k * (w + 10) + 5, 8), lab, fill=(0, 0, 0))
        if tag == 'full':
            sheet = sheet.resize((sheet.width * 2 // 3, sheet.height * 2 // 3), Image.LANCZOS)
        out = '%s_%s.jpg' % (pre, tag)
        sheet.save(out, quality=85)
        print(out, sheet.size)


if __name__ == '__main__':
    main()
