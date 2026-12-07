"""Zoomed crops of a reference photo, assembled into one labelled sheet.

python photo_crops.py <photo> <out.jpg> <scale> <label:x0,y0,x1,y1> [...]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw


def main():
    src, out, sc = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3])
    im = Image.open(src).convert('RGB')
    crops = []
    for a in sys.argv[4:]:
        lab, _, box = a.partition(':')
        x0, y0, x1, y1 = [int(v) for v in box.split(',')]
        c = im.crop((x0, y0, x1, y1))
        c = c.resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS)
        crops.append((c, '%s  [%d,%d,%d,%d] x%.1f' % (lab, x0, y0, x1, y1, sc)))
    cols = 2
    cw = max(c.width for c, _ in crops)
    rows = (len(crops) + 1) // 2
    rh = [max(c.height for c, _ in crops[r * 2:r * 2 + 2]) + 18 for r in range(rows)]
    sheet = Image.new('RGB', (cw * cols, sum(rh)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    y = 0
    for r in range(rows):
        for k, (c, lab) in enumerate(crops[r * 2:r * 2 + 2]):
            sheet.paste(c, (k * cw, y + 16))
            d.text((k * cw + 4, y + 2), lab, fill=(0, 0, 0))
        y += rh[r]
    if sheet.width > 1600:
        sheet = sheet.resize((1600, int(sheet.height * 1600 / sheet.width)), Image.LANCZOS)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=90)
    print('wrote', out, sheet.size)


if __name__ == '__main__':
    main()
