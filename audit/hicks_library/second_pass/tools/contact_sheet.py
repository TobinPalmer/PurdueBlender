"""Downscaled labelled contact sheet (JPEG) from a list of images.

python contact_sheet.py <out.jpg> <cols> <thumb_w> <title> <img> [<img> ...]
An <img> argument may be 'path=Label' to set the caption (default: file stem).
Keeps the sheet <= 1600 px wide; JPEG quality 88.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw


def main():
    out, cols, tw, title = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    items = []
    for a in sys.argv[5:]:
        p, _, lab = a.partition('=')
        p = Path(p)
        if p.exists():
            items.append((p, lab or p.stem))
        else:
            print('missing', p)
    tw = min(tw, 1600 // cols)
    thumbs = []
    for p, lab in items:
        im = Image.open(p).convert('RGB')
        th = int(im.height * tw / im.width)
        thumbs.append((im.resize((tw, th), Image.LANCZOS), lab))
    rows = (len(thumbs) + cols - 1) // cols
    cell_h = max(t.height for t, _ in thumbs) + 18
    sheet = Image.new('RGB', (cols * tw, rows * cell_h + 22), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    d.text((6, 5), title, fill=(0, 0, 0))
    for i, (t, lab) in enumerate(thumbs):
        x, y = (i % cols) * tw, 22 + (i // cols) * cell_h
        sheet.paste(t, (x, y))
        d.text((x + 4, y + t.height + 3), lab, fill=(0, 0, 0))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    print('wrote', out, sheet.size)


if __name__ == '__main__':
    main()
